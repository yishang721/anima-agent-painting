# -*- coding: utf-8 -*-
"""Anima 区域重画 runner（换衣 / 改局部 / 裁切修手 都用它）。

链路（与 261127 v1 实测一致）：
    LoadImage(原图) ─ VAEEncode ─ SetLatentNoiseMask(mask) ─ KSampler(d)
    LoadImage(原图) ─ AnimaLLLiteApply(image=原图, mask=mask)   ← 条件图必须是原图
    ModelPatchLoader(anima-lllite-inpainting-v2)
    ↓
    VAEDecode → 本地羽化合成（mask 外贴回原图）→ 成品 + 读数 JSON

用法：
    python run_edit.py --src a.png --mask m.png --outdir <过程目录> \
        --base waiANIMA_v10Base10.safetensors \
        --loras "stylev4_tiaoliang_v4_final.safetensors@1.4,wool_style_28_final.safetensors@0.7" \
        --prompt "white sailor shirt, navy collar" --negative "t-shirt, denim" \
        --denoise 0.9 --seed 42 --tag 换衣_水手服

要点：
  * mask 图白=重画；**不要**在 mask 内涂灰当条件图（LLLite 会自己把 mask 内置零）
  * --no-composite 可关掉本地贴回（不过一般不要关）
  * 成品落 <outdir>/raw/<tag>.png，贴回版落 <outdir>/raw/<tag>_final.png，读数落 <outdir>/metrics_<tag>.json
"""
import argparse
import json
import pathlib
import shutil
import sys
import time
import urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import mask_tools  # noqa: E402
import measure_edit  # noqa: E402

H3_DEFAULT = r"<COMFY_SUITE>\H3\ComfyUI-MiniMaxH3-Turbo"
COMFY_DEFAULT = "http://127.0.0.1:8188"
CLIP_DEFAULT = "qwen_3_06b_base.safetensors"
VAE_DEFAULT = "qwen_image_vae.safetensors"


def api(comfy, path, payload=None, timeout=120):
    req = urllib.request.Request(
        comfy + path,
        data=None if payload is None else json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def parse_loras(spec):
    out = []
    for part in [p for p in (spec or "").split(",") if p.strip()]:
        name, _, st = part.rpartition("@")
        if not name:
            name, st = st, "1.0"
        out.append((name.strip(), float(st)))
    return out


def build(a, tag):
    wf = {
        "1": {"class_type": "UNETLoader", "inputs": {"unet_name": a.base, "weight_dtype": "default"}},
        "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": a.clip, "type": "stable_diffusion"}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": a.vae}},
        "4": {"class_type": "CLIPTextEncode", "inputs": {"text": a.prompt, "clip": ["2", 0]}},
        "5": {"class_type": "CLIPTextEncode", "inputs": {"text": a.negative or "worst quality, low quality", "clip": ["2", 0]}},
        "15": {"class_type": "LoadImage", "inputs": {"image": f"{tag}_src.png"}},
        "16": {"class_type": "LoadImage", "inputs": {"image": f"{tag}_mask.png"}},
        "17": {"class_type": "ImageToMask", "inputs": {"image": ["16", 0], "channel": "red"}},
        "20": {"class_type": "ModelPatchLoader", "inputs": {"name": a.lllite}},
    }
    prev = ["1", 0]
    n = 30
    for name, st in parse_loras(a.loras):
        wf[str(n)] = {"class_type": "LoraLoaderModelOnly",
                      "inputs": {"model": prev, "lora_name": name, "strength_model": st}}
        prev = [str(n), 0]
        n += 1
    wf[str(n)] = {"class_type": "AnimaLLLiteApply", "inputs": {
        "model": prev, "model_patch": ["20", 0], "image": ["15", 0], "mask": ["17", 0],
        "strength": a.lstrength, "start_percent": a.lstart, "end_percent": a.lend}}
    img_src = ["15", 0]
    msk_src = ["16", 0]
    if a.width and a.height:
        wf["40"] = {"class_type": "ImageScale", "inputs": {
            "image": ["15", 0], "upscale_method": "lanczos",
            "width": a.width, "height": a.height, "crop": "disabled"}}
        wf["41"] = {"class_type": "ImageScale", "inputs": {
            "image": ["16", 0], "upscale_method": "nearest-exact",
            "width": a.width, "height": a.height, "crop": "disabled"}}
        wf["17"]["inputs"]["image"] = ["41", 0]
        img_src = ["40", 0]
        wf[str(n)]["inputs"]["image"] = img_src
    wf["18"] = {"class_type": "VAEEncode", "inputs": {"pixels": img_src, "vae": ["3", 0]}}
    wf["19"] = {"class_type": "SetLatentNoiseMask", "inputs": {"samples": ["18", 0], "mask": ["17", 0]}}
    wf["7"] = {"class_type": "KSampler", "inputs": {
        "model": [str(n), 0], "positive": ["4", 0], "negative": ["5", 0], "latent_image": ["19", 0],
        "seed": a.seed, "steps": a.steps, "cfg": a.cfg, "sampler_name": a.sampler,
        "scheduler": a.scheduler, "denoise": a.denoise}}
    wf["8"] = {"class_type": "VAEDecode", "inputs": {"samples": ["7", 0], "vae": ["3", 0]}}
    wf["9"] = {"class_type": "SaveImage", "inputs": {"images": ["8", 0], "filename_prefix": f"edit/{tag}"}}
    return wf


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--mask", required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--tag", required=True)
    ap.add_argument("--base", required=True, help="UNETLoader 的底模文件名")
    ap.add_argument("--loras", default="", help='逗号分隔，name@strength；子目录用反斜杠')
    ap.add_argument("--prompt", default="", help="正向提示词；或改用 --prompt-file")
    ap.add_argument("--prompt-file", default="", help="从文件读正向提示词（避免长串在命令行转义）")
    ap.add_argument("--negative", default="")
    ap.add_argument("--denoise", type=float, default=0.9)
    ap.add_argument("--steps", type=int, default=30)
    ap.add_argument("--cfg", type=float, default=4.5)
    ap.add_argument("--sampler", default="er_sde")
    ap.add_argument("--scheduler", default="simple")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--lllite", default="anima-lllite-inpainting-v2.safetensors")
    ap.add_argument("--lstrength", type=float, default=1.0)
    ap.add_argument("--lstart", type=float, default=0.0)
    ap.add_argument("--lend", type=float, default=1.0)
    ap.add_argument("--feather", type=int, default=4,
                    help="贴回羽化半径；羽化是双向的，会往 mask 内渗这么多像素")
    ap.add_argument("--width", type=int, default=0, help=">0 时先用 lanczos 把原图与 mask 缩放到该尺寸")
    ap.add_argument("--height", type=int, default=0)
    ap.add_argument("--grow", type=int, default=8,
                    help="mask 外扩像素（旧衣轮廓必须整条进 mask；经验 grow >= 2*feather）")
    ap.add_argument("--no-composite", action="store_true")
    ap.add_argument("--clip", default=CLIP_DEFAULT)
    ap.add_argument("--vae", default=VAE_DEFAULT)
    ap.add_argument("--comfy", default=COMFY_DEFAULT)
    ap.add_argument("--h3", default=H3_DEFAULT)
    a = ap.parse_args()

    if a.prompt_file:
        a.prompt = pathlib.Path(a.prompt_file).read_text(encoding="utf-8").strip()
    if not a.prompt:
        raise SystemExit("缺正向提示词：给 --prompt 或 --prompt-file")

    h3 = pathlib.Path(a.h3)
    inp = h3 / "user_data" / "input"
    out = h3 / "user_data" / "output"
    outdir = pathlib.Path(a.outdir)
    raw = outdir / "raw"
    raw.mkdir(parents=True, exist_ok=True)

    tag = a.tag
    shutil.copy(a.src, inp / f"{tag}_src.png")

    # mask 外扩：羽化双向渗色，旧衣轮廓压在边界上时不扩必留一圈
    mask_use = outdir / f"mask_{tag}_grow{a.grow}.png"
    if a.grow > 0:
        m = mask_tools.load(a.mask)
        mask_tools.save(mask_tools.dilate(m, a.grow), mask_use)
    else:
        shutil.copy(a.mask, mask_use)
    shutil.copy(mask_use, inp / f"{tag}_mask.png")
    if a.grow > 0 and a.grow < 2 * a.feather:
        print(f"⚠ grow={a.grow} < 2*feather={2*a.feather}：边界会渗回旧内容", flush=True)
    elif a.grow == 0:
        print("note: grow=0（扩图模式：新增区外侧是填充，羽化回渗 6px 属预期）", flush=True)

    pid = api(a.comfy, "/prompt", {"prompt": build(a, tag), "client_id": "animaedit"})["prompt_id"]
    print("prompt_id", pid, flush=True)

    for _ in range(600):
        time.sleep(1)
        h = api(a.comfy, "/history/" + pid)
        if pid not in h:
            continue
        st = h[pid].get("status", {})
        if st.get("status_str") == "error":
            raise SystemExit("执行失败：" + json.dumps(st, ensure_ascii=False)[:500])
        imgs = [im for v in h[pid]["outputs"].values() for im in v.get("images", [])]
        if not imgs:
            continue
        gen = raw / f"{tag}.png"
        shutil.copy(out / imgs[0]["subfolder"] / imgs[0]["filename"], gen)
        print("raw →", gen, gen.stat().st_size // 1024, "KB", flush=True)

        final = gen
        if a.width and a.height:
            # 高分辨率分支：成品保持高分辨率；贴回按高分辨率 mask 做；读数另存缩回版
            from PIL import Image as _I
            src_img = _I.open(a.src).convert("RGB")
            hi = raw / f"{tag}_hires.png"
            shutil.copy(gen, hi)
            mhi = (outdir / f"mask_{tag}_grow{a.grow}_hires.png")
            _I.open(mask_use).convert("L").resize(_I.open(gen).size, _I.NEAREST).save(mhi)
            hi_final = raw / f"{tag}_final_hires.png"
            if not a.no_composite:
                measure_edit.composite(a.src, str(hi), str(mhi), str(hi_final), feather=a.feather * 2)
            else:
                shutil.copy(hi, hi_final)
            # 缩回原尺寸用于读数与并排对照
            final = raw / f"{tag}_final.png"
            _I.open(hi_final).convert("RGB").resize(src_img.size, _I.LANCZOS).save(final)
            print("hires →", hi_final, _I.open(hi_final).size, flush=True)
        elif not a.no_composite:
            final = raw / f"{tag}_final.png"
            measure_edit.composite(a.src, str(gen), str(mask_use), str(final), feather=a.feather)
            print("composite →", final, flush=True)

        met = measure_edit.measure(a.src, str(final), str(mask_use))
        met.update({"tag": tag, "seed": a.seed, "denoise": a.denoise,
                    "lllite": a.lllite, "lstrength": a.lstrength,
                    "base": a.base, "loras": a.loras, "grow": a.grow, "feather": a.feather})
        (outdir / f"metrics_{tag}.json").write_text(
            json.dumps(met, ensure_ascii=False, indent=2), encoding="utf-8")
        print("metrics", json.dumps(met, ensure_ascii=False), flush=True)
        return
    raise SystemExit("超时：600s 内未出图")


if __name__ == "__main__":
    main()

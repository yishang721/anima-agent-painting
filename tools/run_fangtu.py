#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""仿图批量出图 runner：填模板 -> 提交 /prompt -> 轮询 -> 取图落盘

用法: python run_fangtu.py task.json [--allow-template-config]
task.json 字段:
  prompt         正向提示词(必填)
  base_model     底模文件名(必填) 覆盖模板节点 1
  character_lora 角色档相对路径(必填) 覆盖模板节点 10
  character_strength 角色档强度(可选, 默认 1.0；2026-10-26 起允许下调)
  negative       负面提示词(可选, 默认 DEFAULT_NEG = 质量/解剖 + 手部四项 + Anima 反人机七项;
                 2026-10-28 起反人机串已进默认, 不再需要任务 JSON 额外加)
  width/height   画幅(默认 720x1280)
  seed           默认 42；写 "random" 或给 -1 = 每张随机（会打印实际用的幸运数字）
  steps          默认 30
  cfg            默认 4.0
  sampler        可选 覆盖采样器名(不给就用模板值 er_sde)
  scheduler      可选 覆盖调度器名(不给就用模板值 simple)
  name           任务名(用于 ComfyUI 输出前缀)
  out_path       成图绝对路径(必填)
  loras          可选 [{"name":"a.safetensors","strength":0.7}, ...] 按顺序叠到 11~14 四个空载位(最多 4 条)
  style_lora     可选 {"name": "...", "strength": 0.5} 单条写法,等价于 loras 的第一条(兼容旧任务)
  init_image     可选 i2i 参考图（**ComfyUI input 目录内的文件名**；也可直接给绝对路径，runner 自动拷进 input 目录）;给了就走 i2i,
                 自动挂 LoadImage->ImageScale->VAEEncode,不改模板文件
  denoise        可选 默认 1.0(t2i)/0.55(i2i)。i2i 下越低越贴原图构图,越高越像 t2i
返回码: 0 成功 / 2 无输出 / 3 节点报错 / 4 超时 / 5 配置缺失(底模或角色档没指定)
底模与角色档必须由任务 JSON 显式给出——不留默认值,防止"默认 40 层"式误跑。
旧任务若要沿用模板里的配置,加 --allow-template-config（会打印警告）。
10 号位是角色档(默认强度 1.0，可由 character_strength 覆盖),任何叠加都不会覆盖它。
"""
import json
import os
import pathlib
import random
import shutil
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

COMFY = "http://127.0.0.1:8188"
TEMPLATE = pathlib.Path(__file__).parent / "workflow_anima40_template.json"
# ComfyUI 的 input 目录：launch_official.bat 把 INPUT_DIR 重定向到了 user_data\input
# （不是 ComfyUI\input，放错目录报 Invalid image file）
COMFY_INPUT_DIR = pathlib.Path(os.environ.get(
    "FANGTU_COMFY_INPUT",
    r"<COMFY_SUITE>\H3\ComfyUI-MiniMaxH3-Turbo\user_data\input"))
# 2026-10-28 批准「Anima 反人机串进默认负向」（T5a 实测：饱和度 +17.8%，质量认可）。
# 默认负向 = 质量/解剖 + 手部四项 + 反人机七项（官方两项 flat lighting / generic background
#   + 反人机六词里不碰手的那五项）。
# 刻意**不**收的词（理由写在这里，T6b 有对照实验兜底）：
#   awkward hands          —— 手上负面已 5 个，再加会「不敢画手」（技能铁律：同一部位最多 2~3 个）
#   cropped head           —— T5a 实测耳朵异形
#   lowres / out of focus  —— 整体柔化，与 T5b 实测的脚部细节/指甲盖丢失同类
#   messy lineart / muddy colors —— 与画风档（brush3 干净线稿）冲突
#   duplicate character    —— 非「人机感」项，与本批目标无关
DEFAULT_NEG = ("worst quality, low quality, score_1, score_2, score_3, blurry, "
               "jpeg artifacts, text, watermark, username, signature, female, "
               "bad anatomy, bad hands, extra digits, deformed face, "
               "extra fingers, fused fingers, artist name, "
               "flat lighting, generic background, centered composition, "
               "boring composition, lifeless expression, empty eyes, stiff pose")


class ConfigError(Exception):
    """任务配置不合法（缺底模/角色档、叠太多 LoRA）。"""


def api(path, payload=None, timeout=30):
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        COMFY + path, data=data,
        headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        # ComfyUI 把校验失败原因放在响应体里，必须打出来，否则只看到 400
        body = e.read().decode("utf-8", "replace")
        raise RuntimeError(f"HTTP {e.code} {path}: {body[:1500]}") from None


LORA_SLOTS = ("11", "12", "13", "14")  # 10 号位是角色档，恒由 character_lora 指定，不参与叠加

REQUIRED_CONFIG = ("base_model", "character_lora")

DEFAULT_CHARACTER_STRENGTH = 1.0


def apply_config(wf, task, allow_template_config=False):
    """把任务里指定的底模 / 角色档 / 角色强度写进 workflow（节点 1 / 节点 10）。

    缺项直接拒跑：底模与角色档一律由调用方显式指定，不留"默认 40 层"。
    角色强度默认 1.0；2026-10-26 起允许按档下调（如 0.85），由任务 JSON 的
    `character_strength` 指定，未给就是 1.0。
    """
    missing = [k for k in REQUIRED_CONFIG if not str(task.get(k) or "").strip()]
    if missing:
        if not allow_template_config:
            raise ConfigError(
                "任务 JSON 缺 " + " / ".join(missing) + "。\n"
                "  底模与角色档必须显式指定——本线禁止默认底模（默认 40 层曾导致错配静默失效）。\n"
                "  例：\"base_model\": \"Anima-2.9B-preview-v1.safetensors\",\n"
                "      \"character_lora\": \"01_character/<TARGET_CHAR>-anima-v3final.safetensors\"\n"
                "  确实要沿用模板里的配置，加 --allow-template-config。")
        print("[WARN] 未指定 " + "/".join(missing) + "，沿用模板配置（不推荐）", file=sys.stderr)
        return wf

    wf["1"]["inputs"]["unet_name"] = task["base_model"]
    wf["10"]["inputs"]["lora_name"] = task["character_lora"]
    wf["10"]["inputs"]["strength_model"] = float(
        task.get("character_strength", DEFAULT_CHARACTER_STRENGTH))
    # 空载位统一镜像角色档 @0 强度：架构必然一致，且不会因换层数后残留旧占位而踩坑
    for slot in LORA_SLOTS:
        wf[slot]["inputs"]["lora_name"] = task["character_lora"]
        wf[slot]["inputs"]["strength_model"] = 0.0
    return wf


def stage_init_image(init: str) -> str:
    """init_image 可以是 input 目录里的文件名，也可以是绝对路径。

    给绝对路径时自动拷进 ComfyUI input 目录再取文件名（2026-10-28 加）：
    t2i 自精修要把「自己刚出的 t2i 成图」当底图，而成图在过程区不在 input 目录里，
    以前只能手工拷。文件名写法行为不变，向后兼容。
    """
    p = pathlib.Path(init)
    if p.is_absolute() and p.is_file():
        COMFY_INPUT_DIR.mkdir(parents=True, exist_ok=True)
        dst = COMFY_INPUT_DIR / p.name
        if not dst.exists() or dst.stat().st_size != p.stat().st_size:
            shutil.copyfile(p, dst)
        return p.name
    return init


def apply_i2i(wf, task, width, height):
    """i2i 模式：任务给了 init_image 就挂参考图（LoadImage -> ImageScale -> VAEEncode）。

    - 不新建模板，节点按需插入（16/17/18），t2i 任务完全不受影响。
    - init_image 是 **ComfyUI input 目录内的文件名**（可含子目录），调用方先复制进去；
      也可以给绝对路径，runner 会自动投递到 input 目录（见 stage_init_image）。
    - denoise 默认 0.55：太低只改画风不改构图；太高就退化成 t2i。
    """
    init = str(task.get("init_image") or "").strip()
    if not init:
        wf["7"]["inputs"]["denoise"] = 1.0
        wf["7"]["inputs"]["latent_image"] = ["6", 0]
        return wf
    init = stage_init_image(init)
    wf["16"] = {"class_type": "LoadImage", "inputs": {"image": init}}
    wf["17"] = {"class_type": "ImageScale", "inputs": {
        "image": ["16", 0], "upscale_method": "lanczos",
        "width": int(width), "height": int(height), "crop": "center"}}
    wf["18"] = {"class_type": "VAEEncode", "inputs": {
        "pixels": ["17", 0], "vae": ["3", 0]}}
    wf["7"]["inputs"]["latent_image"] = ["18", 0]
    wf["7"]["inputs"]["denoise"] = float(task.get("denoise", 0.55))
    return wf


def build_workflow(task, allow_template_config=False):
    """任务 dict -> 完整 workflow。单独抽出来便于静态核对，不发请求。"""
    wf = json.loads(TEMPLATE.read_text(encoding="utf-8"))
    apply_config(wf, task, allow_template_config)
    wf["4"]["inputs"]["text"] = task["prompt"]
    wf["5"]["inputs"]["text"] = task.get("negative", DEFAULT_NEG)
    w = int(task.get("width", 720))
    h = int(task.get("height", 1280))
    wf["6"]["inputs"]["width"] = w
    wf["6"]["inputs"]["height"] = h
    seed = task.get("seed", 42)
    if isinstance(seed, str) and seed.strip().lower() in ("random", "rand", "lucky", "-1", ""):
        seed = random.randint(0, 2 ** 32 - 1)  # 幸运数字：每张随机，跑完打印
    try:
        seed = int(seed)
    except Exception:
        seed = 42
    if seed < 0:
        seed = random.randint(0, 2 ** 32 - 1)
    wf["7"]["inputs"]["seed"] = seed
    wf["7"]["inputs"]["steps"] = int(task.get("steps", 30))
    wf["7"]["inputs"]["cfg"] = float(task.get("cfg", 4.0))
    if task.get("sampler"):
        wf["7"]["inputs"]["sampler_name"] = str(task["sampler"])
    if task.get("scheduler"):
        wf["7"]["inputs"]["scheduler"] = str(task["scheduler"])
    wf["9"]["inputs"]["filename_prefix"] = "fangtu/" + task.get("name", "x")

    extra = list(task.get("loras") or [])
    if task.get("style_lora"):
        extra.insert(0, task["style_lora"])
    if len(extra) > len(LORA_SLOTS):
        raise ConfigError(
            f"最多叠 {len(LORA_SLOTS)} 条额外 LoRA (11~14 四个空载位)，收到 {len(extra)} 条")
    for slot, item in zip(LORA_SLOTS, extra):
        wf[slot]["inputs"]["lora_name"] = item["name"]
        wf[slot]["inputs"]["strength_model"] = float(item.get("strength", 0.5))
    apply_i2i(wf, task, w, h)
    return wf


def main():
    argv = sys.argv[1:]
    allow_template_config = "--allow-template-config" in argv
    argv = [a for a in argv if a != "--allow-template-config"]
    if not argv:
        print("用法: run_fangtu.py task.json [--allow-template-config]", file=sys.stderr)
        return 5
    try:
        task = json.loads(pathlib.Path(argv[0]).read_text(encoding="utf-8"))
    except Exception as e:
        print(f"[任务文件读不了] {argv[0]}: {e}", file=sys.stderr)
        return 5
    try:
        wf = build_workflow(task, allow_template_config)
    except ConfigError as e:
        print("[配置缺失] " + str(e), file=sys.stderr)
        return 5

    print("底模:", wf["1"]["inputs"]["unet_name"])
    print("角色档:", wf["10"]["inputs"]["lora_name"],
          "@", wf["10"]["inputs"]["strength_model"], flush=True)
    print("seed:", wf["7"]["inputs"]["seed"], flush=True)
    if wf["7"]["inputs"].get("denoise", 1.0) < 1.0 or str(task.get("init_image") or "").strip():
        print("i2i:", task.get("init_image"), "denoise =", wf["7"]["inputs"]["denoise"], flush=True)
    for slot in LORA_SLOTS:
        strength = wf[slot]["inputs"]["strength_model"]
        if strength:  # 空载位是角色档 @0，不打印
            print(f"叠{slot}:", wf[slot]["inputs"]["lora_name"], "@", strength, flush=True)

    r = api("/prompt", {"prompt": wf, "client_id": "fangtu-batch"})
    pid = r["prompt_id"]
    print("prompt_id:", pid, flush=True)

    for _ in range(240):  # 上限 20 分钟
        time.sleep(5)
        try:
            h = api(f"/history/{pid}")
        except Exception as e:  # 服务瞬时不可达
            print("poll error:", e, flush=True)
            continue
        if pid not in h:
            continue
        entry = h[pid]
        status = entry.get("status", {})
        if status.get("status_str") == "error":
            print("ERROR:", json.dumps(status, ensure_ascii=False)[:2000])
            return 3
        outs = entry.get("outputs")
        if not outs:
            continue
        for node_out in outs.values():
            for img in node_out.get("images", []):
                src = (f"/view?filename={urllib.parse.quote(img['filename'])}"
                       f"&subfolder={urllib.parse.quote(img.get('subfolder', ''))}"
                       f"&type={img.get('type', 'output')}")
                out = pathlib.Path(task["out_path"])
                out.parent.mkdir(parents=True, exist_ok=True)
                with urllib.request.urlopen(COMFY + src, timeout=120) as resp, \
                        open(out, "wb") as f:
                    shutil.copyfileobj(resp, f)
                print("saved:", out)
                return 0
        print("no images in outputs:", json.dumps(outs)[:500])
        return 2
    print("timeout waiting for", pid)
    return 4


if __name__ == "__main__":
    sys.exit(main())

# -*- coding: utf-8 -*-
"""SAM3 文本分割 → 出 mask（ComfyUI 核心节点，无需插件）。

用法：
    python sam3_mask.py --src <图> --outdir <目录> --prompt shirt --prompt "shorts" [--threshold 0.5]

可选：
    --ckpt   默认为 sam3.1_multiplex_fp16.safetensors（放 models/checkpoints）
    --comfy  默认 http://127.0.0.1:8188
    --h3     ComfyUI-MiniMaxH3-Turbo 根目录（用于 input/output 目录投递与收回）

产出：<outdir>/mask_<index>_<slug>.png（白=mask），stdout 打印每个 prompt 的覆盖率与 bbox。
注意：mask 图必须用 `ImageToMask(red)` 转成 MASK 再进 SetLatentNoiseMask / AnimaLLLiteApply，
      直接吃 LoadImage 的 MASK 输出拿的是 alpha，会全黑。
"""
import argparse
import json
import pathlib
import re
import shutil
import time
import urllib.request

H3_DEFAULT = r"<COMFY_SUITE>\H3\ComfyUI-MiniMaxH3-Turbo"
COMFY_DEFAULT = "http://127.0.0.1:8188"


def api(comfy, path, payload=None, timeout=60):
    req = urllib.request.Request(
        comfy + path,
        data=None if payload is None else json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def slug(s):
    return re.sub(r"[^0-9a-zA-Z]+", "_", s).strip("_") or "p"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--prompt", action="append", required=True)
    ap.add_argument("--threshold", type=float, default=0.5)
    ap.add_argument("--refine", type=int, default=2)
    ap.add_argument("--ckpt", default="sam3.1_multiplex_fp16.safetensors")
    ap.add_argument("--comfy", default=COMFY_DEFAULT)
    ap.add_argument("--h3", default=H3_DEFAULT)
    a = ap.parse_args()

    h3 = pathlib.Path(a.h3)
    inp = h3 / "user_data" / "input"
    out = h3 / "user_data" / "output"
    outdir = pathlib.Path(a.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    tag = "sam3src"
    src = pathlib.Path(a.src)
    shutil.copy(src, inp / f"{tag}.png")

    wf = {
        "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": a.ckpt}},
        "3": {"class_type": "LoadImage", "inputs": {"image": f"{tag}.png"}},
    }
    n = 10
    for p in a.prompt:
        wf[str(n)] = {"class_type": "CLIPTextEncode", "inputs": {"text": p, "clip": ["1", 1]}}
        wf[str(n + 1)] = {"class_type": "SAM3_Detect", "inputs": {
            "model": ["1", 0], "image": ["3", 0], "conditioning": [str(n), 0],
            "threshold": a.threshold, "refine_iterations": a.refine, "individual_masks": False}}
        wf[str(n + 2)] = {"class_type": "MaskToImage", "inputs": {"mask": [str(n + 1), 0]}}
        wf[str(n + 3)] = {"class_type": "SaveImage", "inputs": {
            "images": [str(n + 2), 0], "filename_prefix": f"sam3/{slug(p)}"}}
        n += 10

    pid = api(a.comfy, "/prompt", {"prompt": wf, "client_id": "sam3mask"})["prompt_id"]
    print("prompt_id", pid)
    for _ in range(300):
        time.sleep(1)
        h = api(a.comfy, "/history/" + pid)
        if pid not in h:
            continue
        if h[pid].get("status", {}).get("status_str") == "error":
            raise SystemExit("SAM3 执行失败：" + json.dumps(h[pid]["status"], ensure_ascii=False)[:400])
        saved = 0
        for node, val in h[pid]["outputs"].items():
            for im in val.get("images", []):
                f = out / im["subfolder"] / im["filename"]
                idx = int(node) // 10
                dst = outdir / f"mask_{idx:02d}_{slug(a.prompt[idx - 1])}.png"
                shutil.copy(f, dst)
                saved += 1
        if saved:
            print("saved", saved, "mask(s) →", outdir)
            _report(outdir)
            return
    raise SystemExit("超时：300s 内未出图")


def _report(outdir):
    from PIL import Image
    import numpy as np
    for p in sorted(pathlib.Path(outdir).glob("mask_*.png")):
        m = np.asarray(Image.open(p).convert("L")) > 127
        if not m.any():
            print(f"{p.name}: 空 mask（该 prompt 未命中）")
            continue
        ys, xs = np.where(m)
        print(f"{p.name}: 覆盖 {m.mean()*100:.2f}%  bbox=({xs.min()},{ys.min()})-({xs.max()},{ys.max()})")


if __name__ == "__main__":
    main()

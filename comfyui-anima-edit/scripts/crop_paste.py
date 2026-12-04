# -*- coding: utf-8 -*-
"""裁切 / 贴回：局部（手、脚、道具）放大重绘的前后处理。

用法：
    # 1) 从整图裁一块并放大（mask 可选，坐标与原图一致）
    python crop_paste.py cut --src full.png --bbox 400,120,220,220 --pad 30 \
        --size 512 --outdir work --name hand --mask handmask.png

    # 2) run_edit.py 对 work/hand.png + work/hand_mask.png 重绘，得到 work/raw/<tag>_final.png

    # 3) 把裁切结果贴回整图（--bbox 用第 1 步打印的 "used bbox"）
    python crop_paste.py paste --crop work/raw/hand_fix_final.png --into full.png \
        --bbox 370,90,280,280 --mask work/hand_mask.png --feather 6 --out full_fixed.png
"""
import argparse
import pathlib

import numpy as np
from PIL import Image, ImageFilter


def _mask_l(p):
    im = Image.open(p)
    if im.mode in ("RGBA", "LA"):
        im = im.split()[-1]
    return im.convert("L")


def cmd_cut(a):
    outdir = pathlib.Path(a.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    im = Image.open(a.src).convert("RGB")
    W, H = im.size
    x, y, w, h = [int(v) for v in a.bbox.split(",")]
    pad = a.pad
    x0, y0 = max(0, x - pad), max(0, y - pad)
    x1, y1 = min(W, x + w + pad), min(H, y + h + pad)
    crop = im.crop((x0, y0, x1, y1))
    if a.size:
        scale = a.size / max(crop.size)
        crop = crop.resize((round(crop.width * scale), round(crop.height * scale)), Image.LANCZOS)
    # Anima 要 16 的整数倍（VAE 8× + patch 2×2），否则 ComfyUI 会向下取整，
    # 生成尺寸与 mask 差 2px → measure 直接报「尺寸不一致」
    crop = crop.resize(((crop.width // 16) * 16, (crop.height // 16) * 16), Image.LANCZOS)
    cp = outdir / f"{a.name}.png"
    crop.save(cp)
    print(f"crop {cp} size={crop.size}")
    print(f"used bbox {x0},{y0},{x1-x0},{y1-y0}")

    if a.mask:
        m = _mask_l(a.mask).crop((x0, y0, x1, y1))
        if a.size:
            m = m.resize(crop.size, Image.NEAREST)
        mp = outdir / f"{a.name}_mask.png"
        m.point(lambda v: 255 if v > 127 else 0).save(mp)
        arr = np.asarray(m) > 127
        print(f"crop mask {mp} cover={arr.mean()*100:.2f}%")


def cmd_paste(a):
    full = Image.open(a.into).convert("RGB")
    crop = Image.open(a.crop).convert("RGB")
    x, y, w, h = [int(v) for v in a.bbox.split(",")]
    if crop.size != (w, h):
        crop = crop.resize((w, h), Image.LANCZOS)
    m = _mask_l(a.mask).resize((w, h), Image.NEAREST)
    soft = m.filter(ImageFilter.GaussianBlur(a.feather)) if a.feather else m
    region = full.crop((x, y, x + w, y + h))
    merged = Image.composite(crop, region, soft)
    full.paste(merged, (x, y))
    full.save(a.out)
    print(f"pasted → {a.out} bbox={x},{y},{w},{h} feather={a.feather}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("cut")
    c.add_argument("--src", required=True); c.add_argument("--bbox", required=True)
    c.add_argument("--pad", type=int, default=30); c.add_argument("--size", type=int, default=0)
    c.add_argument("--outdir", required=True); c.add_argument("--name", required=True)
    c.add_argument("--mask", default="")
    p = sub.add_parser("paste")
    p.add_argument("--crop", required=True); p.add_argument("--into", required=True)
    p.add_argument("--bbox", required=True); p.add_argument("--mask", required=True)
    p.add_argument("--feather", type=int, default=6); p.add_argument("--out", required=True)
    a = ap.parse_args()
    {"cut": cmd_cut, "paste": cmd_paste}[a.cmd](a)

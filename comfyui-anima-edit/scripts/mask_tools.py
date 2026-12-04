# -*- coding: utf-8 -*-
"""mask 小工具：外扩 / 合并 / 量化。

用法：
    python mask_tools.py grow   <in.png> <out.png> --px 12
    python mask_tools.py union  <out.png> <a.png> <b.png> [--px 0]
    python mask_tools.py stats  <mask.png> [<mask2.png> ...]

为什么需要 grow：**贴回用的羽化是双向的**——高斯模糊会把 mask 外的原图往 mask 内渗
约 feather 像素。旧衣轮廓正好压在边界上时，不扩就必然留一圈。经验：**grow ≥ 2 × feather**。
"""
import argparse
import sys

import numpy as np
from PIL import Image


def load(p):
    im = Image.open(p)
    if im.mode in ("RGBA", "LA"):
        im = im.split()[-1]
    return np.asarray(im.convert("L")) > 127


def save(m, p):
    Image.fromarray((m * 255).astype(np.uint8), "L").save(p)


def dilate(m, r):
    if r <= 0:
        return m.copy()
    out = m.copy()
    h, w = m.shape
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx == 0 and dy == 0:
                continue
            ys = slice(max(0, dy), h + min(0, dy))
            xs = slice(max(0, dx), w + min(0, dx))
            yd = slice(max(0, -dy), h + min(0, -dy))
            xd = slice(max(0, -dx), w + min(0, -dx))
            out[yd, xd] |= m[ys, xs]
    return out


def cmd_grow(a):
    m = load(a.src)
    g = dilate(m, a.px)
    save(g, a.out)
    print(f"grow {a.px}px: {m.mean()*100:.2f}% → {g.mean()*100:.2f}%")


def cmd_union(a):
    m = load(a.files[0])
    for f in a.files[1:]:
        m |= load(f)
    if a.px:
        m = dilate(m, a.px)
    save(m, a.out)
    print(f"union(+grow {a.px}): {m.mean()*100:.2f}% → {a.out}")


def cmd_stats(a):
    for f in a.files:
        m = load(f)
        if not m.any():
            print(f"{f}: 空")
            continue
        ys, xs = np.where(m)
        print(f"{f}: {m.mean()*100:.2f}%  bbox=({xs.min()},{ys.min()})-({xs.max()},{ys.max()})")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("grow"); g.add_argument("src"); g.add_argument("out"); g.add_argument("--px", type=int, default=12)
    u = sub.add_parser("union"); u.add_argument("out"); u.add_argument("files", nargs="+"); u.add_argument("--px", type=int, default=0)
    s = sub.add_parser("stats"); s.add_argument("files", nargs="+")
    a = ap.parse_args()
    {"grow": cmd_grow, "union": cmd_union, "stats": cmd_stats}[a.cmd](a)

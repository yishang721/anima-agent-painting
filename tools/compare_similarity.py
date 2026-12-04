#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""原图 | 仿图 左右拼接对照 + pixel_diff / SSIM 双读数

用法: python compare_similarity.py <原图> <仿图> <拼接输出路径>
输出: 拼接图(左原图右仿图, 顶部带标签与读数) + stdout 三行读数
说明: pixel_diff = 逐像素通道平均绝对差(0~255, 越小越贴)——粗筛尺, 分不清"画风不同"和"构图错"
      ssim      = 灰度结构相似度(0~1, 越大结构越贴)——对色彩/画风不敏感, 专测构图与明暗结构
      拼接时两图统一缩到同高 1024
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

H = 1024


def load(path, h):
    im = Image.open(path).convert("RGB")
    w = max(1, round(im.width * h / im.height))
    return im.resize((w, h))


def _gauss(size=11, sigma=1.5):
    ax = np.arange(size) - (size - 1) / 2.0
    w = np.exp(-(ax ** 2) / (2 * sigma ** 2))
    return w / w.sum()


def ssim(a_gray, b_gray):
    """灰度 SSIM(11x11 高斯窗)。1=结构全同, 0=结构无关。纯 numpy, 不引新依赖。"""
    C1, C2 = (0.01 * 255) ** 2, (0.03 * 255) ** 2
    k = _gauss()

    def blur(x):
        p = np.apply_along_axis(lambda r: np.convolve(r, k, mode="valid"), 1, x)
        return np.apply_along_axis(lambda c: np.convolve(c, k, mode="valid"), 0, p)

    ua, ub = blur(a_gray), blur(b_gray)
    va = blur(a_gray ** 2) - ua ** 2
    vb = blur(b_gray ** 2) - ub ** 2
    cov = blur(a_gray * b_gray) - ua * ub
    s = ((2 * ua * ub + C1) * (2 * cov + C2)) / ((ua ** 2 + ub ** 2 + C1) * (va + vb + C2))
    return float(s.mean())


def main():
    a_path, b_path, out_path = sys.argv[1], sys.argv[2], sys.argv[3]
    a = load(a_path, H)
    b = load(b_path, H)

    bb = b.resize(a.size)
    pa, pb = a.tobytes(), bb.tobytes()
    diff = sum(abs(x - y) for x, y in zip(pa, pb)) / len(pa)

    ga = np.asarray(a.convert("L"), dtype=np.float64)
    gb = np.asarray(bb.convert("L"), dtype=np.float64)
    s = ssim(ga, gb)

    pad, label_h = 12, 40
    canvas = Image.new("RGB", (a.width + b.width + pad * 3, H + label_h + pad * 2),
                       (24, 24, 24))
    canvas.paste(a, (pad, pad + label_h))
    canvas.paste(b, (a.width + pad * 2, pad + label_h))
    d = ImageDraw.Draw(canvas)
    d.text((pad, 12), f"ORIG {pathlib.Path(a_path).name[:60]}", fill=(255, 255, 255))
    d.text((a.width + pad * 2, 12), f"FANG pixel_diff={diff:.2f} ssim={s:.3f}", fill=(255, 255, 255))
    out = pathlib.Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out)
    print(f"pixel_diff={diff:.2f}")
    print(f"ssim={s:.3f}")
    print(f"collage={out}")


if __name__ == "__main__":
    main()

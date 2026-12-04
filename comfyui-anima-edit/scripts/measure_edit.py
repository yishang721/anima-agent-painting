# -*- coding: utf-8 -*-
"""区域编辑读数：只做**护栏**，不做审美判决。

用法：
    python measure_edit.py <原图> <成品> <mask.png> [--json]

输出（stdout）：一行 JSON。
    diff_in         mask 内平均绝对差（0-255）—— 越小说明"根本没改"
    diff_out        mask 外平均绝对差 —— 越大说明越界了
    out_changed_pct mask 外变化 >8 的像素占比（%）
    lum_shift       mask 内平均亮度变化（成品 - 原图；负数=整块变暗）
    contrast_ratio  mask 内亮度标准差之比（成品/原图）
    hf_ratio        mask 内高频能量比（成品/原图）—— 轮廓/褶皱密度变化
    seam_step       边界内外各 8px 的亮度台阶，成品相对原图的增量
    cover_pct       mask 覆盖率（%）

**判据只到"改没改、越没越界"这一层**（261127 实测校准）：
    diff_in  < 5        → 没改到（denoise 太低 / mask 错位 / LLLite 没挂上）
    diff_out > 1.0 或 out_changed_pct > 0.5 → 越界（条件图被换过 / 没做贴回 / mask 太糙）
其余三项是**描述量，不设通过线**：同一批里 v1(可过)/v2(判负)/v3(判负) 的
lum_shift = -12.3 / -0.8 / -26.3、contrast_ratio = 1.02 / 0.85 / 1.09，
谁好谁坏跟这三个数**不同序**——"像不像、有没有整块阴影"只能由项目负责人看。
不要让 agent 拿分数替代判图。
"""
import sys
import json
import numpy as np
from PIL import Image

RING = 24


def _load_rgb(p):
    return np.asarray(Image.open(p).convert("RGB"), dtype=np.float32)


def _load_mask(p, size):
    m = Image.open(p)
    if m.mode in ("RGBA", "LA"):
        m = m.split()[-1]
    m = m.convert("L")
    if m.size != size:
        m = m.resize(size, Image.NEAREST)
    return np.asarray(m, dtype=np.float32) > 127.0


def _dilate(mask, r):
    """方形膨胀（纯 numpy，避免依赖 scipy）。"""
    out = mask.copy()
    h, w = mask.shape
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx == 0 and dy == 0:
                continue
            ys = slice(max(0, dy), h + min(0, dy))
            xs = slice(max(0, dx), w + min(0, dx))
            yd = slice(max(0, -dy), h + min(0, -dy))
            xd = slice(max(0, -dx), w + min(0, -dx))
            out[yd, xd] |= mask[ys, xs]
    return out


def _hf(lum):
    """拉普拉斯绝对值和（轮廓/褶皱密度）。"""
    out = np.zeros_like(lum)
    out[1:-1, 1:-1] = np.abs(4 * lum[1:-1, 1:-1] - lum[:-2, 1:-1] - lum[2:, 1:-1]
                             - lum[1:-1, :-2] - lum[1:-1, 2:])
    return out


def measure(src, dst, mask_path):
    a = _load_rgb(src)
    b = _load_rgb(dst)
    if a.shape != b.shape:
        raise SystemExit(f"尺寸不一致：{a.shape} vs {b.shape}")
    m = _load_mask(mask_path, (a.shape[1], a.shape[0]))
    if m.sum() == 0:
        raise SystemExit("mask 全黑：没有可重画区域")

    diff = np.abs(a - b).mean(axis=2)
    inside = diff[m]
    outside = diff[~m]
    lum_a = a.mean(axis=2)
    lum_b = b.mean(axis=2)

    # 边界带：外扩 8px 的里侧 / 外侧
    grow = _dilate(m, 8)
    ero = ~_dilate(~m, 8)
    inner = m & ero
    outer = grow & ~m

    def step(lum):
        if inner.sum() == 0 or outer.sum() == 0:
            return 0.0
        return float(lum[inner].mean() - lum[outer].mean())

    std_a, std_b = float(lum_a[m].std()), float(lum_b[m].std())
    hf_a, hf_b = float(_hf(lum_a)[m].mean()), float(_hf(lum_b)[m].mean())
    return {
        "diff_in": round(float(inside.mean()), 2),
        "diff_out": round(float(outside.mean()), 3),
        "out_changed_pct": round(float((outside > 8).mean() * 100), 3),
        "lum_shift": round(float(lum_b[m].mean() - lum_a[m].mean()), 2),
        "contrast_ratio": round((std_b / std_a) if std_a > 1e-6 else 0.0, 3),
        "hf_ratio": round((hf_b / hf_a) if hf_a > 1e-6 else 0.0, 3),
        "seam_step": round(step(lum_b) - step(lum_a), 2),
        "cover_pct": round(float(m.mean() * 100), 2),
    }


def composite(src, dst, mask_path, out_path, feather=8):
    """把 dst 的 mask 内 + src 的 mask 外 合成；输出保持 **dst 的分辨率**。

    feather 为高斯羽化半径（px，按 dst 分辨率算）。
    注意：羽化是双向的——mask 外原图会往 mask 内渗 feather px，
    所以 mask 必须比旧内容外扩 ≥2×feather，否则旧轮廓会渗回来。
    """
    from PIL import ImageFilter
    a = Image.open(src).convert("RGB")
    b = Image.open(dst).convert("RGB")
    if a.size != b.size:
        a = a.resize(b.size, Image.LANCZOS)  # 保住 dst 分辨率
    m = _load_mask(mask_path, b.size)
    soft = Image.fromarray((m * 255).astype(np.uint8), "L")
    if feather > 0:
        soft = soft.filter(ImageFilter.GaussianBlur(feather))
    Image.composite(b, a, soft).save(out_path)
    return out_path


if __name__ == "__main__":
    if len(sys.argv) < 4:
        raise SystemExit(__doc__)
    print(json.dumps(measure(sys.argv[1], sys.argv[2], sys.argv[3]), ensure_ascii=False))

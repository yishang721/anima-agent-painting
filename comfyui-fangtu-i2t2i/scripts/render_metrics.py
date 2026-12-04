# -*- coding: utf-8 -*-
"""渲染层像素判别器：**零模型、毫秒级**的「这张图是怎么画的」体检表。

为什么要有它（2026-10-28 实测得出）：
- WD14 / 任何 Danbooru 打标器，**词表里没有光影/质感这一维**（结构性缺失，换模型也补不上）；
- 唯一能补的模型（本地 Qwen-VL）单张要几十秒到几分钟，放进批量管线太重；
- 但「平涂赛璐璐」和「有渐变/有方向光」在**像素层面有可测的硬特征**：
    · 平涂 → 大片区域亮度完全恒定（局部方差≈0），边缘极锐
    · 渐变 → 存在连续的中间调过渡，明暗沿方向成梯度

本脚本输出 5 个可机械判读的指标 + 一个 0~100 的「渲染结构分」。
只给读数，不定优劣（判图权在项目方）。
"""
from __future__ import annotations

import os
import sys

import numpy as np
from PIL import Image


def load_gray(path, long_side=384):
    im = Image.open(path).convert("RGB")
    w, h = im.size
    s = long_side / max(w, h)
    if s < 1:
        im = im.resize((max(1, int(w * s)), max(1, int(h * s))), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32)
    g = a.mean(axis=2)
    return a, g


def _box_sum(arr, k):
    """k×k 滑动求和（滑窗累和，零 scipy 依赖）。返回与 arr 同形。"""
    pad = k // 2
    ap = np.pad(arr, pad, mode="edge")
    c = np.cumsum(np.cumsum(ap, axis=0), axis=1)
    c = np.pad(c, ((1, 0), (1, 0)), mode="constant")
    H, W = arr.shape
    return c[k:k + H, k:k + W] - c[0:H, k:k + W] - c[k:k + H, 0:W] + c[0:H, 0:W]


def local_std(g, k=5):
    """k×k 局部标准差。"""
    n = float(k * k)
    s1 = _box_sum(g, k)
    s2 = _box_sum(g * g, k)
    var = np.maximum(s2 / n - (s1 / n) ** 2, 0.0)
    return np.sqrt(var)


def render_metrics(path):
    a, g = load_gray(path)
    H, W = g.shape

    # ① 平坦区占比：局部方差极小 = 平涂大色块
    ls = local_std(g, 5)
    flat_frac = float((ls < 0.6).mean())

    # ② 中间调过渡占比：局部方差处于中间 = 有渐变阴影
    soft_frac = float(((ls >= 0.6) & (ls < 25)).mean())

    # ③ 边缘锐度：梯度幅值的顶端强度（平涂的边是「刀切」的）
    gx = np.abs(np.diff(g, axis=1))
    gy = np.abs(np.diff(g, axis=0))
    gm = np.concatenate([gx.ravel(), gy.ravel()])
    top = np.sort(gm)[-max(1, len(gm) // 100):]
    edge_sharp = float(top.mean() / max(gm.mean(), 1e-6))

    # ④ 背景带渐变度：取四边 12% 边框，统计亮度占据的分箱数
    b = max(4, int(min(H, W) * 0.12))
    band = np.concatenate([g[:b].ravel(), g[-b:].ravel(),
                           g[:, :b].ravel(), g[:, -b:].ravel()])
    hist, _ = np.histogram(band, bins=32, range=(0, 255))
    bg_levels = int((hist > len(band) * 0.002).sum())

    # ⑤ 光方向性：亮度对 (x,y) 的一阶平面拟合 R²（有方向光 → 全局明暗有梯度）
    yy, xx = np.mgrid[0:H, 0:W]
    X = np.stack([xx.ravel(), yy.ravel(), np.ones(H * W)], axis=1)
    coef, *_ = np.linalg.lstsq(X, g.ravel(), rcond=None)
    pred = X @ coef
    ss_res = float(((g.ravel() - pred) ** 2).sum())
    ss_tot = float(((g.ravel() - g.mean()) ** 2).sum())
    light_r2 = 1.0 - ss_res / max(ss_tot, 1e-6)

    # 综合渲染结构分（0~100）：过渡占比 + 背景层次 + 方向性，加权；平坦区占比为负项
    score = 100.0 * (
        0.40 * min(soft_frac / 0.35, 1.0)
        + 0.25 * min(bg_levels / 24.0, 1.0)
        + 0.20 * min(max(light_r2, 0.0) / 0.30, 1.0)
        + 0.15 * (1.0 - min(flat_frac / 0.55, 1.0))
    )
    return {
        "平坦区占比": flat_frac,
        "过渡占比": soft_frac,
        "边缘锐度": edge_sharp,
        "背景色阶": bg_levels,
        "光方向R2": light_r2,
        "渲染结构分": score,
    }


def emit_keyvalue(m):
    """产出与 Qwen 探针**同格式**的 `KEY: value` 文件，词表也一致。

    这样像素法与模型法可以喂进**同一个** `merge_dual_tag.py`（同一套映射表、同一套
    「宁缺勿造」逻辑），上游管线不用改。
    词表：background=flat/gradient/scene；shading=hard/soft/flat；
          light=even/directional；contrast=high/low；texture=flat/brush
    """
    kv = {}
    lv = m["背景色阶"]
    if lv >= 18:
        kv["BACKGROUND"] = "gradient"
    elif lv <= 14:
        kv["BACKGROUND"] = "flat"

    ff = m["平坦区占比"]
    if ff >= 0.28:
        kv["SHADING"] = "flat"
    elif ff <= 0.24:
        kv["SHADING"] = "soft"

    r2 = m["光方向R2"]
    if r2 >= 0.09:
        kv["LIGHT"] = "directional"
    elif r2 <= 0.03:
        kv["LIGHT"] = "even"

    sf = m["过渡占比"]
    if sf >= 0.58:
        kv["TEXTURE"] = "brush"
    elif sf <= 0.52:
        kv["TEXTURE"] = "flat"

    return kv


def emit_prompt(m):
    """把像素指标按**固定映射表**译成 Anima 渲染词组。

    规则与 `merge_dual_tag.py` 同源：**宁缺勿造** —— 落在中间区间的值**不写**，
    只在两档都明确时才落词。宁可少写，也不写错（写错比不写更伤画面）。
    """
    frags, notes = [], []

    lv = m["背景色阶"]
    if lv >= 18:
        frags.append("gradient background")
        notes.append(f"背景色阶 {lv} ≥18 → gradient background")
    elif lv <= 14:
        frags.append("simple background")
        notes.append(f"背景色阶 {lv} ≤14 → simple background")
    else:
        notes.append(f"背景色阶 {lv} 居中(15-17) → 不写")

    ff = m["平坦区占比"]
    if ff >= 0.28:
        frags.append("cel shading, flat shadow blocks")
        notes.append(f"平坦区 {ff*100:.1f}% ≥28% → cel shading")
    elif ff <= 0.24:
        frags.append("soft gradient shading")
        notes.append(f"平坦区 {ff*100:.1f}% ≤24% → soft gradient shading")
    else:
        notes.append(f"平坦区 {ff*100:.1f}% 居中 → 不写")

    r2 = m["光方向R2"]
    if r2 >= 0.09:
        frags.append("directional lighting, rim light")
        notes.append(f"光方向 R² {r2:.3f} ≥0.09 → directional lighting")
    elif r2 <= 0.03:
        frags.append("even flat lighting")
        notes.append(f"光方向 R² {r2:.3f} ≤0.03 → even flat lighting")
    else:
        notes.append(f"光方向 R² {r2:.3f} 居中 → 不写")

    sf = m["过渡占比"]
    if sf >= 0.58:
        frags.append("visible texture, painterly brush strokes")
        notes.append(f"过渡占比 {sf*100:.1f}% ≥58% → visible texture")
    elif sf <= 0.52:
        frags.append("clean flat color fill")
        notes.append(f"过渡占比 {sf*100:.1f}% ≤52% → clean flat color fill")
    else:
        notes.append(f"过渡占比 {sf*100:.1f}% 居中 → 不写")

    return frags, notes


def main():
    args = sys.argv[1:]
    emit = "--emit" in args
    kvout = None
    if "--kv" in args:
        i = args.index("--kv")
        kvout = args[i + 1]
        del args[i:i + 2]
    args = [a for a in args if a != "--emit"]
    if not args:
        print("用法: python render_metrics.py [--emit] [--kv <输出.txt>] <图1> <图2> ...")
        print("  --emit : 额外按固定映射表输出 Anima 渲染词组（宁缺勿造，中间值不写）")
        print("  --kv   : 把结果写成 `KEY: value` 文件（与 Qwen 探针同格式），"
              "可直接喂 merge_dual_tag.py")
        return 2
    print("%-30s %9s %9s %9s %8s %9s %9s" %
          ("图", "平坦区%", "过渡%", "边缘锐度", "背景色阶", "光方向R2", "结构分"))
    print("-" * 92)
    kv_lines = []
    for p in args:
        if not os.path.isfile(p):
            print("%-30s  [缺图]" % os.path.basename(p))
            continue
        m = render_metrics(p)
        print("%-30s %9.1f %9.1f %9.2f %8d %9.3f %9.1f" % (
            os.path.basename(p)[:30],
            m["平坦区占比"] * 100, m["过渡占比"] * 100, m["边缘锐度"],
            m["背景色阶"], m["光方向R2"], m["渲染结构分"]))
        if emit:
            frags, notes = emit_prompt(m)
            print("      └─ Anima 渲染词组: " + (", ".join(frags) if frags else "(无，宁缺勿造)"))
            for n in notes:
                print("         · " + n)
        if kvout:
            kv = emit_keyvalue(m)
            kv_lines.append("### " + os.path.basename(p))
            kv_lines += [f"{k}: {v}" for k, v in kv.items()]
            kv_lines.append("")
    if kvout:
        with open(kvout, "w", encoding="utf-8") as f:
            f.write("\n".join(kv_lines) + "\n")
        print(f"\n[已写] {kvout}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

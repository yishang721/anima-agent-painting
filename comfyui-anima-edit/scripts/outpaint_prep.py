# -*- coding: utf-8 -*-
"""扩图前置：把图贴到大画布上，生成「新增区」mask。

用法：
    python outpaint_prep.py --src a.png --outdir work --canvas 1088x1904 \
        [--anchor center|top|bottom|left|right] [--fill blur|edge|reflect|gray] [--scale 1.0]

产出：
    <outdir>/outpaint_canvas.png   大画布（原图贴在指定位置，其余按 fill 填充）
    <outdir>/outpaint_mask.png     白=新增区（要重画），黑=原图区（要保住）

要点（技能 §5）：
  * 条件图 = canvas（原图区在原位，新增区由 LLLite 置零后重画）
  * init latent = canvas → SetLatentNoiseMask(mask) 锁住原图区
  * mask 外扩 grow ≥ 2×feather，避免接缝处渗回填充色
  * fill: blur=重度模糊（默认，半径 40–48；init 里不留直线结构）/ edge=边缘拉伸（**别用**：d0.9 时会沿用那条线，接缝肉眼可见，261127 v1 就是这么来的）/ reflect=镜像 / gray=灰底（最差，仅调试用）
"""
import argparse
import pathlib

from PIL import Image


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--canvas", required=True, help="目标画布 宽x高（16 的整数倍）")
    ap.add_argument("--anchor", default="center",
                    choices=["center", "top", "bottom", "left", "right"])
    ap.add_argument("--fill", default="blur", choices=["blur", "edge", "reflect", "gray"],
                    help="画布填充：blur=重度模糊（默认，init 里不留直线结构）/ edge=边缘拉伸 / reflect=镜像 / gray=灰底")
    ap.add_argument("--blur-radius", type=int, default=48)
    ap.add_argument("--grow-mask", type=int, default=32,
                    help="白色新增区往原图里多吃 N px（消接缝色差台阶；0=不吃）")
    ap.add_argument("--scale", type=float, default=1.0, help="先把原图放大/缩小再贴")
    a = ap.parse_args()

    outdir = pathlib.Path(a.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    W, H = [int(v) for v in a.canvas.lower().split("x")]

    im = Image.open(a.src).convert("RGB")
    if a.scale != 1.0:
        im = im.resize((round(im.width * a.scale), round(im.height * a.scale)), Image.LANCZOS)
    if im.width > W or im.height > H:
        raise SystemExit(f"原图 {im.size} 大于画布 {W}x{H}：这是扩图不是缩图，请调大 --canvas")

    if a.anchor == "center":
        x = (W - im.width) // 2
        y = (H - im.height) // 2
    elif a.anchor == "top":
        x, y = (W - im.width) // 2, 0
    elif a.anchor == "bottom":
        x, y = (W - im.width) // 2, H - im.height
    elif a.anchor == "left":
        x, y = 0, (H - im.height) // 2
    else:
        x, y = W - im.width, (H - im.height) // 2

    # 画布底：blur=重度模糊（默认，消掉拉伸边这类直线结构）；edge=边缘拉伸；reflect=镜像；gray=128
    if a.fill in ("blur", "edge"):
        ratio = max(W / im.width, H / im.height)
        big = im.resize((max(W, round(im.width * ratio)), max(H, round(im.height * ratio))), Image.LANCZOS)
        bx, by = (big.width - W) // 2, (big.height - H) // 2
        canvas = big.crop((bx, by, bx + W, by + H))
        if a.fill == "blur":
            from PIL import ImageFilter
            canvas = canvas.filter(ImageFilter.GaussianBlur(a.blur_radius))
    elif a.fill == "reflect":
        canvas = Image.new("RGB", (W, H))
        tile = im
        while tile.width < W:
            tile = tile.resize((tile.width * 2, tile.height), Image.LANCZOS)
        canvas.paste(tile.crop((0, 0, W, H)), (0, 0))
    else:
        canvas = Image.new("RGB", (W, H), (128, 128, 128))

    canvas.paste(im, (x, y))

    mask = Image.new("L", (W, H), 255)      # 全白 = 全重画
    mask.paste(Image.new("L", im.size, 0), (x, y))  # 原图区 = 0

    if a.grow_mask > 0:
        import sys as _s
        import numpy as _np
        _s.path.insert(0, str(pathlib.Path(__file__).parent))
        import mask_tools
        arr = mask_tools.dilate(_np.asarray(mask) > 127, a.grow_mask)
        mask = Image.fromarray((arr * 255).astype("uint8"), "L")

    cp = outdir / "outpaint_canvas.png"
    mp = outdir / "outpaint_mask.png"
    canvas.save(cp)
    mask.save(mp)
    cover = sum(1 for p in mask.getdata() if p > 127) / (W * H) * 100
    print(f"canvas {cp} {canvas.size} anchor={a.anchor} fill={a.fill} paste_at=({x},{y})")
    print(f"mask   {mp} 新增区 {cover:.2f}%")


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
"""{{JOBNAME}} 三联判图页：每 (档 × 组) 一张 2×3 版式
  上排：原图 | 上一代基线 | 本代 @{{S0}}
  下排：本代 @{{S1}} | @{{S2}} | @{{S3}}
输出 {{OUTD}}，共 {{N_SHEET}} 张
"""
import glob
import os
from PIL import Image, ImageDraw, ImageFont

AKI = r"<DRAW_ROOT>\sd-webui-aki"
TEST = r"{{TESTDIR}}"
OUTD = os.path.join(TEST, "三联")
BASE_SRC = r"{{BASE_SRC}}"
SUFFIX = "{{SUFFIX}}"
STRENGTHS = {{STRENGTHS_PY}}
STYLES = {{STYLES_PY}}
ROWS = {{ROWS_PY}}
FONT = "<CJK_FONT>"
F22 = ImageFont.truetype(FONT, 22)
F26 = ImageFont.truetype(FONT, 26)

H, LAB, GAP, TH, COLS = 1024, 30, 10, 46, 3


def fit_h(im, h):
    r = h / im.height
    return im.resize((max(1, int(im.width * r)), h), Image.LANCZOS)


def main():
    os.makedirs(OUTD, exist_ok=True)
    made = 0
    for short in STYLES:
        for rname, orig_p, base in ROWS:
            chong = os.path.join(TEST, "重仿_5组")
            cells = [("原图", orig_p if os.path.exists(orig_p) else None)]
            b = glob.glob(os.path.join(BASE_SRC, "仿_WD14_" + base + ".*"))
            cells.append(("上一代基线", b[0] if b else None))
            for st in STRENGTHS:
                p = os.path.join(chong, f"重仿_{short}{SUFFIX}_s{int(st*10)}_{rname}.png")
                cells.append((f"{short}{SUFFIX} @{st}", p if os.path.exists(p) else None))

            pannels = []
            for head, p in cells:
                pannels.append((head, fit_h(Image.open(p).convert("RGB"), H) if p else None))
            cw = max([im.width for _, im in pannels if im] + [400])
            rows = [pannels[0:COLS], pannels[COLS:COLS * 2]]
            W = GAP + COLS * (cw + GAP)
            rows_h = [TH + LAB + H + GAP if r else 0 for r in rows]
            cv = Image.new("RGB", (W, sum(rows_h) + GAP), (24, 24, 24))
            dr = ImageDraw.Draw(cv)
            dr.text((10, 10), f"{rname} × {short}{SUFFIX}   强度标定（原图 / 基线 / 各强度）",
                    font=F26, fill=(240, 240, 240))
            y = 0
            for row in rows:
                if not row:
                    continue
                x = GAP
                for head, im in row:
                    dr.text((x + 2, y + TH + 2), head, font=F22, fill=(180, 220, 255))
                    if im:
                        cv.paste(im, (x + (cw - im.width) // 2, y + TH + LAB))
                    else:
                        dr.text((x + 8, y + TH + LAB + H // 2), "缺失", font=F22, fill=(200, 80, 80))
                    x += cw + GAP
                y += TH + LAB + H + GAP
            out = os.path.join(OUTD, f"三联_{short}{SUFFIX}_{rname}.jpg")
            cv.save(out, quality=92)
            made += 1
    print("saved", made, "张 ->", OUTD)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

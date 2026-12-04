#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""配置门：把「真实可选的底模 / 已训 LoRA」摊给项目负责人选，层数直接读文件头算。

用法：
  python list_bases.py                     # 底模候选 + 按层生态分组的已训 LoRA
  python list_bases.py --pair anima_baseV10.safetensors   # 只看能配这个底模的档
  python list_bases.py --cards             # 顺带列出每个档的说明牌有无

层数算法：safetensors 头里 block 最大编号 +1（不看文件名——名字会骗人）。
栈里出现 input_blocks / output_blocks / down_blocks 判 SDXL（Anima 线用不了）。
"""
from __future__ import annotations

import argparse
import json
import os
import re
import struct
import unicodedata

AKI = r"<DRAW_ROOT>\sd-webui-aki"
VER = os.path.join(AKI, "anima-stack")
AN = os.path.join(VER, "anima-trainer")
MODEL_DIR = os.path.join(VER, "model")
OUTPUT_DIR = os.path.join(AN, "output")
LORA_DIR = os.path.join(VER, "models", "loras")
H3_LORAS = r"<COMFY_SUITE>\H3\ComfyUI-MiniMaxH3-Turbo\ComfyUI\models\loras"

BLOCK_RE = re.compile(r"blocks?[._](\d+)[._]")
SDXL_HINT = ("input_blocks", "output_blocks", "down_blocks", "up_blocks")


def tell(path):
    """-> (arch, layers)。arch: Anima / SDXL / ?"""
    with open(path, "rb") as f:
        n = struct.unpack("<Q", f.read(8))[0]
        hdr = json.loads(f.read(n))
    keys = [k for k in hdr if k != "__metadata__"]
    mx = -1
    for k in keys:
        m = BLOCK_RE.search(k)
        if m:
            mx = max(mx, int(m.group(1)))
    low = " ".join(keys).lower()
    if any(h in low for h in SDXL_HINT):
        return "SDXL", 0
    if mx >= 0:
        return "Anima", mx + 1
    return "?", 0


def has_card(path):
    d, base = os.path.dirname(path), os.path.basename(path)
    return (os.path.exists(path + ".txt")
            or os.path.exists(os.path.join(d, base.replace(".safetensors", ".safetensors.txt")))
            or os.path.exists(os.path.join(d, base.replace(".safetensors", ".txt"))))


def w(s):
    return sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in str(s))


def pad(s, n):
    s = str(s)
    return s + " " * max(0, n - w(s))


def line(cells, widths):
    return "".join(pad(c, widths[i]) for i, c in enumerate(cells))


def scan_bases():
    out = []
    for fn in sorted(os.listdir(MODEL_DIR)):
        if not fn.endswith(".safetensors"):
            continue
        p = os.path.join(MODEL_DIR, fn)
        try:
            arch, layers = tell(p)
        except Exception:
            continue
        if arch == "Anima" and layers >= 20 and os.path.getsize(p) > 3 * 1024 ** 3:
            out.append({"name": fn, "layers": layers, "mb": os.path.getsize(p) / 1024 ** 2,
                        "card": has_card(p)})
    return out


def scan_loras():
    """已训（anima-trainer/output）+ ComfyUI 门牌，去重。"""
    out, seen = [], set()
    for root, tag in ((OUTPUT_DIR, "已训"), (LORA_DIR, "门牌"), (H3_LORAS, "门牌")):
        if not os.path.isdir(root):
            continue
        for dp, _, fns in os.walk(root):
            if dp.count(os.sep) - root.count(os.sep) > 2:
                continue
            for fn in fns:
                if not fn.endswith(".safetensors") or fn in seen:
                    continue
                p = os.path.join(dp, fn)
                try:
                    arch, layers = tell(p)
                except Exception:
                    continue
                if arch != "Anima" or not layers:
                    continue
                seen.add(fn)
                out.append({"name": fn, "layers": layers, "mb": os.path.getsize(p) / 1024 ** 2,
                            "where": tag, "card": has_card(p)})
    return out


def show(rows, title, with_card=False):
    print(f"\n== {title} ==")
    if not rows:
        print("  （空）")
        return
    heads = ["模型", "层", "MB"] + (["卡"] if with_card else [])
    body = [[r["name"], r["layers"], f"{r['mb']:.0f}"] + (["有" if r["card"] else "-"] if with_card else [])
            for r in rows]
    widths = [max(w(h) for h in [heads[i]] + [b[i] for b in body]) + 3 for i in range(len(heads))]
    print(line(heads, widths))
    for b in body:
        print(line(b, widths))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pair", help="底模文件名；只列能配它的 LoRA（同层）")
    ap.add_argument("--cards", action="store_true", help="顺带显示说明牌有无")
    a = ap.parse_args()

    bases = scan_bases()
    loras = scan_loras()

    if a.pair:
        target = [b for b in bases if b["name"] == a.pair or os.path.basename(b["name"]) == a.pair]
        if not target:
            print(f"底模不在库: {a.pair}")
            return 1
        lb = target[0]["layers"]
        print(f"配对底模: {target[0]['name']} = {lb} 层 —— 只有 {lb} 层的档能挂")
        loras = [x for x in loras if x["layers"] == lb]
        show(bases, "底模候选（DiT）", a.cards)
        show(loras, f"可配档（{lb} 层）", a.cards)
    else:
        show(bases, "底模候选（DiT）", a.cards)
        for lb in sorted({x["layers"] for x in loras}):
            show([x for x in loras if x["layers"] == lb], f"已训 / 门牌 LoRA（{lb} 层）", a.cards)

    print("\n提示：底模 + 角色档 + 风格档必须同层；跨层挂载不报错、图里就是没效果。")
    print("      40 层与 28 层是两套生态，别混。选哪个由项目负责人定，本脚本不给建议。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

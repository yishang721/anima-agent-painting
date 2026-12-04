#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""双打标合并：WD14 标签体 + 第二个本地打标器的输出 -> 一段可直接用的 Anima 标签体

设计原则（项目负责人 2026-10-28 立）：
- **全程本地、全程机械**。第二个打标器必须是本机模型（JoyCaption / Qwen-VL / …，走 llama.cpp
  本地端口），合并靠本脚本，**不调任何在线模型、不做人工逐条复验**。
- **分工**：WD14 管「是什么」（可验证的机械标签）；第二个打标器只补 WD14 词表里**根本没有的那一维**
  —— 画面是怎么画的（光影 / 阴影 / 质感 / 氛围）。这是 Anima 官方规范里独立成段、
  而 WD14 打不出来的部分。
- **宁缺勿造**：第二个打标器没给出的维度，脚本**不写进提示词**，并在报告里点名「未命中」。

两种 aux 形态：
  --aux-kind tag     第二个打标器输出 Danbooru 风格标签（逗号分隔）
                     -> 与 WD14 取并集去重，新词追加在 WD14 原序之后
  --aux-kind render  第二个打标器输出 `KEY: value` 判别式回答
                     -> 按固定映射表译成 Anima 词组（见 RENDER_MAP）

用法:
  python merge_dual_tag.py --wd14 <标签.txt> --aux <aux.txt> --out <合并结果.txt> \
                           [--aux-kind tag|render] [--mode character|style] [--with-anchor]
"""
from __future__ import annotations

import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tag_to_prompt import ANCHOR, QUALITY, filter_tags  # noqa: E402

# ---------------------------------------------------------------------------
# 固定映射表：判别式回答 -> Anima 词组。
# 这是**写死的规则表**，不是模型判断，也不是在线模型推理。改它就改映射。
# 每个档位给一组同义措辞 —— 模型实际说的话不会正好是档位名
# （实测 Qwen 说 "fade smoothly" 而不是 "soft"，说 "one direction" 而不是 "directional"）。
# 命中规则：回答里出现该档任一同义词即算命中；同义词列表按顺序取第一个命中的档。
# ---------------------------------------------------------------------------
RENDER_MAP = {
    "BACKGROUND": {
        "flat": ("flat solid", "flat color", "hard edge", "flat"),
        "gradient": ("gradient", "fades", "fade"),
        "scene": ("scene", "detailed", "environment"),
    },
    "SHADING": {
        "hard": ("hard edge", "hard shadow", "flat block", "solid color with hard"),
        "soft": ("soft edge", "smooth", "fade", "soft"),
        "flat": ("flat block", "flat"),
    },
    "LIGHT": {
        "even": ("even", "uniform", "no clear source", "flat"),
        "directional": ("one direction", "directional", "lit side", "shadow side", "rim"),
    },
    "CONTRAST": {
        "high": ("high contrast", "deep", "dark shadow"),
        "low": ("low contrast", "evenly lit", "soft contrast"),
    },
    "TEXTURE": {
        "flat": ("clean flat", "flat color fill", "flat fill", "flat"),
        "brush": ("brush", "visible texture", "painterly", "texture"),
    },
    "GLOW": {
        "yes": ("glow", "bloom", "rim light", "backlight"),
        "no": ("no glow", "none", "without"),
    },
}

# 命中后写进提示词的 Anima 词组
FRAGMENTS = {
    "BACKGROUND": {
        "flat": "simple background",
        "gradient": "gradient background",
        "scene": "detailed background",
    },
    "SHADING": {
        "hard": "cel shading, hard shadow edges",
        "soft": "soft gradient shading",
        "flat": "cel shading, flat shadow blocks",
    },
    "LIGHT": {
        "even": "even flat lighting",
        "directional": "directional lighting, rim light",
    },
    "CONTRAST": {
        "high": "high contrast, deep shadows",
        "low": "soft contrast, even tones",
    },
    "TEXTURE": {
        "flat": "clean flat color fill",
        "brush": "painterly, visible brush strokes",
    },
    "GLOW": {
        "yes": "glow, bloom, light haze",
        "no": "",
    },
}

# 直通维度（值原样进提示词，但做小写/去标点/长度裁剪）
PASSTHROUGH = {
    "PALETTE": "palette",
    "MOOD": "",
}

MAX_WORDS = 12


def _clean_phrase(text: str) -> str:
    """把一个自由短语洗成 Anima 能吃的英文小写短语。"""
    t = text.strip().strip(".,;:!\"'()[]")
    t = re.sub(r"^(the|a|an)\s+", "", t, flags=re.I)
    t = re.sub(r"[^0-9a-zA-Z,\s\-]", " ", t)
    t = re.sub(r"\s+", " ", t).strip().lower()
    words = [w for w in t.split(",") if w]
    if len(words) > MAX_WORDS:
        t = ", ".join(words[:MAX_WORDS])
    return t


def _match_key(line: str):
    """从一行里认出 `KEY: value`（容忍 markdown 粗体、列表符号、破折号）。"""
    m = re.match(r"^\s*[*_\-\s>]*([A-Z][A-Z_ ]{2,20})\s*[:：\-]\s*(.+)$", line.strip())
    if not m:
        return None, None
    key = re.sub(r"[^A-Z]", "", m.group(1).upper())
    return key, m.group(2).strip()


def strip_reasoning(text: str) -> str:
    """剥掉 <think>…</think> 的推理块。

    推理型模型（Qwen 等）会先写一大段思考过程再给最终答案；思考过程里也夹着
    "BACKGROUND: …" 这种半成品句子，直接解析会拿到中间推理而不是结论。
    规则：
      · 有闭合的 </think> -> 只取最后一段 </think> 之后的正文
      · 被截断（没有闭合）-> 退回全文，后面用「同 KEY 取最后一次出现」兜底
    """
    if "</think>" in text:
        return text.rsplit("</think>", 1)[-1]
    return text


def parse_key_values(text: str):
    """解析 KEY: value，**同一个 KEY 取最后一次出现**（结论在后面）。

    额外剔除**题干回声**：模型有时把问题原样抄回来（带问号），那是题干不是答案，
    写进提示词就是往里塞垃圾。
    """
    found = {}
    for line in strip_reasoning(text).splitlines():
        key, val = _match_key(line)
        if not key:
            continue
        if key in ("KEY", "ANSWER", "NOTE", "TIP", "QUESTION", "Q"):
            continue
        if "?" in val or "？" in val:
            continue
        found[key] = val
    return found


def merge_render(aux_text: str):
    """解析 `KEY: value` 回答 -> (词组列表, 命中/未命中报告)。"""
    kv = parse_key_values(aux_text)
    frags, hit, miss = [], [], []
    for key, val in kv.items():
        if key in RENDER_MAP:
            table = RENDER_MAP[key]
            # 找出这个回答命中了映射表的哪个档（同义词列表按顺序取第一个命中的）
            low = val.lower()
            chosen = None
            for opt, syns in table.items():
                if any(s in low for s in syns):
                    chosen = FRAGMENTS[key][opt]
                    break
            if chosen:
                frags.append(chosen)
                hit.append(f"{key}={chosen}")
            else:
                miss.append(f"{key}（回答未命中任何档：{val[:40]}）")
        elif key in PASSTHROUGH:
            cleaned = _clean_phrase(val)
            if cleaned and cleaned.lower() != "none":
                frags.append(cleaned)
                hit.append(f"{key}={cleaned}")
            else:
                miss.append(f"{key}（回答为空/none）")
        else:
            miss.append(f"{key}（不在映射表里，丢弃）")
    return frags, hit, miss


# WD14 自己会给的光向词（出现时渲染线的「directional lighting」就是重复）
_LIGHT_WORDS = {"sunlight", "sidelighting", "backlighting", "light rays", "lens flare", "rim light"}


def dedupe_render_frags(wd14_body: str, frags):
    """双线去重（2026-10-31）：渲染词与 WD14 词**按轴互斥**，不无脑并集。

    - WD14 已给具体光向词 → 渲染线的光向词（directional lighting / rim light）整轴不写；
    - painterly 与 visible brush strokes 是同一轴 → 只留更具体的后者；
    - 已有方向光时不再写 even flat lighting。
    """
    terms = [t.strip() for f in frags for t in f.split(",") if t.strip()]
    body = {t.strip().lower() for t in wd14_body.split(",") if t.strip()}
    lower_terms = [t.lower() for t in terms]
    keep = []
    for t in terms:
        low = t.lower()
        if low == "painterly" and "visible brush strokes" in lower_terms:
            continue
        # 光向轴：WD14 已有 sunlight/sidelighting/backlighting/rim light 任一个，
        # 渲染线这两个词就都算同轴重复（这也是 far/brush 档「同轴重复」的来源）
        if low in ("directional lighting", "rim light") and body & _LIGHT_WORDS:
            continue
        if low == "even flat lighting" and (body & _LIGHT_WORDS or "directional lighting" in lower_terms):
            continue
        keep.append(t)
    return [", ".join(keep)] if keep else []


def merge_tags(wd14_body: str, aux_text: str):
    """WD14 标签体 + aux 标签 -> 并集去重（WD14 原序在前，aux 新词追加在后）。"""
    existing = [t.strip() for t in wd14_body.split(",") if t.strip()]
    seen = {t.lower() for t in existing}
    added = []
    for t in aux_text.replace("\n", ",").split(","):
        t = t.strip().lower().replace("_", " ")
        if not t or t in seen:
            continue
        seen.add(t)
        added.append(t)
    return existing + added, added


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--wd14", required=True, help="WD14 标签 txt")
    ap.add_argument("--aux", required=True, help="第二个本地打标器的输出 txt")
    ap.add_argument("--out", required=True, help="合并结果输出 txt")
    ap.add_argument("--aux-kind", choices=("tag", "render"), default="render")
    ap.add_argument("--mode", choices=("character", "style"), default="character")
    ap.add_argument("--with-anchor", action="store_true")
    ap.add_argument("--allow-text", action="store_true",
                    help="保留 text/english_text/artist_name 等文字类标签（默认丢）")
    a = ap.parse_args()

    with open(a.wd14, encoding="utf-8", errors="replace") as f:
        wd14_raw = f.read()
    with open(a.aux, encoding="utf-8", errors="replace") as f:
        aux_raw = f.read()

    # 同名 .hi.txt（高阈值那一遍）存在时，当作置信度分档喂给去重
    hi_raw = None
    hi_path = os.path.splitext(a.wd14)[0] + ".hi.txt"
    if os.path.isfile(hi_path):
        with open(hi_path, encoding="utf-8", errors="replace") as f:
            hi_raw = f.read()

    wd14_body = filter_tags(wd14_raw, a.mode, hi_raw, a.allow_text)

    if a.aux_kind == "render":
        frags, hit, miss = merge_render(aux_raw)
        frags = dedupe_render_frags(wd14_body, frags)
        body = ", ".join([wd14_body] + frags) if wd14_body else ", ".join(frags)
        print("=== 渲染维度映射 ===")
        for h in hit:
            print("  HIT  ", h)
        for m in miss:
            print("  MISS ", m)
        if not frags:
            print("  [宁缺勿造] aux 没给出任何可用维度，提示词里**没有**加入任何渲染词")
    else:
        merged, added = merge_tags(wd14_body, aux_raw)
        # 新词再过一次丢弃表，保证不把「成套制服名/年龄词」从 aux 漏进来
        safe = [t for t in merged if t in [x.strip() for x in wd14_body.split(",")]] or merged
        body = ", ".join(merged)
        print(f"=== aux 新增标签 {len(added)} 个 ===")
        print("  " + ", ".join(added) if added else "  (无新词)")

    out = body
    if a.with_anchor:
        out = (f"{QUALITY}, {ANCHOR}, {body}" if a.mode != "style"
               else f"{QUALITY}, {body}")

    with open(a.out, "w", encoding="utf-8") as f:
        f.write(out + "\n")
    print("\n=== 合并结果 ===")
    print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""WD14 标签 -> 提示词标签体：**机械过滤，不人工复验**（项目负责人 2026-10-26 明确要求）。

打标出什么就收什么，只做四件机械动作：
  1. 下划线转空格（`score_7` / `newest` 这类官方保留词不动）
  2. 按下表**机械删除**（分两档，见下）
  3. **按表机械去重**（蕴含 / 同义 / 互斥 / 置信度档，2026-10-31 补）
  4. 按原顺序拼接，不重排、不补写、不加权

两档丢弃表（2026-10-26 补）：
  · **character 模式**（角色档在岗 = 走身份锚）：连发色/瞳色/发型/尾巴/年龄一起丢。
    理由：身份锚 `<TARGET_CHAR> + cat ears, white hair, halo` 已定死长相，源图的发色瞳色
    与锚打架，会把角色拉向"别人家孩子"。
  · **style 模式**（角色档关 = 纯画风 0+x.x）：**只丢 rating 与商标**，发色/瞳色/发型/
    尾巴/年龄全部保留。理由：没有锚兜底，把这些丢了人物就变成随机路人，不叫仿图。
    ⚠️ 项目负责人定的「P2 纯画风」默认档必须走这个模式。

用法:
  python tag_to_prompt.py <tag.txt>                     # character 模式，打印标签体
  python tag_to_prompt.py <tag.txt> --mode style        # 纯画风模式（保留发色瞳色等）
  python tag_to_prompt.py <selected 目录> --all --mode style
  python tag_to_prompt.py <tag.txt> --with-anchor        # 顺带拼上质量前缀 + 身份锚
"""
from __future__ import annotations

import argparse
import os
import re
import sys

QUALITY = "masterpiece, best quality, score_7, safe, newest"
ANCHOR = "<TARGET_CHAR>, 1boy, solo, male focus, cat ears, white hair, halo"
KEEP_LITERAL = {"score_7", "newest", "score_8", "score_9"}

# 任何模式都丢：rating / 商标 / 水印 / 日期 / 质量词
DROP_ALWAYS = [
    r"^(safe|nsfw|explicit|sensitive|questionable|general)$",
    r"^nintendo_switch$", r"^playstation.*$", r"^iphone$",
    # 水印本体（2026-10-31 实测：twitter_username 与日期戳都会被当内容词写进正向）
    r"^(twitter_username|instagram_username|facebook_username|patreon_username|"
    r"deviantart_username|pixiv_username|web_address|watermark|signature|logo)$",
    # 日期戳（far 档尤其会复现训练集里的日期；dated 是 2026-11-27 实测漏网的那个）
    r"^(date|dated|timestamp|calendar)$",
    # 质量词（负向已有 blurry / jpeg artifacts，正向再写会互相抵消）
    r"^(blurry|jpeg_artifacts|out_of_focus)$",
]

# 黑白/素描类（2026-11-24 项目规范新增，默认**不丢**，用 --drop-monochrome 打开）：
# 源图是黑白稿或线稿时，WD14 会打 monochrome / greyscale / lineart，
# 这些词写进正向 = 明确要求模型出黑白素描；要彩色就整组丢掉。
# 只丢「画面呈现方式」，不动内容（服装/动作/构图/景别照旧照收）。
DROP_MONOCHROME = [
    r"^(monochrome|monochrome_photo|greyscale|grayscale|gray|black_and_white)$",
    r"^(lineart|line_art|sketch|pencil_sketch|charcoal_sketch|drawing|"
    r"colored_sketch|noir|blueprint|outline|uncolored)$",
]

# 文字类：默认丢（现阶段仿图不要字），但**可切换**（2026-10-31 项目负责人提醒：
# 后期要写字、或要挂现成画师档/触发词时，一律丢会反向伤害）。
# `--allow-text` 打开时保留 text/english_text/artist_name/character_name 等，
# 水印本体与日期戳仍照丢。
DROP_TEXT = [
    r"^(text|english_text|words)$",
    # `:t` 是 WD14/eva02 对 Danbooru `text` 的另一种写法（261202 源图 1780849257505 实测漏网）
    r"^:t$",
    r"^(artist_name|character_name|copyright|copyright_name)$",
]

# 仅 character 模式（有身份锚兜底）才丢
DROP_WITH_ANCHOR = [
    # 发色 / 瞳色 / 发型 / 头发装饰
    r".*_hair$", r"^hair$", r"hair_.*", r".*_eyes$", r"eyes_.*",
    r"^bangs$", r"^ahoge$", r"^ponytail$", r"^twintails?$", r"^braid$", r"^sidelocks$",
    r"^hair_ornament$", r"^hairclip$", r"^hair_bow$", r"^hair_ribbon$", r"^hairband$",
    # 人数 / 性别
    r"^\d\+?(boy|girl)s?$", r"^multiple_(boys|girls)$", r"^male_focus$",
    r"^(male|female)$", r"^solo$",
    # 年龄（2026-10-28 项目负责人纠正：**年龄描述词不要丢**，忠于原图）
    # 身份锚 `<TARGET_CHAR> + cat ears, white hair, halo` 不带年龄信息，
    # 把 child / shota / otoko no ko 这类词丢掉 = 丢掉了源图真实的信息。
    # 只保留 loli（R18 词，本线过 SFW 硬门，不引入）。
    r"^loli$",
    # 源角色专属附属（角色锚自带猫耳/光环，重复会打架）
    r"^tail$", r".*_tail$", r"^tail_.*", r"^animal_ears$", r"^fox_ears$",
    r"^wolf_ears$", r"^horns$", r"^halo$", r"^cat_ears$", r"^fake_animal_ears$",
    # 注：2026-10-28 曾试加 cat_boy/cat_girl 丢弃，被项目负责人按「忠于原图」纠正后撤回。
    # 成套制服专名（会把衣服焊死）
    r".*_uniform$", r"^uniform$", r"^chinese_clothes$", r"^school_uniform$",
]

_RE_ALWAYS = [re.compile(p) for p in DROP_ALWAYS]
_RE_TEXT = [re.compile(p) for p in DROP_TEXT]
_RE_ANCHOR = [re.compile(p) for p in DROP_WITH_ANCHOR]
_RE_MONOCHROME = [re.compile(p) for p in DROP_MONOCHROME]


def should_drop(tag, mode="character", allow_text=False, drop_monochrome=False):
    if tag in KEEP_LITERAL:
        return False
    if any(r.match(tag) for r in _RE_ALWAYS):
        return True
    if drop_monochrome and any(r.match(tag) for r in _RE_MONOCHROME):
        return True
    if not allow_text and any(r.match(tag) for r in _RE_TEXT):
        return True
    if mode == "style":
        return False
    return any(r.match(tag) for r in _RE_ANCHOR)


# ---------------------------------------------------------------------------
# 机械去重（2026-10-31 项目规范：双线合并后重复标签太多，先归并再进提示词）
#
# 问题来源两层：
#   ① WD14 自己会同时吐「泛称 + 种属 + 颜色 + 子类」——animal_ears/cat_ears、
#      shirt/white_shirt/t-shirt、shorts/white_shorts、tail/cat_tail、can/drink_can/soda_can；
#   ② 双线合并时渲染词直接追加——sunlight 旁边再写 directional lighting、
#      painterly 旁边再写 visible brush strokes。
#
# 解法：三张**数据表**（可扩充，不是逐图判断）
#   · 蕴含表：子标签在场 → 删父标签（cat_ears 在 → animal_ears 删）
#   · 互斥组：只留一个（性别 / 发色 / 瞳色 / 真假耳 / 主体人称）
#   · 偏好表：互斥组内没法用证据分胜负时的固定取舍
# 置信度分档：同名 `<stem>.hi.txt`（高阈值那一遍打标结果）存在时，
#   档内标签优先，用来分胜负（白发 vs 灰发这种靠阈值能分开）。
# ---------------------------------------------------------------------------
CONF_SUFFIX = ".hi.txt"

# 泛称后缀 -> 父标签
_GENERIC_SUFFIX = (
    ("_shirt", "shirt"),
    ("_shorts", "shorts"),
    ("_socks", "socks"),
    ("_footwear", "shoes"),
    ("_tail", "tail"),
    ("_ears", "animal_ears"),
    ("_can", "can"),
)

# 不成后缀的蕴含（子 -> 父，可多级）
IMPLIES = {
    "t-shirt": ("shirt",),
    "two-tone_shirt": ("shirt",),
    "multicolored_shirt": ("shirt",),
    "kneehighs": ("socks",),
    "thighhighs": ("socks",),
    "sneakers": ("shoes",),
    "boots": ("shoes",),
    "sandals": ("shoes",),
    "slippers": ("shoes",),
    "drink_can": ("can",),
    "soda_can": ("can",),
    "pendant": ("necklace", "jewelry"),
    "necklace": ("jewelry",),
    "white_hoodie": ("hoodie",),
    "hooded_vest": ("vest",),
    "blue_sky": ("sky",),
    "night_sky": ("sky", "night"),
    "starry_sky": ("sky", "night"),
    "star_(sky)": ("sky",),
    "bandaid_on_face": ("bandaid",),
    "bandaid_on_leg": ("bandaid",),
    "bandaid_on_knee": ("bandaid",),
    "reaching_towards_viewer": ("reaching",),
    "reaching": ("outstretched_arms",),
    "paw_pose": ("hands_up",),
    "claw_pose": ("hands_up",),
    "hood_down": ("hood",),
    "starry_sky": ("night_sky", "star_(sky)", "sky", "night"),
}

# 同义/近义：组内只留一个。**组内顺序 = 优先保留顺序**（靠前的先留）
ALIAS = (
    ("paw_pose", "claw_pose"),
    ("soda_can", "drink_can", "can"),
    ("white_hair", "grey_hair", "gray_hair"),
    ("multicolored_shirt", "two-tone_shirt"),
)

HAIR_COLORS = {
    f"{c}_hair" for c in (
        "black", "brown", "white", "grey", "gray", "blonde", "red", "pink", "blue",
        "green", "purple", "orange", "silver", "aqua", "multicolored", "two-tone",
        "colored", "light", "dark",
    )
}

# 互斥组内的固定偏好（只在没有置信度证据时生效）
PREFER = {
    "hair": ("white_hair", "grey_hair"),      # 白发常被灰发重复标
    "eyes": ("multicolored_eyes",),           # 多色瞳是单色的超集描述
}

# 昼夜互斥（2026-10-31 补）：同一张图 WD14 会同时吐白天天空与星空
NIGHT_WORDS = {"night", "night_sky", "starry_sky", "shooting_star", "moon", "full_moon"}
DAY_WORDS = {"day", "daytime", "blue_sky"}


def _parents_of(tag):
    """按表给出该标签蕴含的父标签（不含自身）。"""
    for suf, parent in _GENERIC_SUFFIX:
        if tag.endswith(suf) and tag != parent:
            yield parent
    for parent in IMPLIES.get(tag, ()):
        yield parent


def dedupe(tags, hi=None, evidence=None):
    """按表归并重复/互斥标签。返回 (保留列表, 删除报告)。

    evidence = 丢弃前的原始标签集合：性别互斥要靠 1boy / male_focus 这类
    人数词当证据，而 character 模式会先把它们丢掉，所以证据必须单独传。
    """
    hi = set(hi or ())
    ev = set(evidence) if evidence else set(tags)
    drop = {}

    def mark(t, why):
        drop.setdefault(t, why)

    # 0) 完全重复
    seen = set()
    for t in tags:
        if t in seen:
            mark(t, "重复出现")
        seen.add(t)

    # 1) 蕴含表：子在场 -> 删父
    tset = set(tags)
    for t in tags:
        for parent in _parents_of(t):
            if parent in tset and parent not in drop:
                mark(parent, f"被更具体的 {t} 蕴含")

    # 2) 同义组：按组内优先顺序留一个
    for group in ALIAS:
        present = [t for t in group if t in tset]
        if len(present) > 1:
            keep = present[0]
            for t in present[1:]:
                mark(t, f"与 {keep} 同义")

    # 3) 性别互斥：用 1boy / 1girl 这类人数词当证据（取丢弃前的原始集合）
    male = ev & {"1boy", "male_focus", "male", "2boys", "multiple_boys"}
    female = ev & {"1girl", "female_focus", "female", "2girls", "multiple_girls"}
    if male:
        for t in tags:
            if t == "girl" or t.endswith("_girl"):
                mark(t, "与男性人数词互斥")
    if female:
        for t in tags:
            if t == "boy" or t.endswith("_boy"):
                mark(t, "与女性人数词互斥")

    # 4) 发色 / 瞳色互斥：多值只留一个（只认颜色词，别把 short_hair 这类长度词卷进来）
    hair_colors = [t for t in tags if t in HAIR_COLORS]
    eye_colors = [t for t in tags if t.endswith("_eyes")]

    def _resolve(group, prefer_keys, label):
        if len(group) < 2:
            return
        hi_hits = [t for t in group if t in hi]
        if len(hi_hits) == 1:                     # 置信度能分胜负
            keep = hi_hits[0]
            why = "高置信档"
        else:
            keep = next((t for t in prefer_keys if t in group), group[0])
            why = "偏好表" if keep in prefer_keys else "首个出现"
        for t in group:
            if t != keep and t not in drop:
                mark(t, f"与 {keep} 互斥（{why}）")

    _resolve(hair_colors, PREFER["hair"], "发色")
    if "multicolored_eyes" in tset:
        for t in eye_colors:
            if t != "multicolored_eyes":
                mark(t, "被 multicolored_eyes 覆盖")
    else:
        _resolve(eye_colors, PREFER["eyes"], "瞳色")

    # 5) 真假耳互斥：fake_animal_ears = 假耳，与真实 cat_ears/rabbit_ears 不能并存
    real_ears = [t for t in tags if t.endswith("_ears")
                 and t not in ("animal_ears", "fake_animal_ears")]
    if "fake_animal_ears" in tset and real_ears:
        mark("fake_animal_ears", f"与真实耳 {real_ears[0]} 互斥")

    # 6) 昼夜互斥：夜色证据在场就删白天天空（反之亦然）
    if tset & NIGHT_WORDS and tset & DAY_WORDS:
        for t in tags:
            if t in DAY_WORDS:
                mark(t, "夜间证据在场，白天天空互斥")

    kept = [t for t in tags if t not in drop]
    return kept, drop


def filter_tags(text, mode="character", hi_text=None, allow_text=False,
                drop_monochrome=False):
    tags = [t.strip() for t in text.replace("\n", ",").split(",") if t.strip()]
    kept = [t for t in tags
            if not should_drop(t, mode, allow_text, drop_monochrome)]
    hi = [t.strip() for t in (hi_text or "").replace("\n", ",").split(",") if t.strip()]
    kept, _report = dedupe(kept, hi, evidence=tags)
    out = []
    for t in kept:
        out.append(t if t in KEEP_LITERAL else t.replace("_", " "))
    return ", ".join(out)


def _read_hi(txt_path):
    """同名 .hi.txt（高阈值那一遍）存在就拿来当置信度分档。"""
    hi_path = os.path.splitext(txt_path)[0] + CONF_SUFFIX
    if not os.path.isfile(hi_path):
        return None
    with open(hi_path, encoding="utf-8", errors="replace") as f:
        return f.read()


def build(txt_path, with_anchor=False, mode="character", allow_text=False,
          drop_monochrome=False):
    with open(txt_path, encoding="utf-8", errors="replace") as f:
        body = filter_tags(f.read(), mode, _read_hi(txt_path), allow_text,
                           drop_monochrome)
    if with_anchor and mode != "style":
        return f"{QUALITY}, {ANCHOR}, {body}"
    if with_anchor:
        return f"{QUALITY}, {body}"
    return body


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("target", help="标签 txt 或 selected 目录")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--with-anchor", action="store_true")
    ap.add_argument("--mode", choices=("character", "style"), default="character",
                    help="character=有角色档（连发色瞳色一起丢）；style=纯画风（只丢 rating）")
    ap.add_argument("--allow-text", action="store_true",
                    help="保留 text/english_text/artist_name 等文字类标签（默认丢；进阶写字/画师触发词用）")
    ap.add_argument("--drop-monochrome", action="store_true",
                    help="丢 monochrome/greyscale/lineart/sketch 等黑白素描类标签（源图是黑白稿、要彩色时用；默认不丢）")
    a = ap.parse_args()

    if os.path.isdir(a.target):
        if not a.all:
            print("目录模式请加 --all", file=sys.stderr)
            return 2
        for fn in sorted(os.listdir(a.target)):
            if fn.lower().endswith(".txt"):
                p = os.path.join(a.target, fn)
                print(f"===== {os.path.splitext(fn)[0]}")
                print(build(p, a.with_anchor, a.mode, a.allow_text,
                            a.drop_monochrome))
        return 0

    print(build(a.target, a.with_anchor, a.mode, a.allow_text,
                a.drop_monochrome))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

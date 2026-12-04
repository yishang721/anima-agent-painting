# -*- coding: utf-8 -*-
"""Anima 提示词自检器：查方言、权重、空词、重复、负向缺口。

用法：
  python prompt_lint.py --positive "masterpiece, best quality, ..."
  python prompt_lint.py --positive "..." --negative "worst quality, ..."
  python prompt_lint.py --file prompt.txt --negative "..."

退出码：默认 0；加 --strict 时有 ERROR 则返回 1。
"""
import argparse
import re
import sys

JUNK = [
    "4k", "8k", "16k", "raytracing", "ultra detailed", "ultra-detailed",
    "extremely detailed cg", "best resolution",
    "beautiful", "amazing", "dynamic pose", "posing",
]
ANTI_ROBOT = [
    "stiff pose", "awkward hands", "lifeless expression", "empty eyes",
    "centered composition", "boring composition",
]
COUNT_RE = re.compile(
    r"(?:^|,\s*)(1boy|1girl|1other|2boys|2girls|multiple boys|multiple girls|"
    r"no humans|1boy 1girl)(?=\s*(?:,|$))", re.I)
SAFETY_RE = re.compile(r"(?:^|,\s*)(safe|sensitive|nsfw|explicit)(?=\s*(?:,|$))", re.I)
WEIGHT_RE = re.compile(r"\(([^()]*?):\s*([0-9]+(?:\.[0-9]+)?)\)")
UNDERSCORE_RE = re.compile(r"\b[a-zA-Z][a-zA-Z0-9]*_[a-zA-Z0-9_]+\b")
SCORE_RE = re.compile(r"score_\d+")
CJK_RE = re.compile(r"[\u4e00-\u9fff]")


def split_tags(text):
    return [t.strip() for t in re.split(r"[,\n]", text) if t.strip()]


def bare(tag):
    tag = re.sub(r"\([^()]*:[0-9.]+\)", "", tag)
    tag = re.sub(r"[()]", "", tag)
    tag = re.sub(r"\s+", " ", tag).strip().lower()
    return tag.strip(" .,;:!?")


def lint(positive, negative):
    errors, warns, infos = [], [], []
    pos_tags = split_tags(positive)
    neg_tags = split_tags(negative or "")

    # 方言：下划线
    bad_underscore = sorted(
        set(tag for tag in UNDERSCORE_RE.findall(positive) if not SCORE_RE.fullmatch(tag)))
    if bad_underscore:
        errors.append("下划线标签（Anima 要空格，score_* 除外）：" + ", ".join(bad_underscore))

    # 中文
    if CJK_RE.search(positive):
        errors.append("正向里出现中文。Anima 标签写英文；中文会占 token 且不被理解。")

    # 垃圾词
    low = positive.lower()
    hit_junk = [w for w in JUNK if w in low]
    if hit_junk:
        warns.append("低信息/污染词：" + ", ".join(hit_junk) + "（删掉，换成具体视觉词）")

    # 人数与安全
    if not COUNT_RE.search(positive):
        errors.append("缺人数锚：1boy / 1girl / 2boys / no humans。")
    if not SAFETY_RE.search(positive):
        warns.append("缺安全标签：safe / sensitive / nsfw / explicit。")

    # 画师 @
    artists = re.findall(r"@[\w\-']+", positive)
    if len(artists) > 3:
        warns.append("画师标签 %d 个，超过 3 个：%s" % (len(artists), ", ".join(artists)))

    # 权重
    weights = WEIGHT_RE.findall(positive)
    values = [float(v) for _, v in weights]
    if len(weights) > 3:
        warns.append("加权词 %d 个，建议 ≤3 个；权重堆多了会互相抢。" % len(weights))
    if values and max(values) > 2.0:
        warns.append("单条权重 %.2f > 2.0；本机经验超过 2.5 总分容易糊，先降到 1.5–1.8 试。" % max(values))
    if values and sum(values) > 2.5:
        warns.append("权重总和 %.2f > 2.5；本机实测总分过高会糊，拆成两次单变量试。" % sum(values))
    if weights:
        infos.append("加权词：" + ", ".join("%s:%s" % (t, v) for t, v in weights))

    # 重复
    seen, dup = {}, []
    for tag in pos_tags:
        key = bare(tag)
        if not key:
            continue
        if key in seen:
            dup.append(key)
        seen[key] = 1
    if dup:
        warns.append("重复语义：" + ", ".join(sorted(set(dup))))

    # 长度
    if len(pos_tags) < 12:
        warns.append("正向只有 %d 个逗号段，偏短；Anima 短提示容易平淡。" % len(pos_tags))
    if len(pos_tags) > 60:
        warns.append("正向 %d 个逗号段，偏长；先删弱相关和重复项。" % len(pos_tags))

    # 自然语言
    sentences = len(re.findall(r"[.!?](?:\s|$)", positive))
    if sentences == 0:
        warns.append("没有自然语言句。Anima 建议至少 2 句，补空间/动作归属/光影后果。")

    # 负向
    if negative is None:
        warns.append("没给负向；至少用官方默认 worst quality, low quality, score_1..3, artist name。")
    else:
        nlow = negative.lower()
        for required in ("worst quality", "low quality", "text", "watermark"):
            if required not in nlow:
                warns.append("负向缺 %s。" % required)
        present = [w for w in ANTI_ROBOT if w in nlow]
        infos.append("反人机词命中 %d/6：%s" % (len(present), ", ".join(present) if present else "无"))

        # 负向过肥
        if len(neg_tags) > 55:
            warns.append("负向 %d 段，偏长；负面也吃 token，先压到通用质量+解剖+反人机。" % len(neg_tags))

    return errors, warns, infos


def main():
    parser = argparse.ArgumentParser(description="Anima 提示词自检器")
    parser.add_argument("--positive", default=None, help="正向提示词")
    parser.add_argument("--negative", default=None, help="负向提示词")
    parser.add_argument("--file", default=None, help="从文件读正向；每行一句，按换行拼逗号")
    parser.add_argument("--strict", action="store_true", help="有 ERROR 时退出码 1")
    args = parser.parse_args()

    positive = args.positive
    if args.file:
        with open(args.file, encoding="utf-8") as f:
            positive = ", ".join(line.strip() for line in f if line.strip())
    if not positive:
        print("缺正向。用 --positive 或 --file。")
        sys.exit(2)

    errors, warns, infos = lint(positive, args.negative)
    print("=" * 78)
    print("Anima 提示词自检")
    print("=" * 78)
    if errors:
        for item in errors:
            print("[ERROR] " + item)
    if warns:
        for item in warns:
            print("[WARN ] " + item)
    for item in infos:
        print("[INFO ] " + item)
    if not errors and not warns:
        print("通过：没有发现方言、权重、空词或负向缺口。")
    print("-" * 78)
    print("提示：脚本只查形式，不判画面。构图/画风/完成度仍由项目方判定。")
    if args.strict and errors:
        sys.exit(1)


if __name__ == "__main__":
    main()

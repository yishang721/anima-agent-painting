# -*- coding: utf-8 -*-
"""本地 Anima 查词器：提示词生成器 v3 + 魔导书 + WD14 eva02-v3。

用法：
  python lookup_tag.py --query "white hair"
  python lookup_tag.py --query "cat ears" --query "halo" --json
  python lookup_tag.py --query "hair" --group hair --limit 12
  python lookup_tag.py --character "阿米娅"
  python lookup_tag.py --preset "雨"

判定：
  CONFIRMED = 至少一个词表里有精确同名词（去掉 @、下划线转空格后比较）
  CANDIDATE = 只有前缀/包含匹配，不能直接当硬标签
  MISSING   = 没查到时写进自然语言，不要伪造标签

注意：v3 是多模型词库，含 Pony/Illustrious 方言。脚本会给 Anima 建议写法，
      例如 score_8_up -> score_8、year_2024 -> year 2024、下划线 -> 空格。
"""
import argparse
import csv
import html
import json
import os
import re
import sys

_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
_CAND_ROOT = os.path.abspath(os.path.join(_SCRIPT_DIR, "..", "..", "..", ".."))
_DRAW_ROOT = _CAND_ROOT if os.path.isdir(os.path.join(_CAND_ROOT, "sd-webui-aki")) else r"<DRAW_ROOT>"
_STACK_DIR = os.path.join(_DRAW_ROOT, "sd-webui-aki", "anima-stack")
if not os.path.isdir(_STACK_DIR):
    _STACK_DIR = os.path.join(_DRAW_ROOT, "sd-webui-aki", "anima-stack-legacy")

V3 = os.path.join(_STACK_DIR, "提示词生成器v3.0", "提示词生成器.html")
GRIMOIRE = os.path.join(_DRAW_ROOT, "tools", "AI绘画提示词魔导书", "index.html")
WD14 = os.path.join(
    _STACK_DIR,
    "lora-scripts-v1.12.0",
    "wd14_tagger_model",
    "SmilingWolf_wd-eva02-large-tagger-v3",
    "selected_tags.csv",
)

WD14_CATEGORY = {
    "0": "general",
    "1": "artist",
    "3": "series",
    "4": "character",
    "9": "rating",
}


def norm(text):
    text = html.unescape(text or "").strip().lower()
    text = text.lstrip("@")
    text = text.replace("_", " ")
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def anima_hint(raw):
    """给多模型词库的标签一个 Anima 建议写法。"""
    tag = html.unescape(raw or "").strip()
    low = tag.lower()
    m = re.fullmatch(r"score_(\d+)_up", low)
    if m:
        return "score_%s" % m.group(1)
    m = re.fullmatch(r"year_(\d{4})", low)
    if m:
        return "year %s" % m.group(1)
    if low.startswith("source_"):
        return "不搬（Pony 专用）"
    if low.startswith("rating_"):
        return low.replace("rating_", "")
    if re.fullmatch(r"score_\d+", low):
        return low
    return low.replace("_", " ")


def load_v3(path):
    data = {"tags": [], "characters": [], "presets": [], "categories": []}
    if not os.path.isfile(path):
        return data
    with open(path, encoding="utf-8", errors="ignore") as f:
        source = f.read()

    cats = re.findall(
        r'\{\s*id\s*:\s*["\']([^"\']+)["\']\s*,\s*name\s*:\s*["\']([^"\']+)["\']\s*,\s*icon\s*:\s*["\']([^"\']*)["\']\s*,\s*tags\s*:\s*`([^`]*)`\s*\}',
        source, re.S)
    for cid, name, icon, body in cats:
        data["categories"].append({"id": cid, "name": name, "icon": icon})
        for line in body.splitlines():
            line = line.strip()
            if not line:
                continue
            if "|" in line:
                en, zh = line.split("|", 1)
            else:
                en, zh = line, ""
            raw = html.unescape(en).strip()
            if not raw:
                continue
            data["tags"].append({
                "tag": norm(raw),
                "raw": raw,
                "zh": html.unescape(zh).strip(),
                "group": cid,
                "group_name": name,
                "hint": anima_hint(raw),
            })

    chars = re.findall(
        r'\{game:"([^"]*)", gameTag:"([^"]*)", name:"([^"]*)", tag:"([^"]*)", '
        r'charZh:"([^"]*)", auto:"([^"]*)"\}', source, re.S)
    for game, game_tag, name, tag, zh, auto in chars:
        data["characters"].append({
            "name": html.unescape(name),
            "game": html.unescape(game),
            "game_tag": html.unescape(game_tag),
            "tag": html.unescape(tag),
            "zh": html.unescape(zh),
            "auto": html.unescape(auto),
        })

    presets = re.findall(
        r'\{name:"([^"]*)", desc:"([^"]*)", tags:"([^"]*)"\}', source, re.S)
    for name, desc, tags in presets:
        data["presets"].append({
            "name": html.unescape(name),
            "desc": html.unescape(desc),
            "tags": html.unescape(tags),
        })
    return data


def load_grimoire(path):
    if not os.path.isfile(path):
        return []
    with open(path, encoding="utf-8", errors="ignore") as f:
        source = f.read()
    rows = re.findall(
        r'id="but([a-zA-Z]+)(\d+)".*?<span class="english">(.*?)</span>.*?'
        r'<span class="chinese">(.*?)</span>',
        source,
        re.S,
    )
    entries = []
    for group, _idx, english, chinese in rows:
        raw = html.unescape(english).strip()
        tag = norm(raw)
        if not tag or tag == "test":
            continue
        entries.append({
            "tag": tag,
            "raw": raw,
            "zh": html.unescape(chinese).strip().replace("\n", " "),
            "group": group,
            "hint": anima_hint(raw),
        })
    return entries


def load_wd14(path):
    if not os.path.isfile(path):
        return []
    rows = []
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            raw = row.get("name", "")
            tag = norm(raw)
            if not tag:
                continue
            try:
                count = int(row.get("count", "0") or 0)
            except ValueError:
                count = 0
            rows.append({
                "tag": tag,
                "raw": raw,
                "category": WD14_CATEGORY.get(row.get("category", "0"), "general"),
                "count": count,
                "hint": anima_hint(raw),
            })
    return rows


def search(entries, query):
    exact, prefix, contains = [], [], []
    for entry in entries:
        value = entry["tag"]
        if value == query:
            exact.append(entry)
        elif value.startswith(query):
            prefix.append(entry)
        elif query in value:
            contains.append(entry)
    return exact, prefix, contains


def fmt_v3(entry):
    dialect = ""
    if entry["hint"] != entry["raw"].lower():
        dialect = "  -> Anima: %s" % entry["hint"]
    return "v3     %-12s %-34s %s%s" % (
        entry["group"], entry["raw"], entry["zh"], dialect)


def fmt_grimoire(entry):
    return "grim   %-12s %-34s %s" % (entry["group"], entry["raw"], entry["zh"])


def fmt_wd14(entry):
    return "wd14   %-10s %-34s %9d" % (entry["category"], entry["tag"], entry["count"])


def short_auto(auto):
    parts = []
    for item in (auto or "").split(";"):
        if "|" in item:
            en, zh = item.split("|", 1)
            parts.append("%s(%s)" % (en.strip(), zh.strip()))
        elif item.strip():
            parts.append(item.strip())
    return ", ".join(parts)


def main():
    parser = argparse.ArgumentParser(description="本地 Anima 查词器")
    parser.add_argument("--query", action="append", default=[], help="要查的标签，可重复")
    parser.add_argument("--character", default=None, help="查 v3 角色库")
    parser.add_argument("--preset", default=None, help="查 v3 预设")
    parser.add_argument("--group", default=None, help="只看某个分类 id 或名字")
    parser.add_argument("--limit", type=int, default=8, help="每个查询最多显示多少候选")
    parser.add_argument("--json", action="store_true", help="输出 JSON")
    parser.add_argument("--v3", default=V3, help="提示词生成器 v3 HTML 路径")
    parser.add_argument("--grimoire", default=GRIMOIRE, help="魔导书 HTML 路径")
    parser.add_argument("--wd14", default=WD14, help="WD14 selected_tags.csv 路径")
    args = parser.parse_args()

    if not (args.query or args.character or args.preset):
        parser.error("至少给 --query / --character / --preset 之一")

    v3 = load_v3(args.v3)
    grimoire = load_grimoire(args.grimoire)
    wd14 = load_wd14(args.wd14)

    counts = {"v3": len(v3["tags"]), "grimoire": len(grimoire), "wd14": len(wd14)}
    if not any(counts.values()):
        sys.stderr.write(
            "[ERROR] 三个数据源都没读到。检查 --v3 / --grimoire / --wd14 路径；"
            "路径失效会静默返回全 MISSING，别当成「词不存在」。\n")
        sys.exit(2)

    if args.group:
        group = args.group.lower()
        v3["tags"] = [e for e in v3["tags"]
                      if e["group"].lower() == group or norm(e["group_name"]) == norm(group)]
        grimoire = [e for e in grimoire if e["group"].lower() == group]

    results = {"sources": counts, "tags": [], "characters": [], "presets": []}

    for raw_query in args.query:
        query = norm(raw_query)
        v_exact, v_prefix, v_contains = search(v3["tags"], query)
        g_exact, g_prefix, g_contains = search(grimoire, query)
        w_exact, w_prefix, w_contains = search(wd14, query)

        w_prefix = sorted(w_prefix, key=lambda e: -e["count"])
        w_contains = sorted(w_contains, key=lambda e: -e["count"])

        confirmed = bool(v_exact or g_exact or w_exact)
        candidate = not confirmed and bool(
            v_prefix or v_contains or g_prefix or g_contains or w_prefix or w_contains)
        verdict = "CONFIRMED" if confirmed else ("CANDIDATE" if candidate else "MISSING")

        results["tags"].append({
            "query": raw_query,
            "normalized": query,
            "verdict": verdict,
            "v3_exact": v_exact,
            "v3_prefix": v_prefix[: args.limit],
            "v3_contains": v_contains[: args.limit],
            "grimoire_exact": g_exact,
            "grimoire_prefix": g_prefix[: args.limit],
            "grimoire_contains": g_contains[: args.limit],
            "wd14_exact": w_exact,
            "wd14_prefix": w_prefix[: args.limit],
            "wd14_contains": w_contains[: args.limit],
        })

    if args.character:
        q = norm(args.character)
        exact, prefix, contains = [], [], []
        for c in v3["characters"]:
            fields = [norm(c["name"]), norm(c["tag"]), norm(c["zh"]), norm(c["game"])]
            if q in fields:
                exact.append(c)
            elif any(f.startswith(q) for f in fields):
                prefix.append(c)
            elif any(q in f for f in fields):
                contains.append(c)
        results["characters"] = {
            "query": args.character,
            "exact": exact,
            "prefix": prefix[: args.limit],
            "contains": contains[: args.limit],
        }

    if args.preset:
        q = norm(args.preset)
        exact, prefix, contains = [], [], []
        for p in v3["presets"]:
            fields = [norm(p["name"]), norm(p["desc"])]
            if q in fields:
                exact.append(p)
            elif any(f.startswith(q) for f in fields):
                prefix.append(p)
            elif any(q in f for f in fields):
                contains.append(p)
        results["presets"] = {
            "query": args.preset,
            "exact": exact,
            "prefix": prefix[: args.limit],
            "contains": contains[: args.limit],
        }

    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=1))
        return

    print("源：v3 %d 条 / 魔导书 %d 条 / WD14 %d 条"
          % (counts["v3"], counts["grimoire"], counts["wd14"]))
    for item in results["tags"]:
        print("=" * 78)
        print("QUERY  %s   ->  %s" % (item["query"], item["verdict"]))
        for entry in item["v3_exact"]:
            print("  OK    " + fmt_v3(entry))
        for entry in item["grimoire_exact"]:
            print("  OK    " + fmt_grimoire(entry))
        for entry in item["wd14_exact"]:
            print("  OK    " + fmt_wd14(entry))
        seen = set()
        for label, rows in (
            ("v3?", item["v3_prefix"]),
            ("v3~", item["v3_contains"]),
            ("grim?", item["grimoire_prefix"]),
            ("grim~", item["grimoire_contains"]),
            ("wd14?", item["wd14_prefix"]),
            ("wd14~", item["wd14_contains"]),
        ):
            for entry in rows:
                key = (entry["tag"], entry.get("group", entry.get("category")))
                if key in seen:
                    continue
                seen.add(key)
                if label.startswith("v3"):
                    print("  CAND  " + fmt_v3(entry))
                elif label.startswith("grim"):
                    print("  CAND  " + fmt_grimoire(entry))
                else:
                    print("  CAND  " + fmt_wd14(entry))
        if item["verdict"] == "MISSING":
            print("  MISS  没查到。写进 nltags 自然语言，别伪造标签。")

    if isinstance(results["characters"], dict):
        block = results["characters"]
        print("=" * 78)
        print("CHARACTER  %s" % block["query"])
        for c in block["exact"]:
            print("  OK    %-30s %-24s %s" % (c["tag"], c["zh"], c["game"]))
            print("        %s" % short_auto(c["auto"]))
        for c in block["prefix"]:
            print("  CAND  %-30s %-24s %s" % (c["tag"], c["zh"], c["game"]))
        if not block["exact"] and not block["prefix"]:
            print("  MISS  角色库里没查到；先确认 canonical name，再查 WD14。")

    if isinstance(results["presets"], dict):
        block = results["presets"]
        print("=" * 78)
        print("PRESET  %s" % block["query"])
        for p in block["exact"] + block["prefix"]:
            print("  %-14s %s" % (p["name"], p["desc"]))
            print("        %s" % p["tags"].replace(";", " | "))

    print("=" * 78)
    print("规则：CONFIRMED 才能进 hard_tags；CAND 只作候选；MISS 写自然语言。")
    print("方言：v3 里的 score_8_up / year_2024 / 下划线，进 Anima 前按箭头建议改。")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(130)

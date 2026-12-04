# -*- coding: utf-8 -*-
"""魔导书词表查询：把 NovelAI tag 生成器（本地 html）当词库用。

用法：
    python magic_book.py --dump                        # 全部类目写到 stdout 概览
    python magic_book.py --list 动作                    # 列该类目全部词（英|中）
    python magic_book.py --grep 跳                      # 全库模糊搜（中英都搜）
    python magic_book.py --grep 笑 --cat 五官             # 限定类目

类目：常用 / 环境 / 风格 / 人物&角色 / 头发&发饰 / 五官&表情 / 眼睛 / 身体 / 服装 /
      袜子&腿饰 / 鞋 / 装饰 / 动作 / R18

默认路径 = <DRAW_ROOT>\\tools\\AI绘画提示词魔导书\\index.html
"""
import argparse
import pathlib
import re
import sys

DEFAULT = pathlib.Path(r"<DRAW_ROOT>\tools\AI绘画提示词魔导书\index.html")
NAMES = ["常用", "环境", "风格", "人物&角色", "头发&发饰", "五官&表情", "眼睛", "身体",
         "服装", "袜子&腿饰", "鞋", "装饰", "动作", "R18"]


def load(path):
    s = pathlib.Path(path).read_text(encoding="utf-8", errors="replace")
    parts = re.split(r'<div class="layui-tab-item[^"]*">', s)[1:]
    if len(parts) < len(NAMES):
        raise SystemExit(f"页面结构变了：只找到 {len(parts)} 个 tab，预期 {len(NAMES)}")
    out = {}
    for nm, seg in zip(NAMES, parts):
        items = re.findall(r'<span class="english">([^<]*)</span>\s*<span class="chinese">([^<]*)</span>', seg)
        out[nm] = [(en.strip(), cn.strip().replace("\n", " ").strip()) for en, cn in items if en.strip()]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--book", default=str(DEFAULT))
    ap.add_argument("--list", dest="lst", default="")
    ap.add_argument("--grep", default="")
    ap.add_argument("--cat", default="", help="类目前缀，如 五官 / 动作 / 服装")
    ap.add_argument("--dump", action="store_true")
    ap.add_argument("--out", default="", help="配合 --dump 写文件")
    a = ap.parse_args()

    book = load(a.book)

    if a.dump:
        lines = []
        for nm, items in book.items():
            lines.append(f"\n===== {nm}（{len(items)}）=====")
            lines += [f"{en} | {cn}" for en, cn in items]
        text = "\n".join(lines)
        if a.out:
            pathlib.Path(a.out).write_text(text, encoding="utf-8")
            print(f"wrote {a.out} ({len(text)} chars)")
        else:
            print("\n".join(f"{nm}: {len(v)}" for nm, v in book.items()))
        return

    if a.lst:
        cat = next((k for k in book if k.startswith(a.lst)), None)
        if not cat:
            raise SystemExit(f"类目不存在：{a.lst}（可选：{'/'.join(book)}）")
        for en, cn in book[cat]:
            print(f"{en:40s} {cn}")
        return

    if a.grep:
        hit = 0
        for nm, items in book.items():
            if a.cat and not nm.startswith(a.cat):
                continue
            for en, cn in items:
                if a.grep.lower() in en.lower() or a.grep in cn:
                    print(f"[{nm}] {en:40s} {cn}")
                    hit += 1
        if not hit:
            print("无命中", file=sys.stderr)
            raise SystemExit(1)
        return

    ap.print_help()


if __name__ == "__main__":
    main()

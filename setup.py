#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""部署辅助：把技能包里的路径占位符替换成本机真实路径。

用法：
  1. 先把本文件同目录的 config.example.json 复制为 config.local.json
  2. 编辑 config.local.json，填入你的实际路径
  3. 运行：python setup.py
  4. 确认后：python setup.py --verify   （检查是否还有未替换的占位符）

本脚本会原地修改技能文件。建议先备份或在 git 仓库里操作，便于回滚。
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONFIG = ROOT / "config.local.json"
TEXT_EXT = {".md", ".py", ".json", ".txt", ".example"}

# 这些是通用示例标记，不是路径，不做替换
SKIP_TOKENS = {"<YYMMDD>", "<YYYY>", "<MM>"}


def load_config():
    if not CONFIG.exists():
        print(f"未找到 {CONFIG}")
        print("请先把 config.example.json 复制为 config.local.json 并填写。")
        sys.exit(2)
    cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
    # 校验：值不能是占位符本身
    bad = [k for k, v in cfg.items() if isinstance(v, str) and v.strip().startswith("<")]
    if bad:
        print("这些配置项还没填真实路径：", ", ".join(bad))
        sys.exit(2)
    return cfg


def walk_files():
    for p in ROOT.rglob("*"):
        if not p.is_file() or p.suffix.lower() not in TEXT_EXT:
            continue
        if p.name in {"setup.py", "config.local.json", "config.example.json"}:
            continue
        if p.name == "README.md":
            continue  # 说明文档保留占位符，便于阅读
        yield p


def replace_all(cfg):
    changed = []
    mapping = {f"<{k}>": v for k, v in cfg.items() if k not in SKIP_TOKENS}
    for p in walk_files():
        original = p.read_text(encoding="utf-8", errors="replace")
        text = original
        for token, value in mapping.items():
            text = text.replace(token, value)
        if text != original:
            p.write_text(text, encoding="utf-8")
            changed.append(str(p.relative_to(ROOT)))
    return changed


def verify():
    leftovers = {}
    for p in walk_files():
        text = p.read_text(encoding="utf-8", errors="replace")
        import re
        found = set(re.findall(r"<[A-Z_][A-Z_0-9]*>", text)) - SKIP_TOKENS
        if found:
            leftovers[str(p.relative_to(ROOT))] = sorted(found)
    if not leftovers:
        print("验证通过：无未替换的路径占位符。")
        return 0
    print("仍有占位符未替换：")
    for f, tokens in leftovers.items():
        print(f"  {f}: {', '.join(tokens)}")
    return 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--verify", action="store_true", help="只检查，不修改")
    args = ap.parse_args()
    if args.verify:
        sys.exit(verify())
    cfg = load_config()
    changed = replace_all(cfg)
    print(f"已替换 {len(changed)} 个文件：")
    for c in changed:
        print("  -", c)
    print("\n运行 python setup.py --verify 确认无遗漏。")


if __name__ == "__main__":
    main()

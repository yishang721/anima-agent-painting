"""对 LoRA 训练集的 caption 做机械去重（复用 comfyui-fangtu-i2t2i 的规则表）。

2026-10-31 项目负责人定档：WD14 原样出标，但进训练前必须归并重复/互斥标签。
- 只做机械归并，不增删语义：不做画面判断、不补写标签。
- 复用同机仿图技能的三张表：蕴含 / 同义 / 互斥 + 水印日期丢弃。
- 训练集保留发色/瞳色/服装等身份信息，因此走 style 模式（不套角色锚丢弃表）。
- 同名 .hi.txt 存在时作为置信度分档参与互斥裁决。

用法：
  python dedup_captions.py --datasets <目录...>              # 只预览
  python dedup_captions.py --datasets <目录...> --apply      # 写回 .txt
  python dedup_captions.py --datasets <目录...> --apply --allow-text
"""

import argparse
import importlib.util
import os
import sys
from pathlib import Path

FANGTU_TAG = Path(
    r"<SKILLS_DIR>\comfyui-fangtu-i2t2i\scripts\tag_to_prompt.py"
)


def load_rules():
    if not FANGTU_TAG.is_file():
        raise SystemExit(f"找不到规则表: {FANGTU_TAG}")
    spec = importlib.util.spec_from_file_location("fangtu_tag_to_prompt", FANGTU_TAG)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def read_hi(txt_path):
    p = Path(txt_path)
    hi = p.with_suffix("").with_suffix(".hi.txt")
    if not hi.is_file():
        return []
    return [t.strip() for t in hi.read_text(encoding="utf-8", errors="replace")
            .replace("\n", ",").split(",") if t.strip()]


def process_text(rules, text, hi, allow_text):
    raw = [t.strip() for t in text.replace("\n", ",").split(",") if t.strip()]
    kept = [t for t in raw if not rules.should_drop(t, mode="style", allow_text=allow_text)]
    kept, drop = rules.dedupe(kept, hi, evidence=raw)
    return ", ".join(kept), raw, kept, drop


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datasets", nargs="+", required=True, help="数据集目录（图+txt）")
    ap.add_argument("--apply", action="store_true", help="写回 .txt；默认只预览")
    ap.add_argument("--allow-text", action="store_true",
                    help="保留 text/english_text/artist_name 等文字类标签")
    ap.add_argument("--report", default="", help="把逐文件删除明细写到这个 txt")
    a = ap.parse_args()

    rules = load_rules()
    report_lines = []
    total_before = total_after = 0
    changed_files = 0

    for ds in a.datasets:
        ds_path = Path(ds)
        if not ds_path.is_dir():
            print(f"跳过（不是目录）: {ds_path}")
            continue
        for txt in sorted(ds_path.glob("*.txt")):
            if txt.name.endswith(".hi.txt"):
                continue
            text = txt.read_text(encoding="utf-8", errors="replace")
            hi = read_hi(txt)
            new_text, raw, kept, drop = process_text(rules, text, hi, a.allow_text)
            total_before += len(raw)
            total_after += len(kept)
            if new_text != text.strip():
                changed_files += 1
                report_lines.append(f"[{txt}] {len(raw)} -> {len(kept)}")
                for tag, why in sorted(drop.items()):
                    report_lines.append(f"  - {tag}: {why}")
                if a.apply:
                    txt.write_text(new_text, encoding="utf-8")
            else:
                report_lines.append(f"[{txt}] {len(raw)} -> {len(kept)}（无变化）")

    print(f"文件 {changed_files} 个有改动；标签总数 {total_before} -> {total_after}")
    if a.apply:
        print("已写回 .txt")
    else:
        print("预览模式，未写回；确认后加 --apply")
    if a.report:
        Path(a.report).write_text("\n".join(report_lines) + "\n", encoding="utf-8")
        print(f"明细: {a.report}")


if __name__ == "__main__":
    sys.exit(main())

"""给 LoRA 训练集 caption 补「渲染维度」——WD14 之外的第二条线。

2026-11-01 项目负责人定档：WD14 只覆盖「图里有什么」，光影/质感/笔触这一维它词表里没有。
第二路**不用大模型**，复用仿图技能的像素法（render_metrics.py，0.08 秒/张、零显存），
再按 merge_dual_tag.py 的同轴互斥规则并进 caption。

口径：
- 只追加渲染词组，不改 WD14 原序、不动发色/瞳色/服装；
- 宁缺勿造：像素值落在中间区间时该轴不写（render_metrics 自身逻辑）；
- 与 WD14 重复的词不重复追加；WD14 已给光向词时不再加 directional lighting；
- 默认预览，`--apply` 才写回；写回后再跑 dedup_captions.py 统一归并。

用法：
  python tag_render.py --datasets <目录...>                    # 只预览
  python tag_render.py --datasets <目录...> --apply            # 写回 .txt
  python tag_render.py --datasets <目录...> --report <明细.txt>
"""

from __future__ import annotations

import argparse
import importlib.util
import sys
from collections import Counter
from pathlib import Path

FANGTU_SCRIPTS = Path(
    r"<SKILLS_DIR>\comfyui-fangtu-i2t2i\scripts"
)
IMG_EXTS = (".jpg", ".jpeg", ".png", ".webp")

# 背景轴互斥：WD14 已判纯色/透明底时，不再补 gradient background
_FLAT_BG = {"simple background", "white background", "transparent background"}


def _load(name, path):
    if not path.is_file():
        raise SystemExit(f"找不到依赖: {path}")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def read_hi(txt_path: Path):
    hi = txt_path.with_suffix("").with_suffix(".hi.txt")
    if not hi.is_file():
        return []
    return [t.strip() for t in hi.read_text(encoding="utf-8", errors="replace")
            .replace("\n", ",").split(",") if t.strip()]


def index_images(ds_path: Path):
    """stem -> 图片路径（同数据集内按扩展名匹配，大小写不敏感）。"""
    out = {}
    for f in ds_path.iterdir():
        if f.is_file() and f.suffix.lower() in IMG_EXTS:
            out[f.stem.lower()] = f
    return out


def build_text(rules, raw_text, hi, allow_text):
    """按训练集口径过滤 + 去重，**保留 WD14 原始下划线写法**。"""
    raw = [t.strip() for t in raw_text.replace("\n", ",").split(",") if t.strip()]
    kept = [t for t in raw if not rules.should_drop(t, mode="style", allow_text=allow_text)]
    kept, _ = rules.dedupe(kept, hi, evidence=raw)
    return ", ".join(kept)


def merge_frags(body, frags):
    """把渲染词组并到 WD14 标签体：去重 + 背景轴互斥 + 光向轴交给 merge_dual_tag。"""
    if not frags:
        return body, []
    body_terms = {t.strip().lower() for t in body.split(",") if t.strip()}
    terms = [t.strip() for f in frags for t in f.split(",") if t.strip()]
    term_set = {t.lower() for t in terms}
    out = []
    for t in terms:
        low = t.lower()
        if low in body_terms:
            continue
        if low == "gradient background" and body_terms & _FLAT_BG:
            continue
        # 纹理轴只留更具体的那个（visible texture 与 painterly brush strokes 同轴）
        if low == "visible texture" and "painterly brush strokes" in term_set:
            continue
        out.append(t)
    if not out:
        return body, []
    return (f"{body}, " + ", ".join(out)) if body else ", ".join(out), out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datasets", nargs="+", required=True, help="数据集目录（图+txt）")
    ap.add_argument("--apply", action="store_true", help="写回 .txt；默认只预览")
    ap.add_argument("--allow-text", action="store_true",
                    help="保留 text/english_text/artist_name 等文字类标签")
    ap.add_argument("--no-dedupe", action="store_true",
                    help="只追加渲染词，不归并 WD14 原标签（项目负责人 2026-11-01 要求）")
    ap.add_argument("--report", default="", help="把逐文件新增明细写到这个 txt")
    a = ap.parse_args()

    rules = _load("tag_to_prompt", FANGTU_SCRIPTS / "tag_to_prompt.py")
    render_metrics_mod = _load("render_metrics", FANGTU_SCRIPTS / "render_metrics.py")
    merge_mod = _load("merge_dual_tag", FANGTU_SCRIPTS / "merge_dual_tag.py")

    report = []
    grand_changed = grand_files = 0
    axis_counts = Counter()

    for ds in a.datasets:
        ds_path = Path(ds)
        if not ds_path.is_dir():
            print(f"跳过（不是目录）: {ds_path}")
            continue
        images = index_images(ds_path)
        changed = files = no_frag = err = 0
        for txt in sorted(ds_path.glob("*.txt")):
            if txt.name.endswith(".hi.txt"):
                continue
            files += 1
            img = images.get(txt.stem.lower())
            if not img:
                print(f"[缺图] {txt.name}")
                err += 1
                continue
            try:
                metrics = render_metrics_mod.render_metrics(str(img))
                frags, _notes = render_metrics_mod.emit_prompt(metrics)
            except Exception as e:  # 坏图/读不了，跳过并在报告里留痕
                print(f"[ERR] {txt.name}: {e}")
                err += 1
                continue

            raw_text = txt.read_text(encoding="utf-8", errors="replace")
            if a.no_dedupe:
                body = ", ".join(t.strip() for t in raw_text.replace("\n", ",").split(",") if t.strip())
            else:
                body = build_text(rules, raw_text, read_hi(txt), a.allow_text)
            frags = merge_mod.dedupe_render_frags(body, frags)
            new_text, added = merge_frags(body, frags)
            if not added:
                no_frag += 1
            for t in added:
                axis_counts[t] += 1

            old = txt.read_text(encoding="utf-8", errors="replace").strip()
            if new_text and new_text != old:
                changed += 1
                report.append(f"[{txt}] +{', '.join(added) if added else '(仅归并 WD14)'}")
                if a.apply:
                    txt.write_text(new_text + "\n", encoding="utf-8")
            else:
                report.append(f"[{txt}]（无变化）")

        print(f"\n{ds_path.name}: 文件 {files} / 有改动 {changed} / 无新增渲染词 {no_frag} / 异常 {err}")
        grand_changed += changed
        grand_files += files

    print(f"\n合计：文件 {grand_files}，有改动 {grand_changed}")
    if axis_counts:
        print("新增渲染词分布：")
        for term, n in axis_counts.most_common():
            print(f"  {term:<46} {n}")
    print("已写回 .txt" if a.apply else "预览模式，未写回；确认后加 --apply")
    if a.report:
        Path(a.report).parent.mkdir(parents=True, exist_ok=True)
        Path(a.report).write_text("\n".join(report) + "\n", encoding="utf-8")
        print(f"明细: {a.report}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

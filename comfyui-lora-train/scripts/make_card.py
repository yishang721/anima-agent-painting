#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""训练收尾第二件事：给每个门牌写「说明牌 .txt」+ 生成当批「模型入库记录」台账。

说明牌（写在 ComfyUI loras 里、紧贴 .safetensors）必须包含三样项目负责人点名的东西：
  ① 模型介绍（是什么、拿什么数据练的、多少步、loss）
  ② 触发词（风格档多半"无"，角色档必须写全）
  ③ 推荐提示词（可直接复制的正向串 + 负向串 + 采样参数）

台账（每练一次新建一个文件，不覆盖历史）：
  <ai-lora>\\docs\\模型入库记录_<YYYY-MM-DD>_<主题>.md

用法:
  python make_card.py --job <作业目录>              # 写门牌卡 + 台账（已存在的卡默认跳过）
  python make_card.py --job <作业目录> --force      # 覆盖重写
  python make_card.py --job <作业目录> --dry-run    # 只打印，不落盘
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
import struct
import sys
import time

AKI = r"<DRAW_ROOT>\sd-webui-aki"
VER = os.path.join(AKI, "anima-stack")
AN = os.path.join(VER, "anima-trainer")
H3_LORAS = r"<COMFY_SUITE>\H3\ComfyUI-MiniMaxH3-Turbo\ComfyUI\models\loras"
AI_LORA = os.path.join(VER, "ai-lora")
DOCS = os.path.join(AI_LORA, "docs")

DEFAULT_NEG = ("worst quality, low quality, score_1, score_2, score_3, blurry, jpeg artifacts, "
               "text, watermark, female, bad anatomy, bad hands, extra digits, deformed face")
QUALITY = "masterpiece, best quality, score_7, safe, newest"
CHAR_ANCHOR_28 = "<TARGET_CHAR>, 1boy, solo, male focus, cat ears, white hair, halo"
CHAR_ANCHOR_40 = "<TARGET_CHAR>, 1boy, solo, male focus, cat ears, white hair, halo"


def fmt_lr(v):
    """5e-05 -> 5e-5，0.0001 -> 1e-4。"""
    try:
        t = f"{float(v):g}"
        return t.replace("e-0", "e-").replace("e+0", "e+")
    except Exception:
        return str(v)


def _isnum(v):
    try:
        float(v)
        return True
    except Exception:
        return False


def read_meta(path):
    with open(path, "rb") as f:
        n = struct.unpack("<Q", f.read(8))[0]
        hdr = json.loads(f.read(n))
    return hdr.get("__metadata__", {}) or {}


def layer_of(path):
    with open(path, "rb") as f:
        n = struct.unpack("<Q", f.read(8))[0]
        hdr = json.loads(f.read(n))
    keys = [k for k in hdr if k != "__metadata__"]
    mx = -1
    for k in keys:
        m = re.search(r"blocks?[._](\d+)[._]", k)
        if m:
            mx = max(mx, int(m.group(1)))
    low = " ".join(keys).lower()
    if any(h in low for h in ("input_blocks", "output_blocks", "down_blocks")):
        return "SDXL", 0
    return "Anima", mx + 1


def last_loss(log_path):
    if not os.path.exists(log_path):
        return None
    pat = re.compile(r"avr_loss=([0-9.]+)")
    found = None
    with open(log_path, "rb") as f:
        f.seek(0, os.SEEK_END)
        size = f.tell()
        f.seek(max(0, size - 200000))
        txt = f.read().decode("utf-8", "replace")
    for m in pat.finditer(txt.replace("\r", "\n")):
        found = m.group(1)
    return found


def chain_facts(job):
    """从 chain.log 抽每档 rc 与用时。"""
    out = {}
    p = os.path.join(job, "chain.log")
    if not os.path.exists(p):
        return out
    for ln in open(p, encoding="utf-8", errors="replace"):
        m = re.search(r"\] (\S+) 结束 rc=(\d+) 用时 ([\d.]+) min", ln)
        if m:
            out[m.group(1)] = (m.group(2), m.group(3))
    return out


def count_pngs(path):
    """数成品张数：png / jpg 都算（三联是 jpg）。"""
    if not os.path.isdir(path):
        return 0
    return len([f for f in os.listdir(path) if f.lower().endswith((".png", ".jpg", ".jpeg"))])


def build_card(plate_name, out_file, meta, st, spec):
    layers_arch, layers = layer_of(out_file)
    base = os.path.basename(spec["base_model"])
    base_short = os.path.splitext(base)[0]
    ds = st["ds"]
    suffix = spec["suffix"]
    img = "?"
    dirs = meta.get("ss_dataset_dirs")
    if dirs:
        try:
            d = json.loads(dirs)
            img = sum(v.get("img_count", 0) for v in d.values())
        except Exception:
            pass
    epochs = meta.get("ss_epoch", st.get("epochs", "?"))
    steps = meta.get("ss_max_train_steps", "?")
    lr = meta.get("ss_learning_rate", "?")
    opt = str(meta.get("ss_optimizer", "AdamW8bit")).split(".")[-1]
    lr = fmt_lr(lr)
    dim = meta.get("ss_network_dim", 64)
    alpha = meta.get("ss_network_alpha", 32)
    loss = last_loss(os.path.join(spec["dst_job"], f"train_{ds}{suffix}.log"))
    loss_txt = f"，loss 收 {loss}" if loss else ""
    created = (meta.get("modelspec.date") or "")[:10] or time.strftime("%Y-%m-%d")
    label = st.get("label") or ds
    one_line = st.get("one_line") or f"{label} 的手感"
    note = st.get("note") or ""
    char = spec.get("character_lora", "")
    strengths = spec.get("strengths") or [0.7, 1.0, 1.2, 1.5]
    s_txt = " / ".join(str(x) for x in strengths)
    anchor = CHAR_ANCHOR_28 if layers == 28 else CHAR_ANCHOR_40
    scene = st.get("sample_scene") or "standing relaxed and looking at the viewer, full body, clean white background"

    line = [
        f"{plate_name} — 风格档：{label}（{one_line}）",
        "",
        "【模型介绍】",
        f"  本机自训风格 LoRA（{layers_arch} {layers} 层）。数据 = {st.get('dataset_label') or ds} {img} 张，"
        f"WD14 机械打标；rep1 × ep{epochs} = {steps} 步；lr {lr} / {opt} / dim{dim}·alpha{alpha}；从零训。",
        f"  训练日 {created}；训练链 anima-trainer；本档只留 final 一份。",
        f"  配套底模：{base}（{layers} 层系；挂错层会静默失效——图里没角色也没风格）",
        f"  配套角色档：{char}（10 号位；强度由任务 JSON 的 character_strength 给，默认 1.0、可调 0~1.0）",
        "【触发词】",
        "  无（WD14 标签驱动，不需要画家名；本档靠标签体带出画风）",
        "【推荐提示词】",
        f"  正向（复制即用）：{QUALITY}, {anchor}, {scene}",
        f"  负向：{DEFAULT_NEG}",
        "  参数：30 步 / cfg 4.0 / er_sde + simple / 720×1280（画幅桶按源图比例选）",
        f"  强度：{st.get('strength_reco') or (s_txt + ' 四档扫描，默认值待项目方判定图定；起点用 0.7')}",
        "【配法】",
        "  节点结构 1(底模) → 10(角色档 @1.0) → 11(本档 @强度) → 采样器；"
        "空槽 12/13 自动镜像角色档 @0。",
    ]
    if note:
        line += ["【注意】", f"  {note}"]
    return "\n".join(line) + "\n"


def build_ledger(spec, rows, chain, date_str):
    title = (spec.get("ledger") or {}).get("topic") or spec["jobname"]
    head = [
        f"# 模型入库记录 {date_str} —— {title}",
        "",
        f"> 类别：本机自训入库（非下载）。入库人：comfyui-lora-train（WorkBuddy 绘图线）",
        f"> 训练链：anima-trainer（{(spec.get('ledger') or {}).get('eco', '')}），作业目录 `{spec['dst_job']}`",
        "",
        "## 入库清单",
        "",
        "| 档名（ComfyUI 门牌） | 画风 | 数据集 | 步数账 | loss 终值 | rc / 用时 | 输出本体 |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        c = chain.get(f"{r['ds']}{spec['suffix']}", ("?", "?"))
        head.append(
            f"| {r['plate'].replace('.safetensors', '')} | {r['label']} | {r['dataset_label']} {r['img']} 张 "
            f"| rep1×ep{r['epochs']} = {r['steps']} | {r['loss'] or '—'} | {c[0]} / {c[1]} min "
            f"| `output\\{r['ds']}{spec['suffix']}\\` |")
    head += [
        "",
        f"通用参数：底模 {os.path.basename(spec['base_model'])}（{rows[0]['layers']} 层）· "
        f"lr {rows[0]['lr']} {rows[0]['opt']} · dim{rows[0]['dim']}/alpha{rows[0]['alpha']} · bf16 · "
        f"blocks_to_swap 16 · WD14 打标 · 从零训 · 每档只留 final 单档（项目规范）。",
        "",
        "## 配套与用法",
        "",
        f"- 门牌位置：`ComfyUI\\models\\loras\\{spec.get('plate_prefix', 'stylev2')}_<名>{spec['suffix']}_final.safetensors`，"
        f"同目录同名 `.safetensors.txt` 说明牌（介绍 / 触发词 / 推荐提示词齐全）。",
        f"- 强度口径：{'待项目方判定图定' if not (spec.get('ledger') or {}).get('strength_note') else (spec['ledger']['strength_note'])}"
        f"（扫描点 {' / '.join(str(x) for x in spec.get('strengths', []))}）",
        *[f"  · {r['label']}：{r['reco']}" for r in rows if r.get("reco")],
        "- 触发词：全部无（WD14 标签驱动）。",
    ]
    note = (spec.get("ledger") or {}).get("accept_note")
    if note:
        head.append(f"- 验收注意：{note}")
    test_dir = spec.get("test_dir", "")
    grid = count_pngs(os.path.join(test_dir, "测试格"))
    n_style = len(rows)
    n_str = len(spec.get("strengths") or [])
    chong = count_pngs(os.path.join(test_dir, "重仿_5组"))
    triples = count_pngs(os.path.join(test_dir, "三联"))
    plan_grid = n_style * 3 * n_str
    head += [
        "",
        "## 验证记录",
        "",
        f"- 风格成立性测试格：{grid}/{plan_grid}（{n_style} 档 × 3 场景 × {n_str} 强度，seed 42）",
        f"- 同场景重仿验证：{chong}/{n_style * 5 * n_str}（5 胜出组 × {n_style} 档 × {n_str} 强度，"
        f"原提示词 + 原画幅 + seed 42）",
        f"- 三联判图：{triples}/{n_style * 5} 张（2×3 版式：原图 | 上一代基线 | 各强度）",
        f"- 验收材料：`{test_dir}`",
        "",
        "## 溯源",
        "",
        f"- 数据集：{', '.join(sorted({r['dataset_label'] for r in rows}))}；与 40 层版同源同量（单变量只换底模）。",
        f"- 对照基线：{(spec.get('ledger') or {}).get('baseline', '上一代同数据集产物')}",
        "- 层生态：28 层档只能与 28 层底模/角色档同挂；混层静默失效。",
        "",
    ]
    return "\n".join(head), title


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--job", required=True, help="作业目录（含 job_spec.json）")
    ap.add_argument("--force", action="store_true", help="覆盖已存在的说明牌/台账")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--only", help="只处理某一档（short 名）")
    ap.add_argument("--no-ledger", action="store_true")
    a = ap.parse_args()

    spec_path = os.path.join(a.job, "job_spec.json")
    if not os.path.exists(spec_path):
        print(f"[FAIL] 找不到 {spec_path}", file=sys.stderr)
        return 1
    spec = json.load(open(spec_path, encoding="utf-8"))
    spec.setdefault("dst_job", a.job)
    suffix = spec["suffix"]
    prefix = spec.get("plate_prefix", "stylev2")
    out_root = spec.get("output_root") or os.path.join(AN, "output")

    style_meta = spec.get("style_meta") or {}
    chain = chain_facts(a.job)
    rows = []
    written = skipped = 0

    for st0 in spec["styles"]:
        st = {**style_meta.get(st0["short"], {}), **st0}
        if a.only and st["short"] != a.only:
            continue
        ds = st["ds"]
        stem = ds + suffix
        out_file = os.path.join(out_root, stem, stem + ".safetensors")
        plate = f"{prefix}_{st['short']}{suffix}_final.safetensors"
        plate_path = os.path.join(H3_LORAS, plate)
        if not os.path.exists(out_file):
            print(f"[SKIP] 产物还没落盘：{out_file}")
            continue
        meta = read_meta(out_file)
        card = build_card(plate, out_file, meta, st, spec)
        arch, layers = layer_of(out_file)
        img = "?"
        if meta.get("ss_dataset_dirs"):
            try:
                img = sum(v.get("img_count", 0) for v in json.loads(meta["ss_dataset_dirs"]).values())
            except Exception:
                pass
        rows.append({"short": st["short"], "ds": ds, "plate": plate,
                     "label": st.get("label") or ds,
                     "dataset_label": st.get("dataset_label") or ds,
                     "img": img, "epochs": meta.get("ss_epoch", st.get("epochs")),
                     "steps": meta.get("ss_max_train_steps", "?"),
                     "loss": last_loss(os.path.join(a.job, f"train_{stem}.log")),
                     "lr": fmt_lr(meta.get("ss_learning_rate", "?")),
                     "opt": str(meta.get("ss_optimizer", "AdamW8bit")).split(".")[-1],
                     "dim": meta.get("ss_network_dim", 64),
                     "alpha": meta.get("ss_network_alpha", 32),
                     "layers": layers,
                     "reco": st.get("strength_reco", "")})
        card_path = plate_path + ".txt"
        if a.dry_run:
            print(f"\n===== 预览 {os.path.basename(card_path)} =====")
            print(card)
            continue
        if not os.path.isdir(H3_LORAS):
            print(f"[FAIL] loras 目录不存在：{H3_LORAS}", file=sys.stderr)
            return 1
        if os.path.exists(card_path) and not a.force:
            print(f"[SKIP] 说明牌已存在：{os.path.basename(card_path)}（要覆盖加 --force）")
            skipped += 1
            continue
        with open(card_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(card)
        written += 1
        print(f"[ OK ] 说明牌 -> {card_path}")

    if a.dry_run:
        if rows and not a.no_ledger:
            text, topic = build_ledger(spec, rows, chain, time.strftime("%Y-%m-%d"))
            print(f"\n===== 预览 台账 模型入库记录_{time.strftime('%Y-%m-%d')}_{topic}.md =====")
            print(text)
        return 0

    if a.no_ledger or not rows:
        if not rows:
            print("[WARN] 没有任何档落盘，台账不生成")
        return 0

    date_str = time.strftime("%Y-%m-%d")
    text, topic = build_ledger(spec, rows, chain, date_str)
    os.makedirs(DOCS, exist_ok=True)
    safe_topic = re.sub(r"[\\/:*?\"<>|]", "_", topic)
    ledger_path = os.path.join(DOCS, f"模型入库记录_{date_str}_{safe_topic}.md")
    if os.path.exists(ledger_path) and not a.force:
        print(f"[ OK ] 台账已存在，复用：{ledger_path}")
    else:
        with open(ledger_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        print(f"[ OK ] 台账 -> {ledger_path}")
    print(f"\n说明牌 写入 {written} / 跳过 {skipped}；台账 {ledger_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

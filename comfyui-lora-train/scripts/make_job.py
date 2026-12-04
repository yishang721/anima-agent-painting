#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""按 job_spec.json 生成一整条 LoRA 训练产线：run toml ×N + 链式 + 看门 + 重仿 + 三联。

设计原则：**单变量**。从现成作业目录克隆 run toml，只改「底模 / 输出名 / 存档纪律」三处，
其余（lr、optimizer、dim/alpha、blocks_to_swap、seed、采样）逐字不动 —— 这样两代产物才可比。

用法:
  python make_job.py --spec job_spec.json          # 生成并打印改动清单
  python make_job.py --spec job_spec.json --dry-run

spec 必填: src_job, dst_job, jobname, base_model, character_lora, suffix, styles
spec 常用: saves(final|mid+final), fuse_min, test_dir, strengths, five_groups, rows
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import tomllib

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(HERE, "assets")
SKILL = HERE

# 与 run_fangtu / 仿图技能共用的固定资产
AN = r"<DRAW_ROOT>\sd-webui-aki\anima-stack\anima-trainer"
VER = r"<DRAW_ROOT>\sd-webui-aki\anima-stack"
H3 = r"<COMFY_SUITE>\H3\ComfyUI-MiniMaxH3-Turbo"
RAW = os.path.join(VER, "ai-lora", "workspace")
RUNNER = os.path.join(RAW, "batch_impl", "tools", "run_fangtu.py")
PYRUN = os.path.join(VER, "lora-scripts-v1.12.0", "venv", "Scripts", "python.exe")
TASKS = os.path.join(RAW, "batch_impl", "prompts", "tasks")


def die(msg):
    print(f"[FAIL] {msg}", file=sys.stderr)
    raise SystemExit(1)


def rewrite_toml(src, dst, spec, ds, epochs):
    """克隆 run toml，只改底模 / 输出名 / 存档纪律。返回 [(key, old, new)]。"""
    name = ds + spec["suffix"]
    out_dir = spec.get("output_root", os.path.join(AN, "output")) + "/" + name
    changes = []
    out = []
    with open(src, encoding="utf-8") as f:
        lines = f.read().splitlines()
    for ln in lines:
        if ln.lstrip().startswith("#"):
            continue  # 母本的历史注记（旧 epochs/旧档位）会误导，一律不带过来
        key = ln.split("=")[0].strip() if "=" in ln and not ln.lstrip().startswith("#") else None
        if key == "dit_path":
            new = f"dit_path = '{spec['base_model']}'"
            changes.append(("dit_path", ln, new))
            out.append(new)
        elif key == "output_name":
            new = f"output_name = '{name}'"
            changes.append(("output_name", ln, new))
            out.append(new)
        elif key == "output_dir":
            new = f"output_dir = '{out_dir}'"
            changes.append(("output_dir", ln, new))
            out.append(new)
        elif key == "logging_dir":
            new = f"logging_dir = '{out_dir}/logs'"
            changes.append(("logging_dir", ln, new))
            out.append(new)
        elif key == "max_train_epochs":
            new = f"max_train_epochs = {epochs}"
            if new.split("=")[1].strip() != ln.split("=")[1].strip():
                changes.append(("max_train_epochs", ln, new))
            out.append(new)
        elif key == "save_every_n_epochs":
            if spec.get("saves", "final") == "final":
                changes.append(("save_every_n_epochs", ln, "(删除 —— 只留 final)"))
                continue
            new = f"save_every_n_epochs = {epochs - 1}"
            changes.append(("save_every_n_epochs", ln, new))
            out.append(new)
        elif key == "network_weights":
            changes.append(("network_weights", ln, "(删除 —— 从零训)"))
            continue
        else:
            out.append(ln)

    head = [
        f"# ===== {spec['jobname']} / {name} =====",
        f"# 由 comfyui-lora-train 的 make_job.py 从 {os.path.basename(src)} 克隆，单变量：只改底模/输出名/存档。",
        f"# 底模: {spec['base_model']}",
        f"# 存档: {'只留 final' if spec.get('saves', 'final') == 'final' else 'epochs-1 中档 + final'}；"
        f"epochs={epochs}；其余参数逐字沿用母本。",
    ]
    text = "\n".join(head + out) + "\n"
    with open(dst, "w", encoding="utf-8") as f:
        f.write(text)

    with open(dst, "rb") as f:
        d = tomllib.load(f)
    assert d["model_arguments"]["dit_path"] == spec["base_model"], "dit_path 未写入"
    assert d["training_arguments"]["output_name"] == name, "output_name 未写入"
    if spec.get("saves", "final") == "final":
        assert "save_every_n_epochs" not in d["training_arguments"], "save_every 未删除"
    return changes


def render(tpl_name, dst, mapping):
    with open(os.path.join(ASSETS, tpl_name), encoding="utf-8") as f:
        text = f.read()
    for k, v in mapping.items():
        text = text.replace("{{" + k + "}}", str(v))
    left = re.findall(r"\{\{[A-Z0-9_]+\}\}", text)
    if left:
        die(f"{tpl_name} 还有未替换占位符: {sorted(set(left))}")
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with open(dst, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    return dst


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", required=True)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    with open(a.spec, encoding="utf-8") as f:
        spec = json.load(f)
    for k in ("src_job", "dst_job", "jobname", "base_model", "character_lora", "suffix", "styles"):
        if not spec.get(k):
            die(f"spec 缺字段: {k}")
    if not os.path.exists(spec["base_model"]):
        die(f"底模不存在: {spec['base_model']}")
    if not os.path.isdir(spec["src_job"]):
        die(f"母本作业目录不存在: {spec['src_job']}")

    strengths = spec.get("strengths") or [0.7, 1.0, 1.2, 1.5]
    if len(strengths) != 4:
        die("strengths 必须 4 个（三联版式是 2×3 格）")
    test_dir = spec.get("test_dir") or os.path.join(RAW, f"{spec['jobname']}_测试")
    plate_prefix = spec.get("plate_prefix", "stylev2")
    fuse_min = spec.get("fuse_min", 420)

    styles = []
    for s in spec["styles"]:
        ds = s["ds"]
        src_toml = os.path.join(spec["src_job"], f"{ds}_run.toml")
        if not os.path.exists(src_toml):
            die(f"母本 toml 不存在: {src_toml}")
        with open(src_toml, "rb") as f:
            d = tomllib.load(f)
        epochs = int(s.get("epochs") or d["training_arguments"]["max_train_epochs"])
        styles.append({"short": s["short"], "ds": ds, "epochs": epochs})

    print("=" * 70)
    print(f"作业: {spec['jobname']}  ->  {spec['dst_job']}")
    print(f"底模: {os.path.basename(spec['base_model'])}")
    print(f"角色档: {spec['character_lora']}（仅作配对/出图，不参与训练）")
    print(f"存档: {'只留 final' if spec.get('saves', 'final') == 'final' else '中档 + final'}")
    print("=" * 70)

    if not a.dry_run:
        os.makedirs(spec["dst_job"], exist_ok=True)
        os.makedirs(test_dir, exist_ok=True)

    names = []
    for st in styles:
        name = st["ds"] + spec["suffix"]
        names.append(name)
        dst = os.path.join(spec["dst_job"], name + "_run.toml")
        print(f"\n[{st['ds']}] epochs={st['epochs']} -> {os.path.basename(dst)}")
        if a.dry_run:
            continue
        changes = rewrite_toml(os.path.join(spec["src_job"], f"{st['ds']}_run.toml"), dst, spec,
                               st["ds"], st["epochs"])
        for k, old, new in changes:
            print(f"   {k}: {old.strip()}  ->  {new.strip()}")
        if not changes:
            print("   （无改动）")

    if a.dry_run:
        print("\n[dry-run] 未写任何文件")
        return 0

    # 链式 + 看门
    chain = os.path.join(spec["dst_job"], f"run_chain_{spec['jobname']}.py")
    render("chain_template.py", chain, {
        "TITLE": spec["jobname"],
        "NAMES_DESC": " -> ".join(n for n in names) + f"，每档 {fuse_min} min 熔断",
        "FUSE_MIN": fuse_min,
        "SELF": os.path.basename(chain),
        "AN": AN,
        "JOBNAME": spec["jobname"],
        "NAMES_PY": json.dumps(names, ensure_ascii=False),
    })
    watch = os.path.join(spec["dst_job"], f"watch_{spec['jobname']}.py")
    gen = os.path.join(test_dir, f"gen_chongfang_{spec['jobname']}.py")
    triple = os.path.join(test_dir, f"make_triple_{spec['jobname']}.py")
    char_src = spec.get("char_src") or os.path.join(
        AN, "output", os.path.splitext(spec["character_lora"])[0], spec["character_lora"])
    st_txt = " / ".join(str(x) for x in strengths)
    render("watch_template.py", watch, {
        "JOBNAME": spec["jobname"],
        "TEST_DESC": f"{len(styles)} 档 × 3 场景 × {len(strengths)} 强度",
        "STRENGTHS_TXT": st_txt,
        "TESTDIR": test_dir.replace("\\", "/"),
        "SELF": os.path.basename(watch),
        "AN": AN,
        "H3": H3,
        "RUNNER": RUNNER,
        "PYRUN": PYRUN,
        "GEN_SCRIPT": gen.replace("\\", "/"),
        "TRIPLE_SCRIPT": triple.replace("\\", "/"),
        "CARD_SCRIPT": os.path.join(SKILL, "scripts", "make_card.py").replace("\\", "/"),
        "WATCH_LIMIT_MIN": spec.get("watch_limit_min", 1800),
        "SUFFIX": spec["suffix"],
        "PLATE_PREFIX": plate_prefix,
        "BASE_MODEL": os.path.basename(spec["base_model"]),
        "CHAR_LORA": spec["character_lora"],
        "CHAR_SRC": char_src,
        "STRENGTHS_PY": repr(strengths),
        "STYLES_PY": repr([(s["short"], s["ds"], s["epochs"]) for s in styles]),
    })
    five = spec.get("five_groups") or []
    render("gen_chongfang_template.py", gen, {
        "JOBNAME": spec["jobname"],
        "N_STYLE": len(styles),
        "STRENGTHS_TXT": st_txt,
        "N_TASK": len(five) * len(styles) * len(strengths),
        "GENLOG": os.path.join(test_dir, "重仿_gen.log").replace("\\", "/"),
        "TESTDIR": test_dir.replace("\\", "/"),
        "TASKS": TASKS.replace("\\", "/"),
        "RUNNER": RUNNER,
        "PYRUN": PYRUN,
        "H3": H3,
        "BASE_MODEL": os.path.basename(spec["base_model"]),
        "CHAR_LORA": spec["character_lora"],
        "PLATE_PREFIX": plate_prefix,
        "SUFFIX": spec["suffix"],
        "STRENGTHS_PY": repr(strengths),
        "FIVE_PY": repr([tuple(x) for x in five]),
        "STYLES_PY": repr([s["short"] for s in styles]),
    })
    rows = spec.get("rows") or []
    render("make_triple_template.py", triple, {
        "JOBNAME": spec["jobname"],
        "S0": strengths[0], "S1": strengths[1], "S2": strengths[2], "S3": strengths[3],
        "OUTD": os.path.join(test_dir, "三联").replace("\\", "/"),
        "N_SHEET": len(styles) * len(rows),
        "TESTDIR": test_dir.replace("\\", "/"),
        "BASE_SRC": spec.get("base_src", "").replace("\\", "/"),
        "SUFFIX": spec["suffix"],
        "STRENGTHS_PY": repr(strengths),
        "STYLES_PY": repr([s["short"] for s in styles]),
        "ROWS_PY": repr([tuple(x) for x in rows]),
    })
    with open(os.path.join(spec["dst_job"], "job_spec.json"), "w", encoding="utf-8") as f:
        json.dump(spec, f, ensure_ascii=False, indent=2)

    print(f"\n生成完毕：")
    for p in [chain, watch, gen, triple]:
        print("  " + p)
    print(f"\n开跑（**受管后台任务**，别用 --detach：本沙箱会回收脱离进程树）:")
    print(f'  "{os.path.join(AN, "venv", "Scripts", "python.exe")}" "{chain}" --worker')
    print(f"看门（等 final 落盘自动收尾，另起一条后台任务）:")
    print(f'  "{os.path.join(AN, "venv", "Scripts", "python.exe")}" "{watch}" --run')
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

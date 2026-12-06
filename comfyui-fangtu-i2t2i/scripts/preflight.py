#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""仿图技能开跑前预检：配置门（底模+角色档）/ 资产 / ComfyUI / 显存。

**配置门是硬门**：底模与角色档必须由项目方指定后传进来，不传就不许开跑。
本线曾因"默认 40 层"吃过错配静默失效的亏，所以这里不留任何默认值。

用法:
    python preflight.py --base "Anima-2.9B-preview-v1.safetensors" \
                        --lora "01_character/<TARGET_CHAR>-anima-v3final.safetensors"
    python preflight.py --base ... --lora ... --style brush3   # 额外校验风格档门牌

退出码: 0 = 全部通过（可能有警告）/ 1 = 有硬失败 / 2 = 配置未指定（先询问项目方）
"""
import argparse
import json
import subprocess
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import list_options as LO  # 复用「读文件头判架构与层数」，不重复实现

COMFY = "http://127.0.0.1:8188"
TOOLS = Path(r"<DRAW_ROOT>\sd-webui-aki\anima-stack\workspace\batch_impl\tools")
RUNNER = TOOLS / "run_fangtu.py"
TEMPLATE = TOOLS / "workflow_anima40_template.json"
LORA_DIR = LO.LORA_DIR
PY = Path(r"<DRAW_ROOT>\sd-webui-aki\anima-stack\lora-scripts-v1.12.0\venv\Scripts\python.exe")
H3 = Path(r"<COMFY_SUITE>\H3\ComfyUI-MiniMaxH3-Turbo")

VRAM_WARN_MB = 7400  # 8G 卡红线：显存占用超过此值就别再提交任务

rows = []


def add(status, name, detail):
    rows.append((status, name, detail))


def find_base(name):
    if not name:
        return None
    for d in LO.BASE_DIRS:
        p = d / name
        if p.is_file():
            return p
    hits = list(LORA_DIR.parent.rglob(name))
    return hits[0] if hits else None


def find_lora(rel):
    if not rel:
        return None
    p = LORA_DIR / rel
    if p.is_file():
        return p
    hits = list(LORA_DIR.rglob(Path(rel).name))
    return hits[0] if hits else None


def check_assets(template=TEMPLATE):
    add("PASS" if RUNNER.is_file() else "FAIL", "runner",
        str(RUNNER) if RUNNER.is_file() else f"缺失: {RUNNER}")
    template = Path(template)
    if not template.is_file():
        add("FAIL", "模板", f"缺失: {template}")
        return
    try:
        json.loads(template.read_text(encoding="utf-8"))
    except Exception as e:
        add("FAIL", "模板", f"解析失败: {e}")
        return
    add("PASS", "模板", f"{template.name}（仅作格式兜底，配置以任务 JSON 为准）")


def check_config(base, lora):
    """配置门：底模 ↔ 角色档必须显式指定且同层同架构。"""
    bp = find_base(base)
    if not bp:
        add("FAIL", "底模", f"找不到 {base}（查 diffusion_models / unet）")
        return
    b_arch, b_layers = LO.probe(bp)
    add("PASS" if b_arch == "anima" else "FAIL", "底模",
        f"{lo_tag(b_arch, b_layers)} · {bp.name}"
        + ("" if b_arch == "anima" else " —— 不是 Anima 架构，本线出图模板不认"))

    lp = find_lora(lora)
    if not lp:
        add("FAIL", "角色档", f"找不到 {lora}（查 loras 目录）")
        return
    l_arch, l_layers = LO.probe(lp)
    if l_arch != "anima":
        add("FAIL", "角色档", f"{lo_tag(l_arch, l_layers)} · {lora} "
                             "—— 不是 Anima 架构，挂上去等于没角色")
        return
    add("PASS", "角色档", f"{lo_tag(l_arch, l_layers)} · {lora}（强度由 character_strength 给，默认 1.0、可调 0.80~1.00）")

    if b_layers == l_layers:
        add("PASS", "底模/角色档配对", f"同为 {b_layers} 层")
    else:
        add("FAIL", "底模/角色档配对",
            f"底模={b_layers}层 / 角色档={l_layers}层 —— 错配静默失效（不报错、图里没角色）")


def lo_tag(arch, layers):
    return LO.tag(arch, layers)


def check_cards(pairs):
    """所选模型旁必须能读到说明牌——触发词/强度/写法全在里面，不许自己编。"""
    for label, p in pairs:
        if not p:
            continue
        card = LO.card_path(p)
        if card:
            add("PASS", f"{label}说明牌", f"{card.name}（{card.stat().st_size // 1024} KB）")
        else:
            add("WARN", f"{label}说明牌",
                f"{p.name}.txt 不存在 —— 触发词只能猜，先把卡补上或询问项目方")


def check_style_shelf():
    if not LORA_DIR.is_dir():
        add("WARN", "风格档目录", f"不存在: {LORA_DIR}")
        return set()
    names = {p.name for p in LORA_DIR.glob("stylev2_*_final.safetensors")}
    if names:
        short = sorted(n.replace("stylev2_", "").replace("_final.safetensors", "") for n in names)
        add("INFO", "可用风格档", ", ".join(short))
    else:
        add("WARN", "可用风格档", "目录里没有 stylev2_*_final.safetensors")
    return names


def check_style_arg(style, shelf):
    """--style 支持三种写法：短名 brush3 / 带层后缀 brush3_28 / 完整门牌 xxx.safetensors。"""
    if not style:
        return
    cands = []
    if style.endswith(".safetensors"):
        cands.append(style)
    else:
        cands += [f"stylev2_{style}_final.safetensors",
                  f"stylev2_{style}_28_final.safetensors"]
    for target in cands:
        if target in shelf:
            add("PASS", "指定风格档", target)
            return
    add("FAIL", "指定风格档",
        f"找不到 {' / '.join(cands)}（门牌规范 stylev2_<名>[_28]_final）")


def check_comfy():
    """@return free_mb or None"""
    try:
        with urllib.request.urlopen(COMFY + "/system_stats", timeout=3) as r:
            data = json.loads(r.read())
    except Exception as e:
        add("FAIL", "ComfyUI 8188", f"不可达：{e} —— 先起 {H3 / 'launch_official.bat'}")
        return None
    dev = (data.get("devices") or [{}])[0]
    total = dev.get("vram_total") or 0
    free = dev.get("vram_free") or 0
    if total:
        add("PASS", "ComfyUI 8188",
            f"在线 · {dev.get('name', 'GPU')} · 空闲 {free / 1048576:.0f}/{total / 1048576:.0f} MiB")
        return free / 1048576
    add("PASS", "ComfyUI 8188", "在线（未取到显存字段）")
    return None


def check_queue():
    try:
        with urllib.request.urlopen(COMFY + "/queue", timeout=3) as r:
            q = json.loads(r.read())
    except Exception:
        return
    running = len(q.get("queue_running") or [])
    pending = len(q.get("queue_pending") or [])
    if running or pending:
        add("WARN", "出图队列", f"running={running} pending={pending} —— 串行纪律：等排空再提交")
    else:
        add("PASS", "出图队列", "空闲")


def check_nvidia():
    try:
        out = subprocess.run(
            ["nvidia-smi", "--query-gpu=memory.total,memory.used",
             "--format=csv,noheader,nounits"],
            capture_output=True, text=True, timeout=8)
        line = (out.stdout or "").strip().splitlines()[0]
        total, used = [int(x.strip()) for x in line.split(",")[:2]]
    except Exception:
        return
    if used > VRAM_WARN_MB:
        add("WARN", "显存占用", f"已用 {used}/{total} MiB —— 超过 {VRAM_WARN_MB} 警告线")
    else:
        add("PASS", "显存占用", f"已用 {used}/{total} MiB")


def report():
    print("仿图预检 · comfyui-fangtu-i2t2i")
    print("-" * 72)
    for status, name, detail in rows:
        print(f"[{status:<5}] " + LO.pad(name, 18) + detail)
    print("-" * 72)


def main():
    ap = argparse.ArgumentParser(description="仿图技能预检（底模+角色档必须指定）")
    ap.add_argument("--base", help="底模文件名，如 Anima-2.9B-preview-v1.safetensors")
    ap.add_argument("--lora", help="角色档相对路径，如 01_character/<TARGET_CHAR>-anima-v3final.safetensors")
    ap.add_argument("--style", help="要挂的风格档短名，如 brush3")
    ap.add_argument("--template", default=str(TEMPLATE), help="模板工作流 JSON")
    args = ap.parse_args()

    add("PASS" if PY.is_file() else "FAIL", "出图 python",
        str(PY) if PY.is_file() else f"缺失: {PY}")

    # 配置门：缺一项就停在这，绝不回落到默认值
    if not (args.base and args.lora):
        missing = " / ".join(k for k, v in (("--base 底模", args.base),
                                            ("--lora 角色档", args.lora)) if not v)
        add("BLOCK", "配置门", f"未指定 {missing}")
        report()
        print("结论：配置未指定 —— 仿图必须先由项目负责人选定底模与角色档，不许用默认值。")
        print("下一步：跑 list_options.py 出候选清单 → 请项目负责人选 → 带 --base/--lora 重跑预检")
        return 2

    check_config(args.base, args.lora)
    check_cards([("底模", find_base(args.base)), ("角色档", find_lora(args.lora))])
    check_assets(args.template)
    shelf = check_style_shelf()
    check_style_arg(args.style, shelf)
    free_mb = check_comfy()
    if free_mb is not None:
        check_queue()
    check_nvidia()

    report()
    fails = sum(1 for r in rows if r[0] == "FAIL")
    warns = sum(1 for r in rows if r[0] == "WARN")
    if fails:
        print(f"结论：{fails} 项硬失败，先处理再开跑" + (f"（另有 {warns} 项警告）" if warns else ""))
        return 1
    print("\n任务 JSON 必带这两行（缺了 runner 直接拒跑）：")
    print(f'  "base_model": "{args.base}"')
    print(f'  "character_lora": "{args.lora}"')
    if warns:
        print(f"\n结论：可以开跑，但有 {warns} 项警告需留意（串行、一次一张）")
    else:
        print("\n结论：全部通过，可以开跑（串行、一次一张）")
    return 0


if __name__ == "__main__":
    sys.exit(main())

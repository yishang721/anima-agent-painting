#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""仿图配置候选清单：列出可选的底模 / 角色档 / 风格档 / 其他 LoRA，
并直接从 safetensors 头读出「架构 + 层数」，用于判断能不能配对。

为什么读文件头而不是看文件名：文件名会骗人（anima13 其实是 28 层，
illv3final 是 SDXL 架构不是 Anima）。只有 block 编号是事实。

用法:
    python list_options.py              # 底模 + 角色档 + 风格档（日常够用）
    python list_options.py --all        # 连 03~05 其他类一起列出
    python list_options.py --card "01_character/<TARGET_CHAR>-anima-v3final.safetensors" \
                            "Anima-2.9B-preview-v1.safetensors"
                                        # 抽看说明牌：触发词/强度/配对底模/写法/采样/红线
    python list_options.py --json       # 机器可读

模型旁的 `<文件名>.txt` 是说明牌，**触发词、强度口径、配对底模、写法要求**都写在里面，
出图前必须读，不许自己编触发词。本脚本的 `--card` 只抽关键几行，要看全文直接 Read。

退出码: 0 正常 / 1 目录缺失
"""
import argparse
import json
import re
import struct
import sys
import unicodedata
from pathlib import Path

COMFY = Path(r"<COMFY_SUITE>\H3\ComfyUI-MiniMaxH3-Turbo\ComfyUI\models")
BASE_DIRS = [COMFY / "diffusion_models", COMFY / "unet"]
LORA_DIR = COMFY / "loras"

# LoRA 的 key 是 lora_unet_blocks_0_xxx，底模的 key 是 blocks.0.xxx ——下划线与点都要认
BLOCK_RE = re.compile(r"blocks?[._](\d+)[._]")
# SDXL / Illustrious / Pony 用 UNet 命名，和 Anima 的 DiT block 命名不同
SDXL_RE = re.compile(r"(input_blocks|output_blocks|down_blocks|up_blocks|middle_block)")


def pad(text, width):
    """按显示宽度左对齐（中文算 2 列），让菜单列不歪。"""
    text = str(text)
    shown = sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in text)
    return text + " " * max(0, width - shown)



def read_header(path):
    """只读 safetensors 头，返回 key 列表；失败返回 None。"""
    try:
        with open(path, "rb") as fh:
            n = struct.unpack("<Q", fh.read(8))[0]
            if n <= 0 or n > 200 * 1024 * 1024:
                return None
            return list(json.loads(fh.read(n)).keys())
    except Exception:
        return None


def probe(path):
    """-> (arch, layers)。arch: anima / sdxl / unknown；layers: int 或 None"""
    keys = read_header(path)
    if keys is None:
        return "unknown", None
    sample = "\n".join(keys[:4000])
    if SDXL_RE.search(sample):
        return "sdxl", None
    idx = [int(m.group(1)) for k in keys if (m := BLOCK_RE.search(k))]
    if idx:
        return "anima", max(idx) + 1
    return "unknown", None


def scan_bases():
    out = []
    for d in BASE_DIRS:
        if not d.is_dir():
            continue
        for p in sorted(d.glob("*.safetensors")):
            if p.name.lower().startswith("minimax"):  # 视频底模，与本线无关
                continue
            arch, layers = probe(p)
            out.append({"path": p.name, "dir": d.name, "arch": arch, "layers": layers,
                        "card": card_path(p) is not None})
    return out


def scan_loras():
    out = []
    if not LORA_DIR.is_dir():
        return out
    for p in sorted(LORA_DIR.rglob("*.safetensors")):
        rel = p.relative_to(LORA_DIR).as_posix()
        group = rel.split("/")[0] if "/" in rel else "(根目录)"
        arch, layers = probe(p)
        out.append({"path": rel, "group": group, "arch": arch, "layers": layers,
                    "mb": round(p.stat().st_size / 1048576),
                    "card": card_path(p) is not None})
    return out


def tag(arch, layers):
    if arch == "sdxl":
        return "SDXL"
    if arch == "anima" and layers:
        return f"Anima {layers}L"
    return arch.upper()


def show_bases(bases):
    print("\n【底模】diffusion_models  (选 1 个)")
    print("  " + pad("#", 4) + pad("文件名", 44) + pad("层数/架构", 14) + pad("卡", 4))
    for i, b in enumerate(bases, 1):
        print("  " + pad(i, 4) + pad(b["path"], 44) + pad(tag(b["arch"], b["layers"]), 14)
              + pad("有" if b["card"] else "-", 4))


def show_loras(loras, groups, title):
    sel = [x for x in loras if x["group"] in groups]
    if not sel:
        return
    print(f"\n【{title}】")
    print("  " + pad("#", 4) + pad("相对路径", 54) + pad("层数/架构", 14)
          + pad("大小", 8) + pad("卡", 4))
    for i, x in enumerate(sel, 1):
        print("  " + pad(i, 4) + pad(x["path"], 54) + pad(tag(x["arch"], x["layers"]), 14)
              + pad(f"{x['mb']}MB", 8) + pad("有" if x["card"] else "-", 4))


def show_pairing(bases, loras):
    anima_bases = [b for b in bases if b["arch"] == "anima"]
    chars = [x for x in loras if x["group"] == "01_character" and x["arch"] == "anima"]
    if not anima_bases or not chars:
        return
    print("\n【配对表】底模层数 -> 可用的同层角色档（跨层会静默失效，图里没角色）")
    for b in anima_bases:
        mates = [c["path"] for c in chars if c["layers"] == b["layers"]]
        mark = mates or ["(无同层角色档 — 选它等于没有角色)"]
        print(f"  {b['path']}  [{b['layers']}L]")
        for m in mark:
            print(f"      -> {m}")
    alien = [x for x in loras if x["group"] == "01_character" and x["arch"] != "anima"]
    if alien:
        print("  注意：以下角色档不是 Anima 架构，不能挂 Anima 底模：")
        for x in alien:
            print(f"      x  {x['path']}  [{tag(x['arch'], x['layers'])}]")


def card_path(model_path):
    """模型旁的说明牌约定：<模型文件名>.txt（与 .safetensors 同名）"""
    p = Path(model_path)
    for cand in (p.with_suffix(p.suffix + ".txt"), p.with_suffix(".txt")):
        if cand.is_file():
            return cand
    return None


# 从说明牌里优先抽这几类信息；顺序即显示顺序。(标签, 严格匹配, 兜底匹配)
CARD_KEYS = [
    ("触发词", re.compile(r"触发词\s*[=:：]|核心触发词|trainedWords|trigger\s*_?words?"),
     re.compile(r"触发词|trainedWords|trigger")),
    ("质量/元标签", re.compile(r"核心质量|元标签|质量标签|highres|absurdres"),
     re.compile(r"核心质量|元标签|质量标签")),
    ("强度", re.compile(r"强度\s*[=:：]|强度口径|推荐\s*LoRA\s*权重|LoRA 权重|strength_model"),
     re.compile(r"强度")),
    ("配对底模", re.compile(r"底模\s*[=:：]|配套底模|只能和|只能与"),
     re.compile(r"底模|配套")),
    ("提示词写法", re.compile(r"提示词格式|吃什么话|不吃|标签流|自然语言|画师.*@"),
     re.compile(r"写法|提示词格式")),
    ("采样参数", re.compile(r"采样器|调度器|步数|CFG|cfg|分辨率"),
     re.compile(r"采样|CFG|步数")),
    ("红线", re.compile(r"红线|静默失效|不能挂"), re.compile(r"红线|静默失效")),
]


def show_card(model):
    """打印模型说明牌的关键段（不全量刷屏）。"""
    p = None
    for d in BASE_DIRS:
        if (d / model).is_file():
            p = d / model
            break
    if p is None and (LORA_DIR / model).is_file():
        p = LORA_DIR / model
    if p is None:
        print(f"\n[无此模型] {model}")
        return
    card = card_path(p)
    if card is None:
        print(f"\n[{model}] 没有说明牌（{p.name}.txt 不存在）——触发词只能靠文件名/作者页猜，"
              "询问项目方要不要先补卡")
        return
    text = card.read_text(encoding="utf-8", errors="replace")
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    print(f"\n===== 说明牌 {card.name}（{len(text) // 1024} KB）=====")
    hit = set()
    for label, strict, loose in CARD_KEYS:
        picked = [ln for ln in lines if strict.search(ln) and ln not in hit][:3]
        if not picked:  # 严格没命中就用宽松规则兜
            picked = [ln for ln in lines if loose.search(ln) and ln not in hit][:3]
        for ln in picked:
            hit.add(ln)
        if picked:
            print(f"[{label}]")
            for ln in picked:
                print("   " + (ln if len(ln) <= 220 else ln[:220] + " …"))
    if not hit:
        print("   （关键词一条没命中——这张卡格式特殊，直接读原文件）")
    print(f"   如需全文：Read {card}")


def main():
    ap = argparse.ArgumentParser(description="仿图配置候选清单 / 模型说明牌速查")
    ap.add_argument("--all", action="store_true", help="列出 03~05 其他类 LoRA")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    ap.add_argument("--card", nargs="+", metavar="模型",
                    help="抽看这些模型旁的说明牌（触发词/强度/底模/写法/采样/红线）")
    args = ap.parse_args()

    if args.card:
        for m in args.card:
            show_card(m)
        return 0

    if not COMFY.is_dir():
        print(f"[FAIL] 找不到 models 目录：{COMFY}", file=sys.stderr)
        return 1

    bases = scan_bases()
    loras = scan_loras()

    if args.json:
        print(json.dumps({"bases": bases, "loras": loras}, ensure_ascii=False, indent=2))
        return 0

    print("仿图配置候选（底模 + 角色档 必须由项目方指定，本清单只列事实）")
    print("=" * 78)
    show_bases(bases)
    show_loras(loras, {"01_character"}, "角色档 01_character  (选 1 个)")
    show_loras(loras, {"02_style"}, "风格档 02_style  (可选 0~2 个叠加)")
    if args.all:
        rest = sorted({x["group"] for x in loras} - {"01_character", "02_style"})
        for g in rest:
            show_loras(loras, {g}, f"其他 {g}")
    else:
        rest = sorted({x["group"] for x in loras} - {"01_character", "02_style"})
        if rest:
            cnt = {g: sum(1 for x in loras if x["group"] == g) for g in rest}
            print("\n【其他类】" + "  ".join(f"{g}({cnt[g]})" for g in rest)
                  + "   —— 加 --all 展开")
    show_pairing(bases, loras)
    print("\n选定后写进任务 JSON（两个字段都必填，缺了 runner 直接拒跑）：")
    print('  "base_model": "<底模文件名>"')
    print('  "character_lora": "01_character/<角色档>"')
    return 0


if __name__ == "__main__":
    sys.exit(main())

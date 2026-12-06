#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Anima LoRA 训练预检：一条命令 30 秒查完，绿了才准开跑。

查这些：
  1. 训练 venv / 训练器 / lora 网络模块在位
  2. 底模文件在位 + **层数探针**（读 safetensors 头：block 最大编号 +1）
  3. 角色档在位 + 层数探针 + 与底模**配对**（不同层 = 静默失效）
  4. 数据集「图 ↔ txt」成对率（可选 --verify-images 逐张 PIL 验完整性）
  5. 步数账（总步数 = 图数 × rep × epochs / batch，区间 1500~5000）
  6. 磁盘剩余（每档 ~792MB × 2 件 × 档数）
  7. 8188 是否被占（训练与出图互斥）
  8. GPU 是否空闲、显存可用（双红线：占用 ≤7400MiB、系统内存留 ≥2G）

用法：
  python preflight.py --base anima_baseV10.safetensors \
                      --character <TARGET_CHAR>_anima28.safetensors \
                      --datasets brush3_style,brush4_style \
                      --epochs brush3_style=4,brush4_style=16
  python preflight.py --job "…/training_jobs/style_v28_261025"   # 按作业目录反查全部

退出码：0 = 通过（可能有 WARN）｜1 = 硬失败 ｜2 = 配置未指定（没请项目方选底模）
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import socket
import struct
import subprocess
import sys

AKI = r"<DRAW_ROOT>\sd-webui-aki"
VER = os.path.join(AKI, "anima-stack")
AN = os.path.join(VER, "anima-trainer")
MODEL_DIR = os.path.join(VER, "model")
OUTPUT_DIR = os.path.join(AN, "output")
LORA_DIR = os.path.join(VER, "models", "loras")
DATASET_DIR = os.path.join(AN, "datasets")
H3_LORAS = r"<COMFY_SUITE>\H3\ComfyUI-MiniMaxH3-Turbo\ComfyUI\models\loras"
PY = os.path.join(AN, "venv", "Scripts", "python.exe")

IMG_EXT = (".png", ".jpg", ".jpeg", ".webp", ".bmp")
OK, WARN, BAD = "[ OK ]", "[WARN]", "[FAIL]"
_fail = 0
_warn = 0


def say(tag, msg):
    global _fail, _warn
    if tag is BAD:
        _fail += 1
    elif tag is WARN:
        _warn += 1
    print(f"{tag} {msg}")


# ---------- safetensors 头探测 ----------

BLOCK_RE = re.compile(r"blocks?[._](\d+)[._]")
SDXL_HINT = ("input_blocks", "output_blocks", "down_blocks", "up_blocks")


def probe(path):
    """读 safetensors 头 -> (arch, layers, n_tensors)。arch: DiT / SDXL / unknown。"""
    with open(path, "rb") as f:
        raw = f.read(8)
        if len(raw) < 8:
            raise ValueError("文件太短，不是 safetensors")
        n = struct.unpack("<Q", raw)[0]
        if n <= 0 or n > 200 * 1024 * 1024:
            raise ValueError(f"头长度异常 {n}，可能不是 safetensors 或文件损坏")
        hdr = json.loads(f.read(n))
    keys = [k for k in hdr if k != "__metadata__"]
    mx = -1
    for k in keys:
        m = BLOCK_RE.search(k)
        if m:
            mx = max(mx, int(m.group(1)))
    low = " ".join(keys).lower()
    if any(h in low for h in SDXL_HINT):
        return "SDXL", 0, len(keys)
    if mx >= 0:
        return "DiT", mx + 1, len(keys)
    return "unknown", 0, len(keys)


def resolve_model(name):
    """文件名或绝对路径 -> 绝对路径；找不到返回 None。"""
    if not name:
        return None
    if os.path.isabs(name) and os.path.exists(name):
        return name
    for d in (MODEL_DIR, LORA_DIR, H3_LORAS, OUTPUT_DIR):
        p = os.path.join(d, name)
        if os.path.exists(p):
            return p
    # 角色档常见在 output/<同名目录>/<同名>.safetensors
    stem = os.path.splitext(os.path.basename(name))[0]
    p = os.path.join(OUTPUT_DIR, stem, stem + ".safetensors")
    if os.path.exists(p):
        return p
    for root in (OUTPUT_DIR, LORA_DIR, H3_LORAS):
        if not os.path.isdir(root):
            continue
        for dp, _, fns in os.walk(root):
            if os.path.basename(name) in fns:
                return os.path.join(dp, os.path.basename(name))
    return None


# ---------- 各段检查 ----------

def check_env():
    if os.path.exists(PY):
        say(OK, f"训练 venv: {PY}")
    else:
        say(BAD, f"训练 venv 不在: {PY}")
    for rel in ("anima_train_network.py", os.path.join("networks", "lora_anima.py")):
        p = os.path.join(AN, rel)
        say(OK if os.path.exists(p) else BAD, f"训练器 {rel} {'在位' if os.path.exists(p) else '缺失'}")
    # accelerate 是否可导入
    try:
        out = subprocess.run([PY, "-c", "import accelerate,sys;print(accelerate.__version__)"],
                             capture_output=True, text=True, timeout=60)
        if out.returncode == 0:
            say(OK, f"accelerate {out.stdout.strip()}")
        else:
            say(BAD, "accelerate 导入失败: " + (out.stderr or "")[-200:])
    except Exception as e:
        say(BAD, f"accelerate 自检异常: {e!r}")


def check_models(base, character):
    base_p = resolve_model(base)
    char_p = resolve_model(character)
    base_layers = char_layers = None
    if not base_p:
        say(BAD, f"底模找不到: {base}")
    else:
        try:
            arch, layers, n = probe(base_p)
        except Exception as e:
            arch, layers, n = "unknown", 0, 0
            say(BAD, f"底模头读不了: {e!r}")
        if arch == "SDXL":
            say(BAD, f"底模是 SDXL 架构（{n} 张量），Anima 线不能用: {os.path.basename(base_p)}")
        elif arch == "unknown":
            say(BAD, f"底模没有 DiT block（{n} 张量）——多半是文本编码器/VAE，不能当 dit_path: "
                     f"{os.path.basename(base_p)}")
        else:
            base_layers = layers
            say(OK, f"底模 {os.path.basename(base_p)} = {layers} 层 DiT")
    if not char_p:
        say(BAD, f"角色档找不到: {character}")
    else:
        try:
            arch, layers, n = probe(char_p)
        except Exception as e:
            arch, layers, n = "unknown", 0, 0
            say(BAD, f"角色档头读不了: {e!r}")
        if arch == "SDXL":
            say(BAD, f"角色档是 SDXL 架构，Anima 线挂不上: {os.path.basename(char_p)}")
        elif layers:
            char_layers = layers
            say(OK, f"角色档 {os.path.basename(char_p)} = {layers} 层 / {n} 张量")
        else:
            say(WARN, f"角色档层数探不出（{n} 张量）: {os.path.basename(char_p)}")
    if base_layers and char_layers:
        if base_layers == char_layers:
            say(OK, f"配对通过：底模与角色档同为 {base_layers} 层")
        else:
            say(BAD, f"配对失败：底模 {base_layers} 层 vs 角色档 {char_layers} 层 —— 混层必静默失效")
    return base_p, char_p, base_layers


def read_dataset_toml(p):
    """极简 dataset toml 读取：只要 image_dir / num_repeats / batch_size / resolution。"""
    try:
        import tomllib
    except ImportError:
        return {}
    try:
        with open(p, "rb") as f:
            d = tomllib.load(f)
    except Exception:
        return {}
    out = {"subsets": []}
    for ds in d.get("datasets", []):
        out["batch_size"] = ds.get("batch_size", 1)
        out["resolution"] = ds.get("resolution")
        for sub in ds.get("subsets", []):
            out["subsets"].append({"image_dir": sub.get("image_dir", ""),
                                   "num_repeats": sub.get("num_repeats", 1)})
    return out


def check_dataset(ds_name, epochs=None, verify_images=False):
    """dataset 目录（图+txt 成对）。返回 (图数, 总步数 or None)。"""
    d = os.path.join(DATASET_DIR, ds_name)
    if not os.path.isdir(d):
        say(BAD, f"数据集目录不存在: {d}")
        return 0, None
    files = os.listdir(d)
    imgs = [f for f in files if f.lower().endswith(IMG_EXT)]
    txts = {os.path.splitext(f)[0] for f in files if f.lower().endswith(".txt")}
    stems = {os.path.splitext(f)[0] for f in imgs}
    miss_txt = sorted(stems - txts)
    orphan_txt = sorted(txts - stems)
    if not imgs:
        say(BAD, f"{ds_name}: 一张图都没有")
        return 0, None
    if miss_txt or orphan_txt:
        say(WARN, f"{ds_name}: 图 {len(imgs)} / txt {len(txts)} —— 缺 txt {len(miss_txt)} 张"
                  f"（前 3: {miss_txt[:3]}），多出 txt {len(orphan_txt)} 个（前 3: {orphan_txt[:3]}）")
    else:
        say(OK, f"{ds_name}: 图 {len(imgs)} 张，图↔txt 100% 成对")
    if verify_images:
        try:
            from PIL import Image
            broken = []
            for f in imgs:
                try:
                    with Image.open(os.path.join(d, f)) as im:
                        im.verify()
                except Exception:
                    broken.append(f)
            if broken:
                say(WARN, f"{ds_name}: {len(broken)} 张图读不开（训练前移出）: {broken[:3]}")
            else:
                say(OK, f"{ds_name}: {len(imgs)} 张图完整性通过")
        except ImportError:
            say(WARN, "Pillow 不可用，跳过图片完整性校验")
    steps = None
    if epochs:
        steps = len(imgs) * epochs  # rep=1 / batch=1 时
        if 1500 <= steps <= 5000:
            say(OK, f"{ds_name}: {epochs} epoch × {len(imgs)} 张 = {steps} 步（区间内）")
        else:
            say(WARN, f"{ds_name}: {epochs} epoch × {len(imgs)} 张 = {steps} 步，"
                      f"落在 1500~5000 区间外，找项目负责人确认")
    return len(imgs), steps


def check_job(job):
    """按作业目录反查 run toml：底模/角色档/存档纪律/步数账。"""
    if not os.path.isdir(job):
        say(BAD, f"作业目录不存在: {job}")
        return []
    tomls = sorted(f for f in os.listdir(job)
                   if f.endswith("_run.toml") and not f.startswith("dataset_"))
    if not tomls:
        say(BAD, f"{job} 下没有 *_run.toml")
        return []
    say(OK, f"作业目录 {os.path.basename(job)}: {len(tomls)} 份 run toml")
    try:
        import tomllib
    except ImportError:
        say(BAD, "当前 Python 没有 tomllib（需 3.11+）")
        return []
    rows = []
    for fn in tomls:
        p = os.path.join(job, fn)
        with open(p, "rb") as f:
            d = tomllib.load(f)
        m = d.get("model_arguments", {})
        t = d.get("training_arguments", {})
        ds_cfg = d.get("dataset_arguments", {}).get("dataset_config", "")
        epochs = t.get("max_train_epochs")
        save_every = t.get("save_every_n_epochs")
        rows.append({"toml": fn, "dit": m.get("dit_path"), "out": t.get("output_name"),
                     "output_dir": t.get("output_dir"), "epochs": epochs,
                     "save_every": save_every, "dataset": ds_cfg,
                     "ckpt": "network_weights" in d.get("model_arguments", {})
                     or any("network_weights" in x for x in [json.dumps(d)])})
        arch, layers, _ = (None, None, None)
        if m.get("dit_path") and os.path.exists(m["dit_path"]):
            arch, layers, _ = probe(m["dit_path"])
        tag = OK if arch == "DiT" and layers else BAD
        say(tag, f"{fn}: dit={os.path.basename(str(m.get('dit_path')))} "
                 f"({layers or '?'} 层) out={t.get('output_name')} "
                 f"epochs={epochs} save_every={save_every}")
        if save_every is None:
            say(OK, f"{fn}: 存档 = 只留 final（无中间档）")
        elif epochs and int(save_every) >= int(epochs):
            say(OK, f"{fn}: save_every={save_every} ≥ epochs={epochs}，实际只出 final")
        else:
            say(WARN, f"{fn}: save_every={save_every} < epochs={epochs} —— 会多留中间档"
                      f"（只留 final 就删掉这一行）")
        if not os.path.exists(ds_cfg):
            say(BAD, f"{fn}: dataset_config 不存在 -> {ds_cfg}")
        else:
            info = read_dataset_toml(ds_cfg)
            for sub in info.get("subsets", []):
                img_dir = sub.get("image_dir", "")
                if os.path.isdir(img_dir):
                    n = len([f for f in os.listdir(img_dir) if f.lower().endswith(IMG_EXT)])
                    steps = n * sub.get("num_repeats", 1) * int(epochs or 0)
                    flag = "区间内" if 1500 <= steps <= 5000 else "区间外"
                    say(OK if flag == "区间内" else WARN,
                        f"  步数账 {os.path.basename(img_dir)}: {n} 张 × rep{sub.get('num_repeats',1)} "
                        f"× {epochs}ep = {steps} 步（{flag}）")
                else:
                    say(BAD, f"  数据集目录不存在: {img_dir}")
    return rows


def check_disk(n_styles, saves_per_style=2, gb_per_save=0.792):
    need = n_styles * saves_per_style * gb_per_save
    total, used, free = shutil.disk_usage(VER)
    free_gb = free / 1024 ** 3
    say(OK if free_gb > need * 1.5 else WARN,
        f"D 盘剩余 {free_gb:.0f} GB；本次预计 {need:.1f} GB"
        f"（{n_styles} 档 × {saves_per_style} 件 × {gb_per_save}GB）")


def port_busy(port=8188):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.5)
        return s.connect_ex(("127.0.0.1", port)) == 0


def check_gpu():
    def run(q):
        return subprocess.run(["nvidia-smi", f"--query-gpu={q}", "--format=csv,noheader,nounits"],
                              capture_output=True, text=True, timeout=30).stdout.strip()
    try:
        mem = run("memory.total,memory.used,memory.free").split(",")
        total, used, free = (int(float(x)) for x in mem[:3])
        util = run("utilization.gpu")
        say(OK if used <= 7400 else WARN,
            f"GPU 显存 总{total} / 已用{used} / 空闲{free} MiB，利用率 {util}%"
            f"{'（红线 7400）' if used > 7400 else ''}")
        if used > 500:
            procs = run("name").splitlines()
            say(WARN, f"GPU 上有进程占用 {used} MiB —— 训练前先确认没有残留（{procs[:2]}）")
    except Exception as e:
        say(WARN, f"nvidia-smi 查不到: {e!r}")
    # 系统内存：留 ≥2G
    try:
        out = subprocess.run(["powershell", "-NoProfile", "-Command",
                              "(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory"],
                             capture_output=True, text=True, timeout=60).stdout.strip()
        free_mb = int(out) / 1024
        say(OK if free_mb >= 2048 else WARN,
            f"系统内存可用 {free_mb:.0f} MiB（红线 ≥2048）")
    except Exception:
        pass


def check_mutex():
    if port_busy(8188):
        say(WARN, "8188 有监听 —— ComfyUI 开着，训练与出图互斥，先关掉")
    else:
        say(OK, "8188 无监听（训练独占）")


def main():
    ap = argparse.ArgumentParser(description="Anima LoRA 训练预检")
    ap.add_argument("--base", help="底模文件名或绝对路径（必填，项目负责人选）")
    ap.add_argument("--character", help="角色档文件名（配对校验用）")
    ap.add_argument("--datasets", help="逗号分隔的数据集目录名")
    ap.add_argument("--epochs", help="逗号分隔 name=epochs，用于步数账")
    ap.add_argument("--job", help="已有作业目录：按其 run toml 全量反查")
    ap.add_argument("--verify-images", action="store_true", help="逐张 PIL 验图片完整性（慢）")
    a = ap.parse_args()

    print("=" * 66)
    print("Anima LoRA 训练预检")
    print("=" * 66)

    if not a.base and not a.job:
        say(BAD, "没给 --base：底模必须由项目负责人选定，本技能不设默认值")
        print("\n先跑清单把候选摊给项目负责人：python scripts/list_bases.py")
        return 2

    check_env()

    if a.job:
        rows = check_job(a.job)
        n_styles = max(1, len(rows))
        base = a.base or (rows[0]["dit"] if rows else None)
        if base:
            check_models(base, a.character or "<TARGET_CHAR>_anima28.safetensors")
        one_each = all(r.get("save_every") is None for r in rows)
        saves = 1 if one_each else 2
    else:
        check_models(a.base, a.character)
        n_styles = 1
        saves = 2
        if a.datasets:
            ep_map = {}
            if a.epochs:
                for item in a.epochs.split(","):
                    if "=" in item:
                        k, v = item.split("=", 1)
                        ep_map[k.strip()] = int(v)
            ds_list = [x.strip() for x in a.datasets.split(",") if x.strip()]
            n_styles = len(ds_list)
            for ds in ds_list:
                check_dataset(ds, ep_map.get(ds), a.verify_images)

    check_disk(n_styles, saves)
    check_mutex()
    check_gpu()

    print("-" * 66)
    if _fail:
        print(f"结论：{_fail} 项硬失败 / {_warn} 项警告 —— 不许开跑")
        return 1
    print(f"结论：通过（{_warn} 项警告）")
    return 0


if __name__ == "__main__":
    sys.exit(main())

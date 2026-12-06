#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""{{JOBNAME}} 收官看门：等 N 档 final 落盘 -> 硬链门牌 -> 起 ComfyUI -> 测试格 -> 重仿 -> 三联 -> 关 ComfyUI

判据 = 每档 final safetensors 真实落盘（**不信 chain.log 的"收工"字样**，有竞态污染前科）。
测试格：{{TEST_DESC}}，seed 42，强度 {{STRENGTHS_TXT}}
落盘：{{TESTDIR}}
用法: python {{SELF}} --run    # 用受管后台任务挂起（--detach 在 WorkBuddy 沙箱会被回收）
"""
import io
import json
import os
import subprocess
import sys
import time
import urllib.request

AN = r"{{AN}}"
JOB = os.path.join(AN, "training_jobs", "{{JOBNAME}}")
H3 = r"{{H3}}"
LORAS = os.path.join(H3, "ComfyUI", "models", "loras")
TESTDIR = r"{{TESTDIR}}"
RUNNER = r"{{RUNNER}}"
PYRUN = r"{{PYRUN}}"
GEN_SCRIPT = r"{{GEN_SCRIPT}}"
TRIPLE_SCRIPT = r"{{TRIPLE_SCRIPT}}"
CARD_SCRIPT = r"{{CARD_SCRIPT}}"
WATCH_LIMIT_MIN = {{WATCH_LIMIT_MIN}}
SUFFIX = "{{SUFFIX}}"
PLATE_PREFIX = "{{PLATE_PREFIX}}"
BASE_MODEL = "{{BASE_MODEL}}"
CHAR_LORA = "{{CHAR_LORA}}"
CHAR_SRC = r"{{CHAR_SRC}}"
STRENGTHS = {{STRENGTHS_PY}}
# (短名, 数据集名, epochs)
STYLES = {{STYLES_PY}}

P1 = ("masterpiece, best quality, score_7, safe, newest, <TARGET_CHAR>, 1boy, solo, male focus, "
      "cat ears, white hair, halo, standing relaxed and looking at the viewer, full body, clean white background")
P2 = ("masterpiece, best quality, score_7, safe, newest, <TARGET_CHAR>, 1boy, solo, male focus, "
      "cat ears, white hair, halo, standing in a lavender field at sunset, warm light, wind, looking at the viewer, upper body")
P3 = ("masterpiece, best quality, score_7, safe, newest, 1boy, solo, male focus, short hair, "
      "holding a stuffed toy, sitting on the floor, looking at the viewer, full body, simple background")


def log(msg):
    with io.open(os.path.join(JOB, "watch.log"), "a", encoding="utf-8") as f:
        f.write(f"[{time.strftime('%F %T')}] {msg}\n")


def api(path, payload=None, timeout=30):
    data = None if payload is None else json.dumps(payload).encode()
    req = urllib.request.Request("http://127.0.0.1:8188" + path, data=data,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def final_of(ds):
    return os.path.join(AN, "output", ds + SUFFIX, ds + SUFFIX + ".safetensors")


def wait_all_finals():
    t0 = time.time()
    while time.time() - t0 < WATCH_LIMIT_MIN * 60:
        if all(os.path.exists(final_of(ds)) for _, ds, _ in STYLES):
            return True
        time.sleep(120)
    return False


def comfy_up():
    """起 ComfyUI：两轮 × 5 分钟。断网/自定义节点初始化慢时多给一次机会。"""
    for attempt in range(2):
        subprocess.Popen(["cmd", "/c", "launch_official.bat"], cwd=H3,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
        for _ in range(60):
            time.sleep(5)
            try:
                api("/system_stats", timeout=5)
                return True
            except Exception:
                continue
        log(f"ComfyUI 第 {attempt + 1} 轮 5 分钟未就绪")
    return False


def comfy_down():
    try:
        out = subprocess.run(["cmd", "/c", "netstat -ano | findstr :8188 | findstr LISTENING"],
                             capture_output=True, text=True).stdout.strip().splitlines()
        if out:
            pid = out[0].split()[-1]
            subprocess.run(["cmd", "/c", f"taskkill /T /F /PID {pid}"], capture_output=True)
            log(f"ComfyUI 已关 (pid {pid})")
    except Exception as e:
        log(f"关 ComfyUI 异常: {e!r}")


def link_plates():
    """final -> ComfyUI 门牌；角色档缺失时顺手补。"""
    plates = []
    if not os.path.exists(os.path.join(LORAS, CHAR_LORA)) and os.path.exists(CHAR_SRC):
        os.link(CHAR_SRC, os.path.join(LORAS, CHAR_LORA))
        log(f"补角色档门牌: {CHAR_LORA}")
    for short, ds, _ in STYLES:
        src = final_of(ds)
        if not os.path.exists(src):
            log(f"警告: {src} 不存在, 跳过 {short}")
            continue
        plate = f"{PLATE_PREFIX}_{short}{SUFFIX}_final.safetensors"
        dst = os.path.join(LORAS, plate)
        if not os.path.exists(dst):
            os.link(src, dst)
            log(f"门牌: {plate} -> {dst}")
        plates.append(plate)
    return plates


def run_card(force=False):
    """说明牌 .txt + 入库台账（每练一份，文件落 project\\docs）。"""
    if not os.path.exists(CARD_SCRIPT):
        log(f"说明牌脚本不在: {CARD_SCRIPT}")
        return
    cmd = [sys.executable, CARD_SCRIPT, "--job", JOB]
    if force:
        cmd.append("--force")
    r = subprocess.run(cmd, capture_output=True, text=True)
    for ln in (r.stdout or "").strip().splitlines()[-6:]:
        log(f"  card| {ln}")
    if r.returncode:
        log(f"  说明牌 rc={r.returncode} {(r.stderr or '')[-300:]}")


def gen(tasks):
    ok, fail = [], []
    for t in tasks:
        if os.path.exists(t["out_path"]) and os.path.getsize(t["out_path"]) > 0:
            ok.append(t["name"])
            continue
        tp = os.path.join(TESTDIR, f"_task_{t['name']}.json")
        io.open(tp, "w", encoding="utf-8").write(json.dumps(t, ensure_ascii=False))
        try:
            r = subprocess.run([PYRUN, RUNNER, tp], capture_output=True, text=True, timeout=900)
            rc = r.returncode
            tail = (r.stdout or r.stderr)[-200:]
        except subprocess.TimeoutExpired:
            rc, tail = 4, "timeout"
        if rc == 0:
            ok.append(t["name"])
        else:
            fail.append((t["name"], tail))
        log(f"  {t['name']} rc={rc}")
    return ok, fail


def main():
    log(f"看门启动 pid={os.getpid()} 等待 {len(STYLES)} 档 final")
    if not wait_all_finals():
        log("等待超时, 退出")
        return
    log("final 全部落盘, 开始收官")
    plates = link_plates()
    log(f"门牌完成: {len(plates)} 个")
    # 门牌旁边写说明牌（介绍 / 触发词 / 推荐提示词）+ 当批入库台账
    run_card()
    if not comfy_up():
        log("ComfyUI 起不来, 放弃测试格")
        return
    log("ComfyUI 已就绪")

    os.makedirs(TESTDIR, exist_ok=True)
    tasks = []
    for short, ds, _ in STYLES:
        plate = f"{PLATE_PREFIX}_{short}{SUFFIX}_final.safetensors"
        for pname, prompt in (("白底站姿", P1), ("薰衣草田", P2), ("纯风格", P3)):
            for st in STRENGTHS:
                tasks.append({
                    "name": f"{short}{SUFFIX}_final_{pname}_s{int(st*10)}",
                    "prompt": prompt,
                    "base_model": BASE_MODEL,
                    "character_lora": CHAR_LORA,
                    "width": 720, "height": 1280, "seed": 42,
                    "loras": [{"name": plate, "strength": st}],
                    "out_path": os.path.join(TESTDIR, "测试格",
                                             f"styletest_{short}{SUFFIX}_final_{pname}_s{int(st*10)}.png"),
                })
    ok, fail = gen(tasks)
    log(f"测试格完成: 成功 {len(ok)} / 失败 {len(fail)}")
    for n, t in fail[:5]:
        log(f"  失败 {n}: {t}")

    # 重仿强度标定（脚本自己判断 ComfyUI 是否已起，不重复启停）
    if os.path.exists(GEN_SCRIPT):
        r = subprocess.run([sys.executable, GEN_SCRIPT], capture_output=True, text=True)
        log(f"重仿 rc={r.returncode} {(r.stdout or '')[-200:]}")
    comfy_down()
    if os.path.exists(TRIPLE_SCRIPT):
        r = subprocess.run([sys.executable, TRIPLE_SCRIPT], capture_output=True, text=True)
        log(f"三联 rc={r.returncode} {(r.stdout or '')[-200:]}")
    # 台账回填验证张数（说明牌内容不变，只刷台账/计数）
    run_card(force=True)
    log("收官完毕")


if __name__ == "__main__":
    if "--detach" in sys.argv:
        out = io.open(os.path.join(JOB, "watch_boot.log"), "a", encoding="utf-8")
        subprocess.Popen([sys.executable, os.path.abspath(__file__), "--run"],
                         stdout=out, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                         creationflags=subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP)
        print("watcher detached")
    elif "--run" in sys.argv:
        main()

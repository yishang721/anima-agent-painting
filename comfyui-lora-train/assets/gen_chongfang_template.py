# -*- coding: utf-8 -*-
"""{{JOBNAME}} 重仿强度标定：5 胜出组 WD14 任务的原提示词 + 原画幅 + seed42
× {{N_STYLE}} 档 × 强度 {{STRENGTHS_TXT}} = {{N_TASK}} 张
ComfyUI 若已在跑则复用、不重复启停（收官看门会先起好）。
已存在的成品自动跳过（断点续跑）。日志 {{GENLOG}}
"""
import io
import json
import os
import subprocess
import time
import urllib.request

AKI = r"<DRAW_ROOT>\sd-webui-aki"
TEST = r"{{TESTDIR}}"
TASKS = r"{{TASKS}}"
OUTD = os.path.join(TEST, "重仿_5组")
RUNNER = r"{{RUNNER}}"
PYRUN = r"{{PYRUN}}"
H3 = r"{{H3}}"
GENLOG = os.path.join(TEST, "重仿_gen.log")
BASE_MODEL = "{{BASE_MODEL}}"
CHAR_LORA = "{{CHAR_LORA}}"
PLATE_PREFIX = "{{PLATE_PREFIX}}"
SUFFIX = "{{SUFFIX}}"
STRENGTHS = {{STRENGTHS_PY}}
FIVE = {{FIVE_PY}}
STYLES = {{STYLES_PY}}


def log(msg):
    with io.open(GENLOG, "a", encoding="utf-8") as f:
        f.write(f"[{time.strftime('%F %T')}] {msg}\n")


def api(path, timeout=10):
    req = urllib.request.Request("http://127.0.0.1:8188" + path)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def comfy_running():
    try:
        api("/system_stats", timeout=3)
        return True
    except Exception:
        return False


def comfy_up():
    subprocess.Popen(["cmd", "/c", "launch_official.bat"], cwd=H3,
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                     creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
    for _ in range(60):
        time.sleep(5)
        if comfy_running():
            return True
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


def main():
    os.makedirs(OUTD, exist_ok=True)
    started_by_me = False
    if not comfy_running():
        log("ComfyUI 未起，自行拉起")
        if not comfy_up():
            log("ComfyUI 起不来, 放弃重仿")
            return 1
        started_by_me = True
    log(f"重仿启动: {len(FIVE)} 组 × {len(STYLES)} 档 × {len(STRENGTHS)} 强度 = {len(FIVE)*len(STYLES)*len(STRENGTHS)} 张")
    ok = fail = skip = 0
    for base, rname in FIVE:
        path = os.path.join(TASKS, base + ".json")
        if not os.path.exists(path):
            log(f"任务缺失 {base}.json, 跳过")
            continue
        src = json.load(io.open(path, encoding="utf-8"))
        for short in STYLES:
            for st in STRENGTHS:
                tag = f"{short}{SUFFIX}_s{int(st*10)}"
                out = os.path.join(OUTD, f"重仿_{tag}_{rname}.png")
                if os.path.exists(out) and os.path.getsize(out) > 0:
                    skip += 1
                    continue
                task = {"name": f"chongfang_{tag}_{rname}",
                        "prompt": src["prompt"],
                        "base_model": BASE_MODEL,
                        "character_lora": CHAR_LORA,
                        "width": src.get("width", 832), "height": src.get("height", 1216),
                        "seed": 42,
                        "loras": [{"name": f"{PLATE_PREFIX}_{short}{SUFFIX}_final.safetensors",
                                   "strength": st}],
                        "out_path": out}
                tp = os.path.join(OUTD, f"_task_{task['name']}.json")
                io.open(tp, "w", encoding="utf-8").write(json.dumps(task, ensure_ascii=False))
                t0 = time.time()
                try:
                    r = subprocess.run([PYRUN, RUNNER, tp], capture_output=True, text=True, timeout=900)
                    rc, tail = r.returncode, (r.stdout or r.stderr)[-200:]
                except subprocess.TimeoutExpired:
                    rc, tail = 4, "timeout"
                if rc == 0:
                    ok += 1
                    log(f"  {task['name']} rc=0 {time.time()-t0:.0f}s")
                else:
                    fail += 1
                    log(f"  {task['name']} rc={rc} {tail}")
    if started_by_me:
        comfy_down()
    log(f"重仿完成: 成功 {ok} / 失败 {fail} / 跳过 {skip} -> {OUTD}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

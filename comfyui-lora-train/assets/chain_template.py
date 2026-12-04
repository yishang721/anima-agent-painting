#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""{{TITLE}} 链式训练启动器：{{NAMES_DESC}}
串行四档、{{FUSE_MIN}} min/档熔断。日志落 JOB/chain.log + train_<name>.log

用法:
  python {{SELF}} --worker    # 前台干跑（**用受管后台任务挂起这一条**，别用 --detach）
  python {{SELF}} --detach    # 仅在有真实控制台的环境可用；WorkBuddy 沙箱会回收脱离进程树
"""
import io
import os
import subprocess
import sys
import time

AN = r"{{AN}}"
JOB = os.path.join(AN, "training_jobs", "{{JOBNAME}}")
PY = os.path.join(AN, "venv", "Scripts", "python.exe")
TMP = os.path.join(AN, "output", "_style_tmp")
CHAIN_LOG = os.path.join(JOB, "chain.log")
FUSE_MIN = {{FUSE_MIN}}
NAMES = {{NAMES_PY}}


def log(msg):
    with io.open(CHAIN_LOG, "a", encoding="utf-8") as f:
        f.write(f"[{time.strftime('%F %T')}] {msg}\n")


def run_one(name):
    toml = os.path.join(JOB, f"{name}_run.toml")
    tlog_path = os.path.join(JOB, f"train_{name}.log")
    env = dict(os.environ)
    env.update({"PYTHONNOUSERSITE": "1", "PYTHONUTF8": "1", "PYTHONUNBUFFERED": "1",
                "TMPDIR": TMP, "TMP": TMP, "TEMP": TMP,
                "PYTORCH_CUDA_ALLOC_CONF": "expandable_segments:True",
                "NO_ALBUMENTATIONS_UPDATE": "1", "HF_HUB_OFFLINE": "1",
                "TRANSFORMERS_OFFLINE": "1"})
    cmd = [PY, "-m", "accelerate.commands.launch", "--num_cpu_threads_per_process", "1",
           "anima_train_network.py", "--config_file=" + toml]
    t = io.open(tlog_path, "w", encoding="utf-8", errors="replace")
    p = subprocess.Popen(cmd, cwd=AN, env=env, stdout=t, stderr=subprocess.STDOUT,
                         stdin=subprocess.DEVNULL,
                         creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
    log(f"{name} 起跑 pid={p.pid}")
    t0 = time.time()
    while p.poll() is None:
        time.sleep(30)
        if time.time() - t0 > FUSE_MIN * 60:
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)],
                           capture_output=True)
            log(f"{name} 熔断 ({FUSE_MIN} min)")
            return False
    log(f"{name} 结束 rc={p.returncode} 用时 {(time.time()-t0)/60:.1f} min")
    return p.returncode == 0


def worker():
    os.makedirs(TMP, exist_ok=True)
    log("=" * 60)
    log("chain 启动: " + " -> ".join(NAMES))
    for name in NAMES:
        ok = run_one(name)
        if not ok:
            log(f"链在 {name} 中止 (失败/熔断), 后续任务不再开跑")
            break
    log("chain 收工")


def main():
    if "--detach" in sys.argv:
        out = io.open(os.path.join(JOB, "worker_boot.log"), "a", encoding="utf-8")
        child = subprocess.Popen(
            [sys.executable, os.path.abspath(__file__), "--worker"],
            stdout=out, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
            creationflags=subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP)
        print(f"detached worker pid={child.pid}")
    elif "--worker" in sys.argv:
        worker()


if __name__ == "__main__":
    main()

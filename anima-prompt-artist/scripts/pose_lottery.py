# -*- coding: utf-8 -*-
"""pose_lottery.py — 在姿态空间随机采样，批量生成 LLLite pose 骨架卡。

这就是「dynamic pose 抽卡」的可复现版本：不是让模型乱抽，而是
**在几何动作线的参数空间里随机采样 → 渲染骨架卡 → 批量出图 → 人眼挑好的那一张**。

采样空间来自 pose_rig.py 的动作线模型：
    spine(贝塞尔 3 控制点) · sh_tilt · hip_tilt · arm_r/arm_l · leg_r/leg_l

抽样时刻意偏置（"动态"的三条经验）：
  1. **不对称**：两臂角度强制拉开，避免双侧镜像的站桩
  2. **重心偏移**：脊线横向偏移，且至少一条腿承重
  3. **至少一肢离轴**：手或脚超出躯干轴线，制造出框向量

用法：
    python pose_lottery.py --n 8 --outdir cards/ --width 1088 --height 1904
    python pose_lottery.py --n 12 --outdir cards/ --seed 7 --preset-ish crouch
    python pose_lottery.py --n 6 --outdir cards/ --wide        # 横幅卡组
"""
import argparse
import json
import math
import pathlib
import random
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import pose_rig as R

from PIL import Image

# 解剖学比例校正（只在本脚本内覆写，不改 pose_rig.py）。
# pose_rig 的默认肢长偏长、肩偏窄 → 人物腿长躯干短，像蜘蛛。
# 下面这组按 1.75m 人体比例反推：上臂 .099 前臂 .078 大腿 .133 小腿 .125 肩宽 .119 胯宽 .083。
ANATOMY = {
    "L_UPPERARM": 0.099, "L_FOREARM": 0.078,
    "L_THIGH": 0.133, "L_SHIN": 0.125,
    "W_SHOULDER": 0.119, "W_HIP": 0.083, "L_NECK": 0.050,
}
ORIG = {k: getattr(R, k) for k in ANATOMY}


def use_anatomy(on=True):
    for k, v in ANATOMY.items():
        setattr(R, k, v if on else ORIG[k])


def rand_spine(rng, crouch=False):
    """随机脊线（头侧 → 脚侧的二次贝塞尔）。以三个已验证预设为基底做扰动，保证人体比例不塌。"""
    base = rng.choice(list(R.PRESETS.values()))
    src = base["spine"]
    jitter = 0.05
    sp = [[round(min(max(p[0] + rng.uniform(-jitter, jitter), 0.18), 0.82), 3),
           round(min(max(p[1] + rng.uniform(-jitter * 0.7, jitter * 0.7), 0.04), 0.80), 3)]
          for p in src]
    if crouch:
        sp = [[sp[0][0], round(sp[0][1] + 0.18, 3)],
              [sp[1][0], round(sp[1][1] + 0.12, 3)],
              [sp[2][0], round(sp[2][1] + 0.06, 3)]]
    return sp


def rand_arm(rng, base=None):
    """[上臂角, 肘角, 前臂角]；度；90=向下, 0=向右。以基底的角做扰动。"""
    if base is None:
        return [rng.uniform(-90, 140), rng.uniform(-40, 110), rng.uniform(-50, 50)]
    out = []
    for v in base:
        out.append(round(min(max(v + rng.uniform(-38, 38), -100), 150), 1))
    return out


def rand_leg(rng, base=None, crouch=False):
    if base is None:
        if crouch:
            return [rng.uniform(60, 150), rng.uniform(20, 120), rng.uniform(-30, 60)]
        return [rng.uniform(20, 130), rng.uniform(0, 100), rng.uniform(-30, 60)]
    return [round(min(max(v + rng.uniform(-30, 30), -20), 170), 1) for v in base]


def spread(a, b, min_gap):
    """强制两臂/两腿角度差，避免镜像。"""
    if abs(a - b) < min_gap:
        b = a + (min_gap if b >= a else -min_gap)
    return a, b


def sample(rng, crouch=False):
    base = rng.choice(list(R.PRESETS.values()))
    arm_r = rand_arm(rng, base["arm_r"])
    arm_l = rand_arm(rng, base["arm_l"])
    arm_r[0], arm_l[0] = spread(arm_r[0], arm_l[0], rng.uniform(25, 75))
    leg_r = rand_leg(rng, base["leg_r"], crouch)
    leg_l = rand_leg(rng, base["leg_l"], crouch)
    leg_r[0], leg_l[0] = spread(leg_r[0], leg_l[0], rng.uniform(15, 55))
    return {
        "spine": rand_spine(rng, crouch),
        "sh_tilt": round(min(max(base["sh_tilt"] + rng.uniform(-16, 16), -24), 24), 1),
        "hip_tilt": round(min(max(base["hip_tilt"] + rng.uniform(-12, 12), -18), 18), 1),
        "arm_r": arm_r,
        "arm_l": arm_l,
        "leg_r": leg_r,
        "leg_l": leg_l,
    }


def quality(sp):
    """粗糙打分：偏好"有方向、有一条腿承重、脊线有横向偏移"的姿态。返回 (score, reasons)。"""
    score, why = 0.0, []
    sx = [p[0] for p in sp["spine"]]
    if max(sx) - min(sx) > 0.12:
        score += 1.0
        why.append("脊线横向偏移")
    arm_gap = abs(sp["arm_r"][0] - sp["arm_l"][0])
    if arm_gap > 45:
        score += 1.0
        why.append("两臂不对称")
    if abs(sp["sh_tilt"] - sp["hip_tilt"]) > 12:
        score += 0.6
        why.append("肩髋反向倾斜")
    legs = [sp["leg_r"], sp["leg_l"]]
    bent = sum(1 for l in legs if 20 < l[1] < 110)
    if bent >= 1:
        score += 0.5
        why.append("有屈膝")
    # 出框向量：某条肢体角度远离竖直
    for l in sp["arm_r"] + sp["arm_l"] + sp["leg_r"] + sp["leg_l"]:
        if abs(l) > 70:
            score += 0.4
            why.append("有出框肢")
            break
    return score, why


def render(sp, W, H, out_path, fill=0.88):
    """出卡：rig 出关节 → 归一化到画幅（人物高度占 fill，等比，居中偏上）→ 渲染骨架。"""
    from custom_controlnet_aux.dwpose import decode_json_as_poses, draw_poses
    joints = R.rig(sp)

    xs = [p[0] for p in joints.values()]
    ys = [p[1] for p in joints.values()]
    bw, bh = max(xs) - min(xs), max(ys) - min(ys)
    if bw < 1e-6 or bh < 1e-6:
        raise ValueError("degenerate pose")
    s = min(fill * H / bh, 0.94 * W / bw)
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    norm = {k: ((p[0] - cx) * s / W + 0.5, (p[1] - cy) * s / H + 0.46)
            for k, p in joints.items()}

    kps = R.build_json(norm, W, H)
    poses, _, h, w = decode_json_as_poses(kps)
    canvas = draw_poses(poses, h, w, True, False, False)   # 不画手：程序化手部坐标是瞎猜的
    Image.fromarray(canvas).save(out_path)
    return kps


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=8)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--width", type=int, default=1088)
    ap.add_argument("--height", type=int, default=1904)
    ap.add_argument("--wide", action="store_true", help="横幅卡组 1904x1088")
    ap.add_argument("--crouch", action="store_true", help="低姿态（蹲/坐/爬）采样空间")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--raw-proportions", action="store_true", help="用 pose_rig 原始肢长（腿偏长）")
    ap.add_argument("--json", default="", help="同时把采样参数写到该 json")
    a = ap.parse_args()

    rng = random.Random(a.seed if a.seed else random.randrange(1 << 30))
    outdir = pathlib.Path(a.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    W, H = (1904, 1088) if a.wide else (a.width, a.height)
    use_anatomy(not a.raw_proportions)

    if str(R.AUX / "src") not in sys.path:
        sys.path.insert(0, str(R.AUX / "src"))

    picked = []
    tries = 0
    while len(picked) < a.n and tries < a.n * 40:
        tries += 1
        sp = sample(rng, a.crouch)
        sc, why = quality(sp)
        if sc < 1.6:
            continue
        idx = len(picked)
        name = f"lot{idx:02d}.png"
        render(sp, W, H, outdir / name)
        picked.append({"file": name, "score": round(sc, 2), "why": why, "params": sp})
        print(f"[{idx+1}/{a.n}] {name} score={sc:.2f}  {'/'.join(why)}", flush=True)

    if a.json:
        pathlib.Path(a.json).write_text(json.dumps(picked, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"done: {len(picked)} cards -> {outdir}  ({W}x{H})")


if __name__ == "__main__":
    main()

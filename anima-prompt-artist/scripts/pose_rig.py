# -*- coding: utf-8 -*-
"""pose_rig.py — 按"动作线（line of action）"几何生成 OpenPose 骨架。

与 pose_sketch.py 的区别：**关节不是手摆的，是由曲线算出来的**。
四件事写进数学模型：
  1) 脊线 = 二次贝塞尔（S/C 曲线），从头到支撑脚
  2) 肩线与髋线**反向倾斜**（contrapposto）
  3) 四肢长度固定，只改角度 → 比例不会走形
  4) 重心可给出偏移量（在支撑点之外 → 有倾倒趋势）

用法：
    python pose_rig.py --preset jump_s --out a.png
    python pose_rig.py --preset sit_lean --out a.png --width 1088 --height 1904

可调参数（JSON 或命令行）：
    spine   : [[x0,y0],[x1,y1],[x2,y2]]  归一化贝塞尔控制点（头侧 → 脚侧）
    sh_tilt / hip_tilt : 肩/髋倾斜角（度，正=右肩/右髋下沉）
    arm_r / arm_l : [上臂角, 肘角, 前臂角]（度；90=向下，0=向右）
    leg_r / leg_l : [大腿角, 膝角, 小腿角]
"""
import argparse
import json
import math
import pathlib
import sys

import numpy as np

AUX = pathlib.Path(r"<COMFY_SUITE>\H3\ComfyUI-MiniMaxH3-Turbo\ComfyUI\custom_nodes\comfyui_controlnet_aux")
sys.path.insert(0, str(AUX / "src"))
sys.path.insert(0, str(AUX))

ORDER = ["nose", "neck", "r_shoulder", "r_elbow", "r_wrist", "l_shoulder", "l_elbow", "l_wrist",
         "r_hip", "r_knee", "r_ankle", "l_hip", "l_knee", "l_ankle",
         "r_eye", "l_eye", "r_ear", "l_ear"]

L_UPPERARM, L_FOREARM = 0.088, 0.078
L_THIGH, L_SHIN = 0.165, 0.165
W_SHOULDER, W_HIP = 0.098, 0.072
L_NECK = 0.045

PRESETS = {
    # 跳起：S 形脊线，一手高举、一手后摆，一腿收一腿伸（重心偏前上）
    "jump_s": {
        "spine": [[0.50, 0.10], [0.56, 0.34], [0.45, 0.60]],
        "sh_tilt": 14, "hip_tilt": -12,
        "arm_r": [-72, 12, -8], "arm_l": [128, -18, -30],
        "leg_r": [104, 34, 24], "leg_l": [62, 26, 40],
        "foot_point": True,
    },
    # 坐在台阶后仰：C 形脊线，一手后撑，一腿曲起脚掌朝镜头
    "sit_lean": {
        "spine": [[0.44, 0.30], [0.50, 0.52], [0.60, 0.74]],
        "sh_tilt": -16, "hip_tilt": 10,
        "arm_r": [104, -26, 34], "arm_l": [58, 44, 58],
        "leg_r": [52, 96, 12], "leg_l": [96, 18, 8],
    },
    # 跪坐扭转：上身向前压、一手撑地、一手抬起，腿折在身后
    "kneel_twist": {
        "spine": [[0.52, 0.26], [0.44, 0.46], [0.50, 0.66]],
        "sh_tilt": 18, "hip_tilt": -8,
        "arm_r": [92, 8, 18], "arm_l": [-38, -22, -12],
        "leg_r": [140, 0, 118], "leg_l": [150, 0, 96],
    },
}


def bez(p, t):
    (x0, y0), (x1, y1), (x2, y2) = p
    u = 1 - t
    x = u * u * x0 + 2 * u * t * x1 + t * t * x2
    y = u * u * y0 + 2 * u * t * y1 + t * t * y2
    return x, y


def tangent(p, t):
    (x0, y0), (x1, y1), (x2, y2) = p
    u = 1 - t
    dx = 2 * u * (x1 - x0) + 2 * t * (x2 - x1)
    dy = 2 * u * (y1 - y0) + 2 * t * (y2 - y1)
    n = math.hypot(dx, dy) or 1.0
    return dx / n, dy / n


def polar(origin, length, deg):
    a = math.radians(deg)
    return origin[0] + length * math.cos(a), origin[1] + length * math.sin(a)


def rig(sp):
    """按动作线算出 18 个关节（归一化坐标）。"""
    spine = sp["spine"]
    nose = bez(spine, 0.055)
    neck = bez(spine, 0.175)
    shoulder_c = bez(spine, 0.225)
    hip_c = bez(spine, 0.60)

    tx, ty = tangent(spine, 0.225)
    # 肩线：垂直于脊线 + 反向倾斜
    ang = math.degrees(math.atan2(ty, tx)) + 90 + sp["sh_tilt"]
    r_sh = polar(shoulder_c, W_SHOULDER, ang)
    l_sh = polar(shoulder_c, W_SHOULDER, ang + 180)
    tx2, ty2 = tangent(spine, 0.60)
    ang2 = math.degrees(math.atan2(ty2, tx2)) + 90 + sp["hip_tilt"]
    r_hip = polar(hip_c, W_HIP, ang2)
    l_hip = polar(hip_c, W_HIP, ang2 + 180)

    def limb(root, angles, l1, l2):
        a1, a2, a3 = angles
        j1 = polar(root, l1, a1)
        j2 = polar(j1, l2, a1 + a2 + a3 if len(angles) == 3 else a1 + a2)
        return j1, j2

    r_el, r_wr = limb(r_sh, sp["arm_r"][:2] + [sp["arm_r"][2]], L_UPPERARM, L_FOREARM)
    l_el, l_wr = limb(l_sh, sp["arm_l"][:2] + [sp["arm_l"][2]], L_UPPERARM, L_FOREARM)
    r_kn, r_an = limb(r_hip, sp["leg_r"], L_THIGH, L_SHIN)
    l_kn, l_an = limb(l_hip, sp["leg_l"], L_THIGH, L_SHIN)

    d = {"nose": nose, "neck": neck,
         "r_shoulder": r_sh, "r_elbow": r_el, "r_wrist": r_wr,
         "l_shoulder": l_sh, "l_elbow": l_el, "l_wrist": l_wr,
         "r_hip": r_hip, "r_knee": r_kn, "r_ankle": r_an,
         "l_hip": l_hip, "l_knee": l_kn, "l_ankle": l_an}
    # 面部小点：沿颈→鼻方向偏上
    vx, vy = nose[0] - neck[0], nose[1] - neck[1]
    n = math.hypot(vx, vy) or 1.0
    vx, vy = vx / n, vy / n
    d["r_eye"] = (nose[0] - vx * 0.012 - vy * 0.014, nose[1] - vy * 0.012 + vx * 0.014)
    d["l_eye"] = (nose[0] - vx * 0.012 + vy * 0.014, nose[1] - vy * 0.012 - vx * 0.014)
    d["r_ear"] = (nose[0] - vy * 0.032, nose[1] + vx * 0.032)
    d["l_ear"] = (nose[0] + vy * 0.032, nose[1] - vx * 0.032)
    return d


def build_json(joints, W, H):
    flat = []
    for name in ORDER:
        p = joints.get(name)
        flat += [0.0, 0.0, 0.0] if p is None else [p[0] * W, p[1] * H, 1.0]
    return {"canvas_height": H, "canvas_width": W,
            "people": [{"pose_keypoints_2d": flat, "hand_left_keypoints_2d": [],
                        "hand_right_keypoints_2d": [], "face_keypoints_2d": []}]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--preset", default="jump_s", choices=list(PRESETS))
    ap.add_argument("--pose-file", default="", help="自定义 JSON（同 PRESETS 键名）")
    ap.add_argument("--out", required=True)
    ap.add_argument("--width", type=int, default=1088)
    ap.add_argument("--height", type=int, default=1904)
    a = ap.parse_args()

    sp = PRESETS[a.preset]
    if a.pose_file:
        sp = json.loads(pathlib.Path(a.pose_file).read_text(encoding="utf-8"))
    W = sp.get("canvas", [a.width, a.height])[0] if a.pose_file else a.width
    H = sp.get("canvas", [a.width, a.height])[1] if a.pose_file else a.height

    joints = rig(sp)
    from custom_controlnet_aux.dwpose import decode_json_as_poses, draw_poses
    from PIL import Image
    poses, _, h, w = decode_json_as_poses(build_json(joints, W, H))
    canvas = draw_poses(poses, h, w, True, False, False)
    Image.fromarray(canvas).save(a.out)
    print(f"saved {a.out} {w}x{h} preset={a.preset}")


if __name__ == "__main__":
    main()

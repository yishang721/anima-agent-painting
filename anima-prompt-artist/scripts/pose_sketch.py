# -*- coding: utf-8 -*-
"""pose_sketch.py — 用关节坐标画 OpenPose 骨架图（不依赖检测器，不依赖参考图）。

原理：把 18 个 COCO 关节的**归一化坐标**写成 JSON，交给 controlnet_aux 自己的
`decode_json_as_poses` + `draw_poses` 渲染成 OpenPose 风格骨架（与 DWPose 输出同源，
所以 LLLite pose 认得）。**手部关键点默认不画**——烂手骨架反而会把手指带偏。

用法：
    python pose_sketch.py --pose jump_reach --out a.png --width 1088 --height 1904
    python pose_sketch.py --pose-file my.json --out a.png

自定义 JSON 格式：
    {"canvas":[1088,1904], "joints":{"nose":[0.5,0.2], "neck":[0.5,0.27], ...}}
关节名（COCO-18）：nose neck r_shoulder r_elbow r_wrist l_shoulder l_elbow l_wrist
                    r_hip r_knee r_ankle l_hip l_knee l_ankle r_eye l_eye r_ear l_ear
坐标为 0~1 的归一化值；不给的关节画不出来（conf=0）。
"""
import argparse
import json
import pathlib
import sys

import numpy as np

AUX = pathlib.Path(r"<COMFY_SUITE>\H3\ComfyUI-MiniMaxH3-Turbo\ComfyUI\custom_nodes\comfyui_controlnet_aux")
sys.path.insert(0, str(AUX / "src"))
sys.path.insert(0, str(AUX))

ORDER = ["nose", "neck", "r_shoulder", "r_elbow", "r_wrist", "l_shoulder", "l_elbow", "l_wrist",
         "r_hip", "r_knee", "r_ankle", "l_hip", "l_knee", "l_ankle",
         "r_eye", "l_eye", "r_ear", "l_ear"]

# 预设：活泼 / 大幅度 / 阳光向
PRESETS = {
    # 6 头身（头 0.14→0.27，肩 0.30，髋 0.55，踝 0.88），适合儿童/少年比例
    # 跳起来单手向上捞，双腿一前一后大幅张开
    "jump_reach": {
        "nose": [0.50, 0.225], "neck": [0.50, 0.30],
        "r_shoulder": [0.42, 0.325], "r_elbow": [0.37, 0.225], "r_wrist": [0.335, 0.115],
        "l_shoulder": [0.58, 0.325], "l_elbow": [0.655, 0.415], "l_wrist": [0.62, 0.505],
        "r_hip": [0.455, 0.55], "r_knee": [0.395, 0.72], "r_ankle": [0.335, 0.875],
        "l_hip": [0.545, 0.55], "l_knee": [0.625, 0.705], "l_ankle": [0.695, 0.835],
        "r_eye": [0.487, 0.205], "l_eye": [0.513, 0.205],
        "r_ear": [0.462, 0.225], "l_ear": [0.538, 0.225],
    },
    # 跑动中回头（上身扭转、一腿离地）
    "run_turn": {
        "nose": [0.565, 0.235], "neck": [0.53, 0.305],
        "r_shoulder": [0.445, 0.33], "r_elbow": [0.355, 0.415], "r_wrist": [0.425, 0.50],
        "l_shoulder": [0.61, 0.315], "l_elbow": [0.70, 0.395], "l_wrist": [0.775, 0.315],
        "r_hip": [0.48, 0.55], "r_knee": [0.415, 0.715], "r_ankle": [0.355, 0.875],
        "l_hip": [0.575, 0.55], "l_knee": [0.635, 0.70], "l_ankle": [0.555, 0.795],
        "r_eye": [0.552, 0.215], "l_eye": [0.578, 0.215],
        "r_ear": [0.527, 0.235], "l_ear": [0.603, 0.235],
    },
    # 蹲下往前探（看水洼/看虫），一手撑地
    "crouch_reach": {
        "nose": [0.455, 0.545], "neck": [0.47, 0.615],
        "r_shoulder": [0.40, 0.635], "r_elbow": [0.325, 0.72], "r_wrist": [0.265, 0.815],
        "l_shoulder": [0.55, 0.63], "l_elbow": [0.635, 0.705], "l_wrist": [0.625, 0.83],
        "r_hip": [0.425, 0.79], "r_knee": [0.355, 0.875], "r_ankle": [0.415, 0.955],
        "l_hip": [0.53, 0.785], "l_knee": [0.60, 0.87], "l_ankle": [0.50, 0.955],
        "r_eye": [0.44, 0.525], "l_eye": [0.47, 0.525],
        "r_ear": [0.415, 0.545], "l_ear": [0.495, 0.545],
    },
}


def build_json(joints, W, H):
    flat = []
    for name in ORDER:
        p = joints.get(name)
        if p is None:
            flat += [0.0, 0.0, 0.0]
        else:
            flat += [float(p[0]) * W, float(p[1]) * H, 1.0]
    return {"canvas_height": H, "canvas_width": W,
            "people": [{"pose_keypoints_2d": flat,
                        "hand_left_keypoints_2d": [], "hand_right_keypoints_2d": [],
                        "face_keypoints_2d": []}]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pose", default="", help=f"预设：{', '.join(PRESETS)}")
    ap.add_argument("--pose-file", default="")
    ap.add_argument("--out", required=True)
    ap.add_argument("--width", type=int, default=1088)
    ap.add_argument("--height", type=int, default=1904)
    ap.add_argument("--no-hand", action="store_true", default=True)
    a = ap.parse_args()

    if a.pose_file:
        d = json.loads(pathlib.Path(a.pose_file).read_text(encoding="utf-8"))
        joints = d["joints"]
        W, H = d.get("canvas", [a.width, a.height])
    else:
        if a.pose not in PRESETS:
            raise SystemExit(f"预设不存在：{a.pose}（可选 {list(PRESETS)}）")
        joints, W, H = PRESETS[a.pose], a.width, a.height

    from custom_controlnet_aux.dwpose import decode_json_as_poses, draw_poses
    from PIL import Image
    poses, _, h, w = decode_json_as_poses(build_json(joints, W, H))
    canvas = draw_poses(poses, h, w, True, not a.no_hand, False)
    Image.fromarray(canvas).save(a.out)
    print(f"saved {a.out}  {w}x{h}  pose={a.pose or a.pose_file}")


if __name__ == "__main__":
    main()

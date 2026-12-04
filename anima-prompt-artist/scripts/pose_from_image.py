# -*- coding: utf-8 -*-
"""pose_from_image.py — 从任意一张"含真人的图"生成 LLLite pose 骨架卡。

用途：从参照图/满意集/别人的作品里取动态姿态，做成骨架卡，喂给纯 t2i 从零创作。
（对应 references/pose-channel.md §2-B）

流程：
  ① ComfyUI: LoadImage → DWPreprocessor → pose JSON（+ 原始骨架图）
  ② Python: 把**整个源画布**等比映射进目标画幅（保留"人物占画面比例"= 景别信息）
  ③ Python: 用 controlnet_aux 自带的 draw_poses 渲染成与 LLLite 训练一致的骨架图

依赖：ComfyUI 8188 在跑；ComfyUI 自带 comfyui_controlnet_aux（DWPose 模型已离线就位）。
用法：
    python pose_from_image.py --src 参照图.png --out card.png --width 1088 --height 1904
    python pose_from_image.py --src a.png --out card.png --auto-canvas   # 画幅随源图比例
"""
import argparse
import json
import pathlib
import shutil
import subprocess
import sys
import time
import urllib.request

BASE_DIR = pathlib.Path(r"<COMFY_SUITE>\H3\ComfyUI-MiniMaxH3-Turbo")
COMFY_DIR = BASE_DIR / "ComfyUI"
PY_EXE = BASE_DIR / "python_env" / "python.exe"
AUX_DIR = COMFY_DIR / "custom_nodes" / "comfyui_controlnet_aux"
COMFY = "http://127.0.0.1:8188"
_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))

PORTRAIT = (1088, 1904)
LANDSCAPE = (1904, 1088)


# ---------------------------------------------------------------- ComfyUI
def api(path, payload=None, timeout=300):
    req = urllib.request.Request(
        COMFY + path,
        data=None if payload is None else json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"})
    with _OPENER.open(req, timeout=timeout) as r:
        return json.loads(r.read())


def comfy_up():
    try:
        with _OPENER.open(COMFY + "/system_stats", timeout=2) as r:
            return r.status == 200
    except Exception:
        return False


def run(wf, wait=600):
    pid = api("/prompt", {"prompt": wf, "client_id": "pose-from-image"})["prompt_id"]
    for _ in range(wait):
        time.sleep(1)
        h = api("/history/" + pid)
        if pid not in h:
            continue
        st = h[pid].get("status", {})
        if st.get("status_str") == "error":
            raise SystemExit("ComfyUI 执行失败：" + json.dumps(st, ensure_ascii=False)[:600])
        if h[pid].get("outputs"):
            return h[pid]
    raise SystemExit("ComfyUI 超时")


def find_output_dir():
    """ComfyUI 的输出目录（从 /object_info 的 SaveImage 拿，或用默认 user_data/output）。"""
    try:
        info = api("/object_info/SaveImage")
        d = info["SaveImage"]["input"]["required"]["filename_prefix"][0]
        _ = d
    except Exception:
        pass
    cand = BASE_DIR / "user_data" / "output"
    return cand if cand.exists() else BASE_DIR / "user_data" / "output"


def dwpose(image_name, prefix, bbox="yolox_l.onnx"):
    return {
        "1": {"class_type": "LoadImage", "inputs": {"image": image_name}},
        "2": {"class_type": "DWPreprocessor", "inputs": {
            "image": ["1", 0], "detect_hand": "enable", "detect_body": "enable",
            "detect_face": "enable", "resolution": 1024,
            "bbox_detector": bbox, "pose_estimator": "dw-ll_ucoco_384.onnx",
            "scale_stick_for_xinsr_cn": "disable"}},
        "3": {"class_type": "SavePoseKpsAsJsonFile",
              "inputs": {"pose_kps": ["2", 1], "filename_prefix": prefix}},
        "4": {"class_type": "SaveImage", "inputs": {"images": ["2", 0], "filename_prefix": prefix + "_sk"}},
    }


# ---------------------------------------------------------------- 渲染
def _import_dwpose():
    import sys as _s
    src = str(AUX_DIR / "src")
    if src not in _s.path:
        _s.path.insert(0, src)
    from custom_controlnet_aux.dwpose import draw_poses, decode_json_as_poses
    return draw_poses, decode_json_as_poses


def render(kps, width, height, out_path, render_body=True, render_hand=True, render_face=True):
    """整体等比映射：保持人物在画面里的相对大小（景别信息）。"""
    import json as _json
    from PIL import Image
    draw_poses, decode_json_as_poses = _import_dwpose()

    frame = kps[0]
    sw, sh = frame["canvas_width"], frame["canvas_height"]
    out = _json.loads(_json.dumps(kps))
    of = out[0]
    of["canvas_width"], of["canvas_height"] = width, height

    scale = min(width / sw, height / sh)
    ox = (width - sw * scale) / 2.0
    oy = (height - sh * scale) / 2.0

    for per in of["people"]:
        for key in ("pose_keypoints_2d", "face_keypoints_2d",
                    "hand_left_keypoints_2d", "hand_right_keypoints_2d"):
            flat = per.get(key)
            if not flat:
                continue
            new = []
            for i in range(0, len(flat), 3):
                new.extend([flat[i] * scale + ox, flat[i + 1] * scale + oy, flat[i + 2]])
            per[key] = new

    poses, _animals, h, w = decode_json_as_poses(out[0])   # 注意返回顺序是 (human, animal, h, w)
    canvas = draw_poses(poses, height, width, render_body, render_hand, render_face)
    Image.fromarray(canvas).save(out_path)
    return out, (width, height)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--width", type=int, default=0)
    ap.add_argument("--height", type=int, default=0)
    ap.add_argument("--auto-canvas", action="store_true", help="画幅随源图比例（竖/横自动选）")
    ap.add_argument("--no-hand", action="store_true", help="不渲染手部关键点")
    a = ap.parse_args()

    src = pathlib.Path(a.src)
    if not src.exists():
        raise SystemExit("找不到源图：" + str(src))
    if not comfy_up():
        raise SystemExit("ComfyUI 8188 没在跑，先起 ComfyUI 再跑本脚本。")

    in_dir = BASE_DIR / "user_data" / "input"
    in_dir.mkdir(parents=True, exist_ok=True)
    name = "pose_src_" + src.name
    shutil.copy(src, in_dir / name)

    out_dir = find_output_dir()
    kps = None
    for i, bbox in enumerate(("yolox_l.onnx", "None")):
        print(f"DWPose(bbox={bbox}) ...", flush=True)
        run(dwpose(name, f"posefrom/{src.stem}_{i}_", bbox=bbox))
        cands = sorted(out_dir.rglob(f"{src.stem}_{i}_*.json"), key=lambda p: p.stat().st_mtime, reverse=True)
        if cands:
            cand = json.loads(cands[0].read_text(encoding="utf-8"))
            if cand and cand[0].get("people"):
                kps = cand
                break
    if kps is None:
        raise SystemExit("DWPose 两次都没检出人体（试 --src 换一张，或先把人裁大一点）")

    # 画幅
    from PIL import Image as _I
    sw, sh = _I.open(src).size
    if a.auto_canvas or not a.width or not a.height:
        cw, ch = (LANDSCAPE if sw >= sh else PORTRAIT)
        if a.width:
            cw = a.width
        if a.height:
            ch = a.height
    else:
        cw, ch = a.width, a.height

    out_json = str(pathlib.Path(a.out).with_suffix(".json"))
    _, canvas = render(kps, cw, ch, a.out, render_hand=not a.no_hand)
    pathlib.Path(out_json).write_text(json.dumps(kps, ensure_ascii=False), encoding="utf-8")
    print(f"saved {a.out} {canvas[0]}x{canvas[1]}  (pose json -> {out_json})")


if __name__ == "__main__":
    main()

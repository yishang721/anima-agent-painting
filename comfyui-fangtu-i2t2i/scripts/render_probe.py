#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""渲染维度探针：把一张图交给**本机** VL 模型，问它「这张图是怎么画的」。

这是 WD14 打标器**词表里根本没有**的那一维（光影 / 阴影 / 质感 / 对比）。
JoyCaption 实测做不到（对四张已知真值的图给出逐字相同的答案）；
本机 Qwen3.6-35B-A3B(VL) 实测可以（四项全对）。

- 只走本机 127.0.0.1，**不调任何在线模型**。
- 推理型模型会先吐一大段 <think>…</think> 思考过程，本脚本负责：
  ① 有闭合 </think> 时只取最后一段正文
  ② 同一个 KEY 取最后一次出现（结论在后面）
  ③ 输出干净的 `KEY: value` 文本，供 merge_dual_tag.py 映射

用法:
  python render_probe.py --image <图> --out <输出txt> [--port 8083] [--max-tokens 1400]
"""
from __future__ import annotations

import argparse
import base64
import json
import pathlib
import re
import sys
import time
import urllib.request

PROMPT_FILE = pathlib.Path(__file__).parent / "render_probe_prompt.txt"

KEY_RE = re.compile(r"^\s*[*_\-\s>]*([A-Z][A-Z_ ]{2,20})\s*[:：\-]\s*(.+)$")

# 题干回声特征：模型有时把问题原样抄回来当成答案（no-think 档尤其明显）。
# 机械判据：值里带问号 = 题干回声，不是答案。
ECHO_MARKERS = ("?", "？")
# 这些 KEY 是题干的占位词，不是维度名
BOGUS_KEYS = {"KEY", "ANSWER", "NOTE", "TIP", "QUESTION", "Q"}


def build_opener():
    """空 ProxyHandler = 完全不走系统代理（本机 127.0.0.1 也不能被转走）。"""
    return urllib.request.build_opener(urllib.request.ProxyHandler({}))


def strip_reasoning(text: str) -> str:
    if "</think>" in text:
        return text.rsplit("</think>", 1)[-1]
    return text


def extract_kv(text: str):
    """同 KEY 取最后一次出现（结论在后面），并**剔除题干回声**。

    模型偶尔把问题原样抄回来（带问号）当成答案 —— 那是题干不是答案，必须丢掉，
    否则解析器会把题干当结论写进提示词。
    """
    found, echoes = {}, []
    for line in strip_reasoning(text).splitlines():
        m = KEY_RE.match(line.strip())
        if not m:
            continue
        key = re.sub(r"[^A-Z]", "", m.group(1).upper())
        val = m.group(2).strip()
        if key in BOGUS_KEYS:
            continue
        if any(mk in val for mk in ECHO_MARKERS):
            echoes.append((key, val[:60]))
            continue
        found[key] = val
    return found, echoes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--image", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8083)
    ap.add_argument("--max-tokens", type=int, default=1400)
    ap.add_argument("--temp", type=float, default=0.0)
    a = ap.parse_args()

    prompt = PROMPT_FILE.read_text(encoding="utf-8").strip()
    img = pathlib.Path(a.image)
    b64 = base64.b64encode(img.read_bytes()).decode("ascii")
    mime = "image/png" if img.suffix.lower() == ".png" else "image/jpeg"

    payload = {
        "messages": [{
            "role": "user",
            "content": [
                {"type": "text", "text": prompt},
                {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{b64}"}},
            ],
        }],
        "max_tokens": a.max_tokens,
        "temperature": a.temp,
        "stream": False,
        "reasoning_format": "none",
    }

    opener = build_opener()
    t0 = time.time()
    req = urllib.request.Request(
        f"http://{a.host}:{a.port}/v1/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"})
    try:
        with opener.open(req, timeout=900) as r:
            res = json.loads(r.read())
    except Exception as e:
        print(f"[FAIL] {e}", file=sys.stderr)
        return 2

    msg = res.get("choices", [{}])[0].get("message", {}).get("content", "") or ""
    dt = time.time() - t0
    kv, echoes = extract_kv(msg)

    out_lines = [f"{k}: {v}" for k, v in kv.items()]
    pathlib.Path(a.out).write_text("\n".join(out_lines) + "\n", encoding="utf-8")
    print(f"--- {a.out} ({dt:.1f}s, 命中 {len(kv)} 个维度) ---")
    print("\n".join(out_lines))
    for k, v in echoes:
        print(f"[ECHO 丢弃] {k}: {v}", file=sys.stderr)
    if not kv:
        print("[WARN] 没解析出任何 KEY: value —— 模型可能只吐了推理没给结论，"
              "调大 --max-tokens 再试", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

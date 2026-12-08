"""生成「从零创作成品清单_<批>.txt」——每张成品白盒化：全部节点参数 + 原始 workflow。

用法:
  python make_ledger.py <成品批次目录>                 # 追加新条目（保留人工备注）
  python make_ledger.py <目录> --params               # 只重建 [参数补全] 段
  python make_ledger.py <目录> --rewrite              # 整份重写（会丢人工备注）

产出:
  <目录>\从零创作成品清单_<批>.txt     人读版，每张含 模型/TE/VAE/LoRA/采样/POS/NEG/其它节点
  <目录>\从零_workflows_<批>.json      机读版，每张的原始 ComfyUI workflow 全文
"""
import argparse, glob, json, os, re, sys

from PIL import Image

READABLE = {
    "UNETLoader": ("模型", ["unet_name", "weight_dtype"]),
    "CheckpointLoaderSimple": ("模型", ["ckpt_name"]),
    "CLIPLoader": ("TE", ["clip_name", "type", "device"]),
    "VAELoader": ("VAE", ["vae_name"]),
    "LoraLoaderModelOnly": ("LoRA", ["lora_name", "strength_model"]),
    "LoraLoader": ("LoRA", ["lora_name", "strength_model", "strength_clip"]),
    "KSampler": ("采样", ["seed", "steps", "cfg", "sampler_name", "scheduler", "denoise"]),
    "KSamplerAdvanced": ("采样", ["add_noise", "noise_seed", "steps", "cfg", "sampler_name", "scheduler",
                                  "start_at_step", "end_at_step", "return_with_leftover_noise"]),
    "EmptyLatentImage": ("画幅", ["width", "height", "batch_size"]),
    "EmptySD3LatentImage": ("画幅", ["width", "height", "batch_size"]),
    "ModelSamplingAuraFlow": ("采样位移", ["shift"]),
    "ModelSamplingSD3": ("采样位移", ["shift"]),
    "CLIPSetLastLayer": ("CLIP", ["stop_at_clip_layer"]),
    "FreeU_V2": ("FreeU", ["b1", "b2", "s1", "s2"]),
}
SKIP_CLASS = {"SaveImage", "VAEDecode", "PreviewImage"}

ap = argparse.ArgumentParser()
ap.add_argument("dir")
ap.add_argument("--rewrite", action="store_true")
ap.add_argument("--params", action="store_true")
a = ap.parse_args()

D = os.path.abspath(a.dir)
batch = os.path.basename(D.rstrip("\\/"))
out = os.path.join(D, f"从零创作成品清单_{batch}.txt")
wfj = os.path.join(D, f"从零_workflows_{batch}.json")

files = sorted(glob.glob(os.path.join(D, "从零_*.png")))
if not files:
    sys.exit(f"[X] {D} 下没有 从零_*.png")


def parse_name(p):
    b = os.path.basename(p).rsplit(".", 1)[0]
    parts = b.split("_")
    scene = parts[1] if len(parts) > 1 else ""
    act = parts[2] if len(parts) > 2 else ""
    grp = parts[3] if len(parts) > 3 else ""
    seed_from_name = parts[4].lstrip("s") if len(parts) > 4 else ""
    return scene, act, grp, seed_from_name


def fmt_block(p):
    name = os.path.basename(p)
    scene, act, grp, seed_name = parse_name(p)
    try:
        g = json.loads((Image.open(p).text or {})["prompt"])
    except Exception:
        return f"- {name}\n    [!] 无内嵌 workflow，参数不可考", None

    groups, extra, pos, neg = {}, [], "", ""
    for nid, v in g.items():
        ct = v.get("class_type", "")
        ins = v.get("inputs", {})
        if ct == "CLIPTextEncode":
            t = str(ins.get("text", ""))
            if "worst quality" in t.lower():
                neg = t
            elif len(t) > len(pos):
                pos = t
            continue
        if ct in SKIP_CLASS:
            continue
        if ct in READABLE:
            label, keys = READABLE[ct]
            kv = {k: ins[k] for k in keys if k in ins and not isinstance(ins[k], list)}
            groups.setdefault(label, []).append((ct, kv))
        else:
            kv = {k: val for k, val in ins.items() if not isinstance(val, list)}
            if kv:
                extra.append((nid, ct, kv))

    lines = [f"- {name}",
             f"    意象={scene} | 动作={act} | 批={grp} | 文件名seed={seed_name} | 文件={os.path.getsize(p)/1e6:.1f} MB"]

    order = ["模型", "TE", "VAE", "LoRA", "画幅", "采样位移", "采样", "CLIP", "FreeU"]
    for label in order:
        if label not in groups:
            continue
        for ct, kv in groups[label]:
            if label == "LoRA":
                continue
            txt = " ".join(f"{k}={v}" for k, v in kv.items())
            lines.append(f"    {label}: {ct} {txt}")
    if "LoRA" in groups:
        parts = []
        total = 0.0
        for ct, kv in groups["LoRA"]:
            n = os.path.basename(str(kv.get("lora_name", ""))).replace(".safetensors", "")
            s = kv.get("strength_model", kv.get("strength_clip"))
            parts.append(f"{n}@{s}")
            if isinstance(s, (int, float)):
                total += s
        lines.append(f"    LoRA: {' | '.join(parts)}   总权重={total:.1f}")
    if extra:
        for nid, ct, kv in extra:
            txt = " ".join(f"{k}={v}" for k, v in kv.items())
            lines.append(f"    其它: [{nid}] {ct} {txt}")
    lines.append(f"    POS: {pos}")
    lines.append(f"    NEG: {neg}")
    return "\n".join(lines), {"file": name, "scene": scene, "act": act, "group": grp,
                              "workflow": g}


blocks, wfmap = [], {}
for p in files:
    blk, wf = fmt_block(p)
    blocks.append(blk)
    if wf:
        wfmap[os.path.basename(p)] = wf

rel_batch = f"20{batch[:2]}\\{batch[2:4]}\\{batch}" if re.match(r"^\d{6}", batch) else batch
header = (f"从零创作成品清单（{batch}，白盒版）\n"
          f"规矩：成品 → output\\{rel_batch}\\；命名=从零_意象_动作_批号_seed\n"
          f"参数全部取自 PNG 内嵌 ComfyUI workflow；每张的原始工作流见 从零_workflows_{batch}.json\n"
          f"「其它」行列出非标准节点（模型采样位移、FreeU、条件注入等），凡带参数的节点都会被记录。\n\n")

SECTION = "[参数补全]"

if a.params:
    body = open(out, encoding="utf-8").read() if os.path.exists(out) else header
    body = re.split(r"\n\[参数补全\]\n", body)[0].rstrip()
    open(out, "w", encoding="utf-8").write(body + f"\n\n{SECTION}\n\n" + "\n".join(blocks) + "\n")
    print(f"[参数补全] {out}")
elif a.rewrite or not os.path.exists(out):
    open(out, "w", encoding="utf-8").write(header + "\n".join(blocks) + "\n")
    print(f"[写入] {out}")
else:
    have = open(out, encoding="utf-8").read()
    add = [b for b in blocks if os.path.basename(b.split("\n")[0][2:]) not in have]
    with open(out, "a", encoding="utf-8") as f:
        if add:
            f.write("\n[追加]\n" + "\n".join(add) + "\n")
    print(f"[追加 {len(add)} 条] {out}")

if wfmap:
    json.dump(wfmap, open(wfj, "w", encoding="utf-8"), ensure_ascii=False)
    print(f"[工作流全文] {wfj}  {len(wfmap)} 张")
print(f"共 {len(files)} 张；无元数据 {len(files) - len(wfmap)} 张")

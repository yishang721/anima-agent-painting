---
name: comfyui-lora-train
description: 在本机 anima-trainer 上训练 / 重训 Anima LoRA（角色、风格、概念）并收尾标定的全流程。开跑第一步**必须让项目负责人选底模**（本技能不设默认底模，层生态由底模决定）→ 数据成对校验 → 步数账 → 建库 → 预检 → 链式串行训练（脱离会话 + 熔断）→ 看门（判据 = final 落盘）→ 硬链门牌 → 测试格 → 重仿强度标定 + 三联判图。当用户说「重训这个 LoRA」「练个风格档」「28 层重训一遍」「换个底模再练」「训练任务」「跑训练」「出个 28 层版」时使用。触发词：训练 LoRA、重训、炼 LoRA、anima 训练、风格档训练、角色档训练、28 层重训、40 层重训、底模配对、步数账、链式训练、强度标定。
agent_created: true
---
# Anima LoRA 训练全流程

**核心**：`style_v2_261025` 母本 + 四档并行结构化规格 -> 链式训练 -> 每档配 `.safetensors.txt` 说明牌 + 新建入库台账 -> 三联交付。

## 1. 按需参考（详表全在 `references/`）

| 场景 | 参考文档 |
|---|---|
| 超参母本值、`swap` 档位表（28L/40L 实测）、Must-not 全集、14 项收工自检、排障表 | [`references/params-checklist-and-troubleshooting.md`](references/params-checklist-and-troubleshooting.md) |
| 打标去重（`tag_render.py` + `dedup_captions.py`）与消融实验规范 | [`references/caption-and-ablation.md`](references/caption-and-ablation.md) |
| **Krea 2 专线**（Env / `768²` / PrismML / `CFG=1.0`，勿与 Anima 混） | [`references/krea2-training.md`](references/krea2-training.md) |

## 2. 铁律 & 开跑前必问（不准私定）

1. **配置门由项目负责人定**：开跑前必须摊明确认：**① 训练底模 + 层数（28L vs 40L）**、**② 角色档路径（若非纯画风）**、**③ 存档纪律（默认只留 final）**。严禁跨层配底模与角色档。
2. **8GB 单任务红线**：训练前确认 ComfyUI 已关；显存红线 **7400 MiB**；前 3~4 分钟只看阶段日志，不急着判死。
3. **判断标准看真实落盘**：不轻信 `chain.log` 的"收工"，只看每档 `final.safetensors` 文件及体积（28L ~530MB / 40L ~792MB）。
4. **交付双必选**：每档门牌旁必须写入 `.safetensors.txt` 三件套，且必须**新建**当批 `docs\模型入库记录_<日期>_<主题>.md`（不覆盖历史）。

## 3. 10 步主流程速览

0. **配置门** -> 1. **数据准备**（图+txt 成对；可选 `tag_render.py` + `dedup_captions.py`）-> 2. **算步数账**（1500~5000 步）->
3. **建库**（`make_job.py` / `assets/` 模板：`chain_template.py` / `make_triple_template.py` / `watch_template.py`）-> 4. **预检**（`preflight.py --job`，rc=0 才占卡）->
5. **链式训练**（受管后台 `--worker`/`--run`，不用脱离进程 `--detach`）-> 6. **看门**（查 final 落盘）->
7. **写说明牌 + 新建入库台账** -> 8. **重仿强度标定**（复用 `comfyui-fangtu-i2t2i` 的 `run_fangtu.py`）-> 9. **三联交付**（留默认强度给项目负责人拍板）。

## 4. 固定脚本与相邻技能分工

- **固定脚本与目录**：保持引用工作区脚本与 `assets/` 模板，禁止内联重写 `preflight`/`make_job`/`chain`。
- **分工**：本技能负责**造档（训 LoRA）**；`comfyui-fangtu-i2t2i` 负责**用档出图**；`lora-model-forensics` / `comfyui-model-library-organize` 负责**血脉与入库**；`dataset-caption-audit` 负责**人工改标审计**。

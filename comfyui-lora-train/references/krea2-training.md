# Krea 2 线（另一套栈，勿与 Anima 混）

Krea 2 与 Anima 的底模、编码器、训练器、caption 语料全不同，**参数不可互抄**。本节只讲 Krea 2。

## 何时走这条线

- 要训 Krea 2（12.9B / 28 blocks）的 LoRA
- 要的是**自然语言与空间理解**（构图、镜头角度、动作进行中、画面内文字）
- 不用于：二次元要素精确复刻（特定角色名、`@画师名`、Danbooru 精细 tag）——那是 Anima 的地盘

## 资产与路径

| 用途 | 绝对路径 |
|---|---|
| 模型仓 | `<MODEL_ROOT>\` |
| ComfyUI 挂载根 | `<MODEL_ROOT>\comfy\`（`extra_model_paths.yaml` 块名 `ai_model_store`，无 is_default） |
| 推理 DiT | `comfy\diffusion_models\krea2_turbo_nvfp4.safetensors`（7.67 GB，942 张量，28 blocks） |
| 推理 TE | `comfy\text_encoders\qwen3-vl-4b-heretic_nvfp4.safetensors`（3.06 GB，**唯一可用**） |
| VAE | `comfy\vae\qwen_image_vae.safetensors`（0.25 GB，与 Anima 共用同一份 Wan2.1 causal-3D VAE） |
| 训练包 | `<MODEL_ROOT>\train\pkg\`（287 文件 / 16.97 GB，含强制依赖的 `text_encoder\` 8.88 GB BF16） |
| 训练器 | `<MODEL_ROOT>\train\TrainerStudio\`（`venv` 在内） |
| 一键训练 | `<MODEL_ROOT>\train\krea2_run.py` |
| 无人值守队列 | `<MODEL_ROOT>\train\night_queue.py` + 任务清单 JSON |
| 成品 | `<MODEL_ROOT>\lora_out\`（final 固定名 `Krea2_FINAL_LoRA.safetensors`，会覆盖，**每跑完必须改名归档**） |
| 打标脚本 | `<MODEL_ROOT>\_inbox\caprun.py`；洗风格词用 `cap_clean.py` |

## 环境安装（四个坑，按序踩过）

1. **pip 26 + 清华源 = 取不到任何包**（返回空索引）。改用 `https://mirrors.aliyun.com/pypi/simple`。
2. **PyTorch 官网单连接 162 KB/s**。改走 `https://mirrors.aliyun.com/pytorch-wheels/cu130/`，16 段并发实测 16 MB/s。装 torch 用本地轮子，torchvision/torchaudio 用 `--no-index --find-links` 取 cu130 版（否则拿到 `+cpu` 版）。
3. **transformers 5.25 的 `kernels` 包**会去 HF 校验发布者信任，离线或镜像环境必报错。处置：`pip uninstall kernels` + 在 `1_pre_cache_krea2.py` 的 `from_pretrained` 加 `use_kernels=False`（原文件留 `.py.bak`）。
4. **diffusers 必须用固定 commit 源码包**（`requirements.txt` 里钉的 GitHub zip）。GitHub 直连会断，用 `https://ghfast.top/https://github.com/...` 代理下 zip，再 `pip install <zip>`。

装完自检：`venv\Scripts\python.exe -c "import torch;print(torch.__version__, torch.cuda.is_available())"` → 应为 `2.14.1+cu130 True`。

## 参数表（RTX 5070 Laptop 8 GB 实测）

| 分辨率 | rank | 步速 | 显存 | 可否 |
|---|---|---|---|---|
| 768² | 16 | 9.3 s/it | 6180 MiB | ✅ |
| 768² | 32 | 9.3 s/it | 6180 MiB | ✅ |
| **768²** | **64** | **约 10 s/it** | 贴线 | ✅ **定稿** |
| 1024² | 16 | 16.1 s/it | 6732 MiB | ✅ 但容量太小 |
| 1024² | 32+ | — | 超预算 | ❌ 优化器多 0.65 GB |

**dim 与分辨率互斥**：dim64 的优化器状态约 2.6 GB，1024² 的激活 3.79 GB，两者相加直接爆 6.55 GB 的 PyTorch 预算。**要容量就降分辨率，要分辨率就砍容量**，二选一。

定稿：`dim 64 / alpha 32 / lr 5e-5 / cosine + warmup 100 / bf16 / 768² / save_every 250`，步数规则 **图数 × 8，夹在 400–2000**。

## 三条反直觉实测（别重犯）

1. **磁盘溢出不是瓶颈**。把 `ram_reserve_gb` 从 8 降到 3 能消除溢出（1.95 → 0 GB），步速不变（16.09 → 16.33 s/it），内存却顶到 98%。那部分数据早已预取，IO 不占关键路径。
2. **显存不是占得越多越快**。手动 `resident_blocks=4` 让显存从 6732 涨到 7678 MiB，步速反而慢 0.5–0.75 s/it——多占的正是分配器余量，一紧张就抖。
3. **真瓶颈是每步把 6.08 GB 块从内存搬进显存**，PCIe 固定开销，调参改不动。默认 `resident -1` + `ram_reserve 8` 已是最优。

## 打标（本地无审查眼睛，不读图）

引擎必须是 **PrismML fork**：`<COMFY_SUITE>\llama.cpp\Bonsai-demo\bin\cuda\llama-server.exe`。原版 llama.cpp 读不了 ternary 权重，报 `ggml type 143`。

定稿配置（视觉塔放 GPU，快 2.4 倍）：

```
-m <Bonsai2 PTQ1_0.gguf> --mmproj <mmproj-Q8_0.gguf>
-ngl 99 -fa on -ctk q4_0 -ctv q4_0 -c 8192 -np 1 -b 512 -ub 512 -n 8192
--jinja --reasoning-budget 4000 --temp 1.00 --top-p 0.95 --top-k 20 --min-p 0 --presence-penalty 0
```

坑位：

- **不要加 `--no-mmproj-offload`**：那是为 28K 上下文省显存设计的，代价是图像编码走 CPU（103 s/张 vs 43.5 s/张）。
- `max_tokens` 给 3000 会被思考吃光、正文为空（实测 2/24 空标），给 7000 才稳。
- Qwen3-VL 系必须加 `--image-min-tokens 1024`，否则细节精度下降。
- 关思考会显著掉标质量，**保留思考**。
- 35B-A3B 可替代（34.9 s/张），但有幻觉前科，只作 10% 抽检复核。

caption 口径：自然语言散文 **40–55 词**，句首写触发词 `in the style of <名>`，**不写风格词**（anime / watercolor / masterpiece / artist 之类），跑完用 `cap_clean.py` 机械洗一遍。

## 一条命令

```bash
python <MODEL_ROOT>\train\krea2_run.py --data <数据集目录> --name <英文短名> \
  --steps <图数×8 夹 400–2000> --res 768 --rank 64 --alpha 32 --lr 5e-5
```

加 `--skip-cache` 复用已有缓存；`--dry` 只打印将写入的设置。

无人值守（白天无人，夜间串跑）：

```bash
python <MODEL_ROOT>\train\night_queue.py <MODEL_ROOT>\train\tasks_night1.json
```

队列按序执行 打标 → 清洗 → 清续训状态 → 训练 → 归档，全程落 `night_queue.log`，中断可续跑。

## 必守的坑

- **续训陷阱**：输出目录留 `current_step.txt`/`optimizer.pt`/`resume_checkpoint\`，新任务步数若小于已存步数，训练器直接判「已完成」退出（日志只有 `Training completed!`，没有任何 Step 行）。**换数据集前必须清空这三个**。
- **训练前关 ComfyUI**：它单进程吃 15.7 GB 内存，开着跑训练会让系统顶到 93%。
- **训练包内 8.88 GB BF16 TE 不能删**：`1_pre_cache_krea2.py` 硬编码读包内 `text_encoder/`，删了整包重下。
- **上游 `text_encoder/config.json` 曾经缺失**：包下完要逐文件比对 HF tree，缺了手工补。
- **final 权重同名覆盖**：`Krea2_FINAL_LoRA.safetensors` 每跑覆盖，必须立即改名归档。

## 出图验收

ComfyUI 8188，T2I：8 步 / CFG **1.0**（Turbo 蒸馏，CFG>1 会发灰过糊）/ euler + simple / 1088×1904 / shift 1.15 由 `sampling_settings` 内置，**不要另加 ModelSamplingAuraFlow 否则叠加两次**。

LoRA 用 `LoraLoaderModelOnly`（Krea 2 的 TE 不参与 LoRA），强度 1.0 起试，再试 0.8 / 1.2。

CFG=1.0 时**负面提示词完全不起作用**，所以「只有一个角色」这类约束必须写进正向自然语言（`Only one child in the picture, nobody else`），不能靠负向压。

## 判据

- 训练成功的唯一判据：`lora_out\` 出现 `Krea2_FINAL_LoRA.safetensors`，且张量覆盖 **28 块**（792 张量 / 112 MB @ dim16；dim64 约 450 MB）
- 出图成功的判据：ComfyUI `/history` 里 `status_str == success` 且有 images
- 不要用 loss 数值判好坏：本机 40 步 loss 0.06–0.086 波动正常

# Anima LoRA 训练参数速查、Swap 档位、Must-not 全集、自检与排障

> Extracted verbatim from purified `SKILL.md` lines 189-270.

## 参数速查（本机口径，母本值，别随手改）

| 项 | 值 | 说明 |
|---|---|---|
| network_dim / alpha | 64 / 32 | 四档通用 |
| learning_rate / TE lr | 5e-5 / 5e-5 | cosine + warmup 20 |
| optimizer | AdamW8bit | 8G 卡够用 |
| mixed_precision | bf16 | |
| blocks_to_swap | **分档，见下表** | 按「层数 × 底模体积」选档，不写死 |
| max_data_loader_n_workers | 2 | |
| seed | 42022 | 换层也照抄，保证可比 |
| 分辨率 / 桶 | 1024 / 512-1536 | dataset toml 里 |
| batch / repeats | 1 / 1 | 步数账按此算 |
| timestep / flow_shift | logit_normal / 3.0 | anima_arguments |
| network_train_unet_only | true | 只训 DiT 侧 |

### swap 档位表（2026-12-02 实测，RTX 5070 Laptop 8 GB）

| 组合 | 现行值 | 备档 | 回退 | 实测依据 |
|---|---|---|---|---|
| **28 层 + anima_baseV10（2.09B）** | **swap 0** | swap 8 | swap 16 | swap 0：峰值 7402 MiB、3.16~3.28 秒/步、无 OOM；swap 8：5934 MiB、3.53 秒/步；swap 16：4888 MiB、3.68 秒/步 |
| **40 层 + Anima-2.9B-preview-v1（2.9B / 5.5G）** | **待实测** | swap 8 | swap 16 | 权重体积更大、显存更紧，能否归零未验证，**禁止照抄 28 层的 swap 0** |

- 判据：显存红线 **7400 MiB**；只要不 OOM 就不主动停（判停权在项目负责人）
- 启动期**先慢后快**：前 1~2 分钟读数不可用来判死，至少看 3~4 分钟再下结论
- swap 只改 block 搬运策略，不改训练数学；同一批内必须固定同档，不得边跑边改

缓存：`cache_latents_to_disk` + `cache_text_encoder_outputs`。**latent 缓存的键里不含 dit 身份**，所以换层（28↔40）只要 `qwen3_path` / `vae_path` **逐字相同**就能直接复用，省掉一轮编码（28 层角色档当年就这么复用的）；**改 TE 或 VAE 的路径/文件 → 缓存全部失效，必须清空 dataset 目录下的 cache 重来**。

## Must-not（违反即废）

- ❌ **不问项目负责人就定底模**，或沿用上一批底模当默认
- ❌ 跨层配底模/角色档/风格档（28 层的档挂 40 层底模 = 静默失效）
- ❌ 把 `anima_baseV10_txt`（TE）当 `dit_path`
- ❌ 训练时同时开 ComfyUI / 并行跑第二个训练任务
- ❌ 擅自改 lr / dim / alpha / seed（破坏单变量与可比性）；`blocks_to_swap` 只准按 swap 档位表整档设定，不得当作画质对照变量
- ❌ 审改 WD14 标签，或跳过判图自己定稿
- ❌ 训练集跑 `dedup_captions.py` 后 `text` 类标签被清空还不补回（等于让模型把画面文字当画风学，出图必然带字）
- ❌ 决定用双流程后跳过 `tag_render.py`；或补完渲染维度不接 `dedup_captions.py`（同轴词会互相抢权重）
- ❌ 删/改上一代的 final、门牌、说明牌
- ❌ 把 `save_every_n_epochs` 写成 0（要"只留 final"就删整行）
- ❌ 改 `style_v2_261025` 母本目录里的任何文件（克隆目标另起新目录）
- ❌ 信 `chain.log` 的"收工"当完成判据
- ❌ **只硬链门牌、不写说明牌、不建当批入库台账**（等于交付半成品；台账要**每练新建一份**，不覆盖历史）

## 自检清单（收工对一遍）

- [ ] 数据集 caption 已过 `tag_render.py`（渲染维度；或明确本批不用双流程）
- [ ] 数据集 caption 已过 `dedup_captions.py`（有预览报告或 `--apply` 记录）
- [ ] `job_spec.json` 里底模是项目负责人选的，且与 run toml 的 `dit_path` 一致
- [ ] `preflight.py --job` 退出码 0，配对行是 `OK`
- [ ] 每档步数落在 1500~5000（或已报备项目负责人）
- [ ] 存档纪律 = 项目负责人当批要求（默认只留 final）
- [ ] 四档 `rc=0`，每档 final safetensors 真实存在且大小 ≈ 层数对应量级（28 层 ≈ 530MB、40 层 ≈ 792MB）
- [ ] 门牌已硬链、角色档门牌在位
- [ ] **每档门牌旁都有 `.safetensors.txt`**，且三样齐全：模型介绍 / 触发词 / 推荐提示词
- [ ] **当批入库台账已新建**（`docs\模型入库记录_<日期>_<主题>.md`），清单表与验证张数对得上
- [ ] 测试格 / 重仿张数 = 计划张数，全 rc=0
- [ ] 三联已出，默认强度**留给项目负责人拍板**
- [ ] 旧代产物零改动（时间戳可查）
- [ ] ComfyUI 已关（不占卡）

## 排障（踩过的，按症状查）

| 症状 | 原因 / 处置 |
|---|---|
| `--detach` 打印了 pid，几十秒后进程没了、日志只有一行 | 宿主回收了脱离进程树；改受管后台跑 `--worker` / `--run`，起跑 90 秒后做三查 |
| 训完挂上没效果、图里没角色也没风格 | 混层。`preflight.py --base … --character …` 看配对行；或风格档是 40 层门牌 |
| 训练启动即报 `dit_path` 相关错 | 把 `anima_baseV10_txt`（TE）当底模了，换回 `anima_baseV10.safetensors` |
| CUDA OOM / 显存打满 | 按 swap 档位表调高（28L：0→8→16）；或同时开着 ComfyUI；或另有一个训练进程没退 |
| `CUDA error: unknown error`（缓存/训练中偶发） | 先清 `datasets\<名>\latent_cache` 后原样重试；连续复现再按 swap 档位表降一档 |
| `chain.log` 显示收工但没有产出文件 | 竞态污染前科；**以 final 落盘为判据**，回看 `train_<name>.log` 尾部报错 |
| 首轮特别慢、卡在 "caching latents" | 首次生成 latent/TE 缓存，正常；复用缓存后才快 |
| 缓存阶段专用显存只有 0.3~0.5 GB、GPU 利用率忽高忽低、风扇不转 | **正常，别当没跑起来**。`caching latents` 只跑 VAE，DiT 的 block 按 `blocks_to_swap` 驻留内存；实测 RTX 5070 Laptop（8 GB）缓存阶段 0.4/8.0 GB、62%、67°C、1.2~1.7 张/秒。进 `steps:` 后才到 ~7 GB、长期 100%、75~80°C。**判据看日志阶段名，不看显存** |
| 换了 TE/VAE 后训练报缓存维度不匹配 | 缓存键不含 dit 但含 TE/VAE 口径；清 `datasets\<名>\*_cache*` 重来 |
| `save_every_n_epochs = 0` 报 ZeroDivisionError | 要只留 final 就**删整行**（None），别写 0 |
| 28 层训出来 loss 比 40 层高一截 | 层数变了量级会飘，先看 trend 与出图；不收敛/爆才停链排查 |
| 出图 rc=5 配置缺失 | 任务 JSON 少了 `base_model` / `character_lora`；runner 不留默认值 |
| 出图挂上门牌但风格很淡 | 28 层强度要重标定，先看三联再定；别直接抄 40 层的 0.7 |
| 磁盘不够（每档 ~792MB/40 层、~530MB/28 层） | 先砍中档（只留 final），再砍旧代中档；final 与门牌是硬链接，删门牌不释放空间 |
| 训练跑完门牌没出现 | ComfyUI loras 目录写权限/被占用；手动 `os.link` 或复制过去 |


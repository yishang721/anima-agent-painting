---
name: comfyui-lora-train
description: 在本机 anima-trainer 上训练 / 重训 Anima LoRA（角色、风格、概念）并收尾标定的全流程。开跑第一步**必须请项目方选底模**（本技能不设默认底模，层生态由底模决定）→ 数据成对校验 → 步数账 → 建库 → 预检 → 链式串行训练（脱离会话 + 熔断）→ 看门（判据 = final 落盘）→ 硬链门牌 → 测试格 → 重仿强度标定 + 三联判图。当用户说「重训这个 LoRA」「练个风格档」「28 层重训一遍」「换个底模再练」「训练任务」「跑训练」「出个 28 层版」时使用。触发词：训练 LoRA、重训、炼 LoRA、anima 训练、风格档训练、角色档训练、28 层重训、40 层重训、底模配对、步数账、链式训练、强度标定。
agent_created: true
---

# Anima LoRA 训练全流程

**一句话**：**先请项目方选底模**（层生态跟着它走）→ 数据集图+txt 成对校验 → **双线 caption（WD14 内容 + 像素法渲染维度）→ 机械去重** → 步数账 → 从母本克隆 run toml（**只改 3 处**）→ 预检 → 链式串行训练（后台 + 熔断）→ 看门等 **final 真实落盘** → 硬链门牌 → **门牌旁写说明牌 `.txt`（介绍 / 触发词 / 推荐提示词）+ 当批入库台账** → 测试格 → 重仿强度标定 + 三联判图 → 提交项目方定档。

链路已跑通两代（`style_v2_261025` 40 层四档、`style_v28_261025` 28 层四档），接手直接建库开跑，**不要重新摸环境**。

## 铁律

1. **底模永远先选，且由项目负责人选**：第一步是 `list_bases.py` 把真实候选摊给项目负责人。**本技能没有任何默认底模**——"上次 40 层就还用 40 层"是明令禁止的傻事。底模决定：层生态（28/40）、角色档能不能配、风格档门牌后缀、缓存能不能复用。
2. **配对红线**：底模、角色档、风格档必须**同层生态**。28 层全家桶 = `anima_baseV10` + `*_anima28` + `*_28` 风格档。**混层挂载 = 静默失效**——不报错、rc=0、图里就是没角色/没风格，最难查。
3. **层数读文件头，不看文件名**：`miaomiaoRealskin_anima13` 带 13 却是 28 层；`yixiaoshang-illv3final` 是 SDXL 根本挂不上。探针算法 = safetensors 头里 `blocks.N` 最大编号 +1；出现 `input_blocks / output_blocks / down_blocks` 判 SDXL。
4. **`anima_baseV10_txt` 是文本编码器不是底模**：禁止当 `dit_path`。同理任何 1.1GB 左右、没有 DiT block 的都不是底模。
5. **单卡串行**：8G 卡一次只跑一个训练任务。**训练与出图互斥**——训练前 `netstat` 查 8188，开着 ComfyUI 先关。
6. **存档纪律**：默认 **只留 final**（`save_every_n_epochs` 整行删掉，训练器最后会存 `<output_name>.safetensors`）。项目负责人要中档才写 `save_every_n_epochs = epochs - 1`（中档 + final 两件）。**别写 0**——写 0 会踩 `% 0`。
7. **单变量**：相对母本只改「底模 / 输出名 / 存档纪律」三处，lr / optimizer / dim-alpha / seed / 采样**逐字不动**；`blocks_to_swap` 按 swap 档位表整档设定（性能档，不改训练数学），同批内固定。两代产物要能对照，参数一改就没法比。
8. **打标机械喂，不做语义增删，但必须补渲染维度 + 机械去重**：WD14 出什么收什么，再用像素法补 WD14 词表缺失的渲染维度，最后跑 `dedup_captions.py` 归并重复/互斥；判图与定稿权都在项目负责人。两步都只做机械处理，不按画面判断、不补写动作/服装/构图。
9. **不动上一代产物与门牌**：新档另起后缀名（`_28`），旧四档 final / 门牌 / `.txt` 一个字节都不碰；去留由项目方判定。

## 判三件事（开跑前先问清）

| 问 | 影响 |
|---|---|
| **练什么**（角色 / 风格 / 概念） | 决定数据集、触发词写法、验收方式 |
| **什么底模**（项目负责人选） | 决定层生态、配对、缓存复用、门牌后缀 |
| **多少张 / 多少步** | 决定步数账与熔断窗口；项目方提供参考值，agent 只算账 |

## 固定资产（一律引用，禁止内联重写）

| 资产 | 绝对路径 |
|---|---|
| 训练器（venv：py3.11 + accelerate 1.6） | `…\anima-stack\anima-trainer\`（venv 内 `accelerate.commands.launch anima_train_network.py --config_file=<run.toml>`） |
| 底模 / TE / VAE | `…\anima-stack\model\`（28 层 `anima_baseV10` + `qwen_3_06b_base` + `qwen_image_vae`） |
| 数据集（图+txt 成对） | `…\anima-trainer\datasets\<名>\`（rep1，桶 512-1536，分辨率 1024） |
| 母本作业（40 层四档，可克隆） | `…\anima-trainer\training_jobs\style_v2_261025\`（4 份 `*_run.toml` + `dataset_*.toml`） |
| 28 层先例（单变量模板） | `…\training_jobs\yixiaoshang_anima28\`（`dit_path=anima_baseV10` + 删 network_weights + 从零训） |
| 链式/看门/重仿/三联脚本模板 | `…\skills\comfyui-lora-train\assets\`（chain / watch / gen_chongfang / make_triple） |
| **说明牌 + 入库台账生成器** | `…\skills\comfyui-lora-train\scripts\make_card.py`（读 safetensors 元数据 → 门牌旁 `.safetensors.txt` + `docs\模型入库记录_<日期>_<主题>.md`） |
| **caption 渲染维度补线** | `…\skills\comfyui-lora-train\scripts\tag_render.py`（调用 `comfyui-fangtu-i2t2i\scripts\render_metrics.py` 像素法，零模型、零显存） |
| **caption 机械去重** | `…\skills\comfyui-lora-train\scripts\dedup_captions.py`（复用 `comfyui-fangtu-i2t2i\scripts\tag_to_prompt.py` 的规则表，训练集走 style 模式） |
| 说明牌落点（紧贴门牌） | `…\ComfyUI\models\loras\<门牌>.safetensors.txt`（**每档一张，写清介绍/触发词/推荐提示词**） |
| 入库台账落点（每练一份，新建不覆盖） | `…\project\docs\模型入库记录_<YYYY-MM-DD>_<主题>.md` |
| 出图 runner（多 LoRA 数组版） | `…\workspace\batch_impl\tools\run_fangtu.py`（**必须显式给 `base_model` / `character_lora`**，缺项 rc=5） |
| ComfyUI（H3 分支 8188） | `<COMFY_SUITE>\H3\ComfyUI-MiniMaxH3-Turbo\`，`launch_official.bat` |
| 出图 venv（跑 runner / 打标） | `…\lora-scripts-v1.12.0\venv\Scripts\python.exe` |
| 仿图 SOP（出图侧规则） | `…\batch_impl\SOP_batch_impl.md` |

`PY` = `…\anima-trainer\venv\Scripts\python.exe`
`SKILLS` = `<SKILLS_DIR>\comfyui-lora-train`
`RAW` = `…\anima-stack\workspace`

## 主流程（10 步）

### 0. 配置门（**先询问项目方，不许自己定**）

```bash
"$PY" "$SKILLS/scripts/list_bases.py"                  # 底模候选 + 已训档按层分组
"$PY" "$SKILLS/scripts/list_bases.py" --pair anima_baseV10.safetensors   # 只看能配这个底模的档
```

拿清单问三件事：**底模选哪个？角色档配谁？这批要训几档、各多少 epoch？**
项目方提供定后把结论写进 `job_spec.json` 并记 `run_log.md` 一行：`底模=… / 角色档=… / 档=…`。**没给就不许开跑。**

### 1. 数据准备（图 + txt 成对，损坏自动排除）

```bash
"$PY" "$SKILLS/scripts/preflight.py" --base anima_baseV10.safetensors \
  --character yixiaoshang_anima28.safetensors \
  --datasets brush3_style,brush4_style --verify-images
```

- 成对率必须 **100%**：缺 txt 的图会被训练器静默跳过（白算），多出的 txt 无害但脏。
- `--verify-images` 逐张 PIL 验开不开；坏的移出数据集（**移出，不是删**）。
- 第一路（内容）一律 WD14 机械反推，固定 **`wd-eva02-large-v3`**（GPU 自动加载；阈值 0.35 / 角色 0.1），**不审不改**。
- 打标完成后、`preflight.py` 之前，按 **渲染维度补线 → 机械去重** 的顺序处理；每步都先预览，确认后 `--apply`：

```bash
# ① 第二路：补 WD14 没有的渲染维度（像素法，零模型、零显存）
"$PY" "$SKILLS/scripts/tag_render.py" --datasets "…\datasets\<名>" --report "…\datasets\<名>_render_preview.txt"
"$PY" "$SKILLS/scripts/tag_render.py" --datasets "…\datasets\<名>" --apply

# ② 机械去重：归并 WD14 与渲染线的同轴重复/互斥
"$PY" "$SKILLS/scripts/dedup_captions.py" --datasets "…\datasets\<名>" --report "…\datasets\<名>_dedup_preview.txt"
"$PY" "$SKILLS/scripts/dedup_captions.py" --datasets "…\datasets\<名>" --apply
```

#### 1b. 机械去重口径（2026-10-31 定档，复用仿图表）

- **只归并，不增删语义**：不判断画面、不补动作/服装/构图，不删发色/瞳色/服装等训练身份信息。
- 规则表来自 `comfyui-fangtu-i2t2i\scripts\tag_to_prompt.py`，本脚本直接加载同一份 `IMPLIES / ALIAS / PREFER / DROP_ALWAYS`，不另抄一份。
- 五类处理：蕴含（`cat_ears` 在 → 删 `animal_ears`）、同义（组内留优先词）、互斥（性别/发色/瞳色/真假耳）、昼夜（星空在 → 删蓝天）、丢弃（rating/水印/日期/质量词）。
- 训练集走 `style` 模式：**不套角色锚丢弃表**，发色、瞳色、服装标签全部保留。
- 同名 `.hi.txt` 存在时作为置信度分档，用来裁决白发/灰发这类互斥组。
- 默认预览；`--apply` 才写回。明细报告建议落到 `datasets\<名>_dedup_preview.txt`。

#### 1c. 渲染维度补线口径（2026-11-01 定档）

为什么加：WD14 的词表只有「图里有什么」，没有「怎么画的」（平涂/厚涂、硬边/柔和、笔触、光向），而这正是风格 LoRA 要学的那一维。

- **第二路不用大模型**：用 `render_metrics.py` 像素法（平坦区占比 / 过渡占比 / 边缘锐度 / 背景色阶 / 光向 R²），单张 0.08 秒、零显存，比本地 Qwen-VL 快 500 倍且实测更准。
- **不用 JoyCaption / Qwen 打这一维**：JoyCaption 对四张已知真值图给出逐字相同的回答（判不了渲染层）；Qwen 能判但 36~66 秒/张且更不准。
- **宁缺勿造**：像素值落在中间区间时该轴不写；`tag_render.py` 只追加渲染词，不改 WD14 原序、不动发色/瞳色/服装。
- **同轴互斥已内置**：WD14 已有 `sunlight` / `sidelighting` / `backlighting` / `rim light` 时不加 `directional lighting` / `rim light`；WD14 已判 `simple background` / `white background` / `transparent background` 时不加 `gradient background`。
- **2026-11-01 抽验**：24 张拼图 + 725 张全量；项目负责人修正 09/14/23 后判定可接受。已知短板是**背景轴偏过判**（`gradient background` 占 78.7%），截图黑边/透明底会带偏 → 这类图应直接移出数据集，别靠打标兜。
- 写回顺序固定：`tag_render.py` → `dedup_captions.py`。反了会把同轴词留下互相抢权重。

#### 1d. 文字区域探测口径（2026-11-15 定档）

**为什么加**：漫画/差分图里的对白、旁白、拟声字、悬浮字，WD14 只能给「有/无」这一个布尔，且这一位还会被 1b 的丢弃表删掉。结果是画面有字、caption 没字，模型只能把文字当画风学走，出图必然带字。

**工具**：`comfyui-fangtu-i2t2i\scripts\text_probe.py` + `…\project\models_绘图线\manga_text_yolo\best.pt`（Manga109 YOLO26s-seg，MIT，22.35 MB，`frame/text/balloon` 三类，无内容审查）。

```bash
"$PY" "…\skills\comfyui-fangtu-i2t2i\scripts\text_probe.py" --dir "<datasets\名>" --out "<datasets\名>_text_probe.json"
```

**读三个数，不做画面判断**

| 指标 | 含义 | 处置 |
|---|---|---|
| `text_pct` | 所有可见文字的面积占比（含气泡外悬浮字） | `<1%` 视为无字；`1-3%` 保留并确认 caption 有 `text`；`>6%` 移出或先擦 |
| `n_frame` | 宫格数 | **不参与筛选**：2026-11-15 项目方判定图，584 张被它判成宫格「全是正常的」，非漫画插画上边框/分镜线/人物轮廓都算 frame |
| `balloon_pct` | 气泡面积占比 | 与 `text_pct` 交叉看，`balloon` 高而 `text` 低说明气泡空 |

**必须守的一条**：`dedup_captions.py` 的默认丢弃表会把 `text / english_text / speech bubble / comic` 当出图负面词删掉。**训练集不能让它删**——2026-11-15 实测：WD14 原本给 388/1594 张打了 `text`，跑完 dedup 后覆盖率变 0%，等于把这批图的文字标注全部抹掉。处置二选一：

1. 训练集跳过 `dedup_captions.py`（本批明确不用这一步）；
2. 或跑完 dedup 后用 `text_probe.py` 的 `text_pct` 结果**机械补回**：`text_pct >= 1` 的图若 caption 无 `text`，按正序补 `text`（不带 `speech bubble` / `comic`，那两个是布局词，差分图不成立）。



### 2. 步数账（先算再跑，别跑到熔断才发现不够）

```
总步数 = 图数 × num_repeats × epochs / batch_size     # 本机 rep=1、batch=1 → 图数 × epochs
```

- 可接受区间 **1500 ~ 5000**；`preflight.py --job` 会把每档账目打出来并标区间内外。
- 项目方提供参考值，agent 只负责算账与提示偏差；例如 40 层四档：2908 / 2576 / 2480 / 2472。
- 判据不是"步数好看"，是 **loss 收敛且不爆**；换层数后 loss 量级可能略有差异，**参考不硬卡**。

### 3. 建库（一条 spec 生成整条产线）

写 `job_spec.json`（照 `references/examples/job_spec_style_v28_261025.json` 抄，改底模/名字/档位），然后：

```bash
"$PY" "$SKILLS/scripts/make_job.py" --spec <job_spec.json>          # 正式生成
"$PY" "$SKILLS/scripts/make_job.py" --spec <job_spec.json> --dry-run # 先看改动
```

它做四件事，全部按母本克隆、**单变量**：
1. `training_jobs\<jobname>\<ds>_run.toml` ×N —— 只改 `dit_path` / `output_name(+dir/logs)` / `save_every_n_epochs`（或删除），有 `network_weights` 一并删（从零训）。
2. `run_chain_<jobname>.py` —— 串行、`--detach` 脱离会话、每档 `fuse_min` 熔断（默认 420 min）。
3. `watch_<jobname>.py` —— 等 final 落盘 → 硬链门牌 → 起 ComfyUI → 测试格 → 重仿 → 三联 → 关 ComfyUI。
4. `gen_chongfang_<jobname>.py` + `make_triple_<jobname>.py` 落到测试目录。

### 4. 预检（30 秒，绿了才准占卡）

```bash
"$PY" "$SKILLS/scripts/preflight.py" --job "…\training_jobs\style_v28_261025"
```

查：venv/训练器/accelerate → 底模 + 层数 → 角色档 + 配对 → 每份 run toml 的 dit/output/存档/数据集/步数账 → 磁盘 → 8188 → GPU（占用 ≤7400MiB、系统内存留 ≥2G）。
退出码 `0` 通过（可带 WARN）｜`1` 硬失败｜`2` 没给底模（回去走第 0 步）。

### 5. 链式训练（后台跑，扛得住断会话）

```bash
# 受管后台任务（推荐）：整条命令挂到后台，跨工具调用存活
"$PY" "…\training_jobs\<jobname>\run_chain_<jobname>.py" --worker
```

- **⚠️ 别用 `--detach`**：`DETACHED_PROCESS` 派生的子进程在本沙箱**起完即被宿主回收**（实测只留下首行日志，进程列表零命中）。脱离会话只在有真实控制台的环境成立。要真正跨应用重启，只能上任务计划程序（系统级变更，先询问项目方）。
- 日志：`chain.log`（起跑/结束/熔断）、`train_<name>.log`（训练器 stdout）。
- **起跑 60~90 秒后必做三查**：`chain.log` 有「起跑 pid」→ `train_*.log` 有实质进度（不是只有 header）→ `nvidia-smi` 显存/利用率有变化。缺一就当没起跑。
- **一次一档**，失败或熔断即中止后续（不带着坑往下跑）。
- 训练期间**不要开 ComfyUI**、不要跑出图；每 30 min 看一眼 `nvidia-smi` 显存与 `tail` 日志。

### 6. 看门（判据只看文件，不信日志）

```bash
"$PY" "…\training_jobs\<jobname>\watch_<jobname>.py" --run     # 同样挂受管后台
```

- **判据 = 每档 `<ds><suffix>.safetensors` 真实落盘**。`chain.log` 的"收工"字样有竞态污染前科，不作证据。
- 落盘后：`os.link` 硬链门牌 `stylev2_<short><suffix>_final.safetensors` 到 ComfyUI loras；角色档门牌缺了顺手补。
- **紧接着写说明牌 + 台账**（看门会自动调 `make_card.py`，见第 7 步）。
- 然后起 ComfyUI → 测试格（N 档 × 3 场景 × 4 强度，seed 42）→ 重仿 → 关 ComfyUI → 三联 → 再刷一次台账回填张数。

### 6b. caption 改造：已试，**暂不采用**（2026-10-27 实测结论）

**现状口径：训练继续用纯 WD14 tag，不加自然语言描述。** 这条是试过之后收回来的，别再自作主张加。

做过什么：161 张 × 每段 **300~500 词**的 JoyCaption 描述，拼成 `质量前缀 + 1boy + 角色锚 + WD14 tag + 一句关系描述`，重训四档（`style_v30_261026`）。

结果（项目方判定图，四组 seed 交叉 + 两组独立样本）：

| 期望 | 实际 |
|---|---|
| 学会构图/透视 | ❌ 四档都没复现"举刀过头 + 手伸向镜头 + 大透视"，仍是正面立绘 |
| 保持画师记号 | ❌ 反而更容易丢（`navel` 这类标志笔触消失） |
| 至少不倒退 | ❌ 动作/构图漂移，同 prompt 同 seed 与旧档不一致；还出现偏色（衬衫蓝→灰绿）与杂物（凭空多出圆球） |

**归因（尚未验证，两条并存）**：
1. **描述太长稀释 tag** —— Anima 文本侧只有 **Qwen3-0.6B / 512 token**，300~500 词散文把 tag 的注意力挤掉
2. **0.6B 编码器对长句空间关系解析能力不足** —— 这是架构层，训再多轮也没用

**若以后还想试，必须满足**：
1. 描述压到 **≤60 词**，只写 tag 表达不了的**景别 / 机位 / 朝向与四肢位置**
2. **不写服装、不写颜色、不写背景**（tag 里已有，重复＝降权）
3. 必须**单档先验证**（161 张那档最便宜），确认"构图有改善**且**细节没掉"再铺开
4. 判据要有对照组、多 seed，不能单张下结论

**要构图正确的正解是 i2i，不是重训** —— `denoise 0.5` 已实证能保住构图/配色/姿势，成本一张 30 秒。

### 7. 写说明牌 + 入库台账（**练完必须做，不做等于没交付**）

```bash
"$PY" "$SKILLS/scripts/make_card.py" --job "…\training_jobs\<jobname>"            # 门牌卡 + 台账
"$PY" "$SKILLS/scripts/make_card.py" --job "…\training_jobs\<jobname>" --force    # 收尾回填验证张数
"$PY" "$SKILLS/scripts/make_card.py" --job "…\training_jobs\<jobname>" --dry-run   # 只预览不落盘
```

1. **说明牌**（紧贴门牌，`<门牌>.safetensors.txt`）必须有三段项目负责人点名的内容：
   - **模型介绍**：什么档、多少层、拿哪套数据多少张、rep×ep=多少步、lr/optimizer/dim-alpha、训练日、配套底模与角色档；
   - **触发词**：风格档写「无（WD14 标签驱动）」，角色/概念档**必须写全卡里的原词**；
   - **推荐提示词**：可直接复制的正向串（质量前缀 + 身份锚 + 场景）、负向串、采样参数、强度起点。
2. **入库台账**（每练一份，**新建不覆盖历史**）：`…\project\docs\模型入库记录_<YYYY-MM-DD>_<主题>.md`
   - 内容 = 入库清单表（门牌 / 画风 / 数据集 / 步数账 / loss / rc·用时 / 输出本体）+ 通用参数 + 配套与用法 + 验证记录（测试格·重仿·三联张数，自动数盘）+ 溯源。
3. 元数据**全部取自 safetensors 头**（`ss_epoch` / `ss_max_train_steps` / `ss_dataset_dirs` / `ss_learning_rate` / `ss_optimizer` / `modelspec.date`），不手填；loss 从 `train_<档>.log` 取最后一处 `avr_loss=`；rc/用时从 `chain.log` 取。
4. 已存在的说明牌默认**跳过**（保护上一代卡），要覆盖加 `--force`。

### 8. 重仿强度标定（换层必须重标定）

```bash
"$PY" "<test_dir>\gen_chongfang_<jobname>.py"     # 看门会自动调；也可单独跑，已在跑 ComfyUI 则复用
"$PY" "<test_dir>\make_triple_<jobname>.py"       # 2×3 版式：原图 | 上代基线 | 各强度
```

- 5 个胜出组用**原提示词 + 原画幅 + seed 42**，每档扫 `0.7 / 1.0 / 1.2 / 1.5`。
- **28 层的强度手感不保证从 40 层平移**——40 层"0.7 稳、1.2-1.5 浓"只是参照，必须重标定。
- 三联提交项目方定默认强度；agent 不替他选。

### 9. 交付

成果夹：`…\workspace\<jobname>_测试\`（测试格 / 重仿_5组 / 三联 / 任务 JSON / 日志）。
`run_log.md` 至少记：底模+层数、角色档、每档 epochs 与步数、四档 rc、loss 尾值、测试格成功数、重仿成功数、说明牌与台账路径、待项目方确认项（默认强度 / 是否砍中档）。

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

- ❌ **不询问项目方就定底模**，或沿用上一批底模当默认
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
- [ ] 三联已出，默认强度**留给项目方确认**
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

## 与相邻技能的分工

- **comfyui-fangtu-i2t2i**：拿源图批量仿图（出图侧）。本技能负责**造档**，它负责**用档**；本技能第 7 步的重仿直接复用它扩展过的 `run_fangtu.py`。
- **lora-model-forensics / comfyui-model-library-organize**：查模型血脉、判兼容、整理库；本技能只在配置门借它们的结论，不重复实现。
- **dataset-caption-audit**：要动打标策略时用它；本技能默认 WD14 机械喂、不审不改。

---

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

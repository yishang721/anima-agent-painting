---
name: comfyui-anima-edit
description: 对**已有图**做区域改动——换衣服 / 换配饰 / 改局部 / 裁切放大修手脚 / 扩图，不重画整张。链路 = mask（SAM3 文本分割或手画）→ `AnimaLLLiteApply(anima-lllite-inpainting-v2)` + `SetLatentNoiseMask` → KSampler → 本地羽化贴回 → 读数。当用户说「把这件衣服换成…」「姿势不变只换衣服」「这块改掉」「手/脚修一下」「扩图」「局部重画」时使用。触发词：换衣、换衣服、换装、局部重绘、局部重画、inpaint、区域重画、改局部、修手、修脚、手指、扩图、outpaint、mask、SAM3、LLLite inpainting、贴回。
agent_created: true
---

# Anima 区域编辑（换衣 / 局部 / 手脚 / 扩图）

**一句话**：**这是「编辑」不是「生成」**。mask 定范围 → 原图当条件 → LLLite 给结构 → 贴回兜底。**永远不要为了"去旧内容"去改条件图**（LLLite 自己会把 mask 内置零）。

链路已实测（261127 换衣：mask 外平均差 0.335 / 贴回后 0.012），`run_edit.py` 已能复现同一读数（43.72 vs 45.11，差异来自 v1 多挂了一条 strength 0 的角色档）。

## 铁律

1. **先算像素预算，再决定升分辨率还是裁切**：Anima 是 16 ch latent + patch 2×2 ⇒ **1 token = 16×16 px**。实测（1088×1904 成品，SAM3 框）：**手 118×151 px（约 7×9 token）、脚 257×173 px（约 16×11 token）**。所以指甲这类 8–10 px 的细节在 768 宽时压不出（0.5 token），**1.4× 升到 1088 宽才跨过 1 token 门槛**（2026-11-27 项目负责人实测：1088 版指甲出来了）。**缺陷先分类**：细节类（指甲、缝线、口袋线、高光）→ 升分辨率有效；结构类（指数、关节方向、指缝拓扑）→ 升分辨率无效，只能靠结构约束或裁切重绘。**负向词不是这类问题的原因**。
2. **条件图必须是原图**：`lllite.py` 里 `inpaint_masked_input=true` ⇒ `image = image * (mask < 0.5)`，mask 内像素被**强制置零**。喂灰底/白底/"净版"对条件毫无作用，只会拖累 `VAEEncode` 的 init latent（261127 v2/v3 就是这么废的）。**禁止造 clean plate。**
3. **一次只改一个变量**：mask 形状、denoise、prompt、负向、init 图，一次动一个。261127 v2 同时动了 5 处，读数全部作废、归因不能。
4. **跨架构禁令**：SD1.5 / SDXL 的 inpaint、ControlNet、BrushNet、PowerPaint、ADetailer 权重**一个张量都加载不进 Anima**（16ch latent / DiT / 无 UNet）。能借的只有**机制**（检测、裁切、贴回、色彩匹配），不能借权重。VTON 专用模型（CatVTON/IDM-VTON）是**写真向**引擎且换画风，不用于动画风角色。
5. **读数只当护栏，不当判据**：见 §6。好不好看、有没有整块阴影，由项目负责人看，agent 不越界下结论。
6. **不许读图**（沿用项目硬规矩）：不调看图工具、不渲染缩略图。允许的数值操作＝PIL 取宽高、`measure_edit.py`、MD5、mask 覆盖率。
7. **8G 串行**：一次一个任务，等落盘再提下一个。
8. **配置由项目负责人定**：底模 / 风格档 / denoise / seed / 画幅开跑前摊给他确认，agent 不设默认。
9. **mask 要盖住旧轮廓，且外扩 ≥ 2×羽化**：贴回用的高斯羽化是**双向**的，会把 mask 外原图往 mask 内渗约 `feather` px；旧衣轮廓正好压在边界上时不扩，**必然留一圈旧边**（261127 复现图就是这条：mask 紧贴 T 恤边 + feather 8 → 侧腰一圈旧轮廓）。`run_edit.py` 默认 `--grow 8 --feather 4`，换衣类给 `--grow 12~16`。旧轮廓要在 mask **里面**，不能在边上。

## 固定资产（绝对路径）

| 资产 | 路径 |
|---|---|
| runner | `SKILLS\scripts\run_edit.py`（本技能自带，节点图与 261127 v1 一致） |
| mask 生成 | `SKILLS\scripts\sam3_mask.py`（SAM3 文本分割，纯核心节点）；`mask_tools.py`（`grow` 外扩 / `union` 合并 / `stats` 覆盖率）；`crop_paste.py`（`cut` / `paste` 局部放大与贴回）；`outpaint_prep.py`（扩图贴画布 + 出新增区 mask） |
| 读数 / 贴回 | `SKILLS\scripts\measure_edit.py`（`measure()` 与 `composite()` 可被 import） |
| LLLite 权重 | `…\ComfyUI\models\model_patches\anima-lllite-inpainting-v2.safetensors`（28 block × 4 target，65.8 MB） |
| 同类 LLLite | 同目录 `-pose-1` / `-lineart-1` / `-depth-1` / `-scribble-1`（结构控制，可与 inpaint 叠加，见 §7） |
| SAM3 权重 | `…\ComfyUI\models\checkpoints\sam3.1_multiplex_fp16.safetensors`（1.75 GB，848M 参数，2026-11-27 已装，SHA256 已核） |
| 手部 LoRA | `…\ComfyUI\models\loras\06_detail\FixHands_Anima_v1.safetensors`（136.75 MB，28 层，触发词 `good hands`） |
| 底模 | `waiANIMA_v10Base10.safetensors` / `anima_baseV10.safetensors`（28L，与 28 层 LoRA 同阵营） |
| 文本编码器 / VAE | `qwen_3_06b_base.safetensors` / `qwen_image_vae.safetensors` |
| ComfyUI | `<COMFY_SUITE>\H3\ComfyUI-MiniMaxH3-Turbo`（8188，`launch_official.bat`） |
| 成品 | `<DRAW_ROOT>\sd-webui-aki\output\<YYYY>\<MM>\<YYMMDD>\` |
| 过程区 | `…\workspace\编辑_<YYMMDD>\`（mask / raw / metrics / 脚本副本） |

`PY` = `…\H3\ComfyUI-MiniMaxH3-Turbo\python_env\python.exe`（有 numpy/PIL/torch；系统 python 没有 numpy）
`SKILLS` = `<SKILLS_DIR>\comfyui-anima-edit`

## §1 判型：这次是哪一种编辑

| 类型 | mask 来源 | denoise | 备注 |
|---|---|---|---|
| 换衣服 / 换配饰 | SAM3 文本（`shirt` / `shorts` / `hat`） | 0.85–0.90 | 躯干 token 充足，稳 |
| 改局部（颜色、血、道具） | SAM3 或手画 | 0.75–0.85 | — |
| 修手 / 修脚 | 裁切框（坐标手填即可） | 0.75–0.85（在放大后的裁切图上跑） | **必须先放大**，见 §4 |
| 扩图 | pad 后只涂新增区 | 0.85–0.95 | 已实测通过（§5，项目负责人 2026-11-27 认可） |
| 去物（擦掉某物） | SAM3 文本 | 0.85–0.95 | 提示词写周围背景 |

## §2 mask 从哪来（三选一）

### 2.1 SAM3 文本分割（首选，2026-11-27 本机实测可用）

```bash
"$PY" "$SKILLS/scripts/sam3_mask.py" --src <原图> --outdir <过程区>/mask \
     --prompt "shirt" --prompt "shorts" --prompt "hat"
```

- 节点链：`CheckpointLoaderSimple(sam3.1_multiplex_fp16) → CLIPTextEncode → SAM3_Detect → MaskToImage`，**全部核心节点，不需要插件**（`comfy_extras/nodes_sam3.py`）。
- 提示词 **≤32 token**；一个提示词默认只回 1 个实例，要多个写 `cat:3`；多个提示词逗号分隔。
- 本机实测（`仿_1750697136678_i2i_主far.png`，768×1344 动画风）：`shirt` → 7.17%（bbox 227,390–607,752）；`shorts` → 3.37%；`clothes` → 7.17%。
- 与 261127 颜色启发式 mask 对比：**IoU 0.654，启发式多圈了 36716 px、SAM3 只多 1618 px** ⇒ SAM3 基本是启发式的紧致子集，**精度更高、漏得更少**。颜色启发式自此只当草稿。
- 拿到的 PNG 进流水线时必须 `ImageToMask(channel=red)`；**直接吃 `LoadImage` 的 MASK 输出是 alpha，会全黑**。

### 2.2 手画（Painter / MaskEditor）
官方 inpaint 模板原话：*"Use the Painter node to draw mask"*。改脸、改配饰、形状不规则时用它最省事。

### 2.3 颜色/背景启发式（**只当草稿**）
白衣、浅背景、叠穿必漏。禁止直接进正式批次。

## §3 换衣固定链路（命令模板）

```bash
"$PY" "$SKILLS/scripts/run_edit.py" \
  --src <原图> --mask <mask.png> --outdir <过程区> --tag 换衣_水手服 \
  --base waiANIMA_v10Base10.safetensors \
  --loras "stylev4_tiaoliang_v4_final.safetensors@1.4,stylev4_far_tarooo_v4_final.safetensors@0.7,wool_style_28_final.safetensors@0.7,02_style\anima-base-1-masterpiece-v51.safetensors@0.5" \
  --prompt "white sailor shirt, navy collar, red neckerchief, pleated shorts" \
  --negative "t-shirt, denim shorts, jeans, hoodie" \
  --denoise 0.9 --seed 42 --feather 8
```

| 参数 | 值 | 为什么 |
|---|---|---|
| 条件图 / init 图 | 原图（脚本默认，不提供开关改灰底） | §铁律 2 |
| `AnimaLLLiteApply` | `strength 1.0`、`start 0`、`end 1` | 官方模板口径 |
| denoise | **0.90** | 261127 v1 实测；0.95 未归因，别一次跳 |
| steps / cfg / 采样 | 30 / 4.5 / `er_sde` + `simple` | 与项目现有口径一致（官方模板是 30/4/euler/1.0，另一条路） |
| prompt | **只写新衣服 + 材质/光照** | 写整段服装会把景别焊死 |
| negative | 只加旧衣名 + 本技能默认串 | **手部负面最多 2 个**，堆 6 个会反向糊手 |
| 贴回 | `--grow 12`、`--feather 4`（grow ≥ 2×feather） | v1 的 0.335 → 0.012；羽化双向渗色，mask 边上留旧轮廓就是这里没配对 |
| 角色档 | **不要挂 strength 0 的角色档** | 数学等价但会引入数值漂移（本次实测 45.11→43.72 的来源） |

## §4 细节不足：先升分辨率，再谈裁切

**判型（2026-11-27 实测校准）**：

| 缺陷 | 例子 | 有效手段 | 无效手段 |
|---|---|---|---|
| **细节类** | 指甲、趾甲、口袋缝线、布料织纹、高光、睫毛 | **升分辨率**（768→1088 宽＝1.42× 边长≈2× token，8G 跑通）；必要时再叠一点 `context_detailer` 档 | 堆负向词、加 LoRA、调 CFG |
| **结构类** | 手指数、关节朝向、指缝拓扑、四肢连接 | 裁切放大后重绘（§4.1）、DWPose/lineage 结构条件 | 升分辨率（只对纹理有边际收益，对拓扑几乎无效） |

理由（`[文献]`）：VAE 8× 下采样是**硬天花板**——"decoder cannot reconstruct what was never encoded"；
同一批文献也指出「提高分辨率对纹理错误有边际收益，对拓扑与几何错误几乎无效」。
本机 1088×1904 实测：指甲从"完全没有"变成"能看见"，脚趾甲一直有（脚 bbox 面积是手的 2.5 倍且趾甲正对镜头）。

**升分辨率参数联动**（很重要，忘了就留轮廓）：`grow`、`feather` 都要按边长比例放大——768 用 grow 12 / feather 4，1088 就用 **grow 17 / feather 6**（`run_edit.py --width 1088 --height 1904` 时手动给）。横纵比按原图算：768:1344 = 4:7 → 1088:1904。

### §4.1 修手脚：裁切放大重绘（结构类缺陷才用）

```
手部坐标（SAM3 "hand" 或手填，包含整只手 + 手腕）
  → crop_paste.py cut --size 512（放大到手掌占 ≥60%）
  → run_edit.py --src <放大裁切> --mask <手掌 mask> --denoise 0.80
  → crop_paste.py paste 贴回（--feather 6）
```

- **为什么必须放大**：手掌 45 px = 2.8 token；放大到 300 px = 19 token，五指各 3–4 token 才进"能画"区间（§铁律 1）。
- 手部提示词写法：`(hand:1.2), five fingers, natural finger length` + 该手在做什么；负向只留 `bad hands, extra fingers` 两条。
- LoRA 辅助：`FixHands_Anima_v1`（触发词 `good hands`）**只在整图出图时**挂来少崩，不指望它解决全身手；裁切重绘时可挂 0.5–0.7 一起用，★ 未测。
- **HandRefiner / MeshGraphormer 不装**：本机缺 `graphormer`/`mediapipe`/`trimesh`/`timm`，且它要 SD1.5-inpainting 主模型（本机没有）+ 深度 ControlNet，属跨架构链路，输出还得回 Anima 重画。手 <60×60 px 它自己也检不到。
- 261125「手部局部重绘判死刑」的旧结论**只对 SDXL 跨模型臂成立**，别拿它否决本条。

## §5 扩图（outpaint）

**前置**：`outpaint_prep.py`（贴画布 + 出新增区 mask，已离线验证）

```bash
"$PY" "$SKILLS/scripts/outpaint_prep.py" --src <原图> --outdir <过程区> \
     --canvas 1488x2112 --anchor bottom --fill blur --blur-radius 48 --grow-mask 32
# 出 outpaint_canvas.png（条件图/init）+ outpaint_mask.png（白=新增区，已往原图吃进 32px）
"$PY" "$SKILLS/scripts/run_edit.py" --src <过程区>/outpaint_canvas.png \
     --mask <过程区>/outpaint_mask.png --outdir <过程区> --tag 扩图 \
     --base ... --loras ... --prompt-file <该图的提示词> \
     --denoise 0.90 --grow 0 --feather 24
```

| 项 | 取值 | 为什么 |
|---|---|---|
| 条件图 / init | **canvas**（原图在原位，新增区被 LLLite 置零） | 扩图时原图必须贴进画布 |
| 画布填充 | **`--fill blur`（默认，半径 40–48）** | **别用 `edge`**：边缘拉伸留下一条直线，d0.9 时 init 残存约 10%，模型会沿用那条线 → 临界线肉眼可见（261127 v1 就是这么来的） |
| mask | 新增区 + **`--grow-mask 32`**（往原图里吃进 32px） | 吃掉接缝处的色差台阶；那 32px 会被重画，靠羽化过渡回原图 |
| 贴回羽化 | **`--feather 24`**（≥20） | 6px 时接缝是一条硬线；24px 才化得开 |
| `--grow` | **0** | 不要额外扩 mask（`--grow-mask` 已经在 prep 阶段做过） |
| denoise | 0.85–0.95 | 新增区没有旧内容要保 |
| 提示词 | **写整幅画面**（可直接用该源图的反推/机械转词结果） | 只写边缘会断层 |
| 画布取向 | 只补一个维度时用 `--anchor`；两个维度一起补用 `bottom`/`center` | — |

**新增区占比经验线**：≤25% 稳；25–35% 可试（261127f 用 39% 跑通，但主体比例待判）。
超过 35% 建议**分两步扩**（先左右、再上侧），每步 ≤25%，比一次到位稳。

**旧结论「Anima 本地扩图不可用」已作废**——那是没有 inpainting LLLite 时的误判。

## §5.1 扩完要不要缩回原比例

不要。扩图产出就是新画布尺寸的成品；若下游要原比例，另做裁切，不要缩图（会把刚生成的内容压回去）。


## §6 读数与验收

```bash
"$PY" "$SKILLS/scripts/measure_edit.py" <原图> <成品> <mask.png>
```

| 指标 | 用途 | 护栏线 |
|---|---|---|
| `diff_in` | 区域改没改 | **< 5 = 没改到**（denoise 太低 / mask 错位 / LLLite 没挂上） |
| `diff_out` / `out_changed_pct` | 有没有越界 | **> 1.0 / > 0.5% = 越界**（条件图被换 / 没贴回 / mask 太糙） |
| `lum_shift` `contrast_ratio` `hf_ratio` `seam_step` | 定位用（整块明暗、阴影密度、边界台阶） | **不设通过线** |

**校准表（261127 同一张图四条臂，项目方判定：v1 过、v2/v3 负）**：

| 臂 | diff_in | diff_out | lum_shift | contrast | hf | 人判 |
|---|---|---|---|---|---|---|
| v1 | 45.11 | 0.335 | −12.32 | 1.019 | 1.406 | 过 |
| v2 | 54.13 | 0.371 | **−0.82** | 0.848 | 1.180 | 负 |
| v3 | 50.18 | 0.350 | **−26.28** | 1.089 | 0.982 | 负 |
| 新 runner（贴回） | 43.72 | **0.012** | −12.47 | 1.014 | 1.378 | 待判 |

⇒ **这几个数跟"好不好看"不同序**。写进技能的理由不是拿来判图，而是防止 agent 用分数冒充判断。

## §7 可叠加的结构控制（★ 未跑，源码层面成立）

`AnimaLLLiteApply` 的补丁是**列表追加**（`model_patcher.py:665` `to["patches"][name] = ... + [patch]`），`predict2.py:896` 遍历 `patches["post_input"]`，每个补丁各写 `model_patch_data[self]` ⇒ **两个 LLLite 可以同时挂**（例如 `inpainting-v2` 定区域 + `depth-1`/`pose-1` 定结构）。首个验证批再验。

## §8 反例清单（别再犯）

1. mask 内涂灰当条件图 → 无效且拖累 init（261127 v2/v3）。
2. 一次改五个变量 → 读数全废。
3. 拿颜色启发式 mask 上正式批 → 白衣必漏。
4. 用整图读数（pixel_diff/高频）判手指数 → 手只占 0.3% 像素，永远测不出。
5. 挂 strength 0 的角色档"占位" → 数值漂移。
6. 全身图调参修手 → 见铁律 1。
7. 让 agent 拿分数替代判图。
8. **mask 紧贴旧衣边 + 大羽化** → 旧轮廓原样渗回（2026-11-27 项目负责人指出的"原来衣服的轮廓还是存在"）。mask 必须比旧衣大一圈，`grow ≥ 2×feather`。
9. **只扩不改 mask 来源**也不行：SAM3 的 `shirt` 比实际 T 恤小一圈（7.17% vs 启发式 10.57%），换衣类先 `mask_tools.py union` 把 SAM3 与启发式合起来，再 grow。
10. **把"细节不够"当结构问题去裁切重绘** → 白费功夫。指甲、缝线先试 1.4× 升分辨率；只有指数量/关节错才裁切。
11. **以为堆负向词能补细节** → 无效。细节缺失是 token 预算与 VAE 天花板，不是负向没给够。负向里 `blurry` 那串别再加码，过度压制反而让细节更平。

## §9 未验清单（写清楚，不装懂）

| 项 | 状态 |
|---|---|
| 裁切放大修手的实际效果 | ★ 未跑（本轮只到工具与判据） |
| 双 LLLite 叠加 | ★ 未跑（源码成立） |
| 扩图 | **已实测通过**（261127f，1488×2112 / 新增区 39% / seam_step −5.13→+1.29；项目负责人 2026-11-27 判「出的确实不错」） |
| 新增区 >35% 时的比例漂移 | 39% 实跑通过，主体未走形；更高占比未测（仍建议分步） |
| `FixHands_Anima_v1` 在裁切重绘里的剂量 | ★ 未跑 |
| denoise 0.95 的归因 | ★ 未跑（v2 是多变量，不能当证据） |

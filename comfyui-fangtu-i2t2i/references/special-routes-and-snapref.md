# 特殊分支路线、SnapRef 角色迁移与排障

---

> 从 `SKILL.md` 提纯移出，含 §7e–§7k 各定案分支、排障表以及角色迁移 + `SnapRef stitch OC路线`（261206 第二批实测）。

---

### 7e. 换 OC 固定路线（2026-10-30 定档，**全程不读图、不读标签**）

> **2026-11-25 起：OC 迁移优先走 §7i（SnapRef char + i2i）**。§7e 只在没有 SnapRef/参考适配器、或复现旧批次时用；不要把 §7e 的角色档配方套到 i2i。

**用途**：项目负责人说「换成我的 OC / 换 OC / 这几张换一下」。目标是把源图人物换成 `<TARGET_CHAR>`，**头发必须白**，构图与动作尽量贴源图。

**固定配方（照抄，不许自由发挥）**

| 项 | 值 |
|---|---|
| 底模 | `anima_baseV10.safetensors`（28 层） |
| 角色档 | `01_character\<TARGET_CHAR>-anima28.safetensors` **@0.5** |
| 画风档 | `stylev2_brush3_28_final.safetensors` **@1.6**（**上限 1.6，不加到 1.7**） |
| 提示词 | `tag_to_prompt.py <标签> --with-anchor`（character 模式，带身份锚） |
| 发色强制 | 把提示词里的 `white hair` 机械替换成 **`(white hair:1.4)`** |
| 负面 | runner 默认 + **配件负面**（见下）；发色仍黑时再加发色负面 |
| denoise | **0.70 → 0.80 → 0.82 → 0.88** 阶梯（只升档，其余不动） |
| 画幅 | 按第 6 步桶 |
| seed | `random` |

**配件负面（必带）**：`sunglasses, glasses, eyewear, hat, hood, headwear, helmet, cap`

**发色负面（只在发色仍黑时加）**：`black hair, brown hair, dark hair`

**机械步骤（不读图、不读标签）**

1. 源图复制到过程区 `selected` → eva02 打标（同第 4 步）。
2. 生成提示词并加权白发（PowerShell 一行）：

```powershell
$prompt = (& $PY "$SKILLS\scripts\tag_to_prompt.py" "$tag" --with-anchor | Out-String).Trim()
$prompt = $prompt.Replace("white hair", "(white hair:1.4)")
```

3. 任务 JSON 写 `character_strength: 0.5`、`loras: [{"name":"stylev2_brush3_28_final.safetensors","strength":1.6}]`、`negative: <默认+配件负面(+发色负面)>`。
4. 先按 **d0.70** 出图。项目负责人判「发色不对/不够白」→ 只升 denoise，依次 0.80 → 0.82 → 0.88；每档最多 1 张。
5. 交付命名：`仿_<源名>_i2i_brush3_oc_d<两位denoise数字>.png`（例 `..._oc_d07.png` / `..._oc_d088_s17.png`）。**不默认做双拼/四拼**。

**判废清单（已实测，别再试）**

| 做法 | 结果 |
|---|---|
| 角色强度 0.8 | 仍黑发，只把画风冲淡 |
| 画风 1.7 | brush3 自带的黑发画法压过角色档，白发失效 |
| denoise 0.65 | 黑发（底图发色锁死） |
| denoise 0.75 | 会把源图小配件标签放大成**黑帽子**盖住头发 |
| 灰度/去色底图 | 出一头**灰发** |
| 二次仿（拿自己出的图当底图） | 禁止；光影结构被锁死 |

**判图与重抽**：判图权在项目负责人。只按「发色不对」→ 升 denoise；「不像」→ 降 denoise 或抽 seed。角色强度与画风强度**不动**。

### 7f. 画风/画师融合分支（多风格档轮换，2026-11-23 定档）

> **对策库卡：画风融合**
> **标签**：融合画风 / 多风格 / 主档轮换 / 角色档按批次定 / 5 槽上限
> **症状**：单档不够味；叠到四档又「一般」，四肢与结构不对味
> **对策**：主档 1.4 + 辅档 0.7 + masterpiece 0.5；主档轮换，同源同 seed（档名按批次换）
> **为什么**：两条风格档强度接近才会互相融合；一方明显高就退化成单风格
> **来源**：2026-11-23 本机 261123c~p 实测
> **状态**：可用（画师名分支待验证）

**分支定位**：项目负责人说「融合画风 / 多风格混一下 / 几个档轮流当主」时走这里。只改风格档组合，源图、内容标签、景别不动；不是 7c 的单档默认，也不是 7e 的换 OC。

**分支判定**：**每次仿图先在 §0 问「单一还是融合」**；项目负责人选融合，或出现「融合 / 多风格 / 轮换」关键词时走 7f；选单一走 7b/7c。**不许默认单档，也不许默认融合。**

**来龙去脉（2026-11-23 实测）**

| 步骤 | 结果 |
|---|---|
| 纯 `stylev4_tiaoliang@1.3` | 当时最强基线 |
| 四档 `1.3/0.6/0.6/0.6` | 「一般」，四肢与结构不对味 |
| 三档 `1.3/0.6/0.6` + `masterpiece-v51@0.5` | 出现互相融合感，项目负责人判「有点意思」 |
| 主档 1.5 | 开始奇怪；1.3 与 1.4 的差距在噪声内 |
| 副档 0.5 vs 0.6 | 差别不大；0.7 更稳 |
| 四者轮换 | t2i 有画风互斥感；omurice 换成 far 后 i2i 更贴源图，但 far 画风位移最大 |
| **两轮主档轮换（261125d，4 源 × i2i/t2i = 16 张）** | 主 far@1.4 与主 tiaoliang@1.4 各 8 张，同 seed、16/16 rc=0；i2i 八张 pixel_diff 全部低于 t2i（19.9~51.3 vs 42.6~90.0），项目负责人判「都不错」。**同一批只换主副、其余不动**是验证融合配比的正确做法 |

**一句话配方**：主档 **1.4**，其余 **2~3 条 0.7**，**推荐加** `02_style\anima-base-1-masterpiece-v51@0.5` 做黏合层（2026-11-23 项目负责人确认效果可以，**可换**）。主档轮流换，同源同 seed 出对照。**固定的是配比，不是档名**：具体哪 2~4 条风格档按源图/批次换。

> **2026-11-26 三画风扫描定档**：纯画风三档固定 **主 1.4 / 辅 0.7 / 辅 0.7 + masterpiece 0.5（总 3.3）**，项目负责人判 F 正确；16 张扫描 16/16 rc=0、16/16 无字。角色+风格叠加仍 ≤2.0。

**槽位方案**

- **i2i（无角色）**：10 号位放主档 @1.4，11~14 放其余 2~3 条 @0.7 + masterpiece @0.5。角色档关闭时，10 号位等于多出来的一个风格槽。
  - **2026-11-25 261125d 两种写法都跑通**：① 10 号位直接放主档 @1.4；② 10 号位留角色档 @0 占位、11~14 放四条风格（此时主档进 11 号位）。写法②在「本批要保留角色占位、方便下一轮加回角色」时更省事，出图效能与①一致（@0 不改任何东西）。
- **t2i（角色 0.5）**：10 号位放 `<TARGET_CHAR>-anima28@0.5`，11~14 放主档 @1.4 + 2~3 条辅档 @0.7；4 条风格时把 masterpiece 放 15 号位 @0.5。
- **上限**：原 runner 是角色位 10 + 叠加位 11~14，共 5 条。t2i 要「角色 + 5 条风格」时，用批次内副本 `run_fangtu5.py` + `workflow_anima40_template5.json`（新增 15 号位，链 14→15→KSampler）；**原 tools 不许改**。
- 6 条 LoRA 在 8G 上实测可跑，t2i 产物体积 1.2 MB 级，无 OOM。

**提示词**

- i2i：`tag_to_prompt.py <tag> --with-anchor --mode style`（无身份锚，保留源图发色瞳色）。
- t2i：`tag_to_prompt.py <tag> --with-anchor`（character 模式，带 `<TARGET_CHAR>, 1boy, solo, male focus, cat ears, white hair, halo` 身份锚）；**角色原本的服饰词不加**。
- **角色身份怎么接（2026-11-25 项目负责人定档，旧口径「角色只进 t2i」已作废）**：**正路 = §7i 的 SnapRef char 参考图 + i2i**（`snapref_v2s_pre1_fp8` 的 char 模式与 v2a 逐位一致）。**t2i 不是角色路线**，只在「只要画风、不吃构图」时用。角色 LoRA 在 i2i 上改不动身份（2026-11-23 读数不变、2026-11-25 25 号对照明显差），所以别拿它当 i2i 的身份手段；挂不挂、挂多少由项目负责人在 §0 定，agent 不预设。
- **画师名分支（待验证）**：没有对应 LoRA、项目负责人只给画师名时，Anima 用 `(@画师:1.2)`，2~3 个以内；主 1.2 / 辅 0.7 / 点缀 0.3。底模不认识的名字加权也无效，先单卡 A/B 再合成。

**参数与负面**

- seed：同源同 seed 串起所有主档，换主档不换 seed。
- i2i denoise 0.65；t2i `dpmpp_2m_sde_gpu`，不加光线段。
- 画幅按第 6 步桶；负面=runner 默认 + 加强无字串（1.3/1.4）。
- 判图：先看「融合感」是否出现，再看四肢/结构；读数只作粗筛。

**Must-not（本分支）**

- 不按口述里的数字猜轮换数：「三者/四者」与列出的档数不一致时**先问**。
- 角色身份不走 t2i，也不指望 i2i 挂角色 LoRA 来改——**走 §7i 的 SnapRef char**；t2i 只用于「只要画风、不吃构图」。
- 不把 5 条风格档硬塞原 runner；t2i 必须用 runner5。
- 不在主档 1.5 以上继续加码；先降回 1.3~1.4。
- 不把某组具体档名（如 brush3 + tiaoliang + wool）当固定配方；固定的是 1.4 / 0.7 / 0.5 的配比，档名按批次换。
- 不把 masterpiece 当主档；它只做 0.5 的黏合层。

### 7g. 扩图（outpaint）：原图居中 + 仿图 + 扩图（2026-11-24 实证固化）

> 需求：**原图放中心不动 + 仿成画风 + 四周延展**（像 AI 扩图）。
> 结论先说：**本地 Anima 管线做不到云端 H3 那种"重画但保留原图结构"**（H3 有 reference attention）。
> 本地只有两条路，各有一半成立，**必须二选一**：

| 路线 | 机制 | 成立的部分 | 不成立的部分 |
|---|---|---|---|
| **C 参考重画** | `AnimaRefAdapter`（参考图作第二 latent 帧 + 偏移 RoPE） | 边缘无缝延展、画风统一 | **整张重画**，姿态/手势/构图全丢 |
| **B/E/F 像素保留** | `VAEEncodeForInpaint` + mask 中心黑 | **中心逐像素保留** | 边缘延展质量差（色带/接缝/拉伸伪影） |

#### 关键机制（读 ComfyUI 源码得出，别再踩）

1. **`VAEEncodeForInpaint` 返回的 latent 带 `noise_mask`**，`common_ksampler` 每步用它把
   mask=0 区域换回原 latent → **中心是逐像素保留的，与全局 denoise 无关**。
   → 所以想要"边缘完全重绘 + 中心不动"，**denoise 必须 = 1.0**（<1 时边缘初始填充色会残留）。
2. **CFG 1.0 会让提示词完全失效** → 边缘只会平滑成纯色带（实测灰蓝色带）。
   → 要扩出内容，**CFG 必须 ≥ 4**。官方扩图档的 CFG 1.0 口径只适用于"整块重画"路线。
3. **`ImagePadForOutpaint` 填 0.5 灰** → 白底源图会出现灰白硬接缝。
   → 白底源图改用**自建纯白/edge-extend 底图**（PIL `np.pad(mode='edge')`）。
4. `Extend Image (Anima Edit) v1` 扩图档**只配 28 层纯底模 `anima_baseV10`**（挂 waiANIMA/40 层会静默失效）。
   官方口径：触发词 `extend image`、steps 30+、≤1024/边、一次别扩太多（分步小扩）。

#### 本地最接近的一次尝试（F1，实测；**仍被判不可用**）

```
底图   = 原图缩放居中 + np.pad(mode='edge') 延展填充到 1024×1024
mask   = 中心黑(保留) + 64px 羽化带 + 四周白(重绘)
VAE    = VAEEncodeForInpaint(grow_mask_by=6)
采样   = KSampler denoise=1.0 / CFG 4.0 / steps 30 / er_sde+simple
LoRA   = 主档 1.4（10 号位）+ masterpiece 0.5；**不挂** Extend Image 档（它是重画档）
提示词 = 质量前缀 + `extend image, <描述四周要什么> ` + WD14 标签体
```

**已知缺陷**：edge extend 在原图左右边缘有内容（手/铃铛）处会产生竖条拉伸伪影；中心与边缘仍有轻微接缝。
→ 再优化方向：边缘填充改「模糊+噪声」软引导 / reflect 镜像 / 分步小扩多轮。

#### 已装的本地资产（不用重下）

| 资产 | 位置 | 说明 |
|---|---|---|
| `ComfyUI-Cosmos-Reference` | `custom_nodes\ComfyUI-Cosmos-Reference` | 节点 `ApplyCosmosReferenceLatent`（参考 latent 沿时间轴拼接） |
| `ComfyUI-Anima-Ref-Adapter` | `custom_nodes\ComfyUI-Anima-Ref-Adapter` | 节点 `AnimaRefAdapter` / `AnimaRefAdapterLoader` / `AnimaRefLatent` / `AnimaRefGuider` |
| `anima_ref_adapter_v2_r64.safetensors` | `ComfyUI\models\loras\`（175 MB） | 参考适配器权重，HF `ElectronGirl/anima-ref-adapter` |

> ⚠️ **下载被墙时**：本机 git/HF 直连会被重置，走代理 `http://127.0.0.1:7899`（curl `-x`），
> 大文件用 `curl -C -` 断点续传（Invoke-WebRequest 会中断）。

#### 参考重画路线（C）的正确用法

`AnimaRefAdapter` 节点（一体式）：`model + vae + image + lora_name + ref_guidance(默认4.5) + correction(apg/rescale/none)` → `MODEL`。
基础用法 = 官方 Anima 文生图 + 这一个节点（参考图给"谁+怎么画"，提示词给"在哪+什么姿势"）。
扩图用法 = 参考图 = 原图加黑边、输出同尺寸、提示词写 `extend image, <四周要什么>`。

#### 已知缺陷与**最终结论（2026-11-24 项目负责人判：本地完全用不了）**

- edge extend 在原图左右边缘有内容（手/铃铛）处会产生竖条拉伸伪影；
  该伪影落在「紧邻原图的羽化过渡带」内 → 被部分保留，消不掉。
- **Anima 本地扩图实测 10 版全部不可用**（项目负责人判「根本不能看」）：
  B(黑边+mask) 黑框+噪点带 / C(RefAdapter 重画) 丢原图姿态 / E(edge+d0.75) 灰蓝纯色带 /
  F1(edge+d1+CFG4) 边缘伪影 / G(黑边+d1+参考帧) 黑框残留 / H(edge+d1+参考帧) **方块拼接伪影**
  （Cosmos 参考帧是沿**时间轴**拼 latent，Anima 是 2D 图像模型 → 时间轴≠空间轴 → 块状错位，
  **机制不匹配，不可用于 Anima 2D 任务**）。
- **根因（不可绕开）**：Anima 是纯 T2I 架构，**没有原生图像条件输入**。云端 H3 有 reference
  attention（能"看着原图生成"），本地只能用 latent 拼贴近似 → 必然在
  「重画丢姿态」与「边缘糊」之间二选一。
- **SDXL inpaint 路线**（`waiIllustriousSDXL_v170` + `SetLatentNoiseMask`，d0.75/CFG7/dpmpp_2m+karras）：扩图侧没有单独验过；同一思路在 2026-11-25 29 号手部重绘被判死刑，**不要再把它当第一建议**。
- **真要重启扩图**：只剩 `Flux.1 Fill dev` 这类专用 outpaint 模型没试（8G 卡需 fp8/GGUF，**下载前必须先报备项目负责人**）。在那之前一律按 §7h（正方形源图改竖幅）处理比例问题，**不要自己起扩图实验**。

### 7h. 正方形源图改竖幅比例（**2026-11-25 定档，取代 §7g 的扩图路线**）

> 项目负责人 2026-11-25 判：**本地扩图（outpaint）完全用不了**（见 §7g 的十版实证），
> 但「**单纯改画幅比例**」效果一致且更好 —— **不需要扩图那一步**。

**做法（只改出图参数，不做任何 pad / mask / 扩图）**：

```
init_image = 原图（正方形，不预处理）
width/height = 720×1280（9:16）   ← 只改这里
denoise = 0.65
底模 waiANIMA_v10Base10（28L）· 角色档强度 0 · 画风档三档融合（omurice 1.4 + tiaoliang/wool 0.7 + masterpiece 0.5）
```

**机制要说准（项目负责人 2026-11-25 纠正）**：**i2i 的 `ImageScale(crop=center)` = 在原图里框选一块区域**，
**框外的原图内容直接丢弃**，不会在成图里被"补回来"。
→ 目标比例越窄，框掉的原图越多：
  · 3:4（0.75）：原图 1158 宽 → 实际只取**中间约 75%** 的宽度
  · 9:16（0.5625）：原图 1158 宽 → 实际只取**中间约 56%** 的宽度
但**实测 9:16 版反而更完整、人物更清晰** —— 框选区域越小，模型越倾向按新比例重新安排构图
（而不是把原图的大头特写硬塞进竖幅）。**不要写成"裁切损失会被重绘补回"**，框外就是丢了。

**本批实测（V3 配方，seed 2954131987，4/4 rc=0）**：

| 源图 | 3:4 直接改参数 | 3:4 白底 pad | **9:16 直接改参数** |
|---|---|---|---|
| 2020-02-20(56) | 构图好但主体偏大 | 主体缩小、四周留白突兀 | **最好**：人物完整清晰 |
| 2020-02-26(61) | 双角色完整 | 整体发灰变淡 | **最好**：两角色完整、画风统一 |

**要点**：**正方形源图出竖幅 → 直接改 width/height，别 pad、别扩图。**
（pad 白底法会把主体缩小并在上下留出突兀白边；扩图法则必然在「重画丢姿态」与「边缘糊」间二选一。）

### 7i. OC 迁移固定路线：SnapRef char + i2i（**2026-11-25 定档**）

> 项目负责人判：23/24 最好；27 思路可行但手指错误、动作不如 24；28 用全身参考 0.4 补结构。
>
> **2026-11-26 追加（重要）**：261126 哪吒批次用单张全身参考 @1.0 连抽 4 seed 全崩（多一条腿）。根因 = SnapRef `fidelity` 默认 1.0 把参考图人体结构灌进来；单张全身缺脸特写剥离结构。项目负责人 19:17 判：没训过的角色，单图 + char 模式迁不出来，角色迁移暂弃。再试前提：脸特写 @1.0 + 全身 @0.4，单图全身时 `fidelity` 降到 0.7；否则不要抽 seed。
> **路线定 `SnapRef char`（v2a 行为），不定 `v2s style`。**
> 现有 `snapref_v2s_pre1_fp8.safetensors` 的 char 模式与 v2a 逐位一致，**不用另下 v2a 权重**。
> v2s style 是 preview：18/19/21/22 风格不够深，768 下约 13.6 秒/步，只作实验，不作主路线。

**固定配方**

| 项 | 值 |
|---|---|
| 底模 | `anima_baseV10.safetensors`（28L） |
| 节点 | 独立 `custom_nodes\snapref\` 的 `SnapRef (Advanced)`（class `SnapRef`），`mode=char` |
| 适配器 | `snapref_v2s_pre1_fp8.safetensors`（放 `models\loras\`） |
| 参考图 | OC 脸 `123_<TARGET_CHAR>_smile_centered.png` w1.0 + OC 全身 `10_<TARGET_CHAR>_sit_chair_front.png` **w0.4**（27 只用脸导致动作/手部结构不足；0.4 是 28 的起点） |
| `ref_caption` | 只写 OC 身份：`1boy, solo, male focus, young boy, white cat ears, pink inner ear, halo, white hair, yellow-green eyes`；**原图服饰版不写套装** |
| 角色 LoRA | **本路线不用**——身份靠 SnapRef char 参考图给，不叠角色档（25 号无 SnapRef 的角色 LoRA 1.0 对照明显差） |
| 风格主档 | `stylev4_tiaoliang_v4_final@1.6`（或 `brush4@1.6`） |
| 风格辅档 | 另一条 `@0.7` + `wool_style_28_final@0.7` |
| 采样 | `er_sde` + `simple`，30 步，CFG 4.5，denoise 0.65，seed 42 |
| 画幅 | 按源图桶；1080×1890 → 768×1344 |
| 负面 | runner 默认 + `dog ears, dog boy, extra ears, heterochromia, (black cat ears:1.2)`；有拉链再加 `zipper, zipper pull` |

**提示词三分支**

1. **原图服饰版（默认，24/27/28）**：正向删光源图服饰/配饰词，只留质量前缀 + 性别/年龄 + 动作/场景/表情；服饰由 i2i init 提供；`ref_caption` 只写身份。源图是水/泳装场景时，**不要换成 OC 套装**。
2. **B 型（保源图服饰词）**：WD14 原标签保留服饰，只删源角色身份词（`heterochromia` / `child`）；全身参考可到 0.8。风险是泳衣/拉链/配饰残留，24 号即此型；有拉链用负面 `zipper, zipper pull`。
3. **OC 套装版（只在项目负责人明确说“换目标角色套装”时用）**：正向删源图服饰词，OC 套装写进 `ref_caption`，全身参考 0.8；26 号是此型，项目负责人判方向错误，**不许默认走**。

**手部错误**

- 27/28 的手指错误是手部生成问题，不是 char 路线问题；换 style 路线不会自动修好。
- 不要继续堆手部负面词（同一部位最多 2~3 个）；**第一手段＝换 seed 重抽本配方**（不换模型、不下载、不先做局部重绘）；重抽 2~3 个 seed 仍崩，才走下面的局部重绘：
  - 核心节点 = **`SetLatentNoiseMask`（设置 Latent 噪波遮罩）**，不是单独 VAE Encode。
  - 链路：`LoadImage` 的 **遮罩** 输出 → `GrowMask`（扩展遮罩，expand 8 / tapered true）→ `SetLatentNoiseMask` 的 mask；`LoadImage` 图像 → `VAEEncode` → `SetLatentNoiseMask` 的 samples；输出 LATENT → KSampler。
  - KSampler `denoise=1.0`（Krea2/整块重画口径）；unmasked 区域由 noise_mask 保留，masked 区域重画。
  - 项目负责人截图里的 Krea2 turbo 就是这条（10 步 / CFG 1.0 / euler simple）；本机尚未装 `krea2_turbo_fp8_scaled`，要用得先报备下载。
  - **本机替代（2026-11-25 29 号实测，SDXL）**：`waiIllustriousSDXL_v170` + `SetLatentNoiseMask`，KSampler `dpmpp_2m` + `karras`、28 步、CFG 7.0、**denoise 0.75**、seed 42。30.5 秒；mask 面积 1.803%；mask 外平均差 2.348、90.5% 像素差 ≤5，确实只改手部；**但项目负责人判 29 手指仍错，判死刑**。
  - **手部问题的第一手段 = 换 seed 重抽 24 配方**，不换模型、不下载、不先做局部重绘。29 的本机 SDXL 手部重绘只留作失败记录，不作为推荐。
  - **手部 mask 生成（失败记录，备查）**：`OpenposePreprocessor`（detect_hand/body enable、face disable、resolution 1024）→ `SavePoseKpsAsJsonFile`；取双手有效关键点 + 对应手腕，凸包 + 17px 膨胀；再用 `LoadImage` → `ImageToMask(red)` → `GrowMask(expand 8, tapered true)` → `SetLatentNoiseMask`。不要用整块矩形盖手。
  - 29 号脚本：`extract_hand_kps.py` / `make_hand_mask_28.py` / `run_hand_repaint_sdxl.py` / `check_hand_repaint.py`，都在 `ai-lora\_raw_work\仿图批量_261125c\`；只作复盘。

**速度**

- char + i2i 768×1344 约 35~65 秒/张（8G 实测）。
- style 模式 768×1344 会掉到约 13.6 秒/步（30 步约 7 分钟）；要跑 style 测试用 640×1152。

**固化文件**

- 完整配方：`ai-lora\docs\SnapRef_i2i固化配方_261125.md`
- 本批脚本/任务：`ai-lora\_raw_work\仿图批量_261125c\`（`run_newsrc_261125c.py` 的 `run_task` 可复用；24/25/26/27/28/29 为实测记录）。

**质量门（项目负责人判）**

1. 动作与源图同向，不是正面站姿。
2. 白毛、猫耳、光环、黄绿眼、幼态脸在。
3. 服饰按原图走；只去掉不要的细节，不默认换 OC 套装。
4. 画风能看出 tiaoliang/brush4 的笔触与上色。
5. 手部不崩；崩了**先换 seed 重抽本配方**（不换模型、不下载、不先做局部重绘），换 2~3 个 seed 仍崩才考虑局部重绘；不靠加负面词。

### 7j. 结构层与修图层：Anima LLLite（2026-11-26 已实测）

> 本节只记录调研与本机核对结果，不改变 §0 配置门；要用先报备。

- **本机现状**：ComfyUI v0.35.0 已带核心 `AnimaLLLiteApply` + `ModelPatchLoader` + 蓝图 `ComfyUI\blueprints\Control to Image (Anima LLLite).json`；`ComfyUI-Anima-LLLite` 自定义节点未装，但核心链路够用；`models/model_patches` 已有 inpainting-v2 / pose / depth / lineart / scribble 五项。
- **结构层**：`anima-lllite-pose-1` / `depth-1` / `lineart-1` / `scribble-1`；0.3-0.5 轻拾、0.6-0.9 构图/姿势、1.0-1.3 贴线稿、1.4+ 强制；`start_percent` 0.2、`end_percent` 0.6-0.8。pose/depth/lineart/scribble 是 Preview3 权重，可用于 Anima-Base v1.0 但质量略降。
- **修图层**：`anima-lllite-inpainting-v2`；4ch（RGB 遮罩图 + mask）条件；官方建议 `img2img` + mask；蓝图默认 strength 1 / start 0 / end 1。
- **本机实测（2026-11-26）**：base-only 的 pose 0.6/0.9/1.2 被项目负责人判全废；**LLLite 测试必须挂目标风格档**。重做 F + 832×1216：baseline 73.3/0.462，pose 1.2 end1.0 63.35/0.472，1.4 64.59/0.466，1.6 66.45/0.463，i2i 42.63/0.507；inpaint 3.99/0.949（外 1.92 / 内 36.0）。pose 读数不测姿势，先看 `control_openpose.png`。**mask 坑：`LoadImage` 的 MASK 是 alpha，灰图 mask 必须过 `ImageToMask(red)`**，否则 mask 全黑、KSampler 保原图。
- **lineart/depth**：`sk_model.pth` + `sk_model2.pth`（各 17MB）已下；`depth_anything_v2_*.pth` 未下。OpenPose 骨架被项目负责人判不对；改用 `LineArtPreprocessor` + LLLite lineart：i2i d0.65 + F 的 baseline 39.83/0.515，line 1.0 36.13/0.537，1.2 35.38/0.551，1.3 34.21/0.551；t2i 64 级不跟。**项目负责人判：i2i line 1.0/1.2 可用、t2i line 1.2 更好、`control_lineart` 正确；固化配方见 `ai-lora\docs\LLLite线稿固化配方_261126.md`。**
- **DWPose 姿态**：`yolox_l.onnx` 216.7MB + `dw-ll_ucoco_384.onnx` 134.4MB 已装；`DWPreprocessor` 1024；F + 832×1216；i2i 1.0/1.2、t2i 1.2；项目负责人判「这会姿势控制对位了」。DWPose 管姿势，lineart 管线结构。
- **固化路径**：lineart `ai-lora\docs\LLLite线稿固化配方_261126.md`；DWPose `ai-lora\docs\LLLite_DWPose姿态固化配方_261126.md`；批次归档 `_归档\261126-三画风与LLLite探索\`。
- **用途**：把「构图/结构」从 i2i init 和 prompt 里拆出来；身份走 §7i SnapRef char；画风走风格档；最后用 inpainting v2 修手/脸/边缘。
- **不要**：在未报备下载权重前开跑；不要把 LLLite inpainting v2 直接等同于 §7g 的扩图路线（扩图仍需单独验证）。

### 7k. 从零出图 / 批量反推提示词（2026-11-26 待开）

> 项目负责人将提供 10-20 张喜欢的图；agent 不翻素材库。先出提示词库 + 模板，不先出图。

**流程**

1. 批量 WD14 tag（eva02-v3）+ VLM 字幕（构图/镜头/光影/情绪）。
2. 归一化/聚类；提取 5-10 个 prompt 模式（肖像/全身/场景）。
3. 模板结构：质量 → 主体 → 角色/作品 → 画师/风格 → 通用 tag → 2-4 句自然语言。
4. 生成时：DWPose/lineart 给结构，F 给画风；固定 seed 试模板；项目负责人判图。
5. 需要确认：图片文件夹、是否用 VLM、模板分类、生成路线、底模/风格。

**不要**

- 不要让 agent 从素材库挑图。
- 不要把反推 tag 当构图；构图/光影必须由 VLM 或结构控制补。


---

## 角色换画风 / 跨场景角色一致（参考图通道，SnapRef）

> **2026-12-06 实测定稿**（人物迁移线 261206）
> 配套：只想「像这个角色」而不要求同一个人时，用 **artist 技能的 §14 角色扮演式迁移**（纯提示词版）。

### 何时走这条

| 需求 | 走哪条 |
|---|---|
| 符号型角色（白发猫耳 / 金环这种一眼认得出的）→ 每张重新演绎即可 | **artist §14 纯提示词版**（更自然，无复刻味） |
| 细节型角色（具体脸型、复杂花纹服装 —— 文字描述不出来的）→ 要像素级复刻 | **本节参考图通道** |
| 同一角色要跨很多张图、跨很多场景保持同一个人 | **本节参考图通道**（fidelity 1.0） |

### 配方（照抄，不要自己重写）

**身份通道** = `SnapRefSimple`（ArcAnima，12-02 版；`MAX_REFERENCES = 8`）
```
adapter   snapref_v2s_pre1_fp8.safetensors
mode      Character            ← 只取身份；画风交给画风 LoRA
fidelity  1.0                  ← 官方说明：1 = 保留画面的每个细节
reference     <证件照/正脸全身>.png      strength 1.0
reference_2..N <局部特写>.png           strength 0.8
```
⚠ `reference` / `reference_N` 是**文件名下拉（combo）**，不是 IMAGE 输入 → 直接填
`ComfyUI\user_data\input\` 里的文件名；**用 LoadImage 连接会 400**。
⚠ 参考图必须放进 `user_data\input\`（本套件出图目录在 `user_data\output`）。

**画风通道** = 「从零」创作工作流的 LoRA 栈（一个字不动）
```
stylev4_tiaoliang_v4_final.safetensors        @1.4
stylev4_far_tarooo_v4_final.safetensors       @0.7
wool_style_28_final.safetensors               @0.7
02_style\anima-base-1-masterpiece-v51.safetensors @0.5     总 3.3
画幅 1088×1904 ｜ 30 步 ｜ CFG 4.0 ｜ dpmpp_2m_sde_gpu / simple
```
真源照抄 `<DELIVERY_DIR>\2026\11\261129\从零_workflows_261129.json`。

**提示词** = 照抄该张从零范本的 POS/NEG，只按 artist §14.3 换角色段。

### ★ 不要挂角色 LoRA

挂 `<TARGET_CHAR>-anima28`（或任何角色档）会把它训练集的**色彩先验与笔锋先验带进全图**：
背景变高饱和蓝金云、窗框偏暖、笔锋变硬（实测见人物迁移线 `汇总\板16_…背景笔锋与人物对照.png`）。
**参考通道注入的是身份，不是渲染风格 → 画风一点不脏。**

### 参考图编排

| 位 | 用哪张 | strength |
|---|---|---|
| 1 | 证件照（正脸 + 全套服饰） | 1.0 |
| 2..N | 局部特写：领口+吊坠 / 袖口+拉链 / 膝盖创可贴 / 大腿扣带 / 扣带金属扣 / 腿整体 / 袜鞋 / 上半身 | 0.8 |

- 特写的作用是**钉死部位**：模型爱把「蓝白瓷领」泛化到袖口/腰部/下摆，
  用**素色部位特写**（袖口拉链 / 腿整体 / 袜鞋）钉住，花纹就不乱跑。
- 特写越多身份越稳，但每张会稀释权重 → 证件照 1.0，特写 0.8。

### 已验证成品（可直接参考）

- `<DELIVERY_DIR>\2026\12\261206\目标角色_极简白底_藏青水手服_G9c_SnapRef身份通道_s44.png`
- `<DELIVERY_DIR>\2026\12\261206\目标角色_古风糖葫芦_石栏灯笼双光_G9v1_SnapRef身份通道_s42.png`

### 排障

| 症状 | 原因 | 处理 |
|---|---|---|
| `/prompt` 返回 400 | 把 `reference` 当 IMAGE 连了 | 改成填文件名 |
| 显存爆 / 极慢 | 8 参考图 + 4 LoRA + 1088×1904 在 8G 卡上 | 减参考图数，或降画幅/步数 |
| 脸部细节漂 | fidelity 太低 | fidelity → 1.0 |
| 花纹乱跑（青花到腰上） | 没有素色部位特写钉住 | 加袖口/腿/袜鞋特写；提示词里也写明「其余素色」 |
| 角色完全不像 | 参考图不是同一个角色 / strength 太低 | 换一致的参考图；证件照 strength 提到 1.0 |

### ★ 什么时候才该挂角色 LoRA（不要一律禁止）

上一条写的是「不要挂角色 LoRA」，那是在说**本机这一档**（`<TARGET_CHAR>-anima28`，
caption 里 68/77 张写了 `anime`、48 张写了 `cel-shaded`）→ 身份与 anime 画风焊死，
一挂上就自带画风，叠别的画风档会变成两层画风相叠（背景偏色、笔锋变硬）。

**社区里角色 LoRA 与风格 LoRA 叠用是标准做法**，成立的前提是角色 LoRA 学的是身份而非画风：

| 前提 | 怎么判断 |
|---|---|
| caption 没把画风写进身份 | 训练用 .txt 里搜 `anime` / `illustration` / `cel-shaded` / `painterly` —— 全都有就说明绑定了 |
| 训练集覆盖多种画风 | 只有一种画风时，风格必然被吸收进触发词（社区原话：what you don't caption is what the LoRA absorbs） |
| 画风档强度不过高 | 风格权重过高压过身份（社区实测：comic 风格 0.9 把人脸抹掉，0.55 才稳） |

→ **判定顺序**：先看角色档 caption 有没有风格词。
  - 有 → 别挂，走参考图通道（本节上面的配方），或重训一档风格中立的角色档
    （数据用现成白底图，caption 去风格词，再补几张「同角色不同画风」的图）。
  - 没有 → 可以挂，但把风格档强度压在「身份还在」的位置（先试 0.5~0.6，再往上试）。

**出处**：Aillex 角色 LoRA 指南（https://askaillex.com/guides/train-a-character-lora）、
SkillVeris 的过拟合与风格渗漏诊断（https://www.skillveris.com/blog/diagnosing-lora-overfitting-and-style-bleed）、
本地角色 LoRA 训练教程（https://locallyuncensored.com/blog/character-lora-training-local.html）。

### ★ 参考图通道的「打架」规则（2026-12-06 实测，最容易踩）

> 项目负责人判词：「还有第一张两只脚都穿了袜子。这两张防冻液的重新出一下吧，不要打架。」

**参考图注入的是参考图里的整套造型**（脸 + 发 + 猫耳 + 领口 + 挂坠 + 短裤 + **袜 + 鞋**），
不只是脸。提示词里的服饰若与参考图不一致 → **两边对打，参考图赢**。

实测两例：
- 提示词写 `mismatched socks, one white knee sock, bare foot`，参考图（全身证件照）里是**两只都穿白袜+运动鞋**
  → 出图两只都穿袜（提示词的「光脚」被覆盖）。
- 提示词写「中式马甲 / 裸腹」，参考图里 OC 是**黑白对半卫衣 + 瓷领 + 金挂坠** → 出图是折中产物。

**规矩**
1. 走参考图通道时，**提示词的服饰段必须与参考图逐件对齐**；提示词只写场景/动作/光线/机位。
2. 想要范本自己的服饰细节（裸腹、一只袜一只光脚这类）→ **别用全身参考图**，
   换成**只含脸或上半身**的特写，避开冲突部位。
3. 冲突时**参考图优先**。先决定参考图给什么，再写提示词。
4. 换装判据（场景主导保留 / 人物主导可换）依然成立，但**换了装就必须连提示词一起换**，
   别只换一半 —— 那就是打架。

### ★★ 参考图决定**姿态与取景**，提示词只决定内容（19:6x 实测，最容易忽略的一条）

> 项目负责人连着三轮：「脚几乎不入画」「fix3 还是画面镜头脚不入画」「barefoot02 又丧失掉 fangfix 的视角了」

**三次踩的是同一件事**：参考图不只给脸，还给**姿态、比例、取景**。

| 做法 | 结果 |
|---|---|
| 参考图 = 全身**站姿**证件照，提示词要「坐地翘腿」 | 姿态打架 → **站姿把取景拉走 → 脚不入画** |
| 参考图 = 头肩特写 | 全身构图信息也没了 → **脚不入画、衣服跑偏** |
| 为修屈膝去改正文的姿态词 | 与范本打架 → **仰拍视角（机位）丢了** |

**规矩**
1. **参考图要与目标画面同姿态**（坐的图用坐姿参考、倚栏的图用侧身参考）——
   取景与人物在画面里的位置，实际由参考图决定。
2. **参考图必须含全身**（否则构图信息缺失，模型自己发挥取景）。
3. **想保留范本的姿态/机位，就一个字都别改正文的姿态词**；
   要压某个毛病（例如屈膝）→ **用负向**（`exaggerated leg bend, twisted legs, deeply bent knee, crouched`），
   不要去改写正文姿态 —— 改正文会和范本打架、连机位一起丢。
4. 记忆库里的姿态参考图对照（`anima-trainer\datasets\<TARGET_CHAR>_v3\`）：
   `122_sitting_pose_v3` / `124_crosslegged` / `25_sitting_cross_legged_meditate`（坐）
   `21_side_three_quarter` / `24_right_profile` / `22_left_profile`（侧身）
   `127_idphoto` / `12_stand_front_neutral`（站）
5. **全串同步清色（nltags 不能漏）**：替换角色段时必须同步清理自然语言末尾残留的原范本服饰/颜色词（如 `Bold navy and crimson fabric` → `Bold black and white fabric`）；漏改会把对应颜色染到衣服/袖子上（261206 实测 `b1_00001_` 藏青卫衣配深红袖子即为此因）。
6. **「同姿态参考图 + 正文不动 + 负向压肢体 + 换 seed」**：复杂动态场景（如古风倚栏）不改写正文姿态词，改用侧身参考图（`21_side_three_quarter` + `24_right_profile`）+ 负向压鞋与夸张屈膝 + 换 seed（s42 → s7），可直接解决脚过大与腿弯问题（`b1_00002_`）。
7. **防透明环与脱单脚袜**：描述袜口禁用 `clear`（`clear folded cuff edge` 会画成透明塑料脚环，F16 3/3 实测）；要单脚袜+单脚光脚需写死 `folded ribbed cuff` 与 `completely bare with bare toes`，并在负向补 `both feet in socks, socks on both feet, two white socks, pair of socks`（B2 3/3 成功脱掉）。
8. **SnapRef stitch OC路线（8G 卡多参考图与全画风 LoRA 并存方案）**：`SnapRefSimple` 写死每张 `1.0 MP`（每张约 0.9 GB K/V），8G 卡用 3 张+ `separate` 会降速或爆显存。若要带 3 张以上特写（全身同姿态 + 领口吊坠 + 袖口拉链/腿脚）且不删画风 LoRA，改用 `SnapRef` (Advanced) 节点连 `LoadImage` 并将 `multi_layout` 设为 `"stitch"`（实测 4 LoRA + 3 参考图仅 **80.7s**，花纹零乱跑，仅瓷领等超小细节略软）；备选为调低 `ref_megapixels = 0.5` 或 `SnapRefSimple` 减 LoRA 到 2 个（130–150s）。参考图应避开人脸过曝素材。

---

## 排障（踩过的，按症状查）

| 症状 | 原因 / 处置 |
|---|---|
| 跑完 rc=0 但图里没角色 | 底模与角色档不同层。`preflight.py --base … --lora …` 看「配对」行；或角色档是 SDXL 架构 |
| runner 报「配置缺失」rc=5 | 任务 JSON 少了 `base_model` / `character_lora`。回去走第 0 步问项目负责人，别加 `--allow-template-config` 糊过去 |
| 预检 rc=2「配置未指定」 | 跳过了配置门。先跑 `list_options.py` 出候选问项目负责人 |
| i2i 报 `Invalid data found… av.error.InvalidDataError`，或 rc=0 但成图只有几百 KB | `init_image` 指到了同名 `.hi.txt`：建任务时用了 `{stem}.*` 通配。改显式后缀白名单后同 seed 重跑，并删掉首轮垃圾 |
| 补了 `navel` 反而肚脐放大/凸出 | 裸词权重过高 → 改 `(navel:0.6~0.7)` 降权，或直接删掉换 seed |
| 出图永远是全身立绘 | 源图是近景但没写 `close-up`/`upper body`；或提示词带了成套服装句 |
| 衣服跟源图无关，永远是默认外套 | 提示词里混进了固定服装段，删干净 |
| 猫耳/光环没了 | 源图帽子太大遮没 → 换 seed 两次，再考虑去头饰词 |
| 叠了某个档但画面没变化 | 该档需要触发词而你没写。`list_options.py --card <档>` 看它到底要什么词 |
| 角色五官不像 / 身份大面积丢 | 段② 没按角色档说明牌写全（现役卡要求 `<TARGET_CHAR>` + `cat_ears, white_hair, halo` 三件套）；或叠了 3 条以上把角色压掉了 → 提 `character_strength` 到 1.0 |
| 人物太「套壳」、脸僵、像贴上去的 | 角色档强度过高（尤其叠了画风档时）→ 按项目负责人给的口径把 `character_strength` 降到 0.85~0.95 再跑 |
| runner 报路径不存在 | JSON 里写了反斜杠，改正斜线 |
| 一次提两个任务后卡死 | 8G 卡显存打满；`taskkill` 后串行重跑 |
| 打标把 `.txt` 写进了素材库 | 没先复制到 `selected\`。素材库要清理并重走复制流程 |
| 人物像展柜模特：垂手、悬空、死盯镜头 | **先看源图是不是就这样**。源图平庸 → 仿出来必然平庸，如实交付并报项目负责人；源图明明有动作却没复现 → 查标签体是否被自己改过（WD14 给的动作词别删） |
| 源图是 A 款衣服，出来变成学生装/女仆装 | 标签体里混进了成套服装句，或自己"补写"了衣服。回归 WD14 原标签，删掉所有成套专名 |
| 词堆了一大堆，画面反而更空 | 混进了 `beautiful` / `cool` / `posing` 这类零信息词，删干净 |


---
name: comfyui-fangtu-i2t2i
description: 拿源图当「图纸」批量仿图（i2t2i 路线；默认仿图不用参考图模式，OC 迁移走 §7i 的 SnapRef char + i2i）。开跑前**必须先请项目方定出图路线（t2i / i2i / 各来一张）并选底模与角色档**（本技能不设默认配置），并**先读每个模型旁的说明牌 `<模型>.txt` 取官方触发词与强度** → 源图 → WD14 打标 → 三段式提示词（WD14 标签直打直仿、触发词照卡）→ ComfyUI Anima 文生图 → 成果日期夹 + 对照拼图。当用户说「仿这张/这批图」「照着这个画」「模仿这张」「批量仿图」「i2t2i」「换个风格档重仿一遍」「换成我的OC」「换OC」时使用。触发词：仿图、批量仿图、照着这张画、模仿这张图、i2t2i、风格档重仿、跟源图仿衣仿姿、模型触发词、说明牌、换OC、OC迁移、SnapRef char、i2i换OC、融合画风、多风格融合、风格档轮换、多 LoRA 叠加。
agent_created: true
---

# 仿图（i2t2i）批量流水线

**一句话**：**先询问项目方「画风模式：单一还是融合」**（单一走 7c；融合走 7f）→ **再请项目方一次给全五类配置**（出图路线 t2i / i2i / 各来一张 + 底模 / 角色档+强度 / 画风档+强度 / 其他档+强度；角色档之外叠加 ≤4，画面上最多 5 个 LoRA）→ 读模型说明牌 → **项目方提供源图** → WD14 打标 → 机械转词（三段式）→ ComfyUI Anima 出图 → 成果日期夹 + 双拼子夹。**主路径是 i2i（有源图就走，denoise 0.65），但开跑前必须把配置摊给项目负责人二次确认；t2i 只在「只要画风、不吃构图」时用，按 7d 的 T3b 口径。融合分支走 7f（主 1.4 + 辅 0.7 + masterpiece 0.5，主档轮换）。**角色身份走 §7i 的 SnapRef char + i2i，不走 t2i——「角色只进 t2i」的旧口径已作废（2026-11-25 项目负责人定）。**

链路已多批跑通（单批 20 张全 rc=0 级），接手直接跑首单，**不要做首次冒烟**。

## 铁律

1. **配置由项目负责人选，agent 不设默认**：每批开跑前**先问「画风模式：单一还是融合」**（单一走 7c，融合走 7f），再**一次问全五类**——**出图路线（t2i / i2i / 两条各来一张）** / 底模 / 角色档+强度 / 画风档+强度 / 其他档+强度（角色档之外合计 LoRA ≤4 条），并把推荐区间摊给他挑。**「单一/融合」必须先问**（2026-11-23 项目规范），答完再进后续配置。**路线必须问**（2026-11-13 项目规范规定：只问四类不问 t2i/i2i 属漏项）。**"默认 40 层"已被明令禁止**——不许替用户拍板，不许"上次是 40 层那就还用 40 层"。
2. **底模与角色档必须同层 + 同架构**：错配**静默失效**——不报错、跑完 rc=0、图里就是没角色。层数看文件头，不看文件名（`miaomiaoRealskin_anima13` 名字带 13 却是 28 层；`yixiaoshang-illv3final` 是 SDXL 架构，根本不能挂 Anima 底模）。
3. **触发词只从模型说明牌来，不许自己编**：每个模型旁都有 `<模型文件名>.txt`，里面写着这个模型真正认的触发词、强度、配套底模与写法要求。**先读卡再写提示词**——猜词是无效做功，卡写"无触发词"就别硬加。
4. **有源图就走 i2i，denoise 0.65**（项目负责人 2026-10-27 定档、10-28 复核仍为主路径）：t2i 从纯噪声重建，风格档一开就把细节压平（画面「死」、人物缩成全身、还长杂物）；i2i 有底图提供结构与光影骨架，同一个 LoRA 就能出厚涂质感。**默认不等于免确认**（2026-10-28 令）：开跑前把底模 / 角色档 / 画风档 / denoise / 画幅 / seed 摊给项目负责人点头，再提交。**t2i 只留给「只要画风、不吃构图」的场景，且按 7d 的 T3b 口径跑**。两个 i2i 默认档见 7c。
5. **串行**：一次只提交一个出图任务，等上一张落盘再提交下一张。8G 卡并行会卡死。
6. **提示词禁写固定服装段**：写成套的服装句会把衣服和景别焊死在默认立绘上（v2 的黑白外套句因此整体作废）。衣服从源图标签来，一整个段不自己编。
7. **仿图只吃 WD14 标签，不做二次创作**：动作、服装、构图照源图标签，不补写、不套词库、不"优化"成更好看的构图。**创作型词库（动作五层 / 服饰四件套 / 12 构图原型）只用于从零做新图**，混进仿图就是改图。源图本身平庸 → 如实仿出来，报告项目方决定要不要改造，不许自己动手。**光线 / 材质 / 氛围三段也不在 i2i 开例外**（项目负责人 2026-10-29 令：光影由源图继承，手写光段会和源图打架）；**例外只开在 t2i（见 7d）**。
8. **打标全自动，禁止二次复验**（项目负责人 2026-10-26 明令）：WD14 出什么收什么，**不打标后逐条读、不人工挑选/补写/删改标签**。标签体一律由 `scripts\tag_to_prompt.py` **机械过滤**（下划线转空格 + 固定丢弃表），跑完直接出图。**人工复验标签 = 浪费时间，属违规**。
9. **判图权在项目方**：agent 只交成品与读数，不自行定优劣、不跳过判图直接定稿。
10. **不许读图、不许读标签**（项目负责人 2026-10-30 立、2026-11-13 加硬）：**硬规矩，写死**。agent 不得调用任何看图工具、不得打开 `selected\*.txt` / `*.hi.txt`、不得把标签内容回显到对话，也不做任何二次复验；打标结果只经 `tag_to_prompt.py` 机械过滤后直接提交出图。
    **理由（项目负责人 2026-11-13）：云端视觉模型会误判** —— 把折扇看成刀、把正常构图判成崩坏、把画风问题说成模型失效。误判会直接污染出图决策，比不读图的收益大得多。
    **唯一例外：项目负责人明确点名「读这张图 / 读这批标签」**；点名只给一项就只读一项，其余照旧不读。
    **不算读图的数值操作（允许）**：PIL 取宽高定画幅桶、`compare_similarity.py` 算 pixel_diff、MD5 比对；这些只看数字不看画面。
    读不读图都不改变 SFW 口径（仍由素材提供方担保）。

## 固定资产（一律引用，禁止内联重写）

| 资产 | 绝对路径 |
|---|---|
| 权威 SOP（选图/提示词/画幅/seed 全规则） | `<DRAW_ROOT>\sd-webui-aki\anima-stack\workspace\batch_impl\SOP_batch_impl.md` |
| 出图 runner（任务 JSON → ComfyUI） | 同目录 `tools\run_fangtu.py`（读同目录 `workflow_anima40_template.json`；**底模/角色档由任务 JSON 指定**，缺项拒跑；支持 `loras` 最多 3 条叠加） |
| 模板工作流（API 格式） | 同目录 `tools\workflow_anima40_template.json`（名字带 40 是历史命名，**不再代表固定用 40 层**；仅作节点结构兜底） |
| 对照拼图（左原右仿） | 同目录 `tools\compare_similarity.py  <原图> <仿图> <输出>` |
| 居中裁方 | 同目录 `tools\crop_center.py  <源> <目标> <宽> <高>` |
| ComfyUI（H3 分支 8188） | `<COMFY_SUITE>\H3\ComfyUI-MiniMaxH3-Turbo\`，启动 `launch_official.bat` |
| **SnapRef 独立节点** | `…\ComfyUI\custom_nodes\snapref\`（`SnapRef` / `SnapRef (Advanced)`；2026-11-25 安装） |
| **SnapRef 权重** | `…\ComfyUI\models\loras\snapref_v2s_pre1_fp8.safetensors`（char 模式与 v2a 逐位一致；style 模式是 preview） |
| WD14 打标环境 | `<DRAW_ROOT>\sd-webui-aki\anima-stack\lora-scripts-v1.12.0\`（venv + `wd14_tagger_model`） |
| **渲染维度探针**（本机 VL） | `…\skills\comfyui-fangtu-i2t2i\scripts\render_probe.py` + `render_probe_prompt.txt`（问「这张图是怎么画的」：背景/阴影/光/对比/质感）—— **WD14 词表里根本没有这一维** |
| **双打标合并** | `…\skills\comfyui-fangtu-i2t2i\scripts\merge_dual_tag.py`（WD14 标签体 + 渲染维度 → 一段 Anima 标签体；固定映射表，纯机械） |
| 候选清单生成器 | `…\skills\comfyui-fangtu-i2t2i\scripts\list_options.py`（读文件头列「架构 + 层数 + 配对表」；`--card` 抽看说明牌） |
| 模型说明牌（触发词） | 每个模型旁的同名 `<模型文件名>.txt`（LoRA 在 `…\models\loras\`、底模在 `…\models\diffusion_models\`）；**触发词/强度/写法以它为准** |
| Anima 官方提示词规则 | `<DRAW_ROOT>\sd-webui-aki\anima-stack\project\docs\Anima Base提示词中文说明.txt`（正负向顺序、12 构图原型、反人机负向词） |
| **四阵营提示词教程** | 同目录 `提示词配套_Anima-Base-v1.0.txt` / `提示词配套_Anima-2.9B-preview-v1.txt` / `提示词配套_illustrious-wai-v15-v17.txt` / `提示词配套_ponyxl-wai-ani-v14.txt`（见「阵营与配套文档」） |
| 魔导书（动作/服饰词表） | `<DRAW_ROOT>\tools\AI绘画提示词魔导书\index.html`（NovelAI tag 库：动作 93 / 服装 101 / 装饰 74） |
| **新图创作用词库**（**仿图不用**） | `…\skills\comfyui-fangtu-i2t2i\references\新图创作用词库.md`（动作五层/服饰四件套/12 构图原型/反人机负向，**只用于从零做新图**） |
| 预检 | 同目录 `scripts\preflight.py --base … --lora …` |
| 成果夹 | `<DRAW_ROOT>\sd-webui-aki\output\<YYMMDD>\`（**当天新建，命名沿用 YYMMDD 格式**；成品平铺在这层） |
| 双拼/对照图 | 成果夹下再建 `双拼\` 子夹：`output\<YYMMDD>\双拼\`（只放拼图，便于对照判图） |
| 过程区 | `…\workspace\batch_<YYMMDD>\`（任务 JSON / raw / 日志全放这里） |

`PY` = `<DRAW_ROOT>\sd-webui-aki\anima-stack\lora-scripts-v1.12.0\venv\Scripts\python.exe`
`TOOLS` = `<DRAW_ROOT>\sd-webui-aki\anima-stack\workspace\batch_impl\tools`（runner 与拼图脚本固定在这，**不随批次走**）
`SKILLS` = `<SKILLS_DIR>\comfyui-fangtu-i2t2i`

## 阵营与配套文档（**选完底模先读对应 txt，再写提示词**）

四本完整教程都放在 `<DRAW_ROOT>\sd-webui-aki\anima-stack\project\docs\`，按底模阵营一一对应，**不许拿别家方言串写**（Anima 没有 CLIP / 没有 SDXL 质量词体系；Illustrious、Pony 也不认 `@画师` 和 `score_7`）。

| 文档 | 阵营 | 对应本机底模 | 什么时候读 |
|---|---|---|---|
| `提示词配套_Anima-Base-v1.0.txt` | Anima **28 层**（官方原版 Base 1.0） | `anima_baseV10.safetensors` + `anima_baseV10_txt` + `qwen_image_vae` | 选 28 层 Anima 时 |
| `提示词配套_Anima-2.9B-preview-v1.txt` | Anima **40 层**（2.9B 扩层） | `Anima-2.9B-preview-v1.safetensors`（int8 量化版另记） | 选 40 层 / 2.9B 时 |
| `提示词配套_illustrious-wai-v15-v17.txt` | SDXL · Illustrious（WAI v15 / v17） | `wai-nsfw-illustrious-sdxl-v150` / `waiIllustriousSDXL_v170` | 选 Illustrious 系时 |
| `提示词配套_ponyxl-wai-ani-v14.txt` | SDXL · Pony（WAI ponyxl v14） | `wai-ani-nsfw-ponyxl-v140-sdxl` | 选 Pony 系时 |

**速查对照（细节以 txt 为准）**

| 项 | Anima 28L | Anima 40L | Illustrious | Pony |
|---|---|---|---|---|
| 文本编码 | Qwen3 0.6B + LLM adapter | 同左 | CLIP（双塔） | CLIP（双塔） |
| 下划线 | 空格（`score_*` 除外） | 空格（`score_*` 除外） | Danbooru 下划线 | Danbooru 下划线 |
| 画师 | **`@画师 名`** | **`@画师 名`** | 无统一要求 | 无统一要求 |
| 质量前缀 | `masterpiece, best quality, score_7, safe, newest` | 模板同左；作者卡另要 `highres, absurdres, year 2025`（换不换询问项目方） | `masterpiece, best quality, very aesthetic` 系 | `score_9, score_8_up, score_7_up, score_6_up` |
| 本机参数 | 30 步 / CFG 4.0 / `er_sde`+`simple` | 同左（作者 28-50 步 / CFG 3.5-5） | 模板默认 | 模板默认；官方要 CLIP skip 2，**本机卡写 1** |
| LoRA 红线 | **只挂 28 层档** | **只挂 40 层档**（28 层档静默失效） | 只挂 SDXL/Illustrious 档 | 只挂 SDXL/Pony 档 |
| 1024×1024 | 禁用（40 层实测，28 层未重验） | **禁用** | 可用 | 可用（官方式 1024²/832×1216/1216×832） |

> **本机「原版非二次训练」底模盘点（2026-10-31）**：只有 Anima 两家——`anima_baseV10`（CircleStone 官方 Base 1.0）与 `Anima-2.9B-preview-v1`（官方 28 层的扩层微调，非民间 merge）。SDXL 侧（`checkpoints\` 与 `model\` 里那批 6.9 GB 件：WAI Illustrious / WAI Pony / `boytakudreamMerge_v4` / `pieModels_quiche` / `shota_art_style_v2_xl`）**全是社区微调或融合档**，本地没有官方 SDXL base、也没有官方 SD1.5 原版。选这三类写提示词时以对应 txt 为准，**别找「原版」**。

## 主流程（10 步）

### 0. 配置门（**先问单一/融合，再五类一次问清，不许自己定**）

**第 0 问：画风模式**——**单一档（7c）/ 多档融合（7f）**。这一问必须先问，答完再进下面的五类；选融合时，五类里的「画风档」改成 7f 子问答（条数、主档、轮换、masterpiece 加不加）。

跑清单，把真实候选摊给项目负责人：

```bash
"$PY" "$SKILLS/scripts/list_options.py"          # 底模 + 角色档 + 风格档
"$PY" "$SKILLS/scripts/list_options.py" --all    # 连 03~08 其他类一起摊开
```

清单里的「层数/架构」是**直接读 safetensors 头算出来的**（block 最大编号 +1），不是猜文件名。

**一次性问完这五类，别分几次问**（项目负责人 2026-10-26 要求，11-13 加第 0 类）：

| # | 类别 | 要给的信息 | 推荐强度区间 |
|---|---|---|---|
| 0 | **出图路线** | **t2i / i2i / 两条各来一张对比**（有源图默认 i2i；项目负责人要对比时同图同 seed 各出一张） | i2i 走 **denoise 0.65**（7b）；t2i 走 7d 的 T3b 口径 |
| 1 | **底模** | 哪个（决定层生态） | — |
| 2 | **角色档 + 强度**（走 §7i 时这一项改成「SnapRef 参考图 + 权重」） | `yixiaoshang` 或其他；§7i 填 OC 脸/全身参考图 | **0.80 ~ 1.00**（默认 1.0；想减僵/减"套壳感"降到 0.85）；§7i：脸 1.0 / 全身 0.4 |
| 3 | **画风档 + 强度** | 现役四个 `stylev2_{brush3,brush4,fartarooo,min}_28_final`，以后更多 | **默认两档二选一**：**① 带角色 = 角色 0.3 + 画风 1.6**；**② 纯画风 = 角色档关（0）+ 画风 1.3**。**1.3 已定为纯画风标准值**（2026-10-27 实测 1.15 偏淡、缺画师特色，1.3 更有味道）。要别的值就自定义，别自己替他改默认 |
| 4 | **其他档 + 强度** | 动作 / 服饰 / 细节 / 概念（如 `AddMicroDetails`） | 细节修脸 **0.40~0.60**；动作/概念 **0.60~0.90**；服饰 **0.70~1.00** |

> **推荐加档**：融合/多风格叠加时，推荐加 `02_style\anima-base-1-masterpiece-v51@0.5` 做黏合层（2026-11-23 实测，项目负责人确认效果可以）；单档画风也可加，**不作固定项，可按批次换掉**。

**叠加总数上限 4 条**（槽位 11~14），算的是第 3~4 类里的 LoRA 之和；**加上角色档就是画面上最多 5 个 LoRA**。**超过 4 条 runner 直接拒跑**。

项目方提供定后原样写进 `run_log.md` 一行：
`路线=… / 底模=… / 角色=…@… / 画风=…@… / 其他=…@… / seed=…`

**项目负责人没给就不许开跑**，也不许拿库里的旧配置顶上。**没给图也不许自己挑**（见第 3 步）。

> 现状（供参考，不是默认值）：40 层只有 1 个角色档 `yixiaoshang-anima-v3final`；28 层有 `yixiaoshang_anima28`（= `anima28_final`）/ `animaguest_xiaowangzi` / `YouLiKe`。`yixiaoshang-illv3final` 与 `yixiaoshang-ponyxl-v1` 是 SDXL 架构，**Anima 线用不了**。

### 1. 读模型说明牌（**必做，触发词从这来，不许自己编**）

每个模型文件旁边都有一张同名说明牌 `<模型文件名>.txt`（LoRA 与底模都有）。**它才是这个模型的官方口径**——触发词、强度、配套底模、提示词写法、采样参数、红线全写在里面。

```bash
# 一次抽看所选底模 + 角色档 + 每个要叠的档（只出关键段，不刷屏）
"$PY" "$SKILLS/scripts/list_options.py" --card \
  "<底模文件名>" \
  "01_character/<角色档>" \
  "<要叠的档>"
```

清单里的「卡」列会标 `有 / -`：标 `-` 的说明牌缺失（库里 167 个 LoRA 有 151 个带卡），此时触发词只能猜——**先询问项目方要不要补卡，别自己编**。

**必须抄进 `run_log.md` 的四项**：

1. **触发词**：角色档通常是「`<角色名>` 起句 + 三件套点名」；概念/服装类可能是完全陌生的词（`better_d` / `ttclbrdfclt` / `hand_under_clothes_below`）；风格档多半写「无」（WD14 标签驱动，不需要画家名）。**卡写"无"就是无，不许硬加**。
2. **强度**：卡里给的口径优先于本技能默认值（风格档常见 0.7，角色档常写"1.0 锁死"）。
3. **配对底模 + TE + VAE**：卡里会明确写「本档只能挂 XX 层」，与本技能配对校验互为印证；TE/VAE 与工作流现配不同要单独报告项目方。
4. **提示词写法**：有的卡要求自然语言段落、有的吃 tag 流，有的要求画师名带 `@` 前缀。**卡的口径与下文「三段式」冲突时，按卡走**，并在 `run_log.md` 记一行冲突说明（例：`写法冲突：角色卡要求 NL 段落，已按卡走`）。

⚠️ 说明牌动辄 10~20 KB，`--card` 只抽关键几行；**判断不准时直接 Read 全文**，别拿抽出来的三行当全部。

### 2. 预检（必跑，30 秒）

```bash
"$PY" "$SKILLS/scripts/preflight.py" \
  --base "<底模文件名>" \
  --lora "01_character/<角色档>"
# 挂风格档时再加 --style brush3
```

退出码：`0` 通过｜`1` 硬失败｜`2` **配置未指定**（说明你跳过了第 0 步，回去询问项目方）。
预检会顺带查**所选模型的说明牌是否存在**（缺卡给 WARN，不是硬拦——库里有 16 个档没卡），并打印可直接粘进任务 JSON 的两行配置。

ComfyUI 没起就 `cmd /c launch_official.bat`（cwd = H3 目录），轮询 `GET /system_stats` 到就绪。收工：`netstat -ano | findstr :8188` 取 pid → `taskkill /T /F /PID <pid>`。

### 3. 选图（**项目方指定，agent 不扫库挑图**）

**源图由项目方提供**（夹或单图清单）。**没给图就停住问，不许自己开跑、不许自己挑**（项目负责人 2026-10-26 明令：太慢）。

agent 只做两件事：**复制到过程区 `selected\`** → 记录来源路径。

> ⚠️ **禁止二次读图查 SFW**（项目负责人 2026-10-27 明令，11-13 升级为硬禁）。理由三条，被实测证明：
> 1. **视觉模型会误解原意** —— 把折扇看成刀、把 "holding" 补成武器，判断本身不可靠
> 2. **浪费时间** —— 每次读图几十秒，批量时是纯损耗
> 3. **不忠于仿图** —— 仿图是"照着源图复制"，源图合不合规**由素材提供方担保**，不是 agent 的活儿
>
> 2026-11-13 项目负责人补一句根本原因：**云端视觉模型会误判**，所以不是"读图后小心判断"的问题，而是**根本不读**。这条同样适用于读标签——标签是给人看的原始素材，agent 只看 `tag_to_prompt.py` 过滤后的结果串，不看不加工。
> SFW 由**项目方把关**（提供的图已审过）。agent 只在**标签出现明确硬性信号**（如 `explicit` / `nude` / `sex`）时提一句"标签含 X，确认要继续吗"，**不读图、不判断、不擅自跳过**。

**禁止 agent 自己翻素材库、批量看缩略图挑图**——要换图他会直接指定。

⚠️ **先复制再打标**：素材库（`material_library` 等）只读，绝不原地生成 `.txt`。

### 4. WD14 打标

统一用 `wd-eva02-large-v3`（家族内 F1 最高、标签最细；打标自动走 GPU，不用设 PATH）：

```bash
cd "<WD14_HOME>" && \
PYTHONUTF8=1 PYTHONPATH=scripts/stable HF_HOME=huggingface \
./venv/Scripts/python.exe scripts/stable/finetune/tag_images_by_wd14_tagger.py \
"<过程区>/selected" --onnx --repo_id=SmilingWolf/wd-eva02-large-tagger-v3 \
--model_dir=wd14_tagger_model --general_threshold=0.25 --character_threshold=0.1 \
--caption_extension=.txt --batch_size=4 --thresh=0.25 --recursive
```

> **打标跑两遍，第二遍只用来分置信度档**（2026-10-31 项目规范，解决重复标签）：
> 同一条命令再加 `--general_threshold=0.40 --character_threshold=0.40 --thresh=0.40 --caption_extension=.hi.txt`，
> 产出同名 `<图名>.hi.txt`；`tag_to_prompt.py` / `merge_dual_tag.py` 会自动读取它当「高置信档」，
> 用来在白发/灰发这类互斥组里分胜负。文件不在也不报错，只是退回偏好表。

> **eva02-v3 在那张源图上的表现**（2026-10-28 实测）：旧 swinv2-v2 在那张图上打出 `nude / from_behind / back / dog_ears`，
> eva02-v3 **在这一张**上没打出来，还多抓到了 `sweatter / long_sleeves / shirt / pillow / pale_skin / teddy_bear / cat_ears`。
> ⚠️ **别推成「硬错清零」**（项目负责人 2026-10-28 纠正）：这四个词在别的图上可能是**正确标签**（背面、露肤、猫耳犬耳都是正常内容）。
> 真实硬错率仍要 50~100 张抽样才说得清 —— 口径：**与真值相反**才算硬错，「该有却没有」是漏标、另算。

### 4b. 渲染维度判别（**WD14 打不出来的那一维**）

Anima 官方规范把「光线 / 阴影 / 质感 / 氛围」列为**独立段落**，而 WD14 的 Danbooru 词表**只覆盖一半**。
两个实测定论要分清：
- 2026-10-28 反向打标：厚涂成图与源图的标签差集只有 `red_eyes` + `closed_mouth`，**质感和氛围一个词都没有**；
- 2026-10-31 三张源图：WD14 **确实会吐光向词**（`sunlight` / `sidelighting`），所以别再说"一个光效词都没有"；
- 所以口径是：**光向有时能白捡（顺手去重即可），质感 / 氛围必须靠渲染线补**。
「画面怎么画的」这一维因此仍要单独判，**两条路，按快慢分档：**

| 路线 | 工具 | 单张耗时 | 实测判别力（8 张已知真值图） |
|---|---|---|---|
| **① 像素法（默认）** | `scripts\render_metrics.py` | **0.08 秒**（8 张 0.6 秒） | 生成图上**比 35B 还准**：旧基线 4/4、T5b 3/3、T6e 4/4 全中；只有**真实照片**会被噪声干扰 |
| ② 模型法（兜底） | `scripts\render_probe.py`（本机 Qwen-VL） | **36~66 秒** | T5b 3/4、旧基线 3/5；**会把有渐变的 T5b 说成 hard、把平涂基线说成 directional** |

**① 像素法（推荐默认）**：零模型、纯 numpy，测 5 个可机械判读的指标
（平坦区占比 / 过渡占比 / 边缘锐度 / 背景色阶 / 光方向 R²），按**固定映射表**译成 Anima 词组。

```bash
# 出 KEY:value 文件（与模型探针同格式）
"$PY" "$SKILLS/scripts/render_metrics.py" --kv "<渲染维度.txt>" "<图>"
# 再合并（同一套映射表、同一套「宁缺勿造」）
"$PY" "$SKILLS/scripts/merge_dual_tag.py" --wd14 "<标签.txt>" --aux "<渲染维度.txt>" \
      --aux-kind render --mode character --with-anchor --out "<合并.txt>"
```

- **宁缺勿造**：落在中间区间的值**不写**，宁可少写也不写错（写错比不写更伤画面）。
- 阈值：背景色阶 ≥18 → gradient background / ≤14 → simple background；
  平坦区 ≥28% → cel shading / ≤24% → soft gradient shading；
  光方向 R² ≥0.09 → directional lighting / ≤0.03 → even flat lighting；
  过渡占比 ≥58% → visible texture / ≤52% → clean flat color fill。
- ⚠️ **像素法的已知边界**：**真实照片 / JPEG 压缩噪点重的图**会被噪声干扰（源图 `2020-11-05(2).jpg` 就被判错：
  平坦区 28.2% → 误判 cel shading、光方向 R² 0.014 → 误判 even flat lighting）。
  **但这不影响主场景**：
  - **从零做新图**（自我修正回路）的输入是**我们自己出的 PNG**（无压缩噪声）→ 像素法直接可用；
  - **仿图走 i2i** 时，光影本来就由底图继承，**不需要额外判渲染维度**；**已定：渲染维度不进仿图默认管线**（项目负责人 2026-10-29），只用于「从零做新图」。
  - 真要判一张噪点重的图，才用模型法兜底（且要给足 max_tokens，否则思考吃满、正文为空 —— 实测源图 81 秒输出空）。

**② 模型法（兜底）**：本机 VL 判渲染维度。

| 模型 | 实测判别力 | 结论 |
|---|---|---|
| **JoyCaption Beta One**（llama.cpp 7897） | ❌ 对四张已知真值的图给出**逐字相同**的回答（连有渐变背景的 i2i 成品都判成 flat solid color block） | **判不了渲染层**，只对内容层有用 |
| **Qwen3.6-35B-A3B**（llama.cpp 8083，VL） | ✅ 能判，但比像素法慢 500 倍且更不准 | 仅作兜底 |

```bash
# ① 本机 VL 判渲染维度（先起 Qwen，跑完停掉再起 ComfyUI —— 8G 显存不能同时载）
"$PY" "$SKILLS/scripts/render_probe.py" --image "<源图>" --out "<渲染维度.txt>" --port 8083
# ② 机械合并
"$PY" "$SKILLS/scripts/merge_dual_tag.py" --wd14 "<标签.txt>" --aux "<渲染维度.txt>" \
      --aux-kind render --mode character --with-anchor --out "<合并.txt>"
```

- ⚠️ **启动参数必须照抄现役启动器** `LLM\启动眼睛-统一.bat`（profile [1]）：
  `-ncmoe 36 -fa on -ctk q8_0 -ctv q8_0 -np 1`。
  **漏掉这三个 = 慢 30 倍**（5.4 tok/s vs 34~39 tok/s）。
  已封装为 `workspace\batch_impl\t2i_tuning\_start_qwen_fast.ps1`。
- ❌ **别用 `--reasoning-budget 0`**：实测该档会让模型**退化去回抄问题**（把题干当答案输出），
  判渲染维度不可靠。thinking ON 才可用。
- ⚠️ **8G 显存铁律**：ComfyUI 与本地 LLM **不能同时加载**。顺序必须是
  **起 LLM → 跑探针 → 停 LLM → 起 ComfyUI → 出图**。启动脚本：
  `_start_qwen_fast.ps1`(8083) / `_start_joy.ps1`(7897) / `_start_comfy.ps1`(8188)。
- **网上没有更强的打标器**：WD14 v3 家族天花板仍是 eva02-large（F1 0.4772），社区的「双打标器」方案
  （WD14 + JoyTag 取并集）**全是内容维度**，而渲染维度是 Danbooru 词表的**结构性缺失** —— 换打标器补不上。

### 4c. 机械去重（2026-10-31 定档）

实测三张源图（36 / 47 / 52 条）合并后降到 30 / 32 / 41 条（style 模式）。重复来自两层：
**WD14 自己吐的父子标签**（`cat_ears`+`animal_ears`、`white_shirt`+`shirt`）+ **双线合并的同轴词**（`sunlight` 旁再写 `directional lighting` / `rim light`）。
全部由 `tag_to_prompt.py` / `merge_dual_tag.py` 自动处理，**不人工删词**：

| 表 | 规则 | 例子 |
|---|---|---|
| 蕴含（子→父） | 子在场就删父 | `cat_ears` 在 → 删 `animal_ears`；`white_shirt` 在 → 删 `shirt`；`pendant` 在 → 删 `necklace` / `jewelry` |
| 同义组 | 组内按**写死的优先序**留一个 | `soda_can / drink_can / can` → 留 `soda_can`；`white_hair / grey_hair` → 留 `white_hair` |
| 互斥组 | 证据优先 | `1boy`/`male_focus` 在 → 删所有 `*_girl`；`multicolored_eyes` 在 → 删单色瞳 |
| 真假耳互斥 | 真耳在场 → 删 `fake_animal_ears` | `cat_ears` + `fake_animal_ears` 不能并存 |
| 昼夜互斥 | 夜色证据在场 → 删 `blue_sky` / `day` | `starry_sky` 在 → 删 `blue_sky` |
| 渲染轴互斥 | WD14 已有该轴就不追加 | 有 `sunlight`/`sidelighting` → 渲染线的 `directional lighting` **和 `rim light` 都不加**；有 `visible brush strokes` → 不加 `painterly` |
| 置信度分档 | 同名 `.hi.txt` 在场时先分胜负 | 白发/灰发两标时以高阈值那一遍为准 |

- 水印/文字/日期类（`twitter_username` / `web_address` / `watermark` / `signature` / `logo` / `text` / `english_text` / `date` / `timestamp` …）默认**任何模式都删**：2026-10-31 实测 `twitter_username` 被当内容词写进正向，**等于教模型出水印**；日期戳同理，far 档尤其会把训练集里的日期复现出来。
- ⚠️ **「一律丢」的适用边界（2026-10-31 项目负责人指出）**：这套只在**没挂现成画师档、且画面不需要出字**的阶段成立。后期一旦要挂画师档 / 用触发词，或要让图里出现文字，`text` / `english_text` / `artist_name` 被无条件丢掉就会**反向压掉风格触发词**。届时改用 `--allow-text`（`tag_to_prompt.py` 与 `merge_dual_tag.py` 都支持）保留这组文字类标签，水印本体与日期戳仍照丢；**同时负向里的 `text, watermark` 要相应拿掉**，否则正向留、负向压，互相白斗。
- **按区域判文字/水印已落地**（2026-11-15）：本地 `text_probe.py` + Manga109 YOLO26s-seg 直接给出每张图的 `text` 面积占比、`balloon` 占比、`frame` 数，不再靠猜。详见 4d。
- 质量词（`blurry` / `jpeg_artifacts`）也删——负向里已经有了，正向再写会互抵。
- 删完不补词、不改写、不重排（仍守「机械过滤」）。
- 要扩表就改 `tag_to_prompt.py` 的 `IMPLIES / ALIAS / PREFER`，**别在提示词里手改**；互斥组分不出胜负时先看 `.hi.txt` 置信度档。

### 4d. 文字区域探测（2026-11-15 新增，**用来替代"看图判断有没有字"**）

WD14 只给「画面有文字」这个布尔判断，且会被 4c 的丢弃表删掉；它**不给位置、面积、也不分气泡内外**。本地检测模型补上这一维，全程不下判断、不产图。

| 项 | 值 |
|---|---|
| 脚本 | `scripts\text_probe.py` |
| 模型 | `…\project\models_绘图线\manga_text_yolo\best.pt`（Manga109 YOLO26s-seg，MIT，22.35 MB，三类无内容审查） |
| 类别 | `frame`（宫格）/ `text`（**所有可见文字，含气泡外悬浮字**）/ `balloon`（气泡） |
| 输出 | 逐文件 `text_pct` / `balloon_pct` / `n_text` / `n_balloon` / `n_frame` → JSON + 分档表 |

```bash
"$PY" "…\skills\comfyui-fangtu-i2t2i\scripts\text_probe.py" --dir <图片目录> --out <probe.json>
```

**两处用法**

1. **训练集清洗**（交给 `comfyui-lora-train` 第 1d 步）：**只看 `text_pct`**——`<1%` 视为无字，`1-3%` 少量（保留并确认 caption 有 `text`），`>6%` 大面积（移出或先擦）。`n_frame` 不参与筛选（见下方警告）。
2. **仿图成品验收**（本技能第 9 步）：成品跑一遍，`text_pct > 0.5%` 即判定**字泄漏**（源图无字却出了字，或水印没压住），直接标为重抽候选，不用靠眼睛看图。

- 只跑数值，不输出任何标注图；不看画面、不做内容判断，符合"不读图"铁律。
- `imgsz 1280` 是默认值；图特别大或框特别密时 NMS 可能报 `time limit exceeded`，属提示不影响结果。
- 置信度 `conf 0.25`，`text` 类偏保守：宁可少报，避免把网点纹理当字。
- ⚠️ **`n_frame` 不可信（2026-11-15 项目方判定图）**：584 张被判宫格，他逐一看过「全是正常的」——`frame` 类在非漫画插画上会把边框、分镜线、人物轮廓误认成宫格。**只信 `text_pct`**：它与 WD14 的 `text` 标签在 1594 张上交叉吻合 98.7%（388 vs 383）。`n_frame` / `balloon_pct` 仅作参考，不据此筛图。



### 5. 组装提示词（WD14 直打直仿，三段式）

**仿图就用 WD14 标签，不做二次创作**：打标出什么就收什么，只过丢弃清单。动作、服装、构图**一律照源图标签**，不自己补写、不套词库——补写就等于改图，不再是仿图。

```
masterpiece, best quality, score_7, safe, newest,
yixiaoshang, 1boy, solo, male focus, cat ears, white hair, halo,
<源图 WD14 标签体：下划线转空格 → 过丢弃清单 → 按原顺序照收>
```

- **段① 质量前缀**：沿用模板默认（`masterpiece, best quality, score_7, safe, newest`），不改。底模说明牌若给了「核心质量/元标签」（如 Anima 2.9B 卡给 `highres, absurdres, year 2025`），**报告项目方决定要不要加**，别自己加。
- **段② 身份锚**：**照角色档说明牌给的触发词写**（现役 40 层卡：`yixiaoshang` 起句 + 三件套 `cat_ears, white_hair, halo`）。**一个都不能漏**；漏了身份大面积丢，LoRA 救不回。
    > ⚠️ **走 P2 纯画风（角色档关 0）时，段② 整段不写**——写了锚词角色档归零也没用，特征照样被词锁住。
- **叠加档的触发词**：风格档卡多半写「无」（WD14 标签驱动）；概念/服装档**必须**把卡里的触发词原样写进标签体，陌生词（`better_d` / `ttclbrdfclt` / `hand_under_clothes_below`）也照写，不要"翻译"。
- **段③ 源图标签体**：机械转换，**禁止加入读图主观判断**（要主观版另走 AI 版，见下）。WD14 没描述到的地方**就让它空着**，不要凭想象补动作、补配饰、补构图。

**段③ 一律用脚本生成，不人工读标签**：

```bash
# ① 带角色（P1）——发色/瞳色/发型/尾巴/年龄会被丢掉，交给身份锚兜底
"$PY" "$SKILLS/scripts/tag_to_prompt.py" "<selected>/<源名>.txt" --with-anchor
"$PY" "$SKILLS/scripts/tag_to_prompt.py" "<selected>" --all

# ② 纯画风（P2，角色档关 0）——只丢 rating/商标，发色瞳色发型尾巴年龄全保留
#    没有锚兜底，把这些丢了人物就成随机路人，不叫仿图（2026-10-26 实测踩到）
"$PY" "$SKILLS/scripts/tag_to_prompt.py" "<selected>/<源名>.txt" --with-anchor --mode style
```

脚本只做机械动作：下划线转空格（`score_7`/`newest` 保留）+ 按固定表删除（发色/瞳色/发型/头饰、人数、性别、rating、child 系年龄词、`tail`/`animal_ears` 等源角色附属、成套制服专名、商标名）。**打完标直接出图——禁止逐条人工复验、挑词、补词、删词**（项目负责人 2026-10-26 明令：二次复验浪费时间）。要调过滤口径就改脚本里的 `DROP_PATTERNS`，改完对整批生效。

**丢弃清单**（两版通用）：源角色**发色/瞳色/发型**词、**人数词**（`1boy/2girls`）、**性别词**、**rating 词**、**源角色身份词**、**任何成套服装句**。留下的才是要仿的：服装单品、头饰、动作、姿势、表情、景别、场景、道具、光效。

**景别专项（实测坑）**：源图是近景/上半身时，`close-up` / `upper body` 必须写进去；否则模型默认给全身立绘。出了全身 → 换 seed 重抽，别改词。

**头饰冲突规则**：段② 的 `cat ears, halo` 恒在。源图帽子/头饰照仿；若成图猫耳或光环被完全遮没 → 先换 seed 两次，仍遮没再去掉头饰词重抽一次并记录。

**AI 版（可选第二轨）**：读图后自由撰写标签体，必须覆盖服装逐件（含头饰/帽子/鞋袜）、动作姿势、景别机位、表情、场景、画风光效。Anima 空格语法：`full body` 不写 `full_body`（`score_7` / `newest` 是官方保留词除外）。

> **不用于仿图的东西**：`references\新图创作用词库.md` 里的动作五层、服饰四件套、12 构图原型、反人机负向——那是**从零做新图**时用的。仿图硬套这些＝偏离源图。详见该文件开头「适用范围」。

### 6. 定画幅桶（只用表内值）

量源图 `r = 宽/高`：

**默认出 1080P 档（2026-11-27 项目规范：768 细节不够、很难看，标准分辨率整体上移）**：

| r | **默认（1080P）** | OOM 降级档 |
|---|---|---|
| r ≤ 0.60 | **1088×1936**（0.562） | 864×1536 |
| 0.60 < r ≤ 0.82 | **1088×1904**（0.571） | 864×1536 |
| 0.82 < r ≤ 1.22 | **1152×1680**（0.686） | 928×1344 |
| **r = 1.0（正方形）** | **1200×1600（4:3 竖幅，高>宽）**——2026-11-24 项目规范：正方形源图按 **4:3 竖向**出（**不是横向**），**不再裁方** | 960×1280 |
| r > 1.22（横图） | **1920×1088** | 1536×864 |

- 全部尺寸都是 16 的整数倍（Anima patch 2×2 + VAE 8×，非 16 倍数会出半格伪影）。
- **1088×1904 = 2.07 MP，8G 实测跑通**（2026-11-27 换衣批，峰值未 OOM）。再往上（如 1728×2304）没验过，别默认用。
- **为什么升**：Anima 1 token = 16 px；768 宽时指甲/缝线/织纹只有 0.5 token，压不出来。1.42× 边长 ≈ 2× token，细节才落地。
- **性能代价**：单张 30 步从约 40 s 涨到约 90–110 s（8G 实测区间），批量按张数算时间。
- 分辨率变了，**局部编辑的 `grow`/`feather` 也要同比放大**（768 用 12/4 → 1088 用 17/6）。

**旧 720/768 桶只作 OOM 降级**，不再是默认。`1024×1024` 任何层数都禁用。

> ⚠️ **1152×1536 是本机新桶**（2026-11-24 项目负责人定，正方形源图专用）：像素量 1.77M，比 832×1216 大 1.75 倍。
> 实测 8G 卡可跑（峰值显存约 4.6 GB / 8151 MB，rc=0，无 OOM）。
> 若 OOM 则降到 **864×1152**（同为 4:3，像素量 1.0M）。4:3 竖幅对正方形源图会裁掉左右（ImageScale crop=center），但比裁成方图少丢内容。

### 7. 出图（串行，一次一张）

任务 JSON（**路径一律正斜杠** `/`，反斜杠会被转义吃掉一层——已实测）。**`base_model` 与 `character_lora` 两个字段必填，缺一个 runner 就拒跑（rc=5）**：

```json
{
  "name": "01_xxx",
  "prompt": "<三段式完整提示词>",
  "base_model": "<第 0 步选定的底模文件名>",
  "character_lora": "<第 0 步选定的角色档>",
  "character_strength": 1.0,
  "width": 832, "height": 1216, "seed": 42,
  "out_path": "<DRAW_ROOT>/workspace/batch_impl/raw/01_xxx.png"
}
```

**两处 2026-10-26 新口径**：

- **`character_strength`**：角色档强度**可调**（默认 1.0，不写就是 1.0）。要减僵 / 减"套壳感"用 0.85~0.95；`run_fangtu.py` 开跑会回显实际强度。
- **`seed`**：默认 **42**；写 `"random"`（或 `-1`）= 每张随机抽一个幸运数字，**runner 会打印实际 seed**，务必抄进 `run_log.md`（后面要复现就靠它）。项目负责人也可以开头给一个幸运数字，全批统一用。

**负向：默认已含 Anima 反人机串（2026-10-28 项目负责人批准进默认）**。

runner 的 `DEFAULT_NEG` 现已包含：质量/解剖 + 手部四项 + **反人机七项**
（`flat lighting, generic background, centered composition, boring composition, lifeless expression, empty eyes, stiff pose`）。
**任务 JSON 不用再额外加这七项**，只写 `negative` 就会覆盖默认值时要写全。

```
worst quality, low quality, score_1, score_2, score_3, blurry, jpeg artifacts,
text, watermark, username, signature, female,
bad anatomy, bad hands, extra digits, deformed face,
extra fingers, fused fingers, artist name,
flat lighting, generic background, centered composition, boring composition,
lifeless expression, empty eyes, stiff pose
```

- ⚠️ **手部负面词堆到六个（再加 `mutated hands` / `poorly drawn hands` / `missing fingers` / `malformed limbs`）会反向伤害**：实测旧档在六连负向下**手直接糊掉**。同一部位被反复否定，模型会「不敢画手」，结果是缩小、模糊、消失——比崩指更糟。
- 规律：**同一个部位最多 2~3 个负面词**，超了就过载。想过载就得靠提分辨率或局部重绘，不是加词。
- ⚠️ **反人机串也不能加太狠**（2026-10-28 T5a 实测）：全量版（含 `awkward hands` / `cropped head` / `lowres` / `out of focus` / `messy lineart` / `muddy colors`）会出
  **袜子穿模 + 耳朵异形**。已进默认的是**去掉这六个词**的精简版（T6b 实测：袜子与耳朵都正常，饱和度效果保住）。
  `awkward hands` 暂不进默认 —— 手上负面已 5 个，再加会「不敢画手」。


叠 LoRA（画风 / 细节 / 动作 / 服饰 / 概念）：

```json
"character_strength": 0.9,
"loras": [
  {"name": "stylev2_brush3_28_final.safetensors", "strength": 1.2},
  {"name": "AddMicroDetails_Anima_v1.safetensors", "strength": 0.5}
]
```

按顺序填 **11 → 12 → 13 → 14** 四个空载位，**最多 4 条**；旧写法 `"style_lora": {...}` 仍可用（等价第一条）。**10 号位是角色档**（强度取 `character_strength`，默认 1.0），任何叠加都不会覆盖它；未被占用的空载位会自动镜像成角色档 @0（架构必然一致，且不会因换层数后残留旧占位踩坑）。

叠放顺序（链式生效，越靠前越先作用）：**11 画风 → 12 细节/修脸 → 13 动作/服饰 → 14 其他**。3 条以上时角色特征最先被削，出图必检猫耳 / 光环 / 白发。

```bash
"$PY" "$TOOLS/run_fangtu.py" "<task.json>"
```

runner 开跑先回声三行（底模 / 角色档 / 叠加），与实际出图不一致就是配置传错了。步数 30 / cfg 4.0 / `er_sde`+`simple` 是模板默认，**不要改**；t2i 按 7d 换 `dpmpp_2m_sde_gpu` 时只改 `sampler`，步数与 cfg 不动。返回码：`0` 成功｜`2/3/4` 失败｜`5` 配置缺失。

### 7b. i2i 通路（**主路径**，有源图就走）

主路径是 **i2i 仿图**。**开跑前先二次确认**：把底模 / 角色档 / 画风档 / denoise / 画幅 / seed 摊给项目负责人，得到「可以」再提交（2026-10-28 令）。确认后任务 JSON 加两个字段就走 i2i（runner 自动挂 `LoadImage → ImageScale → VAEEncode`，**不改模板文件**，t2i 任务不受影响）：

```json
"init_image": "i2i_<源名>.png",
"denoise": 0.5
```

- **`init_image` 必须是文件名，且文件要落在 `…\ComfyUI-MiniMaxH3-Turbo\user_data\input\`**。
  ⚠️ **不是** `ComfyUI\input\`——`launch_official.bat` 把 `INPUT_DIR` 重定向到了 `user_data\input`，放错目录报 `Invalid image file: xxx.png`（HTTP 400）。
- **从 `selected\` 取源图禁止用 `{stem}.*` 通配**（2026-11-13 踩坑）：打标后目录里同时有 `<stem>.png` 与 `<stem>.txt` / `<stem>.hi.txt`，通配会先命中标签文件 → `LoadImage` 报 `Invalid data found（av.error.InvalidDataError）`，或少数任务 **rc=0 但成图只有几百 KB**（缓存垃圾，正常应 700 KB 级）。**必须显式后缀白名单** `(.png/.jpg/.jpeg/.webp)`；跑完按体积抽查一遍，别只信 rc。
- **`denoise`**：默认 **0.65**（项目负责人 2026-10-27 判图定档，推翻 10-26 的 0.5）。同图同 seed 同词实测阶梯：

    | denoise | 结果 |
    |---|---|
    | 0.55 | 原图仍主导，**版权水印残留**，LoRA 风格几乎不介入 → 项目方判定「四不像」 |
    | 0.60 | 水印消失，光影与细节最好 |
    | **0.65** | **风格真正介入，项目方判定定可用**（far_tarooo 档会在脸颊留黑色爪印状印记） |
    | 0.70 | 已知崩坏（项目方判定图，agent 看不出来） |

- **场景小物词会被放大成前景主体**：`paw print` 一类会把背景小印记画成一只占半个画面的大爪子。**先降权 `(paw print:0.5)`**，确认放大成主体再删。**景别词不在此列**（`full body` 等照收，见 7d）。权重问题，不是模型崩坏。
    > ⚠️ **判图权在项目方**：agent 觉得“0.70 更耐看”不算数。这类崩坏（结构歪、细节糊成团）以项目方判定断为准，别自己下结论。
- 画幅仍按第 6 步桶走；参考图会被 `ImageScale(crop=center)` 缩到目标桶，**比例差得多的源图会裁掉左右**，交付时提一句。
- 判断用途：**t2i** 出门靠画风档的表现力（会改构图配色）；**i2i** 出门靠贴合原图（构图/配色/姿势全在，代价是画面偏软、细节不如原图锐）。两条都给项目负责人看，让他选。
- **负向在 i2i 里是生效的**：模板节点 5（负向 `CLIPTextEncode`）恒连 KSampler 的 `negative`，i2i 只替换 latent（`apply_i2i` 不碰 4/5/7）。所以日期/文字水印残留不是「负面没介入」，而是三种来源：
    1. 源图自带日期戳，`denoise < 0.60` 会原地保留；
    2. far_tarooo 档训练集带日期戳，LoRA 会主动往外吐；
    3. 正向里混进 `text` / `english_text` / `date` 标签，等于明示要字（已由 §4c 丢弃表处理）。
- **far 档加强负面（2026-10-31 加 date/timestamp）**：
  `(text:1.3), (watermark:1.3), (signature:1.4), (artist name:1.3), (date:1.4), (timestamp:1.4), english text, logo, patreon username, web address`
  叠在 runner 默认负向上，只对 far 生效。**2026-11-01 项目规范：同口径也适用于 `stylev4_tiaoliang` / `stylev4_omurice`**（这两档训练集同样带字，任务里照整串覆盖写）；**炸黑轮 t2i 实测 1.3/1.4/1.7 仍残留，定 1.9**。
  ⚠️ **任务 JSON 的 `negative` 是整串覆盖**：项目方手改的副本 JSON 若只写了默认那串、没带加强段，far 就会直接回退到默认负面，日期戳照常出现。
- **⚠️ 按档分派加强负面，别只顾主档（2026-12-02 项目负责人提醒）**：加强段**不只 far 一档要**，当前已知要「加强无字负面」的档有 **4 个**：

  | 档 | 为什么 | 依据 |
  |---|---|---|
  | `stylev4_far_tarooo_v4_final` | 训练集带日期戳 | 2026-10-31 |
  | `stylev4_tiaoliang_v4_final` | 训练集带字 | 2026-11-01 |
  | `omurice_clean_v2` | 训练集带字/带水印 | 2026-11-01 |
  | **`stylev2_fangdongye_28_final`（防冻液）** | **原作 AI 图自带水印偏多** | **2026-12-01** |

  **落地口径（融合批次尤其容易漏）**：融合分支里主档/辅档**轮换**，写任务时不能只按主档决定负向 —— 只要**任意一条挂上的档**属于上表，该批**全部**任务都用「runner 默认串 + 加强段」整串覆盖。
  **2026-12-02 261202 批次实例**：主档在防冻液/iku 之间轮换，辅档还有 tiaoliang/far/wool → 72 张**全批统一加强**，写任务时一次性定死，不再逐组判断。
  ⚠️ 反过来的坑：**只在有字档时才加强**会让「同一批不同配方的负向不一致」→ 读数不可比。**统一加强是安全默认**（多压一点字不会伤画面），**按档分派只用于「明确要对比无字负面效果」的专项批次**。
- **优先只动负面、不动 denoise**（2026-10-31 项目规范 + 本机验证）：far 档保持默认 **d0.65**，仅靠加强负面（`(date:1.4), (timestamp:1.4)` 那串）就把日期戳压住了，同 seed 出图四角干净。只有在负面加满仍复现时才动 denoise：抬到 **0.68**（不要动到 0.70，已知崩坏），或把画风强度降到 1.2；源图自带戳且必须低 denoise 时，先把图下边缘裁掉再进 i2i。

### 7c. 两个默认档（项目负责人 2026-10-27 判图定档）

确认走**单一**分支后，直接用这两档，不用再问档位；要融合不走这里，回 §0 选 7f：

| 档 | 角色档 | 画风档 | denoise | 用途 |
|---|---|---|---|---|
| **A 带角色** | `yixiaoshang_anima28` **@0.5** | `stylev2_brush3_28_final` **@1.6** | **0.65** | 要角色一致性：白发 / 猫耳 / 金色光环都在 |
| **B 纯画风** | 关（**0**） | `stylev2_brush3_28_final` **@1.3** | **0.65** | 要贴原图气质：原图发色、兽耳保留，最接近原图灵动感 |

- 两档都先对场景小物词降权（`(paw print:0.5)`），放大成前景主体才删；**景别词照收**。
- 两档的提示词前缀、负向、画幅桶、seed 42 完全一致，只有角色强度与画风强度不同。
- 换其他画风档（far_tarooo / brush4 / min）沿用同一套：**带角色 0.5 + 画风 1.6｜纯画风 0 + 画风 1.3**，denoise 仍 0.65。
- 多风格档融合（2~4 条同时挂）走 **7f**，不要套 7c 的单档强度。
- **推荐加（可换）** `02_style\anima-base-1-masterpiece-v51@0.5` 做黏合层（2026-11-23 实测，项目负责人确认效果可以）；单档也可加，不作固定项。

### 7d. t2i 备选口径（T3b 基线 + T6 实测补全，2026-10-28 晚）

t2i 只用于「只要画风、不吃构图」；有源图仍按 7b/7c 走 i2i。

**基线**：采样器 **`dpmpp_2m_sde_gpu`**（任务 JSON 加 `"sampler": "dpmpp_2m_sde_gpu"`），其余同 7c。
标签体按 WD14 原样照收，**不人工删景别词**（`full body` 等）。9 格实验里 T3b（换 dpmpp）最好，T4（dpmpp + 删 full body）判负。

**t2i 想要「生动」，必须把「光线段」写进提示词**（T5 实测铁律）：

| 结论 | 依据 |
|---|---|
| ✅ 加**光线 + 材质**段 → 唯一真正拉起生动的变量（窗帘前景/斜射光柱/床单/背景渐变/暖侧光） | T5b |
| ⚠️ **光线段要减重**：去掉调色板词（`pale peach and powder blue palette`）与柔化词（`soft gradient shading` / `soft fabric folds`），否则脚部细节和手指甲盖会丢 | T6c（对比度 −2.9%／饱和 +9.1%／**细节 +8.0%**／层 +5，全面优于 T5b） |
| ✅ **t2i 默认档**：叠 **`anima-base-1-light-concepts-v31`**（28 层档，`02_style\anima-base-1-light-concepts-v31.safetensors`，@0.7）→ 暖侧光上来、窗帘/渐变结构在三个 seed 都稳定；对比 +1.8%（T6e）。**瞳色跨 seed 会变红/青/绿，项目负责人 2026-10-29 令不管** | T6e + 跨 seed |
| ✅ **可单叠**：叠 **`AddMicroDetails_Anima_v1`**（@0.4，**必须带触发词 `addmicrodetails`**）→ 纹理细节爆表（**细节 +10.6%／对比 +4.6%**），代价是背景偏硬色块；**不要与 light-concepts 合体（T7a 判负，2026-10-29）** | T6f |
| ❌ **CFG 5.0 无效**（与基线几乎一模一样） | T5d |
| ❌ **自二刷补不了光影**：拿自己出的 t2i 图当底图再刷，明暗结构被锁死，光影词完全不生效 | T5e / T5f |

**减重版光线段模板**（直接抄，插在标签体末尾）：

```
warm morning sunlight through a sheer curtain, soft window shadow across one cheek,
rim light along the hair, dust motes floating in the light,
ribbed knit fabric, visible seam, visible fabric folds,
quiet domestic morning atmosphere
```

- **注意**：瞳色偏青绿是 **`dpmpp_2m_sde_gpu` 采样器自带**的（基线 T3b 同样青绿），**不是**调色板词造成的。T6e 在 seed42 上出棕褐，但**跨 seed 不稳**（2026-10-29 实测红/青/绿），项目规范**不管**；要硬锁只能另加瞳色锚（未测）。
- 判图口径：i2i 仍是第一；**t2i 默认 = T6e（light-concepts @0.7）**（项目负责人 2026-10-29 定），T6c（减重光线段）次之，细节派单独走 T6f；**T7a（两档合体）判负，不再叠**。

**失败重抽链**：随机种子模式下**每跑重抽一个幸运数字**（项目负责人 2026-10-26：保持现状 4 跑上限；若他开头给了幸运数字，重抽就换下一个新的并记档）。每张最多 4 跑，每次的 seed 都写进 `run_log.md`。重抽三条判据：景别不对、动作明显不对、身份锚丢失（猫耳/光环/白发没了）。失败先 `curl 8188` 看是否 200，等 30 秒重试一次；仍失败跳过并记日志，**不重启 ComfyUI、不改工具**。

### 7e. 换 OC 固定路线（2026-10-30 定档，**全程不读图、不读标签**）

> **2026-11-25 起：OC 迁移优先走 §7i（SnapRef char + i2i）**。§7e 只在没有 SnapRef/参考适配器、或复现旧批次时用；不要把 §7e 的角色档配方套到 i2i。

**用途**：项目负责人说「换成我的 OC / 换 OC / 这几张换一下」。目标是把源图人物换成 `yixiaoshang`，**头发必须白**，构图与动作尽量贴源图。

**固定配方（照抄，不许自由发挥）**

| 项 | 值 |
|---|---|
| 底模 | `anima_baseV10.safetensors`（28 层） |
| 角色档 | `01_character\yixiaoshang-anima28.safetensors` **@0.5** |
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
4. 先按 **d0.70** 出图。项目方判定「发色不对/不够白」→ 只升 denoise，依次 0.80 → 0.82 → 0.88；每档最多 1 张。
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

**判图与重抽**：判图权在项目方。只按「发色不对」→ 升 denoise；「不像」→ 降 denoise 或抽 seed。角色强度与画风强度**不动**。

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
| 三档 `1.3/0.6/0.6` + `masterpiece-v51@0.5` | 出现互相融合感，项目方判定「有点意思」 |
| 主档 1.5 | 开始奇怪；1.3 与 1.4 的差距在噪声内 |
| 副档 0.5 vs 0.6 | 差别不大；0.7 更稳 |
| 四者轮换 | t2i 有画风互斥感；omurice 换成 far 后 i2i 更贴源图，但 far 画风位移最大 |
| **两轮主档轮换（261125d，4 源 × i2i/t2i = 16 张）** | 主 far@1.4 与主 tiaoliang@1.4 各 8 张，同 seed、16/16 rc=0；i2i 八张 pixel_diff 全部低于 t2i（19.9~51.3 vs 42.6~90.0），项目方判定「都不错」。**同一批只换主副、其余不动**是验证融合配比的正确做法 |

**一句话配方**：主档 **1.4**，其余 **2~3 条 0.7**，**推荐加** `02_style\anima-base-1-masterpiece-v51@0.5` 做黏合层（2026-11-23 项目负责人确认效果可以，**可换**）。主档轮流换，同源同 seed 出对照。**固定的是配比，不是档名**：具体哪 2~4 条风格档按源图/批次换。

> **2026-11-26 三画风扫描定档**：纯画风三档固定 **主 1.4 / 辅 0.7 / 辅 0.7 + masterpiece 0.5（总 3.3）**，项目方判定 F 正确；16 张扫描 16/16 rc=0、16/16 无字。角色+风格叠加仍 ≤2.0。

**槽位方案**

- **i2i（无角色）**：10 号位放主档 @1.4，11~14 放其余 2~3 条 @0.7 + masterpiece @0.5。角色档关闭时，10 号位等于多出来的一个风格槽。
  - **2026-11-25 261125d 两种写法都跑通**：① 10 号位直接放主档 @1.4；② 10 号位留角色档 @0 占位、11~14 放四条风格（此时主档进 11 号位）。写法②在「本批要保留角色占位、方便下一轮加回角色」时更省事，出图效能与①一致（@0 不改任何东西）。
- **t2i（角色 0.5）**：10 号位放 `yixiaoshang-anima28@0.5`，11~14 放主档 @1.4 + 2~3 条辅档 @0.7；4 条风格时把 masterpiece 放 15 号位 @0.5。
- **上限**：原 runner 是角色位 10 + 叠加位 11~14，共 5 条。t2i 要「角色 + 5 条风格」时，用批次内副本 `run_fangtu5.py` + `workflow_anima40_template5.json`（新增 15 号位，链 14→15→KSampler）；**原 tools 不许改**。
- 6 条 LoRA 在 8G 上实测可跑，t2i 产物体积 1.2 MB 级，无 OOM。

**提示词**

- i2i：`tag_to_prompt.py <tag> --with-anchor --mode style`（无身份锚，保留源图发色瞳色）。
- t2i：`tag_to_prompt.py <tag> --with-anchor`（character 模式，带 `yixiaoshang, 1boy, solo, male focus, cat ears, white hair, halo` 身份锚）；**角色原本的服饰词不加**。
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

#### 已知缺陷与**最终结论（2026-11-24 项目方判定：本地完全用不了）**

- edge extend 在原图左右边缘有内容（手/铃铛）处会产生竖条拉伸伪影；
  该伪影落在「紧邻原图的羽化过渡带」内 → 被部分保留，消不掉。
- **Anima 本地扩图实测 10 版全部不可用**（项目方判定「根本不能看」）：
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

> 项目方判定：23/24 最好；27 思路可行但手指错误、动作不如 24；28 用全身参考 0.4 补结构。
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
| 参考图 | OC 脸 `123_yixiaoshang_smile_centered.png` w1.0 + OC 全身 `10_yixiaoshang_sit_chair_front.png` **w0.4**（27 只用脸导致动作/手部结构不足；0.4 是 28 的起点） |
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
3. **OC 套装版（只在项目负责人明确说“换目标角色套装”时用）**：正向删源图服饰词，OC 套装写进 `ref_caption`，全身参考 0.8；26 号是此型，项目方判定方向错误，**不许默认走**。

**手部错误**

- 27/28 的手指错误是手部生成问题，不是 char 路线问题；换 style 路线不会自动修好。
- 不要继续堆手部负面词（同一部位最多 2~3 个）；**第一手段＝换 seed 重抽本配方**（不换模型、不下载、不先做局部重绘）；重抽 2~3 个 seed 仍崩，才走下面的局部重绘：
  - 核心节点 = **`SetLatentNoiseMask`（设置 Latent 噪波遮罩）**，不是单独 VAE Encode。
  - 链路：`LoadImage` 的 **遮罩** 输出 → `GrowMask`（扩展遮罩，expand 8 / tapered true）→ `SetLatentNoiseMask` 的 mask；`LoadImage` 图像 → `VAEEncode` → `SetLatentNoiseMask` 的 samples；输出 LATENT → KSampler。
  - KSampler `denoise=1.0`（Krea2/整块重画口径）；unmasked 区域由 noise_mask 保留，masked 区域重画。
  - 项目负责人截图里的 Krea2 turbo 就是这条（10 步 / CFG 1.0 / euler simple）；本机尚未装 `krea2_turbo_fp8_scaled`，要用得先报备下载。
  - **本机替代（2026-11-25 29 号实测，SDXL）**：`waiIllustriousSDXL_v170` + `SetLatentNoiseMask`，KSampler `dpmpp_2m` + `karras`、28 步、CFG 7.0、**denoise 0.75**、seed 42。30.5 秒；mask 面积 1.803%；mask 外平均差 2.348、90.5% 像素差 ≤5，确实只改手部；**但项目方判定 29 手指仍错，判死刑**。
  - **手部问题的第一手段 = 换 seed 重抽 24 配方**，不换模型、不下载、不先做局部重绘。29 的本机 SDXL 手部重绘只留作失败记录，不作为推荐。
  - **手部 mask 生成（失败记录，备查）**：`OpenposePreprocessor`（detect_hand/body enable、face disable、resolution 1024）→ `SavePoseKpsAsJsonFile`；取双手有效关键点 + 对应手腕，凸包 + 17px 膨胀；再用 `LoadImage` → `ImageToMask(red)` → `GrowMask(expand 8, tapered true)` → `SetLatentNoiseMask`。不要用整块矩形盖手。
  - 29 号脚本：`extract_hand_kps.py` / `make_hand_mask_28.py` / `run_hand_repaint_sdxl.py` / `check_hand_repaint.py`，都在 `workspace\仿图批量_261125c\`；只作复盘。

**速度**

- char + i2i 768×1344 约 35~65 秒/张（8G 实测）。
- style 模式 768×1344 会掉到约 13.6 秒/步（30 步约 7 分钟）；要跑 style 测试用 640×1152。

**固化文件**

- 完整配方：`project\docs\SnapRef_i2i固化配方_261125.md`
- 本批脚本/任务：`workspace\仿图批量_261125c\`（`run_newsrc_261125c.py` 的 `run_task` 可复用；24/25/26/27/28/29 为实测记录）。

**质量门（项目方判定）**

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
- **本机实测（2026-11-26）**：base-only 的 pose 0.6/0.9/1.2 被项目方判定全废；**LLLite 测试必须挂目标风格档**。重做 F + 832×1216：baseline 73.3/0.462，pose 1.2 end1.0 63.35/0.472，1.4 64.59/0.466，1.6 66.45/0.463，i2i 42.63/0.507；inpaint 3.99/0.949（外 1.92 / 内 36.0）。pose 读数不测姿势，先看 `control_openpose.png`。**mask 坑：`LoadImage` 的 MASK 是 alpha，灰图 mask 必须过 `ImageToMask(red)`**，否则 mask 全黑、KSampler 保原图。
- **lineart/depth**：`sk_model.pth` + `sk_model2.pth`（各 17MB）已下；`depth_anything_v2_*.pth` 未下。OpenPose 骨架被项目方判定不对；改用 `LineArtPreprocessor` + LLLite lineart：i2i d0.65 + F 的 baseline 39.83/0.515，line 1.0 36.13/0.537，1.2 35.38/0.551，1.3 34.21/0.551；t2i 64 级不跟。**项目方判定：i2i line 1.0/1.2 可用、t2i line 1.2 更好、`control_lineart` 正确；固化配方见 `project\docs\LLLite线稿固化配方_261126.md`。**
- **DWPose 姿态**：`yolox_l.onnx` 216.7MB + `dw-ll_ucoco_384.onnx` 134.4MB 已装；`DWPreprocessor` 1024；F + 832×1216；i2i 1.0/1.2、t2i 1.2；项目方判定「这会姿势控制对位了」。DWPose 管姿势，lineart 管线结构。
- **固化路径**：lineart `project\docs\LLLite线稿固化配方_261126.md`；DWPose `project\docs\LLLite_DWPose姿态固化配方_261126.md`；批次归档 `_归档\261126-三画风与LLLite探索\`。
- **用途**：把「构图/结构」从 i2i init 和 prompt 里拆出来；身份走 §7i SnapRef char；画风走风格档；最后用 inpainting v2 修手/脸/边缘。
- **不要**：在未报备下载权重前开跑；不要把 LLLite inpainting v2 直接等同于 §7g 的扩图路线（扩图仍需单独验证）。

### 7k. 从零出图 / 批量反推提示词（2026-11-26 待开）

> 项目负责人将提供 10-20 张喜欢的图；agent 不翻素材库。先出提示词库 + 模板，不先出图。

**流程**

1. 批量 WD14 tag（eva02-v3）+ VLM 字幕（构图/镜头/光影/情绪）。
2. 归一化/聚类；提取 5-10 个 prompt 模式（肖像/全身/场景）。
3. 模板结构：质量 → 主体 → 角色/作品 → 画师/风格 → 通用 tag → 2-4 句自然语言。
4. 生成时：DWPose/lineart 给结构，F 给画风；固定 seed 试模板；项目方判定图。
5. 需要确认：图片文件夹、是否用 VLM、模板分类、生成路线、底模/风格。

**不要**

- 不要让 agent 从素材库挑图。
- 不要把反推 tag 当构图；构图/光影必须由 VLM 或结构控制补。

### 8. 交付

成品改名 `仿_<源文件全名>`（扩展名跟源图）落 **`output\<YYMMDD>\`** —— 当天**新建**文件夹，命名沿用以往 `YYMMDD` 格式（项目负责人 2026-10-26 明确）。

**对照/双拼图另起子夹**：`output\<YYMMDD>\双拼\`，只放拼图。任务 JSON、raw 图、日志在批次进行中放过程区，成果夹只进成品与拼图；**收工即清**（见 §10）。

### 9. 验收拼图

```bash
"$PY" "$TOOLS/compare_similarity.py" "<selected 里的原图>" "<仿图>" "<成果夹>/对照_仿_<源名>.png"
```

stdout 的 `pixel_diff` 读数记进过程区 `run_log.md`，连同每张的 seed 链、尝试次数。拼图交项目方判定图，**agent 不下结论**。

> **项目方手改的脚本单跑不入 run_log**（2026-10-31 规定）：只有「项目方单独指出 JSON 位置、改完直接跑」（`- 副本.json`）这种只在回合里回显参数与 seed，**不写 run_log、不另存备份副本**；该轮 raw 副本与 `_bak_` 一并清掉。**其余手动指令的实验、重抽、升档验证照常记录**。

> **`pixel_diff` 是什么**：两图都缩到同高 1024 后，逐像素三通道绝对差的平均值（0~255，越小越接近）。它只回答"画面整体差多少"，**分不清"构图对了但画风不同"和"构图全错"**——实测过 AI 版构图更贴源图却读数更差的情况。当作**粗筛尺**：>100 基本是构图跑飞，60~90 是正常范围（画风变化本身就会抬高读数），判图仍以目视为准。

### 10. 收工清理（过程区默认不留）

项目负责人 2026-10-31 令：过程区不跨批堆积，仿完收工就清，**只留脚本**。

- **删**：`raw*/`、`selected*/`、`tasks*/`、临时拼图夹、`*.log`、`*.txt`（标签）、`*.json`（任务）、批量出图脚本产生的中间图。
- **留**：`tools\`（`run_fangtu.py` / `compare_similarity.py` / `make_4grid.py` 等工具）、`run_log.md`、`SOP_*.md`、自写的 `*.py` 脚本。
- **注意**：`batch_impl\tools\` 是 runner 的常驻位置，清理时整棵树都要避开它。
- 清完核对：过程区只剩脚本 + 台账（几十 KB 级），成果夹成品一张不动。

## 叠 LoRA（风格 / 细节 / 其他画风）

模板的 LoRA 链是 `1 → 10 → 11 → 12 → 13 → 采样器`：

| 槽位 | 用途 | 谁动 |
|---|---|---|
| 10 | 角色档（**默认 1.0，可调**） | 任务 JSON 的 `character_lora` + `character_strength` |
| 11 / 12 / 13 / 14 | 叠加位，按顺序 | 任务 JSON 的 `loras` 数组，**最多 4 条**；未用的自动镜像角色档 @0 |

- **顺序有意义**：链式叠加，靠前的先生效。建议 11 放风格档、12 放细节强化、13 放其他。
- **强度区间（开局一次问全）**：**画风档默认两档二选一 —— ① 带角色 = 角色 0.3 + 画风 1.6；② 纯画风 = 角色 0 + 画风 1.3（标准值）**；其余可自定义 角色 0~1.00｜细节修脸 0.40~0.60｜动作/概念 0.60~0.90｜服饰 0.70~1.00。具体数值由项目负责人定。
    > 1.15 与 1.3 实测差异：1.15 更淡更通透但**画师特色不足**，1.3 更浓。**纯画风默认用 1.3**（2026-10-27 项目负责人定）。
- **叠越多越抢权重**：上到 3 条以上角色特征最先被削 → 出图必检猫耳 / 光环 / 白发；必要时把 `character_strength` 提到 1.0 或把画风档降 0.1。
- **名字写相对 loras 目录的路径**（如 `stylev2_brush3_final.safetensors` / `02_style/xxx.safetensors`），不写绝对路径。
- **风格档门牌规范** `stylev2_<名>_final`，现有 `brush3 / brush4 / fartarooo / min`；新增素材的映射由项目负责人维护。
- **叠加前先看架构**：`list_options.py` 会标 `Anima 28L / Anima 40L / SDXL`。标 SDXL 的档挂 Anima 底模**不会生效**。
- 超过 4 条 runner 直接拒并报错，不会静默丢档。

## 换配置（每批都换，改任务 JSON 而不是改模板）

底模与角色档现在**随任务走**，`workflow_anima40_template.json` 里那套只是兜底默认，不再决定实际出图：

1. **成套换**：底模与角色档必须同层同架构（`list_options.py` 的配对表直接给出可配项）。跨层 → 静默失效；跨架构 → 挂上等于没挂。
2. **单张验人（不能省）**：换任何一项后先出 1 张，人眼确认猫耳 / 光环 / 白发都在，再进批量。静默失效只在这一步暴露。
3. **重验画幅桶**：现有 4 档都是 **40 层**实测值。换层数后用 2~3 个常用比例各出 1 张，确认不崩再进批量；`1024×1024` 任何层数都禁用。
4. **风格档强度重看**：`stylev2_*` 门牌是在 40 层上验的，换层数后从 0.7 起步试，别直接 1.0。
5. **旧任务兼容**：确实要沿用模板里的配置，runner 加 `--allow-template-config`（会打警告）。**新批次不许用这个开关偷懒。**

## Must-not（违反即废）

- ❌ **不先询问项目方就定底模 / 角色档 / 叠加 LoRA；擅自沿用上次配置当默认**
- ❌ **带着"默认 40 层"之类内置配置开跑**（现已由 runner 强制拦截，别想着绕过）
- ❌ **不读模型说明牌就自己编触发词；或给「无触发词」的档硬加词**
- ❌ **跨阵营套提示词方言**（Anima ↔ Illustrious ↔ Pony 混写：Anima 不认 CLIP skip / SDXL 质量词，SDXL 不认 `@画师` / `score_7`）
- ❌ **仿图时自己补写动作/配饰/构图，或套创作型词库「优化」画面**（那是新图创作的活，不是仿图）
- ❌ 并行两个出图任务
- ❌ 往成果夹放过程文件（任务 JSON / raw / 日志）
- ❌ 提示词写服装段、源图发色瞳色、人数、性别、rating
- ❌ 有源图却默认走 t2i；t2i 只用在「只要画风、不吃构图」（且必须按 7d 的 T3b 口径）
- ❌ 拿「i2i 是默认」当免确认理由直接开跑
- ❌ 人工删景别词（`full body` 等）——标签照收，删词实验已判负
- ❌ 改源图、移动源图（角色档强度可调，但要项目方提供定；别自己偷偷降）
- ❌ **读图 / 读标签**（硬禁，除非项目负责人点名；理由见铁律 10：云端视觉模型会误判）
- ❌ 二次读图查 SFW（素材提供方担保，agent 不判断；只认标签里的 explicit/nude 类硬信号）
- ❌ 默认批次里打开源图或标签文本（只有项目负责人点名要求读图 / 读标签时才允许）
- ❌ 用看图工具"抽检"成图质量、或在对话里贴出源图/标签内容（pixel_diff 与体积读数是允许的）
- ❌ 换 OC 时把画风强度拉到 1.6 以上（1.7 会让 brush3 的黑发画法压过角色档，白发失效）
- ❌ 换 OC 时拿角色强度当调色工具（0.8 不改发色，只冲淡画风）
- ❌ 换 OC 时用灰度 / 去色 / 二次仿底图（灰发、光影锁死）
- ❌ 把打标原样拼进提示词、不过 §4c 去重（父子标签、同轴渲染词会互相抢权重）
- ❌ 用 `{stem}.*` 通配从 `selected\` 取源图（会撞同名 `.hi.txt`，i2i 的参考图变成标签文件）
- ❌ 只看 rc 不核产物体积（i2i 参考图指错时能 rc=0 却吐出几百 KB 的缓存垃圾）
- ❌ 收工后把 raw / selected / tasks / 日志留在过程区跨批堆积（按 §10 清，只留脚本与 run_log）
- ❌ 跨层或跨架构配底模/角色档就开批量
- ❌ 擅自删档、跳过判图直接定稿
- ❌ 把 `风格v2_测试_261025\make_triple_single_261025.py` 当通用工具用——它的源图列表是写死的，只适用于那一批
- ❌ 融合画风不走 7f：角色档塞 i2i、5 条风格硬塞原 runner、或按口述数字猜轮换数
- ❌ **OC 迁移用 t2i 保动作**：动作词不是骨架，t2i 会被角色/风格档拉回站姿；动作走 i2i init（§7i）
- ❌ **i2i 里用角色 LoRA 1.0 顶身份**：25 号对照明显差；身份用 SnapRef char 参考图
- ❌ **原图服饰版把 OC 套装塞进 `ref_caption`**：26 号反例；原图服饰版只写身份，服饰由 init 提供
- ❌ **把 v2s style 当 OC 迁移主路线**：preview，风格不够深且 768 慢；主路线是 char
- ❌ **手部错误靠堆负面词**：同一部位最多 2~3 个；先换 seed 重抽 24 配方
- ❌ **手部问题第一反应换模型/下载新模型**：29 号本机 SDXL 手部重绘已判死刑；先换 seed，不换模型

## 自检清单（每次收工对一遍）

- [ ] `run_log.md` 第一行有 `路线=… / 底模=… / 角色档=… / 叠加=…@…`，且与出图实际一致
- [ ] 开跑前已问到**出图路线**（t2i / i2i / 各一张），不只是四类配置
- [ ] 开跑前已拿到项目负责人对 i2i 配置的二次确认（底模 / 角色 / 画风 / denoise / 画幅 / seed）
- [ ] 提示词里的触发词逐条对得上说明牌（含每个叠加档），强度也照卡口径
- [ ] 已按底模阵营读过对应 `提示词配套_*.txt`，方言 / 质量前缀 / 参数 / LoRA 层数没跨阵营混写
- [ ] 说明牌口径与三段式冲突的地方已记入 `run_log.md`
- [ ] 标签体是 WD14 原样（只过丢弃清单 + §4c 机械去重），**没有自己补写动作/配饰/构图，也没有删景别词**
- [ ] 跑过第二遍高阈值打标（`.hi.txt`），水印词（`twitter_username` 等）已不在正向里
- [ ] 本批**零读图、零读标签**（未调用看图工具、未打开 `.txt`/`.hi.txt`、未回显标签；仅允许 PIL 取尺寸、pixel_diff、MD5）
- [ ] OC 迁移优先按 7i：i2i d0.65 + SnapRef char + 脸参考 1.0 / 全身 0.4 + 风格档；没有用角色 LoRA 顶 i2i，没有用 t2i 保动作
- [ ] 手部崩了先换 seed 重抽 24 配方；没有堆手部负面词，没有把换模型当第一建议
- [ ] 旧 §7e 只在没有 SnapRef/参考适配器、或复现旧批次时用
- [ ] 开跑前已先问「单一还是融合」，再进五类配置
- [ ] 融合分支按 7f：主 1.4 / 辅 0.7 / masterpiece 0.5；**角色身份走 §7i SnapRef char + i2i，不走 t2i**；6 条 LoRA 用 runner5
- [ ] 负向写成「强化版」（含手部专项五连），不是 runner 弱默认
- [ ] **负向按档分派查过**：挂上带字/带水印档（far / tiaoliang / omurice / **fangdongye 防冻液**）任一时 → 整批用「默认串 + 加强无字段」；不是只按主档判断（2026-12-02 项目负责人提醒）
- [ ] 成功数 = 计划数，每张 rc=0，**且 i2i 产物体积正常（700 KB 级，不是几百 KB）**
- [ ] 成果夹只有 `仿_` 前缀成品与 `对照_` 拼图，零过程文件
- [ ] 命名与源图一致（仅加前缀）
- [ ] 每源有对照拼图，`pixel_diff` 已记
- [ ] seed 链与失败重抽记录在案
- [ ] 源图未被改动（素材库零写入）
- [ ] 收工已按 §10 清过程区（raw / selected / tasks / 日志全删，只留 tools 与 run_log）

## 排障（踩过的，按症状查）

| 症状 | 原因 / 处置 |
|---|---|
| 跑完 rc=0 但图里没角色 | 底模与角色档不同层。`preflight.py --base … --lora …` 看「配对」行；或角色档是 SDXL 架构 |
| runner 报「配置缺失」rc=5 | 任务 JSON 少了 `base_model` / `character_lora`。回去走第 0 步询问项目方，别加 `--allow-template-config` 糊过去 |
| 预检 rc=2「配置未指定」 | 跳过了配置门。先跑 `list_options.py` 出候选询问项目方 |
| i2i 报 `Invalid data found… av.error.InvalidDataError`，或 rc=0 但成图只有几百 KB | `init_image` 指到了同名 `.hi.txt`：建任务时用了 `{stem}.*` 通配。改显式后缀白名单后同 seed 重跑，并删掉首轮垃圾 |
| 补了 `navel` 反而肚脐放大/凸出 | 裸词权重过高 → 改 `(navel:0.6~0.7)` 降权，或直接删掉换 seed |
| 出图永远是全身立绘 | 源图是近景但没写 `close-up`/`upper body`；或提示词带了成套服装句 |
| 衣服跟源图无关，永远是默认外套 | 提示词里混进了固定服装段，删干净 |
| 猫耳/光环没了 | 源图帽子太大遮没 → 换 seed 两次，再考虑去头饰词 |
| 叠了某个档但画面没变化 | 该档需要触发词而你没写。`list_options.py --card <档>` 看它到底要什么词 |
| 角色五官不像 / 身份大面积丢 | 段② 没按角色档说明牌写全（现役卡要求 `yixiaoshang` + `cat_ears, white_hair, halo` 三件套）；或叠了 3 条以上把角色压掉了 → 提 `character_strength` 到 1.0 |
| 人物太「套壳」、脸僵、像贴上去的 | 角色档强度过高（尤其叠了画风档时）→ 按项目方提供的口径把 `character_strength` 降到 0.85~0.95 再跑 |
| runner 报路径不存在 | JSON 里写了反斜杠，改正斜线 |
| 一次提两个任务后卡死 | 8G 卡显存打满；`taskkill` 后串行重跑 |
| 打标把 `.txt` 写进了素材库 | 没先复制到 `selected\`。素材库要清理并重走复制流程 |
| 人物像展柜模特：垂手、悬空、死盯镜头 | **先看源图是不是就这样**。源图平庸 → 仿出来必然平庸，如实交付并报告项目方；源图明明有动作却没复现 → 查标签体是否被自己改过（WD14 给的动作词别删） |
| 源图是 A 款衣服，出来变成学生装/女仆装 | 标签体里混进了成套服装句，或自己"补写"了衣服。回归 WD14 原标签，删掉所有成套专名 |
| 词堆了一大堆，画面反而更空 | 混进了 `beautiful` / `cool` / `posing` 这类零信息词，删干净 |

## 与相邻技能的分工

- **comfyui-batch-shot-style-lock**：设定卡 + MiniMax H3 R2V **动作迁移**（视频批量出片）。本技能是**图片**仿图，两者不互换。
- **comfyui-model-library-organize**：找底模/LoRA 文件、判血脉兼容性，出图前需要确认模型位置时交给它。
- **comfyui-hands-on-session**：用户要自己动手试，只搭台不代跑。

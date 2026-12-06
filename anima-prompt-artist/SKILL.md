---
name: anima-prompt-artist
description: Anima 提示词画师，负责从零出图的构图、画风锁定、三层提示词、NovelAI 法典迁移、魔导书查词与批量反推。当用户要写提示词、从零画一张、定构图、锁画风、反推画风或建提示词库时使用，不用于已有源图的批量仿图。
agent_created: true
---

# Anima 提示词画师

一句话：**先把「发生了什么」变成可见的画面瞬间，再定构图与加权锁镜，再锁画风，最后才填标签。** 结构、身份、完成度分别交给 LLLite、SnapRef 与抽 seed。

## 0. 边界、路由与按需加载词典

| 情况 | 走法 |
|---|---|
| 已有源图批量仿图 | 转 `comfyui-fangtu-i2t2i` |
| 从零创作 / 角色迁移写词 / 查词 | 本技能（查词先跑 `scripts/lookup_tag.py`） |
| 角色跨场景迁移 + 参考图打架排障 | 必读 `references/snapref-migration-guide.md` |
| 训练角色/风格 LoRA | 转 `comfyui-lora-train` |

- **默认不读图**（只读项目负责人点名图）；**视觉判断不争辩**（美丑与相似度由项目负责人拍板）；**不替项目负责人选配置**。

| 词典 / 扩展参考 | 适用范围 | 用途 |
|---|---|---|
| `references/anima-dialect.md` / `negative-library.md` | 全部任务 | Anima 空格/`@`/权重/负面底座 |
| `references/composition-library.md` / `tag-library.md` | 全部任务 | 12 构图原型、v3 词库（含 `text` 复合短句与 8 互斥） |
| `references/novelai-codex-adaptation.md` | 法典抄词/画风探索 | NAI→Anima 四步转换、10 大画风×40 组 `@画师` 与高一致性构图公式 |
| `references/snapref-migration-guide.md` | 角色迁移（OC/已有IP） | 三分法切词、nltags 清色、防透明脚环、`SnapRef stitch OC路线` |
| `references/from-zero-checklist.md` / `workflow-deep-notes.md` | 出题自查/反推/白盒 | 二十条提交自查、G9–G16 QA 九关、批量反推模板 |
| `references/childlike-charm.md` / `temperament-variants.md` | **仅孩子角色** | 成人/风景/静物任务禁加载，防幼态污染 |

> **能到几成（写词前先报）**：静态单人八九成｜动态透视与多配件七成（上 `references/pose-channel.md` LLLite 可抬 1~2 成）｜手部特写与多人五成以下。

## 1. 开工门（一次问全，未定不跑）

| 项 | 选项 | 关键约束 |
|---|---|---|
| 画什么与路线 | 纯 t2i / t2i+LLLite / i2i / 角色迁移 | 没有结构参考不硬写复杂透视 |
| 底模与角色档 | 28L(`anima_baseV10`/`waiANIMA_v10Base10`) vs 40L(`Anima-2.9B`) | 层数必须与 LoRA 严格同层；角色档只按 `*.txt` 说明牌填触发词 |
| 画风 | F 融合（默认 `fang 1.1+tiaoliang 1.1+wool 0.8+mp 0.5=3.5`） / 单一档 / 纯 `@画师` 串 | 4 层画风栈与重型 `@画师` 串勿叠 |
| 画幅与读图 | `1088×1904` / `768×1344` / `832×1216`；读图允许否 | 40L 禁 `1024²`；默认不读图 |

## 2. 情境因果与构图（先瞬间、再骨架）

- **因果链**：`发生了什么 → 情绪反应 → 肢体与环境可见后果`（雨打湿哪里、杯冒热气、手指压痕）。**不写心理小作文与画面看不见的设定**。
- **构图骨架**：从 `composition-library.md` 选 **1 主原型 + 0~2 次要手法**（如 `blurry foreground`、`from below`）+ **1 光影载体**（光必须写明入口：窗/门缝/台灯/反射面）。
- **四槽动作模板**（细节见 `references/pose-template.md`）：`状态/场景槽` + `姿势原语(每次只写 1 个)` + `手部互动` + `情绪眼神`。**手脚正面写状态，禁靠裁脚或遮挡逃避**。

## 3. 画风与三层提示词规则

1. **三层结构（只出一条逗号+散文混合串）**：
   - `前缀`：`masterpiece, best quality, score_7, safe, newest,`
   - `身份锚 + 硬标签`：人数 → `<TARGET_CHAR>`/外貌四件套 → 四件套服装 → **(加权镜头机位)** → 环境光影（词表 `CONFIRMED` 才进硬标签）。
   - `自然语言 nltags`：1~3 句带主语的因果与关系句（`MISSING` 词一律写进这里）。
2. **加权锁镜（NAI 法典 + `<DELIVERY_DIR>` 62 张零加权复盘定档）**：
   - 复杂或长角色段容易挤掉机位词 → 对景别和角度显式加权：**`(cowboy shot, from below:1.2)`** / **`(medium shot, three-quarter view:1.2)`**。
   - 全串 ≤3 个加权词，强度 **1.2–1.6**（Stubborn 特征可到 `1.8–2.0`），总权重加和勿超 `2.5`。
3. **跨图防单调与法典迁移**：
   - ≥3 张批内按 `character-variation.md` 轮换发色、视角与景别。
   - 抄 NovelAI 法典必改四处：`artist:`→`@`、下划线→空格、`()`→`\(\)`、`{}`/`w::`→`(词:权重)`（挂本地 4 画风 LoRA 时直接删掉法典画师名）。见 `references/novelai-codex-adaptation.md`。
4. **负向底线**：固定用 `references/negative-library.md` 现行防人机精简版（全身加脚部专项；**禁用 `awkward hands` / `cropped head` / `lowres` / `out of focus` 全量堆砌防袜子穿模**）。Turbo `CFG=1` 下负面失效，改为正面写死对立面。

## 4. 查词工具与 8G 执行路线

```powershell
$PY = "<PYTHON_EXE>"
$SKILL = "<SKILLS_DIR>\anima-prompt-artist"
& $PY "$SKILL\scripts\lookup_tag.py" --query "white hair" --query "one hand resting on own cheek tilting head"
& $PY "$SKILL\scripts\prompt_lint.py" --prompt "<待查正向>" --neg "<待查负向>"
```

- `CONFIRMED` 进硬标签；`CANDIDATE` 作候选；`MISSING` 写自然语言。
- 8G 显存：`1088×1904` / `30 步` / `CFG 4.0` / `dpmpp_2m_sde_gpu` + `simple`，一次一张，与训练互斥。
- 角色迁移选路（**不挂角色 LoRA**）：双参考用 `SnapRefSimple`；3+ 张特写且保全 4 画风 LoRA 走 **`SnapRef stitch OC路线`**（`SnapRef Advanced multi_layout=stitch`，80.7s 实测），详看 `references/snapref-migration-guide.md`。

## 5. 自检红线与交付

- 提交前过 `references/from-zero-checklist.md`（20 条）与 G9–G16 QA 九关（手足 2–4 倍核验、无多手多脚与无中生有物品）。
- 一次只改一个变量返修（构图/姿势问题先换 seed 或加支点，不盲堆负面）。
- 交付至 `<DELIVERY_DIR>\<YYMMDD>\` 并**默认生成白盒对照清单**（含参数、提示词与每批 `recipe-cards.md` 卡 id）。

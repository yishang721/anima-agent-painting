# 负面词分档表（261202 建）

> 目的：把散在 `experiment_dir\` 的 8 个 neg 文件（各自为政）归一分档 → 一条**现行默认** + 按批追加的**专项段**。
> 依据：文件内容直读 + 各批 run_log（g9/g13/g15 的出图批次）与 12-02 批内联负向。
> 口径（不可改）：**负向按「整批覆盖」** —— 批次挂上任一带水印/带字档（far / tiaoliang / omurice / 防冻液）→ 整批所有任务用「默认串 + 加强段」整串覆盖，不按主档逐组判断（见 `comfyui-fangtu-i2t2i` SKILL §7b）。

## 一、现行默认

| 用途 | 用哪个 | 说明 |
|---|---|---|
| **默认（从零出图、人物居中）** | `neg_centered_ok.txt` | 已摘掉 `centered composition`（项目负责人 12-01 令：人物默认画面中心）。12-02 批用的内联版 = 本文件再减去 `blurry face, blurry subject` 两词 |
| **从零线 · 脚入画（261204 起）** | `neg_feet.txt` | = `neg_centered_ok.txt` + 脚部专项 + `fewer digits, missing limb`。261204 项目规范「补负向串」后落盘 |
| 浅景深批（主体要实、背景要糊） | `g15_neg_dof.txt` | = 默认 + `blurry face, blurry subject`，但**仍含** `centered composition`（旧口径） |

现行默认全文（261207 并入防六指与手部畸形护盾，可直接复制）：

```
worst quality, low quality, score_1, score_2, score_3, blurry, jpeg artifacts, text, watermark, username, signature, female, bad anatomy, bad hands, extra digits, deformed face, extra fingers, fused fingers, six fingers, deformed hand, artist name, flat lighting, generic background, boring composition, lifeless expression, empty eyes, stiff pose, (text:1.3), (watermark:1.3), (signature:1.4), (artist name:1.3), (date:1.4), (timestamp:1.4), english text, logo, patreon username, web address
```

## 二、8 个文件对照（代际关系）

| 文件 | 代 | 相对默认的差异 | 用在哪 |
|---|---|---|---|
| `g_neg.txt` | 一代 | **缺** score_1/2/3、缺 flat lighting、缺无字加强段、**含** `centered composition` 之外的旧反站桩词组（standing straight / mannequin / doll joints / plastic skin / blank stare / dead eyes / open palm toward viewer / spread fingers） | G1–G6 |
| `g_neg2.txt` | 一代+ | = `g_neg.txt` + `extra arms, extra limbs, missing limbs` | G6–G8 |
| `g9_neg.txt` | 二代 | 现代基础 + 无字加强段；**含** `centered composition`；**无**反站桩旧词组 | G9–G14 基础 |
| `g13_neg_hand.txt` | 二代+手 | = `g9_neg.txt` + `extra fingers, six fingers, fused fingers, deformed hand` | 手指/手专项批 |
| `g13_neg_ce.txt` | 二代+人 | = `g9_neg.txt` + `extra hands, third hand, extra arms, floating hand` | 第三人/画外手专项 |
| `g13_neg_leg.txt` | 二代+腿 | = `g9_neg.txt` + `missing leg, missing limbs, extra limbs, fused legs` | 腿/跪姿/缺趾专项 |
| `g15_neg_dof.txt` | 三代 | = `g9_neg.txt` + `blurry face, blurry subject`（仍含 `centered composition`） | G15 浅景深批 |
| `neg_centered_ok.txt` | **现行** | = `g15_neg_dof.txt` − `centered composition` | 12-01 居中立规后的默认 |

## 三、分档（现行默认 + 专项追加）

| 段 | 追加词 | 什么时候加 |
|---|---|---|
| 手部专项（已并入默认） | `six fingers, deformed hand`（已进默认串）＋ 按需补充 `extra hands, floating hand` | 现行默认串已内置防六指与手部畸形词，双臂/持物高危再补第三人肢体专项 |
| 第三人肢体专项 | `extra hands, third hand, extra arms, floating hand` | 画外手、递东西、多人同框、抱人（手臂任务清点） |
| 腿部专项 | `missing leg, missing limbs, extra limbs, fused legs` | 跪姿、跑跳、抬腿、腿出画（膝盖写 `both legs visible`） |
| **脚部专项（261204 新增）** | `bad feet, extra toes, missing toes, fused toes, bad toes` + 通用补 `fewer digits, missing limb` | **脚入画的全身图必带**。261204 实测：补这段前 F47c 茶园赤脚脚趾畸形；补后 F49a 凉鞋全身、F49g 赤脚全身、F50a 泡脚三张脚趾全部正常 |
| 浅景深专项 | `blurry face, blurry subject` | 主体要实、背景虚化（**只加在明确要 DOF 的批**） |
| 无字加强段 | `(text:1.3), (watermark:1.3), (signature:1.4), (artist name:1.3), (date:1.4), (timestamp:1.4), english text, logo, patreon username, web address` | **只要批次挂上任一带水印/带字档 → 整批必带**（现在两条默认配方都挂防冻液 → 整批必带） |

## 四、三条冲突提示（实战踩过）

1. **`centered composition` 与「人物默认居中」互斥**：12-01 起默认用 `neg_centered_ok.txt`；只有明确要「偏离中心」构图的批，才用含 `centered composition` 的旧版。
2. **`blurry face, blurry subject` 与「糊边前景」目标相冲**：`blurry foreground` 是想要的效果（近处雨痕/前景大件），DOF 专项只在主体要实、背景要糊时加，别当默认。
3. **缺无字加强段 = 水印/日期戳回流**：12-02 全成果夹 76/76 文字面积 0%，正是因为整批统一加了加强段；旧批次（g_neg/g_neg2）没有这层。

## 五、维护规矩

- 新增专项段 → 先写进本表「三、分档」，再落成 neg 文件（文件名带用途，如 `neg_<用途>.txt`）。
- 改默认 → 改本表「一、现行默认」 + `neg_centered_ok.txt`，并在 run_log 顶部记一行。
- 负向与提示词冲突时以**提示词意图**为准：负向只压「模型常犯的病」，不压「这一张要的东西」。

# 光脚 / 耍酷 拓展词（魔导书来源）

> 与 `childlike-charm.md`（153 条主库）分开维护：主库不动，本文件只放**魔导书捞出来的补充词**。
> 词源：`tools\AI绘画提示词魔导书` 词表（环境 45 / 装饰 74 / 动作 93 / 服装 101 / 袜腿 107）。
> 判定：全部经 `scripts/lookup_tag.py` 三库（v3 2498 / 魔导书 1012 / WD14 10861）实查。
> 用法：`CONFIRMED` 进 hard_tags；`CANDIDATE` 只作候选；`MISSING` 写进自然语言，**不伪造 tag**。

## 一、光脚（脚入画 = 脚趾崩高危，先定构图再写词）

| 词 | 判定 | 用法 |
|---|---|---|
| `barefoot` | CONFIRMED（v3 + 魔导书 + WD14 316k） | 光脚基础词，必写 |
| `toes` | CONFIRMED（WD14 119k） | 配 `toes curled` / `spread toes` 写状态 |
| `soles` | CONFIRMED（WD14 83k） | 脚底朝镜头时写：`soles pressed flat on the tile` |
| `puddle` | CONFIRMED（WD14 4.8k） | 踩水：`footfalls in a puddle, water splashing up` |
| `sitting on floor` | CONFIRMED（v3 pose） | 坐地上，比蹲更好落地 |
| `climbing` | CONFIRMED（v3 pose） | 攀爬，脚有明确接触面 |
| `wet tile` | **MISSING** | 写自然语言：`rain-wet tiles under his feet` |
| `lying on floor` | **MISSING** | 写自然语言，且必须 `from the side` + 接地点锚 |

**脚趾零宽容**：要么脚占画面足够大（近景/贴地机位）并写具体动作，要么 `cowboy shot` 裁掉。**中景里一双小脚几乎必崩**（`full body` + `barefoot` 组合实测出六趾）。

## 二、耍酷（孩子气的「酷」不是成年人的酷）

| 词 | 判定 | 用法 |
|---|---|---|
| `hands in pockets` | CONFIRMED | 手藏起来＝省手部崩坏，还自带松弛感 |
| `looking back` | CONFIRMED（WD14 245k） | 回头；与 `from behind` 同时写才不会变成无脸背影 |
| `peeking` | CONFIRMED（WD14 3.2k） | 偷看：门缝/帘后/书架间，孩子气核心动作 |
| `sneakers` | CONFIRMED（v3） | 与 `barefoot` 互斥，二选一 |
| `jacket off shoulder` | **MISSING** | 写自然语言：`the jacket has slipped off one shoulder` |

## 三、写法要点

- **酷来自「不自知」**：他在做自己的事、被拍到，不是在摆姿势。写 `he does not notice the camera`，禁 `posing`。
- **一手一事**：一只手有活（抓、捏、塞、拽），另一只手可藏、可插兜、可垂着。两只手全空＝必崩。
- **对抗重力**：踮脚、单腿支撑、身体前倾、靠在门框上、被物体拉扯——重心偏一处才不站桩。
- **光只有一个入口**，且要能指认（门缝/窗/台灯/手机屏/纸灯）。第二个光源＝物理矛盾。
- **主体必须可读**：浓雾、全遮挡、纯背影（无回头）一律判负——那是「意义不明」最常见的来源。

# 人物特征轮换表（防单调 · 261203）

> **项目负责人原话（261203）**：「这次用这个 lora 出图的时候注意人物特征，改改发色和配饰，细节，太单调。」
> **落法**：**跨图轮换、单图不堆**。识别点仍然 ≤2（SKILL §身份锚）——轮换解决的是「一批图长一个样」，不是往单张图里堆特征。
> **附带收益**：防冻液（fangdongye）/ ikutsukisakito 主档自带先验（夜 + 小孩 + 安抚玩偶 + 兔子）→ **换外观 = 降先验渗出 + 破单调**，一石二鸟。
> **词表状态**：下表所有 tag 均已 `lookup_tag.py` 实查；标 ✅ = CONFIRMED 可进 hard_tags，标 MISS = 查不到，只能写自然语言。

## 一、每图的外观四件

| # | 件 | 写在哪 | 约束 |
|---|---|---|---|
| 1 | 发色 | hard_tags | 批内不重复；与发型合成**同一个**识别点 |
| 2 | 发型/发质 | hard_tags | 同上（不另算识别点） |
| 3 | 配饰 1 件 | hard_tags + 自然语言补材质 | 批内不重复；写物件 + 材质/状态 |
| 4 | 一处可数细节 | 自然语言段 | 批内不重复；能清点、能核 |

## 二、发色轮换（12 组 · 全部 CONFIRMED）

| # | tag | 中文 | 备注 |
|---|---|---|---|
| 1 | `brown hair` | 棕发 | 默认最稳 |
| 2 | `light brown hair` | 浅棕发 | |
| 3 | `blonde hair` | 金发 | |
| 4 | `black hair` | 黑发 | |
| 5 | `grey hair` | 灰发 | |
| 6 | `red hair` | 红发 | |
| 7 | `orange hair` | 橙发 | |
| 8 | `blue hair` | 蓝发 | |
| 9 | `purple hair` | 紫发 | |
| 10 | `green hair` | 绿发 | |
| 11 | `pink hair` | 粉发 | |
| 12 | `white hair` | 白发 | ⚠ 白发 + 猫耳 =「项目负责人」本人设定；**原创角色慎用**（会被读成主角本人），防冻液/iku 档也容易自发白发 |

## 三、发型轮换（10 组）

| # | tag | 中文 | 状态 |
|---|---|---|---|
| 1 | `short hair` | 短发 | ✅ |
| 2 | `bob cut` | 波波头 | ✅ |
| 3 | `messy hair` | 凌乱发 | ✅ |
| 4 | `wavy hair` | 波浪发 | ✅ |
| 5 | `curly hair` | 卷发 | ✅ |
| 6 | `ponytail` | 马尾 | ✅ |
| 7 | `twintails` | 双马尾 | ✅ |
| 8 | `hair bun` | 发髻 | ✅ |
| 9 | `short hair with long locks` | 短发长鬓角 | CAND（用前再验） |
| 10 | — | 刺猬头 | **MISS** → 写自然语言 `spiky, uneven hair` |

## 四、配饰轮换（12 件 · 全部 CONFIRMED；材质补自然语言）

| # | tag | 补写（自然语言） |
|---|---|---|
| 1 | `scarf` | a knitted scarf with one end hanging loose |
| 2 | `hair ribbon` | a faded cloth hair ribbon |
| 3 | `hairband` | a striped hairband worn on the wrist |
| 4 | `bracelet` | a beaded bracelet on his left wrist |
| 5 | `glasses` | round wire glasses pushed up on his forehead |
| 6 | `earrings` | one small hoop earring |
| 7 | `cap` | a cap worn backwards |
| 8 | `beanie` | a knitted beanie pulled low over one ear |
| 9 | `suspenders` | canvas suspenders with one clip undone |
| 10 | `choker` | a thin red cord around his neck |
| 11 | `fingerless gloves` | fingerless gloves, one half off |
| 12 | `shoulder bag` | a canvas shoulder bag hanging at his hip |

> `canvas bag` / `frayed` / `band-aid` / `spiky hair` 均 **MISS** → 这类词只能写自然语言，**不要伪造 tag**。

## 五、细节轮换（10 处 · 可数可核）

| # | 写法 | 类型 |
|---|---|---|
| 1 | the cuffs are worn white | 自然语言 |
| 2 | one button of his shirt is undone | 自然语言 |
| 3 | only one of his shoelaces is tied | 自然语言 |
| 4 | a strip of bandage wrapped around his wrist | `bandage` ✅ |
| 5 | freckles across his nose | `freckles` ✅ |
| 6 | a sweatband on his forehead | `sweatband` ✅ |
| 7 | a tissue half out of his pocket | 自然语言 |
| 8 | a leaf caught in his hair | 自然语言 |
| 9 | his collar turned up on one side only | 自然语言 |
| 10 | paint on his fingertips | 自然语言 |

## 六、怎么用

1. **一批 ≥3 张**：发色不重复、配饰不重复、细节不重复；发型可重复 1 次。
2. **写进三层提示词**：发色/发型 → hard_tags；配饰 → hard_tags + 自然语言补材质；细节 → 自然语言段。
3. **纯画风路线（角色档 @0）尤其要轮换** —— 没有角色档兜底长相，不轮换就会一批一个样。
4. **跨批锁定同一角色**（项目方设定）→ **锁定一组外观，不轮换**；本表只服务原创/从零角色。
5. **与「≤2 识别点」不冲突**：识别点管单张图的特征数量，轮换管一批图之间的差异。
6. 记录：每批的「外观四件」写进批次 run_log 顶部（和配方 id 一起），事后可查、也可复现。

## 七、QA 接口

自检清单加一条：**细节清点** —— 提示词里那处细节，图里真的在吗？数得出来吗？
（图里凭空多出细节 = 无中生有，QA 第 14 关；细节写了却没画出来 = 该条白写，换写法或放弃。）

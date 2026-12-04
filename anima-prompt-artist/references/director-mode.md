# 导演台：从零出题法（不是写词法）

> 用途：`anima-prompt-artist` §2「情境因果锁」的展开。
> 来源：2026-11-28 真跑 17 张（A/B/C 三组）+ 项目负责人 46 张参考图逐张读图归纳 + GitHub 提示词工程仓库（novelai-prompt-writer / dsh-novelai 提示词手册）。
> **证据等级**：标 `[实测]` 的是本机跑出来的；`[归纳]` 的是从参考图看出来的；`[文献]` 的是外部仓库口径。

---

## 1. 一句话

**画一张图，先想"哪一瞬"，再想"谁压在哪里"，最后才写词。**
词是给模型的坐标补偿，不是创作本身。

---

## 2. 出题五件套（缺一件就会平庸）

| # | 要素 | 反例 | 正例 |
|---|---|---|---|
| 1 | **瞬间**（过渡态，不是摆拍） | "he is standing and smiling" | "he is caught mid-step, one foot still off the ground, mouth open before the laugh lands" |
| 2 | **支点 + 重心** | "sitting on the floor" | "sits cross-legged, spine curved forward, weight on his left hip, right knee higher" |
| 3 | **手上有事** | "both hands resting" | "his right hand presses a cookie cutter into dough, his left steadies the tray edge" |
| 4 | **服饰细节**（状态，不是清单） | "white shirt, shorts" | "shirt untucked and half out of the waistband, one sock slouched at the ankle, bandaid on the knee" |
| 5 | **光位 + 机位** | "nice lighting" | "cold white light from the fridge lights his face from the left; camera at his eye level, slightly to his right" |

`[实测]` A 组五张全是"站着 + 风/跳"，画面单调；B 组改成坐跪蜷趴之后，同一套词立刻有了生活感。

---

## 3. 姿态语汇（从 46 张参考图归纳，优先用这些，别默认站着）

`[归纳]` 参考库里的比例：**坐/跪/蜷/趴占绝大多数，站姿几乎没有**。

| 类 | 具体姿态 | 配套细节 |
|---|---|---|
| **盘腿 / 抱膝** | sits cross-legged、knees drawn to chest、hugs a plush、chin on knees | 毛绒玩具、抱枕、地垫、赤脚 |
| **跪坐** | kneels sitting back on his heels、one knee up one knee down | 沙滩、榻榻米、床沿 |
| **蜷 / 侧躺** | curls up on a windowsill、lies on his side、half-buried in a blanket | 毯子、窗台、雨天 |
| **趴** | lies on his stomach propped on both elbows、one foot lifted behind | 书、手机、床单褶皱 |
| **蹲** | squats low with both feet flat、crouches on the balls of his feet、one knee down | 冰箱、巷口、路边 |
| **坐台阶 / 坐地** | sits sprawled on a step、leaning back on one hand、one leg stretched | 毛巾、水瓶、球衣 |
| **单腿平衡** | balances on one leg、shoulder against the wall | 穿袜、系鞋带、玄关 |
| **跳 / 离地** | mid-jump with both feet off the ground、coat flaring | 水花、雨衣、影子断开 |

**用词顺序建议**：`姿态 → 支点 → 重心偏向 → 四肢落点 → 头/视线`。反着写（先写手再写身体）模型会把人拼错。

---

## 4. 服饰与细节：靠"状态"制造真实感

`[归纳]` 参考图里的衣服几乎都有"使用痕迹"，这是廉价图表感与生活感的分水岭：

| 维度 | 可写的状态 |
|---|---|
| 穿法 | untucked、half unbuttoned、sleeve slipping off one shoulder、hood up、apron over a tee、towel around the neck |
| 松紧 | oversized、sleeves pushed up、waistband rolled、sock slouched at the ankle |
| 配件 | bandaid on the knee、hair clip、thin necklace、wristband、mask pushed up on the head、hood strings |
| 脏 / 湿 | flour on his nose、jam on his wrist、wet hair dripping、sand stuck to his calf、sweat highlights |
| 鞋态 | one shoe half on、shoes kicked off at the door、boots mid-air、barefoot on a wooden floor |
| 随身物 | plush toy、popsicle、can of soda、towel、school bag slipping off one shoulder、picture book |

**规矩**：一图最多 2–3 个细节，且**必须与动作咬合**（拉鞋带的手配半穿的鞋），堆无关饰品会变成模板脸。

---

## 5. 两个物体有接触时：逐肢体分配（`[实测]` 冰箱穿模事故）

事故：写 "an open refrigerator … ajar fridge door framing him … rummaging with both hands"，结果**冰箱门变成一块挡在身前的板，手从门板上沿穿出**。

**错误写法**：
- `framing him` / `framed by the door` —— 这是构图术语，模型会照字面把门立成前景平面
- `both hands rummaging` —— 没分配哪只手、碰哪里，模型就平均化，肢体落到不可能的位置

**正确写法（四件套）**：
1. **铰链在哪**：`the door is hinged on the LEFT side`
2. **往哪摆**：`swings open toward the left edge of the frame, so his body is not covered by it`
3. **每只手干什么**：`his right hand reaches inside and holds a bottle; his left hand rests flat on the outer edge of the door`
4. **身体相对位置**：`body turned three quarters to the fridge, both feet flat`

推论（同样适用于：伞、门、栏杆、被子、另一个人、桌上的器皿）：
> **凡是"物挡人 / 人穿物 / 人扶物"，必须写清：物的朝向 + 接触点 + 哪只手 + 哪一侧。**

---

## 6. 反人机姿态五条（`[实测]` + `[文献]`）

1. **不对称**：肩线与髋线不平行（`shoulders turned away from his hips`）、一肩高一肩低。
2. **重心压一侧**：`weight on his left hip / on the balls of his feet / leaning back on one hand`。
3. **过渡瞬间**：离地、正在落、手伸到一半、话没说完（`mid-jump, one foot still off the ground`）。
4. **手上有事**：握、捏、撑、扶、拨、擦 —— 空手最容易被画成摆件。
5. **受力痕迹**：衣角被吹起、袜子被拉变形、水面/沙地被压出形变、影子方向与光一致。

**负向补两条就够**（堆多了反而糊）：`stiff pose, symmetrical pose, standing straight`。

---

## 6.5 手：不要让它"展示"，要让它"做事"（`[实测]` 261128）

本机手指画崩的三种写法（都实测过）：

| 写法 | 结果 |
|---|---|
| `fingers spread` / `open palm` 朝镜头 | **必崩**：五指分叉、掌背翻转 180°（C1 冰箱那张，左手像打招呼） |
| 手放在画面边缘 | 手掌被裁掉或融化（B5 台阶那张，右手直接没了） |
| 两只手都说"伸过去"但没给接触点 | 手指糊成一团、穿过物体 |

**四条替代写法**（按安全度排序）：

1. **握住 / 捏住**：`fingers curled into a loose fist under his chin`、`pinches a candy between thumb and index finger` —— 指节自然，指甲不用画全。
2. **被物体遮住**：`his palms cradling under the kitten so his fingers are hidden by its fur`、`sleeve slipped down over one hand`。
3. **扶 / 撑**：手掌贴平面（墙、桌面、门沿），掌心朝平面、不朝镜头。
4. **干脆裁掉**：近景裁到手腕，构图比手重要。

**负向只加两条**：`open palm toward viewer, spread fingers`（堆多了反而让手更糊）。

---

## 6.6 让画面"灵动"的三条硬指标（`[归纳]` 46 张参考图 vs `[实测]` 我方 17 张）

对照参考库与我自己的图，差距不在"风格"，在这三条：

| 指标 | 参考库 | 我早期那批 | 怎么改 |
|---|---|---|---|
| **人物占比** | 裁到腰或膝，人物占 70–90% | 全身小人物 + 大片地板/台阶 | 写死 `framed from the waist up` / `from the knees up`，并加 `he fills most of the frame` |
| **接触与挤压** | 每张至少 2 处（脸压毛绒、下巴压手背、膝盖顶胸口、手抓衣角） | 肢体各自悬空 | 明写 `cheek pressed flat against one knee so the skin is squashed` 这类"变形"的接触 |
| **小物 + 痕迹** | 每张 1–2 个（毛绒、饮料、创可贴、半掉的袜子、湿发、面粉） | 无，背景空 | 每张给 2 个小物 + 1 处身体痕迹（汗、湿发、面粉、沙） |

补两条同样有效的：**色调写死两色**（`amber and navy palette`）+ **一处高光**（`a warm glint on the candy` / `a sharp highlight on the wet tile`）。参考图几乎没有"灰白平均光"。

---

## 6.7 手足、多肢与物理自洽的机制边界（`[实测]` 261128–261129 复盘）

本节记录模型能力的实测物理边界与工程解法，不设“绝对禁拍项”——要拍手、拍脚或做大动态时，按对应机制补足条件即可。

| 现象 | 实测根因 | 工程与构图解法 |
|---|---|---|
| **手部多指 / 融合** | 16 px/token 下手掌过小时，指节 token 预算不足（全身图常 < 3 token）；或提示词未给手臂连接导致“第三只手” | ① **提高像素预算**：近景伸向镜头，让手掌 ≥ 300 px（G14 `p1`/`p3`/`p2v4` 实证可数）；② **明确手部动词**：握拳、捏持、平扶比 `fingers spread` 更稳；③ **显式写双臂**：`both arms visible`；④ **手部修复 LoRA**：`06_detail\FixHands_Anima_v1 @ 0.6` 配触发词 `good hands`（`G9_a` 实证把 6 指重构为 5 指握拳；默认推荐窗 `0.5→1.0` 的 `AnimaLayerReplayPatcher` 不改变已锁定指数量）。 |
| **脚趾计数异常** | 裸足小区域多趾粘连 | ① 极低仰视做前伸大透视时，用**白袜或运动鞋**包裹脚趾（同时保留鞋底透视与体积感）；② 若必须画裸足，把脚推近前景放大像素预算，或用单侧脚背遮挡。 |
| **动作被名词化误读** | `scoops water` / `long pole` / `rectangular wooden` 等词容易把动词或材质译成独立大物体 | 动词配明确受体与简洁道具名（用 `small chalkboard eraser` 替代冗长木板描述），避开容易产生歧义悬空物的词。 |
| **物理接触与重力失衡** | 模型不解算刚体平衡，多点悬空或双道具竞争会撕裂结构 | ① 单图聚焦 1 个核心接触面或 1 个前景大道具 + 1 只简单扶靠手；② 离地或倾斜动态用单侧支撑（一脚着地或背靠支撑物）+ 衣物/发丝受风形变提供动量证据。 |
| **情绪与明暗脱节** | 逆光或暗房未写面部补光时，脸部容易发黑失去可读性 | **亮脸保底**：暗调或逆光场景显式补写正面漫射光（`soft fill light on his face`），把阴影压在环境与背景，保持面部通透。 |

## 6.8 已复现的画面事故档案（供自查对照）

- **三臂与悬空袖**：局部放大审计前未先从肩→肘→腕→手数清全图臂数。
- **手性反转 / 手指滑入物体下**：握持物未写清手指外包，或手贴在书/板下只露半截手指。
- **道具材质与形态失真**：只写 `swab` 出金属针（应写 `wooden cotton swab with a white cotton tip`）；写 `eraser on a long pole` 或 `rectangular wooden` 出大木板（应写 `small chalkboard eraser held in a fist`）。
- **物理不自洽与漂浮杂物**：锅放进冰箱、诊所飘蝴蝶/棉球、收拢雨伞站在雨里、白粉笔尘误写成擦体粘连白线。
- **批内众数坍缩**：同批反复使用同一服饰/道具/窗帘光带，导致审美疲劳与批内分数下滑。

---

## 7. 提交前自检（12 问，全过才发）

1. 这一张的"瞬间"是什么？（说不出就是摆拍）
2. 重心压在哪条腿/哪个部位？写了吗？
3. 两只手各自在干什么？有没有一只"闲着"？
4. 服饰有没有一处**状态**（不只是名称）？
5. 光从哪来、打在哪一侧？相机在什么高度？
6. 画面里有没有 ≥2 个物体接触？接触点写清了没有？
7. 有没有用到 `framing`、`centered composition` 这类会把实体平面化的构图词？
8. 正向质量词是不是 ≤4 个？（`[文献]` 专业提示词工具明确反对堆 `masterpiece/best quality` 一串）
9. 有没有任何一只手"朝镜头张开五指"或被画框切到？（见 §6.5，这是本机最高频翻车点）
10. 人物占画面够不够 70%？有没有两处"接触 + 挤压"、两个小物、一个写死的色调？

---

## 8. 与词库的分工

| 需求 | 用什么 |
|---|---|
| 查"蹲下""歪头""回头"这类标准词 | `scripts/magic_book.py --grep 蹲` / `--list 动作`（魔导书 93 条动作、92 条表情） |
| 校验词是否真实存在、是否废弃 | `scripts/lookup_tag.py`（本地词库三库比对） |
| 互动、遮挡、空间关系 | **只能写句子**，不要硬拼 tag（`[文献]`：tag 擅长静态属性，句子擅长关系） |

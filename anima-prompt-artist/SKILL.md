---
name: anima-prompt-artist
description: Anima 提示词画师，负责从零出图的构图、画风锁定、三层提示词、魔导书查词与批量反推喜欢的图。当用户要写提示词、从零画一张、定构图、锁画风、反推画风或建提示词库时使用，不用于已有源图的批量仿图。
agent_created: true
---

# Anima 提示词画师

一句话：**先把「发生了什么」变成可见的画面瞬间，再定构图，再锁画风，最后才填标签。** 提示词只负责它能负责的部分；结构、身份、完成度分别交给 LLLite、SnapRef 与抽 seed。

## 0. 边界与路由

| 情况 | 走法 |
|---|---|
| 已有源图，照着这张仿 | 转 `comfyui-fangtu-i2t2i`，不要用本技能改图 |
| 没有源图，从零画 | 本技能 |
| 只有喜欢的图，要提炼写法 | 本技能 §8 批量反推，先出提示词库，不先出图 |
| 只要查 tag / 画师 / 角色 / 预设 | 本技能 `scripts/lookup_tag.py` |
| 要训练角色/风格 LoRA | 转 `comfyui-lora-train` |

- **默认不读图。** 只有项目负责人点名「读这张 / 读这批」才读；点名只给一项就只读一项。读图结论只作候选，不作判据。
- **视觉判断不争辩。** agent 的看图结论会误判；画风像不像、构图好不好、角色像不像，一律以项目负责人为准，不用「我觉得不像」驳回。**这条只限审美与视觉判断**——破坏性操作、越界写入、安全红线仍按项目硬规矩先问再做，不在这条之内。
- **判图权在项目方。** agent 只交方案、提示词、读数、候选，不替项目负责人下「好看 / 不像 / 画风对」的结论。
- **不替项目负责人选配置。** 底模、角色档、风格档、画幅、路线都先问；可以给推荐区间，不能拍板。

### 词典适用角色（先选对词典，再写词）

本技能带的参考词典各有角色限定，**不是所有任务都推荐全部加载**。用错词典会把不属于该角色的特征塞进画面。

| 词典 | 适用角色 | 性质 |
|---|---|---|
| `references/anima-dialect.md` | 所有角色 | Anima 方言规则，写词前必对齐，通用底座 |
| `references/negative-library.md` | 所有角色 | 负向词库，通用 |
| `references/childlike-charm.md` | **仅孩子角色** | 孩子感构思素材库（非 tag 词库） |
| `references/temperament-variants.md` | **仅孩子角色** | 孩子气换皮（古风/耍酷/运动），内核不变，[待验] |
| `references/barefoot-cool-words.md` | 光脚/耍酷题材 | 魔导书补充词，按 CONFIRMED/CANDIDATE 分级 |
| `references/character-variation.md` | 需防单调的角色 | 跨图特征轮换，解决「一批图长一个样」 |

> ⚠️ **孩子感词典是特化工具，不是默认配方**。`childlike-charm.md` 与 `temperament-variants.md` 只服务「孩子角色 + 幼态气质」。做成人、动物、静物、场景时**不要加载**，否则会把幼态特征污染到画面。技能核心方法论（方言 / 构图 / QA）才通用，气质词典按角色选配。

## 0.5 这个技能能到几成（先说结论，再写词）

| 画面类型 | 纯提示词能到 | 卡在哪 |
|---|---|---|
| 单人 / 正面对称 / 静态站坐 / 纯色或简单背景 / 服装 ≤3 件 | **八九成** | 手指脚趾仍靠运气 |
| 动态 / 透视缩短 / 多配件 / 分层服装 / 具体互动（刷牙、扶水槽） | **七成** | 关系与层级，词只能近似；**上 LLLite pose 骨架可再抬一到两成**（见 `references/pose-channel.md`） |
| 手部特写 / 精细道具 / 特定画师笔触 / 多人互动 | **五成以下** | 只能靠细节档、风格档或图锁 |

**上骨架通道后（`references/pose-channel.md`）**：动态 / 透视缩短 / 大动作这三类，
把"身体姿态"交给骨架、其余仍写提示词，是本技能目前能到的最高档。

写词前先报一句：「这张能到 X 成，卡在 Y」。别先写一堆词，再让它失败。

## 1. 开工门（一次问全，别挤牙膏）

| 问 | 选项 | 说明 |
|---|---|---|
| 画什么 | 目标角色 / 原创少年 / 指定角色 / 无人场景 | 决定要不要角色档与身份锚 |
| 路线 | 纯 t2i / t2i + LLLite 结构 / i2i | 没有结构参考就别假装能锁姿势 |
| 底模 | 28L：`anima_baseV10` / `waiANIMA_v10Base10` / `miaomiaoRealskin_anima13` / `PVCStyleModelMovable_anima10`；40L：`Anima-2.9B-preview-v1` / `nyaIrisAnima_29BV30` | 层数必须与 LoRA 同层；清单以 `models\diffusion_models` 与说明牌为准 |
| 角色档 | 有 / 无（28L `yixiaoshang-anima28`；40L `yixiaoshang-anima-v3final`） | 只有 OC 或指定角色才需要；纯画风也必须在任务 JSON 里给占位档 |
| 画风 | 单一档 / F 融合 / 只写 tag | 融合走 F，纯画风才用 3.3 总权重 |
| 画幅 | 720×1280 / 768×1344 / 832×1216 / 1280×720 | 40L 禁 1024×1024 |
| 用途 | 手机壁纸 / 头像 / 横图 / 测试 | 决定主体占比与留白 |
| 读图 | 允许 / 不允许 | 默认不允许 |

选完底模与 LoRA，**先读模型旁的说明牌 `<模型>.txt`**，触发词、强度、配套底模从卡上来，不许自己编。

## 2. 情境因果锁（先有瞬间，再有词）

按这条链写，不写连续剧情：

```
发生了什么 → 角色想要/害怕什么 → 表情+肢体反应 → 环境怎么参与 → 哪个瞬间最抓眼
```

规则：

- 只选**一个**最有张力的瞬间，不写前因后果的长故事。
- 每个关键动作要有**可见后果**：雨打湿肩、风吹乱头发、手指压出凹陷、呼吸在冷空气里成白气。
- 环境事件必须影响角色、服装、头发、道具或构图层次；只写 `rain` 不算，要写雨落在哪里。
- 单人也要有内在张力：困倦、偷看、忍耐、忍住笑、刚睡醒。
- 不写世界观解释、心理长文、文学比喻。画面里看不见的，不写。

反例：`1boy, solo, standing, looking at viewer, smile, beautiful background`（没有事件，也没有后果）。

正例：`雨突然变大 → 他把荷叶举过头顶 → 肩头湿了一块 → 水珠从叶尖滴到鼻尖`。

## 2.5 动作模板与骨架法（出题前先选四槽）

**四槽**：`支点 + 下肢变式 + 两只手的活 + 1–2 个道具`，之后才写光、机位、视线。
高频取自项目方认可的仿图（261125 / 261126 / 261127）：坐凳/跪坐/坐南瓜/坐栏杆/蹲；一腿曲起或脚掌朝镜头；两手都被道具或身体压住。

- 完整模板与六组可直接套的组合：`references/pose-template.md`
- **大动作不要靠裁切，也不要只靠词**：用 `scripts/pose_sketch.py` 或 `scripts/pose_rig.py` 写关节坐标 → 渲染 OpenPose 骨架 → `anima-lllite-pose-1 @1.2`（手部关键点默认不画，避免烂手骨架带偏）。
  **从零创作时的骨架卡、三条取骨架的路、接线与坑：`references/pose-channel.md`；从任意参照图一键出卡：`scripts/pose_from_image.py`。**
- 导演向的出题法与"必崩清单"：`references/director-mode.md`

### 2.6 抽卡生产函数（"dynamic pose 抽卡"该怎么落地）

**问题**：提示词技巧写到头了，单张最高分卡在 8.5–9.0。剩下的差距**不在词表里，在"没抽到那一张"**。

**做法**（对应外部作者"靠 dynamic pose 抽卡找灵感"的实际做法）：

| 步 | 做法 |
|---|---|
| 1 | **姿势卡组**：把动态姿态做成 6–12 张骨架卡（程序化 rig / 从参照图提 / 在参数空间随机采样） |
| 2 | 每张卡配一个场景提示词（**镜头、光、环境仍由提示词负责，骨架只管身体**） |
| 3 | **每条件抽 6–8 个随机 seed**（不要定死种子），全部出图 |
| 4 | **评上尾**：报 p75 / p90，或每条件只交 1 张"最贴设计"但**必须是抽过的最好那一张** |
| 5 | **画幅也当变量**：竖 / 横 / 方都试（同一构图在不同画幅里活法不同） |
| 6 | 交付时交**一组**（同一角色/场景的 2–3 张，彼此有变化），不只交一张 |

**为什么必须成组交**：动态是**两张图之间**才成立的东西（观者脑补的"下一步"需要参照系）。
单张图可以"生动"，但**无法独自承载"动态"**。
`references/liveliness-principles.md` 里被降级的"配方稳健性（同源成对入册）"，在这个口径下应当翻案。

**什么时候不必抽**：一条件一图、预算紧、探索阶段（先探方向再抽）。


## 3. 构图蓝图（先定画面结构）

写正向之前，先定：

- **1 个主构图原型**（12 选 1）
- **0–2 个次要构图手法**
- **1 个情感钩子**（他此刻在忍什么 / 想要什么）
- **1 个视觉钩子**（观众第一眼抓住的形状、颜色或物件）

### 12 个主构图原型

**12 个主构图原型**（全表含「怎么落地 / 常见失败」见 `references/composition-library.md` §1）：
前景遮挡肖像 / 反射分割 / 俯视放射 / 低角度剪影 / 框中框 / 对角线运动线 / 偏心留白 / 极致眼部裁剪 / 小人物+情感物件 / 镜像错位 / 背影回眸 / 静物角色布局。**原型名只写进导演笔记，不进 prompt。**

**原型名是给人看的设计语言，不是 prompt 里的 tag。** 上面 12 个英文名在三个词库里都查不到（`lookup_tag.py` 实测全 MISSING），直接粘进正向等于伪造标签。写进 prompt 的必须是可查的构图词（`diagonal composition` / `from below` / `negative space` / `blurry foreground` / `framed` …）；原型名只写进导演笔记和自检。

**次要手法最多两个**：`asymmetrical composition` / `strong diagonal composition` / `circular composition` / `cropped face` / `partial silhouette` / `blurry foreground` / `split lighting` / `negative space` / `leading lines` / `shallow depth of field` / `dutch angle` / `from above` / `from below`。

### 姿势四要素（词只能做到这一层）

姿势 = **支点 + 朝向 + 重心 + 四肢落点**。四样写具体，别写 `dynamic pose` / `posing` 这类空词：

| 要素 | 写什么 | 例子 |
|---|---|---|
| 支点 | 身体压在哪 | `sitting on windowsill, elbow on the frame` |
| 朝向 | 躯干对哪、脸对哪 | `torso to the window, head turned back over the shoulder` |
| 重心 | 压在哪条腿/哪一侧 | `weight on one hip, leaning forward` |
| 四肢落点 | 每只手、每只脚在哪 | `left hand flat on the glass, right knee pulled up, toes curled` |

**写序：朝向 → 拓扑 → 落点。** 拓扑（腿怎么折、手在哪、脚朝哪）只用一句带主语的从句写，且只写一次：

- ✅ `he sits in wariza, both knees folded to his left, both feet tucked under his right hip, soles toward the camera`
- ❌ `wariza, knees up, leg hug, hugging own legs, feet together` —— 五个整体姿势名互相冲突，模型会塌成「双腿大张」的对称姿势（2026-11-27 实测 B 臂）
- ⚠️ 朝向必须与拓扑分开写：写 `shoulders turned away` 会带着整个人转过去（C 臂实测：腿折叠对了，躯干却转成侧面、脸没回正）。要正面就写 `facing the viewer, only the head turned`。

**【2026-12-01 补】写法规范以 `references/prompt-expansion.md` 为准**（源自 Krea 2 官方扩写器系统提示词，已开源）：
姿势与空间关系要用 **grounded phrasing**（关系链），不要用姿势名词；机位不要靠 `from below` 这类 tag，
要写成视点描述（`seen from the floor beside his shoe, the camera almost touching the ground`）。
**官方透视样张见 `project\docs\参考图_Krea2官方样张\`（8 张，写极端机位时当视觉锚）。**

**标签与句子的分工（实测）**：整体姿势名最多放 1 个（`wariza` / `seiza`）；拓扑与落点交给从句。混写只会互相打架，堆标签不会更准。

**姿势内部有物理互斥（2026-11-27 四臂实测，别硬凑三条）**：

| 想同时要 | 实际结果 | 取舍 |
|---|---|---|
| 正面朝观众 + 两只脚掌朝镜头 + 双腿折向一侧 | 模型只能二选一：要么对称坐姿（膝外张、脚掌外翻），要么侧身 wariza | 三者取二：**正面+双掌 → 对称坐姿**；**折向一侧 → 四分之三/侧身** |
| 姿势句里写 `shoulders turned away` | 整个人转过去，脸也回不来 | 要正面就别写转体；要侧身就明写 `from side` 并接受 |

四臂实测：A 标签基线＝对称坐姿；B 加复合姿势标签＝塌成对称大张；C 自然语言含转体＝wariza 但侧身；D 去掉转体改正面＝回正面但腿又变对称。**结论：词能锁住「二选二」，锁不住三条同时成立；三条都要，只能上结构控制。**

### 创作靠扫，复现靠锁（别用一把工具干两件事）

| 阶段 | 目标 | 手段 | 判据 |
|---|---|---|---|
| 创作（扫） | 找到喜欢的骨架 | t2i：1 姿势原语 + 1 机位 + 1 支撑物 + 1 句「对抗重力」；同组合跑 6–8 seed | 支点 / 重心 / 透视 |
| 复现（锁） | 把选中的骨架稳定重画 | 用**自己生成的**那张当 init 走 i2i（d0.60–0.65），或提 DWPose 骨架 | 骨架对位 |

- **DWPose 是复刻工具，不是创作工具**：它锁死姿势，正好用于复现，别拿它找灵感。
- 「借别人的图」只在用别人素材时成立；用自己的产出当 init 不算借。
- 创造力来自组合空间（姿势原语 × 机位 × 支撑物 ≈ 1000）与 seed 扫描，不来自把一句话写得更准。原语表见 `references/tag-library.md` §4。

**词的天花板**：四样写全也只是提高概率；同一串词换 seed，骨架就会变。**要还原姿势必须给结构**：

| 目标 | 手段 | 本机口径 |
|---|---|---|
| 还原已有姿势 | 参考图 → DWPose → LLLite pose | i2i 1.0–1.2 / t2i 1.2（`LLLite_DWPose姿态固化配方_261126.md`） |
| 还原已有线条结构 | 草图/线稿 → lineart → LLLite lineart | i2i 1.0–1.2 / t2i 1.2 |
| 整图只换画风 | i2i init | d0.60–0.65，本线主路径 |
| 从零指定姿势 | **先有姿势参考图**（项目方提供，或自己画火柴人），再走 DWPose | 不要靠堆动作词，堆不出来 |

**验收三条**：支点压住了吗、脚落地了吗、手落在写的那个东西上了吗。三条任一不对，就是姿势没还原——换 seed 只是碰运气，直接上结构控制。

### 景别、机位、光

- 景别只选一个：`close-up` / `upper body` / `cowboy shot` / `full body`。
- 机位只选一个：`from front` / `from side` / `from behind` / `from above` / `from below` / `dutch angle`。
- 光选一到两个：`backlighting` / `rim lighting` / `side lighting` / `soft lighting` / `window light` / `golden hour` / `light rays` / `neon lights` / `moonlight`。
- 构图词必须排在 `@画师` 之后、服装与背景之前。`[推断]` Anima 对靠前的词响应更强；本机没做位置对照实验，当倾向用，别当定律。
- 光写三件套（来源 + 落点 + 冷暖）；画面要有 ≥2 条向量。操作目录见 `references/liveliness-principles.md`。

### 构图测试（输出前默默过一遍）

1. 能用一句话说清这张画在发生什么吗？
2. 有前景 / 中景 / 背景的关系吗？
3. 把人涂成全黑剪影，画面还有形状吗？
4. 去掉背景，姿势和裁剪还有趣吗？
5. 如果答案是「居中站姿看着镜头」，重写。

## 4. 画风锁定（不是只写一个画师名）

**没有风格档时**写满五项，缺一项就会滑回通用动漫风；**挂了风格档时**只补 1–2 项（档已经把线条/上色定住了，五项全写等于和 LoRA 抢同一件事，还会稀释其它词）：

| 项 | 写什么 | 例子 |
|---|---|---|
| 线条 | 粗细、干净/抖动、闭合/草稿 | `clean thin lineart` / `rough sketch lines` |
| 上色 | 平涂/厚涂/水彩/渐变 | `soft cel shading` / `painterly brushwork` |
| 阴影 | 赛璐璐/软阴影/硬边/混合 | `soft cel shading` / `hard-edged shadows` |
| 表面 | 高光、材质、颗粒 | `glossy highlights` / `matte texture` / `film grain` |
| 配色 | 低饱和/高饱和/冷暖/主色 | `muted teal palette` / `warm pastel palette` |

### 本机风格档（优先用档，不优先猜画师名）

| 路线 | 权重 | 适用 | 注意 |
|---|---|---|---|
| ~~**F 融合（纯画风）**~~ **（历史，已被下行双默认取代）** | ~~fangdongye 1.4 / tiaoliang 0.7 / wool 0.7 / masterpiece 0.5，总 3.3~~ | — | 主档沿革 tiaoliang→far→brush3→fangdongye（旧门牌）→**12-02 双默认**；这行只留作历史追溯，**出图不要照抄**，现行配方见下一行与 `references\recipe-cards.md` |
| **F 融合 · 双默认配方（2026-12-02 项目负责人定）** | **① 主 iku 1.4 + 防冻液 0.8 + tiaoliang 0.8 + master 0.5**（总 3.5）／**② 主 fang 1.4 + tiaoliang 0.8 + wool 0.8 + master 0.5**（总 3.5） | 纯画风、角色档关 0；**这两条是默认推荐档位** | 档名写法：主 `stylev2_ikutsukisakito_28_final` / `stylev2_fangdongye_28_final`，辅 `stylev2_fangdongye_28_final` / `stylev4_tiaoliang_v4_final` / `wool_style_28_final`，master `02_style\anima-base-1-masterpiece-v51`@0.5。**总权重 3.5 正踩在「叠糊」门槛上**（已知：权重和 3.5 易叠糊，减到三档 2.8 后边缘锐度全升）——这是项目负责人定的摸索档位，糊属预期，非故障。⚠️ 配方① 的 iku 档自身验收三连败（成立性 0/12、重仿 0/20、三联 0/5）、强度未标定（起点 0.7），当主档 1.4 属未标定即上量。**代码默认值 = 配方②**（`experiments.py` 的 STYLE 经 `recipes.py` 读卡，改配方只改 `recipes.py`；逐批追溯见 `references\recipe-cards.md`） |
| brush3 单档 | 纯画风 1.3；带角色 0.5 时最高 1.6 | 最爱的阶段、厚涂+强高光 | 超过 1.6 会被自带黑发画法盖角色 |
| brush4 / far / wool 单档 | 1.3 起 | 单画风 | 读卡确认当前默认 |
| omurice / TaiyoKun | 1.2 起 | 炸黑轮 / TaiyoKun | 读卡确认触发词与强度 |

> **「主档是谁」决定画风归属**（261127c 项目方判定）：换主档后画风明显偏向主档画师的画法，pixel_diff 只测整体差异、**测不出画风归属**。
> 2026-12-02 定：**主档优先 ikutsukisakito（新训、平涂感强）与 fangdongye（防冻液）**，两档轮换出图做对照。
> ⚠️ fangdongye（防冻液）训练集**原作带水印偏多** → 该档出图必须用**加强无字负向**（见 `comfyui-fangtu-i2t2i` SKILL §7b「按档分派」表）。

> 本机换 OC 固定路线是角色 0.5 + brush3 1.6（总 2.1），这是已定档特例；常规角色+风格仍按 ≤2.0。
> 表里只是常用项，完整清单以 `models\loras` 根目录与 `02_style\` 为准（`stylev2_min_28_final`、`stylev2_min_final` 等未列）。

**角色 + 风格叠加总权重 ≤2.0**：角色 0.5–0.85，风格 ≤1.3。不要把 F 的 3.3 套到角色图上。

### 画师 tag 规则

- Anima 认 `@画师 名`，不带 `@` 效果极弱；一张非融合图只放 1 个 `@画师`。
- 底模**认识**这个画师才有效；不认识的名字加权也无效。先查 WD14 artist 分类，再决定。
- 本机风格档已经是画风的蒸馏，**优先用档**；只有项目负责人点名某画师、且底模认识时才用 `@`。
- 画师融合**未在本机验证**，默认不做。旧写法「2–4 个不带 `@`」与上一条「不带 `@` 效果极弱」自相矛盾，已作废；项目负责人要试就做 2 个画师的最小对照（都带 `@`，主 1.0 / 辅 0.3），记 `run_log` 再由项目方判定。

### 样例观察（43 张，只作方向，不封顶）

- 主体：少年 / 正太感，猫耳或兽耳，白发/银发/棕发，黄绿眼或蓝眼，幼态脸。
- 场景：卧室与床、浴室与泳池、夏日海边、门廊与走廊、森林、厨房餐桌。
- 构图：床面俯视、蹲坐、跪坐、靠墙、手持道具、POV 手部接触、动态武器/玩具。
- 服装：oversized 卫衣/T恤、背带裤、水手领、短裤、白袜、雨衣、围裙。
- 光：晨光窗光、暖色室内、逆光、雨/水汽、霓虹。
- 风格：软厚涂与赛璐璐混合、清亮高光、粉彩；brush3 偏低饱和电影感；TaiyoKun 偏漫画分镜/故事书。

这些只是当前样本的统计，不是全集；新图可以偏离，以项目负责人当次指令为准。骨架来自官方文档、v3 词库与本机实验；43 张只补「项目方偏好」这一层，不替代文档。

## 5. 三层提示词（hard / soft / nl）

组装顺序固定：

```
hard_tags（质量/元数据/年份/安全 → 人数 → 角色 → 系列 → @画师 → 已确认外观/服装/道具）
→ soft_phrases（短视觉短语）
→ nltags_block（1–3 句自然语言）
```

| 层 | 放什么 | 规则 |
|---|---|---|
| `hard_tags` | 经 `lookup_tag.py` 确认的离散 tag、固定控制词 | 不加完整句子；查不到的不硬编 |
| `soft_phrases` | 动作/情绪/环境短短语、画风倾向 | 不查词库，不当硬锚；必须服务情境 |
| `nltags_block` | 空间、动作归属、接触、视线、遮挡、光源、景深、色彩、因果后果 | 不写离散 tag 列表；不写世界观解释 |

**同一语义只放一处。** 硬标签能确认就进 hard；不能确认但能增强画面就进 soft；需要语法结构连接才进 nl。

### 身份锚（比构图更值钱）

一个角色只留 **≤2 个识别点**：发型/发色 + 一个标志物（兽耳 / 光环 / 瞳色）。写法是「角色名 + 系列名 + 发/瞳/标志物」，不写完整外貌清单——清单越长，模型越往平均值走。

纯 t2i 画原创角色的身份稳定性**未解决**，只有三条路：

| 路 | 需要 | 代价 |
|---|---|---|
| 训练角色 LoRA | 20–80 张同角色图 | 有训练成本，最稳 |
| SnapRef char + i2i | 一张脸特写参考图 | 走 i2i，不吃纯 t2i |
| 只靠提示词 | 无 | 每张都浮动，只能算「同一类型的角色」 |

### 人物特征轮换（防单调 · 261203 项目规范）

> 原话：「这次用这个 lora 出图的时候注意人物特征，改改发色和配饰，细节，太单调。」

- **跨图轮换、单图不堆**：识别点仍 ≤2（见上），轮换解决的是「一批图长一个样」。
- **每图四件外观**：发色 + 发型（同一个识别点）｜配饰 1 件（物件 + 材质）｜一处可数细节。
- **一批 ≥3 张**：发色不重复、配饰不重复、细节不重复；发型可重复 1 次。
- **纯画风路线（角色档 @0）尤其要轮换** —— 没有角色档兜底长相。
- **换外观 = 降先验渗出**：防冻液 / ikutsukisakito 主档自带先验（夜+小孩+安抚玩偶+兔子），发色配饰一变，先验入口也变。
- **跨批锁定同一角色**（项目方设定）→ 锁定一组外观，不轮换；本条只服务原创/从零角色。
- 轮换表（发色 12 / 发型 10 / 配饰 12 / 细节 10，词均已 lookup_tag 实查）见 `references/character-variation.md`。

### 提示词权重（不是 LoRA 权重）

LoRA 强度见 §4，两者不要混算：提示词的加权词总和按下面口径，LoRA 的总权重按 §4。

- Anima 比 SDXL 吃重：官方说 `(chibi:2)` 可用；本机生产口径 **1.2–1.6** 更稳。
- 一条串里加权词 ≤3 个；总和 >2.5 本机实测容易糊。
- 先靠顺序和具体词，不靠堆权重。想弱化写 `(word:0.8)`，比塞负面安全。

### 自然语言

- 至少 2 句，2–4 句最好；纯 tag 也能跑，但情绪、动作归属、空间关系靠句子。
- 英文；角色名和作品名按正常英文大写。
- **一句关系句 > 十个形容词**：写「谁的手压在哪、光只照到哪只眼、雨从哪个方向打来」。
- 不写 `she is very beautiful and the image has amazing details` 这类空话。

### 负向

基础串：

```
worst quality, low quality, score_1, score_2, score_3, artist name,
lowres, jpeg artifacts, blurry, bad anatomy, bad hands, extra fingers,
missing fingers, deformed face, text, watermark, logo, signature,
flat lighting, centered composition, boring composition,
lifeless expression, empty eyes, stiff pose
```

- 反人机六词：`stiff pose` / `awkward hands` / `lifeless expression` / `empty eyes` / `centered composition` / `boring composition`。本机默认用**去掉 `awkward hands` 的精简版**；全量版会引发袜子穿模、耳朵异形。
- 按风险追加：手部特写加 `fused fingers`；全身加 `extra limbs, missing limbs`；多人加 `merged bodies, cloned face`；浅景深时把全局 `blurry` 换成 `blurry face, blurry subject`。
- 负面治不了「刻板」和「空姿势」；那要靠正向写具体，不靠往负面堆词。
- `artist name` 是官方负向，用来压签名/名字，不是压画风；如果实测画风被压掉，再单独拿掉这一项。

> 走 `comfyui-fangtu-i2t2i` 的 `run_fangtu.py` 时，`DEFAULT_NEG` 已含质量/解剖/反人机精简版；任务 JSON 的 `negative` 只写本次追加项，不要把整串再贴一遍。

### 完整示例（雨中荷叶）

**构图蓝图**：主 `diagonal motion line`，次 `blurry foreground` + `from below`；情感钩子「突然下雨的惊喜」；视觉钩子「叶尖那滴水」。

**风格锁定**：`clean thin lineart` + `soft cel shading` + `glossy wet highlights` + `cool teal-green palette`；本机风格档 F 融合，角色档关 0。

**正向（组装后）**：

```
masterpiece, best quality, score_7, safe, newest, 1boy, solo, original,
from below, diagonal composition, full body, cool teal-green palette,
short black hair, green eyes, loose white shirt, dark shorts, barefoot,
large leaf, rain, water drops, wet clothes,
holding a giant lotus leaf over his head, leaning into the downpour,
delighted surprise, rain streaming off the leaf edge, wet hair sticking to his forehead,
soft cel shading, clean lineart, glossy wet highlights.
A sudden summer downpour darkens the garden. He ducks under a giant lotus leaf,
one hand gripping the stem, the other stretched out to catch the rain.
Water beads roll off the leaf and splash on his nose, while the wet leaves
around him blur into dark green shapes.
```

**负向**：上面基础串。

**导演笔记**：撑住画面的是荷叶的大剪影、斜切的雨线、鼻尖那一滴水；不是「雨中的少年」这个主题本身。

## 6. 查词与方言

```powershell
$PY = "<DRAW_ROOT>\sd-webui-aki\anima-stack\lora-scripts-v1.12.0\venv\Scripts\python.exe"
$SKILL = "<SKILLS_DIR>\anima-prompt-artist"

& $PY "$SKILL\scripts\lookup_tag.py" --query "white hair" --query "cat ears"
& $PY "$SKILL\scripts\lookup_tag.py" --character "阿米娅"
& $PY "$SKILL\scripts\lookup_tag.py" --preset "雨"
```

数据源：

- **提示词生成器 v3**：30 类、约 2500 条中英标签、507 角色、26 预设。分类含构图/镜头/光影/姿势/表情/服装/场景/道具/负面。
- **魔导书**：1013 条中英标签，动作 93 / 服装 101 / 装饰 74 / 风格 59。
- **WD14 eva02-v3**：10,861 条带频次，是 Danbooru 词表标注器，用来核对「这是不是公认的 Danbooru 概念」和画师分类。⚠️ 它**不是**底模词表：Anima 的文本编码器是 Qwen3（开放词表），查不到只说明它不是公认 tag，不说明底模看不懂。

> 中文释义以 v3 为准；魔导书的中文有时是简写（如 `white hair` 只写「白色」）。

判定：

- `CONFIRMED` 才能进 `hard_tags`。
- `CANDIDATE` 只作候选，不整批塞进 prompt。
- `MISSING` 写进 `nltags_block`，不伪造 Danbooru tag。

方言坑：

- v3 是多模型词库：`score_8_up` → Anima 写 `score_8`；`year_2025` → `year 2025`；下划线 → 空格（`score_*` 除外）。
- `rating_safe` → `safe`；`source_anime` 这类 Pony 专用词不往 Anima 搬。
- 角色 tag 里的括号要转义：`artoria pendragon \(fate\)`，不转义会被当权重。

## 7. 执行路线（8G 显存）

| 路线 | 做法 | 何时用 |
|---|---|---|
| 纯 t2i | 30 步 / CFG 4.0–4.5 / `dpmpp_2m_sde_gpu` + `simple` / `1088×1904`（或 768×1344 等桶） | 没有结构参考，从零构思出图 |
| t2i + LLLite lineart | 线稿预处理 + LLLite lineart 1.2 | 有草图/线稿，想锁结构 |
| t2i + LLLite DWPose | DWPose 1024 + LLLite pose 1.0–1.2 | 有姿势参考，想锁姿势 |
| i2i | denoise 0.65 起步 | 已有源图，但这是仿图技能的地盘 |
| 角色身份 | SnapRef char + i2i，不走 t2i | OC 迁移，按 `comfyui-fangtu-i2t2i` §7i |

> LLLite 不走主 runner；按 `LLLite线稿固化配方_261126.md` / `LLLite_DWPose姿态固化配方_261126.md` 的专项脚本/工作流跑。纯 t2i/i2i 才走 `run_fangtu.py`。
> 纯 t2i 画 OC 的身份稳定性未解决：要么 SnapRef char + i2i（需要参考图），要么训练联合 LoRA；不要承诺「只靠提示词就能稳定画 OC」。

- 画幅只用本机桶或已验证生产尺寸：`1088×1904`（G9–G14 创作主用）/ `720×1280` / `768×1344` / `832×1216` / `1280×720`；40L 禁 1024×1024。
- 串行：一次只提交一张，8G 卡并行会卡死。
- 出图：构思批次走 `experiment_dir\g14_run.py` / `g9_run.py`（已内置完整 `DEFAULT_NEG_FULL` 与 `dpmpp_2m_sde_gpu`）；常规工作流走 `comfyui-fangtu-i2t2i` 的 runner。
- `run_fangtu.py` 的 `base_model` 与 `character_lora` **都是必填**：纯画风没有角色档，也要给一个占位档并写 `"character_strength": 0`，否则 rc=5 拒跑。
- LoRA 名按 ComfyUI 列表口径写：**子目录用反斜杠**（`01_character\yixiaoshang-anima28.safetensors`、`02_style\anima-base-1-masterpiece-v51.safetensors`），正斜杠会 `HTTP 400 value_not_in_list`（2026-11-27 实测踩到）。
- 开跑前跑 `preflight.py --base <底模> --lora <角色档> [--style <档名>]`：配置门、层数配对、8188、队列、显存一次看完。
- **种子默认随机**（§10.1：不要定死同一个 seed）；仅做单变量对照（A/B）时锁定同 seed 保证公平比较，本地多 seed 做稳定性检查后，只选最贴合设计的一张进问卷。
- 提交前把底模 / 角色档 / 风格档 / 画幅 / seed / 提示词摊给项目负责人点头；默认不等于免确认。

## 8. 批量反推喜欢的图（先出库，不先出图）

目标：把「喜欢」拆成可复用的提示词库与模板，不是把每张图重画一遍。

### 两条硬规矩

- **打标源必须是原始素材图。** 不许拿本线出过的仿图/成品图当源：模型的画风痕迹会被写回提示词，越反推越像自己。
- **读 tags 的作用域**：只有反推任务允许读 `*.tags.txt`（这是任务本体）；仿图线、训练线的 `.txt` / `.hi.txt` 仍按项目硬禁不读。

### 流程

1. **建工作区**：`<过程区>\反推_<YYMMDD>\`，原图只读复制，MD5 去重。
2. **WD14 打标**：命令与两遍阈值（0.25 / 0.40）见 `references/reverse-prompt.md` §2；标签一律由脚本机械过滤，不人工复验。

3. **补渲染维度**（WD14 没有光影/笔触这一维）：

```powershell
& $PY "$SKILL\..\comfyui-fangtu-i2t2i\scripts\render_metrics.py" --kv "$WORK\render\<名>.txt" --emit "<图>"
```

4. **归一化**：小写、下划线转空格、`score_8_up` 类降级、水印/日期/画师名丢弃、同义合并。
5. **聚类**：按「主体 / 景别 / 场景容器 / 光影 / 画风倾向」五轴分组；每组至少 3 张才配叫模式。
6. **写库**：每张图输出 `hard_tags | soft_phrases | nltags_block` 三栏，再提炼 5–10 个模板。
7. **验收**：先拿 2–3 个模板各出一张，项目方判定；判过再扩。**反推阶段不批量出图。**

### 单图反推闭环（2026-11-27 实测基线）

反推不算完，要跑一张 t2i 读回来，否则只是文字游戏：

1. 三层词 → `prompt_lint --strict` → t2i 同桶、同 seed、同风格档。
2. 读 `pixel_diff` / `ssim`（`comfyui-fangtu-i2t2i\scripts\compare_similarity.py`），拿 i2i 当参照：同图 i2i d0.65 约 48–52 / 0.55；同图 t2i 反推约 63 / 0.52。**t2i 高出 10–15 是结构重建的正常代价，不是反推失败。**
3. 差异归因（实测四条）：

| 差异 | 原因 | 写法修正 |
|---|---|---|
| 姿势只对一半（一只膝抬起，另一条腿放下） | `knee up` 只锁单侧 | 双腿都要收：`crossed legs` / `indian style` + NL 写「both feet toward the viewer」 |
| 大道具缩小 | 标签只保证「存在」，不给体积 | NL 写「占画面下三分之一，人物坐在上面承重」 |
| 小配角丢失 | 单标签不稳 | 标签 + 空间句双写（「behind his left shoulder」）；双写后本次保住 |
| 服装层次退化（外套变内衬） | 颜色词没绑单品 | 写整词 `blue hooded jacket` + NL「open over the shirt」 |

4. **t2i 复现上限**：对得上主体、服装单品、道具存在性、背景类型；对不上精确姿势、道具体积、服饰层次。别拿 t2i 读数当反推质量判据。

### 模板格式

```
模板名：雨窗半身
适用：单人、情绪、竖幅
构图：frame within frame + blurry foreground
硬标签：1boy, solo, original, short black hair, ..., rain, window, upper body
软短语：forehead against rain-streaked glass, quiet longing, cool palette
自然语言：He rests his forehead on the window while rain draws lines between him and the city.
负向：基础串 + blurry face
```

### 判读纪律

- 图像读数（pixel_diff / SSIM / 饱和度）只作粗筛，不测构图，也不测画风。
- agent 不替项目负责人挑「哪张最好」。
- 反推出的画师名只能当候选；底模不认识就删，改用风格语法。

## 9. 自检（提交前跑）

```powershell
& $PY "$SKILL\scripts\prompt_lint.py" --positive "<正向>" --negative "<负向>" --strict
```

> 不带 `--strict` 时退出码恒为 0，有 ERROR 也算"通过"——那是假门，别用。

> `$PY` / `$SKILL` 同 §6 或 §8；换会话先重设。

人工再过 12 项：

- [ ] 有没有一个**支点**（椅子/墙/床/地面），还是悬空站着？
- [ ] 手有没有落点或道具？
- [ ] 表情是具体状态，还是只有 `smile`？
- [ ] 视线有方向，还是默认盯镜头？
- [ ] 头发有没有流向或遮挡关系？
- [ ] 服装是「版型+材质+结构+配饰」四件套，还是成套专名？
- [ ] 识别点 ≤2 个？
- [ ] 外观四件写全了吗（发色 / 发型 / 配饰 / 一处可数细节）？这一批和上一批的发色、配饰重复了吗？
- [ ] **元素预算过了吗**：把画面里所有看得见的物件列一遍——1 场所证据 + 1 遮挡 + 1 道具 + ≤1 配饰 + 1 细节，**超过 4 件就砍**；细节必须是道具的痕迹，不是新物。
- [ ] 构图词在服装和背景之前？
- [ ] `@画师` ≤1 个（非融合），且底模认识？
- [ ] 加权词 ≤3 个，总和 ≤2.5？
- [ ] 负向含质量、解剖、反人机精简版？
- [ ] 把角色涂黑，画面还有形状吗？

> **出题层自查另见 `references/from-zero-checklist.md`（261204 新建，二十条）**：上面 12 项是词面自检，那二十条查出题——动机可指认 / 支撑物写死 / 动作×景别不冲突 / 顶点帧写死 / 脚手正面写状态（⛔ 不靠裁脚、握拳、挡手规避）/ 光源入口可指认 / 服饰与场景同语境 / 道具不写图案 / 批内去重 / 骨架手腕不汇聚同一点。**提交前两边都要过，每格要能指回提示词原文。**
> 依据：261204 出图 62 张只进 12 张，根因在出题层，不在配方、不在底模。

**冲突检查**：

| 冲突 | 处理 |
|---|---|
| `full body` + `close-up` | 二选一 |
| `from behind` + `looking at viewer` | 改成 `looking back` |
| 正面光 + 强逆光 | 二选一，或写 `split lighting` |
| 角色档 1.0 + 风格档 1.3 + F 3.3 | 总权重超 2.0，砍风格或关角色 | 角色+风格叠 F 配方（3.5）时角色档必须关 0 |
| 画师 tag + 风格 LoRA 同风格 | 优先 LoRA，画师 tag 删或降到 1.1 |
| 负向 `text` + 正向要出字 | 拿掉负向 `text`，或改用后期加字 |

## 10. 对抗性审查（这套方法不解决什么）

| 说法 | 事实 | 替代 |
|---|---|---|
| 「提示词能锁姿势」 | 词只是概率提示，t2i 默认站桩 | LLLite lineart / DWPose |
| 「@画师 一定有效」 | 底模不认识就是空词 | 本机风格档 / 风格语法 |
| 「tag 越多越好」 | 有 tag dropout，过多会互相稀释 | 只留改变画面的 15–40 个 |
| 「负面能修手」 | 负面是提醒，不是命令 | **首选构图把持物手推近放大（≥300px）**；若仍出多指，挂 `06_detail\FixHands_Anima_v1 @ 0.6` + 触发词 `good hands`（`G9_a` 实证消 6 指），或用局部裁切重绘（SAM3 + inpaint-v2）；`AnimaLayerReplayPatcher` 默认 `0.5→1.0` 不改指数量 |
| 「画质词出约稿感」 | 质量词只抬底质，不产生构图 | 情境、构图、光、材质、风格一致 |
| 「VLM 读图是真相」 | 视觉模型会误判折扇为刀、正常构图为崩坏 | 只作候选，项目方判定 |
| 「这 43 张就是全部喜好」 | 只是样例，不是数据集 | 继续收集，按五轴聚类 |
| 「Anima 像 SDXL」 | 没有 CLIP，没有 77 token 截断；`(词:权重)` 经 `t5xxl_weights` 生效而 Qwen3 端恒 1.0 | 按 Anima 方言写，克制加权 |
| 「权重越高越像」 | 总分 >2.5 本机实测糊 | 单变量、1.2–1.6、≤3 个加权 |
| 「i2i 能补身份」 | 低 denoise 加不回角色 | SnapRef char + i2i |
| 「二刷能补光影」 | 底图锁死明暗，d0.30–0.35 光词失效 | 第一遍提示词写光，或重出 |
| 「融合 3.3 能带角色」 | 3.3 只在纯画风、角色关 0 时成立 | 角色+风格 ≤2.0 |
| 「提示词写细了姿势就到位」 | 词只是概率提示，三条姿势要素同时成立时必然塌掉二条 `[实测]` | 上 LLLite pose 骨架通道（`references/pose-channel.md`） |
| 「金标准满意集就是我们的目标分布」 | 满意集 135 格里**没有一张纯从零创作**（31 张外部原作 + 104 张以其为锚的仿图），而 G1–G15 全是从零创作 `[实测]` | 先分清"靶子"与"枪"；要么把靶子换成从零创作子集，要么承认仿图与从零是两条产线 |
| 「每条件出 2–3 张挑一张就行」 | 满意集是人工从大量生成里挑的**上尾**，2–3 张估的是均值，系统性低估所有技巧 | 抽卡预算提到 6–8，报 p75/p90（§2.6） |
| 「把满意的原图和新产出放一起比就知道差距」 | 标尺会随参照物漂移，没测过 | **混排盲测**：满意集原图 + 新产出匿名混排打分，看原图在当前标尺下拿几分（§13.4） |
| 「负向堆词就能压掉平庸构图」 | 负面是提醒不是命令；压"典型解"更精准的是**正向负权重** | `(centered composition:0.8)` 之类负权重压典型解词 —— `[推断]` 未验，Anima 的 `(词:权重)` 生效但"克制使用"，先单测 |

**证据分级**：`[实测]` 本机跑过；`[文献]` 官方/作者卡；`[推断]` 有依据未验；`[样例]` 只看图得出的方向。写进交付时标清楚，别把推断说成实测。

### 出图之后的返修顺序（一次只动一个变量）

**先分清两种「崩」**：源图本来就那样（拇指被膝盖挡住、画师省略），照仿不算崩，降 denoise 只会更像源图；只有**生成侧新增**的缺陷才走下面的阶梯。判据：源图同一位置是什么样。

| 症状 | 先做 | 避开的误区 |
|---|---|---|
| 手脚崩 / 多肢（生成侧新增） | 把手推近前景（≥300px）+ 明确握/扶；需要时挂 `FixHands_Anima_v1 @ 0.6 + good hands`；i2i 降 denoise 到 0.60 或换随机 seed | 升 denoise（让模型自由重画更易多指）；盲指望 `AnimaLayerReplayPatcher(0.5→1.0)` 改手指数量 |
| 手脚「少指」但源图是遮挡 | 判定为源图继承，如实交付并报告项目方 | 降 denoise（会更贴源图，缺陷照留）；擅自改词补指 |
| 构图平 / 站桩 | 重写情境与构图，上 LLLite lineart / DWPose | 堆 `dynamic pose` 这类空词 |
| 画风滑走 | 风格档加到 ≤1.6；删掉冲突的画师 tag | 角色档和风格档一起加 |
| 角色不像 | SnapRef char + i2i（脸特写 1.0 / 全身 0.4）或换角色 LoRA | 往正向堆外貌词 |
| 有水印 / 文字 | 加强无字负面：`(text:1.3), (watermark:1.3), (signature:1.4)` | 指望 `low quality` 压掉 |

**细节档不改结构**（2026-11-27 两源 × 4 臂实测）：`AddMicroDetails_Anima_v1`（0.4 / 0.6）、`anima_context_detailer_base10`（0.5）、`anima-highres-aesthetic-boost`（0.5）挂上去后，手指数与脚趾数完全不变，只有高频能量 +2%~19%（肉眼看不出）。**手崩别指望细节档**，它只提纹理与锐度。

## 11. 交付与落盘

一次从零出图的交付物，缺一不算交付：

| 文件 | 内容 |
|---|---|
| `<过程区>\提示词_<YYMMDD>\<slug>.md` | 情境一句话 / 构图蓝图 / 风格五项 / 三层提示词 / 负向 / 参数 / 导演笔记 |
| `<过程区>\提示词_<YYMMDD>\<slug>.task.json` | runner 直接可吃；字段见 `run_fangtu.py` 头注释（`prompt` / `base_model` / `character_lora` / `loras` / `width` / `height` / `seed` / `out_path`） |
| `run_log.md` | 参数、seed、读数、项目方判定图结论 |

只留在对话里的提示词等于没交付：换会话就丢。

### 11.1 成品清单：白盒化（**每批必须生成，默认动作**）

成品进 `output\<批>\` 之后，**立刻**跑：

```bash
python scripts/make_ledger.py "<DRAW_ROOT>/sd-webui-aki/output/<批>" --params
```

| 产物 | 内容 |
|---|---|
| `从零创作成品清单_<批>.txt` 的 `[参数补全]` 段 | 每张一条：意象/动作/批号/文件名seed/文件大小 + **模型 / TE / VAE / 画幅 / 采样位移 / 采样(seed·steps·cfg·sampler·scheduler·denoise) / LoRA 各档@强度·总权重 / 其它非标准节点 / POS / NEG** |
| `从零_workflows_<批>.json` | 每张的**原始 ComfyUI workflow 全文**，可直接复现或重新提交 |

规矩：

- **参数一律从 PNG 内嵌 workflow 解析，禁止手填**——手填会漂、会漏、会和实际不符。
- `--params` 只重建 `[参数补全]` 段，**保留项目负责人手写的分组备注**；`--rewrite` 会丢备注，只在清单损坏时用。
- 出现「无内嵌 workflow」的图要当场报出（多半是 JPG 或经过二次处理），不许静默跳过。
- 「其它」行专收非标准节点（ModelSampling、FreeU、条件注入等）：**凡是带参数的节点都要出现**，这是「黑盒变白盒」的验收线。

> 已知事实（别再来回猜）：261129/261130/261201 三批的底模是 **`waiANIMA_v10Base10`**，不是 `anima_baseV10`。

## 12. 文件与来源

| 文件 | 用途 |
|---|---|
| `references/anima-dialect.md` | Anima 官方语法、本机参数、层数匹配与手部补丁实测 |
| `references/composition-library.md` | 12 构图原型、景别/光、风格语法、样例观察 |
| `references/tag-library.md` | 动作五层、服饰四件套、光影/材质/氛围词表 |
| `references/reverse-prompt.md` | 批量反推流程、命令、模板、判读纪律 |
| `references/liveliness-principles.md` | 画面为什么活/舒服：十个感知量 → 十二条画面操作 → 两套配方（光驱动 / 向量驱动）→ 2×2 实验判读 |
| `references/concept-pipeline.md` | 构思流程 v2：12 字段构思单（人/场所/道具三件/第三方/动作进行中/视线分工/单色+撞色/飘散物/形状机位/记忆点/构图收口/材质）→ 三层提示词 → QA → 台账 |
| `references/pose-channel.md` | **姿态通道**：动态三载体分工、三条取骨架的路、骨架卡规格、接线与坑、G16 读数 |
| `references/prompt-expansion.md` | **提示词扩写规则**（源自 Krea 2 官方扩写器系统提示词，已开源）：grounded phrasing 写法、视点描述、忠实不堆元素、8 张官方透视样张用法 |
| `references/childlike-charm.md` | **孩子感气质库**：项目负责人 100 条全量 + 外部取经 53 条，五层结构（身体质感/习惯小动作/高价值瞬间/物件服饰/心性→可见后果）＋三大心性画面词典 |
| `references/barefoot-cool-words.md` | **光脚 / 耍酷拓展词**（魔导书来源，全部 lookup_tag 实查）：CONFIRMED 进 hard_tags、MISSING 写自然语言；含「脚趾零宽容」与「酷来自不自知」两条写法要点 |
| `references/from-zero-ledger.md` | **从零创作批次台账**：G16→261204 各批张数/配方/通过率 + 261204 夜六张差图根因 + 可复用配方 + 待办。**接手前必读，防重复踩已否定过的路** |
| `references/prompt-frequency.md` | **提示词使用频次（从零线成品口径）**：171 条成品提示词的词频统计——行为与机位同质、光描述薄弱（171 条里 122 条没写光）、意象成品口径。`boy` 与 `blush` 是基准项不计同质。**动笔前必看，防同质** |
| `references/scene-ledger.md` | **意象使用台账**：历史用过的场景按频次分红/黄/绿三档 + 从未出现的候选池 + 重算命令。**出图前必查，防止重复意象**（项目负责人多次点名「一直在重复」） |
| `references/verdict-log.md` | **判词库**：项目方判定词原文 → 归因 → 已固化规则；反复模式排行与规则未覆盖缺口。出问题先查这里，别重复踩 |
| `references/recipe-cards.md` | **配方配置卡**：F 融合双默认配方（2026-12-02 项目负责人定）、历史配方卡与生效批次、「改配方只改 `recipes.py`」的规矩 |
| `references/temperament-variants.md` | **气质变体库**：孩子感换皮（古风/耍酷/运动/打工）——每种气质的服饰/姿态/道具、进行时动作、可见后果、内核接口与跑偏修法；换皮不换内核（待验） |
| `references/negative-library.md` | **负面词分档表**：8 个 neg 文件的代际关系、现行默认（`neg_centered_ok.txt`）、按批追加的手/第三人/腿/DOF 专项段、无字加强段的整批覆盖口径；**261204 新增脚部专项 `neg_feet.txt`（脚入画全身图必带）** |
| `references/magic-book-words.md` | **魔导书可用词表**（261204 新建）：魔导书 1025 条按孩子气五层重组，从零线可用约 600 条；**含不可用清单**（R18 全类目、`身体` 全类目、各类性化条目）。查不到词时先看这里 |
| `references/from-zero-checklist.md` | **从零出题自查二十条**（261204 新建）：动机可指认 / 支撑物写死 / 动作×景别 / 顶点帧写死 / 脚手正面写状态⛔规避 / 光源入口 / 服饰同语境 / 道具不写图案 / 批内去重 / 骨架手腕不汇聚。**每张提交前逐条过，每格要能指回原文** |
| `references/character-variation.md` | **人物特征轮换表**：发色 12 / 发型 10 / 配饰 12 / 细节 10（词均已实查，MISS 的只写自然语言）；跨图轮换防单调 + 降主档先验渗出 |
| `scripts/pose_from_image.py` | 从任意含真人的图一键出同画幅 LLLite pose 骨架卡（DWPose → 等比映射 → draw_poses） |
| `scripts/pose_rig.py` | 程序化动作线骨架（贝塞尔脊线 / 反向肩髋 / 固定肢长 / 重心偏移），3 预设 + 自定义 JSON |
| `scripts/pose_lottery.py` | **姿态抽卡**：在动作线参数空间随机采样（强制两臂不对称 / 脊线横移 / 有出框肢），批量出骨架卡 |
| `scripts/lookup_tag.py` | 查 v3 / 魔导书 / WD14，给 Anima 方言建议 |
| `scripts/prompt_lint.py` | 查下划线、空词、权重、重复、负向缺口 |

来源：官方模型卡 `huggingface.co/circlestone-labs/Anima`、`docs.comfy.org/tutorials/image/anima/anima`、`api.civitai.com/ecosystems/anima`、Mage Anima Prompting Guide；GitHub `ShiroEirin/comfyui-good-anima`（情境因果→三层 prompt）、`GUntilB/Anima-Prompt-Generator`（词典校验+固定组序）；本地 `project\docs\Anima Base提示词中文说明.txt`、`提示词配套_Anima-Base-v1.0.txt`、`提示词配套_Anima-2.9B-preview-v1.txt`、`约稿感解决方法调研_261125.md`、`【t2i生动化与打标v3】交接文档.md`、`tools\AI绘画提示词魔导书\index.html`、`提示词生成器v3.0\提示词生成器.html`。

## 13. 从零创作 QA 与画面实操纪律（261129 G9–G14 实测更新）

### 13.1 交图前九关（手足必须 2–4 倍放大核验，顺序执行）
1. **全图肢体审计**：每条臂肩→肘→腕→手、每条腿髋→膝→踝逐段追踪；`both arms visible` 可减少隐藏臂导致的三臂错觉
2. **拇指与关节生理朝向**：先用自己的手照图摆出同款握/撑动作实测；握持手四指外包、拇指必须在被握物内侧/上方生理可达位置，禁拇指朝外朝下反长（`G14_p2v4` 教训）
3. **手指与脚趾（零宽容法则）**：每手必见可信的 4 指+拇指，每脚 ≤5 趾无融合。**两条禁止放行项**（`G15` 项目负责人实纠）：① **禁止拿「被物体遮挡藏指」当理由放行只露 4 指的手**（`G15_C` 手柄露 4 指被判缺指）；② **禁止把边缘小指/指缝旁的肉块辩解为掌根**（`G15_E` 名片下方、`G15_B` 左边沿凸起均被判多余第 6 指）。要么清晰 5 指全见，要么明确握拳全包。
4. **接触真实性与透视空间自洽**：手-物连接无悬浮无穿插；**前景近景伸出物不得压在背景同一台面上**，否则形成近大远小的台面错觉（`G15_Fv2` 教训）。
5. **道具用法与防歧义形态**：写明材质、双色对比与明显特征，避开被误认为别物的简陋方块（如深蓝平面黑板擦在黑板上被误读为拍书 `G15_Bv2`；应写清木柄+白毛毡侧边双层结构）。
6. **嘴形与情绪语义一致**：`biting` / `wide open` / `pout` / `closed-mouth smile` 写明；行为动作、微粒与表情必须因果一致（如闭眼许愿不配吹气白雾，微笑须有对象或触发事件）
7. **布料边缘与力学**：衣物终止处有真实衣缘；靠风吹/滑肩/微汗水滴等软物与皮肤形变体现动量
8. **空间锚点与物理落地**：明确单一支撑接触面，物品与人物皆须压实落地不飘浮（如冰箱布丁置层架或地面，不飘在半空），场合适配微粒与道具
9. **动作不改设定与占比够大**：动作不得改变发量/发型/体型设定；常规单人叙事构图人物占画幅 60–80%，避免过远拉空
10. **【261201 新增】亮带/光斑必须能指认来源**：白色光条、亮斑、窗影若指不出它来自哪（窗缝/百叶/灯/门缝），就是"不知道想表达什么"的装饰噪声 → 让光源入画，或改成单一柔光，两者不混写（`G16` 项目方判定词）。**光的入口必须唯一**：门缝漏光与锁孔光斑并存＝物理矛盾（`G21_b` 判词）
11. **【261201 新增】躺/趴类姿态必须锚定身体朝向与接地点**：`2D` 骨架不带深度，"躺着"和"趴着"在骨架里同形 → 髋部易漂到画幅外缘、人与家具几何不自洽 → 提示词必须写 `from the side, side view` + `hips planted flat on the mattress` 这类接地点锚（`G16_d` → `G16_d2` 修正实证）
12. **【261201 G21 新增】肢体与遮挡面前后关系自洽**：数完手指还要查「每个肢体与遮挡面（纱帘/玻璃/门/布）谁前谁后」——身体在帘后、手却画在帘前＝手穿过帘子（`G21_a` 项目方判定「手都穿过帘子了」）。透光材质＋肢体交叉＝物理矛盾高危组合
13. **【261201 G21 新增】极端机位不得把主体裁成零件**：脸/身份必须可读；「锁孔里一只眼＋一只手」式的画面叙事断裂——观者不知道他是谁、发生了什么（`G21_b` 项目方判定「为什么要搞个钥匙孔？有什么用？」）。极端视角是 spice，不是主菜
14. **【261201 G21 新增】无中生有与数量清点**：画面内出现提示词未要求的动物/道具（兔子、多余拖鞋）判负（`G21_c` 咬兔子 / `G21_f` 三只拖鞋）；**可数物件逐一清点**（鞋=2、手套=2、筷子=2）；**手臂任务清点**：每条 arm/hand 短语对应一只手，全图总数＝2——`both arms out` 再派 `one arm hugging`＝三臂（`G23_c` 实证）；动作姿势要与手部分工物理自洽（骑杆＝双手扶杆，`G23_b` 第三臂实证）；新主档首批要重点防先验渗出（fangdongye 自带「夜+小孩+厨房=安抚玩偶」联想）
15. **【261201 G22 新增】人物数词与第二人互斥检查**：词行写了 `solo`，散文就不得让第二人入画——模型会把第二人**融进主角身体**（小孩头接成人躯干、大人的手长在孩子身上，`G22_h` 整张废）。双人互动（抱/牵手/背）必须删 `solo` 改 `2boys` 或 `1boy, 1other`，且在词行声明两人的可见关系（`adult seen from the back`）

### 13.2 构图、光色与批内协同
- **人物默认画面中心（项目负责人 2026-12-01 令）**：主体居中构图；负向里**不再压 `centered composition`**（用 `experiment_dir\neg_centered_ok.txt`）。居中要成立仍需满足活力条件：动作顶点帧/强光/前景大件至少一项在场——居中≠站桩
- **破大平视的双路径**：① **贴地/贴物低机位 + 纵深通道**（镜头与脚掌/茶罐/菜筐/椅角同高，0° 水平线照样不平庸且不头晕）；② **极端俯仰与倾斜**（`from below` / `from above` / `dutch angle`，倾斜留给腾空或大失衡动作，慎用满幅狂斜导致眩晕）；收紧画幅时同时写机位，防止 `medium shot` 把镜头拉回平视
- **CoCoLo + 261130 满意集核心机制**：① Z 轴 `blurry foreground`（WD14 24.5k 实词）极近非手前景穿框；② 实景强光源或背光光晕（`backlighting` + `lens flare` / 屏幕光 / 顶灯）+ 水滴瓷砖反光载体 + 暗面强制写 `soft fill light on his face` 保脸；③ 肢体紧收压靠（抱膝/靠门/撑席/握物）取代悬空张臂；④ 同色相控场 + 1 处撞色 + 脸周留静；⑤ 魔导书/v3 候选镜头词须用 `lookup_tag.py` 验过频次后再进 `hard_tags`
- **意象先去 `references/scene-ledger.md` 查重**：红档（≥10 次）不得作主场景，黄档（3–9 次）慎用；优先从「从未出现」候选池挑。新用过的意象当场登记。
- **人物小传与批内去重**：每图先定人物与瞬间，批内服饰/道具/机位/情绪不重复；**问卷每条件只放 1 张代表图**
- **具体画面手法与两套配方**：完整操作目录见 `references/liveliness-principles.md`；镜头词表见 `references/composition-library.md`；构思流程见 `references/concept-pipeline.md`。

### 13.3 验证流程
出图 → QA 九关（全图肢体 + `qa_view.py` 2–4 倍放大核验手足）→ 评分问卷 → 读 `score_results.json` 与 `make_ledger.py` 沉淀迭代。**判词当天入 `references/verdict-log.md`**（原文／归因／已固化规则）。全记录见 `project\docs\从零创作实验全记录_261129.md` 与 `交接文档_20261129_满意集分析与下一棒.md`。

> **【261203 起】打分问卷 = 问卷 4：一张图只给一个总体分**（1–10，0.5 步进，理由可留空）。
> 工具：`experiment_dir\build_scorepage4.py --spec <spec.json>`（建页：拷图 + 写 candidates.json + index.html）→ `experiment_dir\score_server4.py`（起 127.0.0.1:8191）。
> 旧卷 `scorepage2` / `scorepage3` 是四维 L/D/V/M，历史结果仍照旧读。

### 13.4 批次设计的四条纪律（261130 G16 补充）

1. **一条件一图只在"探索阶段"成立**。出成片阶段必须给每个条件配 6–8 个随机 seed，抽完再挑（§2.6）。
   只抽 2–3 张 = 估均值，而满意集是上尾，**这样测不出任何技巧的真实收益**。
2. **必须带一条对照臂**。同提示词、同 seed、同画幅，只差被测的那一个变量（姿态通道 / 光 / 机位）。
   没有对照臂的批次只能算"好看的图"，不能算"验证过的技巧"。
3. **分组交付，分组评分**。一组 = 同角色/同场景的 2–3 张，彼此有变化。动态在组里，不在单张里。
   问卷每条件放 1 张代表图可以，但**判图时要看组**，不能只看孤张。
4. **定期做混排盲测**。把满意集原图与新产出匿名混排打分，看原图在当前标尺下拿几分。
   若原图也只拿 7–8 分，说明**标尺在漂**（参照物被自己抬高了），此时继续迭代是���底洞，
   应先重定标尺（拿原图当 9–10 的锚），再继续。
5. **【261202 补充】同题多 seed 的构图方差很小，交图仍只交 1 张**。
   实测：同题三个 seed 会收敛到几乎同一构图（机位词 + 场景词叠得越死，越锁死），
   所以 **seed 只能筛动作与细节，不能换构图**；想换构图必须改机位组或场景词。
   交代表图按**「设计贴合度」**选（动作读得对、构图成立），不是按最好看、也不是按随机第一张。
   机位词**只给一组**（别把 `from below` + `low angle` + `upward view` 同义叠加）。
   → 详见 `references/verdict-log.md` C4 / C5。

> **别把"技法词表"当成终点。** 词表能穷举的是"画面语言"，
> 而"活"更多住在**姿态（骨架通道）× 相机几何（画幅/机位）× 时间点（事件）**的乘积里。
> 词表写到 8.5 分就写不动了，不是词不够好，是**该换通道了**。

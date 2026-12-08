# 从零创作执行细则与反推模板（扩展参考）

---

> 从 `SKILL.md` 提纯移出的详细操作链、示例与白盒台账模板；主流程规范仍在 `SKILL.md`。

---

## 2.5 动作模板与骨架法（出题前先选四槽）

**四槽**：`支点 + 下肢变式 + 两只手的活 + 1–2 个道具`，之后才写光、机位、视线。
高频取自项目负责人认可的仿图（261125 / 261126 / 261127）：坐凳/跪坐/坐南瓜/坐栏杆/蹲；一腿曲起或脚掌朝镜头；两手都被道具或身体压住。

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
**官方透视样张见 `ai-lora\docs\参考图_Krea2官方样张\`（8 张，写极端机位时当视觉锚）。**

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
| 从零指定姿势 | **先有姿势参考图**（项目负责人给，或自己画火柴人），再走 DWPose | 不要靠堆动作词，堆不出来 |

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


---

### 样例观察（43 张，只作方向，不封顶）

- 主体：少年 / 正太感，猫耳或兽耳，白发/银发/棕发，黄绿眼或蓝眼，幼态脸。
- 场景：卧室与床、浴室与泳池、夏日海边、门廊与走廊、森林、厨房餐桌。
- 构图：床面俯视、蹲坐、跪坐、靠墙、手持道具、POV 手部接触、动态武器/玩具。
- 服装：oversized 卫衣/T恤、背带裤、水手领、短裤、白袜、雨衣、围裙。
- 光：晨光窗光、暖色室内、逆光、雨/水汽、霓虹。
- 风格：软厚涂与赛璐璐混合、清亮高光、粉彩；brush3 偏低饱和电影感；TaiyoKun 偏漫画分镜/故事书。

这些只是当前样本的统计，不是全集；新图可以偏离，以项目负责人当次指令为准。骨架来自官方文档、v3 词库与本机实验；43 张只补「项目负责人偏好」这一层，不替代文档。


---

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


---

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
7. **验收**：先拿 2–3 个模板各出一张，项目负责人判；判过再扩。**反推阶段不批量出图。**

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


---

## 10. 对抗性审查（这套方法不解决什么）

| 说法 | 事实 | 替代 |
|---|---|---|
| 「提示词能锁姿势」 | 词只是概率提示，t2i 默认站桩 | LLLite lineart / DWPose |
| 「@画师 一定有效」 | 底模不认识就是空词 | 本机风格档 / 风格语法 |
| 「tag 越多越好」 | 有 tag dropout，过多会互相稀释 | 只留改变画面的 15–40 个 |
| 「负面能修手」 | 负面是提醒，不是命令 | **首选构图把持物手推近放大（≥300px）**；若仍出多指，挂 `06_detail\FixHands_Anima_v1 @ 0.6` + 触发词 `good hands`（`G9_a` 实证消 6 指），或用局部裁切重绘（SAM3 + inpaint-v2）；`AnimaLayerReplayPatcher` 默认 `0.5→1.0` 不改指数量 |
| 「画质词出约稿感」 | 质量词只抬底质，不产生构图 | 情境、构图、光、材质、风格一致 |
| 「VLM 读图是真相」 | 视觉模型会误判折扇为刀、正常构图为崩坏 | 只作候选，项目负责人判 |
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
| 手脚「少指」但源图是遮挡 | 判定为源图继承，如实交付并报项目负责人 | 降 denoise（会更贴源图，缺陷照留）；擅自改词补指 |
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
| `run_log.md` | 参数、seed、读数、项目负责人判图结论 |

只留在对话里的提示词等于没交付：换会话就丢。

### 11.1 成品清单：白盒化（**每批必须生成，默认动作**）

成品进 `<DELIVERY_DIR>\<YYYY>\<MM>\<批>\` 之后，**立刻**跑：

```bash
python scripts/make_ledger.py "<DRAW_ROOT>/sd-webui-aki/<DELIVERY_DIR>/<YYYY>/<MM>/<批>" --params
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


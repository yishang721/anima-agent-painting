# 角色扮演式迁移与 SnapRef 路线

> 从 `SKILL.md` §14 提纯移出（逐字保留全部实测结论与 SnapRef stitch OC路线）。

## 14. 角色扮演式迁移：把某个角色放进一张新图（换场景 / 换画风）

> **2026-12-06 实测定稿**（人物迁移线 261206，34 张成图 + 128 张层扫描）
> 配套：跨场景要"同一个人"时改用**仿图技能的参考图通道**，见 `comfyui-fangtu-i2t2i/SKILL.md` §角色换画风。

### 14.0 先认清一件事：这不是 LoRA 问题，是「源」问题

**角色 LoRA + 画风 LoRA 叠在一起必然打架** —— 但那个结论是在**错的源**上测出来的。
换成「从零创作工作流」那个历史基线源之后（`261129` 基线：tiaoliang@1.4 + far@0.7 + wool@0.7 + masterpiece@0.5，
总 3.3；画幅 1088×1904；30 步 CFG 4.0；`dpmpp_2m_sde_gpu` / simple），
**同样的角色 LoRA 会把背景染成高饱和蓝金云、笔锋变硬**；而**不挂角色 LoRA** 时画面 100% 是源的画法。

→ **出图前先确认源**：可使用已验证的「从零」成品真源（`<DELIVERY_DIR>\2026\11\261129\从零_workflows_261129.json` ＋ `从零创作成品清单_261129.txt`），
或直接套用现行主线模板（`workflows\人物迁移_多特写拼图_SnapRefStitch.json` / `人物迁移_双参考_SnapRefSimple.json`）并按 `references/recipe-cards.md` 现行画风卡填权重。
**照抄已验证工作流与配置卡，不要照抄记忆。**

### 14.1 「扮演」是目标，不是缺陷

本线最终要的**不是**像素级复刻同一张脸，而是：
**每张图都在重新「扮演」这个角色，但每次都是这个角色。**

- 角色识别点（发色 / 瞳色 / 猫耳 / 光环 / 标志性上装）→ **锁死**，每张都要在
- 脸型 / 眼型 / 神态 / 服饰细节 → **允许每次不同**（这是「同一个角色的不同演绎」）
- 画法、背景、光线、机位 → **一律由源与范本决定，角色不得污染**

同一提示词换 5 个 seed 实测：画风与背景 5 张都稳，脸型眼型每次都不同 —— 这就是「扮演」。

### 14.2 角色段怎么写（长度是硬约束）

| 规则 | 做法 | 为什么 |
|---|---|---|
| **只留识别点** | 白发 / 猫耳 + 粉内耳 / 金环 / 金黄绿瞳 / 黑白对半上装 | 特征点到齐即可，不必抄档案全文 |
| **角色段 15~25 词** | 超过约 40 词就会**把机位词权重挤没** | 档案全文约 60 词时，`cowboy shot / from below / dutch angle` 全部失效（实测机位退化成平视） |
| **次要细节挪 nltags 末尾** | 扣带 / 创可贴 / 袜鞋 / 挂坠链 → 末尾自然语言句 | 末尾权重最低，能补细节又不挤机位 |
| **颜色必须写死** | `a small round gold pendant on a black cord` | 说明牌里没写颜色的东西，模型会自由发挥（实测金挂坠变银色） |
| **局部花纹不进硬标签** | 蓝白瓷领这类花纹 → 交给参考图，或放 nltags 并写死范围 | 硬标签里的 `porcelain-patterned` 会被当布料花纹**泛化到袖口 / 腰部 / 下摆**；写 `edge` 会被画成滚边 |
| **触发词没用** | `<TARGET_CHAR>` 这类自造词在 Qwen3-0.6B 的 tokenizer 里被切碎，不激活任何东西 | 触发词是给 LoRA 用的；没 LoRA 时**靠的是通用英文白话描述** |

### 14.3 换不换装：看画面重点，不看角色

> 项目负责人定的判据（2026-12-06）：
> 「画面动作是体现画面特征或者动作的服饰就保留，不保留画面特征的服饰就可以换。
>  一张图是展示沙滩玩耍，自然就不适合保留 OC 服饰；
>  但另一张画面是体现在打游戏时认真好胜的神情，就可以换服装。」

| 画面重点 | 服饰判定 | 做法 |
|---|---|---|
| **场景 / 道具主导**（沙滩、古风糖葫芦、雨夜街景） | 服饰 = 画面语言 → **保留** | 只换外貌（发 / 瞳 / 猫耳 / 光环），服装、动作、机位一个字不动 |
| **人物神态主导**（神情特写、坐姿表情） | 服饰 = 纯装饰 → **可换 OC 服饰** | 换 OC 上装，但**保留原动作与身体末端**（袜 / 脚 / 手部动作属于画面信息） |

### 14.4 换角色段的正确切法

原范本的角色段通常长这样：
`short black hair, golden eyes, ahoge, light blush, navy sailor vest, white short-sleeved shirt, crimson neckerchief, white shorts, mismatched socks, one white knee sock, bare foot,`

切成三块再决定：
1. **外貌块**（发 / 瞳 / 眉 / 腮红 / 角 / 耳 / 光环…）→ **换成目标角色**
2. **服装块**（上装 / 下装 / 配件）→ 按 14.3 判据决定：保留 or 换
3. **身体末端块**（袜 / 脚 / 手）→ **保留**（属于动作与画面信息）

⚠ 千万别整段替换 —— 那会连带把动作与脚部一起换掉（实测「藏青水手服 + 一只白袜 + 光脚 + 坐地翘腿」被整体覆盖成 OC 套装）。
⚠ **同步清理末尾自然语言（nltags）**：替换前段角色标签时，必须把末尾散文里残留的原范本服饰或颜色词一起改掉（如 `Bold navy and crimson fabric` / `gold-trimmed vest`）；261206 实测只换前段、漏改 nltags 里的 `navy and crimson`，会直接把卫衣染成藏青配深红袖子（`b1_00001_`）。

### 14.5 交付前自检

- [ ] 源是已验证工作流（历史 `261129` 成品 JSON 或现行 `SnapRefStitch`/`SnapRefSimple` 模板 ＋ `recipe-cards.md` 现行卡）
- [ ] 角色段 ≤ 25 词，机位词还在生效？
- [ ] 颜色写死了吗（挂坠 / 内耳 / 瞳色 / 抽绳 / 内衬 / 拉链 / 花纹）？
- [ ] 未约束小件的颜色（抽绳/内衬/拉链/袜口）写死并加了对应负向吗？（描述袜口禁用 `clear`，否则会画成透明脚环）
- [ ] 末尾自然语言（nltags）里原范本的服饰与颜色词同步清理了吗？
- [ ] 花纹没有泛化到别的部位？
- [ ] 服装按 14.3 判据决定，动作与身体末端保留了吗？
- [ ] 同一角色连出 3 张，识别点是否都在？（不是脸要一样）

### 14.6 为什么别人的「设定图角色 LoRA」能配别的画师画风，本机这档却会污染背景

> 这一节是 2026-12-06 的外部核查结论（附一手来源），**推翻**了「生活场景照太多才污染画风」这个说法。

**社区共识（可查证）**
- 角色 LoRA 教 **WHO**（脸/发/体型），风格 LoRA 教 **HOW**（画法），两者**本来就是叠着用的**：
  Aillex 的角色 LoRA 指南原话 —— “Our character underneath + a borrowed style on top = our girl, in any art style.
  This is the single most useful trick in AI character work.”；本地训练教程也把 “Load your trained character LoRA,
  stack a style on top” 写成标准流程（https://locallyuncensored.com/blog/character-lora-training-local.html）。
- **污染（style bleed）来自训练集与 caption，不来自 LoRA 这种东西本身**：
  SkillVeris 的诊断条目 —— “A character LoRA that also turns every scene into the art style of its training images…
  Why does my character LoRA change the art style of every image? **The training images likely shared one style and
  the captions did not describe it, so the style became part of the character concept.** Add images in varied styles and
  caption the style explicitly.”（https://www.skillveris.com/blog/diagnosing-lora-overfitting-and-style-bleed）
- **caption 里没写的东西会被吸收进触发词**：Aillex —— “Caption each image in plain language, describing everything
  except the identity… **What you don't caption is what the LoRA absorbs as the subject.**”
  （https://askaillex.com/guides/train-a-character-lora）
- **数据量不是关键，多样性才是**：15–30 张、角度/光线/距离/表情/服装都要变；
  “Variety per image beats raw count… Far past 50 rarely helps and mostly teaches the model your dataset's repetition.”

**本机实证（本线 261206 实测）**
- 目标角色 28L 档的 77 张训练集里，**46 张是纯白底**（`plain white background`）→ **数据本身是干净的**，
  不是「生活场景照太多」。
- 但 **caption 把画风焊进了身份**：77 张里 **68 张含 `anime`、48 张含 `cel-shaded`、48 张含 `illustration`**，
  几乎每张开头都是 “<TARGET_CHAR>, **a young anime boy** …”。
  → 模型学到的是「<TARGET_CHAR> = 那个 anime 男孩」，**身份与 anime 画风绑定**。
  → 再挂一个画风 LoRA，就变成**两层画风相叠** → 背景偏色、笔锋变硬（实测见人物迁移线
  `汇总\板16_…背景笔锋与人物对照.png`）。这也解释了为什么「远端档 + 近端档」叠起来更乱。

**所以「设定图 LoRA + 别的画师画风」成立的三个前提**
1. 角色 LoRA 的 caption **不把画风写进身份**（或训练图本身覆盖多种画风 → 画风成为可切换变量）；
2. 画风 LoRA 强度不能太高 —— Aillex 实测：“our comic style at 0.9 **erased her**; at 0.55 it’s her in comic form.”
   （风格权重过高会吃掉身份，这与本线「融合总权重 3.6 丢特征」是同一件事的两面）；
3. 画风最好来自**同一张图的画法**（参考图 / 风格图），而不是另一个抽象风格档。

**本机两条出路**
- **不出图就能解决的**：身份走**参考图通道**（SnapRef），完全绕开权重通道 → 画风一点不脏。
  见 `comfyui-fangtu-i2t2i/SKILL.md` §角色换画风。
- **要重训一档风格中立的目标角色**：
  ① 数据就用现成的 77 张（白底为主，够干净）；
  ② caption 去掉 `anime` / `cel-shaded` / `illustration` 这类画风词，只留身份三件套 + 服饰；
  ③ 最好再补 10–20 张「**同一个角色、不同画风**」的图（可用 SnapRef + 各画风 LoRA 生成后回灌训练集）
     → 画风变成可控变量，角色档才真正是 identity-only；
  ④ 训练超参仍需项目负责人拍板（本线只出方案，不自设）。

### 14.7 走参考图通道时，提示词和参考图**不能打架**（2026-12-06 实测）

> 项目负责人判词：「还有第一张两只脚都穿了袜子。这两张防冻液的重新出一下吧，不要打架。」

**现象**：极简白底那张，范本提示词写的是「一只白袜 + 一只光脚」，但出图**两只脚都穿了袜**。
看着像"模型不听提示词"，其实是**两边冲突、参考图赢了**：

| | 提示词说 | 参考图（全身证件照）里 | 结果 |
|---|---|---|---|
| 袜脚 | mismatched socks / one white knee sock / **bare foot** | OC 是**白袜 + 黑白运动鞋，两只都穿** | 出图两只都穿袜 → 参考图压过提示词 |
| 古风那张 | 中式马甲 / **裸腹** / 黑短裤 | OC 是**黑白对半卫衣 + 瓷领 + 金挂坠** | 出图是折中产物，两边都不完整 |

**机制**：参考图通道注入的是**参考图里的整套造型**（含袜、鞋、领口、挂坠），
不只是脸。提示词里凡是写了**与参考图不同的服饰**，就是在跟注入信号对打 → 必输。

**规矩（走参考图通道时）**
1. **提示词的服饰段 = 参考图里的造型，逐件对齐**（黑白对半卫衣 + 白衬衫 + 瓷领 + 金挂坠黑绳 +
   黑工装短裤 + 白袜 + 黑白运动鞋）；提示词只负责「在哪、做什么、什么光、什么机位」。
2. **要保留范本自己的服饰/身体特征**（比如"一只袜一只光脚"）→ 就**别用全身参考图**：
   参考图换成**只含脸或上半身**的特写，避开腿脚，冲突就没了。
3. 冲突优先级：**参考图 > 提示词**。所以想要什么，先决定参考图给什么。
4. 判据仍然照 14.3：**换不换装看画面重点**；但只要走了参考图通道，
   换了装就**必须同时把提示词的服饰段一起换掉**（别半换）。

**同一个道理在纯提示词通道也成立**：提示词里的服饰与画风档训练集里的服饰不一致时，画风档会把自己的那套服饰拉回来 —— 「G9 纯画风怎么画成这样」也是同一类打架。

### 14.8 SnapRef stitch OC路线与选路原则（261206 第二批实测）

当目标画面用「从零源 4 画风 LoRA + SnapRef 身份参考」迁移自设 OC 时，按场景复杂度选路：

| 路线 | 节点与接线 | 8G 速度与显存 | 适用场景与取舍 |
|---|---|---|---|
| **A. 双参考路线（默认稳妥）** | `SnapRefSimple`（`separate`，2 张下拉文件名） | ~120–150s，不减 LoRA | 日常场景 / 只需要「全身同姿态 + 领口特写」2 张就够锁身份 |
| **B. SnapRef stitch OC路线（多特写首选）** | `SnapRef`（Advanced）+ `LoadImage×3`，`multi_layout="stitch"`，`ref_megapixels=1.0` | **~80.7s**，保留全套 4 个画风 LoRA | 需要 3 张以上特写同时钉死领口、袖口、袜脚（如防青花乱跑）且要保住原画风栈；小物件边缘略软 |
| **C. 3ref 减 LoRA 路线** | `SnapRefSimple`（3 张下拉）+ 砍到 2 个主画风 LoRA | ~130–150s | 小物件细节必须极锐利，且可接受微调画风厚度 |

- **写死袜口/单脚脱袜**：一律用 `left leg in a white ribbed over-the-knee sock with folded ribbed cuff, right foot completely bare with bare toes` + 负向 `both feet in socks, socks on both feet, two white socks, pair of socks`；禁用 `clear`（必出透明塑料脚环）。
- **写死未约束小件**：抽绳、连帽内衬、拉链（`black drawstrings, plain black hoodie lining, silver zipper`）与负向（`red drawstring, red hoodie lining, maroon hoodie`）成对出现，防止画风 LoRA 把未约束部位染红。
- **跨场景一致性模板**：用统一精简外貌服装串 `OC_SCENE_LOOK`，搭配对应从零场景的「同姿态参考图 + 领口特写」与场景自身光照描述，避免写多余人物设定破坏光影氛围。

### 14.9 拼图选图与鞋袜/挂坠双锁（261207 实测增补）

1. **禁止将横向三人三视图整张塞进 `stitch`**：`1536×1024` 横排三视草稿缩进 `1.0 MP` 拼图后单人有效像素严重稀释，实测导致头顶光环丢失、瓷领与挂坠退化；主参考（`image_1`）必须使用**单人高分辨率图**（如 `r1_idphoto.png` 或单人同姿态全身图）。
2. **服饰与胸口硬件首选纯无脸硬件特写**：拿训练集无脸硬件特写（`chest_hardware_closeup.png`，对应角色实拍参考图）作 `image_2`，并在 `nltags` 末尾写死双锁句：`a black-and-gold medallion pendant on a black cord hangs at his chest, only his white shirt collar has a blue-and-white porcelain pattern while the rest of his clothes are plain`；只写 `small round gold pendant` 会退化成素金圆牌，不写瓷领范围句则拼图容易丢瓷领。
3. **鞋袜分流与按景别舍弃**：
   - **脱鞋赤脚场景**（如溪边踩水、木廊竹席）：`image_3` 选不含鞋的特写（`r5_thigh_garter.png` 等），正文只写 `barefoot` 并舍弃袜词，负向加 `shoes, sneakers, footwear, boots, socks, knee socks, over-the-knee socks` 与脚部专项词。
   - **`cowboy shot` / `upper body` 场景**：正文直接舍弃下装或鞋袜词，杜绝裁脚边界冲突与无关先验渗出。
   - **户外跑跳/秋千场景**：`image_3` 配 `r8_socks_shoes.png`，正文写 `white socks, sneakers`，负向不压鞋。
4. **手持容器与画面顶边安全距**：需要倒水/持壶的构图，水壶不得举到接近画幅顶边的位置，否则把手易与顶棚框架黏连出向上延伸的吊带；描述须锁定「单一后把手 + 壶嘴朝向目标盆土」。
5. **夜景水体与玻璃双臂防混染**：夜景水景禁止 `night`＋`blue sky`＋`reflection` 与游鱼直接同写（易让鱼飘进夜空），须用干燥地面/木摊墙/木盆硬隔离水体位置并在负向屏蔽飘浮；玻璃/水面交互若已派双臂任务，须加 `both arms visible` 并慎用 `reflection` 防三臂鬼影。
6. **不对称袖色与捏持指姿拆解**：对分体拼色服饰（如右白左黑卫衣），必须在 `nltags` 显式写死左右归属（`white on his right half and sleeve and black on his left half and sleeve`）；捏持小道具（纸飞机/花茎）必须拆解「支撑手着落点 ＋ 拇指与指尖夹持位置」，否则易出握拳畸形或袖色串色。


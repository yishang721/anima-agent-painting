# 提示词扩写规则（grounded phrasing）· 源自 Krea 2 官方扩写器

> **来源**：Krea 2 官方仓库 `krea-ai/krea-2` 的 `docs/expansion.txt`（Apache License 2.0）。
> 官方 README 原话：*"check out expansion.txt and **use it as a system prompt for LLM of your choice**."*
> 那套扩写器是用 **GRPO** 训练出来的、专门优化「提示词 → 几何」翻译精度的。
> 本文件是**给本项目 agent 用的写作规则**，不是模型内置功能。

---

## 〇、为什么这条比"再写几条技巧"值钱

本项目 §3「姿势四要素」和 `references/pose-template.md` 解决的是"写哪些要素"；
这份规则解决的是"**怎么写，模型才接得住**"——**同样几个要素，写法不同，几何落地率差很多**。

三条最关键的官方规则：

| 规则 | 原文要点 | 我们的用法 |
|---|---|---|
| **2 Practical T2I Structure** | "Group subjects with their own attributes and actions. **Use grounded phrasing for poses, interactions, and spatial layout.**" | **姿势/空间关系必须用"落地措辞"写成句子**，不是姿势名词 |
| **3 Style Planning Stays Internal** | 风格/媒介/取景/光照的规划**留在思考里**，不要写进可见正文 | **机位不靠 `from below` 这种 tag**，先在内部定镜头，再用正文写出来 |
| **1 + 5 Faithfulness / Avoid Over-Specification** | 保留原主体/动作/颜色/空间关系；**不擅自加新物件/道具/角色/动物**，不臆造衣服颜色材质场景 | 与本项目「要素别堆」纪律一致：**要活不要靠堆** |

---

## 一、姿势：从「名词」改成「关系链」

| ❌ 姿势名词（模型要自己补全几何 → 0.6B/Qwen3 侧容易补歪） | ✅ grounded phrasing（几何几乎写死） |
|---|---|
| `wariza` | `sits with both knees folded to his left, both feet tucked under his right hip, soles toward the camera` |
| `dynamic pose` | `weight on his left hip, right knee pulled up, right hand flat on the ground beside his right foot, head turned back over his left shoulder` |
| `fighting stance` | `feet planted wide apart, left arm raised above his head, right arm pulled back at his waist, torso twisted toward the camera` |
| `running` | `leaning forward with his weight on his front foot, back leg extended behind him, both arms bent at the elbows` |

**关系链的四个部件（写全这四样，模型几乎不会歪）**：
**支点**（重心压在哪）→ **朝向**（躯干对哪、脸对哪）→ **落点**（手脚具体碰着什么/在哪）→ **面**（正面 / 四分之三 / 侧面 / 背面）

---

## 二、机位：从 `tag` 改成「视点描述」

| ❌ tag（弱、且容易和别的词打架） | ✅ grounded phrasing（视点被钉住） |
|---|---|
| `from below` | `seen from the floor beside his shoe, the camera almost touching the ground` |
| `worm's-eye view` | `seen from ground level, his shoe sole filling the lower frame` |
| `from above` | `seen from directly overhead, his shadow falling to the left of the frame` |
| `dutch angle` | `the horizon tilted sharply, his body leaning against the tilt` |

**「谁在看」也要写**（希区柯克透视第③件·窥视感）：

| 写法 | 效果 |
|---|---|
| `seen through the gap in a sliding door` | 观众被安排在门外偷看 |
| `from behind the bedroom curtain, only his shoulder visible` | 视点隐含有人 |
| `through a car's rear-view mirror` | 强窥视感 |
| `from under the eaves across the alley` | 低机位 + 遮挡框架 |

---

## 三、其他三条（照抄官方）

1. **Faithfulness First**：扩写时**保留**原主体、动作、颜色、空间关系；**不擅自加**新物件/道具/角色/动物。
2. **Avoid Over-Specification**：不臆造高度具体的衣服、颜色、材质、场景细节——除非原始输入支持。
3. **Respect Existing Detail**：原始提示词已经够细，就**轻润色**而不是重写。

---

## 四、输出格式

- **一段连贯正文**（官方规则 6：不要 bullet / JSON / markdown）。
- 若原提示词是「标签行 + 自然语言段」两段式：**把机位词/光词从标签行搬进正文**，
  标签行只留画风与画质锚（`masterpiece, best quality, score_7` 之类）。【待实验证】

---

## 五、不能抄的部分（避免走弯路）

- ❌ **Krea 2 的 system prefix 挂不进 Anima**。
  Krea 2 把 `"Describe the image by detailing the color, shape, size, texture, quantity, text,
  **spatial relationships** of the objects and background:"` 写死在 Qwen3-VL 的 chat template 里；
  而本机 `comfy/text_encoders/anima.py` 的 `Qwen3Tokenizer` 是**裸 `SDTokenizer`**
  （`has_start_token=False`），**不走 `apply_chat_template`** → 无挂载点。
  → **能抄的是它的「写法」和「样张」，抄不了它的「架构」。**

---

## 六、配套：Krea 2 官方透视样张（当视觉锚）

`project\docs\参考图_Krea2官方样张\`（8 张，Apache-2.0，来源 `krea-ai/krea-2/assets/samples/`）。
每张在 Krea 2 官方 README 里都配了**它用的提示词原文**——那是"极端机位"的具体写法样本库。

| 图 | 官方提示词里的镜头语言 |
|---|---|
| `takeoff.png` | "immense rocket launch exhaust **as seen from extremely close up**" |
| `statue.png` | "An **extreme low-angle close-up** captures a colossal… guardian" |
| `jester.png` | "**Dynamic low-angle perspective** forces a dramatic, imposing composition as the character **leans forward, one leg raised high**" |
| `ride.png` | "**high-angle perspective**… golden hour sunlight hitting rocky orange terrain" |
| `beach.png` | "The **high-angle wide perspective** emphasizes the vast negative space" |
| `goldface.png` | "An **extreme close-up portrait**…" |
| `flowers.png` | "A vibrant bouquet… sits in the **blurred right foreground**" |
| `mouse.png` | "clings to a slender **diagonal branch**… **extremely shallow depth of field**" |

**用法**：写极端机位前先看对应样张。**这比任何形容词都直接**——
`from below` 永远做不到"让观者看出这是贴地仰拍"，样张可以。

---

*来源与许可：Krea 2 仓库 Apache License 2.0；样张仅作本项目内部提示词参考。*

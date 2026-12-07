# Anima 方言（官方规则 + 本机口径）

> 用途：写提示词前先对齐方言。Anima 不是 SDXL，不是 Pony，也不是 Illustrious。
> 证据等级：`[文献]` 官方/作者卡；`[实测]` 本机跑过；`[推断]` 有依据未验。

## 1. 模型与层数

| 本机文件 | 层数 | 说明 |
|---|---|---|
| `anima_baseV10.safetensors` | 28 | CircleStone 官方 Base 1.0，2B DiT |
| `Anima-2.9B-preview-v1.safetensors` | 40 | 官方 28 层扩层微调，约 2.9B |
| `anima_baseV10_txt.safetensors` | — | 文本编码器 `qwen_3_06b_base`，两代共用 |
| `qwen_image_vae.safetensors` | — | Qwen-Image VAE，两代共用 |

- 文本编码是 **Qwen3 0.6B + LLM adapter**，没有 CLIP，没有 CLIP skip，没有 77 token 双塔截断。[文献]
- LoRA **按层配对**：28 层档只挂 28 层底模，40 层档只挂 40 层底模。混挂会静默失效：不报错、rc=0、图里没效果。[实测]
- 层数看文件头，不看文件名；`list_options.py` 可抽「架构 + 层数 + 配对表」。

## 2. 标签语法

- 一律小写；**空格代替下划线**：`white hair`，不写 `white_hair`。[文献]
- 例外：评分标签保留下划线：`score_9` / `score_8` / `score_7` …。[文献]
- 年份写空格版：`year 2025`，不写 `year_2025`。[文献]
- 画师必须带 `@` 和空格：`@yoneyama mai`、`@anmi`。不带 `@` 效果极弱。[文献]
- 画师名不要写成 `yoneyama_mai`；这是 Anima 特有规范，SDXL 线反过来。
- 角色名和作品名用正常英文大写；纯自然语言里也一样。[文献]

## 3. 标签顺序

```
[质量/元数据/年份/安全] → [1girl/1boy/1other 等] → [角色] → [系列] → [@画师] → [通用标签]
```

- 每个方括号内部顺序自由；方括号之间顺序固定。[文献]
- 构图词必须排在画师之后、服装和背景之前；Anima 把靠前词当更高权重。
- 同一语义只写一次；不要正负两边同时写同一个控制词。

## 4. 质量、年份、元数据、安全

官方推荐正向前缀：

```
masterpiece, best quality, score_7, safe,
```

官方推荐负向：

```
worst quality, low quality, score_1, score_2, score_3, artist name, blurry, jpeg artifacts, chromatic aberration
```

40 层作者卡另给：

```
highres, absurdres, year 2025
```

本机模板默认仍用 `masterpiece, best quality, score_7, safe, newest`；**换不换作者卡口径，由项目负责人点头**。

- 年份是强塑形标签：`year 2025` 拉现代，`year 2020` 拉旧年代；不要乱写。
- `safe` / `sensitive` / `nsfw` / `explicit` 是安全标签；本线默认 `safe`，由素材提供方担保。
- Anima-Aesthetic 不需要质量/评分标签（本机未装）；Base 与 2.9B 仍建议保留。**不要正负两边都用 score_\***，容易过火。[文献]

## 5. 权重

- 源码机制：`ComfyUI\comfy\text_encoders\anima.py` 的 `token_weights()` 会剥离 `(词:权重)`（不变成字面文本）；`AnimaTokenizer` 将 `qwen3_06b` 端权重恒置 `1.0`，仅通过 `t5xxl_weights` 乘入 `LLMAdapter` 输出层（`comfy\ldm\anima\model.py`）。`[实测源码]`
- 本机生产：**1.2–1.6** 更稳；一条串 ≤3 个加权词；总和 >2.5 容易糊；能靠词序和具体描述解决的优先不加权。`[实测]`
- 想弱化写 `(word:0.8)`，比塞进负面安全。
- 角色 tag 里的括号要转义：`artoria pendragon \(fate\)`；不转义会被当权重。`[文献]`

## 6. 自然语言

- 纯 tag、纯句子、混合都能跑；tag 控细节，句子控情绪、动作归属和空间关系。[文献]
- 纯自然语言至少 2 句；极短提示会出意外结果。[文献]
- 命名角色时，名字后面补外观：发色、瞳色、服装。多角色时每个角色单独绑定，否则会串特征。[文献]
- 一句关系句 > 十个形容词：写谁的手压在哪、光只照到哪只眼、雨从哪边打来。

## 7. 参数与画幅

| 项 | 官方 | 本机 |
|---|---|---|
| 步数 | 30–50 | 30 |
| CFG | 4–5 | 4.0（2.9B 作者要 3.5–5） |
| 采样器 | `er_sde` / `euler_a` / `dpmpp_2m_sde_gpu` / `euler` | **纯 t2i 创作默认 `dpmpp_2m_sde_gpu` + `simple`**（44/45 满意 t2i 与 G9–G14 口径）；旧版或特定 i2i 脚本可用 `er_sde` |
| 分辨率 | 512²–1536² | 生产常用 `1088×1904`（G9–G14）或桶 `720×1280` / `768×1344` / `832×1216` / `1280×720` |
| 1024×1024 | 可用 | **40L 禁用**；28L 未重验 |

- 2.9B 作者给的三档是 812×1216 / 1152×1536 / 1536×1536；本机桶是 40L 实测值，优先用本机桶。
- 想改画质，先改提示词，不要先改 CFG；CFG 拉到 6–7 容易过曝。[文献]

## 8. 负向

- CFG ≤1 时负向被忽略；本机 CFG 4.0，负向有效。[文献]
- 本机默认负向已含反人机精简版；不要在任务里再叠一遍全量。
- 反人机六词：`stiff pose` / `awkward hands` / `lifeless expression` / `empty eyes` / `centered composition` / `boring composition`。
- 本机实测：全量版（含 `awkward hands` / `cropped head` / `lowres` / `out of focus` / `messy lineart` / `muddy colors`）会引发袜子穿模、耳朵异形；默认用去掉这六个的精简版。
- 负面治不了刻板印象；只能靠正向写具体。
- 要出字时：拿掉负向 `text`，但保留 `watermark` / `logo`；Anima 文字渲染弱，长句别指望。

## 9. 本地风格/角色档

| 档 | 层 | 权重 | 备注 |
|---|---|---|---|
| `fangdongye_style_28` | 28 | **F 里 1.1（2026-12-02 项目规范）**；单档未扫描 | 新训（MD5 4eb8b60d）。**方言：① `close-up` 失控成脸部大特写——近景写 `upper body + medium shot + waist up` 加留白锚；② accent 撞色词被实体化（cherry-red accent → 嘴里含樱桃）；③ 散文强视觉比喻被字面化（"lawn is a game board" → 真画荧光网格，`G24_e` 判负）——光斑用实证真词 `dappled sunlight`** |
| `stylev2_brush3_28_final` | 28 | 曾为 F 主档（同日晚）；单档纯画风 1.3；带角色 0.5 时最高 1.6 | 项目负责人最爱的阶段 |
| `stylev4_far_tarooo_v4_final` | 28 | F 里 0.7 位候选；单档 1.3 | 曾为 F 主档（2026-12-01 凌晨） |
| `stylev4_tiaoliang_v4_final` | 28 | **F 里 0.9（2026-12-01 深夜项目规范）**（辅风格） | 原本是 F 里 1.4 的主档（项目负责人 2026-11-26 定的），2026-12-01 降为辅风格 |
| `wool_style_28_final` | 28 | **F 里 0.6（2026-12-02 项目规范）**；单档 1.3 | 差分图集训练 |
| `stylev4_brush4_v4_final` | 28 | 1.3 起 | 单档 |
| `omurice_clean_v2` | 28 | 1.2 | 炸黑轮 |
| `taiyokun_v1` | 28 | 1.2 起 | TaiyoKun |
| `<TARGET_CHAR>-anima28` | 28 | 0.5–0.85 | OC 角色档（连字符，不是下划线） |
| `01_character\<TARGET_CHAR>-anima-v3final` | 40 | 按卡 | 40L 角色档 |

- **纯画风三档 F（历史 261202 试验口径，3.1）**：**fangdongye 1.1 / tiaoliang 0.9 / wool 0.6** + masterpiece 0.5，总 3.1；只在角色档关 0 时用。
  （现行默认与 `261207` 新档位统一以 **`references/recipe-cards.md`** 为唯一真源；主档沿革 tiaoliang→far→brush3→fangdongye。）
- **角色 + 风格**：总权重 ≤2.0；角色 0.5–0.85，风格 ≤1.3；不要混用 F 的 3.3。
- 每个档的触发词、强度、配套底模以同目录 `<模型>.txt` 说明牌为准；不许自己编。

## 10. LLLite 结构控制

| 控制 | 节点 | 强度 | 备注 |
|---|---|---|---|
| 线稿 | `LineArtPreprocessor` + `AnimaLLLiteApply` lineart | i2i 1.0–1.2；t2i 1.2 | 项目方判定「线稿是对的」；i2i 1.0/1.2 可用 |
| 姿势 | `DWPreprocessor` + LLLite pose | i2i 1.0–1.2；t2i 1.2 | 项目方判定「姿势控制对位了」 |
| 修图 | LLLite inpainting v2 | 1.0 | 4ch mask；`LoadImage` 的 MASK 是 alpha，灰图 mask 必须 `ImageToMask(red)` |

- LLLite 测试**必须挂目标风格档**；base-only 的 pose 档已被判全废。
- OpenPose 骨架被项目方判定「骨架本身不对」，不要再当主路线。
- 线稿管结构，DWPose 管姿势；两者不要同时开到高强，先单变量。

### 10.5 手部修补节点与细节 LoRA（`[实测]` 261129）

| 工具 | 参数 / 用法 | 实测效果与边界 |
|---|---|---|
| `06_detail\FixHands_Anima_v1.safetensors` | 强度 `0.6` + 触发词 `good hands` | **有效**：在 `G9_a` 真实 6 指样本上重构为 5 指握拳（MAD `30.96`）；代价是构图、服饰边线有轻微偏移，单写 `good hands` 不挂 LoRA 无效。 |
| `AnimaLayerReplayPatcher`（`ComfyUI-Anima-Enhancer`） | 默认 `block_indices="3,4,5"`, `0.5→1.0` | **不改指数量**：`0.5→1.0` 仅微调局部光影与线稿（MAD ~10.5），`G9_a` 仍保持 6 指；提前到 `0.0→0.6` 可改拓扑（MAD `33.02`）但连带改动衣褶与光线。 |
| `AddMicroDetails_Anima_v1` 等细节档 | 0.4–0.6 | 只提纹理锐度，不改变手脚指数量。 |

## 11. 常见坑

1. 把 SDXL 的 `masterpiece, best quality` 写完就停：Anima 还要 `score_7, safe, newest` 这一组。
2. 画师写 `yoneyama_mai` 或裸名：必须 `@yoneyama mai`。
3. 把下划线风格原样搬来：Anima 要空格（`score_*` 除外）。
4. 拿 SDXL 的 77 token 截断经验套：Anima 是 Qwen3，不是 CLIP 双塔。
5. CFG 拉到 6–7：Anima 默认 4–4.5，容易过曝。
6. 40 层 LoRA 挂 28 层底模：不报错但完全无效。
7. 写 `4k, 8k, raytracing, ultra detailed`：官方点名这些词只污染不生效。
8. 短提示：容易退化成简陋背景；至少 15–30 个有效 tag 或 2 句以上自然语言。
9. 角色只写名字、不跟系列锚：作者明令「角色必须跟 series/copyright」。
10. 多角色只列名字、不写外观：会串特征。

## 12. 多模型词库转 Anima 方言

本地 `提示词生成器v3.0` 是 Pony/Illustrious/Anima 混用词库，搬进 Anima 前先转：

| v3 写法 | Anima 写法 |
|---|---|
| `score_9` / `score_8_up` / `score_7_up` | `score_9` / `score_8` / `score_7` |
| `year_2025` | `year 2025` |
| `rating_safe` | `safe` |
| `long_hair` | `long hair` |
| `source_anime` | 不搬（Pony 专用） |
| 画师裸名 | `@画师 名`，且底模认识才有效 |

## 13. 来源

- `https://huggingface.co/circlestone-labs/Anima`
- `https://docs.comfy.org/tutorials/image/anima/anima`
- `https://invoke-ai.github.io/InvokeAI-7/users-guide/models/local-models/anima/`
- `https://api.civitai.com/ecosystems/anima`
- `https://www.mage.space/models/anima/prompting-guide`
- 本地：`project\docs\提示词配套_Anima-Base-v1.0.txt`
- 本地：`project\docs\提示词配套_Anima-2.9B-preview-v1.txt`
- 本地：`project\docs\Anima Base提示词中文说明.txt`
- 本地：`project\docs\约稿感解决方法调研_261125.md`
- 本地：`project\【t2i生动化与打标v3】交接文档.md`

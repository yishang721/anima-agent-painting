# WD14 渲染维度判别、机械去重与文字区域探测

> 从 `SKILL.md` §4b–§4d 提纯移出（逐字保留参数表、规则映射与阈值）。

### 4b. 渲染维度判别（**WD14 打不出来的那一维**）

Anima 官方规范把「光线 / 阴影 / 质感 / 氛围」列为**独立段落**，而 WD14 的 Danbooru 词表**只覆盖一半**。
两个实测定论要分清：
- 2026-10-28 反向打标：厚涂成图与源图的标签差集只有 `red_eyes` + `closed_mouth`，**质感和氛围一个词都没有**；
- 2026-10-31 三张源图：WD14 **确实会吐光向词**（`sunlight` / `sidelighting`），所以别再说"一个光效词都没有"；
- 所以口径是：**光向有时能白捡（顺手去重即可），质感 / 氛围必须靠渲染线补**。
「画面怎么画的」这一维因此仍要单独判，**两条路，按快慢分档：**

| 路线 | 工具 | 单张耗时 | 实测判别力（8 张已知真值图） |
|---|---|---|---|
| **① 像素法（默认）** | `scripts\render_metrics.py` | **0.08 秒**（8 张 0.6 秒） | 生成图上**比 35B 还准**：旧基线 4/4、T5b 3/3、T6e 4/4 全中；只有**真实照片**会被噪声干扰 |
| ② 模型法（兜底） | `scripts\render_probe.py`（本机 Qwen-VL） | **36~66 秒** | T5b 3/4、旧基线 3/5；**会把有渐变的 T5b 说成 hard、把平涂基线说成 directional** |

**① 像素法（推荐默认）**：零模型、纯 numpy，测 5 个可机械判读的指标
（平坦区占比 / 过渡占比 / 边缘锐度 / 背景色阶 / 光方向 R²），按**固定映射表**译成 Anima 词组。

```bash
# 出 KEY:value 文件（与模型探针同格式）
"$PY" "$SKILLS/scripts/render_metrics.py" --kv "<渲染维度.txt>" "<图>"
# 再合并（同一套映射表、同一套「宁缺勿造」）
"$PY" "$SKILLS/scripts/merge_dual_tag.py" --wd14 "<标签.txt>" --aux "<渲染维度.txt>" \
      --aux-kind render --mode character --with-anchor --out "<合并.txt>"
```

- **宁缺勿造**：落在中间区间的值**不写**，宁可少写也不写错（写错比不写更伤画面）。
- 阈值：背景色阶 ≥18 → gradient background / ≤14 → simple background；
  平坦区 ≥28% → cel shading / ≤24% → soft gradient shading；
  光方向 R² ≥0.09 → directional lighting / ≤0.03 → even flat lighting；
  过渡占比 ≥58% → visible texture / ≤52% → clean flat color fill。
- ⚠️ **像素法的已知边界**：**真实照片 / JPEG 压缩噪点重的图**会被噪声干扰（源图 `2020-11-05(2).jpg` 就被判错：
  平坦区 28.2% → 误判 cel shading、光方向 R² 0.014 → 误判 even flat lighting）。
  **但这不影响主场景**：
  - **从零做新图**（自我修正回路）的输入是**我们自己出的 PNG**（无压缩噪声）→ 像素法直接可用；
  - **仿图走 i2i** 时，光影本来就由底图继承，**不需要额外判渲染维度**；**已定：渲染维度不进仿图默认管线**（项目负责人 2026-10-29），只用于「从零做新图」。
  - 真要判一张噪点重的图，才用模型法兜底（且要给足 max_tokens，否则思考吃满、正文为空 —— 实测源图 81 秒输出空）。

**② 模型法（兜底）**：本机 VL 判渲染维度。

| 模型 | 实测判别力 | 结论 |
|---|---|---|
| **JoyCaption Beta One**（llama.cpp 7897） | ❌ 对四张已知真值的图给出**逐字相同**的回答（连有渐变背景的 i2i 成品都判成 flat solid color block） | **判不了渲染层**，只对内容层有用 |
| **Qwen3.6-35B-A3B**（llama.cpp 8083，VL） | ✅ 能判，但比像素法慢 500 倍且更不准 | 仅作兜底 |

```bash
# ① 本机 VL 判渲染维度（先起 Qwen，跑完停掉再起 ComfyUI —— 8G 显存不能同时载）
"$PY" "$SKILLS/scripts/render_probe.py" --image "<源图>" --out "<渲染维度.txt>" --port 8083
# ② 机械合并
"$PY" "$SKILLS/scripts/merge_dual_tag.py" --wd14 "<标签.txt>" --aux "<渲染维度.txt>" \
      --aux-kind render --mode character --with-anchor --out "<合并.txt>"
```

- ⚠️ **启动参数必须照抄现役启动器** `LLM\启动眼睛-统一.bat`（profile [1]）：
  `-ncmoe 36 -fa on -ctk q8_0 -ctv q8_0 -np 1`。
  **漏掉这三个 = 慢 30 倍**（5.4 tok/s vs 34~39 tok/s）。
  已封装为 `ai-lora\_raw_work\仿图批量_261027\t2i_tuning\_start_qwen_fast.ps1`。
- ❌ **别用 `--reasoning-budget 0`**：实测该档会让模型**退化去回抄问题**（把题干当答案输出），
  判渲染维度不可靠。thinking ON 才可用。
- ⚠️ **8G 显存铁律**：ComfyUI 与本地 LLM **不能同时加载**。顺序必须是
  **起 LLM → 跑探针 → 停 LLM → 起 ComfyUI → 出图**。启动脚本：
  `_start_qwen_fast.ps1`(8083) / `_start_joy.ps1`(7897) / `_start_comfy.ps1`(8188)。
- **网上没有更强的打标器**：WD14 v3 家族天花板仍是 eva02-large（F1 0.4772），社区的「双打标器」方案
  （WD14 + JoyTag 取并集）**全是内容维度**，而渲染维度是 Danbooru 词表的**结构性缺失** —— 换打标器补不上。

### 4c. 机械去重（2026-10-31 定档）

实测三张源图（36 / 47 / 52 条）合并后降到 30 / 32 / 41 条（style 模式）。重复来自两层：
**WD14 自己吐的父子标签**（`cat_ears`+`animal_ears`、`white_shirt`+`shirt`）+ **双线合并的同轴词**（`sunlight` 旁再写 `directional lighting` / `rim light`）。
全部由 `tag_to_prompt.py` / `merge_dual_tag.py` 自动处理，**不人工删词**：

| 表 | 规则 | 例子 |
|---|---|---|
| 蕴含（子→父） | 子在场就删父 | `cat_ears` 在 → 删 `animal_ears`；`white_shirt` 在 → 删 `shirt`；`pendant` 在 → 删 `necklace` / `jewelry` |
| 同义组 | 组内按**写死的优先序**留一个 | `soda_can / drink_can / can` → 留 `soda_can`；`white_hair / grey_hair` → 留 `white_hair` |
| 互斥组 | 证据优先 | `1boy`/`male_focus` 在 → 删所有 `*_girl`；`multicolored_eyes` 在 → 删单色瞳 |
| 真假耳互斥 | 真耳在场 → 删 `fake_animal_ears` | `cat_ears` + `fake_animal_ears` 不能并存 |
| 昼夜互斥 | 夜色证据在场 → 删 `blue_sky` / `day` | `starry_sky` 在 → 删 `blue_sky` |
| 渲染轴互斥 | WD14 已有该轴就不追加 | 有 `sunlight`/`sidelighting` → 渲染线的 `directional lighting` **和 `rim light` 都不加**；有 `visible brush strokes` → 不加 `painterly` |
| 置信度分档 | 同名 `.hi.txt` 在场时先分胜负 | 白发/灰发两标时以高阈值那一遍为准 |

- 水印/文字/日期类（`twitter_username` / `web_address` / `watermark` / `signature` / `logo` / `text` / `english_text` / `date` / `timestamp` …）默认**任何模式都删**：2026-10-31 实测 `twitter_username` 被当内容词写进正向，**等于教模型出水印**；日期戳同理，far 档尤其会把训练集里的日期复现出来。
- ⚠️ **「一律丢」的适用边界（2026-10-31 项目负责人指出）**：这套只在**没挂现成画师档、且画面不需要出字**的阶段成立。后期一旦要挂画师档 / 用触发词，或要让图里出现文字，`text` / `english_text` / `artist_name` 被无条件丢掉就会**反向压掉风格触发词**。届时改用 `--allow-text`（`tag_to_prompt.py` 与 `merge_dual_tag.py` 都支持）保留这组文字类标签，水印本体与日期戳仍照丢；**同时负向里的 `text, watermark` 要相应拿掉**，否则正向留、负向压，互相白斗。
- **按区域判文字/水印已落地**（2026-11-15）：本地 `text_probe.py` + Manga109 YOLO26s-seg 直接给出每张图的 `text` 面积占比、`balloon` 占比、`frame` 数，不再靠猜。详见 4d。
- 质量词（`blurry` / `jpeg_artifacts`）也删——负向里已经有了，正向再写会互抵。
- 删完不补词、不改写、不重排（仍守「机械过滤」）。
- 要扩表就改 `tag_to_prompt.py` 的 `IMPLIES / ALIAS / PREFER`，**别在提示词里手改**；互斥组分不出胜负时先看 `.hi.txt` 置信度档。

### 4d. 文字区域探测（2026-11-15 新增，**用来替代"看图判断有没有字"**）

WD14 只给「画面有文字」这个布尔判断，且会被 4c 的丢弃表删掉；它**不给位置、面积、也不分气泡内外**。本地检测模型补上这一维，全程不下判断、不产图。

| 项 | 值 |
|---|---|
| 脚本 | `scripts\text_probe.py` |
| 模型 | `…\ai-lora\models_绘图线\manga_text_yolo\best.pt`（Manga109 YOLO26s-seg，MIT，22.35 MB，三类无内容审查） |
| 类别 | `frame`（宫格）/ `text`（**所有可见文字，含气泡外悬浮字**）/ `balloon`（气泡） |
| 输出 | 逐文件 `text_pct` / `balloon_pct` / `n_text` / `n_balloon` / `n_frame` → JSON + 分档表 |

```bash
"$PY" "…\skills\comfyui-fangtu-i2t2i\scripts\text_probe.py" --dir <图片目录> --out <probe.json>
```

**两处用法**

1. **训练集清洗**（交给 `comfyui-lora-train` 第 1d 步）：**只看 `text_pct`**——`<1%` 视为无字，`1-3%` 少量（保留并确认 caption 有 `text`），`>6%` 大面积（移出或先擦）。`n_frame` 不参与筛选（见下方警告）。
2. **仿图成品验收**（本技能第 9 步）：成品跑一遍，`text_pct > 0.5%` 即判定**字泄漏**（源图无字却出了字，或水印没压住），直接标为重抽候选，不用靠眼睛看图。

- 只跑数值，不输出任何标注图；不看画面、不做内容判断，符合"不读图"铁律。
- `imgsz 1280` 是默认值；图特别大或框特别密时 NMS 可能报 `time limit exceeded`，属提示不影响结果。
- 置信度 `conf 0.25`，`text` 类偏保守：宁可少报，避免把网点纹理当字。
- ⚠️ **`n_frame` 不可信（2026-11-15 项目负责人判图）**：584 张被判宫格，他逐一看过「全是正常的」——`frame` 类在非漫画插画上会把边框、分镜线、人物轮廓误认成宫格。**只信 `text_pct`**：它与 WD14 的 `text` 标签在 1594 张上交叉吻合 98.7%（388 vs 383）。`n_frame` / `balloon_pct` 仅作参考，不据此筛图。




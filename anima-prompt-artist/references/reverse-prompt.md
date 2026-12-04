# 批量反推喜欢的图（提示词库流程）

> 目标：把「喜欢」拆成可复用的提示词库与模板，不是把每张图重画一遍。
> 纪律：先出库，不先出图；读图结论只作候选；判图权在项目方。

## 0. 输入与输出

**输入**

- 一个文件夹的喜欢图（10–20 张起步，越多越稳）。
- 可选：项目负责人的口头偏好（喜欢哪几张、喜欢哪一点）。
- 可选：是否允许 agent 逐张读图；默认只跑机械打标。

**输出**

```
反推_<YYMMDD>\
├── manifest.tsv          # 序号、文件名、尺寸、比例、MD5、标签文件
├── images\               # 只读副本
├── tags\                 # WD14 *.tags.txt
├── render\               # render_metrics 的 KEY: value
├── library\
│   ├── prompt_library.md # 每张图的三层提示词
│   ├── clusters.tsv      # 五轴聚类
│   └── templates.md      # 5–10 个可复用模板
└── run_log.md            # 参数、命令、结果、未决项
```

**两条硬规矩**

- 打标源必须是原始素材图；不许拿本线出过的仿图/成品图当源（模型画风痕迹会被写回提示词）。
- 只有反推任务允许读 `*.tags.txt`；仿图线与训练线的 `.txt` / `.hi.txt` 仍按项目硬禁不读。

## 1. 建工作区与去重

```powershell
$SRC = "<喜欢图文件夹>"
$WORK = "<过程区>\反推_<YYMMDD>"
New-Item -ItemType Directory -Force "$WORK\images", "$WORK\tags", "$WORK\render", "$WORK\library" | Out-Null
Copy-Item "$SRC\*" "$WORK\images\" -Recurse
```

> 以下命令默认在同一 PowerShell 会话里连续跑；换会话先重设 `$PY` / `$WORK` / `$SKILL`。

用 MD5 去重，保留第一份；重复图只在 `manifest.tsv` 里记一行 `duplicate_of`。

## 2. WD14 打标（内容维度）

```powershell
$PY = "<DRAW_ROOT>\sd-webui-aki\anima-stack\lora-scripts-v1.12.0\venv\Scripts\python.exe"
$TAGGER = "<DRAW_ROOT>\sd-webui-aki\anima-stack\lora-scripts-v1.12.0\scripts\stable\finetune\tag_images_by_wd14_tagger.py"
$MODEL = "<DRAW_ROOT>\sd-webui-aki\anima-stack\lora-scripts-v1.12.0\wd14_tagger_model"

& $PY $TAGGER "$WORK\images" --repo_id SmilingWolf/wd-eva02-large-tagger-v3 `
  --model_dir $MODEL --onnx --batch_size 4 --thresh 0.35 --remove_underscore `
  --character_tags_first `
  --undesired_tags "watermark,text,signature,artist_name,username,logo,english_text,commentary" `
  --caption_extension .tags.txt

Get-ChildItem "$WORK\images" -Filter *.tags.txt | Move-Item -Destination "$WORK\tags"
```

- 本机已切 eva02-v3；不要换回 v2。
- 标签出来直接收，不做逐条人工复验；后面只做机械归一化。
- 水印/文字/日期默认丢；要保留文字时，把 `--undesired_tags` 里的 `text,english_text` 去掉，并把负向里的 `text` 拿掉。`--allow-text` 是 `tag_to_prompt.py` 的开关，不是这个打标脚本的。

## 3. 补渲染维度（光影/笔触/背景）

WD14 词表没有「怎么画的」这一维，用像素法补：

```powershell
$SKILL = "<SKILLS_DIR>\anima-prompt-artist"
$RM = "$SKILL\..\comfyui-fangtu-i2t2i\scripts\render_metrics.py"

Get-ChildItem "$WORK\images" -File | ForEach-Object {
  & $PY $RM --kv "$WORK\render\$($_.BaseName).txt" --emit $_.FullName
}
```

- 输出是 `KEY: value`，可直接并进提示词。
- ⚠️ 映射词不全在词库：`directional lighting` / `visible texture` / `painterly brushwork` 三个都查不到（实测 MISSING）。进 `hard` 前必须过 `lookup_tag.py`，查不到就换 `hard light` / `sunlight` / `light rays`，或写进 `nl`。
- 真实照片/重颗粒图会被噪声干扰，这种图改用 `render_probe.py` 兜底。
- 渲染维度只补光/材质/背景，不替代构图。

## 4. 可选：逐张读图（需项目负责人点名）

只有项目负责人说「读这批」才做。每张只记五栏，不写长篇：

```
构图：主原型 + 次要手法
景别/机位：close-up / upper body / ... ；from ...
光：方向 + 色温 + 硬/软
空间：前景 / 中景 / 背景各是什么
情绪/事件：一句话
```

- 读图结论标 `[样例]`，不是实测。
- 不猜画师身份；只写可见风格语法。
- 不把背景颜色当画风：纯黄底、纯白底通常是提示词，不是风格。

## 5. 归一化（转 Anima 方言）

按顺序过：

1. 小写；下划线转空格；`score_*` 除外。
2. `score_8_up` → `score_8`；`year_2025` → `year 2025`；`rating_safe` → `safe`。
3. 丢弃：`watermark` / `text` / `signature` / `artist name` / `username` / `logo` / `english text` / `commentary` / `dated` / `date` / `timestamp` / 网址。⚠️ `dated` 是漏网常客（2026-11-27 实测：混进正向就教模型画日期戳）。
4. 丢弃 Pony 专用：`source_anime` / `source_cartoon` / `rating_*`。
5. 同义合并：`hand_on_hip` / `hands_on_hips` 只留一个；`looking_at_viewer` 转 `looking at viewer`。
6. 互斥处理：`from behind` 与 `looking at viewer` 冲突，改 `looking back`；`full body` 与 `close-up` 二选一。
7. 身份锚保留：发色、瞳色、发型、兽耳、光环、标志服装；不因「画面里小」就丢。
8. 查不到的复合概念写进 `nltags_block`，不伪造 tag。

## 6. 五轴聚类

| 轴 | 取值示例 |
|---|---|
| 主体 | 单人少年 / 双人 / 多人 / 无人场景 |
| 景别 | 特写 / 半身 / 七分身 / 全身 |
| 场景容器 | 卧室 / 浴室 / 海边 / 森林 / 走廊 / 教室 |
| 光影 | 晨光 / 逆光 / 霓虹 / 雨天 / 水下 |
| 画风倾向 | 软厚涂 / 低饱和电影 / 漫画分镜 / 水彩绘本 |

每组至少 3 张才配叫「模式」；不足 3 张的放「单张观察」，不硬提炼模板。

## 7. 每张图的三层条目

`library\prompt_library.md` 每条固定格式：

```
## 012  文件名
聚类：单人少年 / 半身 / 卧室 / 晨光 / 软厚涂
hard：1boy, solo, original, white hair, cat ears, halo, ...
soft：sleepy half-open eyes, hand to mouth, soft morning light, ...
nl：He sits on the bed with his knees drawn up, one hand covering a yawn,
    while the curtain light cuts across his shoulder.
confidence：hard 高 / soft 中 / 构图 低（未读图）
```

- `confidence` 必须写：哪些来自 WD14，哪些来自渲染读数，哪些是推断。
- 每张条目不超过 8 行；长分析放 `run_log.md`。

## 8. 提炼模板（5–10 个）

模板不是「一张图的复制」，是「一类图的骨架」。固定格式：

```
模板名：雨窗半身
适用：单人、情绪、竖幅
构图：frame within frame + blurry foreground
硬标签：1boy, solo, original, short black hair, ..., rain, window, upper body
软短语：forehead against rain-streaked glass, quiet longing, cool palette
自然语言：He rests his forehead on the window while rain draws lines
          between him and the city.
负向：基础串 + blurry face
可变槽：发色 / 瞳色 / 窗外的城市或森林 / 雨量
```

模板命名建议：

- `晨光床面半身`
- `雨窗情绪半身`
- `夏日水边全身`
- `森林故事书多人`
- `低饱和走廊全身`
- `POV 手部接触特写`
- `动态持物全身`
- `无人场景横图`

## 9. 验收（先小样，不批量）

1. 选 2–3 个模板，各出 1 张，固定 seed。
2. 项目方判定：构图对不对、画风像不像、完成度够不够。
3. 判过再扩；判不过先改模板，不要靠抽 seed 掩盖结构问题。
4. 记录：模板名、seed、底模、风格档、画幅、读数、判图结论。

## 10. 反推的已知坑

| 坑 | 后果 | 对策 |
|---|---|---|
| 把 WD14 tag 当构图 | 出来还是站桩 | 构图靠 12 原型 + LLLite |
| 把背景色当画风 | 风格学歪 | 纯色底通常是提示词，不是风格 |
| VLM 误判 | 折扇看成刀、正常看成崩坏 | 只作候选，项目方判定 |
| 画师名瞎猜 | 底模不认识，空词 | 查 WD14 artist；不认识就删 |
| 多张图混成一个模板 | 风格互相打架 | 先按五轴聚类，再提炼 |
| 只留「好看」的图 | 样本偏置 | 保留失败/普通图作对照 |
| 反推阶段就批量出图 | 浪费时间与显存 | 先出库，判过再出图 |

## 11. 来源

- `project\docs\打标模型对比_261027_15张抽样.md`（eva02-v3 口径）
- `project\【t2i生动化与打标v3】交接文档.md`（双打标、渲染维度、读数边界）
- `comfyui-fangtu-i2t2i\references\新图创作用词库.md`（从零做图的动作/服饰/构图）
- `https://github.com/GUntilB/Anima-Prompt-Generator`（LLM 出 tag + 词典校验 + 固定组序）
- `https://github.com/ShiroEirin/comfyui-good-anima`（情境因果 → 三层 prompt）

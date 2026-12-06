# 现成工作流 + 空白启动脚本

这一目录给**愿意自己写提示词**、但不想从零搭 ComfyUI 画布的人。五张 JSON 是本仓库技能集实跑沉淀的主力工作流，直接拖进 ComfyUI 即可用；启动脚本是脱敏空白模板，填自己的路径即可。

> 提醒：工作流只是「画布」，还要按 [主 README](../README.md) 配好 Anima 底模与 LoRA 才能出图。零基础的先看主 README 的「这是给谁的」。

## 五张工作流

| 文件 | 用途 | 上手要点 |
|---|---|---|
| `从零出图_推荐档位.json` | 纯文字从零创作（t2i）主力 | 1088×1904 / 30 步 / CFG 4.0 / `dpmpp_2m_sde_gpu`；只改绿色「正向提示词」框 |
| `人物迁移_双参考_SnapRefSimple.json` | 拿现有好图换 OC 身份（稳态默认） | 1 张同姿态全身(1.0) + 1 张领口特写(0.8)，不挂角色 LoRA |
| `人物迁移_多特写拼图_SnapRefStitch.json` | 3+ 张特写拼图，保 4 画风 LoRA | `multi_layout=stitch`，自动拼 1.0 MP；8G 约 80 秒 |
| `区域重绘_换装修手脚扩图.json` | 换衣 / 修手脚 / 扩图（局部重绘） | `denoise 0.9`，微调脸手降到 0.55~0.7；mask 白=重画 |
| `anima_28层_turbo少步.json` | 快速盲抽构图草稿 | 8~12 步，CFG 必须改 1；负面无效，约束写正面 |

## 空白启动脚本

`启动ComfyUI_空白模板.bat` —— 把 `set "H3_DIR=<COMFY_SUITE>"` 里的 `<COMFY_SUITE>` 换成你本机 ComfyUI 整合包路径，双击即用。代理探测逻辑保留：代理在线就走它下载预处理权重，离线自动切本地缓存，不会卡死。

## 提示词从哪来

- 抄词改词：看 [Anima 方言规则](../anima-prompt-artist/references/anima-dialect.md)（如何把在线词典的标签改成 Anima 写法）。
- 查词：`anima-prompt-artist/scripts/lookup_tag.py` 查 v3 + 魔导书 + WD14 三库。
- **推荐在线词典**：[法典图鉴 · NovelAI 提示词](https://novelai.quicktagcloud.com) —— NovelAI v5 画师词典 / 画风组词典，可按标签检索并一键复制；词表来源见 [AgIzT/NovelAI-Tag](https://github.com/AgIzT/NovelAI-Tag)。把抄来的 `artist:foo_bar` 改成 Anima 的 `@foo bar`、`{}`/`w::` 改成 `(tag:1.2)` 即可迁移。

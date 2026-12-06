# 外部知识依赖与第三方资产

这套技能的提示词工作依赖两份外部知识文件。它们**未随本仓库打包**——因为版权归第三方，且其中一份含可在线获取的最新数据。请按本页自行准备。

---

## 1. Anima 提示词中文说明

- **文件名**：`Anima Base提示词中文说明.txt`
- **性质**：第三方 Anima 提示词生成 Agent 系统指令的中文翻译件。
- **内容**：Anima 专用提示词规则、12 构图原型、8 风格路线、质量前缀、反人机负向词、@画师语法。
- **被谁引用**：`anima-prompt-artist`（方言、构图库、导演模式等多处）、`comfyui-fangtu-i2t2i`（新图创作用词库）。

### 为什么未打包
翻译件版权归原作者，本仓库无法确认其再分发许可。为避免侵权，不随包分发。

### 如何自备
1. 这份文档通常随 Anima 模型生态的中文资料包分发，可在 Anima 模型发布页、相关社区教程中查找。
2. 拿到后放到你配置的 `<DRAW_ROOT>/sd-webui-aki/anima-stack/project/docs/` 下（或用 `setup.py` 改指向你的实际位置）。
3. **等效替代**：技能里的 `references/anima-dialect.md` 已归纳了这份文档的核心规则（方言对齐、层数生态、提示词顺序、构图原型），不装原文件也能工作，只是细节较少。

---

## 2. NovelAI 提示词魔导书（tag 生成器）

- **性质**：第三方开源项目 **NovelAI-tag-generator**，作者 WolfChen1996。
- **上游地址**：https://github.com/WolfChen1996/NovelAI-tag-generator
- **本地形态**：单文件 `index.html`，内含 tag 词表（环境 / 装饰 / 动作 / 服装 / 袜腿等分类）。
- **被谁引用**：`anima-prompt-artist` 的 `magic_book.py` / `lookup_tag.py` 与词库文档；`comfyui-fangtu-i2t2i` 的用词库。

### 为什么未打包
- 该项目版权归原作者，应尊重其许可证与署名。
- 文件含外部资源链接与前端代码，非本项目原创内容。
- tag 词表会随社区更新，上游版本更新更及时。

### 如何自备
1. 从上游仓库获取 `index.html`：https://github.com/WolfChen1996/NovelAI-tag-generator
2. 放到你配置的 `<DRAW_ROOT>/tools/AI绘画提示词魔导书/index.html`（或直接改 `lookup_tag.py` / `magic_book.py` 里的路径）。
3. 技能脚本 `lookup_tag.py` 会按三库查词：v3 生成器 + 魔导书 + WD14 标签表。少魔导书这一库，查词结果会少一部分但仍可用。

> 数据版权另注：该词表整理自 Danbooru / NovelAI 的社区标签，使用时应遵守相应来源条款。

---

## 3. 推荐在线词典：法典图鉴 · NovelAI 提示词

写提示词时想查画师名 / 画风组 / 标签怎么写，推荐这个在线词典——图文并茂、按标签检索、点一下就复制，比翻纯文本词表直观。

- **在线站**：https://novelai.quicktagcloud.com
- **源码仓库**：https://github.com/AgIzT/NovelAI-Tag
- **用途**：`anima-prompt-artist` / `comfyui-fangtu-i2t2i` 的查词参考。抄到的 NovelAI 写法按 [Anima 方言](../anima-prompt-artist/references/anima-dialect.md) 改写：`artist:foo_bar` → `@foo bar`，`{}` / `w::` → `(tag:1.2)`。
- **为什么不打包**：
  - 仓库代码是 MIT，但**词条原文归各原编纂者**，本项目无权转授；
  - 数据汇编（schema / 分类 / 稳定 ID / 目录树）© AgIzT，**未经许可不得再分发**；
  - 词表随社区更新，在线站更及时。
- **自备方式**：直接用在线站即可，无需安装。想要离线版可从仓库 Releases 下载「法典图鉴本地版」，按上游说明部署；本仓库不分发任何词条数据。

> 相关现成工作流见 [`workflows/`](./workflows/README.md)，含启动脚本空白模板。

---

## 附：技能自带的可独立使用部分

即使不装以上两份外部文件，以下内容在本仓库内自足：

- `anima-prompt-artist/references/anima-dialect.md`：Anima 方言核心规则归纳
- `anima-prompt-artist/references/childlike-charm.md` 等词典：已实查的 tag 与写法
- `anima-prompt-artist/references/verdict-log.md`：判词库与技术归因
- `anima-prompt-artist/scripts/prompt_lint.py`：提示词自检（不依赖魔导书）
- `comfyui-fangtu-i2t2i/scripts/tag_to_prompt.py`：WD14 标签转提示词（不依赖魔导书）

魔导书主要服务于**查词确认**（某个 tag 是否存在），属于增强而非必需；提示词说明属于**背景知识**，其要点已被方言文档覆盖。

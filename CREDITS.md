# 致谢与权属声明

本仓库采用**双层权属**：仓库原创部分与各引用部分分别声明，互不覆盖。
原创部分按 [LICENSE](./LICENSE) 的 MIT 许可；引用部分按各上游要求执行。

## 体系归属层（原创）

本技能集的方法论、流程编排、脚本、判词库、规则归纳，由本项目基于一条真实 AI 绘画生产流水线的实测经验构建。除下方列明的第三方内容外，均属原创。

配套发布流程技能 `skill-opensource-release` 的方法论同属原创，其"七步流程 + 双向同步纪律"来自本项目多次开源实践的经验固化。

## 内容上游层（引用）

所有引用均为**思想引用或格式兼容**，未复制上游正文或代码进入本仓库。

### 模型与运行环境

| 被引内容 | 来源 | 使用方式 | 许可 |
|---|---|---|---|
| Anima 模型 | [circlestone-labs/Anima](https://huggingface.co/circlestone-labs/Anima) | 使用其模型生态，本仓库不含权重 | 见模型发布页 |
| ComfyUI | [comfyanonymous/ComfyUI](https://github.com/comfyanonymous/ComfyUI) | 作为出图运行环境，不含其代码 | GPL-3.0 |
| NovelAI tag 生成器（魔导书，未打包） | [WolfChen1996/NovelAI-tag-generator](https://github.com/WolfChen1996/NovelAI-tag-generator) | 思想引用：tag 分类法与查词机制；脚本按来源格式调用 | 见上游仓库；词表整理自 Danbooru / NovelAI |
| 法典图鉴 · NovelAI 提示词（外链推荐，未打包） | 站点 [novelai.quicktagcloud.com](https://novelai.quicktagcloud.com) · 仓库 [AgIzT/NovelAI-Tag](https://github.com/AgIzT/NovelAI-Tag) | 只做外链推荐：提示词查词与画师/画风词典参考；本仓库不复制其词条或数据 | 代码 MIT；词条原文归各原编纂者；数据汇编 © AgIzT 不得再分发 |
| Danbooru / NovelAI 标签体系 | [Danbooru](https://danbooru.donmai.us/) · [NovelAI](https://novelai.net/) | 标签词表的社区来源 | 见各站条款 |
| controlnet_aux（DWPose / 线稿预处理） | [lllyasviel/ControlNet-aux](https://github.com/lllyasviel/ControlNet-aux) | 作为姿态 / 线稿预处理依赖，不含其代码 | Apache-2.0 / 见上游 |
| SAM3 | SAM 系列分割模型 | 文本分割依赖，不含其权重 | 见上游模型页 |

### 提示词方法论

| 被引内容 | 来源 | 使用方式 | 许可 |
|---|---|---|---|
| Anima 提示词中文说明（未打包） | 第三方 Anima 提示词 Agent 系统指令的中文翻译 | 思想引用：构图原型、风格路线、正负向顺序归纳进 `anima-dialect.md` | 原作者版权，未获再分发授权，故不打包 |
| Anima 官方提示词文档 | [ComfyUI 官方文档](https://docs.comfy.org/tutorials/image/anima/anima) | 规则核对与方言对齐 | 见官方文档 |
| Anima Prompt Generator | [GUntilB/Anima-Prompt-Generator](https://github.com/GUntilB/Anima-Prompt-Generator) | 思想引用：LLM 出 tag + 词典校验 + 固定组序 | 见上游仓库 |
| comfyui-good-anima | [ShiroEirin/comfyui-good-anima](https://github.com/ShiroEirin/comfyui-good-anima) | 思想引用：情境因果 → 三层 prompt | 见上游仓库 |
| Mage.space Anima 提示词指南 | [Mage.space](https://www.mage.space/models/anima/prompting-guide) | framing / pose / light 的写法参考 | 见上游页面 |
| Anima API 生态说明 | [Civitai API](https://api.civitai.com/ecosystems/anima) · [InvokeAI 文档](https://invoke-ai.github.io/InvokeAI-7/users-guide/models/local-models/anima/) | 模型生态背景 | 见各文档 |
| 提示词扩展模板 | [krea-ai/krea-2](https://github.com/krea-ai/krea-2) `expansion.txt` | 思想引用：grounded phrasing 关系链写法（Apache-2.0） | Apache-2.0 |

### 工作流方法来源

| 被引内容 | 来源 | 使用方式 |
|---|---|---|
| 对抗式审查方法 | 《分享两个私藏的神级prompt》数字生命卡兹克 [B23 视频](https://b23.tv/PA1HtMO)（BV1Dvut6sEa5）01:27-02:19 | 思想引用：切换攻击者身份自攻自防找漏洞 |
| 第一性原理复查 | 同上视频 00:50-01:19 | 思想引用：放下经验回到本质重新推导 |
| 儿童绘画发展心理学 | Winnicott 过渡性客体理论、Lowenfeld 儿童美术发展阶段 | 思想引用：`childlike-charm.md` 发展心理学增补段的理论背景 |

> 上游内容均**未复制正文或代码**；如某个来源的许可发生变化，请以其官方最新声明为准。未打包资产的自备方法见 [THIRD_PARTY.md](./THIRD_PARTY.md)。

## 待确认事项

1. 若后续取得第三方再分发授权，需补三处留痕：本页 + SKILL 内嵌声明 + commit 记录。
2. 鸣谢条目按上游公开信息整理，发布前请项目方核对链接有效性与许可标注。

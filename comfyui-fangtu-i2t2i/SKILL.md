---
name: comfyui-fangtu-i2t2i
description: 拿源图当「图纸」批量仿图（主路径 i2i denoise 0.65，OC 迁移走 SnapRef 双参考/Stitch）。开跑前必先问「单一画风还是融合画风」并一次问清五类配置（t2i/i2i、底模、角色档、画风档、其他档），先读 `<模型>.txt` 取触发词，再走 WD14 打标→三段组装→串行出图→拼图交付。
agent_created: true
---

# 仿图（i2t2i）批量流水线

一句话：**先问「单一 / 融合」→ 再问五类配置（默认不替代拍板）→ 读模型说明牌 → 项目负责人给源图 → WD14 打标 + 机械去重 → 串行出图 → 拼图交付 + 清理过程区。**

## 铁律与 Must-not

1. **先问后跑，禁设默认**：先问「画风模式：单一还是融合（7f）」，再问五类配置——**出图路线（t2i / i2i / 各来一张）**、底模、角色档+强度、画风档+强度、其他档+强度（角色之外 LoRA ≤4）。禁止擅自沿用“默认 40 层”。
2. **底模与角色档必须同层同架构**：层数读 safetensors 文件头不看文件名；混层会静默失效（rc=0 但无角色）。
3. **触发词只来自 `<模型>.txt` 说明牌**：不编词、不加说明牌没写的触发词。
4. **有源图首选 i2i（denoise 0.65）**：t2i 仅留给「只要画风不吃构图」场景；i2i `init_image` 须做后缀白名单防指到 `.hi.txt`。
5. **零二次创作、零读图、零改源图**：仿图只按 WD14 + 像素渲染轴出词，不混从零创作词库、不删减动作/景别词、不扫素材库挑图、不写入源图目录；子目录 LoRA 名写**反斜杠 `\\`**。
6. **串行与负向整批覆盖**：8G 卡一次只提 1 个任务；只要本批任一格挂上带字档（`far` / `tiaoliang` / `omurice` / `fangdongye`），整批必须使用「默认串 + 加强无字+手部五连负向」整串覆盖。

## 固定资产与脚本（一律复用，不重造）

| 资产 / 脚本 | 路径 / 说明 |
|---|---|
| 技能目录 & Python | `SKILLS = <SKILLS_DIR>\comfyui-fangtu-i2t2i`｜`PY = <DRAW_ROOT>\sd-webui-aki\anima-stack\lora-scripts-v1.12.0\venv\Scripts\python.exe` |
| 模型目录与说明牌 | `<COMFY_SUITE>\ComfyUI\models\`（`diffusion_models`、`loras` 旁附 `.txt`） |
| ComfyUI 服务与 input/output | `127.0.0.1:8188`（`launch_official.bat`）｜参考图放 `H3\user_data\input\`（非 `ComfyUI\input\`）｜输出在 `user_data\output` |
| 选型与预检脚本 | `scripts/list_options.py`、`scripts/preflight.py`（开跑必跑预检，30 秒） |
| 打标、去重与探测脚本 | `scripts/tag_to_prompt.py`、`scripts/merge_dual_tag.py`、`scripts/render_metrics.py`、`scripts/render_probe.py`、`scripts/text_probe.py` |
| 从零/迁移融合参考 | `<DELIVERY_DIR>\2026\11\261129\从零_workflows_261129.json`、`anima-stack\ai-lora\docs\人物迁移_261206_第二批\角色迁移_工作流_261206.json` |

## 阵营与方言速查（选底模先读对应 `.txt`）

| 阵营 | 默认参数与前缀（`ai-lora\docs\提示词配套_*.txt`） | 负向关键约束 |
|---|---|---|
| **Anima 28L/40L** | `masterpiece, best quality, score_7, safe, newest`；**空格**，`@画师`，`30步 / CFG 4.0`（`dpmpp_2m_sde_gpu` 或 `er_sde` + `simple`） | `score_1..3` 只放负向；禁 `1024²`（40L 严禁） |
| **Illustrious / Pony** | 下划线 `score_9, score_8_up, score_7_up`；`28步 / CFG 5.0`；`sdxl_vae_fp16fix` | SDXL 系勿挂 `fangdongye` Anima 档 |

## 主流程与分支选路表

```text
0. list_options 问清「单一/融合」+ 五类配置 → 1. 读说明牌 → 2. preflight 预检 → 3. 复制指定源图到 selected/
→ 4. WD14 双阈值(.txt=0.25/0.1, .hi.txt=0.40/0.40) + render_metrics + text_probe + 机械去重
→ 5. 组装三段式（前缀 + 身份/触发词 + 标签体） → 6. 选定画幅桶(9:16=720×1280/1088×1904, 2:3=832×1216)
→ 7. 串行出图（i2i d0.65 主路径 / 指定分支见下表） → 8-10. 交付 <DELIVERY_DIR>\<YYYY>\<MM>\<YYMMDD> + 对照拼图 + 清过程区
```

| 任务场景 | 走哪个分支 | 详规与命令查看 |
|---|---|---|
| 渲染维度识别、机械去重表、带字区域探测 | §4b–§4d 标准链路 | `references/wd14-and-render-probe.md` |
| 默认单一档（far / brush3 / tiaoliang）与 t2i T3b 基线 | i2i `d0.65`（或 t2i `dpmpp_2m_sde_gpu`） | `<DELIVERY_DIR>\2026\12\261204` 现行 `fang 1.1+tiaoliang 1.1+wool 0.8+mp 0.5` |
| 多风格融合轮换（主档 1.4+辅 0.7×2+mp 0.5 或 3.5/3.1） | §7f 融合分支（`run_fangtu.py` 最多 6 LoRA） | `references/special-routes-and-snapref.md` |
| **角色跨画风 / OC 迁移** | **双参考 `SnapRefSimple` / 3+特写 `SnapRef stitch OC路线`**（不挂角色 LoRA，同姿态全身+领口特写，禁 `clear` 防透明环） | `references/special-routes-and-snapref.md` |
| 旧换 OC（无参考节点）/ 扩图 / 1:1 改竖幅 / LLLite | §7e / §7g / §7h / §7j 专项配方与排障 | `references/special-routes-and-snapref.md` |

## 收工自检（必过 6 项）

- [ ] 配置与路线上报获批，预检 PASS，`i2i` 产物体积正常（>500 KB）且 `MD5` 可核对
- [ ] 全程**零读图、零读标签、零二创补词**；子目录 LoRA 用反斜杠；带字档全批用加强负向
- [ ] 成果夹只有 `仿_` 成品与 `对照_` 拼图（含 `pixel_diff`），过程区与 `user_data\output` 副本已收清

## 相邻技能分工

- **从零无源图创作**：`anima-prompt-artist`｜**局部重绘/修手脚/扩图**：`comfyui-anima-edit`｜**训练与标定**：`comfyui-lora-train`｜**视频动作迁移**：`comfyui-batch-shot-style-lock`

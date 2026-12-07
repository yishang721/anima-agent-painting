# 配方配置卡 · 画风档位单一真源

> 用途：解决「F 融合配方改了 5 次、跨批不可追溯」。
> 机器真源：`workspace\experiment_dir\recipes.py`（`experiments.py` 的 STYLE、`make_ledger.py` 的台账表头都从这里读）。
> 本文件 = 人读版；两边同源，改配方**先加卡**再改 `DEFAULT`，不要就地改旧卡。

## 现行默认（2026-12-04 项目负责人改：防冻液降档，仿图与从零统一 3.1）

| 配方 id | 档位与强度 | 总权重 | 状态 |
|---|---|---|---|
| **F-261204-定档**（现行） | `stylev2_fangdongye_28_final` @**1.1** ＋ `stylev4_tiaoliang_v4_final` @**1.1** ＋ `wool_style_28_final` @**0.8** ＋ `02_style\anima-base-1-masterpiece-v51` @0.5 | **3.5** | **现行（项目负责人 2026-12-04 定，仿图与从零共用）** |
| F-261207-Batch1（SnapRef 点名） | `stylev2_fangdongye_28_final` @1.25（或 1.2）＋ `stylev4_tiaoliang_v4_final` @0.95（或 0.9）＋ `stylev4_far_tarooo_v4_final` @0.8（或 `wool@0.9`/`far@0.9`）＋ `02_style\anima-base-1-masterpiece-v51` @0.5 | **3.5–3.6** | 261207 SnapRef 拼图批实跑（防冻液+tiaoliang+far 为项目方当晚定选方向） |
| F-261207-Batch2（7 张批） | `stylev2_fangdongye_28_final` @**1.15** ＋ `stylev4_tiaoliang_v4_final` @**1.05** ＋ `stylev4_far_tarooo_v4_final` @**0.85** ＋ `02_style\anima-base-1-masterpiece-v51` @0.5 | **3.55** | 261207 第 2 批 7 张指定配比 |
| F-B-主fang（代码默认值） | `stylev2_fangdongye_28_final` @**1.1** ＋ `stylev4_tiaoliang_v4_final` @**0.9** ＋ `wool_style_28_final` @**0.6** ＋ `02_style\anima-base-1-masterpiece-v51` @0.5 | **3.1** | 261204 被定档取代（当日实测 12 张无一进成品） |
| F-A-主iku（并行对照档） | `stylev2_ikutsukisakito_28_final` @1.4 ＋ `stylev2_fangdongye_28_final` @0.8 ＋ `stylev4_tiaoliang_v4_final` @0.8 ＋ `02_style\anima-base-1-masterpiece-v51` @0.5 | **3.5** | 对照用，未降档；用时须与定档同批对照 |

- **12-04 变更依据**：项目方判定「防冻液的强度好像高了」，且 3.5 正踩叠糊门槛（已知权重和 3.5 易糊，2.8–3.1 边缘锐度全升）。主档 1.4 → 1.1，辅档 0.8/0.8 → 0.9/0.6。
- 旧 3.5 双默认（261202 批 72 张实证版）降为历史卡，勿再直接引用。
- 两条都挂防冻液 → **整批必须用「默认串 + 加强无字负向」**（见 `comfyui-fangtu-i2t2i` SKILL §7b）。
- **主档是谁决定画风归属**（261127c 项目方判定）；pixel_diff / ssim **测不出**画风强弱与归属 → 主档与强度一律以项目方判定图为准。
- 槽位：10 号位 = 角色档（纯画风路线 @0 占位）；11~14 = 主档 + 辅档×2 + masterpiece。**角色档 @0 不计入 ≤2.0 角色+风格红线。**

## 历史配方卡（只留追溯，勿照抄）

| 配方 id | 档位与强度 | 总权重 | 日期 | 批次 | 备注 |
|---|---|---|---|---|---|
| F-B-旧主fang | fang@1.4 + tiaoliang@0.8 + wool@0.8 + mp@0.5 | 3.5 | 2026-12-02 | 仿图 72 张实证 | 12-04 被降档取代 |
| F-A-旧主iku | iku@1.4 + fang@0.8 + tiaoliang@0.8 + mp@0.5 | 3.5 | 2026-12-02 | 同上 | 同上 |

| 配方 id | 档位与强度 | 总权重 | 生效日 | 生效批次 | 备注 |
|---|---|---|---|---|---|
| F-G15-tiaoliang | `stylev4_tiaoliang_v4_final` @1.4 | 1.4 | 2026-11-29 | G1–G15 | 辅档配比未统一记录，复现参数已不可考 |
| F-261201-far | far @1.4 + tiaoliang @0.7 + wool @0.7 + mp @0.5 | 3.3 | 2026-12-01 00:5x | 12-01 凌晨批 | far 训练集带字 → 需加强无字负向 |
| F-261201-brush3 | brush3 @1.4 + tiaoliang @0.7 + wool @0.7 + mp @0.5 | 3.3 | 2026-12-01 深夜 | 12-01 深夜批 | brush3 原作带字/水印 → 需加强无字负向 |
| F-261201-fangdongye | `fangdongye_style_28`（**旧门牌**）@1.1 + tiaoliang @0.9 + wool @0.6 + mp @0.5 | 3.1 | 2026-12-01 晚 | G22–G25 | 当晚权重三调；用的是防冻液旧门牌，非 12-01 新训的 `stylev2_fangdongye_28_final` |
| — 12-02 仿图探索批 | 主档{fangdongye, iku} × 强度{1.0,1.2,1.4} × 辅档两两{3 组} + mp@0.5 | 18 组 | 2026-12-02 | 仿图批量_261202（72 张） | 探索配方，非默认；结论「档位摸清楚了」由项目负责人 22:54 判 |

## 规矩

1. **改配方只改一处**：`recipes.py` 的 `DEFAULT`；旧卡保留不改。
2. **批次开工前在 run_log 顶部写一行**：`配方 id = <id>（recipes.py）· 卡 id = <id>` → 事后可查。
3. **跨批分数不可直接比**：配方/权重/主档任一变了，新旧分数不作对比依据（对照必须同批同配方）。
4. **档位未标定的档**：新训档（fangdongye 2026-12-01、ikutsukisakito 2026-12-02）说明牌写「起点 0.7，扫描 0.7/1.0/1.2/1.5」；**单档强度扫描 ≠ 融合主档强度**，融合位 1.4 属未标定即上量。
5. **档名不可混**：`stylev2_fangdongye_28_final`（新训，12-01）与 `fangdongye_style_28`（旧门牌）是两个文件；主档沿革里写「fangdongye」时要看清楚是哪张卡。
6. **负向按「整批覆盖」**：只要批次挂上任一带水印/带字档 → 全部任务用「默认串 + 加强段」整串覆盖，不按主档逐组判断。

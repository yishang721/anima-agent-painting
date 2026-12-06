# NovelAI 法典复用与 Anima 迁移指南

> **来源**：`https://github.com/AgIzT/NovelAI-Tag`（`quicktagcloud` 发布集 `artist_styles.json` 14,685 位画师 / 40 组 / 10 大画风、`artist_strings.json`、`composition_style.json` 64 构图、`suozhang_nai5.json` 433 场景与配比、`tutorials/style.json` 48 页画风教程）。
> **定位**：解释为什么法典提示词「一复制就几乎一致」，并给出迁移到 Anima（`waiANIMA` / `Anima-Base`）的严格转换规则与已格式化 `@画师` 词典。

---

## 1. 为什么法典提示词「一复制就稳」：四大可复现机制

| 机制 | NovelAI 法典做法 | 在 Anima 上的对应落地与取舍 |
|---|---|---|
| **① 阶梯权重画师串** | 不用单个裸画师名，而是 **1 位主画风锚（0.9~1.5）+ 2~4 位副画风调味（0.5~0.8）**，或用多层括号阶梯权重 | **必须全改 `@画师`（空格、括弧转义）**；⚠️ 本机 **4 层风格 LoRA 固化栈（总 3.3/3.5）** 已经很强，平时不再叠重型画师串，**只在「不挂或减低风格 LoRA」的风格探索/微调路线使用 `@画师` 串** |
| **② 景别机位在叙事内加权锁死** | 在 `composition_style` 中把景别与机位词放进小句并用 `1.3::medium shot, eye-level::` 锁住 | 转为 `(medium shot, eye-level:1.3)` / `(cowboy shot, three-quarter view:1.2)`，放在 `@画师` 之后、服饰背景之前 |
| **③ 媒介质感词 + 年份锚精确塑形** | 用 `flat color, clear lines, sharp outlines`（平涂）、`thick coating, no lineart`（厚涂）、`year 2025/2026`、`colorful lines` 等指定笔触媒介 | Anima 对画风质感词与 `year 2025` / `newest` / `old` / `anime screenshot` 同样敏感；比空洞的 `masterpiece` 有效得多 |
| **④ 对立要素同步进负向** | 随串附带清洗后的负向（如 `logo, watermark, blank page, reference, username, signature` 压参考表和签名） | 并入本机默认加强无字负向；若使用 Turbo（`CFG=1`）则负向无效，改用正面写死对立面 |

---

## 2. NovelAI → Anima 必改四步表（直接复制会失效）

> 来源核对：`site/assets/app/nai-sd.js`（NAI 每层 `{}` × 1.05、`[]` ÷ 1.05）+ `BV15Rpm6nEve` 实测规则：Anima 比 NAI/SDXL 对权重更迟钝，且识别 `@画师` 与空格。

| 原 NovelAI 写法 | Anima 正确写法 | 说明 |
|---|---|---|
| `artist:mika_pikazo` | **`@mika pikazo`** | `artist:` 必须改 `@`，下划线改**空格**（不加 `@` 几乎无效） |
| `artist:ask_(askzy)` | **`@ask \(askzy\)`** | 画师/系列名自带 `()` 必须加反斜杠 `\` 转义，否则被解析成加权 |
| `{{tag}}` / `[tag]` | `(tag:1.103)` → 实操用 **`(tag:1.3 ~ 1.6)`** | `{}` 为 ×1.05、`[]` 为 ÷1.05；Anima 若 `1.2` 不明显大胆上调至 `1.5 ~ 2.0` |
| `0.95::hyulla::, 1.3::raita::` | **`(@hyulla:0.95), (@raita:1.3)`** | 双冒号 `w::tag::` 全部改为 `(tag:w)`，并检查是否有漏掉 `@` |
| 末尾自带 `very aesthetic, amazingly quality` 等 NAI 默认尾串 | 换为 Anima 前缀 `masterpiece, best quality, score_7, safe, newest` | 剔除 NAI 专属质量词与不识别画师（用同 seed 对比加与不加测试收录情况） |

---

## 3. 十大画风 × 40 组代表 `@画师` 速查（已全部转为 Anima 格式）

> 按 `artist_styles.json` 分类整理；画风 LoRA 关掉或降到单档（≤0.6）时，直接从目标质感那一组选 **1 主（1.2~1.5）+ 1~2 辅（0.5~0.8）** 组合测试。

### 3.1 高光二次元 & 亮色日系立绘（亮边明显、层次清楚、配色明快）

| 小组 | 质感特征 | 可直接复制的 Anima `@画师` |
|---|---|---|
| 逆光半厚涂 | 细线+强逆光亮边，明暗反差强 | `@chigusa minori`, `@pro-p`, `@daimaou ruaeru`, `@umibouzu \(niito\)` |
| 光晕半厚涂 | 线与阴影柔和，高光带光晕 | `@mishima kurone`, `@meito \(maze\)`, `@aka \(440626\)`, `@yoshino ryou` |
| 笔触半厚涂 | 强对比下发丝暗部留笔触 | `@momoko \(momopoco\)`, `@foxyreine`, `@fymrie`, `@pibag` |
| 细线薄涂 | 细线利落，兼顾硬边与渐变 | `@ririko \(zhuoyandesailaer\)`, `@deyui`, `@zhengqi zhizi sg`, `@82jhin` |
| 动画平涂 | 轮廓清楚，明暗交界硬、色彩明快 | `@niliu chahui`, `@greem bang`, `@candy moon777`, `@wood cube` |
| 冷暖半厚涂 | 暖亮部配冷阴影，立体扎实 | `@refla`, `@pepperdevil` |
| 柔光薄涂 | 高明度浅亮柔光、细线淡影 | `@child \(isoliya\)`, `@tsunako`, `@panda 90321`, `@touhourh` |
| 高光赛璐璐 | 高饱和、暗部清楚带亮面反光 | `@matsunaga kouyou`, `@treeplanting`, `@langley1000`, `@zhnyy3` |
| 粗线平涂 | 粗重外轮廓与结构线、干脆色块 | `@ta \(tama20150125\)`, `@onka \(aun ka28\)`, `@xter`, `@piripun` |
| 浅影薄涂 | 细线极淡阴影、浅渐变分明暗 | `@rebecca \(keinelove\)`, `@nanashi \(nlo\)`, `@juu p`, `@master m 489` |
| 亮色平涂 | 圆润萌系五官、简洁亮丽平涂 | `@mitarashi neko`, `@harada \(sansei rain\)`, `@kibisake`, `@soshu \(soshuscribbles\)` |

### 3.2 细线日系插画 & 动画角色插画

| 小组 | 质感特征 | 可直接复制的 Anima `@画师` |
|---|---|---|
| 萌系薄涂 | 圆润五官、纤细干净线与柔渐变 | `@kantoku`, `@mauve`, `@nakatokung`, `@kido airaku` |
| 日系赛璐璐 | 线稿利落、阴影硬朗分明 | `@ebifurya`, `@zhnyy3`, `@sikimosh`, `@goyain` |
| 修长二次元 | 比例修长，冷紫暗调+柔细线 | `@zen \(kamuro\)`, `@momo no sukebe`, `@healther`, `@azuuru` |
| 高光半厚涂 | 细线勾边+发丝衣物高光反差 | `@fujima takuya`, `@kase daiki`, `@harimoji`, `@rama \(yu-light8\)` |
| 笔触薄涂 | 偏亮日系水彩感、轻快手绘笔触 | `@hisahiko`, `@cura`, `@piripun`, `@neko daruma` |
| 发光薄涂 | 亮部带一圈光晕的浅渐变细线 | `@izumi tsubasu`, `@march-bunny`, `@tsunako`, `@izumi nanase` |
| 鲜亮薄涂 | 细线利落、亮色块+柔渐变 | `@ruu \(tksymkw\)`, `@hammer \(sunset beach\)`, `@iv \(iv70311741\)`, `@offbeat` |
| 柔焦半厚涂 | 线条隐入柔和明暗、发丝微雾 | `@tsuruse`, `@rino cnc`, `@uenomigi`, `@shunka tunacan` |
| 极细线薄涂 | 发丝衣褶线极细密、细节细腻 | `@meyoco`, `@criis-chan`, `@lack`, `@sagara riri` |
| 渐变薄涂 | 软轮廓配脸/发丝平滑渐变 | `@tirudo29`, `@soshu \(soshuscribbles\)`, `@kibisake`, `@y o u k a` |
| 粗线赛璐璐 | 粗黑线勾勒+硬边阴影块面 | `@bkub`, `@rariatto \(ganguri\)`, `@fanshuimucishen`, `@murio` |

### 3.3 环境光、简约、冷灰、暗底、厚涂与卡通

| 大类 | 小组与风格摘要 | 可直接复制的 Anima `@画师` |
|---|---|---|
| **环境光插画** | 渐变平涂 / 冷调平涂 / 低饱和半厚涂 / 冷光薄涂 / 环境光半厚涂 | `@bow \(bhp\)`, `@wasabi60`, `@ma rukan`, `@syhan`, `@tsukudani \(coke-buta\)`, `@nid417`, `@shirabi` |
| **简约二次元** | 块面平涂 / 极简平涂（大色块、少阴影） | `@ixy`, `@niji \(rudduf232\)`, `@kokosando`, `@watanabe akio` |
| **暗底强对比** | 简约赛璐璐 / 深色薄涂 / 灰调半厚涂 | `@maru \(marg0613\)`, `@neocoill`, `@kutan`, `@aomaru \(shta-chu-jisuiai\)` |
| **冷灰调二次元** | 冷灰薄涂 / 肌理半厚涂 / 冷灰赛璐璐 / 冷灰半厚涂 | `@hews`, `@gotyou`, `@hungry clicker`, `@ebora`, `@chihuri`, `@sheya`, `@ranyu` |
| **厚涂与半写实** | 弱线半厚涂 / 半写实厚涂（弱化线稿、笔触塑形） | `@bigrbear`, `@ritzchrono`, `@stanley lau`, `@mossacannibalis`, `@limgae` |
| **卡通与萌系** | 欧美二次元 / 萌系平涂 | `@akairiot`, `@koyorin`, `@imizu \(nitro unknown\)`, `@ross tran`, `@kurukurumagical` |

### 3.4 可借鉴的多画师混合串配方（已转为 Anima 写法，适配时跳过 4 LoRA 栈或降主档后试用）

- **通透薄涂柔光混搭**：`(@blue gk:0.9), (@ahemaru:0.8), (@ohisashiburi:0.85), @channel \(caststation\), (@yoneyama mai:1.05)`
- **高亮肌理半厚涂混搭**：`(@kobinbin:0.65), (@mochimochi momo:1.2), (@ie \(raarami\):1.5), (@freng:0.5), (@ebora:0.7)`
- **清透日系厚涂暖光**：`(@quasarcake:0.6), (@houkisei:0.6), (@kedama milk:0.6)`
- **萌系质感与锐利五官混搭**：`(@iumu:1.3), @hagi \(ame hagi\)` 或 `(@pottsness:1.1), (@onineko:0.91), (@as109:0.91)`

---

## 4. 笔触媒介 & 构图叙事常用模版（出自 `tutorials/style.json` & `composition_style.json`）

### 4.1 画风控制词组（不依赖画师、直接控媒介）

| 目标画风 | 推荐写进风格段的词组合（已按 Anima 空格与转义改好） |
|---|---|
| **干脆动画平涂** | `flat color, clear lines, sharp outlines`（配粗细：`thick lineart` 或 `thin lines`、`colored lineart`） |
| **无轮廓厚涂** | `thick coating, no lineart, painterly brushwork, cinematic lighting` |
| **传统油画 / 水彩** | 油画：`oil painting \(style\), brush strokes, canvas texture, traditional media`；水彩：`watercolor painting, soft color, wet-on-wet` |
| **水墨 / 铅笔速写** | 水墨：`ink wash painting, negative space, dry brush, monochrome`；线稿：`rough sketch, crosshatching, paper texture, graphite, monochrome` |
| **四格 / 漫画分格** | `4koma, speech bubble, greyscale, monochrome`（⚠ 想要分格时负面**别写** `multiple views`） |

### 4.2 法典式高一致性「机位 + 叙事」写法模板（64 构图精华规律）

法典高一致性句式结构 = **`[具体场所与时间光] + [(景别, 机位:1.2~1.3)] + [具体手/视线动作+神态] + [材质服饰] + [(环境前景特效:1.3~1.5)]`**

- 示例（九份夜巷回眸，Anima 改写版）：
  `narrow old street with stone stairs at night, lantern glow, (medium shot, from above:1.2), turning head over shoulder to look at viewer, holding a hot ceramic bowl with rising steam, warm rim light on wet hair`
- 示例（午后窗边坐姿，Anima 改写版）：
  `quiet classroom by the window in afternoon sunlight, (cowboy shot, three-quarter view:1.2), resting chin on hand while looking outside, dappled light across the wooden desk, shallow depth of field`

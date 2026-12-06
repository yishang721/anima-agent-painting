# 标签库（按画面维度）

> 这是候选词表，不是保证。写进 `hard_tags` 前先用 `scripts/lookup_tag.py` 查；
> `CONFIRMED` 才当硬标签，`CANDIDATE` 只作候选，`MISSING` 写自然语言。

## 1. 人数与主体

| 英文 | 中文 | 备注 |
|---|---|---|
| `1boy` / `1girl` | 一个男孩 / 一个女孩 | 必写人数锚 |
| `2boys` / `2girls` | 两个男孩 / 两个女孩 | 多人时每个角色单独绑外观 |
| `multiple boys` / `multiple girls` | 多男 / 多女 | 3 人以上 |
| `solo` | 单人 | 和人数锚一起用 |
| `male focus` / `female focus` | 男性主体 / 女性主体 | 决定画面重心 |
| `original` | 原创角色 | 自创角色 |
| `no humans` | 无人 | 纯场景 |
| `scenery` | 风景 | 和 `no humans` 一起用 |

## 2. 身份与外观

### 发

`white hair` / `silver hair` / `grey hair` / `black hair` / `brown hair` / `blonde hair` / `blue hair` / `green hair` / `red hair` / `pink hair` / `purple hair` / `two-tone hair`

`short hair` / `medium hair` / `long hair` / `very long hair` / `twintails` / `ponytail` / `side ponytail` / `braid` / `bob cut` / `messy hair` / `bangs` / `blunt bangs` / `ahoge` / `hair between eyes` / `hair over one eye` / `wet hair` / `hair blown by wind`

### 眼与脸

`green eyes` / `blue eyes` / `yellow eyes` / `golden eyes` / `red eyes` / `purple eyes` / `grey eyes` / `heterochromia` / `half-closed eyes` / `tareme` / `tsurime`

`baby face` / `child` / `shota` / `otoko no ko` / `freckles` / `blush` / `pale skin` / `tan skin`

> 年龄词只在项目负责人明确要求时写；不写不等于画不出幼态，脸型、比例、眼睛大小也会影响。

### 兽耳、尾巴、其他

`cat ears` / `animal ears` / `fox ears` / `rabbit ears` / `dog ears` / `cat tail` / `tail` / `halo` / `wings` / `horn` / `fang` / `pointy ears`

## 3. 表情与视线

| 英文 | 中文 | 用法 |
|---|---|---|
| `smile` | 微笑 | 太空，尽量加程度 |
| `faint smile` / `almost-smile` | 淡淡的笑 | 比 smile 具体 |
| `open mouth` | 张嘴 | 惊讶/说话 |
| `teary eyes` | 泪眼 | 情绪 |
| `sleepy half-open eyes` | 困倦半睁眼 | 刚睡醒 |
| `surprised` | 惊讶 | 事件反应 |
| `pout` | 嘟嘴 | 不满/可爱 |
| `tongue out` | 吐舌 | 顽皮 |
| `wink` | 眨眼 | 俏皮 |
| `closed eyes` | 闭眼 | 安静/享受 |
| `looking at viewer` | 看观者 | 默认项，慎用 |
| `looking away` | 看别处 | 害羞/回避 |
| `looking back` | 回头看 | 背影回眸 |
| `looking up` / `looking down` | 抬头/低头 | 情绪方向 |
| `eyes on <object>` | 看着某物 | 把视线落到道具上 |

## 4. 姿势与支点

### 有重力的姿势

`sitting` / `sitting on bed` / `sitting on floor` / `sitting on windowsill` / `seiza` / `wariza` / `yokozuwari` / `indian style` / `crossed legs` / `kneeling` / `squatting` / `lying` / `on back` / `on stomach` / `leaning forward` / `leaning back` / `against wall` / `leg hug` / `leg hold`

### 姿势原语（创作阶段只写一个，2026-11-27 逐词 CONFIRMED）

`wariza` / `seiza` / `indian style` / `crossed legs` / `sitting on object` / `kneeling` / `squatting` / `crouching` / `all fours` / `on side` / `on stomach` / `lying` / `arched back` / `contrapposto` / `leaning forward` / `leaning back` / `tiptoes` / `arms behind back` / `arms behind head` / `leg lift` / `hugging own legs` / `stretching` / `reaching out` / `turning around` / `looking back` / `head tilt` / `against wall` / `jumping` / `falling` / `weight on one leg`

> 用法：**一次只放一个**。放两个以上会互相打架、塌成对称姿势（2026-11-27 四臂实测）。拓扑（折向哪侧、脚朝哪）另用一句带主语的从句写，且最多两条约束同时成立。

### 带方向的动态

`standing on one leg` / `walking` / `running` / `turning around` / `looking back` / `stretching` / `waving` / `reaching out` / `jumping` / `falling` / `hair blowing` / `head tilt` / `arched back`

### 支撑与重心

`one hand on the frame` / `elbow on the table` / `chin on hand` / `hands on the floor` / `weight on one leg` / `leaning on a railing`

> 先写支点，再写姿势。没有支点的人会悬空，像立绘。

## 5. 手与道具

### 手部落点

`hand on hip` / `hands on hips` / `arms crossed` / `arms behind head` / `arms behind back` / `hand to mouth` / `hand on own chest` / `hand in own hair` / `holding hair` / `adjusting hair` / `tying hair` / `hand on cheek` / `fingers touching glass` / `hand on the back of the neck`

### 持物

`holding cup` / `holding book` / `holding phone` / `holding umbrella` / `holding leaf` / `holding plushie` / `holding flower` / `holding bag` / `holding sword` / `holding camera` / `holding lantern` / `holding letter`

### 手势（最多一个）

`peace sign` / `thumbs up` / `salute` / `shushing` / `finger gun` / `cat pose` / `spread arms` / `beckoning`

## 6. 服饰四件套

不要抄成套专名（`school uniform` / `maid outfit` / `kimono`），除非源图就是这套。写四件：

| 要素 | 词 |
|---|---|
| 版型 | `oversized` / `loose` / `fitted` / `cropped` / `longline` / `boxy` / `layered` / `asymmetrical hem` / `rolled sleeves` |
| 材质 | `knit` / `ribbed` / `fleece` / `denim` / `canvas` / `linen` / `leather` / `satin` / `nylon` / `mesh` / `sheer` / `quilted` / `corduroy` / `wool` / `cotton` |
| 结构 | `zipper` / `drawstring` / `buckle` / `strap` / `patch pocket` / `visible seam` / `cuff` / `collar stand` / `hood` / `button` |
| 配饰 | `beret` / `hood` / `headphones` / `glasses` / `earrings` / `necktie` / `scarf` / `armband` / `fingerless gloves` / `bracelet` / `wristwatch` / `backpack` / `satchel` / `bandaid` |

常见单品：`hoodie` / `t-shirt` / `cardigan` / `overalls` / `sailor collar` / `blazer` / `shorts` / `skirt` / `raincoat` / `apron` / `swimsuit` / `pajamas`

写法示例：

```
an oversized quilted hoodie with a visible seam, rolled sleeves,
a canvas satchel strap across his chest, fingerless gloves
```

反例：

```
school uniform, white shirt, black skirt, thighhighs
a beautiful cool outfit
```

## 7. 场景与道具

| 类别 | 词 |
|---|---|
| 室内 | `bedroom` / `bed` / `pillow` / `blanket` / `windowsill` / `bathroom` / `sink` / `mirror` / `kitchen` / `dining table` / `doorway` / `hallway` / `classroom` / `library` / `cafe` |
| 室外 | `school rooftop` / `pool` / `beach` / `ocean` / `forest` / `garden` / `shrine` / `torii` / `stone stairs` / `train` / `aquarium` / `city street` / `alley` |
| 天气 | `rain` / `heavy rain` / `rainy day` / `snow` / `snowing` / `summer` / `winter` / `spring` / `autumn` / `overcast` / `wind` |
| 道具 | `pillow` / `plushie` / `teddy bear` / `cup` / `teacup` / `book` / `letter` / `phone` / `camera` / `umbrella` / `lantern` / `flower` / `mirror` / `curtain` / `electric fan` |

## 8. 光与氛围

### 光

`window light` / `morning light` / `golden hour` / `backlighting` / `rim lighting` / `side lighting` / `soft lighting` / `hard light` / `dappled light` / `light rays` / `bloom` / `volumetric lighting` / `neon lights` / `moonlight` / `firelight` / `candlelight` / `underwater caustics` / `reflection` / `split lighting`

### 材质与表面

`wet skin` / `water droplets` / `steam` / `fabric folds` / `glossy` / `matte` / `metal` / `glass` / `ceramic` / `wood grain` / `paper texture` / `film grain` / `dust particles` / `sparkles` / `halftone dots`

### 氛围

`quiet` / `nostalgic` / `intimate` / `playful` / `sleepy` / `melancholic` / `tense` / `dreamy` / `cozy` / `lonely` / `energetic` / `gentle`

## 9. 风格与元数据

`clean lineart` / `clean thin lineart` / `clean bold lineart` / `soft cel shading` / `painterly brushwork` / `thick paint` / `flat color` / `watercolor texture` / `sketch` / `anime screenshot` / `official art` / `retro artstyle` / `1990s \(style\)` / `highres` / `absurdres` / `newest` / `year 2025`

- `score_*` 保留下划线。
- 年代词是强塑形：`newest` / `year 2025` 拉现代；`retro artstyle` / `anime screenshot` 拉旧。
- 不要写 `4k` / `8k` / `raytracing` / `ultra detailed`；官方点名这些词只污染。

## 10. 负向三段

### 基础串（直接可用）

```
worst quality, low quality, score_1, score_2, score_3, artist name,
lowres, jpeg artifacts, blurry, bad anatomy, bad hands, extra fingers,
missing fingers, deformed face, text, watermark, logo, signature,
flat lighting, centered composition, boring composition,
lifeless expression, empty eyes, stiff pose
```

### 按风险追加

| 场景 | 追加 |
|---|---|
| 头像/半身 | `bad eyes, asymmetrical eyes, blurry face` |
| 全身/立绘 | `extra limbs, missing limbs, disconnected limbs, bad feet` |
| 动态/战斗/跳跃 | `extra limbs, missing limbs, broken joints, disconnected limbs` |
| 手部特写/持物 | `fused fingers, fused hands, malformed hands` |
| 双人近距离 | `merged bodies, extra arms, extra hands, cloned face` |
| 多角色 3+ | `duplicate, twins, merged bodies, fused limbs, same outfit` |
| 复杂服装/飘带 | `tangled hair, fused fabric, merged clothing, broken accessories` |
| 浅景深 | 把 `blurry` 换成 `blurry face, blurry subject, out of focus face` |

### 不要

- 不要把负面写成第二个正面；负面也吃 token。
- 不要靠负面拉远镜头；本机实测会把人物放大、切脚。
- 不要全量堆 `awkward hands` / `cropped head` / `lowres` / `out of focus` / `messy lineart` / `muddy colors`；本机实测会引发穿模和耳朵异形。

## 11. v3 词库分类速查、复合动作短句与互斥表

| 分类 id | 中文 | 条数 |
|---|---|---|
| `style` | 质量与风格 | 79 |
| `artist` | 画师风格 | 106 |
| `composition` | 构图与取景 | 73 |
| `camera` | 镜头与渲染 | 49 |
| `lighting` | 光影与氛围 | 78 |
| `base` | 人物基础 | 60 |
| `body` | 身材体型 | 60 |
| `pose` | 姿势动作 | 131 |
| `expression` | 表情情绪 | 111 |
| `hair` | 发型发色 | 123 |
| `face` | 面部特征 | 104 |
| `clothing` | 服饰 | 186 |
| `accessory` | 配饰 | 95 |
| `environment` | 场景 | 149 |
| `weather` | 天气 | 66 |
| `props` | 道具 | 167 |
| `extra` | 服饰与道具（补充） | 59 |
| `text` | 复合自然语言动作短句 | 130 |
| `negative` | 负面 | 134 |

> 去重前含 NSFW 合计 2,687 条（32 类）；另有 507 角色与 26 个场景预设骨架（`lookup_tag.py --preset <关键词>` 可查）。默认 SFW，只在明确要求时启用 `nsfw_*`。

### 11.1 从 `v3 [text]` 精选的即用动作/神态/手部关系短句（Qwen3 直读效果极佳）

| 类别 | 高复用英文短句（直接放 `nltags` 或替换占位关系句） |
|---|---|
| **手部与重心** | `one hand resting on own cheek tilting head` / `one hand adjusting the brim of a hat` / `one hand tugging at own sleeve nervously` / `fingers curled into a loose fist near the chin` / `hand holding a strand of hair near the face` / `standing with weight shifted onto one leg` / `leaning back against a wall with one knee bent` |
| **坐姿与落地** | `sitting on the edge of a windowsill swinging legs` / `hugging own knees while sitting` / `resting chin on both hands at a desk` / `crouching down with hands on knees` / `kneeling on one knee while looking up` / `turning head over shoulder to look back` |
| **神态微表情** | `smiling gently with eyes slightly closed` / `pouting with puffed out cheeks` / `blushing furiously while looking away` / `shoulders relaxed and posture completely at ease` / `hand shading eyes while looking into the distance` |

### 11.2 v3 内置 8 组硬互斥规则（交付前必扫）

| 正向词 A | 互斥词 B | 处理建议 |
|---|---|---|
| `1girl` | `1boy` / `2boys` | 单人按性别只留一个；多人写 `1girl, 1boy` 并用句式分别绑外观 |
| `solo` | `multiple girls` / `2girls` | 多人场景删 `solo` |
| `closed eyes` | `looking at viewer` | 闭眼同时要朝向观者改 `facing viewer` |
| `day` | `night` | 昼夜词勿混（夜晚场景同时删 `blue sky`） |
| `indoors` | `outdoors` | 窗边/门廊场景选主所在空间 |
| `summer` | `winter` | 季节错位仅在明确穿反季衣物时写进散文说明 |
| `full body` | `close-up` | 景别词全串只留一个 |

## 12. 查词命令

```powershell
$PY = "<PYTHON_EXE>"
$SKILL = "<DRAW_ROOT>\sd-webui-aki\Opensource\anima-prompt-artist"

& $PY "$SKILL\scripts\lookup_tag.py" --query "white hair" --query "cat ears"
& $PY "$SKILL\scripts\lookup_tag.py" --query "sitting" --group pose --limit 12
& $PY "$SKILL\scripts\lookup_tag.py" --character "阿米娅"
& $PY "$SKILL\scripts\lookup_tag.py" --preset "雨"
```

# 魔导书可用词表（从零创作线）

> **来源**：`<DRAW_ROOT>\tools\AI绘画提示词魔导书\index.html`（本地 NovelAI tag 生成器），由 `scripts/magic_book.py` 解析。
> **规模**：14 个类目共 1025 条；剔除 R18 类目 162 条、`身体` 类 13 条与各类的性化条目后，**从零线可用约 600 条**。
> **定位**：本文件是**词表**，`childlike-charm.md` 是**气质库**（画面怎么想）。两者配合：气质库出题，本表提供能落进 `hard_tags` 的确切词。
> **不许动 `childlike-charm.md`**（项目规范规定）；本文件只做补充与查证。

## 0. 怎么用

1. 先按 `childlike-charm.md` 取魂（1 主魂 + 0–2 辅魂），定下「发生了什么」。
2. 再到本表按层找词：**能在本表查到英文原词的才写进 `hard_tags`**；查不到的写自然语言散文。
3. 查证单个词是否可用：`scripts/lookup_tag.py --query "<词>"`（返回 `CONFIRMED` / `CANDIDATE` / `MISSING`）。
4. 查魔导书原词：`python scripts/magic_book.py --grep <中文或英文>` / `--list <类目>` / `--dump`。

**三条硬纪律（词表不豁免）**

| 纪律 | 说明 |
|---|---|
| 画风词不进从零提示词 | `clean lineart` / `soft cel shading` 这类交给风格档，不占提示词预算 |
| 光必须写入口 | 魔导书只有 `golden hour lighting` 这类光名，**不够**；必须补「光从哪进来」（门缝 / 窗 / 台灯 / 屏幕 / 纸灯） |
| 姿势一次只放一个原语 | 放两个以上会互相打架、塌成对称站桩（2026-11-27 四臂实测） |

**词表解决「有没有这个词」，不解决几何。** 姿势与空间关系一律按 `prompt-expansion.md` 写成关系链（支点 → 朝向 → 落点 → 面），不要写姿势名词。

---

## 1. 不可用清单（先看这个，别踩）

| 范围 | 不可用条目 |
|---|---|
| **整个类目** | `R18`（162 条）、`身体`（13 条，全是 breasts 系列） |
| 人物&角色 | `loli` `milf` `female pervert` `harem` `mesugaki` `gyaru` `ojousama` `mature female` `mature` `trap` `crossdressing` `futanari` `yuri` `yaoi` `kemonomimi_mode` `minigirl` `giantess` |
| 头发&发饰 | `hair between breasts` `hair over breasts` `hair censor` `tentacle hair` `snake hair ornament` `skull hair ornament` `bone hair ornament` `bat hair ornament` |
| 五官&表情 | `seductive smile` `ahegao` `nosebleed` `saliva` `blood on face` `naughty_face`（该词在库里有两条释义，含下流义） `dark_persona` `crazy` |
| 服装 | `revealing dress` `pink lucency full dress` `cleavage dress` `sleeveless dress` `off_shoulder` `bare_shoulders` `barefoot` `bare_legs` `crop top` `black sports bra` `bikini` 全系列 `bra` 全系列 `panties` 全系列 `lingerie` `sexy lingerie` `transparent underwear` `underwear` `sarashi` `bustier` `chemise` `no bra` `no_panties` `thong` `fundoshi` `buruma` |
| 袜子&腿饰 | `thighhighs` 全系列 `pantyhose` 全系列 `garter straps` `garter belt` `black garter belt` `neck garter` `ankle garter` `legwear garter` `fishnet` 全系列 `latex legwear` `see-through legwear` `fur-trimmed legwear` `vibrator in thighhighs` `torn pantyhose` `torn legwear` `leg lock` `bound legs` `leg tattoo` `mechanical legs` `panties under pantyhose` 等叠加类 |
| 鞋 | `high heels` |
| 装饰 | `chains` `shackles` `cuffs` `handcuffs` `wrist_cuffs` `maid_headdress` `nurse cap` `oni horns` `demon horns` `black blindfold` `veil` `black choker` `collar` |
| 动作 | `spread legs` `top-down_bottom-up` `bent_over` `undressing` `skirt lift` `shirt lift` `adjusting_thighhigh` `caramelldansen` `princess_carry` `symmetrical_docking` `bathing` `mimikaki` `smoking` `middle_finger` `grabbing another's hair` `hand on another's hip` `armpits` |
| 常用 | 除 `masterpiece` `best quality` 外的 11 条全部不可用 |
| 环境 | `explosion` `in the cyberpunk city`（与从零线气质不符，不用） |

> **R18 类目一律不取用**（tag-library 已定：默认 SFW，只在项目负责人明确要求时取用）。

---

## 2. 一、身体质感层（外观弹药）

### 2.1 发长与发色

| 词 | 中文 | 备注 |
|---|---|---|
| `very short hair` / `short hair` / `medium hair` / `long hair` / `very long hair` / `absurdly long hair` | 很短 / 短发 / 中发 / 长发 / 很长 / 特别长 | 从零线主角是少年，短发系最常用 |
| `hair over shoulder` / `alternate hair length` | 过肩 / 有长有短 | |
| `black hair` `brown hair` `light brown hair` `blonde hair` `platinum blonde hair` `white hair` `silver hair` `grey hair` `red hair` `orange hair` `pink hair` `purple hair` `light purple hair` `blue hair` `light blue hair` `dark blue hair` `green hair` `aqua hair` | 15 种发色 | 批内发色不重复（`character-variation.md`） |
| `gradient hair` `multicolored hair` `two-tone hair` `streaked hair` `split-color hair` `colored inner hair` `alternate hair color` | 渐变 / 多色 / 双色 / 挑染 / 分色 / 内层彩发 / 交替发色 | 撞色词在 fangdongye 方言下会实体化，慎用 |
| `shiny hair` | 闪亮 | |

### 2.2 发型与刘海

| 词 | 中文 | 备注 |
|---|---|---|
| `ahoge` / `antenna hair` | 呆毛 / 多根呆毛 | 孩子气常用 |
| `disheveled hair` / `messy hair` | 蓬发 / 乱发 | 蓬松微卷短发的可用词 |
| `wavy hair` / `curly_hair` / `straight hair` / `spiked hair` / `pointy hair` | 波浪 / 卷发 / 直发 / 尖刺 / 尖头 | |
| `bob cut` / `hime_cut` / `big hair` / `asymmetrical hair` / `short hair with long locks` | 妹妹切 / 公主切 / 大头发 / 不对称 / 短发长鬓角 | |
| `hair up` / `hair down` / `hair slicked back` / `hair pulled back` / `hair in takes` / `tied hair` / `multi-tied hair` | 起来 / 下垂 / 向后梳 / 向后拉 / 收拢 / 扎起 / 多扎 | 三七分这类**魔导书没有对应词**，写散文 |
| `wet hair` | 湿头发 | 配合 `sweat` |
| `forehead` | 露额头 | |
| `bangs` / `blunt bangs` / `parted bangs` / `swept bangs` / `crossed bangs` / `asymmetrical bangs` / `long bangs` / `diagonal bangs` / `dyed bangs` / `braided bangs` / `bangs pinned back` | 刘海 / 齐刘海 / 分刘海 / 侧扫 / 交叉 / 不对称 / 长刘海 / 斜刘海 / 染刘海 / 辫子刘海 / 往后夹 | `parted bangs` 最接近「三七分」 |
| `hair between eyes` / `hair over one eye` / `hair over eyes` / `hair behind ear` | 眼间 / 遮一只眼 / 遮眼 / 耳后 | 遮眼与「主体可读」冲突，慎用 |

### 2.3 瞳色与眼型

| 词 | 中文 |
|---|---|
| `black eyes` `brown eyes` `blue eyes` `green eyes` `yellow eyes` `orange eyes` `red eyes` `pink eyes` `purple eyes` `grey eyes` `aqua eyes` `white eyes` `multicolored eyes` `gradient eyes` | 14 种瞳色 / 五彩 / 渐变 |
| `heterochromia` / `heterochromia blue red` | 异色瞳 / 红蓝眼 |
| `tsurime` / `tareme` / `slit pupils` / `symbol-shaped pupils` / `heart-shaped pupils` / `constricted pupils` | 吊眼角 / 垂眼角 / 猫眼 / 符号瞳 / 爱心瞳 / 收缩瞳 |
| `sparkling eyes` / `beautiful detailed eyes` / `aqua eyes` | 闪闪发光 / 细节眼睛 / 水汪汪大眼 |
| `narrowed eyes` / `half-closed eyes` / `closed eyes` / `hidden eyes` / `eyes visible through hair` / `visible through hair` | 眯眼 / 半闭 / 闭眼 / 隐藏 / 透过头发看见 / 透过刘海看 |

> `sparkling eyes` = `childlike-charm.md` #1 清澈无辜的眼眸的词行版。

### 2.4 脸与耳

| 词 | 中文 | 备注 |
|---|---|---|
| `cute face` | 可爱表情 | |
| `light blush` / `blush` / `nose blush` | 淡淡腮红 / 脸红 / 鼻头红 | `nose blush` ＝ #45 哭完的红鼻头 |
| `longeyelashes` / `white colored eyelashes` / `white eyebrows` | 长睫毛 / 白睫毛 / 白眉 | |
| `fangs` | 尖牙 | ＝ #4 虎牙词行版 |
| `food on face` | 食物在脸上 | **＝ #78 冰淇淋花脸的词行版**，食物可替换 |
| `facepaint` | 面纹 | |
| `mole under eye` | 眼下痣 | |
| `animal_ears` / `cat_ears` / `fox_ears` / `bunny_ears` / `dog_ears` / `mouse_ears` / `pointy ears` / `animal ear fluff` / `fake animal ears` | 兽耳系列 | 目标角色固定 `cat ears`；原创少年按需 |

---

## 3. 二、习惯小动作层（每图最多带一个）

### 3.1 情绪外泄

| 词 | 中文 | 对应孩子气条目 |
|---|---|---|
| `laughing` / `grin` / `light smile` | 笑 / 露齿笑 / 微笑 | #84 无征兆放声大笑、#21 未被污染的笑声 |
| `excited` | 兴奋 | |
| `smug` | 得意 | #47 被表扬的小得意 |
| `pout` | 别扭努嘴 | #48 被批评的委屈扁嘴 |
| `embarrassed` / `shy` | 害羞 | |
| `sigh` | 叹气 | |
| `wide eyed` | 睁大眼睛 | #20 第一次见雪的惊叹 |
| `angry` / `annoyed` / `frown` / `scowl` | 生气 / 苦恼 / 皱眉 / 锐利 | #82 倔强鼓腮扭头 |
| `serious` / `smirk` | 严肃 / 认真 | #15 专注抿唇 |
| `endured_face` | 忍耐的表情 | |
| `sleepy` | 困 | #46 睡梦呓语 |
| `tears` / `crying with eyes open` / `sad` | 哭 / 睁眼哭 / 悲伤 | #45 |
| `expressionless` / `expressionless eyes` | 无表情 / 失神 | |

### 3.2 嘴与舌

| 词 | 中文 |
|---|---|
| `open mouth` / `closed mouth` / `clenched teeth` / `teeth` | 张嘴 / 闭嘴 / 咬紧牙 / 牙 |
| `tongue out` / `tongue` / `:p` / `:q` / `:3` / `:d` / `:t` | 吐舌 / 舌头 / 向下吐舌 / 向上吐舌 / ω猫嘴 / 杯型笑脸 / 不耐烦 |
| `eyelid pull` | 做鬼脸 |
| `one eye closed` / `wink` | 一只眼闭 / 眨眼 |

### 3.3 手势（最多一个）

| 词 | 中文 |
|---|---|
| `spread_arms` / `arms up` / `hands up` | 张手 / 举手 |
| `waving` / `salute` / `shushing` / `thumbs_up` | 招手 / 敬礼 / 嘘 / 翘大拇指 |
| `peace symbol` / `v` / `w` / `cat_pose` / `finger_gun` / `fingersmile` | 耶 / 手势 / 猫爪 / 手枪 / 手指笑脸 |
| `hand on own chest` / `arms_crossed` / `hand_on_hip` / `hands_on_hips` | 手放胸前 / 手交叉 / 单手插腰 / 双手叉腰 |
| `arms behind head` / `arms behind back` / `arm at side` | 手放脑后 / 手放后面 / 手放头旁 |
| `hand_to_mouth` / `hand in own hair` / `holding hair` / `adjusting hair` / `tying hair` / `hands in hair` / `brushing hair` | 手放嘴边 / 手牵自己头发 / 握头发 / 调整头发 / 扎头发 / 手在头发 / 梳头 |
| `stretch` / `grabbing` / `holding` | 伸懒腰 / 抓住 / 拿着 |

### 3.4 视线与头部

| 词 | 中文 | 备注 |
|---|---|---|
| `looking at viewer` / `looking to the side` / `looking down` / `looking up` / `looking back` / `eye_contact` / `eyeball` / `stare` | 看观者 / 看旁边 / 向下看 / 向上看 / 回头 / 对视 / 盯着看 / 凝视 | 孩子气默认**不看镜头**（写散文 `he does not notice the camera`） |
| `head tilt` / `turning around` | 歪头 / 回头 | #12 思考歪头 |
| `smelling` / `hair blowing` | 闻 / 吹头发 | |

---

## 4. 三、高价值瞬间层（动作原语 · 环境 · 光）

### 4.1 动作原语（**一次只放一个**）

| 族 | 词 |
|---|---|
| 坐蹲 | `sitting` `sitting on` `seiza`（正坐） `wariza/w-sitting`（割坐） `yokozuwari`（侧身坐） `indian_style`（盘腿） `squatting`（蹲） `kneeling`（跪） `straddle` / `straddling`（跨坐） |
| 躺卧 | `lying` `on_stomach`（趴） `all_fours`（四肢趴地） `fetal_position` / `fetal position`（曲腿至胸） `lap_pillow`（膝枕） |
| 支撑与重心 | `leaning forward`（前倾） `against wall`（靠墙） `arm_support`（用手支撑） `arched_back`（弓身） `upside-down`（颠倒） |
| 腿 | `leg_hug`（抱腿） `crossed_legs`（二郎腿） `leg_lift`（抬一只脚） `legs_up`（抬两只脚） `leg hold`（手把腿抓着） |
| 位移 | `walking` `running` `fighting_stance` |
| 互动 | `hug`（拥抱） `holding_hands`（牵手） `symmetrical_hand_pose`（手对手） |
| 其他 | `sleeping` |

> 拓扑（折向哪侧、脚朝哪）另用一句带主语的从句写，且最多两条约束同时成立。

### 4.2 环境与天气

| 词 | 中文 |
|---|---|
| `day` `dusk` `night` | 白天 / 黄昏 / 夜晚 |
| `in spring` `in summer` `in autumn` `in winter` | 四季 |
| `sun` `sunset` `moon` `full_moon` `stars` `cloudy` | 太阳 / 落日 / 月亮 / 满月 / 星星 / 多云 |
| `rain` `in the rain` `rainy days` | 下雨 / 雨中 / 雨天 |
| `sky` `sea` `mountain` `on a hill` `the top of the hill` `in a meadow` `plateau` `on a desert` `landscape` `cityscape` | 天空 / 大海 / 山 / 山上 / 山顶 / 草地 / 高原 / 沙漠 / 风景 / 城市风景 |
| `on the beach` `on the ocean` `over the sea` `flower field` `underwater` | 海滩 / 海上 / 海边 / 花田 / 水下 |
| `fireworks` `steam` | 焰火 / 蒸汽 |
| `beautiful detailed sky` `beautiful detailed water` | 好天 / 好水 |

> 意象查重一律用 `scene-ledger.md` 的**成品口径**表；红档（雨中 / 公园长椅 / 厨房餐桌 / 天台 / 卧室 / 浴室 / 教室）不得作主场景。

### 4.3 光（**必须补入口**）

| 词 | 中文 | 缺什么 |
|---|---|---|
| `against backlight at dusk` | 傍晚背对阳光 | 补「太阳在画面哪一侧」 |
| `golden hour lighting` | 黄金时段照明 | 补入口（门缝 / 窗 / 巷口 / 河面） |
| `strong rim light` | 强边缘光 | 补光源本体入画 |
| `intense shadows` | 强阴影 | 补影子落向哪 |

> 亮带必须有可读来源：要么光源入画，要么放弃光带改单一柔光。两者不要混写。

---

## 5. 四、物件与服饰层

### 5.1 服装（写四件套，不抄成套专名）

| 要素 | 词 |
|---|---|
| 单品 | `hat` `shirt` `collared shirt` `jacket` `suit` `hoodie` `cardigan` `brown cardigan` `sweater jacket` `ribbed sweater` `dungarees`（工装服） `apron` `robe` `cape` `pajamas` `tank_top` `sleeveless shirt` `cropped jacket` `shorts` `bike_shorts` `high - waist shorts` `white bloomers` `bloomers` `detached_sleeves` `mesh` |
| 领与袖 | `sailor collar` `sailor_collar` `sailor shirt` `serafuku` `seifuku` `school uniform` `sportswear` `gym_uniform` |
| 和风 | `japanese_clothes` `obi` |
| 花纹与材质 | `striped` `polka_dot` `tartan` `checkered` `frills` `lace` `belt` |
| 泳装 | `swimsuit` `school swimsuit` `one-piece swimsuit` `competition swimsuit` |

> `tag-library.md` 的写法示例仍适用：`an oversized quilted hoodie with a visible seam, rolled sleeves, a canvas satchel strap across his chest, fingerless gloves`。
> **服饰必须与场景同语境**（2026-12-04 教训：熊耳毛线帽配晒谷场被判不搭）。

### 5.2 腿饰（避开性化条目）

| 词 | 中文 |
|---|---|
| `socks` `ankle socks` `bobby socks`（短袜） `loose socks`（堆堆袜） `single sock`（单袜） `no socks` `socks removed` | 基础袜 |
| `kneehighs` `white kneehighs` `black kneehighs` `over-kneehighs` `single kneehigh` | 过膝袜系列 |
| `tabi` | 日式厚底短袜 |
| `striped socks` `blue socks` `grey socks` `red socks` `frilled socks` | 花色袜 |
| `asymmetrical legwear` `mismatched legwear` `uneven legwear` | 不对称 / 不匹配 / 不均匀 |
| `bandaged leg` `bandaid on leg` `leg belt` | 包扎腿 / 腿上的绷带 / 腿带 |

### 5.3 鞋

`shoes` `boots` `loafers` `cross-laced_footwear`（系带靴） `mary_janes` `uwabaki`（女式学生鞋） `slippers` `knee_boots`

> **脚入画 = 脚趾崩高危**：要么近景让脚占足够像素并写 `toes curled` / `soles pressed flat`，要么 `cowboy shot` 裁掉。项目负责人 2026-12-04 明令**不要包趾鞋**，优先裁脚。

### 5.4 配饰

| 类别 | 词 |
|---|---|
| 头 | `halo` `mini_top_hat` `beret` `hood` `tiara` `hair ribbon` `flower ribbon` `hairband` `hairclip` `bowtie` `hair_bow` `hair ornament` `heart hair ornament` `star hair ornament` `leaf hair ornament` `bunny hair ornament` `cat hair ornament` `carrot hair ornament` `butterfly hair ornament` `snowflake hair ornament` `food-themed hair ornament` `hair bell` `hair bobbles` `hair beads` `hair scrunchie` `hair rings` `hairpin` `hair tie` `hair flower` |
| 眼 | `glasses` `semi-rimless eyewear` `sunglasses` `goggles` `eyepatch` |
| 耳与颈 | `earrings` `headphones` `headphones around neck` `mouth mask` `neckerchief` `necktie` `scarf` `necklace` `pendant` `bell` `ribbon_choker` |
| 臂与手 | `armband` `armlet` `arm strap` `elbow gloves` `half gloves` `fingerless_gloves` `fingerless gloves` `gloves` `bracelet` `wristwatch` `wristband` `bandaid` |
| 包与物 | `backpack` `school bag` `satchel` `smartphone` `holding book` `holding sword` `tennis racket` `cane` |

> **连指手套（mittens）是规避手指崩的已验证手段**（261201 G24b 用 `mittens` 出过满意件）；魔导书只有 `gloves` / `fingerless gloves`，`mittens` 需写散文。

---

## 6. 五、心性层（转成可见后果）

| 心性 | 可落地的词（取自本表） |
|---|---|
| 直白坦率 | `laughing` + `open mouth` + `spread_arms` |
| 毫无防备的信任 | `arms up` / `spread_arms` + `looking at viewer` |
| 对微小的惊奇 | `wide eyed` + `head tilt` + `squatting` |
| 不计得失的分享 | `holding` + `arms up`（把宝贝举到镜头前） |
| 遵守规则 | `sitting` + `serious`（排队时脚尖贴线） |
| 固执守承诺 | `standing`（写散文）+ `against wall` + `looking to the side` |
| 旺盛精力 | `running` + `spread_arms` + `laughing` |
| 依赖长辈 | `looking back` + `hidden eyes`（躲在腿后只露半张脸） |
| 保护弱小 | `spread_arms` + `serious` |
| 倔强 | `pout` + `arms_crossed` + `sitting`（坐地不起） |
| 好奇 | `head tilt` + `hand_to_mouth` + `wide eyed` |
| 生命本身的光 | `sparkling eyes` + `light blush` + `laughing` |

---

## 7. 类目统计与查词命令

| 类目 | 总条数 | 从零线可用 |
|---|---:|---|
| 常用 | 13 | 2 |
| 环境 | 45 | ~41 |
| 风格 | 59 | ~20（且画风词不许进从零提示词） |
| 人物&角色 | 63 | ~12 |
| 头发&发饰 | 148 | ~135 |
| 五官&表情 | 92 | ~75 |
| 眼睛 | 46 | ~30 |
| 身体 | 13 | **0** |
| 服装 | 101 | ~45 |
| 袜子&腿饰 | 107 | ~30 |
| 鞋 | 9 | 8 |
| 装饰 | 74 | ~62 |
| 动作 | 93 | ~75 |
| R18 | 162 | **0** |

```powershell
$PY = "<DRAW_ROOT>\sd-webui-aki\anima-stack\lora-scripts-v1.12.0\venv\Scripts\python.exe"
$SKILL = "<SKILLS_DIR>\anima-prompt-artist"

# 查单个词能不能进 hard_tags
& $PY "$SKILL\scripts\lookup_tag.py" --query "sparkling eyes" --query "food on face"

# 查魔导书原词
& $PY "$SKILL\scripts\magic_book.py" --grep 笑
& $PY "$SKILL\scripts\magic_book.py" --list 动作
& $PY "$SKILL\scripts\magic_book.py" --dump --out dump.txt
```

---

## 8. 已知坑

1. **魔导书是 booru 语料**，`(词:权重)` 在 Anima 的 Qwen3 侧恒为 1.0，权重写法对文本侧不生效。
2. **词行只解决「有没有这个词」**。2026-12-04 实测：24 张里只进 3 张，根因在出题层（动机不可指认、支撑物没写死、动作与景别冲突、精细部位超档），不在词表。
3. **魔导书没有的词**：三七分、连指手套（mittens）、踮脚（`tiptoes` 在 tag-library 有但魔导书无）、影子方向、视线落点——这些一律写散文。
4. **不要拿孩子气条目号当词用**：`childlike-charm.md` 的「候选」条目动手前先查；「笔记」条目不可画，先转可见后果。
5. **R18 与性化条目不进从零线**；`naughty_face` 等一词多义的条目按释义判断。

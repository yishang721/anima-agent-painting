# 构图与风格库

> 用途：从零出图时先选结构，再选画风。构图不是装饰，是画面的骨架。
> 用法：选 1 个主原型 + 0–2 个次要手法 + 1 个情感钩子 + 1 个视觉钩子；写进正向时，构图词放在画师之后、服装与背景之前。

## 1. 十二个主构图原型

| # | 原型 | 英文写法 | 怎么落地 | 常见失败 |
|---|---|---|---|---|
| 1 | 前景遮挡肖像 | `obstructed foreground portrait` | 花、窗帘、玻璃、烟雾、伞沿、头发、手遮住一部分脸 | 遮太多，眼睛完全看不见 |
| 2 | 反射分割 | `reflection split` | 镜子、车窗、雨玻璃、手机屏、水洼、钢琴面 | 倒影和真脸一模一样，没有第二层信息 |
| 3 | 俯视放射 | `top-down radial` | 头发、裙摆、纸、花、丝带、水、床单围绕人散开 | 俯视拍成平铺证件照 |
| 4 | 低角度剪影 | `low-angle silhouette` | 低机位，天空/舞台灯在背后，外套、丝带、头发成剪影 | 脸全黑，角色识别丢失 |
| 5 | 框中框 | `frame within frame` | 门、窗、鸟居、书架缝、电梯门、剧场灯、镜框 | 框只是背景，没有压缩空间 |
| 6 | 对角线运动线 | `diagonal motion line` | 围巾、丝带、头发、剑带、麦克风线、伞柄、飘纸 | 线很多，但没有指向主体 |
| 7 | 偏心留白 | `off-center negative space` | 人放三分之一，空出的亮区/暗区承载情绪，视线指向空处 | 留白变成空白，没有方向 |
| 8 | 极致眼部裁剪 | `extreme eye crop` | 紧裁一只眼、嘴唇、手、头发，背景是抽象色光 | 裁到只剩眼睛，没有情绪 |
| 9 | 小人物+情感物件 | `small figure with emotional object` | 人很小，但绑定巨物：自动售货机、水族箱、月亮门、广告牌、神社钟 | 变成风景壁纸，人不重要 |
| 10 | 镜像错位 | `mirror mismatch` | 真脸和倒影表情不同，倒影偏移/模糊/破裂/偏色 | 只是复制粘贴，没有错位 |
| 11 | 背影回眸 | `back view turn` | 背身或侧身，头转过来，肩线与头发构成美 | 头转 180°，脖子断 |
| 12 | 静物角色布局 | `still-life character layout` | 信、花、相机、素描本、书、化妆品、磁带、星图、护身符围成人形 | 杂物堆砌，没有布局 |

## 2. 次要构图手法（最多两个）

`asymmetrical composition`（不对称）｜`strong diagonal composition`（强对角）｜`circular composition`（圆形）｜`triangular composition`（三角）｜`cropped face`（裁脸）｜`partial silhouette`（局部剪影）｜`blurry foreground`（前景虚化，WD14 24.5k 实词）｜`depth of field`（景深，WD14 91k）｜`frame within frame`（框中框）｜`reflection`（反射/倒影，WD14 30k）｜`split lighting`（分割光）｜`negative space`（留白）｜`leading lines`（引导线）｜`shallow depth of field`（浅景深）｜`dutch angle`（荷兰角，WD14 104k）｜`from above`（俯拍，WD14 81k）｜`from below`（仰拍，WD14 68k）

## 3. 景别、机位、光

### 景别（只选一个）

| 英文 | 中文 | 画面 |
|---|---|---|
| `close-up` | 特写 | 脸或局部，情绪最大 |
| `upper body` | 半身 | 头到腰（G14 推荐近景主力，手部像素更充足） |
| `cowboy shot` | 七分身 | 头到大腿中部（60–80% 主体占比稳健区） |
| `full body` | 全身 | 头到脚（纯 t2i 易拉远变空，需靠 `blurry foreground` 与地面投影填近景） |

### 机位与镜头语言（结合 `提示词生成器 v3.0` / 魔导书 + WD14 实测频次扩充）

> 对抗性实查发现：`foreground blur` 与 `low-angle` 在三库均为 `MISSING`，真词为 **`blurry foreground`（WD14 24,511）** 与 **`from below`（WD14 68,637）**。

| 类 | 词表（标 WD14 频次；`MISSING` 项改写进自然语言） | 实测 / 用法状态 |
|---|---|---|
| **贴地/贴物低机位（0° 水平不晕）** | `from below`（68.6k）+ NL 写 `floor-level camera` / `camera right behind the foreground ...` | `[实测 G15_A0 8.5]` 0° 水平线+贴席低机位+敞门日光纵深即获 8.5 好评，无眩晕风险 |
| **基础与高俯仰机位** | `from front` / `from side` / `from behind`（150k）/ `from above`（81.4k）/ `from below`（68.6k）/ `three-quarter view` | `[实测]` `from below`（`G15_Dv2` 8.5）稳健；高空大 `dutch angle` 若缺地面交待（`G15_E` 6.5）易误读为屋顶，必须锚定通道地面 |
| **极端透视（魔导书/v3 扩充）** | `pov`（98.6k 慎用：易劫持为观者手）/ `worm's-eye view`（v3）/ `bird's-eye view` / `top-down view` / `upside-down` / `over-the-shoulder` | `[实测]` `worm's-eye view`（G13_e2）成立；**自举物近景禁用 `pov`**（`G15_F` 实测误生成观者臂），改 `from above + foreshortening` 且避免让近景持物落回背景台面引发透视错觉（`G15_Fv2` 7.0） |
| **透视变形与 Z 轴景深** | `depth of field`（91.2k）/ `foreshortening`（44.7k）/ `reflection`（30.5k）/ `blurry foreground`（24.5k）/ `perspective`（7.1k）/ `bokeh`（6.7k）/ `fisheye`（4.4k） | `[实测 G15_A0 8.5 vs A1v2 8.0]` `blurry foreground` 仅在前景物符合现场因果（床栏/桌角）时加分，无故档大花瓶（A1v2）反降 0.5；`foreshortening` 摘果抬至 8.5 |
| **动作与肢体支点（魔导书）** | `leaning forward`（97.3k）/ `soles`（83.6k）/ `arm support`（82.0k）/ `squatting`（70.0k）/ `kneeling` / `tiptoes`（10.3k） | `[实测]` `arm support` / `squatting` / `tiptoes` 在魔导书+WD14 均为高频实词，适合锁重心与落地 |

> 注意：`straight-on` / `eye level` / `medium shot` / `centered composition` 易将机位拉回平视；需要近景紧构图时，写 `from below` / `from above` + `cowboy shot` / `upper body` + `close framing`。

### 光与材质载体（选一到两个，配魔导书/v3 光影词与 WD14 频次）

| 英文 | 中文 | 效果与高光载体 |
|---|---|---|
| `backlighting`（29.5k）/ `against backlight at dusk`（grim） | 逆光 | 过曝窗光或日照光晕打亮轮廓，暗场必须配 `soft fill light on his face` 保脸通透 |
| `lens flare`（33.2k）+ `sunburst`（3.2k） | 镜头光晕/星芒 | 太阳或灯源藏于帽檐/叶隙后炸开真实空气感（`[实测 G15_Dv2 8.5]` 摘果成立） |
| `light rays`（21.9k）/ `sunbeam`（9.4k）/ `dappled sunlight`（8.4k） | 光束/斑驳阳光 | 穿透尘埃或树叶切开背景，兼顾时间感与图底分离 |
| `strong rim light`（grim）/ `rim light`（v3） | 强边缘光 | 暗底场景从人物轮廓剥离背景 |
| `reflection`（30.5k）+ `tile floor`（11.9k）/ `wet`（128k）/ `water drop`（22.2k）/ `sweat`（425k） | 反射/湿润/水珠/微汗 | **光影载体**：单写光词易平，给地面反光、皮肤汗珠或湿衣反光立出真实质感 |
| `neon lights`（2.2k）/ `caustics`（2.5k）/ `chiaroscuro`（v3）/ `glowing`（86.3k） | 霓虹/焦散/明暗对照/实景发光 | 屏幕冷光、水底波光、灯笼点光源入画比抽象 `warm light` 更有说服力 |

## 4. 风格语法（没有画师名时靠这五项）

| 项 | 可选词 |
|---|---|
| 线条 | `clean thin lineart` / `clean bold lineart` / `rough sketch lines` / `soft lineart` / `no lineart` |
| 上色 | `soft cel shading` / `painterly brushwork` / `thick paint` / `flat color` / `watercolor texture` / `gradient shading` |
| 阴影 | `soft shadows` / `hard-edged shadows` / `cel shading` / `ambient occlusion` / `dramatic shadow shapes` |
| 表面 | `glossy highlights` / `matte texture` / `film grain` / `dust particles` / `sparkles` / `wet reflections` |
| 配色 | `pastel palette` / `muted palette` / `high saturation` / `cool teal palette` / `warm amber palette` / `monochrome with one accent` |

组合示例：

- 软厚涂：`soft cel shading, painterly brushwork, glossy highlights, pastel palette`
- 电影低饱和：`muted palette, hard-edged shadows, film grain, cool teal palette`
- 漫画分镜：`clean bold lineart, flat color, high contrast, halftone dots`
- 水彩绘本：`watercolor texture, soft lineart, paper texture, warm pastel palette`

## 5. 两个已验证的风格方向（本机）

### F 融合（纯画风）

```
fangdongye_style_28 1.4
stylev4_tiaoliang_v4_final 0.7
wool_style_28_final 0.7
02_style\anima-base-1-masterpiece-v51 0.5
总权重 3.3
```
（2026-12-01 项目规范：主档 1.4 改为新训 fangdongye；主档沿革 tiaoliang→far→brush3→fangdongye）

- 只在角色档关 0 时用。
- 项目负责人 2026-11-26 判「F 结论是对的」。
- 风格语法配合：`clean lineart, soft cel shading, glossy highlights, warm pastel palette`。

### 单档

| 档 | 强度 | 风格语法 |
|---|---|---|
| brush3 | 纯画风 1.3；带角色 0.5 时最高 1.6 | `muted palette, film grain, hard-edged shadows, painterly brushwork` |
| brush4 | 1.3 起 | 与 brush3 同族，笔触更厚 |
| far | 1.3 起 | 亮色、清透、强高光 |
| wool | 1.3 | 柔和、低对比、差分图集感 |
| omurice | 1.2 | 炸黑轮 |
| TaiyoKun | 1.2 起 | 漫画分镜、故事书、多人场景 |

## 6. 样例观察（43 张，只作方向）

> 这 43 张是项目方提供的样例，不是全集；只提取可见倾向，不猜画师身份。

| 轴 | 观察 |
|---|---|
| 主体 | 少年/正太感；猫耳、兽耳、尾巴、光环；白发、银发、棕发、黑发；黄绿眼、蓝眼、紫眼；幼态脸 |
| 服装 | oversized 卫衣/T恤、背带裤、水手领、短裤、白袜、雨衣、围裙、运动鞋 |
| 场景 | 卧室与床、浴室与泳池、夏日海边、门廊与走廊、森林、厨房餐桌 |
| 构图 | 床面俯视、蹲坐、跪坐、靠墙、手持道具、POV 手部接触、动态武器/玩具、荷叶/雨伞遮头 |
| 光 | 晨光窗光、暖色室内、逆光、雨/水汽、霓虹、水下光斑 |
| 风格 | 软厚涂+赛璐璐混合、清亮高光、粉彩；brush3 低饱和电影感；TaiyoKun 漫画分镜/故事书 |
| 情绪 | 害羞、困倦、顽皮、惊讶、亲密、被照顾 |

## 7. 构图质量测试

输出前默默过：

1. 能用一句话说清这张画在发生什么吗？
2. 有前景/中景/背景的关系吗？
3. 去掉背景，姿势和裁剪还有趣吗？
4. 把人涂成全黑剪影，画面还有形状吗？
5. 观众第一眼看到的是什么？是脸、物件、还是光？
6. 如果答案是「居中站姿看着镜头」，重写。

## 8. 反例与修法

| 反例 | 问题 | 修法 |
|---|---|---|
| `1boy, solo, looking at viewer, upper body, smile, beautiful background` | 居中、无事件、无后果 | 换成 `frame within frame` + 具体动作 + 一个可见后果 |
| `standing` | 悬空、无支点 | `sitting on windowsill, one hand on the frame` |
| `hands` | 手没落点 | `fingers touching the rain-streaked glass` |
| `smile` | 空表情 | `a faint almost-smile` / `sleepy half-open eyes` |
| `beautiful outfit` | 审美判断、零信息 | 版型+材质+结构+一个配饰 |
| `dynamic pose` | 空词 | 写具体动作与动势方向 |

## 9. 来源

- `project\docs\Anima Base提示词中文说明.txt`（12 原型、构图优先、反例）
- `project\docs\约稿感解决方法调研_261125.md`（分层管线、验收指标）
- `project\docs\LLLite线稿固化配方_261126.md`（线稿结构）
- `project\docs\LLLite_DWPose姿态固化配方_261126.md`（姿势结构）
- `https://www.mage.space/models/anima/prompting-guide`（framing / pose / light）
- 43 张样例图的联系表观察（临时生成，不随技能保存）

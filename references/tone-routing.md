# 四级主题调性路由表、预设总览与中文字体/色彩规范 (Tone Routing Matrix)

根据报告的主题情感、专业深度与读者场景，匹配合适的调性层级与预设，同时遵循 **85/10/5 色彩克制律**、**等宽字体收口**与 **WCAG AAA 对比度**。

---

## 一、 四级主题调性路由矩阵

| 调性层级 | 核心适用题材 | 视觉气质与版式标准 | 标题字体（含中文映射） | 正文与数据字体 | 表面底色与语义配色 | 通栏带策略与节距 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1 · Expressive（强表现力）** | 文娱传媒、体育竞技、影视音乐、游戏潮玩、当代文化 | 杂志特写封面、海报级张力、强对比 | 展示体 + `Noto Serif SC 900` 或 `Noto Sans SC 700`；`clamp(40px, 5.5vw, 68px)` | `Noto Sans SC` + `IBM Plex Mono`（仅数据/表头） | 深色氛围底或画廊纸白 `#F7F7F5`；金黄/赤橙强调 | 允许 `.band-dark`；节距 `88–104px` |
| **2 · Balanced（平衡杂志型）** | 消费导购、品牌策略、旅行建筑、人文观察、生活方式 | 精装期刊风格；温润克制、富有纸质呼吸感 | `Instrument Serif` + `Noto Serif SC 600–700`；`clamp(34px, 4.6vw, 52px)` | `Noto Sans SC` + `IBM Plex Mono`（仅数据/表头） | 暖纸双阶底 `#FAF7F2` / `#EFEAE0`；靛青 + 陶红 | 默认 `.pull-band`，也可按需使用 1 处 `.band-dark` |
| **3 · Utilitarian（深研/实用型）** | 学术综述、产业深研、工程架构、基准测试、财务分析 | 顶级智库/权威期刊数据简报；高信噪比 | **研究类**：`Noto Serif SC 700–900`；<br>**财务/极客/经典白底**：`Inter` 或 `IBM Plex Sans` + `Noto Sans SC 700` | `Noto Sans SC` + `IBM Plex Mono` / `JetBrains Mono` | 冷纸双阶底（`#F6F8FA`/`#FAFBFC`）或纯白 `#FFFFFF`（`editorial-white`） | `.pull-band` 或 `.band-dark` 均可（整页合计上限 1 处） |
| **4 · Fun & Playful（趣味活动型）** | 聚会沙龙、节日庆典、校园社群、活动复盘 | 温暖亲和、手作海报感 | 圆润展示体 + `Noto Sans SC 700` | `Noto Sans SC` | 浅暖底 `#FFFDF8` / `#F7F1E3`；高亲和跳色 | 暖色浅通栏；图片圆角 `24px` |

---

## 二、 通用色彩克制与表面层级法则

1. **三阶中性体系 + 暗色转折带**：
   - `--paper`（主画布）：可选极微着色纸感（`#F6F8FA`、`#FAFBFC`、`#FAF7F2`）或纯白 `#FFFFFF`（无缝贴合白底工程线稿插画）。
   - `--band`（次级表面 / `.pull-band`）：与 `--paper` 同色相，明度下沉 4%–8%。
   - `--dark-*`（`.band-dark` / `.dark-band` 转折带，全预设内置）：固定深炭灰 `#11161C` 配高对比文字与语义色（`#F8FAFC` / `#D1DAE6` / `#A8B5C4` / `#5EC2DC` / `#F08A74`，全部满足 AAA 7:1）。
   - 全页通栏带（`.pull-band` 或 `.band-dark`）**合计上限 1 处**；使用 `box-shadow: 0 0 0 100vmax` + `clip-path` 实现视口级真满幅而不触发横向溢出。
2. **双 token 对比度分离（Dual-Token Contrast）**：
   - 图形色（`--accent`、`--accent-2`）可保持适度明快；**文字必须使用加深版 `--accent-text` / `--accent-2-text`**，确保 `--paper` 与 `--dark-bg` 上 `>= 7:1`，`--band` 上 `>= 6.5:1`。
   - 基线图形可使用 `#94A3B8`（仅作柱/线/节点色，严禁用于文字）。
3. **无白框无缝融图**：白底技术线稿贴在微着色 `--paper` 上时，加 `.tech-illus.multiply`（`mix-blend-mode: multiply`）；纯白画布 `editorial-white` 无需混合模式即可零接缝融合。

---

## 三、 中文字体性格、换行与等宽字体收口

- **标题换行避坑**：`h1, h2, .pull-quote` 一律使用 **`text-wrap: pretty;`**（中文标题勿用 `balance`）；且 **不要给中文 `<h1>` 设窄 `max-width: ...ch`**（CSS 中 `1ch` ≈ 英文 `0` 宽，汉字约占 `2ch`）。
- **等宽字体严格收口**：
  - **允许**：`thead th`、SVG 坐标轴刻度、表格 `.num` 数值、行内数据、`.kpi-emphasis` / `.kpi-val`、`.schema-spec` 代码块与 `ol.clean-list` 计数器。
  - **禁止**：`.kicker`、`.sec-kicker`、`.verdict-label`、`.pillar-tag`、`.pull-note` 等中文装饰/导引标签（一律改用正文无衬线体 `--font-sans`）。
- **数学公式与负号**：静态 HTML 无 MathJax，禁止裸露 `$R^2 = 0.84$`；使用 `<var>R</var><sup>2</sup> = 0.84` 与标准数学减号 `−`（U+2212）。

---

## 四、 四套内置预设 Token 参考 (AAA 实测通过)

```css
/* Preset 1: deep-research（冷纸双阶 + 深青绿 + 锈橙） */
:root {
  --paper: #F6F8FA; --band: #EAEFF4; --band-deep: #DFEAEE;
  --ink: #0F172A; --ink2: #2B3645; --mute: #424E5E; --hair: #C9D4DF;
  --accent: #0E5A5A; --accent-text: #0B4747;
  --accent-2: #B5461B; --accent-2-text: #852F0F;
}

/* Preset 2: business-finance（净灰白双阶 + 海军蓝 + 琥珀锈） */
:root {
  --paper: #FAFBFC; --band: #EDF1F5;
  --ink: #0F172A; --ink2: #263241; --mute: #435061; --hair: #CBD5E1;
  --accent: #1D4E89; --accent-soft: #6C93BD; --accent-text: #153B69;
  --accent-2: #A63D17; --accent-2-text: #7D2C0F;
}

/* Preset 3: consumer-editorial（暖米白双阶 + 靛蓝 + 陶红） */
:root {
  --paper: #FAF7F2; --band: #EFEAE0;
  --ink: #1C211E; --ink2: #2E3631; --mute: #47504B; --hair: #D6CFC1;
  --accent: #235D7F; --accent-text: #184663;
  --accent-2: #9C4221; --accent-2-text: #7C3217;
}

/* Preset 4: editorial-white（Gemini 经典纯白画布 + #11161C 转折带 + IBM Plex） */
:root {
  --paper: #FFFFFF; --band: #F5F7FA; --band-deep: #E8EEF3;
  --ink: #0F1419; --ink2: #2D3748; --mute: #4A5563; --hair: #DCE2E8;
  --accent: #157A94; --accent-soft: #94A3B8; --accent-text: #0B4F61;
  --accent-2: #C44D34; --accent-2-text: #912F1B;
}

/* 通用暗色转折带 tokens（全部预设内置，--theme 不覆盖） */
:root {
  --dark-bg: #11161C; --dark-ink: #F8FAFC; --dark-ink2: #D1DAE6;
  --dark-mute: #A8B5C4; --dark-hair: #2A3441;
  --dark-accent: #5EC2DC; --dark-accent-2: #F08A74;
}
```

---

## 五、 扩展主题色预设

通过 `scaffold.py --theme <name>` 显式启用；主题仅替换浅色 token，不改变字体、版面或 `--dark-*` 暗色通栏变量。

| 主题 ID | 主色 | 纸底 | 语义辅色 | 适用与备注 |
| :--- | :--- | :--- | :--- | :--- |
| `cobalt-chalk` | `#1D4ED8` 钴蓝 | `#F2F4F3` 冷白 | `#C85032` 珊瑚红 | 现代机构、技术、政策研究 |
| `swiss-red-neutral` | `#D8271A` 信号红 | `#F4F4F1` 中性白 | `#1F49D6` 纯蓝 | 瑞士网格风格、强观点简报 |
| `forest-porcelain` | `#1B5E45` 森林绿 | `#F1F3ED` 瓷白 | `#B0643D` 陶土色 | 建筑、可持续、材料研究 |
| `ink-ivory` | `#161616` 墨黑 | `#F6F5F0` 象牙白 | `#B43A2C` 信号红 | 文化艺术、出版、近黑白编辑设计 |
| `claret-paper` | `#990F3D` 酒红 | `#FFF1E5` 纸粉 | `#0F5499` 牛津蓝 | 金融、评论、长文特稿 |
| `anthropic-orange-blue` | `#C06A3F` 橙陶 | `#FAF9F5` 暖象牙 | `#6A9BCC` 陶瓷蓝 | 忠实映射源模板；构建需显式加 `--allow-contrast-warnings` |

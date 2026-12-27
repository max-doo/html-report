---
name: html-report
description: Convert documents, markdown notes, and research data into magazine-grade static HTML reports, or design, scaffold, validate, and build HTML data briefs and market research deliverables from scratch. Use when asked to turn a document into an HTML report, generate visual HTML reports, executive summaries, industry whitepapers, research briefings, or audit documents following strict editorial design standards, zero-card open layout, handcrafted inline SVG charts, A4 print safety, and 100% self-contained single-file HTML specifications (文档转HTML、网页报告、单页图文报告).
---

# HTML Report: 杂志级静态 HTML 可视化报告工作流规范

本技能将杂志级静态 HTML 可视化报告的完整 SOP、视觉克制规范与工程脚手架沉淀为标准指南。设计哲学核心在于：**“死守出版级排版、色彩克制、打印安全与工程硬底线，赋予 Agent 充足的题材适应性与编排自由度”**。报告不是死板的八股文或固定模板填空，而应根据题材（技术架构、学术综述、商业财务、宏观产业、消费品牌、文娱趋势）灵活组合版面节奏与编辑级视觉媒介。

---

## 一、 不可突破的设计与工程硬底线 (Hard Constraints)

无论何种题材、风格或篇幅，以下 6 项物理底线必须 100% 遵守：

1. **纯静态与单文件自包含 (Static & Zero-Dependency Portability — 永不可豁免)**：
   - 严禁 `<script>`、内联事件（`onclick=` 等）、`javascript:` 伪协议及交互表单标签（`<iframe|form|input|button>`）。
   - 除 Google Fonts 外，严禁引用任何外部 CSS、JS 或外部远程图片；所有位图必须内联为 Base64 Data URI（`inline_assets.py` 会在超体积时安全铺白底降档压缩）。单个 `.html` 文件即可离线分享、直接双击打开。
   - **安全校验任何时候都不可豁免**，即便传入 `--no-strict` 或 `--allow-contrast-warnings`，安全红线仍会阻断构建。
2. **全域零卡片纪律与受控流体网格 (0 Cards Across HTML & SVG)**：
   - HTML 正文严禁卡片盒子堆砌（`background + border/border-radius + padding` 嵌套），**同样禁止在 SVG 图解内部堆砌四边全封闭彩色描边盒子（Visio/PPT 流程图感）**。
   - 页面包裹在居中受控容器内（`max-width: 1360px–1400px; margin: 0 auto;`），采用 12 列开放网格（推荐 `5:7` 非对称分栏），依靠留白节距、发丝线（`var(--hair)`）与语义上边线组织层级。正文行宽约束在 `66–72ch`。
   - 同一视觉边界只用一根线，避免外容器与子项叠加双横线。
3. **色彩克制、表面层级与单一视觉重心 (Color Restraint & Rhythm)**：
   - 遵循 **85% 中性面与文字 + 10% 主强调色 + 5% 语义辅色** 的克制配比。
   - 全页仅允许 **1 个超大号核心指标**（`.emphasis-num` 或 `.kpi-emphasis`）；其余数字保持克制字号，多列 KPI 条带（`.kpi-strip` / `.kpi-row`）必须 `align-items: start` 顶部对齐防止数字上下错位。
   - 全宽通栏高潮带（`.pull-band` 浅着色带或 `.band-dark` 深炭灰 `#11161C` 转折带）**整页上限 1 处**，按叙事需要自由选用。亮色 SVG 内严禁大面积实心纯黑矩形块（“黑砖块”）；同类数据序列采用单色编码，基线对照可用中性灰 `#94A3B8`（仅作图形色，勿作文字色）。
4. **字号、对比度、等宽收口与中文排版性格 (Readability & CJK Craft)**：
   - 全局文本、表格、图注与 SVG 内部文本字号**推荐 `>= 12px`**（正文推荐 `15–16px`）；**硬底线 `>= 11px`**（`11–11.9px` 仅发告警提示不阻断，`< 11px` 阻断）。
   - 主画布（`--paper`）与深色转折带（`--dark-bg`）上的全部文本对比度严格 **`>= 7:1`（WCAG AAA）**；过渡带（`--band`）文本对比度 `>= 6.5:1`。
   - **中文标题防劈词**：`<h1>`、`<h2>` 与 `.pull-quote` 使用 **`text-wrap: pretty;`**（勿用 `balance`，也不要给中文 `<h1>` 设窄 `max-width: ...ch`）。
   - **等宽字体严格收口**：`IBM Plex Mono` / `JetBrains Mono` **只用于表头 `thead th`、坐标轴刻度、行内/表格数字、KPI 数值与代码规约块**；禁止用作 `.kicker` / `.sec-kicker` / `.pillar-tag` / `.verdict-label` / `.pull-note` 等中文装饰标签。
   - **数学公式与负号**：静态 HTML 不运行 MathJax，禁止原样保留 `$p = 0.008$` 等 LaTeX 定界符；改用 `<var>`、`<sup>` 与标准数学减号 `−`（U+2212）。表格数值列 `.num` 仅放纯数值/单位（勿混中文词组），短主键列 `.lead` 使用 `white-space: nowrap`。
5. **断言式无编号标题 (Opinionated Titles Without Mechanical Numbers)**：
   - 所有 `<h2>`、`.fig-title`（推荐 `18–19px` 粗体）与 `.table-caption`（推荐 `16–17px` 粗体）必须写成传递完整结论判断的陈述句，**严禁模板空标题**（“引言/概述/方法论/总结”），**严禁 `图 1：`、`表 1：`、`01 ·`、`第一章` 等编号前缀或纯名词短语标题**。
   - 严禁伪刊头与装饰性英文标签（如 `PAGE 01`、`DATA BRIEF`、`ISSUE 01`）；可使用有真实语义信息的轻量中文定位眉题（`.kicker` / `.sec-kicker`，无衬线体）与读图导语（`.fig-sub`）。
6. **视觉媒介双轨分工、SVG 规范与 A4 打印安全 (Media, SVG & Print)**：
   - 定量图表与抽象结构用纯静态内联 `<svg class="chart">`（全宽 `viewBox="0 0 840–920 <h>"`，可选 `<g class="bar-row|dot-node|layer-row">` + `<title>` + 纯 CSS `:not(:hover)` 聚焦）；**具象物理/空间结构（如建筑轴测剖面、立体装配流程）改用无缝白底工程线稿插画**（`.tech-illus`，详见 `references/diagram-routing.md`）。
   - 所有图形与标签须落在 `viewBox` 内，无裁切、无重叠、无折线压字，严禁 `//` 分隔符；每个 `<figure>` 保持三层结构（`.fig-head` 含 `.fig-title`/`.fig-sub` + 图形 + `<figcaption>`）。
   - 表格推荐开放式 Booktabs 三线表，**常规报告建议不超过 3 张（超过 4 张触发告警）**；正文讲因果与权衡，不复述表格数据。
   - **A4 打印隔离**：全部响应式折叠规则必须写为 `@media screen and (max-width: ...)`，并配套完整 `@media print`（`@page { size: A4; }`、`print-color-adjust: exact`、`thead { display: table-header-group }`、`break-inside: avoid`、`break-after: avoid`）。

---

## 二、 题材驱动的高自由度排版与图解工具箱 (Flexible Kit)

### 1. 五大题材视觉资产指南 (按需选配 1–3 个)
详细图谱、SVG 留白预算、纯 CSS hover 范式与白底技术插画提示词公式见 `references/diagram-routing.md`：

* **技术 / 系统 / 学术综述**：无描边分层色带架构图、演进轨迹图、时序解耦图；具象物理剖面改用无缝白底技术插画；仅在确有协议/数学指标时配套 `.schema-spec`。
* **财务 / 投资 / 商业**：单色系横向排名/区间套柱图、杜邦 ROE 分解树、资金流向桑基图、毛利桥梁瀑布图；配三线表。
* **宏观 / 产业 / 供应链**：产业链价值传导图、供需周期时钟图、价值链利润池拆解。
* **消费 / 生活 / 品牌**：品牌认知 2x2 象限矩阵、消费者决策漏斗图、价格带分布图。
* **文娱 / 传媒 / 游戏**：IP 宇宙衍生网络谱系、工业化制作管线时序图。

### 2. 核心排版组件选配

| 组件类名 | 功能与适用场景 | 约束 |
| :--- | :--- | :--- |
| **`.hero` + `.emphasis-block` / `.kpi-strip`** | 首屏结论先行 + 全页唯一超大核心指标 + 可选 3 个克制辅助指标（`align-items: start`）。 | 标配（二选一，避免双重拥挤） |
| **`.verdict-strip`** | 首屏下方的 3 栏核心判断条带（单根分隔线）。 | 可选 |
| **`.sec-split-head` + `.sec-split-body`** | **`5:7`** 左右非对称分栏章节，左放论点与导语，右展推演。 | 推荐 |
| **`.kpi-row`** | 3–4 列开放式横向关键指标条带（`align-items: start`）。 | 可选 |
| **`.pillar` / `.pillar-accent` / `.pillar-alert`** | 开放式多列语义条带（顶部发丝线 / 2px 主色线 / 2px 辅色线）。 | 推荐 |
| **`.pull-band` / `.band-dark`（别名 `.dark-band`）** | 全宽真满幅通栏高潮带：同色系浅底或 `#11161C` 深炭灰转折带。 | 可选（**整页合计上限 1 处**） |
| **三线表 `table`（配 `.table-caption`、`.lead`、`.num`）** | 顶底粗线开放式表格；支持 `rowspan` 合并去重。 | 推荐（建议 `<= 3` 张，`> 4` 告警） |
| **`.tech-illus`（微纸底加 `.multiply`）** | 具象物理/空间结构无缝白底工程线稿插画，`0px` 直角铺满内容宽。 | 按需 |
| **`.schema-spec`** | 左发丝线代码/配置/规约块。 | 仅限技术/量化题材 |
| **`ul.clean-list` / `ol.clean-list`** | 破折号或等宽计数器序号的无卡片列表。 | 推荐 |
| **`.sources-list`** | 文末双栏流式参考来源列表。 | 标配 |

---

## 三、 三阶段生成 SOP

### 阶段一：意图、深度与调性定调
1. **提取核心断言**：确定 30 秒心智模型与全页唯一核心大数字，精炼杂志级主标题。
2. **按题材选择预设与调性**（详见 `references/tone-routing.md`）：
   - **`--preset deep-research`**：冷纸双阶底 + 深青绿/锈橙，`Noto Serif SC` 标题 + `Noto Sans SC` 正文 + `JetBrains Mono`（研究/学术/工程系统）。
   - **`--preset business-finance`**：净灰白双阶底 + 深蓝/琥珀锈，`Inter` + `Noto Sans SC` + `IBM Plex Mono`（商业/财报/策略）。
   - **`--preset consumer-editorial`**：暖米白双阶纸底 + 靛蓝/陶红，`Instrument Serif` + `Noto Serif SC` + `Noto Sans SC`（消费/品牌/生活）。
   - **`--preset editorial-white`**：纯白 `#FFFFFF` 画布 + `#11161C` `.band-dark` 转折带 + 青蓝/铁锈红，`IBM Plex Sans` + `Noto Sans SC` + `IBM Plex Mono`（极简编辑风、基准测试、无缝融合白底线稿插画）。
   - **版式与配色解耦**：`--preset` 管字体与版面；显式传入 `--theme` 时仅替换浅色 token（保留 `--dark-*`）。可选 `cobalt-chalk`、`swiss-red-neutral`、`forest-porcelain`、`ink-ivory`、`claret-paper`、`anthropic-orange-blue`。
3. **正表互补剪裁**：正文讲因果与权衡，表格供精确速查，图表呈空间/数量关系。

### 阶段二：叙事大纲与编辑级视觉规划
1. **拟定断言句标题**：所有 `<h2>`、`.fig-title`、`.table-caption` 直陈结论，无编号前缀。
2. **确定媒介分工**：精确数据/抽象分层画内联 SVG（含 `<title>` 与纯 CSS hover）；具象物理剖面出无缝白底技术插画。
3. **节奏交替**：在 `5:7` 分栏、多列 `.pillar`、`.kpi-row`、全宽图解、三线表与单处通栏带（`.pull-band` 或 `.band-dark`）间交替推进。

### 阶段三：HTML 构建、静态校验与三态视觉审计
1. **脚手架生成**：调用 `scripts/scaffold.py` 初始化。
2. **填充内容与校验**：替换占位符，严守正表互补、`<var>`/`−`、Mono 收口与打印规则。
3. **构建与三态审计**：运行 `scripts/build_report.py <report.html> --visual-audit`（自动完成安全压缩内联、静态分级校验、以及桌面 1440px / A4 打印态 718px / 移动 390px 渲染审计，成功时输出 `BUILD STATUS: PASSED`）。

---

## 四、 配套工具脚本使用说明

脚本位于本 Skill 目录的 `scripts/` 下：

### 1. 题材驱动的脚手架生成 (Scaffold)
```bash
python scripts/scaffold.py --preset deep-research --title "报告核心主标题" --deck "调研导语" --output report.html
python scripts/scaffold.py --preset business-finance --title "报告核心主标题" --deck "调研导语" --output report.html
python scripts/scaffold.py --preset consumer-editorial --title "报告核心主标题" --deck "调研导语" --output report.html
python scripts/scaffold.py --preset editorial-white --title "报告核心主标题" --deck "调研导语" --output report.html

# 可选：显式启用扩展配色（不改变 --dark-* 暗色通栏变量）
python scripts/scaffold.py --preset deep-research --theme cobalt-chalk --title "报告核心主标题" --deck "调研导语" --output report.html
```

`anthropic-orange-blue` 按源模板保留橙色 `#C06A3F` 与蓝色 `#6A9BCC` 原值，不满足 AAA 对比度校验；使用时请传 `--allow-contrast-warnings`（仅豁免对比度错误，安全红线仍强制）。

### 2. 本地资产 Base64 内联与安全压缩 (Inline Assets)
```bash
python scripts/inline_assets.py <input.html> [output.html] --max-mb 6.0
```
超体积且已安装 Pillow 时自动逐档压缩；透明通道图片会先合成为纯白底再转 JPEG，避免出现黑框。

### 3. 静态安全、对比度与规范校验 (Validate Report)
```bash
python scripts/validate_report.py <report.html>
```

### 4. 一键构建、三态视觉审计与 A4 PDF 导出 (Build Report)
```bash
# 基础内联 + 分级校验
python scripts/build_report.py <input.html> [output.html]

# 开启 Playwright 三态审计（桌面 1440px + A4 打印态 718px + 移动 390px；自动回退系统 Chrome/Edge）
python scripts/build_report.py <input.html> [output.html] --visual-audit

# 可选：导出 A4 PDF 或保存桌面审计截图
python scripts/build_report.py <input.html> [output.html] --visual-audit --screenshots-dir audit --pdf report.pdf

# 使用 anthropic-orange-blue 主题时（仅豁免对比度告警，绝不豁免安全红线）
python scripts/build_report.py <input.html> [output.html] --allow-contrast-warnings --visual-audit
```

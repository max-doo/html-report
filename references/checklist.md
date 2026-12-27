# 发布前 10 项逐条自检清单 (Pre-flight Checklist)

在交付或发布可视化 HTML 报告前，必须逐项核对并确保全部达标：

1. **[全局字号与真实 WCAG 对比度]**：
   - 全局文本、表头、图注、SVG 刻度与标签字号**推荐 `>= 12px`**（正文推荐 `15–16px`）；硬底线 `>= 11px`（`11–11.9px` 仅告警不阻断）。
   - 主画布（`--paper`）与深色转折带（`--dark-bg`）上的全部文本对比度 `>= 7:1`（WCAG AAA）；过渡带（`--band`）文本对比度 `>= 6.5:1`。
   - 页面包裹在 `max-width: 1360px–1400px` 居中容器内；正文行宽控制在 `66–72ch`。
2. **[中文排版性格、换行与等宽收口]**：
   - 中文标题显式配置合适的中文字体映射（如 `Noto Serif SC` 或 `IBM Plex Sans + Noto Sans SC`）。
   - `<h1>`、`<h2>`、`.pull-quote` 显式声明 `text-wrap: pretty;`（勿用 `balance`，也勿设窄 `ch` 宽度）。
   - **等宽字体严格收口**：仅用于 `thead th`、坐标轴刻度、数字、KPI 数值与代码规约块，绝不用作 `.kicker`/`.sec-kicker`/`.pillar-tag`/`.pull-note` 等中文装饰标签。
   - 表格纯数值列使用 `.num`（负数用标准减号 `−` U+2212，勿混入中文词组），短主键列使用 `.lead`（`white-space: nowrap`）；静态 HTML 禁止原样残留 `$p = 0.008$` 等 LaTeX 公式。
3. **[色彩克制与单一视觉重心]**：
   - 遵循 85% 中性面 + 10% 主强调色 + 5% 语义辅色配比。
   - 全页仅保留 **1 个**超大号核心指标（`.emphasis-num` 或 `.kpi-emphasis`）；多列 `.kpi-strip` / `.kpi-row` 必须 `align-items: start`。
   - 全宽通栏带（`.pull-band` 或 `.band-dark`）**整页合计上限 1 处**；亮色 SVG 内部零大面积实心纯黑砖块。
4. **[全域零卡片与去冗余边框]**：
   - HTML 零卡片盒子；SVG 内部拒绝四边封闭彩色描边盒子堆砌。
   - 同一边界只画一根线，无双横线叠加。
5. **[断言式无编号标题与有效语义导引]**：
   - 所有 `<h2>`、`.fig-title`（`18–19px` 粗体）、`.table-caption`（`16–17px` 粗体）均为传递结论的完整陈述句，无模板空标题，无 `图 1：` / `表 1：` / `01 ·` 编号前缀。
   - 严禁伪刊头或装饰性英文标签（如 `PAGE 01`、`DATA BRIEF`、`ISSUE 01`）；可使用有真实语义的轻量中文眉题（`.kicker` / `.sec-kicker`）。
6. **[版式交替节奏、表格克制与正表互补]**：
   - 相邻两节不重复相同布局，在 `5:7` 非对称分栏、多列 `.pillar`、`.kpi-row`、全宽图解、三线表与单处通栏间交替推进。
   - **表格常规建议不超过 3 张（超过 4 张触发告警）**；正文讲因果与权衡，不复述表格数据；同类多行表格优先 `rowspan` 去重。
7. **[媒介双轨分工、SVG 规范与零碰撞]**：
   - 定量图表与抽象结构用手写内联 SVG（全宽 `viewBox="0 0 840–920"`，横向条形图左留 220–240px / 行高 >= 48px / 右留 80–90px，单色系编码，可选 `<title>` + 纯 CSS `:not(:hover)` 聚焦）。
   - 具象物理/空间结构改用无缝白底技术插画（`.tech-illus`，`0px` 直角铺满内容宽，微纸底加 `.multiply`）。
   - 无裁切、无文字重叠、无折线穿字、无 `//` 分隔符；每个 `<figure>` 具备 `.fig-title` + `.fig-sub` + `<figcaption>` 三层结构。
8. **[A4 打印与响应式隔离]**：
   - 全部响应式折叠规则限定在 `@media screen and (max-width: ...)`，避免导出 A4 PDF 时误塌缩为单栏。
   - 包含完整 `@media print`（`@page { size: A4; }`、`print-color-adjust: exact`、`thead { display: table-header-group }`、图表与行 `break-inside: avoid`、标题 `break-after: avoid`）。
9. **[事实追溯与单文件体积控制]**：
   - 数据口径自洽，外部事实提供来源链接，文末配双栏 `.sources-list`。
   - 所有本地图片已 Base64 内联（超 6MB 自动安全铺白底降档压缩）。
10. **[纯静态安全与三态构建门禁]**：
    - 零 `<script>`、零内联事件、零表单标签；除 Google Fonts 外零外链资源（永不可豁免）。
    - 运行 `python scripts/build_report.py <report.html> --visual-audit`，确认输出 **`BUILD STATUS: PASSED`** 且无阻断级渲染缺陷。

# 图表与图解题材路由表、双轨媒介分工及编辑级 SVG 规范

深度可视化报告的视觉品质在于：**“抽象结构与定量数据画高精致内联 SVG，具象物理/空间结构走无缝白底技术插画”**——各司其职，且与正文排版高度统一。

---

## 一、 视觉媒介双轨分工：什么画 SVG，什么出位图插画

| 媒介类型 | 适用内容 | 落地标准 |
| :--- | :--- | :--- |
| **纯静态内联 `<svg>`** | 定量图表（条形、折线、散点、区间套柱、象限）、抽象系统分层架构、业务时序流、杜邦树、桑基图、价值链传导 | 手写 `<svg class="chart">`，无 JS 图表库，无封闭卡片框堆积；支持 `<title>` + 纯 CSS `:not(:hover)` 聚焦。 |
| **无缝白底技术插画（AI 生图）** | 具象物理结构与空间透视机制（建筑轴测剖面、硬件内部拆解、BOM 到产线的立体流程） | **不要硬写复杂 SVG 路径**。生成纯白背景工程线稿图，`0px` 直角铺满内容宽，上下 `1px solid var(--hair)` 细线（`.tech-illus`）。在微着色 `--paper` 画布上加 `.multiply`（`mix-blend-mode: multiply`）即可消除矩形白框色差。 |
| **开放式 Booktabs 三线表** | 多维精确值交叉对比（**常规建议不超过 3 张，超过 4 张告警**） | 顶底粗线、表头下 `1px` 线、无竖线斑马纹、`.table-wrap { overflow-x: auto }`；纯数值用 `.num`，短主键用 `.lead`。 |

### 无缝白底技术插画英文提示词模板

> 生图模型目前仍易把中文标注写变形，因此**图内仅放 3–4 个 1–2 词的简短英文专业术语，详细中文解释放进 HTML 的 `<figcaption>`**。

```text
Clean architectural technical axonometric exploded cutaway illustration of [核心对象] on a seamless pure white background, showing [中心骨架与周边拆解部件的几何关系]. Minimalist monochrome editorial architectural drawing style with crisp dark charcoal fine linework, subtle cool light grey architectural shading, and restrained deep architectural teal highlights on [需要强调的接口或关键流向]. Include four concise, clean regular-weight sans-serif callout labels with thin straight leader lines pointing to the respective parts: "[Label 1]", "[Label 2]", "[Label 3]", and "[Label 4]". Wide generous whitespace around the diagram, ultra-clean vector-like architectural drafting aesthetic, no decorative background, no frame or border.
```

---

## 二、 五大题材视觉资产匹配图谱 (按需选配 1–3 个)

| 题材类别 | 核心适用领域 | 推荐结构化图解 (SVG / 技术插画) | 推荐定量数据图表 (SVG) | 核心表达目的 |
| :--- | :--- | :--- | :--- | :--- |
| **1. 技术 / 系统 / 学术综述** | AI Agent、系统架构、工业平台、学科综述 | 无描边分层色带架构图、演进轨迹图、时序解耦图；具象设备/建筑改用 `.tech-illus` | Benchmark 对比图、区间套柱对比图 | 解构分层与演进节拍，揭示隔离机制与权衡。 |
| **2. 财务 / 投资 / 商业** | 企业财报、行业估值、投资尽调、SaaS 指标 | 杜邦 ROE 分解树、资金流向桑基图、毛利桥梁瀑布图 | 单色系横向排名柱图、估值散点图 | 展现价值分配、成本结构与单位经济模型。 |
| **3. 宏观 / 产业 / 供应链** | 半导体周期、制造出海、政策传导、供应链 | 产业链上中下游传导图、供需周期时钟图、利润池拆解 | 渗透率面积图、多周期时序折线 | 阐明政策冲击、供需拐点与再平衡。 |
| **4. 消费 / 生活 / 品牌** | 新零售、生活方式、品牌心智 | 品牌认知 2×2 象限矩阵、决策漏斗图、场景映射图 | 价格带分布图、复购率折线图 | 揭示情绪价值、溢价空间与破圈路径。 |
| **5. 文娱 / 传媒 / 游戏** | 游戏出海、影视音乐、IP 衍生 | IP 宇宙谱系网络、工业化管线时序图、叙事节奏图 | 留存衰减图、排期走势对比 | 传递文化张力与工业化管线效率。 |

---

## 三、 编辑级 SVG 制图规范

### 1. 延伸“零卡片纪律”至 SVG 内部
* 分层架构优先使用**无描边极浅色带（`fill="var(--band)"`）+ 左侧 `4px` 定位竖线**；右侧批注用开放式竖线/虚线与纯文字，拒绝四边封闭彩色描边盒子。
* 亮色画布内**严禁大面积实心纯黑/炭黑矩形块**（“黑砖块”）；高亮节点改用浅色带 + 辅色定位条，或主色圆点 + 虚线外环。

### 2. 比例尺、字号底线与条形图留白预算
* 全宽 SVG 推荐 `viewBox="0 0 840–920 <height>"`（`width="100%"`），避免 `< 680` 在桌面宽屏过度放大导致文字粗钝；分栏窄图可使用 `700` 宽 `viewBox`。
* **横向条形图推荐留白预算**：左侧预留 **`220–240px`** 给中文类目名，每行高度 **`>= 48px`**，右侧预留 **`80–90px`** 给数值标签，柱条与数值间距 `>= 8px`。
* **字号底线**：SVG 内部所有文本**推荐 `>= 12px`**（主标签 `13–14px`，次级说明与等宽坐标刻度 `12–12.5px`），硬底线 `>= 11px`（`11–11.9px` 仅汇总告警不阻断，`< 11px` 阻断）。注意窄屏 `390px` 下全宽大图会被等比缩小，若标签过密可在外层包 `overflow-x: auto` 并设 `min-width`。

### 3. 三色语义编码（严禁彩虹柱）
* **重点 / 目标序列**：主色 `--accent`（文字标签用高对比 `--accent-text`）。
* **基线 / 对照项**：同色系浅色延伸段，或中性灰 `#94A3B8`（**注意 `#94A3B8` 对比度仅 2.56:1，严禁作为文字色，文字请用 `--mute`**）。
* **风险 / 瓶颈 / 拐点项**：语义辅色 `--accent-2`（文字标签用 `--accent-2-text`），全图高亮项不超过 1–2 处。

### 4. 零 JS 纯 CSS 微交互与三层 `<figure>` 解剖
```css
svg.chart { display: block; width: 100%; height: auto; overflow: visible; }
.bar-row, .dot-node, .layer-row { transition: opacity 0.16s ease; }
svg.chart:hover .bar-row:not(:hover),
svg.chart:hover .dot-node:not(:hover),
svg.chart:hover .layer-row:not(:hover) { opacity: 0.42; }
```

```html
<figure>
  <div class="fig-head">
    <!-- 断言式无编号结论标题：18–19px 粗体，不写“图 1：对比” -->
    <div class="fig-title">纯大模型直连止步 50.2%，引入可执行代码校验后跃升至 98.4%</div>
    <div class="fig-sub">横轴为一次通过率；悬停任意条形可查看完整统计口径</div>
  </div>
  <svg class="chart" viewBox="0 0 860 180" width="100%" role="img" aria-label="不同方案通过率对比">
    <g class="bar-row">
      <title>纯大模型直连基线（100 项任务）：50.2%</title>
      <text x="236" y="69" font-size="13.5" fill="#2D3748" text-anchor="end">纯大模型直连基线</text>
      <rect x="250" y="50" width="251" height="28" fill="#C44D34" />
      <text x="513" y="69" font-family="'IBM Plex Mono', monospace" font-size="13.5" font-weight="600" fill="#912F1B">50.2%</text>
    </g>
  </svg>
  <figcaption>数据来源与口径说明（12–12.5px，--mute 颜色，不加顶部横线）。</figcaption>
</figure>
```

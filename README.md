# html-report

一个面向 AI Agent 的 Skill，用于将长文档、Markdown 笔记、调研资料或原始数据，转化为**杂志级、零卡片、单文件自包含的静态 HTML 报告**。

产出的 `.html` 文件不依赖后端与外部脚本，浏览器直接双击即可离线阅读与分享。

---

## 效果展示

| Deep Research | Business Finance | Consumer Editorial |
| :---: | :---: | :---: |
| [![Deep Research 示例](showcase/deep-research/social-3x4.png)](showcase/deep-research/report.html) | [![Business Finance 示例](showcase/business-finance/social-3x4.png)](showcase/business-finance/report.html) | [![Consumer Editorial 示例](showcase/consumer-editorial/social-3x4.png)](showcase/consumer-editorial/report.html) |

---

## 核心特性

* **纯静态与单文件自包含**：严禁 `<script>`、内联事件与交互表单标签；本地图片自动内联为 Base64 Data URI，除 Google Fonts 外零外部资源依赖，单个 `.html` 即可交付归档。
* **出版级零卡片版式**：采用 `1360px–1440px` 受控流体 12 列网格与 `68–72ch` 黄金阅读行宽，依靠留白节距、发丝线与双阶浅底（`--paper` / `--band`）组织信息层级，避免粗糙的卡片堆砌。
* **题材驱动预设、扩展色板与双阶/暗色通栏**：内置 `deep-research`、`business-finance`、`consumer-editorial` 与经典纯白 `editorial-white` 四套预设及 6 套解耦 `--theme` 配色，内置真满幅 `.pull-band` 与 `.band-dark` 转折带。
* **A4 打印安全与三态校验流水线**：全预设严格隔离 `@media screen` 与完整 `@media print`（避免导出 PDF 塌缩为单栏或图表腰斩）；配套安全压缩 Base64 内联、分级静态校验（安全红线永不可豁免）与 Playwright 三态视觉审计（桌面 1440px / A4 打印态 / 移动 390px，自动回退系统 Chrome/Edge）。

---

## 安装指南

你可以直接复制下方指令发给你的 AI Agent 自动完成安装，也可以通过命令行手动安装。

### 方式一：复制指令，让 AI Agent 自动安装（推荐）

#### A. 安装到当前项目（项目级 Skill，适合随项目共享）

复制以下内容发送给你的 Agent（如 Antigravity、Claude Code、Codex 等）：

```text
请帮我把 html-report 这个 skill 安装到当前项目的 skills 目录中：
1. 仓库地址：https://github.com/max-doo/html-report.git
2. 目标位置：如果当前项目已有 .agent/skills/、.agents/skills/、.claude/skills/ 或 .codex/skills/，请安装到对应目录下的 html-report/；如果没有，默认创建并使用 .agent/skills/html-report/（如果是 Claude Code 或 Codex 环境，请优先放到对应的 .claude/skills/html-report/ 或 .codex/skills/html-report/）。
3. 克隆或下载仓库内容到目标目录后，删除目标目录内的 .git 文件夹（避免嵌套 Git 仓库冲突），并确认 SKILL.md、references/ 和 scripts/ 均存在。
```

#### B. 安装到全局（所有项目通用）

复制以下内容发送给你的 Agent：

```text
请帮我把 html-report 这个 skill 安装到本机的全局 skills 目录中：
1. 仓库地址：https://github.com/max-doo/html-report.git
2. 根据你当前运行的 Agent 环境选择全局目录：
   - Antigravity: ~/.gemini/config/skills/html-report
   - Claude Code: ~/.claude/skills/html-report
   - Codex: ~/.codex/skills/html-report
3. 将仓库克隆到上述目录，并检查 SKILL.md、references/ 和 scripts/ 是否完整可用。
```

---

### 方式二：手动命令行安装

#### 1. 安装到当前项目

```bash
# macOS / Linux（以 .agent/skills 为例，如使用 Claude Code 可改为 .claude/skills）
mkdir -p .agent/skills
git clone --depth 1 https://github.com/max-doo/html-report.git .agent/skills/html-report
rm -rf .agent/skills/html-report/.git
```

```powershell
# Windows PowerShell
New-Item -ItemType Directory -Force -Path ".agent\skills" | Out-Null
git clone --depth 1 https://github.com/max-doo/html-report.git ".agent\skills\html-report"
Remove-Item -Recurse -Force ".agent\skills\html-report\.git"
```

#### 2. 安装到全局目录（以 Antigravity 为例）

```bash
# macOS / Linux
mkdir -p ~/.gemini/config/skills
git clone --depth 1 https://github.com/max-doo/html-report.git ~/.gemini/config/skills/html-report
```

```powershell
# Windows PowerShell
New-Item -ItemType Directory -Force -Path "$HOME\.gemini\config\skills" | Out-Null
git clone --depth 1 https://github.com/max-doo/html-report.git "$HOME\.gemini\config\skills\html-report"
```

> 如使用其他工具，将目标路径替换为对应的全局目录即可：
> * Claude Code：`~/.claude/skills/html-report`
> * Codex：`~/.codex/skills/html-report`

*(安装完成后，重新打开会话即可通过 `/html-report` 或自然语言触发该 Skill。)*

---

## 使用方法

### 在 Agent 对话中使用

* **斜杠命令显式调用**：
  ```text
  /html-report 把 @docs/research-notes.md 转化为一份单页 HTML 报告
  ```
* **自然语言自动触发**：
  直接向 Agent 提出需求，例如：
  * “帮我把这份调研文档转成网页报告”
  * “基于这些数据生成一份杂志风格的静态 HTML 分析报告”

### 配套脚本独立调用（可选）

基础脚手架、Base64 内联与静态规范校验仅依赖 **Python 3.10+ 标准库**，无需安装第三方包。

```bash
# 1. 生成题材脚手架（可选：deep-research | business-finance | consumer-editorial | editorial-white）
python scripts/scaffold.py \
  --preset deep-research \
  --title "报告核心主标题" \
  --deck "调研导语与核心结论" \
  --output report.html

# 2. 显式指定扩展配色；不传 --theme 时保留该 preset 的原有默认配色（--dark-* 不受影响）
python scripts/scaffold.py \
  --preset deep-research \
  --theme cobalt-chalk \
  --title "报告核心主标题" \
  --deck "调研导语与核心结论" \
  --output report.html

# 3. 一键完成安全压缩 Base64 内联 + 分级规范校验
python scripts/build_report.py report.html

# 4. 开启 Playwright 三态视觉审计（桌面 1440px + A4 打印态 + 移动 390px），可选导出 A4 PDF
python scripts/build_report.py report.html --visual-audit --pdf report.pdf
```

可选主题包括：`cobalt-chalk`、`swiss-red-neutral`、`forest-porcelain`、`ink-ivory`、`claret-paper`、`anthropic-orange-blue`。主题与版式解耦，`--preset` 负责字体与版面，`--theme` 只替换浅色颜色 token。

`anthropic-orange-blue` 为源模板色彩的忠实映射，橙色 `#C06A3F` 与蓝色 `#6A9BCC` 未作加深处理，因此作为文字色时不满足 AAA 对比度校验；其余扩展主题均通过静态校验。使用该主题时，构建请显式加 `--allow-contrast-warnings`（仅豁免对比度错误，安全红线永不可豁免）。

如需启用 `--visual-audit` 渲染级视觉审计（检查 SVG 文字裁切/重叠、缩放比例及横向溢出）：

```bash
pip install playwright
playwright install chromium
```

---

## 目录结构

```text
html-report/
├── README.md                    # 项目说明与安装指南
├── SKILL.md                     # Skill 核心指令、设计底线与三阶段 SOP
├── references/
│   ├── tone-routing.md          # 四级主题调性矩阵与中文字体/色彩配比规范
│   ├── diagram-routing.md       # 五大题材图表选型与编辑级 SVG 语法规范
│   └── checklist.md             # 发布前 10 项自检清单
├── scripts/
│   ├── scaffold.py              # 题材驱动的 HTML 脚手架生成器
│   ├── inline_assets.py         # 本地图片 Base64 Data URI 内联封装工具
│   ├── validate_report.py       # 静态安全、WCAG 对比度与排版规范校验器
│   └── build_report.py          # 一键构建与可选 Playwright 视觉审计流水线
└── assets/                      # 附加模板或静态资源目录
```

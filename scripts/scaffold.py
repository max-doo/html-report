#!/usr/bin/env python3
"""
Scaffolding and component generator for magazine-grade visual HTML reports.
Provides 4 domain-adapted presets with restrained surface hierarchy, CJK-aware
typography pairings, Booktabs three-line tables, editorial inline SVGs with
zero-JS hover tooltips, full-bleed dark/tinted bands, and A4 print safety.

Presets:
  1. deep-research       (Academic, Technical, Systems & Industrial Deep Research)
  2. business-finance    (Macroeconomics, Industry Market & Financial Analysis)
  3. consumer-editorial  (Consumer, Lifestyle, Brand & Cultural Trends)
  4. editorial-white     (Pure #FFFFFF Canvas + #11161C Dark Band + IBM Plex Classic)

Optional color themes (decoupled from layout/typography; preserves --dark-* tokens):
  cobalt-chalk, swiss-red-neutral, forest-porcelain, ink-ivory,
  claret-paper, anthropic-orange-blue
"""

from __future__ import annotations

import argparse
import os
import re

DARK_TOKENS_CSS = """  --dark-bg: #11161C;
  --dark-ink: #F8FAFC;
  --dark-ink2: #D1DAE6;
  --dark-mute: #A8B5C4;
  --dark-hair: #2A3441;
  --dark-accent: #5EC2DC;
  --dark-accent-2: #F08A74;"""

SHARED_COMPONENT_CSS = """/* Multi-column KPI strip (align-items: start prevents digit misalignment) */
.kpi-strip {
  display: grid;
  grid-template-columns: 1.45fr 1fr 1fr 1fr;
  gap: 28px;
  border-top: 2px solid var(--ink);
  border-bottom: 1px solid var(--hair);
  padding: 24px 0 26px;
  margin: 24px 0 0;
  align-items: start;
}
.kpi-emphasis {
  font-family: var(--font-mono);
  font-size: clamp(36px, 4vw, 52px);
  font-weight: 600;
  line-height: 1.06;
  letter-spacing: -0.03em;
  color: var(--accent-text);
  white-space: nowrap;
  margin-bottom: 8px;
}
.kpi-row {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 24px;
  padding: 20px 0;
  border-top: 1px solid var(--hair);
  border-bottom: 1px solid var(--hair);
  margin: 24px 0;
  align-items: start;
}
.kpi-val {
  font-family: var(--font-mono);
  font-size: clamp(22px, 2.2vw, 28px);
  font-weight: 600;
  color: var(--ink);
  line-height: 1.15;
  white-space: nowrap;
  margin-bottom: 6px;
}
.kpi-val.accent { color: var(--accent-text); }
.kpi-val.alert { color: var(--accent-2-text); }
.kpi-desc { font-size: 12.5px; line-height: 1.52; color: var(--mute); }

/* Zero-JS SVG chart hover focus */
svg.chart { display: block; width: 100%; height: auto; overflow: visible; }
.bar-row, .dot-node, .layer-row { transition: opacity 0.16s ease; }
svg.chart:hover .bar-row:not(:hover),
svg.chart:hover .dot-node:not(:hover),
svg.chart:hover .layer-row:not(:hover) { opacity: 0.42; }

/* Seamless technical illustration container (for physical/axonometric bitmaps) */
.tech-illus {
  display: block;
  width: 100%;
  height: auto;
  border-radius: 0;
  border-top: 1px solid var(--hair);
  border-bottom: 1px solid var(--hair);
}
.tech-illus.multiply { mix-blend-mode: multiply; }

/* True full-bleed bands without horizontal overflow */
.pull-band {
  margin: 20px 0;
  padding: 52px 0;
  background: var(--band);
  color: var(--ink);
  box-shadow: 0 0 0 100vmax var(--band);
  clip-path: inset(0 -100vmax);
}
.band-dark, .dark-band {
  margin: 28px 0;
  padding: 56px 0 60px;
  background: var(--dark-bg);
  color: var(--dark-ink2);
  box-shadow: 0 0 0 100vmax var(--dark-bg);
  clip-path: inset(0 -100vmax);
}
.band-dark h2, .dark-band h2,
.band-dark h3, .dark-band h3,
.band-dark strong, .dark-band strong,
.band-dark .pull-quote, .dark-band .pull-quote { color: var(--dark-ink); }
.band-dark p, .dark-band p,
.band-dark li, .dark-band li { color: var(--dark-ink2); }
.band-dark .kicker, .dark-band .kicker,
.band-dark .sec-kicker, .dark-band .sec-kicker,
.band-dark .pillar-tag, .dark-band .pillar-tag,
.band-dark a, .dark-band a { color: var(--dark-accent); }
.band-dark .mute, .dark-band .mute,
.band-dark figcaption, .dark-band figcaption,
.band-dark .kpi-desc, .dark-band .kpi-desc { color: var(--dark-mute); }
.band-dark .pull-note, .dark-band .pull-note {
  color: var(--dark-accent-2);
  border-left-color: var(--dark-accent-2);
}
.band-dark .pillar, .dark-band .pillar { border-top-color: var(--dark-hair); }
.band-dark .pillar-accent, .dark-band .pillar-accent { border-top-color: var(--dark-accent); }
.band-dark .pillar-alert, .dark-band .pillar-alert { border-top-color: var(--dark-accent-2); }
.band-dark .pillar-alert .pillar-tag, .dark-band .pillar-alert .pillar-tag { color: var(--dark-accent-2); }
.band-dark .kpi-val, .dark-band .kpi-val { color: var(--dark-ink); }
.band-dark .kpi-val.accent, .dark-band .kpi-val.accent { color: var(--dark-accent); }
.band-dark .kpi-val.alert, .dark-band .kpi-val.alert { color: var(--dark-accent-2); }
.band-dark table, .dark-band table { border-top-color: var(--dark-ink); border-bottom-color: var(--dark-ink); }
.band-dark thead th, .dark-band thead th { color: var(--dark-ink); border-bottom-color: var(--dark-ink); }
.band-dark tbody td, .dark-band tbody td { color: var(--dark-ink2); border-bottom-color: var(--dark-hair); }
.band-dark td.lead, .dark-band td.lead,
.band-dark td.num, .dark-band td.num { color: var(--dark-ink); }"""

SHARED_PRINT_CSS = """@media print {
  @page { size: A4; margin: 12mm 10mm; background: #fff; }
  html, body {
    background: #fff !important;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }
  body { margin: 0 !important; padding: 0 !important; font-size: 13.5px; line-height: 1.62; }
  .page { max-width: none !important; margin: 0 !important; padding: 0 !important; }
  .hero { padding-bottom: 24px; }
  section { padding: 26px 0; }
  h1 { font-size: 28px !important; line-height: 1.24; }
  h2 { font-size: 19px !important; line-height: 1.34; }
  .emphasis-num, .kpi-emphasis { font-size: 34px !important; }
  .kpi-val { font-size: 20px !important; }
  .pull-band, .band-dark, .dark-band {
    margin: 18px 0 !important;
    padding: 24px 20px !important;
    box-shadow: none !important;
    clip-path: none !important;
    break-inside: avoid;
    page-break-inside: avoid;
  }
  table { width: 100% !important; font-size: 12px !important; }
  thead { display: table-header-group; }
  tr, li, img, svg, figure, blockquote, .kpi-strip, .kpi-row, .pillar, .pillar-accent, .pillar-alert, .schema-spec {
    break-inside: avoid;
    page-break-inside: avoid;
  }
  h1, h2, h3, .fig-head, .table-caption {
    break-after: avoid;
    page-break-after: avoid;
    break-inside: avoid;
  }
  .sources-list { column-count: 2; }
}"""


PRESETS = {
    "deep-research": """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;600&family=Noto+Sans+SC:wght@400;500;600;700&family=Noto+Serif+SC:wght@600;700;900&display=swap" rel="stylesheet">
<style>
/* Tier 3 Utilitarian · Academic & Technical Deep Research Preset */
:root {{
  --paper: #F6F8FA;
  --band: #EAEFF4;
  --band-deep: #DFEAEE;
  --ink: #0F172A;
  --ink2: #2B3645;
  --mute: #424E5E;
  --hair: #C9D4DF;
  --accent: #0E5A5A;
  --accent-text: #0B4747;
  --accent-2: #B5461B;
  --accent-2-text: #852F0F;
{dark_tokens}
  --pad-x: clamp(24px, 8.5vw, 108px);
  --font-display: "Noto Serif SC", "Songti SC", Georgia, serif;
  --font-sans: "Noto Sans SC", -apple-system, BlinkMacSystemFont, "PingFang SC", "Microsoft YaHei", sans-serif;
  --font-mono: "JetBrains Mono", "Noto Sans SC", monospace;
}}

*, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
html {{ font-size: 16px; -webkit-font-smoothing: antialiased; background: var(--paper); color: var(--ink); }}
body {{
  font-family: var(--font-sans);
  font-size: 15.5px;
  line-height: 1.74;
  color: var(--ink2);
  background: var(--paper);
  overflow-x: clip;
}}

.page {{
  max-width: 1400px;
  margin: 0 auto;
  padding: 64px var(--pad-x) 92px;
}}

/* 12-column open canvas grid */
.grid {{ display: grid; grid-template-columns: repeat(12, minmax(0, 1fr)); column-gap: 24px; row-gap: 24px; }}
.span-12 {{ grid-column: span 12; }}
.span-9  {{ grid-column: span 9; }}
.span-8  {{ grid-column: span 8; }}
.span-7  {{ grid-column: span 7; }}
.span-6  {{ grid-column: span 6; }}
.span-5  {{ grid-column: span 5; }}
.span-4  {{ grid-column: span 4; }}
.span-3  {{ grid-column: span 3; }}
.measure {{ max-width: 68ch; }}

/* Typography (CJK Serif display + Sans body; Mono strictly for headers/ticks/data/code) */
.kicker, .sec-kicker {{
  display: block;
  font-family: var(--font-sans);
  font-size: 12.5px;
  font-weight: 600;
  letter-spacing: 0.03em;
  color: var(--accent-text);
  margin-bottom: 10px;
}}

h1, h2 {{
  font-family: var(--font-display);
  color: var(--ink);
  text-wrap: pretty;
}}
h1 {{ font-size: clamp(30px, 3.8vw, 46px); line-height: 1.22; font-weight: 900; letter-spacing: -0.02em; margin-bottom: 18px; max-width: none; }}
h2 {{ font-size: clamp(22px, 2.3vw, 29px); line-height: 1.32; font-weight: 700; margin-bottom: 16px; }}
h3 {{ font-family: var(--font-sans); font-size: 16.5px; line-height: 1.42; font-weight: 700; color: var(--ink); margin-bottom: 8px; }}

p {{ max-width: 68ch; color: var(--ink2); margin-bottom: 14px; }}
p:last-child {{ margin-bottom: 0; }}
strong {{ color: var(--ink); font-weight: 600; }}
a {{ color: var(--accent-text); text-decoration: underline; text-underline-offset: 3px; text-decoration-thickness: 1px; }}
a:hover {{ color: var(--ink); }}
var {{ font-style: italic; font-family: Georgia, serif; }}

.mono, code {{ font-family: var(--font-mono); font-size: 13px; color: var(--accent-text); }}

/* Hero */
.hero {{ padding-bottom: 40px; border-bottom: 2px solid var(--ink); margin-bottom: 8px; }}
.hero-main {{ align-items: end; }}
.deck {{ font-size: 17px; line-height: 1.66; color: var(--ink2); max-width: 64ch; }}
.emphasis-block {{ border-left: 2px solid var(--accent); padding: 4px 0 4px 20px; }}
.emphasis-num {{ font-family: var(--font-mono); font-size: clamp(42px, 4.8vw, 60px); font-weight: 600; line-height: 1.06; letter-spacing: -0.03em; color: var(--accent-text); white-space: nowrap; margin-bottom: 10px; }}
.emphasis-cap {{ font-size: 13.5px; line-height: 1.56; color: var(--mute); }}

.meta-strip {{
  margin-top: 22px;
  padding-top: 14px;
  border-top: 1px solid var(--hair);
  display: flex;
  flex-wrap: wrap;
  gap: 8px 28px;
  font-size: 12.5px;
  color: var(--mute);
}}
.meta-strip strong {{ color: var(--ink); font-weight: 600; }}

/* Single-rule verdict strip */
.verdict-strip {{ margin-top: 28px; padding-top: 22px; border-top: 1px solid var(--hair); }}
.verdict-label {{ font-family: var(--font-sans); font-size: 13px; font-weight: 700; color: var(--accent-text); margin-bottom: 6px; }}
.verdict-item p {{ font-size: 14px; line-height: 1.64; }}

/* Sections (5:7 asymmetric split) */
section {{ padding: 48px 0; border-bottom: 1px solid var(--hair); }}
section.no-border {{ border-bottom: none; }}
.sec-split-head {{ grid-column: span 5; }}
.sec-split-head p {{ font-size: 14.5px; line-height: 1.66; color: var(--mute); }}
.sec-split-body {{ grid-column: span 7; }}

/* Open semantic pillars */
.pillar {{ border-top: 1px solid var(--hair); padding-top: 16px; }}
.pillar-accent {{ border-top: 2px solid var(--accent); padding-top: 16px; }}
.pillar-alert {{ border-top: 2px solid var(--accent-2); padding-top: 16px; }}
.pillar-tag {{ display: block; font-family: var(--font-sans); font-size: 12.5px; font-weight: 700; color: var(--accent-text); margin-bottom: 6px; }}
.pillar-alert .pillar-tag {{ color: var(--accent-2-text); }}
.pillar p, .pillar-accent p, .pillar-alert p {{ font-size: 14px; line-height: 1.66; }}

/* Clean lists */
ul.clean-list, ol.clean-list {{ list-style: none; margin: 10px 0 18px; }}
ul.clean-list li, ol.clean-list li {{ position: relative; padding-left: 20px; margin-bottom: 10px; font-size: 14.5px; line-height: 1.68; color: var(--ink2); max-width: 66ch; }}
ul.clean-list li::before {{ content: ""; position: absolute; left: 0; top: 11px; width: 7px; height: 2px; background: var(--accent); }}
ol.clean-list {{ counter-reset: item; }}
ol.clean-list li {{ counter-increment: item; padding-left: 28px; }}
ol.clean-list li::before {{ content: counter(item) "."; position: absolute; left: 0; font-family: var(--font-mono); font-size: 13px; font-weight: 600; color: var(--accent-text); }}

/* Figures (3-layer anatomy: takeaway title + sub -> SVG -> subtle source note) */
figure {{ margin: 28px 0 8px; padding-top: 18px; border-top: 1px solid var(--hair); width: 100%; }}
.fig-head {{ margin-bottom: 16px; }}
.fig-title {{ font-family: var(--font-sans); font-size: 18.5px; font-weight: 700; color: var(--ink); line-height: 1.38; margin-bottom: 5px; text-wrap: pretty; }}
.fig-sub {{ font-size: 13px; color: var(--mute); line-height: 1.55; }}
figcaption {{ margin-top: 12px; font-size: 12px; line-height: 1.58; color: var(--mute); }}

/* Booktabs three-line open tables */
.table-wrap {{ width: 100%; overflow-x: auto; margin-top: 22px; }}
.table-caption {{ font-size: 16.5px; font-weight: 700; color: var(--ink); line-height: 1.4; margin-bottom: 10px; text-wrap: pretty; }}
table {{ width: 100%; border-collapse: collapse; font-size: 13.5px; line-height: 1.58; border-top: 2px solid var(--ink); border-bottom: 2px solid var(--ink); }}
thead th {{ font-family: var(--font-mono); text-align: left; font-size: 12px; font-weight: 600; color: var(--ink); padding: 11px 14px 11px 0; border-bottom: 1px solid var(--ink); vertical-align: bottom; white-space: nowrap; }}
tbody td {{ padding: 11px 14px 11px 0; border-bottom: 1px solid var(--hair); vertical-align: top; color: var(--ink2); }}
tbody tr:last-child td {{ border-bottom: none; }}
td.lead {{ font-weight: 600; color: var(--ink); white-space: nowrap; }}
td.num, th.num {{ font-family: var(--font-mono); font-size: 13px; color: var(--ink); white-space: nowrap; font-variant-numeric: tabular-nums; }}

/* Technical / Formula Spec Block (only for technical/quantitative topics) */
.schema-spec {{ border-left: 2px solid var(--accent); padding: 6px 0 6px 18px; margin: 14px 0 18px; font-family: var(--font-mono); font-size: 13px; line-height: 1.65; color: var(--ink); overflow-x: auto; }}

.pull-quote {{ font-family: var(--font-display); font-size: clamp(20px, 2.2vw, 27px); line-height: 1.42; font-weight: 700; color: var(--ink); text-wrap: pretty; margin-bottom: 14px; }}
.pull-note {{ font-family: var(--font-sans); font-size: 13.5px; color: var(--accent-2-text); font-weight: 600; padding-left: 14px; border-left: 3px solid var(--accent-2); line-height: 1.64; }}

/* Sources */
footer.refs {{ padding-top: 38px; border-top: 2px solid var(--ink); }}
.sources-list {{ padding-left: 22px; column-count: 2; column-gap: 36px; font-size: 12.5px; line-height: 1.64; color: var(--mute); }}
.sources-list li {{ margin-bottom: 8px; break-inside: avoid; }}

{shared_css}

@media screen and (max-width: 960px) {{
  .span-9, .span-8, .span-7, .span-6, .span-5, .span-4, .span-3, .sec-split-head, .sec-split-body {{ grid-column: span 12; }}
  .emphasis-block {{ border-left: none; border-top: 2px solid var(--accent); padding: 14px 0 0; margin-top: 16px; }}
  .kpi-strip, .kpi-row {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
  .sources-list {{ column-count: 1; }}
}}
@media screen and (max-width: 560px) {{
  .kpi-strip, .kpi-row {{ grid-template-columns: 1fr; }}
}}
{print_css}
</style>
</head>
<body>
<main class="page">

  <header class="hero">
    <div class="grid hero-main">
      <div class="span-8">
        <span class="kicker">深度研究 · 核心架构与实证解构</span>
        <h1>{title}</h1>
        <p class="deck">{deck}</p>
        <div class="meta-strip">
          <span><strong>研究范围：</strong>在此注明样本跨度或覆盖领域</span>
          <span><strong>核心方法：</strong>在此注明实证数据或文献口径</span>
        </div>
      </div>
      <div class="span-4">
        <div class="emphasis-block">
          <div class="emphasis-num">78.4%</div>
          <div class="emphasis-cap">首屏核心量化断言或关键基准指标，简明标明数据来源与统计口径。</div>
        </div>
      </div>
    </div>

    <div class="grid verdict-strip">
      <div class="span-4 verdict-item">
        <div class="verdict-label">核心机制 · 底层驱动</div>
        <p>概括首个维度的关键判断，直接点明因果链条与演进本质。</p>
      </div>
      <div class="span-4 verdict-item">
        <div class="verdict-label">关键权衡 · 适用边界</div>
        <p>对比主流路径的成本与收益边界，明确方案失效的前置条件。</p>
      </div>
      <div class="span-4 verdict-item">
        <div class="verdict-label">前沿趋势 · 落地拐点</div>
        <p>指出未来 3–5 年的决定性技术变量与组织落地门槛。</p>
      </div>
    </div>
  </header>

  <section class="grid">
    <div class="sec-split-head">
      <span class="sec-kicker">理论边界与演进驱动</span>
      <h2>核心瓶颈不在单点效率，而在跨层节拍与接口治理</h2>
      <p>用 1–2 句话精炼本节主旨，为右侧推演建立清晰视角。</p>
    </div>
    <div class="sec-split-body measure">
      <p>深入展开论证段落。基于一手数据、权威文献或系统参数阐明因果机制，统计口径用语义标签呈现（如 <var>p</var> = 0.004，<var>R</var><sup>2</sup> = 0.81，不要原样粘贴 LaTeX 定界符）。</p>
      <ul class="clean-list">
        <li><strong>结构性矛盾一：</strong>说明底层重资产稳定周期与上层高频需求迭代之间的张力。</li>
        <li><strong>结构性矛盾二：</strong>对比理想框架与工程落地现实的断层，揭示隐性维护代价。</li>
      </ul>
    </div>
  </section>

  <section class="no-border">
    <div class="grid">
      <div class="span-12">
        <span class="sec-kicker">系统分层架构与演进节拍解构</span>
        <h2>无描边分层色带与快慢节拍隔离构成现代系统核心底座</h2>
        <p>通过清晰的边界契约将高频迭代层与长周期稳定层解耦，是控制复杂度扩散的根本手段。</p>
      </div>

      <div class="span-12">
        <figure>
          <div class="fig-head">
            <div class="fig-title">接口契约冻结后，软件创新层得以脱离底层硬件的跨代长周期</div>
            <div class="fig-sub">左侧以无描边柔和色带呈现层级职责，右侧揭示迭代节拍分化；悬停任意层可聚焦查看</div>
          </div>
          <svg class="chart" viewBox="0 0 900 330" width="100%" role="img" aria-label="系统分层架构与节拍隔离示意图">
            <g class="layer-row">
              <title>L4 治理层：以数字主线统一管控多域变体与标准规范</title>
              <rect x="20" y="16" width="580" height="62" fill="#EAEFF4" />
              <line x1="20" y1="16" x2="20" y2="78" stroke="#0E5A5A" stroke-width="4" />
              <text x="38" y="42" font-size="14" font-weight="700" fill="#0F172A">L4 · 知识资产、规则引擎与跨职能治理层</text>
              <text x="38" y="63" font-size="12.5" fill="#2B3645">标准规范库 · 配置规则 · 权威真相源与跨团队协作契约</text>
            </g>

            <g class="layer-row">
              <title>L3 软件栈：按周/月持续部署，构成核心创新引擎</title>
              <rect x="20" y="90" width="580" height="66" fill="#DFEAEE" />
              <line x1="20" y1="90" x2="20" y2="156" stroke="#B5461B" stroke-width="4" />
              <text x="38" y="116" font-size="14" font-weight="700" fill="#0F172A">L3 · 软件栈、智能调度与应用数据层（核心创新引擎）</text>
              <text x="38" y="138" font-size="12.5" fill="#2B3645">服务化中间件 · 虚拟化隔离 · 标定参数与持续在线演进</text>
            </g>

            <g class="layer-row">
              <title>L2 接口契约：冻结空间、能源与通信协议，阻断连锁变更</title>
              <rect x="20" y="168" width="580" height="60" fill="#EAEFF4" />
              <line x1="20" y1="168" x2="20" y2="228" stroke="#0E5A5A" stroke-width="4" />
              <text x="38" y="194" font-size="14" font-weight="700" fill="#0F172A">L2 · 标准化接口契约与显性设计规则（变更防火墙）</text>
              <text x="38" y="215" font-size="12.5" fill="#2B3645">空间约束 · 能源与通信协议契约 — 冻结边界阻断连锁变更</text>
            </g>

            <g class="layer-row">
              <title>L1 核心底座：维持 5–10 年架构稳定以摊薄重资产投入</title>
              <rect x="20" y="240" width="580" height="64" fill="#EAEFF4" />
              <line x1="20" y1="240" x2="20" y2="304" stroke="#0E5A5A" stroke-width="4" />
              <text x="38" y="266" font-size="14" font-weight="700" fill="#0F172A">L1 · 底层核心底座与规模化交付基础设施</text>
              <text x="38" y="288" font-size="12.5" fill="#2B3645">高复用公共硬件/算力底座 · 柔性产线与标准化供应网络</text>
            </g>

            <line x1="628" y1="20" x2="628" y2="302" stroke="#C9D4DF" stroke-width="1.5" />

            <line x1="650" y1="90" x2="650" y2="156" stroke="#B5461B" stroke-width="3" />
            <text x="664" y="113" font-size="13.5" font-weight="700" fill="#852F0F">高频敏捷演进节拍</text>
            <text x="664" y="133" font-size="12.5" fill="#2B3645">按周/月持续部署与远程升级</text>
            <text x="664" y="151" font-size="12" fill="#424E5E">功能演进脱离底层长周期束缚</text>

            <line x1="646" y1="198" x2="880" y2="198" stroke="#0E5A5A" stroke-width="1.5" stroke-dasharray="5 3" />
            <text x="664" y="190" font-size="12.5" font-weight="700" fill="#0B4747">接口冻结与解耦界面</text>
            <text x="664" y="216" font-size="12" fill="#424E5E">隔离上下层变更传播（Knock-on）</text>

            <line x1="650" y1="240" x2="650" y2="304" stroke="#0E5A5A" stroke-width="3" />
            <text x="664" y="264" font-size="13.5" font-weight="700" fill="#0B4747">长周期跨代冻结节拍</text>
            <text x="664" y="284" font-size="12.5" fill="#2B3645">维持 5–10 年底层架构稳定</text>
            <text x="664" y="302" font-size="12" fill="#424E5E">摊薄重资产与安全认证投入</text>

            <text x="664" y="42" font-size="13.5" font-weight="700" fill="#0F172A">跨周期治理中枢</text>
            <text x="664" y="62" font-size="12" fill="#424E5E">以数字主线统一管控多域变体追溯</text>
          </svg>
          <figcaption>注：示意图用于展示无卡片分层色带语法；请替换为报告实际架构内容与权威文献来源。</figcaption>
        </figure>
      </div>
    </div>
  </section>

  <!-- Full-bleed highlight band (limit 1 per report; swap class to .band-dark when dark contrast fits) -->
  <aside class="pull-band">
    <div class="grid">
      <div class="span-8">
        <span class="kicker" style="color: var(--accent-2-text);">批判性实证洞察 · 关键转折判断</span>
        <div class="pull-quote">在此提炼全篇最具穿透力的反直觉结论或实证警示，直击核心权衡。</div>
        <p style="max-width: 62ch;">补充 1–2 句权威实证数据或关键机制阐释，使高潮洞察建立在严密证据之上。</p>
      </div>
      <div class="span-4" style="align-self: center;">
        <div class="pull-note">
          核心决策判据：<br>
          优先标准化高成本、低用户感知差异的幕后模块；保留前端差异化空间。
        </div>
      </div>
    </div>
  </aside>

  <section class="no-border">
    <div class="grid">
      <div class="span-12">
        <span class="sec-kicker">跨方案横向对照</span>
        <h2>主流方案在架构机制、交付效率与适用边界上显著分化</h2>
      </div>
      <div class="span-12 table-wrap">
        <div class="table-caption">协议总线显著压低长期维护成本，混合编排则以治理复杂度换取迭代速度</div>
        <table>
          <thead>
            <tr>
              <th>类别</th>
              <th>方案 / 范式</th>
              <th>核心机制与架构特征</th>
              <th class="num">成本变动</th>
              <th>适用优势与现实局限</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td class="lead">范式一</td>
              <td class="lead">标准化协议总线</td>
              <td>明确冻结跨层接口契约，支持多团队并行扩展。</td>
              <td class="num">−30%</td>
              <td>强于规模复用与长期维护；前期架构投入较高。</td>
            </tr>
            <tr>
              <td class="lead">范式二</td>
              <td class="lead">敏捷混合编排</td>
              <td>在稳定底座上开放参数化配置与软件化增量迭代。</td>
              <td class="num">−12%</td>
              <td>强于快速响应细分需求；须严防变体爆炸与回归失控。</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </section>

  <footer class="refs">
    <span class="kicker">核心参考文献与权威数据来源</span>
    <ol class="sources-list">
      <li>权威期刊论文或行业白皮书出处示例（附 DOI 或原始发布机构链接）。</li>
      <li>公开年报、监管法规或实证数据库来源示例。</li>
    </ol>
  </footer>

</main>
</body>
</html>
""",

    "business-finance": """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=Inter:wght@400;500;600;700;800&family=Noto+Sans+SC:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
/* Tier 3 Utilitarian · Business, Strategy & Financial Analysis Preset */
:root {{
  --paper: #FAFBFC;
  --band: #EDF1F5;
  --ink: #0F172A;
  --ink2: #263241;
  --mute: #435061;
  --hair: #CBD5E1;
  --accent: #1D4E89;
  --accent-soft: #6C93BD;
  --accent-text: #153B69;
  --accent-2: #A63D17;
  --accent-2-text: #7D2C0F;
{dark_tokens}
  --pad-x: clamp(24px, 8.5vw, 108px);
  --font-display: "Inter", "Noto Sans SC", -apple-system, BlinkMacSystemFont, "PingFang SC", sans-serif;
  --font-sans: "Inter", "Noto Sans SC", -apple-system, BlinkMacSystemFont, "PingFang SC", sans-serif;
  --font-mono: "IBM Plex Mono", "Noto Sans SC", monospace;
}}

*, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
html {{ font-size: 16px; -webkit-font-smoothing: antialiased; background: var(--paper); color: var(--ink); }}
body {{
  font-family: var(--font-sans);
  font-size: 15.5px;
  line-height: 1.72;
  color: var(--ink2);
  background: var(--paper);
  overflow-x: clip;
}}

.page {{
  max-width: 1400px;
  margin: 0 auto;
  padding: 60px var(--pad-x) 92px;
}}

.grid {{ display: grid; grid-template-columns: repeat(12, minmax(0, 1fr)); column-gap: 24px; row-gap: 24px; }}
.span-12 {{ grid-column: span 12; }}
.span-9  {{ grid-column: span 9; }}
.span-8  {{ grid-column: span 8; }}
.span-7  {{ grid-column: span 7; }}
.span-6  {{ grid-column: span 6; }}
.span-5  {{ grid-column: span 5; }}
.span-4  {{ grid-column: span 4; }}
.span-3  {{ grid-column: span 3; }}
.measure {{ max-width: 68ch; }}

.kicker, .sec-kicker {{
  display: block;
  font-family: var(--font-sans);
  font-size: 12.5px;
  font-weight: 600;
  letter-spacing: 0.03em;
  color: var(--accent-text);
  margin-bottom: 10px;
}}

h1, h2, h3 {{ font-family: var(--font-display); color: var(--ink); text-wrap: pretty; }}
h1 {{ font-size: clamp(30px, 3.8vw, 46px); font-weight: 800; line-height: 1.2; letter-spacing: -0.025em; margin-bottom: 18px; max-width: none; }}
h2 {{ font-size: clamp(22px, 2.2vw, 28px); font-weight: 700; line-height: 1.32; letter-spacing: -0.015em; margin-bottom: 16px; }}
h3 {{ font-size: 16px; font-weight: 700; line-height: 1.42; margin-bottom: 8px; }}
p {{ max-width: 68ch; color: var(--ink2); margin-bottom: 14px; }}
p:last-child {{ margin-bottom: 0; }}
strong {{ color: var(--ink); font-weight: 600; }}
a {{ color: var(--accent-text); text-decoration: underline; text-underline-offset: 3px; }}
var {{ font-style: italic; font-family: Georgia, serif; }}

.hero {{ padding-bottom: 40px; border-bottom: 2px solid var(--ink); }}
.hero-main {{ align-items: end; }}
.deck {{ font-size: 17px; line-height: 1.65; color: var(--ink2); max-width: 64ch; }}
.emphasis-block {{ border-left: 2px solid var(--accent); padding: 4px 0 4px 20px; }}
.emphasis-num {{ font-family: var(--font-mono); font-size: clamp(42px, 4.8vw, 60px); font-weight: 600; line-height: 1.06; letter-spacing: -0.03em; color: var(--accent-text); white-space: nowrap; margin-bottom: 8px; }}
.emphasis-cap {{ font-size: 13.5px; line-height: 1.54; color: var(--mute); }}

.meta-strip {{ margin-top: 20px; padding-top: 14px; border-top: 1px solid var(--hair); display: flex; flex-wrap: wrap; gap: 8px 28px; font-size: 12.5px; color: var(--mute); }}
.meta-strip strong {{ color: var(--ink); }}

section {{ padding: 46px 0; border-bottom: 1px solid var(--hair); }}
section.no-border {{ border-bottom: none; }}
.sec-split-head {{ grid-column: span 5; }}
.sec-split-head p {{ font-size: 14.5px; line-height: 1.66; color: var(--mute); }}
.sec-split-body {{ grid-column: span 7; }}

.pillar {{ border-top: 1px solid var(--hair); padding-top: 16px; }}
.pillar-accent {{ border-top: 2px solid var(--accent); padding-top: 16px; }}
.pillar-alert {{ border-top: 2px solid var(--accent-2); padding-top: 16px; }}
.pillar-tag {{ display: block; font-family: var(--font-sans); font-size: 12.5px; font-weight: 700; color: var(--accent-text); margin-bottom: 6px; }}
.pillar-alert .pillar-tag {{ color: var(--accent-2-text); }}

ul.clean-list, ol.clean-list {{ list-style: none; margin: 10px 0 18px; }}
ul.clean-list li, ol.clean-list li {{ position: relative; padding-left: 20px; margin-bottom: 10px; font-size: 14.5px; line-height: 1.68; color: var(--ink2); max-width: 66ch; }}
ul.clean-list li::before {{ content: ""; position: absolute; left: 0; top: 11px; width: 7px; height: 2px; background: var(--accent); }}
ol.clean-list {{ counter-reset: item; }}
ol.clean-list li {{ counter-increment: item; padding-left: 28px; }}
ol.clean-list li::before {{ content: counter(item) "."; position: absolute; left: 0; font-family: var(--font-mono); font-size: 13px; font-weight: 600; color: var(--accent-text); }}

figure {{ margin: 28px 0 8px; padding-top: 18px; border-top: 1px solid var(--hair); width: 100%; }}
.fig-head {{ margin-bottom: 16px; }}
.fig-title {{ font-size: 18.5px; font-weight: 700; color: var(--ink); line-height: 1.38; margin-bottom: 5px; text-wrap: pretty; }}
.fig-sub {{ font-size: 13px; color: var(--mute); line-height: 1.55; }}
figcaption {{ margin-top: 12px; font-size: 12px; color: var(--mute); line-height: 1.55; }}

.table-wrap {{ width: 100%; overflow-x: auto; margin-top: 22px; }}
.table-caption {{ font-size: 16.5px; font-weight: 700; color: var(--ink); line-height: 1.4; margin-bottom: 10px; text-wrap: pretty; }}
table {{ width: 100%; border-collapse: collapse; font-size: 13.5px; line-height: 1.58; border-top: 2px solid var(--ink); border-bottom: 2px solid var(--ink); }}
thead th {{ text-align: left; font-family: var(--font-mono); font-size: 12px; font-weight: 600; color: var(--ink); padding: 11px 14px 11px 0; border-bottom: 1px solid var(--ink); white-space: nowrap; }}
tbody td {{ padding: 11px 14px 11px 0; border-bottom: 1px solid var(--hair); vertical-align: top; color: var(--ink2); }}
tbody tr:last-child td {{ border-bottom: none; }}
td.lead {{ font-weight: 600; color: var(--ink); white-space: nowrap; }}
td.num, th.num {{ font-family: var(--font-mono); font-size: 13px; color: var(--ink); white-space: nowrap; font-variant-numeric: tabular-nums; }}

.pull-quote {{ max-width: 58ch; font-size: clamp(20px, 2.2vw, 27px); font-weight: 700; line-height: 1.42; color: var(--ink); text-wrap: pretty; }}
.pull-note {{ font-family: var(--font-sans); font-size: 13.5px; color: var(--accent-2-text); font-weight: 600; padding-left: 14px; border-left: 3px solid var(--accent-2); line-height: 1.64; }}

footer.refs {{ padding-top: 38px; border-top: 2px solid var(--ink); }}
.sources-list {{ column-count: 2; column-gap: 36px; padding-left: 22px; font-size: 12.5px; line-height: 1.64; color: var(--mute); }}
.sources-list li {{ margin-bottom: 8px; break-inside: avoid; }}

{shared_css}

@media screen and (max-width: 960px) {{
  .span-9, .span-8, .span-7, .span-6, .span-5, .span-4, .span-3, .sec-split-head, .sec-split-body {{ grid-column: span 12; }}
  .emphasis-block {{ border-left: none; border-top: 2px solid var(--accent); padding: 14px 0 0; margin-top: 16px; }}
  .kpi-strip, .kpi-row {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
  .sources-list {{ column-count: 1; }}
}}
@media screen and (max-width: 560px) {{
  .kpi-strip, .kpi-row {{ grid-template-columns: 1fr; }}
}}
{print_css}
</style>
</head>
<body>
<main class="page">

  <header class="hero">
    <div class="grid hero-main">
      <div class="span-8">
        <span class="kicker">产业与财务深度简报 · 单位经济模型与竞争格局</span>
        <h1>{title}</h1>
        <p class="deck">{deck}</p>
        <div class="meta-strip">
          <span><strong>财务周期：</strong>FY2024—FY2026E</span>
          <span><strong>数据口径：</strong>审计年报与公开行业披露</span>
        </div>
      </div>
      <div class="span-4">
        <div class="emphasis-block">
          <div class="emphasis-num">32.4%</div>
          <div class="emphasis-cap">核心市场份额、营业利润率或估值溢价指标与权威来源。</div>
        </div>
      </div>
    </div>
  </header>

  <section class="grid">
    <div class="sec-split-head">
      <span class="sec-kicker">结构性驱动与盈利逻辑</span>
      <h2>利润池正从硬件一次性交付向高频订阅与服务化转移</h2>
      <p>剖析政策、成本曲线与商业定价权转移的底层推手。</p>
    </div>
    <div class="sec-split-body measure">
      <p>在此撰写深入推演段落，结合关键财务指标说明单位经济模型（Unit Economics）的真实变化。</p>
    </div>
  </section>

  <section>
    <div class="grid">
      <div class="span-12">
        <span class="sec-kicker">分部贡献与效率对比</span>
        <h2>高毛利增量业务已贡献过半弹性，但核心底座仍决定规模下限</h2>
      </div>
      <div class="span-12">
        <figure>
          <div class="fig-head">
            <div class="fig-title">核心平台毛利率领跑全线，软件订阅已成为最具弹性的第二曲线</div>
            <div class="fig-sub">深色主条为核实基准，浅色延伸段示意区间上限，暖锈色标示结构性拐点业务；悬停可看口径</div>
          </div>
          <svg class="chart" viewBox="0 0 900 250" width="100%" role="img" aria-label="业务毛利贡献率单色系横向柱状图">
            <line x1="250" y1="16" x2="250" y2="206" stroke="#0F172A" stroke-width="1.2" />
            <line x1="390" y1="16" x2="390" y2="206" stroke="#CBD5E1" stroke-width="1" stroke-dasharray="3 3" />
            <line x1="530" y1="16" x2="530" y2="206" stroke="#CBD5E1" stroke-width="1" stroke-dasharray="3 3" />
            <line x1="670" y1="16" x2="670" y2="206" stroke="#CBD5E1" stroke-width="1" stroke-dasharray="3 3" />
            <line x1="810" y1="16" x2="810" y2="206" stroke="#CBD5E1" stroke-width="1" stroke-dasharray="3 3" />

            <text x="250" y="228" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-size="12" fill="#435061">0%</text>
            <text x="390" y="228" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-size="12" fill="#435061">25%</text>
            <text x="530" y="228" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-size="12" fill="#435061">50%</text>
            <text x="670" y="228" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-size="12" fill="#435061">75%</text>
            <text x="810" y="228" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-size="12" fill="#435061">100%</text>

            <g class="bar-row">
              <title>核心平台基础设施毛利率：基准 67%，区间上限 81%</title>
              <text x="236" y="48" text-anchor="end" font-size="13.5" font-weight="600" fill="#0F172A">核心平台基础设施毛利率</text>
              <rect x="250" y="30" width="375" height="24" fill="#1D4E89" />
              <rect x="625" y="30" width="79" height="24" fill="#6C93BD" />
              <text x="716" y="47" font-family="IBM Plex Mono, monospace" font-size="13" font-weight="600" fill="#153B69">67%–81%</text>
            </g>

            <g class="bar-row">
              <title>软件订阅与增值服务（结构性拐点）：59.0%</title>
              <text x="236" y="102" text-anchor="end" font-size="13.5" font-weight="600" fill="#0F172A">软件订阅与增值服务</text>
              <rect x="250" y="84" width="330" height="24" fill="#A63D17" />
              <text x="592" y="101" font-family="IBM Plex Mono, monospace" font-size="13" font-weight="600" fill="#7D2C0F">59.0%</text>
            </g>

            <g class="bar-row">
              <title>存量设备维护与再制造业务：46.0%</title>
              <text x="236" y="156" text-anchor="end" font-size="13.5" font-weight="600" fill="#0F172A">存量设备维护与再制造</text>
              <rect x="250" y="138" width="258" height="24" fill="#1D4E89" />
              <text x="520" y="155" font-family="IBM Plex Mono, monospace" font-size="13" font-weight="600" fill="#153B69">46.0%</text>
            </g>
          </svg>
          <figcaption>单位：百分比；数据来源：公司审计年报与公开行业调研整理。</figcaption>
        </figure>
      </div>
    </div>
  </section>

  <section class="no-border">
    <div class="grid">
      <div class="span-12">
        <span class="sec-kicker">核心财务矩阵</span>
        <h2>盈利质量持续抬升，经营现金流增速快于账面利润</h2>
      </div>
      <div class="span-12 table-wrap">
        <div class="table-caption">营收增速接近行业中位数两倍，综合毛利率较基准年扩张 370 bps</div>
        <table>
          <thead>
            <tr>
              <th>核心指标</th>
              <th class="num">FY2024</th>
              <th class="num">FY2025E</th>
              <th class="num">YoY 变动</th>
              <th class="num">行业中位数</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td class="lead">营业收入</td>
              <td class="num">12,450</td>
              <td class="num">16,800</td>
              <td class="num">+34.9%</td>
              <td class="num">+18.2%</td>
            </tr>
            <tr>
              <td class="lead">综合毛利率</td>
              <td class="num">58.4%</td>
              <td class="num">62.1%</td>
              <td class="num">+370 bps</td>
              <td class="num">48.5%</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </section>

  <aside class="pull-band">
    <span class="kicker" style="color: var(--accent-2-text);">核心投资判断</span>
    <div class="pull-quote">最具穿透力的一条行业趋势或商业竞争本质洞见，直陈长期定价权归属。</div>
  </aside>

  <footer class="refs">
    <span class="kicker">参考来源与权威数据出处</span>
    <ol class="sources-list">
      <li>官方财报披露（10-K / 10-Q / 年度报告）。</li>
      <li>权威行业协会统计与证券研究所公开研报。</li>
    </ol>
  </footer>

</main>
</body>
</html>
""",

    "consumer-editorial": """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=Instrument+Serif:ital@0;1&family=Noto+Sans+SC:wght@400;500;600;700&family=Noto+Serif+SC:wght@600;700&display=swap" rel="stylesheet">
<style>
/* Tier 2 Balanced · Consumer, Lifestyle & Brand Editorial Preset */
:root {{
  --paper: #FAF7F2;
  --band: #EFEAE0;
  --ink: #1C211E;
  --ink2: #2E3631;
  --mute: #47504B;
  --hair: #D6CFC1;
  --accent: #235D7F;
  --accent-text: #184663;
  --accent-2: #9C4221;
  --accent-2-text: #7C3217;
{dark_tokens}
  --pad-x: clamp(24px, 9.5vw, 112px);
  --font-display: "Instrument Serif", "Noto Serif SC", Georgia, serif;
  --font-sans: "Noto Sans SC", -apple-system, BlinkMacSystemFont, "PingFang SC", sans-serif;
  --font-mono: "IBM Plex Mono", "Noto Sans SC", monospace;
}}

*, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
html {{ font-size: 16px; -webkit-font-smoothing: antialiased; background: var(--paper); color: var(--ink); }}
body {{
  font-family: var(--font-sans);
  font-size: 15.5px;
  line-height: 1.78;
  color: var(--ink2);
  background: var(--paper);
  overflow-x: clip;
}}

.page {{
  max-width: 1360px;
  margin: 0 auto;
  padding: 68px var(--pad-x) 96px;
}}

.grid {{ display: grid; grid-template-columns: repeat(12, minmax(0, 1fr)); column-gap: 24px; row-gap: 24px; }}
.span-12 {{ grid-column: span 12; }}
.span-9  {{ grid-column: span 9; }}
.span-8  {{ grid-column: span 8; }}
.span-7  {{ grid-column: span 7; }}
.span-6  {{ grid-column: span 6; }}
.span-5  {{ grid-column: span 5; }}
.span-4  {{ grid-column: span 4; }}
.span-3  {{ grid-column: span 3; }}
.measure {{ max-width: 68ch; }}

.kicker, .sec-kicker {{
  display: block;
  font-family: var(--font-sans);
  font-size: 12.5px;
  font-weight: 600;
  letter-spacing: 0.03em;
  color: var(--accent-text);
  margin-bottom: 12px;
}}

h1, h2 {{ font-family: var(--font-display); color: var(--ink); text-wrap: pretty; }}
h1 {{ font-size: clamp(34px, 4.6vw, 52px); font-weight: 700; line-height: 1.2; letter-spacing: -0.015em; margin-bottom: 18px; max-width: none; }}
h2 {{ font-size: clamp(23px, 2.5vw, 31px); font-weight: 700; line-height: 1.32; margin-bottom: 16px; }}
h3 {{ font-family: var(--font-sans); font-size: 16.5px; font-weight: 600; color: var(--ink); margin-bottom: 8px; }}
p {{ max-width: 68ch; color: var(--ink2); margin-bottom: 16px; }}
p:last-child {{ margin-bottom: 0; }}
a {{ color: var(--accent-text); text-decoration: underline; text-underline-offset: 3px; }}
var {{ font-style: italic; font-family: Georgia, serif; }}

.hero {{ padding-bottom: 46px; border-bottom: 2px solid var(--ink); }}
.hero-main {{ align-items: end; }}
.deck {{ font-size: 17.5px; line-height: 1.68; color: var(--ink2); max-width: 62ch; }}
.emphasis-block {{ border-left: 2px solid var(--accent); padding: 4px 0 4px 22px; }}
.emphasis-num {{ font-family: var(--font-display); font-size: clamp(48px, 5.4vw, 68px); font-weight: 600; line-height: 1.05; color: var(--accent-text); white-space: nowrap; margin-bottom: 8px; }}
.emphasis-cap {{ font-size: 13.5px; color: var(--mute); line-height: 1.54; }}

.meta-strip {{
  margin-top: 22px;
  padding-top: 14px;
  border-top: 1px solid var(--hair);
  display: flex;
  flex-wrap: wrap;
  gap: 8px 28px;
  font-size: 12.5px;
  color: var(--mute);
}}
.meta-strip strong {{ color: var(--ink); font-weight: 600; }}

section {{ padding: 52px 0; border-bottom: 1px solid var(--hair); }}
section.no-border {{ border-bottom: none; }}
.sec-split-head {{ grid-column: span 5; }}
.sec-split-head p {{ font-size: 14.5px; line-height: 1.66; color: var(--mute); }}
.sec-split-body {{ grid-column: span 7; }}

.pillar {{ border-top: 1px solid var(--hair); padding-top: 16px; }}
.pillar-accent {{ border-top: 2px solid var(--accent); padding-top: 16px; }}
.pillar-alert {{ border-top: 2px solid var(--accent-2); padding-top: 16px; }}
.pillar-tag {{ display: block; font-family: var(--font-sans); font-size: 12.5px; font-weight: 700; color: var(--accent-text); margin-bottom: 6px; }}
.pillar-alert .pillar-tag {{ color: var(--accent-2-text); }}
.pillar p, .pillar-accent p, .pillar-alert p {{ font-size: 14px; line-height: 1.68; }}

ul.clean-list, ol.clean-list {{ list-style: none; margin: 10px 0 18px; }}
ul.clean-list li, ol.clean-list li {{ position: relative; padding-left: 20px; margin-bottom: 10px; font-size: 14.5px; line-height: 1.68; color: var(--ink2); max-width: 66ch; }}
ul.clean-list li::before {{ content: ""; position: absolute; left: 0; top: 11px; width: 7px; height: 2px; background: var(--accent); }}
ol.clean-list {{ counter-reset: item; }}
ol.clean-list li {{ counter-increment: item; padding-left: 28px; }}
ol.clean-list li::before {{ content: counter(item) "."; position: absolute; left: 0; font-family: var(--font-mono); font-size: 13px; font-weight: 600; color: var(--accent-text); }}

figure {{ margin: 30px 0 8px; padding-top: 18px; border-top: 1px solid var(--hair); width: 100%; }}
.fig-head {{ margin-bottom: 16px; }}
.fig-title {{ font-size: 18.5px; font-weight: 700; color: var(--ink); line-height: 1.38; margin-bottom: 5px; text-wrap: pretty; }}
.fig-sub {{ font-size: 13px; color: var(--mute); }}
figcaption {{ margin-top: 12px; font-size: 12px; color: var(--mute); }}

/* Booktabs three-line open tables */
.table-wrap {{ width: 100%; overflow-x: auto; margin-top: 22px; }}
.table-caption {{ font-size: 16.5px; font-weight: 700; color: var(--ink); line-height: 1.4; margin-bottom: 10px; text-wrap: pretty; }}
table {{ width: 100%; border-collapse: collapse; font-size: 13.5px; line-height: 1.58; border-top: 2px solid var(--ink); border-bottom: 2px solid var(--ink); }}
thead th {{ text-align: left; font-family: var(--font-mono); font-size: 12px; font-weight: 600; color: var(--ink); padding: 11px 14px 11px 0; border-bottom: 1px solid var(--ink); vertical-align: bottom; white-space: nowrap; }}
tbody td {{ padding: 11px 14px 11px 0; border-bottom: 1px solid var(--hair); vertical-align: top; color: var(--ink2); }}
tbody tr:last-child td {{ border-bottom: none; }}
td.lead {{ font-weight: 600; color: var(--ink); white-space: nowrap; }}
td.num, th.num {{ font-family: var(--font-mono); font-size: 13px; color: var(--ink); white-space: nowrap; font-variant-numeric: tabular-nums; }}

.schema-spec {{ border-left: 2px solid var(--accent); padding: 6px 0 6px 18px; margin: 14px 0 18px; font-family: var(--font-mono); font-size: 13px; line-height: 1.65; color: var(--ink); overflow-x: auto; }}

.pull-quote {{ font-family: var(--font-display); font-size: clamp(22px, 2.6vw, 31px); line-height: 1.4; color: var(--ink); max-width: 56ch; text-wrap: pretty; }}
.pull-note {{ font-family: var(--font-sans); font-size: 13.5px; color: var(--accent-2-text); font-weight: 600; padding-left: 14px; border-left: 3px solid var(--accent-2); line-height: 1.64; }}

footer.refs {{ padding-top: 38px; border-top: 2px solid var(--ink); }}
.sources-list {{ column-count: 2; column-gap: 36px; padding-left: 22px; font-size: 12.5px; line-height: 1.66; color: var(--mute); }}
.sources-list li {{ margin-bottom: 8px; break-inside: avoid; }}

{shared_css}

@media screen and (max-width: 960px) {{
  .span-9, .span-8, .span-7, .span-6, .span-5, .span-4, .span-3, .sec-split-head, .sec-split-body {{ grid-column: span 12; }}
  .emphasis-block {{ border-left: none; border-top: 2px solid var(--accent); padding: 14px 0 0; margin-top: 18px; }}
  .kpi-strip, .kpi-row {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
  .sources-list {{ column-count: 1; }}
}}
@media screen and (max-width: 560px) {{
  .kpi-strip, .kpi-row {{ grid-template-columns: 1fr; }}
}}
{print_css}
</style>
</head>
<body>
<main class="page">

  <header class="hero">
    <div class="grid hero-main">
      <div class="span-8">
        <span class="kicker">消费趋势与品牌策略特辑</span>
        <h1>{title}</h1>
        <p class="deck">{deck}</p>
        <div class="meta-strip">
          <span><strong>调研范围：</strong>在此注明品类与样本区间</span>
          <span><strong>方法口径：</strong>消费者定量调研与公开财报</span>
        </div>
      </div>
      <div class="span-4">
        <div class="emphasis-block">
          <div class="emphasis-num">68.2%</div>
          <div class="emphasis-cap">核心消费偏好、品类渗透率或品牌心智指标与调研样本说明。</div>
        </div>
      </div>
    </div>
  </header>

  <section class="grid">
    <div class="sec-split-head">
      <span class="sec-kicker">审美迁移与消费心理</span>
      <h2>情绪秩序与材质诚实度正在替代符号堆砌成为溢价来源</h2>
    </div>
    <div class="sec-split-body measure">
      <p>深入推演生活方式与审美变迁，探讨情绪价值、使用频次与消费决策链路的结构性重塑。</p>
    </div>
  </section>

  <section class="no-border">
    <span class="sec-kicker">品牌生态位解构</span>
    <h2>真正稳固的品牌溢价集中在高情绪认同与克制普及的交叉象限</h2>
    <figure>
      <div class="fig-head">
        <div class="fig-title">先锋标杆品牌兼顾高文化溢价与适度渠道普及，小众品牌受限于覆盖半径</div>
        <div class="fig-sub">横轴代表渠道普及度，纵轴代表情感与文化溢价，圆面积示意复购黏性；悬停节点看说明</div>
      </div>
      <svg class="chart" viewBox="0 0 900 320" width="100%" role="img" aria-label="品牌心智认知与客单价溢价象限矩阵">
        <line x1="80" y1="165" x2="820" y2="165" stroke="#D6CFC1" stroke-width="1.5" />
        <line x1="450" y1="30" x2="450" y2="295" stroke="#D6CFC1" stroke-width="1.5" />
        <text x="820" y="154" text-anchor="end" font-size="12.5" font-weight="600" fill="#47504B">大众渠道普及度 →</text>
        <text x="450" y="20" text-anchor="middle" font-size="12.5" font-weight="600" fill="#47504B">↑ 情感与审美溢价</text>

        <g class="dot-node">
          <title>先锋标杆象限：高复购 · 强心智溢价 · 适度大众覆盖</title>
          <circle cx="620" cy="92" r="42" fill="#235D7F" fill-opacity="0.12" stroke="#235D7F" stroke-width="1.8" />
          <circle cx="620" cy="92" r="4.5" fill="#235D7F" />
          <text x="674" y="88" font-size="13.5" font-weight="600" fill="#184663">先锋标杆象限</text>
          <text x="674" y="106" font-size="12" fill="#47504B">高复购 · 强心智溢价</text>
        </g>

        <g class="dot-node">
          <title>小众设计师：高审美 · 低渠道覆盖</title>
          <circle cx="290" cy="112" r="26" fill="#9C4221" fill-opacity="0.12" stroke="#9C4221" stroke-width="1.8" />
          <circle cx="290" cy="112" r="4" fill="#9C4221" />
          <text x="252" y="108" text-anchor="end" font-size="13.5" font-weight="600" fill="#7C3217">小众设计师</text>
          <text x="252" y="126" text-anchor="end" font-size="12" fill="#47504B">高审美 · 低渠道覆盖</text>
        </g>
      </svg>
      <figcaption>数据来源：消费者定量调研样本库与品牌公开年报整理。</figcaption>
    </figure>
  </section>

  <aside class="pull-band">
    <span class="kicker" style="color: var(--accent-2-text);">编辑部观点</span>
    <div class="pull-quote">“消费演进的本质不是购买更昂贵的符号，而是在日常器物中建立可持久信赖的生活秩序。”</div>
  </aside>

  <footer class="refs">
    <span class="kicker">调研样本与参考文献</span>
    <ol class="sources-list">
      <li>消费者定性访谈与定量调研报告。</li>
      <li>品牌公开财报与行业消费白皮书。</li>
    </ol>
  </footer>

</main>
</body>
</html>
""",

    "editorial-white": """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=IBM+Plex+Sans:wght@400;500;600;700&family=Noto+Sans+SC:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
/* Gemini Official Classic · Pure White #FFFFFF Canvas + #11161C Dark Band + IBM Plex */
:root {{
  --paper: #FFFFFF;
  --band: #F5F7FA;
  --band-deep: #E8EEF3;
  --ink: #0F1419;
  --ink2: #2D3748;
  --mute: #4A5563;
  --hair: #DCE2E8;
  --accent: #157A94;
  --accent-soft: #94A3B8;
  --accent-text: #0B4F61;
  --accent-2: #C44D34;
  --accent-2-text: #912F1B;
{dark_tokens}
  --pad-x: clamp(24px, 10.4vw, 112px);
  --font-display: "IBM Plex Sans", "Noto Sans SC", -apple-system, BlinkMacSystemFont, sans-serif;
  --font-sans: "IBM Plex Sans", "Noto Sans SC", -apple-system, BlinkMacSystemFont, sans-serif;
  --font-mono: "IBM Plex Mono", "Noto Sans SC", monospace;
}}

*, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
html {{ font-size: 16px; -webkit-font-smoothing: antialiased; background: var(--paper); color: var(--ink); }}
body {{
  font-family: var(--font-sans);
  font-size: 16px;
  line-height: 1.75;
  color: var(--ink2);
  background: var(--paper);
  overflow-x: clip;
}}

.page {{
  max-width: 1380px;
  margin: 0 auto;
  padding: 68px var(--pad-x) 92px;
}}

.grid {{ display: grid; grid-template-columns: repeat(12, minmax(0, 1fr)); column-gap: 24px; row-gap: 24px; }}
.span-12 {{ grid-column: span 12; }}
.span-9  {{ grid-column: span 9; }}
.span-8  {{ grid-column: span 8; }}
.span-7  {{ grid-column: span 7; }}
.span-6  {{ grid-column: span 6; }}
.span-5  {{ grid-column: span 5; }}
.span-4  {{ grid-column: span 4; }}
.span-3  {{ grid-column: span 3; }}
.measure {{ max-width: 66ch; }}

.kicker, .sec-kicker {{
  display: block;
  font-family: var(--font-sans);
  font-size: 12.5px;
  font-weight: 600;
  letter-spacing: 0.02em;
  color: var(--accent-text);
  margin-bottom: 10px;
}}

h1, h2, h3 {{ font-family: var(--font-display); color: var(--ink); text-wrap: pretty; }}
h1 {{ font-size: clamp(32px, 3.6vw, 46px); font-weight: 700; line-height: 1.22; letter-spacing: -0.02em; margin-bottom: 18px; max-width: none; }}
h2 {{ font-size: clamp(22px, 2.2vw, 28px); font-weight: 700; line-height: 1.32; letter-spacing: -0.015em; margin-bottom: 16px; }}
h3 {{ font-size: 16px; font-weight: 700; line-height: 1.42; margin-bottom: 8px; }}
p {{ max-width: 66ch; color: var(--ink2); margin-bottom: 14px; }}
p:last-child {{ margin-bottom: 0; }}
strong {{ color: var(--ink); font-weight: 600; }}
a {{ color: var(--accent-text); text-decoration: underline; text-underline-offset: 3px; }}
var {{ font-style: italic; font-family: Georgia, serif; }}

.hero {{ padding-bottom: 36px; }}
.deck {{ font-size: 17.5px; line-height: 1.66; color: var(--ink2); max-width: 66ch; }}
.meta-strip {{
  margin-top: 20px;
  display: flex;
  flex-wrap: wrap;
  gap: 8px 28px;
  font-size: 12.5px;
  color: var(--mute);
}}
.meta-strip strong {{ color: var(--ink); font-weight: 600; }}

section {{ padding: 52px 0; border-top: 1px solid var(--hair); }}
section.no-border {{ border-top: none; }}
.sec-split-head {{ grid-column: span 5; }}
.sec-split-head p {{ font-size: 14.5px; line-height: 1.66; color: var(--mute); }}
.sec-split-body {{ grid-column: span 7; }}

.pillar {{ border-top: 1px solid var(--hair); padding-top: 16px; }}
.pillar-accent {{ border-top: 2px solid var(--accent); padding-top: 16px; }}
.pillar-alert {{ border-top: 2px solid var(--accent-2); padding-top: 16px; }}
.pillar-tag {{ display: block; font-family: var(--font-sans); font-size: 12.5px; font-weight: 700; color: var(--accent-text); margin-bottom: 6px; }}
.pillar-alert .pillar-tag {{ color: var(--accent-2-text); }}
.pillar p, .pillar-accent p, .pillar-alert p {{ font-size: 14px; line-height: 1.66; }}

ul.clean-list, ol.clean-list {{ list-style: none; margin: 10px 0 18px; }}
ul.clean-list li, ol.clean-list li {{ position: relative; padding-left: 20px; margin-bottom: 10px; font-size: 14.5px; line-height: 1.68; color: var(--ink2); max-width: 66ch; }}
ul.clean-list li::before {{ content: ""; position: absolute; left: 0; top: 11px; width: 7px; height: 2px; background: var(--accent); }}
ol.clean-list {{ counter-reset: item; }}
ol.clean-list li {{ counter-increment: item; padding-left: 28px; }}
ol.clean-list li::before {{ content: counter(item) "."; position: absolute; left: 0; font-family: var(--font-mono); font-size: 13px; font-weight: 600; color: var(--accent-text); }}

figure {{ margin: 28px 0 8px; width: 100%; }}
.fig-head {{ margin-bottom: 16px; }}
.fig-title {{ font-size: 19px; font-weight: 700; color: var(--ink); line-height: 1.36; margin-bottom: 5px; text-wrap: pretty; }}
.fig-sub {{ font-size: 13px; color: var(--mute); line-height: 1.55; }}
figcaption {{ margin-top: 12px; font-size: 12.5px; color: var(--mute); line-height: 1.55; }}

.table-wrap {{ width: 100%; overflow-x: auto; margin-top: 22px; }}
.table-caption {{ font-size: 17px; font-weight: 700; color: var(--ink); line-height: 1.38; margin-bottom: 10px; text-wrap: pretty; }}
table {{ width: 100%; border-collapse: collapse; font-size: 14px; line-height: 1.58; border-top: 2px solid var(--ink); border-bottom: 1px solid var(--ink); }}
thead th {{ font-family: var(--font-mono); font-size: 12px; font-weight: 600; text-align: left; color: var(--ink); padding: 12px 14px 12px 0; border-bottom: 1px solid var(--ink); white-space: nowrap; }}
tbody td {{ padding: 13px 14px 13px 0; border-bottom: 1px solid var(--hair); vertical-align: top; color: var(--ink2); }}
tbody tr:last-child td {{ border-bottom: none; }}
td.lead {{ font-weight: 600; color: var(--ink); white-space: nowrap; }}
td.num, th.num {{ font-family: var(--font-mono); font-size: 13px; color: var(--ink); white-space: nowrap; font-variant-numeric: tabular-nums; }}

.schema-spec {{ border-left: 2px solid var(--accent); padding: 6px 0 6px 18px; margin: 14px 0 18px; font-family: var(--font-mono); font-size: 13px; line-height: 1.65; color: var(--ink); overflow-x: auto; }}
.pull-quote {{ font-family: var(--font-display); font-size: clamp(21px, 2.3vw, 28px); line-height: 1.4; font-weight: 700; text-wrap: pretty; margin-bottom: 12px; }}
.pull-note {{ font-family: var(--font-sans); font-size: 13.5px; color: var(--accent-2-text); font-weight: 600; padding-left: 14px; border-left: 3px solid var(--accent-2); line-height: 1.64; }}

footer.refs {{ padding-top: 38px; border-top: 2px solid var(--ink); }}
.sources-list {{ column-count: 2; column-gap: 36px; padding-left: 22px; font-size: 12.5px; line-height: 1.64; color: var(--mute); }}
.sources-list li {{ margin-bottom: 8px; break-inside: avoid; }}

{shared_css}

@media screen and (max-width: 960px) {{
  .span-9, .span-8, .span-7, .span-6, .span-5, .span-4, .span-3, .sec-split-head, .sec-split-body {{ grid-column: span 12; }}
  .kpi-strip, .kpi-row {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
  .sources-list {{ column-count: 1; }}
}}
@media screen and (max-width: 560px) {{
  .kpi-strip, .kpi-row {{ grid-template-columns: 1fr; }}
}}
{print_css}
</style>
</head>
<body>
<main class="page">

  <header class="hero">
    <span class="kicker">基准测评与架构分析</span>
    <h1>{title}</h1>
    <p class="deck">{deck}</p>
    <div class="meta-strip">
      <span><strong>样本范围：</strong>在此注明评估周期或实验规模</span>
      <span><strong>验证口径：</strong>公开基准与实测统计结果</span>
    </div>

    <div class="kpi-strip">
      <div>
        <div class="kpi-emphasis">51%→1%</div>
        <div class="kpi-desc">全页唯一超大号核心指标：在此写明最核心的量化跃迁与口径。</div>
      </div>
      <div>
        <div class="kpi-val">98.4%</div>
        <div class="kpi-desc">新范式达成率，其余辅助指标保持克制字号与顶部对齐。</div>
      </div>
      <div>
        <div class="kpi-val">12.4 ms</div>
        <div class="kpi-desc">端到端中位延迟或成本指标，按需替换为报告真实数值。</div>
      </div>
      <div>
        <div class="kpi-val alert">−11.8%</div>
        <div class="kpi-desc">主要风险或失利场景下的回撤幅度，负号统一用标准减号。</div>
      </div>
    </div>
  </header>

  <section class="grid">
    <div class="sec-split-head">
      <span class="sec-kicker">因果机制与权衡</span>
      <h2>单点模型升级带来边际收益，结构性突破来自执行边界重构</h2>
      <p>左侧放置完整判断句与引导语，右侧展开推导机制，正文不复述表格全部数值。</p>
    </div>
    <div class="sec-split-body measure">
      <p>阐明为什么会出现上述结果以及失效边界在哪里。行内统计量使用语义标签（例如 <var>p</var> = 0.008、<var>R</var><sup>2</sup> = 0.347），避免裸露原始数学定界符。</p>
      <p>在纯白 <code>#FFFFFF</code> 画布上，白底工程线稿插画（<code>.tech-illus</code>）可直接无缝融入，无需额外底色过渡。</p>
    </div>
  </section>

  <section>
    <figure>
      <div class="fig-head">
        <div class="fig-title">纯模型直连止步 50.2%，引入可执行验证链路后跃升至 98.4%</div>
        <div class="fig-sub">左侧预留 240px 容纳中文类目名，行高 48px 以上；悬停柱条可聚焦查看完整统计口径</div>
      </div>
      <svg class="chart" viewBox="0 0 860 230" width="100%" role="img" aria-label="不同执行方案准确率对比条形图">
        <line x1="250" y1="22" x2="250" y2="180" stroke="#0F1419" stroke-width="1.2" />
        <line x1="500" y1="22" x2="500" y2="180" stroke="#DCE2E8" stroke-width="1" stroke-dasharray="3 3" />
        <line x1="750" y1="22" x2="750" y2="180" stroke="#DCE2E8" stroke-width="1" stroke-dasharray="3 3" />

        <text x="250" y="202" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-size="12" fill="#4A5563">0%</text>
        <text x="500" y="202" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-size="12" fill="#4A5563">50%</text>
        <text x="750" y="202" text-anchor="middle" font-family="IBM Plex Mono, monospace" font-size="12" fill="#4A5563">100%</text>

        <g class="bar-row">
          <title>基准对照组（常规直连方案）：50.2%</title>
          <text x="236" y="54" text-anchor="end" font-size="13.5" fill="#2D3748">纯大模型直连基线</text>
          <rect x="250" y="34" width="251" height="28" fill="#C44D34" />
          <text x="513" y="54" font-family="IBM Plex Mono, monospace" font-size="13.5" font-weight="600" fill="#912F1B">50.2%</text>
        </g>

        <g class="bar-row">
          <title>传统规则脚本对照基线：72.0%</title>
          <text x="236" y="106" text-anchor="end" font-size="13.5" fill="#2D3748">固定规则脚本对照</text>
          <rect x="250" y="86" width="360" height="28" fill="#94A3B8" />
          <text x="622" y="106" font-family="IBM Plex Mono, monospace" font-size="13.5" font-weight="600" fill="#4A5563">72.0%</text>
        </g>

        <g class="bar-row">
          <title>引入可执行代码与反馈验证：98.4%</title>
          <text x="236" y="158" text-anchor="end" font-size="13.5" font-weight="600" fill="#0F1419">可执行代码校验链路</text>
          <rect x="250" y="138" width="492" height="28" fill="#157A94" />
          <text x="754" y="158" font-family="IBM Plex Mono, monospace" font-size="13.5" font-weight="600" fill="#0B4F61">98.4%</text>
        </g>
      </svg>
      <figcaption>注：示例数据展示三色语义编码——重点用主色、基线用中性灰（图形专色）、风险/回退用辅色。</figcaption>
    </figure>
  </section>

  <!-- Full-bleed dark turning band (limit 1 per report) -->
  <aside class="band-dark">
    <div class="grid">
      <div class="span-7">
        <span class="kicker">反面案例与商业分水岭</span>
        <div class="pull-quote">当任务脱离受控沙箱，单次误操作成本迅速吞噬自动化带来的效率红利。</div>
        <p style="max-width: 60ch;">利用全宽深炭灰转折带（<code>#11161C</code>）承接反面案例、合规失利或成本拐点，形成清晰的全文阅读节奏。</p>
      </div>
      <div class="span-5" style="align-self: center;">
        <div class="pull-note">
          部署底线：先建立可回滚与可审计的权限沙箱，再把高频不可逆操作交给自动化链路。
        </div>
      </div>
    </div>
  </aside>

  <section class="no-border">
    <div class="table-wrap">
      <div class="table-caption">可执行验证链路在错误率与返工耗时上形成数量级优势</div>
      <table>
        <thead>
          <tr>
            <th>方案路径</th>
            <th class="num">一次通过率</th>
            <th class="num">返工率变化</th>
            <th>核心限制条件</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td class="lead">纯大模型直连</td>
            <td class="num">50.2%</td>
            <td class="num">−4.1%</td>
            <td>缺少确定性语法与边界校验，难以覆盖复杂状态变更。</td>
          </tr>
          <tr>
            <td class="lead">可执行代码链路</td>
            <td class="num">98.4%</td>
            <td class="num">−49.8%</td>
            <td>依赖清晰的接口契约与 sandbox 隔离运行环境。</td>
          </tr>
        </tbody>
      </table>
    </div>
  </section>

  <footer class="refs">
    <span class="kicker">参考来源与数据口径</span>
    <ol class="sources-list">
      <li>基准评测原始论文或公开技术报告出处（附链接与访问日期）。</li>
      <li>实验日志、行业统计或监管披露说明。</li>
    </ol>
  </footer>

</main>
</body>
</html>
""",
}


THEME_PRESETS = {
    "cobalt-chalk": {
        "label": "钴蓝 · 冷白",
        "tokens": {
            "--paper": "#F2F4F3",
            "--band": "#E5E9E8",
            "--band-deep": "#D7DEDC",
            "--ink": "#15191F",
            "--ink2": "#303740",
            "--mute": "#464E57",
            "--hair": "#C8D0D4",
            "--accent": "#1D4ED8",
            "--accent-soft": "#7694E3",
            "--accent-text": "#173DA8",
            "--accent-2": "#C85032",
            "--accent-2-text": "#89311E",
        },
    },
    "swiss-red-neutral": {
        "label": "瑞士红 · 中性白",
        "tokens": {
            "--paper": "#F4F4F1",
            "--band": "#E7E7E2",
            "--band-deep": "#DADAD4",
            "--ink": "#111111",
            "--ink2": "#2D2D2A",
            "--mute": "#4E4E49",
            "--hair": "#CCCCC5",
            "--accent": "#D8271A",
            "--accent-soft": "#E78F86",
            "--accent-text": "#981911",
            "--accent-2": "#1F49D6",
            "--accent-2-text": "#1636A2",
        },
    },
    "forest-porcelain": {
        "label": "森林 · 瓷白",
        "tokens": {
            "--paper": "#F1F3ED",
            "--band": "#E2E7DD",
            "--band-deep": "#D4DBD0",
            "--ink": "#141B16",
            "--ink2": "#2F3A32",
            "--mute": "#435046",
            "--hair": "#C7D0C6",
            "--accent": "#1B5E45",
            "--accent-soft": "#759D8C",
            "--accent-text": "#164737",
            "--accent-2": "#B0643D",
            "--accent-2-text": "#713D26",
        },
    },
    "ink-ivory": {
        "label": "墨黑 · 象牙",
        "tokens": {
            "--paper": "#F6F5F0",
            "--band": "#EAE8E1",
            "--band-deep": "#DEDAD0",
            "--ink": "#101010",
            "--ink2": "#2D2D2D",
            "--mute": "#4D4D4A",
            "--hair": "#D1CDC4",
            "--accent": "#161616",
            "--accent-soft": "#747472",
            "--accent-text": "#111111",
            "--accent-2": "#B43A2C",
            "--accent-2-text": "#7B241B",
        },
    },
    "claret-paper": {
        "label": "纸粉 · 酒红",
        "tokens": {
            "--paper": "#FFF1E5",
            "--band": "#F4E3D3",
            "--band-deep": "#EAD3BF",
            "--ink": "#302B27",
            "--ink2": "#4A433D",
            "--mute": "#554C44",
            "--hair": "#D6C4B3",
            "--accent": "#990F3D",
            "--accent-soft": "#C26980",
            "--accent-text": "#990F3D",
            "--accent-2": "#0F5499",
            "--accent-2-text": "#0B3F73",
        },
    },
    "anthropic-orange-blue": {
        "label": "Anthropic · 橙蓝",
        "tokens": {
            "--paper": "#FAF9F5",
            "--band": "#E3DACC",
            "--band-deep": "#DCD7CC",
            "--ink": "#1A1A1A",
            "--ink2": "#555555",
            "--mute": "#888888",
            "--hair": "#DCD7CC",
            "--accent": "#C06A3F",
            "--accent-soft": "#EBCECE",
            "--accent-text": "#C06A3F",
            "--accent-2": "#6A9BCC",
            "--accent-2-text": "#6A9BCC",
        },
    },
}

ROOT_TOKEN_RE = re.compile(r"(--[\w-]+)\s*:\s*(#[0-9A-Fa-f]{6})")
HEX_COLOR_RE = re.compile(r"#[0-9A-Fa-f]{6}")


def extract_light_root_tokens(html: str) -> dict[str, str]:
    match = re.search(r":root\s*\{(.*?)\}", html, re.DOTALL)
    if not match:
        return {}
    return {
        token: value
        for token, value in ROOT_TOKEN_RE.findall(match.group(1))
        if not token.startswith("--dark-")
    }


def apply_theme(html: str, preset: str, theme_name: str) -> str:
    theme = THEME_PRESETS.get(theme_name)
    if not theme:
        raise ValueError(f"Unknown theme: {theme_name}")

    base_rendered = PRESETS[preset].format(
        title="",
        deck="",
        dark_tokens=DARK_TOKENS_CSS,
        shared_css="",
        print_css="",
    )
    default_tokens = extract_light_root_tokens(base_rendered)
    replacements = {
        value.upper(): theme["tokens"][token]
        for token, value in default_tokens.items()
        if token in theme["tokens"]
    }

    def replace_outside_dark_lines(text: str) -> str:
        out_lines = []
        for line in text.splitlines(keepends=True):
            if re.match(r"^\s*--dark-", line):
                out_lines.append(line)
            else:
                out_lines.append(
                    HEX_COLOR_RE.sub(lambda m: replacements.get(m.group(0).upper(), m.group(0)), line)
                )
        return "".join(out_lines)

    themed = replace_outside_dark_lines(html)
    declarations = "\n".join(
        f"  {token}: {value};" for token, value in theme["tokens"].items()
    )
    override_style = f'\n<style id="theme-palette">\n:root {{\n{declarations}\n}}\n</style>\n'
    return themed.replace("</head>", f"{override_style}</head>", 1)


def scaffold(preset: str, title: str, deck: str, output_path: str, theme: str | None = None) -> str:
    preset = preset.lower().strip()
    if preset not in PRESETS:
        preset = "deep-research"

    theme = theme.lower().strip() if theme else None
    if theme and theme not in THEME_PRESETS:
        raise ValueError(f"Unknown theme: {theme}")

    template = PRESETS[preset]
    rendered = template.format(
        title=title or "报告核心主标题：在此输入完整结论判断",
        deck=deck or "在此输入 1-2 句话导语，明确阐述调研范围、核心发现与推演依据。",
        dark_tokens=DARK_TOKENS_CSS,
        shared_css=SHARED_COMPONENT_CSS,
        print_css=SHARED_PRINT_CSS,
    )
    if theme:
        rendered = apply_theme(rendered, preset, theme)

    out_dir = os.path.dirname(output_path)
    if out_dir and not os.path.exists(out_dir):
        os.makedirs(out_dir, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(rendered)

    print(
        f"Scaffold generated successfully: {output_path} "
        f"(Preset: {preset}, Theme: {theme or 'default'})"
    )
    return output_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Scaffold an editorial visual HTML report")
    parser.add_argument(
        "--preset",
        "-p",
        default="deep-research",
        choices=["deep-research", "business-finance", "consumer-editorial", "editorial-white"],
        help="Report architectural preset: deep-research, business-finance, consumer-editorial, editorial-white",
    )
    parser.add_argument("--title", default="报告核心主标题", help="Report main title")
    parser.add_argument("--deck", default="报告调研导语与核心发现", help="Report deck/summary")
    parser.add_argument("--output", "-o", required=True, help="Output HTML file path")
    parser.add_argument(
        "--theme",
        choices=sorted(THEME_PRESETS),
        default=None,
        help="Optional color theme. Omit to keep the preset's original palette.",
    )
    args = parser.parse_args()

    scaffold(args.preset, args.title, args.deck, args.output, args.theme)


if __name__ == "__main__":
    main()

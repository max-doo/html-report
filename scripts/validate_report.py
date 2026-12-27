#!/usr/bin/env python3
"""
Static security, self-containment, contrast, print-safety, and editorial design
validator for visual HTML reports.

Separates non-waivable security_errors from design_errors (contrast / font-size /
empty headings / SVG hygiene) and advisory warnings.
"""

from __future__ import annotations

import os
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

PROHIBITED_H2_TERMS = [
    "引言", "概述", "方法论", "总结", "前言", "结论", "背景", "结语", "附录",
    "introduction", "overview", "methodology", "conclusion", "summary", "background",
]

NUMBERED_PREFIX_PATTERN = re.compile(
    r'^\s*(?:\d+[\.、·/]|第[一二三四五六七八九十0-9]+[章节篇]|step\s*\d+)',
    re.IGNORECASE,
)

FIG_TABLE_PREFIX_PATTERN = re.compile(
    r'^\s*(?:(?:图|表)\s*\d+\s*[:：]|(?:figure|fig\.?|table)\s*\d+\s*[:：.])',
    re.IGNORECASE,
)

FAKE_MASTHEAD_PATTERN = re.compile(
    r'\b(?:ISSUE\s*\d+|PAGE\s*\d+|LAB\s+REPORT|DATA\s+BRIEF|DATA\s+REPORT|VOL\.?\s*\d+)\b',
    re.IGNORECASE,
)

RAW_LATEX_MATH_PATTERN = re.compile(
    r'(?<!\\)\$(?=\s*[a-zA-Z\\][^$\n]*[=^_\\<>]|[^$\n]*\\[a-zA-Z]+)([^$\n]{1,40})(?<!\\)\$'
)

HEX_COLOR_RE = re.compile(r'^#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})$')
CONTRAST_ERROR_PREFIX = "[对比度]"


def is_contrast_error(msg: str) -> bool:
    return msg.startswith(CONTRAST_ERROR_PREFIX)


def hex_to_rgb(hex_str: str) -> tuple[int, int, int] | None:
    hex_str = hex_str.strip()
    m = HEX_COLOR_RE.match(hex_str)
    if not m:
        return None
    val = m.group(1)
    if len(val) == 3:
        val = "".join(c * 2 for c in val)
    return int(val[0:2], 16), int(val[2:4], 16), int(val[4:6], 16)


def relative_luminance(hex_str: str) -> float | None:
    rgb = hex_to_rgb(hex_str)
    if rgb is None:
        return None
    channels = []
    for c in rgb:
        s = c / 255.0
        channels.append(s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4)
    return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2]


def contrast_ratio(hex_a: str, hex_b: str) -> float | None:
    la = relative_luminance(hex_a)
    lb = relative_luminance(hex_b)
    if la is None or lb is None:
        return None
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def extract_css(content: str) -> str:
    blocks = re.findall(r'<style\b[^>]*>(.*?)</style>', content, re.DOTALL | re.IGNORECASE)
    raw_css = "\n".join(blocks)
    return re.sub(r'/\*.*?\*/', '', raw_css, flags=re.DOTALL)


def extract_root_vars(content: str) -> dict[str, str]:
    """Merge all :root blocks in CSS cascade order so theme overrides take effect."""
    css = extract_css(content)
    vars_map: dict[str, str] = {}
    for root_match in re.finditer(r':root\s*\{([^}]+)\}', css, re.DOTALL | re.IGNORECASE):
        block = root_match.group(1)
        for m in re.finditer(r'(--[a-zA-Z0-9_-]+)\s*:\s*([^;]+);', block):
            vars_map[m.group(1).strip()] = m.group(2).strip()
    return vars_map


def parse_attr(tag_str: str, attr: str) -> str | None:
    m = re.search(rf'\b{attr}\s*=\s*["\']([^"\']+)["\']', tag_str, re.IGNORECASE)
    return m.group(1).strip() if m else None


def strip_tags(raw_html: str) -> str:
    text = re.sub(r'<[^>]+>', ' ', raw_html)
    return re.sub(r'\s+', ' ', text).strip()


def validate_html_detailed(filepath: str) -> tuple[bool, list[str], list[str], list[str]]:
    """Return (is_valid, security_errors, design_errors, warnings)."""
    if not os.path.exists(filepath):
        return False, [f"File not found: {filepath}"], [], []

    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    security_errors: list[str] = []
    design_errors: list[str] = []
    warnings: list[str] = []

    css = extract_css(content)
    body_match = re.search(r'<body\b[^>]*>(.*)</body>', content, re.DOTALL | re.IGNORECASE)
    body_html = body_match.group(1) if body_match else content

    # 1. Static Security Hard Constraints (NEVER waivable)
    if re.search(r'<\s*script\b', content, re.IGNORECASE):
        security_errors.append("禁止出现 <script> 标签（必须为纯静态展示）。")

    if re.search(r'<[a-zA-Z][^>]*\s+on[a-zA-Z]+\s*=', content, re.IGNORECASE):
        security_errors.append("禁止出现内联事件处理器（如 onclick=, onload= 等）。")

    if re.search(r'\b(?:href|src|action)\s*=\s*["\']\s*javascript:', content, re.IGNORECASE):
        security_errors.append("禁止出现 javascript: 伪协议链接。")

    interactive_tags = re.findall(r'<\s*(iframe|form|input|button)\b', content, re.IGNORECASE)
    if interactive_tags:
        security_errors.append(f"禁止包含可交互控件或框架标签: {sorted(set(t.lower() for t in interactive_tags))}。")

    # 2. Self-containment & External Resources (Only Google Fonts allowed)
    external_urls = re.findall(
        r'<(?:img|link|source|video|audio)\b[^>]*?(?:src|href)\s*=\s*["\'](https?://[^"\']+)["\']',
        content,
        re.IGNORECASE,
    )
    for url in external_urls:
        if not ("fonts.googleapis.com" in url or "fonts.gstatic.com" in url):
            security_errors.append(
                f"禁止外部远程资源链接（仅允许 Google Fonts）: {url}。请将本地资产内联为 Base64 Data URI。"
            )

    local_imgs = re.findall(r'<img\b[^>]*?\bsrc=["\']([^"\']+)["\']', content, re.IGNORECASE)
    for img_src in local_imgs:
        if not img_src.strip().startswith("data:"):
            security_errors.append(
                f"图片未完成 Base64 内联封装: <img src='{img_src}'>。请运行 inline_assets.py。"
            )

    # 3. Minimum Font Size (hard floor >= 11px; 11–11.9px emits advisory summary warning)
    style_attr_values = re.findall(r'\bstyle=["\']([^"\']+)["\']', body_html, re.IGNORECASE)
    css_for_fs = css + "\n" + "\n".join(style_attr_values)
    css_sub12: list[str] = []
    for fs in re.findall(r'font-size\s*:\s*(\d+(?:\.\d+)?)\s*px', css_for_fs, re.IGNORECASE):
        val = float(fs)
        if val < 11.0:
            design_errors.append(f"CSS 中检测到小于 11px 的字体规则 (font-size: {fs}px)。硬底线约束字号必须 >= 11px。")
        elif val < 12.0:
            css_sub12.append(f"{fs}px")
    if css_sub12:
        sample = ", ".join(dict.fromkeys(css_sub12))
        warnings.append(
            f"CSS 中有 {len(css_sub12)} 处字号位于 11–11.9px（{sample}），建议提升至 >= 12px 以保证中文与 A4 打印清晰度。"
        )

    svg_sub12: list[str] = []
    for fs in re.findall(r'<[^>]+font-size=["\'](\d+(?:\.\d+)?)(?:px)?["\']', body_html, re.IGNORECASE):
        val = float(fs)
        if val < 11.0:
            design_errors.append(f"SVG 图表中检测到小于 11px 的字体 (font-size='{fs}')。硬底线约束刻度与标签必须 >= 11px。")
        elif val < 12.0:
            svg_sub12.append(f"{fs}px")
    if svg_sub12:
        sample = ", ".join(dict.fromkeys(svg_sub12))
        warnings.append(
            f"SVG 图表中有 {len(svg_sub12)} 处字号位于 11–11.9px（{sample}），建议提升至 >= 12px 以保证中文与 A4 打印清晰度。"
        )

    # 4. Real WCAG Contrast & Surface Hierarchy Verification
    root_vars = extract_root_vars(content)
    paper_hex = root_vars.get("--paper")
    band_hex = root_vars.get("--band")
    paper_lum = relative_luminance(paper_hex) if paper_hex else None

    if paper_hex and paper_lum is not None:
        if not band_hex:
            warnings.append("`:root` 未定义 `--band` 次级过渡底色变量，建议配备同色系浅一阶底色以形成细腻表面层级。")
        text_tokens = ["--ink", "--ink2", "--mute", "--accent-text", "--accent-2-text"]
        for tok in text_tokens:
            fg_hex = root_vars.get(tok)
            if not fg_hex:
                continue
            cr_paper = contrast_ratio(fg_hex, paper_hex)
            if cr_paper is not None:
                if cr_paper < 4.5:
                    design_errors.append(
                        f"{CONTRAST_ERROR_PREFIX} WCAG 对比度严重不足：{tok} ({fg_hex}) 在 --paper ({paper_hex}) 上仅 {cr_paper:.2f}:1（要求 >= 7.0:1）。"
                    )
                elif cr_paper < 7.0:
                    design_errors.append(
                        f"{CONTRAST_ERROR_PREFIX} 未满足 WCAG AAA 对比度底线：{tok} ({fg_hex}) 在 --paper ({paper_hex}) 上为 {cr_paper:.2f}:1（要求 >= 7.0:1）。"
                    )
            if band_hex:
                cr_band = contrast_ratio(fg_hex, band_hex)
                if cr_band is not None and cr_band < 6.5:
                    warnings.append(
                        f"过渡带对比度偏低：{tok} ({fg_hex}) 在 --band ({band_hex}) 上为 {cr_band:.2f}:1（建议 >= 6.5:1）。"
                    )

    uses_dark_band = bool(
        re.search(r'class=["\'][^"\']*\b(?:band-dark|dark-band)\b[^"\']*["\']', body_html, re.IGNORECASE)
    )
    dark_bg_hex = root_vars.get("--dark-bg")
    if uses_dark_band and dark_bg_hex:
        for tok in ["--dark-ink", "--dark-ink2", "--dark-mute", "--dark-accent", "--dark-accent-2"]:
            fg_hex = root_vars.get(tok)
            if not fg_hex:
                continue
            cr_dark = contrast_ratio(fg_hex, dark_bg_hex)
            if cr_dark is not None and cr_dark < 7.0:
                design_errors.append(
                    f"{CONTRAST_ERROR_PREFIX} 暗色通栏未满足 WCAG AAA 对比度：{tok} ({fg_hex}) 在 --dark-bg ({dark_bg_hex}) 上仅 {cr_dark:.2f}:1（要求 >= 7.0:1）。"
                )

    # 5. Layout Container & Print Safety
    if not re.search(r'max-width\s*:\s*(?:1[1-5]\d\d)px', css, re.IGNORECASE):
        warnings.append("未检测到页面级最大宽度容器（推荐 `.page { max-width: 1360px–1440px; margin: 0 auto; }`），宽屏显示器上网格与图表可能过度拉伸。")

    if not re.search(r'@media\s+print\b', css, re.IGNORECASE):
        warnings.append("缺失 `@media print` A4 打印适配规则，导出 PDF 时可能出现图表腰斩、孤立标题或表头丢失。")

    bare_media_queries = re.findall(r'@media\s*\(\s*(?:max|min)-width\s*:[^)]+\)', css, re.IGNORECASE)
    if bare_media_queries:
        warnings.append(
            f"检测到 {len(bare_media_queries)} 处未带 `screen` 限定的响应式媒体查询，导出 A4 PDF（约 700–793px）时会误触发移动端折叠成单栏。"
        )

    # 6. Heading, Caption & Fake Masthead Rules
    h2_matches = re.findall(r'<h2\b[^>]*>(.*?)</h2>', body_html, re.DOTALL | re.IGNORECASE)
    for h2 in h2_matches:
        clean_h2 = strip_tags(h2)
        lower_h2 = clean_h2.lower()
        for term in PROHIBITED_H2_TERMS:
            if lower_h2 == term or lower_h2 in (f"{term}：", f"{term}:"):
                design_errors.append(
                    f"h2 标题严禁使用模板化空标题 '{clean_h2}'，必须写成传递观点的完整陈述句。"
                )
        if NUMBERED_PREFIX_PATTERN.match(clean_h2):
            warnings.append(
                f"h2 标题检测到章节编号前缀 '{clean_h2}'，建议移除编号直接陈述结论（可将语境移至 `.sec-kicker`）。"
            )

    for cls_name in ("fig-title", "table-caption"):
        for m in re.finditer(
            rf'class=["\'][^"\']*\b{cls_name}\b[^"\']*["\'][^>]*>(.*?)</(?:div|p|caption|h3|h4|span)>',
            body_html,
            re.DOTALL | re.IGNORECASE,
        ):
            clean_title = strip_tags(m.group(1))
            if FIG_TABLE_PREFIX_PATTERN.match(clean_title):
                warnings.append(
                    f"`.{cls_name}` 检测到编号前缀 '{clean_title}'，建议去掉 '图 N：/表 N：' 并直接写成断言式结论句。"
                )

    masthead_chunks = []
    for m in re.finditer(
        r'class=["\'][^"\']*\b(?:kicker|sec-kicker|meta-strip|hero-meta)\b[^"\']*["\'][^>]*>(.*?)</(?:span|div|p)>',
        body_html,
        re.DOTALL | re.IGNORECASE,
    ):
        masthead_chunks.append(strip_tags(m.group(1)))
    for chunk in masthead_chunks:
        hit = FAKE_MASTHEAD_PATTERN.search(chunk)
        if hit:
            warnings.append(
                f"眉题/元信息中检测到疑似伪刊头或装饰英文标签 '{hit.group(0)}'，所有视觉元素应承载真实中文语义。"
            )

    # 7. Raw LaTeX Math & Numeric Table Hygiene
    prose_without_code = re.sub(r'<(?:code|pre|style|svg)\b[^>]*>.*?</(?:code|pre|style|svg)>', ' ', body_html, flags=re.DOTALL | re.IGNORECASE)
    prose_text = strip_tags(prose_without_code)
    for lm in RAW_LATEX_MATH_PATTERN.finditer(prose_text):
        snippet = lm.group(0)
        warnings.append(
            f"正文检测到疑似未渲染的原始 LaTeX 数学表达式 '{snippet}'，请改用 <var>、<sup> 与 Unicode 符号。"
        )
        break

    ascii_minus_samples: list[str] = []
    for td_m in re.finditer(r'<td\b[^>]*class=["\'][^"\']*\bnum\b[^"\']*["\'][^>]*>(.*?)</td>', body_html, re.DOTALL | re.IGNORECASE):
        td_text = strip_tags(td_m.group(1))
        if re.search(r'(?<!\S)-\d', td_text):
            ascii_minus_samples.append(td_text)
        if re.search(r'[\u4e00-\u9fff]{2,}', td_text):
            warnings.append(f"`.num` 单元格 '{td_text}' 混入中文词组，建议只保留纯数值/单位（必要时改用 `<span class=\"num\">` 包裹数字）。")
    if ascii_minus_samples:
        sample_str = "、".join(f"'{s}'" for s in ascii_minus_samples[:4])
        suffix = f" 等 {len(ascii_minus_samples)} 处" if len(ascii_minus_samples) > 4 else ""
        warnings.append(
            f"`.num` 单元格存在 ASCII 连字符 '-' 表示负数（{sample_str}{suffix}），建议统一改用标准数学减号 '−'（U+2212）。"
        )

    # 8. Quantity, Card Discipline, Hero Focus & Table Hygiene
    tables = re.findall(r'<table\b', body_html, re.IGNORECASE)
    if len(tables) > 4:
        warnings.append(f"全篇表格数量偏多（检测到 {len(tables)} 张），常规报告建议 <= 3 张（超过 4 张触发提醒）以控制阅读密度。")

    if tables:
        has_scoped_nowrap = bool(
            re.search(
                r'(?:\.num|\.lead|\btd\b|\bth\b)[^{]*\{[^}]*white-space\s*:\s*nowrap',
                css,
                re.DOTALL | re.IGNORECASE,
            )
        )
        if not has_scoped_nowrap:
            warnings.append("检测到表格但 CSS 未在 `.num`/`.lead`/`td`/`th` 上定义 `white-space: nowrap` 防折行规则。")

    signature_bands = re.findall(
        r'class=["\'][^"\']*\b(?:pull-band|band-dark|dark-band)\b[^"\']*["\']',
        body_html,
        re.IGNORECASE,
    )
    if len(signature_bands) > 1:
        warnings.append(f"通栏高潮带偏多：检测到 {len(signature_bands)} 处，规范建议整页克制在 1 处（.pull-band 或 .band-dark）。")

    emphasis_nums = re.findall(
        r'class=["\'][^"\']*\b(?:emphasis-num|kpi-emphasis)\b[^"\']*["\']',
        body_html,
        re.IGNORECASE,
    )
    if len(emphasis_nums) > 1:
        warnings.append(f"检测到 {len(emphasis_nums)} 个超大号核心指标（`.emphasis-num`/`.kpi-emphasis`），建议全页仅保留 1 个单一视觉重心。")

    card_classes = re.findall(r'class=["\'][^"\']*\bcard\b[^"\']*["\']', body_html, re.IGNORECASE)
    if card_classes:
        warnings.append("检测到可疑卡片类名 (.card)。规范要求全域遵循零卡片开放网格。")

    # 9. Editorial SVG Quality, Scale & Color Restraint Checks
    for st in re.findall(r'<text\b[^>]*>(.*?)</text>', body_html, re.DOTALL | re.IGNORECASE):
        if "//" in st:
            design_errors.append(f"SVG 文本标签中检测到禁止的 '//' 分隔符: '{strip_tags(st)}'。")

    svgs = re.findall(r'(<svg\b[^>]*>)(.*?)</svg>', body_html, re.DOTALL | re.IGNORECASE)
    is_light_canvas = paper_lum is None or paper_lum > 0.6

    for idx, (svg_open, svg_body) in enumerate(svgs, 1):
        if re.search(r'display\s*:\s*none', svg_open, re.IGNORECASE):
            continue
        vb = parse_attr(svg_open, "viewBox")
        if vb:
            parts = [p for p in re.split(r'[\s,]+', vb) if p]
            if len(parts) == 4:
                try:
                    vb_w = float(parts[2])
                    if vb_w < 680:
                        warnings.append(
                            f"第 {idx} 个 SVG 的 viewBox 宽度偏窄（{vb_w:.0f}px < 680px）：桌面端易被过度放大导致字体笨重，全宽推荐 840–920。"
                        )
                except ValueError:
                    pass

        rects = re.findall(r'<rect\b[^>]*>', svg_body, re.IGNORECASE)
        bar_fills: set[str] = set()
        bar_count = 0
        for rect_tag in rects:
            fill = parse_attr(rect_tag, "fill")
            w_str = parse_attr(rect_tag, "width")
            h_str = parse_attr(rect_tag, "height")
            if not (fill and w_str and h_str):
                continue
            try:
                rw, rh = float(w_str), float(h_str)
            except ValueError:
                continue

            resolved_fill = fill
            var_m = re.match(r'var\(\s*(--[a-zA-Z0-9_-]+)\s*\)', fill)
            if var_m and var_m.group(1) in root_vars:
                resolved_fill = root_vars[var_m.group(1)]

            if is_light_canvas and HEX_COLOR_RE.match(resolved_fill):
                flum = relative_luminance(resolved_fill)
                if flum is not None and flum < 0.04 and (rw * rh) >= 4000:
                    warnings.append(
                        f"第 {idx} 个 SVG 中检测到高面积深黑实心矩形（fill='{fill}', {rw:.0f}x{rh:.0f}），易产生突兀重色；建议改用浅色带 + 单边定位色条或主色外环。"
                    )

            if 14 <= rh <= 36 and rw >= 15 and HEX_COLOR_RE.match(resolved_fill):
                bar_count += 1
                bar_fills.add(resolved_fill.upper())

        if bar_count >= 4 and len(bar_fills) >= 4:
            warnings.append(
                f"第 {idx} 个 SVG 柱状图检测到 {len(bar_fills)} 种不同柱条填色（疑似无语义多色编码），建议同类序列统一主色，仅对关键异动项使用语义辅色。"
            )

    # 10. Three-layer Figure Anatomy Checks
    figures = re.findall(r'<figure\b[^>]*>(.*?)</figure>', body_html, re.DOTALL | re.IGNORECASE)
    for fig in figures:
        if not re.search(r'class=["\'][^"\']*\bfig-title\b[^"\']*["\']', fig, re.IGNORECASE):
            warnings.append("检测到 <figure> 缺少带动词结论句的 .fig-title 标题。")
        if not re.search(r'class=["\'][^"\']*\bfig-sub\b[^"\']*["\']', fig, re.IGNORECASE):
            warnings.append("检测到 <figure> 缺少顶部读图导语副标题（.fig-sub），建议补充坐标轴或阅读视角说明。")
        if not re.search(r'<figcaption\b', fig, re.IGNORECASE):
            warnings.append("检测到 <figure> 缺少注明单位与数据来源的 <figcaption>。")

    is_valid = len(security_errors) == 0 and len(design_errors) == 0
    return is_valid, security_errors, design_errors, warnings


def validate_html(filepath: str) -> tuple[bool, list[str], list[str]]:
    """Backward-compatible wrapper returning (is_valid, all_errors, warnings)."""
    is_valid, security_errors, design_errors, warnings = validate_html_detailed(filepath)
    return is_valid, security_errors + design_errors, warnings


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python validate_report.py <report.html>")
        sys.exit(1)

    target_file = sys.argv[1]
    is_valid, security_errors, design_errors, warnings = validate_html_detailed(target_file)

    print("\n================ 报告静态规范与视觉纪律校验报告 ================")
    print(f"目标文件: {target_file}")

    if warnings:
        print(f"\n[视觉与排版优化建议 ({len(warnings)})]:")
        for w in warnings:
            print(f"  ▲ {w}")

    if security_errors:
        print(f"\n[致命安全与自包含红线错误 ({len(security_errors)}) - 永不可豁免]:")
        for e in security_errors:
            print(f"  ✖ {e}")

    if design_errors:
        print(f"\n[设计硬约束错误 ({len(design_errors)})]:")
        for e in design_errors:
            print(f"  ✖ {e}")

    if not is_valid:
        print("\n校验状态: 失败 (FAILED) - 请修正上述硬约束缺陷后重试。")
        sys.exit(1)
    else:
        print("\n[全部硬底线检查通过]: 纯静态安全、单文件自包含、WCAG AAA 对比度与排版规范达标！")
        print("校验状态: 成功 (PASSED)")
        sys.exit(0)


if __name__ == "__main__":
    main()

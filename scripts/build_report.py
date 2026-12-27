#!/usr/bin/env python3
"""
Build pipeline tool for visual reports.
Steps:
  1. Inline local image assets into Base64 Data URIs (with safe progressive compression)
  2. Validate report: security_errors ALWAYS block the build (never waivable);
     contrast errors can be waived explicitly via --allow-contrast-warnings
  3. Optional (--visual-audit / --pdf): Render via headless Playwright (with
     system Chrome / Edge fallback) across desktop 1440px, A4 print 718px, and
     mobile 390px viewports. Distinguishes blocking defects from advisory hints.
"""

from __future__ import annotations

import argparse
import os
import pathlib
import sys

from inline_assets import inline_images
from validate_report import is_contrast_error, validate_html_detailed

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")


def _launch_browser(playwright):
    attempts = [
        ("bundled chromium", {}),
        ("system chrome", {"channel": "chrome"}),
        ("system edge", {"channel": "msedge"}),
    ]
    last_err = None
    for label, kwargs in attempts:
        try:
            browser = playwright.chromium.launch(**kwargs)
            print(f"[Visual Audit] 已启动浏览器: {label}")
            return browser
        except Exception as e:
            last_err = e
    print(f"[Visual Audit] 无法启动 Chromium/Chrome/Edge，已跳过渲染级审计（{last_err}）。")
    return None


def _goto_local_resilient(page, abs_uri: str) -> None:
    page.goto(abs_uri, wait_until="domcontentloaded", timeout=15_000)
    page.evaluate(
        """() => Promise.race([
            document.fonts ? document.fonts.ready : Promise.resolve(),
            new Promise(resolve => setTimeout(resolve, 3000))
        ])"""
    )
    page.wait_for_timeout(300)


def run_visual_audit(
    html_path: str,
    screenshots_dir: str | None = None,
    pdf_path: str | None = None,
) -> tuple[list[str], list[str], bool]:
    """Return (blocking_findings, advisory_findings, ran_audit)."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("[Visual Audit] 未检测到 Playwright，已跳过渲染级审计（安装 playwright 可启用）。")
        return [], [], False

    abs_uri = pathlib.Path(os.path.abspath(html_path)).as_uri()
    blocking: list[str] = []
    advisory: list[str] = []

    with sync_playwright() as p:
        browser = _launch_browser(p)
        if browser is None:
            return [], [], False

        try:
            page = browser.new_page(viewport={"width": 1440, "height": 960}, device_scale_factor=1.5)
            _goto_local_resilient(page, abs_uri)

            # 1. Desktop 1440px audit
            page.emulate_media(media="screen")
            page.wait_for_timeout(150)
            desktop = page.evaluate(
                """() => {
                    const overflowX = document.documentElement.scrollWidth > document.documentElement.clientWidth + 2;

                    const svgs = Array.from(document.querySelectorAll('svg')).filter(s => {
                        const r = s.getBoundingClientRect();
                        return r.width > 10 && r.height > 10 && getComputedStyle(s).display !== 'none';
                    });

                    const svgReports = svgs.map((s, idx) => {
                        const r = s.getBoundingClientRect();
                        const vb = s.getAttribute('viewBox') || '';
                        const vbParts = vb.trim().split(/[\\s,]+/).map(Number);
                        const scaleX = (vbParts.length === 4 && vbParts[2] > 0) ? (r.width / vbParts[2]) : 1;

                        const texts = Array.from(s.querySelectorAll('text'));
                        const clipped = [];
                        const overlaps = [];
                        const renderedSizes = [];

                        const boxes = texts.map(t => {
                            const tr = t.getBoundingClientRect();
                            const fs = parseFloat(getComputedStyle(t).fontSize) || 12;
                            renderedSizes.push(fs * scaleX);
                            return { text: (t.textContent || '').trim(), rect: tr };
                        });

                        for (const b of boxes) {
                            const tr = b.rect;
                            if (tr.width === 0 || tr.height === 0) continue;
                            if (tr.right > r.right + 3 || tr.left < r.left - 3 || tr.bottom > r.bottom + 3 || tr.top < r.top - 3) {
                                clipped.push(b.text.slice(0, 24));
                            }
                        }

                        for (let i = 0; i < boxes.length; i++) {
                            for (let j = i + 1; j < boxes.length; j++) {
                                const a = boxes[i].rect, b = boxes[j].rect;
                                if (a.width === 0 || b.width === 0) continue;
                                const ix = Math.min(a.right, b.right) - Math.max(a.left, b.left);
                                const iy = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
                                if (ix > 2 && iy > 2) {
                                    overlaps.push(`${boxes[i].text.slice(0, 14)} <-> ${boxes[j].text.slice(0, 14)}`);
                                }
                            }
                        }

                        const minEff = renderedSizes.length ? Math.min(...renderedSizes) : 0;
                        const maxEff = renderedSizes.length ? Math.max(...renderedSizes) : 0;
                        return {
                            idx: idx + 1,
                            scaleX: Number(scaleX.toFixed(2)),
                            clipped,
                            overlaps,
                            minEff: Number(minEff.toFixed(1)),
                            maxEff: Number(maxEff.toFixed(1)),
                        };
                    });

                    const wrappedLeadCells = [];
                    document.querySelectorAll('table tbody tr').forEach(tr => {
                        const td = tr.querySelector('td');
                        if (!td || td.rowSpan > 1 || td.querySelector('br')) return;
                        const txt = (td.textContent || '').trim();
                        if (txt.length >= 2 && txt.length <= 6) {
                            const st = getComputedStyle(td);
                            const lh = parseFloat(st.lineHeight) || 22;
                            const padTop = parseFloat(st.paddingTop) || 0;
                            const padBot = parseFloat(st.paddingBottom) || 0;
                            const contentH = td.getBoundingClientRect().height - padTop - padBot;
                            if (contentH > lh * 1.65) {
                                wrappedLeadCells.push(txt);
                            }
                        }
                    });

                    return { overflowX, svgReports, wrappedLeadCells };
                }"""
            )

            if desktop["overflowX"]:
                blocking.append("[桌面 1440px] 页面存在横向溢出（scrollWidth > clientWidth），请检查宽表格或负边距通栏。")

            for sr in desktop["svgReports"]:
                if sr["clipped"]:
                    blocking.append(f"[桌面 1440px] SVG #{sr['idx']} 存在文字越界裁切: {sr['clipped'][:3]}")
                if sr["overlaps"]:
                    blocking.append(f"[桌面 1440px] SVG #{sr['idx']} 存在文字框重叠: {sr['overlaps'][:3]}")
                if 0 < sr["minEff"] < 11.0:
                    blocking.append(f"[桌面 1440px] SVG #{sr['idx']} 渲染后最小等效字号仅 {sr['minEff']}px（< 11px）。")
                elif 11.0 <= sr["minEff"] < 12.0:
                    advisory.append(f"[桌面 1440px] SVG #{sr['idx']} 渲染后最小等效字号为 {sr['minEff']}px，建议提升至 >= 12px。")
                if sr["scaleX"] > 1.65:
                    advisory.append(
                        f"[桌面 1440px] SVG #{sr['idx']} 放大倍率偏高（{sr['scaleX']}x，最大渲染字号 {sr['maxEff']}px），全宽图建议调宽 viewBox 至 840–920。"
                    )

            if desktop["wrappedLeadCells"]:
                advisory.append(
                    f"[桌面 1440px] 表格首列短词出现折行（建议加 `.lead` 类防折行）: {', '.join(desktop['wrappedLeadCells'][:5])}"
                )

            if screenshots_dir:
                os.makedirs(screenshots_dir, exist_ok=True)
                base = os.path.splitext(os.path.basename(html_path))[0]
                page.evaluate("window.scrollTo(0, 0)")
                page.wait_for_timeout(150)
                page.screenshot(path=os.path.join(screenshots_dir, f"{base}_hero.png"))
                page.screenshot(path=os.path.join(screenshots_dir, f"{base}_full.png"), full_page=True)
                print(f"[Visual Audit] 已输出验证截图至: {screenshots_dir}")

            # 2. A4 Print state audit (approx printable width 190mm ≈ 718 CSS px)
            page.set_viewport_size({"width": 718, "height": 1015})
            page.emulate_media(media="print")
            page.wait_for_timeout(150)
            print_audit = page.evaluate(
                """() => {
                    const overflowX = document.documentElement.scrollWidth > document.documentElement.clientWidth + 2;
                    const collapsed = [];

                    document.querySelectorAll('.kpi-strip, .kpi-row').forEach((el, i) => {
                        const r = el.getBoundingClientRect();
                        if (r.width === 0 || r.height === 0) return;
                        const cols = getComputedStyle(el).gridTemplateColumns.trim().split(/\\s+/).filter(Boolean);
                        if (cols.length < 2) {
                            collapsed.push(`KPI 条带 #${i + 1}`);
                        }
                    });

                    document.querySelectorAll('.sec-split-head').forEach((el, i) => {
                        const parent = el.parentElement;
                        if (!parent) return;
                        const er = el.getBoundingClientRect();
                        const pr = parent.getBoundingClientRect();
                        if (pr.width > 100 && er.width > pr.width * 0.92) {
                            collapsed.push(`左右分栏章节 #${i + 1}`);
                        }
                    });

                    return { overflowX, collapsed };
                }"""
            )
            if print_audit["overflowX"]:
                blocking.append("[A4 打印态] 718px 打印视口存在横向溢出，请检查表格/通栏/SVG 打印规则。")
            if print_audit["collapsed"]:
                advisory.append(
                    f"[A4 打印态] 检测到多栏结构塌缩为单列（请确认响应式规则已限定 `@media screen`）: {', '.join(print_audit['collapsed'][:4])}"
                )

            if pdf_path:
                pdf_dir = os.path.dirname(os.path.abspath(pdf_path))
                if pdf_dir and not os.path.exists(pdf_dir):
                    os.makedirs(pdf_dir, exist_ok=True)
                page.pdf(
                    path=pdf_path,
                    format="A4",
                    print_background=True,
                    prefer_css_page_size=True,
                )
                print(f"[Visual Audit] 已导出 A4 PDF 至: {pdf_path}")

            # 3. Mobile 390px audit (advisory checks)
            page.emulate_media(media="screen")
            page.set_viewport_size({"width": 390, "height": 844})
            page.wait_for_timeout(150)
            mobile = page.evaluate(
                """() => {
                    const overflowX = document.documentElement.scrollWidth > document.documentElement.clientWidth + 2;
                    const smallSvgs = [];
                    Array.from(document.querySelectorAll('svg')).forEach((s, idx) => {
                        const r = s.getBoundingClientRect();
                        if (r.width <= 10 || r.height <= 10 || getComputedStyle(s).display === 'none') return;
                        const vb = s.getAttribute('viewBox') || '';
                        const vbParts = vb.trim().split(/[\\s,]+/).map(Number);
                        const scaleX = (vbParts.length === 4 && vbParts[2] > 0) ? (r.width / vbParts[2]) : 1;
                        let minEff = Infinity;
                        s.querySelectorAll('text').forEach(t => {
                            const fs = parseFloat(getComputedStyle(t).fontSize) || 12;
                            minEff = Math.min(minEff, fs * scaleX);
                        });
                        if (minEff !== Infinity && minEff < 9.5) {
                            smallSvgs.push(`SVG #${idx + 1} (${minEff.toFixed(1)}px)`);
                        }
                    });
                    return { overflowX, smallSvgs };
                }"""
            )
            if mobile["overflowX"]:
                advisory.append("[移动端 390px] 页面存在横向溢出，建议检查宽元素或溢出容器。")
            if mobile["smallSvgs"]:
                advisory.append(
                    f"[移动端 390px] SVG 缩放后有效字号低于 9.5px（{', '.join(mobile['smallSvgs'][:3])}），建议为其外层加横向滚动或精简标注。"
                )
        finally:
            browser.close()

    return blocking, advisory, True


def build_report(
    src_path: str,
    out_path: str | None = None,
    strict: bool = True,
    allow_contrast_warnings: bool = False,
    visual_audit: bool = False,
    screenshots_dir: str | None = None,
    pdf_path: str | None = None,
    max_mb: float = 6.0,
) -> bool:
    if out_path is None:
        out_path = src_path

    print(f"--- 阶段 1: 资产内联处理 ({src_path} -> {out_path}) ---")
    inline_images(src_path, out_path, max_mb=max_mb)

    print(f"\n--- 阶段 2: 静态安全、WCAG 对比度与排版规范校验 ({out_path}) ---")
    _, security_errors, design_errors, warnings = validate_html_detailed(out_path)

    if warnings:
        print(f"[视觉与排版优化建议 ({len(warnings)})]:")
        for w in warnings:
            print(f"  ▲ {w}")

    if security_errors:
        print(f"[致命安全与自包含红线错误 ({len(security_errors)}) - 永不可豁免]:")
        for e in security_errors:
            print(f"  ✖ {e}")
        print("\n构建失败: 未通过不可豁免的静态安全/自包含红线校验。")
        print("BUILD STATUS: FAILED")
        return False

    contrast_errors = [e for e in design_errors if is_contrast_error(e)]
    other_design_errors = [e for e in design_errors if not is_contrast_error(e)]

    waived_contrast = False
    if contrast_errors:
        if allow_contrast_warnings or not strict:
            waived_contrast = True
            print(f"[对比度告警已豁免 ({len(contrast_errors)})]:")
            for e in contrast_errors:
                print(f"  ▲ {e}")
        else:
            print(f"[致命对比度错误 ({len(contrast_errors)})]:")
            for e in contrast_errors:
                print(f"  ✖ {e}")

    waived_other = False
    if other_design_errors:
        if not strict:
            waived_other = True
            print(f"[设计规范错误已在 --no-strict 下豁免 ({len(other_design_errors)}) - 安全红线仍保持强制]:")
            for e in other_design_errors:
                print(f"  ▲ {e}")
        else:
            print(f"[致命设计规范错误 ({len(other_design_errors)})]:")
            for e in other_design_errors:
                print(f"  ✖ {e}")

    if (contrast_errors and not waived_contrast) or (other_design_errors and not waived_other):
        print("\n构建失败: 未通过设计硬约束校验（若使用刻意保留原色的主题如 anthropic-orange-blue，请改用 --allow-contrast-warnings）。")
        print("BUILD STATUS: FAILED")
        return False

    if visual_audit or pdf_path:
        print(f"\n--- 阶段 3: Playwright 三态渲染视觉审计 ({out_path}) ---")
        blocking, advisory, ran_audit = run_visual_audit(
            out_path, screenshots_dir=screenshots_dir, pdf_path=pdf_path
        )
        if advisory:
            print(f"[渲染审计优化建议 ({len(advisory)})]:")
            for item in advisory:
                print(f"  ▲ {item}")
        if blocking:
            print(f"[渲染审计阻断缺陷 ({len(blocking)})]:")
            for item in blocking:
                print(f"  ✖ {item}")
            if strict:
                print("\n构建失败: 存在渲染级阻断缺陷（横向溢出、SVG 裁切/重叠或字号过小）。")
                print("BUILD STATUS: FAILED")
                return False
            else:
                print("  （--no-strict 模式：已放行渲染阻断缺陷，仍建议修复。）")
        elif ran_audit:
            print("[渲染审计通过]: 桌面 1440px 与 A4 打印态零溢出、零 SVG 裁切/重叠、渲染字号达标。")

    size_kb = os.path.getsize(out_path) / 1024.0
    print("\n--- 构建成功 ---")
    print(f"交付文件: {out_path}")
    print(f"文件大小: {size_kb:.2f} KB (自包含单文件)")
    print("离线查看: 浏览器直接双击即可打开分享")
    print("BUILD STATUS: PASSED")
    return True


def main() -> None:
    parser = argparse.ArgumentParser(description="Build and validate a self-contained visual report")
    parser.add_argument("input", help="Source HTML file path")
    parser.add_argument("output", nargs="?", default=None, help="Output HTML file path (optional)")
    parser.add_argument(
        "--no-strict",
        action="store_true",
        help="Waive design/render blocking errors (NEVER waives security/self-containment errors)",
    )
    parser.add_argument(
        "--allow-contrast-warnings",
        action="store_true",
        help="Waive WCAG AAA contrast errors only (e.g. for anthropic-orange-blue theme)",
    )
    parser.add_argument(
        "--visual-audit",
        action="store_true",
        help="Run Playwright headless visual audit across desktop, A4 print, and mobile viewports",
    )
    parser.add_argument(
        "--screenshots-dir",
        default=None,
        help="Optional directory to save desktop audit screenshots (requires --visual-audit)",
    )
    parser.add_argument(
        "--pdf",
        default=None,
        help="Optional output path to export an A4 PDF via Playwright",
    )
    parser.add_argument(
        "--max-mb",
        type=float,
        default=6.0,
        help="Target maximum HTML size in MB before progressive image compression (default: 6.0)",
    )
    args = parser.parse_args()

    success = build_report(
        args.input,
        args.output,
        strict=not args.no_strict,
        allow_contrast_warnings=args.allow_contrast_warnings,
        visual_audit=args.visual_audit,
        screenshots_dir=args.screenshots_dir,
        pdf_path=args.pdf,
        max_mb=args.max_mb,
    )
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()

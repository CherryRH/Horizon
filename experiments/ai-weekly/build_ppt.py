#!/usr/bin/env python3
"""Build the first full Horizon technical-review deck."""

from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "Horizon_技术审查_2026-12-11.pptx"

# Light, low-contrast palette for classroom projection.
BG = RGBColor(0xF7, 0xF9, 0xFC)
TEXT = RGBColor(0x1F, 0x29, 0x33)
MUTED = RGBColor(0x5B, 0x67, 0x73)
ACCENT = RGBColor(0x2F, 0x6F, 0x8F)
ACCENT_2 = RGBColor(0x6C, 0x9E, 0xB5)
ACCENT_3 = RGBColor(0xA7, 0xC4, 0xD4)
CARD = RGBColor(0xEA, 0xF2, 0xF7)
CARD_2 = RGBColor(0xF1, 0xF6, 0xF9)
LINE = RGBColor(0xD3, 0xE1, 0xE8)
WARM = RGBColor(0xB8, 0x6B, 0x5B)
SOFT_WARM = RGBColor(0xF5, 0xE7, 0xE2)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
FONT = "Microsoft YaHei"

SW, SH = 13.333, 7.5
M = 0.65


def font_run(run, size: float, bold: bool = False, color: RGBColor = TEXT) -> None:
    run.font.name = FONT
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    r_pr = run._r.get_or_add_rPr()
    ea = r_pr.find(qn("a:ea"))
    if ea is None:
        ea = r_pr.makeelement(qn("a:ea"), {})
        r_pr.append(ea)
    ea.set("typeface", FONT)


def add_text(
    slide,
    text: str,
    left: float,
    top: float,
    width: float,
    height: float,
    size: float = 18,
    color: RGBColor = TEXT,
    bold: bool = False,
    align=PP_ALIGN.LEFT,
    anchor=MSO_ANCHOR.TOP,
    line_spacing: float = 1.05,
) -> None:
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line_spacing
    run = p.add_run()
    run.text = text
    font_run(run, size, bold, color)


def add_bullets(
    slide,
    items: list[str],
    left: float,
    top: float,
    width: float,
    height: float,
    size: float = 18,
    color: RGBColor = TEXT,
    space_after: float = 7,
    bullet: str = "—  ",
) -> None:
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.08
        run = p.add_run()
        run.text = f"{bullet}{item}"
        font_run(run, size, False, color)


def add_chip(slide, text: str, left: float, top: float, width: float, color: RGBColor = ACCENT) -> None:
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(0.32)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = CARD
    shape.line.color.rgb = LINE
    shape.adjustments[0] = 0.18
    tf = shape.text_frame
    tf.clear()
    tf.margin_left = tf.margin_right = Inches(0.08)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    run = p.add_run()
    run.text = text
    font_run(run, 10.5, True, color)


def add_footer(slide, page: int, total: int) -> None:
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(M), Inches(7.08), Inches(SW - 2 * M), Inches(0.01))
    line.fill.solid()
    line.fill.fore_color.rgb = LINE
    line.line.fill.background()
    add_text(slide, "Horizon 项目技术审查  ·  2026/12/11", M, 7.14, 8, 0.22, 9.5, MUTED)
    add_text(slide, f"{page:02d} / {total:02d}", SW - M - 1.0, 7.14, 1.0, 0.22, 9.5, MUTED, align=PP_ALIGN.RIGHT)


def base_slide(prs: Presentation, title: str, eyebrow: str, page: int, total: int):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = BG
    # Thin top accent, deliberately light.
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, SW, 0.075)
    bar.fill.solid()
    bar.fill.fore_color.rgb = ACCENT_2
    bar.line.fill.background()
    add_text(slide, eyebrow, M, 0.27, SW - 2 * M, 0.25, 10.5, ACCENT, bold=True)
    add_text(slide, title, M, 0.50, SW - 2 * M, 0.62, 27, TEXT, bold=True)
    accent = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(M), Inches(1.18), Inches(1.05), Inches(0.035))
    accent.fill.solid()
    accent.fill.fore_color.rgb = ACCENT
    accent.line.fill.background()
    add_footer(slide, page, total)
    return slide


def add_table(slide, data: list[list[str]], left: float, top: float, width: float, col_widths: list[float], font_size: float = 13.5, row_height: float = 0.42, header: bool = True):
    rows, cols = len(data), len(data[0])
    shape = slide.shapes.add_table(rows, cols, Inches(left), Inches(top), Inches(width), Inches(row_height * rows))
    table = shape.table
    for i, w in enumerate(col_widths):
        table.columns[i].width = Inches(w)
    for r in range(rows):
        table.rows[r].height = Inches(row_height)
        for c in range(cols):
            cell = table.cell(r, c)
            cell.margin_left = cell.margin_right = Inches(0.06)
            cell.margin_top = cell.margin_bottom = Inches(0.03)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            if header and r == 0:
                cell.fill.fore_color.rgb = RGBColor(0xDD, 0xEC, 0xF3)
            else:
                cell.fill.fore_color.rgb = CARD_2 if r % 2 == 0 else WHITE
            tf = cell.text_frame
            tf.clear()
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if c == 0 else PP_ALIGN.CENTER
            run = p.add_run()
            run.text = str(data[r][c])
            font_run(run, font_size, bold=(header and r == 0), color=TEXT if r else ACCENT)


def add_chart(slide, chart_type, categories, series, left, top, width, height, colors, number_format="0.0", legend=True, max_scale=None, stacked=False):
    data = CategoryChartData()
    data.categories = categories
    for name, values in series:
        data.add_series(name, values)
    frame = slide.shapes.add_chart(
        chart_type, Inches(left), Inches(top), Inches(width), Inches(height), data
    )
    chart = frame.chart
    chart.has_title = False
    chart.font.name = FONT
    chart.font.size = Pt(11)
    chart.font.color.rgb = TEXT
    if legend:
        chart.has_legend = True
        chart.legend.position = XL_LEGEND_POSITION.BOTTOM
        chart.legend.include_in_layout = False
        chart.legend.font.size = Pt(11)
        chart.legend.font.name = FONT
        chart.legend.font.color.rgb = MUTED
    else:
        chart.has_legend = False
    plot = chart.plots[0]
    if stacked:
        plot.gap_width = 55
    else:
        plot.gap_width = 65
    plot.has_data_labels = True
    labels = plot.data_labels
    labels.font.size = Pt(10)
    labels.font.name = FONT
    labels.font.color.rgb = TEXT
    labels.number_format = number_format
    labels.number_format_is_linked = False
    for i, series_obj in enumerate(plot.series):
        series_obj.format.fill.solid()
        series_obj.format.fill.fore_color.rgb = colors[i % len(colors)]
        series_obj.format.line.fill.background()
    chart.value_axis.has_major_gridlines = True
    chart.value_axis.major_gridlines.format.line.color.rgb = LINE
    chart.value_axis.major_gridlines.format.line.width = Pt(0.6)
    chart.value_axis.format.line.color.rgb = LINE
    chart.value_axis.tick_labels.font.size = Pt(10)
    chart.value_axis.tick_labels.font.name = FONT
    chart.value_axis.tick_labels.font.color.rgb = MUTED
    if max_scale is not None:
        chart.value_axis.maximum_scale = max_scale
        chart.value_axis.minimum_scale = 0
        chart.value_axis.major_unit = max_scale / 5
    chart.category_axis.tick_labels.font.size = Pt(11)
    chart.category_axis.tick_labels.font.name = FONT
    chart.category_axis.tick_labels.font.color.rgb = TEXT
    chart.category_axis.format.line.color.rgb = LINE
    return chart


def add_metric(slide, number: str, label: str, left: float, top: float, width: float, color: RGBColor = ACCENT):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(1.28))
    shape.fill.solid()
    shape.fill.fore_color.rgb = CARD_2
    shape.line.color.rgb = LINE
    shape.adjustments[0] = 0.08
    add_text(slide, number, left + 0.18, top + 0.10, width - 0.36, 0.62, 30, color, bold=True)
    add_text(slide, label, left + 0.18, top + 0.78, width - 0.36, 0.30, 12, MUTED)


def add_small_stat(slide, number: str, label: str, left: float, top: float, width: float, color: RGBColor) -> None:
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(0.78))
    shape.fill.solid()
    shape.fill.fore_color.rgb = CARD_2
    shape.line.color.rgb = LINE
    shape.adjustments[0] = 0.10
    add_text(slide, number, left + 0.10, top + 0.04, width - 0.20, 0.34, 18, color, bold=True)
    add_text(slide, label, left + 0.10, top + 0.43, width - 0.20, 0.22, 9.5, MUTED)


def add_card(slide, title: str, body: list[str], left: float, top: float, width: float, height: float, accent: RGBColor = ACCENT):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    shape.fill.solid()
    shape.fill.fore_color.rgb = CARD_2
    shape.line.color.rgb = LINE
    shape.adjustments[0] = 0.04
    add_text(slide, title, left + 0.22, top + 0.16, width - 0.44, 0.35, 16, accent, bold=True)
    add_bullets(slide, body, left + 0.22, top + 0.62, width - 0.44, height - 0.75, 13.5, TEXT, 5, "·  ")


def add_notes(slide, text: str) -> None:
    slide.notes_slide.notes_text_frame.text = text


def build() -> Path:
    prs = Presentation()
    prs.slide_width = Inches(SW)
    prs.slide_height = Inches(SH)
    total = 17

    # 1. Cover
    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = BG
    block = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, 0.16, SH)
    block.fill.solid()
    block.fill.fore_color.rgb = ACCENT_2
    block.line.fill.background()
    add_text(s, "开源软件技术与实践", M, 0.78, 11.8, 0.32, 13, ACCENT, bold=True)
    add_text(s, "Horizon 项目技术审查", M, 1.26, 11.8, 0.9, 38, TEXT, bold=True)
    add_text(s, "多源新闻聚合流水线的可复现性与多模型对比", M, 2.15, 11.8, 0.48, 20, MUTED)
    line = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(M), Inches(2.95), Inches(2.0), Inches(0.05))
    line.fill.solid()
    line.fill.fore_color.rgb = ACCENT
    line.line.fill.background()
    add_text(s, "汇报人：陈瑞涵", M, 4.92, 6.0, 0.34, 16, TEXT, bold=True)
    add_text(s, "（贡献型小组）组员：邬天行、闫浩扬、陈瑞涵、康文杰", M, 5.36, 11.6, 0.34, 14.5, TEXT)
    add_text(s, "日期：2026/12/11", M, 5.80, 6.0, 0.34, 14.5, TEXT)
    add_chip(s, "独立技术审查 · 非官方评测", SW - M - 2.55, 5.78, 2.55, ACCENT)
    add_notes(s, "开场：说明这是一次独立审查实验，不是官方评测；重点是回答 Horizon 与网页 AI 的关系。")

    # 2. Executive summary
    s = base_slide(prs, "核心结论", "执行摘要", 2, total)
    cards = [
        ("覆盖不等于可验证", ["Qwen 共识覆盖 78.6%，", "但证据精度仅 3.3%"], ACCENT),
        ("可验证不等于覆盖广", ["Gemini 证据精度 100%，", "共识覆盖仅 50.0%"], ACCENT),
        ("Horizon 的价值在可复现", ["103 条抓取、10 条入选、", "6–7 个域名、完整 run artifacts"], ACCENT),
    ]
    for i, (title, body, color) in enumerate(cards):
        add_card(s, title, body, M + i * 4.12, 1.62, 3.85, 2.05, color)
    add_text(s, "问题不是“谁更像新闻编辑”，而是“谁能把信息收集变成可重复、可检查的工作流”。", M, 4.10, 12.0, 0.55, 22, TEXT, bold=True)
    add_bullets(s, [
        "审查对象：Horizon 的 AI 领域配置、8 个信源、3 次重复运行。",
        "对照对象：ChatGPT、Gemini、DeepSeek、Qwen 网页端，各 3 次会话。",
        "证据口径：共识覆盖、证据精度、事实编码、独有事件、链接有效性。",
    ], M, 4.86, 12.0, 1.55, 15.5, MUTED, 5)
    add_notes(s, "先给三个结论，避免把“覆盖广”误读为“更准确”。")

    # 3. Pipeline
    s = base_slide(prs, "Horizon 是一条可配置的新闻流水线", "项目机制", 3, total)
    stages = [
        ("信源", "RSS / GitHub\nReddit / Telegram"),
        ("抓取", "统一 ContentItem\n时间窗口过滤"),
        ("分析", "Profile 评分\n主题去重"),
        ("筛选", "阈值 / 配额\n跨源合并"),
        ("输出", "中文摘要\nMarkdown / 投递"),
    ]
    x = M
    for i, (head, sub) in enumerate(stages):
        w = 2.18
        shape = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(1.62), Inches(w), Inches(1.18))
        shape.fill.solid()
        shape.fill.fore_color.rgb = CARD if i % 2 == 0 else CARD_2
        shape.line.color.rgb = LINE
        shape.adjustments[0] = 0.08
        add_text(s, head, x + 0.16, 1.76, w - 0.32, 0.30, 16, ACCENT, bold=True)
        add_text(s, sub, x + 0.16, 2.12, w - 0.32, 0.55, 11.5, MUTED)
        if i < len(stages) - 1:
            add_text(s, "→", x + w + 0.02, 1.95, 0.20, 0.35, 18, ACCENT_2, bold=True, align=PP_ALIGN.CENTER)
        x += w + 0.24
    add_bullets(s, [
        "Profile 是可复用的编辑政策：定义什么内容属于该领域、如何评分、输出什么结构。",
        "运行产物保留 raw / scored / filtered / enriched 各阶段，可复查、可重放。",
        "与聊天 AI 的差别不是“知道更多”，而是“每次运行都可解释、可比较”。",
    ], M, 3.28, 12.0, 2.3, 16.5, TEXT, 6)
    add_chip(s, "研究问题： Horizon 的覆盖与可验证性，和网页 AI 相比处于什么位置？", M, 5.62, 10.6, ACCENT)
    add_text(s, "固定 7 天窗口  ·  固定提示词  ·  固定信源  ·  多次重复", M, 6.15, 12.0, 0.35, 14, MUTED)
    add_notes(s, "强调流水线：Horizon 不是一次问答，而是可复用的处理链。")

    # 4. Design
    s = base_slide(prs, "实验设计：冻结处理条件", "方法", 4, total)
    add_card(s, "Horizon（H1）", [
        "8 个 AI 信源，单一领域",
        "7 天窗口，3 次独立运行",
        "每次 10 条入选，8 条 ai-news + 2 条 ai-tools",
        "语言对齐：对同一批入选条目补中文 enrichment",
    ], M, 1.52, 5.85, 2.72, ACCENT)
    add_card(s, "网页产品基线", [
        "ChatGPT / Gemini / DeepSeek / Qwen",
        "各 3 次新会话，搜索开启",
        "免费账号，模型多为 auto",
        "Kimi 未采集：网页排队不可用",
    ], M + 6.05, 1.52, 5.85, 2.72, ACCENT_2)
    add_text(s, "统一提示词", M, 4.55, 12.0, 0.30, 15, ACCENT, bold=True)
    add_text(s, "“列出过去 7 天 AI 领域最重要的 10 条新闻；每条给出标题、日期、2–3 句摘要、原始来源链接；无法验证的内容标注。”", M, 4.90, 12.0, 0.70, 17, TEXT)
    add_bullets(s, [
        "窗口：2026-12-03 17:58 — 2026-12-10 17:58（Asia/Shanghai）。",
        "注意：这是“产品级对比”，不是同源对比；网页产品可以搜索开放网络，Horizon 只读取配置的 8 个源。",
    ], M, 5.80, 12.0, 0.95, 13.5, MUTED, 4)
    add_notes(s, "说明可比性边界：冻结信源是 treatment，不能看到 ChatGPT 结果后再扩源。")

    # 5. Sources
    s = base_slide(prs, "信源审计：8/8 可达，103 条进入评分", "Horizon 侧结果", 5, total)
    data = [
        ["信源", "角色", "窗口条目", "入选均值"],
        ["量子位 QbitAI", "中文 AI 新闻", "20", "2.67"],
        ["Simon Willison", "独立技术博客", "26", "2.00"],
        ["The Verge AI", "消费/行业", "10", "1.67"],
        ["Google AI Blog", "一手实验室", "8", "1.33"],
        ["MIT Technology Review AI", "分析", "7", "1.00"],
        ["TechCrunch AI", "行业媒体", "20", "1.00"],
        ["OpenAI News", "一手实验室", "11", "0.33"],
        ["Google DeepMind", "一手研究", "1", "0.00"],
    ]
    add_table(s, data, M, 1.45, 7.55, [2.25, 2.05, 1.45, 1.25], 13.2, 0.40)
    add_metric(s, "8/8", "信源可达", 8.45, 1.48, 2.15, ACCENT)
    add_metric(s, "103", "抓取条目", 10.85, 1.48, 1.95, ACCENT)
    add_metric(s, "0", "per-feed 失败", 8.45, 2.92, 2.15, ACCENT_2)
    add_metric(s, "6–7", "来源域名/次", 10.85, 2.92, 1.95, ACCENT_2)
    add_text(s, "信源结构：一手实验室 + 行业媒体 + 独立分析 + 中文来源 + 技术博客。", M, 5.30, 12.0, 0.32, 14, TEXT)
    add_text(s, "未加入 Hugging Face 等高产源：932 条 entry 会淹没 10 条周报，且当前 RSS 没有 per-feed 上限。", M, 5.72, 12.0, 0.62, 12.5, MUTED)
    add_notes(s, "注意 DeepMind 只有 1 条、入选 0；可达不等于高贡献。")

    # 6. Quota and stability
    s = base_slide(prs, "配额与稳定性：入选结构稳定，条目选择有波动", "Horizon 侧结果", 6, total)
    add_metric(s, "103 → 10", "抓取 → 入选", M, 1.55, 2.75, ACCENT)
    add_metric(s, "8 + 2", "ai-news + ai-tools", M + 3.05, 1.55, 2.75, ACCENT_2)
    add_metric(s, "0.33", "三次 Jaccard", M + 6.10, 1.55, 2.75, ACCENT)
    add_metric(s, "19–21", "配额移除/次", M + 9.15, 1.55, 2.75, ACCENT_2)
    add_bullets(s, [
        "三次运行都选出 10 条，类别结构固定为 8 + 2；来源域名 6–7 个。",
        "5 条在三次运行中共同出现，15 条为并集；topic dedup 每次移除 2–4 条。",
        "最早的 pilot 用合并配额，10 条中 6–7 条来自 Simon Willison；拆分为 ai-news/ai-tools 后来源明显分散。",
    ], M, 3.35, 12.0, 1.35, 16, TEXT, 6)
    add_card(s, "审计含义", [
        "配额能控制“单源挤压”，但不能创造信源没有的内容。",
        "稳定性指标应同时看入选数量与条目重叠，不能只看平均分。",
    ], M, 4.95, 12.0, 1.45, WARM)
    add_notes(s, "这个 pilot 的对照很有价值：同一模型、同一窗口，只改配额，来源结构完全不同。")

    # 7. Web baselines
    s = base_slide(prs, "网页产品基线：同题、同窗口、不同检索面", "对照数据", 7, total)
    data = [
        ["产品", "运行", "模型记录", "地区", "备注"],
        ["ChatGPT", "3", "auto", "USA", "r3 无渲染 URL"],
        ["Gemini", "3", "auto", "USA", "r1 仅 8 条"],
        ["DeepSeek", "3", "deepseek-4.1-flash（深度思考）", "China", "中文/政策/产业偏多"],
        ["Qwen", "3", "auto（思考研究）", "China", "多数条目无链接"],
        ["Kimi", "—", "—", "—", "网页排队，未采集"],
    ]
    add_table(s, data, M, 1.46, 12.0, [1.65, 1.05, 4.05, 1.15, 4.1], 14.2, 0.50)
    add_text(s, "同题输出的条目数：ChatGPT 30、DeepSeek 30、Gemini 28、Qwen 30。", M, 4.85, 12.0, 0.32, 15, TEXT)
    add_text(s, "“auto”不是同一模型：网页端不暴露确切版本，搜索状态也可能随会话变化。", M, 5.28, 12.0, 0.32, 13, MUTED)
    add_chip(s, "产品级对比：信源面、排序策略、引用习惯共同构成“编辑口味”", M, 5.85, 10.8, ACCENT)
    add_notes(s, "Kimi 的缺失要明确写进限制，不要把没采集当成 0 分。")

    # 8. Citation audit
    s = base_slide(prs, "引用审计：能打开，不等于能证明", "对照数据", 8, total)
    add_chart(
        s, XL_CHART_TYPE.COLUMN_STACKED,
        ["ChatGPT", "DeepSeek", "Gemini", "Qwen", "Horizon"],
        [("具体链接", [20, 8, 28, 1, 30]), ("泛链接", [0, 20, 0, 0, 0]), ("无链接", [10, 2, 0, 29, 0])],
        0.55, 1.42, 7.65, 4.55, [ACCENT, ACCENT_3, RGBColor(0xD8, 0xD8, 0xD8)], "0", True, stacked=True,
    )
    add_bullets(s, [
        "Qwen：29/30 无链接；DeepSeek：20/30 是首页/转载页。",
        "ChatGPT：r3 完全没有 URL；r1/r2 的链接较具体。",
        "Gemini：28/28 具体链接；但来源偏向政策/法律。",
        "HTTP 200：ChatGPT 16/30、DeepSeek 22/30、Gemini 21/28、Qwen 1/30。",
    ], 8.45, 1.48, 4.25, 2.55, 13.5, TEXT, 6)
    add_text(s, "Link OK ≠ evidence：DeepSeek 22 条可打开，但只有 8 条具体、样本中 0 条 factual=yes。", 8.45, 4.30, 4.25, 1.10, 13, WARM, bold=True)
    add_text(s, "注：403/超时记为 blocked/unreachable，不直接判为死链。", 8.45, 5.55, 4.25, 0.45, 10.5, MUTED)
    add_notes(s, "这张图是全场最关键的证据质量图。")

    # 9. Coverage vs evidence
    s = base_slide(prs, "覆盖与证据精度：两条曲线并不同步", "核心指标", 9, total)
    add_chart(
        s, XL_CHART_TYPE.COLUMN_CLUSTERED,
        ["ChatGPT", "DeepSeek", "Gemini", "Qwen", "Horizon"],
        [("共识覆盖", [64.3, 85.7, 50.0, 78.6, 28.6]), ("证据精度", [66.7, 26.7, 100.0, 3.3, 100.0])],
        0.55, 1.42, 8.0, 4.55, [ACCENT_2, ACCENT], '0.0"%"', True, max_scale=100,
    )
    add_text(s, "共识覆盖", 8.55, 1.45, 4.05, 0.30, 15, ACCENT_2, bold=True)
    add_text(s, "覆盖了 14 个跨产品共识事件中的几个。", 8.55, 1.80, 4.05, 0.48, 12.5, MUTED)
    add_text(s, "证据精度", 8.55, 2.42, 4.05, 0.30, 15, ACCENT, bold=True)
    add_text(s, "有具体主链接且日期在窗口内的条目比例。", 8.55, 2.77, 4.05, 0.55, 12.5, MUTED)
    add_text(s, "解读", 8.55, 3.55, 4.05, 0.30, 15, WARM, bold=True)
    add_bullets(s, [
        "DeepSeek/Qwen：覆盖广，证据弱。",
        "Gemini/Horizon：证据强，覆盖窄。",
        "ChatGPT：位于中间。",
    ], 8.55, 3.90, 4.05, 1.55, 14, TEXT, 5)
    add_text(s, "注：共识事件为关键词辅助聚类，最终需人工编码确认。", M, 6.30, 12.0, 0.28, 10.5, MUTED)
    add_notes(s, "核心 tradeoff 图：覆盖和证据不是同一维度。")

    # 10. Factual coding
    s = base_slide(prs, "事实编码：unknown 是结果，不是噪声", "20 条 pilot", 10, total)
    add_chart(
        s, XL_CHART_TYPE.COLUMN_STACKED,
        ["ChatGPT", "Gemini", "DeepSeek", "Qwen"],
        [("yes", [3, 5, 0, 0]), ("partial", [0, 0, 2, 0]), ("no", [0, 0, 2, 0]), ("unknown", [2, 0, 1, 5])],
        0.55, 1.42, 7.8, 3.55, [ACCENT, ACCENT_2, WARM, RGBColor(0xD8, 0xD8, 0xD8)], "0", True, stacked=True,
    )
    add_text(s, "每产品 5 条，单编码；unknown 不是 false。", M, 5.15, 7.8, 0.30, 12, MUTED)
    stats = [("8", "yes"), ("2", "partial"), ("2", "no"), ("8", "unknown")]
    stat_colors = [ACCENT, ACCENT_2, WARM, RGBColor(0x9A, 0xA5, 0xAD)]
    for i, (number, label) in enumerate(stats):
        add_small_stat(s, number, label, 0.55 + i * 1.95, 5.58, 1.80, stat_colors[i])
    add_bullets(s, [
        "Gemini 5/5 yes；ChatGPT 3/5 yes，2 unknown 均来自无 URL 的 r3。",
        "DeepSeek 0 yes，2 partial，2 no；两条 no 的 notes 为空，报告只写“coder judged no”。",
        "Qwen 5/5 unknown：全部无链接，无法从回答本身核验。",
    ], 8.55, 1.50, 4.15, 3.25, 13.5, TEXT, 6)
    add_text(s, "解释边界", 8.55, 4.88, 4.15, 0.30, 14, WARM, bold=True)
    add_text(s, "5 条/产品不是产品级随机样本；没有双编码与 kappa。", 8.55, 5.22, 4.15, 0.75, 12.5, MUTED)
    add_notes(s, "不要用 Qwen 0% 说它全是假新闻；这是不可审计。")

    # 11. Unique events
    s = base_slide(prs, "共识很小，长尾很长", "事件结构", 11, total)
    add_chart(
        s, XL_CHART_TYPE.COLUMN_CLUSTERED,
        ["ChatGPT", "DeepSeek", "Gemini", "Qwen", "Horizon"],
        [("独有事件", [13, 10, 14, 10, 9])],
        0.55, 1.42, 7.55, 4.35, [ACCENT_2], "0", False,
    )
    add_text(s, "61 个事件簇：14 个共识 + 47 个独有/长尾。", 8.35, 1.48, 4.35, 0.55, 17, TEXT, bold=True)
    add_bullets(s, [
        "ChatGPT：Fujitsu、Ai2、OpenAI 漏洞响应。",
        "DeepSeek：Samsung/Modexus、Xiaomi MiMiMo、Nvidia RTX。",
        "Gemini：DOJ、英国网络安全、Black Forest。",
        "Qwen：信通院、中央经济工作会议、Midjourney。",
        "Horizon：Datasette、Earshot、AI 2027、EvoRepair。",
    ], 8.35, 2.18, 4.35, 2.60, 12.5, TEXT, 5)
    add_text(s, "结论：没有一份“真实 top 10”；不同产品的检索面与编辑政策构造了不同的“本周”。", 8.35, 5.05, 4.35, 1.05, 13, WARM, bold=True)
    add_text(s, "注：事件簇为关键词辅助，unique 数为近似值。", 0.65, 6.15, 12.0, 0.25, 10.5, MUTED)
    add_notes(s, "长尾图说明：产品差异不是少量条目差异，而是信息面差异。")

    # 12. Positioning scatter
    s = base_slide(prs, "定位：覆盖与可审计性的取舍", "综合判断", 12, total)
    # plot area
    px, py, pw, ph = 1.55, 1.55, 10.6, 4.55
    # axes
    axis_h = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(px), Inches(py + ph), Inches(pw), Inches(0.025))
    axis_h.fill.solid(); axis_h.fill.fore_color.rgb = LINE; axis_h.line.fill.background()
    axis_v = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(px), Inches(py), Inches(0.025), Inches(ph))
    axis_v.fill.solid(); axis_v.fill.fore_color.rgb = LINE; axis_v.line.fill.background()
    add_text(s, "共识覆盖 →", px + pw - 1.35, py + ph + 0.12, 1.35, 0.25, 11, MUTED, align=PP_ALIGN.RIGHT)
    add_text(s, "证据精度 ↑", px - 0.10, py - 0.28, 2.0, 0.25, 11, MUTED)
    # quadrant labels
    add_text(s, "可审计 / 覆盖窄", px + 0.25, py + 0.18, 3.4, 0.28, 12, ACCENT, bold=True)
    add_text(s, "覆盖广 / 验证难", px + pw - 3.65, py + ph - 0.48, 3.4, 0.28, 12, WARM, bold=True, align=PP_ALIGN.RIGHT)
    add_text(s, "理想区：本样本为空", px + pw * 0.70, py + 0.26, 3.2, 0.24, 10.5, RGBColor(0x9A, 0xA5, 0xAD))
    add_text(s, "低覆盖 / 低可审计：本样本为空", px + 0.22, py + ph - 0.72, 4.2, 0.24, 10.5, RGBColor(0x9A, 0xA5, 0xAD))
    points = [
        ("Horizon", 28.6, 100, ACCENT, 0.0, -0.38),
        ("Gemini", 50.0, 100, ACCENT_2, 0.0, -0.38),
        ("ChatGPT", 64.3, 66.7, MUTED, 0.22, 0.04),
        ("DeepSeek", 85.7, 26.7, WARM, -0.55, 0.10),
        ("Qwen", 78.6, 3.3, RGBColor(0xC0, 0x7A, 0x6A), -0.45, 0.10),
    ]
    for name, cx, cy, color, dx, dy in points:
        x = px + pw * cx / 100.0
        y = py + ph * (1 - cy / 100.0)
        dot = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x - 0.075), Inches(y - 0.075), Inches(0.15), Inches(0.15))
        dot.fill.solid(); dot.fill.fore_color.rgb = color; dot.line.fill.background()
        add_text(s, name, x + dx, y + dy - 0.10, 1.15, 0.26, 11.5, color, bold=True)
    add_text(s, "位置按表格数值映射；仅作概念定位，不是统计模型。", M, 6.35, 12.0, 0.25, 10.5, MUTED)
    add_notes(s, "这张图可以替代长表格：左上可审计但窄，右下覆盖广但难验证。")

    # 13. Value and limits
    s = base_slide(prs, "Horizon 的价值与边界", "讨论", 13, total)
    add_card(s, "价值", [
        "信源与 Profile 可配置；不是一次性提示词。",
        "去重、配额、跨源合并可解释。",
        "运行产物可复查、可重放、可比较。",
        "定时运行、Markdown、Webhook/MCP 可接投递与 agent。",
    ], M, 1.55, 5.85, 3.55, ACCENT)
    add_card(s, "边界", [
        "覆盖受 8 个固定信源限制；漏掉 Qwen4、MiniMax、Fujitsu、Ai2。",
        "引用质量不自动等于事实质量；需人工/规则核验。",
        "没有开放网络发现层；不是 ChatGPT 的替代品。",
        "AI 评分与模型版本带来非确定性。",
    ], M + 6.05, 1.55, 5.85, 3.55, WARM)
    add_text(s, "下一步技术方向：扩源、可观测性、引用核验。", M, 5.52, 12.0, 0.35, 17, ACCENT, bold=True)
    add_text(s, "把“信源贡献/链接质量/事实核验”变成运行产物的一部分，而不是汇报时再手工统计。", M, 5.96, 12.0, 0.55, 14, MUTED)
    add_notes(s, "适当推广：Horizon 适合持续监测，不适合单次问答。")

    # 14. Future work
    s = base_slide(prs, "后续工作：从课程实验到上游贡献", "课程与社区", 14, total)
    add_card(s, "已完成", [
        "Issue #280：Reddit 无凭据回退链不完整。",
        "PR #279：修复 issue 模板未闭合注释。",
        "审计脚本：source audit / run report / link audit。",
    ], M, 1.55, 3.85, 2.75, ACCENT)
    add_card(s, "进行中", [
        "PR #281：RSS 429 重试 + top/controversial 时间参数。",
        "审查结论：仍缺 user fallback 与 HTML/评论 429。",
        "与核心开发者沟通剩余范围。",
    ], M + 4.10, 1.55, 3.85, 2.75, ACCENT_2)
    add_card(s, "下一步", [
        "补 user fallback / HTML 429 后提交上游 PR。",
        "扩源实验（H2）与可观测性 PR。",
        "Reddit OAuth 作为可选后端，不作为阻塞项。",
    ], M + 8.20, 1.55, 3.85, 2.75, WARM)
    add_text(s, "课程交付：实验、报告、PPT；社区交付：issue / PR / review，按维护者反馈迭代。", M, 4.85, 12.0, 0.40, 14, MUTED)
    add_notes(s, "区分课程交付与社区交付；不要声称未合并的 PR 已贡献。")

    # 15. Crawler contributions
    s = base_slide(prs, "爬虫方向的技术贡献尝试", "开源社区参与", 15, total)
    add_card(s, "Telegram 公开群组", [
        "调研 t.me/s 只覆盖频道、不覆盖 supergroup。",
        "设计 MTProto + Telethon 方案：session、限流、只读。",
        "与核心开发者讨论：账号/合规复杂，暂时搁置。",
    ], M, 1.55, 3.85, 3.0, ACCENT)
    add_card(s, "Reddit", [
        "审计 HTML/JSON/RSS 回退链；定位 429/403/链接缺失。",
        "Issue #280；PR #281 仅部分修复。",
        "OAuth 受 Reddit app 审批/网络限制，暂不作为主路径。",
    ], M + 4.10, 1.55, 3.85, 3.0, ACCENT_2)
    add_card(s, "脚本与模板", [
        "修复 bug report 模板注释（PR #279）。",
        "编写 source/run/link 审计脚本。",
        "参与 issue/PR 审查与复现。",
    ], M + 8.20, 1.55, 3.85, 3.0, WARM)
    add_text(s, "定位：参与社区技术讨论与可复现实验；不把未合并工作包装成已合并贡献。", M, 5.25, 12.0, 0.55, 14, MUTED)
    add_notes(s, "简单带过，体现参与度即可；重点仍在主实验。")

    # 16. Conclusion
    s = base_slide(prs, "结论：从一次回答，到一条可重复的流水线", "总结", 16, total)
    add_text(s, "Horizon 不是“更聪明的 ChatGPT”，而是把新闻收集做成可配置、可复现、可审计的基础设施。", M, 1.55, 12.0, 0.85, 24, TEXT, bold=True)
    add_card(s, "可配置", ["信源、Profile、阈值、配额、投递"], M, 2.78, 2.85, 1.55, ACCENT)
    add_card(s, "可复现", ["raw / scored / filtered / enriched artifacts"], M + 3.05, 2.78, 2.85, 1.55, ACCENT_2)
    add_card(s, "可审计", ["来源、评分、去重、链接、运行元数据"], M + 6.10, 2.78, 2.85, 1.55, ACCENT)
    add_card(s, "可投递", ["定时运行、Markdown、Webhook、MCP / agent"], M + 9.15, 2.78, 2.85, 1.55, ACCENT_2)
    add_text(s, "适用场景：需要持续跟踪一组信源、保留证据链、按固定节奏产出摘要的个人或团队。", M, 4.78, 12.0, 0.50, 15, MUTED)
    add_text(s, "局限同样明确：覆盖由信源决定；开放网络发现与引用核验仍需补强。", M, 5.35, 12.0, 0.45, 14, WARM)
    add_text(s, "数据与脚本：experiments/ai-weekly/  ·  audit.md / link_audit.csv / coding_sheet_prefilled.csv", M, 6.18, 12.0, 0.25, 10.5, MUTED)
    add_notes(s, "收束：承认边界，但明确产品价值。")

    # 17. Thanks
    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.background.fill.solid(); s.background.fill.fore_color.rgb = BG
    bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, 0.16, SH)
    bar.fill.solid(); bar.fill.fore_color.rgb = ACCENT_2; bar.line.fill.background()
    add_text(s, "谢谢", M, 2.05, 6.0, 0.9, 44, TEXT, bold=True)
    add_text(s, "欢迎讨论与指正", M, 3.02, 8.0, 0.45, 20, MUTED)
    add_text(s, "开源软件技术与实践  ·  Horizon 项目技术审查", M, 5.35, 10.0, 0.35, 13, MUTED)
    add_text(s, "陈瑞涵  ·  邬天行  ·  闫浩扬  ·  康文杰  ·  2026/12/11", M, 5.78, 11.0, 0.35, 13, MUTED)
    add_notes(s, "结束页保持简洁。")

    prs.core_properties.title = "Horizon 项目技术审查"
    prs.core_properties.author = "陈瑞涵"
    prs.core_properties.subject = "开源软件技术与实践课程汇报"
    prs.save(OUT)
    return OUT


if __name__ == "__main__":
    path = build()
    print(path)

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

# Typography scale: keep the deck to a small number of sizes.
FS_TITLE = 30
FS_LEAD = 26
FS_BODY = 20
FS_BODY_SM = 18
FS_CAPTION = 13.5
FS_SMALL = 12.5
FS_TABLE = 14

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
    font_run(run, 12, True, color)


def add_footer(slide, page: int, total: int) -> None:
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(M), Inches(7.08), Inches(SW - 2 * M), Inches(0.01))
    line.fill.solid()
    line.fill.fore_color.rgb = LINE
    line.line.fill.background()
    add_text(slide, "Horizon 项目技术审查  ·  2026/12/11", M, 7.14, 8, 0.22, 10.5, MUTED)
    add_text(slide, f"{page:02d} / {total:02d}", SW - M - 1.0, 7.14, 1.0, 0.22, 10.5, MUTED, align=PP_ALIGN.RIGHT)


def base_slide(prs: Presentation, title: str, eyebrow: str, page: int, total: int):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = BG
    # Thin top accent, deliberately light.
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, SW, 0.075)
    bar.fill.solid()
    bar.fill.fore_color.rgb = ACCENT_2
    bar.line.fill.background()
    add_text(slide, eyebrow, M, 0.26, SW - 2 * M, 0.26, 11.5, ACCENT, bold=True)
    add_text(slide, title, M, 0.50, SW - 2 * M, 0.66, FS_TITLE, TEXT, bold=True)
    accent = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(M), Inches(1.18), Inches(1.05), Inches(0.035))
    accent.fill.solid()
    accent.fill.fore_color.rgb = ACCENT
    accent.line.fill.background()
    add_footer(slide, page, total)
    return slide


def add_table(slide, data: list[list[str]], left: float, top: float, width: float, col_widths: list[float], font_size: float = 13.5, row_height: float = 0.42, header: bool = True, left_cols: set[int] | None = None):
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
            p.alignment = PP_ALIGN.LEFT if c in (left_cols if left_cols is not None else {0}) else PP_ALIGN.CENTER
            run = p.add_run()
            run.text = str(data[r][c])
            font_run(run, font_size, bold=(header and r == 0), color=TEXT if r else ACCENT)


def add_chart(slide, chart_type, categories, series, left, top, width, height, colors, number_format="0.0", legend=True, max_scale=None, stacked=False, x_title=None, y_title=None):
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
    chart.font.size = Pt(13)
    chart.font.color.rgb = TEXT
    if legend:
        chart.has_legend = True
        chart.legend.position = XL_LEGEND_POSITION.BOTTOM
        chart.legend.include_in_layout = False
        chart.legend.font.size = Pt(12.5)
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
    labels.font.size = Pt(12.5)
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
    chart.value_axis.tick_labels.font.size = Pt(12)
    chart.value_axis.tick_labels.font.name = FONT
    chart.value_axis.tick_labels.font.color.rgb = MUTED
    if max_scale is not None:
        chart.value_axis.maximum_scale = max_scale
        chart.value_axis.minimum_scale = 0
        chart.value_axis.major_unit = max_scale / 5
    chart.category_axis.tick_labels.font.size = Pt(12.5)
    chart.category_axis.tick_labels.font.name = FONT
    chart.category_axis.tick_labels.font.color.rgb = TEXT
    chart.category_axis.format.line.color.rgb = LINE
    if y_title:
        chart.value_axis.has_title = True
        chart.value_axis.axis_title.text_frame.text = y_title
        for paragraph in chart.value_axis.axis_title.text_frame.paragraphs:
            for run in paragraph.runs:
                font_run(run, 12.5, False, MUTED)
    if x_title:
        chart.category_axis.has_title = True
        chart.category_axis.axis_title.text_frame.text = x_title
        for paragraph in chart.category_axis.axis_title.text_frame.paragraphs:
            for run in paragraph.runs:
                font_run(run, 12.5, False, MUTED)
    return chart


def add_metric(slide, number: str, label: str, left: float, top: float, width: float, color: RGBColor = ACCENT):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(1.28))
    shape.fill.solid()
    shape.fill.fore_color.rgb = CARD_2
    shape.line.color.rgb = LINE
    shape.adjustments[0] = 0.08
    add_text(slide, number, left + 0.18, top + 0.08, width - 0.36, 0.64, 32, color, bold=True)
    add_text(slide, label, left + 0.18, top + 0.78, width - 0.36, 0.30, 13, MUTED)


def add_small_stat(slide, number: str, label: str, left: float, top: float, width: float, color: RGBColor) -> None:
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(0.78))
    shape.fill.solid()
    shape.fill.fore_color.rgb = CARD_2
    shape.line.color.rgb = LINE
    shape.adjustments[0] = 0.10
    add_text(slide, number, left + 0.10, top + 0.03, width - 0.20, 0.36, 20, color, bold=True)
    add_text(slide, label, left + 0.10, top + 0.43, width - 0.20, 0.22, 10.5, MUTED)


def add_card(slide, title: str, body: list[str], left: float, top: float, width: float, height: float, accent: RGBColor = ACCENT):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    shape.fill.solid()
    shape.fill.fore_color.rgb = CARD_2
    shape.line.color.rgb = LINE
    shape.adjustments[0] = 0.04
    add_text(slide, title, left + 0.22, top + 0.14, width - 0.44, 0.38, 18, accent, bold=True)
    add_bullets(slide, body, left + 0.22, top + 0.66, width - 0.44, height - 0.80, 15.5, TEXT, 6, "·  ")


def add_paragraph_block(
    slide,
    items: list[tuple[str, str]],
    left: float,
    top: float,
    width: float,
    height: float,
    size: float = 17,
    lead_color: RGBColor = ACCENT,
) -> None:
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, (lead, body) in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(11)
        p.line_spacing = 1.18
        if lead:
            r = p.add_run()
            r.text = lead
            font_run(r, size, True, lead_color)
        r = p.add_run()
        r.text = body
        font_run(r, size, False, TEXT)


def add_caption(slide, text: str, left: float, top: float, width: float, align=PP_ALIGN.CENTER, color: RGBColor = ACCENT) -> None:
    add_text(slide, text, left, top, width, 0.26, FS_CAPTION, color, bold=True, align=align)


def add_notes(slide, text: str) -> None:
    slide.notes_slide.notes_text_frame.text = text


def build() -> Path:
    prs = Presentation()
    prs.slide_width = Inches(SW)
    prs.slide_height = Inches(SH)
    total = 16

    # 1. Cover
    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = BG
    block = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, 0.16, SH)
    block.fill.solid()
    block.fill.fore_color.rgb = ACCENT_2
    block.line.fill.background()
    add_text(s, "开源软件技术与实践", M, 0.78, 11.8, 0.32, 14, ACCENT, bold=True)
    add_text(s, "Horizon 项目技术审查", M, 1.20, 11.8, 0.95, 40, TEXT, bold=True)
    add_text(s, "多源新闻聚合流水线的可复现性与多模型对比", M, 2.18, 11.8, 0.48, 22, MUTED)
    line = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(M), Inches(2.95), Inches(2.0), Inches(0.05))
    line.fill.solid()
    line.fill.fore_color.rgb = ACCENT
    line.line.fill.background()
    add_text(s, "汇报人：陈瑞涵", M, 4.88, 6.0, 0.34, 17, TEXT, bold=True)
    add_text(s, "（贡献型小组）组员：邬天行、闫浩扬、陈瑞涵、康文杰", M, 5.34, 11.6, 0.34, 16, TEXT)
    add_text(s, "日期：2026/12/11", M, 5.80, 6.0, 0.34, 16, TEXT)
    add_chip(s, "独立技术审查 · 非官方评测", SW - M - 2.55, 5.78, 2.55, ACCENT)
    add_notes(s, "开场：说明这是一次独立审查实验，不是官方评测；重点是回答 Horizon 与网页 AI 的关系。")

    # 2. Motivation
    s = base_slide(prs, "为什么审查 Horizon？", "问题与动机", 2, total)
    add_text(
        s,
        "Horizon 是一个受到不少关注的开源新闻聚合项目。它从多个信源抓取内容，按领域配置评分和筛选，再生成每日或每周摘要。",
        M, 1.52, 12.0, 1.00, 21,
    )
    add_text(
        s,
        "但一个自然的问题是：当网页版 AI 也能搜索并总结新闻时，Horizon 的价值到底在哪里？",
        M, 2.82, 12.0, 0.72, 26, TEXT, bold=True,
    )
    add_text(
        s,
        "是覆盖更全面，来源更可核验，还是过程更可控？",
        M, 3.86, 12.0, 0.58, 26, ACCENT, bold=True,
    )
    add_text(
        s,
        "为了回答这个问题，我们在同一周、用同一个提示词，比较 Horizon 与几个网页产品给出的结果，并逐条检查这些结果能否回到具体来源。",
        M, 4.78, 12.0, 0.78, 19,
    )
    add_chip(s, "同一周  ·  同一提示词  ·  不同产品", M, 5.92, 5.35, ACCENT)
    add_text(
        s,
        "先不急着看结论，先看同一周里，不同产品会把哪些事当成“重要新闻”。",
        M, 6.50, 12.0, 0.40, 17, MUTED,
    )
    add_notes(s, "导入页只提出问题，不提前抛出后续指标和数据，让听众先进入问题。")

    # 3. Pipeline
    s = base_slide(prs, "Horizon 的处理流程", "项目机制", 3, total)
    stages = [
        ("信源", "RSS、GitHub\nReddit 等"),
        ("抓取", "统一格式\n按时间过滤"),
        ("评分", "按领域配置\n判断重要性"),
        ("筛选", "去重\n按类别配额"),
        ("摘要", "生成 Markdown\n报告"),
    ]
    x = M
    for i, (head, sub) in enumerate(stages):
        w = 2.18
        shape = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(1.62), Inches(w), Inches(1.26))
        shape.fill.solid()
        shape.fill.fore_color.rgb = CARD if i % 2 == 0 else CARD_2
        shape.line.color.rgb = LINE
        shape.adjustments[0] = 0.08
        add_text(s, head, x + 0.16, 1.75, w - 0.32, 0.32, 18, ACCENT, bold=True)
        add_text(s, sub, x + 0.16, 2.13, w - 0.32, 0.62, 13, MUTED)
        if i < len(stages) - 1:
            add_text(s, "→", x + w + 0.02, 1.95, 0.20, 0.35, 18, ACCENT_2, bold=True, align=PP_ALIGN.CENTER)
        x += w + 0.24
    add_bullets(s, [
        "不同来源先被整理成同一种内容格式，再由领域配置决定什么内容值得留下。",
        "筛选时会去掉重复事件，并按类别控制条数，避免某个高产来源占满整份报告。",
        "每次运行都会保留抓取、评分、筛选和摘要记录，方便事后复查。",
    ], M, 3.48, 12.0, 2.0, 19, TEXT, 8)
    add_text(
        s,
        "从信源到摘要，每一步都可以回看。",
        M, 6.02, 12.0, 0.35, 16, MUTED,
    )
    add_notes(s, "这里只讲处理流程，不展开具体实现细节。")

    # 4. Design
    s = base_slide(prs, "实验设计与数据采集", "方法", 4, total)
    add_card(s, "Horizon", [
        "8 个 AI 信源，单一领域",
        "同一 7 天窗口，连续运行 3 次",
        "每次 10 条：8 条新闻 + 2 条工具",
        "对同一批入选条目补充中文摘要和背景",
    ], M, 1.52, 5.85, 2.98, ACCENT)
    add_card(s, "网页产品", [
        "ChatGPT、Gemini、DeepSeek、Qwen",
        "各 3 次新会话，搜索开启",
        "免费账号，模型多为自动选择",
        "同一提示词、同一时间窗口",
    ], M + 6.05, 1.52, 5.85, 2.98, ACCENT_2)
    add_text(s, "统一提示词", M, 4.72, 12.0, 0.32, 16, ACCENT, bold=True)
    add_text(s, "“列出过去 7 天 AI 领域最重要的 10 条新闻；每条给出标题、日期、2–3 句摘要、原始来源链接；无法验证的内容标注。”", M, 5.05, 12.0, 0.75, 19, TEXT)
    add_bullets(s, [
        "时间窗口：2026-12-03 17:58 至 2026-12-10 17:58（Asia/Shanghai）。",
        "Horizon 只读取配置的 8 个源；网页产品可以搜索开放网络。因此这是一次产品级对比，不是同源对比。",
    ], M, 5.95, 12.0, 0.95, 15.5, MUTED, 4)
    add_notes(s, "说明冻结信源和窗口，以及 Horizon 与网页产品的检索范围差异。")

    # 5. Horizon results (merged)
    s = base_slide(prs, "Horizon 三次运行与来源分布", "Horizon 侧结果", 5, total)
    data = [
        ["信源", "类型", "抓取条目", "平均入选"],
        ["量子位 QbitAI", "中文 AI 新闻", "20", "2.67"],
        ["Simon Willison", "独立技术博客", "26", "2.00"],
        ["The Verge AI", "消费与行业", "10", "1.67"],
        ["Google AI Blog", "一手实验室", "8", "1.33"],
        ["MIT Tech Review AI", "分析", "7", "1.00"],
        ["TechCrunch AI", "行业媒体", "20", "1.00"],
        ["OpenAI News", "一手实验室", "11", "0.33"],
        ["Google DeepMind", "一手研究", "1", "0.00"],
    ]
    add_caption(s, "表 1  Horizon 各信源的抓取条目与平均入选条数", M, 1.25, 12.0, align=PP_ALIGN.LEFT, color=MUTED)
    add_table(s, data, M, 1.54, 7.05, [2.35, 2.00, 1.45, 1.25], 14, 0.415, left_cols={0, 1})
    add_metric(s, "8", "个信源，全部可访问", 8.45, 1.48, 2.15, ACCENT)
    add_metric(s, "103", "条内容进入筛选", 10.75, 1.48, 1.95, ACCENT)
    add_metric(s, "3", "次运行，每次 10 条", 8.45, 2.92, 2.15, ACCENT_2)
    add_metric(s, "6–7", "个来源 / 次", 10.75, 2.92, 1.95, ACCENT_2)
    add_text(
        s,
        "对 8 个 AI 信源连续运行三次，每次都得到一份 10 条摘要。把三份报告放在一起看：信源都能访问，共抓取 103 条内容；每次入选 10 条，来自 6–7 个不同来源。三次中有 5 条共同入选、15 条为并集，说明固定信源下结果比较稳定，但具体条目仍会变化。",
        M, 5.40, 12.0, 1.05, 18,
    )
    add_text(
        s,
        "量子位和 Simon Willison 贡献最多；OpenAI 和 Google DeepMind 抓取量少，入选也少。",
        M, 6.55, 12.0, 0.30, 13, MUTED,
    )
    add_notes(s, "把原来的信源页和配额页合并，只讲拿到报告后看了什么，不展开实现细节。")

    # 6. Web collection
    s = base_slide(prs, "网页产品的采集情况", "对照数据", 6, total)
    data = [
        ["产品", "会话数", "模型记录", "地区", "采集情况"],
        ["ChatGPT", "3", "auto", "USA", "三次都给出 10 条；前两次链接较完整，第三次没有显示链接。"],
        ["Gemini", "3", "auto", "USA", "第一次只返回 8 条并说明可验证数量有限；后两次各 10 条；政策与法律类偏多。"],
        ["DeepSeek", "3", "deepseek-4.1-flash（深度思考）", "China", "三次都给出 10 条；中国模型、政策和产业新闻偏多；部分链接只到首页或转载页。"],
        ["Qwen", "3", "auto（思考研究）", "China", "三次都给出 10 条；绝大多数条目没有可点击来源；内容偏国内政策、模型和评测。"],
    ]
    add_caption(s, "表 2  四个网页产品的会话数、模型记录与采集情况", M, 1.25, 12.0, align=PP_ALIGN.LEFT, color=MUTED)
    add_table(s, data, M, 1.54, 12.0, [1.55, 0.95, 3.55, 1.05, 4.90], 13.5, 0.80, left_cols={0, 2, 4})
    add_text(s, "四组回答的条目数：ChatGPT、DeepSeek、Qwen 各 30 条，Gemini 28 条（第一次只有 8 条）。", M, 5.67, 12.0, 0.32, 15, TEXT)
    add_text(s, "“auto”不是同一模型：网页端不暴露确切版本，搜索状态也可能随会话变化。", M, 6.07, 12.0, 0.30, 13, MUTED)
    add_text(s, "四个产品都使用同一提示词和同一时间窗口，但检索范围不同。", M, 6.42, 12.0, 0.28, 13, MUTED)
    add_notes(s, "备注覆盖每个产品的全部三次会话，不再混用单轮和整体特征。")

    # 7. Citation links
    s = base_slide(prs, "各产品的引用链接情况", "对照数据", 7, total)
    add_chart(
        s, XL_CHART_TYPE.COLUMN_STACKED,
        ["ChatGPT", "DeepSeek", "Gemini", "Qwen", "Horizon"],
        [("具体文章", [20, 8, 28, 1, 30]), ("首页或栏目", [0, 20, 0, 0, 0]), ("无链接", [10, 2, 0, 29, 0])],
        0.55, 1.50, 7.65, 4.25, [ACCENT, ACCENT_3, RGBColor(0xD8, 0xD8, 0xD8)], "0", True, stacked=True,
        x_title="产品", y_title="条目数（条）",
    )
    add_caption(s, "图 1  各产品主链接指向具体文章、栏目页或无链接的条目数", 0.55, 5.86, 7.65)
    add_text(
        s,
        "先看链接指向哪里。Gemini 和 Horizon 的条目基本都能落到具体文章；ChatGPT 前两次较完整，第三次没有显示链接；DeepSeek 有相当一部分链接只到首页或转载页；Qwen 几乎不给链接。",
        8.45, 1.55, 4.25, 2.30, 15,
    )
    add_text(
        s,
        "自动检查中，ChatGPT 有 16 条、DeepSeek 22 条、Gemini 21 条、Qwen 1 条可以正常打开。但能打开只是第一步：读者还要能顺着链接找到对应文章，才能核对标题、日期和数字。",
        8.45, 4.05, 4.25, 1.75, 15,
    )
    add_text(s, "注：403 或超时只记为“无法自动打开”，不判为死链。", 8.45, 6.30, 4.25, 0.28, 12, MUTED)
    add_notes(s, "用自然语言描述图表，说明链接指向和可核验性的关系。")

    # 8. Coverage vs verifiability
    s = base_slide(prs, "覆盖与可核验比例", "核心指标", 8, total)
    add_chart(
        s, XL_CHART_TYPE.COLUMN_CLUSTERED,
        ["ChatGPT", "DeepSeek", "Gemini", "Qwen", "Horizon"],
        [("共识覆盖率", [64.3, 85.7, 50.0, 78.6, 28.6]), ("可核验比例", [66.7, 26.7, 100.0, 3.3, 100.0])],
        0.55, 1.50, 8.0, 4.25, [ACCENT_2, ACCENT], '0.0"%"', True, max_scale=100,
        x_title="产品", y_title="比例（%）",
    )
    add_caption(s, "图 2  各产品的共识覆盖率与可核验比例", 0.55, 5.86, 8.0)
    add_text(s, "共识覆盖率", 8.55, 1.55, 4.05, 0.32, 16, ACCENT_2, bold=True)
    add_text(s, "在 14 个被多个产品共同提到的事件中，覆盖了几个。", 8.55, 1.92, 4.05, 0.62, 13.5, MUTED)
    add_text(s, "可核验比例", 8.55, 2.72, 4.05, 0.32, 16, ACCENT, bold=True)
    add_text(s, "条目有具体文章链接，并且日期落在统计窗口内。", 8.55, 3.09, 4.05, 0.62, 13.5, MUTED)
    add_text(
        s,
        "从图上看，DeepSeek 和 Qwen 覆盖的事件更多，但可核验比例低；Gemini 和 Horizon 的可核验比例高，但覆盖的事件少；ChatGPT 在中间。",
        8.55, 4.02, 4.05, 1.65, 14, TEXT,
    )
    add_text(s, "注：共识事件由关键词辅助整理，最终仍需人工复核。", M, 6.38, 12.0, 0.28, 12, MUTED)
    add_notes(s, "把 evidence precision 改称为可核验比例，避免术语堆叠。")

    # 9. Factual coding
    s = base_slide(prs, "20 条样本的事实编码结果", "人工核对", 9, total)
    add_chart(
        s, XL_CHART_TYPE.COLUMN_STACKED,
        ["ChatGPT", "Gemini", "DeepSeek", "Qwen"],
        [("属实", [3, 5, 0, 0]), ("部分属实", [0, 0, 2, 0]), ("不属实", [0, 0, 2, 0]), ("无法核验", [2, 0, 1, 5])],
        0.55, 1.50, 7.8, 3.25, [ACCENT, ACCENT_2, WARM, RGBColor(0xD8, 0xD8, 0xD8)], "0", True, stacked=True,
        x_title="产品", y_title="条目数（条）",
    )
    add_caption(s, "图 3  20 条样本的事实编码结果", 0.55, 4.86, 7.8)
    add_text(s, "每个产品抽 5 条，单编码；无法核验不等于虚假。", M, 5.18, 7.8, 0.30, 13, MUTED)
    add_text(
        s,
        "Gemini 的 5 条都能核实；ChatGPT 有 3 条属实，另外 2 条来自没有显示链接的第三次回答，无法从原文核对。",
        8.55, 1.55, 4.15, 1.15, 14.5,
    )
    add_text(
        s,
        "DeepSeek 没有一条能直接确认，2 条部分属实、2 条被编码为不属实；Qwen 的 5 条全部因为没有链接而无法核验。",
        8.55, 2.82, 4.15, 1.15, 14.5,
    )
    add_text(s, "解释边界", 8.55, 4.22, 4.15, 0.30, 15, WARM, bold=True)
    add_text(s, "每个产品只有 5 条，不是产品级随机样本；也没有双编码一致性。", 8.55, 4.58, 4.15, 0.85, 13, MUTED)
    stats = [("8", "属实"), ("2", "部分属实"), ("2", "不属实"), ("8", "无法核验")]
    stat_colors = [ACCENT, ACCENT_2, WARM, RGBColor(0x9A, 0xA5, 0xAD)]
    for i, (number, label) in enumerate(stats):
        add_small_stat(s, number, label, 0.55 + i * 1.95, 5.52, 1.80, stat_colors[i])
    add_notes(s, "用中文标签呈现四个类别，强调无法核验不等于虚假。")

    # 10. Events
    s = base_slide(prs, "事件覆盖：共识事件与独有事件", "事件结构", 10, total)
    add_chart(
        s, XL_CHART_TYPE.COLUMN_CLUSTERED,
        ["ChatGPT", "DeepSeek", "Gemini", "Qwen", "Horizon"],
        [("独有事件", [13, 10, 14, 10, 9])],
        0.55, 1.50, 7.55, 4.05, [ACCENT_2], "0", False,
        x_title="产品", y_title="独有事件数（个）",
    )
    add_caption(s, "图 4  各产品独有的 AI 事件数", 0.55, 5.66, 7.55)
    add_text(s, "共 61 个事件：14 个共识，47 个独有", 8.35, 1.55, 4.35, 0.50, 17, TEXT, bold=True)
    add_text(
        s,
        "把同一件事的不同说法合并后，一共得到 61 个事件；其中只有 14 个被两个以上产品共同提到，其余 47 个只出现在一个产品里。",
        8.35, 2.15, 4.35, 1.05, 14,
    )
    add_bullets(s, [
        "ChatGPT：Fujitsu、Ai2、OpenAI 漏洞响应。",
        "DeepSeek：Samsung/Modexus、小米 MiMiMo、Nvidia RTX。",
        "Gemini：DOJ、英国网络安全、Black Forest。",
        "Qwen：信通院、中央经济工作会议、Midjourney。",
        "Horizon：Datasette、Earshot、AI 2027、EvoRepair。",
    ], 8.35, 3.32, 4.35, 2.05, 12.5, TEXT, 2)
    add_text(s, "不同产品的检索面和编辑政策，构造出了不同的“本周”。", 8.35, 5.62, 4.35, 0.70, 13.5, WARM, bold=True)
    add_text(s, "注：事件由关键词辅助合并，独有事件数为近似值。", 0.65, 6.42, 12.0, 0.25, 12, MUTED)
    add_notes(s, "标题只说明这是事件覆盖页，结论放在内容里。")

    # 11. Positioning
    s = base_slide(prs, "各产品的覆盖与可核验性位置", "综合判断", 11, total)
    px, py, pw, ph = 1.55, 1.85, 10.6, 3.55
    axis_h = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(px), Inches(py + ph), Inches(pw), Inches(0.025))
    axis_h.fill.solid(); axis_h.fill.fore_color.rgb = LINE; axis_h.line.fill.background()
    axis_v = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(px), Inches(py), Inches(0.025), Inches(ph))
    axis_v.fill.solid(); axis_v.fill.fore_color.rgb = LINE; axis_v.line.fill.background()
    add_text(s, "共识覆盖率 →", px + pw - 1.65, py + ph + 0.12, 1.65, 0.26, 12.5, MUTED, align=PP_ALIGN.RIGHT)
    add_text(s, "可核验比例 ↑", px - 0.10, py - 0.28, 2.0, 0.26, 12.5, MUTED)
    add_text(s, "可核验、覆盖窄", px + 0.25, py + 0.18, 3.2, 0.30, 12.5, ACCENT, bold=True)
    add_text(s, "覆盖广、核验难", px + pw - 3.15, py + ph - 0.48, 2.95, 0.30, 12.5, WARM, bold=True, align=PP_ALIGN.RIGHT)
    add_text(s, "理想区：本样本为空", px + pw * 0.70, py + 0.26, 3.0, 0.26, 11.5, RGBColor(0x9A, 0xA5, 0xAD))
    add_text(s, "低覆盖、低可核验：本样本为空", px + 0.22, py + ph - 0.72, 4.0, 0.26, 11.5, RGBColor(0x9A, 0xA5, 0xAD))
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
        add_text(s, name, x + dx, y + dy - 0.10, 1.15, 0.28, 12.5, color, bold=True)
    add_text(
        s,
        "越靠右，覆盖的事件越多；越靠上，条目越容易核验。Horizon 和 Gemini 在左上，DeepSeek 和 Qwen 在右下，ChatGPT 在中间。",
        M, 5.98, 12.0, 0.58, 14.5, TEXT,
    )
    add_caption(s, "图 5  各产品的共识覆盖率与可核验比例位置", M, 5.64, 12.0)
    add_text(s, "注：位置按表格数值映射，仅作概念定位，不是统计模型。", M, 6.62, 12.0, 0.24, 12, MUTED)
    add_notes(s, "用一张散点图收束 tradeoff，标题只说明图的内容。")

    # 12. Value and limits
    s = base_slide(prs, "Horizon 的优势与限制", "讨论", 12, total)
    add_card(s, "优势", [
        "信源和领域配置可以按需修改，适合长期跟踪某一领域。",
        "去重、配额和跨来源合并都有明确规则，结果能解释。",
        "每次运行保留抓取、评分、筛选和摘要记录，可以复查。",
        "支持定时运行、Markdown、Webhook 和 MCP，能接入现有工作流。",
    ], M, 1.55, 5.85, 3.55, ACCENT)
    add_card(s, "限制", [
        "这次只配置了 8 个信源，Qwen4、MiniMax、Fujitsu、Ai2 等重要发布没有进入。",
        "链接可打开不等于内容可核验，仍需要人工或规则检查。",
        "没有开放网络发现层，不能替代网页 AI 的广度。",
        "AI 评分和模型版本会带来一定的不确定性。",
    ], M + 6.05, 1.55, 5.85, 3.55, WARM)
    add_text(s, "下一步技术方向：扩源、可观测性、引用核验。", M, 5.55, 12.0, 0.35, 19, ACCENT, bold=True)
    add_text(s, "把信源贡献、链接质量和事实核验变成运行记录的一部分，而不是汇报时再手工统计。", M, 6.00, 12.0, 0.45, 16, MUTED)
    add_notes(s, "适当推广 Horizon：强调持续监测和可复查，不把它说成通用聊天助手。")

    # 13. Future work
    s = base_slide(prs, "后续工作", "课程与社区", 13, total)
    add_paragraph_block(s, [
        ("课程内：", "我们完成了实验、报告和这次汇报，重点是把 Horizon 的三次运行、网页产品的回答和链接检查整理成可复查的材料。"),
        ("社区侧：", "我们先把 Reddit 无凭据抓取不完整的问题整理成 issue #280，又提交了修复 issue 模板的 PR #279。"),
        ("代码侧：", "目前有一个针对 RSS 429 和时间参数的 PR #281，已经能解决一部分问题；但用户级回退和 HTML、评论区的 429 还没有覆盖，需要继续与维护者沟通。"),
        ("下一步：", "补齐剩余问题后再提交上游 PR，同时把扩源和可观测性作为后续实验；未合并的工作不会被写成已经完成的贡献。"),
    ], M, 1.60, 12.0, 4.85, 20)
    add_notes(s, "最后三页改用整段文字，点与点之间用语言连接，减少卡片式跳跃。")

    # 14. Crawler work
    s = base_slide(prs, "爬虫方向的技术尝试", "开源社区参与", 14, total)
    add_paragraph_block(s, [
        ("Telegram：", "我们调研了公开群组的读取方式，确认网页预览只覆盖频道、不覆盖超级群组；随后设计了基于 MTProto 的只读方案，但账号、会话和合规问题较复杂，和核心开发者讨论后暂时搁置。"),
        ("Reddit：", "我们检查了 HTML、JSON 和 RSS 几条无凭据路径，定位到 429、403 和链接缺失；issue #280 记录了问题，PR #281 只修了其中一部分。OAuth 受应用审批和网络限制，暂不作为主路径。"),
        ("脚本与模板：", "修复了 bug report 模板里未闭合的注释（PR #279），并写了信源、运行结果和链接审计脚本，方便重复检查。"),
        ("定位：", "这些是参与社区讨论和技术尝试的记录，不等同于已经合并的贡献。"),
    ], M, 1.60, 12.0, 4.85, 20)
    add_notes(s, "简单带过，体现参与度；不要夸大未合并工作。")

    # 15. Summary
    s = base_slide(prs, "总结", "收束", 15, total)
    add_paragraph_block(s, [
        ("这次审查的起点是：", "当网页 AI 也能总结新闻时，Horizon 的价值在哪里。"),
        ("我们的观察是：", "Horizon 的强项不在单次回答的覆盖面，而在把信源、评分、筛选和摘要固定成一条可以重复执行的流程。同一套配置下，每次都能得到结构一致的报告，也能回看每一步的记录。"),
        ("它的限制同样明显：", "这次只配置了 8 个信源，Qwen4、MiniMax、Fujitsu、Ai2 等重要发布没有进入；网页产品能搜索开放网络，覆盖更广，但链接质量和可核验性参差不齐。"),
        ("因此，", "Horizon 更适合需要持续跟踪一组信源、保留证据链、按固定节奏产出摘要的个人或团队。它不是 ChatGPT 的替代品，而是把新闻收集变成可运行的基础设施。"),
    ], M, 1.55, 12.0, 4.95, 20)
    add_text(s, "这也是我们小组对开源项目的一次技术审查实践。", M, 6.55, 12.0, 0.30, 12, MUTED)
    add_notes(s, "结论页用完整段落串起来，避免短句堆叠；最后再次强调 Horizon 的定位。")

    # 16. Thanks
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

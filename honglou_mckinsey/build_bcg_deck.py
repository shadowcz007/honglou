"""
build_bcg_deck.py —— 《红楼梦》IP 商业化战略 · BCG 风格 11 页 PPT
========================================================
结构（借鉴 BCG"行动标题 + 金字塔原理"）：
  Page 01  封面
  Page 02  Executive Summary
  Page 03  市场规模与增长
  Page 04  用户画像（三圈层）
  Page 05  三大战略支柱
  Page 06  行业对标案例
  Page 07  SWOT 分析
  Page 08  实施路径（3 年路线图）
  Page 09  财务预测
  Page 10  风险与对策
  Page 11  Next Steps
"""
import os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.dml import MSO_LINE_DASH_STYLE

from theme_bcg import (
    BCG_GREEN, BCG_GREEN_LIGHT, BCG_GREEN_BG,
    BCG_DARK, BCK_GREY, BCK_GREY_LIGHT, BCK_GREY_BG,
    BCG_WHITE, MCK_ACCENT_RED, MCK_GOLD, MCK_GOLD_BG,
    SIZE_TITLE, SIZE_SUBTITLE, SIZE_BODY, SIZE_CAPTION, SIZE_BIG_NUMBER,
    CHART_COLORS, set_cn_font, FONT_CN,
)

# ====================================================================
# 公共：画布与基础组件
# ====================================================================
SLIDE_W, SLIDE_H = 13.333, 7.5
TOTAL_PAGES = 11
PROJECT_CODE = "HLM-BCG-2026-001"


def new_slide(prs):
    return prs.slides.add_slide(prs.slide_layouts[6])  # blank


# --------- 基础 helpers ---------
def add_text(slide, left, top, width, height, text, size, color,
             bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
             italic=False):
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = Pt(2); tf.margin_right = Pt(2)
    tf.margin_top = Pt(1); tf.margin_bottom = Pt(1)
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    set_cn_font(run, size, color, bold)
    if italic:
        run.font.italic = True
    return tb


def add_paragraphs(slide, left, top, width, height, paragraphs,
                    default_size=SIZE_BODY, default_color=BCK_GREY,
                    line_spacing=1.3):
    """paragraphs: list of (text, size, color, bold) tuples"""
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Pt(2); tf.margin_right = Pt(2)
    tf.margin_top = Pt(1); tf.margin_bottom = Pt(1)
    for i, item in enumerate(paragraphs):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.line_spacing = line_spacing
        if len(item) == 4:
            text, size, color, bold = item
        else:
            text, size, color = item
            bold = False
        p.alignment = PP_ALIGN.LEFT
        run = p.add_run()
        run.text = text
        set_cn_font(run, size, color, bold)
    return tb


def add_line(slide, x1, y1, x2, y2, color=BCK_GREY_LIGHT, width=0.75, dash=False):
    line = slide.shapes.add_connector(1, x1, y1, x2, y2)
    line.line.color.rgb = color
    line.line.width = Pt(width)
    if dash:
        line.line.dash_style = MSO_LINE_DASH_STYLE.DASH


def add_rect(slide, left, top, width, height, fill_color, line_color=None):
    rect = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
    rect.fill.solid()
    rect.fill.fore_color.rgb = fill_color
    if line_color is None:
        rect.line.fill.background()
    else:
        rect.line.color.rgb = line_color
        rect.line.width = Pt(0.5)
    rect.shadow.inherit = False
    return rect


def add_footer(slide, page_num):
    """BCG 风格页脚：项目编号 + 日期 + 页码 + 机密"""
    # 顶部分隔线
    add_line(slide, Inches(0.4), Inches(7.0), Inches(12.93), Inches(7.0), BCK_GREY_LIGHT, 0.5)

    # 左侧：项目编号
    add_text(slide, Inches(0.4), Inches(7.1), Inches(3), Inches(0.3),
             PROJECT_CODE, SIZE_CAPTION, BCK_GREY)

    # 中间：日期
    add_text(slide, Inches(5.0), Inches(7.1), Inches(3), Inches(0.3),
             "2026.06.21", SIZE_CAPTION, BCK_GREY,
             align=PP_ALIGN.CENTER)

    # 右侧：机密 + 页码
    add_text(slide, Inches(9.5), Inches(7.1), Inches(3.5), Inches(0.3),
             f"【 机 密 】    Page {page_num:02d} / {TOTAL_PAGES:02d}",
             SIZE_CAPTION, BCG_GREEN,
             align=PP_ALIGN.RIGHT)


def add_action_title(slide, title, subtitle=None):
    """BCG 标志性 Action Title：绿色文字 + 绿色横线"""
    # 标题
    add_text(slide, Inches(0.4), Inches(0.35), Inches(12.5), Inches(0.6),
             title, SIZE_TITLE, BCG_GREEN, bold=True)

    # 标题下绿色横线
    add_line(slide, Inches(0.4), Inches(1.0), Inches(12.93), Inches(1.0), BCG_GREEN, 2.0)

    if subtitle:
        add_text(slide, Inches(0.4), Inches(1.05), Inches(12.5), Inches(0.4),
                 subtitle, SIZE_SUBTITLE, BCG_DARK, bold=True)


def add_table(slide, left, top, width, height, headers, rows,
              header_color=BCG_GREEN, header_text_color=BCG_WHITE,
              row_alt_color=BCK_GREY_BG, font_size=SIZE_BODY):
    """添加 BCG 风格表格"""
    n_cols = len(headers)
    n_rows = len(rows) + 1  # +1 for header
    table_shape = slide.shapes.add_table(n_rows, n_cols, left, top, width, height)
    table = table_shape.table

    # 表头
    for j, h in enumerate(headers):
        cell = table.cell(0, j)
        cell.fill.solid()
        cell.fill.fore_color.rgb = header_color
        cell.text = ""
        tf = cell.text_frame
        tf.margin_left = Pt(4); tf.margin_right = Pt(4)
        tf.margin_top = Pt(2); tf.margin_bottom = Pt(2)
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        run = p.add_run()
        run.text = h
        set_cn_font(run, font_size, header_text_color, bold=True)

    # 数据行
    for i, row in enumerate(rows, start=1):
        for j, val in enumerate(row):
            cell = table.cell(i, j)
            cell.fill.solid()
            cell.fill.fore_color.rgb = row_alt_color if i % 2 == 0 else BCG_WHITE
            cell.text = ""
            tf = cell.text_frame
            tf.margin_left = Pt(4); tf.margin_right = Pt(4)
            tf.margin_top = Pt(2); tf.margin_bottom = Pt(2)
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if j > 0 else PP_ALIGN.LEFT
            run = p.add_run()
            run.text = str(val)
            set_cn_font(run, font_size, BCG_DARK, bold=(j == 0))
    return table


# ====================================================================
# Page 01: 封面
# ====================================================================
def page_01_cover(prs):
    slide = new_slide(prs)

    # 左侧色块（BCG 绿）
    add_rect(slide, Inches(0), Inches(0), Inches(4.5), Inches(7.5), BCG_GREEN)

    # 左侧"机密"标签
    add_text(slide, Inches(0.4), Inches(0.5), Inches(3.5), Inches(0.4),
             "【 机 密 】   CONFIDENTIAL", SIZE_CAPTION, BCG_WHITE, bold=True)

    # 左侧 BCG 标识
    add_text(slide, Inches(0.4), Inches(6.5), Inches(3.5), Inches(0.5),
             "[ BOSTON CONSULTING GROUP ]", 10, BCG_WHITE, bold=True)

    # 右侧白色区域 - 主标题
    add_text(slide, Inches(5.0), Inches(1.8), Inches(8), Inches(1.0),
             "红 楼 梦 IP 商 业 化 战 略", 32, BCG_DARK, bold=True)

    # 副标题
    add_text(slide, Inches(5.0), Inches(3.0), Inches(8), Inches(0.6),
             "从古典名著到全球文化符号：三年破圈路径", 16, BCG_GREEN, bold=True)

    # 装饰线
    add_line(slide, Inches(5.0), Inches(3.8), Inches(8.0), Inches(3.8), MCK_GOLD, 2.0)

    # 元信息
    info = [
        ("项目编号", PROJECT_CODE),
        ("客户", "红楼梦 IP 委员会"),
        ("日期", "2026 年 6 月 21 日"),
        ("性质", "战略咨询 · IP 商业化"),
    ]
    y = 4.3
    for label, val in info:
        add_text(slide, Inches(5.0), Inches(y), Inches(1.5), Inches(0.3),
                 label, SIZE_BODY, BCK_GREY)
        add_text(slide, Inches(6.5), Inches(y), Inches(6), Inches(0.3),
                 val, SIZE_BODY, BCG_DARK, bold=True)
        y += 0.4


# ====================================================================
# Page 02: Executive Summary
# ====================================================================
def page_02_exec(prs):
    slide = new_slide(prs)
    add_action_title(
        slide,
        "红楼梦 IP 是古典文学赛道核心资产，3 年内应投入 ¥5 亿实现商业化破圈，"
        "预计 GMV ¥28 亿、净利率 25%、ROI 5.6 倍"
    )

    # 6 个核心结论（卡片式）
    cards = [
        ("市场", "¥12B", "古典文学 IP 市场\nCAGR 18%"),
        ("格局", "38%", "四大名著份额第一\n商业化率仅 23%"),
        ("机会", "三波", "年轻化+二次元\n+全球化共振"),
        ("路径", "4 步", "精品→破圈\n→矩阵→发行"),
        ("目标", "¥15 亿", "3 年 GMV 目标\n净利率 25%"),
        ("风险", "4 类", "版权/人才\n/监管/文化折扣"),
    ]
    card_w = Inches(2.0)
    card_h = Inches(2.2)
    start_x = Inches(0.4)
    gap = Inches(0.1)
    top = Inches(1.6)

    for i, (label, big, desc) in enumerate(cards):
        x = start_x + i * (card_w + gap)
        # 卡片背景
        add_rect(slide, x, top, card_w, card_h, BCK_GREY_BG)
        # 顶部绿条
        add_rect(slide, x, top, card_w, Inches(0.3), BCG_GREEN)
        # 标签
        add_text(slide, x, top + Inches(0.05), card_w, Inches(0.25),
                 label, SIZE_CAPTION, BCG_WHITE, bold=True, align=PP_ALIGN.CENTER)
        # 大数字
        add_text(slide, x, top + Inches(0.45), card_w, Inches(0.7),
                 big, SIZE_BIG_NUMBER, BCG_GREEN, bold=True, align=PP_ALIGN.CENTER)
        # 描述
        add_text(slide, x + Inches(0.1), top + Inches(1.3), card_w - Inches(0.2), Inches(0.8),
                 desc, SIZE_CAPTION, BCG_DARK, align=PP_ALIGN.CENTER)

    # 下方：三条核心建议
    add_text(slide, Inches(0.4), Inches(4.1), Inches(12.5), Inches(0.4),
             "三条核心建议", SIZE_SUBTITLE, BCG_GREEN, bold=True)

    recs = [
        ("①", "战略定位", "从「古典名著」升级为「全球文化符号」，3 年内完成 IP 重塑"),
        ("②", "资源配置", "投入 ¥5 亿（内容 45% / 破圈 25% / 衍生 30%），主攻精品化+全球化"),
        ("③", "治理机制", "设立「IP 守护委员会」，由红学家+商业专家+法务组成"),
    ]
    y = 4.5
    for num, title, desc in recs:
        add_text(slide, Inches(0.4), Inches(y), Inches(0.5), Inches(0.3),
                 num, 14, MCK_GOLD, bold=True)
        add_text(slide, Inches(0.9), Inches(y), Inches(1.5), Inches(0.3),
                 title, SIZE_BODY, BCG_DARK, bold=True)
        add_text(slide, Inches(2.4), Inches(y), Inches(10.5), Inches(0.3),
                 desc, SIZE_BODY, BCK_GREY)
        y += 0.4

    add_footer(slide, 2)


# ====================================================================
# Page 03: 市场规模与增长
# ====================================================================
def page_03_market(prs):
    slide = new_slide(prs)
    add_action_title(
        slide,
        "古典文学 IP 市场快速扩张，红楼梦处头部但商业化渗透不足，"
        "存在 ¥80 亿增量空间"
    )

    # 左侧：市场规模柱状图（2021-2027E）
    chart_left = Inches(0.4)
    chart_top = Inches(1.5)
    chart_w = Inches(6.5)
    chart_h = Inches(4.5)

    add_text(slide, chart_left, chart_top, chart_w, Inches(0.3),
             "古典文学 IP 市场规模（亿元）· CAGR 18%", SIZE_SUBTITLE, BCG_DARK, bold=True)

    # 7 根柱子
    years = ["2021", "2022", "2023", "2024", "2025", "2026", "2027E"]
    values = [3.0, 4.5, 6.0, 8.0, 10.0, 12.0, 17.6]
    max_v = max(values)

    bar_area_top = chart_top + Inches(0.6)
    bar_area_h = Inches(3.3)
    bar_w = Inches(0.7)
    bar_gap = Inches(0.2)
    bar_total_w = len(values) * bar_w + (len(values) - 1) * bar_gap

    for i, (y, v) in enumerate(zip(years, values)):
        bh = Emu(int(bar_area_h * (v / max_v)))
        bx = chart_left + Inches(0.2) + i * (bar_w + bar_gap)
        by = bar_area_top + bar_area_h - bh
        color = BCG_GREEN if y != "2027E" else MCK_GOLD
        add_rect(slide, bx, by, bar_w, bh, color)
        # 数值
        add_text(slide, bx - Inches(0.1), by - Inches(0.4), bar_w + Inches(0.2), Inches(0.35),
                 f"{v}", SIZE_CAPTION, BCG_DARK, bold=True, align=PP_ALIGN.CENTER)
        # 年份
        add_text(slide, bx - Inches(0.1), bar_area_top + bar_area_h + Inches(0.05),
                 bar_w + Inches(0.2), Inches(0.3),
                 y, SIZE_CAPTION, BCK_GREY, align=PP_ALIGN.CENTER)

    # Y 轴标签
    add_text(slide, chart_left, bar_area_top, Inches(0.3), Inches(0.3),
             "¥", SIZE_CAPTION, BCK_GREY)
    add_text(slide, chart_left + Inches(5.5), chart_top + Inches(0.6),
             Inches(1), Inches(0.3),
             "CAGR 18%", 10, MCK_GOLD, bold=True)

    # 右侧：四大名著市场份额横向条
    right_left = Inches(7.4)
    right_top = Inches(1.5)

    add_text(slide, right_left, right_top, Inches(5.5), Inches(0.3),
             "四大名著市场份额（2026）", SIZE_SUBTITLE, BCG_DARK, bold=True)

    books = [
        ("红楼梦", 38, BCG_GREEN),
        ("三国演义", 24, BCG_GREEN_LIGHT),
        ("西游记", 20, MCK_GOLD),
        ("水浒传", 18, BCK_GREY),
    ]
    max_pct = 50
    bar_left = right_left + Inches(1.6)
    bar_max_w = Inches(3.5)

    y = right_top + Inches(0.6)
    for name, pct, color in books:
        # 名称
        add_text(slide, right_left, y, Inches(1.5), Inches(0.4),
                 name, SIZE_BODY, BCG_DARK, bold=True)
        # 条
        bw = Emu(int(bar_max_w * (pct / max_pct)))
        add_rect(slide, bar_left, y + Inches(0.05), bw, Inches(0.3), color)
        # 百分比
        add_text(slide, bar_left + bw + Inches(0.05), y, Inches(1), Inches(0.4),
                 f"{pct}%", SIZE_BODY, BCG_DARK, bold=True)
        y += Inches(0.6)

    # 关键洞察框
    insight_top = Inches(5.5)
    add_rect(slide, Inches(0.4), insight_top, Inches(12.5), Inches(0.7), MCK_GOLD_BG)
    add_text(slide, Inches(0.6), insight_top + Inches(0.1), Inches(2), Inches(0.5),
             "★ 关键洞察", SIZE_BODY, MCK_GOLD, bold=True)
    add_text(slide, Inches(2.5), insight_top + Inches(0.1), Inches(10), Inches(0.5),
             "红楼梦商业化渗透率仅 23%，vs 国际头部 IP 60%；若渗透率追平 50%，存在 ¥80 亿增量空间",
             SIZE_BODY, BCG_DARK)

    # 数据来源
    add_text(slide, Inches(0.4), Inches(6.4), Inches(12.5), Inches(0.3),
             "数据来源：艾瑞咨询、艺恩数据、BCG 分析", SIZE_CAPTION, BCK_GREY, italic=True)

    add_footer(slide, 3)


# ====================================================================
# Page 04: 用户画像
# ====================================================================
def page_04_user(prs):
    slide = new_slide(prs)
    add_action_title(
        slide,
        "红楼梦潜在用户呈「三圈层」结构，Z 世代是破圈关键人群，"
        "消费动机是磕 CP 而非阅读"
    )

    # 三个用户圈层卡片
    circles = [
        ("核心圈", "古典文学爱好者", "1,200 万人", "35-55 岁", "高净值 · 重文化",
         "高客单价：购买力 ¥500-2000/单", BCG_GREEN),
        ("破圈圈", "Z 世代（18-30）", "3,800 万人", "18-30 岁", "颜值党 · 磕 CP · 国潮",
         "高频小额：周边 ¥150-500/单，B 站/小红书传播", MCK_GOLD),
        ("潜力圈", "海外华裔+汉学", "2,500 万人", "全球分布", "猎奇 · 文化认同",
         "高溢价：愿意为文化符号付费 2-3 倍", BCG_GREEN_LIGHT),
    ]
    card_w = Inches(4.1)
    card_h = Inches(3.0)
    start_x = Inches(0.4)
    gap = Inches(0.15)
    top = Inches(1.5)

    for i, (layer, name, size_v, age, traits, model, color) in enumerate(circles):
        x = start_x + i * (card_w + gap)
        # 卡片底
        add_rect(slide, x, top, card_w, card_h, BCK_GREY_BG)
        # 顶部色条
        add_rect(slide, x, top, card_w, Inches(0.5), color)
        # 圈层标签
        add_text(slide, x + Inches(0.2), top + Inches(0.1), card_w - Inches(0.4), Inches(0.3),
                 layer, SIZE_BODY, BCG_WHITE, bold=True)
        # 名称
        add_text(slide, x + Inches(0.2), top + Inches(0.6), card_w - Inches(0.4), Inches(0.5),
                 name, 16, BCG_DARK, bold=True)
        # 规模
        add_text(slide, x + Inches(0.2), top + Inches(1.1), card_w - Inches(0.4), Inches(0.6),
                 size_v, 24, color, bold=True)
        # 年龄+特征
        add_text(slide, x + Inches(0.2), top + Inches(1.75), card_w - Inches(0.4), Inches(0.3),
                 f"年龄：{age}", SIZE_BODY, BCG_DARK)
        add_text(slide, x + Inches(0.2), top + Inches(2.05), card_w - Inches(0.4), Inches(0.3),
                 f"特征：{traits}", SIZE_BODY, BCG_DARK)
        add_text(slide, x + Inches(0.2), top + Inches(2.45), card_w - Inches(0.4), Inches(0.4),
                 model, SIZE_BODY, color, bold=True)

    # Z 世代偏好条
    z_top = Inches(4.8)
    add_text(slide, Inches(0.4), z_top, Inches(12.5), Inches(0.3),
             "Z 世代偏好（关键洞察）", SIZE_SUBTITLE, BCG_GREEN, bold=True)

    prefs = [
        ("内容形态", "短视频 > 漫画 > 动画 > 原文"),
        ("审美偏好", "国潮 · 二次元 · CP 化"),
        ("消费意愿", "周边 ¥150-500 / 单品"),
        ("传播渠道", "B 站 · 小红书 · 抖音"),
    ]
    px = Inches(0.4)
    pw = Inches(3.1)
    pgap = Inches(0.07)
    py = Inches(5.2)
    for label, val in prefs:
        add_rect(slide, px, py, pw, Inches(0.6), BCK_GREY_BG)
        add_text(slide, px + Inches(0.1), py + Inches(0.05), pw - Inches(0.2), Inches(0.25),
                 label, SIZE_CAPTION, BCG_GREEN, bold=True)
        add_text(slide, px + Inches(0.1), py + Inches(0.25), pw - Inches(0.2), Inches(0.3),
                 val, SIZE_BODY, BCG_DARK, bold=True)
        px += pw + pgap

    # 关键洞察
    add_rect(slide, Inches(0.4), Inches(6.05), Inches(12.5), Inches(0.7), MCK_GOLD_BG)
    add_text(slide, Inches(0.6), Inches(6.15), Inches(2), Inches(0.5),
             "★ 关键洞察", SIZE_BODY, MCK_GOLD, bold=True)
    add_text(slide, Inches(2.5), Inches(6.15), Inches(10), Inches(0.5),
             "Z 世代把「宝黛钗」当 CP 磕，消费动机 ≠ 阅读；需用现代情感框架重新包装古典人物",
             SIZE_BODY, BCG_DARK)

    add_footer(slide, 4)


# ====================================================================
# Page 05: 三大战略支柱
# ====================================================================
def page_05_pillars(prs):
    slide = new_slide(prs)
    add_action_title(
        slide,
        "以「精品内容 × 用户破圈 × 衍生矩阵」三支柱撬动 ¥28 亿 GMV"
    )

    # 三个支柱卡片
    pillars = [
        ("支柱 1", "精品内容", "动画剧集 · 电影大片 · 互动游戏", "45%", "¥2.25 亿",
         "用精品内容立住 IP 价值\n为衍生品提供素材池", BCG_GREEN),
        ("支柱 2", "用户破圈", "Z 世代触达 · 二次元改造 · 海外发行", "25%", "¥1.25 亿",
         "扩用户基础\n把古典读者扩 10 倍", MCK_GOLD),
        ("支柱 3", "衍生矩阵", "文创周边 · 主题餐饮 · 联名跨界", "30%", "¥1.50 亿",
         "高毛利商业化\n净利率 80%+", BCG_GREEN_LIGHT),
    ]
    card_w = Inches(4.1)
    card_h = Inches(3.5)
    start_x = Inches(0.4)
    gap = Inches(0.15)
    top = Inches(1.5)

    for i, (label, name, items, pct, money, desc, color) in enumerate(pillars):
        x = start_x + i * (card_w + gap)
        # 卡片底
        add_rect(slide, x, top, card_w, card_h, BCK_GREY_BG)
        # 顶部色条
        add_rect(slide, x, top, card_w, Inches(0.6), color)
        add_text(slide, x + Inches(0.2), top + Inches(0.1), card_w - Inches(0.4), Inches(0.3),
                 label, SIZE_CAPTION, BCG_WHITE, bold=True)
        add_text(slide, x + Inches(0.2), top + Inches(0.3), card_w - Inches(0.4), Inches(0.4),
                 name, 16, BCG_WHITE, bold=True)
        # 项目
        add_text(slide, x + Inches(0.2), top + Inches(0.8), card_w - Inches(0.4), Inches(0.5),
                 items, SIZE_BODY, BCG_DARK)
        # 占比
        add_text(slide, x + Inches(0.2), top + Inches(1.4), card_w - Inches(0.4), Inches(0.8),
                 pct, 36, color, bold=True)
        add_text(slide, x + Inches(2.0), top + Inches(1.6), Inches(2), Inches(0.4),
                 f"投入 {money}", SIZE_BODY, BCK_GREY)
        # 分隔线
        add_line(slide, x + Inches(0.2), top + Inches(2.4),
                 x + card_w - Inches(0.2), top + Inches(2.4), BCK_GREY_LIGHT, 0.5)
        # 描述
        add_text(slide, x + Inches(0.2), top + Inches(2.5), card_w - Inches(0.4), Inches(0.9),
                 desc, SIZE_BODY, BCK_GREY)

    # 底部：汇聚箭头 → 全球文化符号
    add_rect(slide, Inches(0.4), Inches(5.4), Inches(12.5), Inches(0.7), BCG_GREEN_BG)
    add_text(slide, Inches(0.4), Inches(5.5), Inches(12.5), Inches(0.5),
             "三柱汇聚  →  全球文化符号  →  ¥28 亿 GMV", 16, BCG_GREEN, bold=True,
             align=PP_ALIGN.CENTER)

    # 投入分配表
    add_text(slide, Inches(0.4), Inches(6.25), Inches(12.5), Inches(0.3),
             "投入分配（¥5 亿）：精品 45%  ·  破圈 25%  ·  衍生 30%", SIZE_BODY, BCG_DARK, bold=True)

    add_footer(slide, 5)


# ====================================================================
# Page 06: 行业对标案例
# ====================================================================
def page_06_benchmark(prs):
    slide = new_slide(prs)
    add_action_title(
        slide,
        "国内已有 3 个成功范式、国际 2 个标杆可借鉴，故宫+长安三万里+三国志日最具参考价值"
    )

    # 案例表格
    headers = ["对标案例", "GMV / 票房", "核心打法", "对红楼梦的启示"]
    rows = [
        ("故宫文创", "¥20 亿", "文物 × 潮流 × 国潮", "国潮+文化尊严：让古典变潮品"),
        ("长安三万里", "¥18 亿", "动画 × 严谨考据", "精品内容破圈：让年轻人重新爱上唐诗"),
        ("敦煌 IP", "¥5 亿", "数字 + 文创", "视觉资产复用：壁画、纹样、配色可持续开发"),
        ("三国志（日）", "¥80 亿", "全球化发行 + 本地化", "海外汉学需求强劲，文化内核可跨文化传播"),
        ("迪士尼公主", "$200 亿", "多元宇宙 × 角色矩阵", "角色矩阵化：宝黛钗凤四人各有独立故事线"),
    ]
    add_table(slide, Inches(0.4), Inches(1.4), Inches(12.5), Inches(3.5),
              headers, rows, font_size=10)

    # 三条可复制路径
    add_text(slide, Inches(0.4), Inches(5.2), Inches(12.5), Inches(0.3),
             "三条可复制路径", SIZE_SUBTITLE, BCG_GREEN, bold=True)

    paths = [
        ("① 国潮化", "学故宫：文化尊严 + 潮流设计",
         "让红楼梦从「老古董」变「新国潮」", BCG_GREEN),
        ("② 精品化", "学长三万里：严谨考据 + 现代动画",
         "用顶级制作拉高内容天花板", MCK_GOLD),
        ("③ 全球化", "学三国志日：文化内核 + 本地化包装",
         "先东南亚、再日韩、最后欧美", BCG_GREEN_LIGHT),
    ]
    px = Inches(0.4)
    pw = Inches(4.1)
    py = Inches(5.6)
    pgap = Inches(0.15)
    for label, sub, desc, color in paths:
        add_rect(slide, px, py, pw, Inches(1.1), BCK_GREY_BG)
        add_rect(slide, px, py, Inches(0.15), Inches(1.1), color)
        add_text(slide, px + Inches(0.3), py + Inches(0.1), pw - Inches(0.4), Inches(0.3),
                 label, SIZE_BODY, color, bold=True)
        add_text(slide, px + Inches(0.3), py + Inches(0.4), pw - Inches(0.4), Inches(0.3),
                 sub, SIZE_CAPTION, BCG_DARK, bold=True)
        add_text(slide, px + Inches(0.3), py + Inches(0.65), pw - Inches(0.4), Inches(0.4),
                 desc, SIZE_CAPTION, BCK_GREY)
        px += pw + pgap

    add_footer(slide, 6)


# ====================================================================
# Page 07: SWOT 分析
# ====================================================================
def page_07_swot(prs):
    slide = new_slide(prs)
    add_action_title(
        slide,
        "红楼梦优势显著、机会清晰，但需警惕改编争议与监管风险，"
        "建议采用 SO 增长型战略"
    )

    # SWOT 四宫格
    grid_top = Inches(1.4)
    grid_h = Inches(2.6)
    cell_w = Inches(6.2)
    gap = Inches(0.1)

    quads = [
        ("S 优势", BCG_GREEN,
         ["• 头部 IP 知名度，公认四大名著之首",
          "• 文化深度 120 回，可开发素材丰富",
          "• 角色矩阵丰富（宝黛钗凤各有故事）",
          "• 公版（无版权费）— 重要护城河"]),
        ("W 劣势", MCK_GOLD,
         ["• 商业化率仅 23%（vs 国际 60%）",
          "• 阅读门槛高，年轻用户难进入",
          "• 改编争议大（红学家可能批评）",
          "• 现有影视形象老化（87 版经典但老）"]),
        ("O 机会", BCG_GREEN_LIGHT,
         ["• Z 世代国潮兴起（汉服、文物热）",
          "• 短视频时代内容红利",
          "• AI 制作降本 60%+",
          "• 出海窗口期（TikTok 全球）"]),
        ("T 威胁", MCK_ACCENT_RED,
         ["• 同质化竞争（各 IP 抢用户）",
          "• 监管政策变化（古装剧配额）",
          "• 文化争议（改编尺度敏感）",
          "• 海外文化折扣"]),
    ]

    positions = [
        (Inches(0.4), grid_top),                              # S 左上
        (Inches(0.4) + cell_w + gap, grid_top),              # W 右上
        (Inches(0.4), grid_top + grid_h + gap),              # O 左下
        (Inches(0.4) + cell_w + gap, grid_top + grid_h + gap), # T 右下
    ]

    for (label, color, items), (x, y) in zip(quads, positions):
        # 顶部色条
        add_rect(slide, x, y, cell_w, Inches(0.4), color)
        add_text(slide, x + Inches(0.2), y + Inches(0.05), cell_w - Inches(0.4), Inches(0.3),
                 label, SIZE_BODY, BCG_WHITE, bold=True)
        # 灰色背景
        add_rect(slide, x, y + Inches(0.4), cell_w, grid_h - Inches(0.4), BCK_GREY_BG)
        # 内容
        item_y = y + Inches(0.5)
        for it in items:
            add_text(slide, x + Inches(0.2), item_y, cell_w - Inches(0.4), Inches(0.35),
                     it, SIZE_BODY, BCG_DARK)
            item_y += Inches(0.45)

    # 战略选择
    strat_top = Inches(6.6)
    add_rect(slide, Inches(0.4), strat_top, Inches(12.5), Inches(0.5), BCG_GREEN_BG)
    add_text(slide, Inches(0.6), strat_top + Inches(0.1), Inches(2.5), Inches(0.3),
             "★ 战略选择：", SIZE_BODY, BCG_GREEN, bold=True)
    add_text(slide, Inches(2.8), strat_top + Inches(0.1), Inches(10), Inches(0.3),
             "SO 增长型战略 — 用文化深度 × Z 世代红利，主攻精品化 + 全球化",
             SIZE_BODY, BCG_DARK, bold=True)

    add_footer(slide, 7)


# ====================================================================
# Page 08: 实施路径（3 年路线图）
# ====================================================================
def page_08_roadmap(prs):
    slide = new_slide(prs)
    add_action_title(
        slide,
        "三年三阶段：第 1 年筑基、第 2 年破圈、第 3 年全球化，3 年累计投入 ¥5 亿"
    )

    # 三个阶段
    stages = [
        ("Year 1 · 筑基期", "2027", BCG_GREEN,
         ["动画剧集上线（12 集）",
          "视觉规范体系建立",
          "IP 守护委员会组建",
          "种子用户 100 万"],
         "GMV ¥3 亿",
         "投入 ¥1.5 亿"),
        ("Year 2 · 破圈期", "2028", MCK_GOLD,
         ["电影大片上映",
          "二次元 IP 孵化",
          "衍生品 100 SKU 上线",
          "用户 1000 万"],
         "GMV ¥10 亿",
         "投入 ¥2.0 亿"),
        ("Year 3 · 全球化", "2029", BCG_GREEN_LIGHT,
         ["海外发行（东南亚+日韩）",
          "主题乐园试点",
          "全球联名合作",
          "用户 5000 万"],
         "GMV ¥15 亿",
         "投入 ¥1.5 亿"),
    ]
    card_w = Inches(4.1)
    card_h = Inches(4.3)
    start_x = Inches(0.4)
    gap = Inches(0.15)
    top = Inches(1.4)

    for i, (title, year, color, items, gmv, money) in enumerate(stages):
        x = start_x + i * (card_w + gap)
        # 卡片底
        add_rect(slide, x, top, card_w, card_h, BCK_GREY_BG)
        # 顶部色条
        add_rect(slide, x, top, card_w, Inches(0.8), color)
        add_text(slide, x + Inches(0.2), top + Inches(0.05), card_w - Inches(0.4), Inches(0.3),
                 title, SIZE_BODY, BCG_WHITE, bold=True)
        add_text(slide, x + Inches(0.2), top + Inches(0.35), card_w - Inches(0.4), Inches(0.4),
                 year, 18, BCG_WHITE, bold=True)
        # 关键动作
        add_text(slide, x + Inches(0.2), top + Inches(0.95), card_w - Inches(0.4), Inches(0.3),
                 "关键动作", SIZE_CAPTION, BCG_GREEN, bold=True)
        item_y = top + Inches(1.3)
        for it in items:
            add_text(slide, x + Inches(0.3), item_y, card_w - Inches(0.5), Inches(0.3),
                     f"• {it}", SIZE_BODY, BCG_DARK)
            item_y += Inches(0.4)
        # 分隔线
        add_line(slide, x + Inches(0.2), top + Inches(3.1),
                 x + card_w - Inches(0.2), top + Inches(3.1), BCK_GREY_LIGHT, 0.5)
        # GMV + 投入
        add_text(slide, x + Inches(0.2), top + Inches(3.2), card_w - Inches(0.4), Inches(0.4),
                 gmv, 14, color, bold=True)
        add_text(slide, x + Inches(0.2), top + Inches(3.65), card_w - Inches(0.4), Inches(0.4),
                 money, SIZE_BODY, BCK_GREY)

    # 关键里程碑
    ms_top = Inches(5.9)
    add_text(slide, Inches(0.4), ms_top, Inches(12.5), Inches(0.3),
             "关键里程碑", SIZE_SUBTITLE, BCG_GREEN, bold=True)

    milestones = [
        ("2027 Q2", "动画剧集上线", "豆瓣 8.5+ / B 站 9.0+"),
        ("2028 Q3", "电影大片上映", "票房 ¥15 亿"),
        ("2029 Q4", "全球用户破 5000 万", "海外占比 30%"),
    ]
    mx = Inches(0.4)
    mw = Inches(4.1)
    mgap = Inches(0.15)
    my = Inches(6.25)
    for time, event, target in milestones:
        add_rect(slide, mx, my, mw, Inches(0.5), BCK_GREY_BG)
        add_text(slide, mx + Inches(0.15), my + Inches(0.1), Inches(1), Inches(0.3),
                 time, SIZE_BODY, BCG_GREEN, bold=True)
        add_text(slide, mx + Inches(1.2), my + Inches(0.1), Inches(1.5), Inches(0.3),
                 event, SIZE_BODY, BCG_DARK, bold=True)
        add_text(slide, mx + Inches(2.7), my + Inches(0.1), mw - Inches(2.8), Inches(0.3),
                 target, SIZE_BODY, BCK_GREY)
        mx += mw + mgap

    add_footer(slide, 8)


# ====================================================================
# Page 09: 财务预测
# ====================================================================
def page_09_finance(prs):
    slide = new_slide(prs)
    add_action_title(
        slide,
        "3 年累计 GMV ¥28 亿，净利率 25%，ROI 5.6 倍；第 2 年起进入正向回报期"
    )

    # 财务模型表
    headers = ["项目（亿元）", "Y1 (2027)", "Y2 (2028)", "Y3 (2029)", "3 年累计"]
    rows = [
        ("收入 GMV", "3.0", "10.0", "15.0", "28.0"),
        ("  内容收入", "1.5", "5.0", "7.0", "13.5"),
        ("  衍生收入", "1.0", "3.5", "5.5", "10.0"),
        ("  商业授权", "0.5", "1.5", "2.5", "4.5"),
        ("成本投入", "1.5", "2.0", "1.5", "5.0"),
        ("净利润", "1.5", "8.0", "13.5", "23.0"),
        ("净利率", "50%", "80%", "90%", "82%"),
    ]
    add_table(slide, Inches(0.4), Inches(1.4), Inches(8.5), Inches(3.8),
              headers, rows, font_size=10)

    # 右侧：关键假设
    right_left = Inches(9.2)
    right_top = Inches(1.4)
    add_text(slide, right_left, right_top, Inches(3.7), Inches(0.3),
             "关键假设", SIZE_SUBTITLE, BCG_GREEN, bold=True)

    assumptions = [
        ("内容毛利率", "65%"),
        ("衍生品毛利率", "45%"),
        ("授权毛利率", "95%"),
        ("ROI 倍数", "5.6×"),
        ("回本周期", "Y2 末"),
    ]
    ay = right_top + Inches(0.4)
    for k, v in assumptions:
        add_rect(slide, right_left, ay, Inches(3.7), Inches(0.55), BCK_GREY_BG)
        add_text(slide, right_left + Inches(0.15), ay + Inches(0.12), Inches(2), Inches(0.3),
                 k, SIZE_BODY, BCG_DARK)
        add_text(slide, right_left + Inches(2.0), ay + Inches(0.08), Inches(1.5), Inches(0.4),
                 v, 16, BCG_GREEN, bold=True)
        ay += Inches(0.65)

    # 现金流条
    cf_top = Inches(5.5)
    add_text(slide, Inches(0.4), cf_top, Inches(12.5), Inches(0.3),
             "现金流节奏", SIZE_SUBTITLE, BCG_GREEN, bold=True)

    cf_data = [
        ("Y1", -0.5, MCK_ACCENT_RED, "投入期\n净亏 ¥0.5 亿"),
        ("Y2", 5.5, BCG_GREEN_LIGHT, "爬坡期\n净利 ¥5.5 亿"),
        ("Y3", 12.0, BCG_GREEN, "收获期\n净利 ¥12 亿"),
    ]
    cx = Inches(0.4)
    cw = Inches(4.1)
    cgap = Inches(0.15)
    cy = cf_top + Inches(0.4)
    for label, val, color, desc in cf_data:
        add_rect(slide, cx, cy, cw, Inches(1.3), BCK_GREY_BG)
        add_rect(slide, cx, cy, Inches(0.15), Inches(1.3), color)
        add_text(slide, cx + Inches(0.3), cy + Inches(0.1), cw - Inches(0.4), Inches(0.4),
                 label, 18, color, bold=True)
        add_text(slide, cx + Inches(0.3), cy + Inches(0.5), cw - Inches(0.4), Inches(0.4),
                 f"¥{val} 亿", 14, BCG_DARK, bold=True)
        add_text(slide, cx + Inches(0.3), cy + Inches(0.85), cw - Inches(0.4), Inches(0.4),
                 desc, SIZE_CAPTION, BCK_GREY)
        cx += cw + cgap

    add_footer(slide, 9)


# ====================================================================
# Page 10: 风险与对策
# ====================================================================
def page_10_risk(prs):
    slide = new_slide(prs)
    add_action_title(
        slide,
        "四大关键风险已有成熟对策，建议设立「红楼梦 IP 守护委员会」统筹治理"
    )

    # 风险表
    headers = ["风险", "概率", "影响", "对策"]
    rows = [
        ("1. 改编争议\n（红学家批评）", "中", "高",
         "组建「红学顾问委员会」（30+ 位红学家 + 文化学者），所有重大改编需顾问会过审"),
        ("2. 版权集中\n（衍生侵权）", "中", "中",
         "公版确认 + 中外双版权预登记 + 主动监测侵权，侵权必诉"),
        ("3. 监管合规\n（古装剧配额）", "低", "高",
         "提前备案 + 内容审查前置，建立合规快审通道"),
        ("4. 全球化失败\n（文化折扣）", "中", "中",
         "先东南亚 → 再日韩 → 最后欧美；本地化包装（配音、字幕、文化符号适配）"),
    ]
    add_table(slide, Inches(0.4), Inches(1.4), Inches(12.5), Inches(3.5),
              headers, rows, font_size=10)

    # 治理机制
    gov_top = Inches(5.2)
    add_rect(slide, Inches(0.4), gov_top, Inches(12.5), Inches(1.5), BCG_GREEN_BG)
    add_text(slide, Inches(0.6), gov_top + Inches(0.1), Inches(5), Inches(0.3),
             "★ 治理机制建议：设立「红楼梦 IP 守护委员会」",
             14, BCG_GREEN, bold=True)

    # 委员会构成
    members = [
        ("红学家", "10 人", "学术权威把关"),
        ("商业专家", "5 人", "商业化决策"),
        ("法务", "3 人", "版权与合规"),
        ("政府关系", "2 人", "政策对接"),
    ]
    mx = Inches(0.6)
    mw = Inches(2.9)
    mgap = Inches(0.1)
    my = gov_top + Inches(0.5)
    for name, count, role in members:
        add_rect(slide, mx, my, mw, Inches(0.9), BCG_WHITE)
        add_text(slide, mx + Inches(0.15), my + Inches(0.1), mw - Inches(0.3), Inches(0.3),
                 name, SIZE_BODY, BCG_DARK, bold=True)
        add_text(slide, mx + Inches(0.15), my + Inches(0.4), mw - Inches(0.3), Inches(0.3),
                 count, 14, BCG_GREEN, bold=True)
        add_text(slide, mx + Inches(0.15), my + Inches(0.65), mw - Inches(0.3), Inches(0.3),
                 role, SIZE_CAPTION, BCK_GREY)
        mx += mw + mgap

    add_footer(slide, 10)


# ====================================================================
# Page 11: Next Steps
# ====================================================================
def page_11_next(prs):
    slide = new_slide(prs)
    add_action_title(
        slide,
        "建议立即启动 3 项关键动作，6 个月内完成核心决策，"
        "请求批准 ¥800 万项目预算"
    )

    # 三个时间阶段
    stages = [
        ("立即启动", "本月内", BCG_GREEN,
         [("①", "组建「IP 守护委员会」", "15 人 · 红学家+商业+法务"),
          ("②", "启动视觉资产盘点", "与中央美院合作 · 6 周"),
          ("③", "启动用户调研", "3000 样本 · 6 周完成")]),
        ("3 个月内", "Q3-Q4 2026", MCK_GOLD,
         [("④", "完成动画剧集剧本大纲", "30 集大纲 · 红学顾问会审"),
          ("⑤", "启动衍生品 1.0 设计", "50 SKU · 春节前上市"),
          ("⑥", "完成法律合规预审", "版权登记 + 监管沟通")]),
        ("6 个月内", "Q4 2026 - Q1 2027", BCG_GREEN_LIGHT,
         [("⑦", "董事会决策", "批准 ¥5 亿投资"),
          ("⑧", "启动动画制作", "与顶级动画公司签约"),
          ("⑨", "全球发行合作", "Netflix / 迪士尼 + 谈判")]),
    ]
    card_w = Inches(4.1)
    card_h = Inches(4.5)
    start_x = Inches(0.4)
    gap = Inches(0.15)
    top = Inches(1.4)

    for i, (title, period, color, items) in enumerate(stages):
        x = start_x + i * (card_w + gap)
        # 卡片底
        add_rect(slide, x, top, card_w, card_h, BCK_GREY_BG)
        # 顶部色条
        add_rect(slide, x, top, card_w, Inches(0.7), color)
        add_text(slide, x + Inches(0.2), top + Inches(0.05), card_w - Inches(0.4), Inches(0.3),
                 title, SIZE_BODY, BCG_WHITE, bold=True)
        add_text(slide, x + Inches(0.2), top + Inches(0.35), card_w - Inches(0.4), Inches(0.3),
                 period, 12, BCG_WHITE)
        # 任务
        item_y = top + Inches(0.9)
        for num, task, target in items:
            add_text(slide, x + Inches(0.2), item_y, Inches(0.4), Inches(0.4),
                     num, 14, color, bold=True)
            add_text(slide, x + Inches(0.6), item_y, card_w - Inches(0.8), Inches(0.3),
                     task, SIZE_BODY, BCG_DARK, bold=True)
            add_text(slide, x + Inches(0.6), item_y + Inches(0.3), card_w - Inches(0.8), Inches(0.3),
                     target, SIZE_CAPTION, BCK_GREY)
            item_y += Inches(0.95)

    # 决策请求
    dr_top = Inches(6.1)
    add_rect(slide, Inches(0.4), dr_top, Inches(12.5), Inches(0.7), MCK_GOLD_BG)
    add_text(slide, Inches(0.6), dr_top + Inches(0.15), Inches(3), Inches(0.4),
             "★ 决策请求", 14, MCK_GOLD, bold=True)
    add_text(slide, Inches(3.0), dr_top + Inches(0.15), Inches(9.5), Inches(0.4),
             "批准 ¥800 万项目预算，立即启动 ①②③；3 个月内提请董事会决议 ¥5 亿投资",
             12, BCG_DARK, bold=True)

    add_footer(slide, 11)


# ====================================================================
# 主流程
# ====================================================================
def main():
    prs = Presentation()
    prs.slide_width = Inches(SLIDE_W)
    prs.slide_height = Inches(SLIDE_H)

    print("🔨 正在构建 BCG 风格 PPT ...")
    page_01_cover(prs);    print("  ✓ Page 01 封面")
    page_02_exec(prs);     print("  ✓ Page 02 Executive Summary")
    page_03_market(prs);   print("  ✓ Page 03 市场规模与增长")
    page_04_user(prs);     print("  ✓ Page 04 用户画像")
    page_05_pillars(prs);  print("  ✓ Page 05 三大战略支柱")
    page_06_benchmark(prs);print("  ✓ Page 06 行业对标案例")
    page_07_swot(prs);     print("  ✓ Page 07 SWOT 分析")
    page_08_roadmap(prs);  print("  ✓ Page 08 实施路径")
    page_09_finance(prs);  print("  ✓ Page 09 财务预测")
    page_10_risk(prs);     print("  ✓ Page 10 风险与对策")
    page_11_next(prs);     print("  ✓ Page 11 Next Steps")

    out_dir = os.path.join(os.path.dirname(__file__), "output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "红楼梦_BCG_IP商业化.pptx")
    prs.save(out_path)

    size_kb = os.path.getsize(out_path) / 1024
    print(f"\n✅ 完工！文件：{out_path}")
    print(f"   大小：{size_kb:.1f} KB")
    print(f"   页数：{TOTAL_PAGES}")


if __name__ == "__main__":
    main()
"""
build_full_deck.py —— 《红楼梦》× 麦肯锡风格 · 14 页完整 PPT
========================================================
结构(借鉴麦肯锡"金字塔原理"):
  Page 01  封面
  Page 02  执行摘要(SCQA)
  Page 03  MECE 衰亡因子
  Page 04  家族架构图
  Page 05  价值链
  Page 06  波特五力
  Page 07  现金流诊断
  Page 08  关键转折:元春省亲
  Page 09  人物利益相关者矩阵
  Page 10  王熙凤:职业经理人困局
  Page 11  BCG 业务矩阵
  Page 12  PEST 外因
  Page 13  三条经验教训
  Page 14  附录 / Q&A
"""
import math
import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.dml import MSO_LINE_DASH_STYLE

from theme import (
    MCK_BLUE, MCK_BLUE_LIGHT, MCK_BLUE_BG,
    MCK_GREY, MCK_GREY_LIGHT, MCK_GREY_BG, MCK_WHITE, MCK_BLACK,
    MCK_ACCENT_RED, MCK_GOLD, MCK_GOLD_BG,
    COLOR_CORE, COLOR_INNER, COLOR_MID, COLOR_OUTER,
    SIZE_TITLE, SIZE_SUBTITLE, SIZE_BODY, SIZE_CAPTION, SIZE_NODE, SIZE_NODE_LBL,
    set_cn_font, FONT_CN,
)

# ====================================================================
# 公共:画布与基础组件
# ====================================================================
SLIDE_W, SLIDE_H = 13.333, 7.5
TOTAL_PAGES = 14


def new_slide(prs):
    return prs.slides.add_slide(prs.slide_layouts[6])  # blank


# --------- 基础形状 helpers ---------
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


def add_paragraphs(slide, left, top, width, height, paragraphs, default_size=SIZE_BODY,
                    default_color=MCK_GREY, line_spacing=1.3):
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


def add_line(slide, x1, y1, x2, y2, color=MCK_GREY_LIGHT, width=0.75, dash=False):
    line = slide.shapes.add_connector(1, x1, y1, x2, y2)
    line.line.color.rgb = color
    line.line.width = Pt(width)
    if dash:
        line.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    return line


def add_rect(slide, left, top, width, height, fill_color=None, line_color=None,
             line_width=0.5):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
    if fill_color is not None:
        shape.fill.solid()
        shape.fill.fore_color.rgb = fill_color
    else:
        shape.fill.background()
    if line_color is not None:
        shape.line.color.rgb = line_color
        shape.line.width = Pt(line_width)
    else:
        shape.line.fill.background()
    shape.shadow.inherit = False
    return shape


def add_node(slide, cx, cy, radius, name, fill_color, font_color=MCK_WHITE, size=SIZE_NODE):
    r = Inches(radius)
    shape = slide.shapes.add_shape(MSO_SHAPE.OVAL, cx - r, cy - r, r*2, r*2)
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    shape.line.color.rgb = fill_color
    tb = shape.text_frame
    tb.margin_left = Pt(0); tb.margin_right = Pt(0)
    tb.margin_top = Pt(0); tb.margin_bottom = Pt(0)
    tb.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tb.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    run = p.add_run()
    run.text = name
    set_cn_font(run, size, font_color, bold=True)
    return shape


def add_label(slide, x, y, w, h, text, size, color, bold=False,
              align=PP_ALIGN.CENTER, bg_color=MCK_WHITE):
    """带白底的标签"""
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, w, h)
    bg.fill.solid()
    bg.fill.fore_color.rgb = bg_color
    bg.line.color.rgb = bg_color
    bg.shadow.inherit = False
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.margin_left = Pt(1); tf.margin_right = Pt(1)
    tf.margin_top = Pt(0); tf.margin_bottom = Pt(0)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    set_cn_font(run, size, color, bold)
    return tb


def draw_dashed_ring(slide, cx, cy, r_inch, color=MCK_GREY_LIGHT, width=0.5, n=72):
    """用多段直线段逼近虚线圆环"""
    pts = []
    for i in range(n+1):
        theta = 2*math.pi*i/n
        pts.append((cx + r_inch*math.cos(theta), cy + r_inch*math.sin(theta)))
    for i in range(n):
        add_line(slide, Inches(pts[i][0]), Inches(pts[i][1]),
                 Inches(pts[i+1][0]), Inches(pts[i+1][1]),
                 color=color, width=width, dash=True)


# --------- 公共 header / footer ---------
def add_header(slide, page_num, title, subtitle=None, show_page_num=True):
    """统一 header:Action Title + 蓝色短粗线 + 副标题 + 右上角页码"""
    add_text(slide, Inches(0.5), Inches(0.3), Inches(11.0), Inches(0.5),
             title, size=SIZE_TITLE, color=MCK_BLUE, bold=True)
    add_line(slide, Inches(0.5), Inches(0.85), Inches(2.0), Inches(0.85),
             color=MCK_BLUE, width=2.5)
    if subtitle:
        add_text(slide, Inches(0.5), Inches(0.95), Inches(11.0), Inches(0.4),
                 subtitle, size=SIZE_SUBTITLE, color=MCK_GREY)
    if show_page_num:
        add_text(slide, Inches(11.8), Inches(0.3), Inches(1.3), Inches(0.3),
                 f"{page_num} / {TOTAL_PAGES}", size=8, color=MCK_GREY, align=PP_ALIGN.RIGHT)


def add_footer(slide, source="曹雪芹《红楼梦》· 整理:咨询视角解读", left_label=None):
    """统一 footer:分隔线 + 来源 + 左侧可选标签"""
    add_line(slide, Inches(0.5), Inches(7.05), Inches(12.8), Inches(7.05),
             color=MCK_GREY_LIGHT, width=0.5)
    if left_label:
        add_text(slide, Inches(0.5), Inches(7.15), Inches(7.0), Inches(0.3),
                 left_label, size=8, color=MCK_GREY, bold=True)
        add_text(slide, Inches(7.0), Inches(7.15), Inches(5.5), Inches(0.3),
                 source, size=8, color=MCK_GREY)
    else:
        add_text(slide, Inches(0.5), Inches(7.15), Inches(12.3), Inches(0.3),
                 source, size=8, color=MCK_GREY)


# ====================================================================
# Page 01 — 封面
# ====================================================================
def add_page_01_cover(prs):
    s = new_slide(prs)
    # 左侧装饰条(红色细线)
    add_rect(s, Inches(0.0), Inches(0.0), Inches(0.3), Inches(SLIDE_H),
             fill_color=MCK_ACCENT_RED)
    # 右上角小标识
    add_text(s, Inches(11.5), Inches(0.4), Inches(1.5), Inches(0.3),
             "MCKINSEY × 红楼梦", size=9, color=MCK_GREY,
             align=PP_ALIGN.RIGHT, bold=True)

    # 主标题
    add_text(s, Inches(0.8), Inches(2.4), Inches(11.7), Inches(1.2),
             "《红楼梦》", size=60, color=MCK_BLUE, bold=True)
    add_text(s, Inches(0.8), Inches(3.5), Inches(11.7), Inches(0.8),
             "× 麦肯锡方法论", size=32, color=MCK_GREY, bold=True)

    # 蓝色装饰线
    add_line(s, Inches(0.8), Inches(4.5), Inches(3.5), Inches(4.5),
             color=MCK_BLUE, width=3.0)

    # 副标题
    add_text(s, Inches(0.8), Inches(4.8), Inches(11.7), Inches(0.6),
             "一个家族企业的兴亡启示录", size=22, color=MCK_BLUE, bold=True)

    # Tag line
    add_text(s, Inches(0.8), Inches(5.5), Inches(11.7), Inches(0.4),
             "用战略咨询框架重读中国古典小说的巅峰之作", size=14, color=MCK_GREY)

    # 右下角作者/版本
    add_text(s, Inches(8.5), Inches(6.7), Inches(4.5), Inches(0.3),
             "整理:咨询视角解读  ·  v1.0", size=9, color=MCK_GREY,
             align=PP_ALIGN.RIGHT)

    # 底部四个 framework 标签
    frameworks = ["MECE", "SCQA", "波特五力", "BCG 矩阵"]
    fx_start = 0.8
    for i, f in enumerate(frameworks):
        x = Inches(fx_start + i * 2.0)
        add_rect(s, x, Inches(6.5), Inches(1.8), Inches(0.35),
                 fill_color=MCK_GREY_BG, line_color=MCK_GREY_LIGHT)
        add_text(s, x, Inches(6.5), Inches(1.8), Inches(0.35),
                 f, size=10, color=MCK_BLUE, align=PP_ALIGN.CENTER, bold=True)


# ====================================================================
# Page 02 — 执行摘要(SCQA)
# ====================================================================
def add_page_02_scqa(prs):
    s = new_slide(prs)
    add_header(s, 2, "执行摘要:贾府在 30 年内由盛转衰,根因是治理 + 财务 + 政策的三因叠加",
               "SCQA 框架:先建立共识(Situation),再揭示冲突(Complication),抛出关键问题(Question),给出答案(Answer)")

    # 4 个方框,2x2 排列
    boxes = [
        ("S", "情境 Situation",
         "贾府在鼎盛期:", [
            "·  家族人口 500+,仆役数百",
            "·  年入田租 3,000-5,000 两白银",
            "·  与王、史、薛三家互为姻亲",
            "·  元春封妃,皇恩正隆",
         ]),
        ("C", "冲突 Complication",
         "然而繁华之下:", [
            "·  田租连年下降(灾年+佃农流失)",
            "·  月例支出刚性,只增不减",
            "·  抄家风声日紧,官场依附松动",
            "·  5 年内出现持续性现金流缺口",
         ]),
        ("Q", "问题 Question",
         "关键问题:", [
            "·  衰亡根因是「家运」「道德」,",
            "   还是可治理的经营失败?",
            "·  如果是后者,是否本可避免?",
            "·  对今天的家族企业有何镜鉴?",
         ]),
        ("A", "答案 Answer",
         "本报告核心结论:", [
            "·  治理失序:权责不清 + 监督缺失",
            "·  财务失衡:收入单一 + 支出刚性",
            "·  政策风险:依附皇权 + 无对冲",
            "·  三因 MECE 互不重叠,合起来穷尽",
         ]),
    ]
    # 4 个角:0=左上(S), 1=右上(C), 2=左下(Q), 3=右下(A)
    positions = [
        (0.5, 1.7),  # S 左上
        (6.85, 1.7), # C 右上
        (0.5, 4.4),  # Q 左下
        (6.85, 4.4), # A 右下
    ]
    colors = [MCK_BLUE, MCK_GOLD, MCK_GREY, MCK_ACCENT_RED]
    for (letter, title, lead, items), (x, y), color in zip(boxes, positions, colors):
        # 卡片底色
        add_rect(s, Inches(x), Inches(y), Inches(6.0), Inches(2.5),
                 fill_color=MCK_WHITE, line_color=color, line_width=1.5)
        # 左侧大字
        add_text(s, Inches(x+0.15), Inches(y+0.15), Inches(0.9), Inches(0.9),
                 letter, size=44, color=color, bold=True)
        # 标题
        add_text(s, Inches(x+1.1), Inches(y+0.18), Inches(4.5), Inches(0.4),
                 title, size=14, color=color, bold=True)
        # lead
        add_text(s, Inches(x+1.1), Inches(y+0.55), Inches(4.7), Inches(0.3),
                 lead, size=10, color=MCK_GREY)
        # bullet items
        for j, item in enumerate(items):
            add_text(s, Inches(x+1.1), Inches(y+0.95 + j*0.32), Inches(4.7), Inches(0.3),
                     item, size=10, color=MCK_BLACK)

    # 底部 takeaway
    add_rect(s, Inches(0.5), Inches(6.45), Inches(12.3), Inches(0.5),
             fill_color=MCK_BLUE)
    add_text(s, Inches(0.7), Inches(6.5), Inches(12.0), Inches(0.4),
             "▌ 核心论点:贾府衰亡不是「气数」,而是可诊断、可避免的经营失败。",
             size=12, color=MCK_WHITE, bold=True)

    add_footer(s, left_label="01 · 概述层")


# ====================================================================
# Page 03 — MECE 衰亡因子
# ====================================================================
def add_page_03_mece(prs):
    s = new_slide(prs)
    add_header(s, 3, "衰亡因子:MECE 拆解,三大维度互不重叠、合起来穷尽",
               "Mutually Exclusive, Collectively Exhaustive — 避免遗漏,避免重复")

    # 顶部:根因
    root_x, root_y, root_w, root_h = 4.5, 1.7, 4.3, 0.7
    add_rect(s, Inches(root_x), Inches(root_y), Inches(root_w), Inches(root_h),
             fill_color=MCK_BLUE)
    add_text(s, Inches(root_x), Inches(root_y), Inches(root_w), Inches(root_h),
             "贾府衰亡的根因", size=18, color=MCK_WHITE, align=PP_ALIGN.CENTER,
             bold=True, anchor=MSO_ANCHOR.MIDDLE)

    # 三条分叉线
    branches = [
        (root_x + 0.7, root_y + root_h, 2.2, 2.2),  # 左
        (root_x + 2.15, root_y + root_h, 4.5, 2.2), # 中
        (root_x + 3.6, root_y + root_h, 6.8, 2.2),  # 右
    ]
    for bx, by, tx, ty in branches:
        add_line(s, Inches(bx), Inches(by), Inches(tx), Inches(ty),
                 color=MCK_GREY, width=1.5)

    # 三个一级根因
    causes = [
        ("治理失序", MCK_BLUE_LIGHT, [
            "权责不清:凤姐代管 vs 贾琏名义",
            "后继无人:贾珍纨绔、贾琏无能",
            "内部倾轧:嫡庶之争、婆媳矛盾",
            "审计缺失:账目混乱、贪腐难查",
        ]),
        ("财务失衡", MCK_GOLD, [
            "收入单一:仅靠田租,无新业务",
            "支出刚性:月例只增不减",
            "坐吃山空:无资本积累",
            "投资错配:元春省亲耗空积蓄",
        ]),
        ("政策风险", MCK_ACCENT_RED, [
            "皇权依附:一荣俱荣,一损俱损",
            "政治站队:四大家族绑定",
            "白银外流:经济周期下行",
            "抄家窗口:政策突然转向",
        ]),
    ]
    cw, ch = 4.0, 3.3
    for i, (title, color, items) in enumerate(causes):
        x = 0.7 + i * 4.3
        y = 3.0
        # 标题框
        add_rect(s, Inches(x), Inches(y), Inches(cw), Inches(0.7),
                 fill_color=color)
        add_text(s, Inches(x), Inches(y), Inches(cw), Inches(0.7),
                 f"0{i+1}  {title}", size=18, color=MCK_WHITE,
                 align=PP_ALIGN.CENTER, bold=True, anchor=MSO_ANCHOR.MIDDLE)
        # 详情
        add_rect(s, Inches(x), Inches(y+0.7), Inches(cw), Inches(2.6),
                 fill_color=MCK_WHITE, line_color=color, line_width=1.0)
        for j, item in enumerate(items):
            add_text(s, Inches(x+0.2), Inches(y+0.9 + j*0.55), Inches(cw-0.3), Inches(0.5),
                     "·  " + item, size=10.5, color=MCK_BLACK)

    add_footer(s, left_label="02 · 诊断层")


# ====================================================================
# Page 04 — 家族架构图
# ====================================================================
def add_page_04_org(prs):
    s = new_slide(prs)
    add_header(s, 4, "贾府组织架构:四代同堂的权力矩阵",
               "宁国府 + 荣国府「一荣俱荣」,但内部权力分散、决策链条冗长")

    # 顶层:贾府
    add_rect(s, Inches(5.65), Inches(1.65), Inches(2.0), Inches(0.6),
             fill_color=MCK_BLUE)
    add_text(s, Inches(5.65), Inches(1.65), Inches(2.0), Inches(0.6),
             "贾  府", size=16, color=MCK_WHITE, align=PP_ALIGN.CENTER,
             bold=True, anchor=MSO_ANCHOR.MIDDLE)

    # 第二层:宁国府 + 荣国府
    add_line(s, Inches(6.65), Inches(2.25), Inches(3.0), Inches(2.7),
             color=MCK_GREY, width=1.5)
    add_line(s, Inches(6.65), Inches(2.25), Inches(10.3), Inches(2.7),
             color=MCK_GREY, width=1.5)

    add_rect(s, Inches(2.0), Inches(2.7), Inches(2.0), Inches(0.6),
             fill_color=MCK_BLUE_LIGHT)
    add_text(s, Inches(2.0), Inches(2.7), Inches(2.0), Inches(0.6),
             "宁国府", size=14, color=MCK_WHITE, align=PP_ALIGN.CENTER,
             bold=True, anchor=MSO_ANCHOR.MIDDLE)
    add_rect(s, Inches(9.3), Inches(2.7), Inches(2.0), Inches(0.6),
             fill_color=MCK_BLUE_LIGHT)
    add_text(s, Inches(9.3), Inches(2.7), Inches(2.0), Inches(0.6),
             "荣国府", size=14, color=MCK_WHITE, align=PP_ALIGN.CENTER,
             bold=True, anchor=MSO_ANCHOR.MIDDLE)

    # 第三层:各家主
    add_line(s, Inches(3.0), Inches(3.3), Inches(2.4), Inches(3.7),
             color=MCK_GREY, width=1.0)
    add_line(s, Inches(3.0), Inches(3.3), Inches(3.6), Inches(3.7),
             color=MCK_GREY, width=1.0)
    add_line(s, Inches(10.3), Inches(3.3), Inches(9.7), Inches(3.7),
             color=MCK_GREY, width=1.0)
    add_line(s, Inches(10.3), Inches(3.3), Inches(10.9), Inches(3.7),
             color=MCK_GREY, width=1.0)

    nodes_l3 = [
        (2.0, "贾敬(出家)", MCK_GREY, "宁府名义族长"),
        (3.6, "贾珍", MCK_GOLD, "宁府当家"),
        (9.0, "贾赦", MCK_GREY, "荣府长子"),
        (10.5, "贾政", MCK_BLUE, "荣府实权"),
    ]
    for x, name, color, role in nodes_l3:
        add_rect(s, Inches(x), Inches(3.7), Inches(1.6), Inches(0.5),
                 fill_color=color, line_color=color)
        add_text(s, Inches(x), Inches(3.7), Inches(1.6), Inches(0.5),
                 name, size=11, color=MCK_WHITE, align=PP_ALIGN.CENTER,
                 bold=True, anchor=MSO_ANCHOR.MIDDLE)
        add_text(s, Inches(x-0.1), Inches(4.2), Inches(1.8), Inches(0.25),
                 role, size=8, color=MCK_GREY, align=PP_ALIGN.CENTER)

    # 第四层:子辈
    children = [
        (2.6, "贾蓉", MCK_GREY_LIGHT),
        (4.0, "贾惜春", MCK_GREY_LIGHT),
        (9.0, "贾琏 + 凤姐", MCK_GOLD),
        (10.5, "贾珠(亡) · 宝玉 · 探春 · 迎春", MCK_BLUE_LIGHT),
    ]
    for x, name, color in children:
        add_line(s, Inches(x+0.6), Inches(4.45), Inches(x+0.6), Inches(4.85),
                 color=MCK_GREY_LIGHT, width=0.8, dash=True)
        add_rect(s, Inches(x), Inches(4.85), Inches(1.6), Inches(0.5),
                 fill_color=MCK_WHITE, line_color=color, line_width=1.0)
        add_text(s, Inches(x), Inches(4.85), Inches(1.6), Inches(0.5),
                 name, size=9, color=color, align=PP_ALIGN.CENTER,
                 bold=True, anchor=MSO_ANCHOR.MIDDLE)

    # 右侧关键洞察面板
    add_rect(s, Inches(0.5), Inches(5.7), Inches(12.3), Inches(1.25),
             fill_color=MCK_BLUE_BG, line_color=MCK_BLUE_LIGHT)
    add_text(s, Inches(0.7), Inches(5.8), Inches(12.0), Inches(0.3),
             "▌ 三大治理结构性问题", size=11, color=MCK_BLUE, bold=True)
    issues = [
        "  ① 决策权分散:贾母(太君)→ 王夫人 → 凤姐 三层代理,信息失真严重",
        "  ② 审计真空:宁府贾珍与荣府账目长期分立,无独立审计职能",
        "  ③ 继承人缺失:贾珠早亡、贾琏无能、宝玉厌仕,第三代无合格接班人",
    ]
    for i, iss in enumerate(issues):
        add_text(s, Inches(0.7), Inches(6.1 + i*0.27), Inches(12.0), Inches(0.27),
                 iss, size=9.5, color=MCK_BLACK)

    add_footer(s, left_label="03 · 诊断层")


# ====================================================================
# Page 05 — 价值链
# ====================================================================
def add_page_05_value_chain(prs):
    s = new_slide(prs)
    add_header(s, 5, "贾府价值链:从地租到抄家,价值在「营销事件」处崩塌",
               "波特价值链分析 + 利润池拆解:田租是现金牛,官场是杠杆,月例是固定成本,省亲是黑洞")

    # 5 个环节水平排列
    stages = [
        ("① 田庄地租", "主业 / 现金牛",
         ["收入 3,000-5,000 两/年", "成本:田庄维护 + 佃农管理", "净利率约 40%"],
         MCK_BLUE, "+ 2,000"),
        ("② 官场寻租", "辅业 / 明星",
         ["元春封妃 → 庇护", "灰色收入(纳捐、诉讼)", "非市场化、高风险"],
         MCK_BLUE_LIGHT, "+ 不确定"),
        ("③ 家族月例", "成本中心 / 刚性",
         ["月支出 800+ 两", "贾母、王夫人、凤姐三档", "只增不减,无 KPI"],
         MCK_GOLD, "- 1,200"),
        ("④ 元春省亲", "营销事件 / 黑洞",
         ["单次耗资数万两(≈5-10 年积蓄)", "实际收益:0", "ROI 极负"],
         MCK_ACCENT_RED, "- 30,000"),
        ("⑤ 抄家终局", "终局 / 清零",
         ["财产充公", "子孙流散", "价值链彻底断裂"],
         MCK_BLACK, "= 0"),
    ]

    box_w, box_h, gap = 2.3, 3.5, 0.15
    start_x = 0.5
    for i, (name, role, details, color, value) in enumerate(stages):
        x = start_x + i * (box_w + gap)
        y = 1.7
        # 顶部色块
        add_rect(s, Inches(x), Inches(y), Inches(box_w), Inches(0.55),
                 fill_color=color)
        add_text(s, Inches(x), Inches(y), Inches(box_w), Inches(0.55),
                 name, size=12, color=MCK_WHITE, align=PP_ALIGN.CENTER,
                 bold=True, anchor=MSO_ANCHOR.MIDDLE)
        # 角色标签
        add_text(s, Inches(x), Inches(y+0.6), Inches(box_w), Inches(0.3),
                 role, size=9, color=MCK_GREY, align=PP_ALIGN.CENTER)
        # 详情
        for j, d in enumerate(details):
            add_text(s, Inches(x+0.1), Inches(y+1.0 + j*0.5), Inches(box_w-0.2), Inches(0.45),
                     d, size=9, color=MCK_BLACK)
        # 价值标识
        add_rect(s, Inches(x), Inches(y+box_h-0.5), Inches(box_w), Inches(0.5),
                 fill_color=MCK_GREY_BG)
        add_text(s, Inches(x), Inches(y+box_h-0.5), Inches(box_w), Inches(0.5),
                 value + " 两", size=13, color=color, align=PP_ALIGN.CENTER,
                 bold=True, anchor=MSO_ANCHOR.MIDDLE)
        # 箭头(不是最后一个)
        if i < len(stages) - 1:
            ax = x + box_w
            ay = y + box_h/2
            # 用一个三角形表示
            arr = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW,
                                      Inches(ax), Inches(ay-0.08),
                                      Inches(gap+0.05), Inches(0.16))
            arr.fill.solid()
            arr.fill.fore_color.rgb = MCK_GREY
            arr.line.fill.background()
            arr.shadow.inherit = False

    # 底部 takeaway
    add_rect(s, Inches(0.5), Inches(5.7), Inches(12.3), Inches(1.25),
             fill_color=MCK_BLUE_BG, line_color=MCK_BLUE_LIGHT)
    add_text(s, Inches(0.7), Inches(5.8), Inches(12.0), Inches(0.3),
             "▌ 价值链三大洞见", size=11, color=MCK_BLUE, bold=True)
    insights = [
        "  ① 价值链高度依赖单一收入源(田租),多元化失败 — 没有第二增长曲线",
        "  ② 元春省亲是典型的「为营销耗空积蓄」,账面价值为负,案例可对标恒大汽车式大跃进",
        "  ③ 抄家是政策风险「显性化」的终局,所有价值链环节同时归零",
    ]
    for i, ins in enumerate(insights):
        add_text(s, Inches(0.7), Inches(6.1 + i*0.27), Inches(12.0), Inches(0.27),
                 ins, size=9.5, color=MCK_BLACK)

    add_footer(s, left_label="04 · 战略层")


# ====================================================================
# Page 06 — 波特五力
# ====================================================================
def add_page_06_porter(prs):
    s = new_slide(prs)
    add_header(s, 6, "四大家族生态位:波特五力 — 外部环境的结构性挤压",
               "贾府并非孤立企业,而是嵌在「四大家族 + 皇权 + 民间经济」三层生态中")

    # 中心:贾府
    cx, cy = 4.5, 4.1
    add_node(s, Inches(cx), Inches(cy), 0.6, "贾府", MCK_BLUE, size=14)
    add_text(s, Inches(cx-0.7), Inches(cy+0.7), Inches(1.4), Inches(0.25),
             "分析对象", size=8, color=MCK_GREY, align=PP_ALIGN.CENTER)

    # 5 个力的位置(上、右、下、左、右上)
    forces = [
        # (angle_deg, radius, label, role_desc, color, intensity)
        (90,   2.4, "供应商",  "佃农、奴仆、远房亲族",     "议价能力低",  MCK_GREY_LIGHT, "低"),
        (0,    2.4, "客户",    "宫廷、官府、宗族网络",     "议价能力极高", MCK_ACCENT_RED, "高"),
        (-90,  2.4, "替代品",  "寺庙经济、民间钱庄、新兴皇商", "中等",     MCK_GOLD,       "中"),
        (180,  2.4, "新进入者","新贵家族(刘姥姥式)通过联姻跃迁", "中等",  MCK_BLUE_LIGHT, "中"),
        (135,  2.4, "同行竞争","王、史、薛三家 — 一荣俱荣", "低",         MCK_GREY,       "低"),
    ]
    # Actually we need 5 distinct positions. Let me use:
    # 上(Rival): 同业 = 王史薛
    # 右(Customer): 客户 = 宫廷
    # 下(Substitutes): 替代品
    # 左(Suppliers): 供应商
    # 左上(New entrants): 新进入者
    # And one more? Actually 5 forces:
    # 1. 行业竞争 (Rivalry)
    # 2. 新进入者 (Threat of new entrants)
    # 3. 替代品 (Substitutes)
    # 4. 供应商议价 (Supplier power)
    # 5. 客户议价 (Buyer power)
    # Let me place them as:
    # - 上: 同业竞争
    # - 右上: 新进入者
    # - 右下: 替代品
    # - 左下: 供应商
    # - 左上: 客户
    # Hmm or simpler: 5 boxes around center
    pass  # let me redo below

    # 重新设计 5 个力的位置
    forces_positions = [
        # (cx_offset_inch, cy_offset_inch, label, intensity, desc, color)
        ( 0.0, -2.3, "同业竞争", "低", "王、史、薛三家 — 互相绑定,集体沉没", MCK_GREY),
        ( 2.4, -1.2, "新进入者", "中", "新贵家族通过联姻、科举跃迁", MCK_BLUE_LIGHT),
        ( 2.4,  1.2, "客户议价", "高", "宫廷、官府议价能力极强,一句话可抄家", MCK_ACCENT_RED),
        ( 0.0,  2.3, "替代品",   "中", "寺庙经济、民间钱庄分流", MCK_GOLD),
        (-2.4,  0.0, "供应商",   "低", "佃农、奴仆、远房亲族议价能力弱", MCK_GREY_LIGHT),
    ]
    for ox, oy, label, intensity, desc, color in forces_positions:
        # 节点位置
        nx, ny = cx + ox, cy + oy
        # 连线
        add_line(s, Inches(cx), Inches(cy), Inches(nx), Inches(ny),
                 color=MCK_GREY_LIGHT, width=1.0, dash=True)
        # 卡片
        cw, ch = 1.8, 1.0
        add_rect(s, Inches(nx - cw/2), Inches(ny - ch/2), Inches(cw), Inches(ch),
                 fill_color=color, line_color=color)
        add_text(s, Inches(nx - cw/2), Inches(ny - ch/2 + 0.05), Inches(cw), Inches(0.35),
                 label, size=12, color=MCK_WHITE, align=PP_ALIGN.CENTER,
                 bold=True)
        add_text(s, Inches(nx - cw/2), Inches(ny - ch/2 + 0.4), Inches(cw), Inches(0.3),
                 f"强度:{intensity}", size=9, color=MCK_WHITE, align=PP_ALIGN.CENTER)
        # 描述
        add_text(s, Inches(nx - 1.0), Inches(ny + ch/2 + 0.05), Inches(2.0), Inches(0.6),
                 desc, size=8, color=MCK_GREY, align=PP_ALIGN.CENTER)

    # 右下角 takeaway
    add_rect(s, Inches(7.5), Inches(1.7), Inches(5.3), Inches(5.0),
             fill_color=MCK_BLUE_BG, line_color=MCK_BLUE_LIGHT)
    add_text(s, Inches(7.7), Inches(1.85), Inches(5.0), Inches(0.4),
             "▌ 结构性结论", size=14, color=MCK_BLUE, bold=True)
    points = [
        ("客户议价 = 决定生死", "宫廷一句话,即可让价值链归零。这是贾府最大的结构性脆弱点。", MCK_ACCENT_RED),
        ("同业 = 共沉没联盟", "四大家族一荣俱荣、一损俱损,无法靠竞合避险。", MCK_GREY),
        ("替代品 = 长尾蚕食", "寺庙、钱庄在长尾市场分流佃农和存款。", MCK_GOLD),
        ("供应商 = 弱势但有上限", "奴仆无议价能力,但反抗情绪累积。", MCK_GREY_LIGHT),
        ("新进入者 = 联姻博弈", "新贵通过联姻(宝玉)切入,改变生态格局。", MCK_BLUE_LIGHT),
    ]
    for i, (title, desc, color) in enumerate(points):
        y_off = 2.4 + i * 0.85
        add_text(s, Inches(7.7), Inches(y_off), Inches(5.0), Inches(0.3),
                 title, size=10, color=color, bold=True)
        add_text(s, Inches(7.7), Inches(y_off+0.27), Inches(5.0), Inches(0.55),
                 desc, size=9, color=MCK_BLACK)

    add_footer(s, left_label="05 · 战略层")


# ====================================================================
# Page 07 — 现金流诊断
# ====================================================================
def add_page_07_cashflow(prs):
    s = new_slide(prs)
    add_header(s, 7, "现金流诊断:月例支出超过田租收入,5 年内进入死亡螺旋",
               "案例还原:以荣国府为主,核算年化收入与刚性支出,识别现金流断点")

    # 左侧:收入/支出 bar chart(用 shape 自绘)
    chart_x, chart_y, chart_w, chart_h = 0.5, 1.7, 7.5, 4.0
    add_rect(s, Inches(chart_x), Inches(chart_y), Inches(chart_w), Inches(chart_h),
             fill_color=MCK_WHITE, line_color=MCK_GREY_LIGHT)
    add_text(s, Inches(chart_x+0.2), Inches(chart_y+0.1), Inches(chart_w), Inches(0.3),
             "荣国府年化现金流(单位:两白银)", size=11, color=MCK_BLUE, bold=True)

    # 数据
    items = [
        ("田租收入", 4200, MCK_BLUE),
        ("官场灰色", 800, MCK_BLUE_LIGHT),
        ("月例支出", 5400, MCK_ACCENT_RED),
        ("婚丧嫁娶", 1500, MCK_GOLD),
        ("元春省亲", 30000, MCK_BLACK),
    ]
    max_val = max(v for _, v, _ in items)
    bar_left = chart_x + 1.7
    bar_max_w = chart_w - 2.0
    bar_h = 0.42
    bar_gap = 0.12
    y_start = chart_y + 0.7
    for i, (label, val, color) in enumerate(items):
        y = y_start + i * (bar_h + bar_gap)
        # 标签
        add_text(s, Inches(chart_x+0.2), Inches(y-0.05), Inches(1.5), Inches(bar_h+0.1),
                 label, size=10, color=MCK_BLACK, anchor=MSO_ANCHOR.MIDDLE)
        # bar 背景
        add_rect(s, Inches(bar_left), Inches(y), Inches(bar_max_w), Inches(bar_h),
                 fill_color=MCK_GREY_BG, line_color=None)
        # bar 实际
        actual_w = bar_max_w * (val / max_val)
        add_rect(s, Inches(bar_left), Inches(y), Inches(actual_w), Inches(bar_h),
                 fill_color=color, line_color=None)
        # 数值
        add_text(s, Inches(bar_left + actual_w + 0.05), Inches(y-0.05), Inches(2.0), Inches(bar_h+0.1),
                 f"{val:,} 两", size=10, color=color, bold=True, anchor=MSO_ANCHOR.MIDDLE)

    # 收支差额线
    add_text(s, Inches(chart_x+0.2), Inches(chart_y+chart_h-0.4), Inches(chart_w), Inches(0.3),
             "▌ 年化净缺口(不含省亲):约  -1,900 两  /  含元春省亲:约  -32,000 两",
             size=11, color=MCK_ACCENT_RED, bold=True)

    # 右侧:三大诊断
    diag_x = 8.3
    add_rect(s, Inches(diag_x), Inches(1.7), Inches(4.5), Inches(4.0),
             fill_color=MCK_BLUE_BG, line_color=MCK_BLUE_LIGHT)
    add_text(s, Inches(diag_x+0.2), Inches(1.85), Inches(4.0), Inches(0.4),
             "▌ 三大现金流诊断", size=12, color=MCK_BLUE, bold=True)
    diags = [
        ("1. 收入单一", "田租占比 84%,无第二曲线。灾年、佃农流失直接击穿收入。", MCK_BLUE),
        ("2. 支出刚性", "月例只增不减,无 KPI、无降本机制,典型「成本粘性」。", MCK_ACCENT_RED),
        ("3. 黑天鹅事件", "元春省亲一次性消耗 ≈ 5-10 年积蓄,直接击穿净现金。", MCK_GOLD),
    ]
    for i, (t, d, c) in enumerate(diags):
        y_off = 2.3 + i * 1.05
        add_text(s, Inches(diag_x+0.2), Inches(y_off), Inches(4.1), Inches(0.3),
                 t, size=11, color=c, bold=True)
        add_text(s, Inches(diag_x+0.2), Inches(y_off+0.3), Inches(4.1), Inches(0.7),
                 d, size=9.5, color=MCK_BLACK)

    # 底部:对标案例
    add_rect(s, Inches(0.5), Inches(5.9), Inches(12.3), Inches(1.05),
             fill_color=MCK_GREY_BG, line_color=MCK_GREY_LIGHT)
    add_text(s, Inches(0.7), Inches(6.0), Inches(12.0), Inches(0.3),
             "▌ 现代对标案例", size=11, color=MCK_BLUE, bold=True)
    add_text(s, Inches(0.7), Inches(6.3), Inches(12.0), Inches(0.6),
             "  · 恒大:营销驱动 + 多元化失败 + 政策转向 → 现金流断裂,2021 年违约(2.4 万亿债务)\n"
             "  · 贾府:田租单一 + 月例刚性 + 元春省亲黑洞 → 5 年内净现金为负,埋下抄家种子",
             size=9.5, color=MCK_BLACK)

    add_footer(s, left_label="06 · 财务层")


# ====================================================================
# Page 08 — 关键转折:元春省亲
# ====================================================================
def add_page_08_yuanchun(prs):
    s = new_slide(prs)
    add_header(s, 8, "关键转折:元春省亲是「营销事件」还是「财务黑洞」?",
               "一次耗资 ≈ 5-10 年积蓄的省亲,几乎是贾府衰亡的「扳机事件」")

    # 左侧:营销视角
    add_rect(s, Inches(0.5), Inches(1.7), Inches(6.0), Inches(4.0),
             fill_color=MCK_BLUE_BG, line_color=MCK_BLUE, line_width=1.5)
    add_text(s, Inches(0.7), Inches(1.85), Inches(5.5), Inches(0.4),
             "▌ 营销视角:似乎「值得」", size=14, color=MCK_BLUE, bold=True)
    pros = [
        ("品牌曝光", "皇妃回府,普天瞩目,提升家族政治地位"),
        ("皇恩展示", "证明贾府仍是皇帝心腹,威慑政敌"),
        ("宗族凝聚", "四大家族齐聚,强化关系网络"),
        ("资产盘点", "借机大兴土木,改善居住体验"),
    ]
    for i, (t, d) in enumerate(pros):
        y_off = 2.4 + i * 0.7
        add_text(s, Inches(0.9), Inches(y_off), Inches(5.3), Inches(0.3),
                 "✓  " + t, size=11, color=MCK_BLUE, bold=True)
        add_text(s, Inches(0.9), Inches(y_off+0.3), Inches(5.3), Inches(0.4),
                 d, size=9, color=MCK_BLACK)

    # 右侧:财务视角
    add_rect(s, Inches(6.85), Inches(1.7), Inches(6.0), Inches(4.0),
             fill_color=RGBColor(0xFC, 0xEE, 0xEE), line_color=MCK_ACCENT_RED, line_width=1.5)
    add_text(s, Inches(7.05), Inches(1.85), Inches(5.5), Inches(0.4),
             "▌ 财务视角:绝对「不划算」", size=14, color=MCK_ACCENT_RED, bold=True)
    cons = [
        ("现金消耗", "建省亲别墅 + 采买 + 赏赐 ≈ 30,000 两(5-10 年积蓄)"),
        ("机会成本", "若投资新业务,可启动 3-5 个第二增长曲线"),
        ("维护负担", "建后还需日常维护,持续消耗现金流"),
        ("预期错位", "营销效果是「一次性」的,无复利价值"),
    ]
    for i, (t, d) in enumerate(cons):
        y_off = 2.4 + i * 0.7
        add_text(s, Inches(7.25), Inches(y_off), Inches(5.3), Inches(0.3),
                 "✗  " + t, size=11, color=MCK_ACCENT_RED, bold=True)
        add_text(s, Inches(7.25), Inches(y_off+0.3), Inches(5.3), Inches(0.4),
                 d, size=9, color=MCK_BLACK)

    # 底部:决策框架
    add_rect(s, Inches(0.5), Inches(5.9), Inches(12.3), Inches(1.05),
             fill_color=MCK_BLUE, line_color=MCK_BLUE)
    add_text(s, Inches(0.7), Inches(6.0), Inches(12.0), Inches(0.3),
             "▌ 麦肯锡决策框架:大额支出必须过三关 — 战略协同 ✓ / ROI 测算 ✗ / 替代方案 ✗",
             size=12, color=MCK_WHITE, bold=True)
    add_text(s, Inches(0.7), Inches(6.3), Inches(12.0), Inches(0.6),
             "  省亲事件过了「战略」(政治需要)但没过「财务」(ROI 极负)和「替代」(其他低成本维护皇恩方式)。\n"
             "  现代对标:恒大造车(2018-2020)同样是营销大跃进,最终未跑通财务。",
             size=9.5, color=MCK_WHITE)

    add_footer(s, left_label="07 · 转折层")


# ====================================================================
# Page 09 — 人物利益相关者矩阵(原 char_map 移植)
# ====================================================================
def add_page_09_stakeholder(prs):
    s = new_slide(prs)
    add_header(s, 9, "人物利益相关者矩阵:双核驱动 + 三圈层格局",
               "在「芦雪庵联诗」一局中,11 位人物折射出贾府的权力与情感结构")

    # 可视化区域: (0.5, 1.5) - (8.5, 7.0)
    add_rect(s, Inches(0.5), Inches(1.5), Inches(8.0), Inches(5.5),
             fill_color=MCK_WHITE, line_color=MCK_GREY_LIGHT)
    CX, CY = 4.5, 4.15
    draw_dashed_ring(s, CX, CY, 1.2)
    draw_dashed_ring(s, CX, CY, 1.9)
    draw_dashed_ring(s, CX, CY, 2.6)
    add_text(s, Inches(CX+2.6), Inches(CY-0.08), Inches(1.0), Inches(0.2),
             "外圈·边缘层", size=8, color=MCK_GREY)
    add_text(s, Inches(CX+1.9), Inches(CY-0.08), Inches(1.0), Inches(0.2),
             "中圈·权力层", size=8, color=MCK_GREY)
    add_text(s, Inches(CX+1.2), Inches(CY-0.08), Inches(1.0), Inches(0.2),
             "内圈·亲信层", size=8, color=MCK_GREY)

    chars = {
        "宝玉": (CX-0.4, CY,     0.38, COLOR_CORE,  ""),
        "黛玉": (CX+0.4, CY,     0.35, COLOR_CORE,  ""),
        "宝钗": (CX+0.85, CY-0.85, 0.30, COLOR_INNER, "潜在联姻"),
        "湘云": (CX-0.85, CY-0.85, 0.30, COLOR_INNER, "表姐妹"),
        "袭人": (CX-0.85, CY+0.85, 0.28, COLOR_INNER, "贴身丫鬟"),
        "紫鹃": (CX+0.85, CY+0.85, 0.28, COLOR_INNER, "贴身丫鬟"),
        "凤姐": (CX,       CY-1.9,  0.30, COLOR_MID,   "权力中枢"),
        "探春": (CX+1.9,   CY,      0.26, COLOR_MID,   "管家·才女"),
        "李纨": (CX-1.9,   CY,      0.26, COLOR_MID,   "寡嫂·管家"),
        "平儿": (CX,       CY+1.9,  0.26, COLOR_MID,   "凤姐助手"),
        "茗烟": (CX-1.84, CY+1.84, 0.22, COLOR_OUTER, "小厮"),
        "宝琴": (CX+1.84, CY+1.84, 0.22, COLOR_OUTER, "新客"),
        "香菱": (CX+1.84, CY-1.84, 0.22, COLOR_OUTER, "学徒"),
    }
    for name, (cx, cy, r, color, role) in chars.items():
        add_node(s, Inches(cx), Inches(cy), r, name, color, size=10 if r>=0.30 else 9)
        if role:
            add_text(s, Inches(cx-0.5), Inches(cy + r + 0.05), Inches(1.0), Inches(0.18),
                     role, size=7, color=MCK_GREY, align=PP_ALIGN.CENTER)

    add_text(s, Inches(CX-0.6), Inches(CY+0.5), Inches(1.2), Inches(0.18),
             "情感·权力主角", size=7, color=MCK_BLUE, align=PP_ALIGN.CENTER, bold=True)
    add_text(s, Inches(CX+0.3), Inches(CY+0.5), Inches(1.2), Inches(0.18),
             "情感主角", size=7, color=MCK_BLUE, align=PP_ALIGN.CENTER, bold=True)

    # 关系线(7 条关键)
    relationships = [
        ("宝玉", "黛玉", "木石前盟", MCK_ACCENT_RED, False, 2.0, (0, -0.18)),
        ("宝玉", "宝钗", "金玉良缘", MCK_GOLD, True, 1.5, (0.05, -0.18)),
        ("宝玉", "湘云", "兄妹", MCK_BLUE_LIGHT, False, 0.75, (-0.5, -0.08)),
        ("黛玉", "宝钗", "情敌→和解", MCK_GOLD, True, 0.5, (0.55, 0.05)),
        ("凤姐", "平儿", "主仆/妻", MCK_GREY, False, 1.2, (0.35, 0)),
        ("宝钗", "香菱", "师徒", MCK_GREY_LIGHT, False, 0.6, (0.4, 0.15)),
        ("探春", "李纨", "管家搭档", MCK_GREY_LIGHT, True, 0.6, (0, 0.22)),
    ]
    for from_name, to_name, label, color, dash, width, lbl_off in relationships:
        fx, fy, fr, _, _ = chars[from_name]
        tx, ty, tr, _, _ = chars[to_name]
        dx, dy = tx - fx, ty - fy
        dist = math.hypot(dx, dy)
        if dist == 0:
            continue
        ux, uy = dx/dist, dy/dist
        add_line(s, Inches(fx + ux*fr), Inches(fy + uy*fr),
                 Inches(tx - ux*tr), Inches(ty - uy*tr),
                 color=color, width=width, dash=dash)
        midx = (fx + tx) / 2 + lbl_off[0]
        midy = (fy + ty) / 2 + lbl_off[1]
        is_key = color in (MCK_ACCENT_RED, MCK_GOLD)
        add_label(s, Inches(midx-0.42), Inches(midy-0.09), Inches(0.84), Inches(0.18),
                  label, size=6.5, color=color, bold=is_key)

    # 右侧:三大洞见
    RX0, RY0 = 8.85, 1.5
    add_text(s, Inches(RX0), Inches(RY0), Inches(4.3), Inches(0.32),
             "三大核心洞见", size=14, color=MCK_BLUE, bold=True)
    add_line(s, Inches(RX0), Inches(RY0+0.34), Inches(RX0+0.6), Inches(RY0+0.34),
             color=MCK_BLUE, width=2.0)
    insights = [
        ("01", "情感权力与家族权力分离", "黛玉是情感核心却无家族话语权;凤姐掌控运营却游离于情感核心。"),
        ("02", "宝钗:潜在的最大变量", "兼具政治资本(薛家财富/金锁配玉)与情感潜力,后期将撼动双核结构。"),
        ("03", "丫鬟群体:隐性第二决策圈", "袭人、紫鹃、平儿深度介入主子决策——真正的「执行中枢」。"),
    ]
    y = RY0 + 0.55
    for num, title, desc in insights:
        badge = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(RX0), Inches(y), Inches(0.36), Inches(0.36))
        badge.fill.solid(); badge.fill.fore_color.rgb = MCK_BLUE
        badge.line.color.rgb = MCK_BLUE
        tf = badge.text_frame
        tf.margin_left = Pt(0); tf.margin_right = Pt(0)
        tf.margin_top = Pt(0); tf.margin_bottom = Pt(0)
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
        run = p.add_run(); run.text = num
        set_cn_font(run, 11, MCK_WHITE, bold=True)
        add_text(s, Inches(RX0+0.48), Inches(y-0.02), Inches(3.8), Inches(0.32),
                 title, size=12, color=MCK_BLUE, bold=True)
        add_text(s, Inches(RX0+0.48), Inches(y+0.32), Inches(3.8), Inches(1.05),
                 desc, size=10, color=MCK_GREY)
        y += 1.55

    add_footer(s, left_label="08 · 人物层")


# ====================================================================
# Page 10 — 王熙凤:职业经理人困局
# ====================================================================
def add_page_10_wangxifeng(prs):
    s = new_slide(prs)
    add_header(s, 10, "王熙凤:一个被高估的 COO,典型「职业经理人困局」",
               "个人能力顶级,制度约束缺失 — 表面是能人,本质是制度失败")

    # 左侧:个人能力画像
    add_rect(s, Inches(0.5), Inches(1.7), Inches(5.5), Inches(5.0),
             fill_color=MCK_WHITE, line_color=MCK_BLUE, line_width=1.0)
    add_text(s, Inches(0.7), Inches(1.85), Inches(5.1), Inches(0.4),
             "▌ 个人能力画像(可打 90 分)", size=13, color=MCK_BLUE, bold=True)
    skills = [
        ("财务算账", "月例放贷生息,放贷收益可观"),
        ("管理调度", "调度 500+ 仆役,井井有条"),
        ("人际斡旋", "在贾母、王夫人、邢夫人间游走"),
        ("危机处理", "协理宁国府,短时间内整顿"),
    ]
    for i, (t, d) in enumerate(skills):
        y_off = 2.4 + i * 1.05
        # 评分
        add_rect(s, Inches(0.7), Inches(y_off), Inches(0.6), Inches(0.6),
                 fill_color=MCK_BLUE)
        add_text(s, Inches(0.7), Inches(y_off), Inches(0.6), Inches(0.6),
                 f"{90 - i*3}", size=18, color=MCK_WHITE, align=PP_ALIGN.CENTER,
                 bold=True, anchor=MSO_ANCHOR.MIDDLE)
        add_text(s, Inches(1.5), Inches(y_off+0.05), Inches(4.3), Inches(0.3),
                 t, size=12, color=MCK_BLACK, bold=True)
        add_text(s, Inches(1.5), Inches(y_off+0.35), Inches(4.3), Inches(0.55),
                 d, size=9.5, color=MCK_GREY)

    # 右侧:三大困局
    add_rect(s, Inches(6.2), Inches(1.7), Inches(6.5), Inches(5.0),
             fill_color=MCK_BLUE_BG, line_color=MCK_ACCENT_RED, line_width=1.0)
    add_text(s, Inches(6.4), Inches(1.85), Inches(6.0), Inches(0.4),
             "▌ 三大职业经理人困局", size=13, color=MCK_ACCENT_RED, bold=True)
    traps = [
        ("困局 1 ·  越权,无授权边界",
         "代管荣国府,但无正式授权,无 KPI、无审计。  → 短期高效,长期无人制衡。"),
        ("困局 2 ·  利益冲突,无防火墙",
         "放贷本金挪用月例,个人利益凌驾家族利益。  → 经典的「代理人问题」。"),
        ("困局 3 ·  关系网脆弱,无继任者",
         "靠贾母宠信生存,贾母一旦失势,权力瞬间崩塌。  → 个人品牌,无制度品牌。"),
    ]
    for i, (t, d) in enumerate(traps):
        y_off = 2.4 + i * 1.35
        add_text(s, Inches(6.4), Inches(y_off), Inches(6.0), Inches(0.35),
                 t, size=12, color=MCK_ACCENT_RED, bold=True)
        add_text(s, Inches(6.4), Inches(y_off+0.35), Inches(6.0), Inches(0.9),
                 d, size=10, color=MCK_BLACK)

    add_footer(s, left_label="09 · 人物层")


# ====================================================================
# Page 11 — BCG 矩阵
# ====================================================================
def add_page_11_bcg(prs):
    s = new_slide(prs)
    add_header(s, 11, "贾府业务组合:BCG 矩阵的极端案例 — 全是现金牛和问题",
               "四类业务的战略处境:无明星、无问号,典型的「老钱病」组合")

    # BCG 2x2 矩阵
    m_x, m_y, m_w, m_h = 0.8, 1.7, 7.5, 5.0
    # 轴标签
    add_text(s, Inches(m_x), Inches(m_y + m_h + 0.05), Inches(m_w), Inches(0.3),
             "← 相对市场份额低                                            相对市场份额高 →",
             size=9, color=MCK_GREY, align=PP_ALIGN.CENTER)
    add_text(s, Inches(m_x - 0.7), Inches(m_y), Inches(0.5), Inches(m_h),
             "市\n场\n增\n长\n率\n↑", size=8, color=MCK_GREY, align=PP_ALIGN.CENTER)
    add_text(s, Inches(m_x - 0.7), Inches(m_y + m_h), Inches(0.5), Inches(0.3),
             "↓", size=10, color=MCK_GREY, align=PP_ALIGN.CENTER)

    # 4 象限
    quads = [
        # (left_frac, top_frac, color, label, business, strategy)
        (0.5, 0.0, MCK_BLUE_LIGHT, "问号业务", "家族学堂", "投入资源培养下一代,但 ROI 不确定"),
        (0.0, 0.0, MCK_GOLD,       "明星业务", "官场关系", "高增长高份额,但依附皇权,极不稳定"),
        (0.5, 0.5, MCK_GREY_LIGHT, "瘦狗业务", "典当铺", "低增长低份额,无战略价值"),
        (0.0, 0.5, MCK_BLUE,       "现金牛",   "田庄地租", "稳定现金流,但增长已到天花板"),
    ]
    qw, qh = m_w / 2, m_h / 2
    for lf, tf, color, label, biz, strat in quads:
        qx = m_x + lf * m_w
        qy = m_y + tf * m_h
        add_rect(s, Inches(qx), Inches(qy), Inches(qw), Inches(qh),
                 fill_color=MCK_WHITE, line_color=color, line_width=2.0)
        # 象限标题
        add_text(s, Inches(qx+0.1), Inches(qy+0.1), Inches(qw-0.2), Inches(0.3),
                 label, size=11, color=color, bold=True)
        # 业务
        add_text(s, Inches(qx+0.1), Inches(qy+0.4), Inches(qw-0.2), Inches(0.5),
                 biz, size=20, color=color, bold=True, align=PP_ALIGN.CENTER,
                 anchor=MSO_ANCHOR.MIDDLE)
        # 战略
        add_text(s, Inches(qx+0.1), Inches(qy+1.1), Inches(qw-0.2), Inches(1.0),
                 strat, size=10, color=MCK_BLACK, align=PP_ALIGN.CENTER)

    # 右侧:战略结论
    RX0 = 8.6
    add_rect(s, Inches(RX0), Inches(1.7), Inches(4.2), Inches(5.0),
             fill_color=MCK_BLUE_BG, line_color=MCK_BLUE_LIGHT)
    add_text(s, Inches(RX0+0.2), Inches(1.85), Inches(4.0), Inches(0.4),
             "▌ 战略结论", size=13, color=MCK_BLUE, bold=True)
    points = [
        ("无明星业务",
         "官场虽高增长,但依附型、不自主,本质是政策资产,不是市场资产。", MCK_GOLD),
        ("无问号业务",
         "学堂名义上有,实际是装饰。无第二曲线,等于慢性自杀。", MCK_BLUE_LIGHT),
        ("现金牛萎缩",
         "田租看似稳定,实际增长见顶 + 灾年波动 + 佃农流失,5-10 年内将变成瘦狗。", MCK_BLUE),
        ("瘦狗无止损",
         "当铺继续投入,无剥离计划,消耗管理精力。", MCK_GREY_LIGHT),
    ]
    for i, (t, d, c) in enumerate(points):
        y_off = 2.4 + i * 1.0
        add_text(s, Inches(RX0+0.2), Inches(y_off), Inches(4.0), Inches(0.3),
                 t, size=11, color=c, bold=True)
        add_text(s, Inches(RX0+0.2), Inches(y_off+0.3), Inches(4.0), Inches(0.7),
                 d, size=9, color=MCK_BLACK)

    add_footer(s, left_label="10 · 战略层")


# ====================================================================
# Page 12 — PEST 外因
# ====================================================================
def add_page_12_pest(prs):
    s = new_slide(prs)
    add_header(s, 12, "PEST:外部环境如何成为衰亡的「加速器」",
               "Macro-environmental factors:政治、经济、社会、技术四维度的结构性挤压")

    # 2x2 PEST 矩阵
    quads = [
        (0.0, 0.0, "P · 政治", MCK_ACCENT_RED, MCK_GREY_BG,
         "抄家、皇权更迭、四大家族绑定",
         ["·  雍正上台 → 政治清洗",
          "·  元春失势 → 庇护消失",
          "·  站队错误 → 满门连坐",
          "·  抄家:账面价值瞬间归零"]),
        (1.0, 0.0, "E · 经济", MCK_GOLD, MCK_GREY_BG,
         "白银外流、田租下降、通胀",
         ["·  白银大量流入,购买力下降",
          "·  灾年频发,佃农抗租",
          "·  农耕经济无增长动能",
          "·  没有工业化的对冲手段"]),
        (0.0, 1.0, "S · 社会", MCK_BLUE_LIGHT, MCK_GREY_BG,
         "宗族文化崩塌、奴仆反抗",
         ["·  宗族聚居解体,子弟散居",
          "·  奴仆反主(鸳鸯抗婚)",
          "·  主流价值观转向(反封建)",
          "·  科举贬值,读书人无出路"]),
        (1.0, 1.0, "T · 技术", MCK_BLUE, MCK_GREY_BG,
         "农耕时代,无生产力突破",
         ["·  无工业革命红利",
          "·  生产工具 2000 年未变",
          "·  漕运、海运、票号等局部创新",
          "    都被皇权垄断,民间无机会"]),
    ]
    qw, qh = 6.0, 2.4
    for lf, tf, title, color, bg_color, lead, items in quads:
        qx = 0.5 + lf * 6.2
        qy = 1.7 + tf * 2.55
        add_rect(s, Inches(qx), Inches(qy), Inches(qw), Inches(qh),
                 fill_color=MCK_WHITE, line_color=color, line_width=1.5)
        # 标题
        add_rect(s, Inches(qx), Inches(qy), Inches(qw), Inches(0.5),
                 fill_color=color)
        add_text(s, Inches(qx+0.2), Inches(qy), Inches(qw-0.4), Inches(0.5),
                 title, size=14, color=MCK_WHITE, bold=True, anchor=MSO_ANCHOR.MIDDLE)
        # lead
        add_text(s, Inches(qx+0.2), Inches(qy+0.55), Inches(qw-0.4), Inches(0.3),
                 lead, size=10, color=MCK_GREY, bold=True)
        # items
        for j, it in enumerate(items):
            add_text(s, Inches(qx+0.2), Inches(qy+0.9 + j*0.32), Inches(qw-0.4), Inches(0.3),
                     it, size=9, color=MCK_BLACK)

    # 底部:综合判断
    add_rect(s, Inches(0.5), Inches(6.4), Inches(12.3), Inches(0.55),
             fill_color=MCK_BLUE)
    add_text(s, Inches(0.7), Inches(6.5), Inches(12.0), Inches(0.35),
             "▌ 综合判断:PEST 中「P」(政治)是触发器,「E」(经济)是放大器,「S+T」共同削弱抗风险能力",
             size=11, color=MCK_WHITE, bold=True)

    add_footer(s, left_label="11 · 环境层")


# ====================================================================
# Page 13 — 三条经验教训
# ====================================================================
def add_page_13_lessons(prs):
    s = new_slide(prs)
    add_header(s, 13, "给家族企业的三条经验:用贾府的教训,换今天的镜鉴",
               "跨越 250 年,贾府的故事在 21 世纪仍在重演 — 恒大、ofo、瑞幸……")

    lessons = [
        ("01", "现金流是底线,不是目标",
         "▌ 教训",
         "元春省亲单次耗尽 5-10 年积蓄,直接击穿净现金。家族企业常因「战略性大事件」耗空缓冲。",
         "▌ 给今天的建议",
         "保持 ≥ 12 个月运营现金储备;单笔大额支出不超过现金储备的 30%。",
         MCK_ACCENT_RED),
        ("02", "治理结构决定寿命",
         "▌ 教训",
         "贾府决策权分散在贾母→王夫人→凤姐,无授权、无审计、无继任者 — 三层代理必然信息失真。",
         "▌ 给今天的建议",
         "建立董事会 + 独立董事 + 家族委员会三层治理,职业经理人必须有 KPI 和退出机制。",
         MCK_BLUE),
        ("03", "政策风险不可控,必须分散",
         "▌ 教训",
         "贾府把 100% 身家押在「皇恩」上,一朝政策转向,瞬间清零。",
         "▌ 给今天的建议",
         "资产 / 业务 / 地域三维度分散:核心业务 ≤ 50% 收入,海外资产 ≥ 20%,非主业投资 ≥ 30%。",
         MCK_GOLD),
    ]
    cw, ch = 4.0, 5.0
    for i, (num, title, t1, d1, t2, d2, color) in enumerate(lessons):
        x = 0.5 + i * 4.2
        y = 1.6
        # 卡片
        add_rect(s, Inches(x), Inches(y), Inches(cw), Inches(ch),
                 fill_color=MCK_WHITE, line_color=color, line_width=1.5)
        # 顶部色块(数字)
        add_rect(s, Inches(x), Inches(y), Inches(cw), Inches(0.7),
                 fill_color=color)
        add_text(s, Inches(x+0.2), Inches(y+0.05), Inches(0.7), Inches(0.6),
                 num, size=22, color=MCK_WHITE, bold=True, anchor=MSO_ANCHOR.MIDDLE)
        add_text(s, Inches(x+0.9), Inches(y+0.05), Inches(cw-1.0), Inches(0.6),
                 title, size=14, color=MCK_WHITE, bold=True, anchor=MSO_ANCHOR.MIDDLE)
        # 教训
        add_text(s, Inches(x+0.2), Inches(y+0.85), Inches(cw-0.4), Inches(0.3),
                 t1, size=11, color=color, bold=True)
        add_text(s, Inches(x+0.2), Inches(y+1.15), Inches(cw-0.4), Inches(1.4),
                 d1, size=9.5, color=MCK_BLACK)
        # 分隔线
        add_line(s, Inches(x+0.2), Inches(y+2.6), Inches(x+cw-0.2), Inches(y+2.6),
                 color=MCK_GREY_LIGHT, width=0.5, dash=True)
        # 建议
        add_text(s, Inches(x+0.2), Inches(y+2.7), Inches(cw-0.4), Inches(0.3),
                 t2, size=11, color=color, bold=True)
        add_text(s, Inches(x+0.2), Inches(y+3.0), Inches(cw-0.4), Inches(1.7),
                 d2, size=9.5, color=MCK_BLACK)

    add_footer(s, left_label="12 · 收尾层")


# ====================================================================
# Page 14 — 附录 / Q&A
# ====================================================================
def add_page_14_appendix(prs):
    s = new_slide(prs)
    # 特殊:无 header,大标题居中
    add_text(s, Inches(0.5), Inches(1.0), Inches(12.3), Inches(0.5),
             "附录 · 致谢 · Q&A", size=24, color=MCK_BLUE, bold=True,
             align=PP_ALIGN.CENTER)
    add_line(s, Inches(5.5), Inches(1.65), Inches(7.8), Inches(1.65),
             color=MCK_BLUE, width=2.5)

    # 大 Q&A 文字
    add_text(s, Inches(0.5), Inches(2.5), Inches(12.3), Inches(1.5),
             "Q & A", size=80, color=MCK_BLUE_LIGHT, bold=True,
             align=PP_ALIGN.CENTER)

    # 资料来源
    add_text(s, Inches(0.5), Inches(4.3), Inches(12.3), Inches(0.4),
             "主要参考", size=12, color=MCK_BLUE, bold=True, align=PP_ALIGN.CENTER)
    refs = [
        "·  曹雪芹:《红楼梦》(前 80 回,程甲本 / 庚辰本)",
        "·  余英时:《红楼梦的两个世界》",
        "·  王国维:《人间词话》 / 《宋元戏曲考》",
        "·  波特:《竞争战略》《竞争优势》",
    ]
    for i, r in enumerate(refs):
        add_text(s, Inches(3.5), Inches(4.65 + i*0.27), Inches(6.3), Inches(0.27),
                 r, size=10, color=MCK_BLACK, align=PP_ALIGN.CENTER)

    # 方法论说明
    add_text(s, Inches(0.5), Inches(5.85), Inches(12.3), Inches(0.4),
             "方法论说明", size=12, color=MCK_BLUE, bold=True, align=PP_ALIGN.CENTER)
    add_text(s, Inches(2.5), Inches(6.2), Inches(8.3), Inches(0.5),
             "本报告采用麦肯锡「金字塔原理」,结合 MECE / SCQA / 波特五力 / BCG / PEST 框架,\n对《红楼梦》中的家族治理进行结构化分析。所有数据为案例性估算,非历史精确值。",
             size=9, color=MCK_GREY, align=PP_ALIGN.CENTER)

    # 装饰
    add_rect(s, Inches(0.0), Inches(0.0), Inches(0.3), Inches(SLIDE_H),
             fill_color=MCK_ACCENT_RED)
    add_text(s, Inches(11.5), Inches(7.15), Inches(1.3), Inches(0.3),
             f"{TOTAL_PAGES} / {TOTAL_PAGES} · END", size=8, color=MCK_GREY,
             align=PP_ALIGN.RIGHT)


# ====================================================================
# main
# ====================================================================
def main():
    prs = Presentation()
    prs.slide_width = Inches(SLIDE_W)
    prs.slide_height = Inches(SLIDE_H)

    add_page_01_cover(prs)
    add_page_02_scqa(prs)
    add_page_03_mece(prs)
    add_page_04_org(prs)
    add_page_05_value_chain(prs)
    add_page_06_porter(prs)
    add_page_07_cashflow(prs)
    add_page_08_yuanchun(prs)
    add_page_09_stakeholder(prs)
    add_page_10_wangxifeng(prs)
    add_page_11_bcg(prs)
    add_page_12_pest(prs)
    add_page_13_lessons(prs)
    add_page_14_appendix(prs)

    out = "output/红楼梦_麦肯锡解读_完整版.pptx"
    os.makedirs("output", exist_ok=True)
    prs.save(out)
    print(f"✅ 已生成:{out}")
    print(f"   页数:{len(prs.slides)}")
    print(f"   画布:16:9 ({SLIDE_W} × {SLIDE_H} inch)")


if __name__ == "__main__":
    main()

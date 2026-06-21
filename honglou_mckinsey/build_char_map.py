"""
build_char_map.py —— 「芦雪庵联诗」一局 · 人物关系图
单页 PPT · 麦肯锡风格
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
    MCK_BLUE, MCK_BLUE_LIGHT, MCK_GREY, MCK_GREY_LIGHT,
    MCK_WHITE, MCK_ACCENT_RED, MCK_GOLD, MCK_BLUE_BG, MCK_GOLD_BG,
    COLOR_CORE, COLOR_INNER, COLOR_MID, COLOR_OUTER,
    SIZE_TITLE, SIZE_SUBTITLE, SIZE_BODY, SIZE_CAPTION, SIZE_NODE, SIZE_NODE_LBL,
    set_cn_font, FONT_CN,
)

# ========== 画布 ==========
prs = Presentation()
prs.slide_width  = Inches(13.333)
prs.slide_height = Inches(7.5)
slide = prs.slides.add_slide(prs.slide_layouts[6])  # blank


# ========== 辅助函数 ==========
def add_text(slide, left, top, width, height, text, size, color,
             bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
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
    return tb


def add_node(slide, cx, cy, radius, name, fill_color, font_color=MCK_WHITE, size=SIZE_NODE):
    """圆形人物节点"""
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


def add_line(slide, x1, y1, x2, y2, color=MCK_GREY_LIGHT, width=0.75, dash=False):
    line = slide.shapes.add_connector(1, x1, y1, x2, y2)
    line.line.color.rgb = color
    line.line.width = Pt(width)
    if dash:
        line.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    return line


def add_label(slide, x, y, w, h, text, size, color, bold=False,
              align=PP_ALIGN.CENTER, bg_color=MCK_WHITE):
    """带白底的标签(用于关系线,避免压线)"""
    # 先画白底框
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, w, h)
    bg.fill.solid()
    bg.fill.fore_color.rgb = bg_color
    bg.line.color.rgb = bg_color
    bg.shadow.inherit = False
    # 再叠文字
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


def draw_ring(slide, cx, cy, r_inch, color=MCK_GREY_LIGHT, width=0.5):
    """用多段直线段逼近虚线圆环"""
    n = 72
    pts = []
    for i in range(n+1):
        theta = 2*math.pi*i/n
        pts.append((cx + r_inch*math.cos(theta), cy + r_inch*math.sin(theta)))
    for i in range(n):
        add_line(slide, Inches(pts[i][0]), Inches(pts[i][1]),
                 Inches(pts[i+1][0]), Inches(pts[i+1][1]),
                 color=color, width=width, dash=True)


# ========== 1. 标题(Action Title) ==========
add_text(
    slide, Inches(0.5), Inches(0.3), Inches(12.3), Inches(0.5),
    "「芦雪庵联诗」一局中,11 位人物构成「双核驱动 + 三圈层」利益相关者格局",
    size=SIZE_TITLE, color=MCK_BLUE, bold=True,
)
# 标题下短粗线(麦肯锡招牌)
add_line(slide, Inches(0.5), Inches(0.85), Inches(2.0), Inches(0.85),
         color=MCK_BLUE, width=2.5)

# ========== 2. 副标题/核心洞见 ==========
add_text(
    slide, Inches(0.5), Inches(0.95), Inches(12.3), Inches(0.35),
    "情感核心(黛玉)与家族权力核心(凤姐)分离;宝钗兼具政治资本与情感潜力,是潜在的最大变量",
    size=SIZE_SUBTITLE, color=MCK_GREY,
)

# ========== 3. 左侧可视化区域 ==========
# 区域: (0.5, 1.5) - (8.5, 7.0), 中心 (4.5, 4.15)
CX, CY = 4.5, 4.15

# 背景框
bg = slide.shapes.add_shape(
    MSO_SHAPE.RECTANGLE,
    Inches(0.5), Inches(1.5), Inches(8.0), Inches(5.5),
)
bg.fill.solid()
bg.fill.fore_color.rgb = MCK_WHITE
bg.line.color.rgb = MCK_GREY_LIGHT
bg.line.width = Pt(0.5)

# 三层虚线圆环
draw_ring(slide, CX, CY, 1.2, color=MCK_GREY_LIGHT, width=0.5)
draw_ring(slide, CX, CY, 1.9, color=MCK_GREY_LIGHT, width=0.5)
draw_ring(slide, CX, CY, 2.6, color=MCK_GREY_LIGHT, width=0.5)

# 圆环标签(右侧外缘小字)
add_text(slide, Inches(CX+2.6), Inches(CY-0.08), Inches(1.0), Inches(0.2),
         "外圈·边缘层", size=SIZE_CAPTION, color=MCK_GREY)
add_text(slide, Inches(CX+1.9), Inches(CY-0.08), Inches(1.0), Inches(0.2),
         "中圈·权力层", size=SIZE_CAPTION, color=MCK_GREY)
add_text(slide, Inches(CX+1.2), Inches(CY-0.08), Inches(1.0), Inches(0.2),
         "内圈·亲信层", size=SIZE_CAPTION, color=MCK_GREY)

# ========== 4. 人物节点 ==========
# (cx, cy, r, color, role_label)
chars = {
    # —— 核心:双核驱动 ——
    "宝玉": (CX-0.4, CY,     0.38, COLOR_CORE,  "情感·权力主角"),
    "黛玉": (CX+0.4, CY,     0.35, COLOR_CORE,  "情感主角"),
    # —— 内圈:亲信层 (r=1.2) ——
    "宝钗": (CX+0.85, CY-0.85, 0.30, COLOR_INNER, "潜在联姻"),
    "湘云": (CX-0.85, CY-0.85, 0.30, COLOR_INNER, "表姐妹"),
    "袭人": (CX-0.85, CY+0.85, 0.28, COLOR_INNER, "贴身丫鬟"),
    "紫鹃": (CX+0.85, CY+0.85, 0.28, COLOR_INNER, "贴身丫鬟"),
    # —— 中圈:权力层 (r=1.9) ——
    "凤姐": (CX,       CY-1.9,  0.30, COLOR_MID,   "权力中枢"),
    "探春": (CX+1.9,   CY,      0.26, COLOR_MID,   "管家·才女"),
    "李纨": (CX-1.9,   CY,      0.26, COLOR_MID,   "寡嫂·管家"),
    "平儿": (CX,       CY+1.9,  0.26, COLOR_MID,   "凤姐助手"),
    # —— 外圈:边缘层 (r=2.6) ——
    "茗烟": (CX-1.84, CY+1.84, 0.22, COLOR_OUTER, "小厮"),
    "宝琴": (CX+1.84, CY+1.84, 0.22, COLOR_OUTER, "新客·边缘"),
    "香菱": (CX+1.84, CY-1.84, 0.22, COLOR_OUTER, "学徒·边缘"),
}

# 添加节点 + 角色说明小字
for name, (cx, cy, r, color, role) in chars.items():
    add_node(slide, Inches(cx), Inches(cy), r, name, color,
             font_color=MCK_WHITE if color != COLOR_OUTER else MCK_WHITE,
             size=10 if r >= 0.30 else 9)
    # 角色标签(节点外侧,小灰字)
    if name in ("宝玉", "黛玉"):
        # 核心不显示角色,避免重叠
        continue
    lbl_y = cy + r + 0.05
    add_text(slide, Inches(cx-0.5), Inches(lbl_y), Inches(1.0), Inches(0.18),
             role, size=SIZE_NODE_LBL, color=MCK_GREY, align=PP_ALIGN.CENTER)

# 宝玉/黛玉的角色标注(放在节点下方)
add_text(slide, Inches(CX-0.6), Inches(CY+0.5), Inches(1.2), Inches(0.18),
         "情感·权力主角", size=SIZE_NODE_LBL, color=MCK_BLUE, align=PP_ALIGN.CENTER, bold=True)
add_text(slide, Inches(CX+0.3), Inches(CY+0.5), Inches(1.2), Inches(0.18),
         "情感主角", size=SIZE_NODE_LBL, color=MCK_BLUE, align=PP_ALIGN.CENTER, bold=True)

# ========== 5. 关系连线 ==========
# (from, to, label, color, dash, width, label_offset)
relationships = [
    # 爱情线(高亮,粗实线)
    ("宝玉", "黛玉", "木石前盟", MCK_ACCENT_RED, False, 2.0, (0, -0.18)),
    # 潜在联姻(金玉良缘,虚线突出)
    ("宝玉", "宝钗", "金玉良缘", MCK_GOLD, True, 1.5, (0.05, -0.18)),
    # 家族亲密
    ("宝玉", "湘云", "兄妹", MCK_BLUE_LIGHT, False, 0.75, (-0.5, -0.08)),
    ("黛玉", "宝钗", "情敌→和解", MCK_GOLD, True, 0.5, (0.55, 0.05)),
    # 关键主仆线
    ("凤姐", "平儿", "主仆/妻", MCK_GREY, False, 1.2, (0.35, 0)),
    # 师徒
    ("宝钗", "香菱", "师徒", MCK_GREY_LIGHT, False, 0.6, (0.4, 0.15)),
    # 管家搭档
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
    # 从节点边缘起止
    fx2, fy2 = fx + ux*fr, fy + uy*fr
    tx2, ty2 = tx - ux*tr, ty - uy*tr
    add_line(slide, Inches(fx2), Inches(fy2), Inches(tx2), Inches(ty2),
             color=color, width=width, dash=dash)
    # 关系标签(带白底,避免压线)
    midx = (fx2 + tx2) / 2 + lbl_off[0]
    midy = (fy2 + ty2) / 2 + lbl_off[1]
    is_key = color in (MCK_ACCENT_RED, MCK_GOLD)
    add_label(slide, Inches(midx-0.42), Inches(midy-0.09), Inches(0.84), Inches(0.18),
              label, size=6.5, color=color, bold=is_key, align=PP_ALIGN.CENTER)


# ========== 6. 右侧:三大洞见 + 图例 ==========
RX0, RY0 = 8.85, 1.5

# 板块标题
add_text(slide, Inches(RX0), Inches(RY0), Inches(4.3), Inches(0.32),
         "三大核心洞见", size=14, color=MCK_BLUE, bold=True)
add_line(slide, Inches(RX0), Inches(RY0+0.34), Inches(RX0+0.6), Inches(RY0+0.34),
         color=MCK_BLUE, width=2.0)

insights = [
    ("01", "情感权力与家族权力分离",
     "黛玉是情感核心却无家族话语权;凤姐掌控家族运营却游离于情感核心——两条主线并行,互不干涉。"),
    ("02", "宝钗:潜在的最大变量",
     "兼具政治资本(薛家财富/金锁配玉)与情感潜力,后期将撼动双核结构,推动结局走向。"),
    ("03", "丫鬟群体:隐性第二决策圈",
     "袭人、紫鹃、平儿 虽无家族话语权,却深度介入主子决策(送燕窝/传话/管家)——真正的「执行中枢」。"),
]

y = RY0 + 0.55
for num, title, desc in insights:
    # 数字徽章
    badge = slide.shapes.add_shape(MSO_SHAPE.OVAL,
                                    Inches(RX0), Inches(y),
                                    Inches(0.36), Inches(0.36))
    badge.fill.solid()
    badge.fill.fore_color.rgb = MCK_BLUE
    badge.line.color.rgb = MCK_BLUE
    tf = badge.text_frame
    tf.margin_left = Pt(0); tf.margin_right = Pt(0)
    tf.margin_top = Pt(0); tf.margin_bottom = Pt(0)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    run = p.add_run()
    run.text = num
    set_cn_font(run, 11, MCK_WHITE, bold=True)
    # 标题
    add_text(slide, Inches(RX0+0.48), Inches(y-0.02), Inches(3.8), Inches(0.32),
             title, size=12, color=MCK_BLUE, bold=True)
    # 描述
    add_text(slide, Inches(RX0+0.48), Inches(y+0.32), Inches(3.8), Inches(1.05),
             desc, size=10, color=MCK_GREY)
    y += 1.55

# 图例
ly = y + 0.15
add_text(slide, Inches(RX0), Inches(ly), Inches(4.0), Inches(0.25),
         "图例", size=10, color=MCK_GREY, bold=True)
ly += 0.28

legend_colors = [
    (COLOR_CORE,  "双核(情感主角)"),
    (COLOR_INNER, "内圈(亲信层)"),
    (COLOR_MID,   "中圈(权力层)"),
    (COLOR_OUTER, "外圈(边缘层)"),
]
for color, label in legend_colors:
    dot = slide.shapes.add_shape(MSO_SHAPE.OVAL,
                                  Inches(RX0), Inches(ly+0.03),
                                  Inches(0.14), Inches(0.14))
    dot.fill.solid()
    dot.fill.fore_color.rgb = color
    dot.line.color.rgb = color
    add_text(slide, Inches(RX0+0.22), Inches(ly-0.02), Inches(2.0), Inches(0.2),
             label, size=SIZE_CAPTION, color=MCK_GREY)
    ly += 0.20

ly += 0.08
legend_lines = [
    (MCK_ACCENT_RED, "爱情线(实线·粗)", False, 1.8),
    (MCK_GOLD,       "潜在联姻(虚线)",   True,  1.2),
    (MCK_GREY,       "其他关系(细线)",   False, 0.8),
]
for color, label, dash, w in legend_lines:
    add_line(slide, Inches(RX0), Inches(ly+0.08), Inches(RX0+0.22), Inches(ly+0.08),
             color=color, width=w, dash=dash)
    add_text(slide, Inches(RX0+0.28), Inches(ly-0.02), Inches(2.5), Inches(0.2),
             label, size=SIZE_CAPTION, color=MCK_GREY)
    ly += 0.20


# ========== 7. 页脚 / 数据来源 ==========
add_line(slide, Inches(0.5), Inches(7.05), Inches(12.8), Inches(7.05),
         color=MCK_GREY_LIGHT, width=0.5)
add_text(slide, Inches(0.5), Inches(7.15), Inches(9.0), Inches(0.3),
         "资料来源:曹雪芹《红楼梦》第四十九、五十回「芦雪庵联诗」· 整理:咨询视角解读",
         size=SIZE_CAPTION, color=MCK_GREY)
add_text(slide, Inches(11.5), Inches(7.15), Inches(1.3), Inches(0.3),
         "1 / 14", size=SIZE_CAPTION, color=MCK_GREY, align=PP_ALIGN.RIGHT)


# ========== 保存 ==========
output_path = "output/红楼梦_人物关系图.pptx"
os.makedirs("output", exist_ok=True)
prs.save(output_path)
print(f"✅ 已生成:{output_path}")
print(f"   画布:16:9 (13.333 × 7.5 inch)")
print(f"   人物数:{len(chars)}")
print(f"   关系线:{len(relationships)}")

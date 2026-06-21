"""
theme_bcg.py —— BCG（波士顿咨询）风格 PPT 主题模块
- 配色：BCG 绿 + 深灰 + 白 + 红楼梦主题红/金点缀
- 字体：Mac 用 PingFang SC，Windows 用 Microsoft YaHei
- 关键点：复用 theme.py 的中文字体适配函数，避免方块字
"""
import platform
from pptx.util import Pt
from pptx.dml.color import RGBColor

# ========== 平台字体适配 ==========
if platform.system() == "Darwin":
    FONT_CN = "PingFang SC"
    FONT_CN_FALLBACK = "STHeiti"
elif platform.system() == "Windows":
    FONT_CN = "Microsoft YaHei"
    FONT_CN_FALLBACK = "SimHei"
else:
    FONT_CN = "Noto Sans CJK SC"
    FONT_CN_FALLBACK = "WenQuanYi Micro Hei"
FONT_EN = "Calibri"

# ========== BCG 配色（核心差异：绿为主色） ==========
BCG_GREEN       = RGBColor(0x00, 0x66, 0x40)  # 主标题、强调（BCG 标志绿）
BCG_GREEN_LIGHT = RGBColor(0x4C, 0x9A, 0x7A)  # 次要绿
BCG_GREEN_BG    = RGBColor(0xE6, 0xF0, 0xEA)  # 绿色背景
BCG_DARK        = RGBColor(0x1A, 0x1A, 0x1A)  # 正文深色
BCK_GREY        = RGBColor(0x59, 0x59, 0x59)  # 正文灰
BCK_GREY_LIGHT  = RGBColor(0xD9, 0xD9, 0xD9)  # 分隔线
BCK_GREY_BG     = RGBColor(0xF5, 0xF5, 0xF5)  # 浅灰底
BCG_WHITE       = RGBColor(0xFF, 0xFF, 0xFF)

# 红楼梦主题点缀（复用 theme.py 风格）
MCK_ACCENT_RED  = RGBColor(0xC0, 0x00, 0x00)
MCK_GOLD        = RGBColor(0xB8, 0x8A, 0x2F)
MCK_GOLD_BG     = RGBColor(0xF7, 0xF1, 0xE0)

# ========== 字号规范（BCG 风格） ==========
SIZE_TITLE      = 22  # Action Title（比 McKinsey 略大）
SIZE_SUBTITLE   = 12  # 副标题/核心洞见
SIZE_BODY       = 10  # 正文 bullet
SIZE_CAPTION    = 8   # 图例/数据来源
SIZE_BIG_NUMBER = 36  # 大数字（KPI 展示）

# 图表条配色（4 色循环）
CHART_COLORS = [
    BCG_GREEN,
    BCG_GREEN_LIGHT,
    MCK_GOLD,
    BCK_GREY,
]


# ========== 中文字体辅助（复用 theme.py 的实现） ==========
from pptx.oxml.ns import qn
from lxml import etree


def set_cn_font(run, size=None, color=None, bold=False, name=None):
    """
    给 run 设置中文字体（关键：必须设 eastAsia typeface，否则方块字）
    """
    if size is not None:
        run.font.size = Pt(size)
    if color is not None:
        run.font.color.rgb = color
    if bold:
        run.font.bold = True
    run.font.name = name or FONT_CN
    rPr = run._r.get_or_add_rPr()
    ea = rPr.find(qn('a:ea'))
    if ea is None:
        ea = etree.SubElement(rPr, qn('a:ea'))
    ea.set('typeface', name or FONT_CN)
    cs = rPr.find(qn('a:cs'))
    if cs is None:
        cs = etree.SubElement(rPr, qn('a:cs'))
    cs.set('typeface', FONT_EN)
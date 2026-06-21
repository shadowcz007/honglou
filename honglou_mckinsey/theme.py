"""
theme.py —— 麦肯锡风格 PPT 主题模块
- 配色:深海蓝 + 中灰 + 红楼梦主题红/金点缀
- 字体:Mac 用 PingFang SC,Windows 用 Microsoft YaHei
- 关键坑:中文必须用 eastAsia typeface 设置,否则渲染为方块字
"""
import platform
from pptx.util import Pt
from pptx.dml.color import RGBColor
from pptx.oxml.ns import qn
from lxml import etree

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

# ========== 麦肯锡配色 ==========
MCK_BLUE        = RGBColor(0x00, 0x33, 0x66)  # 主标题、强调
MCK_BLUE_LIGHT  = RGBColor(0x4A, 0x7A, 0xB0)  # 次要蓝
MCK_BLUE_BG     = RGBColor(0xE8, 0xEF, 0xF5)  # 蓝色背景
MCK_GREY        = RGBColor(0x59, 0x59, 0x59)  # 正文
MCK_GREY_LIGHT  = RGBColor(0xD9, 0xD9, 0xD9)  # 分隔线
MCK_GREY_BG     = RGBColor(0xF2, 0xF2, 0xF2)  # 浅灰底
MCK_WHITE       = RGBColor(0xFF, 0xFF, 0xFF)
MCK_BLACK       = RGBColor(0x1A, 0x1A, 0x1A)
MCK_ACCENT_RED  = RGBColor(0xC0, 0x00, 0x00)  # 红楼梦主题红
MCK_GOLD        = RGBColor(0xB8, 0x8A, 0x2F)  # 中国风点缀
MCK_GOLD_BG     = RGBColor(0xF7, 0xF1, 0xE0)

# ========== 角色分组配色(同心圆圈层) ==========
COLOR_CORE   = MCK_BLUE
COLOR_INNER  = MCK_BLUE_LIGHT
COLOR_MID    = MCK_GOLD
COLOR_OUTER  = RGBColor(0x88, 0x88, 0x88)

# ========== 字号规范 ==========
SIZE_TITLE    = 20  # Action Title
SIZE_SUBTITLE = 12  # 副标题/核心洞见
SIZE_BODY     = 10  # 正文 bullet
SIZE_CAPTION  = 8   # 图例/数据来源
SIZE_NODE     = 10  # 人物节点内文字
SIZE_NODE_LBL = 7   # 人物角色说明


# ========== 核心辅助函数 ==========
def set_cn_font(run, size=None, color=None, bold=False, name=None):
    """
    给 run 设置中文字体(关键:必须设 eastAsia typeface,否则方块字)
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
    # 同时设 cs(复杂脚本)防止英文 fallback
    cs = rPr.find(qn('a:cs'))
    if cs is None:
        cs = etree.SubElement(rPr, qn('a:cs'))
    cs.set('typeface', FONT_EN)

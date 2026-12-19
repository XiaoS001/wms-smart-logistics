# -*- coding: utf-8 -*-
"""
生成开题答辩 PPT。

内容依据学校要求：研究背景与意义、文献综述、本研究内容、论文结构
（另补技术路线、进度安排，属“包括但不限于”范围）。

设计：16:9，深蓝主色 + 亮蓝强调，微软雅黑，统一标题栏与页码。
"""
import os

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt
from lxml import etree

OUT_DIR = r"D:\DeepSeekXM\XM01\01-文档\05-答辩材料"
PPTX = os.path.join(OUT_DIR, "开题答辩-基于货位分配与拣货路径优化的仓储管理系统-v1-20261029.pptx")
CHART_A = r"D:\DeepSeekXM\XM01\04-测试与实验\03-算法对比实验\fig_expA_slotting.png"
CHART_B = r"D:\DeepSeekXM\XM01\04-测试与实验\03-算法对比实验\fig_expB_routing.png"

# ---------------------------------------------------------------- 视觉规范
FONT = "微软雅黑"
# 低饱和蓝灰配色：对比度足够（雾蓝对白底约 4.0:1），久看不刺眼
PRIMARY = RGBColor(0x32, 0x48, 0x5B)   # 深蓝灰：标题、主色块
MID = RGBColor(0x44, 0x65, 0x7A)       # 中蓝灰：交替色块
ACCENT = RGBColor(0x5B, 0x84, 0x94)    # 雾蓝：强调线、边框、标记
WARN = RGBColor(0x9E, 0x6A, 0x5C)      # 陶红：问题
OK = RGBColor(0x5C, 0x87, 0x70)        # 松绿：结果
INK = RGBColor(0x3A, 0x40, 0x46)       # 正文
MUTE = RGBColor(0x78, 0x83, 0x8B)      # 次要
LIGHT = RGBColor(0xF4, 0xF6, 0xF8)     # 浅底
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

TITLE = "基于货位分配与拣货路径优化的仓储管理系统的设计与实现"
FOOTER = TITLE

SW, SH = 13.333, 7.5   # 英寸


def set_run(run, text, size=16, bold=False, color=INK, font=FONT, italic=False):
    """设置文本 run：同时指定西文与中文（a:ea）字体。"""
    run.text = text
    f = run.font
    f.size = Pt(size)
    f.bold = bold
    f.italic = italic
    f.color.rgb = color
    f.name = font
    rpr = run._r.get_or_add_rPr()
    latin = rpr.find(qn("a:latin"))
    ea = rpr.find(qn("a:ea"))
    if ea is None:
        ea = etree.SubElement(rpr, qn("a:ea"))
        if latin is not None:
            latin.addnext(ea)
    ea.set("typeface", font)
    return run


def textbox(slide, x, y, w, h, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    tf.paragraphs[0].alignment = align
    return tb


def para(tf, first=False):
    if first:
        p = tf.paragraphs[0]
    else:
        p = tf.add_paragraph()
    return p


def put(slide, x, y, w, h, lines, size=16, color=INK, bold=False,
        align=PP_ALIGN.LEFT, spacing=1.25, space_after=6, anchor=MSO_ANCHOR.TOP):
    """lines 为字符串或 (文本, 字号, 颜色, 加粗) 元组列表。"""
    tb = textbox(slide, x, y, w, h, align=align, anchor=anchor)
    tf = tb.text_frame
    if isinstance(lines, str):
        lines = [lines]
    for i, item in enumerate(lines):
        p = para(tf, first=(i == 0))
        p.alignment = align
        p.line_spacing = spacing
        p.space_after = Pt(space_after)
        if isinstance(item, tuple):
            txt, sz, col, bd = (list(item) + [size, color, bold])[:4]
        else:
            txt, sz, col, bd = item, size, color, bold
        set_run(p.add_run(), txt, size=sz, bold=bd, color=col)
    return tb


def rect(slide, x, y, w, h, fill=None, line=None, shape=MSO_SHAPE.RECTANGLE,
         radius=None, line_w=1.0):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid()
        s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        s.line.width = Pt(line_w)
    if radius is not None and shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        try:
            s.adjustments[0] = radius
        except Exception:
            pass
    s.shadow.inherit = False
    # python-pptx 生成的形状带 <p:style>，其中的 effectRef 会让渲染器加阴影，
    # 即使 spPr 里已写空 effectLst。直接删掉 style 节点才能彻底去掉。
    style = s._element.find(qn("p:style"))
    if style is not None:
        s._element.remove(style)
    s.text_frame.word_wrap = True
    return s


def shape_text(shape, lines, size=15, color=WHITE, bold=False,
               align=PP_ALIGN.CENTER, spacing=1.15):
    tf = shape.text_frame
    tf.margin_left = Inches(0.12)
    tf.margin_right = Inches(0.12)
    tf.margin_top = Inches(0.06)
    tf.margin_bottom = Inches(0.06)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    if isinstance(lines, str):
        lines = [lines]
    for i, item in enumerate(lines):
        p = para(tf, first=(i == 0))
        p.alignment = align
        p.line_spacing = spacing
        if isinstance(item, tuple):
            txt, sz, col, bd = (list(item) + [size, color, bold])[:4]
        else:
            txt, sz, col, bd = item, size, color, bold
        set_run(p.add_run(), txt, size=sz, bold=bd, color=col)


def blank(prs):
    return prs.slides.add_slide(prs.slide_layouts[6])


def page_head(slide, title, kicker=None):
    """统一标题栏：kicker 小字 + 标题 + 强调线。"""
    y = 0.40
    if kicker:
        put(slide, 0.75, y, 8.0, 0.28, kicker, size=12, color=ACCENT, bold=True)
        y += 0.30
    put(slide, 0.75, y, 11.8, 0.55, title, size=27, color=PRIMARY, bold=True)
    rect(slide, 0.75, y + 0.62, 11.83, 0.045, fill=ACCENT)


def page_foot(slide, idx, total):
    put(slide, 0.75, 7.02, 8.0, 0.26, FOOTER, size=9.5, color=MUTE)
    put(slide, 11.9, 7.02, 0.68, 0.26, f"{idx:02d} / {total:02d}",
        size=9.5, color=MUTE, align=PP_ALIGN.RIGHT)


def card(slide, x, y, w, h, head, body, accent=ACCENT, head_size=17, body_size=13.5):
    """浅底卡片：顶部色条 + 标题 + 正文。"""
    rect(slide, x, y, w, h, fill=LIGHT)
    rect(slide, x, y, 0.075, h, fill=accent)
    put(slide, x + 0.32, y + 0.22, w - 0.55, 0.36, head, size=head_size,
        color=PRIMARY, bold=True)
    put(slide, x + 0.32, y + 0.66, w - 0.55, h - 0.85, body, size=body_size,
        color=INK, spacing=1.3, space_after=4)


def bullets(slide, x, y, w, h, items, size=15, color=INK, marker="·", gap=8,
            hang=0.24):
    """项目符号列表。hang 为悬挂缩进（英寸），使换行后的文字对齐到正文起始处。"""
    tb = textbox(slide, x, y, w, h)
    tf = tb.text_frame
    for i, item in enumerate(items):
        p = para(tf, first=(i == 0))
        p.line_spacing = 1.35
        p.space_after = Pt(gap)
        ppr = p._p.get_or_add_pPr()
        ppr.set("marL", str(int(hang * 914400)))
        ppr.set("indent", str(int(-hang * 914400)))
        if isinstance(item, tuple):
            lead, rest = item
            set_run(p.add_run(), f"{marker} ", size=size, bold=True, color=ACCENT)
            set_run(p.add_run(), lead, size=size, bold=True, color=PRIMARY)
            if rest:
                set_run(p.add_run(), rest, size=size, color=color)
        else:
            set_run(p.add_run(), f"{marker} ", size=size, bold=True, color=ACCENT)
            set_run(p.add_run(), item, size=size, color=color)
    return tb


def table(slide, x, y, w, rows, col_w, head_fill=PRIMARY, size=13,
          row_h=0.42, head_size=13.5, align_first_left=True):
    nrow, ncol = len(rows), len(rows[0])
    shape = slide.shapes.add_table(nrow, ncol, Inches(x), Inches(y),
                                   Inches(w), Inches(row_h * nrow))
    tbl = shape.table
    tbl.first_row = True
    tbl.horz_banding = False
    for j, cw in enumerate(col_w):
        tbl.columns[j].width = Inches(cw)
    for i in range(nrow):
        tbl.rows[i].height = Inches(row_h)
        for j in range(ncol):
            cell = tbl.cell(i, j)
            cell.margin_left = Inches(0.10)
            cell.margin_right = Inches(0.08)
            cell.margin_top = Inches(0.03)
            cell.margin_bottom = Inches(0.03)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if (j == 0 and align_first_left) else PP_ALIGN.CENTER
            txt = rows[i][j]
            if i == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = head_fill
                set_run(p.add_run(), txt, size=head_size, bold=True, color=WHITE)
            else:
                cell.fill.solid()
                cell.fill.fore_color.rgb = WHITE if i % 2 else LIGHT
                set_run(p.add_run(), txt, size=size, color=INK)
    return tbl


def build():
    prs = Presentation()
    prs.slide_width = Inches(SW)
    prs.slide_height = Inches(SH)

    # ============================================================ 01 封面
    s = blank(prs)
    rect(s, 0, 0, SW, 0.28, fill=PRIMARY)
    rect(s, 0, 0.28, 0.28, SH - 0.28, fill=ACCENT)

    put(s, 1.15, 1.28, 10.5, 0.32, "本科毕业设计（论文）开题答辩",
        size=14, color=ACCENT, bold=True)
    put(s, 1.15, 1.85, 11.0, 1.5, TITLE, size=38, color=PRIMARY, bold=True, spacing=1.2)
    rect(s, 1.15, 3.30, 2.6, 0.06, fill=ACCENT)
    put(s, 1.15, 3.55, 11.0, 0.4, "货位分配优化 · 拣货路径优化", size=17, color=MUTE)

    info = [
        ("汇 报 人", "李俊杰"),
        ("学　　号", "252300604"),
        ("班　　级", "软件工程2306"),
        ("指导教师", "胡德鹏"),
        ("学　　院", "信息与机电工程学院"),
    ]
    y = 4.20
    for k, v in info:
        put(s, 1.15, y, 1.7, 0.3, k, size=13, color=MUTE)
        put(s, 2.95, y - 0.03, 5.0, 0.34, v, size=15, color=INK, bold=True)
        y += 0.44
    put(s, 1.15, 6.58, 6.0, 0.3, "2026 年 10 月", size=13, color=MUTE)

    # ============================================================ 02 汇报提纲
    s = blank(prs)
    page_head(s, "汇报提纲", kicker="CONTENTS")
    items = [
        ("01", "研究背景与意义", "智慧物流与仓储效率的现实挑战"),
        ("02", "国内外研究现状", "货位分配与拣货路径的研究进展与不足"),
        ("03", "研究内容与目标", "要解决的两个问题与可量化指标"),
        ("04", "技术路线与方案", "系统架构、算法设计与初步验证"),
        ("05", "论文结构与进度", "章节安排与时间计划"),
    ]
    y = 1.75
    for no, name, desc in items:
        rect(s, 0.75, y, 11.83, 0.86, fill=LIGHT)
        rect(s, 0.75, y, 0.075, 0.86, fill=ACCENT)
        put(s, 1.02, y + 0.20, 0.9, 0.46, no, size=22, color=ACCENT, bold=True)
        put(s, 1.95, y + 0.13, 3.4, 0.36, name, size=17, color=PRIMARY, bold=True)
        put(s, 5.35, y + 0.19, 6.9, 0.34, desc, size=13, color=MUTE)
        y += 1.00

    # ============================================================ 03 研究背景与意义
    s = blank(prs)
    page_head(s, "研究背景与意义", kicker="01 研究背景")

    put(s, 0.75, 1.62, 5.9, 0.34, "行业现状", size=17, color=PRIMARY, bold=True)
    bullets(s, 0.75, 2.06, 5.95, 2.3, [
        ("订单形态变化：", "电商与即时配送推动订单向小批量、多批次、高频次演变"),
        ("仓储是瓶颈环节：", "拣货作业耗时占仓库作业总时间的比重最高，行走距离是主要浪费"),
        ("人工拣货仍是主流：", "中小企业多采用低层货架与人工拣选，效率高度依赖货位布局与行走路径"),
    ], size=13.5, gap=12)

    put(s, 7.15, 1.62, 5.4, 0.34, "存在的问题", size=17, color=WARN, bold=True)
    rect(s, 7.15, 2.06, 5.43, 2.25, fill=LIGHT)
    rect(s, 7.15, 2.06, 0.075, 2.25, fill=WARN)
    bullets(s, 7.45, 2.24, 4.95, 2.0, [
        "货位分配依赖人工经验，高频商品常被放在远离出入口的位置",
        "拣货顺序按固定规则生成，通道反复穿越、往返取货",
        "现有系统多停留在单据电子化，缺少面向决策的优化能力",
    ], size=13.5, marker="—", gap=10)

    rect(s, 0.75, 4.62, 11.83, 0.045, fill=ACCENT)
    put(s, 0.75, 4.86, 2.0, 0.34, "研究意义", size=17, color=PRIMARY, bold=True)
    card(s, 0.75, 5.32, 5.75, 1.42, "理论意义",
         "把货位分配与拣货路径两类决策问题形式化，在统一算例与统一口径下比较多种求解策略",
         accent=ACCENT, head_size=15, body_size=12.5)
    card(s, 6.83, 5.32, 5.75, 1.42, "实践意义",
         "形成可运行的仓储管理系统，把优化效果量化为可复现、可对比的指标",
         accent=OK, head_size=15, body_size=12.5)
    page_foot(s, 3, 15)

    # ============================================================ 04 问题提出
    s = blank(prs)
    page_head(s, "问题提出：两个具体的决策难题", kicker="01 研究背景")
    put(s, 0.75, 1.60, 11.8, 0.34,
        "把仓储效率问题收敛为两个可计算、可验证的决策问题", size=14, color=MUTE)

    card(s, 0.75, 2.10, 5.75, 2.55, "问题一　货位怎么分",
         ["高频商品被放在远离出入口的货位",
          "每次拣货都要多走一段路，浪费随出库频次放大",
          "人工经验难以在 200 个货位 × 15 种商品上保持最优"],
         accent=WARN, head_size=17, body_size=13)
    card(s, 6.83, 2.10, 5.75, 2.55, "问题二　拣货怎么走",
         ["拣货点顺序由系统固定，不看实际分布",
          "通道反复穿越、同一巷道多次往返",
          "行走距离随拣货点数增长迅速，规模越大越难靠经验排"],
         accent=WARN, head_size=17, body_size=13)

    shape_text(rect(s, 0.75, 4.92, 11.83, 0.86, fill=PRIMARY),
               [("两个问题都指向同一个指标：拣货行走距离。它同时受货位布局与路径策略影响，必须放在一起研究。", 15, WHITE, True)])
    put(s, 0.75, 6.02, 11.8, 0.6,
        "本文的定位：不做纯算法仿真，而是把两类优化嵌进真实业务系统，用同一套数据、同一口径验证效果。",
        size=14, color=PRIMARY, bold=True)
    page_foot(s, 4, 15)

    # ============================================================ 05 国内外研究现状
    s = blank(prs)
    page_head(s, "国内外研究现状", kicker="02 文献综述")

    put(s, 0.75, 1.58, 5.75, 0.32, "国外研究", size=16, color=ACCENT, bold=True)
    bullets(s, 0.75, 1.98, 5.85, 3.2, [
        ("拣货策略评估：", "Petersen（1997）系统比较多种路径策略，指出策略选择对行走距离影响显著"),
        ("作业设计与控制：", "de Koster 等（2007）梳理拣货作业的布局、存储与路径三类决策要素"),
        ("货位分配建模：", "多以二次分配模型刻画，配合启发式或元启发式求解"),
        ("求解方法：", "遗传算法、蚁群算法在路径与分配问题中被广泛验证"),
    ], size=13.5, gap=14)

    put(s, 7.15, 1.58, 5.4, 0.32, "国内研究", size=16, color=ACCENT, bold=True)
    bullets(s, 7.15, 1.98, 5.43, 3.2, [
        ("货位分配：", "综述与两阶段混合优化、分类存储与任务调度集成、人工拣货仓库货位优化"),
        ("拣货路径：", "多区型仓库考虑车载容量、订单分批与路径联合优化、时间窗下改进遗传算法"),
        ("系统实现：", "数字孪生仓储管理系统、面向机床行业的智能仓储系统设计"),
    ], size=13.5, gap=14)

    rect(s, 0.75, 5.22, 11.83, 1.48, fill=LIGHT)
    rect(s, 0.75, 5.22, 0.075, 1.48, fill=WARN)
    put(s, 1.05, 5.36, 11.2, 0.32, "从现有文献看到的两个缺口", size=14,
        color=PRIMARY, bold=True)
    bullets(s, 1.05, 5.76, 11.15, 0.85, [
        ("外文缺口：", "现有 13 篇均为中文期刊，需补足外文 2 篇以上，已锁定 2 篇经典文献待核验"),
        ("研究缺口：", "国内工作多以仿真算例为主，缺少在真实业务系统中的端到端验证"),
    ], size=12.5, gap=5, marker="—", hang=0.85)
    page_foot(s, 5, 15)

    # ============================================================ 06 研究现状评述
    s = blank(prs)
    page_head(s, "研究现状评述：三点不足", kicker="02 文献综述")

    gaps = [
        ("01", "算法与系统脱节",
         ["多数研究停留在仿真算例，未嵌入真实业务系统验证；",
          "算法效果无法在业务约束下复核。"]),
        ("02", "评价口径不统一",
         ["目标函数、算例规模、评价指标各不相同，",
          "不同文献的降幅数字难以横向比较。"]),
        ("03", "场景偏向自动化库",
         ["研究多集中于自动化立体仓库，",
          "面向人工拣货、低层货架的中小仓库研究偏少。"]),
    ]
    x = 0.75
    for no, head, body in gaps:
        rect(s, x, 1.75, 3.80, 2.75, fill=LIGHT)
        rect(s, x, 1.75, 3.80, 0.07, fill=WARN)
        put(s, x + 0.30, 2.02, 0.8, 0.42, no, size=24, color=WARN, bold=True)
        put(s, x + 0.30, 2.58, 3.2, 0.36, head, size=16, color=PRIMARY, bold=True)
        put(s, x + 0.30, 3.02, 3.22, 1.3, body, size=12.5, color=INK, spacing=1.3)
        x += 4.02

    rect(s, 0.75, 4.86, 11.83, 1.45, fill=PRIMARY)
    put(s, 1.05, 5.06, 11.2, 0.36, "本文的切入点", size=15, color=RGBColor(0x9F, 0xC5, 0xE8), bold=True)
    put(s, 1.05, 5.44, 11.2, 0.75,
        "在统一算例与统一口径下比较多种策略，并把算法落到可运行的系统中——\n"
        "让“降幅”这个数字既能复现，也能在真实业务链路上被检验。",
        size=14.5, color=WHITE, bold=True, spacing=1.3)
    page_foot(s, 6, 15)

    # ============================================================ 07 研究内容
    s = blank(prs)
    page_head(s, "本研究内容：两个问题、两类策略", kicker="03 研究内容与目标")

    card(s, 0.75, 1.72, 5.75, 3.05, "问题一　货位分配",
         ["目标函数：出库频次 × 货位到出入口距离，求和最小",
          "决策变量：每种商品分配到哪个货位",
          "策略：随机分配 / 频次贪心 / ABC 分区贪心 / 遗传算法"],
         accent=ACCENT, head_size=17, body_size=13)
    card(s, 6.83, 1.72, 5.75, 3.05, "问题二　拣货路径",
         ["目标函数：单次拣选作业的行走距离最短",
          "问题性质：带通道约束的旅行商问题",
          "策略：S 型穿越 / 最大间隙 / 最近邻 / 蚁群算法"],
         accent=ACCENT, head_size=17, body_size=13)

    put(s, 0.75, 5.00, 11.8, 0.32, "共同评价指标", size=15, color=PRIMARY, bold=True)
    metrics = ["理论目标值", "仿真行走距离", "与精确最优解的偏差", "求解耗时"]
    x = 0.75
    for m in metrics:
        shp = rect(s, x, 5.40, 2.86, 0.62, fill=WHITE, line=ACCENT, line_w=1.2,
                   shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.18)
        shape_text(shp, m, size=13, color=ACCENT, bold=True)
        x += 2.99

    put(s, 0.75, 6.22, 11.8, 0.6,
        "每个问题都用精确最优解（Held-Karp 动态规划，规模 ≤12）作为参照，避免只与自己比。",
        size=13, color=MUTE)
    page_foot(s, 7, 15)

    # ============================================================ 08 研究目标
    s = blank(prs)
    page_head(s, "研究目标与预期成果", kicker="03 研究内容与目标")

    rows = [
        ["指标", "任务书要求", "预期结果"],
        ["数据库表数量", "≥ 15 张", "18 张"],
        ["接口响应时间", "≤ 1 s", "最慢 < 100 ms"],
        ["并发能力", "≥ 100 并发", "100 并发全部成功"],
        ["货位分配优化", "行走距离降低 ≥ 15%", "降幅 > 40%"],
        ["拣货路径优化", "路径长度降低 ≥ 10%", "降幅 > 15%"],
        ["算法最优性", "—", "与精确最优解偏差 < 1%"],
    ]
    table(s, 0.75, 1.72, 7.5, rows, [2.0, 2.9, 2.6], row_h=0.52)

    put(s, 8.55, 1.72, 4.0, 0.32, "预期成果", size=16, color=PRIMARY, bold=True)
    outs = ["可运行的仓储管理系统一套",
            "算法对比实验数据与图表",
            "开题报告、中期检查等过程材料",
            "毕业论文一篇"]
    y = 2.16
    for i, o in enumerate(outs, 1):
        shp = rect(s, 8.55, y, 4.03, 0.66, fill=LIGHT)
        rect(s, 8.55, y, 0.06, 0.66, fill=OK)
        put(s, 8.72, y + 0.15, 0.4, 0.36, f"{i}", size=14, color=OK, bold=True)
        put(s, 9.08, y + 0.16, 3.4, 0.36, o, size=12.5, color=INK)
        y += 0.80

    rect(s, 0.75, 5.58, 7.5, 0.045, fill=ACCENT)
    put(s, 0.75, 5.76, 11.83, 0.9,
        [("说明：预期结果一栏按已完成情况填写；若开题时尚未实现，应改为“目标值”。", 11.5, MUTE, False)],
        size=11.5)
    page_foot(s, 8, 15)

    # ============================================================ 09 技术路线
    s = blank(prs)
    page_head(s, "技术路线", kicker="04 技术路线与方案")

    steps = [
        ("需求分析", ["业务调研", "用例与指标"]),
        ("系统设计", ["分层架构", "数据库设计"]),
        ("算法建模", ["目标函数", "约束与策略"]),
        ("编码实现", ["前后端开发", "算法嵌入"]),
        ("实验验证", ["对比实验", "指标核验"]),
        ("论文撰写", ["六章成文", "修改定稿"]),
    ]
    x = 0.75
    w = 1.78
    for i, (name, detail) in enumerate(steps):
        shp = rect(s, x, 1.80, w, 0.80, fill=PRIMARY if i % 2 == 0 else MID)
        shape_text(shp, name, size=14, color=WHITE, bold=True)
        put(s, x, 2.74, w, 0.8, detail, size=11.5, color=MUTE,
            align=PP_ALIGN.CENTER, spacing=1.2, space_after=2)
        if i < len(steps) - 1:
            rect(s, x + w + 0.02, 2.07, 0.16, 0.26, fill=ACCENT,
                 shape=MSO_SHAPE.RIGHT_ARROW)
        x += w + 0.20

    put(s, 0.75, 3.78, 11.8, 0.32, "两条主线并行推进", size=15, color=PRIMARY, bold=True)
    card(s, 0.75, 4.18, 5.75, 2.10, "主线一　系统实现",
         ["需求 → 设计 → 编码 → 联调",
          "产出：可运行的 WMS，覆盖 9 个业务模块",
          "验证：模块回归、权限矩阵、交付验收共 709 项检查"],
         accent=ACCENT, head_size=15, body_size=12.5)
    card(s, 6.83, 4.18, 5.75, 2.10, "主线二　算法优化",
         ["建模 → 策略设计 → 对比实验",
          "产出：两类问题各四种策略的实现与实验数据",
          "验证：统一算例、统一口径，并以精确最优解为基准"],
         accent=OK, head_size=15, body_size=12.5)
    page_foot(s, 9, 15)

    # ============================================================ 10 系统方案
    s = blank(prs)
    page_head(s, "系统总体方案", kicker="04 技术路线与方案")

    put(s, 0.75, 1.58, 6.2, 0.32, "四层架构", size=15, color=PRIMARY, bold=True)
    layers = [
        ("表现层", "Vue 3 + Element Plus，16 个业务页面", MID),
        ("接口层", "REST + JWT 鉴权，68 个端点", MID),
        ("业务层", "9 个业务模块 + 算法服务", PRIMARY),
        ("数据层", "MySQL，18 张表", PRIMARY),
    ]
    y = 2.00
    for name, desc, col in layers:
        shp = rect(s, 0.75, y, 6.15, 0.92, fill=col)
        shape_text(shp, [(name, 15.5, WHITE, True), (desc, 11.5, WHITE, False)],
                   spacing=1.1)
        y += 1.07

    put(s, 7.35, 1.58, 5.2, 0.32, "九个业务模块", size=15, color=PRIMARY, bold=True)
    mods = ["用户与权限", "仓库与库位", "商品管理", "入库管理", "出库管理",
            "库存管理", "货位优化", "拣货规划", "报表统计"]
    x0, y0 = 7.35, 2.02
    for i, m in enumerate(mods):
        col, row = i % 2, i // 2
        shp = rect(s, x0 + col * 2.62, y0 + row * 0.84, 2.50, 0.70,
                   fill=LIGHT if (i % 3) else WHITE,
                   line=ACCENT, line_w=1.0,
                   shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.16)
        shape_text(shp, m, size=13, color=PRIMARY, bold=True)

    rect(s, 0.75, 6.32, 11.83, 0.045, fill=ACCENT)
    put(s, 0.75, 6.46, 11.8, 0.34,
        "其中「货位优化」与「拣货规划」是本文的算法落点，其余模块提供真实业务数据与约束。",
        size=12, color=MUTE)
    page_foot(s, 10, 15)

    # ============================================================ 11 关键算法
    s = blank(prs)
    page_head(s, "关键算法设计", kicker="04 技术路线与方案")

    put(s, 0.75, 1.56, 5.75, 0.32, "货位分配：四种策略", size=15, color=PRIMARY, bold=True)
    a = [("随机分配", "对照基线"), ("频次贪心", "按频次与距离对齐"),
         ("ABC 分区贪心", "先分区再贪心"), ("遗传算法", "编码 + 选择交叉变异")]
    y = 1.98
    for name, desc in a:
        rect(s, 0.75, y, 5.75, 0.66, fill=LIGHT)
        put(s, 0.95, y + 0.14, 2.3, 0.38, name, size=13, color=PRIMARY, bold=True)
        put(s, 3.20, y + 0.17, 3.1, 0.34, desc, size=12, color=MUTE)
        y += 0.76

    put(s, 6.83, 1.56, 5.75, 0.32, "拣货路径：四种策略", size=15, color=PRIMARY, bold=True)
    b = [("S 型穿越", "沿巷道贯通行进"), ("最大间隙", "跳过最大空档"),
         ("最近邻", "贪婪就近选取"), ("蚁群算法", "信息素 + 启发式")]
    y = 1.98
    for name, desc in b:
        rect(s, 6.83, y, 5.75, 0.66, fill=LIGHT)
        put(s, 7.03, y + 0.14, 2.3, 0.38, name, size=13, color=PRIMARY, bold=True)
        put(s, 9.28, y + 0.17, 3.1, 0.34, desc, size=12, color=MUTE)
        y += 0.76

    rect(s, 0.75, 5.20, 11.83, 0.045, fill=ACCENT)
    put(s, 0.75, 5.38, 11.8, 0.32, "实现要点", size=14, color=PRIMARY, bold=True)
    bullets(s, 0.75, 5.76, 11.8, 1.0, [
        ("距离度量：", "按巷道间距与货架间距计算曼哈顿距离，与仓库实际布局一致"),
        ("工程约束：", "大规模算例下限制迭代次数并预计算距离矩阵，保证接口响应在百毫秒级"),
    ], size=12.5, gap=6)
    page_foot(s, 11, 15)

    # ============================================================ 12 初步验证
    s = blank(prs)
    page_head(s, "初步验证：已完成的两组对比实验", kicker="04 技术路线与方案")

    s.shapes.add_picture(CHART_A, Inches(0.75), Inches(1.66), width=Inches(5.85))
    s.shapes.add_picture(CHART_B, Inches(6.90), Inches(1.66), width=Inches(5.85))

    rect(s, 0.75, 5.62, 3.85, 1.10, fill=LIGHT)
    rect(s, 0.75, 5.62, 0.07, 1.10, fill=OK)
    put(s, 1.00, 5.74, 3.4, 0.32, "货位分配", size=12.5, color=MUTE, bold=True)
    put(s, 1.00, 6.04, 3.4, 0.5, "降幅 60.52%", size=19, color=OK, bold=True)

    rect(s, 4.72, 5.62, 3.85, 1.10, fill=LIGHT)
    rect(s, 4.72, 5.62, 0.07, 1.10, fill=OK)
    put(s, 4.97, 5.74, 3.4, 0.32, "拣货路径", size=12.5, color=MUTE, bold=True)
    put(s, 4.97, 6.04, 3.4, 0.5, "降幅 17.05%–34.67%", size=19, color=OK, bold=True)

    rect(s, 8.70, 5.62, 3.88, 1.10, fill=LIGHT)
    rect(s, 8.70, 5.62, 0.07, 1.10, fill=OK)
    put(s, 8.95, 5.74, 3.5, 0.32, "与精确最优解偏差", size=12.5, color=MUTE, bold=True)
    put(s, 8.95, 6.04, 3.5, 0.5, "平均 0.25%", size=19, color=OK, bold=True)
    page_foot(s, 12, 15)

    # ============================================================ 13 论文结构
    s = blank(prs)
    page_head(s, "论文结构", kicker="05 论文结构与进度")

    chapters = [
        ("第一章", "绪论", "研究背景与意义、国内外研究现状、研究内容与技术路线"),
        ("第二章", "相关技术与理论基础", "开发技术、仓储作业基础、路径优化理论"),
        ("第三章", "系统需求分析与总体设计", "需求分析、总体架构、模块划分、数据库与权限模型"),
        ("第四章", "货位分配与拣货路径优化算法设计", "数学建模、两类问题的多策略设计、复杂度分析"),
        ("第五章", "系统实现", "认证与权限、业务模块、算法模块、报表可视化"),
        ("第六章", "系统测试与实验分析", "功能与性能测试、两组对比实验、偏差与参数敏感性"),
    ]
    y = 1.68
    for no, name, desc in chapters:
        rect(s, 0.75, y, 11.83, 0.70, fill=LIGHT)
        rect(s, 0.75, y, 0.07, 0.70, fill=ACCENT)
        put(s, 1.00, y + 0.19, 0.95, 0.34, no, size=13, color=ACCENT, bold=True)
        put(s, 1.98, y + 0.17, 4.3, 0.36, name, size=13.5, color=PRIMARY, bold=True)
        put(s, 6.40, y + 0.20, 6.0, 0.32, desc, size=11.5, color=MUTE)
        y += 0.78

    rect(s, 0.75, 6.45, 11.83, 0.045, fill=ACCENT)
    put(s, 0.75, 6.58, 11.8, 0.34,
        "另有：结论（工作总结与展望）、参考文献、致谢、附录 A 主要源程序清单、附录 B 数据库表结构",
        size=12, color=MUTE)
    page_foot(s, 13, 15)

    # ============================================================ 14 进度安排
    s = blank(prs)
    page_head(s, "进度安排", kicker="05 论文结构与进度")

    rows = [
        ["阶段", "时间", "主要工作", "阶段成果"],
        ["选题与开题", "2026.10", "确定选题、文献检索、撰写开题报告", "开题报告、开题答辩"],
        ["需求与设计", "2026.11", "需求分析、架构与数据库设计", "需求规格、设计说明书"],
        ["系统实现", "2026.12–2027.02", "前后端开发、算法嵌入、联调", "可运行系统"],
        ["实验与测试", "2027.03", "功能与性能测试、对比实验", "测试报告、实验数据"],
        ["论文撰写", "2027.04", "六章成文、图表整理、查重修改", "论文初稿与定稿"],
        ["答辩准备", "2027.05", "答辩 PPT、系统演示脚本", "答辩材料"],
    ]
    table(s, 0.75, 1.72, 11.83, rows, [1.85, 2.25, 4.55, 3.18], row_h=0.52, size=12.5)

    rect(s, 0.75, 5.72, 11.83, 0.045, fill=ACCENT)
    put(s, 0.75, 5.90, 11.83, 0.9,
        [("说明：上表为计划安排，实际进度以导师意见与学院节点为准。", 11.5, MUTE, False)],
        size=11.5)
    page_foot(s, 14, 15)

    # ============================================================ 15 结束
    s = blank(prs)
    rect(s, 0, 0, SW, 0.28, fill=PRIMARY)
    rect(s, 0, SH - 0.28, SW, 0.28, fill=PRIMARY)
    put(s, 0.75, 2.60, 11.83, 1.0, "请各位老师批评指正",
        size=40, color=PRIMARY, bold=True, align=PP_ALIGN.CENTER)
    rect(s, 5.95, 3.78, 1.45, 0.06, fill=ACCENT)
    put(s, 0.75, 4.10, 11.83, 0.5, "汇报人：李俊杰　　指导教师：胡德鹏",
        size=15, color=MUTE, align=PP_ALIGN.CENTER)
    put(s, 0.75, 4.62, 11.83, 0.4, TITLE, size=13, color=MUTE, align=PP_ALIGN.CENTER)

    prs.save(PPTX)
    return PPTX


if __name__ == "__main__":
    os.makedirs(OUT_DIR, exist_ok=True)
    path = build()
    print("PPTX:", path)
    prs = Presentation(path)
    print("页数:", len(prs.slides))
    for i, sl in enumerate(prs.slides, 1):
        over = []
        for sh in sl.shapes:
            try:
                r = (sh.left + sh.width) / 914400
                b = (sh.top + sh.height) / 914400
            except TypeError:
                continue
            if r > SW + 0.02 or b > SH + 0.02:
                over.append(f"{sh.shape_type} 右{r:.2f} 下{b:.2f}")
        if over:
            print(f"  第{i}页越界: {over}")
    print("越界检查完成")

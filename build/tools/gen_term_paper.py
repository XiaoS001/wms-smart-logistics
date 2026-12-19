# -*- coding: utf-8 -*-
"""
生成期末考查论文（全文 2000–3000 字）。

结构依课程要求：摘要、引言（第一章 前言）、正文、结论、参考文献。
排版依学校模板《XX班_XX学号_XX姓名_期末小论文.docx》：
  A4、页边距 30/25/25/25 mm、页眉 20 mm、页脚 15 mm
  章标题 黑体小二加粗居中；二级 黑体四号加粗
  正文 宋体小四、多倍行距 1.25、首行缩进 2 字符
  摘要题头 黑体小二加粗；ABSTRACT 小二 Times New Roman 加粗
  参考文献题头 黑体小二加粗居中；条目中文五号宋体、英文数字五号 Times New Roman
"""
import io
import os
import re
from copy import deepcopy

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Emu, Mm, Pt, RGBColor

OUT_DIR = r"D:\DeepSeekXM\XM01\01-文档\04-毕业设计论文"
DOCX = os.path.join(OUT_DIR, "软件工程2306_252300604_李俊杰_期末小论文.docx")
TEMPLATE = r"D:\XIAZAI\XX班_XX学号_XX姓名_期末小论文.docx"

TITLE = "基于货位分配与拣货路径优化的仓储管理系统的设计与实现"
AUTHOR = "李俊杰"
COLLEGE = "信息与机电工程学院"
MAJOR = "软件工程2306"
STUDENT_ID = "252300604"
ADVISOR = "胡德鹏"
DATE_CN = "二〇二六年十一月"

# ---------------------------------------------------------------- 摘要
ABSTRACT = (
    "随着电子商务与即时配送的发展，仓储作业效率已成为影响物流成本与订单履约速度的关键因素。"
    "传统仓储管理系统多停留在单据电子化层面，货位分配依赖人工经验、拣货顺序依靠固定规则，"
    "致使高频商品远离出入口，行走距离居高不下。"
    "本文以智慧物流为背景，设计并实现一套仓储管理系统，将货位分配与拣货路径优化作为核心内容。"
    "系统采用前后端分离架构，共 18 张数据表、68 个 REST 接口。"
    "货位分配建模为出库频次与货位距离乘积之和的最小化问题，拣货路径建模为带通道约束的旅行商问题，"
    "各实现四类求解策略。"
    "在 200 个商品、200 个货位的算例上，频次贪心与遗传算法使目标值相对随机分配降低 60.52%；"
    "蚁群算法使拣货距离降低 17.05% 至 34.67%，与最优解平均偏差仅 0.25%。"
    "系统最慢接口响应 52.5 毫秒，100 并发全部成功。"
)
KEYWORDS = ["智慧物流", "仓储管理系统", "货位分配", "拣货路径优化", "蚁群算法"]

ABSTRACT_EN = (
    "With the rapid development of e-commerce and instant delivery, warehousing efficiency has become "
    "a key factor affecting logistics cost and order fulfillment speed. Traditional warehouse management "
    "systems often stop at document digitization, where slotting relies on manual experience and picking "
    "follows fixed rules, keeping travel distance high. This paper designs and implements a warehouse "
    "management system for smart logistics, taking slotting and picking route optimization as its core "
    "content. The system adopts a front-end/back-end separated architecture with 18 tables and 68 REST "
    "endpoints. Slotting is modeled as minimizing the sum of products of item outbound frequency and "
    "location distance, while picking is modeled as a traveling salesman problem with aisle constraints; "
    "four strategies are implemented for each and exact optimal solutions serve as the benchmark. On an "
    "instance of 200 items and 200 locations, frequency greedy and the genetic algorithm reduce the "
    "objective by 60.52% relative to random assignment, and ant colony optimization reduces picking "
    "distance by 17.05% to 34.67% relative to the S-shape policy, with an average deviation of only "
    "0.25% from the optimum. The slowest endpoint responds in 52.5 ms and all 100 concurrent requests "
    "succeed, confirming the feasibility and effectiveness of the proposed approach."
)
KEYWORDS_EN = ["smart logistics", "warehouse management system", "slotting",
               "picking route optimization", "ant colony optimization"]

# ---------------------------------------------------------------- 正文
BODY = [
    (1, "第一章  前  言", None),
    (2, "1.1  研究背景与意义", [
        "随着电子商务与即时配送的发展，订单形态由大批量、少批次向小批量、多批次、高频次演变，"
        "仓储作业效率直接影响物流成本与订单履约速度。拣货耗时占比最高，行走距离是其主要浪费来源。",
        "中小企业多采用低层货架与人工拣选，货位分配依赖经验、拣货顺序按固定规则生成，"
        "致使高频商品被放在远端货位、拣货点顺序与实际分布脱节，通道反复穿越。"
        "因此研究货位分配与拣货路径的协同优化，对降低仓储成本具有现实意义。",
    ]),
    (2, "1.2  国内外研究现状", [
        "国外学者较早关注拣货作业优化。Petersen 比较了多种路径策略，指出策略选择对行走距离影响显著；"
        "de Koster 等梳理了布局、存储与路径三类决策要素；货位分配多以二次分配模型刻画。",
        "国内研究更多结合具体场景：雷斌等对货位分配作了系统综述；黄鹏等提出两阶段混合优化算法；"
        "赵巍等将数字孪生引入货位分配；张水旺等研究考虑车载容量的多区仓库拣货路径；"
        "胡小建等用改进遗传算法求解时间窗约束下的拣选路径。",
        "总体看存在三点不足：多数研究停留在仿真算例，未在真实系统中验证；评价口径不统一，"
        "降幅难以横向比较；研究多集中于自动化立体仓库，面向人工拣货的中小仓库偏少。",
    ]),
    (2, "1.3  研究内容与方法", [
        "本文研究内容分两部分：货位分配以出库频次与货位距离乘积之和为目标，实现随机分配、频次贪心、"
        "ABC 分区贪心与遗传算法四种策略；拣货路径以单次拣选行走距离最短为目标，"
        "实现 S 型穿越、最大间隙、最近邻与蚁群算法四种策略。",
        "研究方法上采用数学建模、算法实现与对比实验相结合，两类问题均以 Held-Karp 动态规划求得的"
        "精确最优解为参照。创新点在于将两类问题放在同一套系统与算例下研究，使降幅指标可比。",
    ]),

    (1, "第二章  系统需求分析与总体设计", None),
    (2, "2.1  需求分析", [
        "系统面向仓库管理员、库管员与拣货员三类角色，功能覆盖用户权限、仓库库位、商品、出入库、"
        "库存、货位优化、拣货规划与报表九个模块。非功能要求接口响应不超过 1 秒、支持 100 并发。",
    ]),
    (2, "2.2  总体架构", [
        "系统采用前后端分离的四层架构：表现层负责页面交互，接口层提供 REST 服务并鉴权，"
        "业务层实现九个模块与算法服务，数据层负责持久化。后端基于 Spring Boot 与 MyBatis-Plus，"
        "前端基于 Vue 3 与 TypeScript，数据库为 MySQL，认证采用 JWT。",
    ]),
    (2, "2.3  数据库与权限设计", [
        "数据库共 18 张表，涵盖用户、角色、权限、仓库、库位、商品、库存及各类单据，"
        "统一设置主键与时间戳并采用逻辑删除。权限采用基于角色的访问控制，"
        "请求由拦截器解析令牌后逐次判定，权限调整立即生效。",
    ]),

    (1, "第三章  货位分配与拣货路径优化算法设计", None),
    (2, "3.1  货位分配模型", [
        "设商品出库频次为 f，货位到出入口距离为 d，决策变量表示商品是否分配到货位。"
        "目标函数为最小化频次与距离乘积之和，约束为一品一货位。"
        "不做其他约束时，将频次降序与距离升序对齐即为最优，这正是频次贪心的原理。",
        "遗传算法采用整数编码，以目标函数倒数为适应度，通过选择、交叉与变异迭代。"
        "纯距离目标下它会收敛到与贪心相同的解，说明其优势需引入现实约束才能体现。"
        "ABC 分区贪心按累计出库频次将商品分为三类，用于比较分区粒度的影响。",
    ]),
    (2, "3.2  拣货路径模型", [
        "设待拣货位集合为 P，问题即求从出入口出发遍历 P 并返回的最短回路。"
        "通道约束下距离按曼哈顿距离计算，水平按巷道间距、垂直按货架间距累加。",
        "蚁群算法将货位视为节点，蚂蚁按状态转移概率选择下一节点，概率由信息素与启发式因子共同决定；"
        "每轮按挥发系数衰减信息素并为较优路径增量。参数敏感性实验表明启发式因子影响最明显。",
    ]),
    (2, "3.3  复杂度与实现要点", [
        "随机分配与频次贪心复杂度均为 O(nlogn)，主要开销在排序；遗传算法与种群规模和迭代次数相关。"
        "路径策略中前三者为多项式时间，蚁群算法随迭代次数增长。实现时预计算距离矩阵并限制迭代次数。",
    ]),

    (1, "第四章  系统实现与实验分析", None),
    (2, "4.1  关键功能实现", [
        "货位优化页面展示优化前后的目标值对比与货位分布，确认后可落库执行；拣货规划按订单聚合待拣货位，"
        "调用算法服务求解并绘制路径。算法内核与业务系统通过接口解耦，便于单独测试。"
        "前端过滤菜单与路由，后端拦截接口，两层校验互补。",
    ]),
    (2, "4.2  实验设置", [
        "算例为 10 条巷道、每条 20 个货位共 200 个货位，商品 200 种，出库频次服从 Zipf 分布。"
        "货位分配实验采样 300 张订单，统一用最近邻策略仿真拣货以保证可比；"
        "路径实验在 10 至 80 个拣货点五个规模下各重复 20 次取均值。",
    ]),
    (2, "4.3  结果分析", [
        "货位分配方面，频次贪心与 ABC 分区贪心的理论目标值相对随机分配降低 60.52%，"
        "仿真拣货总距离降低 46.67%，遗传算法结果相同，符合模型分析。",
        "拣货路径方面，蚁群算法相对 S 型穿越的降幅在 10 至 80 个拣货点范围内为 17.05% 至 34.67%，"
        "均满足不低于 10% 的要求；与最优解平均偏差仅 0.25%。",
        "系统性能方面，最慢接口为登录，平均 49.7 毫秒、最大 52.5 毫秒；100 并发成功率 100%，"
        "平均响应 193 毫秒。",
    ]),

    (1, "结  论", [
        "本文围绕智慧物流背景下的仓储效率问题，设计并实现了一套仓储管理系统，"
        "将货位分配与拣货路径优化作为核心内容。",
        "主要工作有三：一是完成系统设计与实现，覆盖九个业务模块、18 张数据表与 68 个 REST 接口；"
        "二是建立两个问题的数学模型；三是实现多策略求解并完成对比实验，均以精确最优解为参照。"
        "实验表明，频次贪心可使目标值降低 60.52%，蚁群算法可使拣货距离降低 17.05% 至 34.67%。",
        "不足在于算例规模有限，未考虑商品相关性与容量约束，后续将扩展带约束的模型并补充对照实验。",
    ]),
]

REFERENCES = [
    "雷斌,王菀莹,赵佳欣.货位分配优化研究综述[J].计算机工程与应用,2021,57(1):48-55.",
    "黄鹏,姚锡凡,胡晓阳,等.面向大规模立体仓库货位分配问题的两阶段混合优化算法[J].计算机集成制造系统,2022,28(8):2481-2495.",
    "赵巍,连泰勒,张雷,等.基于数字孪生的自动化立体仓库货位分配优化方法[J].航空制造技术,2023,66(6):66-73.",
    "张水旺,谢浩,付林萍,等.考虑车载容量的多区型仓库拣货路径优化研究[J].系统科学与数学,2021,41(1):238-253.",
    "胡小建,周琼,宋旭东,等.基于时间窗约束的多人多储位拣选路径优化模型及改进遗传算法应用研究[J].计算机集成制造系统,2022,28(11):3354-3364.",
    "PETERSEN C G. An evaluation of order picking routeing policies[J]. International Journal of Operations & Production Management,1997,17(11):1098-1111.",
    "DE KOSTER R,LE-DUC T,ROODBERGEN K J. Design and control of warehouse order picking: A literature review[J]. European Journal of Operational Research,2007,182(2):481-501.",
]


# ---------------------------------------------------------------- 排版工具
def set_run_font(run, cn=None, en="Times New Roman", size=None, bold=None):
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold
    run.font.name = en
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:ascii"), en)
    rfonts.set(qn("w:hAnsi"), en)
    if cn:
        rfonts.set(qn("w:eastAsia"), cn)


def set_mark_size(par, pt):
    """设置段落标记（回车符）的字号，决定空段的高度。"""
    ppr = par._p.get_or_add_pPr()
    rpr = ppr.find(qn("w:rPr"))
    if rpr is None:
        rpr = OxmlElement("w:rPr")
        ppr.append(rpr)
    for tag in ("w:sz", "w:szCs"):
        el = rpr.find(qn(tag))
        if el is None:
            el = OxmlElement(tag)
            rpr.append(el)
        el.set(qn("w:val"), str(int(pt * 2)))


def set_first_line(par, chars=2, pt_per_char=12):
    ppr = par._p.get_or_add_pPr()
    ind = ppr.find(qn("w:ind"))
    if ind is None:
        ind = OxmlElement("w:ind")
        ppr.append(ind)
    ind.set(qn("w:firstLineChars"), str(int(chars * 100)))
    ind.set(qn("w:firstLine"), str(int(chars * pt_per_char * 20)))


def clear_indent(par):
    ppr = par._p.get_or_add_pPr()
    ind = ppr.find(qn("w:ind"))
    if ind is not None:
        ppr.remove(ind)


def setup_section(sec):
    sec.page_width, sec.page_height = Mm(210), Mm(297)
    sec.top_margin, sec.bottom_margin = Mm(30), Mm(25)
    sec.left_margin, sec.right_margin = Mm(25), Mm(25)
    sec.header_distance, sec.footer_distance = Mm(20), Mm(15)


def set_page_number_format(sec, fmt=None, start=None):
    sect_pr = sec._sectPr
    node = sect_pr.find(qn("w:pgNumType"))
    if node is None:
        node = OxmlElement("w:pgNumType")
        sect_pr.append(node)
    if fmt:
        node.set(qn("w:fmt"), fmt)
    if start is not None:
        node.set(qn("w:start"), str(start))
    elif node.get(qn("w:start")) is not None:
        del node.attrib[qn("w:start")]


def add_footer_page_number(sec):
    sec.footer.is_linked_to_previous = False
    par = sec.footer.paragraphs[0]
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    clear_indent(par)
    for kind in ("begin", "instr", "end"):
        run = par.add_run()
        set_run_font(run, en="Times New Roman", size=10.5)
        if kind == "instr":
            instr = OxmlElement("w:instrText")
            instr.set(qn("xml:space"), "preserve")
            instr.text = " PAGE "
            run._r.append(instr)
        else:
            fld = OxmlElement("w:fldChar")
            fld.set(qn("w:fldCharType"), kind)
            run._r.append(fld)


def clear_footer(sec):
    sec.footer.is_linked_to_previous = False
    par = sec.footer.paragraphs[0]
    for run in list(par.runs):
        run._r.getparent().remove(run._r)


def add_header(sec, text="湖南涉外经济学院本科期末考查论文"):
    sec.header.is_linked_to_previous = False
    par = sec.header.paragraphs[0]
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    clear_indent(par)
    for run in list(par.runs):
        run._r.getparent().remove(run._r)
    set_run_font(par.add_run(text), cn="宋体", size=10.5)


def clear_header(sec):
    sec.header.is_linked_to_previous = False
    par = sec.header.paragraphs[0]
    for run in list(par.runs):
        run._r.getparent().remove(run._r)


def heading_style(doc, name, size, space):
    st = doc.styles[name]
    st.font.name = "Times New Roman"
    st.font.size = Pt(size)
    st.font.bold = True
    st.font.color.rgb = None
    rpr = st.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:ascii"), "Times New Roman")
    rfonts.set(qn("w:hAnsi"), "Times New Roman")
    rfonts.set(qn("w:eastAsia"), "黑体")
    pf = st.paragraph_format
    pf.space_before = Pt(space)
    pf.space_after = Pt(space)
    pf.line_spacing = 1.25
    pf.first_line_indent = Pt(0)
    return st


def _copy_rpr(src_run, dst_run):
    rpr = src_run._r.find(qn("w:rPr"))
    if rpr is not None:
        dst_run._r.insert(0, deepcopy(rpr))


def fill_cover(doc):
    """在模板原件上填写封面：只替换文字，模板的段落/表格 XML 一律不动，格式 100% 一致。"""
    values = [TITLE, AUTHOR, COLLEGE, MAJOR, STUDENT_ID, ADVISOR]
    for ri, (row, val) in enumerate(zip(doc.tables[0].rows, values)):
        par = row.cells[1].paragraphs[0]
        runs = list(par.runs)
        if not runs:
            continue
        first = runs[0]
        for r in runs[1:]:
            r._r.getparent().remove(r._r)
        if ri == 0:
            # 18 字题目在二号字下必然折行，断在语义处，避免拆开「系统」
            first.text = "面向智慧物流的仓储管理"
            br = par.add_run()
            _copy_rpr(first, br)
            br.add_break()
            second = par.add_run("系统设计与实现")
            _copy_rpr(first, second)
        else:
            first.text = val
        # 模板占位文字是蓝色提示色，实际填写内容应为黑色
        for r in par.runs:
            r.font.color.rgb = RGBColor(0, 0, 0)

    # 日期段：清空模板占位「二〇  年  月  日（填写时间要用中文）」，写入实际日期
    dp = doc.paragraphs[10]
    runs = list(dp.runs)
    for r in runs[1:]:
        r._r.getparent().remove(r._r)
    if runs:
        runs[0].text = DATE_CN
        runs[0].font.color.rgb = RGBColor(0, 0, 0)


def build():
    # 以学校模板为底稿：封面整段保留模板原始 XML，只替换文字
    doc = Document(TEMPLATE)
    body = doc.element.body
    for el in list(body.iterchildren())[12:]:
        if el.tag == qn("w:sectPr"):
            continue          # 保留文档级 sectPr 作为第二（摘要）节
        body.remove(el)

    # 统一为 Word 2013+ 兼容级别，避免 Word 顶部显示“兼容性模式”
    for ch in doc.settings.element:
        if ch.tag.endswith("compat"):
            for sub in ch:
                if (sub.tag.endswith("compatSetting")
                        and sub.get(qn("w:name")) == "compatibilityMode"):
                    sub.set(qn("w:val"), "15")

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)
    rpr = normal.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:ascii"), "Times New Roman")
    rfonts.set(qn("w:hAnsi"), "Times New Roman")
    rfonts.set(qn("w:eastAsia"), "宋体")
    normal.paragraph_format.line_spacing = 1.25
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(0)

    heading_style(doc, "Heading 1", 18, 9)
    heading_style(doc, "Heading 2", 14, 7)

    # ============================================================ 封面（模板原件）
    sec1 = doc.sections[0]
    setup_section(sec1)
    clear_header(sec1)
    clear_footer(sec1)
    fill_cover(doc)

    # ============================================================ 摘要 + Abstract
    sec2 = doc.sections[-1]
    setup_section(sec2)
    set_page_number_format(sec2, "upperRoman", 1)
    clear_header(sec2)
    add_footer_page_number(sec2)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    clear_indent(p)
    p.paragraph_format.space_after = Pt(12)
    set_run_font(p.add_run("摘    要"), cn="黑体", size=18, bold=True)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    set_first_line(p, 2)
    p.paragraph_format.line_spacing = 1.25
    set_run_font(p.add_run(ABSTRACT), cn="宋体", size=12)

    p = doc.add_paragraph()
    clear_indent(p)
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.line_spacing = 1.25
    set_run_font(p.add_run("关键词："), cn="黑体", size=12, bold=True)
    set_run_font(p.add_run("；".join(KEYWORDS)), cn="宋体", size=12)

    p = doc.add_paragraph()
    p.paragraph_format.page_break_before = True
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    clear_indent(p)
    p.paragraph_format.space_after = Pt(12)
    set_run_font(p.add_run("ABSTRACT"), en="Times New Roman", size=18, bold=True)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    set_first_line(p, 2)
    p.paragraph_format.line_spacing = 1.25
    set_run_font(p.add_run(ABSTRACT_EN), en="Times New Roman", size=12)

    p = doc.add_paragraph()
    clear_indent(p)
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.line_spacing = 1.25
    set_run_font(p.add_run("Keywords: "), en="Times New Roman", size=12, bold=True)
    set_run_font(p.add_run("; ".join(KEYWORDS_EN)), en="Times New Roman", size=12)

    # ============================================================ 正文
    sec3 = doc.add_section(WD_SECTION.NEW_PAGE)
    setup_section(sec3)
    set_page_number_format(sec3, "decimal", 1)
    add_header(sec3)
    add_footer_page_number(sec3)

    for level, title, paras in BODY:
        if level == 1:
            hp = doc.add_paragraph(title, style="Heading 1")
            hp.alignment = WD_ALIGN_PARAGRAPH.CENTER
            clear_indent(hp)
        else:
            hp = doc.add_paragraph(title, style="Heading 2")
            clear_indent(hp)
        if paras:
            for text in paras:
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                p.paragraph_format.line_spacing = 1.25
                set_first_line(p, 2)
                set_run_font(p.add_run(text), cn="宋体", size=12)

    # ============================================================ 参考文献
    p = doc.add_paragraph()
    p.paragraph_format.page_break_before = True
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    clear_indent(p)
    p.paragraph_format.space_after = Pt(12)
    set_run_font(p.add_run("参 考 文 献"), cn="黑体", size=18, bold=True)

    for i, ref in enumerate(REFERENCES, 1):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.25
        p.paragraph_format.space_after = Pt(3)
        ppr = p._p.get_or_add_pPr()
        ind = OxmlElement("w:ind")
        ind.set(qn("w:left"), "420")
        ind.set(qn("w:hanging"), "420")
        ppr.append(ind)
        set_run_font(p.add_run(f"[{i}] {ref}"), cn="宋体", size=10.5)

    doc.save(DOCX)
    return DOCX


def stats():
    body = "".join(t for _, _, paras in BODY if paras for t in paras)
    han = len(re.findall(r"[\u4e00-\u9fff]", body))
    en = len(re.findall(r"[A-Za-z0-9]+(?:[.\-%][A-Za-z0-9]+)*", body))
    print(f"正文汉字: {han}  正文英文/数字词: {en}  正文近似字数: {han + en}")
    print(f"中文摘要: {len(ABSTRACT)} 字符 / {len(re.findall(chr(92)+'u4e00-'+chr(92)+'u9fff', ABSTRACT)) if False else len(re.findall(r'[一-龥]', ABSTRACT))} 汉字")
    print(f"英文摘要: {len(re.findall(r'[A-Za-z]+', ABSTRACT_EN))} words")


if __name__ == "__main__":
    os.makedirs(OUT_DIR, exist_ok=True)
    print("DOCX:", build())
    stats()

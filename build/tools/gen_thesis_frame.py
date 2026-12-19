# -*- coding: utf-8 -*-
"""
生成毕业论文的框架性内容：
  中文摘要 + 关键词、英文摘要 + Keywords、目录（真实 TOC 域）、正文提纲、致谢

排版依据：01-文档/99-格式模板/论文撰写规范-要点摘录.md
  A4、页边距 30/25/25/25 mm、页眉 20 mm、页脚 15 mm
  一级标题 黑体小二加粗；二级 黑体四号；三级 黑体小四；正文 宋体小四、1.25 倍行距、首行缩进 2 字符
  摘要/目录 页码用罗马数字；正文起用阿拉伯数字
"""
import io
import json
import os
import re

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Mm, Pt, RGBColor

OUT_DIR = r"D:\DeepSeekXM\XM01\01-文档\04-毕业设计论文"
DOCX = os.path.join(OUT_DIR, "毕业设计-摘要与正文提纲-v1-20261026.docx")
MD = os.path.join(OUT_DIR, "毕业设计-摘要与正文提纲-v1-20261026.md")

TITLE = "基于货位分配与拣货路径优化的仓储管理系统的设计与实现"
# 课题申报系统限制题目 2~25 字，以 18 字主标题为准，不再加副标题。
SUBTITLE = ""

# ---------------------------------------------------------------- 文本内容
ABSTRACT_CN = (
    "随着电子商务与即时配送的发展，仓储作业效率直接影响物流成本与订单履约速度。"
    "传统仓储管理系统多停留在单据电子化层面，货位分配依赖人工经验、拣货顺序依靠固定规则，"
    "致使高频商品远离出入口、拣货员频繁往返，行走距离居高不下。"
    "本文以智慧物流为背景，设计并实现一套仓储管理系统，将货位分配与拣货路径优化作为核心内容。"
    "系统采用前后端分离架构，共 18 张数据表、68 个 REST 接口，"
    "覆盖权限、库位、商品、出入库、盘点与报表等业务。"
    "在此基础上将两类决策问题抽象为可计算模型："
    "货位分配以出库频次与货位至出入口距离乘积之和为目标，"
    "拣货路径以单次拣选行走距离最短为目标，属于带通道约束的旅行商问题。"
    "求解上实现随机、频次贪心、ABC 分区贪心与遗传算法，"
    "以及 S 型穿越、最大间隙、最近邻与蚁群算法，并以精确最优解为参照。"
    "200 商品、200 货位的算例表明：频次贪心与遗传算法使目标值相对随机分配降低 60.52%；"
    "蚁群算法使拣货距离相对 S 型降低 17.05%～34.67%，与最优解平均偏差仅 0.25%。"
    "系统最慢接口响应 52.5 ms，100 并发成功率 100%，指标达到任务书要求，验证了方案可行。"
)

KEYWORDS_CN = ["智慧物流", "仓储管理系统", "货位分配", "拣货路径优化", "蚁群算法"]

ABSTRACT_EN = (
    "With the rapid development of e-commerce and instant delivery, warehousing efficiency has become "
    "a key factor affecting logistics cost and order fulfillment speed. Traditional warehouse management "
    "systems often stop at digitizing documents: slotting relies on manual experience and picking follows "
    "fixed rules, so fast-moving items end up far from the input/output point and pickers travel back and "
    "forth, keeping travel distance high. Taking smart logistics as the application background, this thesis "
    "designs and implements a warehouse management system and treats slotting and picking route optimization "
    "as its core research content. The system adopts a front-end/back-end separated architecture: the back "
    "end is built on Spring Boot and MyBatis-Plus, the front end on Vue 3 and Element Plus, and the data "
    "layer on MySQL, with 18 tables and 68 REST endpoints covering permissions, warehouse and locations, "
    "products, inbound and outbound, inventory, stocktaking and reporting. On top of this closed business "
    "loop, the two decision problems are formalized as computable models: slotting minimizes the sum of "
    "products of item outbound frequency and location distance to the input/output point, while picking "
    "minimizes the travel distance of a single picking tour, which is a traveling salesman problem with "
    "aisle constraints. For solving, slotting implements random assignment, frequency greedy, ABC-zoned "
    "greedy and a genetic algorithm, and picking implements S-shape, largest gap, nearest neighbor and ant "
    "colony optimization, benchmarked against exact optimal solutions. Experiments on a baseline instance "
    "of 200 items and 200 locations show that frequency greedy and the genetic algorithm reduce the "
    "theoretical objective by 60.52% relative to random assignment, and that ant colony optimization reduces "
    "picking travel distance by 17.05%-34.67% relative to S-shape, with an average deviation of only 0.25% "
    "from the exact optimum. The slowest endpoint responded in 52.5 ms and 100 concurrent requests all "
    "succeeded, meeting every target in the project assignment and confirming the effectiveness and "
    "engineering feasibility of the proposed approach."
)

KEYWORDS_EN = [
    "smart logistics",
    "warehouse management system",
    "slotting",
    "picking route optimization",
    "ant colony optimization",
]

# (级别, 标题, 要点)
OUTLINE = [
    (1, "第一章 绪论", None),
    (2, "1.1 研究背景与意义", "从电子商务与即时配送的高速增长切入，说明仓储环节在物流总成本中的占比与订单履约时效的关系；"
                              "指出中小企业仓储的两个典型问题——货位分配靠人工经验、拣货顺序按固定规则，导致行走距离居高不下；"
                              "据此说明本文的研究价值：既解决工程实现问题，也验证两类优化算法在真实业务数据上的效果。"),
    (2, "1.2 国内外研究现状", None),
    (3, "1.2.1 仓储管理系统研究现状", "梳理 WMS 从单据电子化到流程集成、再到决策智能化的发展脉络；"
                                      "说明国内中小企业 WMS 的应用现状与主要短板。"),
    (3, "1.2.2 货位分配研究现状", "归纳随机分配、分类分区、基于频次、基于商品相关性等主流策略；"
                                  "介绍遗传算法、模拟退火等智能优化方法在货位分配中的应用与效果。"),
    (3, "1.2.3 拣货路径优化研究现状", "比较 S 型穿越、最大间隙、最近邻等启发式策略的适用场景；"
                                      "综述蚁群算法、遗传算法等元启发式方法求解拣货路径问题的研究进展。"),
    (3, "1.2.4 研究现状评述", "指出既有研究多停留在纯算法仿真，缺少与业务系统的深度集成，"
                              "且对比实验的算例与口径不统一；由此引出本文的研究切入点。"),
    (2, "1.3 研究内容与技术路线", "列出四项研究内容：系统设计与实现、货位分配建模与求解、拣货路径建模与求解、实验验证；"
                                  "给出技术路线图（需求分析→系统设计→算法设计→编码实现→实验验证）。"),
    (2, "1.4 论文组织结构", "逐章概述六章内容与本论文的组织关系。"),

    (1, "第二章 相关技术与理论基础", None),
    (2, "2.1 系统开发技术", None),
    (3, "2.1.1 前后端分离与 REST 架构", "说明前后端分离的动因与优势、JSON 数据交互方式，以及令牌式认证在分离架构中的作用。"),
    (3, "2.1.2 Spring Boot 与 MyBatis-Plus", "介绍自动装配、起步依赖与内嵌容器；说明 MyBatis-Plus 的通用 CRUD、条件构造器与逻辑删除。"),
    (3, "2.1.3 Vue 3 与 Element Plus", "介绍组合式 API、响应式原理与单文件组件；说明组件库在表格、表单、弹窗等业务场景的复用价值。"),
    (3, "2.1.4 MySQL 与 Druid", "说明 InnoDB 事务特性、字符集与索引设计；介绍 Druid 连接池的监控与校验能力。"),
    (2, "2.2 仓储作业基本理论", None),
    (3, "2.2.1 仓储作业流程", "梳理入库、上架、存储、拣选、复核、出库的完整流程，明确各环节的数据对象与状态变化。"),
    (3, "2.2.2 货位分配原则", "归纳就近原则、分类原则、相关性原则与周转率原则，说明各原则的适用条件与冲突。"),
    (3, "2.2.3 ABC 分类法", "介绍帕累托法则在库存管理中的应用，给出按累计出库频次占比划分 A/B/C 三类的判定方法。"),
    (2, "2.3 路径优化理论基础", None),
    (3, "2.3.1 旅行商问题", "给出 TSP 的形式化定义与计算复杂性，说明拣货路径问题是带通道约束的 TSP 变体。"),
    (3, "2.3.2 蚁群算法", "说明信息素机制、启发式因子、状态转移规则与信息素更新公式，分析其参数含义。"),
    (3, "2.3.3 遗传算法", "说明编码方案、适应度函数、选择、交叉与变异算子，分析早熟收敛的成因。"),
    (2, "2.4 本章小结", "总结本章技术选型与理论工具的适用性。"),

    (1, "第三章 系统需求分析与总体设计", None),
    (2, "3.1 需求分析", None),
    (3, "3.1.1 业务流程分析", "以入库、出库、拣货、盘点为主线绘制业务流程图，识别参与角色与关键数据。"),
    (3, "3.1.2 功能需求", "按九个模块展开功能需求，给出用例图与主要用例描述。"),
    (3, "3.1.3 非功能需求", "明确性能指标（接口响应 ≤1 s、支持 ≥100 并发）、安全要求（认证与最小权限）、可维护性要求。"),
    (2, "3.2 系统总体设计", None),
    (3, "3.2.1 总体架构", "给出表现层、接口层、业务层、数据层的分层架构，说明各层职责与依赖方向。"),
    (3, "3.2.2 技术选型论证", "对比候选技术方案并说明取舍理由，形成选型结论。"),
    (2, "3.3 功能模块划分", "给出模块结构图，说明模块间的调用关系与数据流。"),
    (2, "3.4 数据库设计", None),
    (3, "3.4.1 概念模型", "绘制 E-R 图，识别商品、货位、库存、单据、用户等核心实体及其联系。"),
    (3, "3.4.2 逻辑结构", "给出 18 张数据表的字段、类型、主外键与约束，说明软删除与审计字段的统一设计。"),
    (3, "3.4.3 索引设计", "说明高频查询字段上的索引选择依据，以及与写入开销的权衡。"),
    (2, "3.5 权限模型设计", "采用基于角色的访问控制，说明权限编码的命名规则、角色与权限的映射，以及请求拦截的校验流程。"),
    (2, "3.6 本章小结", "总结需求与设计结论。"),

    (1, "第四章 货位分配与拣货路径优化算法设计", None),
    (2, "4.1 问题描述与数学建模", None),
    (3, "4.1.1 仓库布局与距离度量", "给出巷道数、纵深、巷道间距与货架间距的参数化布局，说明曼哈顿距离的计算方式。"),
    (3, "4.1.2 货位分配模型", "定义决策变量、目标函数（出库频次与距离乘积的累加和）与约束条件，说明模型假设。"),
    (3, "4.1.3 拣货路径模型", "将拣货路径形式化为带通道约束的 TSP 变体，明确路径起点、终点与通道穿越规则。"),
    (2, "4.2 货位分配算法设计", None),
    (3, "4.2.1 随机分配策略", "作为对照基线的实现方式与随机性来源。"),
    (3, "4.2.2 频次贪心策略", "按出库频次降序与货位距离升序对齐分配，说明其在该目标下的最优性条件。"),
    (3, "4.2.3 ABC 分区贪心策略", "先按 ABC 分类划分货位区域，再在区域内按频次贪心分配，说明分区粒度的取舍。"),
    (3, "4.2.4 遗传算法设计", "给出编码方案、适应度函数、选择与交叉变异算子、种群规模与迭代次数的参数设置。"),
    (2, "4.3 拣货路径算法设计", None),
    (3, "4.3.1 S 型穿越策略", "说明沿巷道贯通穿越的行进规则与适用布局，作为对照基线。"),
    (3, "4.3.2 最大间隙策略", "说明在往返式行进中跳过最大间隙的判定方法。"),
    (3, "4.3.3 最近邻策略", "说明贪婪构造过程及其易陷入局部最优的原因。"),
    (3, "4.3.4 蚁群算法设计", "给出拣货点图的构建方式、信息素初始化、状态转移概率、信息素更新与终止条件，说明参数取值依据。"),
    (2, "4.4 算法复杂度与实现要点", "分析四种策略的时间复杂度与空间开销；说明大规模算例下的性能折中（如抽样、迭代上限）。"),
    (2, "4.5 本章小结", "总结两类算法的设计要点与相互关系。"),

    (1, "第五章 系统实现", None),
    (2, "5.1 开发环境与工程结构", "列出软硬件环境与版本；说明后端分层包结构与前端目录组织。"),
    (2, "5.2 认证与权限实现", "说明令牌签发与校验流程、请求拦截器的权限判定、用户上下文的线程绑定与清理，以及前端菜单与路由的权限过滤。"),
    (2, "5.3 仓储业务模块实现", None),
    (3, "5.3.1 入库管理实现", "说明入库单创建、审核与上架流程，以及推荐货位接口的调用方式与结果展示。"),
    (3, "5.3.2 出库管理实现", "说明出库单生成、库存校验与就近分配货位的实现逻辑，以及并发下的库存扣减处理。"),
    (3, "5.3.3 库存与盘点实现", "说明库存台账、占用货位统计与盘点差异处理。"),
    (2, "5.4 算法模块实现", None),
    (3, "5.4.1 算法服务接口设计", "说明算法内核与业务系统的解耦方式、输入输出数据结构与异常处理。"),
    (3, "5.4.2 货位优化功能实现", "说明优化方案的生成、预览指标（优化前后目标值对比）与落库执行。"),
    (3, "5.4.3 拣货路径规划功能实现", "说明拣货任务聚合、路径求解与平面图可视化展示。"),
    (2, "5.5 统计报表与可视化", "说明算法效果与库存作业两类报表的指标口径与图表实现。"),
    (2, "5.6 本章小结", "总结实现要点与关键问题的处理方式。"),

    (1, "第六章 系统测试与实验分析", None),
    (2, "6.1 测试环境与方案", "说明测试环境、数据准备与测试层次：模块回归、权限矩阵、交付验收三类，共 709 项检查。"),
    (2, "6.2 功能测试", "给出测试用例设计原则、覆盖范围与执行结果，说明业务闭环的可达性。"),
    (2, "6.3 性能测试", "给出接口响应时间与并发测试结果：最慢接口 52.5 ms，100 并发成功率 100%，平均 193 ms、P95 216 ms。"),
    (2, "6.4 货位分配实验", None),
    (3, "6.4.1 实验设置", "说明算例规模（200 商品、200 货位）、出库频次的 Zipf 分布与扰动、订单采样方式与评价指标。"),
    (3, "6.4.2 结果与分析", "对比四种策略的理论目标值与仿真拣货距离，报告 60.52% 的理论降幅与 46.67% 的仿真降幅；"
                            "分析遗传算法在纯距离目标下收敛到与频次贪心相同解的原因，说明引入现实约束的必要性。"),
    (2, "6.5 拣货路径实验", None),
    (3, "6.5.1 实验设置", "说明拣货点规模（10～80）、重复次数与随机订单生成方式，以 S 型穿越为基线。"),
    (3, "6.5.2 结果与分析", "对比四种策略在不同规模下的行走距离与耗时，报告蚁群算法 17.05%～34.67% 的降幅，"
                            "分析规模增大时各策略的稳定性差异。"),
    (2, "6.6 与最优解的偏差分析", "以 Held-Karp 动态规划求得的精确最优解为基准，比较各策略的平均偏差与命中率，"
                                  "报告蚁群算法 0.25% 的平均偏差。"),
    (2, "6.7 参数敏感性分析", "考察信息素权重、启发式因子与挥发系数对解质量与耗时的影响，给出参数取值建议。"),
    (2, "6.8 本章小结", "汇总测试与实验结论，对照任务书指标逐项说明达成情况。"),

    (1, "结  论", "总结全文工作：完成了仓储管理系统的设计与实现，建立了货位分配与拣货路径的数学模型，"
                  "实现了多策略求解并完成对比实验；提炼主要结论与创新点；"
                  "指出不足（纯距离目标下遗传算法优势不明显、算例规模有限、未考虑商品相关性与容量约束）"
                  "与后续改进方向。"),

    (1, "参考文献", "按 GB/T 7714-2015 著录，不少于 15 篇，其中外文不少于 2 篇、近五年文献不少于总数 1/3。"),

    (1, "致  谢", None),

    (1, "附录 A  主要源程序清单", "列出算法内核与关键业务类的文件路径与职责说明。"),
    (1, "附录 B  数据库表结构", "给出 18 张表的建表语句或字段清单。"),
]

ACK = [
    "行文至此，本论文的写作已接近尾声。从选题论证、需求分析、系统设计与编码实现，到实验开展与论文撰写，"
    "前后历时数月。其间得到许多师长、同学与家人的帮助和支持，在此谨致以诚挚的谢意。",

    "首先感谢我的指导教师胡德鹏老师。从选题方向的确定、研究方案的推敲，到系统实现中遇到的具体问题，"
    "再到论文初稿的逐章审阅，老师都给予了耐心细致的指导。老师严谨的治学态度和务实的工程作风，"
    "使我在专业能力之外，更学到对待技术问题应有的谨慎与坚持。",

    "感谢学院各位任课老师在本科阶段的悉心教导。数据结构、运筹学、数据库原理与软件工程等课程，"
    "为本文的算法建模与系统实现打下了基础；正是这些课程训练，让我在面对货位分配与路径优化问题时，"
    "能够较快地完成从业务问题到数学模型的转换。",

    "感谢同专业的同学与室友。在系统联调与测试阶段，他们协助完成了多轮功能验证，"
    "并从使用者角度提出了许多有价值的改进意见；在日常讨论中，他们的质疑也促使我重新审视若干设计取舍。",

    "感谢我的家人。多年求学路上，他们始终给予我无条件的理解与支持，让我能够安心完成学业。",

    "本文虽经多次修改，受本人学识与工程经验所限，系统中仍有可改进之处，论文的论述也难免存在疏漏，"
    "恳请各位老师批评指正。",
]


# ---------------------------------------------------------------- 排版工具
def set_run_font(run, cn=None, en="Times New Roman", size=None, bold=None, color=None):
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold
    if color is not None:
        run.font.color.rgb = color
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


def set_first_line_chars(par, chars=2, pt_per_char=12):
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
    else:
        # add_section 会克隆上一节的 pgNumType（含 w:start），
        # 若不清除，英文摘要与目录会各自从「Ⅰ」重新开始编号。
        # 删除 w:start 才能承接上一节的连续编号。
        if node.get(qn("w:start")) is not None:
            del node.attrib[qn("w:start")]


def add_page_number_footer(sec):
    sec.footer.is_linked_to_previous = False
    par = sec.footer.paragraphs[0]
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    clear_indent(par)
    for kind, text in (("begin", None), ("instr", " PAGE "), ("end", None)):
        run = par.add_run()
        set_run_font(run, en="Times New Roman", size=10.5)
        if kind == "instr":
            instr = OxmlElement("w:instrText")
            instr.set(qn("xml:space"), "preserve")
            instr.text = text
            run._r.append(instr)
        else:
            fld = OxmlElement("w:fldChar")
            fld.set(qn("w:fldCharType"), kind)
            run._r.append(fld)


def set_header_text(sec, text):
    sec.header.is_linked_to_previous = False
    par = sec.header.paragraphs[0]
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    clear_indent(par)
    for run in list(par.runs):
        run._r.getparent().remove(run._r)
    run = par.add_run(text)
    set_run_font(run, cn="宋体", en="Times New Roman", size=10.5)


def clear_header(sec):
    sec.header.is_linked_to_previous = False
    par = sec.header.paragraphs[0]
    for run in list(par.runs):
        run._r.getparent().remove(run._r)


def add_heading_style(doc, name, size, space):
    st = doc.styles[name]
    st.font.name = "Times New Roman"
    st.font.size = Pt(size)
    st.font.bold = True
    st.font.color.rgb = RGBColor(0, 0, 0)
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


def ensure_toc_styles(doc):
    """预置 TOC 1/2/3 样式，供 Word 生成目录时套用（宋体小四、点线引导、右对齐页码）。"""
    specs = [("TOC 1", 0.0, True), ("TOC 2", 0.74, False), ("TOC 3", 1.48, False)]
    for name, indent_cm, bold in specs:
        try:
            st = doc.styles[name]
        except KeyError:
            st = doc.styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
            st.base_style = doc.styles["Normal"]
        st.font.name = "Times New Roman"
        st.font.size = Pt(12)
        st.font.bold = bold
        st.font.color.rgb = RGBColor(0, 0, 0)
        rpr = st.element.get_or_add_rPr()
        rfonts = rpr.find(qn("w:rFonts"))
        if rfonts is None:
            rfonts = OxmlElement("w:rFonts")
            rpr.append(rfonts)
        rfonts.set(qn("w:ascii"), "Times New Roman")
        rfonts.set(qn("w:hAnsi"), "Times New Roman")
        rfonts.set(qn("w:eastAsia"), "宋体")
        pf = st.paragraph_format
        pf.left_indent = Cm(indent_cm)
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        pf.line_spacing = 1.25
        pf.first_line_indent = Pt(0)
        pf.tab_stops.add_tab_stop(Cm(15.8), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)


def add_toc_placeholder(doc):
    """
    在目录页插入空的 TOC 域，条目与页码交给 Word 生成。

    为什么交给 Word：目录页码取决于 Word 自身的分页结果，自行推算或
    借用其它排版引擎都会与 Word 出现偏差。生成后由
    build/tools/_word_update_toc.ps1 打开 Word、更新该域并保存。
    """
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.line_spacing = 1.25

    def fld(kind):
        run = p.add_run()
        node = OxmlElement("w:fldChar")
        node.set(qn("w:fldCharType"), kind)
        run._r.append(node)

    fld("begin")
    run = p.add_run()
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = ' TOC \\o "1-3" \\h \\z \\u '
    run._r.append(instr)
    fld("separate")
    run = p.add_run("（目录由 Word 生成：按 F9 或右键“更新域”可刷新页码）")
    set_run_font(run, cn="宋体", size=10.5, color=RGBColor(0x80, 0x80, 0x80))
    fld("end")


def build():
    doc = Document()

    # 正文默认样式：宋体小四、1.25 倍行距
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

    add_heading_style(doc, "Heading 1", 18, 9)   # 小二，段前后 0.5 行
    add_heading_style(doc, "Heading 2", 14, 7)   # 四号
    add_heading_style(doc, "Heading 3", 12, 6)   # 小四

    # ---------------- 第 1 节：中文摘要（罗马页码）
    sec1 = doc.sections[0]
    setup_section(sec1)
    set_page_number_format(sec1, "upperRoman", 1)
    clear_header(sec1)
    add_page_number_footer(sec1)

    title_par = doc.add_paragraph()
    title_par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    clear_indent(title_par)
    run = title_par.add_run(TITLE)
    set_run_font(run, cn="黑体", size=18, bold=True)
    if SUBTITLE:
        sub_par = doc.add_paragraph()
        sub_par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        clear_indent(sub_par)
        run = sub_par.add_run(SUBTITLE)
        set_run_font(run, cn="黑体", size=12, bold=False)

    head = doc.add_paragraph()
    head.alignment = WD_ALIGN_PARAGRAPH.CENTER
    clear_indent(head)
    head.paragraph_format.space_before = Pt(12)
    head.paragraph_format.space_after = Pt(12)
    run = head.add_run("摘    要")
    set_run_font(run, cn="黑体", size=18, bold=True)

    body = doc.add_paragraph()
    body.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    body.paragraph_format.line_spacing = 1.25
    set_first_line_chars(body, 2)
    run = body.add_run(ABSTRACT_CN)
    set_run_font(run, cn="宋体", size=12)

    kw = doc.add_paragraph()
    kw.paragraph_format.space_before = Pt(12)
    kw.paragraph_format.line_spacing = 1.25
    clear_indent(kw)
    run = kw.add_run("关键词：")
    set_run_font(run, cn="黑体", size=12, bold=True)
    run = kw.add_run("；".join(KEYWORDS_CN))
    set_run_font(run, cn="宋体", size=12)

    # ---------------- 第 2 节：英文摘要
    sec2 = doc.add_section(WD_SECTION.NEW_PAGE)
    setup_section(sec2)
    set_page_number_format(sec2, "upperRoman")
    clear_header(sec2)
    add_page_number_footer(sec2)

    head = doc.add_paragraph()
    head.alignment = WD_ALIGN_PARAGRAPH.CENTER
    clear_indent(head)
    head.paragraph_format.space_after = Pt(12)
    run = head.add_run("ABSTRACT")
    set_run_font(run, en="Times New Roman", size=18, bold=True)

    body = doc.add_paragraph()
    body.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    body.paragraph_format.line_spacing = 1.25
    set_first_line_chars(body, 2)
    run = body.add_run(ABSTRACT_EN)
    set_run_font(run, en="Times New Roman", size=12)

    kw = doc.add_paragraph()
    kw.paragraph_format.space_before = Pt(12)
    kw.paragraph_format.line_spacing = 1.25
    clear_indent(kw)
    run = kw.add_run("Keywords: ")
    set_run_font(run, en="Times New Roman", size=12, bold=True)
    run = kw.add_run("; ".join(KEYWORDS_EN))
    set_run_font(run, en="Times New Roman", size=12)

    # ---------------- 第 3 节：目录
    sec3 = doc.add_section(WD_SECTION.NEW_PAGE)
    setup_section(sec3)
    set_page_number_format(sec3, "upperRoman")
    clear_header(sec3)
    add_page_number_footer(sec3)

    head = doc.add_paragraph()
    head.alignment = WD_ALIGN_PARAGRAPH.CENTER
    clear_indent(head)
    head.paragraph_format.space_after = Pt(12)
    run = head.add_run("目    录")
    set_run_font(run, cn="黑体", size=18, bold=True)

    ensure_toc_styles(doc)
    add_toc_placeholder(doc)

    # ---------------- 第 4 节：正文提纲
    sec4 = doc.add_section(WD_SECTION.NEW_PAGE)
    setup_section(sec4)
    set_page_number_format(sec4, "decimal", 1)
    set_header_text(sec4, "湖南涉外经济学院本科生毕业论文（设计）")
    add_page_number_footer(sec4)

    for level, text, note in OUTLINE:
        if level == 1:
            doc.add_paragraph(text, style="Heading 1")
        elif level == 2:
            doc.add_paragraph(text, style="Heading 2")
        else:
            doc.add_paragraph(text, style="Heading 3")
        if note:
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.line_spacing = 1.25
            p.paragraph_format.space_before = Pt(3)
            p.paragraph_format.space_after = Pt(6)
            set_first_line_chars(p, 2, pt_per_char=10.5)
            run = p.add_run("【要点】" + note)
            set_run_font(run, cn="宋体", size=10.5, color=RGBColor(0x59, 0x59, 0x59))

        # 致谢正文必须紧跟「致  谢」标题写。
        # 若放到循环之外，会排在附录 A/B 之后，正文与目录页码就错位了。
        if re.sub(r"\s+", "", text) == "致谢":
            for para_text in ACK:
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                p.paragraph_format.line_spacing = 1.25
                set_first_line_chars(p, 2)
                run = p.add_run(para_text)
                set_run_font(run, cn="宋体", size=12)

    # 与 thesis-creator 的做法一致：写 updateFields，Word 打开时会提示更新域，
    # 学生后续增删内容后按提示更新即可刷新目录页码。
    settings = doc.settings.element
    if settings.find(qn("w:updateFields")) is None:
        update = OxmlElement("w:updateFields")
        update.set(qn("w:val"), "true")
        settings.append(update)

    doc.save(DOCX)
    return DOCX


def build_md():
    lines = []
    lines.append("# " + TITLE)
    lines.append("")
    if SUBTITLE:
        lines.append(SUBTITLE)
        lines.append("")
    lines.append("> 本文档为毕业设计框架：中文摘要、英文摘要、目录、正文提纲、致谢。")
    lines.append("> 排版规范见 `01-文档/99-格式模板/论文撰写规范-要点摘录.md`。")
    lines.append("")

    lines.append("## 摘  要")
    lines.append("")
    lines.append(ABSTRACT_CN)
    lines.append("")
    lines.append("**关键词：**" + "；".join(KEYWORDS_CN))
    lines.append("")

    lines.append("## ABSTRACT")
    lines.append("")
    lines.append(ABSTRACT_EN)
    lines.append("")
    lines.append("**Keywords:** " + "; ".join(KEYWORDS_EN))
    lines.append("")

    lines.append("## 目  录")
    lines.append("")
    for level, text, _ in OUTLINE:
        indent = "  " * (level - 1)
        lines.append(f"{indent}- {text}")
    lines.append("")

    lines.append("## 正文提纲")
    lines.append("")
    for level, text, note in OUTLINE:
        prefix = "#" * (level + 2)
        lines.append(f"{prefix} {text}")
        lines.append("")
        if note:
            lines.append(f"> 【要点】{note}")
            lines.append("")

    lines.append("## 致  谢")
    lines.append("")
    for para in ACK:
        lines.append(para)
        lines.append("")

    content = "\n".join(lines)
    with io.open(MD, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(content)
    return MD


if __name__ == "__main__":
    os.makedirs(OUT_DIR, exist_ok=True)

    docx_path = build()
    md_path = build_md()
    print("DOCX:", docx_path)
    print("MD  :", md_path)
    print("中文摘要字数（含标点）:", len(ABSTRACT_CN))
    print("英文摘要词数:", len(ABSTRACT_EN.split()))

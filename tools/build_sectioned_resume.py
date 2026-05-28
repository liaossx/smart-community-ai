from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_ROW_HEIGHT_RULE, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor


OUTPUT = r"D:\HBuilderProjects\smart-community\廖书贤_简历_分隔版.docx"


def set_run_font(run, *, east_asia="微软雅黑", western="Calibri", size=10.5, bold=False, color=None):
    run.font.name = western
    run._element.rPr.rFonts.set(qn("w:eastAsia"), east_asia)
    run.font.size = Pt(size)
    run.bold = bold
    if color:
        run.font.color.rgb = RGBColor.from_string(color)


def remove_table_borders(table):
    tbl_pr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "nil")
        borders.append(el)
    tbl_pr.append(borders)


def shade_cell(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_margins(cell, top=80, start=120, bottom=80, end=120):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for name, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{name}"))
        if node is None:
            node = OxmlElement(f"w:{name}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def add_paragraph(cell_or_doc, text="", *, size=10.5, bold=False, color="333333", align=None, after=2, before=0, east_asia="微软雅黑"):
    p = cell_or_doc.add_paragraph()
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = 1.2
    if align:
        p.alignment = align
    run = p.add_run(text)
    set_run_font(run, east_asia=east_asia, western="Calibri", size=size, bold=bold, color=color)
    return p


def add_labeled_value(cell, label, value):
    p = cell.add_paragraph()
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.1
    r1 = p.add_run(label)
    set_run_font(r1, east_asia="微软雅黑", size=10.5, bold=True, color="4E6FB3")
    r2 = p.add_run(value)
    set_run_font(r2, east_asia="微软雅黑", size=10.5, color="333333")


def add_section_header(doc, zh, en):
    table = doc.add_table(rows=1, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    remove_table_borders(table)
    left = table.cell(0, 0)
    right = table.cell(0, 1)
    left.width = Cm(10.5)
    right.width = Cm(6.2)
    shade_cell(left, "F2F2F2")
    shade_cell(right, "F2F2F2")
    set_cell_margins(left, top=60, bottom=60)
    set_cell_margins(right, top=60, bottom=60)
    p1 = left.paragraphs[0]
    p1.paragraph_format.space_after = Pt(0)
    r1 = p1.add_run(f"◉  {zh}")
    set_run_font(r1, east_asia="微软雅黑", size=12, bold=True, color="5E7FC1")
    p2 = right.paragraphs[0]
    p2.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p2.paragraph_format.space_after = Pt(0)
    r2 = p2.add_run(en)
    set_run_font(r2, east_asia="Calibri", western="Calibri", size=10, bold=False, color="6E89C7")
    doc.add_paragraph()


def add_three_col_row(doc, left_text, middle_text, right_text):
    table = doc.add_table(rows=1, cols=3)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    remove_table_borders(table)
    widths = [Cm(4.5), Cm(6.8), Cm(5.4)]
    for idx, width in enumerate(widths):
        cell = table.cell(0, idx)
        cell.width = width
        set_cell_margins(cell, top=20, bottom=20, start=60, end=60)
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    cells = table.rows[0].cells
    for text, cell in zip([left_text, middle_text, right_text], cells):
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        run = p.add_run(text)
        set_run_font(run, east_asia="微软雅黑", size=11, bold=True, color="333333")
    doc.add_paragraph()


doc = Document()
section = doc.sections[0]
section.top_margin = Cm(1.1)
section.bottom_margin = Cm(1.1)
section.left_margin = Cm(1.35)
section.right_margin = Cm(1.35)

style = doc.styles["Normal"]
style.font.name = "Calibri"
style._element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")
style.font.size = Pt(10.5)

# top blue line
top_line = doc.add_table(rows=1, cols=1)
top_line.alignment = WD_TABLE_ALIGNMENT.CENTER
top_line.autofit = False
remove_table_borders(top_line)
shade_cell(top_line.cell(0, 0), "6D84C2")
top_line.rows[0].height = Cm(0.08)
top_line.rows[0].height_rule = WD_ROW_HEIGHT_RULE.EXACTLY

header = doc.add_table(rows=1, cols=2)
header.alignment = WD_TABLE_ALIGNMENT.CENTER
header.autofit = False
remove_table_borders(header)
info = header.cell(0, 0)
photo = header.cell(0, 1)
info.width = Cm(13.7)
photo.width = Cm(3.0)
set_cell_margins(info, top=100, bottom=40, start=80, end=80)
set_cell_margins(photo, top=40, bottom=40, start=40, end=40)

name_p = info.paragraphs[0]
name_p.paragraph_format.space_after = Pt(3)
name_run = name_p.add_run("廖书贤")
set_run_font(name_run, east_asia="黑体", size=20, bold=True, color="2E3B4E")
job_run = name_p.add_run("    Java后端开发工程师｜2026届应届生")
set_run_font(job_run, east_asia="微软雅黑", size=11, bold=False, color="667788")

info_grid = info.add_table(rows=2, cols=2)
info_grid.alignment = WD_TABLE_ALIGNMENT.LEFT
info_grid.autofit = False
remove_table_borders(info_grid)
for row in info_grid.rows:
    for cell in row.cells:
        set_cell_margins(cell, top=20, bottom=20, start=20, end=20)
add_labeled_value(info_grid.cell(0, 0), "出生年月：", "2003/07")
add_labeled_value(info_grid.cell(0, 1), "最高学历：", "大学本科")
add_labeled_value(info_grid.cell(1, 0), "联系方式：", "18003072696")
add_labeled_value(info_grid.cell(1, 1), "电子邮箱：", "2428513271@qq.com")

shade_cell(photo, "E6E6E6")
photo.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
photo_p = photo.paragraphs[0]
photo_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
photo_p.paragraph_format.space_after = Pt(0)
photo_run = photo_p.add_run("照片")
set_run_font(photo_run, east_asia="微软雅黑", size=11, bold=True, color="888888")

doc.add_paragraph()

add_section_header(doc, "教育背景", "EDUCATION")
add_three_col_row(
    doc,
    "2022.09 - 2026.07",
    "学校：广州应用科技学院",
    "专业：软件工程/本科",
)
add_paragraph(
    doc,
    "主修课程：Java程序设计、关系型数据库、非关系型数据库、分布式系统与框架、软件工程、软件测试、Web前端技术等。",
    size=10.8,
    color="3E3E3E",
    after=8,
)

add_section_header(doc, "项目经历", "PROJECTS")
add_three_col_row(
    doc,
    "核心项目",
    "项目：智慧社区微服务管理平台",
    "角色：后端开发",
)
for item in [
    "参与活动报名、停车计费等核心业务链路的后端开发与优化，重点处理并发、缓存和稳定性相关问题。",
    "针对活动报名场景下的超卖风险，采用 Redis 预扣库存 + RabbitMQ 异步落库方案，将瞬时流量前移到缓存和消息队列层，缓解数据库压力并提升接口响应速度。",
    "针对停车场道闸重复抓拍导致的重复计费问题，引入 Redis 分布式锁进行幂等控制，并优化加锁与事务开启顺序，减少高并发下数据库连接被长时间占用的情况。",
    "对车位余量查询等高频接口，使用 Spring Cache + Redis 进行缓存处理和预热，压测下平均响应时间从 292ms 降至 3ms 以内，整体吞吐有明显提升。",
    "结合 Nacos、Sentinel 和定时任务处理配置调整、限流降级及超时订单清理，提升系统在高并发场景下的稳定性。",
]:
    add_paragraph(doc, f"{item}", size=10.6, color="3E3E3E", after=1)
doc.add_paragraph()

add_section_header(doc, "专业技能", "SKILLS")
for idx, item in enumerate([
    "Java基础比较扎实，熟悉集合、异常、IO、多线程、JVM等常用知识点，平时开发时也比较注重代码规范和可读性。",
    "熟悉 Spring Boot 后端开发，了解 Spring Cloud Alibaba 常用组件，包括 Nacos、Gateway、OpenFeign、Sentinel。",
    "熟悉 MySQL 的基本使用，理解索引、事务隔离级别和常见锁机制，能够结合业务场景做基础的 SQL 分析和优化。",
    "熟悉 Redis 常见数据结构和使用场景，在项目里做过缓存设计，也处理过缓存穿透、缓存击穿这类问题。",
    "了解 RabbitMQ 的基本使用，能够用于异步处理、流量削峰和延迟任务；会使用 Git、Maven、Docker、Nginx、Postman、JMeter 等工具。",
    "前端部分接触过 Vue3 与 uni-app，能够完成基础页面联调，但整体求职方向还是偏 Java 后端开发。",
], start=1):
    add_paragraph(doc, f"{idx}.  {item}", size=10.6, color="3E3E3E", after=1)
doc.add_paragraph()

add_section_header(doc, "个人评价", "PROFILE")
for idx, item in enumerate([
    "作为 2026 届应届生，我的优势还是基础比较扎实，项目里也真正接触过并发、缓存、幂等、微服务这些后端开发里比较常见的问题。",
    "平时遇到问题会先自己查资料、看源码或者做验证，再去定位原因，习惯把问题弄清楚之后再动手处理。",
    "希望能找一份偏 Java 后端开发的岗位，在实际业务里把基础打得更深一些，也继续提升自己在系统设计和问题排查方面的能力。",
], start=1):
    add_paragraph(doc, f"{idx}.  {item}", size=10.6, color="3E3E3E", after=1)

doc.save(OUTPUT)
print(OUTPUT)

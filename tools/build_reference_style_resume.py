from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor


OUTPUT = r"D:\HBuilderProjects\smart-community\廖书贤_简历_模板参考版_v2.docx"


def set_run_font(run, *, east_asia="微软雅黑", western="Calibri", size=10.5, bold=False, color="333333"):
    run.font.name = western
    run._element.rPr.rFonts.set(qn("w:eastAsia"), east_asia)
    run.font.size = Pt(size)
    run.bold = bold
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


def set_cell_margins(cell, top=60, start=80, bottom=60, end=80):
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


def add_text(container, text, *, size=10.5, bold=False, color="333333", align=None, before=0, after=2, line=1.25, east_asia="微软雅黑"):
    p = container.add_paragraph()
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = line
    if align:
        p.alignment = align
    run = p.add_run(text)
    set_run_font(run, east_asia=east_asia, size=size, bold=bold, color=color)
    return p


def add_rich_line(container, parts, *, after=2):
    p = container.add_paragraph()
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = 1.15
    for text, kwargs in parts:
        run = p.add_run(text)
        set_run_font(run, **kwargs)
    return p


def section_header(doc, zh, en):
    table = doc.add_table(rows=1, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    remove_table_borders(table)

    left = table.cell(0, 0)
    right = table.cell(0, 1)
    left.width = Cm(12.5)
    right.width = Cm(4.0)
    shade_cell(left, "F3F4F6")
    shade_cell(right, "F3F4F6")
    set_cell_margins(left, top=24, bottom=24, start=45, end=55)
    set_cell_margins(right, top=24, bottom=24, start=45, end=55)

    p1 = left.paragraphs[0]
    p1.paragraph_format.space_after = Pt(0)
    r1 = p1.add_run(f"●  {zh}")
    set_run_font(r1, size=12, bold=True, color="5D79B6")

    p2 = right.paragraphs[0]
    p2.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p2.paragraph_format.space_after = Pt(0)
    r2 = p2.add_run(en)
    set_run_font(r2, east_asia="Calibri", western="Calibri", size=9.5, bold=False, color="6C83BF")

    doc.add_paragraph()


def three_col_meta(doc, a, b, c):
    table = doc.add_table(rows=1, cols=3)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    remove_table_borders(table)
    widths = [Cm(4.4), Cm(6.7), Cm(5.2)]
    for idx, width in enumerate(widths):
        cell = table.cell(0, idx)
        cell.width = width
        set_cell_margins(cell, top=10, bottom=10, start=0, end=10)
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        run = p.add_run([a, b, c][idx])
        set_run_font(run, size=11, bold=True, color="333333")
    doc.add_paragraph()


doc = Document()
section = doc.sections[0]
section.top_margin = Cm(1.0)
section.bottom_margin = Cm(1.0)
section.left_margin = Cm(0.95)
section.right_margin = Cm(1.0)

normal = doc.styles["Normal"]
normal.font.name = "Calibri"
normal._element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")
normal.font.size = Pt(10.5)

# top accent line
line_table = doc.add_table(rows=1, cols=1)
line_table.alignment = WD_TABLE_ALIGNMENT.CENTER
line_table.autofit = False
remove_table_borders(line_table)
shade_cell(line_table.cell(0, 0), "748CC7")
line_table.rows[0].height = Cm(0.08)

# header block
header = doc.add_table(rows=1, cols=2)
header.alignment = WD_TABLE_ALIGNMENT.CENTER
header.autofit = False
remove_table_borders(header)
left = header.cell(0, 0)
right = header.cell(0, 1)
left.width = Cm(13.6)
right.width = Cm(3.0)
set_cell_margins(left, top=70, bottom=50, start=30, end=40)
set_cell_margins(right, top=30, bottom=30, start=30, end=30)

title = left.paragraphs[0]
title.paragraph_format.space_after = Pt(3)
r = title.add_run("廖书贤")
set_run_font(r, east_asia="黑体", size=21, bold=True, color="2F3E52")
r2 = title.add_run("\n求职意向：Java后端开发工程师｜2026届应届生")
set_run_font(r2, east_asia="微软雅黑", size=10.8, bold=False, color="5E6B78")

contact_table = left.add_table(rows=2, cols=2)
contact_table.alignment = WD_TABLE_ALIGNMENT.LEFT
contact_table.autofit = False
remove_table_borders(contact_table)
for row in contact_table.rows:
    for cell in row.cells:
        set_cell_margins(cell, top=14, bottom=14, start=0, end=10)

add_rich_line(contact_table.cell(0, 0), [
    ("电话：", {"east_asia": "微软雅黑", "size": 10.5, "bold": True, "color": "5D79B6"}),
    ("18003072696", {"east_asia": "微软雅黑", "size": 10.5, "bold": False, "color": "333333"}),
], after=1)
add_rich_line(contact_table.cell(0, 1), [
    ("邮箱：", {"east_asia": "微软雅黑", "size": 10.5, "bold": True, "color": "5D79B6"}),
    ("2428513271@qq.com", {"east_asia": "微软雅黑", "size": 10.5, "bold": False, "color": "333333"}),
], after=1)
add_rich_line(contact_table.cell(1, 0), [
    ("微信：", {"east_asia": "微软雅黑", "size": 10.5, "bold": True, "color": "5D79B6"}),
    ("liaossx", {"east_asia": "微软雅黑", "size": 10.5, "bold": False, "color": "333333"}),
], after=1)
add_rich_line(contact_table.cell(1, 1), [
    ("学历：", {"east_asia": "微软雅黑", "size": 10.5, "bold": True, "color": "5D79B6"}),
    ("大学本科", {"east_asia": "微软雅黑", "size": 10.5, "bold": False, "color": "333333"}),
], after=1)

shade_cell(right, "EFEFEF")
right.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
photo_p = right.paragraphs[0]
photo_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
photo_run = photo_p.add_run("照片")
set_run_font(photo_run, size=11, bold=True, color="8B8B8B")

doc.add_paragraph()

section_header(doc, "教育背景", "EDUCATION")
three_col_meta(doc, "2022.09 - 2026.07", "学校：广州应用科技学院", "专业：软件工程/本科")
add_text(doc, "主修课程：Java程序设计、关系型数据库、非关系型数据库、分布式系统与框架、软件工程、软件测试、Web前端技术等", size=10.7, color="3D3D3D", after=2)
add_text(doc, "证书：大学英语六级（CET-6）、软考中级（软件设计师）", size=10.7, color="3D3D3D", after=8)

section_header(doc, "专业技能", "SKILLS")
skills = [
    "Java基础比较扎实，熟悉集合、异常、IO、多线程、JVM等常用知识点，平时开发时也比较注意代码规范和可读性。",
    "熟悉 Spring Boot 后端开发，了解 Spring Cloud Alibaba 微服务常用组件，包括 Nacos、Gateway、OpenFeign、Sentinel。",
    "熟悉 MySQL 的基本使用，理解索引、事务隔离级别和常见锁机制，能够结合业务场景做基础的 SQL 分析和优化。",
    "熟悉 Redis 常见数据结构和使用场景，在项目中做过缓存设计，也处理过缓存穿透、缓存击穿这类问题。",
    "了解 RabbitMQ 的基本使用，能够用于异步处理、流量削峰和延迟任务。",
    "熟悉 Git、Maven、Docker 等常用开发工具，了解 Nginx 反向代理配置，具备基本的部署和联调能力。",
    "会使用 Postman、JMeter 做接口测试和并发压测，能够根据压测结果分析接口响应和系统瓶颈。",
]
for idx, item in enumerate(skills, start=1):
    add_text(doc, f"{idx}.  {item}", size=10.6, color="3D3D3D", after=1)
doc.add_paragraph()

section_header(doc, "项目经验", "PROJECTS")
add_text(doc, "智慧社区微服务管理平台", size=11.3, bold=True, color="333333", after=1)
add_text(doc, "技术栈：Spring Boot + Spring Cloud Alibaba + MyBatis-Plus + MySQL + Redis + RabbitMQ + Docker", size=10.2, color="5A6773", after=2)
add_text(doc, "项目介绍：这是一个面向社区物业管理场景的微服务项目，包含物业缴费、活动报名、停车管理、工单处理等模块。我主要参与了活动报名、停车计费这两条业务链路的后端开发和优化，也做了一部分缓存和系统稳定性相关的改进。", size=10.5, color="3D3D3D", after=2)
projects = [
    "在活动报名场景中，原先直接依赖数据库扣减库存，并发一高就容易出现锁竞争和超卖问题。后面改成 Redis 预扣库存 + RabbitMQ 异步落库的方式，把瞬时流量先扛在缓存和消息队列这一层，响应速度比之前更快，超卖问题也得到了解决。",
    "停车场道闸上报比较频繁，重复抓拍时会带来重复计费风险。针对这个问题，我在订单处理接口中加入了 Redis 分布式锁来做幂等控制，同时调整了加锁和事务开启的顺序，减少了高并发时数据库连接被长时间占用的情况。",
    "对车位余量查询这类访问频率高的接口，使用 Spring Cache + Redis 做缓存处理，并配合定时任务做缓存预热。压测时接口平均响应时间从 292ms 降到了 3ms 以内，整体吞吐也有比较明显的提升。",
    "在系统可用性方面，结合 Nacos 做配置动态调整，使用 Sentinel 做网关限流和服务降级，同时通过定时任务处理超时未支付订单，尽量保证高并发情况下系统还能稳定运行。",
]
for idx, item in enumerate(projects, start=1):
    add_text(doc, f"{idx}.  {item}", size=10.6, color="3D3D3D", after=1)
doc.add_paragraph()

section_header(doc, "个人评价", "PROFILE")
profiles = [
    "作为 2026 届应届生，我的优势还是基础比较扎实，项目里也真正接触过并发、缓存、幂等、微服务这些后端开发里比较常见的问题。",
    "平时遇到问题会先自己查资料、看源码或者做验证，再去定位原因，习惯把问题弄清楚之后再动手处理。",
    "希望能找一份偏 Java 后端开发的岗位，在实际业务里把基础打得更深一些，也继续提升自己在系统设计和问题排查方面的能力。",
]
for idx, item in enumerate(profiles, start=1):
    add_text(doc, f"{idx}.  {item}", size=10.6, color="3D3D3D", after=1)

doc.save(OUTPUT)
print(OUTPUT)

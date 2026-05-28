from docx import Document
from docx.enum.section import WD_SECTION_START
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor


OUTPUT = r"D:\HBuilderProjects\smart-community\廖书贤_简历_美化版.docx"


def set_run_font(run, *, east_asia="微软雅黑", western="Calibri", size=10.5, bold=False, color=None):
    run.font.name = western
    run._element.rPr.rFonts.set(qn("w:eastAsia"), east_asia)
    run.font.size = Pt(size)
    run.bold = bold
    if color:
        run.font.color.rgb = RGBColor.from_string(color)


def shade_cell(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def remove_table_borders(table):
    tbl = table._tbl
    tbl_pr = tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        element = OxmlElement(f"w:{edge}")
        element.set(qn("w:val"), "nil")
        borders.append(element)
    tbl_pr.append(borders)


def set_cell_margins(cell, top=120, start=120, bottom=120, end=120):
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


def add_text(cell, text, *, size=10.5, bold=False, color="1F1F1F", center=False, east_asia="微软雅黑", western="Calibri", spacing=1.15, before=0, after=2):
    p = cell.add_paragraph()
    p.paragraph_format.line_spacing = spacing
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    if center:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(text)
    set_run_font(run, east_asia=east_asia, western=western, size=size, bold=bold, color=color)
    return p


def add_label(cell, zh, en=None, *, dark=False):
    color = "FFFFFF" if dark else "0F3D5E"
    p = cell.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(1)
    run = p.add_run(zh)
    set_run_font(run, east_asia="微软雅黑", western="Calibri", size=11.5, bold=True, color=color)
    if en:
        p2 = cell.add_paragraph()
        p2.paragraph_format.space_after = Pt(4)
        run2 = p2.add_run(en)
        set_run_font(run2, east_asia="Calibri", western="Calibri", size=8.5, bold=False, color="B8D4E3" if dark else "6E8FA5")


doc = Document()
section = doc.sections[0]
section.top_margin = Cm(1.0)
section.bottom_margin = Cm(1.0)
section.left_margin = Cm(1.2)
section.right_margin = Cm(1.2)

style = doc.styles["Normal"]
style.font.name = "Calibri"
style._element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")
style.font.size = Pt(10.5)

layout = doc.add_table(rows=1, cols=2)
layout.alignment = WD_TABLE_ALIGNMENT.CENTER
layout.autofit = False
remove_table_borders(layout)

left = layout.cell(0, 0)
right = layout.cell(0, 1)
left.width = Cm(5.2)
right.width = Cm(12.4)
left.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
right.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
shade_cell(left, "17384A")
shade_cell(right, "FFFFFF")
set_cell_margins(left, top=180, start=180, bottom=180, end=180)
set_cell_margins(right, top=180, start=220, bottom=180, end=180)

add_text(left, "廖书贤", size=20, bold=True, color="FFFFFF", center=True, east_asia="黑体", after=3)
add_text(left, "Java后端开发工程师", size=11, bold=True, color="D8EEF7", center=True, after=0)
add_text(left, "2026届应届生", size=9.5, color="B8D4E3", center=True, before=0, after=10)

add_label(left, "基本信息", "PROFILE", dark=True)
for item in [
    "电话｜18003072696",
    "邮箱｜2428513271@qq.com",
    "微信｜liaossx",
    "学历｜本科",
    "院校｜广州应用科技学院",
    "专业｜软件工程",
]:
    add_text(left, item, size=9.5, color="F5FAFC", after=1)

add_label(left, "证书资质", "CERTIFICATES", dark=True)
for item in [
    "大学英语六级（CET-6）",
    "软考中级（软件设计师）",
]:
    add_text(left, item, size=9.5, color="F5FAFC", after=1)

add_label(left, "技能概览", "SKILLS", dark=True)
for item in [
    "Java / Spring Boot",
    "Spring Cloud Alibaba",
    "MySQL / Redis / RabbitMQ",
    "MyBatis-Plus / Docker",
    "Git / Maven / Nginx",
    "Postman / JMeter",
    "Vue3 / uni-app（基础联调）",
]:
    add_text(left, item, size=9.3, color="F5FAFC", after=1)

add_label(left, "个人特点", "HIGHLIGHTS", dark=True)
for item in [
    "基础较扎实",
    "愿意钻研问题",
    "有项目实战意识",
    "偏向Java后端方向",
]:
    add_text(left, item, size=9.3, color="F5FAFC", after=1)

add_text(right, "PERSONAL RESUME", size=8.5, bold=True, color="8AA6B8", after=0)
add_text(right, "教育背景", size=15, bold=True, color="17384A", east_asia="黑体", after=2)
add_text(right, "广州应用科技学院  软件工程（本科）  2022.09 - 2026.07", size=10.8, bold=True, color="26343C")
add_text(right, "主修课程：Java程序设计、关系型数据库、非关系型数据库、分布式系统与框架、软件工程、软件测试、Web前端技术等。", size=10, color="4E5D66")

add_text(right, "专业技能", size=15, bold=True, color="17384A", east_asia="黑体", before=6, after=2)
for item in [
    "Java基础比较扎实，熟悉集合、异常、IO、多线程、JVM等常用知识点，开发时比较注重代码规范和可读性。",
    "熟悉 Spring Boot 后端开发，了解 Spring Cloud Alibaba 常用组件，包括 Nacos、Gateway、OpenFeign、Sentinel。",
    "熟悉 MySQL 的基本使用，理解索引、事务隔离级别和常见锁机制，能够结合业务场景做基础的 SQL 分析和优化。",
    "熟悉 Redis 常见数据结构和使用场景，在项目里做过缓存设计，也处理过缓存穿透、缓存击穿这类问题。",
    "了解 RabbitMQ 的基本使用，能够用于异步处理、流量削峰和延迟任务；会使用 Git、Maven、Docker、Nginx、Postman、JMeter 等工具。",
]:
    add_text(right, f"• {item}", size=10, color="3D4A52", after=1)

add_text(right, "项目经历", size=15, bold=True, color="17384A", east_asia="黑体", before=6, after=2)
add_text(right, "智慧社区微服务管理平台", size=11.5, bold=True, color="26343C", after=1)
add_text(right, "Spring Boot + Spring Cloud Alibaba + MyBatis-Plus + MySQL + Redis + RabbitMQ + Docker", size=9.5, color="6D7E88", after=2)
add_text(
    right,
    "项目介绍：面向社区物业管理场景的微服务项目，包含物业缴费、活动报名、停车管理、工单处理等模块。我主要参与活动报名、停车计费两条业务链路的后端开发和优化，也做了一部分缓存和系统稳定性相关的改进。",
    size=10,
    color="4E5D66",
    after=2,
)
for item in [
    "活动报名场景原先直接依赖数据库扣减库存，并发一高就容易出现锁竞争和超卖问题。后面改成 Redis 预扣库存 + RabbitMQ 异步落库的方式，把瞬时流量先扛在缓存和消息队列这一层，响应速度比之前更快，超卖问题也得到了解决。",
    "停车场道闸上报比较频繁，重复抓拍时会带来重复计费风险。针对这个问题，我在订单处理接口中加入了 Redis 分布式锁做幂等控制，同时调整了加锁和事务开启顺序，减少了高并发时数据库连接被长时间占用的情况。",
    "对车位余量查询这类访问频率高的接口，使用 Spring Cache + Redis 做缓存处理，并配合定时任务做缓存预热。压测时接口平均响应时间从 292ms 降到了 3ms 以内，整体吞吐也有比较明显的提升。",
    "在系统可用性方面，结合 Nacos 做配置动态调整，使用 Sentinel 做网关限流和服务降级，同时通过定时任务处理超时未支付订单，尽量保证高并发情况下系统还能稳定运行。",
]:
    add_text(right, f"• {item}", size=10, color="3D4A52", after=1)

add_text(right, "个人评价", size=15, bold=True, color="17384A", east_asia="黑体", before=6, after=2)
for item in [
    "作为 2026 届应届生，我的优势还是基础比较扎实，项目里也真正接触过并发、缓存、幂等、微服务这些后端开发里比较常见的问题。",
    "平时遇到问题会先自己查资料、看源码或者做验证，再去定位原因，习惯把问题弄清楚之后再动手处理。",
    "希望能找一份偏 Java 后端开发的岗位，在实际业务里把基础打得更深一些，也继续提升自己在系统设计和问题排查方面的能力。",
]:
    add_text(right, f"• {item}", size=10, color="3D4A52", after=1)

doc.save(OUTPUT)
print(OUTPUT)

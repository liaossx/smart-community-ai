from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Pt


def set_run_font(run, east_asia="宋体", western="Times New Roman", size=10.5, bold=False):
    run.font.name = western
    run._element.rPr.rFonts.set(qn("w:eastAsia"), east_asia)
    run.font.size = Pt(size)
    run.bold = bold


def add_paragraph(doc, text, *, bold=False, center=False, size=10.5, east_asia="宋体", western="Times New Roman"):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.2
    p.paragraph_format.space_after = Pt(2)
    if center:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(text)
    set_run_font(run, east_asia=east_asia, western=western, size=size, bold=bold)
    return p


def add_heading(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(3)
    run = p.add_run(text)
    set_run_font(run, east_asia="黑体", western="Times New Roman", size=12, bold=True)
    return p


doc = Document()
section = doc.sections[0]
section.top_margin = Cm(1.5)
section.bottom_margin = Cm(1.5)
section.left_margin = Cm(1.8)
section.right_margin = Cm(1.8)

style = doc.styles["Normal"]
style.font.name = "Times New Roman"
style._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
style.font.size = Pt(10.5)

add_paragraph(doc, "廖书贤", bold=True, center=True, size=18, east_asia="黑体")
add_paragraph(doc, "求职意向：Java后端开发工程师｜2026届应届生", center=True)
add_paragraph(doc, "电话：18003072696  ｜  邮箱：2428513271@qq.com  ｜  微信：liaossx", center=True)

add_heading(doc, "教育背景")
add_paragraph(doc, "广州应用科技学院    软件工程（本科）    2022.09 - 2026.07")
add_paragraph(doc, "主修课程：Java程序设计、关系型数据库、非关系型数据库、分布式系统与框架、软件工程、软件测试、Web前端技术等")
add_paragraph(doc, "证书：大学英语六级（CET-6）、软考中级（软件设计师）")

add_heading(doc, "专业技能")
skills = [
    "1. Java基础比较扎实，熟悉集合、异常、IO、多线程、JVM等常用知识点，平时开发时也比较注意代码规范和可读性。",
    "2. 熟悉 Spring Boot 后端开发，了解 Spring Cloud Alibaba 微服务常用组件，包括 Nacos、Gateway、OpenFeign、Sentinel。",
    "3. 熟悉 MySQL 的基本使用，理解索引、事务隔离级别和常见锁机制，能够结合业务场景做基础的 SQL 分析和优化。",
    "4. 熟悉 Redis 常见数据结构和使用场景，在项目中做过缓存设计，也处理过缓存穿透、缓存击穿这类问题。",
    "5. 了解 RabbitMQ 的基本使用，能够用于异步处理、流量削峰和延迟任务。",
    "6. 熟悉 Git、Maven、Docker 等常用开发工具，了解 Nginx 反向代理配置，具备基本的部署和联调能力。",
    "7. 会使用 Postman、JMeter 做接口测试和并发压测，能够根据压测结果分析接口响应和系统瓶颈。",
]
for item in skills:
    add_paragraph(doc, item)

add_heading(doc, "项目经验")
add_paragraph(doc, "智慧社区微服务管理平台")
add_paragraph(doc, "技术栈：Spring Boot + Spring Cloud Alibaba + MyBatis-Plus + MySQL + Redis + RabbitMQ + Docker")
add_paragraph(
    doc,
    "项目介绍：这是一个面向社区物业管理场景的微服务项目，包含物业缴费、活动报名、停车管理、工单处理等模块。我主要参与了活动报名、停车计费这两条业务链路的后端开发和优化，也做了一部分缓存和系统稳定性相关的改进。",
)
project_items = [
    "1. 在活动报名场景中，原先直接依赖数据库扣减库存，并发一高就容易出现锁竞争和超卖问题。后面改成 Redis 预扣库存 + RabbitMQ 异步落库的方式，把瞬时流量先扛在缓存和消息队列这一层，响应速度比之前更快，超卖问题也得到了解决。",
    "2. 停车场道闸上报比较频繁，重复抓拍时会带来重复计费风险。针对这个问题，我在订单处理接口中加入了 Redis 分布式锁来做幂等控制，同时调整了加锁和事务开启的顺序，减少了高并发时数据库连接被长时间占用的情况。",
    "3. 对车位余量查询这类访问频率高的接口，使用 Spring Cache + Redis 做缓存处理，并配合定时任务做缓存预热。压测时接口平均响应时间从 292ms 降到了 3ms 以内，整体吞吐也有比较明显的提升。",
    "4. 在系统可用性方面，结合 Nacos 做配置动态调整，使用 Sentinel 做网关限流和服务降级，同时通过定时任务处理超时未支付订单，尽量保证高并发情况下系统还能稳定运行。",
]
for item in project_items:
    add_paragraph(doc, item)

add_heading(doc, "个人评价")
summary = [
    "1. 作为 2026 届应届生，我的优势还是基础比较扎实，项目里也真正接触过并发、缓存、幂等、微服务这些后端开发里比较常见的问题。",
    "2. 平时遇到问题会先自己查资料、看源码或者做验证，再去定位原因，习惯把问题弄清楚之后再动手处理。",
    "3. 希望能找一份偏 Java 后端开发的岗位，在实际业务里把基础打得更深一些，也继续提升自己在系统设计和问题排查方面的能力。",
]
for item in summary:
    add_paragraph(doc, item)

output_path = r"D:\HBuilderProjects\smart-community\廖书贤_简历_最终版_修复.docx"
doc.save(output_path)
print(output_path)

import zipfile
from pathlib import Path
import xml.etree.ElementTree as ET
import shutil


TEMPLATE = Path(r"D:\HBuilderProjects\smart-community\resume_template.docx")
OUTPUT = Path(r"D:\HBuilderProjects\smart-community\廖书贤_模板版简历.docx")
WORK_DIR = Path(r"D:\HBuilderProjects\smart-community\.resume_template_work")

NS = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
ET.register_namespace("w", NS["w"])


REPLACEMENTS = {
    "20XX / 9-20XX / 6             学校：XX学院                        专业：软件工程/本科":
        "2022 / 09-2026 / 07             学校：广州应用科技学院                        专业：软件工程/本科",
    "数字逻辑电路 Flash动画制作 C语言程序设计 JAVA语言程序设计 JAVA WEB开发 JAVA EE开发与应用课程设计 数据库开发与实现等。":
        "Java程序设计、关系型数据库、非关系型数据库、分布式系统与框架、软件工程、软件测试、Web前端技术等。",
    "精通Java、J2ee,熟悉常用的框架: Spring、SpringMVC、Mybatis、Dubbo、springClould、 Jquery等;对分布式应用具有实战经验，熟悉常用的开源软件:Redis, ZooKeeper, Kafka; 具有基于数据库、缓存、分布式存储开发高性能、高可用数据应用的实际经验;":
        "Java基础比较扎实，熟悉集合、多线程、JVM等常用知识点；熟悉Spring Boot开发，了解Spring Cloud Alibaba常用组件如Nacos、Gateway、OpenFeign、Sentinel；熟悉MySQL、Redis、RabbitMQ的基本使用，做过缓存优化、幂等控制和异步削峰；会使用Git、Maven、Docker、Nginx、Postman、JMeter等工具，具备基础部署、联调和压测分析能力。",
    "20XX / 9-20XX / 12           公司：北京XX有限公司             职位：JAVA开发工程师":
        "2025 / 09-2026 / 04           项目：智慧社区微服务管理平台             角色：后端开发",
    "负责产品开发；":
        "参与活动报名、停车计费等核心业务链路的后端开发与优化；",
    "负责指导、处理、协调和解决项目中出现的技术问题；":
        "针对活动报名并发下的超卖风险，采用Redis预扣库存 + RabbitMQ异步落库方案，提升响应速度并缓解数据库压力；",
    "根据公司产品的版本管理规范，完成所负责项目的服务器代码的版本归档、版本变更、版本发布工作。":
        "针对停车场道闸重复抓拍导致的重复计费问题，引入Redis分布式锁进行幂等控制，并优化加锁与事务顺序；",
    "负责处理线上版本紧急技术问题，线上版本bug处理；":
        "针对车位余量等高频接口，使用Spring Cache + Redis进行缓存处理与预热，压测下平均响应时间由292ms降至3ms以内；",
    "负责服务器系统优化，提高性能。":
        "结合Nacos、Sentinel和定时任务处理配置调整、限流降级及超时订单清理，提升系统稳定性。",
    "熟悉Struts2、Spring、Hibernate、Mybatis、SpringMVC、SpringBoot、jfinal,微擎等框架":
        "熟悉Spring Boot、MyBatis-Plus等后端常用开发框架，能够完成常见业务接口开发；",
    "熟悉MVC开发模式，熟悉装饰、单例、代理等常见的设计模式":
        "理解MVC开发模式，对单例、代理等常见设计模式有基础认识；",
    "熟悉MySql、Sqlserver、Oracle等数据库":
        "熟悉MySQL基本使用，理解索引、事务隔离级别和常见锁机制；",
    "熟悉Eclipse/MyEclipse IDEA、Dreamweaver8、PL/SQL、DbVisualizer、Navicat、HBuilderX等工具":
        "熟悉IntelliJ IDEA、Navicat、HBuilderX等工具，也能使用Git、Maven进行日常开发协作；",
    "熟悉JavaScript、AJax、JQuery、bootstrap、vuejs、Velocity、HTML、XML等WEB前端技术":
        "前端部分接触过Vue3与uni-app，能够完成基本页面联调，更偏向Java后端方向发展。",
    "20XX / 9-20XX / 12            公司：北京XX有限公司            职位：工程师助理":
        "2024 / 09-2025 / 06            实践：后端开发课程与综合训练            角色：独立完成",
    "负责资金清算中心共享网银、网上支付、电票等系统的中间件技术支持。":
        "围绕Java后端开发完成多次课程设计与功能练习，持续巩固面向对象、数据库设计与接口开发基础。",
    "涉及到WAS、MQ、Tuxedo、Apache等中间件产品。":
        "在学习过程中主动使用Git管理代码，结合Postman进行接口调试，并通过JMeter做基础压测与问题定位。",
    "保证各中间件系统的正常运行，问题处理、性能调优，并编写相应技术文档。":
        "能够根据业务需求独立完成常见CRUD接口开发，并对性能、缓存和并发场景保持持续关注。",
    "联系方式：12345677890":
        "联系方式：18003072696",
    "出生年月：1997/9/11":
        "出生年月：2003/07",
    "最高学历：大学本科":
        "最高学历：大学本科",
    "电子邮箱：info@tukuppt.com":
        "电子邮箱：2428513271@qq.com",
    "求职意向：JAVA工程师":
        "求职意向：Java后端开发工程师",
    "李好":
        "廖书贤",
    "个人技能":
        "专业技能",
    "AWARD":
        "SKILLS",
    "工作经验":
        "项目经历",
    "EXPERIENCE":
        "PROJECTS",
    "自我介绍":
        "个人评价",
    "EVALUATION":
        "PROFILE",
}


def patch_document_xml(xml_bytes: bytes) -> bytes:
    root = ET.fromstring(xml_bytes)
    for node in root.findall(".//w:t", NS):
        text = node.text or ""
        if text in REPLACEMENTS:
            node.text = REPLACEMENTS[text]
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def build():
    if WORK_DIR.exists():
        shutil.rmtree(WORK_DIR)
    WORK_DIR.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(TEMPLATE, "r") as zin:
        zin.extractall(WORK_DIR)

    document_xml = WORK_DIR / "word" / "document.xml"
    document_xml.write_bytes(patch_document_xml(document_xml.read_bytes()))

    if OUTPUT.exists():
        OUTPUT.unlink()

    with zipfile.ZipFile(OUTPUT, "w", zipfile.ZIP_DEFLATED) as zout:
        for path in WORK_DIR.rglob("*"):
            if path.is_file():
                zout.write(path, path.relative_to(WORK_DIR).as_posix())

    print(str(OUTPUT))


if __name__ == "__main__":
    build()

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor


SOURCE = r"D:\HBuilderProjects\smart-community\廖书贤_简历_最终版_修复.docx"
OUTPUT = r"D:\HBuilderProjects\smart-community\廖书贤_简历_最终版_细线分隔版.docx"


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


def set_cell_margins(cell, top=20, start=0, bottom=20, end=0):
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


def add_text(doc, text, *, size=10.5, bold=False, color="333333", align=WD_ALIGN_PARAGRAPH.LEFT, before=0, after=2, east_asia="微软雅黑"):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = 1.2
    run = p.add_run(text)
    set_run_font(run, east_asia=east_asia, size=size, bold=bold, color=color)
    return p


def add_separator(doc, *, fill="D9DDE6", height_cm=0.035, space_after=4):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    remove_table_borders(table)
    row = table.rows[0]
    row.height = Cm(height_cm)
    cell = table.cell(0, 0)
    shade_cell(cell, fill)
    set_cell_margins(cell, top=0, start=0, bottom=0, end=0)
    doc.add_paragraph().paragraph_format.space_after = Pt(space_after)


def add_section_title(doc, title):
    add_separator(doc, fill="DDE1E8", height_cm=0.03, space_after=2)
    add_text(doc, title, size=12, bold=True, color="5F7BB8", after=3, east_asia="微软雅黑")


source = Document(SOURCE)
paragraphs = [p.text.strip() for p in source.paragraphs if p.text.strip()]

doc = Document()
section = doc.sections[0]
section.top_margin = Cm(1.2)
section.bottom_margin = Cm(1.2)
section.left_margin = Cm(1.35)
section.right_margin = Cm(1.35)

style = doc.styles["Normal"]
style.font.name = "Calibri"
style._element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")
style.font.size = Pt(10.5)

# Top content
add_text(doc, paragraphs[0], size=18, bold=True, color="2F3E52", align=WD_ALIGN_PARAGRAPH.LEFT, after=2, east_asia="黑体")
add_text(doc, paragraphs[1], size=10.8, color="5D6772", align=WD_ALIGN_PARAGRAPH.LEFT, after=2)
add_text(doc, paragraphs[2], size=10.5, color="333333", align=WD_ALIGN_PARAGRAPH.LEFT, after=5)
add_separator(doc, fill="C9D3E3", height_cm=0.04, space_after=4)

# Education
add_section_title(doc, paragraphs[3])
for text in paragraphs[4:7]:
    add_text(doc, text, size=10.6, color="3D3D3D", after=2)

# Skills
add_section_title(doc, paragraphs[7])
for text in paragraphs[8:15]:
    add_text(doc, text, size=10.6, color="3D3D3D", after=1)

# Projects
add_section_title(doc, paragraphs[15])
add_text(doc, paragraphs[16], size=11, bold=True, color="333333", after=1)
add_text(doc, paragraphs[17], size=10.2, color="5B6772", after=2)
add_text(doc, paragraphs[18], size=10.5, color="3D3D3D", after=2)
for text in paragraphs[19:23]:
    add_text(doc, text, size=10.6, color="3D3D3D", after=1)

# Profile
add_section_title(doc, paragraphs[23])
for text in paragraphs[24:27]:
    add_text(doc, text, size=10.6, color="3D3D3D", after=1)

doc.save(OUTPUT)
print(OUTPUT)

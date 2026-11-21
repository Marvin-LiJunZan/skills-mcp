import os
import sys
import re
import docx
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def apply_ccc_styling(docx_path):
    doc = Document(docx_path)
    style_names = [s.name for s in doc.styles]

    def has_style(name):
        return name in style_names

    def set_p_style(p, name, fallback="Normal"):
        if has_style(name):
            p.style = doc.styles[name]
        elif has_style(fallback):
            p.style = doc.styles[fallback]

    # Ensure Table Header and Table Body exist for compliance
    if 'Table Header' not in style_names:
        h_style = doc.styles.add_style('Table Header', WD_STYLE_TYPE.PARAGRAPH)
        h_style.font.name = 'Times New Roman'
        h_style.font.size = Pt(9.5)
        h_style.font.bold = False
    if 'Table Body' not in style_names:
        b_style = doc.styles.add_style('Table Body', WD_STYLE_TYPE.PARAGRAPH)
        b_style.font.name = 'Times New Roman'
        b_style.font.size = Pt(9.0)
        b_style.font.bold = False

    # 1. Frontmatter and Paragraph classification
    in_refs = False
    for idx, p in enumerate(doc.paragraphs):
        t = p.text.strip()
        if not t:
            continue

        # Check references section
        if t == "参考文献" or t.startswith("参考文献"):
            set_p_style(p, "CCC 参考文献标题", "Heading 1")
            in_refs = True
            continue

        if in_refs:
            set_p_style(p, "CCC 参考文献条目", "Normal")
            continue

        # Title and Frontmatter
        if idx == 0:
            set_p_style(p, "CCC 论文标题", "Title")
        elif idx == 1:
            set_p_style(p, "CCC 作者", "Normal")
        elif idx == 2 and ("大学" in t or "学院" in t or "（" in t or "(" in t):
            set_p_style(p, "CCC 单位", "Normal")
        elif t.startswith("摘要") or t.startswith("摘  要"):
            set_p_style(p, "CCC 摘要正文", "Normal")
        elif t.startswith("关键词") or t.startswith("关 键 词"):
            set_p_style(p, "CCC 关键词", "Normal")
        elif t.startswith("中图分类号") or t.startswith("文献标志码") or t.startswith("文章编号"):
            set_p_style(p, "CCC 正文", "Normal")
        elif idx in (3, 4, 5) and (t.startswith("Targeted Review") or t.startswith("Abstract:") or t.startswith("Keywords:")):
            if t.startswith("Targeted Review"):
                set_p_style(p, "CCC 论文标题", "Title")
            elif t.startswith("Abstract:"):
                set_p_style(p, "CCC 摘要正文", "Normal")
            elif t.startswith("Keywords:"):
                set_p_style(p, "CCC 关键词", "Normal")
        # Headings
        elif re.match(r'^[1-9]\s+[^\d]', t) or re.match(r'^[1-9]、[^\d]', t) or t in ("结论", "结语", "引言", "讨论"):
            set_p_style(p, "CCC 一级标题", "Heading 1")
        elif re.match(r'^[1-9]\.[1-9]', t):
            set_p_style(p, "CCC 二级标题", "Heading 2")
        # Captions
        elif t.startswith("Table") or t.startswith("表"):
            set_p_style(p, "CCC 表题", "Caption")
        elif t.startswith("Fig.") or t.startswith("图"):
            set_p_style(p, "CCC 总图注", "Caption")
        # Formula explanations
        elif t.startswith("式中：") or t.startswith("式中:"):
            set_p_style(p, "CCC 公式释义", "Normal")
        # Pictures
        elif any(child.tag.endswith('}drawing') for child in p._p):
            set_p_style(p, "CCC 单图段落", "Normal")
        else:
            set_p_style(p, "CCC 正文", "Normal")

    # 2. Tables styling
    for table in doc.tables:
        tbl_xml = table._tbl.xml
        has_drawing = '<w:drawing' in tbl_xml

        if has_drawing:
            # Subfigure container
            for row in table.rows:
                for cell in row.cells:
                    for p in cell.paragraphs:
                        if any(child.tag.endswith('}drawing') for child in p._p):
                            set_p_style(p, "CCC 子图段落", "Normal")
                        elif 'SEQ Fig' in p._p.xml or p.text.strip().startswith('Fig.') or p.text.strip().startswith('图'):
                            set_p_style(p, "CCC 总图注", "Caption")
                        elif p.text.strip().startswith('(') and ')' in p.text.strip()[:5]:
                            set_p_style(p, "CCC 子图标题", "Normal")
        else:
            # Data table
            for r_idx, row in enumerate(table.rows):
                for cell in row.cells:
                    for p in cell.paragraphs:
                        if r_idx == 0:
                            set_p_style(p, "CCC 表头", "Table Header")
                        else:
                            set_p_style(p, "CCC 表格正文", "Table Body")

    doc.save(docx_path)
    print(f"[OK] Successfully applied CCC style hierarchy to {docx_path}")

if __name__ == "__main__":
    apply_ccc_styling(sys.argv[1])

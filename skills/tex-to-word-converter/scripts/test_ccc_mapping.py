import os
import sys
import re
import subprocess
import docx
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

sys.path.append(r"c:\JunzanLi_project\skills_mcp\skills\tex-to-word-converter\scripts")
from convert_tex_to_docx import preprocess_latex_for_pandoc, find_pandoc, set_cell_border

tex_path = r"c:\JunzanLi_project\深南项目\paper\paper6\main.tex"
pre_tex = preprocess_latex_for_pandoc(tex_path)
template = r"c:\JunzanLi_project\skills_mcp\skills\tex-to-word-converter\templates\ccc_template.docx"
test_out = r"c:\JunzanLi_project\深南项目\paper\paper6\test_ccc_styled.docx"

cmd = [find_pandoc(), pre_tex, "-o", test_out, "--from=latex", "--to=docx", f"--reference-doc={template}", "--resource-path=.:figures:tables"]
subprocess.run(cmd, cwd=r"c:\JunzanLi_project\深南项目\paper\paper6", check=True)

doc = Document(test_out)

# Print paragraphs and their detected roles
print(f"Total paragraphs: {len(doc.paragraphs)}")
for i, p in enumerate(doc.paragraphs[:25]):
    t = p.text.strip()
    if t:
        print(f"P{i} [{p.style.name}]: {t[:60]}")

os.remove(pre_tex)
os.remove(test_out)
os.remove(__file__)

import os
import sys
import re
import json
import uuid
import subprocess
import time
import docx
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def sanitize_table_content(content):
    """Sanitizes LaTeX tables for Pandoc, replacing LaTeX math and macros with clean Unicode."""
    # Strip cmidrule completely so Pandoc doesn't emit orphan row text
    content = re.sub(r'\\cmidrule\([^)]*\)\{[^}]*\}', '', content)
    content = re.sub(r'\\cmidrule\{[^}]*\}', '', content)

    # Unwrap multirow and multicolumn
    content = re.sub(r'\\multirow\{[^}]*\}\*?\{([^}]*)\}', r'\1', content)
    content = re.sub(r'\\multirow\{[^}]*\}\{[^}]*\}\{([^}]*)\}', r'\1', content)
    content = re.sub(r'\\multicolumn\{[^}]*\}\{[^}]*\}\{([^}]*)\}', r'\1', content)

    # Specific math replacements (use \b for word boundaries so booktabs macros are preserved!)
    subs = [
        (r'\\checkmark\b', '✔'),
        (r'\\times\b', '✕'),
        (r'\\pm\b', '±'),
        (r'\\longrightarrow\b', '→'),
        (r'\\to\b', '→'),
        (r'\\sim\b', '～'),
        (r'\\ge\b', '≥'),
        (r'\\le\b', '≤'),
        (r'\$x_1\$', 'x₁'),
        (r'\$x_2\$', 'x₂'),
        (r'\$x_3\$', 'x₃'),
        (r'\$x_4\$', 'x₄'),
        (r'\$x_5\$', 'x₅'),
        (r'\$x_6\$', 'x₆'),
        (r'\$x_7\$', 'x₇'),
        (r'\(x_1\)', '(x₁)'),
        (r'\(x_2\)', '(x₂)'),
        (r'\(x_3\)', '(x₃)'),
        (r'\(x_4\)', '(x₄)'),
        (r'\(x_5\)', '(x₅)'),
        (r'\(x_6\)', '(x₆)'),
        (r'\(x_7\)', '(x₇)'),
        (r'\$a\$', 'a'),
        (r'\$b\$', 'b'),
        (r'\$\\alpha\$', 'α'),
        (r'\$\\lambda\$', 'λ'),
        (r'\$\\rho\$', 'ρ'),
        (r'\$\\tau\$', 'τ'),
        (r'\$\\tau_\\text\{shared\}\$', 'τ_shared'),
        (r'\$\\tau_\\text\{opt\}\$', 'τ_opt'),
        (r'\\tau_\\text\{shared\}', 'τ_shared'),
        (r'\\tau_\\text\{opt\}', 'τ_opt'),
        (r'\\tau\b', 'τ'),
        (r'\\alpha\b', 'α'),
        (r'\\lambda\b', 'λ'),
        (r'\\rho\b', 'ρ'),
        (r'\$C\(y,\\hat\{y\}\)\$', 'C(y, ŷ)'),
        (r'\$\\sum C\(y_i,\\hat\{y\}_i\)\$', '∑C(yᵢ, ŷᵢ)'),
        (r'\$\\text\{III/IV/V\}\\to\\text\{II\}\$', 'III/IV/V → II'),
        (r'\$\\text\{OMR\}_\\text\{non-II\}\\to\\text\{II\}\$', 'OMR_non-II→II'),
        (r'\\text\{OMR\}_\{[^}]*\}', 'OMR_non-II→II'),
        (r'\\text\{non-II\}\s*\\to\s*\\text\{II\}', 'non-II → II'),
        (r'\\text\{III/IV/V\}\s*\\to\s*\\text\{II\}', 'III/IV/V → II'),
        (r'\\text\{\s*MPa\s*\}', ' MPa'),
        (r'\\text\{\s*mm\s*\}', ' mm'),
        (r'\\,', ' '),
        (r'--', '—'),
        (r'\\_', '_'),
        # NOTE: Never replace \% with % because % is LaTeX comment syntax!
    ]
    for p, r in subs:
        content = re.sub(p, r, content)

    def clean_math(m):
        inner = m.group(1)
        inner = inner.replace(r'\dots', '…').replace(r'\pm', '±').replace(r'\to', '→').replace(r'\sim', '～')
        inner = inner.replace(r'\,', ' ').replace(r'\text', '').replace('{', '').replace('}', '')
        inner = inner.replace(r'\le', '≤').replace(r'\ge', '≥')
        return inner
    content = re.sub(r'\$([^$]+)\$', clean_math, content)
    return content

def build_headings_map(tex_text):
    pattern = re.compile(r'\\(section|subsection|subsubsection)\*?\{([^}]+)\}')
    headings_map = {}
    h1_idx = 0
    h2_idx = 0
    h3_idx = 0

    for m in pattern.finditer(tex_text):
        level = m.group(1)
        title = m.group(2).strip()
        if level == 'section':
            h1_idx += 1
            h2_idx = 0
            h3_idx = 0
            num_str = f"{h1_idx}  " if title != "参考文献" else ""
            headings_map[title] = ('CCC 一级标题', f"{num_str}{title}")
        elif level == 'subsection':
            h2_idx += 1
            h3_idx = 0
            num_str = f"{h1_idx}.{h2_idx}  "
            headings_map[title] = ('CCC 二级标题', f"{num_str}{title}")
        elif level == 'subsubsection':
            h3_idx += 1
            num_str = f"{h1_idx}.{h2_idx}.{h3_idx}  "
            headings_map[title] = ('CCC 二级标题', f"{num_str}{title}")

    return headings_map

def preprocess_manuscript(tex_path):
    tex_dir = os.path.dirname(os.path.abspath(tex_path))
    with open(tex_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()

    # Extract bib items
    bib_m = re.search(r'\\begin\{thebibliography\}(?:\{[^}]*\})?(.*?)\\end\{thebibliography\}', content, re.DOTALL)
    if not bib_m:
        raise ValueError("Could not find thebibliography in main.tex")

    bib_content = bib_m.group(1)
    raw_bib_items = re.findall(r'\\bibitem(?:\[[^\]]*\])?\{([^}]+)\}(.*?)(?=\\bibitem|\Z)', bib_content, re.DOTALL)

    bib_registry = {}
    for idx, (k, body) in enumerate(raw_bib_items, 1):
        clean_lines = [l.strip() for l in body.strip().split(r'\\') if l.strip()]
        first_line = clean_lines[0] if clean_lines else ""
        bib_registry[k.strip()] = {
            "index": idx,
            "key": k.strip(),
            "lines": clean_lines,
            "first_line": first_line
        }

    # Map all \cite{...} calls in body
    citation_calls = []
    def replace_cite(match):
        cite_str = match.group(1)
        keys = [k.strip() for k in cite_str.split(',')]
        nums = [bib_registry[k]["index"] for k in keys if k in bib_registry]
        nums = sorted(list(set(nums)))
        if not nums:
            return match.group(0)

        ranges = []
        start = nums[0]
        end = nums[0]
        for n in nums[1:]:
            if n == end + 1:
                end = n
            else:
                if start == end:
                    ranges.append(str(start))
                elif end == start + 1:
                    ranges.append(f"{start},{end}")
                else:
                    ranges.append(f"{start}–{end}")
                start = n
                end = n
        if start == end:
            ranges.append(str(start))
        elif end == start + 1:
            ranges.append(f"{start},{end}")
        else:
            ranges.append(f"{start}–{end}")
        formatted_str = f"[{','.join(ranges)}]"

        call_id = len(citation_calls) + 1
        citation_calls.append({
            "id": call_id,
            "keys": keys,
            "nums": nums,
            "formatted": formatted_str
        })
        return f"ZOTEROCALL_{call_id}_{formatted_str}"

    body_part = content[:bib_m.start()]
    body_part = re.sub(r'~?\\cite\{([^}]+)\}', replace_cite, body_part)

    # 1. Unwrap resizebox
    body_part = re.sub(r'\\resizebox\{[^\}]+\}\{[^\}]+\}\{\\input\{([^}]+)\}\}', r'\\input{\1}', body_part)
    body_part = re.sub(r'\\resizebox\{[^\}]+\}\{[^\}]+\}\{%\s*(\\begin\{tabular\}.*?\\end\{tabular\}%?)\s*\}', r'\1', body_part, flags=re.DOTALL)

    # 2. Inline tables and sanitize their content
    def replace_table_input(match):
        rel_path = match.group(1).strip()
        if not rel_path.endswith('.tex'):
            rel_path += '.tex'
        full_path = os.path.join(tex_dir, rel_path)
        if os.path.exists(full_path):
            with open(full_path, 'r', encoding='utf-8', errors='ignore') as f_in:
                tbl_tex = f_in.read()
            return sanitize_table_content(tbl_tex)
        return match.group(0)

    body_part = re.sub(r'\\input\{([^}]+)\}', replace_table_input, body_part)

    # 3. Sanitize any inline tabular environments in body (like tab:audit_cases)
    def sanitize_inline_tabular(match):
        return sanitize_table_content(match.group(0))
    body_part = re.sub(r'\\begin\{tabular\}.*?\\end\{tabular\}', sanitize_inline_tabular, body_part, flags=re.DOTALL)

    # 4. Sanitize inline math in body text that Pandoc tends to drop
    body_math_subs = [
        (r'\$\[2,3,1,2,3,2,2\]\$', '[2, 3, 1, 2, 3, 2, 2]'),
        (r'\$x_1\sim x_7\$', 'x₁～x₇'),
        (r'\$x_1\$', 'x₁'),
        (r'\$x_2\$', 'x₂'),
        (r'\$x_3\$', 'x₃'),
        (r'\$x_4\$', 'x₄'),
        (r'\$x_5\$', 'x₅'),
        (r'\$x_6\$', 'x₆'),
        (r'\$x_7\$', 'x₇'),
        (r'\(x_1\)', '(x₁)'),
        (r'\(x_2\)', '(x₂)'),
        (r'\(x_3\)', '(x₃)'),
        (r'\(x_4\)', '(x₄)'),
        (r'\(x_5\)', '(x₅)'),
        (r'\(x_6\)', '(x₆)'),
        (r'\(x_7\)', '(x₇)'),
        (r'\$R_c\$', 'Rc'),
        (r'\$N=516\$', 'N = 516'),
        (r'\$N=383\$', 'N = 383'),
        (r'\$N=14\$', 'N = 14'),
        (r'\$>\s*60\\text\{ MPa\}\$', '>60 MPa'),
        (r'\$30\\sim 60\\text\{ MPa\}\$', '30～60 MPa'),
        (r'\$15\\sim 30\\text\{ MPa\}\$', '15～30 MPa'),
        (r'\$5\\sim 15\\text\{ MPa\}\$', '5～15 MPa'),
        (r'\$<\s*5\\text\{ MPa\}\$', '<5 MPa'),
        (r'\$<\s*1\\text\{ mm\}\$', '<1 mm'),
        (r'\$1\\sim 3\\text\{ mm\}\$', '1～3 mm'),
        (r'\$3\\sim 5\\text\{ mm\}\$', '3～5 mm'),
        (r'\$>\s*5\\text\{ mm\}\$', '>5 mm'),
        (r'\$\\ge\s*1\\text\{ mm\}\$', '≥1 mm'),
        (r'30\$\\sim\$60\s*MPa', '30～60 MPa'),
        (r'1\$\\sim\$3\s*mm\$\|<\$1\s*mm', '1～3 mm | <1 mm'),
        (r'1\$\\sim\$3\s*mm', '1～3 mm'),
        (r'30\$\\sim\$60', '30～60'),
        (r'\$\\tau\\approx 0\.7\$', 'τ ≈ 0.7'),
        (r'\$\[-1\.12,\\,\s*9\.11\]\$', '[-1.12, 9.11]'),
        (r'\$\[-0\.35,\\,\s*5\.01\]\$', '[-0.35, 5.01]'),
        (r'III\$\\to\$II', 'III→II'),
        (r'IV\$\\to\$II', 'IV→II'),
        (r'V\$\\to\$II', 'V→II'),
        (r'II\$\\to\$III', 'II→III'),
        (r'1\\,305', '1 305'),
        (r'1\\,194', '1 194'),
        (r'1\\,114', '1 114'),
        (r'1\\,276', '1 276'),
        (r'1\\,291', '1 291'),
        (r'1\\,395', '1 395'),
    ]
    for p, r in body_math_subs:
        body_part = re.sub(p, r, body_part)

    # 5. Graphics
    def replace_graphics(match):
        opts = match.group(1) or ''
        img_path = match.group(2).strip()
        base, ext = os.path.splitext(img_path)
        if ext.lower() == '.pdf':
            png_cand = base + '.png'
            if os.path.exists(os.path.join(tex_dir, png_cand)):
                return f'\\includegraphics{opts}{{{png_cand}}}'
        return match.group(0)

    body_part = re.sub(r'\\includegraphics(\[[^\]]*\])?\{([^}]+)\}', replace_graphics, body_part)

    # 6. Clean LaTeX formatting macros
    body_part = re.sub(r'\\captionsetup\{[^}]*\}', '', body_part)
    body_part = re.sub(r'\\DeclareCaptionFormat\{[^}]*\}\{[^}]*\}', '', body_part)
    body_part = re.sub(r'\\zihao\{[^}]*\}', '', body_part)
    body_part = re.sub(r'\\(?:heiti|songti|kaishu|fangsong)\b', '', body_part)

    # 7. Format bibliography section
    new_bib = "\n\n\\section*{参考文献}\n\n"
    for idx, (k, it) in enumerate(raw_bib_items, 1):
        clean_lines = [l.strip() for l in it.strip().split(r'\\') if l.strip()]
        line_combined = " \n".join(clean_lines)
        line_combined = re.sub(r'\\(?:textbf|textit|emph)\{([^}]*)\}', r'\1', line_combined)
        line_combined = line_combined.replace('\\&', '&').replace('--', '–')
        new_bib += f"REFENTRY_{idx}: {line_combined}\n\n"

    full_preprocessed = body_part + new_bib + "\n\\end{document}\n"

    out_file = os.path.join(tex_dir, "_inlined_publication_temp.tex")
    with open(out_file, 'w', encoding='utf-8') as f:
        f.write(full_preprocessed)

    return out_file, bib_registry, citation_calls

def set_cell_border(cell, **kwargs):
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = tcPr.first_child_found_in("w:tcBorders")
    if tcBorders is None:
        tcBorders = OxmlElement('w:tcBorders')
        tcPr.append(tcBorders)
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        edge_data = kwargs.get(edge)
        if edge_data:
            tag = f'w:{edge}'
            element = tcBorders.find(qn(tag))
            if element is None:
                element = OxmlElement(tag)
                tcBorders.append(element)
            for key, val in edge_data.items():
                element.set(qn(f'w:{key}'), str(val))

def apply_three_line_table(table, doc):
    num_rows = len(table.rows)
    if num_rows == 0:
        return

    # Table properties: center alignment & autofit
    tblPr = table._tbl.tblPr
    jc = tblPr.find(qn('w:jc'))
    if jc is None:
        jc = parse_xml(f'<w:jc {nsdecls("w")} w:val="center"/>')
        tblPr.append(jc)
    else:
        jc.set(qn('w:val'), 'center')

    # Repeat header row across pages
    trPr = table.rows[0]._tr.get_or_add_trPr()
    if trPr.find(qn('w:tblHeader')) is None:
        trPr.append(OxmlElement('w:tblHeader'))

    for r_idx, row in enumerate(table.rows):
        row_trPr = row._tr.get_or_add_trPr()
        if row_trPr.find(qn('w:cantSplit')) is None:
            row_trPr.append(OxmlElement('w:cantSplit'))

        for c_idx, cell in enumerate(row.cells):
            # Set internal margins: top/bottom 60 dxa (3pt), left/right 100 dxa (5pt)
            tcPr = cell._tc.get_or_add_tcPr()
            tcMar = tcPr.find(qn('w:tcMar'))
            if tcMar is None:
                tcMar = parse_xml(f'<w:tcMar {nsdecls("w")}><w:top w:w="60" w:type="dxa"/><w:bottom w:w="60" w:type="dxa"/><w:left w:w="100" w:type="dxa"/><w:right w:w="100" w:type="dxa"/></w:tcMar>')
                tcPr.append(tcMar)

            # Vertical center alignment
            vAlign = tcPr.find(qn('w:vAlign'))
            if vAlign is None:
                vAlign = parse_xml(f'<w:vAlign {nsdecls("w")} w:val="center"/>')
                tcPr.append(vAlign)
            else:
                vAlign.set(qn('w:val'), 'center')

            for p in cell.paragraphs:
                pPr = p._p.get_or_add_pPr()
                for pbb in pPr.findall(qn('w:pageBreakBefore')):
                    pPr.remove(pbb)

            if r_idx == 0:
                target_style = 'CCC 表头' if 'CCC 表头' in [s.name for s in doc.styles] else 'Table Header'
                if target_style in [s.name for s in doc.styles]:
                    cell.paragraphs[0].style = doc.styles[target_style]
                for p in cell.paragraphs:
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    for run in p.runs:
                        run.font.bold = False
                set_cell_border(cell,
                                top={'val': 'single', 'sz': '12', 'color': '000000'},
                                bottom={'val': 'single', 'sz': '6', 'color': '000000'},
                                left={'val': 'none'}, right={'val': 'none'},
                                insideH={'val': 'none'}, insideV={'val': 'none'})
            elif r_idx == num_rows - 1:
                target_style = 'CCC 表格正文' if 'CCC 表格正文' in [s.name for s in doc.styles] else 'Table Body'
                if target_style in [s.name for s in doc.styles]:
                    cell.paragraphs[0].style = doc.styles[target_style]
                for p in cell.paragraphs:
                    if re.match(r'^[\d\.\,\–\-\+±%x₁₂₃₄₅₆₇✔✕\s/]+$', p.text.strip()):
                        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    else:
                        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                set_cell_border(cell,
                                top={'val': 'none'},
                                bottom={'val': 'single', 'sz': '12', 'color': '000000'},
                                left={'val': 'none'}, right={'val': 'none'},
                                insideH={'val': 'none'}, insideV={'val': 'none'})
            else:
                target_style = 'CCC 表格正文' if 'CCC 表格正文' in [s.name for s in doc.styles] else 'Table Body'
                if target_style in [s.name for s in doc.styles]:
                    cell.paragraphs[0].style = doc.styles[target_style]
                for p in cell.paragraphs:
                    if re.match(r'^[\d\.\,\–\-\+±%x₁₂₃₄₅₆₇✔✕\s/]+$', p.text.strip()):
                        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    else:
                        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                set_cell_border(cell,
                                top={'val': 'none'}, bottom={'val': 'none'},
                                left={'val': 'none'}, right={'val': 'none'},
                                insideH={'val': 'none'}, insideV={'val': 'none'})

def add_seq_field(paragraph, seq_name, initial_num="1", bold=False):
    fldSimple = parse_xml(f'<w:fldSimple {nsdecls("w")} w:instr="SEQ {seq_name} \\* ARABIC"/>')
    b_tag = "<w:b/>" if bold else ""
    r = parse_xml(f'<w:r {nsdecls("w")}><w:rPr>{b_tag}</w:rPr><w:t>{initial_num}</w:t></w:r>')
    fldSimple.append(r)
    paragraph._p.append(fldSimple)

def add_bookmark(paragraph, bm_id, bm_name):
    bm_start = parse_xml(f'<w:bookmarkStart {nsdecls("w")} w:id="{bm_id}" w:name="{bm_name}"/>')
    bm_end = parse_xml(f'<w:bookmarkEnd {nsdecls("w")} w:id="{bm_id}"/>')
    paragraph._p.insert(0, bm_start)
    paragraph._p.append(bm_end)

def create_zotero_field_elements(citation_call, bib_registry):
    """Generates standard Zotero native field runs using w:fldChar."""
    c_id = str(uuid.uuid4())[:8]
    formatted = citation_call["formatted"]

    citation_items = []
    for k in citation_call["keys"]:
        bib_info = bib_registry.get(k, {})
        num = bib_info.get("index", 1)
        first_line = bib_info.get("first_line", "")

        item_data = {
            "id": num,
            "type": "article-journal",
            "title": first_line,
            "author": [{"family": first_line.split('.')[0] if '.' in first_line else first_line}]
        }

        citation_items.append({
            "id": num,
            "uris": [f"http://zotero.org/users/local/user/items/{k}"],
            "uri": [f"http://zotero.org/users/local/user/items/{k}"],
            "itemData": item_data
        })

    zotero_json = {
        "citationID": c_id,
        "properties": {
            "formattedCitation": formatted,
            "plainCitation": formatted,
            "dontUpdate": False
        },
        "citationItems": citation_items,
        "schema": "https://github.com/citation-style-language/schema/raw/master/csl-citation.json"
    }

    json_str = json.dumps(zotero_json, ensure_ascii=False)
    escaped_instr = json_str.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    instr_text = f" ADDIN ZOTERO_ITEM {escaped_instr} "

    r_begin = parse_xml(f'<w:r {nsdecls("w")}><w:fldChar w:fldCharType="begin"/></w:r>')
    r_instr = parse_xml(f'<w:r {nsdecls("w")}><w:instrText xml:space="preserve">{instr_text}</w:instrText></w:r>')
    r_sep = parse_xml(f'<w:r {nsdecls("w")}><w:fldChar w:fldCharType="separate"/></w:r>')
    r_disp = parse_xml(f'<w:r {nsdecls("w")}><w:rPr><w:vertAlign w:val="superscript"/></w:rPr><w:t>{formatted}</w:t></w:r>')
    r_end = parse_xml(f'<w:r {nsdecls("w")}><w:fldChar w:fldCharType="end"/></w:r>')

    return [r_begin, r_instr, r_sep, r_disp, r_end]

def postprocess_manuscript_docx(docx_path, tex_text, bib_registry, citation_calls):
    doc = Document(docx_path)
    style_names = [s.name for s in doc.styles]

    def set_p_style(p, name, fallback="Normal"):
        if name in style_names:
            p.style = doc.styles[name]
        elif fallback in style_names:
            p.style = doc.styles[fallback]

    headings_map = build_headings_map(tex_text)

    # 1. Spacer paragraphs between consecutive tables
    for t in doc.tables:
        parent = t._tbl.getparent()
        t_idx = parent.index(t._tbl)
        found_p = False
        for i in range(t_idx + 1, min(len(parent), t_idx + 5)):
            tag = parent[i].tag.split('}')[-1]
            if tag == 'p':
                found_p = True
                break
            elif tag == 'tbl':
                break
        if not found_p:
            new_p = OxmlElement('w:p')
            parent.insert(t_idx + 1, new_p)

    # 2. Separate Data Tables and Subfigure Panels
    data_table_idx = 0
    subfig_table_idx = 0

    for table in doc.tables:
        tbl_xml = table._tbl.xml
        has_drawing = '<w:drawing' in tbl_xml

        if has_drawing:
            subfig_table_idx += 1
            for row in table.rows:
                row_trPr = row._tr.get_or_add_trPr()
                if row_trPr.find(qn('w:cantSplit')) is None:
                    row_trPr.append(OxmlElement('w:cantSplit'))
                for cell in row.cells:
                    for p in cell.paragraphs:
                        pPr = p._p.get_or_add_pPr()
                        for pbb in pPr.findall(qn('w:pageBreakBefore')):
                            pPr.remove(pbb)
                        pPr.set(qn('w:lineRule'), 'auto')
                        pPr.set(qn('w:line'), '240')
                        set_p_style(p, "CCC 子图段落", "Normal")
                    set_cell_border(cell,
                                    top={'val': 'none'}, bottom={'val': 'none'},
                                    left={'val': 'none'}, right={'val': 'none'},
                                    insideH={'val': 'none'}, insideV={'val': 'none'})

            parent = table._tbl.getparent()
            t_idx = parent.index(table._tbl)
            found_cap = None
            for offset in range(1, 4):
                if t_idx + offset < len(parent) and parent[t_idx + offset].tag.endswith('p'):
                    p_cand = docx.text.paragraph.Paragraph(parent[t_idx + offset], doc)
                    if 'Fig.' in p_cand.text or '图' in p_cand.text:
                        found_cap = p_cand
                        break
                    elif p_cand.text.strip():
                        break

            if found_cap is not None:
                caption_text = found_cap.text.strip()
                new_row = table.add_row()
                new_row_trPr = new_row._tr.get_or_add_trPr()
                new_row_trPr.append(OxmlElement('w:cantSplit'))
                merged_cell = new_row.cells[0].merge(new_row.cells[-1])
                set_cell_border(merged_cell,
                                top={'val': 'none'}, bottom={'val': 'none'},
                                left={'val': 'none'}, right={'val': 'none'},
                                insideH={'val': 'none'}, insideV={'val': 'none'})
                cap_p = merged_cell.paragraphs[0]
                cap_p.alignment = docx.enum.text.WD_ALIGN_PARAGRAPH.CENTER
                set_p_style(cap_p, "CCC 总图注", "Caption")

                fig_num = f"{subfig_table_idx}"
                add_bookmark(cap_p, 200 + subfig_table_idx, f"_RefFigPanel{subfig_table_idx}")
                r_lbl = cap_p.add_run("Fig. ")
                r_lbl.bold = True
                add_seq_field(cap_p, "Fig.", fig_num, bold=True)
                r_dot = cap_p.add_run(". ")
                r_dot.bold = True
                cap_p.add_run(caption_text.replace('Fig.\xa0', '').replace('Fig. ', ''))

                parent.remove(found_cap._p)
        else:
            data_table_idx += 1
            apply_three_line_table(table, doc)

            parent = table._tbl.getparent()
            t_idx = parent.index(table._tbl)
            found_prev = None
            for offset in range(1, 4):
                if t_idx - offset >= 0 and parent[t_idx - offset].tag.endswith('p'):
                    p_cand = docx.text.paragraph.Paragraph(parent[t_idx - offset], doc)
                    if 'Table' in p_cand.text or '表' in p_cand.text:
                        found_prev = p_cand
                        break
                    elif p_cand.text.strip():
                        break

            if found_prev is not None:
                cap_text = found_prev.text.strip()
                found_prev.text = ""
                set_p_style(found_prev, "CCC 表题", "Caption")
                add_bookmark(found_prev, 100 + data_table_idx, f"_RefTable{data_table_idx}")
                r_lbl = found_prev.add_run("Table ")
                r_lbl.bold = True
                add_seq_field(found_prev, "Table", str(data_table_idx), bold=True)
                r_dot = found_prev.add_run(". ")
                r_dot.bold = True
                found_prev.add_run(cap_text.replace('Table\xa0', '').replace('Table ', ''))

    # 3. Process standalone figure captions
    single_fig_idx = 0
    for p in doc.paragraphs:
        if ('Fig.' in p.text or '图 ' in p.text or '图\xa0' in p.text) and 'SEQ Fig' not in p._p.xml:
            single_fig_idx += 1
            cap_text = p.text.strip()
            p.text = ""
            set_p_style(p, "CCC 总图注", "Caption")
            add_bookmark(p, 300 + single_fig_idx, f"_RefFigSingle{single_fig_idx}")
            r_lbl = p.add_run("Fig. ")
            r_lbl.bold = True
            add_seq_field(p, "Fig.", str(single_fig_idx), bold=True)
            r_dot = p.add_run(". ")
            r_dot.bold = True
            p.add_run(cap_text.replace('Fig.\xa0', '').replace('Fig. ', ''))
        elif any(child.tag.endswith('}drawing') for child in p._p):
            set_p_style(p, "CCC 单图段落", "Normal")

    # 4. Inject Zotero In-Text Citation Fields into Body Paragraphs using w:fldChar
    call_lookup = {c["id"]: c for c in citation_calls}
    injected_count = 0

    for p in doc.paragraphs:
        while 'ZOTEROCALL_' in p.text:
            found = False
            for run in list(p.runs):
                txt = run.text
                if 'ZOTEROCALL_' in txt:
                    m = re.search(r'ZOTEROCALL_(\d+)_(\[[^\]]+\])', txt)
                    if m:
                        c_id = int(m.group(1))
                        c_info = call_lookup.get(c_id)
                        if c_info:
                            before = txt[:m.start()]
                            after = txt[m.end():]

                            run.text = before
                            r_parent = run._r.getparent()
                            r_idx = r_parent.index(run._r)

                            fld_elements = create_zotero_field_elements(c_info, bib_registry)
                            for offset, elem in enumerate(fld_elements):
                                r_parent.insert(r_idx + 1 + offset, elem)

                            if after:
                                new_r = parse_xml(f'<w:r {nsdecls("w")}><w:t>{after}</w:t></w:r>')
                                r_parent.insert(r_idx + 1 + len(fld_elements), new_r)

                            injected_count += 1
                            found = True
                            break
            if not found:
                merged = False
                for i in range(len(p.runs) - 1):
                    if 'ZOTERO' in p.runs[i].text or 'CALL_' in p.runs[i+1].text:
                        p.runs[i].text += p.runs[i+1].text
                        p.runs[i+1].text = ""
                        merged = True
                        break
                if not merged:
                    p.text = re.sub(r'ZOTEROCALL_\d+_(\[[^\]]+\])', r'\1', p.text)
                    break

    print(f"[OK] Successfully injected {injected_count} active Zotero citation fields (w:fldChar) into document body.")

    # 5. Apply full CCC style hierarchy & headings map
    in_refs = False
    for idx, p in enumerate(doc.paragraphs):
        t = p.text.strip()
        if not t:
            continue

        if t == "参考文献" or t.startswith("参考文献"):
            set_p_style(p, "CCC 参考文献标题", "Heading 1")
            in_refs = True
            continue

        if in_refs:
            m = re.match(r'REFENTRY_(\d+):\s*(.*)', t)
            if m:
                ref_idx = m.group(1)
                ref_content = m.group(2)
                p.text = f"[{ref_idx}] {ref_content}"
            set_p_style(p, "CCC 参考文献条目", "Normal")
            continue

        if 'SEQ Table' in p._p.xml or 'SEQ Fig' in p._p.xml or p.style.name in ('CCC 表题', 'CCC 总图注'):
            continue

        matched_heading = False
        for orig_title, (st_name, formatted_title) in headings_map.items():
            if t == orig_title or t == formatted_title:
                p.text = formatted_title
                set_p_style(p, st_name, "Heading 1")
                matched_heading = True
                break
        if matched_heading:
            continue

        # Frontmatter
        if idx == 0:
            set_p_style(p, "CCC 论文标题", "Title")
        elif idx == 1:
            set_p_style(p, "CCC 作者", "Normal")
        elif t.startswith("摘要") or t.startswith("摘  要"):
            set_p_style(p, "CCC 摘要正文", "Normal")
        elif t.startswith("关键词") or t.startswith("关 键 词"):
            set_p_style(p, "CCC 关键词", "Normal")
        elif t.startswith("中图分类号") or t.startswith("文献标志码") or t.startswith("文章编号"):
            set_p_style(p, "CCC 正文", "Normal")
        elif t.startswith("Targeted Review"):
            set_p_style(p, "CCC 论文标题", "Title")
        elif t.startswith("Abstract:"):
            set_p_style(p, "CCC 摘要正文", "Normal")
        elif t.startswith("Keywords:"):
            set_p_style(p, "CCC 关键词", "Normal")
        elif t.startswith("式中：") or t.startswith("式中:"):
            set_p_style(p, "CCC 公式释义", "Normal")
        elif any(child.tag.endswith('}drawing') for child in p._p):
            set_p_style(p, "CCC 单图段落", "Normal")
        else:
            set_p_style(p, "CCC 正文", "Normal")

    doc.save(docx_path)
    print(f"[OK] Saved processed document to {docx_path}")

def update_fields_via_word_com(docx_path):
    print("\n[WORD COM] Updating all fields (SEQ, Zotero, REF)...")
    try:
        import win32com.client
        word = win32com.client.Dispatch("Word.Application")
        word.Visible = False
        doc = word.Documents.Open(os.path.abspath(docx_path))
        doc.Fields.Update()
        doc.Save()
        doc.Close()
        word.Quit()
        print("[OK] Fields updated successfully via Word COM.")
    except Exception as e:
        print(f"[Warning] Word COM update warning: {e}")

def main():
    tex_file = r"c:\JunzanLi_project\深南项目\paper\paper6\main.tex"
    output_docx = r"c:\JunzanLi_project\深南项目\paper\paper6\P6_围岩等级定向复核_现代隧道技术.docx"
    template_docx = r"c:\JunzanLi_project\skills_mcp\skills\tex-to-word-converter\templates\ccc_template.docx"
    pandoc_exe = r"C:\Program Files\Typora\pandoc-3.7.0.2\pandoc.exe"

    with open(tex_file, 'r', encoding='utf-8', errors='ignore') as f:
        tex_raw = f.read()

    print("[Step 1] Preprocessing TeX manuscript, inlining tables, mapping citations...")
    preprocessed_tex, bib_registry, citation_calls = preprocess_manuscript(tex_file)
    print(f"[OK] Found {len(bib_registry)} references and {len(citation_calls)} in-text citation calls.")

    print(f"[Step 2] Compiling with Pandoc into reference template...")
    cmd = [
        pandoc_exe,
        preprocessed_tex,
        "-o", output_docx,
        "--from=latex",
        "--to=docx",
        f"--reference-doc={template_docx}",
        "--resource-path=.:figures:tables"
    ]
    subprocess.run(cmd, cwd=os.path.dirname(tex_file), check=True)
    if os.path.exists(preprocessed_tex):
        os.remove(preprocessed_tex)

    print("[Step 3] Postprocessing tables, injecting Zotero fields & binding CCC styles...")
    postprocess_manuscript_docx(output_docx, tex_raw, bib_registry, citation_calls)

    print("[Step 4] Refreshing document fields via Word COM...")
    update_fields_via_word_com(output_docx)

    print("\n[SUCCESS] Conversion, table calibration & Zotero citation injection completed successfully!")

if __name__ == "__main__":
    main()

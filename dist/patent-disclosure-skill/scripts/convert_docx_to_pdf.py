#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Word 文档 (.docx) 转 PDF (.pdf) 工具（基于 Windows Word COM 引擎）
确保 100% 还原 Word 矢量排版、页眉页脚、精准 60 页代码分页及高清图片。
"""

import sys
from pathlib import Path

def docx_to_pdf(docx_path: str, pdf_path: str = None) -> Path:
    p_docx = Path(docx_path).resolve()
    if not p_docx.exists():
        raise FileNotFoundError(f"找不到 Word 文件: {p_docx}")
        
    if pdf_path is None:
        p_pdf = p_docx.with_suffix(".pdf")
    else:
        p_pdf = Path(pdf_path).resolve()
        
    import win32com.client
    word = win32com.client.DispatchEx("Word.Application")
    word.Visible = False
    try:
        doc = word.Documents.Open(str(p_docx))
        doc.SaveAs(str(p_pdf), FileFormat=17) # 17 = wdFormatPDF
        doc.Close()
    finally:
        word.Quit()
        
    print(f"✅ 转换成功: {p_pdf} (大小: {p_pdf.stat().st_size:,} 字节)")
    return p_pdf

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python convert_docx_to_pdf.py <input.docx> [output.pdf]")
        sys.exit(1)
    in_file = sys.argv[1]
    out_file = sys.argv[2] if len(sys.argv) > 2 else None
    docx_to_pdf(in_file, out_file)

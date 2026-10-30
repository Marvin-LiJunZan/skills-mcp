#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复中国版权保护中心（CPCC）网页打印导出的“缩在中间不铺满A4”PDF页面
原因：浏览器打印时误选了 A3 纸张或固定宽度容器未撑满画布。
本工具自动识别表格有效区域，剔除周围巨幅留白，等比居中放大至标准 A4 满页（210mm x 297mm）。
"""

import sys
import os
from pathlib import Path

if sys.platform.startswith('win'):
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

def fix_cpcc_pdf_to_a4(src_pdf_path: str, dest_pdf_path: str = None) -> Path:
    import fitz # PyMuPDF
    p_src = Path(src_pdf_path).resolve()
    if not p_src.exists():
        raise FileNotFoundError(f"未找到输入 PDF 文件: {p_src}")
        
    if dest_pdf_path is None:
        p_dest = p_src.with_name(p_src.stem + "_A4满页版.pdf")
    else:
        p_dest = Path(dest_pdf_path).resolve()
        
    doc_src = fitz.open(str(p_src))
    doc_dest = fitz.open()
    
    a4_w = 595.28 # pt (210mm)
    a4_h = 841.89 # pt (297mm)
    margin_x = 25.0 # pt 安全左右页边距
    margin_y = 25.0 # pt 安全上下页边距
    target_w = a4_w - 2 * margin_x
    target_h = a4_h - 2 * margin_y

    for p_idx, page_src in enumerate(doc_src):
        # 提取真实内容范围（文字、矢量图线与图片）
        content_box = fitz.Rect()
        for b in page_src.get_text('blocks'):
            content_box = content_box | fitz.Rect(b[:4])
            
        for d in page_src.get_drawings():
            # 过滤全页面纯白背景
            if d['rect'].width > page_src.rect.width * 0.9 and d['rect'].height > page_src.rect.height * 0.4:
                continue
            content_box = content_box | d['rect']
            
        for img in page_src.get_images():
            for r in page_src.get_image_rects(img[0]):
                content_box = content_box | r
                
        # 若页面没有有效内容则直接保留原样
        if content_box.is_empty:
            content_box = page_src.rect

        # 稍微外扩 3pt 呼吸间距，防止切到最外围边框线
        crop_rect = fitz.Rect(
            max(0, content_box.x0 - 4),
            max(0, content_box.y0 - 4),
            min(page_src.rect.width, content_box.x1 + 4),
            min(page_src.rect.height, content_box.y1 + 4)
        )
        
        # 计算等比放大系数
        scale = min(target_w / crop_rect.width, target_h / crop_rect.height)
        placed_w = crop_rect.width * scale
        placed_h = crop_rect.height * scale
        placed_x = (a4_w - placed_w) / 2.0
        placed_y = (a4_h - placed_h) / 2.0
        target_rect = fitz.Rect(placed_x, placed_y, placed_x + placed_w, placed_y + placed_h)

        page_dest = doc_dest.new_page(width=a4_w, height=a4_h)
        page_dest.show_pdf_page(target_rect, doc_src, p_idx, clip=crop_rect)

    doc_dest.save(str(p_dest))
    print(f"✅ 修复完成！已生成标准 A4 铺满版 PDF: {p_dest}")
    return p_dest

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python fix_cpcc_print_pdf.py <输入PDF> [输出PDF]")
        sys.exit(1)
    fix_cpcc_pdf_to_a4(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)

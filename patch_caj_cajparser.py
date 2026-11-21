p = r'C:\JunzanLi_project\skills_mcp\mcp_servers\caj2pdf\cajparser.py'
with open(p, 'rb') as f:
    raw = f.read()

target = b'check_output(["mutool", "clean", "pdf.tmp", "pdf_toc.pdf"], stderr=STDOUT)'
if target in raw:
    idx_target = raw.find(target)
    idx_try = raw.rfind(b'try:', 0, idx_target)
    idx_raise = raw.find(b'raise SystemExit("Command mutool returned non-zero exit status " + str(e.returncode))', idx_target)
    idx_end = idx_raise + len(b'raise SystemExit("Command mutool returned non-zero exit status " + str(e.returncode))')
    
    new_code = b'''try:
            import pymupdf
            doc = pymupdf.open("pdf.tmp")
            doc.save("pdf_toc.pdf", garbage=4, deflate=True)
            doc.close()
        except Exception as e:
            raise SystemExit(f"PyMuPDF repair error: {e}")'''
            
    raw = raw[:idx_try] + new_code + raw[idx_end:]
    with open(p, 'wb') as f:
        f.write(raw)
    print("Successfully patched first mutool call in CAJ converter!")
else:
    print("Target not found.")

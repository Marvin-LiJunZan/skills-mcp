p = r'C:\JunzanLi_project\skills_mcp\mcp_servers\caj2pdf\cajparser.py'
with open(p, 'rb') as f:
    raw = f.read()

# Replace with unix/windows newline agnostic
target = b'check_output(["mutool", "clean", dest + ".tmp", dest], stderr=STDOUT)'
replacement = b'# Use PyMuPDF directly\n        import pymupdf\n        doc = pymupdf.open(dest + ".tmp")\n        doc.save(dest, garbage=4, deflate=True)\n        doc.close()\n        return'

if target in raw:
    # replace the entire try-except mutool section
    # Let's locate 'try:' before it and 'os.remove' after it
    idx_target = raw.find(target)
    idx_try = raw.rfind(b'try:', 0, idx_target)
    idx_remove = raw.find(b'os.remove(dest + ".tmp")', idx_target)
    idx_end = idx_remove + len(b'os.remove(dest + ".tmp")')
    
    new_code = b'''try:
            import pymupdf
            doc = pymupdf.open(dest + ".tmp")
            doc.save(dest, garbage=4, deflate=True)
            doc.close()
        except Exception as e:
            raise SystemExit(f"PyMuPDF repair error: {e}")
        if os.path.exists(dest + ".tmp"):
            os.remove(dest + ".tmp")'''
            
    raw = raw[:idx_try] + new_code + raw[idx_end:]
    with open(p, 'wb') as f:
        f.write(raw)
    print("Successfully patched cajparser.py!")
else:
    print("Target byte sequence not found.")

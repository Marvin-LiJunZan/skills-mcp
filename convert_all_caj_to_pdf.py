import os
import sys

sys.path.insert(0, r"C:\JunzanLi_project\skills_mcp\mcp_servers\caj2pdf")
import cajparser

CAJ_DIR = r"C:\JunzanLi_project\skills_mcp\downloads\cnki_papers"
caj_files = [f for f in os.listdir(CAJ_DIR) if f.endswith(".caj")]

print(f"Converting {len(caj_files)} CAJ/KDH files to standard PDF format...")

for f in sorted(caj_files):
    in_path = os.path.join(CAJ_DIR, f)
    out_name = os.path.splitext(f)[0] + ".pdf"
    out_path = os.path.join(CAJ_DIR, out_name)
    
    print(f"\nProcessing: {f}")
    try:
        caj = cajparser.CAJParser(in_path)
        caj.convert(out_path)
        if os.path.exists(out_path):
            print(f"  ✅ Converted successfully: {out_name} ({os.path.getsize(out_path)} bytes)")
        else:
            print(f"  ❌ Output PDF missing for {f}")
    except Exception as e:
        print(f"  ❌ Error converting {f}: {e}")

print("\nBatch conversion completed!")

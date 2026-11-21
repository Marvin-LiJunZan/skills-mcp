import fitz,json
from pathlib import Path
root=Path(__file__).resolve().parents[2]
for p in sorted((root/"research_intelligence"/"output"/"library"/"pdfs").glob("*.pdf")):
 d=fitz.open(p);meta=d.metadata;first=(d[0].get_text() if len(d) else "")[:1500]
 print(json.dumps({"file":p.name,"pages":len(d),"metadata":meta,"first_page_text":first},ensure_ascii=True))
 d.close()

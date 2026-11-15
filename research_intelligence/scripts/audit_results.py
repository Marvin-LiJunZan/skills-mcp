import json,collections
from pathlib import Path
root=Path(__file__).resolve().parents[2]; run=root/"research_intelligence"/"output"/"2026-11-06"
rows=json.loads((run/"papers.json").read_text(encoding="utf-8"))
print("SUMMARY",json.dumps(json.loads((run/"run_summary.json").read_text(encoding="utf-8")),ensure_ascii=True))
print("SOURCE_UNIQUE",json.dumps(collections.Counter(r.get("source") for r in rows),ensure_ascii=True))
print("SOURCE_MERGED",json.dumps(collections.Counter(s for r in rows for s in r.get("sources",[])),ensure_ascii=True))
print("DOMAIN",json.dumps(collections.Counter(r.get("domain_name") for r in rows),ensure_ascii=True))
print("OA",json.dumps(collections.Counter(r.get("download_status","not_attempted") for r in rows),ensure_ascii=True))
for domain in sorted(set(r.get("domain_name") for r in rows)):
 print("DOMAIN_TOP",domain)
 for r in [x for x in rows if x.get("domain_name")==domain][:4]:
  print(json.dumps({k:r.get(k) for k in ["priority_score","title","year","venue","venue_tier","doi","source","sources","topic_hits","method_hits","download_status"]},ensure_ascii=True))
print("CNKI_CHECK")
for r in [x for x in rows if x.get("source")=="CNKI"][:8]:
 print(json.dumps({k:r.get(k) for k in ["title","venue","cnki_date_field","domain_name"]},ensure_ascii=True))
for d in ["pdfs","markdown","figure_pages"]:
 p=root/"research_intelligence"/"output"/"library"/d
 print("FILES",d,sum(1 for x in p.rglob("*") if x.is_file()))

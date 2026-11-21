import json,collections
from pathlib import Path
root=Path(__file__).resolve().parents[2]
run=root/"research_intelligence"/"output"/"2026-11-06"
data=json.loads((run/"papers.json").read_text(encoding="utf-8"))
summary=json.loads((run/"run_summary.json").read_text(encoding="utf-8"))
print("SUMMARY",json.dumps(summary,ensure_ascii=True))
print("COUNT",len(data))
print("SOURCES",json.dumps(collections.Counter(s for r in data for s in r.get("sources",[])),ensure_ascii=True))
print("DOMAINS",json.dumps(collections.Counter(r.get("domain_name") for r in data),ensure_ascii=True))
print("DOWNLOADS",json.dumps(collections.Counter(r.get("download_status","none") for r in data),ensure_ascii=True))
print("VENUE_TIERS",json.dumps(collections.Counter(r.get("venue_tier") for r in data),ensure_ascii=True))
print("TOP20")
for r in data[:20]:
 print(json.dumps({k:r.get(k) for k in ["priority_score","domain_name","title","year","venue","venue_tier","doi","source","sources","peer_review_status","download_status"]},ensure_ascii=True))
print("CNKI_SAMPLE")
n=0
for r in data:
 if r.get("source")=="CNKI":
  print(json.dumps({k:r.get(k) for k in ["title","authors","venue","cnki_date_field","domain_name"]},ensure_ascii=True));n+=1
  if n>=5:break
print("MD_FILES",[(p.name,p.stat().st_size) for p in (root/"research_intelligence"/"output"/"library"/"markdown").glob("*.md")])

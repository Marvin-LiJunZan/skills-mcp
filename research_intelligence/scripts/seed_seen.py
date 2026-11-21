import importlib.util,json
from pathlib import Path
root=Path(__file__).resolve().parents[2]; base=root/"research_intelligence"
spec=importlib.util.spec_from_file_location("daily_pipeline",base/"scripts"/"daily_pipeline.py")
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
run=base/"output"/"2026-11-06"
rows=json.loads((run/"papers.json").read_text(encoding="utf-8"))
seen={}; master={}
for r in rows:
 key=m.record_key(r)
 if not key: continue
 r["first_seen"]="2026-11-06";r["last_seen"]="2026-11-06"
 seen[key]={"title":r.get("title"),"first_seen":"2026-11-06","last_seen":"2026-11-06",
  "relevance_level":r.get("relevance_level"),"peer_review_status":r.get("peer_review_status"),
  "domain_id":r.get("domain_id"),"doi":r.get("doi")}
 master[key]=r
m.save_json(base/"state"/"seen_records.json",seen)
m.save_json(base/"state"/"master_records.json",master)
print("SEEN_INDEX_SEEDED",json.dumps({"seen":len(seen),"master":len(master)},ensure_ascii=True))

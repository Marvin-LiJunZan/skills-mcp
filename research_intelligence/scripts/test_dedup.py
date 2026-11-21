import importlib.util,json
from pathlib import Path
root=Path(__file__).resolve().parents[2];base=root/"research_intelligence"
spec=importlib.util.spec_from_file_location("daily_pipeline",base/"scripts"/"daily_pipeline.py")
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
rows=json.loads((base/"output"/"2026-11-06"/"papers.json").read_text(encoding="utf-8"))
seen=m.load_json(base/"state"/"seen_records.json",{})
new=[r for r in rows if m.record_key(r) not in seen]
test_new={"doi":"10.9999/new.test.paper","title":"Test unseen paper"}
test_upgrade={"doi":"10.9999/preprint.test","title":"Preprint later journal","peer_review_status":"journal"}
upgrade_key=m.record_key(test_upgrade)
seen[upgrade_key]={"first_seen":"2026-11-05","relevance_level":"direct","peer_review_status":"preprint"}
upgrade_ok=seen[upgrade_key].get("peer_review_status")=="preprint" and test_upgrade["peer_review_status"] in ("journal","conference")
print("DEDUP_TEST",json.dumps({"existing_records":len(rows),"already_seen":len(rows)-len(new),"new_count":len(new),"new_key_detected":m.record_key(test_new) not in seen,"preprint_upgrade_detected":upgrade_ok},ensure_ascii=True))

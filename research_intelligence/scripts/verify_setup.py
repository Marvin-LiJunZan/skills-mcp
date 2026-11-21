import json, importlib.util, sys
from pathlib import Path
root=Path(__file__).resolve().parents[2]
base=root/"research_intelligence"
required=[
 base/"config"/"sources.json",base/"config"/"journals.json",base/"config"/"conferences.json",
 base/"config"/"topics.json",base/"config"/"pipeline.json",base/"config"/"curve_integration.json",
 base/"scripts"/"daily_pipeline.py",root/"skills"/"ccc-literature-scout"/"ccc_literature_tool.py",
 root/"skills"/"ccc-paper-converter"/"ccc_converter_tool.py",
 root/"python"/"envs"/"ccc-docling"/"Scripts"/"python.exe",
 root/"python"/"envs"/"ccc-docling"/"Scripts"/"cnki-mcp.exe"
]
missing=[str(x) for x in required if not x.exists()]
if missing:
 print("MISSING",json.dumps(missing,ensure_ascii=True));sys.exit(2)
configs={}
for name in ["sources","journals","conferences","topics","pipeline","curve_integration"]:
 configs[name]=json.loads((base/"config"/f"{name}.json").read_text(encoding="utf-8"))
print("JSON_OK",json.dumps({
 "topics":len(configs["topics"].get("domains",[])),
 "international_journals":len(configs["journals"].get("international",[])),
 "chinese_candidates":len(configs["journals"].get("chinese_candidates",[])),
 "verified_cscd_core":len(configs["journals"].get("verified_cscd_core",[])),
 "conferences":len(configs["conferences"].get("venues",[])),
 "schedule":configs["pipeline"].get("schedule",{}),
 "curve_project":configs["curve_integration"].get("project_root")
},ensure_ascii=True))
spec=importlib.util.spec_from_file_location("daily_pipeline",base/"scripts"/"daily_pipeline.py")
mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
print("PIPELINE_IMPORT_OK")

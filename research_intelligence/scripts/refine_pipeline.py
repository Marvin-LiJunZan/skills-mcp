from pathlib import Path
import json,re
root=Path(__file__).resolve().parents[2]
script=root/"research_intelligence"/"scripts"/"daily_pipeline.py"
s=script.read_text(encoding="utf-8")

def rep(pattern,repl,flags=re.M):
 global s
 ns,n=re.subn(pattern,repl,s,count=1,flags=flags)
 if n!=1: raise RuntimeError("pattern not found: "+pattern[:90])
 s=ns

rep(r'def openalex_search\(query, start_date, end_date, limit=15\):',
'''def classify_venue(venue, work_type="", source=""):
    v=(venue or "").lower()
    t=(work_type or "").lower()
    if source=="CNKI": return "Chinese journal metadata; year not verified"
    if any(x in v for x in ["arxiv","biorxiv","medrxiv","research square","zenodo","ssrn","osf","preprint"]) or t=="preprint":
        return "preprint"
    if any(x in v for x in ["proceedings","conference","symposium","workshop","colloquium"]):
        return "conference"
    if venue: return "journal"
    return "unknown"

def openalex_search(query, start_date, end_date, limit=15):''')
rep(r'status = "preprint" if any\(x in venue\.lower\(\) for x in \["arxiv","biorxiv","medrxiv"\]\) else .*',
    'status = classify_venue(venue, typ, "OpenAlex")')
rep(r'"peer_review_status":"journal_or_proceedings","work_type":"wos_record"',
    '"peer_review_status":classify_venue(d.get("journal",""), "wos_record", "WoS"),"work_type":"wos_record"')
rep(r'"peer_review_status":"journal_or_proceedings","work_type":"crossref_record"',
    '"peer_review_status":classify_venue(d.get("journal",""), "crossref_record", "Crossref"),"work_type":"crossref_record"')

rep(r'    r\["topic_hits"\]=topic_hits; r\["method_hits"\]=method_hits; r\["venue_tier"\]=tier or "unverified"\n    r\["score_components"\]=.*\n    r\["priority_score"\]=round\(topic\+method\+venue_score\+network\+applied\+archival\+recency,2\)',
'''    if len(topic_hits)>=2 or (len(topic_hits)>=1 and len(method_hits)>=1):
        relevance="direct"
    elif len(topic_hits)>=1 or len(method_hits)>=2:
        relevance="cross_domain"
    else:
        relevance="weak"
    total=topic+method+venue_score+network+applied+archival+recency
    if relevance=="weak": total-=25
    elif relevance=="cross_domain": total-=5
    r["relevance_level"]=relevance
    r["topic_hits"]=topic_hits; r["method_hits"]=method_hits; r["venue_tier"]=tier or "unverified"
    r["score_components"]={"topic":round(topic,2),"method":round(method,2),"venue":venue_score,"network":round(network,2),"applied":applied,"archival":archival,"recency":recency}
    r["priority_score"]=round(max(0,total),2)''')

rep(r'        if r\.get\("peer_review_status"\)=="preprint": r\["record_label"\]=.*\n        elif r\.get\("source"\)=="CNKI":.*\n        elif r\.get\("doi"\):.*\n        else:.*',
'''        if r.get("peer_review_status")=="preprint": r["record_label"]="预印本/待同行评审"
        elif r.get("source")=="CNKI": r["record_label"]="中文文献元数据；年份/收录状态待核"
        elif r.get("peer_review_status")=="conference": r["record_label"]="会议论文候选；须核对正式长文/会议目录"
        elif r.get("peer_review_status")=="journal": r["record_label"]="期刊论文候选；以期刊官方记录核验"
        elif r.get("doi"): r["record_label"]="成果元数据；发表类型待核"
        else: r["record_label"]="元数据待核"
        if r.get("relevance_level")=="weak": r["record_label"] += "；主题相关性弱，暂不进入优先阅读"''')

rep(r'    merged\.sort\(key=lambda x:x\.get\("priority_score",0\),reverse=True\)\n',
    '    merged.sort(key=lambda x:x.get("priority_score",0),reverse=True)\n    relevant=[r for r in merged if r.get("relevance_level")!="weak"]\n')
rep(r'        for r in merged:\n            if downloaded>=args\.max_downloads: break\n            if r\.get\("source"\)=="CNKI": continue\n',
    '        for r in relevant:\n            if downloaded>=args.max_downloads: break\n            if r.get("source")=="CNKI": continue\n')
rep(r'"candidate_count":len\(merged\),"source_stats":source_stats',
    '"candidate_count":len(merged),"relevant_candidate_count":len(relevant),"weak_relevance_candidate_count":len(merged)-len(relevant),"source_stats":source_stats')
rep(r'fields=\["priority_score","domain_name"',
    'fields=["priority_score","relevance_level","domain_name"')
rep(r'    for r in merged\[:50\]:\n        queue\.append\(\{"priority_score":r\.get\("priority_score"\),"domain":r\.get\("domain_name"\)',
    '    for r in relevant[:50]:\n        queue.append({"priority_score":r.get("priority_score"),"relevance_level":r.get("relevance_level"),"domain":r.get("domain_name")')
rep(r'queue,\["priority_score","domain","title"',
    'queue,["priority_score","relevance_level","domain","title"')
rep(r'for i,r in enumerate\(merged\[:20\],1\):',
    'for i,r in enumerate(relevant[:20],1):')
rep(r'"candidates":len\(merged\),"source_stats":source_stats',
    '"candidates":len(merged),"relevant":len(relevant),"source_stats":source_stats')

script.write_text(s,encoding="utf-8")
print("PIPELINE_PATCH_OK",script.stat().st_size)

topic_path=root/"research_intelligence"/"config"/"topics.json"
cfg=json.loads(topic_path.read_text(encoding="utf-8"))
extra={
 "materials":["concrete","cement","cementitious","recycled aggregate concrete","concrete constitutive model","stress-strain curve","freeze-thaw concrete","concrete microstructure","hydration","durability","concrete mixture","cement-based materials","concrete genome"],
 "smart_construction":["tunnel face","rock discontinuity","rock mass classification","geotechnical engineering","road infrastructure","bridge inspection","tunnel construction","construction robotics","infrastructure digital twin","structural health monitoring","point cloud reconstruction","BIM photogrammetry"],
 "frontier_ai":["large language model","LLM agent","agentic workflow","multi-agent system","tool-using agent","multimodal foundation model","vision-language model","retrieval augmented generation","GraphRAG","world model","agent skill evolution","AI agent evaluation"],
 "scientific_data":["scientific chart","chart data extraction","scientific figure extraction","line chart","plot digitization","curve reconstruction","figure data extraction","chart parsing","plot parsing","figure-to-data","data digitization","scientific document understanding","stress-strain curve extraction"]
}
for d in cfg.get("domains",[]):
    vals=d.get("keywords",[]); seen={x.lower() for x in vals}
    for x in extra.get(d.get("id"),[]):
        if x.lower() not in seen: vals.append(x); seen.add(x.lower())
    d["keywords"]=vals
topic_path.write_text(json.dumps(cfg,ensure_ascii=False,indent=2),encoding="utf-8")
print("TOPICS_PATCH_OK")

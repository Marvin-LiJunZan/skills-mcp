from pathlib import Path
import re
root=Path(__file__).resolve().parents[2]
script=root/"research_intelligence"/"scripts"/"daily_pipeline.py"
s=script.read_text(encoding="utf-8")
def rep(pattern,repl,flags=re.M):
 global s
 ns,n=re.subn(pattern,repl,s,count=1,flags=flags)
 if n!=1: raise RuntimeError("patch pattern not found: "+pattern[:90])
 s=ns

rep(r'def abstract_from_index\(inv\):',
'''def record_key(record):
    doi=norm_doi(record.get("doi"))
    if doi: return "doi:"+doi
    title=norm_title(record.get("title"))
    return "title:"+title if title else ""

def abstract_from_index(inv):''')

rep(r'    merged\.sort\(key=lambda x:x\.get\("priority_score",0\),reverse=True\)\n    relevant=\[r for r in merged if r\.get\("relevance_level"\)!="weak"\]\n',
'''    merged.sort(key=lambda x:x.get("priority_score",0),reverse=True)
    seen_path=STATE/"seen_records.json"
    master_path=STATE/"master_records.json"
    seen=load_json(seen_path,{})
    master=load_json(master_path,{})
    new_records=[]
    run_date=end_date.isoformat()
    for r in merged:
        key=record_key(r)
        if not key: continue
        previous=seen.get(key,{})
        is_new=not previous
        promoted=(previous.get("relevance_level")=="weak" and r.get("relevance_level")!="weak")
        peer_review_upgrade=(previous.get("peer_review_status")=="preprint" and r.get("peer_review_status") in ("journal","conference"))
        if is_new or promoted or peer_review_upgrade:
            new_records.append(r)
        first_seen=previous.get("first_seen") or run_date
        seen[key]={"title":r.get("title"),"first_seen":first_seen,"last_seen":run_date,
                   "relevance_level":r.get("relevance_level"),"peer_review_status":r.get("peer_review_status"),
                   "domain_id":r.get("domain_id"),"doi":r.get("doi")}
        old_master=master.get(key,{})
        r["first_seen"]=old_master.get("first_seen") or first_seen
        r["last_seen"]=run_date
        master[key]=r
    save_json(seen_path,seen)
    save_json(master_path,master)
    relevant=[r for r in new_records if r.get("relevance_level")!="weak"]
''')

rep(r'        for r in merged:\n            if r\.get\("pdf_path"\): r\["figure_candidate_pages"\]=render_figure_candidate_pages\(r,fig_dir,log_path\)',
    '        for r in relevant:\n            if r.get("pdf_path"): r["figure_candidate_pages"]=render_figure_candidate_pages(r,fig_dir,log_path)')
rep(r'    save_json\(run_dir/"papers\.json",merged\)',
    '    save_json(run_dir/"papers.json",new_records)')
rep(r'"candidate_count":len\(merged\),"relevant_candidate_count":len\(relevant\),"weak_relevance_candidate_count":len\(merged\)-len\(relevant\),"source_stats":source_stats',
    '"candidate_count":len(merged),"new_candidate_count":len(new_records),"repeated_candidate_count":len(merged)-len(new_records),"relevant_candidate_count":len(relevant),"weak_relevance_candidate_count":len(new_records)-len(relevant),"master_total":len(master),"source_stats":source_stats')
rep(r'    rows=\[\]\n    for r in merged:',
    '    rows=[]\n    for r in new_records:')
rep(r'fields=\["priority_score".*?"url"\]',
    'fields=["priority_score","relevance_level","domain_name","title","authors","year","publication_date","venue","venue_tier","doi","citations","source","sources","peer_review_status","record_label","access_label","is_oa","pdf_url","pdf_path","download_status","topic_hits","method_hits","project_matches","matched_queries","url","first_seen","last_seen"]')
rep(r'f"- .*?\{len\(merged\)\} 篇"',
    'f"- 新发现候选：{len(new_records)} 篇；历史重复：{len(merged)-len(new_records)} 篇"')
rep(r'"candidates":len\(merged\),"relevant":len\(relevant\),"source_stats":source_stats',
    '"candidates":len(merged),"new_candidates":len(new_records),"relevant_new":len(relevant),"master_total":len(master),"source_stats":source_stats')

script.write_text(s,encoding="utf-8")
print("DAILY_DEDUP_PATCH_OK",script.stat().st_size)

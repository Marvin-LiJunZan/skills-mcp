import importlib.util,json,csv
from pathlib import Path
root=Path(__file__).resolve().parents[2]
base=root/"research_intelligence"; run=base/"output"/"2026-11-06"
spec=importlib.util.spec_from_file_location("daily_pipeline",base/"scripts"/"daily_pipeline.py")
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
rows=json.loads((run/"papers.json").read_text(encoding="utf-8"))
summary=json.loads((run/"run_summary.json").read_text(encoding="utf-8"))
topics=m.load_json(base/"config"/"topics.json",{}).get("domains",[])
domains={d["id"]:d for d in topics}
journals=m.load_json(base/"config"/"journals.json",{})
confs=m.load_json(base/"config"/"conferences.json",{})
jm,cm=m.venue_lookup(journals,confs)
for r in rows:
    src=r.get("source","")
    if src=="arXiv": r["peer_review_status"]="preprint"
    elif src=="CNKI": r["peer_review_status"]="Chinese journal metadata; year not verified"
    else: r["peer_review_status"]=m.classify_venue(r.get("venue",""),r.get("work_type",""),src)
    d=domains.get(r.get("domain_id")) or topics[0]
    m.score_one(r,d,jm,cm)
    if r.get("peer_review_status")=="preprint": r["record_label"]="预印本/待同行评审"
    elif src=="CNKI": r["record_label"]="中文文献元数据；年份/收录状态待核"
    elif r.get("peer_review_status")=="conference": r["record_label"]="会议论文候选；须核对正式长文/会议目录"
    elif r.get("peer_review_status")=="journal": r["record_label"]="期刊论文候选；以期刊官方记录核验"
    elif r.get("doi"): r["record_label"]="成果元数据；发表类型待核"
    else: r["record_label"]="元数据待核"
    if r.get("relevance_level")=="weak": r["record_label"]+="；主题相关性弱，暂不进入优先阅读"
    if r.get("pdf_path"): r["access_label"]="已下载开放获取PDF"
    elif src=="CNKI": r["access_label"]="可能需学校机构授权"
    elif r.get("is_oa") and r.get("pdf_url"): r["access_label"]="开放获取PDF候选"
    else: r["access_label"]="仅元数据/需核对全文权限"
rows.sort(key=lambda x:x.get("priority_score",0),reverse=True)
relevant=[r for r in rows if r.get("relevance_level")!="weak"]
summary["relevant_candidate_count"]=len(relevant)
summary["weak_relevance_candidate_count"]=len(rows)-len(relevant)
summary["candidate_count"]=len(rows)
m.save_json(run/"papers.json",rows);m.save_json(run/"run_summary.json",summary)
fields=["priority_score","relevance_level","domain_name","title","authors","year","publication_date","venue","venue_tier","doi","citations","source","sources","peer_review_status","record_label","access_label","is_oa","pdf_url","pdf_path","download_status","topic_hits","method_hits","project_matches","matched_queries","url"]
csvrows=[]
for r in rows:
    x=dict(r)
    for k in ["authors","sources","topic_hits","method_hits","project_matches","matched_queries"]:
        if isinstance(x.get(k),list): x[k]="; ".join(map(str,x[k]))
    csvrows.append(x)
m.write_csv(run/"papers.csv",csvrows,fields)
queue=[]
for r in relevant[:50]:
    queue.append({"priority_score":r.get("priority_score"),"relevance_level":r.get("relevance_level"),
        "domain":r.get("domain_name"),"title":r.get("title"),"venue":r.get("venue"),
        "venue_tier":r.get("venue_tier"),"doi":r.get("doi"),"methods":r.get("method_hits"),
        "projects":r.get("project_matches"),"questions":r.get("analysis_questions"),
        "transfer_hypotheses":r.get("transfer_hypotheses"),"novelty_warning":r.get("novelty_warning")})
m.write_csv(run/"analysis_queue.csv",queue,["priority_score","relevance_level","domain","title","venue","venue_tier","doi","methods","projects","questions","transfer_hypotheses","novelty_warning"])
lines=["# Skills-MCP 科研情报日报 — 2026-11-06","",
    "- 检索窗口：2026-10-08 至 2026-11-06",
    f"- 去重后候选：{len(rows)} 篇；主题相关/跨领域候选：{len(relevant)} 篇；弱相关候选：{len(rows)-len(relevant)} 篇",
    f"- 新下载开放获取 PDF：{summary.get('new_oa_pdfs_downloaded',0)} 篇",
    f"- PDF→Markdown：{summary.get('converter_status')}",
    "- 阅读优先级分数不代表论文质量、期刊分区或核心身份。","",
    "## 来源统计",""]
for k,v in summary.get("source_stats",{}).items(): lines.append(f"- {k}: {v}")
lines += ["","## 高优先级论文（已排除弱相关项）",""]
for i,r in enumerate(relevant[:20],1):
    authors=", ".join(r.get("authors") or [])[:160]
    lines += [f"### {i}. {r.get('title','')}",
        f"- 领域：{r.get('domain_name','')}；相关性：{r.get('relevance_level')}；优先级分：{r.get('priority_score')}；年份：{r.get('year') or '待核'}",
        f"- 来源/期刊：{', '.join(r.get('sources') or [r.get('source','')])} / {r.get('venue') or '待核'}（{r.get('venue_tier','unverified')}）",
        f"- 作者：{authors or '待核'}",f"- DOI：{r.get('doi') or '无'}",
        f"- 获取状态：{r.get('download_status') or r.get('access_label')}",
        f"- 关联项目：{', '.join(r.get('project_matches') or [])}",
        f"- 方法线索：{', '.join(r.get('method_hits') or []) or '需阅读全文确认'}"]
    if r.get("abstract"): lines.append(f"- 摘要：{r['abstract'][:850].strip()}")
    if r.get("pdf_path"): lines.append(f"- 本地 PDF：{r['pdf_path']}")
    lines.append("")
lines += ["## 创新点审查清单","",
    "这些是待审查的跨领域线索，不是自动确认的创新点：",
    "1. 对照项目已有方法，判断是否有新机制、新数据或新验证，而不是只替换模型名称。",
    "2. 核查数据划分是否按论文/试件/工程分组，排除数据泄漏。",
    "3. 寻找可量化的工程收益、物理一致性和可复现证据。",
    "4. 对预印本、会议论文、期刊论文分别标注，避免混为一谈。","",
    "## 文件","",
    f"- 论文清单：{run/'papers.csv'}",f"- 结构化数据：{run/'papers.json'}",
    f"- 创新分析队列：{run/'analysis_queue.csv'}",
    f"- PDF 库：{base/'output'/'library'/'pdfs'}",
    f"- Markdown 库：{base/'output'/'library'/'markdown'}",
    f"- 图表候选页：{base/'output'/'library'/'figure_pages'}"]
(run/"daily_digest.md").write_text("\n".join(lines),encoding="utf-8")
print("REPROCESSED",json.dumps({"total":len(rows),"relevant":len(relevant),"weak":len(rows)-len(relevant),"queue":len(queue),"source_stats":summary.get("source_stats")},ensure_ascii=True))

#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Daily Global + Chinese Research Intelligence pipeline for Skills-MCP.

Reuses CCC literature fetchers and the CCC PDF converter. No paywall bypass.
"""
from __future__ import annotations
import argparse, csv, datetime as dt, hashlib, importlib.util, json, math, re, subprocess, time, urllib.parse, urllib.request, xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "research_intelligence"
CFG = BASE / "config"
OUT = BASE / "output"
STATE = BASE / "state"
LOGS = BASE / "logs"
CCC_ENV_PY = ROOT / "python" / "envs" / "ccc-docling" / "Scripts" / "python.exe"
CNKI_EXE = ROOT / "python" / "envs" / "ccc-docling" / "Scripts" / "cnki-mcp.exe"
CONVERTER = ROOT / "skills" / "ccc-paper-converter" / "ccc_converter_tool.py"
CCC_LITERATURE = ROOT / "skills" / "ccc-literature-scout" / "ccc_literature_tool.py"
USER_AGENT = "SkillsMCP-ResearchIntelligence/1.0 (academic literature discovery)"
ATOM = "{http://www.w3.org/2005/Atom}"

def now_local():
    try:
        from zoneinfo import ZoneInfo
        return dt.datetime.now(ZoneInfo("Asia/Singapore"))
    except Exception:
        return dt.datetime.now().astimezone()

def load_json(path, default=None):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception:
        return default if default is not None else {}

def save_json(path, obj):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")

def log(msg, log_path=None):
    line = f"[{now_local().isoformat(timespec='seconds')}] {msg}"
    print(line, flush=True)
    if log_path:
        Path(log_path).parent.mkdir(parents=True, exist_ok=True)
        with open(log_path, "a", encoding="utf-8") as f: f.write(line + "\n")

def norm_title(s):
    return re.sub(r"[^a-z0-9\u4e00-\u9fff]+", "", (s or "").lower())

def norm_doi(s):
    s = (s or "").strip().lower()
    return re.sub(r"^https?://(dx\.)?doi\.org/", "", s)

def record_key(record):
    doi=norm_doi(record.get("doi"))
    if doi: return "doi:"+doi
    title=norm_title(record.get("title"))
    return "title:"+title if title else ""

def abstract_from_index(inv):
    if not isinstance(inv, dict): return ""
    words = {}
    for word, positions in inv.items():
        for p in positions or []: words[p] = word
    return " ".join(words[k] for k in sorted(words))

def http_json(url, timeout=30, attempts=3):
    last = None
    for i in range(attempts):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except Exception as e:
            last = e
            time.sleep(1.0 + i)
    raise last

def classify_venue(venue, work_type="", source=""):
    v=(venue or "").lower()
    t=(work_type or "").lower()
    if source=="CNKI": return "Chinese journal metadata; year not verified"
    if any(x in v for x in ["arxiv","biorxiv","medrxiv","research square","zenodo","ssrn","osf","preprint"]) or t=="preprint":
        return "preprint"
    if any(x in v for x in ["proceedings","conference","symposium","workshop","colloquium"]):
        return "conference"
    if venue: return "journal"
    return "unknown"

def openalex_search(query, start_date, end_date, limit=15):
    params = {
        "search": query,
        "filter": f"from_publication_date:{start_date},to_publication_date:{end_date}",
        "per-page": str(limit),
        "sort": "publication_date:desc",
        "select": "id,doi,title,publication_date,publication_year,authorships,primary_location,best_oa_location,locations,open_access,cited_by_count,abstract_inverted_index,type"
    }
    url = "https://api.openalex.org/works?" + urllib.parse.urlencode(params)
    data = http_json(url)
    records = []
    for w in data.get("results", []):
        title = w.get("title") or ""
        if not title: continue
        authors = []
        for a in w.get("authorships", []):
            name = (a.get("author") or {}).get("display_name")
            if name: authors.append(name)
        primary = w.get("primary_location") or {}
        source = primary.get("source") or {}
        best = w.get("best_oa_location") or {}
        oa = w.get("open_access") or {}
        pdf_url = best.get("pdf_url") or primary.get("pdf_url")
        if not pdf_url:
            for loc in w.get("locations") or []:
                if loc.get("pdf_url"):
                    pdf_url = loc["pdf_url"]; break
        venue = source.get("display_name") or ""
        typ = w.get("type") or ""
        status = classify_venue(venue, typ, "OpenAlex")
        records.append({
            "title":title,"authors":authors,"year":w.get("publication_year"),
            "publication_date":w.get("publication_date"),"venue":venue,
            "doi":norm_doi(w.get("doi") or ""),"abstract":abstract_from_index(w.get("abstract_inverted_index")),
            "url":primary.get("landing_page_url") or w.get("doi") or "",
            "citations":int(w.get("cited_by_count") or 0),"source":"OpenAlex",
            "openalex_id":w.get("id") or "","is_oa":bool(oa.get("is_oa")),
            "oa_status":oa.get("oa_status") or "","pdf_url":pdf_url or "",
            "peer_review_status":status,"work_type":typ,"matched_queries":[query]
        })
    return records

def arxiv_search(query, limit=12):
    params = {"search_query":query,"start":"0","max_results":str(limit),"sortBy":"lastUpdatedDate","sortOrder":"descending"}
    url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent":USER_AGENT})
    with urllib.request.urlopen(req, timeout=30) as resp: raw = resp.read()
    root = ET.fromstring(raw)
    records = []
    for e in root.findall(f"{ATOM}entry"):
        title = re.sub(r"\s+"," ",e.findtext(f"{ATOM}title",default="")).strip()
        if not title: continue
        ident = e.findtext(f"{ATOM}id",default="")
        arxiv_id = ident.rsplit("/",1)[-1]
        authors = [x.findtext(f"{ATOM}name",default="") for x in e.findall(f"{ATOM}author")]
        published = e.findtext(f"{ATOM}published",default="")[:10]
        updated = e.findtext(f"{ATOM}updated",default="")[:10]
        summary = re.sub(r"\s+"," ",e.findtext(f"{ATOM}summary",default="")).strip()
        doi = ""
        for link in e.findall(f"{ATOM}link"):
            if link.attrib.get("title") == "doi": doi = norm_doi(link.attrib.get("href",""))
        records.append({
            "title":title,"authors":authors,"year":int(published[:4]) if published[:4].isdigit() else None,
            "publication_date":published,"updated_date":updated,"venue":"arXiv","doi":doi,
            "abstract":summary,"url":ident,"citations":0,"source":"arXiv","arxiv_id":arxiv_id,
            "is_oa":True,"oa_status":"preprint","pdf_url":f"https://arxiv.org/pdf/{arxiv_id}.pdf",
            "peer_review_status":"preprint","work_type":"preprint",
            "matched_queries":[query]
        })
    return records

def load_ccc_module():
    spec = importlib.util.spec_from_file_location("ccc_literature_scout", CCC_LITERATURE)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

def ccc_wos_search(mod, query, limit=40):
    # Reuse CCC's existing WoS implementation and local credential handling.
    found = mod.WoSClarivateFetcher.search(query, limit=limit)
    out = []
    for p in found:
        d = p.to_dict()
        try: y = int(str(d.get("year") or "")[:4])
        except Exception: y = None
        out.append({
            "title":d.get("title",""),"authors":d.get("authors") or [],"year":y,
            "publication_date":f"{y}-01-01" if y else "","venue":d.get("journal",""),
            "doi":norm_doi(d.get("doi") or ""),"abstract":d.get("abstract") or "",
            "url":d.get("url") or "","citations":int(d.get("citations") or 0),
            "source":"Web of Science (CCC)","is_oa":False,"oa_status":"","pdf_url":"",
            "peer_review_status":classify_venue(d.get("journal",""), "wos_record", "WoS"),"work_type":"wos_record","matched_queries":[query]
        })
    return out

def ccc_crossref_search(mod, query, limit=12):
    found = mod.CrossrefFetcher.search(query, limit=limit)
    out = []
    for p in found:
        d = p.to_dict()
        try: y = int(str(d.get("year") or "")[:4])
        except Exception: y = None
        out.append({
            "title":d.get("title",""),"authors":d.get("authors") or [],"year":y,
            "publication_date":f"{y}-01-01" if y else "","venue":d.get("journal",""),
            "doi":norm_doi(d.get("doi") or ""),"abstract":d.get("abstract") or "",
            "url":d.get("url") or "","citations":int(d.get("citations") or 0),
            "source":"Crossref (CCC)","is_oa":False,"oa_status":"","pdf_url":"",
            "peer_review_status":classify_venue(d.get("journal",""), "crossref_record", "Crossref"),"work_type":"crossref_record","matched_queries":[query]
        })
    return out

def cnki_search(query, limit=6, year_from=2021, year_to=2026):
    if not CNKI_EXE.exists(): return [], "cnki_executable_missing"
    args = [str(CNKI_EXE),"tool","search",query,"--profile","gdut","--output","json",
            "--limit",str(limit),"--year-from",str(year_from),"--year-to",str(year_to)]
    try:
        proc = subprocess.run(args,capture_output=True,timeout=90)
        raw = proc.stdout.decode("gbk",errors="strict")
        data = json.loads(raw)
        if isinstance(data,dict): data = data.get("results") or data.get("items") or []
        records = []
        for d in data if isinstance(data,list) else []:
            title = d.get("title") or ""
            if not title: continue
            records.append({
                "title":title,"authors":d.get("authors") or [],"year":None,"publication_date":"",
                "cnki_date_field":d.get("date",""),"venue":d.get("journal") or "",
                "doi":norm_doi(d.get("doi") or ""),"abstract":d.get("abstract") or "",
                "url":d.get("url") or "","citations":0,"source":"CNKI","is_oa":False,
                "oa_status":"institutional_access_maybe","pdf_url":"",
                "peer_review_status":"Chinese journal metadata; year not verified",
                "work_type":"cnki_metadata","matched_queries":[query]
            })
        return records,""
    except Exception as e:
        return [],f"cnki_search_failed:{type(e).__name__}:{str(e)[:160]}"

def merge_records(records):
    merged = {}
    for r in records:
        doi = norm_doi(r.get("doi"))
        key = "doi:"+doi if doi else "title:"+norm_title(r.get("title"))
        if key == "title:": continue
        if key not in merged:
            x = dict(r); x["sources"]=[r.get("source","")]; x["matched_queries"]=list(r.get("matched_queries") or [])
            merged[key]=x
        else:
            x=merged[key]
            x["sources"]=sorted(set((x.get("sources") or [])+[r.get("source","")]))
            x["matched_queries"]=sorted(set((x.get("matched_queries") or [])+(r.get("matched_queries") or [])))
            for field in ["abstract","doi","venue","url","pdf_url","year","publication_date"]:
                if not x.get(field) and r.get(field): x[field]=r[field]
            x["citations"]=max(int(x.get("citations") or 0),int(r.get("citations") or 0))
            x["is_oa"]=bool(x.get("is_oa") or r.get("is_oa"))
            if r.get("pdf_url") and not x.get("pdf_url"): x["pdf_url"]=r["pdf_url"]
            if x.get("peer_review_status") in ("unknown","journal_or_proceedings") and r.get("peer_review_status")=="preprint":
                x["peer_review_status"]="preprint"
    return list(merged.values())

def venue_lookup(journals, conferences):
    jm={}
    for x in journals.get("international",[]): jm[x["name"].strip().lower()]=x.get("tracking_tier","S3")
    for x in journals.get("verified_cscd_core",[]): jm[x["name"].strip().lower()]="CSCD-Core"
    for x in journals.get("verified_cscd_extension",[]): jm[x["name"].strip().lower()]="CSCD-Extended"
    for x in journals.get("chinese_candidates",[]): jm[x["name"].strip().lower()]="CN-CANDIDATE"
    cm={}
    for x in conferences.get("venues",[]):
        cm[(x.get("name") or x.get("acronym") or "").strip().lower()]=x.get("ccf_category","CCF-VERIFY")
        if x.get("acronym"): cm[x["acronym"].strip().lower()]=x.get("ccf_category","CCF-VERIFY")
    return jm,cm

def score_one(r,domain,journal_map,conf_map):
    text=((r.get("title") or "")+" "+(r.get("abstract") or "")+" "+(r.get("venue") or "")).lower()
    keywords=[x for x in domain.get("keywords",[]) if len(x.strip())>=2]
    methods=[x for x in domain.get("method_signals",[]) if len(x.strip())>=2]
    topic_hits=[x for x in keywords if x.lower() in text]
    method_hits=[x for x in methods if x.lower() in text]
    topic=min(35.0,len(topic_hits)*5.0)
    method=min(20.0,len(method_hits)*4.0)
    venue=(r.get("venue") or "").strip().lower()
    tier=journal_map.get(venue) or conf_map.get(venue) or ""
    venue_score={"S0":15,"S1":13,"S2":10,"S3":5,"CSCD-Core":12,"CSCD-Extended":8,"CN-CANDIDATE":5,"CCF-A":15,"CCF-B":12,"CCF-C":8}.get(tier,5 if venue else 0)
    citations=int(r.get("citations") or 0)
    network=min(10.0,math.log10(citations+1)*3.0)
    try: year=int(r.get("year"))
    except Exception: year=None
    recency=10 if year and year>=2026 else 8 if year==2025 else 6 if year==2024 else 4 if year==2023 else 2 if year==2022 else 1 if year else 0
    applied=10.0 if any(x in text for x in ["field test","engineering application","real-world","case study","experimental validation","engineering project","现场","工程应用","实测"]) else 5.0
    archival=10.0 if r.get("doi") and r.get("peer_review_status")!="preprint" else 6.0 if r.get("doi") else 3.0
    if len(topic_hits)>=2 or (len(topic_hits)>=1 and len(method_hits)>=1):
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
    r["priority_score"]=round(max(0,total),2)
    r["project_matches"]=domain.get("projects",[]); r["analysis_questions"]=domain.get("target_questions",[])
    return r

def openalex_oa_lookup(doi):
    if not doi: return {}
    url="https://api.openalex.org/works/"+urllib.parse.quote("https://doi.org/"+doi,safe=":/")
    try:
        w=http_json(url,timeout=18,attempts=2)
        best=w.get("best_oa_location") or {}; primary=w.get("primary_location") or {}
        pdf=best.get("pdf_url") or primary.get("pdf_url")
        if not pdf:
            for loc in w.get("locations") or []:
                if loc.get("pdf_url"): pdf=loc["pdf_url"]; break
        oa=w.get("open_access") or {}
        return {"pdf_url":pdf or "","is_oa":bool(oa.get("is_oa")),"oa_status":oa.get("oa_status") or ""}
    except Exception: return {}

def safe_slug(s,maxlen=100):
    s=re.sub(r"[^\w.-]+","_",s or "",flags=re.UNICODE).strip("._")
    return (s or "paper")[:maxlen]

def download_pdf(record,pdf_dir,log_path):
    if record.get("peer_review_status")=="preprint" and record.get("arxiv_id"):
        record["pdf_url"]=f"https://arxiv.org/pdf/{record['arxiv_id']}.pdf"; record["is_oa"]=True
    if not record.get("pdf_url") and record.get("doi"):
        oa=openalex_oa_lookup(record["doi"])
        if oa:
            record["pdf_url"]=oa.get("pdf_url") or ""
            record["is_oa"]=bool(record.get("is_oa") or oa.get("is_oa"))
            record["oa_status"]=oa.get("oa_status") or record.get("oa_status") or ""
    if not record.get("is_oa") or not record.get("pdf_url"):
        record["download_status"]="metadata_only_or_institutional_access_required"; return False
    key=safe_slug(record.get("doi") or record.get("arxiv_id") or record.get("title"))
    dest=Path(pdf_dir)/(key+".pdf")
    if dest.exists() and dest.stat().st_size>2048:
        record["pdf_path"]=str(dest); record["download_status"]="already_downloaded"; return True
    try:
        req=urllib.request.Request(record["pdf_url"],headers={"User-Agent":USER_AGENT,"Accept":"application/pdf,*/*"})
        with urllib.request.urlopen(req,timeout=60) as resp: blob=resp.read()
        if not blob.startswith(b"%PDF") or len(blob)<2048:
            record["download_status"]="not_a_valid_pdf_or_blocked"; return False
        dest.write_bytes(blob); record["pdf_path"]=str(dest); record["download_status"]="downloaded_open_access"
        log(f"PDF downloaded: {record.get('title','')[:100]} ({len(blob)} bytes)",log_path)
        return True
    except Exception as e:
        record["download_status"]=f"download_failed:{type(e).__name__}:{str(e)[:100]}"; return False

def convert_pdfs(pdf_dir,md_dir,log_path):
    if not list(Path(pdf_dir).glob("*.pdf")): return "no_pdfs"
    cmd=[str(CCC_ENV_PY),str(CONVERTER),"convert","-i",str(pdf_dir),"-o",str(md_dir),"--engine","auto"]
    try:
        p=subprocess.run(cmd,capture_output=True,text=True,encoding="utf-8",errors="replace",timeout=3600)
        log("PDF-to-Markdown converter exit="+str(p.returncode),log_path)
        if p.stdout: log(p.stdout[-4000:],log_path)
        if p.stderr: log("converter_stderr: "+p.stderr[-1500:],log_path)
        return "converted" if p.returncode==0 else f"converter_failed:{p.returncode}"
    except Exception as e: return f"converter_error:{type(e).__name__}:{str(e)[:150]}"

def render_figure_candidate_pages(record,fig_root,log_path,max_pages=12):
    pdf_path=record.get("pdf_path")
    if not pdf_path or not Path(pdf_path).exists(): return []
    try: import fitz
    except Exception: return []
    out=Path(fig_root)/safe_slug(record.get("doi") or record.get("title")); out.mkdir(parents=True,exist_ok=True)
    doc=fitz.open(pdf_path); ranked=[]
    for i,page in enumerate(doc):
        txt=page.get_text("text") or ""
        caps=len(re.findall(r"\b(?:Fig(?:ure)?\.?\s*\d+|Table\s*\d+)\b|图\s*\d+",txt,re.I))
        terms=len(re.findall(r"\b(?:stress.?strain|load.?displacement|curve|microstructure|framework|architecture|schematic|workflow|model)\b|应力应变|曲线|流程图|示意图",txt,re.I))
        if caps or terms>=2: ranked.append((caps*5+terms,i,txt[:1200]))
    ranked.sort(reverse=True); saved=[]
    for rank,page_no,excerpt in ranked[:max_pages]:
        pix=doc[page_no].get_pixmap(matrix=fitz.Matrix(1.5,1.5),alpha=False)
        target=out/f"page_{page_no+1:03d}.png"; pix.save(target)
        saved.append({"page":page_no+1,"score":rank,"image":str(target),"text_excerpt":excerpt})
    doc.close()
    if saved: log(f"Rendered {len(saved)} figure-candidate pages: {record.get('title','')[:80]}",log_path)
    return saved

def write_csv(path,rows,fields):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    with open(path,"w",newline="",encoding="utf-8-sig") as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction="ignore"); w.writeheader()
        for r in rows: w.writerow(r)

def main():
    ap=argparse.ArgumentParser(description="Skills-MCP Global + Chinese Research Intelligence")
    ap.add_argument("--lookback-days",type=int,default=30)
    ap.add_argument("--max-per-query",type=int,default=12)
    ap.add_argument("--max-downloads",type=int,default=5)
    ap.add_argument("--skip-cnki",action="store_true")
    ap.add_argument("--skip-wos",action="store_true")
    ap.add_argument("--skip-arxiv",action="store_true")
    ap.add_argument("--skip-download",action="store_true")
    ap.add_argument("--domain",action="append",default=[])
    ap.add_argument("--date",default="")
    args=ap.parse_args()

    today=now_local().date(); end_date=dt.date.fromisoformat(args.date) if args.date else today
    start_date=end_date-dt.timedelta(days=max(1,args.lookback_days)-1)
    run_dir=OUT/end_date.isoformat(); run_dir.mkdir(parents=True,exist_ok=True)
    pdf_dir=OUT/"library"/"pdfs"; md_dir=OUT/"library"/"markdown"; fig_dir=OUT/"library"/"figure_pages"
    for d in [STATE,LOGS,pdf_dir,md_dir,fig_dir]: d.mkdir(parents=True,exist_ok=True)
    log_path=LOGS/f"{end_date.isoformat()}.log"
    topics=load_json(CFG/"topics.json",{}).get("domains",[])
    journals=load_json(CFG/"journals.json",{}); conferences=load_json(CFG/"conferences.json",{})
    pipe=load_json(CFG/"pipeline.json",{})
    if args.domain: topics=[d for d in topics if d.get("id") in args.domain]
    if not topics: raise SystemExit("No topic domains configured.")
    log(f"RUN start={start_date} end={end_date} domains={len(topics)} max_per_query={args.max_per_query}",log_path)

    try: ccc=load_ccc_module(); log("CCC literature fetchers loaded",log_path)
    except Exception as e: ccc=None; log(f"CCC fetcher import failed: {e}",log_path)
    all_records=[]; source_stats={"OpenAlex":0,"Web of Science (CCC)":0,"Crossref (CCC)":0,"arXiv":0,"CNKI":0}; cnki_errors=[]
    for domain in topics:
        log(f"DOMAIN {domain['id']} - {domain['name']}",log_path)
        queries=domain.get("openalex_queries") or []
        for q in queries[:3]:
            try:
                found=openalex_search(q,start_date.isoformat(),end_date.isoformat(),args.max_per_query)
                for r in found: r["domain_id"]=domain["id"]; r["domain_name"]=domain["name"]
                all_records.extend(found); source_stats["OpenAlex"]+=len(found)
                log(f"OpenAlex '{q}' -> {len(found)}",log_path)
            except Exception as e: log(f"OpenAlex error '{q}': {type(e).__name__}:{str(e)[:120]}",log_path)
            if ccc:
                try:
                    x=ccc_crossref_search(ccc,q,min(8,args.max_per_query))
                    x=[p for p in x if p.get("year") and int(p["year"])>=end_date.year-2]
                    for r in x: r["domain_id"]=domain["id"]; r["domain_name"]=domain["name"]
                    all_records.extend(x); source_stats["Crossref (CCC)"]+=len(x)
                except Exception as e: log(f"Crossref error '{q}': {str(e)[:120]}",log_path)
        if ccc and not args.skip_wos and pipe.get("wos",{}).get("enabled",False):
            q=(queries[0] if queries else domain["name"]).replace('"',"")
            try:
                x=ccc_wos_search(ccc,q,limit=40)
                x=[p for p in x if p.get("year") and int(p["year"])>=end_date.year-2]
                for r in x: r["domain_id"]=domain["id"]; r["domain_name"]=domain["name"]
                all_records.extend(x); source_stats["Web of Science (CCC)"]+=len(x)
                log(f"WoS '{q}' -> {len(x)} recent records from 40 fetched",log_path)
            except Exception as e: log(f"WoS error '{q}': {type(e).__name__}:{str(e)[:120]}",log_path)
        if not args.skip_arxiv:
            for q in (domain.get("arxiv_queries") or [])[:1]:
                try:
                    x=arxiv_search(q,min(args.max_per_query,12))
                    for r in x: r["domain_id"]=domain["id"]; r["domain_name"]=domain["name"]
                    all_records.extend(x); source_stats["arXiv"]+=len(x)
                    log(f"arXiv '{q}' -> {len(x)}",log_path)
                except Exception as e: log(f"arXiv error '{q}': {type(e).__name__}:{str(e)[:120]}",log_path)
        if not args.skip_cnki:
            for q in (domain.get("cnki_queries") or [])[:2]:
                x,err=cnki_search(q,limit=5,year_from=max(2021,end_date.year-5),year_to=end_date.year)
                for r in x: r["domain_id"]=domain["id"]; r["domain_name"]=domain["name"]
                all_records.extend(x); source_stats["CNKI"]+=len(x)
                if err: cnki_errors.append({"domain":domain["id"],"query":q,"error":err})
                log(f"CNKI '{q}' -> {len(x)}"+(f" [{err}]" if err else ""),log_path)

    merged=merge_records(all_records); jm,cm=venue_lookup(journals,conferences)
    domain_by_id={d["id"]:d for d in topics}
    for r in merged:
        d=domain_by_id.get(r.get("domain_id")) or topics[0]
        score_one(r,d,jm,cm)
        if r.get("peer_review_status")=="preprint": r["record_label"]="预印本/待同行评审"
        elif r.get("source")=="CNKI": r["record_label"]="中文文献元数据；年份/收录状态待核"
        elif r.get("peer_review_status")=="conference": r["record_label"]="会议论文候选；须核对正式长文/会议目录"
        elif r.get("peer_review_status")=="journal": r["record_label"]="期刊论文候选；以期刊官方记录核验"
        elif r.get("doi"): r["record_label"]="成果元数据；发表类型待核"
        else: r["record_label"]="元数据待核"
        if r.get("relevance_level")=="weak": r["record_label"] += "；主题相关性弱，暂不进入优先阅读"
        if r.get("is_oa") and r.get("pdf_url"): r["access_label"]="开放获取PDF候选"
        elif r.get("source")=="CNKI": r["access_label"]="可能需学校机构授权"
        else: r["access_label"]="仅元数据/需核对全文权限"
    merged.sort(key=lambda x:x.get("priority_score",0),reverse=True)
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

    downloaded=0
    if not args.skip_download:
        for r in relevant:
            if downloaded>=args.max_downloads: break
            if r.get("source")=="CNKI": continue
            ok=download_pdf(r,pdf_dir,log_path)
            if ok and r.get("download_status")=="downloaded_open_access": downloaded+=1
        convert_status=convert_pdfs(pdf_dir,md_dir,log_path)
        for r in relevant:
            if r.get("pdf_path"): r["figure_candidate_pages"]=render_figure_candidate_pages(r,fig_dir,log_path)
    else: convert_status="skipped_by_flag"

    transfers=load_json(CFG/"topics.json",{}).get("cross_domain_transfer",[])
    for r in merged:
        r["transfer_hypotheses"]=transfers[:4]
        r["novelty_warning"]="自动匹配仅用于发现线索；创新性须结合原文、项目已有方法和对照文献人工核验。"

    save_json(run_dir/"papers.json",new_records)
    save_json(run_dir/"run_summary.json",{
        "run_date":end_date.isoformat(),"window_start":start_date.isoformat(),"window_end":end_date.isoformat(),
        "candidate_count":len(merged),"new_candidate_count":len(new_records),"repeated_candidate_count":len(merged)-len(new_records),"relevant_candidate_count":len(relevant),"weak_relevance_candidate_count":len(new_records)-len(relevant),"master_total":len(master),"source_stats":source_stats,"new_oa_pdfs_downloaded":downloaded,
        "converter_status":convert_status,"cnki_errors":cnki_errors,
        "ranking_note":"Priority score is a retrieval triage score, not a journal ranking or paper-quality verdict.",
        "classification_note":"CSCD/Peking Core/CCF labels are only asserted when matched to the current source registry."
    })
    fields=["priority_score","relevance_level","domain_name","title","authors","year","publication_date","venue","venue_tier","doi","citations","source","sources","peer_review_status","record_label","access_label","is_oa","pdf_url","pdf_path","download_status","topic_hits","method_hits","project_matches","matched_queries","url","first_seen","last_seen"]
    rows=[]
    for r in new_records:
        x=dict(r)
        for k in ["authors","sources","topic_hits","method_hits","project_matches","matched_queries"]:
            if isinstance(x.get(k),list): x[k]="; ".join(map(str,x[k]))
        rows.append(x)
    write_csv(run_dir/"papers.csv",rows,fields)
    queue=[]
    for r in relevant[:50]:
        queue.append({"priority_score":r.get("priority_score"),"relevance_level":r.get("relevance_level"),"domain":r.get("domain_name"),"title":r.get("title"),
            "venue":r.get("venue"),"venue_tier":r.get("venue_tier"),"doi":r.get("doi"),
            "methods":r.get("method_hits"),"projects":r.get("project_matches"),
            "questions":r.get("analysis_questions"),"transfer_hypotheses":r.get("transfer_hypotheses"),
            "novelty_warning":r.get("novelty_warning")})
    write_csv(run_dir/"analysis_queue.csv",queue,["priority_score","relevance_level","domain","title","venue","venue_tier","doi","methods","projects","questions","transfer_hypotheses","novelty_warning"])

    lines=[f"# Skills-MCP 科研情报日报 — {end_date.isoformat()}","",
        f"- 检索窗口：{start_date.isoformat()} 至 {end_date.isoformat()}",
        f"- 新发现候选：{len(new_records)} 篇；历史重复：{len(merged)-len(new_records)} 篇",f"- 新下载开放获取 PDF：{downloaded} 篇",
        f"- PDF→Markdown：{convert_status}",
        "- 排序分数仅用于阅读优先级，不代表论文质量、期刊分区或核心身份。","","## 来源统计",""]
    for k,v in source_stats.items(): lines.append(f"- {k}: {v}")
    if cnki_errors:
        lines += ["","## 中文知网检索异常",""]
        for e in cnki_errors[:10]: lines.append(f"- {e['domain']} / {e['query']}: {e['error']}")
    lines += ["","## 高优先级论文",""]
    for i,r in enumerate(relevant[:20],1):
        authors=", ".join(r.get("authors") or [])[:180]
        lines += [f"### {i}. {r.get('title','')}",
            f"- 领域：{r.get('domain_name','')}；优先级分：{r.get('priority_score')}；年份：{r.get('year') or '待核'}",
            f"- 来源/期刊：{', '.join(r.get('sources') or [r.get('source','')])} / {r.get('venue') or '待核'}（{r.get('venue_tier','unverified')}）",
            f"- 作者：{authors or '待核'}",f"- DOI：{r.get('doi') or '无'}",
            f"- 获取状态：{r.get('download_status') or r.get('access_label')}",
            f"- 可能关联项目：{', '.join(r.get('project_matches') or [])}",
            f"- 方法线索：{', '.join(r.get('method_hits') or []) or '需阅读全文确认'}"]
        if r.get("abstract"): lines.append(f"- 摘要：{r['abstract'][:1000].strip()}")
        if r.get("pdf_path"): lines.append(f"- 本地 PDF：{r['pdf_path']}")
        lines.append("")
    lines += ["## 创新点分析待办","",
        "以下是基于标题、摘要、关键词和方法词的候选线索，不自动宣称创新性。阅读全文后检查：",
        "1. 相对项目已有方法，是否存在真正的新机制、新数据或新验证，而非只替换模型名称；",
        "2. 是否有跨论文/跨工程场景独立测试，能排除数据泄漏；",
        "3. 是否有可量化的工程收益、物理一致性或可复现证据；",
        "4. 相邻学科的方法能否迁移到本项目，并形成可验证假设。","","## 文件","",
        f"- 论文清单：{run_dir/'papers.csv'}",f"- 结构化数据：{run_dir/'papers.json'}",
        f"- 创新分析队列：{run_dir/'analysis_queue.csv'}",f"- PDF 库：{pdf_dir}",
        f"- Markdown 库：{md_dir}",f"- 图表候选页：{fig_dir}",""]
    (run_dir/"daily_digest.md").write_text("\n".join(lines),encoding="utf-8")
    log(f"RUN complete candidates={len(merged)} new_pdfs={downloaded} converter={convert_status}",log_path)
    print(json.dumps({"run_dir":str(run_dir),"candidates":len(merged),"new_candidates":len(new_records),"relevant_new":len(relevant),"master_total":len(master),"source_stats":source_stats,"downloaded":downloaded,"converter":convert_status},ensure_ascii=True))

if __name__=="__main__":
    main()

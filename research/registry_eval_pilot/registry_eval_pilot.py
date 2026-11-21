from __future__ import annotations
import argparse, json, re, hashlib
from pathlib import Path
from datetime import datetime, timezone
ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent/"outputs"
def frontmatter(text):
    if not text.startswith("---"): return {}
    parts=text.split("---",2)
    if len(parts)<3: return {}
    data={}
    for line in parts[1].splitlines():
        m=re.match(r"^\s*([A-Za-z0-9_-]+)\s*:\s*(.*?)\s*$",line)
        if m: data[m.group(1).lower()]=m.group(2).strip().strip('"\'')
    return data
def build_registry(root=ROOT):
    skills=[]; mcp_servers=[]; sr=root/"skills"; mr=root/"mcp"
    if sr.exists():
        for p in sorted(sr.rglob("SKILL.md")):
            try: txt=p.read_text(encoding="utf-8",errors="replace")
            except OSError: continue
            meta=frontmatter(txt)
            skills.append({"id":p.parent.relative_to(sr).as_posix().replace("/", "::"),"name":meta.get("name",p.parent.name),"description":meta.get("description",""),"tags":[],"entrypoint":p.relative_to(root).as_posix(),"root":p.parent.relative_to(root).as_posix(),"metadata_complete":bool(meta.get("name") and meta.get("description")),"content_sha256":hashlib.sha256(txt.encode("utf-8")).hexdigest()})
    if mr.exists():
        for p in sorted(mr.iterdir()):
            if not p.is_dir(): continue
            excluded={".git","node_modules",".venv","venv","__pycache__","target","dist"}
            files=sorted(x.relative_to(p).as_posix() for x in p.rglob("*") if x.is_file() and not any(part in excluded for part in x.relative_to(p).parts))
            
            readme=next((p/n for n in ("README.md","readme.md") if (p/n).exists()),None)
            mcp_servers.append({"id":p.name,"root":p.relative_to(root).as_posix(),"files":files[:100],"readme":readme.relative_to(root).as_posix() if readme else None,"transport":"unknown","health_check":"not_configured","metadata_status":"inventory_only" if files else "empty_directory"})
    return {"schema_version":"0.1.0","generated_at_utc":datetime.now(timezone.utc).isoformat(),"project_root":str(root),"counts":{"skills":len(skills),"mcp_directories":len(mcp_servers)},"skills":skills,"mcp_servers":mcp_servers,"limitations":["MCP transport and health checks are not inferred from folder names.","Skill tags and dependencies are not guessed; they require explicit metadata.","This registry is an inventory prototype, not an execution or permission system."]}
def main():
    ap=argparse.ArgumentParser(); ap.add_argument("command",choices=["build-registry","benchmark","all"],nargs="?",default="all"); ap.add_argument("--root",type=Path,default=ROOT); args=ap.parse_args()
    OUT.mkdir(parents=True,exist_ok=True); reg=build_registry(args.root.resolve())
    if args.command in ("build-registry","all"):
        target=OUT/"registry.json"; target.write_text(json.dumps(reg,ensure_ascii=False,indent=2),encoding="utf-8")
        complete=sum(s["metadata_complete"] for s in reg["skills"])
        print(f"Registry: {target}"); print(f"Skills: {reg['counts']['skills']}; MCP directories: {reg['counts']['mcp_directories']}"); print(f"Skills with name+description metadata: {complete}/{len(reg['skills'])}")
    if args.command in ("benchmark","all"):
        checks=[("registry_schema_present",lambda r:all(k in r for k in ("schema_version","counts","skills","mcp_servers"))),("skill_paths_relative",lambda r:all(not Path(s["entrypoint"]).is_absolute() for s in r["skills"])),("skill_ids_unique",lambda r:len({s["id"] for s in r["skills"]})==len(r["skills"])),("mcp_paths_relative",lambda r:all(not Path(m["root"]).is_absolute() for m in r["mcp_servers"]))]
        results=[{"id":n,"passed":bool(fn(reg))} for n,fn in checks]; report={"suite":"registry_smoke_v0","scope":"registry integrity checks only; no agent efficacy claims","passed":sum(x["passed"] for x in results),"total":len(results),"results":results,"registry_counts":reg["counts"]}
        target=OUT/"benchmark_report.json"; target.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
        print(f"Benchmark: {report['passed']}/{report['total']} checks passed"); print(f"Report: {target}")
        if report["passed"]!=report["total"]: return 1
    return 0
if __name__=="__main__": raise SystemExit(main())

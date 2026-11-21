from pathlib import Path
p=Path(r"C:\JunzanLi_project\skills_mcp\research_intelligence\scripts\daily_pipeline.py")
for i,line in enumerate(p.read_text(encoding="utf-8").splitlines(),1):
 if 45<=i<=80 or 415<=i<=525: print(i,repr(line))

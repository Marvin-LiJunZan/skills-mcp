#!/usr/bin/env python3
"""Create dependency-free SVG figures from the REAL local audit, no invented metrics."""
import json
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "outputs"
FIG = HERE / "figures"
FIG.mkdir(parents=True, exist_ok=True)
d = json.loads((OUT / "audit.json").read_text(encoding="utf-8"))
BLUE, TEAL, SLATE, TEXT, GRAY = "#486A85", "#6B9C98", "#8796A3", "#263E51", "#64748B"

def svg_open(w,h):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">',
            '<rect width="100%" height="100%" fill="#FFFFFF"/>',
            '<style>text{font-family:"Times New Roman",Times,serif;}</style>']

def label(x,y,text,size=13,color=TEXT,anchor="start",weight="normal"):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" text-anchor="{anchor}" font-weight="{weight}">{escape(str(text))}</text>'

def rect(x,y,w,h,color,rad=0,opacity=1):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rad}" fill="{color}" opacity="{opacity}"/>'

def save(name,items):
    (FIG / name).write_text("\n".join(items+["</svg>"]),encoding="utf-8")

# Fig. A: parsable-source share, with definitions spelled out.
files=d["readable_files"]; unparsed=d["zero_role_files"]; parsed=files-unparsed
s=svg_open(850,290)
s += [label(34,39,"(a) Source archive parser coverage",19,weight="bold"),
      label(34,64,"A recoverable document is not necessarily a complete conversation.",12,GRAY)]
x0=192; y0=112; barw=600; h=38
s += [label(34,136,"Archive files",14,weight="bold"),
      rect(x0,y0,barw*parsed/files,h,BLUE),
      rect(x0+barw*parsed/files,y0,barw*unparsed/files,h,SLATE),
      label(x0+barw*parsed/files/2,137,str(parsed)+" with role headings",13,"#FFFFFF",anchor="middle",weight="bold"),
      label(x0+barw*(parsed+unparsed/2)/files,137,str(unparsed)+" without",13,"#FFFFFF",anchor="middle",weight="bold"),
      label(34,207,"Role-heading coverage: "+str(round(100*parsed/files,1))+"% of files",15),
      label(34,233,"Reader accessed all "+str(files)+" indexed files. Missing role headings are not coded as negative cases.",12,GRAY),
      label(34,256,"Counts measure parser availability, not true human/agent turn completeness.",12,GRAY)]
save("fig_a_corpus_coverage.svg",s)

# Fig. B: candidate class mix: keyword candidates, not human labels.
order=sorted(d["by_category"].items(),key=lambda x:-x[1])
maxv=max(x[1] for x in order)
s=svg_open(850,430)
s += [label(35,37,"(b) Weak correction candidate taxonomy",19,weight="bold"),
      label(35,61,f"n = {d['candidate_events']} keyword candidates | NOT manually confirmed corrections",13,GRAY)]
x0=255;y0=92;maxbar=460;row=43
for i,(k,v) in enumerate(order):
    y=y0+i*row
    s += [label(245,y+17,k.replace("_"," "),13,TEXT,anchor="end"),
          rect(x0,y,round(maxbar*v/maxv,1),24,BLUE if k!="other" else SLATE,2),
          label(x0+maxbar*v/maxv+9,y+17,v,14,TEXT)]
s += [label(35,408,"Bars are counts from a lexical heuristic, not model performance or validated skill quality.",12,GRAY)]
save("fig_b_weak_candidates.svg",s)

# Fig. C: research architecture, distinct implemented vs research-planned stages.
s=svg_open(1020,256)
s += [label(35,36,"(c) Evidence-audited skill induction: research design",19,weight="bold")]
items=[
    (35,"Archived","dialogues","implemented"),
    (234,"Role & candidate","extraction","implemented"),
    (433,"Human labels &","correction chains","planned"),
    (632,"Grounded skill","generation","planned"),
    (831,"Executable","evaluation","planned"),
]
for i,(x,t1,t2,status) in enumerate(items):
    bg="#EAF2F4" if status=="implemented" else "#F5F6F8"
    stroke=TEAL if status=="implemented" else SLATE
    s += [rect(x,78,154,80,bg,8),
          f'<rect x="{x}" y="78" width="154" height="80" rx="8" fill="none" stroke="{stroke}" stroke-width="1.4"/>',
          label(x+77,110,t1,14,TEXT,anchor="middle",weight="bold"),
          label(x+77,130,t2,13,TEXT,anchor="middle"),
          label(x+77,180,status,11,TEAL if status=="implemented" else GRAY,anchor="middle")]
    if i<4:
        xx=x+154
        s += [f'<path d="M{xx+6} 116 H{xx+44} M{xx+36} 109 L{xx+44} 116 L{xx+36} 123" stroke="{SLATE}" stroke-width="1.6" fill="none"/>']
s += [label(35,232,"Planned method components are not claimed as implemented or empirically validated.",12,GRAY)]
save("fig_c_proposed_method.svg",s)
print("Saved 3 SVG figures to",FIG)

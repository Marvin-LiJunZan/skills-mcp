"""Attach a paper and panel identity to CivilChart records and draw their pixel positions."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
from PIL import Image, ImageDraw


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--records", type=Path, required=True)
    p.add_argument("--image", type=Path, required=True)
    p.add_argument("--source", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    args=p.parse_args()
    records=json.loads(args.records.read_text(encoding="utf-8-sig"))
    source=json.loads(args.source.read_text(encoding="utf-8-sig"))
    for field in ("paper_id","figure_id","locator","x_unit","y_unit"):
        if not str(source.get(field) or "").strip():
            p.error(f"Missing {field} in source metadata; use 'unknown' for an unresolved unit")
    digest=hashlib.sha256(args.image.read_bytes()).hexdigest()
    if digest != records["sha256"]:
        p.error("Calibration belongs to a different panel image")
    if not records["records"]:
        p.error("Extractor returned no points")
    with Image.open(args.image) as original:
        overlay=original.convert("RGB")
    draw=ImageDraw.Draw(overlay)
    rows=[]
    for point in records["records"]:
        u,v,x,y=(float(point[k]) for k in ("u","v","x","y"))
        if not all(math.isfinite(t) for t in (u,v,x,y)) or not (0<=u<overlay.width and 0<=v<overlay.height):
            p.error("Non-finite value or pixel outside panel")
        if point.get("box"):
            draw.rectangle(point["box"],outline="#d00080",width=1)
        draw.ellipse((u-2,v-2,u+2,v+2),outline="#006cff",width=1)
        series=str(point.get("series",""))
        combined={**point, **{k:source[k] for k in ("paper_id","figure_id","locator","x_unit","y_unit")},
                  "source_series":source.get("series_labels",{}).get(series,""),
                  "specimen":source.get("specimens",{}).get(series,""),
                  "review":"pending","panel_sha256":digest}
        rows.append(combined)
    args.out.mkdir(exist_ok=True,parents=True)
    with (args.out/"points.csv").open("w",newline="",encoding="utf-8-sig") as f:
        writer=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for row in rows for k in row)))
        writer.writeheader()
        writer.writerows(rows)
    overlay.save(args.out/"overlay.png")
    (args.out/"provenance.json").write_text(json.dumps(
        {"source":source,"image_sha256":digest,"extraction_file":str(args.records.resolve()),
         "extraction_sha256":hashlib.sha256(args.records.read_bytes()).hexdigest(),
         "calibration":records["calibration"],"count":len(rows)},ensure_ascii=False,indent=2),encoding="utf-8")
    print(f"{len(rows)} source-linked candidate records")


if __name__ == "__main__":
    main()

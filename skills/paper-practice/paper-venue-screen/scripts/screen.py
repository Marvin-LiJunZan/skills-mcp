"""Screen papers against explicitly versioned journal-list evidence."""
import argparse
import csv
import os
import tempfile
from collections import defaultdict
from pathlib import Path

FIELDS = ["paper_id", "track", "system", "edition", "value", "source"]
HEADINGS = FIELDS + ["decision", "reason"]
CORE = {"是": True, "收录": True, "yes": True, "否": False, "未收录": False, "no": False}
CAS = {value: level < 3 for level, chars in enumerate("一二三四", 1)
       for value in (str(level), f"{level}区", f"{chars}区")}
JCR = {f"q{level}": level < 3 for level in range(1, 5)}


def classify(rows, args):
    tracks = {r["track"] for r in rows}
    if len(tracks) != 1 or not tracks <= {"foreign", "chinese"}:
        return "待核", "题录类别缺失或冲突"
    if "foreign" in tracks:
        system, edition = args.foreign_system, args.foreign_edition
        levels = CAS if system == "CAS" else JCR
    else:
        system, edition, levels = args.core_system, args.core_edition, CORE
    current = [r for r in rows if r["system"].casefold() == system.casefold()
               and r["edition"] == edition and r["source"]]
    if not current:
        return "待核", f"缺少 {system} {edition} 对应的可回查来源"
    values = [r["value"].casefold() for r in current]
    if any(value not in levels for value in values):
        return "待核", "指定体系的证据含未知等级"
    if len({levels[value] for value in values}) > 1:
        return "待核", "同一版目录证据给出相反筛选结果"
    return ("纳入" if levels[values[0]] else "排除"), f"{system} {edition} 记录为 " + "、".join(dict.fromkeys(values))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""CSV 列: paper_id,track,system,edition,value,source
例如 A,foreign,CAS,2025,2区,目录条目链接
或 B,chinese,PKU,2023,收录,目录页码
track: foreign 或 chinese。CAS 用 1区至4区，JCR 用 Q1 至 Q4；中文目录用 收录/未收录。
同一 paper_id 可有多个证据行。输出保留每行证据，并重复该论文的综合结论。
例: python screen.py evidence.csv screened.csv --foreign-edition 2025 --core-edition 2023""")
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--foreign-system", choices=["CAS", "JCR"], default="CAS")
    parser.add_argument("--core-system", default="PKU", help="中文目录的标识，例如 PKU 或 CSCD")
    parser.add_argument("--foreign-edition", required=True)
    parser.add_argument("--core-edition", required=True)
    args = parser.parse_args()
    if args.input.resolve() == args.output.resolve():
        parser.error("请为结果指定独立的输出文件")
    groups = defaultdict(list)
    with args.input.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if not set(FIELDS).issubset(reader.fieldnames or []):
            parser.error("CSV 缺少必填列: " + ", ".join(FIELDS))
        for row in reader:
            cleaned = {k: (row[k] or "").strip() for k in FIELDS}
            if not cleaned["paper_id"]:
                parser.error(f"第 {reader.line_num} 行缺少 paper_id")
            groups[cleaned["paper_id"]].append(cleaned)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", dir=args.output.parent, delete=False,
                                     newline="", encoding="utf-8-sig") as stream:
        temp = Path(stream.name)
        writer = csv.DictWriter(stream, HEADINGS)
        writer.writeheader()
        for rows in groups.values():
            decision, reason = classify(rows, args)
            writer.writerows(dict(row, decision=decision, reason=reason) for row in rows)
    try:
        os.replace(temp, args.output)
    finally:
        temp.unlink(missing_ok=True)


if __name__ == "__main__":
    main()

"""Count unique papers per year or per evidence-backed method and validation setting."""
import argparse
import csv
import json
import re
from collections import defaultdict
from pathlib import Path


def read_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


def get_id(row):
    key = row.get("paper_id") or row.get("DOI") or row.get("BibKey") or ""
    key = re.sub(r"^(https?://(dx\.)?doi\.org/|doi:\s*)", "", key.strip(), flags=re.I)
    if not key:
        raise ValueError("Missing paper_id, DOI or BibKey")
    return key.lower() if key.startswith("10.") else key


def collection_rows(catalog, collection):
    with catalog.open(encoding="utf-8-sig") as stream:
        for line in stream:
            record = json.loads(line)
            if any(collection in (c["key"], c["path"]) for c in record["collections"]):
                year = re.search(r"\b(?:19|20)\d{2}\b", str(record.get("date") or ""))
                key = record.get("doi") or record["library_route"] + "/" + (record.get("parent_key") or record["attachment_key"])
                yield {"paper_id": key, "year": year[0] if year else ""}


def write_counts(path, labels, counts):
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow([*labels, "papers", "paper_ids"])
        for group, ids in sorted(counts.items()):
            writer.writerow([*group, len(ids), " | ".join(sorted(ids))])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    source = p.add_mutually_exclusive_group(required=True)
    source.add_argument("--papers", type=Path)
    source.add_argument("--catalog", type=Path)
    p.add_argument("--collection", help="Exact collection path or key in the Zotero attachment catalog")
    p.add_argument("--evidence", type=Path, help="Reviewed CSV with paper_id, method, setting, locator")
    p.add_argument("--out", required=True, type=Path)
    args = p.parse_args()
    papers = {}
    if args.catalog and not args.collection:
        p.error("--catalog requires --collection")
    rows = read_rows(args.papers) if args.papers else collection_rows(args.catalog, args.collection)
    for row in rows:
        key = get_id(row)
        year = (row.get("year") or row.get("Year") or "").strip()
        if year and not re.fullmatch(r"\d{4}",year):
            raise ValueError(f"Invalid publication year for {key}: {year}")
        if papers.get(key) and year and papers[key] != year:
            raise ValueError(f"Resolve conflicting publication years for {key}")
        papers[key] = year or papers.get(key,"")
    if not papers:
        p.error("No matching papers; verify the input and collection path")
    years = defaultdict(set)
    for key, year in papers.items():
        years[(year or "unknown",)].add(key)
    settings = defaultdict(set)
    for row in read_rows(args.evidence) if args.evidence else ():
        key = get_id(row)
        if key not in papers or not all((row.get(field) or "").strip() for field in ("locator","method","setting")):
            raise ValueError(f"Evidence row lacks a known paper, locator, method or setting: {key}")
        settings[(papers[key] or "unknown", row["method"].strip(), row["setting"].strip())].add(key)
    args.out.mkdir(exist_ok=True, parents=True)
    write_counts(args.out/"annual.csv", ["year"], years)
    write_counts(args.out/"methods.csv", ["year","method","setting"], settings)
    print(f"{len(papers)} unique papers; {len(set().union(*settings.values()))} with coded evidence")


if __name__ == "__main__":
    main()

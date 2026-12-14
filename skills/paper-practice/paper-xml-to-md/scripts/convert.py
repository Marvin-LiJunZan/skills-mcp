"""Convert local Elsevier article XML or an entitled ScienceDirect DOI."""
import argparse
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "skills/ccc-literature-scout"))
import elsevier_fulltext as els


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    inputs = parser.add_mutually_exclusive_group(required=True)
    inputs.add_argument("--xml", nargs="+", type=Path, help="Local article XML files")
    inputs.add_argument("--doi", nargs="+", help="ScienceDirect article DOIs")
    parser.add_argument("-o", "--output-dir", type=Path, required=True)
    args = parser.parse_args()
    try:
        key = els.api_key()
    except ValueError:
        if args.doi:
            parser.error("DOI retrieval needs ELSEVIER_API_KEY")
        key = None
    failed = False
    for item in args.xml or args.doi:
        try:
            if args.xml:
                root = ET.parse(item).getroot()
                doi = els.plain(root.find("./{*}coredata/{*}doi"))
                if not doi or root.find("{*}originalText") is None:
                    raise ValueError("需要含 coredata 和 originalText 的 Elsevier 全文 XML")
            else:
                doi = item
            doi = els.normalize_doi(doi)
            els.fetch_xml(doi, args.output_dir, key, source=item if args.xml else None)
            print(els.folder_for(args.output_dir, doi) / "article.md")
        except (OSError, ValueError, ET.ParseError) as exc:
            print(f"{item}：{exc}", file=sys.stderr)
            failed = True
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())

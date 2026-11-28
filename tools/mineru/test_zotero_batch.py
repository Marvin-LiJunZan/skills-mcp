"""Corpus integrity tests: duplicate provenance, missing input, rejected outputs."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import zotero_batch as batch


class CorpusTests(unittest.TestCase):
    def test_duplicate_attachments_keep_both_origins_and_missing_is_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            pdf = root / "中文 source.pdf"
            pdf.write_bytes(b"%PDF-1.7\nfixture")
            records = [{"key": "P1", "data": {"itemType": "journalArticle", "title": "Title one", "collections": ["C1"]}},
                       {"key": "P2", "data": {"itemType": "journalArticle", "title": "Title two", "collections": []}}]
            for key, parent, source in [("A1", "P1", pdf), ("A2", "P2", pdf), ("A3", "P1", root / "missing.pdf")]:
                records.append({"key": key, "links": {"enclosure": {"href": source.as_uri()}},
                                "data": {"itemType": "attachment", "contentType": "application/pdf", "parentItem": parent}})
            collections = [{"key": "C1", "data": {"name": "Concrete", "parentCollection": False}}]

            def fake_get(route, **query):
                return ([], {}) if route.endswith("/groups") else ([], {"Last-Modified-Version": "7"})

            with patch.object(batch, "api_get", side_effect=fake_get), patch.object(batch, "all_pages", side_effect=lambda route: (collections if route.endswith("/collections") else records, "7")):
                batch.inventory(root / "corpus", root)
                # Repeated inventory preserves completed work and does not duplicate jobs.
                db = batch.connect(root / "corpus")
                with db:
                    db.execute("UPDATE documents SET status='done',attempts=1")
                db.close()
                batch.inventory(root / "corpus", root)
            status = batch.status(root / "corpus")
            self.assertEqual(status["pdf_attachments"], 3)
            self.assertEqual(status["unique_local_pdfs"], 1)
            self.assertEqual(status["unavailable"], 1)
            self.assertEqual(status["states"], {"done": 1})
            catalog = [json.loads(line) for line in (root / "corpus/catalog.jsonl").read_text(encoding="utf-8").splitlines()]
            self.assertEqual(catalog[0]["sha256"], catalog[1]["sha256"])
            self.assertEqual(catalog[0]["parent_key"], "P1")
            self.assertEqual(catalog[1]["parent_key"], "P2")
            self.assertIsNotNone(catalog[2]["problem"])
            self.assertEqual(pdf.read_bytes(), b"%PDF-1.7\nfixture")

    def test_missing_page_and_missing_figure_are_never_validated(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            (folder / "markdown.md").write_text("# Paper\n\n![Fig](images/a.jpg)", encoding="utf-8")
            (folder / "middle_json.json").write_text("{}")
            (folder / "structured_content.json").write_text(json.dumps({"pages": [{"page_idx": 0, "blocks": [{"type": "image", "image_source": "images/a.jpg"}]}]}))
            with self.assertRaisesRegex(ValueError, "页码不完整"):
                batch.validate_result(folder, 2)
            with self.assertRaisesRegex(ValueError, "图表资源缺失"):
                batch.validate_result(folder, 1)
            (folder / "images").mkdir()
            (folder / "images/a.jpg").write_bytes(b"figure")
            result = batch.validate_result(folder, 1)
            self.assertEqual(result["assets"][0]["page_number"], 1)
            self.assertEqual(result["semantic_accuracy"], "not_manually_reviewed")


if __name__ == "__main__":
    unittest.main()

import json
from pathlib import Path
import tempfile
import unittest
import zipfile

from export_ai_conversations import IncrementalArchive, clean_title, filename, local_time, md_header, text, redact_secrets
from web_archive import chatgpt_messages, export_web_archives


class WebArchiveTests(unittest.TestCase):
    def test_archived_credentials_are_redacted_without_removing_prose(self):
        candidates = ["github_pat_" + "a" * 60, "AIza" + "b" * 35,
                      "eyJ" + "c" * 20 + "." + "d" * 30 + "." + "e" * 30]
        value = "Before " + " ".join(candidates) + " after."
        result = redact_secrets(value)
        self.assertTrue(result.startswith("Before "))
        self.assertTrue(result.endswith(" after."))
        for candidate in candidates:
            self.assertNotIn(candidate, result)

    def test_chatgpt_follows_selected_branch(self):
        document = {
            "current_node": "new",
            "mapping": {
                "user": {"parent": None, "message": {"author": {"role": "user"}, "content": {"parts": ["question"]}}},
                "old": {"parent": "user", "message": {"author": {"role": "assistant"}, "content": {"parts": ["obsolete"]}}},
                "new": {"parent": "user", "message": {"author": {"role": "assistant"}, "content": {"parts": ["selected"]}}},
            },
        }
        self.assertEqual([item["content"] for item in chatgpt_messages(document)], ["question", "selected"])

    def test_zip_import_redaction_incremental_and_shorter_capture(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            output = root / "archive"
            output.mkdir()
            source = root / "imports" / "Doubao"
            source.mkdir(parents=True)
            document = {
                "id": "conversation-unique",
                "title": "测试",
                "messages": [
                    {"role": "user", "content": "question"},
                    {"role": "assistant", "content": "sk-" + "a" * 25},
                    {"role": "user", "content": "follow-up"},
                ],
            }
            bundle = source / "export.zip"
            with zipfile.ZipFile(bundle, "w") as archive_file:
                archive_file.writestr("conversation.json", json.dumps(document))
            archive = IncrementalArchive(output)
            parameters = (archive, root / "imports", md_header, local_time, clean_title, filename, text)
            status = export_web_archives(*parameters)
            self.assertEqual(status["Doubao"]["imported"], 1)
            target = next(output.rglob("Doubao*.md"))
            self.assertNotIn("sk-" + "a" * 25, target.read_text(encoding="utf-8"))
            export_web_archives(*parameters)
            self.assertEqual(archive.stats["Doubao"]["unchanged"], 1)
            before = target.read_bytes()
            bundle.unlink()
            document["messages"] = document["messages"][:2]
            document["coverage"] = "当前网页已加载的消息"
            (source / "partial.json").write_text(json.dumps(document), encoding="utf-8")
            export_web_archives(*parameters)
            self.assertEqual(before, target.read_bytes())

    def test_missing_platforms_are_reported_as_pending(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            archive = IncrementalArchive(root)
            statuses = export_web_archives(archive, root / "imports", md_header, local_time, clean_title, filename, text)
            self.assertEqual(statuses["Gemini"]["imported"], 0)
            self.assertIn("待接入", statuses["Gemini"]["status"])


if __name__ == "__main__":
    unittest.main()

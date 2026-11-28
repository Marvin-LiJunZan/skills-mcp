from pathlib import Path
import tempfile
import unittest

from archive_layout import ArchiveLayout


class ArchiveLayoutTests(unittest.TestCase):
    def test_platforms_converge_on_workspace_and_migration_is_repeatable(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            legacy = root / "项目" / "skills-mcp"
            legacy.mkdir(parents=True)
            content = "# [Codex] 对话记录\n\n- **工作区路径**: `C:/JunzanLi_project/skills_mcp`\n正文"
            (legacy / "Codex_old.md").write_text(content, encoding="utf-8")
            (root / "WorkBuddy_old.md").write_text(content.replace("Codex", "WorkBuddy"), encoding="utf-8")
            layout = ArchiveLayout(root)
            layout.migrate()
            layout.migrate()
            self.assertEqual(len(list((root / "skills_mcp").glob("*.md"))), 2)
            self.assertFalse((root / "项目").exists())
            self.assertEqual(list(root.glob("*_old.md")), [])
            projects = layout.build_indexes()
            self.assertEqual(projects[0][1], 2)
            self.assertIn("WorkBuddy", (root / "README.md").read_text(encoding="utf-8-sig"))

    def test_conflicting_versions_are_preserved(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            legacy = root / "Codex" / "skills_mcp"
            current = root / "skills_mcp"
            legacy.mkdir(parents=True)
            current.mkdir()
            (legacy / "Codex_record.md").write_text("old body", encoding="utf-8")
            (current / "Codex_record.md").write_text("new body", encoding="utf-8")
            ArchiveLayout(root).migrate()
            contents = {path.read_text(encoding="utf-8") for path in current.glob("*.md")}
            self.assertEqual(contents, {"old body", "new body"})


if __name__ == "__main__":
    unittest.main()

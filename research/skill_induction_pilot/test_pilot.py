# -*- coding: utf-8 -*-
"""Deterministic engineering tests for the offline corpus pipeline.

These tests are NOT agent task success or evaluation on human labels.
"""
import json
import unittest
from pathlib import Path

import pilot


class ExtractionTests(unittest.TestCase):
    def test_parse_chinese_headings(self):
        turns = pilot.parse_turns("## 用户 · 原步骤 0\n请执行\n## 助手 · 原步骤 1\n执行完毕\n## 用户 · 原步骤 2\n结果不对")
        self.assertEqual([x["role"] for x in turns], ["user", "assistant", "user"])
        self.assertEqual(len(turns), 3)

    def test_parse_english_headings(self):
        text = "### User Input\nrun the script\n### Planner Response\nscript not run\n### User Input\nfix it"
        turns = pilot.parse_turns(text)
        self.assertEqual([x["role"] for x in turns], ["user", "assistant", "user"])

    def test_headings_not_fabricated(self):
        self.assertEqual(pilot.parse_turns("free text without explicit role markers"), [])

    def test_adjacent_roles_preserved(self):
        turns = pilot.parse_turns("## 用户\nfirst\n## 用户\nsecond\n## 助手\nreply")
        self.assertEqual([x["role"] for x in turns], ["user", "user", "assistant"])

    def test_explicit_is_candidate_not_gold(self):
        self.assertEqual(pilot.classify_correction("你这个结果不对，必须重新验证"), "explicit_candidate")

    def test_uncertain_not_claimed_correction(self):
        self.assertEqual(pilot.classify_correction("这个是不是需要更改？"), "ambiguous_candidate")

    def test_neutral(self):
        self.assertEqual(pilot.classify_correction("请列出本项目的训练任务"), "not_detected")

    def test_category(self):
        self.assertEqual(pilot.category_for("出现数据泄漏，必须按配合比划分训练集测试集"), "data_integrity")

    def test_normalize_whitespace(self):
        self.assertEqual(pilot.normalise("A \nB"), pilot.normalise("ab"))

    def test_stable_hash(self):
        self.assertEqual(pilot.digest("same"), pilot.digest("same"))
        self.assertNotEqual(pilot.digest("same"), pilot.digest("different"))

    def test_project_split_stability(self):
        self.assertEqual(pilot.project_partition("灌浆"), pilot.project_partition("灌浆"))

    def test_all_partitions_known(self):
        for project in ("灌浆", "岩土时序", "skills-mcp", "基坑拓扑"):
            self.assertIn(pilot.project_partition(project), ("train", "validation", "test"))

    def test_train_only_proposals(self):
        records = [
            {"evidence_id": "a", "partition": "train", "category": "scientific_validity",
             "candidate_type": "explicit_candidate"},
            {"evidence_id": "b", "partition": "test", "category": "scientific_validity",
             "candidate_type": "explicit_candidate"},
            {"evidence_id": "c", "partition": "train", "category": "scientific_validity",
             "candidate_type": "ambiguous_candidate"},
        ]
        skill = next(s for s in pilot.make_skill_proposals(records) if s["category"] == "scientific_validity")
        self.assertEqual(skill["candidate_evidence_ids"], ["a"])

    def test_broken_evidence_detected(self):
        candidate = {"evidence_id": "ev_ok", "partition": "train"}
        skill = {"candidate_evidence_ids": ["ev_ok", "ev_nonexistent"],
                 "annotation_required": True, "validation_required": True}
        check = pilot.validate_evidence([candidate], [skill])
        self.assertFalse(check["train_only_references"])
        self.assertEqual(check["broken_reference_count"], 1)

    def test_test_reference_forbidden(self):
        candidate = {"evidence_id": "ev_test", "partition": "test"}
        skill = {"candidate_evidence_ids": ["ev_test"], "annotation_required": True,
                 "validation_required": True}
        check = pilot.validate_evidence([candidate], [skill])
        self.assertFalse(check["train_only_references"])

    def test_manual_review_required(self):
        candidate = {"evidence_id": "ev_ok", "partition": "train"}
        skill = {"candidate_evidence_ids": ["ev_ok"], "annotation_required": False,
                 "validation_required": True}
        self.assertFalse(pilot.validate_evidence([candidate], [skill])["all_skills_require_review"])

    def test_extract_missing_file_count(self):
        data = [{"project": "SyntheticOnly",
                 "file_records": [{"file": "this_file_should_not_exist.md", "app": "test"}]}]
        summary, candidates = pilot.extract(data)
        self.assertEqual(summary["missing_files"], 1)
        self.assertEqual(candidates, [])

    def test_real_evidence_integrity_if_generated(self):
        path = Path(__file__).parent / "outputs"
        if not (path / "provenance_validation.json").exists():
            self.skipTest("Run pilot.py first")
        checks = json.loads((path / "provenance_validation.json").read_text(encoding="utf-8"))
        self.assertTrue(checks["train_only_references"])
        self.assertTrue(checks["all_skills_require_review"])
        self.assertEqual(checks["broken_reference_count"], 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)

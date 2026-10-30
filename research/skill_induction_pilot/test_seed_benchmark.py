# -*- coding: utf-8 -*-
import json
import unittest
from pathlib import Path
import seed_benchmark as b

class SeedBenchmarkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        b.setup()

    def test_six_unique_smoke_cases(self):
        manifest=json.loads(b.PUBLIC.read_text(encoding="utf-8"))
        self.assertEqual(len(manifest),6)
        self.assertEqual(len({r["task_id"] for r in manifest}),6)
        self.assertEqual({r["domain"] for r in manifest},{"claim","split","artifact"})

    def test_symmetric_pass_fail_fixtures(self):
        gold=json.loads(b.GOLD.read_text(encoding="utf-8"))
        self.assertEqual(sum(gold.values()),3)
        self.assertEqual(len(gold),6)

    def test_scoring_rejects_incomplete_predictions(self):
        temp=b.ROOT/"__test_incomplete_predictions.json"
        try:
            temp.write_text('[{"task_id":"SCI-SMOKE-001","passed":true}]',encoding="utf-8")
            with self.assertRaises(ValueError):
                b.score(temp)
        finally:
            temp.unlink(missing_ok=True)

if __name__=="__main__":
    unittest.main(verbosity=2)

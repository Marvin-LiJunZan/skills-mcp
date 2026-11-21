# -*- coding: utf-8 -*-
import json
import tempfile
import unittest
from pathlib import Path
import quality_gates as q

class GateTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)

    def write(self,name,text):
        p=self.root/name
        p.write_text(text,encoding="utf-8")
        return p

    def test_nonoverlap_pass(self):
        a=self.write("train.csv","MixID,fc\nM1,20\n")
        b=self.write("test.csv","MixID,fc\nM2,23\n")
        self.assertTrue(q.group_leakage(a,b,["MixID"])["passed"])

    def test_overlap_detected(self):
        a=self.write("train.csv","MixID,fc\nM1,20\n")
        b=self.write("test.csv","MixID,fc\nM1,24\n")
        res=q.group_leakage(a,b,["MixID"])
        self.assertFalse(res["passed"])
        self.assertEqual(res["overlap"]["MixID"],["m1"])

    def test_blank_group_id_fails_closed(self):
        a=self.write("train.csv","MixID,fc\n,20\n")
        b=self.write("test.csv","MixID,fc\nM2,24\n")
        with self.assertRaises(ValueError):q.group_leakage(a,b,["MixID"])

    def test_missing_group_column_fails_closed(self):
        a=self.write("train.csv","MixID,fc\nM1,20\n")
        b=self.write("test.csv","PaperID,fc\nP1,24\n")
        with self.assertRaises(ValueError):q.group_leakage(a,b,["MixID"])

    def test_empty_group_columns_fails_closed(self):
        a=self.write("train.csv","MixID,fc\nM1,20\n")
        with self.assertRaises(ValueError):q.group_leakage(a,a,[])

    def test_metric_claim_pass(self):
        self.write("result.json",'{"test":{"rmse":6.08}}')
        self.write("claims.json",json.dumps([{"id":"a","value":6.08,"source":"result.json","source_key":"test.rmse"}]))
        self.assertTrue(q.numerical_claims(self.root,"claims.json")["passed"])

    def test_metric_claim_mismatch_detected(self):
        self.write("result.json",'{"test":{"rmse":6.08}}')
        self.write("claims.json",json.dumps([{"id":"a","value":6.80,"source":"result.json","source_key":"test.rmse","abs_tolerance":0.01}]))
        self.assertFalse(q.numerical_claims(self.root,"claims.json")["passed"])

    def test_metric_missing_source_fails(self):
        self.write("claims.json",json.dumps([{"id":"a","value":6.08,"source":"fake.json","source_key":"x"}]))
        self.assertFalse(q.numerical_claims(self.root,"claims.json")["passed"])

    def test_nonfinite_claim_fails(self):
        self.write("result.json",'{"test":{"rmse":6.08}}')
        self.write("claims.json",json.dumps([{"id":"a","value":"nan","source":"result.json","source_key":"test.rmse"}]))
        self.assertFalse(q.numerical_claims(self.root,"claims.json")["passed"])

    def test_artifact_manifest_pass(self):
        self.write("exists.txt","hello")
        self.write("artifacts.json",'[{"path":"exists.txt"}]')
        self.assertTrue(q.artifact_manifest(self.root,"artifacts.json")["passed"])

    def test_artifact_manifest_missing(self):
        self.write("artifacts.json",'[{"path":"absent.txt"}]')
        self.assertFalse(q.artifact_manifest(self.root,"artifacts.json")["passed"])

    def test_artifact_sha_mismatch(self):
        self.write("exists.txt","hello")
        self.write("artifacts.json",'[{"path":"exists.txt","sha256":"0000"}]')
        self.assertFalse(q.artifact_manifest(self.root,"artifacts.json")["passed"])

    def test_artifact_path_traversal_blocked(self):
        self.write("artifacts.json",'[{"path":"../outside.txt"}]')
        self.assertFalse(q.artifact_manifest(self.root,"artifacts.json")["passed"])

if __name__=="__main__":
    unittest.main(verbosity=2)

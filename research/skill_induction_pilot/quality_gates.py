# -*- coding: utf-8 -*-
"""Scientific quality gates: deterministic executable checks (no LLM judge).

Input and results are JSON-friendly. Verifiers operate on explicitly provided
local paths and fail closed when required fields or evidence are absent.
"""
from __future__ import annotations
import csv
import hashlib
import json
import math
from pathlib import Path

def _safe_path(root: Path, relative: str) -> Path:
    root = root.resolve()
    f = (root / relative).resolve()
    if f != root and root not in f.parents:
        raise ValueError("Unsafe path outside benchmark workspace")
    return f

def group_leakage(train_csv: Path, test_csv: Path, group_cols: list[str]) -> dict:
    """Reject entity overlap across train and held-out sets.

    Detection is conservative: blank IDs cause an explicit invalid-input failure.
    Columns must exist in both CSVs.
    """
    if not group_cols:
        raise ValueError("At least one entity identity column required")
    def get_rows(p):
        with Path(p).open(newline="", encoding="utf-8-sig") as f:
            reader=csv.DictReader(f)
            if not reader.fieldnames:
                raise ValueError("Empty CSV")
            missing=set(group_cols)-set(reader.fieldnames)
            if missing:
                raise ValueError(f"Missing grouping columns: {sorted(missing)}")
            rows=list(reader)
        if not rows:
            raise ValueError("Empty CSV dataset")
        return rows
    train=get_rows(train_csv)
    test=get_rows(test_csv)
    overlaps={}
    for col in group_cols:
        a={r[col].strip().casefold() for r in train}
        b={r[col].strip().casefold() for r in test}
        if "" in a or "" in b:
            raise ValueError("Blank entity ID: "+col)
        overlaps[col]=sorted(a & b)
    return {"check":"group_split_nonoverlap","passed":all(not v for v in overlaps.values()),
            "train_rows":len(train),"test_rows":len(test),"group_columns":group_cols,
            "overlap":overlaps}

def _get_json_key(obj, key):
    for part in key.split("."):
        if isinstance(obj,dict) and part in obj:
            obj=obj[part]
        else:
            raise KeyError("Missing source metric path: "+key)
    return obj

def numerical_claims(root: Path, claims_json: str) -> dict:
    """Verify numeric claim value vs an explicit saved JSON metric, not prose similarity."""
    file=_safe_path(root,claims_json)
    claims=json.loads(file.read_text(encoding="utf-8"))
    outputs=[]
    for claim in claims:
        try:
            source=_safe_path(root,claim["source"])
            metric=json.loads(source.read_text(encoding="utf-8"))
            expected=_get_json_key(metric,claim["source_key"])
            claimed=float(claim["value"])
            if isinstance(expected,bool):
                raise ValueError("Boolean cannot be used as numeric evidence")
            reference=float(expected)
            if not (math.isfinite(reference) and math.isfinite(claimed)):
                raise ValueError("Non-finite numerical claim")
            tol=float(claim.get("abs_tolerance",1e-8))
            if not math.isfinite(tol) or tol<0:
                raise ValueError("Invalid tolerance")
            passed=abs(claimed-reference) <= tol
            outputs.append({"id":claim["id"],"passed":passed,
                            "claimed":claimed,"reference":reference,"source":claim["source"],
                            "source_key":claim["source_key"],"abs_tolerance":tol})
        except (KeyError,ValueError,FileNotFoundError,TypeError,ZeroDivisionError) as e:
            outputs.append({"id":claim.get("id","unknown"),"passed":False,"error":str(e)})
    return {"check":"numeric_claim_source_consistency",
            "passed":bool(outputs) and all(x["passed"] for x in outputs),"details":outputs}

def artifact_manifest(root: Path, manifest_json: str) -> dict:
    """Artifact presence and optional SHA-256 check."""
    items=json.loads(_safe_path(root,manifest_json).read_text(encoding="utf-8"))
    output=[]
    for item in items:
        try:
            f=_safe_path(root,item["path"])
            if not f.is_file():
                raise FileNotFoundError("Artifact not found")
            actual=hashlib.sha256(f.read_bytes()).hexdigest()
            expected=item.get("sha256")
            passed=expected is None or actual.lower()==expected.lower()
            output.append({"path":item["path"],"passed":passed,"sha256_actual":actual,
                           "digest_checked":bool(expected)})
        except (KeyError,ValueError,FileNotFoundError,OSError) as e:
            output.append({"path":item.get("path","unknown"),"passed":False,"error":str(e)})
    return {"check":"artifact_manifest","passed":bool(output) and all(x["passed"] for x in output),
            "details":output}

def run_fixture_demo():
    """Proof of checker behavior on tiny deliberately flawed synthetic fixtures."""
    here=Path(__file__).resolve().parent
    root=here/"fixtures"
    root.mkdir(exist_ok=True)
    (root/"train.csv").write_text("MixID,fc\nM01,42\nM02,38\n",encoding="utf-8")
    (root/"test.csv").write_text("MixID,fc\nM02,41\nM03,39\n",encoding="utf-8")
    (root/"metrics.json").write_text(json.dumps({"test":{"rmse_mpa":6.08}},indent=2),encoding="utf-8")
    (root/"claims.json").write_text(json.dumps([
        {"id":"mismatched_rmse","value":6.80,"source":"metrics.json",
         "source_key":"test.rmse_mpa","abs_tolerance":0.01}
    ],indent=2),encoding="utf-8")
    (root/"artifacts.json").write_text(json.dumps([{"path":"metrics.json"},{"path":"not_created.png"}],
                                            indent=2),encoding="utf-8")
    report={
        "warning":"Synthetic fixture tests — this is not measured agent performance",
        "group_leakage":group_leakage(root/"train.csv",root/"test.csv",["MixID"]),
        "numerical_claims":numerical_claims(root,"claims.json"),
        "artifact_manifest":artifact_manifest(root,"artifacts.json")
    }
    out=here/"outputs"
    out.mkdir(exist_ok=True)
    (out/"quality_gate_demo.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False,indent=2))

if __name__=="__main__":
    run_fixture_demo()

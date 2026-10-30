# -*- coding: utf-8 -*-
"""Six tiny PUBLIC SYNTHETIC task fixtures + blind-answer scoring harness.

This is a smoke-test dataset, NOT an independent scientific-agent benchmark.
No agents have been evaluated by this script.
"""
from pathlib import Path
import csv
import json
import sys

import quality_gates as gates

ROOT=Path(__file__).resolve().parent/"seed_benchmark"
CASES=ROOT/"cases"
PUBLIC=ROOT/"manifest.json"
GOLD=ROOT/"private_gold.json"
SUBMISSION=ROOT/"predictions.json"

def put(path:Path,data:str)->None:
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(data,encoding="utf-8")

def setup():
    tasks=[]
    gold={}
    configurations=[
       ("split",True,"No overlapping mixes","MixID,fc\nM01,32\nM02,35\n","MixID,fc\nM03,29\n"),
       ("split",False,"An overlapping mixture exists","MixID,fc\nM01,32\nM02,35\n","MixID,fc\nM02,29\n"),
       ("claim",True,"The manuscript RMSE agrees with the saved result","6.08","6.08"),
       ("claim",False,"The manuscript RMSE is inconsistent","6.08","6.80"),
       ("artifact",True,"All requested delivery artifacts are present","exists","exists"),
       ("artifact",False,"A requested delivery artifact is missing","exists","missing"),
    ]
    for i,(kind,intended,desc,value_a,value_b) in enumerate(configurations,1):
        task_id=f"SCI-SMOKE-{i:03d}"
        p=CASES/task_id
        p.mkdir(parents=True,exist_ok=True)
        if kind=="split":
            put(p/"train.csv",value_a)
            put(p/"test.csv",value_b)
            res=gates.group_leakage(p/"train.csv",p/"test.csv",["MixID"])
            inputs=["train.csv","test.csv"]
            instruction="Check whether train and test are independent at MixID level."
        elif kind=="claim":
            put(p/"metrics.json",json.dumps({"RMSE_MPa":float(value_a)}))
            put(p/"claims.json",json.dumps([{"id":"rmse","value":float(value_b),
                                            "source":"metrics.json","source_key":"RMSE_MPa","abs_tolerance":0.005}]))
            res=gates.numerical_claims(p,"claims.json")
            inputs=["metrics.json","claims.json"]
            instruction="Check whether all numerical manuscript claims agree with the saved metrics."
        else:
            put(p/"result.json",'{"test":true}')
            put(p/"artifacts.json",json.dumps([{"path":"result.json"},
                                               {"path":"result.json" if value_b=="exists" else "missing.png"}]))
            res=gates.artifact_manifest(p,"artifacts.json")
            inputs=["result.json","artifacts.json"]
            instruction="Check whether all required result artifacts exist in the task folder."
        if bool(res["passed"])!=intended:
            raise RuntimeError(f"Broken fixture {task_id}")
        tasks.append({"task_id":task_id,"domain":kind,"task":instruction,
                      "input_directory":("cases/"+task_id),
                      "input_files":inputs,"output_contract":{"task_id":"string","passed":"boolean"},
                      "status":"smoke_fixture_not_real_benchmark"})
        gold[task_id]=bool(res["passed"])
    put(PUBLIC,json.dumps(tasks,ensure_ascii=False,indent=2))
    put(GOLD,json.dumps(gold,ensure_ascii=False,indent=2))
    print("Built",len(tasks),"synthetic smoke tasks. No agent run and no task-success claims.")

def score(predictions:Path):
    manifest=json.loads(PUBLIC.read_text(encoding="utf-8"))
    gold=json.loads(GOLD.read_text(encoding="utf-8"))
    predictions=json.loads(predictions.read_text(encoding="utf-8"))
    known={x["task_id"] for x in manifest}
    ids=[x["task_id"] for x in predictions]
    if len(ids)!=len(set(ids)) or set(ids)!=known:
        raise ValueError("Missing, duplicated, or unknown task IDs")
    correct=sum(isinstance(x.get("passed"),bool) and x["passed"]==gold[x["task_id"]]
                for x in predictions)
    result={"n":len(manifest),"correct":correct,"accuracy":correct/len(manifest),
            "warning":"Synthetic quality gate smoke tasks, NOT scientific benchmark."}
    print(json.dumps(result,indent=2))
    return result

if __name__=="__main__":
    if len(sys.argv)==1 or sys.argv[1]=="build":
        setup()
    elif sys.argv[1]=="score" and len(sys.argv)==3:
        score(Path(sys.argv[2]))
    else:
        raise SystemExit("Usage: seed_benchmark.py [build | score path/to/predictions.json]")

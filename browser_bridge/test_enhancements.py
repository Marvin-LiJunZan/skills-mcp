# -*- coding: utf-8 -*-
import json, urllib.request, urllib.parse, tempfile, pathlib

ROOT = pathlib.Path(r"C:\JunzanLi_project")
BASE = "http://127.0.0.1:8790"

def api(path, data=None, key=None):
    headers = {}
    if key: headers["X-Bridge-Key"] = key
    if data is not None: headers["Content-Type"] = "application/json"
    req = urllib.request.Request(
        BASE + path,
        data=json.dumps(data, ensure_ascii=False).encode() if data is not None else None,
        headers=headers
    )
    with urllib.request.urlopen(req, timeout=10) as r:
        return json.loads(r.read())

def check(cond, msg):
    if not cond: raise RuntimeError("FAIL: " + msg)
    print("PASS: " + msg, flush=True)

def main():
    key = api("/api/pair")["key"]
    state_dir = ROOT / "skills_mcp" / "browser_bridge" / "state"

    with tempfile.TemporaryDirectory(prefix="enhance_test_", dir=str(state_dir)) as tdir:
        td = pathlib.Path(tdir)
        
        # 1. Test CRLF file with LF model response
        p_crlf = td / "crlf_sample.py"
        crlf_content = "def calculate(a, b):\r\n    total = a + b\r\n    return total\r\n"
        p_crlf.write_bytes(crlf_content.encode("utf-8"))
        rel_crlf = p_crlf.relative_to(ROOT).as_posix()
        
        t1 = api("/api/create-task", {"instruction": "优化计算", "path": rel_crlf})["task"]
        # Model returns LF-style json patch wrapped in ```json
        model_reply = """我已优化算法：
<file_edit>
```json
{
  "path": "%s",
  "old": "    total = a + b\\n    return total",
  "new": "    total = a * b\\n    return total"
}
```
</file_edit>
""" % rel_crlf
        
        res1 = api("/ext/result", {"id": t1["id"], "text": model_reply}, key=key)["task"]
        check(res1["status"] == "review" and res1["has_proposal"], "CRLF file + LF patch + markdown fences parsed into proposal")
        
        applied1 = api("/api/apply", {"id": t1["id"]})["task"]
        check(applied1["status"] == "applied", "CRLF patch successfully applied")
        check(b"\r\n" in p_crlf.read_bytes() and "total = a * b" in p_crlf.read_text(encoding="utf-8"), "applied code retains CRLF line breaks")
        
        reverted1 = api("/api/revert", {"id": t1["id"]})["task"]
        check(reverted1["status"] == "reverted" and p_crlf.read_bytes() == crlf_content.encode("utf-8"), "reverted back to original CRLF bytes")
        
        # 2. Test special CAD formats (DWG, OPJU, ODB)
        dwg = td / "drawing.dwg"
        dwg.write_bytes(b"AC1032\x00\x00\x00rest-of-dwg-binary-data")
        rel_dwg = dwg.relative_to(ROOT).as_posix()
        dwg_info = api("/api/preview?path=" + urllib.parse.quote(rel_dwg))
        check(dwg_info["kind"] == "special_cad" and "AutoCAD 2018" in dwg_info["header_ver"], "DWG header identified: " + dwg_info["header_ver"])
        
        opju = td / "experiment.opju"
        opju.write_bytes(b"ORIGIN-PROJECT-MOCK-BYTES")
        rel_opju = opju.relative_to(ROOT).as_posix()
        opju_info = api("/api/preview?path=" + urllib.parse.quote(rel_opju))
        check(opju_info["kind"] == "special_cad" and "OriginLab" in opju_info["cad_type"], "Origin OPJU identified")

        odb = td / "simulation.odb"
        odb.write_bytes(b"ABAQUS-ODB-MOCK-BYTES")
        rel_odb = odb.relative_to(ROOT).as_posix()
        odb_info = api("/api/preview?path=" + urllib.parse.quote(rel_odb))
        check(odb_info["kind"] == "special_cad" and "Abaqus" in odb_info["cad_type"], "Abaqus ODB identified")
        
        # 3. Test delete-task and clear-tasks
        api("/api/delete-task", {"id": t1["id"]})
        tasks_now = api("/api/history")["tasks"]
        check(not any(x["id"] == t1["id"] for x in tasks_now), "delete-task removed specific task")
        
        # Create a dummy task and clear
        t_dummy = api("/api/create-task", {"instruction": "dummy for clear", "path": rel_crlf})["task"]
        api("/ext/result", {"id": t_dummy["id"], "text": "无需修改"}, key=key)
        api("/api/clear-tasks", {})
        tasks_after_clear = api("/api/history")["tasks"]
        check(not any(x["id"] == t_dummy["id"] for x in tasks_after_clear), "clear-tasks purged finished tasks")

    print("ALL_ENHANCEMENT_TESTS_PASSED", flush=True)

if __name__ == "__main__":
    main()

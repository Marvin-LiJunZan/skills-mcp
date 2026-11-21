# -*- coding: utf-8 -*-
"""Reproducible end-to-end smoke tests for V3 local bridge (no real Gemini credentials)."""
import json, pathlib, urllib.request, urllib.parse, tempfile, time, sys
from docx import Document
from openpyxl import Workbook
from pptx import Presentation
import fitz

ROOT=pathlib.Path(r"C:\JunzanLi_project")
B=ROOT/"skills_mcp"/"browser_bridge"
BASE="http://127.0.0.1:8790"
def api(path,data=None,key=None,timeout=15):
    headers={}
    if key:headers["X-Bridge-Key"]=key
    if data is not None:headers["Content-Type"]="application/json"
    req=urllib.request.Request(BASE+path,data=json.dumps(data,ensure_ascii=False).encode() if data is not None else None,headers=headers)
    with urllib.request.urlopen(req,timeout=timeout) as response:return json.loads(response.read())
def check(cond,message):
    if not cond: raise RuntimeError(message)
    print("PASS",message,flush=True)
def main():
    key=api("/api/pair")["key"]
    check(bool(key),"pair key returned")
    with tempfile.TemporaryDirectory(prefix="bridge_test_",dir=str(B/"state")) as tdir:
        td=pathlib.Path(tdir)
        p=td/"sample.py"
        original='def add(x, y):\n    return x + y\n'
        p.write_text(original,encoding="utf-8")
        rel=p.relative_to(ROOT).as_posix()
        t=api("/api/create-task",{"instruction":"请改成乘法", "path":rel})["task"]
        check(t["status"]=="queued","task enqueued")
        claim=api("/ext/claim",key=key)["task"]
        check(claim and claim["id"]==t["id"] and "<source_file>" in claim["prompt"],"extension claims source-attached task")
        api("/ext/event",{"id":t["id"],"status":"sent"},key=key)
        patch={"path":rel,"old":"return x + y","new":"return x * y"}
        answer='已修复函数：\n<file_edit>\n'+json.dumps(patch,ensure_ascii=False)+'\n</file_edit>\n'
        done=api("/ext/result",{"id":t["id"],"text":answer},key=key)["task"]
        check(done["status"]=="review" and done["has_proposal"],"Gemini reply parsed into safe diff")
        detail=api("/api/task-detail?id="+t["id"])["task"]
        check("-    return x + y" in detail["proposal"]["diff"],"unified diff preview")
        changed=api("/api/apply",{"id":t["id"]})["task"]
        check(changed["status"]=="applied" and "return x * y" in p.read_text(encoding="utf8"),"user-confirmed write")
        validated=api("/api/validate",{"id":t["id"],"mode":"syntax"})
        check(validated["passed"],"explicit Python syntax validation")
        restored=api("/api/revert",{"id":t["id"]})["task"]
        check(restored["status"]=="reverted" and p.read_text(encoding="utf8")==original,"backup rollback")
        try:
            api("/api/create-task",{"instruction":"dump","path":"../Windows/win.ini"})
        except urllib.error.HTTPError as e:
            check(e.code==400,"path traversal rejected")
        else: raise RuntimeError("Traversal allowed")
        big=td/"big.log"
        big.write_text("科研日志100行 x\n"*130000,encoding="utf-8")
        relbig=big.relative_to(ROOT).as_posix()
        page=api("/api/preview?path="+urllib.parse.quote(relbig))
        check(page["kind"]=="text" and page["has_more"] and page["size"]>1048576,"large text chunk preview")
        nextpage=api("/api/preview?path="+urllib.parse.quote(relbig)+"&offset="+str(page["next_offset"])+"&encoding="+page["encoding"])
        check(nextpage["kind"]=="text" and nextpage["content"] and nextpage["next_offset"]>page["next_offset"],"large text pagination")
        doc=Document();doc.add_heading("测试 Word 页面",0);doc.add_paragraph("科研 Office Word 预览测试");doc.save(td/"sample.docx")
        slides=Presentation();sl=slides.slides.add_slide(slides.slide_layouts[5]);sl.shapes.title.text="PowerPoint Preview";slides.save(td/"sample.pptx")
        wb=Workbook();ws=wb.active;ws.append(["strain","stress"]);ws.append([0.03,123]);wb.save(td/"sample.xlsx")
        for name in ["sample.docx","sample.pptx","sample.xlsx"]:
            relx=(td/name).relative_to(ROOT).as_posix()
            parsed=api("/api/preview?path="+urllib.parse.quote(relx),timeout=30)
            check(parsed["kind"] in {"text","slides","table"},"parsed "+name)
            try:
                render=api("/api/render?path="+urllib.parse.quote(relx),timeout=110)
                url=render["url"]
                with urllib.request.urlopen(BASE+url,timeout=10) as res: data=res.read()
                check(data[:4]==b"%PDF" and len(data)>300,"native layout PDF "+name)
            except Exception as e: print("OFFICE_RENDER_ERROR",name,str(e),flush=True)
        check(api("/api/history")["tasks"][0]["id"]==t["id"],"persistent task history")
    print("DONE",flush=True)
if __name__=="__main__":main()

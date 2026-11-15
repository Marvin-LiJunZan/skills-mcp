# -*- coding: utf-8 -*-
"""Local AI Workspace V3: Gemini bridge, safe code editing, native Office preview."""
import ast, difflib, hashlib, json, os, re, secrets, subprocess, sys, tempfile, threading, time
from pathlib import Path
from urllib.parse import urlparse, parse_qs, quote
import local_workspace as legacy
import format_adapters
ORIGINAL_PREVIEW=legacy.preview_file
def extended_preview(path,rel,q):
    if path.suffix.lower() in {'.tif','.tiff'}:
        size=path.stat().st_size
        return {'kind':'image','url':'/api/image-render?path='+quote(rel,safe='/'),'path':rel,'ext':path.suffix.lower(),'name':path.name,'size':size,'size_human':legacy.human_size(size),'modified':time.strftime('%Y-%m-%d %H:%M:%S',time.localtime(path.stat().st_mtime))}
    try:
        out=format_adapters.preview(path,rel,q)
        if out is not None:
            out.setdefault('modified',time.strftime('%Y-%m-%d %H:%M:%S',time.localtime(path.stat().st_mtime)))
            out.setdefault('size_human',legacy.human_size(path.stat().st_size))
            return out
    except Exception as exc:
        return {'kind':'info','note':'扩展解析器失败：'+str(exc),'name':path.name,'size':path.stat().st_size,'size_human':legacy.human_size(path.stat().st_size),'modified':''}
    return ORIGINAL_PREVIEW(path,rel,q)
legacy.preview_file=extended_preview

ROOT = legacy.ROOT
BASE = Path(__file__).resolve().parent
STATE = BASE / "state"
STATE.mkdir(exist_ok=True)
BACKUPS, PREVIEWS = STATE/"backups", STATE/"previews"
BACKUPS.mkdir(exist_ok=True)
PREVIEWS.mkdir(exist_ok=True)
KEY_FILE = STATE/"bridge_key.txt"
if not KEY_FILE.exists(): KEY_FILE.write_text(secrets.token_urlsafe(30),encoding="utf-8")
KEY=KEY_FILE.read_text(encoding="utf-8").strip()
TASK_FILE=STATE/"tasks.json"
LOCK=threading.RLock()
TASKS={}
EDIT_EXTS={".py",".pyw",".js",".jsx",".ts",".tsx",".json",".jsonl",".md",".rst",".tex",".bib",".txt",".csv",".toml",".yaml",".yml",".xml",".html",".css",".scss",".sql",".r",".m",".sh",".bat",".cmd",".ps1",".ini",".cfg",".c",".cc",".cpp",".h",".hpp",".java",".go",".rs"}
SENSITIVE={".git",".ssh",".env",".aws","secrets","secret","credentials","credential","tokens","token","private","id_rsa","id_ed25519"}
RENDER_EXTS={".doc",".docx",".ppt",".pptx",".xls",".xlsx"}
MAX_SOURCE=85000
MAX_EDIT=750000

def sha(raw): return hashlib.sha256(raw).hexdigest()

def clean_json_block(raw):
    s = raw.strip()
    if s.startswith("```"):
        lines = s.splitlines()
        if len(lines) >= 2 and lines[-1].strip().startswith("```"):
            s = "\n".join(lines[1:-1]).strip()
        elif s.startswith("```json") or s.startswith("```JSON"):
            s = s[7:].strip()
            if s.endswith("```"): s = s[:-3].strip()
    return s

def adapt_newlines(s, target_text):
    if "\r\n" in target_text:
        return s.replace("\r\n", "\n").replace("\n", "\r\n")
    return s.replace("\r\n", "\n")

def safe_file(rel,editable=False):
    p=legacy.safe_path(rel)
    if not p.is_file(): raise ValueError("仅允许选择已有文件")
    if any(x.lower() in SENSITIVE or x.lower().startswith(".env") for x in p.relative_to(ROOT).parts) or p.suffix.lower() in {".key",".p12",".pfx",".pem",".kdbx"}:
        raise ValueError("敏感文件禁止发送和修改")
    if editable and p.suffix.lower() not in EDIT_EXTS: raise ValueError("此类型不能应用文本补丁")
    return p

def save():
    tmp=TASK_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(TASKS,ensure_ascii=False,indent=2),encoding="utf-8")
    os.replace(tmp,TASK_FILE)

def load():
    if TASK_FILE.exists():
        try:
            TASKS.update(json.loads(TASK_FILE.read_text(encoding="utf-8")))
            for t in TASKS.values():
                if t["status"] in {"claimed","sent","running"}: t["status"]="queued"
        except Exception as e: print("task-state error:",e)
load()

def public(t,detail=False):
    out={k:t.get(k) for k in ("id","path","instruction","source_note","status","created","updated","error","response")}
    out["has_proposal"]=bool(t.get("proposal"))
    if detail: out["proposal"]=t.get("proposal");out["backup"]=bool(t.get("backup"))
    else: out["response"]=(out["response"] or "")[:6000]
    return out

def make_task(d):
    instruction=d.get("instruction","").strip()
    rel=d.get("path","").strip()
    if not instruction or len(instruction)>8000: raise ValueError("请输入有效的任务说明（最多 8000 字符）")
    original_hash=None;note="未附文件内容"
    prompt=instruction+"\n\n"
    if rel:
        p=safe_file(rel)
        raw=p.read_bytes()
        if len(raw)>5*1024*1024 or b"\0" in raw[:2048] or p.suffix.lower() not in EDIT_EXTS:
            raise ValueError("发送文件必须为 5 MB 内的代码/文本文件；其他文件只能本地预览")
        original_hash=sha(raw)
        content,enc=legacy.enc_text(raw)
        note="完整文件" if len(content)<=MAX_SOURCE else "仅前 85000 字符，文件已截断"
        prompt+="已授权的文件："+rel+"（"+note+"）\n<source_file>\n"+content[:MAX_SOURCE]+"\n</source_file>\n\n"
        patch_format={"path":rel,"old":"原文中唯一且完整的片段","new":"替换后的完整片段"}
        prompt+="如需要修改，只允许提出该文件的单处精确文本替换。回复说明之后用标签 <file_edit> 和 </file_edit> 包裹一个严格 JSON："+json.dumps(patch_format,ensure_ascii=False)+"。不能省略旧片段、不能修改别的文件、不输出自动运行命令。无需修改则只分析。"
    tid=secrets.token_hex(8);now=time.time()
    t=dict(id=tid,path=rel,instruction=instruction,prompt=prompt,source_sha=original_hash,source_note=note,status="queued",created=now,updated=now,response="",error="",proposal=None,backup=None,applied_sha=None)
    with LOCK: TASKS[tid]=t;save()
    return public(t)

def parse_patch(t):
    answer=t["response"]
    tags=[x.strip() for x in re.findall(r"<file_edit>\s*([\s\S]*?)\s*</file_edit>",answer,re.I)]
    fence=chr(96)*3
    tags += [x.strip() for x in re.findall(re.escape(fence)+r"(?:json)?\s*([\s\S]*?)\s*"+re.escape(fence),answer,re.I)]
    last_err = ""
    for raw_block in tags:
        block = clean_json_block(raw_block)
        try:
            d=json.loads(block)
        except Exception as e:
            last_err=f"JSON解析错误: {e}"
            continue
        if not isinstance(d,dict) or not all(isinstance(d.get(k),str) for k in ("path","old","new")):continue
        if d["path"].replace("\\","/")!=t["path"].replace("\\","/"):continue
        old,new=d["old"],d["new"]
        if not old or old==new or len(new)>MAX_EDIT: continue
        try:
            p=safe_file(t["path"],True);raw=p.read_bytes()
        except Exception as e:
            last_err=str(e); continue
        if sha(raw)!=t["source_sha"]:
            t["error"]="源文件已变化，无法应用旧补丁";return
        text,encoding=legacy.enc_text(raw)
        if text.count(old)!=1:
            adj_old = adapt_newlines(old, text)
            adj_new = adapt_newlines(new, text)
            if text.count(adj_old)==1:
                old, new = adj_old, adj_new
            else:
                last_err=f"源文件中匹配到 {text.count(adj_old)} 处待替换片段（要求唯一匹配）"
                continue
        replacement=text.replace(old,new,1)
        if len(replacement.encode("utf-8"))>MAX_EDIT:
            last_err="替换后内容超过大小限制"
            continue
        try:
            if p.suffix.lower() in {".py",".pyw"}: ast.parse(replacement)
            if p.suffix.lower()==".json":json.loads(replacement)
        except Exception as e:
            last_err=f"补丁语法检查失败: {e}"
            continue
        diff="".join(difflib.unified_diff(text.splitlines(keepends=True),replacement.splitlines(keepends=True),fromfile="a/"+t["path"],tofile="b/"+t["path"],n=3))
        t["proposal"]={"path":t["path"],"old":old,"new":new,"diff":diff[:150000],"original_sha":sha(raw),"encoding":encoding}
        t["status"]="review"
        t["error"]=""
        return
    if last_err and not t.get("proposal"):
        t["error"]=last_err

def apply(tid):
    with LOCK:
        t=TASKS.get(tid)
        if not t or t["status"]!="review" or not t["proposal"]:raise ValueError("没有待确认的补丁")
        d=t["proposal"];p=safe_file(d["path"],True);raw=p.read_bytes()
        if sha(raw)!=d["original_sha"]:raise ValueError("源文件已变化，拒绝覆盖")
        text,enc=legacy.enc_text(raw)
        old, new = d["old"], d["new"]
        if text.count(old)!=1:
            adj_old = adapt_newlines(old, text)
            adj_new = adapt_newlines(new, text)
            if text.count(adj_old)==1:
                old, new = adj_old, adj_new
            else:
                raise ValueError("原文不存在或出现多次，拒绝修改")
        result=text.replace(old,new,1)
        if p.suffix.lower() in {".py",".pyw"}:ast.parse(result)
        if p.suffix.lower()==".json":json.loads(result)
        b=result.encode("utf-8-sig" if enc=="utf-8-sig" else enc)
        if len(b)>MAX_EDIT:raise ValueError("修改后的文件超过 750 KB")
        backup=BACKUPS/(tid+".bak");backup.write_bytes(raw)
        fd,tmp=tempfile.mkstemp(prefix=".ai_workspace_",dir=str(p.parent))
        try:
            with os.fdopen(fd,"wb") as f:f.write(b)
            os.replace(tmp,p)
        finally:
            if os.path.exists(tmp):os.remove(tmp)
        t["backup"]=str(backup);t["applied_sha"]=sha(b);t["status"]="applied";t["updated"]=time.time();save()
        return public(t,True)

def undo(tid):
    with LOCK:
        t=TASKS.get(tid)
        if not t or t["status"]!="applied" or not t["backup"]:raise ValueError("此任务没有可回滚的修改")
        p=safe_file(t["path"],True)
        if sha(p.read_bytes())!=t["applied_sha"]:raise ValueError("修改后文件又发生变化，拒绝覆盖人工改动")
        backup=Path(t["backup"])
        if not backup.is_file() or BACKUPS not in backup.parents:raise ValueError("备份不存在")
        fd,tmp=tempfile.mkstemp(prefix=".ai_workspace_restore_",dir=str(p.parent))
        try:
            with os.fdopen(fd,"wb") as f:f.write(backup.read_bytes())
            os.replace(tmp,p)
        finally:
            if os.path.exists(tmp):os.remove(tmp)
        t["status"]="reverted";t["updated"]=time.time();save();return public(t,True)

def validate_task(tid, mode):
    """Explicit, controlled validation; project tests can execute code and require UI confirmation."""
    with LOCK:
        t=TASKS.get(tid)
        if not t or t.get("status")!="applied":raise ValueError("请先确认写入补丁")
        p=safe_file(t["path"],True)
    ext=p.suffix.lower()
    if mode=="syntax":
        if ext in {".py",".pyw"}:
            ast.parse(p.read_text(encoding="utf-8-sig"))
            result="Python AST 语法检查通过（未运行代码）"
        elif ext==".json":
            json.loads(p.read_text(encoding="utf-8-sig"))
            result="JSON 语法检查通过"
        elif ext in {".js",".jsx"}:
            proc=subprocess.run(["node","--check",str(p)],capture_output=True,text=True,timeout=15)
            result=("Node 语法检查通过" if proc.returncode==0 else "Node 检查失败：\n"+proc.stderr[-5000:])
        else:
            result="当前文件类型没有配置安全静态检查；文件已备份，可以回滚。"
    elif mode=="pytest":
        if ext not in {".py",".pyw"}:raise ValueError("仅 Python 文件支持 pytest")
        tests=None
        for parent in (p.parent, *p.parents):
            if parent!=ROOT and ROOT not in parent.parents:continue
            candidate=parent/"tests"
            if candidate.is_dir():
                tests=candidate;break
        if not tests:raise ValueError("未找到 tests 目录；不执行无目标的测试")
        proc=subprocess.run([sys.executable,"-m","pytest","-q",str(tests)],cwd=str(tests.parent),capture_output=True,text=True,timeout=90,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
        result=("通过" if proc.returncode==0 else "失败")+"（退出码 "+str(proc.returncode)+"）\n"+(proc.stdout+"\n"+proc.stderr)[-12000:]
    else:raise ValueError("未知验证模式")
    with LOCK:
        t["validation"]=result;t["updated"]=time.time();save()
    return {"result":result,"passed":not result.startswith("失败") and "检查失败" not in result}

class Handler(legacy.Handler):
    def ext_headers(self):
        origin=self.headers.get("Origin","")
        if origin.startswith("chrome-extension://"):
            self.send_header("Access-Control-Allow-Origin",origin)
            self.send_header("Vary","Origin")
    def do_OPTIONS(self):
        self.send_response(204);self.ext_headers()
        self.send_header("Access-Control-Allow-Headers","Content-Type, X-Bridge-Key")
        self.send_header("Access-Control-Allow-Methods","GET, POST, OPTIONS")
        self.send_header("Content-Length","0");self.end_headers()
    def send_json(self,obj,status=200):
        b=json.dumps(obj,ensure_ascii=False,default=str).encode("utf-8")
        self.send_response(status);self.ext_headers()
        self.send_header("Content-Type","application/json; charset=utf-8")
        self.send_header("Content-Length",str(len(b)));self.send_header("Cache-Control","no-store")
        self.end_headers();self.wfile.write(b)
    def do_GET(self):
        u=urlparse(self.path)
        if u.path.startswith("/ext/"):
            if not secrets.compare_digest(self.headers.get("X-Bridge-Key",""),KEY):self.send_json({"error":"配对密钥无效"},403);return
            if u.path=="/ext/claim":
                with LOCK:
                    now=time.time()
                    for t in TASKS.values():
                        if t["status"]=="claimed" and now-t["updated"]>420:t["status"]="queued"
                    task=next((t for t in sorted(TASKS.values(),key=lambda x:x["created"]) if t["status"]=="queued"),None)
                    if task:
                        task["status"]="claimed";task["updated"]=now;save()
                        self.send_json({"task":{"id":task["id"],"prompt":task["prompt"],"path":task["path"]}})
                    else:self.send_json({"task":None})
                return
            self.send_json({"error":"未知接口"},404);return
        if not self.allowed_origin():self.send_json({"error":"跨站访问被拦截"},403);return
        if u.path=="/api/image-render":
            rel=parse_qs(u.query).get("path",[""])[0]
            try:
                p=safe_file(rel)
                if p.suffix.lower() not in {".tif",".tiff"}:raise ValueError("仅处理 TIFF")
                from PIL import Image
                from io import BytesIO
                with Image.open(p) as im:
                    im.thumbnail((2400,2400))
                    output=BytesIO();im.convert("RGB").save(output,format="PNG");b=output.getvalue()
                self.send_response(200);self.send_header("Content-Type","image/png")
                self.send_header("Content-Length",str(len(b)));self.send_header("X-Content-Type-Options","nosniff");self.end_headers();self.wfile.write(b)
            except Exception as e:self.send_json({"error":str(e)},400)
            return
        if u.path=="/api/pair":self.send_json({"key":KEY,"extension_dir":str(BASE/"extension"),"root":str(ROOT)});return
        if u.path=="/api/clear-tasks":
            with LOCK:
                active={"queued","claimed","sent","running"}
                to_delete=[k for k,v in TASKS.items() if v.get("status") not in active]
                for k in to_delete: del TASKS[k]
                save()
            self.send_json({"success":True,"cleared":len(to_delete)});return
        if u.path=="/api/history":
            with LOCK:out=[public(t) for t in sorted(TASKS.values(),key=lambda x:x["created"],reverse=True)[:60]]
            self.send_json({"tasks":out});return
        if u.path=="/api/task-prompt":
            tid=parse_qs(u.query).get("id",[""])[0]
            with LOCK:
                t=TASKS.get(tid)
                self.send_json({"prompt":t["prompt"] if t else None})
            return
        if u.path=="/api/task-detail":
            tid=parse_qs(u.query).get("id",[""])[0]
            with LOCK:self.send_json({"task":public(TASKS[tid],True) if tid in TASKS else None})
            return
        if u.path=="/api/render":
            rel=parse_qs(u.query).get("path",[""])[0]
            try:
                p=safe_file(rel)
                if p.suffix.lower() not in RENDER_EXTS:raise ValueError("只能转换 Office 文件")
                if p.stat().st_size>35*1024*1024:raise ValueError("大于 35 MB，不能自动转换")
                name=sha((str(p)+":"+str(p.stat().st_mtime_ns)+":"+str(p.stat().st_size)).encode())+".pdf"
                cache=PREVIEWS/name
                if not cache.exists():
                    cmd=[sys.executable,str(BASE/"office_render.py"),str(p),str(cache)]
                    proc=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,timeout=100,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
                    if proc.returncode!=0 or not cache.is_file():raise ValueError((proc.stderr or proc.stdout or "Office 转换失败")[-1000:])
                self.send_json({"url":"/api/rendered?id="+name});return
            except Exception as e:self.send_json({"error":str(e)},400);return
        if u.path=="/api/rendered":
            name=parse_qs(u.query).get("id",[""])[0]
            if not re.fullmatch(r"[a-f0-9]{64}\.pdf",name):self.send_json({"error":"非法缓存标识"},400);return
            p=PREVIEWS/name
            if not p.exists():self.send_json({"error":"缓存不存在"},404);return
            b=p.read_bytes()
            self.send_response(200);self.send_header("Content-Type","application/pdf")
            self.send_header("Content-Length",str(len(b)));self.send_header("X-Content-Type-Options","nosniff")
            self.end_headers();self.wfile.write(b);return
        return super().do_GET()
    def do_POST(self):
        u=urlparse(self.path)
        if u.path.startswith("/ext/"):
            if not secrets.compare_digest(self.headers.get("X-Bridge-Key",""),KEY):self.send_json({"error":"配对密钥无效"},403);return
        elif not self.allowed_origin():self.send_json({"error":"跨站请求被拦截"},403);return
        if u.path not in {"/api/create-task","/api/apply","/api/revert","/api/retry","/api/validate","/api/manual-result","/api/delete-task","/api/clear-tasks","/ext/event","/ext/result"}:
            return super().do_POST()
        try:
            n=int(self.headers.get("Content-Length","0"))
            if n>220000:raise ValueError("请求过大")
            d=json.loads(self.rfile.read(n) or b"{}")
            if not isinstance(d,dict):raise ValueError("输入格式错误")
            if u.path=="/api/create-task":self.send_json({"task":make_task(d)});return
            if u.path=="/api/apply":self.send_json({"task":apply(str(d.get("id","")))});return
            if u.path=="/api/revert":self.send_json({"task":undo(str(d.get("id","")))});return
            if u.path=="/api/delete-task":
                tid=str(d.get("id",""))
                with LOCK:
                    if tid in TASKS:
                        del TASKS[tid]
                        save()
                self.send_json({"success":True});return
            if u.path=="/api/clear-tasks":
                with LOCK:
                    active={"queued","claimed","sent","running"}
                    to_delete=[k for k,v in TASKS.items() if v.get("status") not in active]
                    for k in to_delete: del TASKS[k]
                    save()
                self.send_json({"success":True,"cleared":len(to_delete)});return
            if u.path=="/api/retry":
                with LOCK:
                    t=TASKS.get(str(d.get("id","")))
                    if not t or t["status"] not in {"claimed","sent","running","error"}:raise ValueError("无法重新排队")
                    t["status"]="queued";t["updated"]=time.time();t["error"]="";save()
                self.send_json({"task":public(t)});return
            if u.path=="/api/validate":self.send_json(validate_task(str(d.get("id","")),str(d.get("mode","syntax"))));return
            if u.path=="/api/manual-result":
                with LOCK:
                    t=TASKS.get(str(d.get("id","")))
                    if not t:raise ValueError("未找到指定任务")
                    response=str(d.get("text",""))[:160000]
                    if not response.strip():raise ValueError("回复内容为空")
                    t["response"]=response;t["status"]="replied";t["error"]=""
                    parse_patch(t);t["updated"]=time.time();save()
                    self.send_json({"task":public(t)})
                return
            if u.path in {"/ext/event","/ext/result"}:
                with LOCK:
                    t=TASKS.get(str(d.get("id","")))
                    if not t:raise ValueError("任务 ID 不存在")
                    if u.path=="/ext/result":
                        response=str(d.get("text",""))[:160000]
                        if not response.strip():raise ValueError("空回复")
                        t["response"]=response;t["status"]="replied";t["error"]=""
                        parse_patch(t)
                    else:
                        status=str(d.get("status",""))
                        if status in {"sent","running","error"}:t["status"]=status
                        if status=="error":t["error"]=str(d.get("error",""))[:800]
                    t["updated"]=time.time();save()
                    self.send_json({"task":public(t)})
                return
        except Exception as e:self.send_json({"error":str(e)},400)

if __name__=="__main__":
    print("Local AI Workspace V3 running: http://127.0.0.1:8790",flush=True)
    print("Extension:",BASE/"extension",flush=True)
    legacy.ThreadingHTTPServer(("127.0.0.1",8790),Handler).serve_forever()

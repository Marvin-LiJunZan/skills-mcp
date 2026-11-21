# -*- coding: utf-8 -*-
"""Local AI Workspace: read-only project browser with rich file previews."""
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse, parse_qs, unquote, quote
import json, mimetypes, time, threading, csv, io, zipfile, codecs, secrets

ROOT = Path(r"C:\JunzanLi_project").resolve()
BASE = Path(__file__).resolve().parent
QUEUE, REPLIES, LOCK = [], [], threading.Lock()
TEXT_LIMIT = 512 * 1024
MAX_SPECIAL = 40 * 1024 * 1024
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", "dist", "build"}
IMAGE_EXT = {".png",".jpg",".jpeg",".gif",".bmp",".webp",".tif",".tiff",".ico",".svg"}
VIDEO_EXT = {".mp4",".webm",".ogg",".mov",".m4v"}
AUDIO_EXT = {".mp3",".wav",".m4a",".aac",".flac",".oga"}
TEXT_EXT = {".txt",".md",".markdown",".rst",".py",".pyw",".ipynb",".r",".m",".jl",".js",".jsx",".ts",".tsx",".java",".c",".cc",".cpp",".h",".hpp",".cs",".go",".rs",".php",".html",".htm",".css",".scss",".json",".jsonl",".xml",".yaml",".yml",".toml",".ini",".cfg",".conf",".env",".log",".tex",".bib",".sql",".sh",".bash",".bat",".cmd",".ps1",".properties",".dockerfile",".makefile",".cmake",".for",".f90",".inp",".dat",".out",".err",".xyz",".obj",".mtl",".ply",".stl",".las",".dxf"}

def safe_path(rel):
    p = (ROOT / unquote(rel or "")).resolve()
    if p != ROOT and ROOT not in p.parents:
        raise ValueError("路径超出授权项目根目录")
    return p

def human_size(n):
    x=float(n)
    for unit in ["B","KB","MB","GB","TB"]:
        if x<1024 or unit=="TB": return f"{int(x)} B" if unit=="B" else f"{x:.1f} {unit}"
        x/=1024

def enc_text(raw, encoding=None):
    choices = [encoding] if encoding else ["utf-8-sig", "gb18030", "utf-16", "latin-1"]
    for name in choices:
        if not name: continue
        try: return raw.decode(name), name
        except (UnicodeDecodeError, LookupError): pass
    return raw.decode("utf-8", errors="replace"), "utf-8"

def text_chunk(path, offset=0, limit=TEXT_LIMIT, encoding=None):
    size=path.stat().st_size
    offset=max(0,min(int(offset),size))
    limit=max(1024,min(int(limit),1024*1024))
    with path.open("rb") as f:
        f.seek(offset); raw=f.read(limit+8)
    if encoding is None and offset==0:
        _,encoding=enc_text(raw[:min(len(raw),65536)])
    encoding=encoding or "utf-8"
    decoder=codecs.getincrementaldecoder(encoding)(errors="replace")
    content=decoder.decode(raw,final=False)
    tail=decoder.getstate()[0]
    consumed=len(raw)-len(tail)
    next_offset=offset+consumed
    return {"content":content,"encoding":encoding,"size":size,"offset":offset,"next_offset":next_offset,"has_more":next_offset<size}

def preview_file(path, rel, q):
    ext=path.suffix.lower(); size=path.stat().st_size
    common={"path":rel,"name":path.name,"ext":ext,"size":size,"size_human":human_size(size),
            "modified":time.strftime("%Y-%m-%d %H:%M:%S",time.localtime(path.stat().st_mtime))}
    if ext in IMAGE_EXT: return {**common,"kind":"image","url":"/api/raw?path="+quote(rel,safe="/")}
    if ext==".pdf":
        page=max(0,int(q.get("page",["1"])[0])-1)
        result={**common,"kind":"pdf","url":"/api/raw?path="+quote(rel,safe="/"),"page":page+1}
        try:
            import fitz
            with fitz.open(path) as doc:
                result["pages"]=len(doc)
                if len(doc):
                    page=min(page,len(doc)-1); result["page"]=page+1
                    result["text"]=doc[page].get_text("text")[:30000]
        except Exception as e: result["note"]="PDF 可在右侧阅读器查看；文本提取暂不可用："+str(e)
        return result
    if ext in VIDEO_EXT: return {**common,"kind":"video","url":"/api/raw?path="+quote(rel,safe="/")}
    if ext in AUDIO_EXT: return {**common,"kind":"audio","url":"/api/raw?path="+quote(rel,safe="/")}
    if ext in {".docx",".xlsx",".pptx",".zip",".whl",".jar"} and size>MAX_SPECIAL:
        return {**common,"kind":"info","note":"文件较大，已避免一次性载入内存。请下载原文件或先拆分/转换后预览。"}
    if ext==".docx":
        try:
            from docx import Document
            doc=Document(path); lines=[]
            for p in doc.paragraphs:
                if p.text.strip(): lines.append(p.text)
            for ti,table in enumerate(doc.tables,1):
                lines.append(f"\n[表格 {ti}]")
                for row in table.rows: lines.append(" | ".join(c.text.replace("\n"," / ") for c in row.cells))
            return {**common,"kind":"text","content":"\n".join(lines),"encoding":"DOCX 文本提取","has_more":False}
        except Exception as e: return {**common,"kind":"error","error":"DOCX 解析失败："+str(e)}
    if ext==".xlsx":
        try:
            from openpyxl import load_workbook
            wb=load_workbook(path,read_only=True,data_only=True); sheets=wb.sheetnames
            si=max(0,min(int(q.get("sheet",["0"])[0]),len(sheets)-1))
            ws=wb[sheets[si]]; max_rows=max(1,min(int(q.get("rows",["500"])[0]),1000)); max_cols=max(1,min(int(q.get("cols",["80"])[0]),120))
            rows=[]
            for row in ws.iter_rows(min_row=1,max_row=max_rows,max_col=max_cols,values_only=True):
                rows.append([cell.isoformat() if hasattr(cell,"isoformat") else cell for cell in row])
            dims=f"{ws.max_row} × {ws.max_column}"; truncated=ws.max_row>max_rows or ws.max_column>max_cols
            wb.close()
            return {**common,"kind":"table","sheets":sheets,"sheet_index":si,"sheet_name":sheets[si],"rows":rows,"truncated":truncated,"dimensions":dims}
        except Exception as e: return {**common,"kind":"error","error":"XLSX 解析失败："+str(e)}
    if ext==".pptx":
        try:
            from pptx import Presentation
            prs=Presentation(path); slides=[]
            for i,slide in enumerate(prs.slides,1):
                parts=[]
                for shape in slide.shapes:
                    if getattr(shape,"has_text_frame",False) and shape.text.strip(): parts.append(shape.text.strip())
                    if getattr(shape,"has_table",False):
                        for row in shape.table.rows: parts.append(" | ".join(c.text for c in row.cells))
                slides.append({"slide":i,"text":"\n".join(parts)})
            return {**common,"kind":"slides","slides":slides,"slide_count":len(slides)}
        except Exception as e: return {**common,"kind":"error","error":"PPTX 解析失败："+str(e)}
    if ext==".json" and size<=MAX_SPECIAL:
        try:
            obj=json.loads(path.read_text(encoding="utf-8-sig"))
            return {**common,"kind":"json","data":obj}
        except Exception:
            pass
    if ext in {".csv",".tsv"}:
        try:
            with path.open("rb") as f: raw=f.read(min(size,MAX_SPECIAL))
            text,encoding=enc_text(raw); rows=list(csv.reader(io.StringIO(text),delimiter="\t" if ext==".tsv" else ","))
            cap=1000
            return {**common,"kind":"table","rows":rows[:cap],"truncated":len(rows)>cap or size>MAX_SPECIAL,"encoding":encoding,"row_count_read":len(rows)}
        except Exception as e: return {**common,"kind":"error","error":"CSV/TSV 解析失败："+str(e)}
    if ext==".ipynb":
        try:
            obj=json.loads(path.read_text(encoding="utf-8-sig")); cells=[]
            for i,c in enumerate(obj.get("cells",[]),1):
                src="".join(c.get("source",[])) if isinstance(c.get("source"),list) else c.get("source","")
                cells.append({"cell":i,"type":c.get("cell_type","code"),"source":src[:20000]})
            return {**common,"kind":"notebook","cells":cells,"cell_count":len(cells)}
        except Exception as e: return {**common,"kind":"error","error":"Notebook 解析失败："+str(e)}
    if ext in {".zip",".whl",".jar"}:
        try:
            with zipfile.ZipFile(path) as z:
                infos=z.infolist()[:1500]
                return {**common,"kind":"archive","entries":[{"name":i.filename,"size":i.file_size,"compressed":i.compress_size} for i in infos],"entry_count":len(z.infolist())}
        except Exception as e: return {**common,"kind":"error","error":"压缩包读取失败："+str(e)}
    if ext==".mat":
        try:
            from scipy.io import loadmat
            data=loadmat(path); vars=[]
            for k,v in data.items():
                if not k.startswith("__"): vars.append({"name":k,"shape":list(getattr(v,"shape",[])),"dtype":str(getattr(v,"dtype","")),"preview":str(v.reshape(-1)[:20])[:500]})
            return {**common,"kind":"json","data":{"variables":vars}}
        except Exception as e: return {**common,"kind":"info","note":"MAT 文件暂不能解析（可能为 MATLAB v7.3/HDF5）","error":str(e)}
    if ext in {".npy",".npz"}:
        try:
            import numpy as np
            a=np.load(path,allow_pickle=False)
            if ext==".npy": return {**common,"kind":"json","data":{"shape":list(a.shape),"dtype":str(a.dtype),"preview":a.reshape(-1)[:30].tolist()}}
            return {**common,"kind":"json","data":{"arrays":[{"name":k,"shape":list(a[k].shape),"dtype":str(a[k].dtype)} for k in a.files]}}
        except Exception as e: return {**common,"kind":"info","note":"NumPy 文件无法解析："+str(e)}
    if ext in {".parquet",".feather"}:
        try:
            import pandas as pd
            df=pd.read_parquet(path) if ext==".parquet" else pd.read_feather(path)
            return {**common,"kind":"table","columns":list(df.columns),"rows":df.head(500).where(df.notna(),None).values.tolist(),"dimensions":list(df.shape),"truncated":len(df)>500}
        except Exception as e: return {**common,"kind":"info","note":"Parquet/Feather 预览需要 pyarrow 或兼容引擎；可下载原文件。","error":str(e)}
    if ext in {".doc",".xls",".ppt",".odt",".ods",".odp",".dwg",".opju",".odb",".dcm",".dicom"}:
        return {**common,"kind":"info","note":"这是专有或旧版二进制格式，当前环境没有对应解析器。可下载原文件，或先用原软件另存为 DOCX/XLSX/PPTX/PDF/CSV。"}
    if ext in TEXT_EXT or ext=="":
        data=text_chunk(path,int(q.get("offset",["0"])[0]),int(q.get("limit",[str(TEXT_LIMIT)])[0]),q.get("encoding",[None])[0])
        return {**common,"kind":"text",**data}
    if size<=2*1024*1024:
        raw=path.read_bytes()
        if b"\x00" not in raw[:4096]:
            txt,enc=enc_text(raw); sample=txt[:10000]
            if sum(ch.isprintable() or ch in "\r\n\t" for ch in sample)/max(1,len(sample))>.85:
                return {**common,"kind":"text","content":txt,"encoding":enc,"has_more":False}
    return {**common,"kind":"info","note":"暂不支持直接预览此二进制格式。可下载原文件，或转换为 PDF/CSV/文本格式后查看。"}

class Handler(BaseHTTPRequestHandler):
    protocol_version="HTTP/1.1"
    def log_message(self,*args): pass
    def allowed_origin(self):
        origin=self.headers.get("Origin")
        return not origin or origin in {"http://127.0.0.1:8790","http://localhost:8790"}
    def send_json(self,obj,status=200):
        body=json.dumps(obj,ensure_ascii=False,default=str).encode("utf-8")
        self.send_response(status); self.send_header("Content-Type","application/json; charset=utf-8")
        self.send_header("Content-Length",str(len(body))); self.send_header("Cache-Control","no-store"); self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        if not self.allowed_origin(): self.send_error(403); return
        u=urlparse(self.path); q=parse_qs(u.query)
        if u.path=="/":
            b=(BASE/"index.html").read_bytes(); self.send_response(200); self.send_header("Content-Type","text/html; charset=utf-8"); self.send_header("Content-Length",str(len(b))); self.end_headers(); self.wfile.write(b); return
        if u.path=="/api/status":
            self.send_json({"ok":True,"root":str(ROOT),"features":["text-pagination","pdf","docx","xlsx","pptx","csv","tsv","ipynb","images","audio","video","zip","mat","npy","npz"]}); return
        if u.path=="/api/tree":
            rel=q.get("path",[""])[0]
            try:
                p=safe_path(rel)
                if not p.is_dir(): raise ValueError("不是目录")
                entries=[]
                for x in sorted(p.iterdir(),key=lambda z:(not z.is_dir(),z.name.lower())):
                    if x.is_dir() and x.name in SKIP_DIRS: continue
                    try:
                        st=x.stat(); entries.append({"name":x.name,"path":str(x.relative_to(ROOT)).replace("\\","/"),"dir":x.is_dir(),"size":st.st_size if x.is_file() else 0,"size_human":human_size(st.st_size) if x.is_file() else ""})
                    except OSError: pass
                    if len(entries)>=1000: break
                self.send_json({"root":str(ROOT),"path":rel,"entries":entries}); return
            except Exception as e: self.send_json({"error":str(e)},400); return
        if u.path=="/api/preview":
            rel=q.get("path",[""])[0]
            try:
                p=safe_path(rel)
                if not p.is_file(): raise ValueError("不是文件")
                self.send_json(preview_file(p,rel,q)); return
            except Exception as e: self.send_json({"error":str(e)},400); return
        if u.path in {"/api/raw","/api/download"}:
            rel=q.get("path",[""])[0]
            try: p=safe_path(rel)
            except Exception as e: self.send_json({"error":str(e)},400); return
            if not p.is_file(): self.send_error(404); return
            size=p.stat().st_size; start,end=0,size-1; rng=self.headers.get("Range")
            if rng:
                try:
                    unit,vals=rng.split("=",1); a,b=vals.split("-",1)
                    if unit!="bytes": raise ValueError()
                    if a=="": start=max(0,size-int(b))
                    else: start=int(a)
                    if b and a: end=min(int(b),size-1)
                    if start>end or start>=size: raise ValueError()
                except Exception: self.send_error(416); return
            length=max(0,end-start+1); ctype=mimetypes.guess_type(p.name)[0] or "application/octet-stream"
            if p.suffix.lower()==".svg": ctype="image/svg+xml"
            self.send_response(206 if rng else 200); self.send_header("Content-Type",ctype)
            self.send_header("Accept-Ranges","bytes"); self.send_header("Content-Length",str(length))
            disposition="attachment" if u.path=="/api/download" else "inline"
            self.send_header("Content-Disposition",f"{disposition}; filename*=UTF-8''{quote(p.name)}")
            if rng: self.send_header("Content-Range",f"bytes {start}-{end}/{size}")
            self.send_header("X-Content-Type-Options","nosniff")
            if p.suffix.lower() in {".html",".htm",".svg",".xml",".xhtml"}:
                self.send_header("Content-Security-Policy","sandbox; default-src 'none'; style-src 'unsafe-inline'")
            self.end_headers()
            if self.command!="HEAD":
                with p.open("rb") as f:
                    f.seek(start); remain=length
                    while remain:
                        chunk=f.read(min(1024*1024,remain))
                        if not chunk: break
                        self.wfile.write(chunk); remain-=len(chunk)
            return
        self.send_error(404)
    def do_HEAD(self):
        self.command="HEAD"; self.do_GET()
    def do_POST(self):
        if not self.allowed_origin(): self.send_error(403); return
        try: body=json.loads(self.rfile.read(int(self.headers.get("Content-Length","0"))) or b"{}")
        except Exception: self.send_json({"error":"JSON 格式错误"},400); return
        if self.path=="/api/task":
            task={"id":secrets.token_hex(6),"prompt":str(body.get("prompt",""))[:12000],"created":time.time()}
            if not task["prompt"].strip(): self.send_json({"error":"任务内容为空"},400); return
            with LOCK: QUEUE.append(task)
            self.send_json({"success":True,"task":task}); return
        if self.path=="/bridge/next":
            with LOCK: task=QUEUE.pop(0) if QUEUE else None
            self.send_json({"task":task}); return
        if self.path=="/bridge/reply":
            with LOCK: REPLIES.append({"text":str(body.get("text",""))[:50000],"time":time.time()})
            self.send_json({"success":True}); return
        self.send_error(404)

if __name__=="__main__":
    print("Local AI Workspace running at http://127.0.0.1:8790",flush=True)
    print("Read-only project root:",ROOT,flush=True)
    ThreadingHTTPServer(("127.0.0.1",8790),Handler).serve_forever()

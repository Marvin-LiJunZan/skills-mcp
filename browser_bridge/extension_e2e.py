# -*- coding: utf-8 -*-
"""Extension + local agent integration in isolated Chrome profile with mocked Gemini HTML."""
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen,Request
from urllib.parse import urlencode
import json,time
from playwright.sync_api import sync_playwright

BASE=Path(__file__).resolve().parent
PORT="http://127.0.0.1:8790"
CHROME=r"C:\Program Files\Google\Chrome\Application\chrome.exe"
def call(route,body=None):
    req=Request(PORT+route,data=json.dumps(body).encode() if body is not None else None,headers={"Content-Type":"application/json"})
    with urlopen(req,timeout=12) as f:return json.loads(f.read().decode("utf-8"))

MOCK="""<!doctype html><html><body>
<div role="textbox" contenteditable="true" style="min-height:80px;border:1px solid #888"></div>
<button id="send" aria-label="Send message">Send</button>
<model-response>Prior model response</model-response>
<script>
document.querySelector('#send').addEventListener('click', ()=>{
 window.sentPrompt=document.querySelector('[contenteditable]').innerText;
 setTimeout(()=>{document.querySelector('model-response').textContent='Complete Gemini reply passed through the real Chrome extension and local backend.'},1200);
});
</script></body></html>"""
with TemporaryDirectory(prefix="bridge_chrome_") as profile:
    ext=str(BASE/"extension")
    with sync_playwright() as pw:
        ctx=pw.chromium.launch_persistent_context(profile,channel="chromium",headless=True,
            args=["--no-sandbox","--disable-gpu","--disable-extensions-except="+ext,"--load-extension="+ext])
        try:
            ctx.route("https://gemini.google.com/**",lambda route:route.fulfill(status=200,content_type="text/html",body=MOCK))
            page=ctx.new_page();page.goto("https://gemini.google.com/app",wait_until="domcontentloaded",timeout=20000)
            page.locator("#send").wait_for(timeout=10000)
            for n in range(40):
                if ctx.service_workers:break
                time.sleep(.25)
            if not ctx.service_workers:raise RuntimeError("Chrome headless did not load extension service worker")
            worker=ctx.service_workers[0]
            key=call("/api/pair")["key"]
            saved=worker.evaluate("""async key=>{
                const tabs=await chrome.tabs.query({url:'https://gemini.google.com/*'});
                if(!tabs.length) throw Error('No Gemini mock tab visible');
                await chrome.storage.local.set({key:key,enabled:true,tabId:tabs[0].id,lastError:''});
                return {tabId:tabs[0].id};
            }""",key)
            print("PASS extension loaded and paired to mock Gemini tab",saved,flush=True)
            task=call("/api/create-task",{"instruction":"Please answer this model integration test."})["task"]
            tid=task["id"]
            result=worker.evaluate("""async id=>await tick(id)""",saved["tabId"])
            print("worker_tick",result,flush=True)
            for i in range(55):
                time.sleep(1)
                detail=call("/api/task-detail?id="+tid)["task"]
                if detail["status"] in {"replied","review","error"}:break
            if detail["status"] not in {"replied","review"}:
                raise RuntimeError("Task not completed: "+str(detail))
            if "real Chrome extension" not in detail["response"]:
                raise RuntimeError("Wrong response: "+detail["response"][:300])
            print("PASS real Chrome extension dispatched prompt, detected reply, sent it to local backend",flush=True)
            duplicate=call("/api/create-task",{"instruction":"Second identical reply test"})["task"]
            worker.evaluate("""async id=>await tick(id)""",saved["tabId"])
            for n in range(35):
                time.sleep(1)
                duplicate_result=call("/api/task-detail?id="+duplicate["id"])["task"]
                if duplicate_result["status"] in {"replied","review","error"}:break
            if duplicate_result["status"]!="replied":raise RuntimeError("Duplicate response monitoring failed: "+str(duplicate_result))
            print("PASS identical consecutive model responses handled",flush=True)
        finally:
            ctx.close()
print("EXTENSION_E2E_COMPLETE",flush=True)

# -*- coding: utf-8 -*-
"""Browser UI and Gemini DOM adapter integration smoke tests using isolated headless Chrome."""
from pathlib import Path
import json
from playwright.sync_api import sync_playwright

BASE=Path(__file__).resolve().parent
URL="http://127.0.0.1:8790/"
CHROME=r"C:\Program Files\Google\Chrome\Application\chrome.exe"

def check(x, title):
    if not x: raise RuntimeError("FAIL "+title)
    print("PASS "+title,flush=True)

with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=CHROME,headless=True,args=["--no-sandbox","--disable-gpu"])
    try:
        page=browser.new_page(viewport={"width":1560,"height":950})
        errors=[]
        page.on("pageerror",lambda exc:errors.append(str(exc)))
        page.goto(URL,wait_until="domcontentloaded",timeout=20000)
        page.locator("#tree .node").first.wait_for(timeout=10000)
        check("Local AI Workspace" in page.title(),"real Chrome renders workspace")
        page.locator(".node[title='skills_mcp']").click()
        page.locator(".node[title='skills_mcp/browser_bridge']").click()
        page.locator(".node[title='skills_mcp/browser_bridge/README.md']").click()
        page.wait_for_function("document.querySelector('#viewer').innerText.includes('Local AI Workspace')",timeout=10000)
        check("Local AI Workspace" in page.locator("#viewer").inner_text(),"file tree / read / text preview works")
        check("复制配对码" in page.locator("body").inner_text(),"extension pairing controls rendered")
        check(len(errors)==0,"workspace has no browser JavaScript exceptions: "+str(errors[:2]))
        page.close()

        # A mock Gemini DOM verifies messaging, input, button click, reply detection.
        test=browser.new_page()
        test.set_content("""<div role="textbox" contenteditable="true" style="padding:12px;border:1px solid black"></div>
        <button id="submit" aria-label="Send message">Send</button>
        <model-response>Previous unrelated answer</model-response>""")
        test.evaluate("""() => {
            window.__events = []; window.__listener = null;
            window.chrome = window.chrome || {};
            window.chrome.runtime = {
                onMessage:{addListener(fn){window.__listener = fn}},
                sendMessage:async m => {
                    window.__events.push(m);
                    return {success:true};
                }
            };
            document.querySelector('#submit').addEventListener('click', () => {
                window.__clicked=true;
                setTimeout(() => {
                    document.querySelector('model-response').textContent =
                      'Here is the requested analysis and a complete code edit example with valid old and new text.';
                }, 900);
            });
        }""")
        test.add_script_tag(path=str(BASE/"extension"/"content.js"))
        ready=test.evaluate("""() => new Promise(done=>window.__listener({type:'PING'},null,done))""")
        check(ready["ready"] and not ready["busy"],"Gemini content script detects editor")
        task={"id":"mock123","prompt":"Please review this code file and suggest changes."}
        ack=test.evaluate("""t => new Promise(done=>window.__listener({type:'RUN',task:t},null,done))""",task)
        check(ack.get("accepted"),"Gemini extension accepts task")
        test.wait_for_function("""() => window.__events.some(e=>e.type==='RESULT')""",timeout=18000)
        result=test.evaluate("""() => ({clicked:window.__clicked,content:document.querySelector('[contenteditable]').innerText,events:window.__events})""")
        check(result["clicked"] and "review this code" in result["content"],"Gemini adapter enters prompt and sends")
        replies=[e for e in result["events"] if e["type"]=="RESULT"]
        check(replies[0]["id"]=="mock123" and "complete code edit" in replies[0]["text"],"Gemini adapter detects and returns completed reply")
        test.close()
    finally:browser.close()
print("BROWSER_SMOKE_COMPLETE",flush=True)

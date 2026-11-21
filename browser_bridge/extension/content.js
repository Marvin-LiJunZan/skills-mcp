// Gemini UI adapter with HUD badge, robust editor injection & comprehensive selectors.
let busy = false;
const sleep = ms => new Promise(resolve => setTimeout(resolve, ms));

// UI HUD for live feedback on Gemini page
function updateHUD(text, type = "idle") {
  let hud = document.getElementById("skills-mcp-hud");
  if (!hud) {
    hud = document.createElement("div");
    hud.id = "skills-mcp-hud";
    hud.style.cssText = "position:fixed;bottom:20px;right:24px;z-index:999999;font:12px/1.4 system-ui,sans-serif;background:#131c2b;color:#e6f0fd;border:1px solid #354a6b;border-radius:20px;padding:6px 14px;box-shadow:0 4px 18px rgba(0,0,0,0.45);display:flex;align-items:center;gap:8px;pointer-events:auto;transition:all .2s ease;max-width:320px;";
    const dot = document.createElement("span");
    dot.id = "skills-mcp-hud-dot";
    dot.style.cssText = "width:8px;height:8px;border-radius:50%;background:#4cc7aa;display:inline-block;flex-shrink:0;";
    const label = document.createElement("span");
    label.id = "skills-mcp-hud-text";
    label.textContent = "Skills-MCP Bridge 已就绪";
    hud.append(dot, label);
    document.body.appendChild(hud);
  }
  const dot = document.getElementById("skills-mcp-hud-dot");
  const label = document.getElementById("skills-mcp-hud-text");
  if (label) label.textContent = text;
  if (dot) {
    if (type === "busy") dot.style.background = "#f4b042";
    else if (type === "success") dot.style.background = "#4cc7aa";
    else if (type === "error") dot.style.background = "#ff6b6b";
    else dot.style.background = "#4ca5ff";
  }
}

const selectors = [
  "rich-textarea div[contenteditable='true']",
  "rich-textarea [contenteditable='true']",
  "div.ql-editor[contenteditable='true']",
  "div[contenteditable='true'][role='textbox']",
  "[data-placeholder][contenteditable='true']",
  "div[contenteditable='true']",
  "textarea[placeholder]",
  "textarea"
];

const responses = [
  "message-content",
  "model-response",
  "[data-test-id='model-response']",
  "[data-message-author-role='model']",
  ".model-response-text",
  ".response-container .markdown",
  "response-container"
];

function getEditor() {
  for (const sel of selectors) {
    const nodes = Array.from(document.querySelectorAll(sel));
    const e = nodes.find(n => n.getClientRects().length && !n.closest("[aria-hidden='true']"));
    if (e) return e;
  }
  return null;
}

function responseNodes() {
  for (const sel of responses) {
    const nodes = Array.from(document.querySelectorAll(sel));
    if (nodes.length) return nodes;
  }
  return [];
}

function responseText() {
  const nodes = responseNodes();
  return nodes.length ? (nodes[nodes.length - 1].innerText || nodes[nodes.length - 1].textContent || "").trim() : "";
}

function generationActive() {
  const stopSelectors = [
    "button[aria-label*='Stop response']",
    "button[aria-label*='Stop generating']",
    "button[aria-label*='停止生成']",
    "button[aria-label*='停止回答']",
    "button[data-test-id='stop-button']",
    "button[aria-label='Stop']",
    "button[mattooltip*='停止']"
  ];
  const hasStop = stopSelectors.some(s => Array.from(document.querySelectorAll(s)).some(e => e.getClientRects().length));
  if (hasStop) return true;
  const spinners = [".sparkle-container", "mat-progress-spinner", ".loading-indicator"];
  return spinners.some(s => Array.from(document.querySelectorAll(s)).some(e => e.getClientRects().length));
}

async function fillPrompt(prompt) {
  const el = getEditor();
  if (!el) throw new Error("未定位到 Gemini 输入框，可能网页结构已更新。");
  el.focus();
  if (el.tagName === "TEXTAREA" || el.tagName === "INPUT") {
    const descriptor = Object.getOwnPropertyDescriptor(el.tagName === "TEXTAREA" ? HTMLTextAreaElement.prototype : HTMLInputElement.prototype, "value");
    descriptor.set.call(el, prompt);
    el.dispatchEvent(new Event("input", {bubbles: true}));
    el.dispatchEvent(new Event("change", {bubbles: true}));
  } else {
    const sel = window.getSelection();
    const range = document.createRange();
    range.selectNodeContents(el);
    if (sel) {sel.removeAllRanges();sel.addRange(range);}
    document.execCommand("insertText", false, prompt);
    if (!el.innerText || !el.innerText.trim()) {
      el.textContent = prompt;
      el.dispatchEvent(new InputEvent("beforeinput", {bubbles: true, inputType: "insertText", data: prompt}));
      el.dispatchEvent(new InputEvent("input", {bubbles: true, inputType: "insertText", data: prompt}));
    } else {
      el.dispatchEvent(new Event("input", {bubbles: true}));
    }
  }
  await sleep(600);
  return el;
}

function sendButton() {
  const candidates = [
    "button[aria-label*='Send message']",
    "button[aria-label*='Send prompt']",
    "button[aria-label*='Send']",
    "button[aria-label*='发送消息']",
    "button[aria-label*='发送提示词']",
    "button[aria-label*='发送']",
    "button[aria-label*='提交']",
    "button.send-button",
    "button[data-test-id='send-button']",
    "button[mattooltip*='Send']",
    "button[mattooltip*='发送']",
    "button[title*='Send']"
  ];
  for (const s of candidates) {
    const e = Array.from(document.querySelectorAll(s)).find(x =>
      x.getClientRects().length && !x.disabled && x.getAttribute("aria-disabled") !== "true" && !x.classList.contains("disabled")
    );
    if (e) return e;
  }
  return null;
}

async function waitForResponse(before, beforeCount, originalNode) {
  const start = Date.now();
  let last = "", changedAt = Date.now(), seen = false, mutated = false;
  const observer = new MutationObserver(() => { mutated = true; });
  if (originalNode) observer.observe(originalNode, {childList: true, characterData: true, subtree: true});
  try {
    while (Date.now() - start < 300000) {
      await sleep(900);
      const elapsed = Math.round((Date.now() - start) / 1000);
      const cur = responseText();
      const newCard = responseNodes().length > beforeCount;
      if (cur && cur.length > 8 && (cur !== before || newCard || mutated)) seen = true;
      if (seen) {
        updateHUD(`Gemini 生成中 (${elapsed}s)...`, "busy");
      } else {
        updateHUD(`等待生成响应 (${elapsed}s)...`, "busy");
      }
      if (!seen) continue;
      if (cur !== last) { last = cur; changedAt = Date.now(); }
      if (cur === last && Date.now() - changedAt > 6500 && !generationActive()) return cur;
    }
    throw new Error("等待 Gemini 回复超时；可手动从网页复制回复。");
  } finally {
    observer.disconnect();
  }
}

async function runTask(task) {
  if (busy) return;
  busy = true;
  updateHUD("正在输入任务...", "busy");
  try {
    const before = responseText();
    const existing = responseNodes();
    const originalNode = existing.length ? existing[existing.length - 1] : null;
    const editor = await fillPrompt(task.prompt);
    
    // Wait for send button to become enabled if disabled
    let btn = null;
    for (let i = 0; i < 6; i++) {
      btn = sendButton();
      if (btn) break;
      await sleep(250);
    }

    if (btn) {
      btn.click();
    } else {
      editor.dispatchEvent(new KeyboardEvent("keydown", {key: "Enter", code: "Enter", bubbles: true, cancelable: true}));
      await sleep(1800);
      if (responseText() === before && !generationActive()) throw new Error("找不到可用的发送按钮。请确认输入框中已填入内容。");
    }
    updateHUD("任务已发送，等待模型响应...", "busy");
    await chrome.runtime.sendMessage({type: "EVENT", id: task.id, status: "sent"});
    const text = await waitForResponse(before, existing.length, originalNode);
    updateHUD("已捕获回复，正在回传本地工作台...", "busy");
    const result = await chrome.runtime.sendMessage({type: "RESULT", id: task.id, text});
    if (result && result.error) throw new Error(result.error);
    updateHUD("✅ 回复已成功同步到工作台", "success");
    setTimeout(() => { if (!busy) updateHUD("Skills-MCP Bridge 已就绪", "idle"); }, 4000);
  } catch (err) {
    updateHUD(`⚠️ ${String(err).slice(0, 40)}`, "error");
    await chrome.runtime.sendMessage({type: "EVENT", id: task.id, status: "error", error: String(err)});
  } finally {
    busy = false;
  }
}

chrome.runtime.onMessage.addListener((m, sender, sendResponse) => {
  if (m.type === "PING") {
    const ready = !!getEditor();
    if (ready) updateHUD("Skills-MCP Bridge 已就绪", "idle");
    sendResponse({ready, busy});
    return;
  }
  if (m.type === "RUN") {
    if (busy) {sendResponse({accepted: false, error: "Gemini 正在处理其他任务"}); return;}
    if (!getEditor()) {sendResponse({accepted: false, error: "找不到 Gemini 输入框"}); return;}
    sendResponse({accepted: true});
    runTask(m.task);
    return;
  }
});

setInterval(() => {
  if (!busy && document.visibilityState !== "hidden") {
    chrome.runtime.sendMessage({type: "POLL"}).catch(() => {});
  }
}, 4000);

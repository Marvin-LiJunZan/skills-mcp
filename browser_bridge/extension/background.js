const BASE = "http://127.0.0.1:8790";
let fetching = false;

async function call(path, data) {
  const cfg = await chrome.storage.local.get({key: ""});
  if (!cfg.key) throw new Error("未配对本地服务");
  const options = {
    method: data === undefined ? "GET" : "POST",
    headers: {"X-Bridge-Key": cfg.key, "Content-Type": "application/json"},
    cache: "no-store"
  };
  if (data !== undefined) options.body = JSON.stringify(data);
  const res = await fetch(BASE + path, options);
  const answer = await res.json();
  if (!res.ok) throw new Error(answer.error || "HTTP " + res.status);
  return answer;
}

async function tick(senderTabId) {
  if (fetching) return {busy: true};
  const cfg = await chrome.storage.local.get({enabled: false, key: "", tabId: null});
  if (!cfg.enabled || !cfg.key || !cfg.tabId || (senderTabId && cfg.tabId !== senderTabId)) return {active: false};
  fetching = true;
  try {
    let tabs;
    try {
      tabs = await chrome.tabs.get(cfg.tabId);
    } catch (e) {
      await chrome.storage.local.set({enabled: false, tabId: null, lastError: "授权的 Gemini 标签页已关闭，请重新启用"});
      return {active: false};
    }
    if (!tabs.url || !tabs.url.startsWith("https://gemini.google.com/")) return {active: false};
    const response = await chrome.tabs.sendMessage(cfg.tabId, {type: "PING"}).catch(() => null);
    if (!response || response.busy || !response.ready) return {busy: true, note: "Gemini 尚未准备好"};
    const found = await call("/ext/claim");
    if (!found.task) return {task: false};
    try {
      const ack = await chrome.tabs.sendMessage(cfg.tabId, {type: "RUN", task: found.task});
      if (!ack || !ack.accepted) throw new Error((ack && ack.error) || "Gemini 标签未接受任务");
      await call("/ext/event", {id: found.task.id, status: "running"});
      return {task: true, id: found.task.id};
    } catch (err) {
      await call("/ext/event", {id: found.task.id, status: "error", error: String(err)});
      return {error: String(err)};
    }
  } catch (err) {
    await chrome.storage.local.set({lastError: String(err)});
    return {error: String(err)};
  } finally {
    fetching = false;
  }
}

chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
  (async () => {
    try {
      if (message.type === "POLL") return tick(sender.tab && sender.tab.id);
      if (message.type === "RUN_NOW") {
        const cfg = await chrome.storage.local.get({tabId: null});
        return tick(cfg.tabId);
      }
      if (message.type === "RESULT") {
        const out = await call("/ext/result", {id: message.id, text: message.text});
        await chrome.storage.local.set({lastResult: message.id, lastError: ""});
        return out;
      }
      if (message.type === "EVENT") {
        const out = await call("/ext/event", {id: message.id, status: message.status, error: message.error || ""});
        return out;
      }
      return {error: "unknown message"};
    } catch (err) {
      await chrome.storage.local.set({lastError: String(err)});
      return {error: String(err)};
    }
  })().then(sendResponse).catch(err => sendResponse({error: String(err)}));
  return true;
});

chrome.alarms.create("geminiPoll", {periodInMinutes: 0.5});
chrome.alarms.onAlarm.addListener(async a => {
  if (a.name === "geminiPoll") {
    const cfg = await chrome.storage.local.get({tabId: null});
    if (cfg.tabId) await tick(cfg.tabId);
  }
});

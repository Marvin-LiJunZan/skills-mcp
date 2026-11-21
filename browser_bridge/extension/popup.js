const $ = id => document.getElementById(id);

async function testConnection(key) {
  try {
    const res = await fetch("http://127.0.0.1:8790/api/pair", {cache: "no-store"});
    if (!res.ok) throw new Error("本地服务返回 HTTP " + res.status);
    const data = await res.json();
    if (key && data.key !== key) {
      return {ok: false, msg: "本地服务正在运行，但配对密钥不匹配！请重新从工作台复制。"};
    }
    return {ok: true, msg: "本地服务连接成功 (端口 8790 正常)"};
  } catch (e) {
    return {ok: false, msg: "无法连接本地工作台 (127.0.0.1:8790)。请先运行「启动本地AI工作台.bat」。"};
  }
}

async function status() {
  const cfg = await chrome.storage.local.get({enabled: false, key: "", tabId: null, lastResult: "", lastError: ""});
  if (cfg.key) $("key").value = cfg.key;
  let text = cfg.enabled ? `状态: 已启用 (标签 ID: ${cfg.tabId})` : "状态: 未启用";
  if (cfg.lastResult) text += `\n最近成功任务: ${cfg.lastResult}`;
  if (cfg.lastError) text += `\n错误: ${cfg.lastError}`;
  $("status").textContent = text;
}

$("test").onclick = async () => {
  const key = $("key").value.trim();
  $("status").textContent = "正在测试连接 127.0.0.1:8790...";
  const res = await testConnection(key);
  $("status").textContent = (res.ok ? "✅ " : "❌ ") + res.msg;
};

$("enable").onclick = async () => {
  const [tab] = await chrome.tabs.query({active: true, currentWindow: true});
  if (!tab || !tab.url || !tab.url.startsWith("https://gemini.google.com/")) {
    $("status").textContent = "❌ 请先切换到 Gemini 网页 (https://gemini.google.com/app)，再点击启用";
    return;
  }
  const key = $("key").value.trim();
  if (!key) {
    $("status").textContent = "❌ 请先输入配对密钥";
    return;
  }
  const test = await testConnection(key);
  if (!test.ok) {
    $("status").textContent = "❌ " + test.msg;
    return;
  }
  await chrome.storage.local.set({key, enabled: true, tabId: tab.id, lastError: ""});
  $("status").textContent = `✅ 已成功启用当前 Gemini 标签 (ID: ${tab.id})！\n现在可回到本地工作台提交任务。`;
};

$("disable").onclick = async () => {
  await chrome.storage.local.set({enabled: false, tabId: null});
  $("status").textContent = "已停止桥接";
};

$("once").onclick = async () => {
  $("status").textContent = "正在尝试领取任务...";
  const x = await chrome.runtime.sendMessage({type: "RUN_NOW"});
  $("status").textContent = "触发结果: " + JSON.stringify(x, null, 2);
};

$("open").onclick = async () => {
  await chrome.tabs.create({url: "http://127.0.0.1:8790"});
};

status();

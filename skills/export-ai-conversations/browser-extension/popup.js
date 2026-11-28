document.getElementById("save").addEventListener("click", async () => {
  const status = document.getElementById("status");
  try {
    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
    const [result] = await chrome.scripting.executeScript({
      target: { tabId: tab.id },
      func: () => {
        const host = location.hostname;
        const sites = [
          { hosts: ["chatgpt.com", "chat.openai.com"], name: "ChatGPT", user: '[data-message-author-role="user"]', assistant: '[data-message-author-role="assistant"]' },
          { hosts: ["gemini.google.com"], name: "Gemini", user: "user-query", assistant: "model-response" },
          { hosts: ["www.doubao.com", "doubao.com"], name: "Doubao", user: '[data-testid="send_message"]', assistant: '[data-testid="receive_message"]' },
          { hosts: ["claude.ai"], name: "Claude", user: '[data-testid="user-message"]', assistant: ".font-claude-response" },
          { hosts: ["www.kimi.com", "kimi.com", "kimi.moonshot.cn"], name: "Kimi", user: ".chat-content-item-user", assistant: ".chat-content-item-assistant" },
          { hosts: ["chat.qwen.ai", "www.qianwen.com", "tongyi.aliyun.com"], name: "Qwen", user: ".user-message", assistant: ".assistant-message" }
        ];
        const site = sites.find((entry) => entry.hosts.includes(host));
        if (!site) throw new Error("请打开支持的 AI 对话网页。");
        const messages = [...document.querySelectorAll(site.user + "," + site.assistant)]
          .map((element) => ({
            role: element.matches(site.user) ? "user" : "assistant",
            content: element.innerText.trim()
          }))
          .filter((message) => message.content);
        if (!messages.some((message) => message.role === "user") ||
            !messages.some((message) => message.role === "assistant")) {
          throw new Error("页面未识别到完整问答。请加载消息，或使用账号导出文件导入。");
        }
        const url = location.origin + location.pathname;
        return {
          platform: site.name,
          id: url,
          title: document.title,
          url,
          captured_at: new Date().toISOString(),
          coverage: "当前网页已加载的消息",
          messages
        };
      }
    });
    const conversation = result.result;
    const blob = new Blob([JSON.stringify(conversation, null, 2)], { type: "application/json" });
    const link = document.createElement("a");
    const url = URL.createObjectURL(blob);
    link.href = url;
    link.download = conversation.platform + "_" + conversation.title.replace(/[\\/:*?"<>|]/g, "_").slice(0, 60) + ".json";
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
    status.textContent = "已保存 " + conversation.messages.length + " 条消息。导入目录为 conversation_imports/" + conversation.platform;
  } catch (error) {
    status.textContent = error.message;
  }
});

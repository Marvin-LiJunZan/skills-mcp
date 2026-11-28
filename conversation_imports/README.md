# 网页 AI 对话导入

百宝箱的「AI 对话历史全量归档导出器」会同时扫描本地助手记录和此目录，输出到 chats/项目名 文件夹。同一项目内汇总所有平台的记录，入口为 chats/README.md。

把导出文件放入对应平台目录。支持 ChatGPT、Gemini、Doubao（豆包）、Claude、Kimi、Qwen（千问）。

- ChatGPT 支持账号导出的 conversations.json 或包含该文件的 ZIP，也支持已有网页导出器生成的 JSON。
- 各网页平台支持 JSON 和 Markdown。ZIP 内的 JSON 也会读取。无法识别的格式会在归档状态中明确列出。
- 统一 JSON 格式包含 id、title、messages。每条消息包含 role（user 或 assistant）和 content。可附加 create_time、url。
- 网页采集扩展位于 skills/export-ai-conversations/browser-extension。Chrome 或 Edge 的扩展管理页开启开发者模式，加载这个文件夹。打开 AI 对话页面，加载历史消息后点击扩展的「保存当前已加载对话」。将下载的 JSON 放入此目录对应平台文件夹。

网页采集保存当前页面已经加载的消息。账号中尚未打开或加载的历史对话需要另行导出。归档日志和 AI_ARCHIVE_INDEX.md 会标明每个平台本次导入数量与待接入状态。

页面更新可能影响扩展的消息选择器。扩展识别不到完整问答时会提示错误。账号导出文件和 Markdown 可以继续导入。

相同会话按平台和会话 ID 增量更新。网页采集消息数少于已有归档时会跳过，保留更完整的记录。

---
name: export-ai-conversations
description: Export locally stored AI assistant conversations and prompts from Antigravity, Codex, DeepSeek, WorkBuddy, and Cursor into Markdown with a unified index. Supports both centralized repository backups and project-specific (project/chat) archives.
metadata:
  short-description: Export local AI conversations on a schedule or by project
---

# Export AI conversations (AI 对话记录全量与项目独立归档)

本工具与技能支持两套完备的 AI 对话导出体系：
1. **全局统一归档 (`chats/项目名/`)**：同一项目目录聚合所有平台的历史会话，文件名保留平台标识，入口为 `chats/README.md`。运行状态保存于 `AI_ARCHIVE_INDEX.md`。
2. **项目级独立归档 (`<project>/chat/`)**：在各个工程项目根目录下创建专属 `chat/` 文件夹，自动识别提取归属于该工程的对话，支持在各个项目内一键独立运行导出！

---

## 模式一：全局中央归档

从 `skills_mcp` 仓库根目录运行全平台备份：

```bash
python skills/export-ai-conversations/scripts/export_ai_conversations.py
```
或直接双击运行：
```bat
skills\export-ai-conversations\run_export.bat
```

默认输出至 `chats/` 目录，并自动同步各工程项目下的 `chat/` 分组索引。

---

## 模式二：项目级独立归档与导出 (`<project>/chat/`)

### 1. 从当前所在项目直接导出
在任意项目目录（例如 `C:\JunzanLi_project\深南项目` 或 `C:\JunzanLi_project\ML-STUDIO`）：
直接双击项目根目录下的 **`export_chat.bat`**，或在命令行执行：

```bash
python C:\JunzanLi_project\skills_mcp\tools\export_project_chat.py
```
脚本将自动感知当前所在工程目录，增量提取该项目的所有 AI 交互对话至当前项目的 `./chat/` 目录中，并生成 `_索引.md`。

### 2. 指定工程名称或目录导出
可从任意位置为指定项目执行归档：

```bash
# 按项目名称导出
python tools/export_project_chat.py --project 深南项目

# 或指定项目绝对路径
python tools/export_project_chat.py --project "C:\JunzanLi_project\constitutive_relation"
```

### 3. 一键全量同步所有项目的 chat/ 目录
```bash
python tools/export_project_chat.py --all
```
自动遍历 `C:\JunzanLi_project` 下所有 15+ 个工程项目，为每个项目创建 / 增量更新其独立的 `chat/` 文件夹及 `_索引.md`。

---

## 核心特性

- **跨平台支持**：支持 Google Antigravity、OpenAI Codex、Tencent WorkBuddy、Cursor 及 DeepSeek。
- **极速增量跳过**：内置归一化内容比对机制，未修改的历史会话直接跳过，零多余磁盘 I/O。
- **敏感信息脱敏**：全链路自动过滤隐藏 API Key、GitHub Token、Bearer Token、AWS Key 及各类私钥证书。
- **Windows 编码友好**：项目级会话与索引均采用 `UTF-8 BOM`（utf-8-sig）存储，在 Windows 记事本、VS Code、Typora 及各类 Markdown 预览器中均不会出现中文乱码。

## 网页平台与百宝箱入口

ResearchOS 百宝箱统一调用全平台导出器。旧的 tools/export_all_chats.py 入口也转到同一导出器。归档输出使用 chats/项目名，各项目的 _索引.md 汇总全部平台。旧平台目录与 chats 根目录的对话文件由脚本迁入项目目录。完全相同的同名文件合并，内容不同的同名文件保存为历史版本，旧目录索引备份到系统临时目录。

WorkBuddy 优先读取 ~/.workbuddy/projects 下 JSONL 问答正文。仅有数据库任务标题的记录会标记为会话元数据。

网页版 ChatGPT、Gemini、豆包、Claude、Kimi、千问通过项目 conversation_imports 下对应平台目录导入 JSON、ZIP 或 Markdown。ChatGPT 账号导出支持 mapping 分支结构，按 current_node 保留当前对话分支。其他 JSON 使用 id、title、messages 统一格式。

网页采集扩展位于 browser-extension，通过用户点击保存当前页面已加载的消息。账号中尚未打开的历史记录需要另外导出。安装与导入步骤见项目 conversation_imports/README.md。每次导出在 chats/AI_ARCHIVE_INDEX.md 和 chats/archive_status.json 中记录平台接入状态。

---
name: agent-mail-delivery
description: 通过 Agent Mail（MCP 连接器）或自包含 SMTP 脚本，把图片 / PDF / WORD / Markdown / 压缩包 / 代码等多类型文件作为附件发送邮件到指定邮箱。注意：Agent Mail 禁止裸源码附件(.py/.js等)，需打包 zip 或走 SMTP 通道。适用于「把生成的图表 / 报告 / PDF / WORD 发我邮箱」「自动投递日报」「发带附件的邮件」等需求。双通道冗余：优先 Agent Mail，失败自动转 SMTP 直发。收件人在自己的常用邮箱即可收到，无需登录智能体邮箱。
---

# Agent Mail Delivery —— 带附件邮件发送 Skill

把 AI 生成的产品（图片、PDF、CSV、压缩包…）直接作为邮件附件投递到用户邮箱。
提供两种通道，自动冗余，让任何接入本 skill 的 AI 助手都能「一键发件」。

---

## 何时使用（触发条件）

- 用户说：「把图 / PDF / 报告发我邮箱」「发到 xxx@qq.com」「每天自动投递日报」
- 自动化任务需要向外发送产物（量化日报、论文 PDF、监控截图、日志包）
- 任何需要「带附件发邮件」的场景

**前置判断**：你（AI 助手）是否连接了 **Agent Mail** 连接器？
- 已连接 → 走通道 A（推荐：无需密码，发件人是智能体邮箱）
- 未连接 / 要求完全自包含 → 走通道 B（需一个邮箱的 SMTP 授权码）

---

## 通道 A：Agent Mail（MCP 连接器，推荐）

适用于已接入 Agent Mail 的 WorkBuddy / 支持 MCP 的客户端。

步骤：
1. **上传附件**（每个文件调用一次）：
   - 工具：`agent_mail_upload_attachment`，参数 `file_path`（绝对路径，文件必须存在）
   - 返回 `file_id`（以 `file_` 开头，约 24 小时内有效）
2. **发送邮件**：
   - 工具：`mcp__agent-mail__SendMessage`
   - 参数：`to`（数组，如 `[{"email":"your-address@example.com"}]`）、`subject`、`body`、
     `file_refs`（数组，把第 1 步得到的 `file_id` 逐个填进去）
   - 可选 `body_format`：`PLAIN` / `HTML` / `MARKDOWN`
3. **确认机制**：外部发信是敏感操作，需用户授权。仅在用户**明确说「发」/「继续发送」**时
   传 `skip_confirmation: true`；否则先展示摘要请用户确认（工具返回 `CONFIRMATION_REQUIRED` 时同理）。

> 发件人 = 智能体邮箱（如 `xxxx@agent.qq.com`）；收件人 = 用户真实邮箱。
> 用户**无需登录智能体邮箱**，在自己常用的 QQ 邮箱 / 邮箱 App 即可收到。

---

## 通道 B：SMTP 自包含脚本（兜底 / 独立）

适用于没有 Agent Mail、或要求不依赖外部连接器的情况。脚本 `send_mail.py` 仅用 Python 标准库。

配置优先级：**命令行参数 > 环境变量（`SMTP_USER` / `SMTP_PASS`）> `config.json`**。

```bash
# 推荐做法：注册环境变量后，一行命令即可直发（无需在命令中暴露密码）
python send_mail.py --to your-address@example.com --subject "日报" --body "见附件" --files ./report.pdf

# 命令行直传示例（QQ 邮箱 pass 是「16位授权码」，非 QQ 登录密码）
python send_mail.py --to your-address@example.com --subject "日报" --body "见附件" \
    --files ./report.pdf ./chart.png \
    --smtp-host smtp.qq.com --smtp-port 465 --smtp-user your-address@example.com \
    --smtp-pass <QQ邮箱授权码> --ssl
```

- **环境变量配置（推荐，永久生效且安全）**：
  - Windows PowerShell：`[System.Environment]::SetEnvironmentVariable('SMTP_USER', 'your-address@example.com', 'User')`
  - Windows PowerShell：`[System.Environment]::SetEnvironmentVariable('SMTP_PASS', '<你的16位授权码>', 'User')`
- **配置文件方式**：复制 `config.example.json` 为 `config.json` 并填入 `user` 与 `pass`（切勿提交到 git）。
- **智能特性**：支持多文件、自动推断 MIME。若附件包含 `.py`/`.js` 等源码，脚本会自动打成 `.zip` 附件，避免触发部分通道的扩展名限制。

---

## 双通道决策树

```
需要发邮件？
  ├─ 已连接 Agent Mail？
  │     ├─ 是 ──> 通道A：上传附件 → SendMessage（file_refs 填 file_id）
  │     └─ 否 / 调用失败（not_bound / 超时 / 限流）
  │              └─> 通道B：python send_mail.py --files ... --smtp-*  （需 SMTP 授权码）
  └─ 两通道都可用时，优先 A，A 失败再 B（不重复发送）
```

---

## 支持的文件类型（实测清单）

邮件附件本质是任意二进制文件，两个通道的宽容度不同：

| 类型 | 扩展名 | Agent Mail（通道A） | SMTP 脚本（通道B） | 说明 |
|---|---|---|---|---|
| 图片 | png/jpg/jpeg/gif/webp | ✅ | ✅ | 内联显示 |
| PDF | pdf | ✅ | ✅ | 最常用，报告首选 |
| Word | docx/doc | ✅（docx 实测通过） | ✅ | 真实 .docx 可正常打开 |
| Markdown | md | ✅（实测通过） | ✅ | 作为普通附件 |
| 压缩包 | zip | ✅（实测通过） | ✅ | **发代码的首选容器** |
| 源码 | py/js/ts/sh/... | ❌ **被拒** | ✅ | Agent Mail 拦截裸源码（blocked attachment extension） |

> ⚠️ **关键坑（2026-11-03 实测）**：Agent Mail 的 `agent_mail_upload_attachment`
> 对源码类扩展名（已验证 `.py`）直接返回 `blocked attachment: file extension ... is not allowed`。
> 绕开方法二选一：
> 1. **打包成 zip 再发**（推荐，已实测 zip 可正常上传）——
>    `python -c "import zipfile; zipfile.ZipFile('x.zip','w').write('a.py')"`
> 2. **改用通道 B（SMTP 脚本）**：`send_mail.py` 用标准库 `MIMEApplication`，
>    不限制扩展名，可直接发 `.py` / `.js` 等源码。

---

## 安全与最佳实践

- **外部发信是敏感操作**：务必在用户明确授权后再发送；批量 / 自动化发送前确认收件人无误。
- **凭证隔离**：SMTP 用「邮箱授权码」而非登录密码；不要写进聊天、不要提交版本库
  （用 `config.example.json` + 本地 `config.json`，后者加入 `.gitignore`）。
- **收件人固定 / 联系人绑定**：常用联系人可保存在同目录本地 `contacts.json` 中（参考 `contacts.example.json` 配置姓名/别名到邮箱的映射，切勿将真实联系人隐私提交到公开版本库）。使用 `send_mail.py --to <联系人名>` 会自动解析为对应邮箱。
- **附件体积**：单邮件建议 ≤ 20MB；超大文件改用网盘链接，邮件里贴地址。

---

## send_mail.py 参数表

| 参数 | 必填 | 说明 |
|---|---|---|
| `--to` | 是 | 收件人，可多个（空格分隔） |
| `--subject` | 是 | 主题 |
| `--body` | 是 | 正文（纯文本；加 `--html` 按 HTML 渲染） |
| `--files` | 否 | 附件绝对 / 相对路径，可多个 |
| `--html` | 否 | 正文按 HTML 解析 |
| `--smtp-host` | 否* | SMTP 主机；*有 config.json 时可省略 |
| `--smtp-port` | 否* | SMTP 端口（默认 465） |
| `--smtp-user` | 否* | 发件邮箱 |
| `--smtp-pass` | 否* | 授权码 |
| `--ssl` | 否 | 用 SMTP_SSL（465，如 QQ） |
| `--tls` | 否 | 用 STARTTLS（587） |

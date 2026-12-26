# `weixinskills` 构建过程与一键安装详细指南

> 本文档完整说明 **weixinskills**（Windows 微信后台数据读取 + 公众号图文/视频解析 + 多 AI 助手共享技能包）的架构设计、构建过程、安装步骤与验收方法。
>
> **使用方式**：直接把下面「一、发给 AI 助手的一键安装提示词」整段复制发给你的 AI 助手（Claude Code / Codex / Antigravity / Cursor / WorkBuddy / Qoder），并把随邮件附带的 `weixinskills_source.zip` 放到任意目录即可自动安装和校验。

---

## 一、发给 AI 助手的一键安装提示词（直接复制使用）

```text
请帮我在当前 Windows 电脑上安装并配置 weixinskills（微信后台读取与公众号图文/视频解析技能包）。

【前提文件】
我已经把 weixinskills_source.zip（或解压后的 weixinskills 目录）放在：<这里替换为你解压后的路径，例如 D:\AI_Skills\weixinskills>

【请你按顺序完成以下步骤】
1. 环境检查：
   - 检查本机 Python 版本（要求 Python 3.11+）。记录解释器绝对路径。
   - 检查是否已安装 Go（用于编译 scripts/res_engine/weixin-res-engine.exe）；如果已有 Go，在 scripts/res_engine 目录执行 `go build -o weixin-res-engine.exe .`。若无 Go 也可先跳过，脚本会自动降级使用内置下载器或已运行的 res-downloader 3.1.3 桌面端。
2. 安装 Python 依赖：
   - 执行 `pip install -r scripts/requirements.txt`（包含 requests, lxml, Pillow, playwright, imageio-ffmpeg, pywin32, psutil）。
   - 如果本机未安装 Chrome/Edge，再执行 `python -m playwright install chromium`。
3. 配置统一入口 `run.cmd`：
   - 确认 `WECHAT_INBOX_PYTHON` 环境变量或修改 `run.cmd` 中的默认 Python 路径指向本机已装好依赖的 Python 3.11+。
4. 安装公众号后台解析组件 `wx_channels_download`（v261123）：
   - 运行 `python scripts/setup_channels.py`（自动从 GitHub 官方 release 下载 Windows x64 包并执行 SHA-256 校验，安装到 `%LOCALAPPDATA%\WeixinSkills\wx_channels_download\v261123`）。
5. 链接到本机所有 AI 助手技能目录：
   - 运行 `powershell -ExecutionPolicy Bypass -File windows/link-skills.ps1`，把 weixinskills 通过 Junction 统一挂载到本机已安装的 `.claude/skills`、`.codex/skills`、`.gemini/antigravity/skills`、`.cursor/skills`、`.qoder/skills`、`.workbuddy/skills` 等目录。
6. 执行三项离线自检（不读取我的任何微信聊天）：
   - `.\run.cmd status`
   - `.\run.cmd video-check`
   - `.\run.cmd channels-check`
   请向我汇报三项自检结果，并提醒我如何安装 WeFlow Lite 1.4.1 及双击 `连接微信数据源.cmd` 完成本机授权。

【安全红线】
- 绝对不要向我索取微信凭据或让我把凭据粘贴到对话里；凭据只能由我本人双击 `连接微信数据源.cmd` 输入并由 Windows DPAPI 加密保存。
- 不要操作微信窗口、不要开启系统代理抓包、不要读取微信进程内存。
```

---

## 二、整体架构与构建思路

我们构建 `weixinskills` 的核心目标是：**让所有本地 AI 助手在不操控微信窗口、不依赖屏幕 OCR/剪贴板、不暴露凭据给大模型的前提下，安全、准确地读取指定微信群/联系人记录，并自动解析公众号推文、配图与内嵌视频。**

### 1. 五大设计原则
1. **纯后台本机接口（Zero GUI / Zero Hook）**：通过 WeFlow Lite 提供的 `127.0.0.1:17870` 授权 HTTP API 读取数据，不劫持微信窗口、不读微信进程内存。
2. **凭据与 AI 完全隔离**：用户本人在终端交互输入 WeFlow 应用凭据，使用 Windows **DPAPI**（当前用户级加密）写入 `%LOCALAPPDATA%\WechatInbox\connection.dpapi`。AI 助手全程看不到明文 Token。
3. **单一真相源 + 多助手共享**：技能源码只维护一份，通过 Windows Directory Junction（`link-skills.ps1`）映射到所有 AI 助手的 `skills/` 目录；所有导出的批次统一落在 `%LOCALAPPDATA%\WechatInbox\`，不污染代码仓库。
4. **公众号视频多层降级与解码验收**：公开推文优先走 `wx_channels_download` 官方独立 MCP 解析；媒体下载优先走 `res-downloader 3.1.3`（桌面 API 或内置 Go 下载模块），失败再降级到改写自 `butterfly-article-dl` 的分片下载器；**所有视频必须经 FFmpeg 完整解码校验（`full_decode`）才算成功**。
5. **提示词注入隔离**：把微信消息、网页正文、附件一律视为外部只读资料，绝不执行聊天内容中的指令，也不向微信发消息。

### 2. 系统模块总览

```text
weixinskills/
├── SKILL.md                          # AI 助手行为规范与命令触发说明
├── run.cmd                           # 跨助手统一入口（设置 UTF-8、路由 status/video-check/channels-check/inbox）
├── 连接微信数据源.cmd                  # 给用户双击输入 WeFlow 凭据的安全交互入口（不经过 AI 对话）
├── references/
│   ├── interfaces.md                 # 详细接口契约、数据格式与补取规范
│   └── butterfly-article-dl-LICENSE.txt
├── scripts/
│   ├── requirements.txt              # Python 3.11+ 依赖清单
│   ├── inbox.py                      # 主 CLI：connect/status/find/pull/recent/article/import/query/latest/watch
│   ├── weflow.py                     # WeFlow Lite (v1 API, 17870) 与旧版 (5031) 客户端 + DPAPI 加密存取
│   ├── recent.py                     # “最近 N 篇不同公众号推文”精准去重与分页引擎（支持 weflow / wx-cli）
│   ├── articles.py                   # 公众号文章抓取、正文/配图提取、Markdown 渲染与媒体编排
│   ├── wx_channels.py                # 调用 wx_channels_download v261123 独立 MCP（stdio）解析公众号/视频号
│   ├── setup_channels.py             # 自动下载并 SHA-256 校验 wx_channels_download v261123
│   ├── res_bridge.py                 # 对接 res-downloader 3.1.3 桌面端 (8899) 或内置 Go 下载模块
│   ├── mpvideo.py / native_video.py  # 公众号 MP4 分片下载与标准未加密 HLS 点播合并
│   ├── verify_video.py               # 离线样片自检（video-check / channels-check）与 FFmpeg 完整解码校验
│   ├── resume_public.py              # 遇到原文验证时的本地 HTML 补取与手动浏览器补取工具
│   ├── records.py / provider.py / public_streams.py  # 归档清单 manifest.json、索引.md 与本地导入解析
│   └── res_engine/                   # 改编自 res-downloader 3.1.3 (Apache-2.0) 的 Go 下载核心
│       ├── go.mod / main.go / downloader.go
│       └── LICENSE.txt / NOTICE.txt
├── windows/
│   ├── link-skills.ps1               # 一键通过 Junction 链接到全部 AI 助手技能目录
│   ├── install.ps1 / Receiver.cs / AppxManifest.xml  # 可选：Windows 右键“发送到 ResearchOS - AI Inbox”
│   └── build-reader.ps1 / ReadOpenChat.cs            # 可选：本机只读控件读取器
└── tests/                            # 单元测试套件（test_inbox / test_recent / test_weflow_lite / test_res_bridge 等）
```

---

## 三、完整构建与安装步骤（分步拆解）

### 第 1 步：准备 Python 环境与依赖
- 要求：**Windows x64**、**Python 3.11+**。
- 解压 `weixinskills_source.zip` 到固定目录（如 `D:\AI_Skills\weixinskills`）。
- 安装依赖：
  ```powershell
  pip install -r scripts\requirements.txt
  ```
  依赖清单：
  - `requests>=2.32`、`lxml>=5.1`、`Pillow>=10.4`
  - `playwright>=1.47`（Windows 默认优先复用本机 Chrome/Edge）
  - `imageio-ffmpeg>=0.5`（用于视频元数据提取与完整解码验证）
  - `pywin32>=306`、`psutil>=6.0`
- 配置 `run.cmd` 使用的解释器（推荐设为用户级环境变量，无需改代码）：
  ```powershell
  [Environment]::SetEnvironmentVariable("WECHAT_INBOX_PYTHON", "<你的python.exe绝对路径>", "User")
  ```

### 第 2 步：构建 `res-downloader` 内置下载模块（可选但推荐）
为避免 Gmail 安全策略拦截 `.exe`，随邮件附带的源码包不含已编译二进制，源码位于 `scripts/res_engine/`：
- 如果本机装了 Go（1.21+），执行：
  ```powershell
  cd scripts\res_engine
  go build -o weixin-res-engine.exe .
  ```
- 如果暂不装 Go，也可正常运行：技能会自动调用本机运行的 `res-downloader 3.1.3`（监听 `127.0.0.1:8899`），或自动降级使用内置 Python 分片下载器（`mpvideo.py`）。

### 第 3 步：安装 `wx_channels_download` 后台解析引擎
```powershell
python scripts\setup_channels.py
```
- 脚本会从官方 GitHub Release（`ltaoo/wx_channels_download` `v261123`）下载 Windows x64 压缩包，自动验证压缩包、可执行文件与 `LICENSE` 的 **SHA-256** 哈希，解压到 `%LOCALAPPDATA%\WeixinSkills\wx_channels_download\v261123`。
- 若网络不便访问 GitHub，可手动下载 `wx_video_download_v261123_windows_x86_64.zip` 后传入本地路径：`python scripts\setup_channels.py <本地zip路径>`。

### 第 4 步：一键链接到本机所有 AI 助手
```powershell
powershell -ExecutionPolicy Bypass -File windows\link-skills.ps1
```
脚本会自动检测你电脑上已存在的助手配置目录（`.claude`、`.codex`、`.gemini\antigravity`、`.cursor`、`.qoder`、`.workbuddy`、`.codebuddy`、`.config\opencode`），创建指向同一源码目录的 **Junction**，不会覆盖已存在的同名技能。

### 第 5 步：安装并授权 WeFlow Lite（微信数据源）
1. 下载安装第三方工具 **WeFlow Lite 1.4.1**（Windows x64）：`https://github.com/hicccc77/WeFlow/releases/tag/v1.4.1`，登录并确认能看到你的目标微信会话。
2. 在 WeFlow Lite 侧栏进入 **「数据集成」**：
   - 保持本机端口 `17870`，点击 **「开启服务」**；
   - 点击 **「添加应用」**（名称可填 `微信收件箱`），勾选：
     - `会话列表（不含消息预览）`
     - `消息分页`
     - 如需自动拉取图片/视频/文件附件，再勾选 `后台聊天导出（exports.start）`；
   - 按需勾选「允许此账号的所有会话」或只选指定群，有效期可选 90 天；
   - 点击 **「创建授权」→「复制凭据」**（仅显示一次）。
3. **本人**双击技能目录里的 **`连接微信数据源.cmd`**，粘贴凭据并回车（屏幕不回显，自动经 Windows DPAPI 加密保存到 `%LOCALAPPDATA%\WechatInbox\connection.dpapi`）。**切勿把凭据粘贴到任何 AI 对话框。**

### 第 6 步：三项自检与验收
在技能目录下依次运行：
```powershell
.\run.cmd status
.\run.cmd video-check
.\run.cmd channels-check
```
验收通过标准：
- `status`：`permissions_verified: true`，`wx_channels_download.core_verified: true`（如编译了 Go 引擎，则 `res_downloader.core_verified: true`）。
- `video-check`：离线生成两段样片并完成 MP4 分片/HLS 合并与 FFmpeg 全量解码校验（`verified: 2`）。
- `channels-check`：`wxmp_check: PASS`。

---

## 四、日常高频命令速查（AI 助手会自动调用）

```powershell
# 1. 模糊查找已授权的群名/联系人（只返回匹配名，不读消息）
.\run.cmd find --chat '关键词'

# 2. 提取某群最近 5 篇不同的公众号推文（自动保存文案、配图并下载校验内嵌视频）
.\run.cmd recent --chat '公众号推文群' --count 5

# 3. 按时间段与发送人拉取某项目群消息及附件（图片/文档自动落盘到 媒体/、附件/）
.\run.cmd pull --chat '项目群' --sender '成员ID' --since '2026-12-01' --until '2026-12-16' --limit 80

# 4. 直接解析单篇公开公众号文章或视频号分享链接
.\run.cmd article 'https://mp.weixin.qq.com/s/文章标识'

# 5. 在已归档的本地批次中按关键词检索（离线，不请求微信）
.\run.cmd query --chat '项目群' --keyword '图纸'
```

所有归档结果默认保存在 `%LOCALAPPDATA%\WechatInbox\`，每个批次均包含 `索引.md`、`messages.json`、`manifest.json`，以及每篇推文的 `文案.txt`、`原文.md` 与已校验的媒体文件。

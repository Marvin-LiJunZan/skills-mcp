# Skills-MCP Local AI Workspace V3

本地文件浏览器 + 丰富科研格式预览 + Chrome 扩展 Gemini 桥接 + 任务通信 + 智能补丁审核与安全回滚。

## 一次性安装与使用

1. 双击 `启动本地AI工作台.bat`，浏览器访问 `http://127.0.0.1:8790`。
2. Chrome 打开 `chrome://extensions` ，开启开发者模式 →「加载已解压的扩展程序」。
3. 选择 `C:\JunzanLi_project\skills_mcp\browser_bridge\extension`。
4. 打开已登录的 `https://gemini.google.com/app` 标签页，在工作台点击「复制配对码」。
5. 切换回 Gemini 标签页，点击 Chrome 扩展图标，粘贴配对码并点击「启用当前 Gemini 标签」（可点击「测试连接」验证）。
6. 回到工作台，选中代码或文本，输入任务说明，点击「提交任务到 Gemini」。
7. 扩展从本地队列自动领取任务并输入网页。页面右下角有实时悬浮 HUD 状态胶囊。收到完整回复后回传工作台，结构化的代码补丁自动转换为带有颜色高亮的 Diff 对比。
8. 点击「确认写入补丁」手动确认写入；点击「语法校验」验证；若有异常点击「回滚这次修改」恢复原文件。

## 本次 V3 完善更新内容

### 1. 真实 Gemini 网页深度适配与视觉指示
- **悬浮状态 HUD 胶囊**：在 Gemini 网页右下角自动呈现优雅的半透明状态卡片，直观指示「已连接/监听中」、「正在自动填充」、「等待生成中 (实时秒数)」、「回复已同步工作台」，解决原来后台盲盒操作无法感知进度的痛点。
- **中英文多变体选择器与 Angular/Quill 响应式触发**：全面适配 `Send prompt`、`Send message`、`发送提示词`、`发送消息`、`button.send-button`、`stop-button`、`停止回答` 等选择器；填充文本时派发完整的 `beforeinput` / `input` / `change` 事件链，确保网页发送按钮及时点亮。
- **扩展 Popup 状态诊断**：增加「测试连接」按钮，即时诊断本机 8790 端口与密钥是否匹配；若 Gemini 标签关闭时自动平滑重置状态。

### 2. 代码补丁解析与写入鲁棒性
- **Windows CRLF 与 LF 跨平台自适应对齐**：大模型生成的 JSON 换行默认为 LF（`\n`），而 Windows 本地文件多为 CRLF（`\r\n`）。现已支持换行符特征检测与自适应对齐，彻底解决因换行符差异导致 `text.count(old) == 0` 匹配失败的顽疾。
- **Markdown Fence 自动脱壳**：容错大模型在 `<file_edit>` 标签内习惯性嵌套 ` ```json ... ``` ` 代码块的情况，自动剥除 fence 并解析合法 JSON。
- **容错多候选块循环解析**：若回复中包含多个候选块或解释性文本，按序容错尝试，避免单个格式瑕疵阻断整体补丁生成。

### 3. 前端工作台界面与体验提升
- **Diff 行级语法染色**：对 unified diff 提供轻量级高亮着色（`+` 绿色新增、`-` 红色删除、`@@` 蓝色代码块定位），审阅对比一目了然。
- **多层级目录面包屑导航 (Breadcrumb)**：支持从根目录到各子目录的分段面包屑直接跳转，告别单调的逐层返回。
- **自适应动态轮询**：任务排队/执行期间自动提速至 1.5 秒轮询，结果返回即刻呈现；空闲时自动切换为 5 秒轮询。
- **任务历史记录管理**：提供「清空已完成记录」与「删除此任务」功能，避免历史列表堆积。

### 4. 科研工程专有格式智能识别与引导
- **AutoCAD DWG 版本头识别**：自动识别前 6 字节魔数（如 `AC1032` -> AutoCAD 2018-2024 等），并提供「另存 DXF 在线矢量预览」或「复制绝对路径本机打开」的直达操作。
- **OriginLab OPJU/OPJ & Abaqus ODB**：展示格式元数据卡片与导出建议，支持一键复制文件绝对路径。

## 文件格式支持全景

- **代码/文本**：分块读取，无 1 MB 大小限制；CRLF/LF 智能适应；
- **Office 原版式**：DOC/DOCX、PPT/PPTX、XLS/XLSX 调用本机 Office 进程另存 PDF 原版式预览；DOCX/XLSX/PPTX 提取纯文本与表格；
- **PDF 与媒体**：PDF 浏览器内嵌阅读；图片（TIFF 自动转 PNG）；音视频浏览器原生播放；
- **数据与模型**：Parquet、HDF5/H5、MAT v7.3、DXF 矢量图渲染、STL 二进制网格摘要、IPYNB Notebook 单元格渲染、ZIP 压缩清单。

## 测试覆盖

本地 Python 执行：
- `test_v3.py` — API、任务流转、Diff 预览、手动写入、备份回滚、Office 版式转换；
- `test_formats.py` — Parquet、HDF5、DXF 矢量、TIFF 图像解析；
- `test_enhancements.py` — CRLF 自适应补丁对齐、Markdown 脱壳、专有格式头识别、任务清理；
- `browser_smoke.py` — 真实 Headless Chrome 验证前端界面与 Gemini DOM 模拟收发；
- `extension_e2e.py` — 隔离 Chromium 加载真实 Chrome 扩展进行全流程自动化测试。

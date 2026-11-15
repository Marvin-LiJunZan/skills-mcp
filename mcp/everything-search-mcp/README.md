# Everything Search MCP (`everything-search-mcp`)

面向 Junzan ResearchOS 的毫秒级全盘与多课题文件/文件夹检索引擎。

## 核心能力
- **双引擎驱动**：优先对接本地运行的 `Everything` (`es.exe` IPC)，并内置 `C:\JunzanLi_project` 内存加速索引（Turbo Memory Index）。
- **科研语义过滤**：一键按 `folder`（文件夹）、`pdf`（文献/CAJ/MD）、`doc`（Word/LaTeX/PPT）、`data`（实验/曲线数据）、`sim`（Abaqus/CAD/BIM）、`fig`（顶刊图表）与 `code`（代码脚本）精准筛选。
- **课题自动归属**：自动识别检索结果所属的科研课题（本构关系、深南隧道、灌浆材料、岩土SCMR、固废混凝土等）。

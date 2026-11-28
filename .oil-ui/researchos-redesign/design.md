# Junzan ResearchOS — Standalone UI Redesign (`oil-ui`)

## 1. Product Facts
- **Product**: Junzan ResearchOS (`skills_mcp` 科研与工程智能工作台)
- **Primary Viewport**: Desktop `1440×900`, Responsive Mobile `390×844`
- **Core Tasks**:
  1. 监控课题进展 (`PROJ-01` ~ `PROJ-11`) 与任务甘特截止时间（精确到时分）
  2. 检索本地文献库、核验中科院分区与复制 `\cite{key}`
  3. 一键调度微内核服务 (`VS Code :8088`, `Vivid :8766`, `CLI Proxy :8317`, `Scholar Studio :18319`)
  4. 全局 `Ctrl/⌘ + K` 命令面板快速跳转课题、文献与服务

## 2. Design Direction: Swiss Laboratory Folio
- **North Star**: 摊开在精密实验台上的学术专著与工程仪器面板——暖纸基调、1px 工程标尺线、清晰等宽编号与低噪高密度排版，让研究者长时间聚焦课题、文献与进程。
- **Breaking Clichés**: 摒弃 AI 工具常见的暗黑霓虹紫蓝发光与空洞大卡片，也升级替代旧版白底蓝框后台；采用暖纸面 `#F6F4EF` + 墨黑 `#141918` + 朱砂 `#B8432E` + 松石 `#1E6B52`。
- **5 Scales**:
  - 能量：安静（暖纸低眩光，强调色面积 < 8%）
  - 完成度：精致（严格 8px 基准网格与 1px 标尺线）
  - 密度：紧凑高密度（`1440×900` 首屏露出 4 指标带 + 课题/甘特主区 + 右侧服务遥测栏）
  - 分量：轻中有骨（600 字重标题 + tabular-nums 等宽数据）
  - 严肃度：庄重理智（4px–6px 微圆角，机械阻尼过渡）

## 3. Color & Typography Tokens
- `--bg-canvas`: `#F6F4EF`
- `--bg-surface`: `#FFFFFF`
- `--bg-inset`: `#EFECE4`
- `--ink-primary`: `#141918`
- `--ink-secondary`: `#4A504E`
- `--ink-muted`: `#787D7A`
- `--accent`: `#B8432E`
- `--accent-soft`: `#F6E8E4`
- `--ok`: `#1E6B52`
- `--warn`: `#B87A14`
- `--rule`: `#E2DDD3`

## 4. Layout Skeleton (1440×900 First Screen)
- Left Navigation Rail (`236px` fixed, collapsible drawer on `<960px`): Brand mark, 5 primary views (`工作台`, `课题`, `文献情报`, `进度甘特`, `微内核服务`), quick launch external links.
- Top Compact Header (`56px` sticky): View breadcrumb + index code, live command/search trigger (`Ctrl+K`), active project filter pill, `+ 新建任务` primary CTA.
- Main Canvas:
  - Row 1: 4-column Instrument KPI Strip (进行中课题 / 近期截止任务 / 本地文献收录 / 微内核在线率) with embedded inline progress bars.
  - Row 2 (2-column 7:4 split): Left = Active Research Projects & Today's Schedule Timeline; Right = Micro-kernel Services Telemetry & Quick Citations / Activity Feed.
- Interactive Views: Full interactive switching across all 5 views (`工作台`, `课题`, `文献情报`, `进度甘特`, `微内核服务`), live search/filter, inspect drawer, `+ 新建任务` native `<dialog>` modal, and `\cite{}` copy toast.

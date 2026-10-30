---
name: ccc-reverse-engineering
description: 软件、Web系统与桌面界面的逆向工程与复刻标准套件。涵盖基于视频/录屏/截图的UI与交互1:1复刻还原(Video-to-Code)、协议与API数据流逆向建模、静态反编译伪代码重构(IDA/Ghidra)、数据结构与符号恢复(rev-struct/rev-symbol)、以及动态追踪与Hook脚本生成。
description_zh: 软件与界面逆向工程套件，支持录屏与截图 1:1 复刻（Video-to-Code）、协议与 API 逆向、反编译重构及动态 Hook 脚本生成。
description_en: Reverse-engineering suite covering video-to-code UI replication, protocol and API reconstruction, decompilation and dynamic hooking scripts.
version: 1.0.0
author: Junzan Li
category: engineering
---
# CCC-Reverse-Engineering (ccc-逆向skills)

CCC-Reverse-Engineering 是面向软件系统分析、业务逻辑推导与界面复刻的端到端逆向工程标准体系。

---

## 核心能力矩阵 (Capabilities)

本技能库划分为四大专项分支，支持从“黑盒视觉演示”到“底层二进制与协议”的全链路逆向：

1. **视觉与产品逆向 (Visual & Product Reconstruction - Video-to-Code)**
   - 根据录屏视频、动态演示或截图，精准还原前端页面、组件拓扑、交互动效与排版样式。
   - 逆向推断前端状态机、表单逻辑、页面路由与数据模型（Mock Data）。
2. **协议与数据流逆向 (Protocol & API Reverse Engineering)**
   - 根据网络抓包（HAR/PCAP）或请求行为分析，逆向推导 API 端点、请求头与负载规范。
   - 生成完整的 TypeScript 类型定义或 OpenAPI (Swagger) 接口契约，构建高拟真 Mock Server。
3. **静态反编译与代码还原 (Static Decompilation & Symbol Recovery)**
   - 针对 Ghidra / IDA Pro / ILSpy / Jadx 导出的反编译 C/C++/Java 伪代码进行语义清洗。
   - 符号推断重命名（`rev-symbol`）、结构体与内存布局重构（`rev-struct`）、控制流扁平化逻辑还原。
4. **动态插桩与运行时追踪 (Dynamic Instrumentation & Tracing)**
   - 针对 Native / Electron / Android 应用生成 Frida Hook 脚本，拦截核心函数出入参及加解密调用。

---

## 模块一：视频/录屏到前端代码逆向复刻规范 (Video-to-Code)

当输入为软件演示视频或网页录屏时，必须严格执行以下 **“五步切片复刻法”**：

### 1. 抽帧切片与视图分解 (Frame Extraction & View Decomposition)
- **步骤**：使用 `scripts/extract_video_frames.py` 对视频按关键时间节点或场景切换进行抽帧（或人工截图关键状态）。
- **识别状态**：
  - 静态默认态（Default / Initial State）
  - 交互悬停态（Hover / Focus / Active）
  - 动态弹出态（Modals / Drawers / Dropdowns / Tooltips）
  - 状态切换（Tabs / Carousel / Steps / Pagination）
  - 响应式形态（桌面端、宽屏、折叠菜单）

### 2. 设计系统反推 (Design System Extraction)
- **调色板提取**：
  - 主色（Primary）、辅助色（Secondary）、中性灰阶（Neutral）、语义状态色（Success, Warning, Danger, Info）。
- **排版与间距系统**：
  - 标题层级（H1~H4）、正文字号、行高、字重。
  - 栅格规范：Padding（内边距）、Gap（间距节奏）、Border Radius（圆角规范）、Shadow（阴影层级）。

### 3. 技术栈选择标准
- **默认前端首选**：`React + Tailwind CSS + Lucide Icons`（高复刻度、易扩展、生产就绪）。
- **轻量独立交付**：单文件 `index.html + Tailwind CDN + 原生 JS`（即开即跑，便于快速验证）。
- **现代化桌面客户端**：`Electron + React + Tailwind`（参照 `ccc-ui` 桌面标准）。

### 4. 交互与动效还原
- 视频中的微动效（Transitions / Keyframes）：
  - 侧边栏展开/折叠（200~300ms ease-in-out）
  - 弹窗淡入淡出与缩放（Opacity + Scale 0.95 -> 1.0）
  - 数据图表加载（Skeletons 骨架屏或渐进渲染）

### 5. Mock 数据与业务流闭环
- 根据视频中显示的卡片、表格行、统计数字逆向定义数据结构：
  ```typescript
  // 示例：逆向还原的数据模型
  export interface TargetEntity {
    id: string;
    title: string;
    status: 'active' | 'pending' | 'archived';
    metrics: { count: number; changeRate: number };
    createdAt: string;
  }
  ```
- 提供完整的本地 Mock 数据，确保代码启动后界面呈现内容与视频 100% 一致，杜绝空白或占位乱码。

### 6. 进阶：面向 AI 原生操控的架构复刻 (AI-Native Architecture)
- 若目标系统后续需支持内置 AI 或外部 Agent（如 Claude/Cursor）自动化操作（如工业软件、数据分析台 ML-Studio）：
  - 避免将业务逻辑直接绑定在点击事件中，而应抽象为 **命令注册表 (`executeCommand`)**；
  - 页面状态提供轻量语义化 **控件树快照 (`getControlTree()`)**，无需依赖耗时容易点偏的截图视觉流；
  - 预留本地 MCP 协议端点，详见 `skills/software-design-workflow/references/ai-native-architecture.md`。

详细操作指南参见：`references/ui-video-reconstruction.md`。

---

## 模块二：静态分析与伪代码语义重构规范

当分析 Ghidra、IDA Pro、ILSpy 等工具导出的伪代码时，遵循以下清理重构流程：

1. **类型与内存对齐还原 (`rev-struct`)**
   - 将连续的指针偏移访问（如 `*(DWORD*)(ptr + 0x24)`）重构为具名结构体字段：
   ```c
   // 原始反编译混乱代码
   void process(*(int*)(a1 + 16), *(char**)(a1 + 32));
   
   // 重构后的强类型结构体
   typedef struct {
       uint32_t magic;
       uint32_t version;
       uint32_t payload_len; // 偏移 0x10
       const char* auth_key; // 偏移 0x20
   } PacketHeader;
   ```
2. **符号与变量语义重命名 (`rev-symbol`)**
   - 杜绝保留 `v1, v2, sub_401000, unk_1400` 这类无意义名称。
   - 依据上下文入参、字符串引用（XRefs）与返回值，将其改写为高内聚的业务语义命名（如 `parse_auth_token`, `calculate_checksum`）。
3. **消除编译器产物冗余**
   - 剥离栈保护 Cookie 校验（如 `__security_check_cookie`）、对齐填充填充字节、冗余 goto 跳转，还原出清晰的 `if-else / switch / while` 结构。

详细参考指南参见：`references/decompilation-and-symbols.md`。

---

## 模块三：动态追踪与 Hook 规范 (Frida / Network)

1. **运行时 Hook 原则**
   - 优先使用非侵入式入参/出参打印，避免盲目修改寄存器导致目标崩溃。
   - 拦截到关键结构体后，利用 `hexdump` 或格式化 JSON 导出关键 payload。
2. **标准 Frida 脚本模板**
   - 包含类查找、重载区分（Overload）、调用栈回溯（`Thread.backtrace`）：
   ```javascript
   // 基础 Hook 模板
   Interceptor.attach(targetAddress, {
     onEnter: function (args) {
       console.log("[*] Called:", targetName, "Arg0:", args[0]);
     },
     onLeave: function (retval) {
       console.log("[*] Retval:", retval);
     }
   });
   ```

详细模板参见：`references/frida-dynamic-tracing.md`。

---

## 交付与质量验证清单 (Verification Checklist)

在完成逆向复刻任务后，必须自检以下指标：
- [ ] **视觉对齐率**：页面关键元素、布局网格、字体与配色是否与原视频/截图一致？
- [ ] **交互完整性**：视频中出现的所有点击、悬浮、切换动效是否均已编写并在浏览器中可触发？
- [ ] **可独立运行**：生成的代码是否自带完整 Mock 数据和依赖配置（`npm run dev` 或双击 HTML 即可完整体验）？
- [ ] **代码整洁度**：结构体、变量命名是否清晰，无残留机器生成的混乱乱码？

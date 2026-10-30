# AI-Native 结构化软件操控架构规范 (AI-Operable Software Architecture)

> **核心理念**：终结低效、耗 Token 且容易点偏的“视觉看截图找坐标”（Computer Use 流派），转向类似 VS Code 的 **“结构化语义流”（控件树 + 命令总线 + 统一配置 + MCP 协议）**。实现 AI 毫秒级响应、100% 精准操控软件。

---

## 架构全局视图

```text
                ┌───────────────────────────────────────────┐
                │        外部 Agent (Claude/Cursor) 或        │
                │             内置 AI Copilot               │
                └─────────────┬───────────────────▲─────────┘
  1. 调用命令 Tool Call       │                   │ 2. 读取当前界面语义快照
     (executeCommand)         ▼                   │    (getControlTree)
                ┌─────────────────────────────────┴─────────┐
                │          软件 AI-Native 控制内核          │
                │                                           │
                │  ① Config Engine   (app.config.json)      │
                │  ② Command Bus     (Command Registry)     │
                │  ③ UI Snapshot     (Semantic Control Tree)│
                │  ④ MCP Bridge      (Local MCP Server/IPC) │
                └─────────────────────┬─────────────────────┘
                                      │
                                      ▼
                      ┌───────────────────────────────┐
                      │    前端界面 / 后端计算引擎    │
                      └───────────────────────────────┘
```

---

## 一、三大核心子系统规范

### 1. 命令总线机制 (Command Registry & Bus)

软件界面上的所有操作（如数据导入、参数调整、触发计算/训练、导出报告、视图切换），**严禁直接写死在按钮点击事件或 DOM 回调中**，必须统一封装为具名的全局命令。

#### 命令注册表格式标准 (`commands.manifest.json`)
向内置 AI 或外部 Agent 声明所有可用工具：
```json
[
  {
    "id": "app.data.load",
    "description": "加载本地表格/数据文件到工作台",
    "parameters": {
      "type": "object",
      "properties": {
        "file_path": { "type": "string", "description": "本地文件绝对路径 (CSV/Excel/Parquet)" },
        "encoding": { "type": "string", "default": "utf-8" }
      },
      "required": ["file_path"]
    }
  },
  {
    "id": "app.data.handle_missing",
    "description": "对指定列应用缺失值处理策略",
    "parameters": {
      "type": "object",
      "properties": {
        "columns": { "type": "array", "items": { "type": "string" } },
        "strategy": { "type": "string", "enum": ["drop", "mean", "median", "mode", "interpolate"] }
      },
      "required": ["strategy"]
    }
  },
  {
    "id": "app.pipeline.start",
    "description": "启动计算/分析/训练流水线",
    "parameters": {
      "type": "object",
      "properties": {
        "target": { "type": "string" },
        "mode": { "type": "string", "enum": ["fast", "thorough", "deep"] },
        "timeout_seconds": { "type": "integer", "default": 300 }
      },
      "required": ["target"]
    }
  }
]
```

#### 前端/核心调度器实现 (`commandBus.ts`)
```typescript
type CommandHandler<T = any> = (args: T) => Promise<any> | any;

class CommandBus {
  private registry = new Map<string, CommandHandler>();

  register<T>(commandId: string, handler: CommandHandler<T>) {
    this.registry.set(commandId, handler);
  }

  async executeCommand(commandId: string, args: any = {}) {
    const handler = this.registry.get(commandId);
    if (!handler) {
      throw new Error(`Command not found: ${commandId}`);
    }
    console.log(`[CommandBus] Executing ${commandId}:`, args);
    return await handler(args);
  }

  listCommands() {
    return Array.from(this.registry.keys());
  }
}

export const commandBus = new CommandBus();
```
* **效果**：无论“人类用鼠标点击 UI 按钮”还是“AI 发送 Tool Call”，底层均统一调用 `commandBus.executeCommand(...)`。

---

### 2. 语义化控件树快照 (Semantic Control Tree / Accessibility Snapshot)

AI 不需要逐像素识别截图，通过轻量 JSON 即可感知当前激活视图、输入参数和各组件状态。

#### 控件树结构标准 (`ui_tree.json`)
```json
{
  "active_view": "feature_engineering",
  "project_id": "proj_20261024_01",
  "view_title": "特征工程与清洗",
  "controls": [
    {
      "id": "btn_import_file",
      "type": "button",
      "label": "导入数据",
      "state": { "disabled": false }
    },
    {
      "id": "table_columns",
      "type": "column_selector",
      "columns": [
        { "name": "age", "dtype": "int64", "missing_rate": 0.02, "selected": true },
        { "name": "income", "dtype": "float64", "missing_rate": 0.35, "selected": true },
        { "name": "target", "dtype": "category", "is_target": true }
      ]
    },
    {
      "id": "select_missing_strategy",
      "type": "dropdown",
      "label": "缺失值填充策略",
      "current_value": "median",
      "options": ["drop", "mean", "median", "mode", "interpolate"]
    },
    {
      "id": "btn_start_pipeline",
      "type": "button",
      "label": "开始处理",
      "state": { "disabled": false },
      "command": "app.pipeline.start"
    }
  ]
}
```

#### 快照生成规程
- **轻量高效**：快照仅保留语义、数据状态与可用操作，剔除所有与呈现无关的 DOM 冗余、复杂 CSS 类名及装饰元素。
- **动态更新**：状态发生变更（如切换 Tab、勾选字段）时，状态机即刻更新快照。

---

### 3. 统一配置驱动 (Config Engine & JSON Schema)

所有的用户偏好、运行环境、硬件配额及 AI 策略收拢在根配置中（类似 VS Code 的 `settings.json`）。

#### 配置文件示例 (`app.config.json`)
```json
{
  "$schema": "./app.config.schema.json",
  "workspace": {
    "default_output_dir": "./outputs",
    "auto_save_checkpoints": true
  },
  "compute": {
    "device": "auto",
    "max_cpu_workers": 4,
    "memory_limit_gb": 8
  },
  "ai_copilot": {
    "provider": "ollama",
    "base_url": "http://localhost:11434/v1",
    "model": "deepseek-r1:8b",
    "auto_execute_safe_actions": true
  }
}
```

---

## 二、MCP 协议桥接 (Model Context Protocol Integration)

为了让任何外部 Agent（如 Claude Code, Cursor, Antigravity, 通用大模型客户端）无需适配即可操控软件，将 Command Bus 与 UI Tree 暴露为标准 MCP 服务：

### 本地轻量 MCP Server 示例 (`mcp_bridge.py` 或 `mcpBridge.ts`)
```python
# 暴露为标准 MCP Tools
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("AppController")

@mcp.tool()
def get_ui_control_tree() -> str:
    """获取当前软件界面的语义控件树快照，感知当前激活页面与控件状态"""
    return fetch_active_ui_snapshot()

@mcp.tool()
def execute_ui_command(command_id: str, parameters: dict) -> dict:
    """在软件中执行指定命令（如加载数据、修改参数、触发运算）"""
    return dispatch_command(command_id, parameters)
```

---

## 三、三步平滑演进路线 (Evolution Roadmap)

为防止架构过度设计，团队应遵循渐进式三步落地策略：

1. **第一步：解耦命令（Command Bus First）**
   - 提取应用核心操作为集中式 `executeCommand(id, params)` 函数。所有 UI 按钮回调改为向总线派发事件。
2. **第二步：暴露 MCP 协议（MCP Bridge）**
   - 在应用内或本地侧边进程启动 HTTP / stdio 端口，将命令清单暴露为 MCP Tools，外部 Agent 即插即用。
3. **第三步：状态快照接入（UI Snapshot）**
   - 实现 `getControlTree()`，输出精炼结构化状态 JSON，彻底告别 Computer Use 截图像素识别。

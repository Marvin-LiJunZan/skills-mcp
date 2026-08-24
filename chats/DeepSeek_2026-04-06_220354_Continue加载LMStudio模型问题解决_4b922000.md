# [DeepSeek] 对话记录: Continue加载LMStudio模型问题解决

- **平台 / 应用**: `DeepSeek`
- **会话 ID**: `4b922000-723b-4f16-9832-44f5ae96b354`
- **创建时间 (UTC+8)**: 2026-04-06 22:03:54
- **更新时间 (UTC+8)**: 2026-04-07 15:35:05
- **使用模型**: `deepseek-chat`
- **消息块数**: 3

---

## 👤 用户提问 (2026-04-07 15:34:44)

name: QClaw + LM Studio + Ollama Config

version: 1.0.0

schema: v1



models:

  # LMStudio 本地模型

  - title: GLM-4.7 (LMStudio)

    provider: local

    model: glm-4.7-flash-uncensored-heretic-neo-code-imatrix-max

    apiBase: http://localhost:1234/v1

    apiKey: local

  - title: Qwen3.5-9B (LMStudio)

    provider: local

    model: qwen/qwen3.5-9b

    apiBase: http://localhost:1234/v1

    apiKey: local

  - title: qwen2.5-vl-7b-instruct (LMStudio)

    provider: local

    model: qwen2.5-vl-7b-instruct

    apiBase: http://localhost:1234/v1

    apiKey: local

  - title: google/gemma-4-26b-a4b(LMStudio)

    provider: ollama

    model: google/gemma-4-26b-a4b

    apiBase: http://localhost:11434

    apiKey: local





mcpServers:

  code-graph-context:

    command: cgc

    args:

      - mcp

      - start

  context-plus:

    command: npx

    args:

      - -y

      - contextplus

  jcode-munch:

    command: C:/JunzanLi_Project/Python311/Scripts/jcodemunch-mcp.exe

  socraticode:

    command: npx

    args:

      - -y

      - socraticode

  fetch:

    command: uvx

    args:

      - mcp-server-fetch

  brave-search:

    command: npx

    args:

      - -y

      - @modelcontextprotocol/server-brave-search

    env:

      BRAVE_API_KEY: ${env:BRAVE_API_KEY}

  tavily-search:

    command: npx

    args:

      - -y

      - @tavily-ai/mcp-server-tavily

    env:

      TAVILY_API_KEY: ${env:TAVILY_API_KEY}



customCommands:

  - name: explain

    prompt: 解释这段代码的作用和逻辑

  - name: optimize

    prompt: 优化这段代码的性能和可读性  我的vscode的continue插件为啥加载不了lmstudio的本地模型

---

<details><summary><b>🔍 联网搜索引用 (点击展开)</b></summary>
**🔍 检索到的网页结果:**

- [LM Studio not loading models](https://www.elevenforum.com/t/lm-studio-not-loading-models.44940/#post-715044)
- [LM Studio v1 Bug](https://chat01.ai/zh/chat/01JJXYVYT0VMN7RK8MA8N6YBHE)
- [vscode使用continue插件连接LM studio的模型](https://blog.csdn.net/weixin_43590837/article/details/142443237)
- [断网也能编码：Continue离线模式全攻略 原创](https://blog.csdn.net/gitblog_00870/article/details/151594322)
- [如何在VS Code中使用本地LLM作为免费的编程Copilot](https://juejin.cn/post/7334929489195892786?from=search-suggest)
- [@burtenshaw on Hugging Face: "You don't need remote APIs for a coding copliot, or the MCP Course! Set up a…"](https://hf.edwardfuchs.keenetic.pro/posts/burtenshaw/397550983652110)
- [LM Studio 0.3.9](https://lmstudio.ai/blog/lmstudio-v0.3.9#separate-reasoningcontent-in-chat-completion-responses)
- [Continue问题排查指南：常见错误与解决方案汇总](https://blog.csdn.net/gitblog_00766/article/details/151592254)
- [Setting up LMStudio to work with Cursor](https://forum.cursor.com/t/setting-up-lmstudio-to-work-with-cursor/130770/1)
- [在 VS Code编辑器中使用 LM Studio API + Continue 打造智能开发环境 - 启鑫的黑板报](https://www.qixinlee.com/archives/799#respond)
</details>

## 🤖 DeepSeek 回答 (2026-04-07 15:34:44)

看到你的配置文件，问题根源其实很明确：**你给 LM Studio 配置的 `apiBase` 地址和模型提供程序（Provider）都写错了**。

Continue 插件找不到正确的本地服务地址，所以加载不了模型。

这里有两个需要修改的地方，我直接帮你标出来了：

### 为什么加载不了？

**1. `apiBase` 地址多了一个 `/v1`**
你的配置里写的是 `http://localhost:1234/v1`，但这会和 Continue 插件内部的逻辑冲突，导致请求发到 `http://localhost:1234/v1/v1/chat/completions` 这样的错误地址上[citation:2]。
**正确的地址应该是 `http://localhost:1234`**，结尾不要加任何东西[citation:3][citation:5][citation:10]。

**2. `provider` 类型写错了**
你把 LM Studio 的模型提供程序写成了 `local` 或 `ollama`，但 Continue 插件需要明确指定是 `lmstudio`，才能用正确的逻辑去连接它[citation:5]。
特别是那个 `google/gemma-4-26b-a4b` 的配置，`provider` 写成了 `ollama`，`apiBase` 又是 LM Studio 的端口，这肯定是连不上的。

### 正确的配置应该怎么写？

你可以直接参考下面这个修正后的配置，复制并替换掉你原来的 `models` 部分：

```json
models:
  # 修正后的 LM Studio 模型配置
  - title: GLM-4.7 (LMStudio)
    provider: lmstudio              # 修改 1：provider 改为 lmstudio
    model: glm-4.7-flash-uncensored-heretic-neo-code-imatrix-max
    apiBase: http://localhost:1234  # 修改 2：apiBase 去掉 /v1

  - title: Qwen3.5-9B (LMStudio)
    provider: lmstudio              # 修改 1：provider 改为 lmstudio
    model: qwen/qwen3.5-9b
    apiBase: http://localhost:1234  # 修改 2：apiBase 去掉 /v1

  # qwen2.5-vl-7b-instruct 同样修改
  - title: qwen2.5-vl-7b-instruct (LMStudio)
    provider: lmstudio
    model: qwen2.5-vl-7b-instruct
    apiBase: http://localhost:1234

  # google/gemma-4-26b-a4b 这个配置需要特别说明一下
  # 如果你想用 LM Studio 运行它，就这样改：
  - title: google/gemma-4-26b-a4b (LMStudio)
    provider: lmstudio              # provider 必须为 lmstudio
    model: google/gemma-4-26b-a4b
    apiBase: http://localhost:1234  # apiBase 必须是 LM Studio 的地址
```

### 修改完配置后，还需要做什么？

1.  **检查 LM Studio 的 API 服务是否真的启动了**
    *   打开 LM Studio，进入左侧的 **<-->** (Local Inference Server) 选项卡。
    *   确保你想要的模型已经加载，并且顶部的 "Start Server" 按钮是**红色**的（表示服务已启动）。如果按钮是绿色的，点击它启动服务[citation:3][citation:5][citation:7]。
    *   服务启动后，可以在浏览器里访问 `http://localhost:1234/health`（或者直接访问 `http://localhost:1234`），如果能看到 LM Studio 的提示信息，就说明服务运行正常[citation:10]。

2.  **重启 VS Code**
    *   为了让配置文件生效，最简单的方法是**完全重启 VS Code**。这是确保所有改动被加载最可靠的方式。

3.  **在 Continue 面板里切换模型**
    *   重启后，在 VS Code 左侧点击 Continue 图标打开对话面板。
    *   在面板最上方的模型选择下拉框中，确认你选择了刚才配置好的模型，比如 "GLM-4.7 (LMStudio)"[citation:5]。

完成这几步，Continue 就应该能顺利连上你本地的 LM Studio 模型了。

另外提一下，你的配置文件里 `MCP Servers` 部分看起来是正常的，只要相关工具（如 `npx`, `uvx`）在你的系统环境变量里可用，这部分功能不受影响。

---

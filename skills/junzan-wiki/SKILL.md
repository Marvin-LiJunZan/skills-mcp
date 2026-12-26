---
name: junzan-wiki
description: Maintain and query Junzan Li's local Obsidian LLM-Wiki knowledge base at <WORKSPACE_ROOT>\Junzan_Wiki. Use for compiling project progress, datasets, methods, literature notes, and engineering decisions into interlinked Markdown (wiki-ingest), querying prior cross-project context before starting work (wiki-query), and auditing broken wikilinks, missing YAML fields, orphan pages, or stale local paths (wiki-lint).
---

# Junzan Wiki — 个人 LLM-Wiki 知识库与工作台闭环技能

> **Vault 根目录**：`<WORKSPACE_ROOT>\Junzan_Wiki`
> **编写宪法**：执行任何写操作前必须遵循 `<WORKSPACE_ROOT>\Junzan_Wiki\SCHEMA.md`。

---

## 三大核心动作

### 1. `wiki-query`（开工前跨项目雷达）
当用户在任意项目开工、写论文、设计实验或询问“之前做过什么/有哪些数据”时：
1. 先读 `<WORKSPACE_ROOT>\Junzan_Wiki\INDEX.md` 快速定位相关页面；
2. 顺着 `[[双向链接]]` 读取对应的 `01_Projects/`、`02_Datasets/`、`03_Methods/` 和 `05_Decisions_Logs/`；
3. 必要时根据页面内的 `source_paths` 或 `chat_index` 跳转原项目只读核验，给出带路径的精准结论。

### 2. `wiki-ingest`（编译入库，让知识复利）
当用户说“把 `<项目/实验/论文/对话>` 入库到 Wiki”或阶段性里程碑完成后：
1. **只读扫描原件**：读取原目录 README、实验结果文件、报告或 `chat/_索引.md`（PDF 优先用 `ccc-paper-converter`，Word/Excel/PPT 用 `office-reader`），**绝不拷贝原始大文件进 Vault**；
2. **结构化编译**：按 `99_Templates/` 和 `SCHEMA.md` 创建或更新对应页面（项目页 / 数据集页 / 方法页 / 文献卡 / ADR 决策），确保 YAML Frontmatter 完整、所有数值可验算、写清 `source_paths`；
3. **织网与登账**：补齐页面间的 `[[双向链接]]`，同步更新 `INDEX.md`，并在 `05_Decisions_Logs/LOG.md` 顶部追加一条带日期的变更记录；
4. **体检放行**：运行下方 `wiki_lint.py`，确认 0 断链、0 失效路径、0 YAML 缺失。

### 3. `wiki-lint`（知识库健康体检）
定期或在批量编译后运行自动体检脚本：
```powershell
<SKILLS_MCP_ROOT>\python\envs\ccc-docling\Scripts\python.exe <SKILLS_MCP_ROOT>\skills\junzan-wiki\scripts\wiki_lint.py
```
检查项：
- YAML Frontmatter 必填字段（`type`, `title`, `updated`）；
- 所有 Obsidian `[[wikilinks]]` 是否存在断链；
- `source_paths` 与 `chat_index` 中的本机文件/目录是否真实存在；
- 是否存在无入链的孤岛页面（排除 `INDEX`、`SCHEMA`、`Workbench`、`LOG` 及 `99_Templates/`）。

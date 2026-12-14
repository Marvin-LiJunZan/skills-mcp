---
name: paper-corpus-index
description: 为指定专题的 Markdown 全文建检索索引，并返回带论文和原文位置的证据片段。
---

# 全文证据索引

**从这里开始**　一个专题的规范化全文清单，或明确的 MD 目录、DOI 和文件对应表。

1. 按清单选取全文；把解析日志、翻译副本和其他专题剔出索引范围。记录 paper_id、附件哈希、文件、章节或页码；表、图和图注分别保留定位。

2. 使用 paper-rag 的 index/query 进行关键词检索。其分块编号以文件名生成；不同目录常都叫 markdown.md，索引时以 paper_id＋源路径＋块序号确定片段身份。中文查询再用术语、别名或全文定位复查召回。

3. 抽取一条已知数值和一句原文做回查，确认来自正确论文与位置。返回可引用的原文和证据位置，区分作者本研究、作者引用的前人工作和读者推断。

**交付**　能按问题查回论文位置的专题语料索引。

从仓库根运行 `python skills/paper-rag/scripts/paper_rag.py index --dir 专题文献目录 --db 专题索引.json`，随后 `python skills/paper-rag/scripts/paper_rag.py query --db 专题索引.json --query 检索词`。专题暂存区给每篇规范 MD 取含稳定键的文件名，并保存键到原文的映射。结果复核时使用来源路径和块位置。

## 来源与具体取用

- [paper-rag](../../../skills/paper-rag/SKILL.md)：分块检索和跨论文问答。
- [说明.md](../../../literature_corpus/说明.md)：全文与源附件映射。
- [PaperNotes](../../../skills/PaperNotes/SKILL.md)：研究卡片可连接 Zotero 阅读资料。

本机 Codex 使用目录联接加载本入口。要访问相对路径或运行仓库自带工具，先定位仓库内的本文件；本机仓库根为 `C:/AI_projects/skills_mcp`。

---
name: paper-venue-screen
description: 按指定版本核对中科院分区、JCR 或中文核心目录，输出逐篇入选理由。
---

# 分区与中文核心筛选

**从这里开始**　候选题录、用户要求的体系及核对用目录版本。

1. 本套实操默认外文按中科院大类一区、二区；中文按北大核心。若用户指定小类、JCR、CSCD或其他目录，按该次口径另存字段，写清目录年与论文年。

2. 先用 ISSN/eISSN 定刊，再核对刊名更名、同名与增刊。Scholar Studio rank 可给线索；需要与指定版目录匹配才能定等级。only-top 的筛选包含 Top/Q1/一区条件，会遗漏部分二区。

3. 将每篇标成纳入、排除或待核，附体系、版本、等级/目录条目、来源与理由。预印本和会议论文另标类型，保留原候选集。用边界样例核对二区被纳入、未知来源不被判入选。

**交付**　带版次和核验来源的筛选表。

附带离线筛选器 `scripts/screen.py`。它按已提供的目录证据进行判定；从源库获取和核对证据是前置工作。输入和示例见 `python scripts/screen.py --help`。

## 来源与具体取用

- [scholar_engine.py](../../../mcp/scholar-studio-mcp/scholar_engine.py)：现成的期刊查询及 only-top 的实际口径。
- [journals.json](../../../research_intelligence/config/journals.json)：中文期刊别名和目录类别。
- [README.md](../../../research_intelligence/README.md)：不同收录体系按所用版本核验。

本机 Codex 使用目录联接加载本入口。要访问相对路径或运行仓库自带工具，先定位仓库内的本文件；本机仓库根为 `C:/AI_projects/skills_mcp`。

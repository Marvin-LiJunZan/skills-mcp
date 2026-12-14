---
name: paper-zotero-register
description: 将入选题录去重归入指定 Zotero 集合，补中文译题，并返回可回查的条目键。
---

# Zotero 题录入库

**从这里开始**　筛选表、目标 Zotero 库和集合；可导入 RIS/BibTeX。

1. 先读目标集合，按规范化 DOI、数据库号、题名＋首作者＋年份依次匹配。疑似重复或预印本与正式版保留关联，逐项判定。跨集合优先给已有条目加集合。

2. 保留原文题名；英文译题存入当前客户端支持的译题字段，否则存入 Extra 的独立字段。保留已有人工译名。PDF 缺失只标附件状态。用 PyZotero/API 的条目模板和版本机制更新授权的库。

3. 回读本次条目，核查集合键、原题、译题、附件状态和 Zotero key。不可写时生成带稳定标识的导入文件及待同步清单，报告实际入库数。

**交付**　Zotero 键与题录对照、去重和新增记录。

## 来源与具体取用

- [pyzotero](../../../skills/scientific-agent-skills/skills/pyzotero/SKILL.md)：集合、条目模板及版本感知更新。
- [ccc-literature-scout](../../../skills/ccc-literature-scout/SKILL.md)：跨检索源匹配元数据。
- [PaperNotes](../../../skills/PaperNotes/SKILL.md)：保留关联题录与阅读资料的标识。

本机 Codex 使用目录联接加载本入口。要访问相对路径或运行仓库自带工具，先定位仓库内的本文件；本机仓库根为 `C:/AI_projects/skills_mcp`。

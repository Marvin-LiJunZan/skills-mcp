---
name: vivid-domain-library
description: 将指定 Zotero 专题集合或 paper2assets 素材包整理成带页码、图注和原文链接的本地参考图库，供 Vivid 选图和复核。
---

# 专题文献图表建库

接受 Zotero 转换语料的 catalog.jsonl 与集合完整路径/键，或一组 paper2assets 素材包。已有 MinerU 图表清单可直接利用；需要重新裁图时参考[来源及裁切策略](references/sources.md)。只给 PDF 时先调用现有转换器。多个图库使用各自输出目录。

从本 skill 目录任选一个入口：

```powershell
python scripts/build_library.py --catalog "<语料目录>/catalog.jsonl" --collection "<集合完整路径或键>" --out "<专题目录>"
python scripts/build_library.py --bundle "<第一篇素材包>" --bundle "<第二篇素材包>" --out "<专题目录>"
```

打开 gallery.html 浏览本机原图，figures.csv 按来源标识索引，papers.csv 记录题名、年份和可用全文。收录当前集合关联的附件，包括库中登记但缺全文的记录；集合范围按 catalog.jsonl 检索。盘点整个 Zotero 集合时，另与集合题录比较，补列没有附件记录的论文。

核对图号、图注、页码、子图及原文后，再标明数据图、架构图、照片或待定。图号若仅见于图注，应从原页确认。由 Vivid 按已选参考图制作模板时，引用源图和自己的数据分别登记。现有 Vivid 的顶刊导入器有固定期刊配额，而且 commit 会清理其专用输出目录；普通专题优先使用独立图库。明确要求写入工作台时，仅对当前专题做增量适配，复核其他专题条目仍可用。

用户要求添加领域选项卡时，提供上步生成的专题目录、Vivid 的 workbench 目录和原图所在的根目录。多个来源可重复传入 `--source-root`。例如：

```powershell
python scripts/publish_topic.py --library "<专题目录>" --workbench "<Vivid>/workbench" --source-root "<语料或素材根目录>" --topic "水泥基材料孔隙" --slug cement-pores
```

工作台的数据图页和架构图页均会出现专题入口。同一 slug 可重复更新。专题页面保存浏览器可读的图片副本、论文标识或 DOI、页码和图注；原始记录保存在专题目录的两份 CSV 中。发布后从两个入口各打开一次，核对图片与来源。

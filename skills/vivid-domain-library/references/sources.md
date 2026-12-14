# 按功能取用的来源

| 来源 | 在这里的用法 |
|---|---|
| 本地 `literature_corpus/说明.md`、`tools/mineru/zotero_batch.py` 和 `skills/ccc-paper-converter` | 沿用已解析的 Markdown、assets.json 和 Zotero 父条目。附件匹配按完整路径/键，图像按其实际页码及图注定位。 |
| 本地 `skills/vivid-illustration-skill/workbench/scripts/zotero_top_journal_ingestor.py` | 复用“候选→看图→入库”的顺序；其默认期刊列表仅用于已有顶刊专区。 |
| [Microsoft ResearchStudio · paper2assets](https://github.com/microsoft/ResearchStudio/blob/main/ResearchStudio-Reel/skills/paper2assets/SKILL.md) | 脚本可直接读取其 assets/meta/metadata.json、figures.json、text.txt，以包根解析图片路径。优先使用已经生成的素材包；取图时无需运行海报、配音等下游环节。 |
| [llm-for-zotero · analyze-figures](https://github.com/yilewang/llm-for-zotero/blob/main/src/agent/skills/analyze-figures.md) | 采纳按指定附件核对裁图、结合图注和邻近正文解释子图的做法。`paper_read` 属于插件宿主；在本地语料路径上使用已有 PDF 检查工具。 |

候选图缺文件时保留记录，图库标为缺图。若需要二维数据，从已确认的单个子图开始另调数值抽取。

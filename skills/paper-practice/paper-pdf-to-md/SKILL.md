---
name: paper-pdf-to-md
description: 把学术论文、标准规范和扫描 PDF 转为可离线阅读的 Markdown。使用本地 MinerU 做版面识别和 OCR，交付 LaTeX 公式、Markdown 表格、插图、PDF 原图及页码质检记录。
---

# PDF 转 Markdown

从已核对的 PDF 开始。用本地 MinerU 解析全部页面；标准档优先按 PDF 的 SHA-256 复用 Zotero 语料库同一文件的解析。保留原 PDF 和原始页码，用于复查公式、表头和扫描字形。

在本机仓库根 `C:/AI_projects/skills_mcp` 运行：

```powershell
& python/miniconda3/python.exe skills/paper-practice/paper-pdf-to-md/scripts/convert.py --pdf "论文.pdf" -o "转换结果"
```

多个 PDF 可跟在 `--pdf` 后。质量档位可选 `--tier standard` 或 `--tier advanced`，以文件名和内容哈希区分同名论文。输出包含：

- `article.md` 和本地插图。编辑表格采用 Markdown 竖线语法。每个识别出的插图区域附 PDF 原图及原文页链接。
- `source.pdf`、`figure-originals.pdf` 和 `figure-sources.json`。图件 PDF 从原文页按边界截取，保留该区域的矢量和位图内容。能从 PDF 独立提取的位图和透明蒙版同时存入 `source-images/`；清单按图记录文件、像素尺寸和哈希。扫描件的原始图像可能是一整页。
- `markdown-quality.json` 登记原文件哈希、页数、图表和公式数量、离线图片可读性及异常。公式使用 Pandoc 和 KaTeX 检查。对需要引用的数值、公式系数及扫描符号，按记录页码与原 PDF 核对。结构检查通过仅表示对应检查项通过。

批量语料的原始解析保存在 [本地 MinerU 流程](../../../tools/mineru/README.md) 管理的目录中。可用 [CCC 转换工具](../../ccc-paper-converter/SKILL.md) 衔接 BibTeX 绑定和数据表汇总。已有出版商 XML 且需要精确公式时可用 [XML 转 Markdown](../paper-xml-to-md/SKILL.md)。

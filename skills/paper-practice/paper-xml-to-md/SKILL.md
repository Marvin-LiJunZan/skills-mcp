---
name: paper-xml-to-md
description: 将本地 Elsevier 全文 XML 或 ScienceDirect DOI 转为可离线阅读的 Markdown。交付 LaTeX 公式、原生表格、出版商高分辨率原图及逐篇质检结果。
---

# 出版商全文 XML 转 Markdown

在本机仓库根 `C:/AI_projects/skills_mcp` 运行。输入本地 XML 时，使用 Elsevier Article Retrieval 返回的含 `coredata` 和 `originalText` 的全文。原图可随 XML 放在同目录或 `figures/`；缺少的原图按出版商对象标识获取。通过 DOI 在线获取使用 Windows 用户环境变量 `ELSEVIER_API_KEY`。

```powershell
& python/miniconda3/python.exe skills/paper-practice/paper-xml-to-md/scripts/convert.py --xml "论文/article.xml" -o "转换结果"
& python/miniconda3/python.exe skills/paper-practice/paper-xml-to-md/scripts/convert.py --doi 10.1016/j.jrmge.2022.10.004 -o "转换结果"
```

多个文件或 DOI 可跟在同一选项后。已有 WoS 矩阵时，沿用 CCC 的 `elsevier-fulltext --matrix` 入口，见 [CCC 检索技能](../../ccc-literature-scout/SKILL.md)。

每篇交付 `article.md`、`figures/`、原始 XML 和 `markdown-quality.json`。行内和独立公式使用美元符号定界，保留原编号。上下标以 Unicode 或 LaTeX 排版，合并表头和单元格展开为 Markdown 表格。校验包含禁用 HTML 的表格解析、原文公式与编号、KaTeX 排版和离线图片解码。质检为 `review` 时打开逐项记录；补齐原图后可重跑。

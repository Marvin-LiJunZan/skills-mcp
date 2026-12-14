---
name: paper-figure-to-dataset
description: 将科学论文的单个已定位图表提取为带来源、坐标标定和叠图校验的数据记录，适用于曲线、散点或柱图的数值恢复和训练样本整理。
---

# 文献图表数值提取

输入原论文或明确出处的图片、图号/子图、图例与轴单位。原始数据表、补充 CSV 或 Origin 工程可用时优先取原数值并登记来源。需要从图像读数时，先裁出单个坐标系，记录轴类型和刻度像素与数值的配对。每个轴至少取两个分开的锚点，记录颜色/符号到系列的映射。断轴或多轴必须分段或分别处理。

- 本机 CivilChart 的入口是 `C:/AI_projects/_curve_digitization_push_stage/CivilChart_Extractor/extract_panel.py`。在带 OpenCV、NumPy、Pillow、SciPy 的 Python 环境运行；line 分支还需要项目文档指定的权重。调用 `python <extract_panel.py> <裁图> <panel.json> <输出目录>`。在其 README 查 box、ticks、kind、categories 的示例。保留 records.json 和 records.csv。
- 简单颜色分离或需要另一种提取方法交叉核对时，见 [digitize-plots 与本地引擎](references/sources.md)。两条路线都用各自的标定和回投检查。外部 digitize-plots 的普通 x,y CSV 按其独立路径交付；下述脚本接收 CivilChart records.json。
- 提供 source.json，格式见下例。paper_id、figure_id 和 locator 标识出处。材料、工况及试件映射依据图例或正文填写；资料未报单位时用 unknown。运行脚本产出 points.csv、provenance.json 和 overlay.png。

```json
{"paper_id":"论文 DOI 或馆藏键","figure_id":"馆藏图号或专题库 figure_id","locator":"PDF 第 6 页，图 3b","x_unit":"%","y_unit":"MPa","series_labels":{"#336699":"图例中的标签"},"specimens":{"#336699":"原文试件编号"}}
```

```powershell
python scripts/link_records.py --records extraction/records.json --image panel.png --source source.json --out dataset
```

在 overlay.png 检查点、折线交叉处、柱边以及遗漏的系列，再用原图刻度抽查数值。柱端读数看 end，堆叠段长度看 value；中心坐标留作位置。将确认项和待复核项分别交付，points.csv 初值 pending。训练前按原论文/试件分组，记录像素恢复值与实测原始值的区别。

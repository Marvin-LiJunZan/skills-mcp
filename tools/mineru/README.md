# ResearchOS 文献图表解析

已部署 MinerU 4.2.3，独立环境位于 python/envs/researchos-mineru，模型位于 python/models/mineru。

## 使用

双击本目录 Start_MinerU.bat，选择 PDF。也可以将 PDF 拖到这个启动文件上。ResearchOS 百宝箱提供同名的「MinerU 文献图表解析」入口。

默认在 PDF 所在目录创建「文件名_解析」文件夹，包含 markdown.md、images、middle_json.json 和 structured_content.json。Markdown 使用相对路径引用图片，保存和移动时请保留整个结果目录。

已有结果目录会提示选择新目录，方便保留原结果。

命令行可指定输出目录及质量档位。

```powershell
python/miniconda3/python.exe tools/mineru/convert.py "论文.pdf" --output "解析结果" --tier standard
```

可选 basic、standard、advanced。默认 standard，扫描件自动识别。使用 --pages "1-3" 可仅解析指定页，使用 --cpu 可切换 CPU 推理。

## 资源使用

每次解析在独立进程内执行，完成后退出。进程以低于正常的优先级运行，CPU 算子线程配置为 4，VLM 并发为 1。跨窗口任务由文件锁串行执行，模型通过 DirectML 和 llama.cpp Vulkan 使用显卡。

本机 RTX 5070 Ti 配备 16 GB 显存。OXR 官方本地部署起步要求 24 GB 显存，本部署使用 MinerU。

## 版本与许可

MinerU 代码和模型资源均来自官方发布渠道。MinerU 当前许可采用 Apache 2.0 并附加商业规模与在线服务署名条款。

- https://github.com/opendatalab/MinerU
- https://opendatalab.github.io/MinerU/reference/output_files/
- https://github.com/opendatalab/MinerU/blob/master/LICENSE.md

## Zotero 全库队列

Zotero 打开后，通过只读本地 API 获取个人库和群组库的文献及分类。按 PDF 的 SHA256 去重，不修改原库。正式盘点应在其他导入、去重、移动分类任务结束后运行；元数据读取期间发生变更会中止。

```powershell
& python/envs/researchos-mineru/Scripts/python.exe tools/mineru/zotero_batch.py inventory
& python/envs/researchos-mineru/Scripts/python.exe tools/mineru/zotero_batch.py run
& python/envs/researchos-mineru/Scripts/python.exe tools/mineru/zotero_batch.py status
```

输出到项目根目录 `literature_corpus/`：`索引.md`、`catalog.jsonl`（每条附件来源）、`inventory.json`（缺失报告）、`progress.json`、`queue.sqlite`。每个唯一 PDF 对应 `documents/哈希前两位/完整哈希/`，保存完整 Markdown、图片、原始结构、Zotero 元数据、图表清单及完整性检查结果。`assets.json` 中包含图表页码、边界框、图注，供后续筛选。来源许可保留在元数据中；当前只提取语料，不执行模型训练或自动导入 Vivid。

`stop` 会在当前文献完成后暂停，`resume` 可续跑。已完成任务不重复解析。默认单篇最多重试 2 次，每篇超时 3 小时，完整解析所有页面。失败输出保留在 `rejected/`；日志位于 `logs/`。图像存在、页数完整等自动检查通过不代表语义准确，真实论文仍需抽检。`--limit 3` 可以先跑 3 篇。索引每 10 篇及退出时更新，`progress.json` 每篇更新。

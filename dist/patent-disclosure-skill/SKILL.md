---
name: patent-disclosure-skill
description: "Comprehensive Intellectual Property (IP) Engineering Suite: China Copyright Protection Center (CPCC) R11 Software Copyright standard application, character limit audits, 60-page code PDF generation, and CNIPA Invention / Utility Model patent disclosure authoring."
metadata:
  short-description: "CPCC R11 Software Copyright & CNIPA Patent Suite"
description_zh: 中国软件著作权 R11 网申与 CNIPA 专利交底书全流程套件，含字数红线校验、60 页源码鉴别材料与操作说明书规范。
description_en: End-to-end suite for China CPCC R11 software copyright filing and CNIPA patent disclosure, with character-limit audits and 60-page source-code exhibit generation.
version: 1.0.0
author: Junzan Li
category: legal
---
# 专利与计算机软件著作权申报实务工程套件 (Patent & Software Copyright Suite)

本技能库提供针对**中国版权保护中心（CPCC）计算机软件著作权（软著 R11 官方流程）**与**国家知识产权局（CNIPA）发明专利/实用新型专利技术交底书**的全流程编制、自动化校验及合规排版规范。

---

## 核心功能与模块索引

1. **CPCC R11 软著网申全流程与字段字数强校验**（收录官网最新 R11 系统的 6 步流程与 10 大必填字段字数限制）：
   * 详细操作规程见 [`docs/01_CPCC_软著R11网申填报规范与字数红线指南.md`](docs/01_CPCC_软著R11网申填报规范与字数红线指南.md)
   * 标准空白要素模板见 [`templates/01_计算机软件著作权登记申请表填报要素表_标准模板.md`](templates/01_计算机软件著作权登记申请表填报要素表_标准模板.md)
   * 自动化字数校验脚本见 [`scripts/verify_r11_elements.py`](scripts/verify_r11_elements.py)
2. **软著核心鉴别材料编制（60页源码与操作说明书）**：
   * 详细编制规程见 [`docs/02_软著鉴别材料编制规范_源代码60页与说明书.md`](docs/02_软著鉴别材料编制规范_源代码60页与说明书.md)
   * 60页源码提取生成器见 [`scripts/generate_code_60pages.py`](scripts/generate_code_60pages.py)
   * Word 矢量转 PDF 工具见 [`scripts/convert_docx_to_pdf.py`](scripts/convert_docx_to_pdf.py)
3. **CNIPA 发明专利与实用新型专利撰写**：
   * 专利法合规与交底书撰写指南见 [`docs/03_CNIPA_发明与实用新型专利交底书撰写指南.md`](docs/03_CNIPA_发明与实用新型专利交底书撰写指南.md)
   * 发明专利技术交底书模板见 [`templates/02_发明专利技术交底书_标准模板.md`](templates/02_发明专利技术交底书_标准模板.md)
   * 实用新型专利技术交底书模板见 [`templates/03_实用新型专利技术交底书_标准模板.md`](templates/03_实用新型专利技术交底书_标准模板.md)
4. **知识产权“三位一体”协同保护与时间窗口控制**：
   * 专利、软著与核心期刊论文时间先后控制见 [`docs/04_知识产权三位一体协同保护与时间窗口控制.md`](docs/04_知识产权三位一体协同保护与时间窗口控制.md)

---

## 模块一：CPCC R11 软件著作权登记标准资料项与强校验规范

官网 R11 申报系统的 6 步流程中，最核心且最易出错的是 **第 3 步（软件开发信息）** 与 **第 4 步（软件功能与特点）**。

### 1. 软件开发信息 10 大必填要素（字符红线表）

| 官网填报字段 | 字符数限制 | 标准范例（以实际工程项目为例） |
| :--- | :---: | :--- |
| **开发的硬件环境** | **0 / 50 字** | `Intel Core i7/i9处理器，16GB内存，512GB SSD存储，具备网络及USB接口` (49字) |
| **运行的硬件环境** | **0 / 50 字** | `x86_64架构CPU，8GB内存，NVIDIA GPU或通用显卡，10GB可用空间` (42字) |
| **开发该软件的操作系统** | **0 / 50 字** | `Windows 10 / Windows 11 64位专业版操作系统` (34字) |
| **软件开发环境 / 开发工具** | **0 / 50 字** | `VS Code、PyCharm、Node.js 20、Git` (30字) |
| **该软件的运行平台 / 操作系统** | **0 / 50 字** | `Windows 10 / Windows 11 64位操作系统` (31字) |
| **软件运行支撑环境 / 支持软件** | **0 / 50 字** | `Python 3.11、PyTorch 2.6、Flask 3.1、Electron 30` (45字) |
| **编程语言** | **多选 + 0/120字** | 勾选 `HTML`、`Python` 等；补充输入：`Python, JavaScript, HTML, CSS` (29字) |
| **源程序量** | **整数 行** | 输入纯正整数，如 `12769` |
| **开发目的** | **0 / 50 字** | `解决承压管道焊缝检测中人工耗时长、缺陷易漏检与追溯困难问题，实现自动化辅助检测与质量追溯。` (45字) |
| **面向领域 / 行业** | **0 / 50 字** | `石油化工、能源动力及特种承压设备制造中管道焊缝无损检测与智能质检领域。` (35字) |

### 2. 软件功能与特点（重点审核与红线）

#### ① 【软件的主要功能】（强制要求：500 ~ 1300 字）
* **系统校验红线**：**字符数必须在 500 到 1300 之间**！低于 500 字，系统直接阻断无法下一步；高于 1300 字，超长内容会被强制截断。
* **推荐结构（约 750~850 字）**：
  * 首段（应用背景、主要目的与整体架构定位）；
  * 核心功能 1：数据采集、格式兼容、算法模型调用与推理定位；
  * 核心功能 2：交互式可视化、阈值动态调整、列表展示与统计面板；
  * 核心功能 3：关键特征与几何形态计量分析；
  * 核心功能 4：工业规范与规则引擎辅助评定；
  * 核心功能 5：连续流式抽帧与时空关联去重机制；
  * 核心功能 6：结构化数据生成、单任务ZIP包下载与A4矢量PDF打印导出；
  * 核心功能 7：桌面与Web多端交互、工程标识与历史资产快速复用。
* **合规要求**：严禁虚夸未经实测验证的外设硬件或脱离代码事实的非真实特性。

#### ② 【软件的技术特点】（标签勾选 + 0/100 字文本）
* **标签推荐**：勾选【人工智能软件】、【大数据软件】、【物联网软件】。
* **输入框文本（严格 ≤ 100 字）**：
  `系统基于Python后端与Electron桌面架构，集成YOLO11n检测算法与OpenCV流处理，结合跨帧IoU去重与规则引擎，支持CPU/GPU推理、结构化数据保存及A4质检报告导出。`（87字）

#### ③ 【程序鉴别材料】（一般交存，上传 PDF 格式）
* **规格要求**：取同一源码流连续前 30 页 + 连续后 30 页，**整整 60 页**，每页固定 50 行代码，共计 3,000 行。
* **页眉页脚**：页眉右上角：`【软件全称】 【软件版本号】`；页脚居中：`第 X 页 共 60 页`。

#### ④ 【文档鉴别材料】（一般交存，上传 PDF 格式）
* **规格要求**：软件用户操作与使用说明书，具备规范封面、目录、章节及系统真实运行截图，配清晰图题。

#### ⑤ 【其他相关证明文件】（上传 PDF 格式）
* 著作权人单位证明（加盖公章的事业单位法人证书或企业营业执照复印件扫描件 PDF）。

---

## 模块二：CNIPA 专利申报实务规范

### 1. 发明专利 vs 实用新型分工
* **发明专利**：保护算法原理、模型计算流程、时空去重逻辑、系统软件架构等无形技术方案。
* **实用新型专利**：**仅保护物理产品之形状、构造或其结合**（如机械铰接机架、强磁轮组、丝杆导柱、隔振箱），**全文严格排除任何纯软件算法或代码**。

### 2. 三位一体协同保护与优先权时间窗口
* **核心铁律**：发明专利申请日必须**早于**学术论文网络刊出（Online First）或预印本（arXiv）公开日！否则公开的论文将构成该专利的现有技术，直接导致发明专利丧失新颖性而被驳回。

---

## 模块三：自动化工具调用指南

### 1. 软著要素字数校验
在录入系统或交付材料前，运行要素校验器快速核验各字段是否在法定字数区间内：
```bash
python scripts/verify_r11_elements.py
```

### 2. 60页标准源码文档提取
自动从项目代码中提取前30页后30页（每页50行，共3000行）并完成分页：
```python
from scripts.generate_code_60pages import extract_and_format_code
from pathlib import Path

source_files = [Path("main.py"), Path("expert_system.py")]
extract_and_format_code(
    source_files=source_files,
    software_name="XX系统软件",
    software_version="V1.0",
    output_txt_path=Path("03_软件源代码文档_60页标准版.txt")
)
```

### 3. Word 转 PDF 工具
基于 Windows Word 原生 COM 引擎高质量导出矢量 PDF：
```bash
python scripts/convert_docx_to_pdf.py input.docx output.pdf
```

### 4. 修复官网打印页面“缩在中间不铺满A4”PDF工具
自动识别表格内容、裁切四周巨幅留白、等比缩放至标准 A4 页面铺满排版：
```bash
python scripts/fix_cpcc_print_pdf.py input.pdf output_A4.pdf
```

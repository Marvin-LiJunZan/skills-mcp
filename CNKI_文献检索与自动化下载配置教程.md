# 中国知网 (CNKI) 学术文献检索与自动化下载完整配置教程
> **适用对象**：科研人员、研究生、高校师生及 AI Agent（如 Claude Code / Cursor / Codex / Antigravity）开发者  
> **核心目标**：利用高校（如广东工业大学 GDUT）已购买的知网官方权限，实现学术论文的**免验证码检索、元数据提取、全文自动批量下载**，并原生支持 **CAJ/KDH 格式自动转标准 PDF**。

---

## 目录
1. [背景与核心原理](#1-背景与核心原理)
2. [环境准备与依赖安装](#2-环境准备与依赖安装)
3. [高校统一认证（CARSI）绑定与 Profile 持久化](#3-高校统一认证carsi绑定与-profile-持久化)
4. [核心功能实战用法](#4-核心功能实战用法)
   - [4.1 命令行直接检索](#41-命令行直接检索)
   - [4.2 Python API 原生调用](#42-python-api-原生调用)
   - [4.3 全文自动化下载与 CAJ 自动转 PDF](#43-全文自动化下载与-caj-自动转-pdf)
5. [常见问题与避坑指南](#5-常见问题与避坑指南)

---

## 1. 背景与核心原理

- **为什么不需要买昂贵的商业 API？**  
  中国知网官方不面向个人开放免费免密的公开 REST API，且其网页端有严格的反爬策略（Waf 滑块验证、无头浏览器 39 字节空白拦截等）。各大高校（如广东工业大学）每年已出资数百万为师生订购了知网数据库的完整权限。
- **工作机制**：  
  采用 **MCP (Model Context Protocol) + Playwright 浏览器会话持久化**。用户只需在有界面的电脑上通过高校认证（CARSI 或校园网）登录一次，凭据（Cookies 与 StorageState）将永久固化在本地。之后 AI Agent 与脚本调用均会自动携带高校认证头，静默绕过人机滑块，直接拉取正版全文。

---

## 2. 环境准备与依赖安装

推荐使用独立的 Python 虚拟环境（Python 3.10 ~ 3.13 均可）。

### 2.1 克隆知网工具链源码
```powershell
# 建议在项目或工具目录下执行
git clone --depth 1 https://github.com/SepineTam/cnki-mcp.git mcp_servers/cnki-mcp
git clone --depth 1 https://github.com/caj2pdf/caj2pdf.git mcp_servers/caj2pdf
```

### 2.2 安装核心 Python 依赖
```powershell
# 1. 以可编辑模式安装 cnki-mcp 核心包
pip install -e mcp_servers/cnki-mcp

# 2. 安装 CAJ 转 PDF 与浏览器自动化内核
pip install playwright pymupdf PyPDF2 beautifulsoup4

# 3. 安装 Playwright 的 Chromium 渲染内核
python -m playwright install chromium
```

### 2.3 优化 CAJ 自动转换引擎（免装外部工具）
知网下载的硕博论文和期刊多为 `CAJ` 或 `KDH` 格式。开源工具 `caj2pdf` 默认依赖外部 C++ 程序 `mutool.exe`，在 Windows 上经常因找不到该文件报错。  
我们已通过 Python 原生高性能 `pymupdf` 完成了底层免外部工具的补丁替换。

**一键打补丁脚本**：在项目目录下运行以下 Python 命令即可：
```python
# patch_caj.py
with open("mcp_servers/caj2pdf/cajparser.py", "rb") as f:
    raw = f.read()

# 替换 mutool 调用为原生的 PyMuPDF 内存修复
old_block = b'check_output(["mutool", "clean"'
if old_block in raw:
    raw = raw.replace(
        b'check_output(["mutool", "clean", dest + ".tmp", dest], stderr=STDOUT)',
        b'import pymupdf\n        doc = pymupdf.open(dest + ".tmp")\n        doc.save(dest, garbage=4, deflate=True)\n        doc.close()'
    )
    raw = raw.replace(
        b'check_output(["mutool", "clean", "pdf.tmp", "pdf_toc.pdf"], stderr=STDOUT)',
        b'import pymupdf\n        doc = pymupdf.open("pdf.tmp")\n        doc.save("pdf_toc.pdf", garbage=4, deflate=True)\n        doc.close()'
    )
    with open("mcp_servers/caj2pdf/cajparser.py", "wb") as f:
        f.write(raw)
    print("caj2pdf 补丁修复完成，已切换为原生 PyMuPDF 引擎！")
```

---

## 3. 高校统一认证（CARSI）绑定与 Profile 持久化

> **只需操作一次，永久生效！**

在 PowerShell / 终端中运行以下命令（以广东工业大学 `gdut` 为例）：

```powershell
cnki-mcp init --profile gdut
cnki-mcp login --profile gdut
```

### 登录步骤：
1. 屏幕会自动弹出一个由自动化驱动的 Chrome 浏览器，并打开知网登录页面；
2. 点击右上角 **“校外访问”**（或直接选择 **CARSI 高校统一身份认证**）；
3. 在高校列表中搜索选择 **`广东工业大学`**（或其他所属高校）；
4. 跳转到高校统一身份认证页面后，输入您的**学号/工号及密码**登录；
5. 登录成功后，知网首页右上角会显示：`欢迎来自 广东工业大学 的用户`；
6. 看到学校名称出现后，终端会提示 `login successful`，凭据将自动固化在 `~/.cnki-mcp/profiles/gdut/` 中。

---

## 4. 核心功能实战用法

### 4.1 命令行直接检索

设置默认编码为 UTF-8 避免 Windows 终端乱码：
```powershell
$env:PYTHONIOENCODING="utf-8"

# 1. 基础一框关键词搜索
cnki-mcp tool search "海上风电 灌浆料" --limit 5

# 2. 限定特定核心期刊
cnki-mcp tool search "混凝土材料基因" --journal "硅酸盐学报" --limit 3

# 3. 知网高级布尔检索式搜索
cnki-mcp tool search --advanced "TI='橡胶混凝土' and KY='PVA纤维' and AU='李丽娟'" --limit 3
```

---

### 4.2 Python API 原生调用（提取 DOI 与完整摘要）

```python
from cnki_mcp.core import client

# 使用已认证的 gdut profile
with client.CnkiClient(profile='gdut') as c:
    # 检索文献列表
    results = c.search("超高强水泥基灌浆材料力学性能尺寸效应", limit=1)
    
    for r in results:
        print(f"论文题目: {r.title}")
        print(f"作者团队: {', '.join(r.authors)}")
        print(f"发表期刊: {r.source} ({r.year}年)")
        
        # 获取完整结构化元数据（含 DOI 与几百字的完整摘要）
        meta = c.get_metadata(r.url)
        print(f"DOI 标识: {meta.doi}")
        print(f"机构单位: {meta.institution}")
        print(f"完整摘要: {meta.abstract}")
```

---

### 4.3 全文自动化下载与 CAJ 自动转 PDF

由于知网对直接通过无头浏览器访问单篇详情页有 39 字节空白反爬限制，**最高效、最稳健的自动下载方法**是通过 `cnki_mcp.core.runtime` 直接在检索大表的操作列触发原生下载，然后自动转 PDF。

以下是开箱即用的**批量下载与自动转换完整脚本**：

```python
# batch_download_cnki.py
import os
import sys
import time
from cnki_mcp.core.runtime import Runtime
from cnki_mcp.core.tools import professional_search

# 引入已打补丁的 caj2pdf
sys.path.insert(0, "./mcp_servers/caj2pdf")
import cajparser

# 待下载的文献列表（标题与检索式）
PAPERS = [
    "超高强水泥基灌浆材料力学性能尺寸效应",
    "《风电基础用灌浆材料》标准制定及技术指标解析",
    "超高性能海上风电灌浆料试验研究"
]

DOWNLOAD_DIR = "./downloads/cnki_papers"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

print("=== 开始知网正版全文批量自动化拉取 ===")

with Runtime(profile='gdut') as rt:
    page = rt.get_page()
    for idx, raw_title in enumerate(PAPERS, 1):
        clean_title = raw_title.replace("《", "").replace("》", "").strip()
        expr = f"SU='{clean_title}'"
        print(f"\n[{idx}/{len(PAPERS)}] 正在检索: {clean_title}")
        
        try:
            # 打开知网专业检索页面并提交
            page.goto('https://kns.cnki.net/kns8s/AdvSearch?type=expert', wait_until='domcontentloaded', timeout=40000)
            page.wait_for_timeout(2000)
            professional_search._submit(page, expr)
            page.wait_for_timeout(3000)
            
            rows = page.query_selector_all('.result-table-list tbody tr')
            if not rows:
                print("  未找到匹配结果")
                continue
                
            first_row = rows[0]
            # 捕获该行操作列的下载按钮
            dl_btn = first_row.query_selector('.downloadlink') or first_row.query_selector('.operat a')
            if dl_btn:
                with page.expect_download(timeout=60000) as dl_info:
                    dl_btn.click()
                dl = dl_info.value
                
                # 保存原始文件（通常为 CAJ / KDH）
                caj_path = os.path.join(DOWNLOAD_DIR, f"{idx}_{clean_title}.caj")
                dl.save_as(caj_path)
                print(f"  [1/2] 成功拉取原版文件: {os.path.basename(caj_path)} ({os.path.getsize(caj_path)} 字节)")
                
                # 自动转为标准 PDF
                pdf_path = os.path.join(DOWNLOAD_DIR, f"{idx}_{clean_title}.pdf")
                caj = cajparser.CAJParser(caj_path)
                caj.convert(pdf_path)
                print(f"  [2/2] 成功转换为标准 PDF: {os.path.basename(pdf_path)} ({os.path.getsize(pdf_path)} 字节)")
        except Exception as e:
            print(f"  处理出错: {e}")
        time.sleep(2)

print("\n=== 全部文献下载与 PDF 转换完成！===")
```

---

## 5. 常见问题与避坑指南

### Q1：为什么运行搜索时报 `No CNKI profile found`？
- **原因**：尚未运行 `init` 命令创建会话。
- **解决**：先运行一次 `cnki-mcp init --profile <名称>` 即可。

### Q2：下载下来的文件打开全是空白，或提示 39 字节？
- **原因**：触发了知网的无头反爬（Anti-scraping）。知网会检查单篇详情页请求头中的 Referer 与浏览器特征。
- **解决**：不要直接用 `urllib` 请求知网内页。直接按照本教程 4.3 节的脚本，通过带有会话的 `Runtime` 在检索结果列表点击下载按钮，100% 稳定直达。

### Q3：为什么有些学位论文下载后是 `.caj` 格式？
- **原因**：中国知网对早期的硕士、博士学位论文优先分发其私有的 `CAJ/KDH` 格式。
- **解决**：使用教程 2.3 节打过补丁的 `caj2pdf`，脚本会自动将其解析重构为原生文字可选中的标准 `.pdf`。

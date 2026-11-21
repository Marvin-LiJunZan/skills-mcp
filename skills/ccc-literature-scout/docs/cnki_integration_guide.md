# CCC Literature Scout: 中国知网 (CNKI) 与高校购买权限接入教程指南

本文档详细介绍了如何使用本地部署的 **中国知网检索与元数据抓取工具链（`cnki-mcp` + Playwright）**，结合高校（如广东工业大学 GDUT）已购买的知网官方权限，实现学术文献的批量检索、元数据提取与全文下载。

---

## 1. 核心运行环境

本技能已经全面整合并固化在项目专属 Python 虚拟环境中，无需全局安装冲突依赖：
- **专属 Python 路径**：`C:\JunzanLi_project\skills_mcp\python\envs\ccc-docling\Scripts\python.exe`
- **知网 MCP/CLI 路径**：`C:\JunzanLi_project\skills_mcp\python\envs\ccc-docling\Scripts\cnki-mcp.exe`
- **源码与插件目录**：`C:\JunzanLi_project\skills_mcp\mcp_servers\cnki-mcp`
- **全局 Agent 技能软链接**：
  - `C:\Users\12830\.codex\skills\cnki-search`
  - `C:\Users\12830\.codex\skills\explore-cnki-view`

---

## 2. 账号与高校权限配置（一次性认证）

知网不对个人提供公开免密 API，必须通过高校 CARSI / 校园网认证绑定 Profile：

```powershell
C:\JunzanLi_project\skills_mcp\python\envs\ccc-docling\Scripts\cnki-mcp.exe init --profile gdut
```
1. 弹出自动化驱动的 Chrome 窗口后，通过广东工业大学统一身份认证或校内网络完成登录；
2. 登录完成后在命令行按回车（Enter），权限将安全固化保存在 `~/.cnki-mcp/profiles/gdut/` 中。

---

## 3. 命令行检索与工具调用语法

### 3.1 基础一框检索
```powershell
$env:PYTHONIOENCODING="utf-8"
C:\JunzanLi_project\skills_mcp\python\envs\ccc-docling\Scripts\cnki-mcp.exe tool search "超高强水泥基灌浆材料" --limit 5
```

### 3.2 限定期刊/来源检索
```powershell
$env:PYTHONIOENCODING="utf-8"
C:\JunzanLi_project\skills_mcp\python\envs\ccc-docling\Scripts\cnki-mcp.exe tool search "混凝土材料基因" --journal "硅酸盐学报" --limit 3
```

### 3.3 知网专业检索式检索（布尔逻辑）
```powershell
$env:PYTHONIOENCODING="utf-8"
C:\JunzanLi_project\skills_mcp\python\envs\ccc-docling\Scripts\cnki-mcp.exe tool search --advanced "TI='海上风电' and KY='灌浆料' and (AU % '华南理工大学' + '广东工业大学')" --limit 5
```

### 3.4 Python API 原生调用示例
```python
from cnki_mcp.core import client

with client.CnkiClient(profile='gdut') as c:
    # 搜索文献
    results = c.search("PVA纤维 橡胶混凝土", limit=5)
    for r in results:
        print(f"[{r.year}] {r.title} - {r.source}")
        # 获取详细元数据（含 DOI 与完整摘要）
        meta = c.get_metadata(r.url)
        print("摘要:", meta.abstract[:100])
```

---

## 4. 全文下载机制与策略

1. **期刊论文（带 DOI）**：
   - 提取 DOI 后，直接通过 SciOpen / Crossref / 官方开放仓储快速下载正版高保真矢量 PDF（例如已成功下载的《硅酸盐学报》论文）。
2. **硕博学位论文与传统知网文献（无公开 DOI）**：
   - 使用持久化 Profile 打开文献页面，点击知网的 `#pdfDown` 或 `#cajDown` 按钮，通过高校授权配额下载全文至 `downloads/` 目录。

# Skills-MCP 科研情报系统

## 目标
面向土木工程材料、智能建造/基础设施、大模型与 Agent、科学图表/曲线数据四个方向，建立全球英文 + 中文文献持续发现、分级、开放获取下载、PDF→Markdown、图表候选页提取和创新线索队列。

## 目录
- config/topics.json：研究方向、检索式、项目关联和方法信号
- config/journals.json：Nature/Science、土木材料、AI期刊及中文期刊监测目录；含 CSCD 2025–2026 可核验名单
- config/conferences.json：AI、CV、机器人等会议监测清单
- config/sources.json：WoS、OpenAlex、Crossref、arXiv、CNKI、官方目录和转换器来源
- config/curve_integration.json：与 238 条曲线项目的接口，不复制/覆盖原始数据
- scripts/daily_pipeline.py：日常检索主程序
- output/YYYY-MM-DD：每日论文 JSON/CSV、日报、分析队列
- output/library/pdfs：合法开放获取 PDF
- output/library/markdown：CCC 转换的 Markdown
- output/library/figure_pages：原文图表所在页候选图
- logs：运行日志

## 首次运行（30天回溯）
在 skills_mcp 根目录执行：
    python/envs/ccc-docling/Scripts/python.exe research_intelligence/scripts/daily_pipeline.py --lookback-days 30 --max-per-query 8 --max-downloads 5

## 每日运行
    python/envs/ccc-docling/Scripts/python.exe research_intelligence/scripts/daily_pipeline.py --lookback-days 7 --max-per-query 10 --max-downloads 5

## 定时任务
以当前 Windows 用户身份运行：
    powershell -NoProfile -ExecutionPolicy Bypass -File research_intelligence/scripts/install_schedule.ps1

默认每天 08:30 运行。电脑需开机且用户会话可用；错过的任务在系统恢复可运行时补跑。

## 重要质量边界
1. 优先使用 CCC 现有 WoS/OpenAlex/Crossref 检索器、CNKI MCP 和 CCC Paper Converter，不重复造轮子。
2. OpenAlex 按具体出版日期检索；WoS 通过 CCC 既有接口检索并按年份二次过滤；CNKI 搜索结果的日期字段不擅自当作发表年份。
3. 只自动下载明确标记为开放获取且能取得直链 PDF 的论文；付费墙/机构授权由用户正常访问，不做绕过。
4. PDF 转 Markdown 后保留 PDF 原件；图表候选页是原文整页截图，供后续人工检查，不声称已经完成精确图表裁切或数值曲线提取。
5. 自动评分是阅读优先级，不是论文质量评价；期刊身份、SCI/SCIE、EI、CSCD/北大核心/CCF 分类须按当期官方目录核验。
6. 自动分析队列提供方法词、项目关联和可迁移问题；“是否创新”必须阅读全文、对照项目现有方法和同领域文献后确认。

## 当前期刊目录口径（2026-11-06）
- CCF 第七版目录于 2026-03-31 正式发布，必须按具体学科查 A/B/C，不可把所有目录收录 venue 写成 CCF-A。
- CSCD 2025–2026 目录区分核心库和扩展库；配置文件中只将 PDF 中能核对的刊名标为 CSCD-Core/Extended。
- 截至 2026-11-06，北大中文核心已正式出版的最新版本仍为 2023 版；2026 版处于专家评审阶段，不能提前标为正式核心。

## 与曲线项目的连接
本系统只读取 C:/JunzanLi_project/constitutive_relation/Scientific_Curve_Reconstruction_20261104 的配置接口。LSTM/RAC 94 条和陈灿辉冻融 144 条仍是两个独立材料域；不会将其强行合并成同一训练域，也不会覆盖原始数据。

# -*- coding: utf-8 -*-
"""Render a local, aggregate-only HTML index for viewing pilot results."""
from pathlib import Path
from html import escape
import json

p=Path(__file__).resolve().parent
a=json.loads((p/"outputs/audit.json").read_text(encoding="utf-8"))
v=json.loads((p/"outputs/provenance_validation.json").read_text(encoding="utf-8"))
rows="".join(f"<tr><td>{escape(k.replace('_',' '))}</td><td class='num'>{val}</td></tr>" for k,val in sorted(a['by_category'].items(),key=lambda x:-x[1]))
doc='''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"/>
<title>Skills-MCP · Skill Induction Research Pilot</title>
<style>
body{font-family:"Segoe UI","Microsoft YaHei",Arial,sans-serif;color:#233747;max-width:1100px;margin:auto;padding:35px;line-height:1.65}
h1,h2{font-weight:600}h1{font-size:28px;border-bottom:2px solid #526d80;padding-bottom:12px}
.meta,.note{color:#64748b}.warning{border-left:3px solid #b98b63;padding:12px 18px;background:#fcfaf6}
.metrics{display:flex;flex-wrap:wrap;gap:20px;margin:22px 0}
.metric{min-width:145px;border-top:2px solid #ccd6dd;padding:8px 12px}
.metric b{font-family:Georgia,serif;display:block;font-size:28px;color:#324b60}
figure{margin:28px 0}img{width:100%;max-width:100%;border:1px solid #e2e8f0}
figcaption{font-size:13px;color:#596a76;margin-top:8px}
table{border-collapse:collapse;max-width:540px;width:100%}td,th{padding:9px 15px;border-bottom:1px solid #e0e5ea}th{text-align:left;background:#f2f5f7}
.num{text-align:right}a{color:#315e78}.small{font-size:13px}
</style></head><body>'''
doc+='<h1>从科研对话到可执行 Skills：证据审计式蒸馏预实验</h1>'
doc+='<p class="meta">本地可复现研究预检 | 2026-10-21 | 独立研究目录，无远程模型调用</p>'
doc+='<div class="warning"><b>重要：</b>这里只进行了语料审计、弱候选筛选和证据完整性测试。没有完成真实智能体对照实验。不能把候选数量、通过的单元测试数解释为LLM性能或论文创新已验证。</div>'
for n,label in [(a['readable_files'],'扫描文件'),(a['parsed_turns'],'解析角色段落'),(a['candidate_events'],'纠错候选'),(v['skill_scaffolds'],'Skill模板草案')]:
    pass
doc+='<div class="metrics">'+''.join(f'<div class="metric"><b>{num:,}</b>{name}</div>' for num,name in [(a['readable_files'],'可读源文件'),(a['parsed_turns'],'角色段落'),(a['candidate_events'],'待核验候选'),(v['skill_scaffolds'],'技能模板草案')])+'</div>'
doc+='<h2>数据完整性与格式问题</h2><figure><img src="figures/fig_a_corpus_coverage.svg" alt="Parser coverage"/><figcaption>文件具备角色头不等于对话完整；321份没有被当前规则解析出角色头。</figcaption></figure>'
doc+='<h2>候选纠错事件</h2><figure><img src="figures/fig_b_weak_candidates.svg" alt="Correction candidate taxonomy"/></figure>'
doc+='<table><thead><tr><th>弱标签类别</th><th class="num">样本数</th></tr></thead><tbody>'+rows+'</tbody></table>'
doc+='<h2>从现有实现到未来验证</h2><figure><img src="figures/fig_c_proposed_method.svg" alt="Method timeline"/></figure>'
doc+=f'<p class="small">证据指针唯一引用数：{v["unique_reference_count"]}；证据引用断链数：{v["broken_reference_count"]}；候选划分：train {a["by_partition"].get("train",0)}，validation {a["by_partition"].get("validation",0)}，test {a["by_partition"].get("test",0)}。</p>'
doc+='<h2>相关研究文件</h2><p><a href="PAPER_DRAFT_ZH.md">中文论文初稿</a> · <a href="RESEARCH_PROTOCOL.md">研究协议</a> · <a href="ANNOTATION_GUIDE.md">标注规范</a> · <a href="outputs/audit_report.md">审计报告</a> · <a href="outputs/skill_proposals.json">Skill草案</a> · <a href="README.md">运行说明</a></p>'
doc+='<p class="note small">私人原文摘录保存在本地 outputs/private_*.csv，不在页面显示，也不应公开。</p></body></html>'
(p/'report.html').write_text(doc,encoding='utf-8')
print("Wrote",p/'report.html')

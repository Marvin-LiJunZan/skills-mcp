# -*- coding: utf-8 -*-
"""
Add Rule 12 (Academic Citation Scope Creep / Attributing Local Data to External References)
to lieflat-less-ai-tone/SKILL.md.
"""
import os

skill_path = r"c:\JunzanLi_project\skills_mcp\skills\lieflat-less-ai-tone\SKILL.md"

with open(skill_path, 'r', encoding='utf-8') as f:
    text = f.read()

rule_12 = """### 12. 学术引文张冠李戴（引文悬挂与论断范围漂移）

AI 在撰写学术综述或方法对比时，习惯将外部文献引用标号挂在句子前半段的主语或方法名后，紧接着在后半句顺手写出具体的统计百分比、工程专有名词（如“全线”、“本工区”）、极端工况数据或作者自己的推论。这种语法结构会导致审稿人判定为“虚假引证”或“文献张冠李戴”（误以为后面的具体实测数据是由该外部文献得出或证明的）。

**触发标记**：
1. 引用标号 `[X]` 紧跟在某个通用算法或理论后，但句子的宾语或结果分句中出现了具体的数值统计（如“占全线 97% 以上”、“占比达 85%”）、工程实测台账特征或未经该文献论证的经验断言；
2. 句子在语意上混淆了“前人文献的通用方法贡献”与“本文依托工程/自身实验的数据现实”。

**改法**：
1. **文献与事实解耦**：将外部文献标号 `[X]` 严格限定在它真正提出的方法或结论词后（如“采用 SMOTE 过采样[24,25]或代价敏感重加权[28]”），绝不延展背书整句；
2. **实测数据单独立项**：将作者自身实测台账、工程现场的统计分布（如“在工程实测台账中，大宗常规围岩占据 97% 以上”）作为独立的前提背景陈述，明确数据出处，杜绝主谓偷换与引文悬挂。

> ❌ 常规过采样或全局代价敏感重加权[24,25,28]容易在离散文本空间产生虚假特征，进而扰动占全线97%以上成熟多数类的判别边界。
> （硬伤：文献[24,25,28]根本未研究该工程，不可能证明“占全线97%以上”！）
>
> ✅ 在工程实测台账中，大宗常规围岩占据97%以上。若采用常规过采样[24,25]或全局代价敏感重加权[28]，不仅容易在离散文本空间引入虚假合成特征，而且全局阈值调整会不可避免地扰动原本规则清晰、占绝大多数的大宗多数类判别边界。

> ❌ 基于深度残差网络的方法[12-14]在复杂断层破碎带中存在高达35%的误报率，难以直接指导施工支护。
> （硬伤：35%是作者自己实验测出来的，挂在[12-14]后看似在指责前人文献公开报道了35%误报率）
>
> ✅ 既有研究常采用深度残差网络[12-14]进行围岩分级。然而在本文依托的复杂断层破碎带工况下，直接应用该类全局模型产生了高达35%的误报率，难以保障初期支护安全。

不改：该文献确实在其正文中明确测算并报告了该统计百分比或该地质区段数据，且作者是在如实转述该文献结论时。


"""

checklist_item = "- 是否避免了学术引文张冠李戴：外部文献引用标号是否只限定在其真实提出的方法/结论后，有没有把作者自己的实验数据、工程统计百分比（如“占全线97%以上”）或自研工况推给外部文献背书\n"

# Insert rule_12 before '## 最终验收'
target = '## 最终验收'
if target not in text:
    raise ValueError("Target '## 最终验收' not found in SKILL.md!")

parts = text.split(target)
new_text = parts[0] + rule_12 + target + parts[1]

# Also add to checklist after '- 非首段是否还有零主语的评论式开头，缺回指成分'
chk_target = '- 非首段是否还有零主语的评论式开头，缺回指成分'
if chk_target in new_text:
    chk_parts = new_text.split(chk_target)
    # Check newline style
    nl = '\r\n' if '\r\n' in new_text else '\n'
    new_text = chk_parts[0] + chk_target + nl + checklist_item.replace('\n', nl) + chk_parts[1]
    print("Added checklist item!")

with open(skill_path, 'w', encoding='utf-8') as f:
    f.write(new_text)

print(f"Successfully updated {skill_path} with Rule 12!")

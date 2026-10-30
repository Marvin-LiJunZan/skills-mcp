#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Auditable, local-only, weakly supervised correction-to-skill research prototype.

No LLM calls, no automatic publication, no modification to source corpora.
Candidate predictions are not ground-truth labels.
"""
from __future__ import annotations

import argparse
import collections
import csv
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "outputs"
INDEX = ROOT / "distill" / "projects_index.json"

ROLE_HEADING = re.compile(
    r"(?im)^#{2,3}\s*(用户(?:\s*[·:：].*)?|助手(?:\s*[·:：].*)?|"
    r"User Input(?:\s*[·:：].*)?|Planner Response(?:\s*[·:：].*)?)\s*$"
)
EXPLICIT_CORRECTIONS = re.compile(
    r"不对|错误|弄错|有问题|不应该|不对吧|不合理|改好|重新|修复|"
    r"重跑|重算|你确定|你搞|你疯|怎么还是|漏了|没有按照|"
    r"不是(?:这样|这个|要|叫你)|不符合|太(?:差|简陋|少|乱|low)|"
    r"not correct|incorrect|wrong|fix it|doesn't work|failed|bug",
    re.I,
)
UNCERTAIN_CORRECTIONS = re.compile(
    r"是不是|为什么|怎么(?:这么|又)|还有(?:什么|没有)|"
    r"能不能|可不可以|检查一下|看看是否|核实",
    re.I,
)
CATEGORIES = {
    "data_integrity": re.compile(
        r"数据泄漏|划分|训练集|验证集|测试集|归一化|特征|"
        r"split|leakage|train|test|mix[- ]?level|GroupKFold", re.I),
    "execution_verification": re.compile(
        r"代码|执行|运行|跑(?:完|起来|一遍|出来)|报错|修复|"
        r"脚本|模型|测试|bug|error|Python|GPU|编译", re.I),
    "evidence_provenance": re.compile(
        r"文献|引用|真实|来源|参考|检索|下载|证据|"
        r"citation|reference|paper|BibTeX|Zotero", re.I),
    "scientific_validity": re.compile(
        r"物理|本构|力学|收敛|边界|荷载|有限元|约束|"
        r"损失|梯度|守恒|能量|FE|PINN|应力", re.I),
    "figure_manuscript": re.compile(
        r"图|配色|标注|刻度|字体|论文|摘要|表格|"
        r"word|latex|tex|plot|figure|caption", re.I),
    "delivery_completeness": re.compile(
        r"全部|完整|不止|遗漏|终稿|目录|备份|结果|"
        r"整体|完成|更新|交付", re.I),
}
SKILL_TEMPLATES = {
    "data_integrity": {
        "trigger": "A scientific ML project requires dataset splitting, preprocessing, or result reporting.",
        "procedure": ["Identify independent entities (project, paper, mix, specimen, or subject).",
                      "Fit preprocessing on training entities only; transform holdouts without refitting.",
                      "Check overlaps and report group counts before accepting performance."],
        "checks": ["No shared entity IDs between training and holdout.",
                   "Preprocessors trained only on training data."],
    },
    "execution_verification": {
        "trigger": "An agent claims a code change, model run, or experiment is complete.",
        "procedure": ["Preserve the executable command, environment, configuration, and outputs.",
                      "Execute an appropriate test or reproduction check.",
                      "Report pass/fail evidence and distinguish unexecuted code from verified code."],
        "checks": ["Command exit code and artifact paths recorded.",
                   "Reported metrics can be traced to generated outputs."],
    },
    "evidence_provenance": {
        "trigger": "An agent writes scientific claims, references, or evidence summaries.",
        "procedure": ["Resolve each claim to an identifiable source or result artifact.",
                      "Verify citation identity and relevance instead of inventing metadata.",
                      "Retain evidence IDs for each generated claim."],
        "checks": ["Every bibliographic entry has a verifiable source.",
                   "Unsupported claims explicitly marked."],
    },
    "scientific_validity": {
        "trigger": "A scientific or engineering model is proposed or modified.",
        "procedure": ["List the relevant physical/numerical invariants and expected units.",
                      "Run checks on representative and failure cases.",
                      "Separate numerical fit from physical validity."],
        "checks": ["Relevant invariant checks executed with documented tolerances.",
                   "Reported scientific conclusion supported by validation."],
    },
    "figure_manuscript": {
        "trigger": "Computational results are incorporated into scientific figures or a manuscript.",
        "procedure": ["Freeze a canonical numerical result set.",
                      "Generate charts and tables directly from recorded outputs.",
                      "Check captions, units, labels, and text-result consistency."],
        "checks": ["Numerical table entries match stored computations.",
                   "Figure files and plotted quantities can be regenerated."],
    },
    "delivery_completeness": {
        "trigger": "An agent announces final delivery of a multi-artifact research task.",
        "procedure": ["Enumerate requested deliverables and required validations.",
                      "Verify that every file exists and necessary checks were run.",
                      "Report incomplete steps rather than claiming full completion."],
        "checks": ["All requested deliverables accounted for.",
                   "Unverified steps and limitations explicitly disclosed."],
    },
}

def digest(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8", "replace")).hexdigest()

def normalise(text: str) -> str:
    # Canonicalise superficial whitespace/case; preserve non-ASCII content.
    return re.sub(r"\s+", "", text).casefold()

def role_from_heading(heading: str) -> str:
    h = heading.lower()
    if h.startswith(("用户", "user input")):
        return "user"
    return "assistant"

def parse_turns(text: str) -> list[dict]:
    matches = list(ROLE_HEADING.finditer(text))
    turns = []
    for index, m in enumerate(matches):
        body = text[m.end():matches[index + 1].start() if index + 1 < len(matches) else len(text)].strip()
        if body:
            turns.append({"index": index, "role": role_from_heading(m.group(1)),
                          "text": body, "heading": m.group(0).strip()})
    return turns

def classify_correction(user_text: str) -> str:
    head = user_text[:2400]
    if EXPLICIT_CORRECTIONS.search(head):
        return "explicit_candidate"
    if UNCERTAIN_CORRECTIONS.search(head):
        return "ambiguous_candidate"
    return "not_detected"

def category_for(text: str) -> str:
    scores = [(sum(1 for _ in pattern.finditer(text[:1600])), name)
              for name, pattern in CATEGORIES.items()]
    score, name = max(scores, key=lambda row: row[0])
    return name if score > 0 else "other"

def project_partition(project: str, seed: str = "skill-pilot-v1") -> str:
    # Stable group split: no project is allowed in multiple partitions.
    value = int(digest(seed + "::" + project)[:12], 16) / 16**12
    return "train" if value < .70 else ("validation" if value < .85 else "test")

def records_from_index(index: list[dict]) -> list[dict]:
    records = []
    for project in index:
        for record in project["file_records"]:
            rel = Path("chats") / record["file"]
            source = ROOT / rel
            records.append({"project": project["project"], "path": rel.as_posix(),
                            "source": source, "app": record.get("app", "")})
    return records

def extract(index: list[dict]) -> tuple[dict, list[dict]]:
    sources = records_from_index(index)
    summary = collections.Counter()
    source_hashes = set()
    user_turn_hashes = set()
    hash_partitions = collections.defaultdict(set)
    candidates = []
    parse_counts = collections.Counter()
    for rec in sources:
        summary["listed_files"] += 1
        if not rec["source"].is_file():
            summary["missing_files"] += 1
            continue
        content = rec["source"].read_text(encoding="utf-8", errors="replace")
        summary["readable_files"] += 1
        source_hashes.add(digest(content))
        turns = parse_turns(content)
        summary["parsed_turns"] += len(turns)
        if not turns:
            summary["zero_role_files"] += 1
        for turn in turns:
            parse_counts[turn["role"]] += 1
        for i, turn in enumerate(turns):
            if turn["role"] != "user":
                continue
            summary["user_segments"] += 1
            turn_hash = digest(normalise(turn["text"]))
            hash_partitions[turn_hash].add(project_partition(rec["project"]))
            if turn_hash in user_turn_hashes:
                summary["duplicate_user_segments"] += 1
                continue
            user_turn_hashes.add(turn_hash)
            # This is not a correction without a preceding assistant turn.
            if i == 0 or turns[i - 1]["role"] != "assistant":
                summary["no_adjacent_assistant"] += 1
                continue
            verdict = classify_correction(turn["text"])
            if verdict == "not_detected":
                continue
            evidence_id = "ev_" + digest(rec["path"] + ":" + str(turn["index"]) + ":" + turn_hash)[:16]
            category = category_for(turn["text"])
            candidates.append({
                "evidence_id": evidence_id, "project": rec["project"], "app": rec["app"],
                "path": rec["path"], "user_turn_index": turn["index"],
                "preceding_assistant_turn_index": turns[i-1]["index"],
                "role_parser": "markdown_heading_v1",
                "source_sha256": digest(content),
                "user_sha256": turn_hash,
                "candidate_type": verdict, "category": category,
                "partition": project_partition(rec["project"]),
                "excerpt": re.sub(r"\s+", " ", turn["text"][:500]),
                "preceding_assistant_excerpt": re.sub(r"\s+", " ", turns[i-1]["text"][:280]),
                "gold_label": "", "verified_fix": "", "reviewer": "",
            })
            summary["candidate_events"] += 1
    cross_partition_hashes = {key for key, splits in hash_partitions.items() if len(splits) > 1}
    scanned_candidates = len(candidates)
    candidates = [row for row in candidates if row["user_sha256"] not in cross_partition_hashes]
    summary["quarantined_candidate_events"] = scanned_candidates - len(candidates)
    summary["cross_partition_duplicate_turn_hashes"] = len(cross_partition_hashes)
    summary["candidate_events"] = len(candidates)
    summary["unique_source_hashes"] = len(source_hashes)
    summary["unique_user_segments"] = len(user_turn_hashes)
    summary.update({"parsed_" + k: v for k, v in parse_counts.items()})
    by_type = collections.Counter(r["candidate_type"] for r in candidates)
    by_category = collections.Counter(r["category"] for r in candidates)
    by_partition = collections.Counter(r["partition"] for r in candidates)
    summary_dict = dict(summary)
    summary_dict["by_type"] = dict(by_type)
    summary_dict["by_category"] = dict(by_category)
    summary_dict["by_partition"] = dict(by_partition)
    summary_dict["limitations"] = [
        "Markdown headings can miss nested/raw exported message markers.",
        "Keyword-selected events are NOT manually confirmed corrections.",
        "A reported fix is not necessarily executed or verified.",
        "Text snippets may contain sensitive project data; keep outputs local.",
        "Chronology cannot be established reliably for all source files.",
        "Deduplication is exact after whitespace normalisation, not semantic.",
        "Identical user segments across project partitions are quarantined from candidate outputs.",
    ]
    return summary_dict, candidates

def make_skill_proposals(candidates: list[dict]) -> list[dict]:
    proposals = []
    for category, template in SKILL_TEMPLATES.items():
        events = [e for e in candidates
                  if e["partition"] == "train" and e["category"] == category
                  and e["candidate_type"] == "explicit_candidate"]
        events = sorted(events, key=lambda x: x["evidence_id"])
        if not events:
            continue
        # Templates are editorial starting points, not learned model output.
        proposals.append({
            "skill_id": "draft_" + category,
            "status": "template_scaffold_not_a_learned_or_validated_skill",
            "category": category,
            "trigger": template["trigger"],
            "procedure": template["procedure"],
            "acceptance_checks": template["checks"],
            "candidate_evidence_ids": [e["evidence_id"] for e in events[:12]],
            "total_train_candidate_evidence_count": len(events),
            "annotation_required": True,
            "validation_required": True,
        })
    return proposals

def annotation_sample(candidates: list[dict], per_category: int = 10) -> list[dict]:
    sample = []
    for group in sorted(set(c["category"] for c in candidates)):
        pool = [c for c in candidates if c["category"] == group]
        pool = sorted(pool, key=lambda x: (x["candidate_type"] != "explicit_candidate", x["evidence_id"]))
        sample.extend(pool[:per_category])
    return sample

def save_csv(path: Path, records: list[dict]):
    if not records:
        return
    fields = list(records[0].keys())
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(records)

def validate_evidence(candidates: list[dict], skills: list[dict]) -> dict:
    ids = {c["evidence_id"] for c in candidates if c["partition"] == "train"}
    all_references = [ref for s in skills for ref in s["candidate_evidence_ids"]]
    bad = [ref for ref in all_references if ref not in ids]
    return {
        "train_only_references": len(bad) == 0,
        "broken_reference_count": len(bad),
        "unique_reference_count": len(set(all_references)),
        "skill_scaffolds": len(skills),
        "all_skills_require_review": all(s["annotation_required"] and s["validation_required"] for s in skills),
    }

def render_report(audit: dict, skills: list[dict], n_sample: int, checks: dict) -> str:
    return f"""# Skills-MCP 初步语料审计与技能候选（非论文实验结果）

生成时间（UTC）：{datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}

## 实际本地扫描
- 索引文件：{audit['listed_files']}；可读：{audit['readable_files']}；缺失：{audit.get('missing_files', 0)}
- 可识别角色段落：{audit['parsed_turns']}；用户段落：{audit['user_segments']}
- 规范化去重后的不同用户段落：{audit['unique_user_segments']}
- 去重移除的用户重复段落：{audit.get('duplicate_user_segments', 0)}
- 具有紧邻助手消息且被规则命中的纠错**候选**：{audit['candidate_events']}
- 候选类别：{json.dumps(audit['by_category'], ensure_ascii=False)}
- 候选集分区：{json.dumps(audit['by_partition'], ensure_ascii=False)}
- 可供人工审核的抽样：{n_sample}
- 模板化 Skill 草案：{len(skills)}；训练集证据引用有效：{checks['train_only_references']}
- 真实端到端任务成功率：**尚未测量**
- 人工标注纠错精确率：**尚未测量**

## 必要说明
这是一轮无模型调用、启发式抽取的离线工程预检，不是 LLM 蒸馏实验。候选来源可追溯，但尚未证实“用户反馈=真实纠错”或“助手回复=已验证修复”。生成的技能是手工定义模板+真实候选证据链接，并非模型学习所得，更不能作为论文方法的有效性证明。

## 下一轮科研实验
1. 双人独立标注部分候选，给出 Cohen kappa 或 Krippendorff alpha。
2. 强制跨项目 train/validation/test，测试集不得进入检索库/Skill 生成。
3. 构造有确定性验收的科学编程新任务，评价 no skill / RAG / direct-skill / correction-aware / evidence-audited。
4. 收集执行日志、成本和验收测试，统一参数预算，至少三次随机种子重复。
5. 仅报告实际运行成功率、约束违反率、证据支持率，不用关键词命中替代科研模型得分。

## 检测局限
""" + "\n".join("- " + item for item in audit["limitations"]) + "\n"

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=OUT)
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    index = json.loads(INDEX.read_text(encoding="utf-8"))
    audit, candidates = extract(index)
    skills = make_skill_proposals(candidates)
    sample = annotation_sample(candidates)
    check = validate_evidence(candidates, skills)
    partitions = {p["project"]: project_partition(p["project"]) for p in index}
    (output / "audit.json").write_text(json.dumps(audit, ensure_ascii=False, indent=2), encoding="utf-8")
    (output / "project_partitions.json").write_text(json.dumps(partitions, ensure_ascii=False, indent=2), encoding="utf-8")
    (output / "skill_proposals.json").write_text(json.dumps(skills, ensure_ascii=False, indent=2), encoding="utf-8")
    (output / "provenance_validation.json").write_text(json.dumps(check, ensure_ascii=False, indent=2), encoding="utf-8")
    save_csv(output / "private_all_candidates.csv", candidates)
    save_csv(output / "private_annotation_queue.csv", sample)
    (output / "audit_report.md").write_text(render_report(audit, skills, len(sample), check), encoding="utf-8")
    print(json.dumps({"audit": audit, "validation": check, "annotation_sample": len(sample)}, ensure_ascii=False, indent=2))
    if not check["train_only_references"] or not check["all_skills_require_review"]:
        raise SystemExit("Evidence audit failed")

if __name__ == "__main__":
    main()

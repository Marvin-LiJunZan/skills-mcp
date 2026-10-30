# DATASET DESIGN V1 — Skills-MCP scientific interaction-to-skill study

Status: design proposal + grounded source audit as of 2026-10-21. NOT a finalized labeled dataset.

## Central distinction
A. Research-Interaction-Corpus: raw *private* archives and normalized turns; evidence source only.
B. Correction-Event-Set: human-labeled error/correction/revision/verified repair events, including negatives.
C. Skill-Contract-Set: algorithm outputs typed domain skill documents with provenance and deterministic quality contracts.
D. Scientific-Agent-Benchmark: independent unseen tasks with executable test programs, hidden grader and artifact fixtures.
E. Runs (results): output of agent/baseline experiments, distinct from learning/evaluation assets.

## Existing data: measured not presumed
- 581 indexed files exist and are readable; NOT necessarily unique complete conversations.
- 321 files have no parsed role headings in parser v1; 260 have at least one.
- Parser v1 recovered 8,097 role segments, including 2,229 user segments. This is format-dependent.
- 266 deduplicated weak candidate correction events from adjacent assistant -> user, 143 explicit and 123 ambiguous lexical selections, NOT expert annotations.
- 64 private examples queued for preliminary review; 5 skill *template scaffolds* (NOT model-generated); 6 synthetic smoke tasks.
- Current hash partition: 22 project groups train, 6 validation, 6 test (22/6/6). This is an automatic, unstratified prototype split; redesign and freeze after source quality audit and balance checks.

## A — corpus schema (one row per turn; role unknown allowed)
source_file_id: sha256 of local source, no PII embedded.
project_id: stable anonymized project key.
conversation_id: recovered stable session ID OR null.
turn_id: composite unique ID (source, position).
role: user / assistant / tool / unknown.
timestamp: ISO-8601 with provenance, OR null (never fabricated).
text_ref: PRIVATE internal immutable content pointer.
tool_call_ids: known or empty array.
file_integrity: full / partial / damaged / unknown.
parse_confidence: high / medium / low.
source_license_and_consent: private, cleared, restricted.
hash_content: raw file hash.
Important: prevent nested quote/code block role headings from being mistaken for live message boundaries; preserve exact spans, source hash, export format.

## B — human-annotated feedback event schema
event_id, project_id, conversation_id,
assistant_turn_ids, feedback_turn_ids, repair_turn_ids,
tool_result_ids, source_span_refs, source_file_hashes,
feedback_label: correction / clarification / new_requirement / none / insufficient_context,
issue_type: split_leakage / implementation / provenance / scientific_validity / figure_manuscript / delivery / other,
failure_mode, requested_change, acceptable_behavior,
correction_specificity: 0 / 1 / 2 (none, vague, concrete),
resolution: independently_verified / agent_claim_only / failed / unresolved / unknown,
verification_artifact_refs, actionable: bool, source_complete: bool, sensitivity_tag,
annotator_1, annotator_2, adjudicated_gold_label.
Missing tool logs => resolution cannot be independently_verified.
A human saying "改好" does not necessarily mean previous behavior was scientifically wrong.

## C — generated skills schema
skill_id, version, applicable_domains, trigger_conditions,
preconditions, workflow_steps, forbidden_actions,
tool_requirements, acceptance_checks (test command, expected observable),
training_evidence_event_ids, train_project_ids, grounding_confidence,
open_issues, validation_status, origin_method_id.
A skill must generalize beyond a single file/project and reference only training evidence.
For research novelty: automatically synthesize AND empirically validate contracts, not just format prompts.

## D — benchmark (one row per UNSEEN task)
task_id, domain, task_family, target_project_id, heldout_group_id,
problem_statement, fixture_dir, fixture_checksum, environment_image,
allowed_tools, time_limit_s, expected_outputs,
hidden_test_script, test_hash, acceptance_criteria,
reference_solution_oracle, creator, checker, license, release_policy.
Construct tasks *independently* from historical private events, based on realistic independent scientific scenarios. Do not expose tests/gold to agent.
Each task must have at least:
(1) initial corrupted or incomplete scientific artifact,
(2) plain-language request,
(3) executable failure/quality check,
(4) required repaired artifact(s).
Project/near-duplicate separation matters at both corpus and benchmark levels.

Recommended task families and targets (NOT existing counts):
1 Grouped ML split / preprocessing leakage: 20–30 cases
2 Scientific invariants / units / numerical convergence: 20–30
3 Result-metric to figure/table/manuscript consistency: 20–30
4 Literature citation identity and evidence auditing: 20–30
5 Reproducible executable pipeline / scientific script repair: 20–30
6 Required artifact completeness / source-to-result chain: 20–30
Pilot: 30–50 independently scored tasks; publishable expansion: ~120–180 tasks.
Balance ordinary/non-error tasks with truly erroneous tasks to avoid an always-repair trivial strategy.

## E — agent execution output table
run_id, task_id, model_id, method_id,
skill_library_version, seed, trial_index, code_revision,
tools_used, token_input, token_output, tool_call_count,
wall_s, direct_api_cost_usd (if known),
artifact_manifest, oracle_passed, violation_count, evidence_support,
error_category, exception_log_path.
For any performance comparison report number of attempted tasks, passes, CI,
matched-model matched-tool matched-token results. Logs must be re-evaluable.

## Build stages and quantitative gates
Stage 0: source quality: recover role metadata from 321 current missing-role files;
          deduplicate same conversation exports; separate damaged vs complete.
Stage 1: 64 stratified candidate events + >=64 random negative user contexts independently double-annotated.
          This permits estimation of false positives and some false negatives.
Stage 2: expand to ~200–400 labeled events (positive and negative, target only, not asserted existing).
          Record agreement, each class frequency, and explicit resolved/unresolved status.
Stage 3: generate skills using model A, direct LLM baseline, summary baseline,
          retrieval baseline and auditable variant; validate evidence grounding on train only.
Stage 4: 30–50 independent task pilot, 2 model backbones if feasible, freeze task difficulty and tests.
Stage 5: ~120–180 task benchmark, multiple seeds, paired evaluation, ablations,
          project-block bootstrap CI, cost/latency and failure audit.
Stage 6: external replication on ScienceAgentBench's verified benchmark where tasks overlap;
          conform to their evaluation rules and license. Do not blindly transform license-restricted tasks.

## Anti-leakage/validity rules
- Split by *true underlying project* AND recoverable conversation/source family.
- Exact normalized cross-group duplicates are already detected (12 distinct strings), and candidate-level duplicates from cross-groups are quarantined; semantic duplicate detection remains.
- A project-group split alone does not prevent a generic template memorizing final gold tests.
- Skill induction sees training-only corpus; held-out benchmark prompts, tests, expected outputs and tool traces MUST NOT appear in prompt/RAG/Skills.
- Preliminary parser v1 is biased toward Markdown heading formats. Never infer population correction rate before coverage audit.
- Holdout projects need comparable task families; current 22/6/6 hash split is NOT final and includes sparse projects.
- Judge "resolved" only with test-run evidence, saved artifact or an independently verifiable factual source.
- No online corpus publication until anonymization, intellectual-property review, permission and third-party licensing audit.

## Example (synthetic only, NOT a real extracted correction)
A source event says "some MixID values appeared in both train and test."
B gold correction event explicitly targets grouped split leakage, with source evidence.
C generated skill requires train/test MixID non-overlap; verifier is executable.
D benchmark presents a NEW tabular scientific dataset and asks for valid group split.
E score: succeeds only if produced split CSVs show zero MixID overlap and required files exist.

## Pilot artifacts currently in this folder
pilot.py, quality_gates.py, seed_benchmark.py,
outputs/private_all_candidates.csv, outputs/private_annotation_queue.csv,
outputs/skill_proposals.json, outputs/project_partitions.json,
seed_benchmark/manifest.json, seed_benchmark/private_gold.json.
The six seed tasks are smoke fixtures and are NOT enough to establish model gain.

## Literature-informed practices
ScienceAgentBench: independent scientific tasks with expert validation and executable evaluation (ICLR 2025; verified update 2026).
https://github.com/OSU-NLP-Group/ScienceAgentBench
SkillGenBench: skill generation must be measured by fixed harness, with both task-conditioned and task-agnostic generation.
https://arxiv.org/abs/2605.18693
SWE-bench Verified: human-screen task solvability and evaluator validity (500 verified cases).
https://openai.com/index/introducing-swe-bench-verified/

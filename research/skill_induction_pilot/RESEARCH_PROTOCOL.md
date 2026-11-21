# Research protocol (preregisterable working draft)

Working title: Evidence-Audited Skill Induction from Long-Horizon Scientific Agent Interactions
Study type: research-method evaluation; code currently supports feasibility/data audit only.

## RQs, falsifiable hypotheses
RQ1: Does explicit human correction improve extraction of reusable, *actionable* scientific constraints over plain conversation summarization?
H1: With identical input and LLM budget, correction-aware skills have higher expert-judged actionability, evidence faithfulness and lower unsupported-instruction rate.

RQ2: Does source grounding plus deterministic acceptance criteria improve agent success on NEW tasks compared with no skill, raw transcript RAG, or unconstrained skills?
H2: Proposed method increases independently verified task success and reduces constraint violations while reporting cost and latency.

RQ3: Can learned skills transfer across held-out research projects and different backbone LLMs without leaking evaluation cases?
H3: The performance benefit persists on independently held-out projects and across more than one model family, with uncertainty intervals.

## Source/label units
- Source file: recoverable Markdown archive; may not equal full interaction.
- Conversation: stable upstream conversation ID when demonstrable; otherwise unknown.
- Candidate correction: user turn preceded by assistant turn, weakly selected by lexicon.
- Human-confirmed correction event: explicit actionable negative feedback on a preceding agent response.
- Resolved correction: confirmed fix with independently inspectable execution/result evidence.
- Skill: trigger, context, proposed procedure, forbidden actions, tools, deterministic checks, source pointers.
- Benchmark task: held-out, bounded engineering task with test fixtures and checkable deliverable.

## Split & leakage
1. Partition by *project* with reproducible hash; no individual file/turn split.
2. Validate group assignments and source hash collisions; quarantine cross-group repeats.
3. Annotate training candidates without using held-out task results.
4. Test scenarios must be unseen tasks, not paraphrases of the original correction event.
5. Evaluation prompts and retrieved contexts must not contain held-out gold outputs.
6. Perform separate temporal analysis only when original timestamps can be reliably parsed.
7. Label splitting follows the raw task entity; do not mix same source snapshot and alternate exports.
8. Trial seeds, model IDs, temperature, max_tokens, tool permissions, task timeout and prompts must be frozen in manifest.

## Annotation pilot
- Begin with outputs/private_annotation_queue.csv (currently stratified weak candidates).
- 2 independent reviewers, blinded to candidate_type and generated candidate skills if possible.
- Gold columns:
  correction_label: confirmed / clarification / generic_instruction / false_positive / insufficient_context
  stage: failure / request / revision / acceptance / unknown
  source_complete: yes / no / unknown
  fix_verified: yes / no / insufficient
  actionable: yes / no
  sensitive: yes / no
- Adjudicate only after independent annotation.
- Report precision with Wilson 95% CI and reviewer agreement; no claim of recall without a separately sampled negative set.
- Blind-review a random negative sample to estimate recall.

## Proposed system (not yet implemented end to end)
A. Parse and normalize complete tool-aware conversation traces, preserve source spans.
B. Detect negative feedback and correction chains (critic -> fix -> verified acceptance).
C. Abstract evidence-linked candidate skills into typed action schemas and validation contracts.
D. Require evidence coverage and reject unsupported procedures; defer unresolved cases for review.
E. Select tools and execute held-out tasks with reproducibility log and post-execution validator.
F. Update skills only from *training* outcomes; prohibit test-time knowledge ingestion.

## Baselines and budget
B0: Base agent, no Skills, no retrieval
B1: Raw-history retrieval (RAG) under matched context-token limit
B2: Direct conversation-to-Skill prompting (matched model/calls)
B3: Correction-aware Skill without evidence verification
B4: Proposed correction-aware + grounded + executable check
Ablations: no correction mining / no provenance / no verifier / no cross-project knowledge.
Report per-task token count, model latency, wall time, tool calls, cost, pass@1.
For binary success give 95% confidence intervals, project-level bootstrap CI,
and paired comparisons on the identical tasks; include failure case analysis.
Use all seeds, no cherry-picked runs; do not tune on test projects.

## Validation metrics
Primary: true task-success = passed independent acceptance tests / attempted tasks.
Guardrails: constraint-violation rate, unsupported-claim rate, provenance correctness.
Secondary: extraction precision/recall (requires independently labeled set);
tool failures, latency, tokens, human utility rubric.
Inter-rater reliability: Cohen kappa (two raters) or Krippendorff alpha.
Do not treat unit-test passing on the extraction implementation as agent success.

## Threats and limitations
Incomplete recovered chats, missing tool traces, repeated documents, false-positive negative feedback,
biased domain coverage, private/third-party content, prompt leakage, generalization across LLM families,
cost fairness, reviewer familiarity, provenance without actual empirical verification.

## Minimum viable publication gate
- Two-reviewer annotation of a nontrivial set with agreement reported.
- At least one runnable independently scored held-out benchmark across multiple project types.
- Full baseline + key ablations with controlled model/tool budgets.
- Tool execution logs, isolated tests, and no fake numeric claims.
- Identifiable novelty beyond simply summarizing conversation into SKILL.md.

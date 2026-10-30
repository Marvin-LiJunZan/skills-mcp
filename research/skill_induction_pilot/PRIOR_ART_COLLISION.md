# Prior-art collision audit (verified 2026-10-21)

The concept "mine agent conversations and corrections, generate skills with evidence
and runtime checks" is NOT new by itself. Do not submit that as the paper's novelty.

1. COLLEAGUE.SKILL — Automated AI Skill Generation via Expert Knowledge Distillation.
   https://arxiv.org/abs/2605.31264
   Converts heterogeneous person-grounded evidence, correction history and
   mental models to portable skills. Overlap: conversations -> executable skill package.

2. Getting Better at Working With You: Compiling User Corrections into Runtime
   Enforcement for Coding Agents (TRACE).
   https://arxiv.org/abs/2606.13174
   Mines user corrections and compiles them into runtime constraint checks.
   Overlap: correction -> enforceable quality gate.

3. SkillGenBench: Benchmarking Skill Generation Pipelines for LLM Agents.
   https://arxiv.org/abs/2605.18693
   Establishes standardized task-conditioned/task-agnostic, repository/document
   grounded skill generation with executable evaluation.
   Overlap: proposed evaluation methodology.

4. From Interactions to Principles: Experience-Driven Self-Distillation for Evolving LLM Agents.
   https://proceedings.mlr.press/v306/wu26bf.html
   Distills reusable principles from agent trajectories and tracks empirical utility.
   Overlap: historical experience -> reusable principles.

5. From Memory to Skills: Evidence-Grounded Co-Evolution Governance for Long-Horizon LLM Agents.
   https://arxiv.org/abs/2607.16621
   Evidence links, applicability and verification rules already studied.
   Overlap: evidence-bound skill induction.

6. seipass/distill (open-source project, not asserted here as a peer-reviewed paper).
   https://github.com/seipass/distill
   Explicitly goes from conversation, corrections, commands, tests, failures to
   grounded Skills with validation and evals.
   Overlap is VERY HIGH: evidence ledger, verification, privacy, skill synthesis.

7. SkillRevise: Improving LLM-Authored Agent Skills via Trace-Conditioned Skill Revision.
   https://arxiv.org/abs/2606.01139
   Repairs a Skill through empirical execution traces.
   Overlap: behaviorally tested/iteratively refined skills.

## Possible defensible scientific scope (not yet demonstrated)
- Scientific-computing specific invariant extraction:
  group holdouts, numerical provenance, physics/units, convergence and result-to-figure integrity.
- Typed scientific executable verification contracts automatically induced from diverse
  real conversations, with causal attribution of verification to each extracted rule.
- External generalization: project-level held-out experiments on real scientific tasks,
  with hard test artifacts, not preference-compliance toy prompts.
- Novel failure taxonomy and benchmark of scientific-agent reliability,
  annotated by domain researchers, if licensing and annotation coverage permit.

## Required evidence before novelty claim
A) A novel formal mechanism or target-specific benchmark with nontrivial coverage.
B) An empirical gain over direct-skill prompting plus at least one recent strong baseline.
C) Key ablations and external transfer results.
D) Demonstrated technical reproducibility and provenance integrity.

**Current status:** only corpus feasibility, weak candidate mining, and deterministic
verifiers. No LLM skill-induction algorithm, independent benchmark, or baseline
performance has been implemented. Hence journal suitability is aspirational.

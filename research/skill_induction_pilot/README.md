# Skills-MCP: correction-aware skill induction (research pilot)

**Status: reproducible corpus feasibility pilot, not a completed LLM/agent performance study.**

This isolated folder does not alter the original chats, distillation assets, Skills, or MCP implementations.

## Research question
Can long-horizon scientific agent interactions be converted into evidence-grounded,
executable and verifiable agent skills that improve downstream scientific tasks?

## What has been implemented
- A source-manifest-driven local corpus scan over the existing chats/project index.
- Markdown role-heading parsing with explicit coverage/format warnings.
- Duplicate detection, adjacency-based weak correction mining and candidate taxonomy.
- Fixed project-group train/validation/test partitioning and cross-partition duplicate quarantine.
- Candidate event IDs, source SHA-256, source-relative paths, and train-only evidence checks.
- Editorial skill scaffolds with source references, NOT claimed as learned skills.
- Annotation queue, JSON audit report and deterministic unit tests.
- No remote model calls, no paid API usage, no actual agent performance claims.

## Run (Windows cmd, from repository root)
C:\JunzanLi_project\skills_mcp\python\miniconda3\python.exe research\skill_induction_pilot\pilot.py

C:\JunzanLi_project\skills_mcp\python\miniconda3\python.exe research\skill_induction_pilot\quality_gates.py

C:\JunzanLi_project\skills_mcp\python\miniconda3\python.exe -m unittest discover -s research\skill_induction_pilot -p test_*.py -v

C:\JunzanLi_project\skills_mcp\python\miniconda3\python.exe research\skill_induction_pilot\seed_benchmark.py build

C:\JunzanLi_project\skills_mcp\python\miniconda3\python.exe research\skill_induction_pilot\make_figures.py

## Directory
pilot.py: extraction, data audit, evidence mapping, draft skill scaffolds
quality_gates.py: real deterministic scientific checking contracts with synthetic demo
make_figures.py / make_report.py: figure and HTML report generation
report.html: open locally to inspect aggregate output
seed_benchmark.py: build six synthetic agent-checking smoke tasks, score supplied predictions; no model is invoked
seed_benchmark/manifest.json: public task descriptions (synthetic fixtures)
seed_benchmark/private_gold.json: keep hidden from the agent during evaluation
PRIOR_ART_COLLISION.md: novelty collision and verified relevant works
test_pilot.py / test_quality_gates.py: deterministic engineering tests
ANNOTATION_GUIDE.md: manual labeling protocol
RESEARCH_PROTOCOL.md: proposed scientific experiment, independent evaluation
PAPER_DRAFT_ZH.md: manuscript working draft with unfilled result placeholders
BENCHMARK_SPEC.md: future independent benchmark design
outputs/audit_report.md: corpus results and limitations
outputs/audit.json: machine-readable corpus statistics
outputs/project_partitions.json: train/validation/test assignment
outputs/skill_proposals.json: source-linked *draft templates*
outputs/provenance_validation.json: generated reference integrity checks
outputs/private_all_candidates.csv: RAW EXCERPTS / sensitive — local only
outputs/private_annotation_queue.csv: HUMAN REVIEW REQUIRED — local only
figures/: vector SVG audit charts; NOT agent performance plots

## Privacy and publication
Do not upload the private CSVs, raw chat corpus, full source paths,
personalized skill, or API configuration to a public repository.
Private records can contain unpublished science and personal information.
Release only redacted/permission-cleared benchmark tasks, aggregate statistics,
synthetic fixtures, code, and consented labels.
Third-party Skills/MCP projects in the parent repository are not original contributions.

## Publication integrity
581 indexed files are NOT 581 unique full conversations. Multiple recovered
snapshots, truncated documents and embedded messages affect exact segment counts.
The number of keyword-detected candidates is not extraction precision.
34 passing unit tests verify the implementation's deterministic invariants,
NOT a scientific performance benefit of the proposed method.

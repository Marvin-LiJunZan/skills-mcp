# Independent task benchmark (not yet run)

Six tiny smoke fixtures and an optional scorer have been implemented in seed_benchmark.py; these only verify the task contract and are NOT a model evaluation.
An EAAI-quality result requires a new-task, executable assessment.
Do NOT use the currently mined 266 events as a proxy for completed agent tasks.

## Task construction
Seed tasks should be realistic, small, legally usable, and verifiable.
Suggested families: (a) grouped ML split leakage detection; (b) preprocessing leak repair;
(c) LaTeX numeric-result synchronization; (d) reproducible scientific figure correction;
(e) invalid reference/DOI rejection; (f) scientific computation unit/invariant check;
(g) pipeline reproducibility fix; (h) missing experiment deliverable detection.

Every benchmark instance gets:
task_id, domain, project_holdout_id, input_fixture_checksum,
prompt, allowed_tools, timeout_s, expected_artifact_paths, test_script,
scoring_rule, gold_provenance, difficulty, sensitive_data_cleared.

A test should only pass when required files/commands work in an isolated
copy of the fixture. Agent self-reports and similarity to gold text are NOT enough.

## Pairing and baselines
Each task executes under B0/B1/B2/B3/B4 with identical model, context budgets,
tools, temperatures, seeds, environment and per-task timeouts.
The proposed method may access training skills only, never test conversations.

## Pilot success criteria
First target: independently verified 30–50 tasks; include multiple projects,
a minimum of two domain families, blind task checks and failure traces.
Expansion target: 150–300 task instances after feasibility established.
No statistical target or percentage is being claimed in the present repo.

## Next engineering deliverables
1. task_manifest.schema.json and sandbox setup scripts
2. test harness for per-task fixtures
3. model runner with OpenAI-compatible client, logs, bounded tool calls
4. evaluator with no agent access to scoring code during execution
5. paired results CSV and project-block-bootstrap analysis

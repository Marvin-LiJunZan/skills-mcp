# Registry + Evaluation Harness Pilot

Non-destructive prototype for the Skills MCP workspace.

## Run
From workspace root:
python\miniconda3\python.exe research\registry_eval_pilot\registry_eval_pilot.py all

## Outputs
- outputs/registry.json: inventory of SKILL.md files and non-empty MCP subdirectories.
- outputs/benchmark_report.json: deterministic schema/path/uniqueness smoke checks.

## Safety and interpretation
- Reads skills/ and mcp/; writes generated reports only in this new research directory.
- Does not modify existing Skills, MCP servers, Hub, credentials, chats, or raw data.
- MCP transport, permissions, runtime health and dependency graphs are not guessed.
- Benchmark checks registry integrity only. It does not run an LLM/agent and cannot establish improved task success.

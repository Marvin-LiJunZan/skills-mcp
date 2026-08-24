# [Codex] 对话记录: 安装 scipilot-figure-skill

- **平台 / 应用**: `Codex`
- **会话 ID**: `019fbd44-88b3-7513-aa02-400f9056e3e3`
- **创建时间 (UTC+8)**: 2026-08-01 20:20:27
- **工作区路径**: `C:\Users\12830\OneDrive\文档\杂项助手`
- **消息数量**: 30

---

## 👤 用户提问 (2026-08-01 20:20:36)

# AGENTS.md instructions

<INSTRUCTIONS>
Behavioral guidelines to reduce common LLM coding mistakes. Merge with project-specific instructions as needed.

**Tradeoff:** These guidelines bias toward caution over speed. For trivial tasks, use judgment.

## 1. Think Before Coding

**Don't assume. Don't hide confusion. Surface tradeoffs.**

Before implementing:

- State your assumptions explicitly. If uncertain, ask.
- If multiple interpretations exist, present them - don't pick silently.
- If a simpler approach exists, say so. Push back when warranted.
- If something is unclear, stop. Name what's confusing. Ask.

## 2. Simplicity First

**Minimum code that solves the problem. Nothing speculative.**

- No features beyond what was asked.
- No abstractions for single-use code.
- No "flexibility" or "configurability" that wasn't requested.
- No error handling for impossible scenarios.
- If you write 200 lines and it could be 50, rewrite it.

Ask yourself: "Would a senior engineer say this is overcomplicated?" If yes, simplify.

## 3. Surgical Changes

**Touch only what you must. Clean up only your own mess.**

When editing existing code:

- Don't "improve" adjacent code, comments, or formatting.
- Don't refactor things that aren't broken.
- Match existing style, even if you'd do it differently.
- If you notice unrelated dead code, mention it - don't delete it.

When your changes create orphans:

- Remove imports/variables/functions that YOUR changes made unused.
- Don't remove pre-existing dead code unless asked.

The test: Every changed line should trace directly to the user's request.

## 4. Goal-Driven Execution

**Define success criteria. Loop until verified.**

Transform tasks into verifiable goals:

- "Add validation" → "Write tests for invalid inputs, then make them pass"
- "Fix the bug" → "Write a test that reproduces it, then make it pass"
- "Refactor X" → "Ensure tests pass before and after"

For multi-step tasks, state a brief plan:

```
1. [Step] → verify: [check]
2. [Step] → verify: [check]
3. [Step] → verify: [check]
```

Strong success criteria let you loop independently. Weak criteria ("make it work") require constant clarification.

---

**These guidelines are working if:** fewer unnecessary changes in diffs, fewer rewrites due to overcomplication, and clarifying questions come before implementation rather than after mistakes.
</INSTRUCTIONS>

---

## 👤 用户提问 (2026-08-01 20:20:36)

Skill:https://github.com/Haojae/scipilot-figure-skill.git安装

---

<details><summary><b>🧠 思考与规划摘要 (点击展开)</b></summary>
**Inspecting skill installer instructions**
**Reviewing SKILL.md for installation**
</details>

## 🤖 Codex 回答 (2026-08-01 20:20:48)

我先按本机 Skill 安装规范检查安装流程，再从该 GitHub 仓库安装并验证。假设你希望安装到当前 Codex 可识别的用户级 Skill 目录，而不是仅下载到项目目录；如果仓库结构不符合 Skill 规范，我会先停在验证阶段并说明具体问题。

---

<details><summary>🛠️ <b>工具调用: `exec_command`</b></summary>
```json
{"cmd":"Get-Content -Raw 'C:\\Users\\12830\\.codex\\skills\\.system\\skill-installer\\SKILL.md'","workdir":"C:\\Users\\12830\\OneDrive\\文档\\杂项助手","yield_time_ms":10000,"max_output_tokens":20000}
```
</details>

<details><summary>🔧 <i>[工具输出结果]</i></summary>
```text
Chunk ID: 11b43e
Wall time: 1.2281 seconds
Process exited with code 0
Original token count: 857
Output:
---
name: skill-installer
description: Install Codex skills into $CODEX_HOME/skills from a curated list or a GitHub repo path. Use when a user asks to list installable skills, install a curated skill, or install a skill from another repo (including private repos).
metadata:
  short-description: Install curated skills from openai/skills or other repos
---

# Skill Installer

Helps install skills. By default these are from https://github.com/openai/skills/tree/main/skills/.curated, but users can also provide other locations. Experimental skills live in https://github.com/openai/skills/tree/main/skills/.experimental and can be installed the same way.

Use the helper scripts based on the task:
- List skills when the user asks what is available, or if the user uses this skill without specifying what to do. Default listing is `.curated`, but you can pass `--path skills/.experimental` when they ask about experimental skills.
- Install from the curated list when the user provides a skill name.
- Install from another repo when the user provides a GitHub repo/path (including private repos).

Install skills with the helper scripts.

## Communication

When listing skills, output approximately as follows, depending on the context of the user's request. If they ask about experimental skills, list from `.experimental` instead of `.curated` and label the source accordingly:
"""
Skills from {repo}:
1. skill-1
2. skill-2 (already installed)
3. ...
Which ones would you like installed?
"""

After installing a skill, tell the user it will be available on their next turn.

## Scripts

All of these scripts use network, so when running in the sandbox, request escalation when running them.

- `scripts/list-skills.py` (prints skills list with installed annotations)
- `scripts/list-skills.py --format json`
- Example (experimental list): `scripts/list-skills.py --path skills/.experimental`
- `scripts/install-skill-from-github.py --repo <owner>/<repo> --path <path/to/skill> [<path/to/skill> ...]`
- `scripts/install-skill-from-github.py --url https://github.com/<owner>/<repo>/tree/<ref>/<path>`
- Example (experimental skill): `scripts/install-skill-from-github.py --repo openai/skills --path skills/.experimental/<skill-name>`

## Behavior and Options

- Defaults to direct download for public GitHub repos.
- If download fails with auth/permission errors, falls back to git sparse checkout.
- Aborts if the destination skill directory already exists.
- Installs into `$CODEX_HOME/skills/<skill-name>` (defaults to `~/.codex/skills`).
- Multiple `--path` values install multiple skills in one run, each named from the path basename unless `--name` is supplied.
- Options: `--ref <ref>` (default `main`), `--dest <path>`, `--method auto|download|git`.

## Notes

- Curated listing is fetched from `https://github.com/openai/skills/tree/main/skills/.curated` via the GitHub API. If it is unavailable, explain the error and exit.
- Private GitHub repos can be accessed via existing git credentials or optional `GITHUB_TOKEN`/`GH_TOKEN` for download.
- Git fallback tries HTTPS first, then SSH.
- The skills at https://github.com/openai/skills/tree/main/skills/.system are preinstalled, so no need to help users install those. If they ask, just explain this. If they insist, you can download and overwrite.
- Installed annotations come from `$CODEX_HOME/skills`.


```
</details>

<details><summary><b>🧠 思考与规划摘要 (点击展开)</b></summary>
**Planning repo script usage**
</details>

<details><summary>🛠️ <b>工具调用: `exec_command`</b></summary>
```json
{"cmd":"$script='C:\\Users\\12830\\.codex\\skills\\.system\\skill-installer\\scripts\\install-skill-from-github.py'; python $script --help","workdir":"C:\\Users\\12830\\OneDrive\\文档\\杂项助手","yield_time_ms":10000,"max_output_tokens":12000}
```
</details>

<details><summary>🔧 <i>[工具输出结果]</i></summary>
```text
Chunk ID: c72362
Wall time: 5.6677 seconds
Process exited with code 0
Original token count: 186
Output:
usage: install-skill-from-github.py [-h] [--repo REPO] [--url URL]
                                    [--path PATH [PATH ...]] [--ref REF]
                                    [--dest DEST] [--name NAME]
                                    [--method {auto,download,git}]

Install a skill from GitHub.

options:
  -h, --help            show this help message and exit
  --repo REPO           owner/repo
  --url URL             https://github.com/owner/repo[/tree/ref/path]
  --path PATH [PATH ...]
                        Path(s) to skill(s) inside repo
  --ref REF
  --dest DEST           Destination skills directory
  --name NAME           Destination skill name (defaults to basename of path)
  --method {auto,download,git}

```
</details>

<details><summary><b>🧠 思考与规划摘要 (点击展开)</b></summary>
**Inspecting script logic for URL root**
</details>

<details><summary>🛠️ <b>工具调用: `exec_command`</b></summary>
```json
{"cmd":"Get-Content -Raw 'C:\\Users\\12830\\.codex\\skills\\.system\\skill-installer\\scripts\\install-skill-from-github.py'","workdir":"C:\\Users\\12830\\OneDrive\\文档\\杂项助手","yield_time_ms":10000,"max_output_tokens":30000}
```
</details>

<details><summary>🔧 <i>[工具输出结果]</i></summary>
```text
Chunk ID: aa1c6a
Wall time: 4.2003 seconds
Process exited with code 0
Original token count: 2602
Output:
Warning: truncated output (original token count: 2602)
Total output lines: 309

#!/usr/bin/env python3
"""Install a skill from a GitHub repo path into $CODEX_HOME/skills."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.parse
import zipfile

from github_utils import github_request
DEFAULT_REF = "main"


@dataclass
class Args:
    url: str | None = None
    repo: str | None = None
    path: list[str] | None = None
    ref: str = DEFAULT_REF
    dest: str | None = None
    name: str | None = None
    method: str = "auto"


@dataclass
class Source:
    owner: str
    repo: str
    ref: str
    paths: list[str]
    repo_url: str | None = None


class InstallError(Exception):
    pass


def _codex_home() -> str:
    return os.environ.get("CODEX_HOME", os.path.expanduser("~/.codex"))


def _tmp_root() -> str:
    base = os.path.join(tempfile.gettempdir(), "codex")
    os.makedirs(base, exist_ok=True)
    return base


def _request(url: str) -> bytes:
    return github_request(url, "codex-skill-install")


def _parse_github_url(url: str, default_ref: str) -> tuple[str, str, str, str | None]:
    parsed = urllib.parse.urlparse(url)
    if parsed.netloc != "github.com":
        raise InstallError("Only GitHub URLs are supported for download mode.")
    parts = [p for p in parsed.path.split("/") if p]
    if len(parts) < 2:
        raise InstallError("Invalid GitHub URL.")
    owner, repo = parts[0], parts[1]
    ref = default_ref
    subpath = ""
    if len(parts) > 2:
        if parts[2] in ("tree", "blob"):
            if len(parts) < 4:
                raise InstallError("GitHub URL missing ref or path.")
            ref = parts[3]
            subpath = "/".join(parts[4:])
        else:
            subpath = "/".join(parts[2:])
    return owner, repo, ref, subpath or None


def _download_repo_zip(owner: str, repo: str, ref: str, dest_dir: str) -> str:
    zip_url = f"https://codeload.github.com/{owner}/{repo}/zip/{ref}"
    zip_path = os.path.join(dest_dir, "repo.zip")
    try:
        payload = _request(zip_url)
    except urllib.error.HTTPError as exc:
        raise InstallError(f"Download failed: HTTP {exc.code}") from exc
    with open(zip_path, "wb") as file_handle:
        file_handle.write(payload)
    with zipfile.ZipFile(zip_path, "r") as zip_file:
        _safe_extract_zip(zip_file, dest_dir)
        top_levels = {name.split("/")[0] for name in zip_file.namelist() if name}
    if not top_levels:
        raise InstallError("Downloaded archive was empty.")
    if len(top_levels) != 1:
        raise InstallError("Unexpected archive layout.")
    return os.path.join(dest_dir, next(iter(top_levels)))


def _run_git(args: list[str]) -> None:
    result = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if result.returncode != 0:
        raise InstallError(result.stderr.strip() or "Git command failed.")


def _safe_extract_zip(zip_file: zipfile.ZipFile, dest_dir: str) -> None:
    dest_root = os.path.realpath(dest_dir)
    for info in zip_file.infolist():
        extracted_path = os.path.realpath(os.path.join(dest_dir, info.filename))
        if extracted_path == dest_root or extracted_path.startswith(dest_root + os.sep):
            continue
        raise InstallError("Archive contains files outside the destination.")
    zip_file.extractall(dest_dir)


def _validate_relative_path(path: str) -> None:
    if os.path.isabs(path) or os.path.normpath(path).startswith(".."):
        raise InstallError("Skill path must be a relative path inside the repo.")


def _validate_skill_name(name: str) -> None:
    altsep = os.path.altsep
    if not name or os.path.sep in name or (altsep and altsep in name):
        raise InstallError("Skill name must be a single path segment.")
    if name in (".", ".."):
        raise InstallError("Invalid skill name.")


def _git_sparse_checkout(repo_url: str, ref: str, paths: list[str], dest_dir: str) -> str:
    repo_dir = os.path.join(dest_dir, "repo")
    clone_cmd = [
        "git",
        "clone",
        "--filter=blob:none",
        "--depth",
        "1",
        "--sparse",
        "--single-branch",
        "--branch",
        ref,
        repo_url,
        repo_dir,
    ]
    try:
        _run_git(clone_cmd)
    except InstallError:
        _run_git(
            [
                "git",
                "clone",
                "--filter=blob:none",
                "--depth",
                "1",
                "--sparse",
                "--single-branch",
                repo_url,
                repo_dir,
            ]
        )
    _run_
... [剩余 5207 字符截断] ...
```
</details>

<details><summary><b>🧠 思考与规划摘要 (点击展开)</b></summary>
**Planning remote repo structure inspection**
</details>

<details><summary>🛠️ <b>工具调用: `exec_command`</b></summary>
```json
{"cmd":"$headers=@{'User-Agent'='Codex-Skill-Installer'}; $items=Invoke-RestMethod -Uri 'https://api.github.com/repos/Haojae/scipilot-figure-skill/contents' -Headers $headers; $items | Select-Object name,type,path | Format-Table -AutoSize","workdir":"C:\\Users\\12830\\OneDrive\\文档\\杂项助手","yield_time_ms":10000,"max_output_tokens":12000}
```
</details>

<details><summary>🔧 <i>[工具输出结果]</i></summary>
```text
Chunk ID: 3ced7f
Wall time: 6.1476 seconds
Process exited with code 0
Original token count: 92
Output:

name             type path            
----             ---- ----            
.gitignore       file .gitignore      
LICENSE          file LICENSE         
README.md        file README.md       
SKILL.md         file SKILL.md        
references       dir  references      
requirements.txt file requirements.txt
scripts          dir  scripts         



```
</details>

<details><summary><b>🧠 思考与规划摘要 (点击展开)</b></summary>
**Planning skill installation steps**
**Confirming skill validation requirements**
</details>

<details><summary>🛠️ <b>工具调用: `exec_command`</b></summary>
```json
{"cmd":"$script='C:\\Users\\12830\\.codex\\skills\\.system\\skill-installer\\scripts\\install-skill-from-github.py'; Select-String -Path $script -Pattern 'def _validate_skill|def _copy_skill' -Context 0,12; $dest=Join-Path $HOME '.codex\\skills\\scipilot-figure-skill'; \"DEST=$dest\"; if (Test-Path -LiteralPath $dest) { Get-Item -LiteralPath $dest | Select-Object FullName,Attributes } else { 'DEST_NOT_FOUND' }","workdir":"C:\\Users\\12830\\OneDrive\\文档\\杂项助手","yield_time_ms":10000,"max_output_tokens":12000}
```
</details>

<details><summary>🔧 <i>[工具输出结果]</i></summary>
```text
Chunk ID: 78912a
Wall time: 8.3121 seconds
Process exited with code 0
Original token count: 1164
Output:

> C:\Users\12830\.codex\skills\.system\skill-installer\scripts\install-skill-from-github.py:120:def _validate_skill_nam
e(name: str) -> None:
  C:\Users\12830\.codex\skills\.system\skill-installer\scripts\install-skill-from-github.py:121:    altsep = os.path.al
tsep
  C:\Users\12830\.codex\skills\.system\skill-installer\scripts\install-skill-from-github.py:122:    if not name or os.p
ath.sep in name or (altsep and altsep in name):
  C:\Users\12830\.codex\skills\.system\skill-installer\scripts\install-skill-from-github.py:123:        raise InstallEr
ror("Skill name must be a single path segment.")
  C:\Users\12830\.codex\skills\.system\skill-installer\scripts\install-skill-from-github.py:124:    if name in (".", ".
."):
  C:\Users\12830\.codex\skills\.system\skill-installer\scripts\install-skill-from-github.py:125:        raise InstallEr
ror("Invalid skill name.")
  C:\Users\12830\.codex\skills\.system\skill-installer\scripts\install-skill-from-github.py:126:
  C:\Users\12830\.codex\skills\.system\skill-installer\scripts\install-skill-from-github.py:127:
  C:\Users\12830\.codex\skills\.system\skill-installer\scripts\install-skill-from-github.py:128:def _git_sparse_checkou
t(repo_url: str, ref: str, paths: list[str], dest_dir: str) -> str:
  C:\Users\12830\.codex\skills\.system\skill-installer\scripts\install-skill-from-github.py:129:    repo_dir = os.path.
join(dest_dir, "repo")
  C:\Users\12830\.codex\skills\.system\skill-installer\scripts\install-skill-from-github.py:130:    clone_cmd = [
  C:\Users\12830\.codex\skills\.system\skill-installer\scripts\install-skill-from-github.py:131:        "git",
  C:\Users\12830\.codex\skills\.system\skill-installer\scripts\install-skill-from-github.py:132:        "clone",
> C:\Users\12830\.codex\skills\.system\skill-installer\scripts\install-skill-from-github.py:164:def _validate_skill(pat
h: str) -> None:
  C:\Users\12830\.codex\skills\.system\skill-installer\scripts\install-skill-from-github.py:165:    if not os.path.isdi
r(path):
  C:\Users\12830\.codex\skills\.system\skill-installer\scripts\install-skill-from-github.py:166:        raise InstallEr
ror(f"Skill path not found: {path}")
  C:\Users\12830\.codex\skills\.system\skill-installer\scripts\install-skill-from-github.py:167:    skill_md = os.path.
join(path, "SKILL.md")
  C:\Users\12830\.codex\skills\.system\skill-installer\scripts\install-skill-from-github.py:168:    if not os.path.isfi
le(skill_md):
  C:\Users\12830\.codex\skills\.system\skill-installer\scripts\install-skill-from-github.py:169:        raise InstallEr
ror("SKILL.md not found in selected skill directory.")
  C:\Users\12830\.codex\skills\.system\skill-installer\scripts\install-skill-from-github.py:170:
  C:\Users\12830\.codex\skills\.system\skill-installer\scripts\install-skill-from-github.py:171:
> C:\Users\12830\.codex\skills\.system\skill-installer\scripts\install-skill-from-github.py:172:def _copy_skill(src: st
r, dest_dir: str) -> None:
  C:\Users\12830\.codex\skills\.system\skill-installer\scripts\install-skill-from-github.py:173:    os.makedirs(os.path
.dirname(dest_dir), exist_ok=True)
  C:\Users\12830\.codex\skills\.system\skill-installer\scripts\install-skill-from-github.py:174:    if os.path.exists(d
est_dir):
  C:\Users\12830\.codex\skills\.system\skill-installer\scripts\install-skill-from-github.py:175:        raise InstallEr
ror(f"Destination already exists: {dest_dir}")
  C:\Users\12830\.codex\skills\.system\skill-installer\scripts\install-skill-from-github.py:176:    shutil.copytree(src
, dest_dir)
  C:\Users\12830\.codex\skills\.system\skill-installer\scripts\install-skill-from-github.py:177:
  C:\Users\12830\.codex\skills\.system\skill-installer\scripts\install-skill-from-github.py:178:
  C:\Users\12830\.codex\skills\.system\skill-installer\scripts\install-skill-from-github.py:179:def _build_repo_url(own
er: str, repo: str) -> str:
  C:\Users\12830\.codex\skills\.system\skill-installer\scripts\install-skill-from-github.py:180:    return f"https://gi
thub.com/{owner}/{repo}.git"
  C:\Users\12830\.codex\skills\.system\skill-installer\scripts\install-skill-from-github.py:181:
  C:\Users\12830\.codex\skills\.system\skill-installer\scripts\install-skill-from-github.py:182:
  C:\Users\12830\.codex\skills\.system\skill-installer\scripts\install-skill-from-github.py:183:def _build_repo_ssh(own
er: str, repo: str) -> str:
  C:\Users\12830\.codex\skills\.system\skill-installer\scripts\install-skill-from-github.py:184:    return f"git@github
.com:{owner}/{repo}.git"
DEST=C:\Users\12830\.codex\skills\scipilot-figure-skill
DEST_NOT_FOUND



```
</details>

<details><summary><b>🧠 思考与规划摘要 (点击展开)</b></summary>
**Planning installer parameters with skill name extraction**
</details>

<details><summary>🛠️ <b>工具调用: `exec_command`</b></summary>
```json
{"cmd":"$headers=@{'User-Agent'='Codex-Skill-Installer'}; $raw=Invoke-RestMethod -Uri 'https://raw.githubusercontent.com/Haojae/scipilot-figure-skill/main/SKILL.md' -Headers $headers; $raw | Select-Object -First 30","workdir":"C:\\Users\\12830\\OneDrive\\文档\\杂项助手","yield_time_ms":10000,"max_output_tokens":12000}
```
</details>

<details><summary>🔧 <i>[工具输出结果]</i></summary>
```text
Chunk ID: 1bd47f
Wall time: 3.6351 seconds
Process exited with code 0
Original token count: 4294
Output:
Warning: truncated output (original token count: 4294)
Total output lines: 329

---
name: scipilot-figure-skill
description: >-
 SciPilot Skills 家族成员，负责科研数据可视化——但定位不是"画图工具"，
 而是"可视化顾问"。先做数据剖析（列类型/样本量/分布/异常值/分组结构/相关性），
 再结合用户的论证目标推荐图型，主动拦截科研画图的经典错误（小样本画均值柱掩盖
 分布、双 Y 轴、饼图、Y 轴不当截断、rainbow 色图、把分类点连成折线等），最后
 产出 Nature / Science / IEEE / Elsevier / PNAS / 中文核心期刊级别的成图。
 覆盖纯数据图：折线、柱状、散点、箱线 / 小提琴、热力图、误差棒、分布图（直方
 图 / KDE）、相关性矩阵 / 散点矩阵、多面板组合。技术栈 matplotlib + seaborn +
 SciencePlots（静态）+ plotly（交互）。中英文双语，中文模式自动配置 Noto Sans
 CJK / Source Han Sans / SimHei 并修复负号方框，支持中文期刊"宋体正文 +
 Times New Roman 数字"混排。默认色盲安全配色 + 冗余编码 + 灰度预览。出图后做
 "视觉自检闭环"：渲染 PNG 预览→程序自检缺字/文字裁切/刻度重叠→AI 读图复核遮盖
 与子图对齐→回改重渲，直到通过。
 当用户的任务涉及以下任何情况时主动触发：论文配图、科研画图、数据可视化、
 不知道用什么图、怎么展示数据、用什么图好、期刊投稿图、figure、出版级图表、
 matplotlib、seaborn、plotly、误差棒、显著性标注、色盲安全配色、矢量图导出、
 中文论文图表、多面板。**即使用户只是给一批数据问"这个怎么画"或"用什么图
 好"，也应使用本技能——本技能首要能力是"判断该用什么图"，其次才是绘制。**
 不做示意图、流程图、架构图。
---

# scipilot-figure-skill — 科研数据可视化顾问

> SciPilot Skills 家族成员 | 从数据剖析到出版级成图

## 概述

科研工作者最大的画图痛点往往不是"不会用 matplotlib"，而是"手上一堆数据，不知道该用什么图把结论讲清楚"。本技能的**首要能力是【思考与判断】**，其次才是【绘制】。

具体地——**永远先思考再画**：
1. 先理解数据再选图——拿到数据先做 EDA，用事实驱动图型选择
2. 先想清楚"这张图要论证什么"——同样数据，不同论点 = 不同图
3. 主动拦截科研画图的经典错误，而不是顺从
4. 维度太多就建议拆图，不硬塞

**只覆盖纯数据图**：折线、柱状、散点、箱线/小提琴、热力图、误差棒、分布图、相关性矩阵、多面板组合。**不做**示意图、流程图、架构图。

## 何时使用

- 用户给了一个 CSV / Excel / DataFrame 说"帮我画一下"或"用什么图好"
- 用户在写论文要插数据图
- 用户已有草图但说"达不到投稿要求"
- 用户提到 Nature / Science / IEEE 等具体期刊
- 用户问"中文论文 matplotlib 出方框怎么办"
- 用户提到误差棒、显著性、色盲、矢量导出、多面板

## 核心工作流（8 步）

**这是本技能与普通画图工具的根本区别——不能上来就画**。每一步缺位前一步的成果都不该执行。

### 第 0 步：理解任务

开画前**先搞清楚两件事**：

1. **这张图要论证什么观点 / 回答什么问题？** 同样数据，论点不同图就不同（详见 `references/chart_selection.md` 的"同一批数据、不同论点 → 不同图"小节）
2. **数据在哪里？长什么样？** 文件路径 / 字段含义 / 多少行 / 是否已经清洗

**如果用户没说清论证目标**，主动问一句："你这张图主要想说服读者相信什么？" 或从论文上下文推断并明确告诉用户你的假设。**不要默认"用户知道自己要什么"**。

### 第 1 步：剖析数据

调用 `scripts/profile_data.py`：

```bash
python scripts/profile_data.py data.csv --group group --group condition
```

输出包含：每列类型、样本量、缺失率、连续列的描述统计 + 偏度 + 异常值、分组样本量分布、相关性矩阵、初步图型建议。

不会读这份报告？查 `references/data_profiling.md`。

**重点核对**：
- 列类型识别对不对？（数字 ID 被认成 ordinal 是常见误判）
- 每组 n 是多少？小样本警告？
- 是否高度偏态？是否需要对数轴？

### 第 2 步：选图

**这是顾问职责的核心**。基于第 0、1 步的事实，查 `references/chart_selection.md` 的决策框架决定图型。要点：

- **给出推荐 + 简短理由 + 1-2 个备选**（不要只丢一个选择给用户）
- 如果数据维度过多（如分组组合 > 12）→ **明确建议拆图**，而不是硬塞
- 如果用户指定的图型**不适合数据**（如 n=5 要画均值柱）→ **善意指出问题并说明更好的选择**，让用户决定。详见下方"主动拦截"小节
- 如果数据特征意味着特殊处理（双…1794 tokens truncated…rences/journal_specs.md` 末尾的字体安装小节。

## 脚本说明

| 脚本 | 干啥 | 主入口 |
|---|---|---|
| `profile_data.py` | EDA：列类型 / 样本量 / 分布 / 异常 / 相关 / 初步图型建议 | `profile_data(source, group_cols)` |
| `setup_style.py` | 期刊预设 + CJK 字体配置 + SciencePlots 包装 | `setup_style(journal, lang, use_sciplots, serif_for_zh)` |
| `export_figure.py` | 多格式 + 按最终尺寸 + 灰度预览 | `export_figure(fig, basename, formats, dpi, size_inches, grayscale_preview)` |
| `check_figure.py` | 文件合规自检（格式 / DPI / 字体嵌入） | `check_figure(path, min_dpi, target_inches)` |
| `layout_tools.py` | 子图标签对齐 + constrained/tight 兜底理版 | `add_panel_labels(fig, style)` / `finalize_figure(fig)` |
| `visual_qa.py` | 渲染 PNG 预览 + 程序自检（缺字 / 裁切 / 刻度重叠） | `render_preview(fig, out)` / `audit_layout(fig)` |

## 参考文档

`references/` 下七份文档——**按需 view，不要一次全读**：

| 文档 | 何时读 |
|---|---|
| `chart_selection.md` | **每次选图必读**——决策框架、不同论点→不同图 |
| `data_profiling.md` | 读不懂 `profile_data.py` 输出 |
| `viz_pitfalls.md` | 自检前必读——18 条避坑清单（含 P16-18 排版/渲染坑） |
| `journal_specs.md` | 不确定目标期刊的栏宽/字号/DPI/字体 |
| `plot_recipes.md` | 9 类图各自的完整配方 + 适用场景 |
| `publication_checklist.md` | 投稿前最后过形式合规清单 |
| `visual_review.md` | 出图后视觉自检——AI 读图 8 项清单 + 回改循环协议 |

每份开头都有目录——先查目录定位，再 view 对应小节。

## 常见任务示例

### 任务 A：用户只丢一个 CSV 说"帮我把这个画成论文图"

**思考-绘制工作流的范例**：

1. **第 0 步**：问用户"你这份数据主要想说服读者相信什么？"——是组间差异？时间趋势？变量关系？
2. **第 1 步**：跑 `python scripts/profile_data.py data.csv` 得到剖析报告
3. **第 2 步**：读报告里"列类型 + 样本量 + 分组结构"，结合用户的论证目标查 `chart_selection.md` 决策。**主动给出推荐 + 理由 + 1-2 备选**
4. **拿到用户确认后**进入第 3-7 步：查期刊规范、配环境、画、自检、导出

不要跳过任何一步。

### 任务 B：用户说"我想用柱状图展示三组各 5 个样本的均值"

**主动拦截的范例**：

```
你要的"三组各 5 个样本均值柱状图"会触发科研画图的经典 P1 错误
（参见 viz_pitfalls.md）——n=5 太小，柱状图的高度 + 一根误差棒无法
告诉读者数据真实分布。审稿人看到很可能要求"show individual data points"。

我建议改成 **箱线图 + stripplot 叠加每个点**：5 个点直接可见，
不掩盖任何信息，反而更可信。代码也只多一行。

要按原方案画，还是改成箱线+stripplot？
```

如果用户坚持要柱状，那也照做——但**至少**强制叠加 stripplot 显示每个点。

### 任务 C：多面板组合图

用户："给我画一个 Figure 1：4 个 panel，分别是 PCA、loss 曲线、混淆矩阵、生存曲线。"

流程：
1. 确认目标期刊（决定整张图 7.2 in 还是 7.16 in；Nature `a/b/c` vs IEEE `(a)(b)(c)`）
2. 各 panel 独立画，**保证字号、配色、坐标尺度统一**（同一变量在 4 个 panel 里同色）
3. 用 `plt.subplots(2, 2, figsize=(7.2, 5.4))` 组合（`setup_style` 已默认开 constrained_layout）
4. `layout_tools.finalize_figure(fig)` 理顺版面，再 `add_panel_labels(fig, style='nature')` 打 a/b/c/d——**统一 figure 坐标自动横竖对齐**，不要手摆 `ax.text`（易错位，见 viz_pitfalls P18；IEEE 用 `style='ieee'` → (a)(b)(c)）
5. **视觉自检闭环**：`render_preview` 渲 PNG → `audit_layout` 程序自检 → `Read` 读图核对子图对齐/遮盖 → 回改 → 通过后再导出 + 灰度检查

详细配方见 `plot_recipes.md` 第 9 节。

### 任务 D：带显著
... [剩余 608 字符截断] ...
```
</details>

<details><summary><b>🧠 思考与规划摘要 (点击展开)</b></summary>
**Planning skill installation command**
</details>

<details><summary>🛠️ <b>工具调用: `exec_command`</b></summary>
```json
{"cmd":"$script='C:\\Users\\12830\\.codex\\skills\\.system\\skill-installer\\scripts\\install-skill-from-github.py'; python $script --repo 'Haojae/scipilot-figure-skill' --path '.' --name 'scipilot-figure-skill'","workdir":"C:\\Users\\12830\\OneDrive\\文档\\杂项助手","yield_time_ms":30000,"max_output_tokens":20000}
```
</details>

<details><summary>🔧 <i>[工具输出结果]</i></summary>
```text
Chunk ID: f21a16
Wall time: 3.7057 seconds
Process exited with code 0
Original token count: 22
Output:
Installed scipilot-figure-skill to C:\Users\12830/.codex\skills\scipilot-figure-skill

```
</details>

<details><summary><b>🧠 思考与规划摘要 (点击展开)</b></summary>
**Verifying Skill installation structure**
</details>

## 🤖 Codex 回答 (2026-08-01 20:24:24)

安装已完成。现在做最小验证：确认 `SKILL.md`、脚本目录和参考资料都已复制到 Codex 用户级 Skill 目录；不会额外修改全局 Python 环境或安装可选绘图库依赖。

---

<details><summary>🛠️ <b>工具调用: `exec_command`</b></summary>
```json
{"cmd":"$dest='C:\\Users\\12830\\.codex\\skills\\scipilot-figure-skill'; $required=@('SKILL.md','scripts','references'); foreach($item in $required){$p=Join-Path $dest $item; [pscustomobject]@{Item=$item; Exists=Test-Path -LiteralPath $p; Path=$p}}; $head=Get-Content -LiteralPath (Join-Path $dest 'SKILL.md') -TotalCount 4; '---SKILL HEADER---'; $head; '---COUNTS---'; [pscustomobject]@{Scripts=(Get-ChildItem -LiteralPath (Join-Path $dest 'scripts') -File).Count; References=(Get-ChildItem -LiteralPath (Join-Path $dest 'references') -File).Count} | Format-List","workdir":"C:\\Users\\12830\\OneDrive\\文档\\杂项助手","yield_time_ms":10000,"max_output_tokens":12000}
```
</details>

<details><summary>🔧 <i>[工具输出结果]</i></summary>
```text
Chunk ID: b1c526
Wall time: 1.0921 seconds
Process exited with code 0
Original token count: 252
Output:

Item       Exists Path                                                         
----       ------ ----                                                         
SKILL.md     True C:\Users\12830\.codex\skills\scipilot-figure-skill\SKILL.md  
scripts      True C:\Users\12830\.codex\skills\scipilot-figure-skill\scripts   
references   True C:\Users\12830\.codex\skills\scipilot-figure-skill\references
---SKILL HEADER---
---
name: scipilot-figure-skill
description: >-
 SciPilot Skills 瀹舵棌鎴愬憳锛岃礋璐ｇ鐮旀暟鎹彲瑙嗗寲鈥斺€斾絾瀹氫綅涓嶆槸"鐢诲浘宸ュ叿"锛? 鑰屾槸"鍙鍖栭【闂?銆傚厛鍋氭暟鎹墫鏋愶紙鍒楃被鍨?鏍锋湰閲?鍒嗗竷/寮傚父鍊?鍒嗙粍缁撴瀯/鐩稿叧鎬э級锛? 鍐嶇粨鍚堢敤鎴风殑璁鸿瘉鐩爣鎺ㄨ崘鍥惧瀷锛屼富鍔ㄦ嫤鎴鐮旂敾鍥剧殑缁忓吀閿欒锛堝皬鏍锋湰鐢诲潎鍊兼煴鎺╃洊
---COUNTS---




Scripts    : 6
References : 7




```
</details>

<details><summary><b>🧠 思考与规划摘要 (点击展开)</b></summary>
**Preparing concise Chinese install summary**
**Confirming skill installation details**
</details>

## 🤖 Codex 回答 (2026-08-01 20:24:49)

已安装完成 ✅

- Skill：`scipilot-figure-skill`
- 安装路径：`C:\Users\12830\.codex\skills\scipilot-figure-skill`
- 已验证包含：
  - `SKILL.md`
  - `scripts`（6 个脚本）
  - `references`（7 个参考文档）

该 Skill 将在**下一轮对话**中生效。

---

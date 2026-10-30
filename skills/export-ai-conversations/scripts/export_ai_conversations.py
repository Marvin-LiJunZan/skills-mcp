"""Export local AI assistant records to Markdown without network access."""

from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sqlite3
import urllib.parse
from datetime import datetime, timedelta, timezone
from pathlib import Path

TZ = timezone(timedelta(hours=8))
SKILL_DIR = Path(__file__).resolve().parent.parent
REPO_ROOT = SKILL_DIR.parent.parent
USER_HOME = Path.home()


def configured_path(name, default):
    value = os.environ.get(name)
    return Path(value).expanduser() if value else default


APPDATA = configured_path("APPDATA", USER_HOME / "AppData" / "Roaming")
DEFAULT_OUTPUT = REPO_ROOT / "chats"
MAX_TOOL_OUTPUT = 5000

RE_CREDENTIALS = [
    (re.compile(r"sk-[a-zA-Z0-9_\-]{20,}"), "[已隐藏API_KEY]"),
    (re.compile(r"ghp_[a-zA-Z0-9]{36}"), "[已隐藏GITHUB_TOKEN]"),
    (re.compile(r"gho_[a-zA-Z0-9]{36}"), "[已隐藏GITHUB_TOKEN]"),
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z ]*PRIVATE KEY-----"), "[已隐藏私钥]"),
]


def redact_secrets(s: str) -> str:
    if not isinstance(s, str):
        return s
    for pattern, repl in RE_CREDENTIALS:
        s = pattern.sub(repl, s)
    return s


def text(value) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return redact_secrets(value)
    return redact_secrets(json.dumps(value, ensure_ascii=False, indent=2))


def local_time(value):
    if not value:
        return "未知时间", datetime.min.replace(tzinfo=TZ)
    try:
        if isinstance(value, (int, float)):
            dt = datetime.fromtimestamp(value, tz=timezone.utc).astimezone(TZ)
            return dt.strftime("%Y-%m-%d %H:%M:%S"), dt
        dt = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        dt = dt.astimezone(TZ)
        return dt.strftime("%Y-%m-%d %H:%M:%S"), dt
    except Exception:
        return str(value), datetime.min.replace(tzinfo=TZ)


def clean_title(value, fallback):
    value = re.sub(r"<[^>]+>", " ", text(value))
    value = re.sub(r"[\\/:*?\"<>|\r\n\t#*`]+", " ", value)
    value = re.sub(r"\s+", " ", value).strip(" ._")
    return (value[:50] or fallback)


def filename(value):
    return re.sub(r"[\\/:*?\"<>|\r\n]+", "_", value).strip(" .")[:80]


def read_jsonl(path):
    rows = []
    try:
        with path.open("r", encoding="utf-8", errors="ignore") as handle:
            for line in handle:
                if not line.strip():
                    continue
                try:
                    rows.append(json.loads(line))
                except json.JSONDecodeError:
                    continue
    except OSError:
        pass
    return rows


def md_header(app, title, record_id, created, extra=None):
    lines = [
        f"# [{app}] 对话记录: {title}",
        "",
        f"- **平台 / 应用**: `{app}`",
        f"- **会话 ID**: `{record_id}`",
        f"- **创建时间 (UTC+8)**: {created}",
    ]
    if extra:
        lines.extend(f"- **{key}**: `{value}`" for key, value in extra.items() if value)
    return lines + ["", "---", ""]


def export_antigravity(output):
    """Export Antigravity conversations from brain transcripts and historical summaries DB."""
    base = configured_path(
        "ANTIGRAVITY_BRAIN_DIR",
        USER_HOME / ".gemini" / "antigravity" / "brain",
    )
    count = 0
    exported_ids = set()

    # 1. Live brain transcripts
    if base.exists():
        for conv in base.iterdir():
            logs = conv / ".system_generated" / "logs"
            full, short = logs / "transcript_full.jsonl", logs / "transcript.jsonl"
            source = full if full.is_file() and full.stat().st_size else short
            if not source.is_file():
                continue
            rows = read_jsonl(source)
            if not rows:
                continue
            created, created_dt = local_time(rows[0].get("created_at"))
            first = next((r.get("content", "") for r in rows if r.get("type") == "USER_INPUT" and r.get("content")), "")
            title = clean_title(first.splitlines()[0] if first else "", f"会话_{conv.name[:8]}")
            lines = md_header("Antigravity", title, conv.name, created, {"步骤数": len(rows), "来源模式": "活跃系统记录"})
            for row in rows:
                stamp, _ = local_time(row.get("created_at"))
                kind, source_name, content = row.get("type", ""), row.get("source", ""), text(row.get("content", ""))
                if kind == "USER_INPUT":
                    lines += [f"## 👤 用户提问 ({stamp})", "", content, "", "---", ""]
                elif source_name == "MODEL" or kind == "PLANNER_RESPONSE":
                    lines += [f"## 🤖 助手回答 ({stamp})", "", content, "", "---", ""]
                elif kind in {"RUN_COMMAND", "VIEW_FILE", "GREP_SEARCH", "LIST_DIRECTORY", "CODE_ACTION", "SEARCH_WEB", "READ_URL_CONTENT"}:
                    clipped = content[:MAX_TOOL_OUTPUT]
                    lines += [f"<details><summary>🔧 工具执行结果: {kind}</summary>", "", "```text", clipped, "```", "</details>", ""]
            (output / f"Antigravity_{created_dt.strftime('%Y-%m-%d_%H%M%S')}_{filename(title)}_{conv.name[:8]}.md").write_text("\n".join(lines), encoding="utf-8")
            count += 1
            exported_ids.add(conv.name)

    # 2. Historical sessions from conversation_summaries.db
    db_path = configured_path(
        "ANTIGRAVITY_DB",
        USER_HOME / ".gemini" / "antigravity" / "conversation_summaries.db",
    )
    if db_path.is_file():
        try:
            conn = sqlite3.connect(f"file:{urllib.parse.quote(str(db_path))}?mode=ro", uri=True)
            summaries = {}
            for r in conn.execute("SELECT conversation_id, title, last_modified_time, step_count FROM conversation_summaries").fetchall():
                summaries[r[0]] = {"title": r[1], "last_modified": r[2], "step_count": r[3]}

            fts_rows = conn.execute("SELECT conversation_id, title, user_body, agent_body, last_modified_time FROM conversations_fts").fetchall()
            conn.close()

            fts_by_id = {}
            for cid, fts_title, ubody, abody, mtime in fts_rows:
                if cid not in fts_by_id:
                    fts_by_id[cid] = []
                fts_by_id[cid].append((fts_title, ubody or "", abody or "", mtime))

            for cid, chunks in fts_by_id.items():
                if cid in exported_ids:
                    continue
                meta = summaries.get(cid, {})
                title = clean_title(chunks[0][0] or meta.get("title") or "", f"Antigravity历史会话_{cid[:8]}")
                mtime = chunks[0][3] or meta.get("last_modified")
                created, created_dt = local_time(mtime)
                lines = md_header("Antigravity", title, cid, created, {"恢复状态": "数据库全文检索快照", "片段数": len(chunks), "步骤数": meta.get("step_count", 0)})
                for idx, (_, ubody, abody, _) in enumerate(chunks, 1):
                    ub = redact_secrets(ubody.strip())
                    ab = redact_secrets(abody.strip())
                    if ub:
                        lines += [f"## 👤 用户提问 (片段 #{idx})", "", ub, "", "---", ""]
                    if ab:
                        lines += [f"## 🤖 助手回答 (片段 #{idx})", "", ab, "", "---", ""]
                (output / f"Antigravity_{created_dt.strftime('%Y-%m-%d_%H%M%S')}_{filename(title)}_{cid[:8]}.md").write_text("\n".join(lines), encoding="utf-8")
                count += 1
                exported_ids.add(cid)
        except Exception:
            pass

    return count


def export_codex(output):
    """Export Codex sessions from local jsonl rollouts."""
    codex_home = configured_path("CODEX_HOME", USER_HOME / ".codex")
    roots = [codex_home / "sessions", codex_home / "archived_sessions"]
    titles = {}
    index = codex_home / "session_index.jsonl"
    for row in read_jsonl(index) if index.is_file() else []:
        if row.get("id"):
            titles[row["id"]] = row.get("thread_name", "")
    count = 0
    paths = {p for root in roots if root.exists() for p in root.rglob("*.jsonl")}
    for path in paths:
        rows = read_jsonl(path)
        meta = next((r for r in rows if r.get("type") == "session_meta"), {})
        payload = meta.get("payload", {}) if isinstance(meta.get("payload", {}), dict) else {}
        sid = payload.get("id") or path.stem
        created, created_dt = local_time(payload.get("created_at") or meta.get("timestamp"))
        title = payload.get("thread_name") or titles.get(sid) or ""
        dialogue = []
        for row in rows:
            p = row.get("payload", {})
            if not isinstance(p, dict):
                continue
            stamp, _ = local_time(row.get("timestamp"))
            kind = p.get("type")
            if kind == "message":
                pieces = p.get("content", [])
                body = "\n".join(text(x.get("text", "") if isinstance(x, dict) else x) for x in pieces).strip()
                if p.get("role") in {"user", "assistant"} and body:
                    dialogue.append((p["role"], stamp, body))
                    if not title and p["role"] == "user":
                        title = body.splitlines()[0]
            elif kind in {"function_call", "function_call_output", "reasoning"}:
                dialogue.append((kind, stamp, text(p.get("arguments") or p.get("output") or p.get("summary", ""))))
        if not dialogue:
            continue
        title = clean_title(title, f"Codex会话_{str(sid)[:8]}")
        lines = md_header("Codex", title, sid, created, {"消息数": len(dialogue), "工作区路径": payload.get("cwd", "")})
        for role, stamp, body in dialogue:
            if role == "user":
                lines += [f"## 👤 用户提问 ({stamp})", "", body, "", "---", ""]
            elif role == "assistant":
                lines += [f"## 🤖 Codex 回答 ({stamp})", "", body, "", "---", ""]
            else:
                lines += [f"<details><summary>🔧 {role}</summary>", "", "```text", body[:MAX_TOOL_OUTPUT], "```", "</details>", ""]
        (output / f"Codex_{created_dt.strftime('%Y-%m-%d_%H%M%S')}_{filename(title)}_{str(sid)[:8]}.md").write_text("\n".join(lines), encoding="utf-8")
        count += 1
    return count


def export_deepseek(output):
    """Export DeepSeek conversations from json backups if available."""
    chat_roots = []
    configured_root = os.environ.get("DEEPSEEK_DATA_DIR")
    if configured_root:
        chat_roots.append(Path(configured_root).expanduser())
    chat_roots.extend([Path.cwd() / "chats", REPO_ROOT / "chats", USER_HOME / "chats"])
    candidates = []
    seen = set()
    for root in chat_roots:
        root = root.resolve()
        if root in seen:
            continue
        seen.add(root)
        candidates.extend([root / "conversations.json", *root.glob("deepseek_data-*/conversations.json")])
    source = next((p for p in candidates if p.is_file()), None)
    if not source:
        return 0
    try:
        data = json.loads(source.read_text(encoding="utf-8"))
    except Exception:
        return 0
    if not isinstance(data, list):
        return 0
    count = 0
    for conv in data:
        cid = str(conv.get("id") or conv.get("conversation_id") or "unknown")
        title = clean_title(conv.get("title") or conv.get("name"), f"DeepSeek会话_{cid[:8]}")
        created, created_dt = local_time(conv.get("created_at") or conv.get("createdAt"))
        lines = md_header("DeepSeek", title, cid, created)
        messages = conv.get("messages") or conv.get("msgs") or []
        if isinstance(messages, dict):
            messages = list(messages.values())
        for msg in messages if isinstance(messages, list) else []:
            role = msg.get("role") or msg.get("sender") or "assistant"
            body = msg.get("content") or msg.get("text") or msg.get("message") or ""
            if isinstance(body, list):
                body = "\n".join(text(x) for x in body)
            stamp, _ = local_time(msg.get("created_at") or msg.get("inserted_at"))
            label = "用户提问" if role in {"user", "human"} else "DeepSeek 回答"
            lines += [f"## {'👤' if role in {'user', 'human'} else '🤖'} {label} ({stamp})", "", text(body), "", "---", ""]
        (output / f"DeepSeek_{created_dt.strftime('%Y-%m-%d_%H%M%S')}_{filename(title)}_{cid[:8]}.md").write_text("\n".join(lines), encoding="utf-8")
        count += 1
    return count


def export_workbuddy(output):
    """Export WorkBuddy sessions from ~/.workbuddy/workbuddy.db or Roaming vscdb."""
    count = 0
    exported_ids = set()

    # 1. ~/.workbuddy/workbuddy.db
    wb_db = configured_path("WORKBUDDY_SQLITE", USER_HOME / ".workbuddy" / "workbuddy.db")
    if wb_db.is_file():
        try:
            conn = sqlite3.connect(f"file:{urllib.parse.quote(str(wb_db))}?mode=ro", uri=True)
            rows = conn.execute(
                "SELECT id, cwd, title, custom_title, status, created_at, model FROM sessions WHERE deleted_at IS NULL OR deleted_at = 0"
            ).fetchall()
            conn.close()
            for sid, cwd, title_raw, custom_title, status, created_ms, model in rows:
                cid = str(sid)
                display_title = custom_title or title_raw or f"WorkBuddy会话_{cid[:8]}"
                title = clean_title(display_title, f"WorkBuddy会话_{cid[:8]}")
                created, created_dt = local_time(created_ms / 1000 if created_ms else "")
                lines = md_header("WorkBuddy", title, cid, created, {
                    "工作区路径": cwd,
                    "模型": model,
                    "状态": status,
                })
                lines += ["## 👤 用户任务主题 / 提示词", "", text(display_title), ""]
                (output / f"WorkBuddy_{created_dt.strftime('%Y-%m-%d_%H%M%S')}_{filename(title)}_{cid[:8]}.md").write_text("\n".join(lines), encoding="utf-8")
                count += 1
                exported_ids.add(cid)
        except Exception:
            pass

    # 2. APPDATA / WorkBuddy / codebuddy-sessions.vscdb
    db = configured_path(
        "WORKBUDDY_DB",
        APPDATA / "WorkBuddy" / "codebuddy-sessions.vscdb",
    )
    if db.is_file():
        try:
            conn = sqlite3.connect(f"file:{urllib.parse.quote(str(db))}?mode=ro", uri=True)
            rows = conn.execute("SELECT value FROM ItemTable").fetchall()
            conn.close()
            for (value,) in rows:
                try:
                    item = json.loads(value.decode("utf-8", "ignore") if isinstance(value, bytes) else value)
                except Exception:
                    continue
                if not isinstance(item, dict) or not item.get("conversationId"):
                    continue
                cid = str(item["conversationId"])
                if cid in exported_ids:
                    continue
                title = clean_title(item.get("title") or item.get("customTitle"), f"WorkBuddy会话_{cid[:8]}")
                created, created_dt = local_time((item.get("createdAt") or 0) / 1000 if item.get("createdAt") else "")
                lines = md_header("WorkBuddy", title, cid, created, {"状态": item.get("status", "")})
                lines += ["## 👤 用户任务主题 / 提示词", "", text(title), ""]
                (output / f"WorkBuddy_{created_dt.strftime('%Y-%m-%d_%H%M%S')}_{filename(title)}_{cid[:8]}.md").write_text("\n".join(lines), encoding="utf-8")
                count += 1
                exported_ids.add(cid)
        except Exception:
            pass

    return count


def export_cursor(output):
    """Export Cursor sessions from ~/.cursor/projects agent transcripts and workspaceStorage prompts."""
    count = 0
    exported_ids = set()

    # 1. Projects agent-transcripts
    cursor_projects = configured_path("CURSOR_PROJECTS_DIR", USER_HOME / ".cursor" / "projects")
    if cursor_projects.exists():
        paths = list(cursor_projects.glob("*/agent-transcripts/*/*.jsonl")) + list(cursor_projects.glob("*/agent-transcripts/*/subagents/*.jsonl"))
        for path in paths:
            rows = read_jsonl(path)
            if not rows:
                continue
            dialogue = []
            title = ""
            for r in rows:
                role = r.get("role")
                if role not in ("user", "assistant"):
                    continue
                msg = r.get("message", {})
                body = ""
                if isinstance(msg, dict):
                    c = msg.get("content")
                    if isinstance(c, list):
                        parts = []
                        for item in c:
                            if isinstance(item, dict):
                                parts.append(item.get("text", ""))
                            elif isinstance(item, str):
                                parts.append(item)
                        body = "\n".join(p for p in parts if p)
                    elif isinstance(c, str):
                        body = c
                elif isinstance(msg, str):
                    body = msg

                body = body.strip()
                if body:
                    clean_body = re.sub(r"^<user_query>\s*", "", body)
                    clean_body = re.sub(r"\s*</user_query>$", "", clean_body)
                    clean_body = redact_secrets(clean_body)
                    dialogue.append((role, clean_body))
                    if not title and role == "user":
                        title = clean_body.splitlines()[0]

            if not dialogue:
                continue

            sid = path.stem
            proj_name = path.parent.parent.parent.name if "subagents" in str(path) else path.parent.parent.name
            title = clean_title(title, f"Cursor会话_{sid[:8]}")
            mtime = datetime.fromtimestamp(path.stat().st_mtime, tz=timezone.utc).astimezone(TZ)
            created = mtime.strftime("%Y-%m-%d %H:%M:%S")
            lines = md_header("Cursor", title, sid, created, {"项目": proj_name, "消息数": len(dialogue)})
            for role, body in dialogue:
                if role == "user":
                    lines += ["## 👤 用户提问", "", body, "", "---", ""]
                else:
                    lines += ["## 🤖 Cursor 回答", "", body, "", "---", ""]
            (output / f"Cursor_{mtime.strftime('%Y-%m-%d_%H%M%S')}_{filename(title)}_{sid[:8]}.md").write_text("\n".join(lines), encoding="utf-8")
            count += 1
            exported_ids.add(sid)

    # 2. WorkspaceStorage prompts fallback
    base = configured_path(
        "CURSOR_WORKSPACE_STORAGE",
        APPDATA / "Cursor" / "User" / "workspaceStorage",
    )
    if base.exists():
        for ws in base.iterdir():
            db = ws / "state.vscdb"
            if not db.is_file():
                continue
            try:
                conn = sqlite3.connect(f"file:{urllib.parse.quote(str(db))}?mode=ro", uri=True)
                row = conn.execute("SELECT value FROM ItemTable WHERE key='aiService.prompts'").fetchone()
                conn.close()
                prompts = json.loads(row[0].decode("utf-8", "ignore") if isinstance(row and row[0], bytes) else row[0]) if row else []
            except Exception:
                continue
            if not isinstance(prompts, list) or not prompts or ws.name in exported_ids:
                continue
            title = clean_title(ws.name, "工作区")
            lines = md_header("Cursor", f"工作区: {title}", ws.name, "历史保存记录", {"Prompt数": len(prompts)})
            for i, prompt in enumerate(prompts, 1):
                body = prompt.get("text", "") if isinstance(prompt, dict) else text(prompt)
                lines += [f"### 💬 历史提问 #{i}", "", body, "", "---", ""]
            (output / f"Cursor_工作区_{filename(title)}_{ws.name[:8]}.md").write_text("\n".join(lines), encoding="utf-8")
            count += 1
            exported_ids.add(ws.name)

    return count


def main():
    parser = argparse.ArgumentParser(description="Export local AI assistant conversations to Markdown")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    counts = {
        "Antigravity": export_antigravity(output),
        "Codex": export_codex(output),
        "Cursor": export_cursor(output),
        "WorkBuddy": export_workbuddy(output),
        "DeepSeek": export_deepseek(output),
    }
    total = sum(counts.values())
    index = [
        "# AI 对话与 Prompt 历史归档全集",
        "",
        f"- **更新时间 (UTC+8)**: {datetime.now(TZ):%Y-%m-%d %H:%M:%S}",
        f"- **总归档数**: {total}",
        "",
        "| 应用 | 导出数量 |",
        "|---|---:|",
    ]
    index += [f"| {app} | {n} |" for app, n in counts.items()]

    # Protect existing project catalog README.md in chats/
    readme_path = output / "README.md"
    is_project_catalog = False
    if readme_path.exists():
        try:
            head = readme_path.read_text(encoding="utf-8", errors="ignore")[:300]
            if "对话记录（按项目分类）" in head or "项目分类清单" in head:
                is_project_catalog = True
        except Exception:
            pass

    if is_project_catalog:
        index_path = output / "AI_ARCHIVE_INDEX.md"
    else:
        index_path = readme_path

    index_path.write_text("\n".join(index) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(output), "total": total, "counts": counts, "index": str(index_path)}, ensure_ascii=False))


if __name__ == "__main__":
    main()

"""Export local AI assistant records to Markdown with incremental updates and credential redaction."""

from __future__ import annotations

import argparse
import glob
import io
import json
import os
import re
import sqlite3
import subprocess
import sys
import urllib.parse
from web_archive import export_web_archives
from archive_layout import ArchiveLayout
from datetime import datetime, timedelta, timezone
from pathlib import Path

TZ = timezone(timedelta(hours=8))
SKILL_DIR = Path(__file__).resolve().parent.parent
REPO_ROOT = SKILL_DIR.parent.parent
USER_HOME = Path.home()


def configured_path(name: str, default: Path) -> Path:
    value = os.environ.get(name)
    return Path(value).expanduser() if value else default


APPDATA = configured_path("APPDATA", USER_HOME / "AppData" / "Roaming")
DEFAULT_OUTPUT = REPO_ROOT / "chats"
MAX_TOOL_OUTPUT = 5000

RE_CREDENTIALS = [
    (re.compile(r"sk-[a-zA-Z0-9_\-]{20,}"), "[已隐藏API_KEY]"),
    (re.compile(r"ghp_[a-zA-Z0-9]{36}"), "[已隐藏GITHUB_TOKEN]"),
    (re.compile(r"gho_[a-zA-Z0-9]{36}"), "[已隐藏GITHUB_TOKEN]"),
    (re.compile(r"github_pat_[a-zA-Z0-9_]{40,}"), "[已隐藏GITHUB_TOKEN]"),
    (re.compile(r"AIza[0-9A-Za-z_\-]{30,}"), "[已隐藏GOOGLE_KEY]"),
    (re.compile(r"\beyJ[A-Za-z0-9_\-]{15,}\.[A-Za-z0-9_\-]{15,}\.[A-Za-z0-9_\-]{15,}\b"), "[已隐藏JWT]"),
    (re.compile(r"Bearer\s+[a-zA-Z0-9_\-\.]{25,}", re.IGNORECASE), "Bearer [已隐藏TOKEN]"),
    (re.compile(r"AKIA[0-9A-Z]{16}"), "[已隐藏AWS_KEY]"),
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
            num = float(value)
            if num > 1e16:
                num = num / 1e9
            elif num > 1e11:
                num = num / 1e3
            dt = datetime.fromtimestamp(num, tz=timezone.utc).astimezone(TZ)
            return dt.strftime("%Y-%m-%d %H:%M:%S"), dt
        s_val = str(value).replace("Z", "+00:00")
        s_val = re.sub(r"(\.\d{6})\d+", r"\1", s_val)
        dt = datetime.fromisoformat(s_val)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        dt = dt.astimezone(TZ)
        return dt.strftime("%Y-%m-%d %H:%M:%S"), dt
    except Exception:
        return str(value), datetime.min.replace(tzinfo=TZ)


def clean_title(value, fallback: str) -> str:
    value = re.sub(r"<[^>]+>", " ", text(value))
    value = re.sub(r"[\\/:*?\"<>|\r\n\t#*`]+", " ", value)
    value = re.sub(r"\s+", " ", value).strip(" ._")
    return (value[:50] or fallback)


def filename(value: str) -> str:
    return re.sub(r"[\\/:*?\"<>|\r\n]+", "_", value).strip(" .")[:80]


def read_jsonl(path: Path):
    rows = []
    try:
        with path.open("r", encoding="utf-8", errors="ignore") as handle:
            for line in handle:
                line = line.strip()
                if not line:
                    continue
                try:
                    rows.append(json.loads(line))
                except json.JSONDecodeError:
                    continue
    except OSError:
        pass
    return rows


def md_header(app: str, title: str, record_id: str, created: str, extra: dict | None = None) -> list[str]:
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


class IncrementalArchive:
    """Manages incremental file writes, deduplication, and stats tracking."""

    def __init__(self, output_dir: Path):
        self.output_dir = output_dir
        self.layout = ArchiveLayout(output_dir)
        self.existing_by_id: dict[tuple[str, str], Path] = {}
        self.stats: dict[str, dict[str, int]] = {
            "Antigravity": {"total": 0, "new": 0, "updated": 0, "unchanged": 0},
            "Codex": {"total": 0, "new": 0, "updated": 0, "unchanged": 0},
            "Cursor": {"total": 0, "new": 0, "updated": 0, "unchanged": 0},
            "WorkBuddy": {"total": 0, "new": 0, "updated": 0, "unchanged": 0},
            "DeepSeek": {"total": 0, "new": 0, "updated": 0, "unchanged": 0},
            "Qoder": {"total": 0, "new": 0, "updated": 0, "unchanged": 0},
            "ChatGPT": {"total": 0, "new": 0, "updated": 0, "unchanged": 0},
            "Gemini": {"total": 0, "new": 0, "updated": 0, "unchanged": 0},
            "Doubao": {"total": 0, "new": 0, "updated": 0, "unchanged": 0},
            "Claude": {"total": 0, "new": 0, "updated": 0, "unchanged": 0},
            "Kimi": {"total": 0, "new": 0, "updated": 0, "unchanged": 0},
            "Qwen": {"total": 0, "new": 0, "updated": 0, "unchanged": 0},
        }
        self._scan_existing()

    def _scan_existing(self):
        bt = chr(96)
        pattern = re.compile(r"-\s+\*\*[^*]*ID[^*]*\*\*[:：]\s*" + bt + r"?([a-zA-Z0-9_\-]+)" + bt + r"?")
        for p in self.output_dir.rglob("*.md"):
            if ".git" in p.relative_to(self.output_dir).parts or "_版本" in p.stem:
                continue
            if p.name in {
                "AI_ARCHIVE_INDEX.md",
                "README.md",
                "Latex compilation recommendations.md",
                "Project pull request.md",
                "Thesis framework review.md",
                "TODO_待办工作清单_2026-10-26.md",
            }:
                continue
            prefix = p.name.split("_")[0]
            if prefix not in self.stats:
                continue
            try:
                head = p.read_text(encoding="utf-8-sig", errors="ignore")[:1000]
                m = pattern.search(head)
                if m:
                    cid = m.group(1).strip()
                    self.existing_by_id[(prefix, cid)] = p
                    if (prefix, cid[:8]) not in self.existing_by_id:
                        self.existing_by_id[(prefix, cid[:8])] = p
                    if (prefix, cid[-8:]) not in self.existing_by_id:
                        self.existing_by_id[(prefix, cid[-8:])] = p
                else:
                    parts = p.name.rsplit("_", 1)
                    if len(parts) == 2 and parts[1].endswith(".md"):
                        sid = parts[1][:-3]
                        if (prefix, sid) not in self.existing_by_id:
                            self.existing_by_id[(prefix, sid)] = p
            except Exception:
                pass

    def save(self, app: str, record_id: str, target_filename: str, new_content: str) -> str:
        self.stats[app]["total"] += 1
        target_path = self.layout.destination(target_filename, new_content)
        normalized_new = new_content.replace("\r\n", "\n").replace("\r", "\n").strip() + "\n"

        old_path = self.existing_by_id.get((app, record_id))
        if not old_path and len(record_id) >= 8:
            old_path = self.existing_by_id.get((app, record_id[-8:])) or self.existing_by_id.get((app, record_id[:8]))

        if old_path and old_path.exists():
            try:
                old_content = old_path.read_text(encoding="utf-8-sig", errors="ignore").replace("\r\n", "\n").replace("\r", "\n").strip() + "\n"
            except Exception:
                old_content = ""

            if old_path.resolve() == target_path.resolve() and old_content == normalized_new:
                self.stats[app]["unchanged"] += 1
                return "unchanged"

            # If filename or location changed, unlink stale file
            if old_path.resolve() != target_path.resolve():
                try:
                    old_path.unlink()
                except OSError:
                    pass

            target_path.write_text(normalized_new, encoding="utf-8", newline="\n")
            self.existing_by_id[(app, record_id)] = target_path
            self.existing_by_id[(app, record_id[:8])] = target_path
            self.stats[app]["updated"] += 1
            return "updated"
        else:
            if target_path.exists():
                try:
                    old_content = target_path.read_text(encoding="utf-8-sig", errors="ignore").replace("\r\n", "\n").replace("\r", "\n").strip() + "\n"
                except Exception:
                    old_content = ""
                if old_content == normalized_new:
                    self.stats[app]["unchanged"] += 1
                    return "unchanged"
                else:
                    target_path.write_text(normalized_new, encoding="utf-8", newline="\n")
                    self.existing_by_id[(app, record_id)] = target_path
                    self.existing_by_id[(app, record_id[:8])] = target_path
                    self.stats[app]["updated"] += 1
                    return "updated"

            # Brand new conversation
            target_path.write_text(normalized_new, encoding="utf-8", newline="\n")
            self.existing_by_id[(app, record_id)] = target_path
            self.existing_by_id[(app, record_id[:8])] = target_path
            self.stats[app]["new"] += 1
            return "new"


def export_antigravity(archive: IncrementalArchive):
    """Export Antigravity conversations from brain transcripts and historical summaries DB."""
    base = configured_path(
        "ANTIGRAVITY_BRAIN_DIR",
        USER_HOME / ".gemini" / "antigravity" / "brain",
    )
    exported_ids = set()

    # 1. Live brain transcripts
    if base.exists():
        for conv in sorted(base.iterdir()):
            if not conv.is_dir() or conv.name.startswith("."):
                continue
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
            target_name = f"Antigravity_{created_dt.strftime('%Y-%m-%d_%H%M%S')}_{filename(title)}_{conv.name[:8]}.md"
            archive.save("Antigravity", conv.name, target_name, "\n".join(lines))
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
                target_name = f"Antigravity_{created_dt.strftime('%Y-%m-%d_%H%M%S')}_{filename(title)}_{cid[:8]}.md"
                archive.save("Antigravity", cid, target_name, "\n".join(lines))
                exported_ids.add(cid)
        except Exception:
            pass


def export_codex(archive: IncrementalArchive):
    """Export Codex sessions from local jsonl rollouts."""
    codex_home = configured_path("CODEX_HOME", USER_HOME / ".codex")
    roots = [codex_home / "sessions", codex_home / "archived_sessions"]
    titles = {}
    index = codex_home / "session_index.jsonl"
    for row in read_jsonl(index) if index.is_file() else []:
        if row.get("id"):
            titles[row["id"]] = row.get("thread_name", "")
    paths = {p for root in roots if root.exists() for p in root.rglob("*.jsonl")}
    for path in sorted(paths):
        rows = read_jsonl(path)
        meta = next((r for r in rows if r.get("type") == "session_meta"), {})
        payload = meta.get("payload", {}) if isinstance(meta.get("payload", {}), dict) else {}
        sid = str(payload.get("id") or path.stem)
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
        short_id = sid[-8:] if len(sid) >= 8 else sid
        title = clean_title(title, f"Codex会话_{short_id}")
        lines = md_header("Codex", title, sid, created, {"消息数": len(dialogue), "工作区路径": payload.get("cwd", "")})
        for role, stamp, body in dialogue:
            if role == "user":
                lines += [f"## 👤 用户提问 ({stamp})", "", body, "", "---", ""]
            elif role == "assistant":
                lines += [f"## 🤖 Codex 回答 ({stamp})", "", body, "", "---", ""]
            else:
                lines += [f"<details><summary>🔧 {role}</summary>", "", "```text", body[:MAX_TOOL_OUTPUT], "```", "</details>", ""]
        target_name = f"Codex_{created_dt.strftime('%Y-%m-%d_%H%M%S')}_{filename(title)}_{short_id}.md"
        archive.save("Codex", sid, target_name, "\n".join(lines))


def export_deepseek(archive: IncrementalArchive):
    """Export DeepSeek conversations from DSH (.dsh/sessions) and json backups."""
    exported_ids = set()

    # 1. DeepSeek Harness native local sessions (.dsh/sessions/**/*.v4.jsonl.zstd)
    try:
        import zstandard as zstd
    except ImportError:
        zstd = None

    dsh_sessions = configured_path("DSH_SESSIONS_DIR", USER_HOME / ".dsh" / "sessions")
    if zstd is not None and dsh_sessions.is_dir():
        dctx = zstd.ZstdDecompressor()
        for zstd_file in sorted(dsh_sessions.rglob("*.v4.jsonl.zstd")):
            try:
                sid = zstd_file.parent.name
                title = ""
                cwd = ""
                created_dt = None
                created = ""
                dialogue = []
                with zstd_file.open("rb") as fh:
                    reader = io.TextIOWrapper(dctx.stream_reader(fh), encoding="utf-8", errors="replace")
                    for line in reader:
                        line = line.strip()
                        if not line:
                            continue
                        try:
                            rec = json.loads(line)
                        except json.JSONDecodeError:
                            continue
                        typ = rec.get("type")
                        if typ == "session":
                            sid = rec.get("id") or sid
                            cwd = rec.get("cwd", "")
                            if rec.get("createdAt"):
                                created, created_dt = local_time(rec["createdAt"])
                        elif typ == "session/title":
                            t_candidate = rec.get("data", {}).get("title")
                            if t_candidate:
                                title = t_candidate
                        elif typ == "user/message":
                            data = rec.get("data", {})
                            if data.get("source", {}).get("kind") == "user":
                                texts = []
                                for c in data.get("content", []):
                                    if isinstance(c, dict):
                                        if c.get("type") == "text" and c.get("text"):
                                            texts.append(c["text"])
                                        elif c.get("type") == "image":
                                            texts.append("[用户上传图片]")
                                u_body = "\n".join(texts).strip()
                                if u_body:
                                    stamp, s_dt = local_time(rec.get("time"))
                                    if not created_dt:
                                        created, created_dt = stamp, s_dt
                                    dialogue.append(("user", stamp, u_body))
                                    if not title:
                                        title = u_body.splitlines()[0]
                        elif typ == "assistant/message":
                            data = rec.get("data", {})
                            msg = data.get("message", {})
                            stamp, _ = local_time(rec.get("time"))
                            for c in msg.get("content", []):
                                if not isinstance(c, dict):
                                    continue
                                ct = c.get("type")
                                if ct == "text":
                                    t_val = c.get("text", "").strip()
                                    if t_val:
                                        dialogue.append(("assistant", stamp, t_val))
                                elif ct == "reasoning":
                                    r_val = c.get("text", "").strip()
                                    if r_val:
                                        dialogue.append(("reasoning", stamp, r_val))
                                elif ct == "tool-call":
                                    t_name = c.get("name", "tool")
                                    t_args = c.get("arguments", "")
                                    dialogue.append(("tool_call", stamp, f"{t_name}: {t_args}"))
                if not dialogue:
                    continue
                if not created_dt:
                    created, created_dt = local_time(zstd_file.stat().st_mtime)
                short_id = sid[-8:] if len(sid) >= 8 else sid
                title = clean_title(title, f"DeepSeek会话_{short_id}")
                lines = md_header("DeepSeek", title, sid, created, {"消息数": len(dialogue), "工作区路径": cwd})
                for role, stamp, body in dialogue:
                    if role == "user":
                        lines += [f"## 👤 用户提问 ({stamp})", "", text(body), "", "---", ""]
                    elif role == "assistant":
                        lines += [f"## 🤖 DeepSeek 回答 ({stamp})", "", text(body), "", "---", ""]
                    elif role == "reasoning":
                        lines += [f"<details><summary>💭 思考过程 ({stamp})</summary>", "", text(body), "</details>", ""]
                    elif role == "tool_call":
                        tool_name = body.split(":", 1)[0]
                        lines += [f"<details><summary>🔧 工具调用: {tool_name}</summary>", "", "```json", text(body)[:MAX_TOOL_OUTPUT], "```", "</details>", ""]
                target_name = f"DeepSeek_{created_dt.strftime('%Y-%m-%d_%H%M%S')}_{filename(title)}_{short_id}.md"
                archive.save("DeepSeek", sid, target_name, "\n".join(lines))
                exported_ids.add(sid)
            except Exception:
                pass

    # 2. Web JSON backups if available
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
        return
    try:
        data = json.loads(source.read_text(encoding="utf-8"))
    except Exception:
        return
    if not isinstance(data, list):
        return
    for conv in data:
        cid = str(conv.get("id") or conv.get("conversation_id") or "unknown")
        if cid in exported_ids:
            continue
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
        target_name = f"DeepSeek_{created_dt.strftime('%Y-%m-%d_%H%M%S')}_{filename(title)}_{cid[:8]}.md"
        archive.save("DeepSeek", cid, target_name, "\n".join(lines))
        exported_ids.add(cid)


def export_qoder(archive: IncrementalArchive):
    """Export Qoder sessions from ~/.qoder/projects."""
    qoder_root = configured_path("QODER_PROJECTS_DIR", USER_HOME / ".qoder" / "projects")
    if not qoder_root.is_dir():
        return

    for p in sorted(qoder_root.rglob("*.jsonl")):
        try:
            sid = p.stem
            cwd = ""
            title = ""
            created_dt = None
            created = ""
            dialogue = []
            with p.open("r", encoding="utf-8", errors="ignore") as fh:
                for line in fh:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        rec = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    typ = rec.get("type")
                    if typ == "workspace-directories":
                        dirs = rec.get("directories", [])
                        if dirs:
                            cwd = dirs[0]
                    elif typ == "runtime-config":
                        if rec.get("timestamp") and not created_dt:
                            created, created_dt = local_time(rec["timestamp"])
                    elif typ in ("user", "assistant"):
                        ts = rec.get("timestamp")
                        stamp, s_dt = local_time(ts) if ts else ("", None)
                        if not created_dt and s_dt:
                            created, created_dt = stamp, s_dt
                        msg = rec.get("message", {})
                        role = msg.get("role") or typ
                        content = msg.get("content", [])
                        if isinstance(content, str) and content.strip():
                            dialogue.append((role, stamp, content.strip()))
                            if role == "user" and not title:
                                title = content.strip().splitlines()[0]
                        elif isinstance(content, list):
                            for c in content:
                                if not isinstance(c, dict):
                                    continue
                                ct = c.get("type")
                                if ct == "text":
                                    t_val = c.get("text", "").strip()
                                    if t_val:
                                        dialogue.append((role, stamp, t_val))
                                        if role == "user" and not title:
                                            lines_t = [l for l in t_val.splitlines() if l.strip() and not l.startswith("#")]
                                            first_clean = lines_t[0] if lines_t else t_val.splitlines()[0]
                                            m_quote = re.match(r'^["\']?[A-Za-z]:\\[^"\'\r\n]+["\']?\s*(.*)$', first_clean)
                                            if m_quote and m_quote.group(1).strip():
                                                title = m_quote.group(1).strip()
                                            else:
                                                title = first_clean
                                elif ct == "tool_use":
                                    t_name = c.get("name", "tool")
                                    t_inp = text(c.get("input", {}))
                                    dialogue.append(("tool_call", stamp, f"{t_name}: {t_inp}"))
                                elif ct == "tool_result":
                                    res_content = text(c.get("content", ""))
                                    if res_content.strip():
                                        dialogue.append(("tool_result", stamp, res_content.strip()))
                                elif ct == "thinking":
                                    th = c.get("thinking", "").strip()
                                    if th:
                                        dialogue.append(("reasoning", stamp, th))

            if not dialogue:
                continue
            if not created_dt:
                created, created_dt = local_time(p.stat().st_mtime)
            short_id = sid[-8:] if len(sid) >= 8 else sid
            title = clean_title(title, f"Qoder会话_{short_id}")
            lines = md_header("Qoder", title, sid, created, {"消息数": len(dialogue), "工作区路径": cwd})
            for role, stamp, body in dialogue:
                if role == "user":
                    lines += [f"## 👤 用户提问 ({stamp})", "", text(body), "", "---", ""]
                elif role == "assistant":
                    lines += [f"## 🤖 Qoder 回答 ({stamp})", "", text(body), "", "---", ""]
                elif role == "reasoning":
                    lines += [f"<details><summary>💭 思考过程 ({stamp})</summary>", "", text(body), "</details>", ""]
                elif role == "tool_call":
                    tool_name = body.split(":", 1)[0]
                    lines += [f"<details><summary>🔧 工具调用: {tool_name}</summary>", "", "```json", text(body)[:MAX_TOOL_OUTPUT], "```", "</details>", ""]
                elif role == "tool_result":
                    lines += [f"<details><summary>🔧 工具执行结果</summary>", "", "```text", text(body)[:MAX_TOOL_OUTPUT], "```", "</details>", ""]

            target_name = f"Qoder_{created_dt.strftime('%Y-%m-%d_%H%M%S')}_{filename(title)}_{short_id}.md"
            archive.save("Qoder", sid, target_name, "\n".join(lines))
        except Exception:
            pass


def export_claude_code(archive: IncrementalArchive):
    """Export Claude Code sessions from ~/.claude/projects/**/*.jsonl (streaming to handle large logs)."""
    projects_dir = configured_path("CLAUDE_CODE_PROJECTS_DIR", USER_HOME / ".claude" / "projects")
    if not projects_dir.exists():
        return

    for p in sorted(projects_dir.rglob("*.jsonl")):
        if not p.is_file():
            continue
        try:
            sid = p.stem
            cwd = ""
            created, created_dt = "", None
            title = ""
            last_prompt = ""
            dialogue = []

            with p.open("r", encoding="utf-8", errors="ignore") as f:
                for line in f:
                    if not line.strip():
                        continue
                    if '"user"' not in line and '"assistant"' not in line and '"last-prompt"' not in line:
                        continue
                    try:
                        rec = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    typ = rec.get("type")
                    if typ == "last-prompt":
                        lp = rec.get("lastPrompt")
                        if isinstance(lp, str) and lp.strip():
                            last_prompt = lp.strip()
                        continue
                    if typ not in ("user", "assistant"):
                        continue
                    if not cwd and rec.get("cwd"):
                        cwd = str(rec["cwd"])
                    if rec.get("sessionId"):
                        sid = str(rec["sessionId"])
                    ts = rec.get("timestamp")
                    stamp, s_dt = local_time(ts) if ts else ("", None)
                    if not created_dt and s_dt:
                        created, created_dt = stamp, s_dt
                    msg = rec.get("message", {})
                    if not isinstance(msg, dict):
                        continue
                    role = msg.get("role") or typ
                    content = msg.get("content", "")
                    is_meta = bool(rec.get("isMeta"))

                    if isinstance(content, str) and content.strip():
                        c_str = content.strip()
                        if is_meta:
                            dialogue.append(("meta", stamp, c_str))
                        else:
                            dialogue.append((role, stamp, c_str))
                            if role == "user" and not title:
                                stripped = re.sub(r"<[^>]+>", " ", c_str).strip()
                                if stripped:
                                    title = stripped.splitlines()[0]
                    elif isinstance(content, list):
                        for c in content:
                            if not isinstance(c, dict):
                                continue
                            ct = c.get("type")
                            if ct == "text":
                                t_val = str(c.get("text", "")).strip()
                                if t_val:
                                    dialogue.append(("meta" if is_meta else role, stamp, t_val))
                                    if role == "user" and not is_meta and not title:
                                        stripped = re.sub(r"<[^>]+>", " ", t_val).strip()
                                        if stripped:
                                            title = stripped.splitlines()[0]
                            elif ct == "thinking":
                                th = str(c.get("thinking", "")).strip()
                                if th:
                                    dialogue.append(("reasoning", stamp, th))
                            elif ct == "tool_use":
                                t_name = c.get("name", "tool")
                                t_inp = text(c.get("input", {}))
                                dialogue.append(("tool_call", stamp, f"{t_name}: {t_inp}"))
                            elif ct == "tool_result":
                                res_content = text(c.get("content", ""))
                                if res_content.strip():
                                    dialogue.append(("tool_result", stamp, res_content.strip()))

            if not dialogue:
                continue
            if not created_dt:
                created, created_dt = local_time(p.stat().st_mtime)
            short_id = sid[-8:] if len(sid) >= 8 else sid
            if not title and last_prompt:
                title = re.sub(r"<[^>]+>", " ", last_prompt).strip().splitlines()[0] if last_prompt else ""
            title = clean_title(title, f"ClaudeCode会话_{short_id}")
            lines = md_header("Claude", title, sid, created, {
                "来源模式": "Claude Code 本地记录",
                "消息数": len(dialogue),
                "工作区路径": cwd,
            })
            for role, stamp, body in dialogue:
                if role == "user":
                    lines += [f"## 👤 用户提问 ({stamp})", "", text(body), "", "---", ""]
                elif role == "assistant":
                    lines += [f"## 🤖 Claude Code 回答 ({stamp})", "", text(body), "", "---", ""]
                elif role == "meta":
                    lines += [f"<details><summary>📋 系统/上下文消息 ({stamp})</summary>", "", "```text", text(body)[:MAX_TOOL_OUTPUT], "```", "</details>", ""]
                elif role == "reasoning":
                    lines += [f"<details><summary>💭 思考过程 ({stamp})</summary>", "", text(body)[:MAX_TOOL_OUTPUT], "</details>", ""]
                elif role == "tool_call":
                    tool_name = body.split(":", 1)[0]
                    lines += [f"<details><summary>🔧 工具调用: {tool_name}</summary>", "", "```json", text(body)[:MAX_TOOL_OUTPUT], "```", "</details>", ""]
                elif role == "tool_result":
                    lines += [f"<details><summary>🔧 工具执行结果</summary>", "", "```text", text(body)[:MAX_TOOL_OUTPUT], "```", "</details>", ""]

            target_name = f"Claude_{created_dt.strftime('%Y-%m-%d_%H%M%S')}_{filename(title)}_{short_id}.md"
            archive.save("Claude", sid, target_name, "\n".join(lines))
        except Exception:
            pass


def export_workbuddy(archive: IncrementalArchive):
    """Export WorkBuddy sessions from ~/.workbuddy/workbuddy.db or Roaming vscdb."""
    exported_ids = set()
    projects = configured_path("WORKBUDDY_PROJECTS", USER_HOME / ".workbuddy" / "projects")
    for path in sorted(projects.rglob("*.jsonl")) if projects.exists() else []:
        rows = read_jsonl(path)
        messages = [row for row in rows if row.get("type") == "message" and row.get("role") in {"user", "assistant"}]
        dialogue = []
        for row in messages:
            content = row.get("content", "")
            if isinstance(content, list):
                body = "\n".join(piece.get("text", "") for piece in content if isinstance(piece, dict) and piece.get("type") in {"text", "input_text", "output_text"})
            else:
                body = content if isinstance(content, str) else ""
            if body.strip():
                dialogue.append((row, text(body)))
        if not dialogue:
            continue
        first = dialogue[0][0]
        cid = str(first.get("sessionId") or path.stem)
        if cid in exported_ids:
            continue
        title = clean_title(next((body for row, body in dialogue if row["role"] == "user"), ""), f"WorkBuddy会话_{cid[:8]}")
        created, created_dt = local_time(first.get("timestamp"))
        lines = md_header("WorkBuddy", title, cid, created, {"工作区路径": first.get("cwd", ""), "消息数": len(dialogue)})
        for row, body in dialogue:
            stamp, _ = local_time(row.get("timestamp"))
            role = "用户" if row["role"] == "user" else "WorkBuddy"
            lines += [f"## {role} ({stamp})", "", body, "", "---", ""]
        archive.save("WorkBuddy", cid, f"WorkBuddy_{created_dt:%Y-%m-%d_%H%M%S}_{filename(title)}_{cid[:8]}.md", "\n".join(lines))
        exported_ids.add(cid)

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
                if cid in exported_ids:
                    continue
                display_title = custom_title or title_raw or f"WorkBuddy会话_{cid[:8]}"
                title = clean_title(display_title, f"WorkBuddy会话_{cid[:8]}")
                created, created_dt = local_time(created_ms / 1000 if created_ms else "")
                lines = md_header("WorkBuddy", title, cid, created, {
                    "工作区路径": cwd,
                    "模型": model,
                    "状态": status,
                    "采集范围": "会话元数据，未找到本地问答正文",
                })
                lines += ["## 👤 用户任务主题 / 提示词", "", text(display_title), ""]
                target_name = f"WorkBuddy_{created_dt.strftime('%Y-%m-%d_%H%M%S')}_{filename(title)}_{cid[:8]}.md"
                archive.save("WorkBuddy", cid, target_name, "\n".join(lines))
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
                lines = md_header("WorkBuddy", title, cid, created, {"状态": item.get("status", ""), "采集范围": "会话元数据，未找到本地问答正文"})
                lines += ["## 👤 用户任务主题 / 提示词", "", text(title), ""]
                target_name = f"WorkBuddy_{created_dt.strftime('%Y-%m-%d_%H%M%S')}_{filename(title)}_{cid[:8]}.md"
                archive.save("WorkBuddy", cid, target_name, "\n".join(lines))
                exported_ids.add(cid)
        except Exception:
            pass


def export_cursor(archive: IncrementalArchive):
    """Export Cursor sessions from ~/.cursor/projects agent transcripts and workspaceStorage prompts."""
    exported_ids = set()

    # 1. Projects agent-transcripts
    cursor_projects = configured_path("CURSOR_PROJECTS_DIR", USER_HOME / ".cursor" / "projects")
    if cursor_projects.exists():
        paths = list(cursor_projects.glob("*/agent-transcripts/*/*.jsonl")) + list(cursor_projects.glob("*/agent-transcripts/*/subagents/*.jsonl"))
        for path in sorted(paths):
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
            target_name = f"Cursor_{mtime.strftime('%Y-%m-%d_%H%M%S')}_{filename(title)}_{sid[:8]}.md"
            archive.save("Cursor", sid, target_name, "\n".join(lines))
            exported_ids.add(sid)

    # 2. WorkspaceStorage prompts fallback
    base = configured_path(
        "CURSOR_WORKSPACE_STORAGE",
        APPDATA / "Cursor" / "User" / "workspaceStorage",
    )
    if base.exists():
        for ws in sorted(base.iterdir()):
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
            target_name = f"Cursor_工作区_{filename(title)}_{ws.name[:8]}.md"
            archive.save("Cursor", ws.name, target_name, "\n".join(lines))
            exported_ids.add(ws.name)


def main():
    parser = argparse.ArgumentParser(description="Export local AI assistant conversations to Markdown with incremental updates")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--imports", type=Path, default=REPO_ROOT / "conversation_imports", help="Web exports grouped by platform")
    parser.add_argument("--no-open", action="store_true")
    parser.add_argument("--no-project-sync", action="store_true", help="Skip project archive and rule synchronization")
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)

    layout = ArchiveLayout(output)
    layout.migrate()
    archive = IncrementalArchive(output)

    errors = []
    for exporter in (export_antigravity, export_codex, export_claude_code, export_cursor, export_workbuddy, export_deepseek, export_qoder):
        print(f"正在归档 {exporter.__name__.removeprefix('export_')} ...", flush=True)
        try:
            exporter(archive)
            app = {
                "antigravity": "Antigravity",
                "codex": "Codex",
                "claude_code": "Claude",
                "cursor": "Cursor",
                "workbuddy": "WorkBuddy",
                "deepseek": "DeepSeek",
                "qoder": "Qoder",
            }[exporter.__name__.removeprefix("export_")]
            print(f"[{app}] 本次扫描 {archive.stats[app]['total']} 份会话", flush=True)
        except Exception as error:
            errors.append(f"{exporter.__name__}: {error}")
            print(f"[!] {errors[-1]}", flush=True)
    web_status = export_web_archives(archive, args.imports, md_header, local_time, clean_title, filename, text)

    project_groups = layout.build_indexes()

    # Synchronize project-specific chat folders across all projects
    project_chat_script = REPO_ROOT / "tools" / "export_project_chat.py"
    if not project_chat_script.is_file():
        project_chat_script = SKILL_DIR / "scripts" / "export_project_chat.py"
    if project_chat_script.is_file() and not args.no_project_sync:
        try:
            env = os.environ.copy()
            env["NO_OPEN"] = "1"
            subprocess.run([sys.executable, str(project_chat_script), "--all", "--no-open"], env=env, check=False)
        except Exception as e:
            print(f"[!] 同步项目独立chat目录提示: {e}", file=sys.stderr)

    # Point every AI assistant (AGENTS.md / GEMINI.md / CODEBUDDY.md / .qoder rules) at each project's chat/
    rules_script = REPO_ROOT / "tools" / "sync_chat_rules.py"
    if rules_script.is_file() and not args.no_project_sync:
        try:
            subprocess.run([sys.executable, str(rules_script)], check=False)
        except Exception as e:
            print(f"[!] 同步各AI助手规则文件提示: {e}", file=sys.stderr)

    # Build AI_ARCHIVE_INDEX.md
    stats = archive.stats
    total_all = sum(s["total"] for s in stats.values())
    new_all = sum(s["new"] for s in stats.values())
    updated_all = sum(s["updated"] for s in stats.values())
    unchanged_all = sum(s["unchanged"] for s in stats.values())

    index_lines = [
        "# AI 对话与 Prompt 历史归档全集",
        "",
        f"- **更新时间 (UTC+8)**: {datetime.now(TZ):%Y-%m-%d %H:%M:%S}",
        f"- **总会话数**: {total_all}",
        f"- **增量变动统计**: 🆕 新增 `{new_all}` 篇 | 📝 更新 `{updated_all}` 篇 | ⚡ 未变跳过 `{unchanged_all}` 篇",
        "",
        "| 应用 / 平台 | 归档总数 | 🆕 新增 | 📝 更新 | ⚡ 未变跳过 |",
        "|---|---:|---:|---:|---:|",
    ]
    for app, s in stats.items():
        index_lines.append(f"| {app} | {s['total']} | {s['new']} | {s['updated']} | {s['unchanged']} |")

    index_lines += [
        "",
        "---",
        "",
        "### 📂 目录结构与项目索引导航",
        "",
        "- **项目汇总**: 见 [项目总索引](README.md)，每个项目文件夹聚合所有平台对话。",
        "- **项目内索引**: 各项目文件夹中的 `_索引.md` 列出平台与对话。",
        "",
    ]

    readme_path = output / "README.md"
    is_project_catalog = False
    if readme_path.exists():
        try:
            head = readme_path.read_text(encoding="utf-8", errors="ignore")[:300]
            if "对话记录（按项目分类）" in head or "项目分类清单" in head:
                is_project_catalog = True
        except Exception:
            pass

    index_path = output / "AI_ARCHIVE_INDEX.md"
    index_lines += ["", "### 网页平台接入状态", "", "| 平台 | 本次导入 | 状态 |", "|---|---:|---|"]
    for platform, status in web_status.items():
        index_lines.append(f"| {platform} | {status['imported']} | {status['status']} |")
    if errors:
        index_lines += ["", "### 运行异常", ""] + [f"- {error}" for error in errors]

    index_path.write_text("\n".join(index_lines) + "\n", encoding="utf-8")

    result_json = {
        "output": str(output),
        "total": total_all,
        "new": new_all,
        "updated": updated_all,
        "unchanged": unchanged_all,
        "breakdown": stats,
        "index": str(index_path),
        "web_sources": web_status,
        "errors": errors,
        "projects": [{"name": name, "records": count, "platforms": counts} for name, count, counts in project_groups],
    }
    (output / "archive_status.json").write_text(json.dumps(result_json, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result_json, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

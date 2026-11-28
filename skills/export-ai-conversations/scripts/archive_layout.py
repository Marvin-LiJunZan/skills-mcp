import hashlib
from pathlib import Path
import re
import sys
from urllib.parse import quote


TOOLS = Path(__file__).resolve().parents[3] / "tools"
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))
from export_project_chat import ProjectResolver


PLATFORMS = {"Antigravity", "Codex", "Cursor", "WorkBuddy", "DeepSeek", "Qoder", "ChatGPT", "Gemini", "Doubao", "Claude", "Kimi", "Qwen"}
INDEX_NAMES = {"README.md", "AI_ARCHIVE_INDEX.md", "_索引.md", "_总览.md"}
LEGACY_DIRS = PLATFORMS | {"项目", "对话记录"}
ALIASES = {"skills-mcp": "skills_mcp", "ML Studio": "ML-STUDIO"}


class ArchiveLayout:
    def __init__(self, root):
        self.root = Path(root).resolve()
        self.resolver = ProjectResolver()
        self.known_projects = {}
        for path in self.root.rglob("*.md"):
            parts = path.relative_to(self.root).parts
            if ".git" in parts or len(parts) < 2 or path.name in INDEX_NAMES:
                continue
            hint = parts[-2]
            if hint in LEGACY_DIRS or hint in {"待归类", "历史对话文档", "对话记录"}:
                continue
            with path.open(encoding="utf-8-sig", errors="replace") as stream:
                header = stream.read(4000)
            identity = self.identity(header)
            if identity:
                self.known_projects.setdefault(identity, set()).add(self.safe_project(hint))

    def identity(self, content):
        match = re.search(r"\*\*[^*]*(?:会话|对话|Conversation)[^*]*ID[^*]*\*\*[:：]\s*`?([a-zA-Z0-9_-]+)", content[:4000], re.IGNORECASE)
        return match.group(1) if match else None

    def platform(self, content, name):
        source = re.search(r"\*\*(?:来源平台|平台 / 应用)\*\*[:：]\s*`?([^\r\n]+)", content[:2000])
        if source:
            for platform in ("Antigravity", *sorted(PLATFORMS - {"Antigravity"})):
                if platform in source.group(1):
                    return platform
        return next((platform for platform in PLATFORMS if name.startswith(platform + "_")), "未标注平台")

    def project(self, content, hint=None):
        cwd = re.search(r"\*\*工作区[^*]*\*\*[:：]\s*`?([^`\r\n]+)", content[:4000])
        if cwd:
            value = cwd.group(1).strip().replace("\\", "/")
            match = re.search(r"(?i)JunzanLi_project/([^/]+)", value)
            if match:
                return self.safe_project(match.group(1))
            for spec in self.resolver.specs:
                if any(value.lower().startswith(path.replace("\\", "/").lower()) for path in spec.get("paths", [])):
                    return self.safe_project(spec["dir_name"])
        explicit = re.search(r"\*\*所属项目\*\*[:：]\s*`([^`\r\n]+)`", content[:4000])
        if explicit:
            return self.safe_project(explicit.group(1))
        if hint and hint not in LEGACY_DIRS | {"待归类", "历史对话文档"}:
            return self.safe_project(hint)
        known = self.known_projects.get(self.identity(content), set())
        if len(known) == 1:
            return next(iter(known))
        named = re.search(r"\*\*项目\*\*[:：]\s*`([^`\r\n]+)`", content[:4000])
        if named and named.group(1) not in {"未知", "unknown"}:
            return self.safe_project(named.group(1))
        title = content.splitlines()[0] if content else ""
        matches = self.resolver.detect_project_for_conversation({"title": title})
        return self.safe_project(matches[0] if matches else "待归类")

    def safe_project(self, project):
        project = ALIASES.get(project, project)
        name = re.sub(r'[\\/:*?"<>|\r\n]', "_", project).strip(" .")
        return name if name and name not in LEGACY_DIRS else "待归类"

    def destination(self, name, content):
        destination = self.root / self.project(content) / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        return destination

    def migrate(self):
        moved, duplicates = 0, 0
        files = [
            path for path in self.root.rglob("*")
            if path.is_file() and ".git" not in path.relative_to(self.root).parts
            and not path.is_symlink()
            and (path.suffix == ".md" or path.relative_to(self.root).parts[0] in LEGACY_DIRS)
        ]
        for path in files:
            relative = path.relative_to(self.root)
            if path.name in INDEX_NAMES:
                continue
            content = path.read_text(encoding="utf-8-sig", errors="replace") if path.suffix == ".md" else ""
            hint = relative.parts[-2] if len(relative.parts) >= 2 else None
            if len(relative.parts) > 1 and relative.parts[0] not in LEGACY_DIRS:
                if relative.parts[0] not in {"待归类", "历史对话文档"} and self.platform(content, path.name) == path.name.split("_")[0]:
                    continue
            project = self.project(content, hint)
            platform = self.platform(content, path.name)
            if platform == "未标注平台" and relative.parts[0] in PLATFORMS:
                platform = relative.parts[0]
            name = path.name
            if platform != "未标注平台" and not name.startswith(platform + "_"):
                prefix = next((item + "_" for item in PLATFORMS if name.startswith(item + "_")), "")
                name = platform + "_" + name.removeprefix(prefix)
            target = self.root / project / name
            if path == target:
                continue
            if not path.resolve().is_relative_to(self.root) or not target.resolve().is_relative_to(self.root):
                raise ValueError("归档迁移路径超出 chats 目录")
            target.parent.mkdir(parents=True, exist_ok=True)
            if target.exists():
                if path.read_bytes() == target.read_bytes():
                    path.unlink()
                    duplicates += 1
                    continue
                digest = hashlib.sha256(path.read_bytes()).hexdigest()[:12]
                target = target.with_name(f"{target.stem}_版本{digest}{target.suffix}")
                if target.exists():
                    if path.read_bytes() != target.read_bytes():
                        raise ValueError(f"归档版本文件冲突 {target}")
                    path.unlink()
                    duplicates += 1
                    continue
            path.replace(target)
            moved += 1
        self.remove_legacy_indexes()
        print(f"项目归档迁移完成，移动 {moved} 个文件，合并 {duplicates} 个完全相同文件", flush=True)

    def remove_legacy_indexes(self):
        import tempfile
        import zipfile
        roots = [self.root / name for name in LEGACY_DIRS if (self.root / name).is_dir()]
        indexes = [path for root in roots for path in root.rglob("*.md") if path.name in INDEX_NAMES]
        if indexes:
            with tempfile.NamedTemporaryFile(prefix="researchos-old-chat-indexes-", suffix=".zip", delete=False) as stream:
                backup = Path(stream.name)
            with zipfile.ZipFile(backup, "w", compression=zipfile.ZIP_DEFLATED) as bundle:
                for path in indexes:
                    bundle.write(path, str(path.relative_to(self.root)))
            for path in indexes:
                path.unlink()
            print(f"旧目录索引备份到 {backup}", flush=True)
        for root in roots:
            for directory in sorted([root, *root.rglob("*")], key=lambda path: len(path.parts), reverse=True):
                if not directory.resolve().is_relative_to(self.root):
                    raise ValueError("旧索引目录超出 chats 目录")
                if directory.is_dir() and not any(directory.iterdir()):
                    directory.rmdir()

    def build_indexes(self):
        projects = []
        for folder in sorted(self.root.iterdir()):
            if not folder.is_dir() or folder.name.startswith("."):
                continue
            records = []
            counts = {}
            for path in sorted(folder.glob("*.md"), reverse=True):
                if path.name in INDEX_NAMES:
                    continue
                content = path.read_text(encoding="utf-8-sig", errors="replace")
                title = (content.splitlines() or [path.stem])[0].lstrip("# ").replace("|", "\\|")
                platform = self.platform(content, path.name)
                counts[platform] = counts.get(platform, 0) + 1
                records.append(f"| {platform} | [{title}]({quote(path.name)}) |")
            if not records:
                continue
            lines = [f"# {folder.name} 对话记录", "", f"共 {len(records)} 份记录。", "", "| 平台 | 对话 |", "|---|---|", *records, ""]
            (folder / "_索引.md").write_text("\n".join(lines), encoding="utf-8-sig")
            projects.append((folder.name, len(records), counts))
        lines = ["# 全平台 AI 对话项目索引", "", "每个项目目录汇总各平台的对话，文件名保留平台标识。", "", "| 项目 | 记录数 | 平台 |", "|---|---:|---|"]
        for project, count, counts in projects:
            platforms = "、".join(f"{platform} {number}" for platform, number in sorted(counts.items()))
            lines.append(f"| [{project}]({quote(project)}/_索引.md) | {count} | {platforms} |")
        lines += ["", "网页版数据接入情况见 [运行状态](AI_ARCHIVE_INDEX.md)。", ""]
        (self.root / "README.md").write_text("\n".join(lines), encoding="utf-8-sig")
        return projects

import hashlib
import json
import re
from pathlib import Path
import zipfile


WEB_PLATFORMS = ("ChatGPT", "Gemini", "Doubao", "Claude", "Kimi", "Qwen")


def chatgpt_messages(conversation):
    mapping = conversation.get("mapping", {})
    current = conversation.get("current_node")
    if not current:
        parents = {node.get("parent") for node in mapping.values()}
        leaves = [key for key in mapping if key not in parents]
        current = max(leaves, key=lambda key: (mapping[key].get("message") or {}).get("create_time") or 0, default=None)
    seen, messages = set(), []
    while current in mapping and current not in seen:
        seen.add(current)
        node = mapping[current]
        message = node.get("message") or {}
        role = message.get("author", {}).get("role")
        parts = (message.get("content") or {}).get("parts", [])
        body = "\n".join(part for part in parts if isinstance(part, str)).strip()
        if role in {"user", "assistant"} and body:
            messages.append({"role": role, "content": body, "time": message.get("create_time")})
        current = node.get("parent")
    return messages[::-1]


def conversations(document):
    if isinstance(document, list):
        return document
    if isinstance(document, dict):
        return document.get("conversations", [document])
    return []


def export_web_archives(archive, imports, md_header, local_time, clean_title, filename, text):
    statuses = {}
    for platform in WEB_PLATFORMS:
        folder = Path(imports) / platform
        imported, errors = 0, []
        sources = sorted(path for path in folder.rglob("*") if path.suffix.lower() in {".json", ".zip", ".md"}) if folder.is_dir() else []
        for path in sources:
            documents = []
            try:
                if path.suffix.lower() == ".zip":
                    with zipfile.ZipFile(path) as bundle:
                        for member in bundle.infolist():
                            if member.filename.endswith(".json") and not member.is_dir():
                                documents.append((member.filename, bundle.read(member)))
                else:
                    documents.append((path.name, path.read_bytes()))
                for source, raw in documents:
                    if source.lower().endswith(".md"):
                        content = raw.decode("utf-8-sig")
                        title = clean_title(Path(source).stem, platform)
                        sid = hashlib.sha256(f"{platform}/{path.relative_to(folder)}".encode()).hexdigest()[:24]
                        header = md_header(platform, title, sid, "未知时间", {"原始文件": path.name})
                        archive.save(platform, sid, f"{platform}_import_{filename(title)}_{sid[:8]}.md", "\n".join(header) + text(content))
                        imported += 1
                        continue
                    document = json.loads(raw.decode("utf-8-sig"))
                    found = False
                    for conversation in conversations(document):
                        if not isinstance(conversation, dict):
                            continue
                        messages = chatgpt_messages(conversation) if platform == "ChatGPT" and conversation.get("mapping") else conversation.get("messages", [])
                        if not isinstance(messages, list):
                            continue
                        dialogue = []
                        for message in messages:
                            if not isinstance(message, dict):
                                continue
                            role = message.get("role")
                            body = message.get("content", message.get("text", ""))
                            if isinstance(body, list):
                                body = "\n".join(part.get("text", "") for part in body if isinstance(part, dict))
                            if role in {"user", "assistant", "model"} and isinstance(body, str) and body.strip():
                                dialogue.append((role, body, message.get("time")))
                        if not dialogue:
                            continue
                        found = True
                        title = clean_title(conversation.get("title"), Path(source).stem)
                        identity = conversation.get("id") or conversation.get("conversation_id") or conversation.get("url") or f"{path.relative_to(folder)}/{source}/{title}"
                        sid = re.sub(r"[^a-zA-Z0-9_-]", "", str(identity))
                        if sid != str(identity) or not sid:
                            sid = hashlib.sha256(str(identity).encode()).hexdigest()[:24]
                        created, stamp = local_time(conversation.get("create_time") or conversation.get("created_at"))
                        header = md_header(platform, title, sid, created, {"来源链接": conversation.get("url"), "采集范围": conversation.get("coverage", "导入文件内容"), "消息数": len(dialogue)})
                        old_path = archive.existing_by_id.get((platform, sid))
                        if old_path and conversation.get("coverage") == "当前网页已加载的消息":
                            previous = old_path.read_text(encoding="utf-8-sig")
                            count = re.search(r"\*\*消息数\*\*[:：]\s*`?(\d+)", previous)
                            if count and int(count.group(1)) > len(dialogue):
                                errors.append(f"{path.name} 已有更完整的归档，跳过较短网页采集")
                                continue
                        lines = list(header)
                        for role, body, moment in dialogue:
                            when, _ = local_time(moment)
                            label = "用户" if role == "user" else platform
                            lines += [f"## {label} ({when})", "", text(body), "", "---", ""]
                        archive.save(platform, sid, f"{platform}_{stamp:%Y-%m-%d_%H%M%S}_{filename(title)}_{sid[:8]}.md", "\n".join(lines))
                        imported += 1
                    if not found:
                        errors.append(f"{path.name}/{source} 未识别到对话消息")
            except (OSError, ValueError, TypeError, KeyError, zipfile.BadZipFile) as error:
                errors.append(f"{path.name}: {error}")
        status = "已导入文件，本次未读取云端历史" if imported else "待接入网页记录，请导入账号导出文件或网页采集 JSON"
        if errors:
            status += "；" + "；".join(errors)
        statuses[platform] = {"imported": imported, "status": status, "errors": errors}
        print(f"[{platform}] {imported} 个对话，{status}", flush=True)
    return statuses

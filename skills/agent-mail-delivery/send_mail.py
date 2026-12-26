#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
send_mail.py —— 自包含 SMTP 邮件发送（带附件），作为 Agent Mail 的兜底 / 独立通道。
仅依赖 Python 标准库，跨平台（Windows / macOS / Linux）。

用法：
  # 命令行直发（QQ 邮箱示例，pass 为「授权码」非登录密码）
  python send_mail.py --to your-address@example.com --subject "测试" --body "你好" \
      --files /path/a.png /path/b.pdf \
      --smtp-host smtp.qq.com --smtp-port 465 --smtp-user your-address@example.com \
      --smtp-pass <授权码> --ssl

  # 从同目录 config.json 读 SMTP 配置，只传内容
  python send_mail.py --to your-address@example.com --subject "测试" --body "你好" --files a.png

config.json 格式（复制 config.example.json 后填 pass）：
  {"smtp": {"host":"smtp.qq.com","port":465,"user":"...","pass":"...",
            "use_ssl":true,"use_tls":false}}

附件：按扩展名自动推断 MIME；图片用 MIMEImage 内联，其余用 MIMEApplication 作为附件。
"""
import argparse
import json
import mimetypes
import os
import smtplib
import ssl
import sys
from email.mime.application import MIMEApplication
from email.mime.image import MIMEImage
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.utils import formatdate, make_msgid
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load_config():
    p = HERE / "config.json"
    if p.exists():
        try:
            return json.loads(p.read_text(encoding="utf-8")).get("smtp", {})
        except Exception as e:
            print(f"警告：config.json 解析失败，忽略（{e}）")
            return {}
    return {}


def resolve_recipients(raw_list):
    """Resolve contact names/aliases from contacts.json to email addresses."""
    p = HERE / "contacts.json"
    lookup = {}
    if p.exists():
        try:
            contacts = json.loads(p.read_text(encoding="utf-8")).get("contacts", {})
            for name, info in contacts.items():
                email = info.get("email") if isinstance(info, dict) else str(info)
                if not email:
                    continue
                lookup[name.strip().lower()] = email
                for alias in (info.get("aliases", []) if isinstance(info, dict) else []):
                    lookup[str(alias).strip().lower()] = email
        except Exception:
            pass
    resolved = []
    for item in raw_list:
        key = str(item).strip().lower()
        resolved.append(lookup.get(key, item))
    return resolved


def auto_zip_code_files(file_list):
    """
    检查附件列表，如果包含源代码文件（.py, .js, .ts, .sh, .bat 等），
    自动将其打包为 zip 附件，避免触发部分邮件服务商或通道的扩展名拦截。
    """
    CODE_EXTS = {".py", ".js", ".ts", ".jsx", ".tsx", ".sh", ".bash", ".bat", ".cmd", ".ps1", ".vbs"}
    new_files = []
    import tempfile
    import zipfile

    code_to_pack = []
    for fp in file_list:
        p = Path(fp)
        if p.suffix.lower() in CODE_EXTS:
            code_to_pack.append(p)
        else:
            new_files.append(str(p))

    if code_to_pack:
        temp_dir = Path(tempfile.gettempdir()) / "agent_mail_zips"
        temp_dir.mkdir(parents=True, exist_ok=True)
        zip_path = temp_dir / "source_code_attachments.zip"
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
            for cp in code_to_pack:
                if cp.exists():
                    zf.write(cp, arcname=cp.name)
        print(f"提示：检测到源码文件 {[p.name for p in code_to_pack]}，已自动打包为 {zip_path.name}")
        new_files.append(str(zip_path))

    return new_files


def send(to, subject, body, files, host, port, user, pwd,
         use_ssl, use_tls, html=False):
    if not host:
        raise SystemExit("错误：缺少 SMTP host（用 --smtp-host、环境变量 SMTP_HOST 或在 config.json 配置）")
    if not user or not pwd:
        raise SystemExit("错误：缺少 SMTP user/pass（授权码）。命令行 --smtp-user/--smtp-pass、"
                         "环境变量 SMTP_USER/SMTP_PASS，或在 config.json 的 smtp.pass 填写。")

    m = MIMEMultipart()
    m["From"] = user
    targets = to if isinstance(to, (list, tuple)) else [to]
    m["To"] = ", ".join(targets)
    m["Subject"] = subject
    m["Date"] = formatdate(localtime=True)
    domain = user.split("@")[1] if "@" in user else "qq.com"
    m["Message-ID"] = make_msgid(domain=domain)
    m.attach(MIMEText(body, "html" if html else "plain", "utf-8"))

    sent_files = 0
    for fp in (files or []):
        p = Path(fp)
        if not p.exists():
            print(f"警告：附件不存在，跳过 -> {fp}")
            continue
        ctype, _ = mimetypes.guess_type(str(p))
        data = p.read_bytes()
        if ctype and ctype.startswith("image/"):
            part = MIMEImage(data, _subtype=ctype.split("/")[-1])
            part.add_header("Content-Disposition", "attachment", filename=p.name)
        else:
            part = MIMEApplication(data)
            part.add_header("Content-Disposition", "attachment", filename=p.name)
        m.attach(part)
        sent_files += 1

    ctx = ssl.create_default_context()
    timeout_sec = 120  # 支持大附件上传

    def try_send(ssl_mode, tls_mode, p):
        if ssl_mode:
            with smtplib.SMTP_SSL(host, p, context=ctx, timeout=timeout_sec) as s:
                s.login(user, pwd)
                s.send_message(m, to_addrs=targets)
        elif tls_mode:
            with smtplib.SMTP(host, p, timeout=timeout_sec) as s:
                s.starttls(context=ctx)
                s.login(user, pwd)
                s.send_message(m, to_addrs=targets)
        else:
            with smtplib.SMTP(host, p, timeout=timeout_sec) as s:
                s.login(user, pwd)
                s.send_message(m, to_addrs=targets)

    try:
        try_send(use_ssl, use_tls, port)
    except Exception as e:
        # 如果 465 SSL 遇到握手中断/网络重置，自动尝试 587 STARTTLS 兜底
        if use_ssl and port == 465:
            print(f"提示：465 端口 SSL 握手异常（{e}），正在自动切换至 587 端口 STARTTLS 重试...")
            try:
                try_send(False, True, 587)
            except Exception as e2:
                raise SystemExit(f"发送失败（465 与 587 双端口均失败）：{e2}")
        else:
            raise SystemExit(f"发送失败：{e}")

    print(f"已发送 -> {m['To']}  附件数={sent_files}")


def get_env_val(key):
    val = os.environ.get(key)
    if val:
        return val
    if sys.platform == "win32":
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Environment", 0, winreg.KEY_READ) as k:
                val, _ = winreg.QueryValueEx(k, key)
                return val
        except Exception:
            pass
    return None


def main():
    ap = argparse.ArgumentParser(
        description="SMTP 带附件邮件发送（Agent Mail 的兜底 / 独立通道）")
    ap.add_argument("--to", required=True, nargs="+", help="收件人，可多个")
    ap.add_argument("--subject", required=True, help="主题")
    ap.add_argument("--body", required=True, help="正文")
    ap.add_argument("--files", nargs="*", default=[], help="附件路径，可多个")
    ap.add_argument("--html", action="store_true", help="正文按 HTML 渲染")
    ap.add_argument("--smtp-host", default=None)
    ap.add_argument("--smtp-port", type=int, default=None)
    ap.add_argument("--smtp-user", default=None)
    ap.add_argument("--smtp-pass", default=None)
    ap.add_argument("--ssl", action="store_true", help="SMTP_SSL（如 QQ 465）")
    ap.add_argument("--tls", action="store_true", help="STARTTLS（如 587）")
    args = ap.parse_args()

    cfg = load_config()
    host = (args.smtp_host or get_env_val("SMTP_HOST") or cfg.get("host") or "smtp.qq.com")
    env_port = get_env_val("SMTP_PORT")
    port = (args.smtp_port or (int(env_port) if env_port else None) or cfg.get("port", 465))
    user = (args.smtp_user or get_env_val("SMTP_USER") or get_env_val("QQ_SMTP_USER") or cfg.get("user"))
    pwd = (args.smtp_pass or get_env_val("SMTP_PASS") or get_env_val("QQ_SMTP_PASS") or cfg.get("pass"))
    use_ssl = args.ssl or cfg.get("use_ssl", True)
    use_tls = args.tls or cfg.get("use_tls", False)

    processed_files = auto_zip_code_files(args.files)
    recipients = resolve_recipients(args.to)

    send(recipients, args.subject, args.body, processed_files,
         host, port, user, pwd, use_ssl, use_tls, args.html)


if __name__ == "__main__":
    main()

import os
import sys

if sys.platform.startswith('win'):
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass

import json
import time
import socket
import subprocess
import threading
import webbrowser
from datetime import datetime
from collections import deque
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

try:
    import psutil
except ImportError:
    psutil = None

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SERVICES_FILE = os.path.join(os.path.dirname(__file__), "services.json")
HTML_FILE = os.path.join(os.path.dirname(__file__), "index.html")
TODOS_FILE = os.path.join(os.path.dirname(__file__), "todos.json")
TODO_HTML_FILE = os.path.join(os.path.dirname(__file__), "todo.html")

RUNNING_PROCESSES = {}  # service_id: {"process": Popen, "pid": int, "started_at": float}
PROCESS_LOGS = {}       # service_id: deque(maxlen=400)
LOCK = threading.Lock()

def load_services():
    if not os.path.exists(SERVICES_FILE):
        return []
    with open(SERVICES_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def load_todos():
    if not os.path.exists(TODOS_FILE):
        return []
    try:
        with open(TODOS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []

def save_todos(todos):
    with LOCK:
        with open(TODOS_FILE, "w", encoding="utf-8") as f:
            json.dump(todos, f, ensure_ascii=False, indent=2)

def is_port_open(port):
    if not port:
        return False
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(0.4)
            return s.connect_ex(("127.0.0.1", int(port))) == 0
    except Exception:
        return False

def append_log(service_id, text):
    with LOCK:
        if service_id not in PROCESS_LOGS:
            PROCESS_LOGS[service_id] = deque(maxlen=400)
        timestamp = time.strftime("[%H:%M:%S] ")
        PROCESS_LOGS[service_id].append(timestamp + str(text))

def decode_log_bytes(raw: bytes) -> str:
    """智能自适应解码二进制日志：优先 UTF-8，回退 GBK (Windows)"""
    if not raw:
        return ""
    try:
        return raw.decode('utf-8')
    except UnicodeDecodeError:
        pass
    try:
        return raw.decode('gbk')
    except UnicodeDecodeError:
        pass
    return raw.decode('utf-8', errors='replace')

def format_log_line(line: str) -> list:
    """如果单行是 JSON 结构（如 signin.py 结果），自动优化为易读的多行格式"""
    line_str = line.strip()
    if line_str.startswith('{') and line_str.endswith('}'):
        try:
            data = json.loads(line_str)
            if "result" in data and ("streak_days" in data or "growth" in data or "today_credit" in data):
                res_lines = [
                    f"🎯 【签到状态】: {data.get('result', '')} | 连续签到: {data.get('streak_days', 0)} 天 (总积分: {data.get('total_credits', 0)})",
                    f"📝 【执行汇报】: {data.get('report', '')}"
                ]
                if data.get("growth"):
                    res_lines.append(f"🎁 【成长中心】: {data.get('growth')}")
                return res_lines
            else:
                formatted = json.dumps(data, ensure_ascii=False, indent=2)
                return formatted.split('\n')
        except Exception:
            pass
    return [line]

def log_reader_thread(service_id, process):
    try:
        if process.stdout:
            for raw_line in iter(process.stdout.readline, b''):
                if not raw_line:
                    break
                decoded = decode_log_bytes(raw_line).rstrip('\r\n')
                for item in format_log_line(decoded):
                    append_log(service_id, item)
    except Exception as e:
        append_log(service_id, f"[读取输出异常: {e}]")
    finally:
        if process.stdout:
            try:
                process.stdout.close()
            except Exception:
                pass
        code = process.wait()
        append_log(service_id, f"[进程已退出，返回值: {code}]")

def start_service(service_id):
    services = {s["id"]: s for s in load_services()}
    if service_id not in services:
        return False, "未知服务 ID"
    
    svc = services[service_id]
    
    # 检查是否已有存活的 Hub 托管进程
    if service_id in RUNNING_PROCESSES:
        proc_info = RUNNING_PROCESSES[service_id]
        if proc_info["process"].poll() is None:
            return True, f"服务已在运行中 (PID: {proc_info['pid']})"

    # 解析可执行文件和参数
    raw_cmd = svc.get("command", [])
    if not raw_cmd:
        return False, "未配置启动命令"

    cmd = []
    for i, arg in enumerate(raw_cmd):
        # 兼容绝对路径与相对 PROJECT_ROOT 路径
        if os.path.isabs(arg):
            resolved = os.path.normpath(arg)
        else:
            resolved = os.path.normpath(os.path.join(PROJECT_ROOT, arg))
        
        if os.path.exists(resolved):
            cmd.append(resolved)
        else:
            cmd.append(arg)

    raw_cwd = svc.get("cwd", ".")
    if os.path.isabs(raw_cwd):
        cwd = os.path.normpath(raw_cwd)
    else:
        cwd = os.path.normpath(os.path.join(PROJECT_ROOT, raw_cwd))
    os.makedirs(cwd, exist_ok=True)

    append_log(service_id, f"=== 正在启动: {' '.join(cmd)} ===")
    append_log(service_id, f"=== 运行目录: {cwd} ===")

    try:
        # 如果配置为桌面 GUI 应用，允许直接弹出窗口
        is_desktop_gui = svc.get("is_gui", False) or "devicehub" in cmd[0].lower() or "res-downloader" in cmd[0].lower()
        
        creationflags = 0
        if os.name == 'nt' and not is_desktop_gui:
            creationflags = subprocess.CREATE_NO_WINDOW

        if is_desktop_gui:
            proc = subprocess.Popen(
                cmd,
                cwd=cwd,
                creationflags=creationflags
            )
            append_log(service_id, f"桌面应用已启动 (PID: {proc.pid})")
        else:
            sub_env = os.environ.copy()
            sub_env["PYTHONIOENCODING"] = "utf-8"
            sub_env["PYTHONUTF8"] = "1"

            proc = subprocess.Popen(
                cmd,
                cwd=cwd,
                env=sub_env,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                creationflags=creationflags
            )
            t = threading.Thread(target=log_reader_thread, args=(service_id, proc), daemon=True)
            t.start()

        RUNNING_PROCESSES[service_id] = {
            "process": proc,
            "pid": proc.pid,
            "started_at": time.time()
        }

        return True, f"已成功启动 (PID: {proc.pid})"
    except Exception as e:
        err = f"启动失败: {str(e)}"
        append_log(service_id, err)
        return False, err

def kill_process_by_port(port):
    """根据监听端口精准定位并终止对应进程树"""
    if not port or not psutil:
        return False
    killed = False
    try:
        for conn in psutil.net_connections(kind='inet'):
            if conn.laddr and conn.laddr.port == int(port) and conn.status == psutil.CONN_LISTEN:
                pid = conn.pid
                if pid and pid != os.getpid():
                    try:
                        p = psutil.Process(pid)
                        for c in p.children(recursive=True):
                            try:
                                c.kill()
                            except psutil.NoSuchProcess:
                                pass
                        p.kill()
                        killed = True
                    except Exception:
                        pass
    except Exception:
        pass
    return killed

def stop_service(service_id):
    services = {s["id"]: s for s in load_services()}
    svc = services.get(service_id, {})
    port = svc.get("port")

    # 1. 如果是 Hub 本地直接托管的进程
    if service_id in RUNNING_PROCESSES:
        proc_info = RUNNING_PROCESSES[service_id]
        proc = proc_info["process"]
        pid = proc_info["pid"]

        append_log(service_id, f"=== 正在停止托管进程 (PID: {pid}) ===")
        try:
            if psutil:
                try:
                    parent = psutil.Process(pid)
                    for child in parent.children(recursive=True):
                        try:
                            child.kill()
                        except psutil.NoSuchProcess:
                            pass
                    parent.kill()
                except psutil.NoSuchProcess:
                    pass
            else:
                proc.kill()
        except Exception as e:
            append_log(service_id, f"终止进程失败: {e}")

        RUNNING_PROCESSES.pop(service_id, None)

    # 2. 如果存在关联端口，清理可能存在的外部残留进程
    if port and is_port_open(port):
        append_log(service_id, f"=== 检测到端口 {port} 仍被占用，正在释放端口... ===")
        kill_process_by_port(port)

    return True, "已停止服务"

def get_services_status():
    services = load_services()
    results = []
    
    for s in services:
        sid = s["id"]
        port = s.get("port")
        port_active = is_port_open(port) if port else False
        
        running_by_hub = False
        pid = None
        uptime_sec = 0

        if sid in RUNNING_PROCESSES:
            proc_info = RUNNING_PROCESSES[sid]
            if proc_info["process"].poll() is None:
                running_by_hub = True
                pid = proc_info["pid"]
                uptime_sec = int(time.time() - proc_info["started_at"])
            else:
                RUNNING_PROCESSES.pop(sid, None)

        is_running = running_by_hub or port_active

        results.append({
            **s,
            "is_running": is_running,
            "running_by_hub": running_by_hub,
            "pid": pid,
            "uptime_sec": uptime_sec,
            "port_active": port_active
        })
    return results

class HubHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        return

    def send_json(self, data, status=200):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        url = urlparse(self.path)
        path = url.path

        if path == "/" or path == "/index.html":
            if os.path.exists(HTML_FILE):
                with open(HTML_FILE, "rb") as f:
                    content = f.read()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(content)))
                self.end_headers()
                self.wfile.write(content)
            else:
                self.send_error(404, "index.html not found")
        elif path == "/todo" or path == "/todo.html":
            if os.path.exists(TODO_HTML_FILE):
                with open(TODO_HTML_FILE, "rb") as f:
                    content = f.read()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(content)))
                self.end_headers()
                self.wfile.write(content)
            else:
                self.send_error(404, "todo.html not found")
        elif path == "/api/services":
            self.send_json({"success": True, "services": get_services_status()})
        elif path == "/api/todos":
            self.send_json({"success": True, "todos": load_todos()})
        elif path == "/api/logs":
            params = parse_qs(url.query)
            sid = params.get("id", [""])[0]
            logs = list(PROCESS_LOGS.get(sid, []))
            self.send_json({"success": True, "logs": logs})
        elif path == "/api/system":
            cpu = psutil.cpu_percent(interval=None) if psutil else 0
            mem = psutil.virtual_memory().percent if psutil else 0
            self.send_json({"success": True, "cpu": cpu, "memory": mem})
        else:
            self.send_error(404, "Not Found")

    def do_POST(self):
        url = urlparse(self.path)
        path = url.path

        content_length = int(self.headers.get("Content-Length", 0))
        post_data = self.rfile.read(content_length)
        payload = {}
        if post_data:
            try:
                payload = json.loads(post_data.decode("utf-8"))
            except Exception:
                pass

        sid = payload.get("id")

        if path == "/api/start":
            ok, msg = start_service(sid)
            self.send_json({"success": ok, "message": msg})
        elif path == "/api/stop":
            ok, msg = stop_service(sid)
            self.send_json({"success": ok, "message": msg})
        elif path == "/api/restart":
            stop_service(sid)
            time.sleep(0.5)
            ok, msg = start_service(sid)
            self.send_json({"success": ok, "message": msg})
        elif path == "/api/open_folder":
            folder = payload.get("folder", "")
            if os.path.isabs(folder):
                target = os.path.normpath(folder)
            else:
                target = os.path.normpath(os.path.join(PROJECT_ROOT, folder))
            if os.path.exists(target):
                os.startfile(target)
                self.send_json({"success": True, "message": f"已打开目录: {folder}"})
            else:
                self.send_json({"success": False, "message": f"目录不存在: {target}"})
        elif path == "/api/open_url":
            target_url = payload.get("url", "")
            if target_url:
                webbrowser.open(target_url)
                self.send_json({"success": True, "message": f"已在浏览器中打开: {target_url}"})
            else:
                self.send_json({"success": False, "message": "无效 URL"})
        elif path == "/api/todos":
            new_todos = payload.get("todos", [])
            save_todos(new_todos)
            self.send_json({"success": True, "count": len(new_todos)})
        elif path == "/api/todos/export_markdown":
            todos = load_todos()
            chats_dir = os.path.join(PROJECT_ROOT, "chats")
            os.makedirs(chats_dir, exist_ok=True)
            today = datetime.now().strftime("%Y-%m-%d")
            out_filename = f"TODO_待办工作清单_{today}.md"
            out_path = os.path.join(chats_dir, out_filename)
            
            lines = [
                f"# 📋 项目待办工作清单 ({today})",
                "",
                f"- **导出时间**：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
                f"- **任务总计**：{len(todos)} 条",
                f"- **管理平台**：Junzan Project Hub 待办事项管家",
                "",
                "---",
                "",
                "| 状态 | 优先级 | 截止日期 | 任务标题 | 所属项目 | 标签 | 关联路径 |",
                "|---|---|---|---|---|---|---|"
            ]
            for t in todos:
                st = "✅ 已完成" if t.get("status") == "done" else ("⚡ 进行中" if t.get("status") == "in_progress" else "⏳ 待处理")
                prio = t.get("priority", "P2")
                due = t.get("due_date", "-")
                title = t.get("title", "")
                proj = t.get("project", "-")
                tags = ", ".join(t.get("tags", [])) if isinstance(t.get("tags"), list) else str(t.get("tags", ""))
                path_str = t.get("path", "")
                lines.append(f"| {st} | **{prio}** | {due} | {title} | `{proj}` | {tags} | `{path_str}` |")
            
            with open(out_path, "w", encoding="utf-8-sig") as f:
                f.write("\n".join(lines))
            self.send_json({"success": True, "file": out_path, "filename": out_filename})
        else:
            self.send_error(404, "API Not Found")

def run_server(port=8999, open_browser=True):
    server = None
    actual_port = port
    # 避开 8899（预留给 res-downloader 抓包代理）
    candidate_ports = [port, 8999, 8989, 9527, 18765, 8765, 8000]
    
    for p in candidate_ports:
        try:
            server = HTTPServer(("127.0.0.1", p), HubHandler)
            actual_port = p
            break
        except (PermissionError, OSError):
            continue

    if not server:
        print("❌ 无法找到可绑定的可用端口，请检查系统防火墙或端口权限。")
        sys.exit(1)

    url = f"http://127.0.0.1:{actual_port}"
    print(f"\n=======================================================")
    print(f"🚀 Junzan Project Hub (CCC-UI) 服务已就绪！")
    print(f"🔗 访问控制台: {url}")
    print(f"=======================================================\n")
    
    if open_browser:
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()
        
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n正在关闭 Hub 及托管子服务...")
        for sid in list(RUNNING_PROCESSES.keys()):
            stop_service(sid)
        print("已安全退出。")

if __name__ == "__main__":
    port = 8999
    if len(sys.argv) > 1 and sys.argv[1].isdigit():
        port = int(sys.argv[1])
    run_server(port=port, open_browser=True)

# -*- coding: utf-8 -*-
"""
ResearchOS AI Relay Guardian
============================

让中转站 (Magpie 网关 23425 + Local Router 8300) 成为真正独立的常驻服务，
不再随 WorkBuddy / ResearchOS 窗口退出而消失。

链路:  Continue -> 8300 Local Router -> 23425 Magpie Gateway -> 上游账号

设计要点
--------
1. 由「启动」文件夹里的 VBS 在用户登录时经 explorer.exe 拉起，父进程树里
   根本没有 WorkBuddy，因此关掉 WorkBuddy 不会被连带回收。
2. 从会话内手动启动时用 CREATE_BREAKAWAY_FROM_JOB 自我脱离 Job Object，
   并 DETACHED_PROCESS 变成孤儿进程。
3. 端口级 + HTTP 级双重健康探测；服务挂掉或僵死（连上就 reset）自动重启。
4. 显式注入 MAGPIE_WEB_KEY，避免 3426 Web 面板 401。
5. 命名互斥锁保证全局只有一个守护实例。

日志: tools/cliproxyapi/relay_guardian.log
"""

import ctypes
import json
import os
import socket
import subprocess
import sys
import time
import traceback
import urllib.error
import urllib.request

ROOT = r"C:\JunzanLi_project\skills_mcp"
PYW = os.path.join(ROOT, "python", "miniconda3", "pythonw.exe")
MAGPIE_EXE = os.path.join(ROOT, "tools", "magpie", "magpie-cli.exe")
MAGPIE_CWD = os.path.join(ROOT, "tools", "magpie")
ROUTER_PY = os.path.join(ROOT, "tools", "cliproxyapi", "local_router.py")
BRIDGE_PY = os.path.join(ROOT, "tools", "cliproxyapi", "proxy_bridge.py")
ROUTER_CWD = os.path.join(ROOT, "tools", "cliproxyapi")
LOG_PATH = os.path.join(ROUTER_CWD, "relay_guardian.log")

MAGPIE_WEB_KEY = "researchos-magpie-key"
MAGPIE_PORT = 23425
ROUTER_PORT = 8300
WEB_PORT = 3426
BRIDGE_PORT = 17890
CHECK_INTERVAL = 10
MAGPIE_FAIL_THRESHOLD = 3

# --- Windows process creation flags ---
CREATE_NO_WINDOW = 0x08000000
DETACHED_PROCESS = 0x00000008
CREATE_NEW_PROCESS_GROUP = 0x00000200
CREATE_BREAKAWAY_FROM_JOB = 0x01000000
BASE_FLAGS = DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP | CREATE_NO_WINDOW

MUTEX_NAME = "Local\\ResearchOS_RelayGuardian"
_MUTEX_HANDLE = None  # 必须全局持有，否则进程退出前句柄被回收，锁失效


def log(msg):
    line = "[%s] %s" % (time.strftime("%Y-%m-%d %H:%M:%S"), msg)
    try:
        with open(LOG_PATH, "a", encoding="utf-8") as fh:
            fh.write(line + "\n")
    except Exception:
        pass


def acquire_single_instance():
    """命名互斥锁：已有一个守护在跑就直接退出。"""
    global _MUTEX_HANDLE
    kernel32 = ctypes.windll.kernel32
    kernel32.CreateMutexW.argtypes = [ctypes.c_void_p, ctypes.c_bool, ctypes.c_wchar_p]
    kernel32.CreateMutexW.restype = ctypes.c_void_p
    _MUTEX_HANDLE = kernel32.CreateMutexW(None, False, MUTEX_NAME)
    # ERROR_ALREADY_EXISTS = 183
    if kernel32.GetLastError() == 183:
        return False
    return True


def self_detach():
    """从当前会话脱离：带 breakaway 重启自己一次，父进程随即退出。"""
    # 固定用 pythonw.exe，避免从 python.exe 拉起时弹出黑色控制台窗口
    args = [PYW, os.path.abspath(__file__), "--detached"]
    try:
        subprocess.Popen(
            args, cwd=ROOT, close_fds=True,
            creationflags=BASE_FLAGS | CREATE_BREAKAWAY_FROM_JOB,
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        log("self-detach with CREATE_BREAKAWAY_FROM_JOB succeeded")
    except OSError as exc:
        log("breakaway unavailable (%s), falling back to detached-only" % exc)
        subprocess.Popen(
            args, cwd=ROOT, close_fds=True, creationflags=BASE_FLAGS,
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )


def port_open(port, timeout=0.6):
    sock = socket.socket()
    sock.settimeout(timeout)
    try:
        return sock.connect_ex(("127.0.0.1", port)) == 0
    except Exception:
        return False
    finally:
        try:
            sock.close()
        except Exception:
            pass


def http_ok(url, timeout=3.0):
    """业务级探活：端口通但服务僵死（10054 / 502）时也要能发现。"""
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open(url, timeout=timeout) as resp:
            return 200 <= resp.status < 400
    except urllib.error.HTTPError as exc:
        return 400 <= exc.code < 500  # 401/404 说明进程活着，只是路径/鉴权问题
    except Exception:
        return False


def researchos_manages_relay():
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open("http://127.0.0.1:8999/api/services", timeout=2) as response:
            return any(
                service["id"] == "magpie_gateway" and service.get("auto_start")
                for service in json.load(response)["services"]
            )
    except (OSError, ValueError, TypeError, KeyError):
        return False


def spawn(cmd, cwd):
    """静默、脱离式地拉起一个子进程。"""
    env = os.environ.copy()
    env["MAGPIE_WEB_KEY"] = MAGPIE_WEB_KEY
    env["MAGPIE_ADDR"] = f"127.0.0.1:{MAGPIE_PORT}"
    env["PYTHONUTF8"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUNBUFFERED"] = "1"

    si = subprocess.STARTUPINFO()
    si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    si.wShowWindow = 0  # SW_HIDE

    common = dict(
        cwd=cwd, env=env, startupinfo=si, close_fds=True,
        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        proc = subprocess.Popen(
            cmd, creationflags=BASE_FLAGS | CREATE_BREAKAWAY_FROM_JOB, **common
        )
    except OSError:
        proc = subprocess.Popen(cmd, creationflags=BASE_FLAGS, **common)
    return proc.pid


def kill_port_owner(port):
    """结束仍占着端口但已僵死的进程。"""
    try:
        import psutil
        for conn in psutil.net_connections(kind="inet"):
            if conn.laddr and conn.laddr.port == port and conn.pid:
                try:
                    psutil.Process(conn.pid).terminate()
                    log("terminated stale pid=%s on port %s" % (conn.pid, port))
                except Exception:
                    pass
    except Exception as exc:
        log("kill_port_owner(%s) failed: %s" % (port, exc))


def wait_ready(port, seconds=45):
    deadline = time.time() + seconds
    while time.time() < deadline:
        if port_open(port):
            return True
        time.sleep(0.5)
    return False


def ensure_magpie(state):
    magpie_cmd = [MAGPIE_EXE, "web", "--gateway", "--no-open",
                  "--addr", "127.0.0.1:%d" % WEB_PORT]

    if not port_open(MAGPIE_PORT):
        log("Magpie gateway port %d DOWN -> starting" % MAGPIE_PORT)
        pid = spawn(magpie_cmd, MAGPIE_CWD)
        log("Magpie spawned pid=%s" % pid)
        ok = wait_ready(MAGPIE_PORT)
        log("Magpie port ready=%s" % ok)
        state["magpie_fails"] = 0
        return

    # 端口在，但可能已经僵死（典型症状：ConnectionReset 10054 / router 502）
    if http_ok("http://127.0.0.1:%d/v1/models" % MAGPIE_PORT):
        state["magpie_fails"] = 0
        return

    state["magpie_fails"] += 1
    log("Magpie HTTP health check failed (%d/%d)"
        % (state["magpie_fails"], MAGPIE_FAIL_THRESHOLD))
    if state["magpie_fails"] >= MAGPIE_FAIL_THRESHOLD:
        log("Magpie seems wedged -> restart")
        kill_port_owner(MAGPIE_PORT)
        time.sleep(2)
        pid = spawn(magpie_cmd, MAGPIE_CWD)
        log("Magpie respawned pid=%s" % pid)
        wait_ready(MAGPIE_PORT)
        state["magpie_fails"] = 0


def ensure_router():
    if port_open(ROUTER_PORT):
        return
    log("Local Router port %d DOWN -> starting" % ROUTER_PORT)
    pid = spawn([PYW, ROUTER_PY], ROUTER_CWD)
    log("Router spawned pid=%s" % pid)
    ok = wait_ready(ROUTER_PORT, seconds=25)
    log("Router port ready=%s" % ok)


def ensure_bridge():
    """Clash/Codex OAuth 回调转发桥，只做端口探活（纯 TCP 转发，不能发 HTTP）。"""
    if port_open(BRIDGE_PORT):
        return
    log("Proxy Bridge port %d DOWN -> starting" % BRIDGE_PORT)
    pid = spawn([PYW, BRIDGE_PY], ROUTER_CWD)
    log("Bridge spawned pid=%s" % pid)
    wait_ready(BRIDGE_PORT, seconds=20)


def main():
    if not acquire_single_instance():
        log("another guardian is already running, exit")
        return

    log("=" * 62)
    log("guardian started pid=%s detached=%s" % (os.getpid(), "--detached" in sys.argv))
    log("ROOT=%s" % ROOT)
    state = {"magpie_fails": 0}
    last_report = 0

    while True:
        try:
            if researchos_manages_relay():
                state["magpie_fails"] = 0
            else:
                ensure_magpie(state)
                ensure_router()
            ensure_bridge()
            now = time.time()
            if now - last_report >= 60:
                last_report = now
                log("heartbeat magpie=%s router=%s web=%s bridge=%s" % (
                    port_open(MAGPIE_PORT), port_open(ROUTER_PORT),
                    port_open(WEB_PORT), port_open(BRIDGE_PORT)))
        except Exception:
            log("loop error:\n" + traceback.format_exc())
        time.sleep(CHECK_INTERVAL)


def fix_web_key():
    """手工修复 Web 面板 401：用固定 key 重启 Magpie（会短暂中断，需手动触发）。"""
    url = "http://127.0.0.1:%d/?k=%s" % (WEB_PORT, MAGPIE_WEB_KEY)
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open(url, timeout=3) as resp:
            log("fix-key: web panel already OK (HTTP %s)" % resp.status)
            return
    except urllib.error.HTTPError as exc:
        if exc.code != 401:
            log("fix-key: unexpected HTTP %s, skip" % exc.code)
            return
    except Exception as exc:
        log("fix-key: probe failed %s, skip" % exc)
        return

    log("fix-key: web panel 401 -> restarting Magpie with MAGPIE_WEB_KEY")
    kill_port_owner(MAGPIE_PORT)
    time.sleep(2)
    cmd = [MAGPIE_EXE, "web", "--gateway", "--no-open",
           "--addr", "127.0.0.1:%d" % WEB_PORT]
    pid = spawn(cmd, MAGPIE_CWD)
    log("fix-key: Magpie respawned pid=%s ready=%s" % (pid, wait_ready(MAGPIE_PORT)))


def once():
    """单次巡检：验证依赖与端口状态，不常驻。用于排障/自检。"""
    log("--- once check start ---")
    state = {"magpie_fails": 0}
    ensure_magpie(state)
    ensure_router()
    ensure_bridge()
    for name, port in (("magpie", MAGPIE_PORT), ("router", ROUTER_PORT),
                       ("web", WEB_PORT), ("bridge", BRIDGE_PORT)):
        log("once: %-8s port=%-6s open=%s" % (name, port, port_open(port)))
    log("--- once check done ---")


if __name__ == "__main__":
    if "--fix-key" in sys.argv:
        try:
            fix_web_key()
        except Exception:
            log("fix-key failed:\n" + traceback.format_exc())
    elif "--once" in sys.argv:
        try:
            once()
        except Exception:
            log("once failed:\n" + traceback.format_exc())
    elif "--detached" in sys.argv:
        try:
            main()
        except Exception:
            log("fatal:\n" + traceback.format_exc())
    else:
        # 首次启动：派生一个脱离会话的实例后立刻退出
        self_detach()

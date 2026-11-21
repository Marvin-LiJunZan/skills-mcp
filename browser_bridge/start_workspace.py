# -*- coding: utf-8 -*-
"""Starts or reuses the local service without holding the launcher console open."""
from pathlib import Path
import subprocess
import sys
import time
import webbrowser
from urllib.request import urlopen

BASE = Path(__file__).resolve().parent
URL = "http://127.0.0.1:8790"

def running():
    try:
        with urlopen(URL + "/api/pair", timeout=2) as r:
            return r.status == 200
    except Exception: return False

def main():
    if not running():
        with (BASE / "server.log").open("a", encoding="utf-8") as log:
            subprocess.Popen(
                [sys.executable, "-X", "utf8", str(BASE/"bridge_agent.py")],
                cwd=str(BASE), stdin=subprocess.DEVNULL,
                stdout=log, stderr=subprocess.STDOUT,
                close_fds=True, creationflags=0x00000008 | 0x00000200)
        for _ in range(30):
            if running(): break
            time.sleep(.2)
    if not running():
        print("Local AI Workspace 未能启动，请查看 server.log")
        return 1
    print("Local AI Workspace 运行中：",URL)
    webbrowser.open(URL)
    return 0
if __name__=="__main__":
    raise SystemExit(main())

"""res-downloader 3.1.3 desktop API and standalone transfer core.

Never start a capture, install a CA, change user settings, attach to WeChat,
or pass a chat URL / authorization header to an external downloader.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

import requests


ENGINE = Path(__file__).resolve().parent / 'res_engine' / 'weixin-res-engine.exe'
SHA256 = 'a981f25e8babea57d5e2943277a219338d4fbfbfdfe9b73a226b523a43848407'
VERSION = 'res-downloader/3.1.3'
CAP = 512 * 1024 * 1024
HIDDEN = getattr(subprocess, 'CREATE_NO_WINDOW', 0)


class TransferError(ValueError):
    pass


def verified_engine():
    try:
        if os.name != 'nt' or not ENGINE.is_file() or ENGINE.is_symlink():
            return False
        with ENGINE.open('rb') as stream:
            return hashlib.file_digest(stream, 'sha256').hexdigest() == SHA256
    except OSError:
        return False


def core(url, target, limit, *, sample=False):
    """Start the bounded file downloader via stdin, without putting URLs in argv."""
    if not verified_engine() or not 0 < limit <= CAP:
        raise TransferError('res-downloader 组件缺失或未通过校验')
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        args = [str(ENGINE)] + (['--self-test'] if sample else [])
        try:
            result = subprocess.run(args, input=json.dumps({'URL':url, 'Limit':limit}).encode(),
                                    cwd=tmp, timeout=245, capture_output=True, creationflags=HIDDEN)
            if result.returncode:
                raise TransferError('res-downloader 未完成传输')
            info = json.loads(result.stdout)
            staged = Path(tmp) / 'media.part'
            size = staged.stat().st_size
            if (info['engine'] != VERSION or not 0 < size <= limit or info['bytes'] != size
                    or not 1 <= info['parts'] <= 4):
                raise TransferError('res-downloader 文件校验失败')
            staged.replace(target)
            return {'downloader':VERSION, 'transport':'core', 'parts':info['parts']}
        except (OSError, subprocess.SubprocessError, KeyError, TypeError, json.JSONDecodeError) as exc:
            raise TransferError('res-downloader 组件未返回可用文件') from exc


def _service_owner(port):
    """Check only the installed downloader's loopback listener."""
    if os.name != 'nt':
        return False
    try:
        import psutil
    except ImportError:
        return False
    for p in psutil.process_iter(['name']):
        if (p.info.get('name') or '').lower() != 'res-downloader.exe':
            continue
        try:
            if any(c.status == psutil.CONN_LISTEN and c.laddr.ip == '127.0.0.1'
                   and c.laddr.port == port for c in p.net_connections(kind='tcp4')):
                return True
        except (psutil.Error, OSError):
            continue
    return False


def _call(port, operation, data=None):
    if operation not in ('app-info','get-config','download'):
        raise TransferError('未支持的操作')
    with requests.Session() as session:
        session.trust_env = False
        with session.post(f'http://127.0.0.1:{port}/api/{operation}',json=data or {},
                          allow_redirects=False,timeout=(0.7,2),stream=True) as response:
            if response.status_code != 200:
                raise TransferError('桌面服务未响应')
            raw = response.raw.read(512 * 1024 + 1, decode_content=True)
            if len(raw) > 512 * 1024:
                raise TransferError('桌面响应过大')
            result = json.loads(raw)
            if not isinstance(result,dict) or result.get('code') != 1:
                raise TransferError('桌面服务未接受请求')
            return result.get('data')


def desktop():
    """No launch. Never trigger the desktop's first-run certificate dialog."""
    try:
        port = int(os.environ.get('WEIXIN_RES_PORT','8899'))
        if not 1024 <= port <= 65535 or not _service_owner(port):
            return None
        info = _call(port,'app-info')
        if (not isinstance(info,dict) or info.get('AppName') != 'res-downloader'
                or info.get('Version') != '3.1.3'):
            return None
        cfg = _call(port,'get-config')
        if not isinstance(cfg,dict) or cfg.get('DownloadProxy') or cfg.get('Host')!='127.0.0.1':
            return None
        folder = Path(cfg['SaveDirectory'])
        if not folder.is_absolute() or folder.drive.startswith('\\\\') or not folder.is_dir():
            return None
        n = int(cfg.get('FilenameLen',0))
        if n and n < 10:
            return None
        return port, folder
    except (OSError, ValueError, TypeError, KeyError, requests.RequestException):
        return None


def status():
    return {'version':'3.1.3', 'core_verified':verified_engine(),
            'desktop_api':bool(desktop())}


def _desktop_file(service, target, stream, size, seconds=130):
    """Offer one exact byte stream on loopback. Only its random local URL reaches the GUI.

    v3 reports queueing, not completion. Match our own random name, then compare
    every byte with the delivered stream. Do not touch other downloads.
    """
    port, folder = service
    prefix = 'wx' + secrets.token_hex(4)
    route = '/' + secrets.token_hex(16) + '/clip.mp4'
    if any(folder.glob(prefix+'*.mp4')):
        raise TransferError('桌面文件名冲突')
    digest = hashlib.sha256()
    started = threading.Lock()
    done = threading.Event()
    failed = threading.Event()
    deadline = time.monotonic() + seconds
    class Clip(BaseHTTPRequestHandler):
        def log_message(self,*args):
            pass
        def setup(self):
            super().setup()
            self.connection.settimeout(10)
        def do_HEAD(self):
            if self.path != route:
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header('Content-Type','video/mp4')
            self.send_header('Content-Length',str(size))
            self.end_headers()
        def do_GET(self):
            if self.path != route or not started.acquire(False):
                self.send_error(404)
                return
            try:
                self.do_HEAD()
                sent = 0
                for block in stream:
                    sent += len(block)
                    if sent > size or time.monotonic() > deadline:
                        return
                    self.wfile.write(block)
                    digest.update(block)
                if sent == size:
                    done.set()
            except (OSError, requests.RequestException):
                return
            finally:
                if not done.is_set():
                    failed.set()
    with ThreadingHTTPServer(('127.0.0.1',0),Clip) as server:
        worker = threading.Thread(target=server.serve_forever,args=(0.1,),daemon=True)
        worker.start()
        try:
            _call(port,'download',{'Id':secrets.token_hex(16),'Url':f'http://127.0.0.1:{server.server_port}{route}',
                  'Description':prefix,'Suffix':'.mp4','Classify':'video','ContentType':'video/mp4',
                  'Size':size,'OtherData':{}})
            while time.monotonic() < deadline:
                if not done.wait(0.2):
                    if failed.is_set() or (not started.locked() and time.monotonic() > deadline - seconds + 6):
                        break
                    continue
                for file in folder.glob(prefix+'*.mp4'):
                    if file.is_symlink() or not file.is_file() or file.stat().st_size!=size:
                        continue
                    try:
                        with file.open('rb') as f, target.open('wb') as out:
                            shutil.copyfileobj(f,out,256*1024)
                        with target.open('rb') as f:
                            if hashlib.file_digest(f,'sha256').digest() == digest.digest():
                                return {'downloader':VERSION,'transport':'desktop-api','parts':1}
                    except PermissionError:
                        continue
                time.sleep(0.2)
        finally:
            server.shutdown()
            worker.join(timeout=2)
    raise TransferError('桌面任务未产生可验证文件')


def desktop_download(service, url, path, limit):
    """Fetch only an allowed public media URL. No redirection, tokens or cookies to the GUI."""
    from articles import allowed
    if not allowed(url) or not urlsplit(url).path.lower().endswith('.mp4'):
        raise TransferError('非公开 MP4 直链')
    with requests.Session() as session:
        session.trust_env = False
        with session.get(url,stream=True,allow_redirects=False,timeout=(5,16),
                         headers={'Referer':'https://mp.weixin.qq.com/','Accept-Encoding':'identity'}) as r:
            size = int(r.headers.get('Content-Length','0'))
            if (r.status_code != 200 or not 0 < size <= min(limit,CAP)
                    or r.headers.get('Content-Encoding','identity')!='identity'):
                raise TransferError('桌面模式需要完整的媒体响应')
            return _desktop_file(service,path,r.iter_content(128*1024),size)


def download(url, target, limit, validate):
    from articles import allowed
    if not allowed(url):
        raise TransferError('未许可的媒体地址')
    service = desktop() if validate and urlsplit(url).path.lower().endswith('.mp4') else None
    if service:
        try:
            report = desktop_download(service,url,target,limit)
            report.update(validate(target))
            return report
        except (ValueError,OSError,subprocess.SubprocessError,requests.RequestException):
            target.unlink(missing_ok=True)
    report = core(url,target,limit)
    if validate:
        report.update(validate(target))
    return report

"""Bridge for ltaoo/wx_channels_download v261123 on Windows.

Only fetch_content runs in our short-lived stdio process. An already connected
local server may also answer status/profile queries (no proxy configuration,
cloud service, browser credentials, or generic MCP tool dispatch).
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import threading
from urllib.parse import parse_qs, urlencode, urlsplit

import requests

VERSION = 'wx_channels_download/v261123'
DIGEST = '5e0a943793f44b22dab938b0a0b49a7ce6c20a5a6119389c93f1495dda082d79'
MAX_HTML = 12 * 1024 * 1024
SAMPLE_URL = 'https://mp.weixin.qq.com/s/WeixinSkillsSample'
SHARE = re.compile(r'https://weixin\.qq\.com/sph/[a-zA-Z0-9_-]{1,160}')
FEED = 'https://channels.weixin.qq.com/web/pages/feed'
ID = re.compile(r'[A-Za-z0-9_+=/-]{1,256}')
CONFIG = """proxy:
  enabled: false
  system: false
  tun: false
  skipInstallRootCert: true
log:
  enabled: false
bridge:
  enabled: false
download:
  playDoneAudio: false
  dir: "./output"
  remoteServer:
    enabled: false
"""


class ChannelError(ValueError):
    pass


class Verification(ChannelError):
    pass


def engine():
    return (Path(os.environ['LOCALAPPDATA']) / 'WeixinSkills' /
            'wx_channels_download' / 'v261123' / 'wx_video_download.exe')


def verified(path=None):
    try:
        if os.name != 'nt' or 'LOCALAPPDATA' not in os.environ:
            return False
        path = engine() if path is None else Path(path)
        if path.is_symlink() or not path.is_file() or path.stat().st_size != 14855168:
            return False
        with path.open('rb') as stream:
            return hashlib.file_digest(stream, 'sha256').hexdigest() == DIGEST
    except OSError:
        return False


def _request(process, seq, method, params):
    msg = dict(jsonrpc='2.0', method=method, params=params)
    if seq:
        msg['id'] = seq
    process.stdin.write((json.dumps(msg) + '\n').encode())
    process.stdin.flush()
    if not seq:
        return
    remaining = 48 * 1024 * 1024
    while remaining > 0:
        line = process.stdout.readline(remaining + 1)
        if not line or len(line) > remaining:
            break
        remaining -= len(line)
        try:
            reply = json.loads(line)
        except (ValueError, RecursionError):
            continue
        if (isinstance(reply, dict) and reply.get('id') == seq and
                reply.get('jsonrpc') == '2.0' and isinstance(reply.get('result'), dict)):
            return reply['result']
    raise ChannelError('wx_channels_download 未返回有效响应')


def verification_page(text):
    return bool(re.search(r'secitptpage/(?:template/)?verify\.(?:html|js)|wappoc_appmsgcaptcha|'
                          r'<title[^>]*>\s*(?:安全验证|环境异常|微信安全验证)\s*</title>', text, re.I))


def _fetch(url, work, fixture=None):
    config = work / 'config.yaml'
    config.write_text(CONFIG, encoding='utf-8')
    cached = work / 'cache' / 'wxmp' / 'html' / (hashlib.sha256(url.encode()).hexdigest() + '.html')
    if fixture is not None:
        if url != SAMPLE_URL:
            raise ChannelError('测试地址无效')
        cached.parent.mkdir(parents=True)
        cached.write_text(fixture, encoding='utf-8')
    # Work directories are never shared. Do not pass account tokens from this environment.
    env = {k:v for k,v in os.environ.items() if k.upper() in
           {'SYSTEMROOT','WINDIR','TEMP','TMP','USERPROFILE','LOCALAPPDATA','APPDATA',
            'HOMEDRIVE','HOMEPATH','PROGRAMDATA','SYSTEMDRIVE','COMSPEC'}}
    args = [engine(), 'mcp', '--standalone', '--config', config, '--workdir', work]
    with subprocess.Popen(args, cwd=work, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL, creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0)) as p:
        watchdog = threading.Timer(42, p.kill)
        watchdog.daemon = True
        watchdog.start()
        try:
            hello = _request(p, 1, 'initialize', dict(protocolVersion='2025-06-18', capabilities={},
                             clientInfo=dict(name='weixinskills',version='1.0')))
            if hello.get('serverInfo') != {'name':'dm','version':'261123'}:
                raise ChannelError('wx_channels_download 版本不匹配')
            _request(p, None, 'notifications/initialized', {})
            reply = _request(p, 2, 'tools/call', dict(name='fetch_content',
                             arguments=dict(url=url, timeout_seconds=30)))
        finally:
            try:
                p.stdin.close()
                p.wait(timeout=3)
            except (OSError, subprocess.TimeoutExpired):
                p.kill()
                p.wait()
            finally:
                watchdog.cancel()
    raw = ''
    if (cached.is_file() and not cached.is_symlink() and cached.resolve().is_relative_to(work.resolve())
            and 0 < cached.stat().st_size <= MAX_HTML):
        raw = cached.read_text(encoding='utf-8', errors='replace')
    data = reply.get('structuredContent')
    if not isinstance(data,dict):
        data = {}
    if verification_page(raw) or re.search('verification page|captcha|人工验证|安全验证', str(data.get('error','')), re.I):
        raise Verification('微信要求人工验证')
    if reply.get('isError') or data.get('platform') != 'wxmp' or data.get('url') != url:
        # The download preview may fail on a valid page that has no account metadata.
        if raw:
            return {}, raw
        raise ChannelError('公众号解析器没有返回可读页面')
    return data, raw


def fetch(url, *, fixture=None):
    import articles
    if not verified():
        raise ChannelError('wx_channels_download 未安装或未通过校验')
    if not articles.allowed(url, page=True) or articles.links(url) != [url] or len(url) > 4096:
        raise ChannelError('仅接收规范化的公众号文章链接')
    try:
        with tempfile.TemporaryDirectory(prefix='wxmp-') as work:
            return _fetch(url, Path(work).resolve(), fixture)
    except ChannelError:
        raise
    except (ValueError, OSError, subprocess.SubprocessError, RecursionError) as exc:
        raise ChannelError('wx_channels_download 后台读取失败') from exc


def feed_params(oid='', nid='', eid=''):
    if eid and ID.fullmatch(eid):
        return {'eid':eid}
    if oid and nid and ID.fullmatch(oid) and ID.fullmatch(nid):
        return {'oid':oid, 'nid':nid}
    return {}


def feed_link(url):
    if SHARE.fullmatch(url):
        return url
    if not url.startswith(FEED + '?'):
        return ''
    query = parse_qs(urlsplit(url).query, max_num_fields=64)
    args = feed_params(*(query.get(key, [''])[0] for key in ('oid','nid','eid')))
    return FEED + '?' + urlencode(args) if args else ''


def card_params(node):
    def attr(*keys):
        return next((node.get(k).strip() for k in keys if node.get(k)), '')
    for field in ('data-share-url','data-url','href','data-src','src'):
        try:
            link = feed_link(attr(field))
        except ValueError:
            continue
        if link:
            return {'url':link}
    return feed_params(attr('data-finder-feedid','data-finder-feed-id','data-feedid','data-feed-id','data-id'),
                       attr('data-finder-nonceid','data-finder-nonce-id','data-nonceid','data-nonce-id'),
                       attr('data-finder-encodeid','data-eid'))


def _port():
    """Trust only the pinned local Windows release listening on loopback."""
    if os.name != 'nt':
        return None
    try:
        import psutil
        port = int(os.environ.get('WEIXIN_CHANNELS_PORT','2022'))
        if not 1024 <= port <= 65535:
            return None
        for proc in psutil.process_iter(['name']):
            if (proc.info['name'] or '').lower() != 'wx_video_download.exe':
                continue
            try:
                if (any(s.status == psutil.CONN_LISTEN and s.laddr.ip == '127.0.0.1'
                        and s.laddr.port == port for s in proc.net_connections(kind='tcp4'))
                        and verified(proc.exe())):
                    return port
            except (psutil.Error, OSError):
                continue
    except (ValueError, OSError, ImportError):
        pass
    return None


def _get(port, method, params=None):
    if method not in ('status','feed/profile'):
        raise ChannelError('不支持的接口')
    try:
        with requests.Session() as session:
            session.trust_env = False
            with session.get(f'http://127.0.0.1:{port}/api/channels/{method}', params=params,
                             allow_redirects=False, timeout=(1,13 if params else 2), stream=True) as r:
                if r.status_code != 200:
                    raise ChannelError('视频号接口不可用')
                data = json.loads(r.raw.read(4*1024*1024, decode_content=True))
                if isinstance(data,dict) and data.get('code') == 0 and isinstance(data.get('data'),dict):
                    return data['data']
    except (OSError, ValueError, RecursionError, requests.RequestException):
        pass
    raise ChannelError('视频号接口未返回有效结果')


def connected_port():
    try:
        port = _port()
        if port and _get(port,'status').get('available') is True:
            return port
    except ChannelError:
        pass
    return None


def status():
    return dict(version=VERSION, core_verified=verified(), mode='mcp --standalone',
                channels_connected=bool(connected_port()))


def profile(args):
    if not args:
        raise ChannelError('视频号卡片缺少可查询的分享链接或作品标识')
    if 'url' in args:
        if set(args) != {'url'} or not args['url'] or feed_link(args['url']) != args['url']:
            raise ChannelError('视频号分享链接无效')
        if args['url'].startswith(FEED + '?'):
            parts = {k:v[0] for k,v in parse_qs(urlsplit(args['url']).query).items()}
            if 'eid' in parts or all(parts[k].isdecimal() for k in ('oid','nid')):
                args = parts
    elif args != feed_params(args.get('oid',''),args.get('nid',''),args.get('eid','')):
        raise ChannelError('视频号作品标识无效')
    port = connected_port()
    if not port:
        raise ChannelError('wx_channels_download 未连接视频号，无法取得媒体地址')
    reply = _get(port, 'feed/profile', args)
    info = reply.get('data', reply)
    obj = info.get('object') if isinstance(info,dict) else None
    if (reply.get('errCode',0) not in (0,'0') or not isinstance(obj,dict)
            or ('oid' in args and str(obj.get('id')) != args['oid'])):
        raise ChannelError('视频号详情缺失或作品标识不匹配')
    desc = obj.get('objectDesc')
    if not isinstance(desc,dict) or str(desc.get('mediaType')) != '4':
        raise ChannelError('该作品没有可下载的普通视频')
    media = desc.get('media')
    if not isinstance(media,list) or not media or not isinstance(media[0],dict):
        raise ChannelError('视频号没有返回媒体')
    clip = media[0]
    if str(clip.get('mediaType',4)) != '4':
        raise ChannelError('视频号返回的资源并非视频')
    if clip.get('decodeKey') not in ('',0,'0',None) or clip.get('requires_decryption'):
        raise ChannelError('视频号返回受保护媒体，未下载')
    url = str(clip.get('url') or '') + str(clip.get('urlToken') or '')
    import articles
    if not articles.allowed(url) or len(url) > 16384:
        raise ChannelError('视频号没有返回可信的公开媒体地址')
    text = str(desc.get('description') or '')[:32000]
    return text, {'type':'视频', 'url':url, 'via':VERSION + '/wxchannels'}

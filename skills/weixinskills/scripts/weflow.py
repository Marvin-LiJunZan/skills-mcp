"""WeFlow Lite v1. Only use the scoped loopback application interface."""
from __future__ import annotations

import getpass
import json
import os
import re
import sys
import tempfile
import time
import uuid
from pathlib import Path

import requests

PORT = 17870
ACTIONS = ('conversations.list', 'messages.list')
ERRORS = {
    'UNAUTHORIZED': 'WeFlow 凭据无效或已过期，请重新连接。',
    'AUTHORIZATION_REVOKED': 'WeFlow 授权已撤销或过期，请重新连接。',
    'APPLICATION_LOCKED': '请先解锁 WeFlow。',
    'ACCOUNT_NOT_ACTIVE': '请在 WeFlow 选中创建授权时的账号。',
    'ACCOUNT_CONTEXT_CHANGED': 'WeFlow 暂时无法确认当前授权上下文（ACCOUNT_CONTEXT_CHANGED），请稍后重试。',
    'TIME_RANGE_DENIED': '查询时间超出授权范围，请核对应用的消息起止时间。',
    'SCOPE_DENIED': '查询超出了应用的授权范围。',
    'RATE_LIMITED': 'WeFlow 请求频率受限，请稍后重试。',
    'INTEGRATION_RUNTIME_REQUIRED': 'WeFlow 当前数据组件不支持数据集成。',
    'CAPABILITY_UNAVAILABLE': 'WeFlow 当前数据组件缺少所需的读取能力。',
    'BACKEND_UNAVAILABLE': '请先确认 WeFlow 本身能查看该账号的聊天记录。',
}
NOT_CONFIGURED = '本机尚未连接，请在 WeFlow 的「数据集成」开启服务并运行「连接微信数据源.cmd」。'


class AccountContextUnavailable(ValueError):
    """The integration could not confirm its context. This does not identify a user action."""
    code = 'ACCOUNT_CONTEXT_CHANGED'

    def __init__(self):
        super().__init__(ERRORS[self.code])


def config_path():
    return Path(os.environ.get('LOCALAPPDATA', Path.home())) / 'WechatInbox' / 'connection.dpapi'


def validate_port(port):
    if type(port) is not int or not 1024 <= port <= 65535:
        raise ValueError('本机端口应在 1024 到 65535 之间。')


def validate(port, token):
    validate_port(port)
    if not isinstance(token, str) or not 1 <= len(token) <= 4096 or not all(33 <= ord(c) <= 126 for c in token):
        raise ValueError('请仅粘贴 WeFlow 生成的应用凭据。')


def save(port, token):
    validate(port, token)
    try:
        import win32crypt
        plain = json.dumps([port, token]).encode('ascii')
        protected = win32crypt.CryptProtectData(plain, 'WeChat Inbox', None, None, None, 1)
    except Exception:
        raise ValueError('当前 Windows 账户无法加密配置，未保存凭据。') from None
    path = config_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as temp:
        tmp = Path(temp.name)
        temp.write(protected)
    try:
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)


def load():
    path = config_path()
    if not path.exists():
        return None
    try:
        import win32crypt
        port, token = json.loads(win32crypt.CryptUnprotectData(path.read_bytes(), None, None, None, 1)[1])
        validate(port, token)
        return port, token
    except Exception:
        raise ValueError('当前 Windows 账户无法打开连接配置，请重新运行「连接微信数据源.cmd」。') from None


def connect(port=PORT):
    """Keep the credential out of command-line arguments, the clipboard API and logs."""
    client = Lite(port)
    client.probe()
    if not sys.stdin or not sys.stdin.isatty() or sys.stdin is not sys.__stdin__:
        raise ValueError('请本人在电脑上双击「连接微信数据源.cmd」输入应用凭据。')
    print('WeFlow 本机服务正在运行。仅检查权限，不读取消息。')
    print('在 WeFlow「数据集成」为应用勾选「会话列表」和「消息分页」。')
    print('若希望新群和新联系人自动纳入范围，勾选「允许此账号的所有会话（包含以后新增的会话）」。')
    print('创建授权后复制应用凭据。已创建的授权可直接使用。')
    try:
        token = getpass.getpass('在这里粘贴应用凭据并回车（输入不会显示） > ').strip()
    except (KeyboardInterrupt, EOFError):
        raise ValueError('已取消连接。') from None
    client.authorize(token)
    client.check()
    save(port, token)
    return {'status': 'ok', 'port': port, 'message': '连接成功。已验证会话列表和消息分页权限，凭据已用本机 Windows 账户加密保存。'}


class Lite:
    def __init__(self, port, token=None):
        validate_port(port)
        self.port = port
        self.base = f'http://127.0.0.1:{port}/v1/'
        self.session = requests.Session()
        self.session.trust_env = False
        if token is not None:
            self.authorize(token)

    def authorize(self, token):
        validate(self.port, token)
        self.session.headers['Authorization'] = 'Bearer ' + token

    def _request(self, payload=None, *, probe=False):
        try:
            if payload is None:
                r = self.session.get(self.base + 'capabilities', allow_redirects=False, timeout=(2, 10))
            else:
                r = self.session.post(self.base + 'query', json=payload, allow_redirects=False, timeout=(2, 25))
        except requests.RequestException:
            raise ValueError(f'未连上 WeFlow 本机端口 {self.port}。请在「数据集成」开启服务并核对端口。') from None
        try:
            data = r.json()
            if not isinstance(data, dict):
                raise ValueError
        except ValueError:
            raise ValueError('此端口未返回 WeFlow 数据集成接口的响应。') from None
        error = data.get('error')
        code = error.get('code') if isinstance(error, dict) else None
        if probe:
            if r.status_code == 401 and code == 'UNAUTHORIZED':
                return True
            raise ValueError('该端口未返回预期的 WeFlow 授权提示，已停止连接。')
        if r.status_code != 200 or error:
            if code == AccountContextUnavailable.code:
                raise AccountContextUnavailable()
            raise ValueError(ERRORS.get(str(code), f'WeFlow 查询失败（HTTP {r.status_code}）。'))
        return data

    def probe(self):
        return self._request(probe=True)

    def check(self):
        # Only repeat the read-only capabilities check on this same authorized client.
        # Never replay a query page, an export or a different permission failure here.
        for delay in (2, 5):
            try:
                return self._check_once()
            except AccountContextUnavailable:
                time.sleep(delay)
        return self._check_once()

    def _check_once(self):
        data = self._request()
        if data.get('version') != '1' or not isinstance(data.get('capabilities'), list):
            raise ValueError('WeFlow 数据集成接口版本不匹配。')
        caps = {x.get('operation'): x for x in data['capabilities'] if isinstance(x, dict)}
        context_pending = False
        for op in ACTIONS:
            if op not in caps:
                raise ValueError('请给应用同时授权「会话列表（不含消息预览）」和「消息分页」。')
            if caps[op].get('available') is not True:
                if caps[op].get('reason') == AccountContextUnavailable.code:
                    context_pending = True
                    continue
                raise ValueError(ERRORS.get(str(caps[op].get('reason')), 'WeFlow 暂时无法读取会话或消息。'))
        if context_pending:
            raise AccountContextUnavailable()
        return True

    def pages(self, operation, args):
        if operation not in ACTIONS:
            raise ValueError('不支持此操作。')
        seen = set()
        for _ in range(50):
            obj = self._request({'operation': operation, 'input': args})
            data = obj.get('data')
            if (obj.get('schema') != 'weflow-lite.integration.result.v1' or obj.get('operation') != operation
                    or not isinstance(data, dict) or not isinstance(data.get('items'), list)
                    or len(data['items']) > args['limit'] or any(not isinstance(x, dict) for x in data['items'])):
                raise ValueError('WeFlow 返回格式与查询不一致。')
            cursor = data.get('nextCursor', '')
            if not isinstance(cursor, str) or len(cursor) > 16384 or cursor in seen:
                raise ValueError('WeFlow 返回了异常翻页标记。')
            yield data['items'], bool(cursor)
            if not cursor:
                return
            seen.add(cursor)
            args = dict(args, cursor=cursor)
        raise ValueError('授权数据页数过多，请缩小范围。')

    def sessions(self, keyword):
        # No contacts or message previews. Retain exact matches only, including duplicates.
        matches = []
        for items, _ in self.pages('conversations.list', {'limit': 200}):
            for x in items:
                if keyword in (x.get('id'), x.get('displayName')) and x.get('id'):
                    matches.append(dict(username=x['id'], displayName=x.get('displayName') or x['id']))
        return {'sessions': matches}

    def find_names(self, names):
        """Resolve short names in one pass over granted metadata. Never request messages here."""
        def compact(value):
            return re.sub(r'[\s_\-·\u200b]+', '', value).casefold()
        keys = {name: compact(name) for name in names}
        if not keys or len(keys) > 20 or any(len(key) < 2 for key in keys.values()):
            raise ValueError('请指定 1 至 20 个会话关键词，每个至少两个有效字符。')
        found = {name: [] for name in keys}
        exact = set()
        for items, _ in self.pages('conversations.list', {'limit': 200}):
            for item in items:
                label = item.get('displayName') or ''
                norm = compact(label)
                for name, key in keys.items():
                    if name == label and name not in exact:
                        exact.add(name)
                        found[name].clear()
                    if (name == label or (name not in exact and key in norm)) and len(found[name]) < 6:
                        found[name].append(label)
        return [dict(keyword=name, matches=labels if len(labels) <= 5 else [],
                     needs_more_detail=len(labels) > 5) for name, labels in found.items()]

    def interval(self, chat, limit, low=None, high=None):
        # Cursors bind the whole request including the page size.
        size = next((limit // n for n in range(1, 11) if limit % n == 0 and limit // n <= 200), 200)
        args = dict(conversationId=chat, limit=size)
        if low is not None:
            args['startTimeUnixMs'] = low
        if high is not None:
            args['endTimeUnixMs'] = high
        result = []
        for page, more in self.pages('messages.list', args):
            for item in page:
                stamp = str(item.get('sentAtUnixMs', ''))
                if (item.get('conversationId') != chat or not stamp.isdigit()
                        or not 0 < int(stamp) < 10**13
                        or (low is not None and int(stamp) < low) or (high is not None and int(stamp) > high)):
                    raise ValueError('WeFlow 消息的会话或时间不匹配，已停止读取。')
                result.append(normalize(item))
            if not more or len(result) + size > limit:
                return result, more
        raise ValueError('WeFlow 未返回消息页。')

    def messages(self, chat, limit, start=None, end=None, enough=None):
        if not 1 <= limit <= 500:
            raise ValueError('单次读取条数须为 1 到 500。')
        high = end * 1000 + 999 if end is not None else None
        if start is not None:
            rows, more = self.interval(chat, limit, start * 1000, high)
        else:
            # v1 lists oldest first. Walk complete, non-overlapping windows backwards.
            # Never present the head of a truncated window as the latest messages.
            rows, more = [], False
            upper = high if high is not None else int(time.time() * 1000)
            width = 3600_000
            windows = 0
            while upper > 0 and len(rows) < limit and windows < 40:
                low = max(1, upper - width + 1)
                chunk, cut = self.interval(chat, limit - len(rows), low, upper)
                windows += 1
                if cut:
                    more = True
                    break
                rows.extend(reversed(chunk))
                upper = low - 1
                if chunk and enough and enough(rows):
                    break
                if not chunk:
                    width *= 4
                else:
                    width = max(1000, min(width * 4, width * (limit - len(rows)) // (2 * len(chunk))))
            if not rows and more:
                raise ValueError('该时段的消息超出查询上限，无法确认最新记录。请缩短时间范围或提高查询上限。')
            more = more or upper > 0
        return dict(talker=chat, messages=rows, hasMore=more)


    def export_media(self, chat, start_ms, end_ms, kinds, folder, wait=240):
        """Fetch original attachments through WeFlow's own background export (POST /v1/tasks).

        The paging API never carries files. The export task writes them into a WeFlow-owned
        folder and serves them back over the same authorized port, so nothing outside this
        conversation and time window is read. Returns {message_id: [Path, ...]} and notes.
        """
        kinds = sorted(set(kinds) & {'image', 'video', 'voice', 'file'})
        if not kinds:
            return {}, []
        args = dict(conversationIds=[chat], format='json', media=kinds,
                    startTimeUnixMs=max(1, int(start_ms)), endTimeUnixMs=int(end_ms))
        body = {'operation': 'exports.start', 'input': args, 'idempotencyKey': str(uuid.uuid4())}
        try:
            r = self.session.post(self.base + 'tasks', json=body, allow_redirects=False, timeout=(2, 30))
            task = r.json()
        except (requests.RequestException, ValueError):
            return {}, ['WeFlow 后台导出未响应，附件原件未取得']
        if r.status_code != 202 or not isinstance(task, dict) or not task.get('id'):
            code = (task.get('error') or {}).get('code') if isinstance(task, dict) else ''
            return {}, [f'WeFlow 后台导出被拒绝（{code or r.status_code}），请在「数据集成」为应用勾选「后台聊天导出」']
        tid = str(task['id'])
        if not re.fullmatch(r'[0-9a-f-]{36}', tid):
            return {}, ['WeFlow 返回了异常任务编号']
        deadline = time.time() + wait
        while True:
            state = self.session.get(self.base + f'tasks/{tid}', timeout=(2, 20)).json().get('state')
            if state in ('completed', 'partial'):
                break
            if state not in ('queued', 'running') or time.time() > deadline:
                return {}, [f'WeFlow 后台导出未完成（{state or "超时"}），附件原件未取得']
            time.sleep(1.5)
        result = self.session.get(self.base + f'tasks/{tid}/result', timeout=(2, 30)).json()
        listed = {f['name']: f for f in result.get('files', []) if isinstance(f, dict)}
        manifest = next((f for n, f in listed.items() if n.endswith('/media-manifest.json')), None)
        if not manifest:
            return {}, ['WeFlow 导出结果缺少媒体清单']

        def fetch(entry):
            name = entry['name']
            if '..' in name.split('/') or '\\' in name or not re.fullmatch(r'[0-9a-f]{64}', entry['id']):
                raise ValueError('导出文件路径异常')
            path = folder / 'weflow-export' / Path(*name.split('/'))
            path.parent.mkdir(parents=True, exist_ok=True)
            with self.session.get(self.base + f"tasks/{tid}/files/{entry['id']}", stream=True,
                                  allow_redirects=False, timeout=(3, 60)) as resp:
                if resp.status_code != 200:
                    raise ValueError('导出文件不可用')
                with path.open('wb') as out:
                    for chunk in resp.iter_content(131072):
                        out.write(chunk)
            if path.stat().st_size != entry['size']:
                raise ValueError('导出文件大小不符')
            return path

        notes = []
        items = json.loads(fetch(manifest).read_text(encoding='utf-8')).get('items', [])
        prefix = manifest['name'].rsplit('/', 1)[0] + '/'
        found = {}
        for it in items:
            rel = str(it.get('relative_path') or '')
            entry = listed.get(prefix + rel)
            if it.get('status') != 'included' or not entry:
                notes.append(f"消息 {it.get('message_id', '')[:12]} 的{it.get('media_kind', '附件')}导出失败 · {it.get('error_code') or '无文件'}")
                continue
            try:
                found.setdefault(str(it.get('message_id')), []).append(fetch(entry))
            except (ValueError, OSError, requests.RequestException):
                notes.append(f'{rel} 下载失败')
        return found, notes


def normalize(item):
    kind = str(item.get('kind') or '').lower()
    text = str(item.get('text') or '')
    if item.get('voiceTranscript'):
        text = (text + '\n[语音转写] ' + item['voiceTranscript']).strip()
    names = {'image': '图片', 'file': '文件', 'video': '视频', 'voice': '语音', 'link': '链接'}
    row = dict(messageId=item.get('id'), createTime=int(item['sentAtUnixMs']) // 1000,
               senderUsername=item.get('senderId'), content=text or '[' + names.get(kind, kind or '无文本消息') + ']')
    if item.get('direction') == 2:
        row['senderName'] = '我'
    if kind in ('image', 'file', 'video', 'voice'):
        row['mediaType'] = kind
    return row

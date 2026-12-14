"""Parse only a user-selected export, never the Weixin profile or database."""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import re
import shutil
import stat
import zipfile
from pathlib import Path, PurePosixPath

from lxml import etree

from articles import links
import wx_channels
from urllib.parse import urlencode

MAX_BATCH = 1024 ** 3
MAX_TEXT = 32 * 1024 ** 2
RESERVED = re.compile(r'(?i)^(con|prn|aux|nul|com\d|lpt\d)(\..*)?$')
TEXT = {'.txt', '.json', '.jsonl', '.md', '.xml', '.url'}
STAMP = r'\d{4}[年./-]\d{1,2}[月./-]\d{1,2}日?[ \tT]+\d{1,2}:\d{2}(?::\d{2})?'
HEAD = re.compile(rf'(?m)^(?:[·•●]\s*(?P<a>[^\n]{{1,100}}?)\s*\n[ \t]*(?P<x>{STAMP})|'
                  rf'(?P<b>[^\n]{{1,100}}?)[ \t]+(?P<y>{STAMP})|'
                  rf'\[?(?P<z>{STAMP})\]?[ \t]+(?P<c>[^:\n：]{{1,100}}?))'
                  r'[ \t]*(?:[:：][ \t]*|\n|$)')
PLACEHOLDER = re.compile(r'\[(图片|视频|文件|音频|语音|附件)\][ \t]*([^\n]*)')


def safe_name(name, max_len=64):
    name = re.sub(r'[\x00-\x1f<>:"/\\|?*\u202a-\u202e]', '_', str(name)).strip(' .')[:max_len].rstrip(' .')
    return ('_' if RESERVED.match(name) else '') + (name or '未命名')


def decode(data):
    if len(data) > MAX_TEXT:
        raise ValueError('文字记录超过 32 MiB')
    if data.startswith((b'\xff\xfe', b'\xfe\xff')):
        return data.decode('utf-16')
    try:
        return data.decode('utf-8-sig')
    except UnicodeDecodeError:
        return data.decode('gb18030')


def fingerprint(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def unzip(path, out):
    """Flatten filenames to avoid drive, junction, symlink and alternate-stream writes."""
    files = []
    out.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path) as z:
        entries = z.infolist()
        if len(entries) > 2000 or sum(i.file_size for i in entries) > MAX_BATCH:
            raise ValueError('压缩包内容超过 1 GiB 或 2000 项')
        for i, info in enumerate(entries):
            if info.is_dir():
                continue
            name = info.filename
            if not info.flag_bits & 0x800:
                name = decode(name.encode('cp437'))
            key = PurePosixPath(name.replace('\\', '/'))
            if (key.is_absolute() or '..' in key.parts or ':' in name or info.flag_bits & 1
                    or stat.S_ISLNK(info.external_attr >> 16)):
                raise ValueError('不支持不安全的路径、符号链接或加密条目')
            if '__MACOSX' in key.parts or key.name.startswith('.'):
                continue
            dest = out / f'{i:04d}' / safe_name(key.name, 114)
            dest.parent.mkdir()
            with z.open(info) as src, dest.open('xb') as f:
                shutil.copyfileobj(src, f, 256 * 1024)
            files.append(dest)
    return files


def stamp(raw):
    s = str(raw or '').strip()
    if s.isdigit() and 10 <= len(s) <= 13:
        return dt.datetime.fromtimestamp(int(s)/(1000 if len(s) == 13 else 1)).isoformat(' ')
    numbers = [int(n) for n in re.findall(r'\d+', s)[:6]]
    if len(numbers) >= 3:
        try:
            return dt.datetime(*numbers).isoformat(' ')
        except ValueError:
            pass
    return ''


def message(sender, when, text, identity='', **extra):
    return dict(sender=str(sender or ''), time=stamp(when), text=str(text or '').strip(),
                id=str(identity or ''), **extra)


def parse_text(s):
    s = s.replace('\r\n', '\n').replace('\r', '\n').strip()
    matches = list(HEAD.finditer(s))
    if not matches:
        return [message('', '', s)] if s else []
    rows = []
    for i, m in enumerate(matches):
        who = (m['a'] or m['b'] or m['c']).strip('·• \t')
        body = s[m.end():matches[i+1].start() if i+1 < len(matches) else None]
        rows.append(message(who, m['x'] or m['y'] or m['z'], body))
    return rows


def unroll_xml(s, fallback, depth=0):
    """An appmsg link is stored as XML. Forwarded records can contain nested recorditem XML."""
    if depth > 4 or len(s) > 4_000_000:
        return []
    start = re.search(r'<(?:msg|appmsg|recordinfo)(?:\s|>)', s)
    if not start:
        return []
    try:
        node = etree.fromstring(s[start.start():].encode(),
                                etree.XMLParser(resolve_entities=False, no_network=True, load_dtd=False))
    except etree.XMLSyntaxError:
        return []
    def field(n, *tags):
        return next((v.strip() for tag in tags if (v := n.findtext('.//' + tag))), '')
    def channel(n):
        feeds = n.xpath('.//finderFeed|.//finderfeed')
        if len(feeds) != 1:
            return ''
        feed = feeds[0]
        args = wx_channels.feed_params(field(feed,'objectId','objectid'),
                                       field(feed,'objectNonceId','objectnonceid'),
                                       field(feed,'encryptedObjectId','encryptedobjectid'))
        return wx_channels.FEED + '?' + urlencode(args) if args else ''
    box = field(node, 'recorditem')
    if box:
        inner = unroll_xml(box, fallback, depth+1)
        if inner:
            return inner
    rows = []
    for it in node.xpath('./datalist/dataitem|.//recordinfo/datalist/dataitem')[:1000]:
        sender = field(it, 'sourcename', 'fromusr')
        when = field(it, 'sourcetime', 'srcMsgCreateTime')
        body = field(it, 'datadesc', 'content', 'datatitle')
        embed = unroll_xml(body, fallback, depth+1)
        if embed:
            rows.extend(embed)
            continue
        url = channel(it) or field(it, 'link', 'url')
        kind = it.get('datatype', '')
        label = {'2': '[图片]', '4': '[视频]', '8': '[文件]'}.get(kind, '')
        rows.append(message(sender, when, (label + ' ' + body + ' ' + url).strip(),
                            forwarded=True, via=fallback['sender']))
    if rows:
        return rows
    title, url = field(node, 'title'), field(node, 'url')
    feed_link = channel(node)
    if feed_link:
        return [{**fallback,'text':'\n'.join([title or '[视频号]',feed_link])}]
    if title or url:
        other = links(s)
        if url and url not in other and not links(url):
            other.append(url)
        return [{**fallback, 'text': '\n'.join(filter(None, [title, *other]))}]
    return []


def from_json(data):
    if isinstance(data, list):
        data = {'messages': data}
    if not isinstance(data, dict):
        raise ValueError('无法识别聊天记录')
    meta = data.get('meta') or {}
    chat = str(data.get('chat') or meta.get('name') or data.get('group_name') or data.get('talker') or '')
    people = {str(p.get('platformId', '')): p.get('groupNickname') or p.get('accountName')
              for p in data.get('members', []) if isinstance(p, dict)}
    rows = []
    for x in data.get('messages', [data]):
        if not isinstance(x, dict):
            continue
        sid = str(x.get('senderUsername') or x.get('sender_username') or x.get('senderPlatformId') or x.get('sender_id') or x.get('sender') or '')
        who = (x.get('senderName') or x.get('senderGroupNickname') or x.get('groupNickname') or
               x.get('sender_group_nickname') or x.get('sender_contact_display') or
               x.get('senderAccountName') or x.get('accountName') or people.get(sid) or x.get('sender') or sid)
        text = x.get('text') or x.get('content') or x.get('parsedContent') or x.get('Content') or ''
        raw = x.get('rawContent') or text
        when = x.get('createTime') or x.get('timestamp') or x.get('time')
        url = x.get('url') or x.get('linkUrl')
        if url and str(url) not in str(text):
            text = f'{text}\n{url}'
        row = message(who, when, text, x.get('serverId') or x.get('messageId') or x.get('platformMessageId') or x.get('localId') or x.get('local_id'),
                      sender_id=sid)
        if x.get('mediaFileName'):
            row['file'] = str(x['mediaFileName'])
        elif x.get('mediaPath'):
            row['file'] = str(x['mediaPath']).replace('\\', '/').split('/')[-1]
        nested = unroll_xml(str(raw), row)
        if nested:
            rows.extend(nested)
        else:
            extra = [u for u in links(str(raw)) if u not in links(row['text'])]
            if extra:
                row['text'] = '\n'.join([row['text'], *extra]).strip()
            if not row['text'] and not row.get('file'):
                continue
            rows.append(row)
    return chat, rows


def infer_chat(s):
    m = re.search(r'(?:群聊[「"“]?)(.{1,80}?)[」”"]?(?:的聊天记录|聊天记录)', s[:160])
    if m:
        return m[1].strip('「」“”" ')
    m = re.fullmatch(r'(.{1,60}?)的聊天记录(?:\(\d+\))?', s.strip())
    return m[1].strip('「」“”" ') if m else ''


def read_record(path):
    if path.stat().st_size > MAX_TEXT:
        raise ValueError('文字记录超过 32 MiB')
    s = decode(path.read_bytes())
    ext = path.suffix.lower()
    if ext in ('.json', '.jsonl'):
        if ext == '.json':
            return from_json(json.loads(s))
        items = [json.loads(v) for v in s.splitlines() if v.strip()]
        header = items[0] if items and 'meta' in items[0] else {}
        return from_json({**header, 'messages': [x for x in items if 'content' in x or 'text' in x]})
    if ext == '.xml':
        return '', unroll_xml(s, message('', '', s))
    return infer_chat(s.split('\n')[0]), parse_text(s)


def selected(row, sender='', since='', until='', keyword=''):
    if sender and sender not in (row.get('sender_id'), row['sender']):
        return False
    if (since or until) and not row['time']:
        return False
    if since and row['time'] < since:
        return False
    if until and row['time'] > until:
        return False
    return not keyword or keyword.lower() in row['text'].lower()

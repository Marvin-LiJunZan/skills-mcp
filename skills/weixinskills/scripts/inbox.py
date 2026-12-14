"""WeChat Inbox. Work on selected exports or an exact session on an authorized local API."""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
import time
import uuid
import zipfile
from pathlib import Path
from urllib.parse import quote

import articles
import recent
import records
import weflow
import res_bridge
import wx_channels
from provider import LocalAPI

HOME = Path(os.getenv('WECHAT_INBOX_HOME') or Path(os.getenv('LOCALAPPDATA', Path.home())) / 'WechatInbox')
MEDIA = {'.jpg', '.png', '.jpeg', '.webp', '.gif', '.heic', '.bmp', '.avif', '.mp4',
         '.mov', '.webm', '.m4v', '.avi', '.mp3', '.m4a', '.wav', '.silk', '.amr'}
DOCS = {'.pdf', '.doc', '.docx', '.ppt', '.pptx', '.xls', '.xlsx', '.csv', '.wps',
        '.dxf', '.dwg', '.caj', '.rtf', '.et', '.tex', '.zip', '.7z', '.rar'}
DAYS = re.compile(r'\d{4}-\d{2}-\d{2}')
NOW = lambda: dt.datetime.now().astimezone().isoformat(timespec='microseconds')


def dump(value):
    return json.dumps(value, ensure_ascii=False, indent=2)


def write_json(path, value):
    tmp = path.with_suffix('.tmp-' + uuid.uuid4().hex)
    tmp.write_text(dump(value), encoding='utf-8')
    tmp.replace(path)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def filters(args):
    result = {}
    for key in ['sender', 'since', 'until', 'keyword']:
        v = getattr(args, key, '')
        if v and key in ('since', 'until'):
            dtv = dt.datetime.fromisoformat(v)
            if key == 'until' and DAYS.fullmatch(v):
                dtv = dtv.replace(hour=23, minute=59, second=59)
            v = dtv.strftime('%Y-%m-%d %H:%M:%S')
        result[key] = v
    if result['since'] and result['until'] and result['since'] > result['until']:
        raise ValueError('开始时间不能晚于截止时间')
    return result


def article_heading(item, rows, number):
    """Distinguish a public card preview from an extracted article."""
    def escape(text):
        return re.sub(r'([\\\[\]<>*_`])', r'\\\1', ' '.join(text.split()))
    share = rows[item['message_numbers'][0] - 1]
    card = share.get('card') or {}
    title = escape(item.get('title') or card.get('title') or '待提取')
    note = [f"## {number}. [{title}]({item['url']})"]
    if share.get('time'):
        note.append('分享时间 ' + share['time'])
    if item.get('status') == 'pending':
        if card.get('excerpt'):
            note.append('**卡片摘要**  ' + escape(card['excerpt']))
        note.append('未取得原文，无法确认是否含视频。')
    elif item.get('path'):
        note.append(f"[本地原文]({item['path']}/原文.md)")
    return note


def archive(home, chat, rows, files, *, source='import', source_id='', warnings=(),
            extract=articles.extract, offline=False, retry=False):
    if not rows and not files:
        raise ValueError('没有匹配的消息或附件，未创建空记录')
    if len(rows) > 100000 or sum(f.stat().st_size for f in files) > records.MAX_BATCH:
        raise ValueError('请分批，每批不超过 10 万条消息和 1 GiB 附件')
    chat = chat.strip() or '待归类'
    file_hashes = [(f.name, records.fingerprint(f)) for f in files]
    identity_rows = [{k: v for k, v in row.items() if k != 'card'} for row in rows]
    content_id = digest([chat, source_id, identity_rows, file_hashes, bool(offline)])
    batches = home / 'batches'
    batches.mkdir(parents=True, exist_ok=True)
    dest = batches / (records.safe_name(chat, 32) + '_' + content_id[:16])
    if dest.exists() and not retry:
        return {**summary(dest), 'duplicate': True}
    if dest.exists():
        dest = dest.with_name(dest.name + '_retry_' + uuid.uuid4().hex[:6])
    warnings = list(warnings)
    with tempfile.TemporaryDirectory(dir=home, prefix='.work-') as tmp:
        stage = Path(tmp) / 'out'
        stage.mkdir()
        media = []
        for idx, (path, (name, fid)) in enumerate(zip(files, file_hashes), 1):
            ext = path.suffix.lower()
            if ext not in DOCS | MEDIA | records.TEXT:
                warnings.append(f'未自动保存此类附件 · {name}')
                continue
            folder = '附件' if ext not in MEDIA else '媒体'
            relative = f'{folder}/{idx:03d}_{records.safe_name(path.stem, 60)}{ext}'
            (stage / folder).mkdir(exist_ok=True)
            shutil.copyfile(path, stage / relative)
            media.append(dict(name=name, path=relative, sha256=fid, size=path.stat().st_size))
        messages, urls = [], {}
        for idx, row in enumerate(rows, 1):
            mark = ' · '.join(str(v) for v in (row['time'], row['sender']) if v)
            messages.append(f"### {idx}  {mark}\n\n{row['text']}")
            for link in articles.links(row['text']):
                urls.setdefault(link, []).append(idx)
            if '[链接]' in row['text'] and 'http' not in row['text']:
                warnings.append(f'消息 {idx} 只有卡片摘要，没有可提取的链接')
            if '[聊天记录]' in row['text'] and not row.get('forwarded'):
                warnings.append(f'消息 {idx} 只有合并记录占位符，请分享展开后的原记录')
            expected = [name.strip() for _, name in records.PLACEHOLDER.findall(row['text'])]
            if row.get('file'):
                expected.append(row['file'])
            for name in set(expected):
                if not name or not any(f['name'] == name for f in media):
                    warnings.append(f'消息 {idx} 的附件未能对应 · {name or "仅占位符"}')
        transcript = '\n\n'.join(messages)
        (stage / '聊天记录.md').write_text(f'# {chat}\n\n{transcript}\n', encoding='utf-8')
        write_json(stage / 'messages.json', rows)
        posts = []
        for i, (url, refs) in enumerate(urls.items(), 1):
            where = f'公众号/{i:02d}'
            if offline or i > 20:
                post = {'status': 'pending', 'title': '', 'url': url, 'files': [],
                        'missing': ['离线模式' if offline else '超过每批 20 篇的上限']}
                where = ''
            else:
                post = extract(url, stage / where)
            posts.append({**post, 'path': where, 'message_numbers': refs})
        warnings = list(dict.fromkeys(warnings))
        log = {'id': content_id, 'chat': chat, 'source': source, 'source_id': source_id,
               'created': NOW(), 'messages': len(rows), 'attachments': media,
               'articles': posts, 'warnings': warnings,
               'status': 'partial' if warnings or any(x['status'] != 'ok' for x in posts) else 'ok'}
        write_json(stage / 'manifest.json', log)
        note = [f'# {chat}', f'{len(rows)} 条消息 · {len(media)} 份附件 · {len(posts)} 篇推文或视频链接',
                '[查看原始消息](聊天记录.md)']
        for f in media:
            note.append(f"- [{f['name']}]({quote(f['path'])})")
        for i, item in enumerate(posts, 1):
            note.extend(article_heading(item, rows, i))
            for f in item['files']:
                if f['type'] == '视频':
                    meta = []
                    if 'duration_seconds' in f:
                        meta.append(str(f['duration_seconds'])+' 秒')
                    if 'width' in f:
                        meta.append(f"{f['width']}×{f['height']}")
                    if 'audio' in f:
                        meta.append('含音轨' if f['audio'] else '无音轨')
                    note.append(f"- [{f['name']}]({item['path']}/{f['name']})  " + ' · '.join(meta))
            note.extend('- ' + issue for issue in item['missing'])
        if warnings:
            note.extend(['## 需核对的材料', *('- ' + w for w in warnings)])
        (stage / '索引.md').write_text('\n\n'.join(note) + '\n', encoding='utf-8')
        try:
            stage.rename(dest)
        except OSError:
            if (dest / 'manifest.json').is_file():
                return {**summary(dest), 'duplicate': True}
            raise
    return summary(dest)


def summary(folder):
    m = json.loads((folder / 'manifest.json').read_text(encoding='utf-8'))
    return dict(id=folder.name.split('_')[-1] if '_retry_' not in folder.name else folder.name,
                chat=m['chat'], created=m['created'], status=m['status'], messages=m['messages'],
                files=len(m['attachments']), articles=len(m['articles']),
                videos=sum(f['type'] == '视频' for a in m['articles'] for f in a['files']),
                issues=m['warnings'] + [s for a in m['articles'] for s in a['missing']],
                path=str(folder), index=str(folder / '索引.md'))


def inputs(paths, scratch):
    files, chat = [], ''
    for i, path in enumerate(paths):
        if not path.is_file() or path.is_symlink() or path.stat().st_size > records.MAX_BATCH:
            raise ValueError('请指定已保存的普通文件，每份不超过 1 GiB')
        if path.suffix.lower() == '.zip':
            chat = chat or records.infer_chat(path.stem)
            files.extend(records.unzip(path, scratch / str(i)))
        else:
            files.append(path)
    return files, chat


def ingest(home, paths, chat='', *, where=None, offline=False, retry=False):
    home.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=home, prefix='.input-') as temp:
        files, inferred = inputs(paths, Path(temp))
        transcripts = [p for p in files if p.suffix.lower() in records.TEXT]
        marked = [p for p in transcripts if p.stem in ('聊天记录', 'messages', 'chat', 'Chat History', '分享内容')
                  or p.stem.endswith('的聊天记录')]
        if marked:
            transcripts = marked
        rows, labels = [], set()
        for p in transcripts:
            name, part = records.read_record(p)
            if name:
                labels.add(name)
            rows.extend(part)
        if len(labels) > 1:
            raise ValueError('一次导入中发现多个原始会话，请分别导入')
        detected = next(iter(labels), '') or inferred
        if chat and detected and detected != chat and not detected.endswith('@chatroom'):
            raise ValueError('指定的会话名与记录中的会话名不同，已停止归档')
        if not rows and transcripts:
            raise ValueError('没有可识别的消息。请检查导出格式。')
        others = [f for f in files if f not in transcripts]
        if where and any(where.values()):
            rows = [r for r in rows if records.selected(r, **where)]
            refs = {v.strip() for r in rows for _, v in records.PLACEHOLDER.findall(r['text'])}
            refs.update(r.get('file') for r in rows)
            others = [f for f in others if f.name in refs]
        return archive(home, chat or detected, rows, others, offline=offline, retry=retry)


def query(home, chats, where, limit, latest=False):
    batches = sorted((home / 'batches').glob('*/manifest.json'), key=lambda p: p.stat().st_mtime_ns, reverse=True)
    found = []
    for p in batches:
        if chats and not any(p.parent.name.startswith(records.safe_name(n, 32) + '_') for n in chats):
            continue
        data = summary(p.parent)
        if chats and data['chat'] not in chats:
            continue
        if not latest or any(where.values()):
            rows = json.loads((p.parent / 'messages.json').read_text(encoding='utf-8'))
            data['matches'] = [r for r in rows if records.selected(r, **where)][-limit:]
            if not data['matches'] and any(where.values()):
                continue
        found.append(data)
        if len(found) >= (1 if latest else limit):
            break
    return found


def receive(home, batch, args):
    batch = batch.resolve(strict=True)
    if batch.parent != (home / 'incoming').resolve() or not batch.is_dir() or batch.is_symlink():
        raise ValueError('仅接受收件目录下的独立批次')
    lock = batch / '.processing'
    try:
        lock.touch(exist_ok=False)
    except FileExistsError:
        return {'status': 'busy'}
    try:
        files = sorted((p for p in batch.iterdir() if not p.name.startswith('.')), key=lambda x: x.name)
        if not files:
            raise ValueError('空的分享批次')
        # Keep independent Weixin share archives apart even when sent together.
        groups = [[p] for p in files] if all(p.suffix.lower() == '.zip' for p in files) else [files]
        results = [ingest(home, group, args.chat, offline=args.offline) for group in groups]
        write_json(batch / '.result.json', results)
        done = home / 'received'
        done.mkdir(exist_ok=True)
        lock.unlink()
        batch.rename(done / batch.name)
        return results
    except Exception as e:
        lock.unlink(missing_ok=True)
        write_json(batch / '.error.json', {'reason': str(e), 'time': NOW()})
        raise


def cli():
    parser = argparse.ArgumentParser(description='整理微信分享记录、查询指定会话和公众号文章')
    parser.add_argument('--home', type=Path, default=HOME)
    sub = parser.add_subparsers(dest='action', required=True)
    setup = sub.add_parser('connect', help='验证并保存 WeFlow 本机授权')
    setup.add_argument('--port', type=int, default=weflow.PORT)
    lookup = sub.add_parser('find', help='按简称查授权会话名称，不读取消息')
    lookup.add_argument('--chat', action='append', required=True)
    resume = sub.add_parser('resume-public', help='核对指定批次未取得的公开推文，默认仅计数')
    resume.add_argument('--batch',required=True)
    route = resume.add_mutually_exclusive_group()
    route.add_argument('--manual-browser', action='store_true',help='仅由本人选择，在独立浏览器中亲自完成页面提示')
    route.add_argument('--html-dir',type=Path,help='检查用户指定文件夹中来源匹配的 HTML')
    for mode in ('import', 'article', 'recent', 'receive', 'pull', 'query', 'latest', 'scan', 'watch', 'status'):
        cmd = sub.add_parser(mode)
        if mode == 'import':
            cmd.add_argument('paths', nargs='+', type=Path)
        if mode == 'article':
            cmd.add_argument('url', nargs='+')
        if mode == 'recent':
            cmd.add_argument('--count',type=int,default=5)
            cmd.add_argument('--max-rows',type=int,default=200)
            cmd.add_argument('--source', choices=['auto','weflow'], default='auto')
        if mode == 'receive':
            cmd.add_argument('batch', type=Path)
        if mode not in ('status',):
            if mode == 'recent':
                cmd.add_argument('--chat', required=True)
            elif mode in ('pull', 'query', 'latest'):
                cmd.add_argument('--chat', action='append', default=[], required=mode == 'pull')
            else:
                cmd.add_argument('--chat', default='')
        if mode in ('pull', 'import', 'query', 'latest'):
            for name in ('sender', 'since', 'until', 'keyword'):
                cmd.add_argument('--' + name, default='')
        if mode in ('pull', 'query', 'latest'):
            cmd.add_argument('--limit', type=int, default=20)
        if mode in ('pull', 'watch', 'status','recent'):
            cmd.add_argument('--port', type=int)
        if mode in ('pull', 'watch'):
            cmd.add_argument('--articles-only', action='store_true')
        if mode == 'watch':
            cmd.add_argument('--once', action='store_true')
            cmd.add_argument('--interval', type=int, default=60)
        if mode not in ('query', 'latest', 'status'):
            cmd.add_argument('--offline', action='store_true')
        if mode in ('article', 'import', 'pull','recent'):
            cmd.add_argument('--retry', action='store_true')
    return parser.parse_args()


def pull(home, chat, args, where, watch=False):
    with tempfile.TemporaryDirectory(dir=home, prefix='.api-') as d:
        target, rows, files, notes = LocalAPI(args.port).read(
            chat, where, getattr(args, 'limit', 100), Path(d),
            with_media=not args.articles_only, articles_only=args.articles_only)
        if watch:
            state_dir = home / 'watermarks'
            state_dir.mkdir(exist_ok=True)
            state = state_dir / (digest([target[0], args.articles_only, args.offline]) + '.json')
            past = json.loads(state.read_text(encoding='utf-8')) if state.exists() else []
            ids = [digest([r['id'],r.get('sender_id'),r['sender'],r['time'],r['text'],r.get('file')]) for r in rows]
            known = set(past)
            rows = [r for r, k in zip(rows, ids) if k not in known]
            wanted = {r.get('file') for r in rows}
            files = [f for f in files if f.name in wanted]
        if not rows:
            return {'chat': chat, 'status': 'empty', 'messages': 0}
        answer = archive(home, target[1], rows, files, source='local-api', source_id=target[0],
                         warnings=notes, offline=args.offline, retry=getattr(args, 'retry', False))
        if watch:
            write_json(state, list(dict.fromkeys(past + ids))[-5000:])
        return answer


def execute(args):
    if args.action == 'connect':
        return weflow.connect(args.port)
    if args.action == 'find':
        api = LocalAPI()
        if not api.lite:
            raise ValueError(weflow.NOT_CONFIGURED)
        return api.lite.find_names(args.chat)
    home = args.home.expanduser().resolve()
    (home / 'incoming').mkdir(exist_ok=True, parents=True)
    if not 1 <= getattr(args, 'limit', 1) <= 500:
        raise ValueError('单次读取条数须为 1 到 500')
    action = args.action
    if action == 'resume-public':
        import resume_public
        return resume_public.resume(home,args,archive)
    if action == 'recent':
        src, sid, name, rows, issues = recent.read(args.chat, args.count, args.port, args.source, args.max_rows)
        if not rows:
            return {'status':'empty','articles':0,'chat':name,'issues':issues}
        return archive(home, name, rows, [], source=src, source_id=sid, warnings=issues,
                       offline=args.offline, retry=args.retry)
    if action in ('query', 'latest'):
        return query(home, args.chat, filters(args), args.limit, action == 'latest')
    if action == 'import':
        return ingest(home, args.paths, args.chat, where=filters(args), offline=args.offline, retry=args.retry)
    if action == 'article':
        urls = list(dict.fromkeys(articles.links('\n'.join(args.url))))
        if not urls:
            raise ValueError('请提供微信公众号推文的原始链接')
        return archive(home, args.chat or '公众号推文', [records.message('', '', u) for u in urls],
                       [], source='article', offline=args.offline, retry=args.retry)
    if action == 'pull':
        out = []
        for name in dict.fromkeys(args.chat):
            try:
                out.append(pull(home, name, args, filters(args)))
            except (ValueError, OSError) as e:
                if len(args.chat) == 1:
                    raise
                out.append({'status':'error','chat':name,'reason':str(e)})
        return out
    if action == 'receive':
        return receive(home, args.batch, args)
    if action == 'status':
        status = {'res_downloader': res_bridge.status(), 'wx_channels_download': wx_channels.status()}
        try:
            api = LocalAPI(args.port)
            status.update(backend='weflow-lite' if api.lite else 'weflow-legacy', port=api.port)
            health = api.get('health')
            api_up = health.get('success') is True or health.get('status') == 'ok'
            status['permissions_verified'] = bool(api.lite and api_up)
        except (ValueError, OSError) as exc:
            api_up = False
            status.update(permissions_verified=False, reason=str(exc))
            if not args.port and not weflow.config_path().exists():
                try:
                    weflow.Lite(weflow.PORT).probe()
                    status.update(backend='weflow-lite', port=weflow.PORT,
                                  reason='已检测到 WeFlow 数据集成服务，请运行「连接微信数据源.cmd」完成授权。')
                except ValueError:
                    status.update(backend=None, port=None, reason=weflow.NOT_CONFIGURED)
        return dict(home=str(home), local_api=api_up, 
                    pending=len(list((home/'incoming').glob('*/'))),
                    batches=len(list((home/'batches').glob('*/manifest.json'))), **status)
    while True:
        out = []
        folders = [] if action == 'watch' and args.chat else (home / 'incoming').iterdir()
        for folder in folders:
            if folder.is_dir() and not folder.is_symlink() and not folder.name.startswith('.') and not (folder/'.error.json').exists():
                try:
                    # In watch mode --chat selects the API source, never labels unrelated shares.
                    use = argparse.Namespace(chat='' if action == 'watch' else args.chat, offline=args.offline)
                    out.append(receive(home, folder, use))
                except Exception as exc:
                    out.append({'status': 'failed', 'reason': str(exc)})
        if action == 'watch' and args.chat:
            try:
                out.append(pull(home, args.chat, args, {}, watch=True))
            except Exception as exc:
                out.append({'status': 'failed', 'reason': str(exc)})
        if action == 'scan' or args.once:
            return out
        if out:
            print(dump(out), flush=True)
        time.sleep(max(30, args.interval))


if __name__ == '__main__':
    if sys.stdout:
        sys.stdout.reconfigure(encoding='utf-8')
    try:
        print(dump(execute(cli())))
    except (OSError, ValueError, RuntimeError, zipfile.BadZipFile, KeyError, TypeError) as exc:
        print(dump({'status': 'error', 'reason': str(exc)}))
        raise SystemExit(1)

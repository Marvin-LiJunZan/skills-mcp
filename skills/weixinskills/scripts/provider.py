"""Read through a user-authorized WeFlow API."""
from __future__ import annotations

import os
import time
from pathlib import Path
from urllib.parse import urlsplit

import requests
import records
import weflow


def resolve(items, query):
    exact = [s for s in items if s.get('username') == query]
    if not exact:
        exact = [s for s in items if s.get('displayName') == query]
    if len(exact) != 1:
        raise ValueError('未找到完全匹配的会话' if not exact else '有多个同名会话，请改用唯一会话 ID')
    return exact[0]


class LocalAPI:
    def __init__(self, port=None):
        saved = weflow.load()
        self.lite = None
        if saved and port in (None, saved[0]):
            self.lite = weflow.Lite(*saved)
            self.port = saved[0]
            return
        raise ValueError(weflow.NOT_CONFIGURED)

    def get(self, path, params=None):
        if self.lite:
            if path == 'health':
                return {'success': self.lite.check()}
            if path == 'sessions':
                return self.lite.sessions(params['keyword'])
            if path == 'messages' and not params.get('offset'):
                return self.lite.messages(params['talker'], params['limit'], params.get('start'),
                                          params.get('end'), params.get('enough'))
            raise ValueError('当前 WeFlow 数据集成接口不支持此查询。')
        raise ValueError(weflow.NOT_CONFIGURED)

    def read(self, chat, filters, limit, scratch, with_media=True, articles_only=False):
        if not chat.strip():
            raise ValueError('必须指定群名、联系人或唯一会话 ID')
        entries = self.get('sessions', {'keyword': chat, 'limit': 100})['sessions']
        if len(entries) >= 100 and not any(e['username'] == chat for e in entries):
            raise ValueError('会话结果过多，请用唯一会话 ID')
        target = resolve(entries, chat)
        pair = (target['username'], target.get('displayName') or chat)
        aliases = {}
        params = dict(talker=pair[0], limit=limit, media=int(with_media), emoji=0)
        for arg, key in [('since', 'start'), ('until', 'end')]:
            if filters.get(arg):
                params[key] = int(time.mktime(time.strptime(filters[arg], '%Y-%m-%d %H:%M:%S')))
        # The service's keyword searches display text, which can omit the URL in a card.
        data = self.get('messages', params)
        if data.get('talker') != pair[0]:
            raise ValueError('会话 ID 不一致，已停止导入')
        rows, files, warnings = [], [], []
        for idx, item in enumerate(data['messages'][:limit]):
            x = dict(item)
            if x.get('senderUsername') in aliases:
                x['senderName'] = aliases[x['senderUsername']]
            elif not pair[0].endswith('@chatroom') and x.get('senderUsername') == pair[0]:
                x.setdefault('senderName', pair[1])
            _, batch = records.from_json([x])
            chosen = [r for r in batch if records.selected(r, **filters)
                      and (not articles_only or records.links(r['text']))]
            if not chosen:
                continue
            if with_media and not x.get('mediaUrl') and x.get('mediaType') in ('image','video','voice','file'):
                warnings.append(f'第 {idx + 1} 条包含媒体，但接口没有提供文件')
            rows.extend(chosen)
        if data.get('hasMore'):
            warnings.append('查询达到上限或时间段未完整返回，仅涵盖本批实际取得的记录')
        return pair, sorted(rows, key=lambda x: x['time']), files, warnings

"""Select recent public article cards using the authorized local data layer only."""
import re
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import articles
import records
from provider import LocalAPI, resolve


def key(url):
    p = urlsplit(url)
    params = parse_qs(p.query)
    if all(params.get(k) for k in ('__biz','mid','idx')):
        return tuple(params[k][0] for k in ('__biz','mid','idx'))
    return url


def card_info(text, url):
    """Keep just the public title and excerpt from a structured WeFlow link card."""
    parts = text.strip().splitlines()
    if (len(parts) not in (2, 3) or not parts[0].startswith('[链接] ')
            or not parts[-1].startswith(('https://mp.weixin.qq.com/s', 'http://mp.weixin.qq.com/s'))
            or articles.links(parts[-1]) != [url]):
        return {}
    def clean(value):
        return re.split(r'https?://|(?:token|pass_ticket|sessionid|wxid|key)=', value,
                        maxsplit=1, flags=re.I)[0].strip()
    title = clean(parts[0][5:])[:180]
    excerpt = clean(parts[1])[:1200] if len(parts) == 3 else ''
    return {'title': title, 'excerpt': excerpt} if title else {}


def select(rows, count):
    """Keep selected public URLs and recognizable card previews, never unrelated messages."""
    unique, picked = set(), []
    for row in sorted(rows, key=lambda r:r['time'], reverse=True):
        for url in articles.links(row['text']):
            if not articles.allowed(url, page=True) or key(url) in unique:
                continue
            unique.add(key(url))
            share = records.message(row['sender'], row['time'], url, row['id'])
            card = card_info(row['text'], url)
            if card:
                share['card'] = card
            picked.append(share)
            if len(picked) == count:
                return picked
    return picked


def read(chat, count=5, port=None, source='auto', max_rows=200):
    if not 1 <= count <= 20 or not count <= max_rows <= 500:
        raise ValueError('推文数量须为 1 到 20，查询上限为 500 条且不小于推文数')
    if not chat.strip():
        raise ValueError('请指定完整会话名称')
    api = LocalAPI(port)
    entry = resolve(api.get('sessions', {'keyword':chat, 'limit':100})['sessions'],chat)
    identity = entry['username']
    name = entry.get('displayName') or chat
    params = dict(talker=identity, media=0, offset=0, limit=max_rows,
                  enough=lambda batch: len(select(records.from_json(batch)[1], count)) == count)
    result=api.get('messages',params)
    if result.get('talker')!=identity:
        raise ValueError('消息不属于指定会话')
    batch=result.get('messages')
    if not isinstance(batch,list):
        raise ValueError('本机消息接口返回了无效结果')
    rows=[]
    for raw in batch:
        for row in records.from_json([raw])[1]:
            if row.get('forwarded'):
                row['time']=records.stamp(raw.get('createTime')) or row['time']
            rows.append(row)
    selected=select(rows,count)
    warnings=[]
    if len(selected)<count:
        warnings.append(f'检查 {len(batch)} 条消息，找到 {len(selected)} 篇不同文章，目标 {count} 篇')
        if result.get('hasMore'):
            warnings.append('仍有更早的时段未核对')
        warnings.append('只含卡片摘要且没有网址时无法下载正文')
    return 'weflow',identity,name,selected,warnings

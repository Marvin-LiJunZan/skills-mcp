"""Read public WeChat player declarations as data, without evaluating JavaScript."""
from __future__ import annotations
from collections import defaultdict
from html import unescape
import re
from urllib.parse import urlsplit

import mpvideo

_TABLE = re.compile(r'''(?<![\w$])["']?(?:mp_video_trans_info|mpVideoTransInfo)["']?\s*[:=]\s*\[''')
_OWNER = re.compile(r'''(?<![\w$])["']?(?:vid|video_id|mpvid|mp_vid|mp_video_id|videoId)["']?\s*:\s*(?:JsDecode\s*\(\s*)?['"](wxv_[a-zA-Z0-9_-]{1,96})['"]''')
_URL = re.compile(r'''(?<![\w$])["']?(?:url|video_url|play_url)["']?\s*:\s*(?:JsDecode\s*\(\s*)?['"]([^"'<> \r\n]{1,8192})['"]''')
_METRIC = re.compile(r'''(?<![\w$])["']?(width|height|filesize|file_size|video_quality_level|bitrate)["']?\s*:\s*['"]?([0-9]{1,11})(?![0-9])''')
_CDN = re.compile(r'/[A-Za-z0-9_/-]{1,260}\.f[0-9]{1,8}\.mp4$',re.I)
_ESCAPE = re.compile(r'\\(?:x([a-f0-9]{2})|u([a-f0-9]{4}))',re.I)


def _unescape(value):
    value = _ESCAPE.sub(lambda m: chr(int(m[1] or m[2],16)),value)
    value = unescape(unescape(value.replace('\\/','/')))
    if value.startswith('//'):
        value='https:'+value
    elif value.startswith('http://'):
        value='https://'+value[7:]
    if any(ord(c)<33 or c in '<>"\'\\' for c in value):
        return ''
    return value


def _objects(text,start):
    """Only complete top-level entries of a bounded rendition array."""
    stack=['[']
    quote=''
    escaped=False
    records=[]
    begin=None
    for pos in range(start,min(len(text),start+256*1024)):
        c=text[pos]
        if quote:
            if escaped:
                escaped=False
            elif c=='\\':
                escaped=True
            elif c==quote:
                quote=''
            continue
        if c in '"\'\x60':
            quote=c
        elif c in '[{':
            if len(stack)>=16:
                return []
            if len(stack)==1 and c=='{':
                begin=pos
            stack.append(c)
        elif c in ']}':
            if not stack or stack.pop()!=('[' if c==']' else '{'):
                return []
            if not stack:
                return records
            if len(stack)==1 and c=='}' and begin is not None:
                if len(records)>=64:
                    return []
                records.append(text[begin:pos+1])
                begin=None
    return []


def renditions(scripts):
    groups={}
    owners=defaultdict(set)
    budget=8*1024*1024
    tables=0
    for raw in scripts:
        if budget<=0 or tables>=48:
            break
        if not raw:
            continue
        script=raw[:budget]
        budget-=len(script)
        if 'mp_video_trans_info' not in script and 'mpVideoTransInfo' not in script:
            continue
        for marker in _TABLE.finditer(script):
            tables+=1
            if tables>48:
                break
            context=script[max(0,marker.start()-1800):marker.start()]
            # Never reuse a VID from a preceding, already closed player.
            owner_context=context[max(context.rfind('{'),context.rfind('}'),context.rfind(';'))+1:]
            owner_ids=set(_OWNER.findall(owner_context))
            for obj in _objects(script,marker.end()):
                match=_URL.search(obj)
                if not match:
                    continue
                url=_unescape(match[1])
                if not mpvideo.supported(url) or not _CDN.fullmatch(urlsplit(url).path):
                    continue
                key=mpvideo.video_id(url)
                metrics={k:int(v) for k,v in _METRIC.findall(obj)}
                area=metrics.get('width',0)*metrics.get('height',0)
                score=(area, metrics.get('video_quality_level',0), metrics.get('bitrate',0),
                       metrics.get('filesize',metrics.get('file_size',0)))
                if len(groups)>=48 and key not in groups:
                    continue
                choices=groups.setdefault(key,{})
                if len(choices)<24:
                    choices[url]=score
                owners[key].update(owner_ids | set(_OWNER.findall(obj)))
    return [(key,owners[key],sorted(urls,key=urls.get,reverse=True)) for key,urls in groups.items()]


def attach(items, scripts):
    """Prefer an explicit player match. Never guess the order of ambiguous clips."""
    players=[x for x in items if x.get('type')=='视频'
             and (x.get('native') or x.get('id','').startswith('wxv_') or mpvideo.supported(x.get('url','')))]
    if not players:
        return
    options=renditions(scripts)
    if not options:
        return
    for player in players:
        vid=player.get('id','')
        known=mpvideo.video_id(player['url']) if player.get('url') else None
        matches=[]
        for key,owners,ordered in options:
            if known and known!=key or owners and vid and vid not in owners:
                continue
            if (known==key or (vid and vid in owners) or
                (vid and key.rsplit('/',1)[-1].split('.')[0]==vid) or
                (len(options)==len(players)==1 and not owners)):
                matches.append(ordered)
        if len(matches)!=1:
            player['ambiguous_native']=True
            continue
        links=list(dict.fromkeys(matches[0]+[player.get('url','')]+player.get('alternates',[])))
        player.update(url=links[0],alternates=[u for u in links[1:] if u],
                      via='mp_video_trans_info')

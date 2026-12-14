"""Public mpvideo.qpic.cn streams. Adapted from huige-opc/butterfly-article-dl/wxdl.py.
Copyright (c) 2026 huige-opc. MIT. See ../references/butterfly-article-dl-LICENSE.txt.
No proxy interception, cookies, external parsers, or private sessions.
"""
from __future__ import annotations

import re
import time
from urllib.parse import urlsplit

import requests

CHUNK = 1024 * 1024
RANGE = re.compile(r'bytes (\d+)-(\d+)/(\d+)')


class VideoError(ValueError):
    pass


def supported(url):
    try:
        p = urlsplit(url)
        return (p.scheme == 'https' and p.hostname == 'mpvideo.qpic.cn'
                and p.port in (None, 443) and '@' not in p.netloc and '\\' not in url
                and p.path.lower().endswith('.mp4'))
    except ValueError:
        return False


def video_id(url):
    p = urlsplit(url)
    if not supported(url):
        return p.netloc + p.path
    return re.sub(r'\.f\d+\.', '.', p.path, count=1)


def format_rank(url):
    match = re.search(r'\.f(\d+)\.', urlsplit(url).path) if supported(url) else None
    return int(match[1]) if match else 0


def variants(urls):
    groups = {}
    for url in urls:
        group = groups.setdefault(video_id(url), [])
        if url not in group:
            group.append(url)
    return {key:sorted(group, key=format_rank, reverse=True) for key,group in groups.items()}


def attach_streams(items, streams):
    """Associate a rendition with a player only if the match is unambiguous."""
    videos = [x for x in items if x['type'] == '视频']
    available = variants([x['url'] for x in videos if x.get('url')] + list(streams))
    for v in videos:
        if v.get('url'):
            options = available.get(video_id(v['url']), [v['url']])
            if v.get('via')=='mp_video_trans_info':
                # Format IDs are not an ordered quality scale. Keep the order
                # selected from declared dimensions, quality and size.
                options = list(dict.fromkeys([v['url']] + v.get('alternates', []) + options))
            fallbacks = list(dict.fromkeys(options[1:] + v.get('alternates', [])))
            v.update(url=options[0], alternates=[o for o in fallbacks if o != options[0]])
    for v in videos:
        if v.get('url'):
            available.pop(video_id(v['url']), None)
    for v in videos:
        if v.get('url') or not v.get('id'):
            continue
        exact = [key for key in available if v['id'] == key.rsplit('/',1)[-1].split('.')[0]]
        if len(exact) == 1:
            opt = available.pop(exact[0])
            v.update(url=opt[0], alternates=opt[1:])
    missing = [v for v in videos if not v.get('url')]
    if len(missing) == len(available) == 1 and not missing[0].get('ambiguous_native'):
        opts = next(iter(available.values()))
        missing[0].update(url=opts[0], alternates=opts[1:])
    # A page can preload a different player, ad or playlist. Unmatched
    # network responses must never be attributed to the requested article.


def download(url, target, limit, session=None):
    """Write bounded ranges consecutively. Never append a 200 response to a partial file."""
    if not supported(url):
        raise VideoError('非微信公众号 MP4 地址')
    s = session or requests.Session()
    headers = {'Referer': 'https://mp.weixin.qq.com/', 'Accept-Encoding':'identity'}
    start = 0
    total = None
    # Longer HD clips can take several minutes even on a healthy CDN connection.
    # Reserve extra time only after the server has declared a valid media size.
    started = time.monotonic()
    deadline = started + 240
    etag = None
    attempts = 0
    try:
        with target.open('wb') as f:
            while total is None or start < total:
                end = min(start + CHUNK, total or limit) - 1
                if time.monotonic() > deadline or start > limit or attempts > 1800:
                    raise VideoError('超过下载时长或分片数限制')
                headers['Range'] = f'bytes={start}-{end}'
                for retry in range(3):
                    attempts += 1
                    try:
                        with s.get(url, headers=headers, timeout=(5,18), stream=True, allow_redirects=False) as r:
                            if r.status_code in (429, 500, 502, 503, 504):
                                raise requests.ConnectionError('临时网络错误')
                            if r.status_code not in (200, 206):
                                raise VideoError(f'媒体返回 HTTP {r.status_code}')
                            if 'text/' in r.headers.get('Content-Type', '').lower():
                                raise VideoError('视频地址返回文本')
                            if r.headers.get('Content-Encoding','identity') != 'identity':
                                raise VideoError('视频分片编码异常')
                            current_tag = r.headers.get('ETag')
                            if etag and current_tag and etag != current_tag:
                                raise VideoError('下载时视频版本发生变化')
                            etag = etag or current_tag
                            if r.status_code == 206:
                                part = RANGE.fullmatch(r.headers.get('Content-Range',''))
                                if not part:
                                    raise VideoError('响应没有有效的字节范围')
                                lo, hi, size = map(int, part.groups())
                                if lo != start or hi < lo or hi > end or hi >= size:
                                    raise VideoError('分片位置不连续')
                                expected = hi - lo + 1
                            else:
                                if start != 0:
                                    raise VideoError('服务器忽略续传范围')
                                size = expected = int(r.headers.get('Content-Length',0))
                            if not 0 < size <= limit or total is not None and size != total:
                                raise VideoError('资源大小无效、已变化或超过限制')
                            if total is None:
                                deadline = started + min(1200, 240 + size / (512 * 1024))
                            total = size
                            f.seek(start)
                            f.truncate()
                            n = 0
                            for chunk in r.iter_content(128*1024):
                                n += len(chunk)
                                if n > expected or time.monotonic() > deadline:
                                    raise VideoError('分片异常或超时')
                                f.write(chunk)
                            if n != expected:
                                raise requests.ConnectionError('分片不完整')
                            start += n
                            break
                    except requests.RequestException as error:
                        if retry == 2:
                            raise VideoError('视频分片下载失败') from error
                        time.sleep(0.25 * (retry + 1))
    finally:
        if session is None:
            s.close()

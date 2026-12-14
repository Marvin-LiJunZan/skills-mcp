"""Read public Weixin articles. Never attach to the user's browser or send chat data."""
from __future__ import annotations

import html
import json
import os
import re
import subprocess
import time
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urljoin, urlsplit, urlunsplit

import requests
from lxml import html as dom
from PIL import Image
import mpvideo
import native_video
import public_streams
import res_bridge
import wx_channels

MP = 'mp.weixin.qq.com'
CDNS = ('qpic.cn', 'qlogo.cn', 'wxapp.tc.qq.com', 'video.qq.com',
        'v.qq.com', 'gtimg.com', 'res.wx.qq.com', 'weixin.qq.com', 'wx.qq.com')
LINK = re.compile(r"""https?://(?:mp\.weixin\.qq\.com/s(?:/|\?)|(?:www\.)?weixin\.qq\.com/sph/|channels\.weixin\.qq\.com/web/pages/feed\?)[A-Za-z0-9._~:/?#@!$&*+,;=%-]+""", re.I)
HARD_LIMIT = 512 * 1024 * 1024


class Unavailable(Exception):
    pass


def clean(s):
    return html.unescape(html.unescape(s)).replace('\\/', '/').replace('\\x26', '&').replace('\\u0026', '&')


def links(s):
    """Keep public article identifiers, never forward private query credentials."""
    found = {}
    for raw in LINK.findall(clean(s)):
        try:
            p = urlsplit(raw.rstrip('.,;!?'))
            if p.hostname == MP:
                if p.path not in ('/s', '/s/') and not re.fullmatch(r'/s/[a-zA-Z0-9_-]+', p.path):
                    continue
                params = [(k, v) for k, v in parse_qsl(p.query)
                          if k in {'__biz', 'mid', 'idx', 'sn', 'itemidx', 'appmsgid', 'album_id'}]
                if p.path in ('/s', '/s/') and not params:
                    continue
                query = dict(parse_qsl(p.query))
                kind = query.get('t')
                if kind in ('pages/image_detail','pages/video_detail','pages/video_detail_new'):
                    params.append(('t',kind))
                    if kind.startswith('pages/video_detail'):
                        params.extend((k,query[k]) for k in ('vid','vidsn')
                                      if re.fullmatch(r'[A-Za-z0-9_-]{1,100}',query.get(k,'')))
                if p.path.startswith('/s/') and len(p.path) > 3:
                    params = []
                url = urlunsplit(('https', MP, p.path, urlencode(sorted(params)), ''))
            elif p.hostname == 'channels.weixin.qq.com':
                url = wx_channels.feed_link(urlunsplit(('https', p.hostname, p.path, p.query, '')))
                if not url:
                    continue
            else:
                if not wx_channels.SHARE.fullmatch('https://weixin.qq.com' + p.path):
                    continue
                url = 'https://weixin.qq.com' + p.path
            found[url] = None
        except ValueError:
            continue
    return list(found)


def allowed(url, *, page=False):
    try:
        p = urlsplit(url)
        host = p.hostname or ''
        return (p.scheme == 'https' and p.port in (None, 443)
                and not p.username and not p.password and '\\' not in url
                and (host == MP or (not page and any(host == d or host.endswith('.'+d) for d in CDNS))))
    except ValueError:
        return False


def resource(value):
    url = urljoin('https://' + MP + '/', clean(value or '').strip())
    if url.startswith('http://'):
        url = 'https://' + url[7:]
    return url if value and allowed(url) else ''


def retrieve(url, target, *, page=False, limit=HARD_LIMIT, session=None):
    """Stream a single public resource, with limits on every redirect and body."""
    session = session or requests.Session()
    headers = {'Accept-Language': 'zh-CN,zh;q=0.9'}
    if not page:
        headers['Referer'] = 'https://mp.weixin.qq.com/'
    deadline = time.monotonic() + (30 if page else 120)
    for _ in range(5):
        if not allowed(url, page=page):
            raise Unavailable('资源地址超出允许范围')
        if 'captcha' in urlsplit(url).path:
            raise Unavailable('微信要求人工验证')
        with session.get(url, headers=headers, stream=True, timeout=(6, 15), allow_redirects=False) as r:
            if r.is_redirect:
                url = urljoin(url, r.headers['Location'])
                continue
            if r.status_code not in (200, 206):
                raise Unavailable('HTTP ' + str(r.status_code))
            length = int(r.headers.get('Content-Length', '0'))
            if length > limit:
                raise Unavailable('超过单个资源大小上限')
            if r.status_code == 206 and r.headers.get('Content-Range') != f'bytes 0-{length-1}/{length}':
                raise Unavailable('服务器只返回了视频片段')
            count = 0
            with target.open('wb') as f:
                for chunk in r.iter_content(128 * 1024):
                    count += len(chunk)
                    if count > limit or time.monotonic() > deadline:
                        raise Unavailable('下载超时或超过资源上限')
                    f.write(chunk)
            if not count or (length and not r.headers.get('Content-Encoding') and count != length):
                raise Unavailable('下载不完整')
            return
    raise Unavailable('重定向次数过多')


def check_video(path):
    with path.open('rb') as f:
        head = f.read(64)
    if len(head) < 12 or head[4:8] != b'ftyp':
        raise Unavailable('播放器页或无效视频')
    exe = public_streams.ffmpeg()
    proc = subprocess.run([exe, '-nostdin', '-hide_banner', '-loglevel', 'info', '-xerror',
                           '-protocol_whitelist', 'file', '-f', 'mov', '-i', str(path),
                           '-map', '0:v:0', '-map', '0:a:0?', '-progress', 'pipe:1',
                           '-nostats', '-f', 'null', '-'],
                          timeout=300, capture_output=True,
                          creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    if proc.returncode or not re.search(rb'(?m)^frame=\s*[1-9]', proc.stdout) or b'progress=end' not in proc.stdout:
        raise Unavailable('视频未通过完整解码检查')
    info = proc.stderr.decode('utf-8', errors='replace').split('Output #')[0]
    dur = re.search(r'Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)',info)
    dim = re.search(r'(?m)Video:\s*(\w+).*?\b(\d{2,6})x(\d{2,6})\b', info)
    details = {'verified': 'full_decode', 'audio': 'Audio:' in info}
    if dur:
        details['duration_seconds'] = round(float(dur[3])+int(dur[2])*60+int(dur[1])*3600,3)
    if dim:
        details.update(codec=dim[1], width=int(dim[2]), height=int(dim[3]))
    return details


def save_media(url, folder, stem, video, fetch=retrieve, details=None, *, transfer=None):
    temp = folder / (stem + '.part')
    if transfer is None and fetch is retrieve:
        transfer = res_bridge.download
    fallback_errors = (Unavailable, ValueError, OSError, subprocess.SubprocessError)
    try:
        expected = None
        metadata = None
        if video and public_streams.is_playlist(url):
            transferred = 0
            def segment(src, path, limit):
                nonlocal transferred
                if transfer:
                    try:
                        transfer(src, path, limit, None)
                        transferred += 1
                        return
                    except fallback_errors:
                        path.unlink(missing_ok=True)
                fetch(src, path, limit=limit)
            try:
                segments, expected = public_streams.download(url, temp, fetch, allowed, HARD_LIMIT,
                                                            fetch_segment=segment)
            except public_streams.StreamError as error:
                raise Unavailable(str(error)) from error
            if details is not None:
                details.update(downloader='hls', segments=segments)
                if transferred:
                    details.update(segment_downloader=res_bridge.VERSION, res_transfers=transferred)
        elif video:
            if not allowed(url):
                raise Unavailable('非许可视频来源')
            if transfer:
                try:
                    metadata = transfer(url, temp, HARD_LIMIT, check_video)
                except fallback_errors:
                    temp.unlink(missing_ok=True)
                    if details is not None:
                        details['res_fallback'] = True
            if metadata is None:
                if mpvideo.supported(url) and fetch is retrieve:
                    try:
                        mpvideo.download(url, temp, HARD_LIMIT)
                    except mpvideo.VideoError as error:
                        raise Unavailable(str(error)) from error
                    if details is not None:
                        details['downloader'] = 'butterfly-article-dl/range'
                else:
                    fetch(url, temp, limit=HARD_LIMIT)
                    if details is not None:
                        details['downloader'] = 'http'
        else:
            fetch(url, temp, limit=32*1024*1024)
        if video:
            if not metadata or metadata.get('verified') != 'full_decode':
                metadata = check_video(temp)
            if expected and abs(metadata.get('duration_seconds',0)-expected) > max(1,expected*0.025):
                raise Unavailable('合并后的视频时长与播放列表不一致')
            if details is not None:
                details.update(metadata)
            suffix = '.mp4'
        else:
            with Image.open(temp) as im:
                suffix = {'JPEG': '.jpg', 'PNG': '.png', 'WEBP': '.webp',
                          'GIF': '.gif', 'AVIF': '.avif', 'BMP': '.bmp'}.get(im.format)
                if not suffix or im.width * im.height > 80_000_000:
                    raise Unavailable('图片格式或尺寸异常')
                im.verify()
        final = folder / (stem + suffix)
        temp.replace(final)
        return final.name
    finally:
        temp.unlink(missing_ok=True)


def parse_page(source, *, original=None):
    if wx_channels.verification_page(source):
        raise Unavailable('微信要求人工验证')
    tree = dom.fromstring(source)
    def first(xpath):
        vals = tree.xpath(xpath)
        return ' '.join(str(vals[0]).split()) if vals else ''
    title = first('//*[@id="activity-name"]//text()[normalize-space()]') or first('//meta[@property="og:title"]/@content') or first('//title/text()')
    author = first('//*[@id="js_name"]//text()[normalize-space()]') or first('//meta[@property="og:article:author"]/@content')
    nodes = tree.xpath('//*[@id="js_content"] | //article[@id="js_article_content"]')
    if not nodes:
        msg = ' '.join(tree.text_content().split())
        if any(k in msg for k in ['验证', '环境异常', '验证码', 'captcha']):
            raise Unavailable('微信要求人工验证')
        if any(k in msg for k in ['已被删除', '已删除', '已被发布者删除', '已停止访问']):
            raise Unavailable('推文已删除或停止访问')
        if not tree.xpath('//video|//mp-video|//*[@id="js_mp_video_container"]|//*[@id="js_video_player"]'):
            raise Unavailable('没有可确认的正文，可能需要在微信内打开')
        nodes = [tree]
    body, media = [], []
    def add(kind, url='', identity=''):
        i = len(media)
        media.append({'type': kind, 'url': url, 'id': identity[:100]})
        body.append(f'\n{{{{WX_ASSET_{i}}}}}\n')
    def walk(node):
        tag = node.tag
        if not isinstance(tag, str) or tag in ('script', 'style', 'template', 'noscript', 'svg'):
            return
        if tag in ('img', 'amp-img'):
            raw = node.get('data-src') or node.get('data-original') or node.get('src')
            if raw and not raw.startswith('data:'):
                add('图片', resource(raw))
            return
        if ('videosnap' in tag or 'finder' in tag or node.get('data-finder-feedid') or
                (tag in ('a','iframe') and wx_channels.card_params(node).get('url'))):
            direct = next((u for u in (resource(node.get(k)) for k in ('data-mp4-url','data-video-url'))
                           if u and (mpvideo.supported(u) or public_streams.is_playlist(u))), '')
            if direct:
                add('视频', direct)
                media[-1]['via'] = 'videosnap_public_media'
                return
            add('视频号', identity=node.get('data-finder-feedid', ''))
            media[-1]['profile'] = wx_channels.card_params(node)
            if tag == 'a' and node.text_content().strip():
                body.append(node.text_content().strip())
            return
        if tag in ('video', 'mp-video', 'mpvideo', 'iframe', 'mp-common-video') or node.get('id') == 'js_mp_video_container':
            values = [node.get(k,'') for k in ('data-video-url', 'data-mp4-url', 'data-src', 'src')]
            values += node.xpath('.//source/@src | .//source/@data-src | .//video/@src')
            urls = [resource(v) for v in values if v and not v.startswith(('blob:', 'data:'))]
            candidates = list(dict.fromkeys(v for v in urls if v and
                              (urlsplit(v).path.lower().endswith(('.mp4','.m3u8')) or
                               (tag == 'video' and 'player' not in urlsplit(v).path))))
            raw = next((v for v in values if v), '')
            vid = node.get('data-mpvid') or node.get('data-vid') or node.get('vid') or ''
            if tag == 'iframe' and not (vid or re.search('video|videoplayer|player|vid=',raw,re.I)):
                return
            if not vid:
                vid = dict(parse_qsl(urlsplit(clean(raw)).query)).get('vid', '')
            add('视频', candidates[0] if candidates else '', vid)
            if (node.get('data-mpvid') or tag in ('mp-common-video','mp-video','mpvideo')
                    or node.get('id') == 'js_mp_video_container'):
                media[-1]['native'] = True
            if len(candidates)>1:
                media[-1]['alternates']=candidates[1:]
            return
        block = tag in ('br', 'p', 'li', 'ul', 'section', 'div', 'tr', 'blockquote', 'pre', 'h1', 'h2', 'h3', 'h4')
        if block:
            body.append('\n')
        if tag == 'li':
            body.append('• ')
        if node.text:
            body.append(node.text)
        for child in node:
            walk(child)
            if child.tail:
                body.append(child.tail)
        if tag in ('td', 'th'):
            body.append('\t')
        if block:
            body.append('\n')
    walk(nodes[0])
    if not any(m['type'] in ('视频', '视频号') for m in media) and tree.xpath('//*[@id="js_mp_video_container"]|//*[@id="js_video_player"]'):
        add('视频')
        media[-1]['native'] = True
    native_video.attach(media,tree.xpath('//script[not(@src)]/text()'))
    if original and any(i['type']=='视频' and not i['url'] for i in media):
        # A hydrated page can discard its initial player declarations.
        native_video.attach(media,dom.fromstring(original).xpath('//script[not(@src)]/text()'))
    # Source elements in a public player can be removed during hydration.
    for m in media:
        if m['type'] != '视频' or m['url']:
            continue
        options=[]
        for payload in tree.xpath('//script[@type="application/ld+json"]/text()'):
            try:
                obj = json.loads(payload)
            except (ValueError, RecursionError):
                continue
            for card in (obj if isinstance(obj,list) else [obj]):
                if not isinstance(card,dict) or card.get('@type') != 'VideoObject':
                    continue
                src = card.get('contentUrl')
                src = resource(src) if isinstance(src,str) and src.startswith('https://') else ''
                if src and urlsplit(src).path.lower().endswith(('.mp4','.m3u8')):
                    options.append(src)
        if len(options)==1 and sum(a['type']=='视频' for a in media)==1:
            m['url']=options[0]
    text = '\n\n'.join(line.strip() for line in ''.join(body).replace('\xa0', ' ').splitlines() if line.strip())
    if not text and not media:
        raise Unavailable('文章没有可读内容')
    return title, author, text, media


def launch_browser(pw, *, visible=False):
    """Try installed browsers with a fresh, disposable profile each time."""
    from playwright.sync_api import Error as BrowserError
    options = []
    if os.name == 'nt':
        for channel, path in [('chrome', 'Google/Chrome/Application/chrome.exe'),
                              ('msedge', 'Microsoft/Edge/Application/msedge.exe')]:
            if any(os.environ.get(k) and (Path(os.environ[k]) / path).is_file()
                   for k in ('ProgramFiles', 'ProgramFiles(x86)', 'LOCALAPPDATA')):
                options.append(channel)
    if not options or Path(pw.chromium.executable_path).is_file():
        options.append(None)
    attempted = []
    for channel in options:
        try:
            return pw.chromium.launch(headless=not visible, channel=channel, timeout=20000)
        except BrowserError:
            attempted.append(channel or 'chromium')
    raise Unavailable('无法在独立临时目录中启动 ' + '、'.join(attempted)
                      + '。请检查浏览器安装和临时目录权限，再运行 video-check。')


def browser_article(url):
    """A fresh browser reads rendered public DOM and media offered by its player."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        browser = launch_browser(pw)
        try:
            page = browser.new_page(locale='zh-CN', accept_downloads=False, service_workers='block')
            page.set_default_timeout(2000)
            def route_request(route):
                req = route.request
                if req.method in ('GET', 'HEAD', 'OPTIONS') and allowed(req.url):
                    route.continue_()
                else:
                    route.abort()
            page.context.route('**/*', route_request)
            streams = media_events(page)
            result = page.goto(url, wait_until='domcontentloaded', timeout=22000)
            if 'captcha' in urlsplit(page.url).path or '安全验证' in page.title():
                raise Unavailable('微信要求人工验证')
            if not allowed(page.url, page=True) or not result or result.status != 200:
                raise Unavailable('文章页面不可用')
            return page_contents(page, result, streams)
        finally:
            browser.close()


def media_events(page):
    streams = {}
    def response(r):
        if r.status in (200, 206) and allowed(r.url) and (
                mpvideo.supported(r.url) or public_streams.is_playlist(r.url) or 'video/mp4' in r.headers.get('content-type', '') or
                (r.request.resource_type == 'media' and '.mp4' in urlsplit(r.url).path)):
            if len(streams) < 48:
                streams.setdefault(urlsplit(r.url).path, r.url)
    page.on('response', response)
    return streams


def page_contents(page, result, streams):
    page.wait_for_timeout(650)
    rendered = page.content()
    original = None
    if 'mp_video_trans_info' not in rendered and 'mpVideoTransInfo' not in rendered:
        try:
            if result and int(result.headers.get('content-length','0')) <= 12 * 1024 * 1024:
                raw = result.body()
                if len(raw) <= 12 * 1024 * 1024 and (b'mp_video_trans_info' in raw or b'mpVideoTransInfo' in raw):
                    original = raw.decode('utf-8',errors='replace')
        except Exception:
            pass
    title, author, text, items = parse_page(rendered, original=original)
    # Load public embedded players only. No redirects to login or interaction with challenges.
    players = page.locator('#js_content video, #js_content iframe.video_iframe, #js_content iframe[data-mpvid], #js_content mp-video, #js_mp_video_container, #js_content .wx_video_play_opr')
    for i in range(min(players.count(), 12)):
        player = players.nth(i)
        try:
            player.scroll_into_view_if_needed(timeout=1200)
            player.evaluate("e => {if (e.tagName==='VIDEO'){e.muted=true;e.play().catch(()=>{})}}")
        except Exception:
            continue
    for frame in page.frames[:12]:
        if not allowed(frame.url):
            continue
        try:
            frame.evaluate("""() => {for (const e of document.querySelectorAll('video')) {
                e.muted=true; e.play().catch(()=>{})
            }}""")
        except Exception:
            continue
    if any(m['type'] == '视频' for m in items) or players.count():
        count = -1
        stable = 0
        for _ in range(20):
            page.wait_for_timeout(600)
            stable = stable + 1 if count == len(streams) else 0
            count = len(streams)
            if count and stable >= 5:
                break
    for frame in page.frames[:12]:
        if not allowed(frame.url):
            continue
        try:
            for v in frame.locator('video').evaluate_all('nodes => nodes.map(e=> e.currentSrc || e.src)'):
                if v and allowed(v) and urlsplit(v).path.lower().endswith(('.mp4','.m3u8')):
                    streams.setdefault(urlsplit(v).path, v)
        except Exception:
            continue
    mpvideo.attach_streams(items, streams.values())
    return title or page.title(), author, text, items


def wxmp_article(url, *, fixture=None):
    """Use wxmp's exact article and player IDs. Never infer by video order."""
    payload, raw = wx_channels.fetch(url, fixture=fixture)
    content = payload.get('content') or {}
    details = payload.get('content_details') or []
    normalized = next((d['data'].get('html') for d in details if d.get('type') == 'article'
                       and d.get('key') == content.get('id') and isinstance(d.get('data'),dict)), '')
    if normalized and isinstance(normalized,str):
        source = '<div id="js_content">' + normalized + '</div>'
    else:
        source = raw
    if not source:
        raise wx_channels.ChannelError('没有正文')
    try:
        title, author, text, items = parse_page(source, original=raw if normalized else None)
    except Unavailable as e:
        if '验证' in str(e):
            raise wx_channels.Verification('微信要求人工验证') from e
        if not normalized or not raw:
            raise wx_channels.ChannelError('没有可确认的正文') from e
        title, author, text, items = parse_page(raw)
    # Some video posts keep the main player outside the article body.
    if (normalized and raw and not any(a['type'] in ('视频','视频号') for a in items)
            and ('js_mp_video_container' in raw or 'js_video_player' in raw)):
        try:
            outside = parse_page(raw)[3]
        except (Unavailable, dom.etree.ParserError):
            outside = []
        items.extend(a for a in outside if a['type'] in ('视频','视频号'))
    players = {}
    for detail in details:
        if detail.get('type') != 'video' or not isinstance(detail.get('data'),dict):
            continue
        video = detail['data']
        key = video.get('id','')
        if not re.fullmatch(r'wxmp:[a-zA-Z0-9_-]{1,100}', key) or detail.get('key') != key:
            continue
        choices = {}
        for v in [video, *(video.get('variants') or [])[:24]]:
            if not isinstance(v,dict) or v.get('video_id',key) != key or v.get('has_video') == 0:
                continue
            src = v.get('url')
            if not isinstance(src,str) or not mpvideo.supported(src):
                continue
            choices[src] = (int(v.get('width') or 0) * int(v.get('height') or 0),
                            int(v.get('bitrate') or 0), int(v.get('size') or 0))
        if choices:
            players[key[5:]] = sorted(choices,key=choices.get,reverse=True)
    for item in items:
        if item['type'] != '视频' or not item.get('native'):
            continue
        choices = players.get(item.get('id'))
        if choices:
            urls = list(dict.fromkeys(choices + [item.get('url')] + item.get('alternates',[])))
            item.update(url=urls[0],alternates=[s for s in urls[1:] if s],via=wx_channels.VERSION + '/wxmp')
    return (title or content.get('title',''), author or (payload.get('account') or {}).get('nickname',''),
            text, items)


def _read(url, result, reader, fetch):
    if not allowed(url, page=True):
        result['reader'] = wx_channels.VERSION + '/wxchannels'
        try:
            description, video = wx_channels.profile({'url':url})
        except wx_channels.ChannelError as e:
            raise Unavailable(str(e)) from e
        return '视频号', '', description, [video]
    if reader is None and fetch is retrieve and wx_channels.verified():
        result['reader'] = wx_channels.VERSION + '/wxmp'
        try:
            page = wxmp_article(url)
            # Keep the original rendered-player fallback for unresolved native videos.
            if not any(v['type']=='视频' and not v['url'] for v in page[3]):
                return page
            try:
                browser_items = browser_article(url)[3]
            except Exception:
                return page
            for item in page[3]:
                if item['type'] != '视频' or item['url'] or not item.get('id'):
                    continue
                matches = [v for v in browser_items if v['type']=='视频' and v.get('id') == item['id'] and v['url']]
                if len(matches)==1:
                    item.update(matches[0])
            return page
        except wx_channels.Verification as e:
            raise Unavailable(str(e)) from e
        except Unavailable:
            raise
        except (wx_channels.ChannelError, ValueError, KeyError, AttributeError, TypeError, dom.etree.ParserError):
            result['wxmp_fallback'] = True
    result['reader'] = 'provided' if reader else 'browser'
    return (reader or browser_article)(url)


def extract(url, folder, *, reader=None, fetch=retrieve, transfer=None):
    folder.mkdir(parents=True, exist_ok=True)
    result = dict(url=url, title='', author='', status='pending', files=[], missing=[])
    try:
        if url not in links(url):
            raise Unavailable('非公开推文链接')
        try:
            title, author, text, items = _read(url, result, reader, fetch)
        except Unavailable:
            raise
        except Exception:
            if not allowed(url, page=True):
                raise Unavailable('视频号详情获取失败')
            result['reader'] = 'http'
            temp = folder / 'source.part'
            try:
                fetch(url, temp, page=True, limit=12 * 1024 * 1024)
                title, author, text, items = parse_page(temp.read_text(encoding='utf-8', errors='replace'))
            finally:
                temp.unlink(missing_ok=True)
        result.update(title=title or '无标题推文', author=author)
        template = text
        markers = {}
        count = {'视频': 0, '图片': 0, '视频号': 0}
        saved = {}
        channel_cache = {}
        for i, asset in enumerate(items):
            kind, src = asset['type'], asset['url']
            count[kind] += 1
            label = kind + f'{count[kind]:02d}'
            try:
                if kind == '视频号':
                    if count[kind] > 12 or count['视频'] >= 12:
                        raise Unavailable('超过本批资源数量上限')
                    params = asset.get('profile') or {}
                    key = tuple(sorted(params.items()))
                    if key not in channel_cache:
                        try:
                            channel_cache[key] = wx_channels.profile(params)[1]
                        except wx_channels.ChannelError as e:
                            channel_cache[key] = str(e)
                    asset = channel_cache[key]
                    if isinstance(asset,str):
                        raise Unavailable(asset)
                    kind, src = '视频', asset['url']
                    count[kind] += 1
                if not src:
                    raise Unavailable('播放器没有可用的公开地址' if kind == '视频' else '无公开图片地址')
                if (kind, src) not in saved:
                    if count[kind] > (12 if kind == '视频' else 150):
                        raise Unavailable('超过本批资源数量上限')
                    options = [src, *asset.get('alternates', [])[:2]]
                    for choice in options:
                        details = {}
                        try:
                            name = save_media(choice, folder, label, kind == '视频', fetch, details,
                                              transfer=transfer)
                            if kind == '视频' and mpvideo.format_rank(choice):
                                details['format'] = 'f' + str(mpvideo.format_rank(choice))
                            if kind == '视频' and asset.get('via'):
                                details['discovery'] = asset['via']
                            break
                        except (Unavailable, requests.RequestException):
                            if choice == options[-1]:
                                raise
                    result['files'].append({'type': kind, 'name': name, 'bytes': (folder / name).stat().st_size, **details})
                    saved[kind, src] = name
                name = saved[kind, src]
                rendered = ('!' if kind == '图片' else '') + f'[{label}]({name})'
            except Exception as exc:
                why = str(exc) if isinstance(exc, Unavailable) else type(exc).__name__
                result['missing'].append(f'{label} · {why}')
                rendered = f'〔{label} · {why}〕'
            markers[i] = rendered
            if '{{WX_ASSET_%d}}' % i not in template:
                template += '\n\n' + rendered
        pattern = r'\{\{WX_ASSET_(\d+)\}\}'
        body = re.sub(pattern, lambda m: markers.get(int(m[1]), ''), template)
        plain = re.sub(pattern, '', text)
        plain = re.sub(r'\n{3,}', '\n\n', plain).strip()
        (folder / '文案.txt').write_text(plain, encoding='utf-8')
        result.update(chars=len(plain), status='partial' if result['missing'] else 'ok')
    except Exception as exc:
        msg = str(exc) if isinstance(exc, Unavailable) else type(exc).__name__
        result['missing'].append(msg)
        body = '未提取正文。' + msg
    (folder / '原文.md').write_text(
        f"# {result['title'] or '待提取'}\n\n{result['author']}\n\n[原始链接]({url})\n\n{body}\n",
        encoding='utf-8')
    (folder / '结果.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    return result

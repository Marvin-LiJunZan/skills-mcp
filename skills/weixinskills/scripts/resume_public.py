"""Resume only the failed public article URLs in a selected, existing local batch."""
from __future__ import annotations
import json
import re
import time
from contextlib import contextmanager
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
from lxml import html as dom
import articles
import records


def identity(url):
    """No tracking fields, title guessing or partial URL matches."""
    canonical=articles.links(url)
    if not articles.allowed(url,page=True) or len(canonical)!=1:
        return None
    parts=urlsplit(url)
    if re.fullmatch(r'/s/[a-zA-Z0-9_-]+',parts.path):
        return (parts.path,)
    if parts.path not in ('/s','/s/'):
        return None
    params=parse_qs(parts.query)
    if any(len(params.get(k,[]))!=1 for k in ('__biz','mid','idx','sn')):
        return None
    return tuple(params[k][0] for k in ('__biz','mid','idx','sn'))


def pending(home,batch):
    if not re.fullmatch('[a-f0-9]{16}(?:_retry_[a-f0-9]{6})?',batch):
        raise ValueError('批次编号格式不正确')
    parent=(home/'batches').resolve()
    choices=list(parent.glob('*_'+batch))
    if len(choices)!=1 or choices[0].is_symlink() or choices[0].resolve().parent!=parent:
        raise ValueError('没有找到唯一的本地批次')
    original=choices[0]
    manifest=original/'manifest.json'
    if manifest.is_symlink() or manifest.stat().st_size>6*1024*1024:
        raise ValueError('批次清单不可用')
    obj=json.loads(manifest.read_text(encoding='utf8'))
    if not obj.get('id','').startswith(batch[:16]):
        raise ValueError('清单与批次不一致')
    urls=[]
    for item in obj['articles'][:20]:
        url=item['url']
        if (item.get('status')=='pending' and not item.get('files') and identity(url) and
            articles.links(url)==[url] and url not in urls):
            urls.append(url)
    return obj.get('chat') or '公众号文章',urls


def exported_reader(directory,urls):
    """Only explicitly designated HTML. Never execute page scripts or follow local file links."""
    directory=directory.expanduser().resolve(strict=True)
    if not directory.is_dir():
        raise ValueError('请指定已经导出公开文章的文件夹')
    matches={}
    wanted={identity(url) for url in urls}
    budget=80*1024*1024
    for path in directory.iterdir():
        if path.suffix.lower() not in ('.htm','.html') or path.is_symlink() or not path.is_file():
            continue
        size=path.stat().st_size
        if not 0<size<=min(budget,12*1024*1024):
            continue
        budget-=size
        raw=path.read_text(encoding='utf-8-sig',errors='replace')
        try:
            tree=dom.fromstring(raw)
        except (ValueError,dom.etree.ParserError):
            continue
        claimed=tree.xpath('//link[@rel="canonical"]/@href | //meta[@property="og:url"]/@content')
        identities={identity(u) for u in claimed if identity(u)}
        if len(identities)!=1 or not identities.issubset(wanted):
            continue
        key=next(iter(identities))
        if key in matches:
            raise ValueError('同一原文有多个本地版本，请只保留一个供本次读取')
        matches[key]=raw
    def read(url):
        raw=matches.get(identity(url))
        if not raw:
            raise articles.Unavailable('未找到与原文标识一致的本地 HTML')
        try:
            return articles.parse_page(raw)
        except Exception as exc:
            raise articles.Unavailable('本地文件没有可确认的文章内容') from exc
    return read


@contextmanager
def manual_session(urls):
    """Opt-in only. Human completes any prompts in an ephemeral, separate browser."""
    from playwright.sync_api import sync_playwright, Error
    with sync_playwright() as pw:
        web=articles.launch_browser(pw,visible=True)
        try:
            context=web.new_context(locale='zh-CN',service_workers='block',accept_downloads=False)
            print('仅处理已选批次中的公开推文。请本人在独立浏览器完成必要验证，不要提供任何账号密码。',flush=True)
            def read(url):
                if url not in urls or not web.is_connected():
                    raise articles.Unavailable('已停止人工续取')
                page=None
                try:
                    page=context.new_page()
                    page.set_default_timeout(2200)
                    print(f'正在检查第 {urls.index(url)+1} / {len(urls)} 篇。若页面提示验证，请在该页完成。',flush=True)
                    result=page.goto(url,wait_until='domcontentloaded',timeout=30000)
                    until=time.monotonic()+180
                    while time.monotonic()<until and not page.is_closed():
                        try:
                            current=page.url
                            if (articles.allowed(current,page=True) and
                                urlsplit(current).path.startswith('/s') and
                                page.locator('#js_content, #js_article_content, #js_mp_video_container').count()):
                                exact=identity(url)==identity(current)
                                if not exact:
                                    sources=page.locator('link[rel="canonical"], meta[property="og:url"]').evaluate_all(
                                        "nodes => nodes.map(n=>n.href || n.content || '')")
                                    exact=any(identity(src)==identity(url) for src in sources)
                                if not exact:
                                    raise articles.Unavailable('页面与批次内的文章标识不一致')
                                streams=articles.media_events(page)
                                original=result if result and identity(result.url)==identity(url) else None
                                return articles.page_contents(page,original,streams)
                        except Error:
                            if page.is_closed():
                                break
                        page.wait_for_timeout(750)
                    raise articles.Unavailable('未确认原文，已跳过当前页')
                except articles.Unavailable:
                    raise
                except Exception as exc:
                    raise articles.Unavailable('未取得公开页面，原批次已保留') from exc
                finally:
                    if page and not page.is_closed():
                        try:
                            page.close()
                        except Error:
                            pass
            yield read
        finally:
            if web.is_connected():
                web.close()


def resume(home,args,archive):
    name,urls=pending(home,args.batch)
    if not urls or not (args.manual_browser or args.html_dir):
        return {'pending_articles':len(urls),'opened_browser':False,'contacted_external_service':False}
    if args.html_dir:
        reader=exported_reader(args.html_dir,urls)
        urls=[url for url in urls if matched(reader,url)]
        if not urls:
            raise ValueError('没有原文标识匹配且可读的 HTML，未改变原批次。')
        return save(home,name,urls,reader,archive,'verified-html')
    with manual_session(urls) as read:
        return save(home,name,urls,read,archive,'manual-browser')


def matched(reader,url):
    try:
        reader(url)
        return True
    except articles.Unavailable:
        return False


def save(home,name,urls,reader,archive,source):
    return archive(home,name,[records.message('','',u) for u in urls],[],
                   source=source,retry=True,extract=lambda u,path:articles.extract(u,path,reader=reader))

"""Offline install acceptance. Use a local article and generated test pattern only."""
import argparse
import json
import os
import re
import secrets
import struct
from pathlib import Path
import subprocess
import tempfile
import threading
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

import requests
from playwright.sync_api import sync_playwright
import articles
import public_streams
import res_bridge
import wx_channels


def channels_sample(url):
    # No usable media address in the DOM. The upstream parser must resolve this
    # JavaScript-built rendition list and associate it with the correct iframe.
    data = dict(title='解析验收',nick_name='示例作者',bizuin='DEMO',user_name='gh_demo',
                mid=101,idx=1,content_noencode='<p>本机合成样片</p><iframe data-mpvid="wxv101"></iframe>')
    script = ('<script>window.cgiDataNew = ' + json.dumps(data) +
              '; var base = "https://mpvideo.qpic.cn/test/clip.";' +
              'var videoPageInfos = [{video_id:"wxv101",mp_video_trans_info:[' +
              '{width:160,height:90,format_id:10004,url:base+"f10004.mp4"},' +
              '{width:320,height:180,format_id:10002,url:base+"f10002.mp4"}]}];</script>')
    return articles.wxmp_article(url,fixture='<html><body>'+script+'</body></html>')


def verify(work, browser=True, *, channels=False):
    root = Path(work)
    media = root / 'fixture'
    media.mkdir()
    def ff(*args):
        p = subprocess.run([public_streams.ffmpeg(), '-v','error','-nostdin',*args],
                           cwd=media, timeout=60, capture_output=True,
                           creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
        if p.returncode:
            raise RuntimeError('FFmpeg 无法生成验收样片')
    ff('-f','lavfi','-i','testsrc2=size=320x180:rate=15','-f','lavfi','-i','sine=frequency=440',
       '-t','3','-c:v','libx264','-g','15','-pix_fmt','yuv420p','-c:a','aac','clip.mp4')
    ff('-i','clip.mp4','-c','copy','-f','hls','-hls_time','1','-hls_list_size','0','vod.m3u8')
    (media/'master.m3u8').write_text('#EXTM3U\n#EXT-X-STREAM-INF:BANDWIDTH=400000\nvod.m3u8\n', encoding='ascii')
    html = ('<title>视频自检</title><div id="js_content"><p>本地验收样片</p>'
            '<iframe data-mpvid="wxv_101"></iframe>'
            '<mp-video data-video-url="https://mpvideo.qpic.cn/test/master.m3u8"></mp-video></div>'
            '<script type="application/json">{"videoPageInfos":[{"vid":"wxv_101","mp_video_trans_info":['
            '{"width":160,"height":90,"url":"https://mpvideo.qpic.cn/test/clip.f10004.mp4"},'
            '{"width":320,"height":180,"url":"https://mpvideo.qpic.cn/test/clip.f10002.mp4"}]}]}</script>')
    if browser:
        with sync_playwright() as pw:
            web = articles.launch_browser(pw)
            try:
                page = web.new_page(service_workers='block')
                page.route('**/*', lambda route: route.abort())
                page.set_content(html)
                html = page.content()
            finally:
                web.close()
    # Map only generated fixture names. No change to the production URL rules.
    samples = {'/'+f.name:f.read_bytes() for f in media.iterdir() if f.is_file()}
    # A valid MP4 free box makes this a multipart test without longer footage.
    padding = 2 * 1024 * 1024
    samples['/clip.mp4'] += struct.pack('>I4s',padding,b'free') + bytes(padding-8)
    prefix = '/' + secrets.token_hex(16)
    ranges = []
    class Local(BaseHTTPRequestHandler):
        def log_message(self,*args):
            pass
        def do_HEAD(self):
            self.serve(False)
        def do_GET(self):
            self.serve(True)
        def serve(self,write):
            payload = samples.get(self.path[len(prefix):]) if self.path.startswith(prefix+'/') else None
            if not payload:
                self.send_error(404)
                return
            part = re.fullmatch(r'bytes=(\d+)-(\d+)',self.headers.get('Range',''))
            if part:
                lo,hi = map(int,part.groups())
                if not 0 <= lo <= hi < len(payload):
                    return self.send_error(416)
                self.send_response(206)
                self.send_header('Content-Range',f'bytes {lo}-{hi}/{len(payload)}')
                ranges.append((lo,hi))
                payload = payload[lo:hi+1]
            else:
                self.send_response(200)
            self.send_header('Accept-Ranges','bytes')
            self.send_header('Content-Length',str(len(payload)))
            self.end_headers()
            if write:
                self.wfile.write(payload)
    with ThreadingHTTPServer(('127.0.0.1',0), Local) as server, requests.Session() as client:
        client.trust_env=False
        worker=threading.Thread(target=server.serve_forever,daemon=True)
        worker.start()
        def fixture(url):
            if not url.startswith('https://mpvideo.qpic.cn/test/'):
                raise ValueError('非本地自检资源')
            name=url.split('/')[-1]
            if name=='clip.f10002.mp4':
                name='clip.mp4'
            if '/'+name not in samples:
                raise ValueError('未知测试文件')
            return f'http://127.0.0.1:{server.server_port}{prefix}/{name}'
        def get(url,path,limit):
            r=client.get(fixture(url),timeout=3,allow_redirects=False)
            if r.status_code!=200 or not 0<len(r.content)<=limit:
                raise ValueError('自检媒体无效')
            path.write_bytes(r.content)
        def sample_transfer(url,path,limit,validate):
            report = res_bridge.core(fixture(url),path,limit,sample=True)
            if validate:
                report.update(validate(path))
            return report
        try:
            result=articles.extract('https://mp.weixin.qq.com/s/LocalFixture', root/'result',
                                     reader=lambda _:articles.parse_page(html), fetch=get,
                                     transfer=sample_transfer if os.name=='nt' else None)
            if channels:
                extra=articles.extract(wx_channels.SAMPLE_URL,root/'wxmp',reader=channels_sample,
                                       fetch=get,transfer=sample_transfer)
                if (extra['status']!='ok' or extra['title']!='解析验收' or len(extra['files'])!=1
                        or (root/'wxmp'/'文案.txt').read_text(encoding='utf8')!='本机合成样片'):
                    raise RuntimeError('公众号解析验收失败。'+' '.join(extra['missing']))
                video=extra['files'][0]
                if (video.get('discovery')!=wx_channels.VERSION+'/wxmp' or video.get('format')!='f10002'
                        or video.get('verified')!='full_decode' or not video.get('audio')
                        or video.get('downloader')!=res_bridge.VERSION or video.get('parts',0)<2
                        or (root/'wxmp'/video['name']).read_bytes()!=samples['/clip.mp4']):
                    raise RuntimeError('wx_channels_download 与 res-downloader 联合验收失败')
        finally:
            server.shutdown()
            worker.join(timeout=3)
    files=result['files']
    if (result['status']!='ok' or len(files)!=2 or files[1].get('downloader')!='hls' or
        files[0].get('discovery')!='mp_video_trans_info' or files[0].get('format')!='f10002' or
        any(f.get('verified')!='full_decode' or not f.get('audio') or
            (f.get('width'),f.get('height'))!=(320,180) or
            abs(f.get('duration_seconds',0)-3)>.25 for f in files)):
        raise RuntimeError('样片未通过验证。'+' '.join(result['missing']))
    if os.name=='nt' and (files[0].get('downloader')!=res_bridge.VERSION or
            files[0].get('parts',0)<2 or len(ranges)<2 or
            files[1].get('res_transfers')!=3 or
            (root/'result'/files[0]['name']).read_bytes()!=samples['/clip.mp4']):
        raise RuntimeError('res-downloader 未通过分片与文件一致性测试，请核对随包组件。')
    report = {'video_check':'PASS', 'sample':'local', 'mp4':True,'hls':True,
            'discovery':files[0]['discovery'], 'quality_selected':files[0]['format'],
            'res_downloader':files[0].get('downloader'), 'mp4_ranges':len(ranges),
            'res_hls_segments':files[1].get('res_transfers',0),
            'browser':'PASS' if browser else 'skipped','verified':len(files),
            'segments':files[1]['segments'],'decode':'full','audio':True}
    if channels:
        report.update(wxmp_check='PASS', wxmp_reader=video['discovery'], verified=3,
                      wxmp_sha256_match=True, wxmp_audio=True, wxmp_seconds=video['duration_seconds'],
                      channels_connected=wx_channels.status()['channels_connected'])
    return report


if __name__=='__main__':
    parser=argparse.ArgumentParser(description='用合成样片验证浏览器、MP4、HLS 和 FFmpeg，不读取微信聊天。')
    parser.add_argument('--output', type=Path, help='可选，保留在一个新的空目录中')
    parser.add_argument('--channels',action='store_true',help='调用官方 MCP 解析本机合成文章，程序启动时可能联网自检')
    options=parser.parse_args()
    try:
        if options.output:
            options.output.mkdir(parents=True,exist_ok=False)
            report=verify(options.output, channels=options.channels)
        else:
            with tempfile.TemporaryDirectory(prefix='weixinskills-video-') as temp:
                report=verify(temp, channels=options.channels)
        print(json.dumps(report,ensure_ascii=False,indent=2))
    except Exception as exc:
        print('video_check=FAIL',type(exc).__name__,str(exc)[:300])
        raise SystemExit(1)

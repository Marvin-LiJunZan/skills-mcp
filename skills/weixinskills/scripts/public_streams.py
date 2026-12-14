"""Download plain, finite HLS under the same host policy as article media."""
from __future__ import annotations
import os
import re
import shutil
import subprocess
import tempfile
import time
from pathlib import Path
from urllib.parse import urljoin, urlsplit


class StreamError(ValueError):
    pass


def ffmpeg():
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except (ImportError, RuntimeError):
        exe = shutil.which("ffmpeg")
        if exe:
            return exe
        raise StreamError("缺少 FFmpeg，请检查 imageio-ffmpeg 安装") from None


def is_playlist(url):
    return urlsplit(url).path.lower().endswith('.m3u8')


def download(url, out, fetch, allowed, limit, *, fetch_segment=None):
    """Never hand a remote playlist, nested URL, or key to FFmpeg."""
    started = time.monotonic()
    with tempfile.TemporaryDirectory(dir=out.parent) as scratch:
        work = Path(scratch)
        def link(base, ref):
            if not ref or '\\' in ref or any(ord(c) < 32 for c in ref):
                raise StreamError('视频分段地址异常')
            target = urljoin(base, ref)
            if not allowed(target):
                raise StreamError('播放列表含非许可来源')
            return target

        def get(base, path, cap, getter=fetch):
            if time.monotonic() - started > 300 or cap <= 0:
                raise StreamError('分段视频超过下载时间或大小上限')
            if not allowed(base):
                raise StreamError('视频地址超出允许范围')
            getter(base, path, limit=cap)
            if not (0 < path.stat().st_size <= cap):
                raise StreamError('视频分段为空或超出上限')

        for depth in range(3):
            file = work / 'index.txt'
            get(url, file, 2*1024*1024)
            lines = [s.strip() for s in file.read_text(encoding='utf-8-sig').splitlines() if s.strip()]
            if not lines or lines[0] != '#EXTM3U':
                raise StreamError('无效的播放列表')
            if any(s.startswith(('#EXT-X-KEY:', '#EXT-X-SESSION-KEY:')) for s in lines):
                raise StreamError('加密播放列表不自动下载')
            if any(s.startswith(('#EXT-X-BYTERANGE:', '#EXT-X-GAP', '#EXT-X-I-FRAMES-ONLY')) for s in lines):
                raise StreamError('暂不支持该分段格式')
            choices=[]
            for i,s in enumerate(lines):
                if s.startswith('#EXT-X-STREAM-INF:') and i+1 < len(lines) and not lines[i+1].startswith('#'):
                    if re.search(r'(?:[:,])AUDIO=',s):
                        continue
                    bw=re.search(r'[:,]BANDWIDTH=(\d+)',s)
                    choices.append((int(bw[1]) if bw else 0, link(url,lines[i+1])))
            if not choices:
                if any(x.startswith('#EXT-X-STREAM-INF:') for x in lines):
                    raise StreamError('音视频轨分离，无法确认完整下载')
                break
            url=max(choices)[1]
        else:
            raise StreamError('播放列表嵌套过深')
        if '#EXT-X-ENDLIST' not in lines:
            raise StreamError('直播或未结束的播放列表不自动下载')
        segments=[]
        durations=[]
        init=False
        for s in lines:
            if s.startswith('#EXT-X-MAP:'):
                match=re.search(r'URI="([^"]+)"',s)
                if not match or 'BYTERANGE=' in s or segments:
                    raise StreamError('不支持该初始化分段')
                segments.append(link(url,match[1]))
                init=True
            elif s.startswith('#EXTINF:'):
                match=re.match(r'#EXTINF:(\d+(?:\.\d+)?)',s)
                if not match:
                    raise StreamError('缺少有效的分段时长')
                durations.append(float(match[1]))
            elif not s.startswith('#'):
                segments.append(link(url,s))
        if not 0<len(durations)<=1800 or len(segments)!=len(durations)+int(init):
            raise StreamError('播放列表的分段数量异常')
        local=work/'joined.bin'
        part=work/'part.bin'
        with local.open('xb') as joined:
            for seg in segments:
                get(seg,part,limit-joined.tell(),fetch_segment or fetch)
                with part.open('rb') as f:
                    shutil.copyfileobj(f,joined)
                part.unlink()
        cmd=[ffmpeg(),'-nostdin','-v','error','-xerror','-protocol_whitelist','file',
             '-f','mov' if init else 'mpegts','-i',str(local),'-map','0:v:0','-map','0:a:0?',
             '-c','copy','-movflags','+faststart','-f','mp4',str(out)]
        result=subprocess.run(cmd,capture_output=True,timeout=150,
            creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        if result.returncode or not out.exists() or not 0 < out.stat().st_size <= limit:
            raise StreamError('合并视频分段失败')
        return len(durations),sum(durations)

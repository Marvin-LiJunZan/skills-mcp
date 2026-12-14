"""Install the upstream Windows x64 release for the current user. Never start the GUI."""
import hashlib
import io
import os
from pathlib import Path
import sys
import tempfile
from urllib.parse import urlsplit
import zipfile
import requests
import wx_channels as wx

URL = ('https://github.com/ltaoo/wx_channels_download/releases/download/v261123/'
       'wx_video_download_v261123_windows_x86_64.zip')
ARCHIVE = 'f8cdaefafa43f660d5af8609be6fef0ecad097bc353b3c2fd8682113058fb47d'
LICENSE = 'e4b1a607b57da80511d1c6fda75d44b1c952a34cb55b43e0c4f253ea60801651'
SIZE = 14856983


def download():
    url = URL
    with requests.Session() as session:
        session.trust_env = False
        for _ in range(4):
            if (urlsplit(url).netloc not in ('github.com','release-assets.githubusercontent.com',
                    'objects.githubusercontent.com') or not url.startswith('https://')):
                raise ValueError('非 GitHub 发布地址')
            with session.get(url,stream=True,allow_redirects=False,timeout=(12,80)) as r:
                if r.is_redirect:
                    url = r.headers['Location']
                    continue
                if r.status_code != 200:
                    raise ValueError('官方发布包暂不可用')
                return r.raw.read(SIZE+1, decode_content=True)
    raise ValueError('发布地址重定向异常')


def install(local=None):
    if os.name != 'nt' or sys.maxsize < 2**32:
        raise ValueError('此组件要求 Windows x64')
    root = wx.engine().parent
    if wx.verified() and (root/'LICENSE').is_file() and hashlib.sha256((root/'LICENSE').read_bytes()).hexdigest() == LICENSE:
        return
    if root.exists():
        raise ValueError('组件目录已存在且未通过校验，保留原目录')
    if local is not None:
        with Path(local).open('rb') as f:
            content = f.read(SIZE+1)
    else:
        content = download()
    if len(content) != SIZE or hashlib.sha256(content).hexdigest() != ARCHIVE:
        raise ValueError('官方发布包校验失败')
    root.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=root.parent,prefix='setup-') as tmp:
        dest=Path(tmp)/'v261123'
        dest.mkdir()
        with zipfile.ZipFile(io.BytesIO(content)) as z:
            for name, expected in [('wx_video_download.exe',wx.DIGEST),('LICENSE',LICENSE)]:
                blob=z.read(name)
                if hashlib.sha256(blob).hexdigest()!=expected:
                    raise ValueError('官方组件校验失败')
                (dest/name).write_bytes(blob)
        (dest/'config.yaml').write_text(wx.CONFIG, encoding='utf8')
        dest.rename(root)
    if not wx.verified():
        raise ValueError('安装后校验失败')


if __name__=='__main__':
    try:
        install(sys.argv[1] if len(sys.argv)==2 else None)
    except Exception as e:
        print('安装 wx_channels_download 未完成，请检查 GitHub 下载或本地文件。',type(e).__name__)
        raise SystemExit(1)
    print('wx_channels_download v261123  SHA256 OK')

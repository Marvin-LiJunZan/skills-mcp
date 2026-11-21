import urllib.request
import re
import os

url = 'https://www.sciopen.com/article/pdf/10.14062/j.issn.0454-5648.20250728.pdf'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'})
html = urllib.request.urlopen(req).read().decode('utf-8')

print("Page HTML:")
for line in html.splitlines():
    if any(k in line.lower() for k in ['pdf', 'file', 'src', 'download', 'viewer']):
        print(line.strip())

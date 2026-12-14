import argparse, json, math, os, shutil, subprocess, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent

def fail(msg):
    raise ValueError(msg)

def integer(n, low=0):
    if type(n) is not int or n < low: fail(f'Expected integer >= {low}: {n!r}')
    return n

def normalize(path):
    raw=json.loads(path.read_text(encoding='utf-8-sig'))
    def absolute(s):
        if not isinstance(s,str) or not s.strip(): fail('Empty path')
        return (path.parent/s).resolve()
    def media(s):
        f=absolute(s)
        if not f.is_file(): fail(f'Missing source: {f}')
        return f.as_posix()
    dest=absolute(raw['project'])
    if dest.suffix.lower()!='.prproj' or dest.exists(): fail(f'Need unused .prproj path: {dest}')
    c={'project':dest.as_posix(),'sequence':raw['sequence'],'fps':raw.get('fps',30),'shots':[]}
    if not isinstance(c['sequence'],str) or not c['sequence'].strip(): fail('Missing sequence name')
    if integer(c['fps']) not in (24,25,30,50,60): fail('Unsupported sequence rate')
    for k,v in [('width',1920),('height',1080)]:
        c[k]=integer(raw.get(k,v),2)
        if c[k]%2: fail('Sequence dimensions must be even')
    if raw.get('captions'): c['captions']=media(raw['captions'])
    for item in raw['shots']:
        q={'source':media(item['source']),'frames':integer(item['frames'],1),'in':integer(item.get('in',0))}
        for k in ('overlay','voice'):
            if item.get(k): q[k]=media(item[k])
        if 'voice' in q:
            q['voiceOffset']=integer(item.get('voiceOffset',0));q['voiceFrames']=integer(item['voiceFrames'],1)
            if q['voiceOffset']+q['voiceFrames']>q['frames']: fail('Narration overruns shot')
        if 'scale' in item:
            val=float(item['scale'])
            if not math.isfinite(val) or val<=0: fail('Invalid scale')
            q['scale']=val
        if 'position' in item:
            vals=item['position']
            if len(vals)!=2 or not all(math.isfinite(float(v)) for v in vals): fail('Invalid position')
            q['position']=list(map(float,vals))
        if item.get('label'): q['label']=str(item['label'])
        c['shots'].append(q)
    if not c['shots']: fail('Empty timeline')
    return c

def main():
    ap=argparse.ArgumentParser();ap.add_argument('manifest',type=Path);ap.add_argument('--check',action='store_true');ap.add_argument('--target',default='premierepro-23.0');args=ap.parse_args()
    c=normalize(args.manifest.resolve())
    print(f"{len(c['shots'])} shots / {sum(q['frames'] for q in c['shots'])} frames / {c['fps']} fps",flush=True)
    if args.check:return
    ff=shutil.which('ffmpeg');ps=shutil.which('pwsh') or shutil.which('powershell')
    if not ff or not ps: fail('Requires FFmpeg and PowerShell')
    dest=Path(c['project']);dest.parent.mkdir(parents=True,exist_ok=True)
    seed=dest.with_name(dest.stem+'_sequence-format.mp4')
    if seed.exists(): fail(f'Refusing to overwrite {seed}')
    subprocess.run([ff,'-v','error','-n','-f','lavfi','-i',f"color=s={c['width']}x{c['height']}:r={c['fps']}",'-f','lavfi','-i','anullsrc=r=48000:cl=stereo','-t','0.5','-c:v','libx264','-c:a','aac',str(seed)],check=True)
    c['seed']=seed.as_posix()
    body=(HERE/'assemble.jsx').read_text(encoding='utf-8-sig').replace('__MANIFEST__',json.dumps(c,ensure_ascii=False,allow_nan=False))
    with tempfile.TemporaryDirectory() as temp:
        script=Path(temp)/'job.jsx';script.write_text(body,encoding='utf8')
        subprocess.run([ps,'-NoProfile','-File',str(HERE/'bridge.ps1'),str(script),args.target],check=True)
    if not dest.is_file() or not dest.stat().st_size: fail('Project missing after save')

if __name__=='__main__':main()


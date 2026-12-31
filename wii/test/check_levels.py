"""Launch an isolated test executable from levels.py. See PRUEBAS-05.md."""
from pathlib import Path
import re,sys,subprocess,struct,argparse
from readlevels import read,folder
here=Path(__file__).resolve().parent
out=here.parent/'engine/out'
def names():
    data=(here.parents[1]/'src/Sly1-Release/game.cpp').read_text(encoding='latin1')
    return {int(k,16):s for k,s in re.findall(r'\{ 0x([0-9a-fA-F]{3}), "([^"]+)",\s+static_cast<FLS>',data)}
def program(ids,count,mode,executable="levelscan.dol"):
    raw=(out/executable).read_bytes()
    offset=raw.index(bytes.fromhex('71616c76526f75746573776969000102'))+16
    if len(ids)>46 or not 1<=count<=65535:raise ValueError
    fields=[count]+ids+[0]*(46-len(ids))+[mode]
    patch=struct.pack('>48I',*fields)
    return raw[:offset]+patch+raw[offset+len(patch):]
def run():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('profile')
    ap.add_argument('--ids',nargs='+',type=lambda s:int(s,0))
    ap.add_argument('--frames',type=int,default=46)
    ap.add_argument('--limit',type=int,default=185)
    ap.add_argument('--mode',choices=['metrics','controls','image','exits','geometry','direct','classic','scalar'],default='metrics')
    ap.add_argument('--exe',default='levelscan.dol',help='Use a saved levelscan build for a reference measurement.')
    ap.add_argument('--capacity',action='store_true',help='Finish after offline frame collection stops')
    opts=ap.parse_args()
    ids=opts.ids or list(names())
    if not all(i in names() for i in ids):raise ValueError(ids)
    if not re.fullmatch('[a-zA-Z0-9_-]+',opts.profile):raise ValueError
    dol=out/(opts.profile+'-qa.dol')
    with dol.open('xb') as f:f.write(program(ids,opts.frames,{'metrics':0,'direct':1,'classic':3,'scalar':4,'geometry':0x1241,'exits':0x1240,'controls':0x1235,'image':0x1237}[opts.mode],opts.exe))
    subprocess.run(['pwsh','-NoProfile','-File',str(here/'run.ps1'),'-Name',opts.profile,'-InputFile',str(dol),'-OnlyXFB','-Seconds',str(opts.limit),'-MaxFrames',str(max(1,len(ids)*opts.frames-5)),'-Fast','-AllowSave']+(['-IdleSeconds','8'] if opts.capacity else [])+(['-DefaultCopies'] if opts.mode=='image' else []),check=True)
    if opts.mode!='image':
        from readlevels import report
        d=report(opts.profile,3)
        missing=[hex(k) for k in ids if k not in d]
        if missing:raise RuntimeError('Faltan '+', '.join(missing))
if __name__=='__main__':run()

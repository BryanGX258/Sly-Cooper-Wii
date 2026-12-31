"""Assisted route via engine callbacks, without a manual playthrough or videos."""
from pathlib import Path
import argparse,struct,subprocess,sys,re,csv
from readlevels import folder,read
here=Path(__file__).resolve().parent
out=here.parent/'engine/out'
def report(profile,first=0,end=76):
    result={}
    last=None
    files=sorted(folder(profile).glob("framedump_*.png"),key=lambda p:int(p.stem.split('_')[1]))
    # Read backwards. The result is repeated at the boundary before the next world.
    for f in reversed(files):
        try:
            v=read(f,True)
            if not v or v[0]!=0x7777:continue
            if last is None:last=v
            if v[1]!=4:continue
            i=read(f)[1]
            if i==32767:continue
            result[i]=v[1:]
        except OSError:pass
    with (out/(profile+'-events.csv')).open('w',newline='') as fp:
        writer=csv.writer(fp)
        writer.writerow('index phase id next actual flags method exit_oid exit_state warp target key_oid before keys level_flags world_flags progress pct'.split())
        for i,v in sorted(result.items()):writer.writerow([i,*v])
    print(len(result),'stages. Last event:',last)
    print('missing:',sorted(set(range(first,end))-set(result)))
    for i,v in sorted(result.items()):
        if v[1]!=v[3] or not v[4]&8192 or v[4]&(4096|16384|16) or v[2]!=v[9]:print('inspect',i,v)
    print("Verified keys:",sum(bool(v[4]&8) for v in result.values()),
          "bosses:",sum(bool(v[4]&64) for v in result.values()))
    return result

def validate(result,first,end):
    if set(result)!=set(range(first,end)):return False
    for i,v in result.items():
        stage,dst,actual,flags=v[1:5]
        if stage!=actual or not flags&8192 or flags&(4096|16384|16) or dst!=v[9]:return False
        if i>first and (flags&2 or result[i-1][2]!=stage):return False
        world,level=divmod(stage,256)
        if 1<=world<=4 and level in (0,2,3,4,5,6,7):
            if flags&12!=12 or v[10]<0 or v[12]!=v[11]+1:return False
        if world and level==8 and (flags&96!=96 or v[10]<0):return False
    if first==0 and end==76:
        if not result[75][15]&2 or len(set(v[3] for v in result.values()))!=46:return False
    return True
def main():
    p=argparse.ArgumentParser()
    p.add_argument('profile')
    p.add_argument('--first',type=int,default=0)
    p.add_argument('--end',type=int,default=76)
    p.add_argument('--report',action='store_true')
    a=p.parse_args()
    if not re.fullmatch('[A-Za-z0-9_-]+',a.profile) or not 0<=a.first<a.end<=76:raise ValueError
    if not a.report:
        raw=(out/'campaignscan.dol').read_bytes()
        offset=raw.index(bytes.fromhex('71616c76526f75746573776969000102'))+16
        dol=out/(a.profile+'-qa.dol')
        with dol.open('xb') as f:f.write(raw[:offset]+struct.pack('>2I',a.first,a.end)+raw[offset+8:])
        subprocess.run(['pwsh','-NoProfile','-File',str(here/'run.ps1'),'-Name',a.profile,'-InputFile',str(dol),'-OnlyXFB','-Seconds','425','-IdleSeconds','7','-Fast','-AllowSave'],check=True)
    result=report(a.profile,a.first,a.end)
    if not validate(result,a.first,a.end):sys.exit(1)
if __name__=='__main__':main()

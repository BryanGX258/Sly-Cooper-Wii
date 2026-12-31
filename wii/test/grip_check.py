"""Decode the instrumented one-key hub jump and distinguish a catch from a walk-up."""
from readlevels import folder,read
from pathlib import Path
import sys

def sample(profile):
    data=[]
    for p in sorted(folder(profile).glob('framedump_*.png'),key=lambda f:int(f.stem[10:])):
        v=read(p,True)
        if v and v[0]==0x7777:data.append(v)
    if not data or data[-1][1]<215 or not any(r[8:10]==(2,3) for r in data):
        raise RuntimeError('Missing double jump or incomplete profile '+profile)
    grabs=[r[1] for r in data if r[8]==8]
    beyond=any(r[8]==1 and r[3]>-10600 and r[4]>1200 for r in data)
    print(profile,'grab ticks',grabs,'running above',beyond,'final XYZ',data[-1][2:5])
    return bool(grabs),beyond

if __name__=='__main__':
    assert len(sys.argv)>1
    for arg in sys.argv[1:]:
        expect,name=arg.split('=',1)
        result=sample(name)
        if result!={'catch':(True,True),'miss':(False,False),'clear':(False,True)}[expect]:
            raise SystemExit('Unexpected result for '+name)

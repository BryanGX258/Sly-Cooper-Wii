"""Isolated digital/analog controller traces. Does not replace game logic."""
from pathlib import Path
def build(make):
 s=Path('Sly1-Release/Input.cpp').read_text(encoding='utf8')
 s=s.replace('const auto& input=Device(id);', '''if(id>0)continue;
            wi::ControllerState input{};
            input.connected=true;
            const int test=g_cframe%9;
            if(test==1)input.buttons=wi::DpadRight|wi::DpadUp;
            if(test>=2&&test<=5){
               input.left_x=test%2?.5f:-.5f;
               input.left_y=test>=4?.5f:-.5f;
            }
            if(test==6||test==7){input.buttons=wi::DpadUp|(test==7?wi::Select:0);input.left_x=1.f;}
            if(test==8)input.left_x=.1f;''').replace('auto kind=ControllerKind(id);','auto kind=Kind::Nunchuk;')
 s=s.replace('    _MatchCodes(this, grfbtnPrev);','''    extern unsigned char qa_val[54];
    PO* po=g_psw?PpoCur():nullptr;
    const int t[]={0x7777,po?int(po->pvtlo->cid):-1,int(g_cframe%9),int(WiiTwinStickActive()),
      int(x*1000),int(y*1000),int(uDeflect*1000),int(x2*1000),int(y2*1000),int(uDeflect2*1000),int(current[BTN_SELECT])};
    for(unsigned i=0;i<11;i++){qa_val[18+i*2]=t[i]>>8;qa_val[19+i*2]=t[i];}
    _MatchCodes(this, grfbtnPrev);''')
 Path('Sly1-Release/qa_pad.cpp').write_text(s,encoding='utf8')
 if make.use(['-include','pch.h','-c','Sly1-Release/qa_pad.cpp','-o','objects/qa_pad.o'],'qa_pad').returncode:raise RuntimeError(Path('logs/qa_pad.log').read_text()[-1120:])
if __name__=='__main__':
 import sys
 from readlevels import read,folder
 seen=set()
 for f in folder(sys.argv[1]).glob('framedump_*.png'):
    v=read(f,True)
    if not v or v[0]!=0x7777:continue
    _,cid,t,dual,x,y,m,rx,ry,m2,select=v[:11]
    if cid not in (7,20,21,29):continue
    seen.add((cid,dual,t))
    if select:raise ValueError(('SELECT',v))
    if t in (0,8):assert m==m2==0,v
    if t==1:assert m==1000 and m2==0 and x==y==707,v
    if t in (2,3,4,5):
        a,b,c,d=(rx,ry,m2,m) if dual else (x,y,m,m2)
        assert c==1000 and d==0 and a==(707 if t%2 else -707) and b==(707 if t>=4 else -707),v
    if t==6 and dual:assert (x,y,rx,ry)==(0,1000,1000,0),v
    if t==7:assert (x,y,rx,ry)==(1000,0,0,1000),v
 for c,d in sorted(set(i[:2] for i in seen)):
    print(c,'dual',d,'verified samples',sorted(t for a,b,t in seen if a==c and b==d))
 if not any(d for _,d,t in seen):raise ValueError('No active dual-stick mode tested')

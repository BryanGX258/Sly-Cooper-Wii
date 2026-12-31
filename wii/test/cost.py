"""Microprofile engine time using the guest time base; use only after levels.py."""
from levels import *
r=Path('Sly1-Release/render.cpp').read_text(encoding='utf8')
r=r.replace('static int dyn;',r'''
extern "C" unsigned char qa_val[54];
static unsigned sums[18];
static inline unsigned rtc(){unsigned n;asm volatile("mftb %0":"=r"(n)::"memory");return n;}
struct Measure {
 unsigned id,t;
 Measure(unsigned index):id(index),t(rtc()){}
 ~Measure(){sums[id]+=rtc()-t;}
};
static int dyn;''')
def sub(k,v):
 global r
 assert k in r,k
 r=r.replace(k,v,1)
sub(' SortRenderRpl();',' memset(sums,0,sizeof sums); SortRenderRpl();')
sub(' if(!hit(saved,s,o,scroll)){',''' sums[9]+=s.vertices.size();sums[10]+=s.indices.size();sums[11]++;
 unsigned t0=rtc();
 bool was=hit(saved,s,o,scroll);sums[0]+=rtc()-t0;
 if(was)sums[12]+=s.vertices.size();
 if(!was){
 if(saved)sums[13]+=s.vertices.size();
 if(lit)sums[14]+=s.vertices.size();
 unsigned t1=rtc();''')
sub('  gather(o,low,high);','''  sums[1]+=rtc()-t1;unsigned tx=rtc();
  gather(o,low,high);
  sums[2]+=rtc()-tx;tx=rtc();sums[15]+=nNear*pts.size();''')
sub(' remember(saved,s,o,scroll);',''' if(lit)sums[3]+=rtc()-t1;
 else sums[1]+=rtc()-t1;
 remember(saved,s,o,scroll);''')
sub(' fn(0,0,s.indices.size()*3);',' unsigned t2=rtc();fn(0,0,s.indices.size()*3);sums[4]+=rtc()-t2;t2=rtc();')
sub('shadows(s,r);blend=old;','shadows(s,r);sums[5]+=rtc()-t2;blend=old;')
for n,i in [('DrawDysh(RPL* r)',6),('DrawCelBorder(RPLCEL* r)',7),('DrawBlip(RPL* prplblip)',8)]:
 r=re.sub('void '+re.escape(n)+r'\s*{','void '+n+'{gxdraw::Measure cost('+str(i)+');',r,count=1)
sub(' g_cFrameGlobs=g_cFrameCelGlobs=0;',r''' g_cFrameGlobs=g_cFrameCelGlobs=0;
 sums[16]=activeLights.numStaticLights;sums[17]=activeLights.numDynamicLights;
 for(int k=0;k<18;k++){
  unsigned x=k<9?sums[k]/6075:k==15?sums[k]/100:sums[k];
  qa_val[18+k*2]=x>>8;qa_val[19+k*2]=x;
 }
 qa_val[18]|=128;''')
p=Path('Sly1-Release/qa_render.cpp')
p.write_text(r,encoding='utf8')
if make.use(['-O3','-fno-math-errno','-fno-trapping-math','-include','pch.h','-c',str(p),'-o','objects/qa_render.o'],'qa_render').returncode:
 print(Path('logs/qa_render.log').read_text(errors='replace')[-1100:]);raise SystemExit(1)
rep={'render':'qa_render','main':'qa_main','wii_host':'qa_host'}
link.link(['objects/'+rep.get(n,n)+'.o' for n in sorted(make.all_names())],'cost')

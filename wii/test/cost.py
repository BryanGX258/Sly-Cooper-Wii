"""Test-only time-base counters in the world renderer. No shipping references."""
from pathlib import Path
def instrument(make):
 p=Path('Sly1-Release/render.cpp')
 s=p.read_text(encoding='utf8')
 s="""extern "C" {unsigned cost05[17]={};}
static inline unsigned now05(){unsigned x;asm volatile("mftb %0":"=r"(x)::"memory");return x;}
struct CostScope{unsigned ix,t=now05();~CostScope(){cost05[ix]+=now05()-t;}};
"""+s
 def at(k,v):
  nonlocal s
  assert s.count(k)==1,k
  s=s.replace(k,k+v)
 at('static void part(RPL& r,const SUBGLOB& s,const GLOBSET* set){','CostScope partCost{0}; cost05[9]++;')
 at('auto state=hit(saved,s,o,scroll);','if(state==BatchState::Ready)cost05[10]+=s.vertices.size();')
 at('if(state==BatchState::Miss){','unsigned missT=now05();cost05[11+(lit?(s.cibnd?2:1):0)]+=s.vertices.size();')
 at('if(gather(o,low,high))saved=nullptr;','unsigned lightT=now05();')
 s=s.replace('remember(saved,s,o,scroll,low,high);','remember(saved,s,o,scroll,low,high);cost05[1]+=now05()-missT;')
 at('s.unSelfIllum,o,atmosphere!=0);','cost05[2]+=now05()-lightT;')
 at('static void draw(unsigned first,unsigned n,int mode,int z,int cutoff){','CostScope drawCost{3};cost05[14]+=n;')
 at('static void shadows(const SUBGLOB& s,const RPL& r){','CostScope projCost{4};')
 at('void DrawDysh(RPL* r){','CostScope dyshCost{5};')
 at('void DrawCelBorder(RPLCEL* r){','CostScope edgeCost{6};')
 at('void DrawSw(SW* psw,CM* pcm){','memset(cost05,0,sizeof cost05);CostScope worldCost{7};')
 at('static void draw(unsigned first,unsigned n,int mode,int z,int cutoff){CostScope drawCost{3};cost05[14]+=n;','unsigned a=now05();')
 at('cane_pass(diffuse,ambient,specular,mode,z,zTest,cutoff,atmosphere,0);','cost05[8]+=now05()-a;')
 import sys
 if '--reason' in sys.argv:
  s=s.replace('cost05[ix]+=now05()-t;','').replace('cost05[1]+=now05()-missT;','').replace('cost05[2]+=now05()-lightT;','').replace('cost05[8]+=now05()-a;','')
  s=s.replace('auto state=hit(saved,s,o,scroll);','''if(lit)cost05[15]+=s.vertices.size();
  if(lit&&!saved)cost05[g_ptvDrawContext?0:s.cibnd?1:g.poseCount?2:g.pwarpGlob||o.warpType?3:g.fDynamic||o.fDynamic?4:s.vertices.size()<8?5:6]+=s.vertices.size()/10;
  auto state=hit(saved,s,o,scroll);''')
  s=s.replace('if(gather(o,low,high))saved=nullptr;', '''if(gather(o,low,high)){if(saved)cost05[7]+=s.vertices.size()/10;saved=nullptr;}
  if(saved)cost05[8]+=s.vertices.size()/10;
  cost05[16]+=s.vertices.size()*nNear;''')
  s=s.replace('if(b->fogId!=id||b->uFog!=o.uFog){','if(b->fogId!=id||b->uFog!=o.uFog){cost05[10]-=b->count;')
 if '--cache' in sys.argv:
  s=s.replace('cost05[g_ptvDrawContext?0:s.cibnd?1:g.poseCount?2:g.pwarpGlob||o.warpType?3:g.fDynamic||o.fDynamic?4:s.vertices.size()<8?5:6]+=s.vertices.size()/10;', 'cost05[0]+=s.vertices.size()/10;')
  s=s.replace('if(saved)cost05[8]+=s.vertices.size()/10;', '''if(saved){unsigned j=!saved->src?(full?1:2):memcmp(&saved->model,&o.model,sizeof(mat4))?3:saved->darken!=o.darken?4:5;cost05[j]+=s.vertices.size()/10;}''')
  s=s.replace('if(saved&&outsideView(low,high))return;', 'if(saved&&outsideView(low,high)){cost05[6]+=s.vertices.size()/10;return;}')
  s=s.replace('if(b->fogId!=id||b->uFog!=o.uFog){cost05[10]-=b->count;', 'if(b->fogId!=id||b->uFog!=o.uFog){cost05[10]-=b->count; unsigned t05=now05();')
  s=s.replace('b->fogId=id;b->uFog=o.uFog;', 'b->fogId=id;b->uFog=o.uFog;cost05[8]+=(now05()-t05)/61;')
 if '--motion' in sys.argv:
  s=s.replace('cost05[g_ptvDrawContext?0:s.cibnd?1:g.poseCount?2:g.pwarpGlob||o.warpType?3:g.fDynamic||o.fDynamic?4:s.vertices.size()<8?5:6]+=s.vertices.size()/10;', 'cost05[0]+=s.vertices.size()/10;')
  s=s.replace('if(saved)cost05[8]+=s.vertices.size()/10;', '''if(saved&&saved->src){
  auto& old=saved->model;
  unsigned k=memcmp(&old,&o.model,48)?1:2;
  float err=0;for(int i=0;i<4;i++)for(int j=0;j<4;j++)err=std::max(err,fabsf(old[i][j]-o.model[i][j]));
  cost05[k]+=s.vertices.size()/10;
  cost05[err<.0001f?3:err<1.f?4:err<50.f?5:6]+=s.vertices.size()/10;
  if(saved->stamp==g_cframe)cost05[8]+=s.vertices.size()/10;}''')
  s=s.replace(' int fogByte;', ' unsigned stamp;int fogByte;')
  s=s.replace('b->src=s.vertices.data();b->hidden','b->stamp=g_cframe;b->src=s.vertices.data();b->hidden')
 if '--lights' in sys.argv:
  s=s.replace('cost05[g_ptvDrawContext?0:s.cibnd?1:g.poseCount?2:g.pwarpGlob||o.warpType?3:g.fDynamic||o.fDynamic?4:s.vertices.size()<8?5:6]+=s.vertices.size()/10;', '(void)0;')
  s=s.replace('if(saved)cost05[8]+=s.vertices.size()/10;', '''for(int j=0;j<nNear;j++){
   auto& L=nearLights[j];auto& l=*L.l;
   cost05[L.local?0:1+l.lightk]+=s.vertices.size()/10;
   if(vec3(l.ru)==vec3(0))cost05[5]+=s.vertices.size()/10;
   if(l.ru.z==0&&l.du.z==0)cost05[6]+=s.vertices.size()/10;
  }
  if(!nNear)cost05[8]+=s.vertices.size()/10;''')
 if '--mix' in sys.argv:
  s=s.replace('cost05[g_ptvDrawContext?0:s.cibnd?1:g.poseCount?2:g.pwarpGlob||o.warpType?3:g.fDynamic||o.fDynamic?4:s.vertices.size()<8?5:6]+=s.vertices.size()/10;', '(void)0;')
  s=s.replace('if(saved)cost05[8]+=s.vertices.size()/10;', '''{unsigned flags=0;
  for(int i=0;i<nNear;++i){auto& a=nearLights[i];auto& l=*a.l;
   flags|=a.local||l.lightk==0?1:l.lightk==1?2:4;
   if(l.ru.z!=0||l.du.z!=0)flags|=8;
  }
  cost05[flags&7]+=s.vertices.size()/10;
  if(flags&8)cost05[8]+=s.vertices.size()/10;
  }''').replace('if(saved)cost05[7]+=s.vertices.size()/10;', '')
  s=s.replace('cost05[10]-=b->count;', 'cost05[10]-=b->count;')
 if '--focus' in sys.argv:
  s=s.replace('void setMist(', 'void setMist(')
  at('const float offset=fogOffset,scale=fogScale,near2=fogNear2;', 'CostScope costFog{8};cost05[15]+=count;')
  s=s.replace('cost05[8]+=now05()-a;', '')
  s=s.replace('if(saved&&outsideView(low,high)){','if(saved&&outsideView(low,high)){cost05[16]+=s.vertices.size();')
 Path('Sly1-Release/qa_cost.cpp').write_text(s,encoding='utf8')
 if make.use(['-include','pch.h','-O3','-fno-math-errno','-fno-trapping-math','-c','Sly1-Release/qa_cost.cpp','-o','objects/qa_cost.o'],'qa_cost').returncode:raise RuntimeError(Path('logs/qa_cost.log').read_text()[-1200:])

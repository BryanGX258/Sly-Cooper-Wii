"""Compare scalar and paired outputs in a single QA run, on the same world state."""
from pathlib import Path
def instrument(make):
 s=Path('Sly1-Release/render.cpp').read_text(encoding='utf8')
 def add(src,extra):
  nonlocal s
  assert s.count(src)==1,src
  s=s.replace(src,src+extra)
 s='extern "C" {unsigned qaPairs[8]={};}\n'+s
 add('rigidPairs(dst,normals,src,count/2,model,scroll,low,high);',"""
   vec3 lo2(1e36f),hi2(-1e36f);
   const vec3 aa(model[0]),bb(model[1]),cc(model[2]),dd(model[3]);
   for(unsigned t=0;t<(count&~1u);t++){
    vec3 x=src[t].pos,n=src[t].normal;
    vec3 p=(aa*x.x+bb*x.y)+(cc*x.z+dd);
    vec3 ref=normal((aa*n.x+bb*n.y)+cc*n.z);
    ++qaPairs[2];
    if(p!=dst[t].pos||dst[t].uv!=src[t].uv+scroll)++qaPairs[3];
    if(normals[t]!=ref)++qaPairs[4];
    lo2=glm::min(lo2,p);hi2=glm::max(hi2,p);
   }
   if(lo2!=low||hi2!=high)++qaPairs[5];
""")
 add('shadePairs(dest,norm,verts,count/2,self,op,useFog);',"""
   for(unsigned t=0;t<(count&~1u);t++){
    auto& cur=dest[t];Point orig=cur;
    illuminate(orig,norm[t],verts[t].color,self,op,useFog?fog(orig.pos,op):0);
    ++qaPairs[0];
    if(cur.spec!=orig.spec||cur.color!=orig.color){
     ++qaPairs[1];
    }
   }
""")
 add('fogPairs(p,count/2,eye,strength);',"""
  RO test{};test.uFog=strength;
  for(unsigned i=0;i<(count&~1u);++i){
   ++qaPairs[6];if((p[i].spec&255u)!=byteval(fog(p[i].pos,test)))++qaPairs[7];
  }
""")
 Path('Sly1-Release/qa_pairs.cpp').write_text(s,encoding='utf8')
 if make.use(['-include','pch.h','-O3','-fno-math-errno','-fno-trapping-math','-c','Sly1-Release/qa_pairs.cpp','-o','objects/qa_pairs.o'],'qa_pairs').returncode:
  raise RuntimeError(Path('logs/qa_pairs.log').read_text()[-1280:])
if __name__=='__main__':
 import sys
 from readlevels import folder,read
 frames=sorted(folder(sys.argv[1]).glob('framedump_*.png'),key=lambda p:int(p.stem[10:]))
 for f in reversed(frames):
  a=read(f,True)
  if not a or a[0]!=0x7777:continue
  r=[((a[i]&65535)<<16)+(a[i+1]&65535) for i in range(1,17,2)]
  print('last',read(f)[:2],'lit, changed, rigid, pos/uv, normal, bounds, fog only, changed',r)
  if any(r[i] for i in [1,3,4,5,7]) or r[2]<1000 or r[0]<1000 or r[6]<1000:raise SystemExit(1)
  break
 else:raise ValueError('No telemetry')

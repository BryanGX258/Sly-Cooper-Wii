"""Compare scalar and paired outputs in a single QA run, on the same world state."""
from pathlib import Path
def instrument(make):
 s=Path('Sly1-Release/render.cpp').read_text(encoding='utf8')
 def add(src,extra):
  nonlocal s
  assert s.count(src)==1,src
  s=s.replace(src,src+extra)
 s='extern "C" {unsigned qaPairs[8]={};}\n'+s
 # Compare selection even on hits that short-circuit at the first dynamic
 # light. The reference owns separate storage so it cannot affect reuse.
 ref=Path(__file__).with_name('light_reference.inc').read_text(encoding='utf8')
 ref=ref.replace('nearLights','refLights').replace('nNear','refCount')
 key='static bool gather(const RO& op,const vec3& low,const vec3& high,bool dynamicOnly=false){'
 assert s.count(key)==1
 s=s.replace(key,'''static LocalLight refLights[MAX_LIGHTS*2+1];
static int refCount;
'''+ref+key.replace('gather(','gatherFast('))
 add(' return dynamic;\n}',"""
static bool gather(const RO& op,const vec3& low,const vec3& high,bool dynamicOnly=false){
 bool current=gatherFast(op,low,high,dynamicOnly);
 bool original=gatherReference(op,low,high,dynamicOnly);
 if(current!=original||nNear!=refCount)++qaPairs[5];
 else for(int i=0;i<nNear;i++){
  const auto& a=nearLights[i];const auto& b=refLights[i];
  if(a.l!=b.l||a.dir!=b.dir||a.range2!=b.range2||a.weight!=b.weight||
     a.local!=b.local||a.positional!=b.positional||a.highlight!=b.highlight)++qaPairs[5];
 }
 return current;
}
""")
 add('rigidPairs(dst,normals,src,count/2,model,scroll,low,high,keepUV,runs);',"""
   vec3 lo2(1e36f),hi2(-1e36f);
   const vec3 aa(model[0]),bb(model[1]),cc(model[2]),dd(model[3]);
   for(unsigned t=0;t<(count&~1u);t++){
    vec3 x=src[t].pos,n=src[t].normal;
    vec3 p=(aa*x.x+bb*x.y)+(cc*x.z+dd);
    vec3 ref=normal((aa*n.x+bb*n.y)+cc*n.z);
    ++qaPairs[2];
    if(p!=dst[t].pos||dst[t].uv!=src[t].uv+scroll)++qaPairs[3];
    if(readNormal(normals,t,count,true)!=ref)++qaPairs[4];
    lo2=glm::min(lo2,p);hi2=glm::max(hi2,p);
   }
   if(lo2!=low||hi2!=high)++qaPairs[5];
""")
 add('shadePairs(dest,norm,verts,count/2,self,op,useFog,flat,lanes);',"""
   for(unsigned t=0;t<(count&~1u);t++){
    auto& cur=dest[t];Point orig=cur;
    illuminate(orig,readNormal(norm,t,count,lanes),verts[t].color,self,op,useFog?fog(orig.pos,op):0);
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
 # Check each copied seam against an independent transform and light
 # evaluation of its own record, including the material-specific UV.
 add("fillSeams(output,s.vertices.data(),workCount,s.vertices.size(),runs+workCount/2,scroll,keepUV);","""
  for(unsigned i=workCount;i<s.vertices.size();++i){
   const auto& v=s.vertices[i];Point ref{};
   ref.pos=vec3(o.model*vec4(v.pos,1));ref.uv=v.uv+scroll;
   auto n=normal(glm::mat3(o.model)*v.normal);
   illuminate(ref,n,v.color,s.unSelfIllum,o,atmosphere?fog(ref.pos,o):0);
   ++qaPairs[0];++qaPairs[2];
   if(output[i].pos!=ref.pos||output[i].uv!=ref.uv)++qaPairs[3];
   if(output[i].color!=ref.color||output[i].spec!=ref.spec)++qaPairs[1];
  }
 """)
 # Compare the full four-influence path directly on the current pose.
 import sys
 if '--rig' in sys.argv:
  hook=' return blendLanes(x,n,ids,w,bones,count);'
  assert s.count(hook)==1
  s=s.replace(hook,''' vec3 refNormal=n?*n:vec3(0);
  vec3 refPoint=blendBones(x,n?&refNormal:nullptr,ids,w,bones,count);
  vec3 point=blendLanes(x,n,ids,w,bones,count);
  ++qaPairs[2];
  if(point!=refPoint)++qaPairs[3];
  if(n&&*n!=refNormal)++qaPairs[4];
  return point;''')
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
  print('last',read(f)[:2],'lit, changed, rigid (+ blended with --rig), pos/uv, normal, bounds/lights, fog only, changed',r)
  if any(r[i] for i in [1,3,4,5,7]) or r[2]<1000 or r[0]<1000 or r[6]<1000:raise SystemExit(1)
  break
 else:raise ValueError('No telemetry')

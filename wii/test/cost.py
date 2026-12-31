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
 at('auto state=hit(saved,s,o,scroll,lit);','if(state==BatchState::Ready)cost05[10]+=s.vertices.size();')
 at('if(state==BatchState::Miss){','unsigned missT=now05();cost05[11+(lit?(s.cibnd?2:1):0)]+=s.vertices.size();')
 at('if(gather(o,low,high))saved=nullptr;','unsigned lightT=now05();')
 s=s.replace('remember(saved,s,o,scroll,low,high,lit);','remember(saved,s,o,scroll,low,high,lit);cost05[1]+=now05()-missT;')
 at('s.unSelfIllum,o,atmosphere!=0,flat,lanes);','cost05[2]+=now05()-lightT;')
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
  s=s.replace('auto state=hit(saved,s,o,scroll,lit);','''if(lit)cost05[15]+=s.vertices.size();
  if(lit&&!saved)cost05[g_ptvDrawContext?0:s.cibnd?1:g.poseCount?2:g.pwarpGlob||o.warpType?3:g.fDynamic||o.fDynamic?4:s.vertices.size()<8?5:6]+=s.vertices.size()/10;
  auto state=hit(saved,s,o,scroll,lit);''')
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
 if '--ltypes' in sys.argv:
  s=s.replace('cost05[g_ptvDrawContext?0:s.cibnd?1:g.poseCount?2:g.pwarpGlob||o.warpType?3:g.fDynamic||o.fDynamic?4:s.vertices.size()<8?5:6]+=s.vertices.size()/10;', '(void)0;')
  s=s.replace('if(saved)cost05[7]+=s.vertices.size()/10;', '')
  s=s.replace('if(saved)cost05[8]+=s.vertices.size()/10;', '''if(saved && saved->src){
    unsigned total=s.vertices.size(),point=0,other=0,contribute=0;
    for(int i=0;i<nNear;i++){
     auto& li=nearLights[i];auto& l=*li.l;
     bool isPoint=!li.local&&l.lightk==1;
     if(isPoint)point++;else other++;
     if(isPoint && l.ru.z==0&&l.du.z==0)cost05[0]+=total/10;
     if(isPoint && (l.ru.z!=0||l.du.z!=0))cost05[1]+=total/10;
     if(isPoint && l.ru.x==0&&l.du.x==0&&l.du.y==0&&l.ru.y==0)cost05[2]+=total/10;
     if(!isPoint&&(l.ru.z||l.du.z))cost05[3]+=total/10;
     if(!isPoint&&!(l.ru.z||l.du.z))cost05[4]+=total/10;
    }
    if(!point)cost05[5]+=total/10;
    if(point==1)cost05[6]+=total/10;
    if(point>1)cost05[7]+=total/10;
    if(!atmosphere)cost05[8]+=total/10;
   }''')
 if '--density' in sys.argv:
  # Counts in tens of vertices. Hash collisions can only undercount duplicate vertices.
  s=s.replace('cost05[g_ptvDrawContext?0:s.cibnd?1:g.poseCount?2:g.pwarpGlob||o.warpType?3:g.fDynamic||o.fDynamic?4:s.vertices.size()<8?5:6]+=s.vertices.size()/10;', '(void)0;')
  s=s.replace('if(saved)cost05[7]+=s.vertices.size()/10;', '')
  s=s.replace('if(saved)cost05[8]+=s.vertices.size()/10;', '''if(saved && saved->src){
   unsigned total=s.vertices.size();
   const auto& m=o.model;
   cost05[0]+=total/10;
   if(m[3]==saved->model[3])cost05[1]+=total/10;
   if(m[2]==saved->model[2])cost05[2]+=total/10;
   if(m[0]==saved->model[0])cost05[3]+=total/10;
   unsigned repeats=0,attrs=0,sameN=0,negligible=0;
   static int prev[2048];memset(prev,0,sizeof prev);
   for(unsigned t=0;t<total;t++){
    auto& v=s.vertices[t];
    unsigned q[3];memcpy(q,&v.pos,12);
    auto& slot=prev[((q[0]*3u^q[1]*7u^q[2])*2654435761u)>>21];
    if(slot && s.vertices[slot-1].pos==v.pos){
     auto& a=s.vertices[slot-1];++repeats;
     if(a.normal==v.normal&&a.color==v.color)++attrs;
    }
    if(t && s.vertices[t-1].normal==v.normal)++sameN;
    slot=t+1;
    bool flag=false;
    for(int z=0;z<nNear;z++){
     auto& l=nearLights[z];if(l.l->lightk!=1)continue;
     auto d=vec3(l.l->pos)-output[t].pos;
     if(glm::dot(d,d)<=l.range2)flag=true;
    }
    if(!flag)++negligible;
   }
   cost05[4]+=repeats/10;cost05[5]+=attrs/10;cost05[6]+=sameN/10;cost05[7]+=negligible/10;
   cost05[8]+=(total>=128?total:0)/10;
  }''')
 if '--focus' in sys.argv:
  at(' Point* p,unsigned count,vec3 eye,float strength){', 'CostScope costFog{8};cost05[15]+=count;')
  s=s.replace('cost05[8]+=now05()-a;', '')
  s=s.replace('if(saved&&outsideView(low,high)){','if(saved&&outsideView(low,high)){cost05[16]+=s.vertices.size();')
 if '--lamp' in sys.argv:
  # Shadow pass and scene counts are separate from the light histograms.
  assert '--reason' in sys.argv
  s='static unsigned lamp[17];\n'+s
  at('memset(cost05,0,sizeof cost05);','memset(lamp,0,sizeof lamp);')
  at('  lightMesh(output,normals.data(),s.vertices.data(),workCount,s.unSelfIllum,o,atmosphere!=0,flat,lanes);','''
   {
    unsigned cnt=workCount,nd=0,nh=0,nu=0,np=0;bool gray=true;
    for(int i=0;i<nNear;i++){
     const auto& a=nearLights[i];const auto& ll=*a.l;
     nd+=!a.positional;nh+=a.highlight;
     if(a.highlight)gray&=ll.color.r==ll.color.g&&ll.color.r==ll.color.b;
     if(a.positional){
       np++;
       if(ll.ru.x==0&&ll.ru.y==0&&ll.ru.z==0)nu++;
       if(ll.ru.x==0&&ll.du.x==0)lamp[14]+=cnt;
       if(ll.ru.y==0&&ll.du.y==0)lamp[15]+=cnt;
     }
    }
    lamp[0]+=cnt;
    if(nd==1&&nh<=1&&!nearLights[0].positional&&nearLights[0].weight==1)lamp[1]+=cnt;
    if(nd==1&&nh<=1&&!nearLights[nNear-1].positional&&nearLights[nNear-1].weight==1)lamp[2]+=cnt;
    if(nh>1)lamp[3]+=cnt;
    bool same=true,flat=true,clear=true;
    for(unsigned j=0;j<cnt;j++){
     same&=s.vertices[0].color==s.vertices[j].color;
     flat&=readNormal(normals.data(),0,cnt,lanes)==readNormal(normals.data(),j,cnt,lanes);
     clear&=(output[j].spec&255)==0;
     if((j&1)&&readNormal(normals.data(),j-1,cnt,lanes)==readNormal(normals.data(),j,cnt,lanes))lamp[5]+=2;
    }
    if(same)lamp[4]+=cnt;
    if(clear)lamp[6]+=cnt;
    if(flat)lamp[7]+=cnt;
    if(gray)lamp[8]+=cnt;
    lamp[9]+=cnt*np;lamp[10]+=cnt*nu;
    if(!nh)lamp[11]+=cnt;
    if(nd==1&&nh==1&&!nearLights[0].positional&&nearLights[0].highlight)lamp[12]+=cnt;
    if(nd==1&&nh==1&&!nearLights[nNear-1].positional&&nearLights[nNear-1].highlight)lamp[13]+=cnt;
    if(!nNear)lamp[16]+=cnt;
   }''')
  at('CostScope worldCost{7};','struct SaveLamp{~SaveLamp(){memcpy(cost05,lamp,sizeof lamp);}} saveLamp;')
 if '--lamp-detail' in sys.argv:
  assert '--lamp' in sys.argv
  # Count how often the last light actually adds a highlight. Remaining
  # words are the last lights' coefficients in thousandths.
  a=s.index('    unsigned cnt=workCount,nd=0,')
  b=s.index('   }',s.index('    if(!nNear)lamp[16]+=cnt;',a))
  s=s[:a]+'''    if(nNear){
     auto& d=nearLights[nNear-1];auto& dl=*d.l;
     for(unsigned i=0;i<workCount;i++){
      auto spec=output[i].spec;
      if(!(spec>>8))lamp[0]++;
      if((spec&0xff)==0)lamp[1]++;
      if(!(output[i].color>>24))lamp[2]++;
      float tt=glm::dot(readNormal(normals.data(),i,workCount,lanes),d.dir);float basis=tt+tt*tt*tt;
      if(dl.ru.z*basis+dl.du.z<=0)lamp[3]++;
      if(dl.ru.x*basis+dl.du.x<=0)lamp[4]++;
      lamp[5]++;
     }
     if(saved && saved->src && nNear>1 && !d.positional && nearLights[0].positional){
      int j=6;
      for(float v:{d.dir.x,d.dir.y,d.dir.z,dl.ru.x,dl.ru.y,dl.ru.z,dl.du.x,dl.du.y,dl.du.z,nearLights[0].l->ru.y,nearLights[0].l->du.y}){
       lamp[j]=unsigned(int(v*(j>9?10000.f:1000.f))*(j==9?10:1));++j;
      }
     }
    }
''' +s[b:]
 if '--tide' in sys.argv:
  # Inspect repeated submesh transformations, indexed traffic and out-of-view work.
  assert '--reason' in sys.argv
  s='static unsigned tide[17];\n'+s
  at('memset(cost05,0,sizeof cost05);','memset(tide,0,sizeof tide);')
  at(' if(state==BatchState::Miss){','''
  {
    unsigned n=s.vertices.size();
    if(s.cibnd){
     tide[11]+=n;
     for(auto& v:s.vertices){
      vec4 w=v.boneWeights;
      if(w.x==1.f&&!w.y&&!w.z&&!w.w)tide[12]++;
      if(!w.x&&!w.y&&!w.z&&!w.w)tide[13]++;
     }
    }
    if(saved&&saved->src){
     if(saved->first)tide[0]+=n;
     const auto& m=saved->model;const auto& next=o.model;
     bool moved=false;
     unsigned diff=0;
     for(unsigned i=0;i<4;i++)for(unsigned j=0;j<3;j++)diff+=(m[i][j]!=next[i][j]);
     if(!diff)tide[1]+=n;
     if(diff<=4)tide[2]+=n;
     if(vec3(m[3])==vec3(next[3]))tide[3]+=n;
     static mat4 last; if(last==next)tide[4]+=n;last=next;
     if(saved->submitted==unsigned(g_cframe))tide[5]+=n;
     if(n<24)tide[6]+=n;
     if(saved->first&&saved->flatColor)tide[7]+=n;
     if(saved->first&&saved->du==scroll.x&&saved->dv==scroll.y)tide[8]+=n;
     for(auto& v:s.vertices){
      if(v.normal==vec3(0))tide[9]++;
     }
    }
  }
''')
  at('if(saved&&outsideView(low,high)){','tide[10]+=s.vertices.size();')
  at(' faces=s.indices.data();','''
 if(!indexed){
   tide[14]+=s.vertices.size();tide[15]+=s.indices.size()*3;
   if(s.indices.size()>=32 && s.indices.size()*3>=s.vertices.size()*2)tide[16]+=s.vertices.size();
 }
''')
  at('CostScope worldCost{7};','struct SaveTide{~SaveTide(){memcpy(cost05,tide,sizeof tide);}} saveTide;')
 if '--reef' in sys.argv:
  assert '--reason' in sys.argv and '--tide' in sys.argv
  s=s.replace('memcpy(cost05,tide,sizeof tide);','memcpy(cost05,reef,sizeof reef);')
  s='static unsigned reef[17];\n'+s
  at('memset(tide,0,sizeof tide);','memset(reef,0,sizeof reef);')
  at('  lightMesh(output,normals.data(),s.vertices.data(),workCount,s.unSelfIllum,o,atmosphere!=0,flat,lanes);','''
   {
    unsigned total=workCount;
    if(s.cibnd){
     reef[11]+=total;
     for(unsigned i=0;i<total;i++){
      auto& v=s.vertices[i];
      if(i&&!memcmp(&v.boneIndices,&s.vertices[i-1].boneIndices,32))++reef[12];
      if(v.boneWeights.z||v.boneWeights.w)++reef[13];
     }
    }
    if(saved&&saved->src&&saved->first){
     reef[0]+=total;
     unsigned p=0;
     for(int k=0;k<nNear;k++)if(nearLights[k].positional)++p;
     reef[1+std::min(p,3u)]+=total;
     if(nNear&&nearLights[nNear-1].highlight)reef[5]+=total;
     if(nNear){
      auto& c=nearLights[nNear-1].l->color;
      if(c.r==c.g&&c.g==c.b)reef[6]+=total;
     }
     if(g_psw->lsmDefault.uShadow==0)reef[7]+=total;
     for(unsigned i=0;i<total;i++){
      auto& v=s.vertices[i];
      if(!(output[i].spec>>8))++reef[8];
      if(!(output[i].spec&255))++reef[9];
      if((output[i].spec&255)==255)++reef[10];
      for(unsigned j=0;j<i;j++)if(!memcmp(&s.vertices[j],&v,40)){++reef[14];break;}
      for(unsigned j=0;j<i;j++)if(!memcmp(&s.vertices[j].normal,&v.normal,12)){++reef[15];break;}
      for(unsigned j=0;j<i;j++)if(!memcmp(&s.vertices[j].pos,&v.pos,12)){++reef[16];break;}
     }
    }
   }
''')
 if '--surf' in sys.argv:
  assert '--reason' in sys.argv and '--tide' in sys.argv
  s=s.replace('memcpy(cost05,tide,sizeof tide);','memcpy(cost05,surf,sizeof surf);')
  s='static unsigned surf[17];\n'+s
  at('memset(tide,0,sizeof tide);','memset(surf,0,sizeof surf);')
  at('if(saved&&outsideView(low,high)){','surf[0]+=s.vertices.size();')
  at('  lightMesh(output,normals.data(),s.vertices.data(),workCount,s.unSelfIllum,o,atmosphere!=0,flat,lanes);',"""
   {
    unsigned n=workCount;surf[1]+=n;
    if(!saved)surf[2]+=n;
    if(!lanes)surf[3]+=n;
    if(flat)surf[4]+=n;
    if(nNear&&nearLights[nNear-1].highlight)surf[5]+=n;
    if(nNear)surf[6+std::min(3,nNear-1)]+=n;
    unsigned nz=0;
    for(unsigned i=0;i<n;++i) if(output[i].spec&255)nz++;
    surf[10]+=nz;
    if(!nz)surf[11]+=n;
    for(int i=0;i<nNear;++i)if(nearLights[i].positional){
     const auto& li=*nearLights[i].l;
     surf[12]+=n;
     if(!li.ru.y)surf[13]+=n;
     if(!li.du.y)surf[14]+=n;
     if(li.constant<=0.f)surf[15]+=n;
     if(!li.invDst)surf[16]+=n;
    }
   }
""")
 if '--outline' in sys.argv:
  assert '--reason' in sys.argv and '--tide' in sys.argv
  s=s.replace('memcpy(cost05,tide,sizeof tide);','memcpy(cost05,outline,sizeof outline);')
  s='static unsigned outline[17];\n'+s
  at('memset(tide,0,sizeof tide);','memset(outline,0,sizeof outline);')
  at(' if(uv.size()<count)uv.resize(count);','outline[0]+=count;')
  at('  for(auto& tri:s.indices){','outline[1]++;')
  at('if(flat&&(hi.x-lo.x)*(hi.y-lo.y)>100.f){','outline[2]++;')
  at('     if(end>=begin)memset(mask+128*y+begin,shade,end-begin+1);','outline[3]++;')
  at('    const int left=int(lo.x),right=int(hi.x);','outline[flat?4:5]+=(bottom-top+1)*(right-left+1);')
  at(' const size_t n=g.edgePoints.size();','outline[6]+=n;')
  at('    vec3 x=pose(vec3(e.position),nullptr,set,g,index);','outline[7]++;')
  at('    if(skinned)x=skin(x,nullptr,e.boneIndices,e.boneWeights,set);','outline[8]+=skinned;')
  at(' if(!w.z&&!w.w){','outline[9]++;')
  at(' return blendLanes(x,n,ids,w,bones,count);','')
  s=s.replace(' return blendLanes(x,n,ids,w,bones,count);',' outline[n?10:11]++;return blendLanes(x,n,ids,w,bones,count);')
  at('  if(saved&&saved->src&&saved->first&&saved->count==workCount&&!localLight){','outline[12]+=workCount;')
  at('    runs=planData+saved->aliasAt;','outline[13]+=saved->count-workCount;for(unsigned q=0;q<workCount/2;++q)if(runs[q])outline[14]+=2;')
  at('   unsigned ix=aliases[n+i];','outline[7]++;outline[8]+=skinned;')
  at(' if(!activePoses)return p;','outline[15]++;')
  at('  for(unsigned j=0;j<activePoses;++j){','outline[16]++;')
 Path('Sly1-Release/qa_cost.cpp').write_text(s,encoding='utf8')
 if make.use(['-include','pch.h','-O3','-fno-math-errno','-fno-trapping-math','-c','Sly1-Release/qa_cost.cpp','-o','objects/qa_cost.o'],'qa_cost').returncode:raise RuntimeError(Path('logs/qa_cost.log').read_text()[-1200:])

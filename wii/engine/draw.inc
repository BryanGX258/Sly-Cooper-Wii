#include "raster.hpp"
#include "wii_world.h"
#include "dysh.h"
namespace gxdraw {
static inline float invlength(float d){
 // Positive inputs only. Two Newton steps refine the PowerPC estimate.
 double approx;asm("frsqrte %0,%1":"=f"(approx):"f"(double(d)));
 float x=float(approx);x=x*(1.5f-(0.5f*d*x)*x);return x*(1.5f-(0.5f*d*x)*x);
}
static vec3 normal(vec3 v){
 float d=glm::dot(v,v);return d>1e-8f?v*invlength(d):vec3(0.f);
}
// rigid transforms
static int dyn;
// Consecutive geometry uses one camera until a callback changes projection or vertex format.
static bool viewOpen;
static void setupFog();
static void openView(){if(!viewOpen){camera();setupFog();viewOpen=true;}}
static void closeView(){if(viewOpen){cane_restore();viewOpen=false;}}
// Keep GLM's grouping for mat4 * position and mat3 * normal. The renderer
// consumes XYZ only, so the fourth row of the blend is never needed.
static inline __attribute__((always_inline)) vec3 applyBones(
 vec3 x,vec3* n,vec3 a,vec3 b,vec3 c,vec3 d){
 if(n)*n=normal((a*n->x+b*n->y)+c*n->z);
 return (a*x.x+b*x.y)+(c*x.z+d);
}
// Keep the general four-influence path out of the rigid vertex loop. This
// avoids saving the blend's nonvolatile FP registers on every rigid vertex.
static __attribute__((noinline)) vec3 blendBones(vec3 x,vec3* n,const glm::uvec4& ids,
 const vec4& w,const mat4* bones,unsigned count){
 vec3 a(0.f),b(0.f),c(0.f),d(0.f);
 float amount=0;
 for(unsigned i=0;i<4;i++)if(w[i]&&ids[i]<count){
  const mat4& m=bones[ids[i]];
  a+=vec3(m[0])*w[i];b+=vec3(m[1])*w[i];
  c+=vec3(m[2])*w[i];d+=vec3(m[3])*w[i];
  amount+=w[i];
 }
 if(amount<=0)return x;
 return applyBones(x,n,a,b,c,d);
}
// paired influences
static inline __attribute__((always_inline)) vec3 skin(vec3 x,vec3* n,const glm::uvec4& ids,vec4 w,const GLOBSET* set){
 if(!set||set->boneMatrices.empty()||g_fDisableSkin)return x;
 const unsigned count=set->boneMatrices.size();
 const auto* bones=set->boneMatrices.data();
 if(!w.z&&!w.w){
  if(!w.y&&!w.x)return x;
  if((w.x==1.f&&!w.y)||(!w.x&&w.y==1.f)){
   unsigned bone=w.x?ids.x:ids.y;
   if(bone>=count)return x;
   const mat4& m=bones[bone];
   return applyBones(x,n,vec3(m[0]),vec3(m[1]),vec3(m[2]),vec3(m[3]));
  }
  if(w.x>0&&w.y>0&&ids.x<count&&ids.y<count){
   const auto& l=bones[ids.x];const auto& r=bones[ids.y];
   auto column=[&](int i){return vec3(l[i])*w.x+vec3(r[i])*w.y;};
   return applyBones(x,n,column(0),column(1),column(2),column(3));
  }
 }
 return blendLanes(x,n,ids,w,bones,count);
}
// Most morph weights are zero. Snapshot their nonzero indices once
// per draw, retaining the source order and current weights. A large
// active set falls back to the general loop.
static unsigned poseIds[32],activePoses;
static inline void selectPoses(const GLOBSET* set,const GLOB& g){
 activePoses=0;
 if(!set||g_fDisablePoses||!g.poseCount)return;
 unsigned total=std::min(unsigned(g.poseCount),unsigned(set->agPoses.size()));
 for(unsigned i=0;i<total;++i)if(set->agPoses[i]){
  if(activePoses==32){activePoses=33;return;}
  poseIds[activePoses++]=i;
 }
}
static inline vec3 pose(vec3 p,vec3* n,const GLOBSET* set,const GLOB& g,unsigned id){
 if(!activePoses)return p;
 const auto& displacements=n?g.poseDpos:g.edgePoseDpos;
 const unsigned first=id*g.poseCount;
 if(first>=displacements.size())return p;
 const unsigned count=std::min({unsigned(g.poseCount),unsigned(set->agPoses.size()),
                                unsigned(displacements.size()-first)});
 const unsigned normals=n&&first<g.poseDnormal.size()?unsigned(g.poseDnormal.size()-first):0;
 const auto* delta=displacements.data()+first;
 const auto* dn=normals?g.poseDnormal.data()+first:nullptr;
 const auto* weights=set->agPoses.data();
 if(activePoses<=32){
  for(unsigned j=0;j<activePoses;++j){
   unsigned i=poseIds[j];if(i>=count)break;
   const float w=weights[i];
   p+=vec3(delta[i])*w;
   if(i<normals)*n+=vec3(dn[i])*w;
  }
  return p;
 }
 for(unsigned i=0;i<count;i++){
  const float w=weights[i];
  if(!w)continue;
  p+=vec3(delta[i])*w;
  if(i<normals)*n+=vec3(dn[i])*w;
 }
 return p;
}
// fast byte stores
static float fogNear2, fogOffset, fogScale, fogMax;
static unsigned fogRevision,viewAtmosphere;
static void updatePairFog();
static void setupFog(){
 static vec3 eye;
 static float alpha;
 static int kind;
 viewAtmosphere=g_fogType&&g_pcm->rgbaFog.a>0?pack(g_pcm->rgbaFog)|1u:0;
 float a=fabsf(g_pcm->sNearFog),b=fabsf(g_pcm->sFarFog);
 float offset=a,scale=1.f/std::max(b-a,1.e-6f);
 if(g_fogType==1){
  offset=1.f/std::max(a,1.e-6f);
  scale=1.f/std::max(offset-1.f/std::max(b,1.e-6f),1.e-6f);
 }
 // Distance fog is independent of camera rotation. A view or parameter
 // change invalidates only fog, leaving the underlying lighting intact.
 if(!fogRevision || kind!=g_fogType || eye!=g_pcm->pos || alpha!=g_pcm->rgbaFog.a ||
    fogNear2!=a*a || fogOffset!=offset || fogScale!=scale || fogMax!=g_pcm->uFogMax){
  eye=g_pcm->pos;alpha=g_pcm->rgbaFog.a;kind=g_fogType;
  fogNear2=a*a;fogOffset=offset;fogScale=scale;fogMax=g_pcm->uFogMax;
  if(!++fogRevision)++fogRevision;
 }
 updatePairFog();
}
static inline __attribute__((always_inline)) float fog(vec3 pos,const RO& op){
 vec3 delta=g_pcm->pos-pos;float zz=glm::dot(delta,delta);
 if(zz<=fogNear2)return 0;
 float inv=zz>1.e-8f?invlength(zz):1.e4f;
 float t=(g_fogType==1?fogOffset-inv:zz*inv-fogOffset)*fogScale;
 return clamp01(clamp01(t)*fogMax*(op.uFog>=.001f?op.uFog:1.f)*g_pcm->rgbaFog.a);
}
struct LocalLight{
 const LIGHTBLK* l;vec3 dir;float range2,weight;bool local;
 // Decode once per draw. Positional lights in the graveyard usually
 // affect the shadow and midtone coefficients only.
 unsigned char positional,highlight;
};
static LocalLight nearLights[2*MAX_LIGHTS+1];
static int nNear;
// PrepareSwLights has just rebuilt the dynamic packets and selected the
// current zone. Keep both ordered ranges strictly local to this view.
// xyz holds the point position or a normalized world direction. Actors
// still use the unnormalized source direction and their own model matrix.
struct ViewLight{
 const LIGHTBLK* l;
 vec3 xyz;
 float range2;
 unsigned char bounded,positional,projector,highlight;
};
static ViewLight viewLights[MAX_LIGHTS*2];
static unsigned staticEnd,lightsEnd;
static inline ViewLight prepareLight(const LIGHTBLK& l){
 bool point=l.lightk==LIGHTK_Position;
 bool bounded=point&&l.constant<0.f&&l.invDst>0.f;
 float range2=1.e36f;
 if(bounded){
  float radius=-l.invDst/l.constant;
  range2=radius*radius*1.00001f;
 }
 return {&l,point?vec3(l.pos):normal(vec3(l.dir)),range2,
         (unsigned char)bounded,(unsigned char)point,(unsigned char)(l.lightk>=LIGHTK_Frustrum),
         (unsigned char)(l.ru.z!=0||l.du.z!=0)};
}
static void prepareViewLights(){
 lightsEnd=0;
 auto append=[](int count,const int* indices){
  for(int i=0;i<count;i++){
   unsigned ix=indices[i];
   if(ix<lightBlk.size())viewLights[lightsEnd++]=prepareLight(lightBlk[ix]);
  }
 };
 append(activeLights.numStaticLights,activeLights.staticLightIndices);
 staticEnd=lightsEnd;
 append(activeLights.numDynamicLights,activeLights.dynamicLightIndices);
}
static inline bool reaches(const ViewLight& v,const vec3& low,const vec3& high){
 if(v.bounded){
  vec3 d;
  for(unsigned j=0;j<3;j++){
   float a=v.xyz[j];
   d[j]=a-smaller(bigger(a,low[j]),high[j]);
  }
  if(glm::dot(d,d)>v.range2)return false;
 }else if(v.projector){
  vec3 c=(low+high)*.5f,e=(high-low)*.5f;
  const auto& m=v.l->matFrustrum;vec4 h=m*vec4(c,1);
  vec4 pad=glm::abs(m[0])*e.x+glm::abs(m[1])*e.y+glm::abs(m[2])*e.z;
  float w=h.w+pad.w+.001f;
  if(w<0||fabsf(h.x)>w+pad.x||fabsf(h.y)>w+pad.y||fabsf(h.z)>w+pad.z)return false;
 }
 return true;
}
static inline void appendWorld(const ViewLight& v){
 nearLights[nNear++]={v.l,v.positional?vec3(0):v.xyz,v.range2,1,false,v.positional,v.highlight};
}
static void appendActor(const ViewLight& v,const RO& op){
 const LIGHTBLK& l=*v.l;
 vec3 dir(l.dir);float k=1;
 if(v.positional){
  dir=v.xyz-vec3(op.posCenter);
  float d=glm::dot(dir,dir);if(d<=1.e-8f)return;
  k=sat(l.constant+l.invDst*invlength(d));
 }else if(v.projector){
  vec4 h=l.matFrustrum*vec4(vec3(op.posCenter),1);
  if(h.w<=0||fabsf(h.x)>h.w||fabsf(h.y)>h.w||fabsf(h.z)>h.w)return;
  vec2 q=glm::abs(vec2(h)/h.w);
  auto f=glm::clamp(l.falloffScale*vec4(q,glm::dot(q,q),h.w)+l.falloffBias,vec4(0),vec4(1));
  k=f.x*f.y*f.z*f.w;
 }
 if(k>0)nearLights[nNear++]={&l,normal(glm::transpose(glm::mat3(op.model))*dir),0,k,true,0,v.highlight};
}
// Submeshes of one local actor share the same centre, model matrix and
// light flags. Any different query invalidates this reuse immediately.
static const RO* localOwner;
static bool localDynamic;
// A cache hit only needs to know if a dynamic light reaches this AABB.
static bool gather(const RO& op,const vec3& low,const vec3& high,bool dynamicOnly=false){
 if(localOwner==&op&&!dynamicOnly&&!g_ptvDrawContext)return localDynamic;
 localOwner=nullptr;
 nNear=0;
 if(g_ptvDrawContext){
  auto v=prepareLight(wiiTvLights[g_ptvDrawContext==&g_tvRight?1:0]);
  if(reaches(v,low,high))appendWorld(v);
  return true;
 }
 const bool local=op.fDynamic==1&&op.trlk==TRLK_Dynamic;
 unsigned end=op.fDynamicLight||op.trlk==TRLK_Dynamic?lightsEnd:staticEnd;
 bool dynamic=false;
 for(unsigned i=dynamicOnly?staticEnd:0;i<end;i++){
  const auto& v=viewLights[i];
  if(op.fDynamic&&v.l->fExcludeDynamicObjects)continue;
  if(local){
   int before=nNear;
   appendActor(v,op);
   if(nNear==before)continue;
  }else{
   if(!reaches(v,low,high))continue;
   appendWorld(v);
  }
  if(dynamicOnly)return true;
  if(i>=staticEnd)dynamic=true;
 }
 if(local&&!dynamicOnly){localOwner=&op;localDynamic=dynamic;}
 return dynamic;
}
// paired calculations
static void illuminate(Point& dst,vec3 n,vec4 base,float self,const RO& op,float mist){
 float sh=g_psw->lsmDefault.uShadow,mid=g_psw->lsmDefault.uMidtone+self*.000031f;
 vec3 hi(0.f);
 auto add=[&](const LocalLight& src){
  const LIGHTBLK& l=*src.l;
  vec3 dir(src.dir);float k=src.weight;
  if(!src.local && l.lightk==LIGHTK_Position){
   dir=vec3(l.pos)-dst.pos;
   float d=glm::dot(dir,dir);if(d<1.e-12f||d>src.range2)return;
   float inv=invlength(d);k=sat(l.constant+l.invDst*inv);if(k<=0)return;dir*=inv;
  }else if(!src.local && l.lightk>=LIGHTK_Frustrum){
   vec4 h=l.matFrustrum*vec4(dst.pos,1);
   if(h.w<=0||fabsf(h.x)>h.w||fabsf(h.y)>h.w||fabsf(h.z)>h.w)return;
   vec2 q=glm::abs(vec2(h)/h.w);
   auto f=glm::clamp(l.falloffScale*vec4(q,glm::dot(q,q),h.w)+l.falloffBias,vec4(0),vec4(1));
   k=f.x*f.y*f.z*f.w;
  }
  float dp=glm::dot(n,dir);
  float basis=dp+dp*dp*dp;
  sh+=bigger(l.ru.x*basis+l.du.x,0.f)*k;
  mid+=bigger(l.ru.y*basis+l.du.y,0.f)*k;
  hi+=vec3(l.color)*(bigger(l.ru.z*basis+l.du.z,0.f)*k);
 };
 for(int i=0;i<nNear;i++)add(nearLights[i]);
 float left=clamp01(1-bigger(bigger(hi.x,hi.y),hi.z));
 float m=smaller(bigger(mid,0.f),left);
 float a=smaller(bigger(sh,0.f),left-m);
 float lum=(base.r+base.g+base.b)*(op.darken/3.f);
 writeRgba(dst.color,lum*a,lum*m,0,base.a*op.uAlpha);
 const vec3 rgb=vec3(smaller(hi.x,1),smaller(hi.y,1),smaller(hi.z,1))*lum;
 writeRgba(dst.spec,rgb.x,rgb.y,rgb.z,mist);
}
static __attribute__((noinline)) void lightMesh(Point* __restrict__ dest,const vec3* __restrict__ norm,
 const VERTICE* __restrict__ verts,unsigned count,float self,const RO& op,bool useFog,bool flat,bool lanes){
 unsigned j=0;
 if(count>=10){
  bool paired=true;
  for(int i=0;i<nNear;i++)if(!nearLights[i].local&&nearLights[i].l->lightk>=LIGHTK_Frustrum){paired=false;break;}
  if(paired){
   shadePairs(dest,norm,verts,count/2,self,op,useFog,flat,lanes);
   j=count&~1u;
  }
 }
 for(;j<count;j++){
  auto& p=dest[j];float f=useFog?fog(p.pos,op):0;
  illuminate(p,readNormal(norm,j,count,lanes),verts[j].color,self,op,f);
 }
}
static std::vector<Point> pts,projPts;
// Temporary vertices are always sent by value. Static page data remains
// valid through the frame fence, including both translucent passes.
static const Point* drawPoints;
static int zWrite,zTest,blend,cutoff;
static unsigned diffuse,ambient,specular,atmosphere;
static const INDICE* faces;
// static lighting cache
static void draw(unsigned first,unsigned n,int mode,int z,int cutoff){
 cane_pass(diffuse,ambient,specular,mode,z,zTest,cutoff,atmosphere,0);
 if(indexed&&n>=36){
  auto& b=*indexed;
  Point* base=&b==&streamBatch?b.first:(b.page?pages[b.page-1]:baked);
  cane_indexed(base,unsigned(b.first-base),faces+first/3,n,b.dirty?b.count:0);
  b.dirty=false;pageInFlight=true;b.submitted=queuedFrame=g_cframe;
 }else cane_batch(drawPoints,faces+first/3,n,0);
}
static void shadows(const SUBGLOB& s,const RPL& r){
 const auto& o=r.ro;
 if(!activeShadows.numShadows||!(o.grfglob&3)||!zWrite||!zTest)return;
 vec3 center(o.model*vec4(s.posCenter,1));
 for(int i=0;i<activeShadows.numShadows;i++){
  unsigned ix=activeShadows.shadowsIndices[i];
  if(ix>=shadowBlk.size())continue;
  const auto& a=shadowBlk[ix];
  if(!((o.grfglob&1&&a.shdk==2)||(o.grfglob&2&&a.shdk==3)))continue;
  float range=a.sRadiusEffect+r.pglob->rSubglobRadius*s.sRadius;
  vec3 d=center-vec3(a.posEffect);if(glm::dot(d,d)>range*range)continue;
  if(unsigned(a.textureSlot)>=wiiShadowTextures.size()||!wiiShadowTextures[a.textureSlot])continue;
  unsigned opacity=byteval(a.rgba.a);
  if(!opacity)continue;
  if(projPts.size()<s.vertices.size())projPts.resize(s.vertices.size());
  for(size_t j=0;j<s.vertices.size();++j){
   auto& p=projPts[j];p.pos=drawPoints[j].pos;
   vec4 q=a.matWorldToUv*vec4(p.pos,1);
   float w=std::max(a.wMin,std::min(q.w,a.wMax));
   p.uv=fabsf(w)>1.e-5f?(vec2(q)+.5f*(w-q.w))/w:vec2(0);
   p.color=0xffffff00u|(q.w>=a.wFadeMin?opacity:0u);p.spec=0;
  }
  cane_pass(wiiShadowTextures[a.textureSlot],0,0,a.fDynamic?5:4,0,1,0,0,1);
  cane_batch(projPts.data(),s.indices.data(),s.indexCount,0);
 }
}
static void part(RPL& r,const SUBGLOB& s,const GLOBSET* set){
 if(s.vertices.empty()||s.indices.empty()||!s.pshd)return;
 auto& g=*r.pglob;auto& o=r.ro;const SHD& mat=*s.pshd;
 const SAI* anim=s.uvSai;
 vec2 scroll=anim&&(anim->grfsai&2)?vec2(anim->tcx.du,anim->tcx.dv):vec2(0);
 diffuse=ambient=specular=0;
 if(!mat.atex.empty()){
  auto& t=mat.atex[0];
  int frame=std::clamp(anim?int(anim->iframe):0,0,std::max(0,int(t.abmp.size())-1));
  auto pick=[&](const auto& v)->unsigned{return frame<int(v.size())?v[frame]:0;};
  diffuse=pick(t.glDiffuseMap);
  if(!diffuse&&frame<int(t.abmp.size())&&t.abmp[frame])diffuse=t.abmp[frame]->glDiffuseMap;
  if(mat.shdk==SHDK_ThreeWay){ambient=pick(t.glShadowMap);specular=pick(t.glSaturateMap);}
 }
 bool volume=mat.shdk==SHDK_ProjectedVolume;
 if(volume&&!(mat.grfshd&2))diffuse=0;
 unsigned volumeColor=0;
 if(volume){
  // GS packet halves colour bytes but uses 0x80 for full opacity.
  auto halfByte=[](float x){return (int(sat(x)*255.f+.5f)+1)>>1;};
  const auto& v=mat.rgbaVolume;
  float a=int(halfByte(v.a)*sat(o.uAlpha))/128.f;
  volumeColor=pack({vec3(halfByte(v.r),halfByte(v.g),halfByte(v.b))*(o.darken/255.f),a});
 }
 bool localLight=o.fDynamic==1&&!g_ptvDrawContext&&o.trlk==TRLK_Dynamic;
 atmosphere=g_ptvDrawContext?0:viewAtmosphere;
 static std::vector<vec3> normals;bool lit=ambient&&specular;
 // An unlit rigid colour stream can also reuse its world coordinates.
 // Keep volume colour, partially loaded light maps and animation out.
 bool plain=!volume&&mat.shdk!=SHDK_ThreeWay;
 auto* saved=(lit||plain)?lookup(s,g,o):nullptr;
 bool streaming=false;
 // A different instance must not rewrite storage still in use by GX.
 // Fall back to the ordinary frame stream instead of forcing a GPU fence.
 if(!lit&&saved&&saved->src&&pageInFlight&&queuedFrame==unsigned(g_cframe)&&
    saved->submitted==queuedFrame && (saved->lit||saved->hidden||
    saved->count!=s.vertices.size()||saved->darken!=o.darken||saved->alpha!=o.uAlpha||
    saved->du!=scroll.x||saved->dv!=scroll.y||saved->uFog!=o.uFog||
    saved->fogId!=(atmosphere?fogRevision:0)||!sameMatrix(saved->model,o.model)))
  saved=nullptr;
 auto state=hit(saved,s,o,scroll,lit);
 if(state==BatchState::Outside)return;
 if(state==BatchState::Miss){
 beforeWrite(saved);
 vec3 low(1e36f),high(-1e36f);
 if(lit&&normals.size()<s.vertices.size())normals.resize(s.vertices.size());
 // beforeWrite has fenced any outstanding indexed read of this slot.
 // Refill in place, but keep the entry hidden until all checks succeed.
 Point* output;
 bool keepUV=false;
 if(saved&&saved->src&&saved->first&&saved->count==s.vertices.size()){
  keepUV=!saved->hidden && saved->du==scroll.x && saved->dv==scroll.y;
  saved->hidden=true;
  output=saved->first;
 }else if(!saved && (output=transient(s))){
  streaming=true;
 }else{
  if(pts.size()<s.vertices.size())pts.resize(s.vertices.size());
  output=pts.data();
 }
 bool lanes=false;
 unsigned workCount=s.vertices.size();
 const unsigned char* runs=nullptr;
 if(lit&&!s.cibnd&&!activePoses&&!o.warpType){
  if(saved&&saved->src&&saved->first&&saved->count==workCount&&!localLight){
   if(!saved->planned)planRigid(*saved,s.vertices.data());
   if(saved->unique){
    workCount=saved->unique;
    runs=planData+saved->aliasAt;
   }
  }
  auto xf=localLight?rigid<true>:rigid<false>;
  lanes=xf(output,normals.data(),s.vertices.data(),workCount,o.model,scroll,low,high,keepUV,runs);
 }else for(unsigned j=0;j<s.vertices.size();j++){
  const auto& v=s.vertices[j];auto& p=output[j];unsigned vid=s.baseVertex+j;
  vec3 n=v.normal;
  vec3 x=pose(v.pos,&n,set,g,vid);
  if(s.cibnd)x=skin(x,lit?&n:nullptr,v.boneIndices,v.boneWeights,set);
  p.pos=vec3(o.model*vec4(x,1));p.uv=v.uv+scroll;
  if(o.warpType&&g.pwarpGlob)for(int k=0;k<std::min(o.warpCmat,4);k++){
   unsigned m=k*o.warpCvtx+vid;if(m>=g.pwarpGlob->state.size())continue;
   auto& w=g.pwarpGlob->state[m];
   if(o.warpType&WARP_POS)p.pos+=vec3(o.amatDpos[k]*w);
   if(o.warpType&WARP_UV)p.uv+=vec2(o.amatDuv[k]*w);
  }
  if(lit){
   if(localLight)normals[j]=n;
   else{normals[j]=normal(glm::mat3(o.model)*n);low=glm::min(low,p.pos);high=glm::max(high,p.pos);}
  }
  else{
   if(saved){low=glm::min(low,p.pos);high=glm::max(high,p.pos);}
   float f=atmosphere?fog(p.pos,o):0;
   vec4 color=v.color;
   if(volume)p.color=volumeColor;
   else writeRgba(p.color,color.x*o.darken,color.y*o.darken,color.z*o.darken,color.a*o.uAlpha);
   p.spec=byteval(f);
  }
 }
 if(lit){
  if(saved&&outsideView(low,high)){
   if(!saved->src){saved->first=nullptr;saved->src=s.vertices.data();saved->model=o.model;
    saved->count=s.vertices.size();saved->low=low;saved->high=high;saved->lit=true;saved->hidden=true;}
   return;
  }
  if(gather(o,low,high))saved=nullptr;
  bool flat=saved && saved->src && saved->first && saved->count==s.vertices.size() && saved->flatColor;
  lightMesh(output,normals.data(),s.vertices.data(),workCount,s.unSelfIllum,o,atmosphere!=0,flat,lanes);
  if(workCount<s.vertices.size())
   fillSeams(output,s.vertices.data(),workCount,s.vertices.size(),runs+workCount/2,scroll,keepUV);
 }
 drawPoints=output;
 remember(saved,s,o,scroll,low,high,lit);
 }
 indexed=saved&&saved->src&&!saved->hidden&&saved->first&&saved->count==s.vertices.size()?saved:nullptr;
 if(streaming)indexed=&streamBatch;
 faces=s.indices.data();
 int old=blend;
 if(volume)blend=(mat.grfshd&1)?2:1;
 else if(r.rp==RP_Translucent)blend=mat.grfshd==2||mat.grfshd==6?1:2;
 auto fn=g.PFNDRAW?g.PFNDRAW:DrawSubGlob;
 fn(0,0,s.indices.size()*3);
 indexed=nullptr;
 shadows(s,r);blend=old;
}
}
void DrawSubGlob(int,int first,int n){gxdraw::draw(first,n,gxdraw::blend,gxdraw::zWrite,gxdraw::cutoff);}
void DrawTranslucent(int,int first,int n){
 using namespace gxdraw;
 if(zTest&&blend!=2)draw(first,n,blend,1,230);
 draw(first,n,blend,0,zTest&&blend!=2?-230:0);
}
void DrawProjVolume(int,int first,int n){gxdraw::draw(first,n,gxdraw::blend,0,1);}
void DrawMurkClear(int,int first,int n){gxdraw::draw(first,n,1,1,0);}
void DrawMurkFill(int,int first,int n){gxdraw::draw(first,n,1,0,0);}
void DrawGlob(RPL* p){
 if(!p||!p->pglob||!g_pcm)return;
 gxdraw::openView();
 gxdraw::localOwner=nullptr;
 gxdraw::selectPoses(p->palo?&p->palo->globset:nullptr,*p->pglob);
 for(const auto& s:p->pglob->asubglob)gxdraw::part(*p,s,p->palo?&p->palo->globset:nullptr);
 // A queued relight completes here, as in the original DrawGlob. Subsequent
 // submissions still test active dynamic lights and fall back on any miss.
 if(!g_ptvDrawContext&&p->ro.trlk==TRLK_Relight&&p->pglob->trlk==TRLK_BakePending)
  p->pglob->trlk=TRLK_Baked;
}
void FillScreenRect(int r,int g,int b,int a,float x,float y,float right,float bottom,bool additive){
 if(a<=0||right<=x||bottom<=y)return;
 cane_gui_begin(g_gl.width,g_gl.height);
 if(additive)cane_blend(2);
 wii_gui::rect(0,x,y,right-x,bottom-y,glm::vec4(r,g,b,a)/255.f);
 cane_gui_end();
}


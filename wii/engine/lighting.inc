// Bounded static mesh cache. Never cache animated or warped geometry.
// Lighting, UV, opacity and fog can change independently. Shadows always
// use the current frame's projectors, even when all vertex fields match.
extern "C" unsigned gx_world_serial(void);
struct StaticBatch {
 const void* src;
 Point* first;
 unsigned count;
 float alpha,darken,self,du,dv;
 mat4 model;
 vec3 low,high;
 unsigned fogId;
 float uFog;
 int fogByte; // -1 for spatially varying fog
 bool hidden,dirty;
 unsigned char page;
 bool flatColor;
 unsigned submitted;
 unsigned short aliasAt;
 unsigned char unique;
 bool planned,lit;
};

// Per-page hints for rigid batches. Only build a plan after the first
// miss on an already allocated batch. Stationary geometry needs no plan.
static unsigned char planData[49152];
static unsigned planEnd;
static __attribute__((noinline)) void planRigid(StaticBatch& b,const VERTICE* v){
 b.planned=true;b.aliasAt=0;b.unique=0;
 unsigned n=b.count;
 if(n<16||n>128||planEnd+n>sizeof planData)return;
 unsigned char slots[256]={},copies[128];
 unsigned prefix=n;
 for(unsigned j=0;j<n;j++){
  unsigned p[3];memcpy(p,&v[j].pos,12);
  unsigned k=((p[0]*3u^p[1]*7u^p[2])*2654435761u)>>24;
  while(slots[k]&&memcmp(&v[j],&v[slots[k]-1],40))k=(k+1)&255;
  if(!slots[k]){
   if(prefix!=n){prefix=n;break;} // Unordered input: shade all.
   slots[k]=j+1;
  }else{
   if(prefix==n)prefix=j;
   copies[j-prefix]=slots[k]-1;
  }
 }
 if(prefix<12||prefix+3>n)prefix=n;
 unsigned count=prefix/2;
 auto flags=planData+planEnd;
 flags[0]=0;unsigned hits=0;
 for(unsigned j=1;j<count;j++){
  const VERTICE* t=v+2*j;
  flags[j]=!memcmp(&t[0].normal,&t[-2].normal,12)&&!memcmp(&t[1].normal,&t[-1].normal,12);
  hits+=flags[j];
 }
 if(prefix<n||hits>=3){
  b.aliasAt=planEnd;b.unique=prefix;
  if(prefix<n)memcpy(flags+count,copies,n-prefix);
  planEnd+=count+n-prefix;
 }
}
static inline void fillSeams(Point* dst,const VERTICE* src,unsigned first,unsigned end,
                            const unsigned char* alias,vec2 scroll,bool keepUV){
 for(unsigned j=first;j<end;j++){
  const auto& a=dst[*alias++];
  dst[j].pos=a.pos;dst[j].color=a.color;dst[j].spec=a.spec;
  if(!keepUV)dst[j].uv=src[j].uv+scroll;
 }
}

static StaticBatch batches[2048];
alignas(32) static Point baked[32768];
static StaticBatch* indexed;
static unsigned queuedFrame;
static bool pageInFlight;
extern "C" void cane_sync();
extern "C" void cane_reset_lists(int);
// Allocate optional pages on demand and return them on unload. Retain a fixed
// fallback in MEM1 for the heaviest worlds with limited free MEM2.
extern "C" void* wii_bake_alloc(unsigned);
extern "C" void wii_free(void*);
static Point* pages[6];
static unsigned nextFree,cacheStart,currentPage;
static bool full;
// One write-only stream for geometry that changes every submission.
// Never rewind it between views. The normal frame fence in cane_flip
// completes all reads before a new frame can reuse the storage.
static Point* streamPage;
static unsigned streamFrame,streamUsed;
static bool streamTried;
static StaticBatch streamBatch;
static Point* transient(const SUBGLOB& s){
 const unsigned count=s.vertices.size(),n=s.indices.size()*3;
 if(n<96||n<2*count||count>8192)return nullptr;
 if(!streamTried){
  streamTried=true;
  streamPage=static_cast<Point*>(wii_bake_alloc(8192*sizeof(Point)));
 }
 if(!streamPage)return nullptr;
 if(streamFrame!=unsigned(g_cframe)){streamUsed=0;streamFrame=g_cframe;}
 if(streamUsed+count>8192)return nullptr;
 Point* p=streamPage+streamUsed;
 streamUsed+=count;
 streamBatch.first=p;streamBatch.count=count;streamBatch.dirty=true;
 return p;
}
static void clearBake(){
 // Normal reuse is already fenced by cane_flip. A second view in the
 // same frame can also invalidate all pages before that fence.
 if(pageInFlight && queuedFrame==unsigned(g_cframe))cane_sync();
 pageInFlight=false;
 cane_reset_lists(0);
 for(auto& b:batches){b.src=nullptr;b.submitted=~0u;}
 planEnd=0;nextFree=0;currentPage=0;full=false;cacheStart=g_cframe;
}
extern "C" void gx_bake_release(){
 clearBake();
 cane_reset_lists(1);
 if(streamPage)wii_free(streamPage);
 streamPage=nullptr;streamUsed=0;streamTried=false;
 for(auto& p:pages){if(p)wii_free(p);p=nullptr;}
}
static Point* makeRoom(unsigned n){
 if(full)return nullptr;
 unsigned cap=currentPage?8192:32768;
 if(n>cap)return nullptr;
 if(nextFree+n>cap){
  if(n>8192)return nullptr;
  if(currentPage>=6){full=true;return nullptr;}
  auto& p=pages[currentPage];
  if(!p)p=static_cast<Point*>(wii_bake_alloc(8192*sizeof(Point)));
  if(!p){full=true;return nullptr;}
  currentPage++;nextFree=0;
 }
 Point* first=(currentPage?pages[currentPage-1]:baked)+nextFree;
 nextFree+=n;
 return first;
}
static void begin_bake(){
 prepareViewLights();
 static unsigned world;
 static int count=-1;
 static LIGHTBLK last[MAX_LIGHTS];
 static float sh,mid;
 const auto& d=g_psw->lsmDefault;
 bool reset=world!=gx_world_serial()||count!=activeLights.numStaticLights||
            sh!=d.uShadow||mid!=d.uMidtone||(full&&unsigned(g_cframe-cacheStart)>=180);
 world=gx_world_serial();count=activeLights.numStaticLights;
 sh=d.uShadow;mid=d.uMidtone;
 for(int i=0;i<count;i++){
  unsigned ix=activeLights.staticLightIndices[i];
  if(ix>=lightBlk.size()){reset=true;continue;}
  const auto& light=lightBlk[ix];
  if(memcmp(&last[i],&light,sizeof light)!=0){last[i]=light;reset=true;}
 }
 if(reset)clearBake();
 cane_page_start();
}
static StaticBatch* lookup(const SUBGLOB& s,const GLOB& g,const RO& o){
 if(g_ptvDrawContext||g.fDynamic||o.fDynamic||g.poseCount||s.cibnd||o.warpType||
   g.pwarpGlob||s.vertices.size()<8||s.vertices.size()>32768)return nullptr;
 unsigned ix=(uintptr_t(&s)*2654435761u)>>21;
 // The step is odd, so the probe covers all slots before repeating.
 // A secondary sequence avoids long clusters of adjacent submeshes.
 unsigned step=((uintptr_t(&s)>>5)&2046u)|1u;
 for(unsigned n=0;n<24;n++,ix+=step){
   auto& b=batches[ix&2047];
   if(!b.src||b.src==s.vertices.data())return &b;
 }
 return nullptr;
}
// Reject only when *every* vertex is behind the same lateral clip plane.
// Use the transformed world AABB, not the (sometimes approximate) BRX radius.
// No near/far or occlusion test. Leave a guard band for GX matrix rounding.
static bool outsideView(vec3 low,vec3 high){
 const mat4& m=g_pcm->matWorldToClip;
 const vec3 c=(high+low)*.5f,e=(high-low)*.5f;
 const vec4 p=m*vec4(c,1);
 // The box contains its centre. When that point is already inside
 // the lateral planes, no extent can prove a complete rejection.
 if(fabsf(p.x)<=p.w && fabsf(p.y)<=p.w)return false;
 const vec4 pad=glm::abs(m[0])*e.x+glm::abs(m[1])*e.y+glm::abs(m[2])*e.z;
 const float w=p.w+pad.w+2.f+.001f*(fabsf(p.w)+pad.w);
 return fabsf(p.x)>w+pad.x||fabsf(p.y)>w+pad.y;
}
enum class BatchState{Miss,Outside,Ready};
// A moving eye changes only the fog byte of a cached vertex. Test the
// extrema of the entire AABB before walking the interleaved stream.
template<bool Reciprocal> static __attribute__((noinline)) void setMist(
 Point* p,unsigned count,vec3 eye,float strength){
 if(count>=14 && fogNear2>=1.e-8f){
  fogPairs(p,count/2,eye,strength);
  if((count&1)==0)return;
  p+=count-1;count=1;
 }
 const float offset=fogOffset,scale=fogScale,near2=fogNear2;
 const float alpha=g_pcm->rgbaFog.a,amount=fogMax;
 for(unsigned i=0;i<count;i++,p++){
  vec3 d=eye-p->pos;
  float z=glm::dot(d,d);
  auto* dest=reinterpret_cast<unsigned char*>(&p->spec)+3;
  if(z<=near2){*dest=0;continue;}
  float inv=z>1.e-8f?invlength(z):1.e4f;
  float f=(Reciprocal?offset-inv:z*inv-offset)*scale;
  float a=clamp01(f)*amount*strength*alpha;
  storeByte(dest,a*255.f+.5f);
 }
}
static void beforeWrite(StaticBatch* b);
static void refreshFog(StaticBatch& b,const RO& o,unsigned id){
 const vec3 eye=g_pcm->pos;
 int uniform=id?-1:0;
 float strength=o.uFog>=.001f?o.uFog:1.f;
 if(id){
  auto d=glm::max(glm::abs(eye-b.low),glm::abs(eye-b.high));
  if(glm::dot(d,d)<fogNear2*.99999f)uniform=0;
  else{
   auto nearPoint=glm::clamp(eye,b.low,b.high);
   // Test the same formula as fog(), including the clamped divisor
   // used with very narrow or inverted near/far settings.
   auto v=nearPoint-eye;float z=glm::dot(v,v);
   if(z>fogNear2*1.00001f && z>1.e-8f){
    float inv=invlength(z);
    float t=(g_fogType==1?fogOffset-inv*1.00001f:z*inv*.99999f-fogOffset)*fogScale;
    if(t>1.00001f)uniform=byteval(fogMax*strength*g_pcm->rgbaFog.a);
   }
  }
 }
 // Skip only a previously established constant byte. A negative
 // fogByte means spatial variation and must always be refreshed.
 if(uniform>=0 && b.fogByte==uniform)return;
 beforeWrite(&b);
 b.dirty=true;
 if(uniform<0){
  if(g_fogType==1)setMist<true>(b.first,b.count,eye,strength);
  else setMist<false>(b.first,b.count,eye,strength);
 }else{
  for(unsigned j=0;j<b.count;j++)reinterpret_cast<unsigned char*>(&b.first[j].spec)[3]=uniform;
 }
 b.fogByte=uniform;
}
// A second pass may re-use a page, but a write to in-flight data must
// wait until GX has read it. Normal frame boundaries already do this.
static void beforeWrite(StaticBatch* b){
 if(pageInFlight && queuedFrame==unsigned(g_cframe) && b&&b->src&&b->submitted==queuedFrame){
  cane_sync();pageInFlight=false;
 }
}
// This is a bitwise key, including signed zero. Comparing aligned
// words inline avoids a generic variable-length scan per submission.
static inline __attribute__((always_inline)) bool sameMatrix(const mat4& a,const mat4& b){
 static_assert(sizeof(mat4)==16*sizeof(unsigned));
 const auto* x=reinterpret_cast<const unsigned char*>(&a);
 const auto* y=reinterpret_cast<const unsigned char*>(&b);
 #pragma GCC unroll 16
 for(unsigned j=0;j<16;j++){
  unsigned u,v;
  memcpy(&u,x+4*j,4);memcpy(&v,y+4*j,4);
  if(u!=v)return false;
 }
 return true;
}
static BatchState hit(StaticBatch* b,const SUBGLOB& s,const RO& o,vec2 scroll,bool lit){
 if(!b||!b->src||b->lit!=lit||b->count!=s.vertices.size()||
   !sameMatrix(b->model,o.model))return BatchState::Miss;
 if(lit&&outsideView(b->low,b->high))return BatchState::Outside;
 if(b->hidden)return BatchState::Miss;
 if(b->darken!=o.darken||b->self!=s.unSelfIllum)return BatchState::Miss;
 if(lit&&activeLights.numDynamicLights&&(o.fDynamicLight||o.trlk==TRLK_Dynamic)&&
    gather(o,b->low,b->high,true))return BatchState::Miss;
 if(b->du!=scroll.x||b->dv!=scroll.y||b->alpha!=o.uAlpha)beforeWrite(b);
 Point* points=b->first;
 const auto* src=s.vertices.data();
 if(b->du!=scroll.x||b->dv!=scroll.y){
  // Derive from immutable source UVs to avoid cumulative rounding.
  for(unsigned j=0;j<b->count;j++)points[j].uv=src[j].uv+scroll;
  b->du=scroll.x;b->dv=scroll.y;b->dirty=true;
 }
 if(b->alpha!=o.uAlpha){
  for(unsigned j=0;j<b->count;j++)
   points[j].color=(points[j].color&0xffffff00u)|byteval(src[j].color.a*o.uAlpha);
  b->alpha=o.uAlpha;b->dirty=true;
 }
 unsigned id=atmosphere?fogRevision:0;
 if(b->fogId!=id||b->uFog!=o.uFog){
  refreshFog(*b,o,id);
  b->fogId=id;b->uFog=o.uFog;
 }
 drawPoints=points;
 return BatchState::Ready;
}
static void remember(StaticBatch* b,const SUBGLOB& s,const RO& o,vec2 scroll,vec3 low,vec3 high,bool lit){
 if(!b)return;
 if(!b->src||!b->first||b->count!=s.vertices.size()){
  Point* page=makeRoom(s.vertices.size());if(!page)return;
  b->planned=false;b->unique=0;
  b->page=currentPage;
  b->first=page;b->count=unsigned(s.vertices.size());
  // Vertex records are immutable for this page's lifetime. Remember only
  // equality: alpha and darkening still come from this frame's RO.
  const auto* src=s.vertices.data();
  b->flatColor=true;
  for(unsigned i=1;i<b->count;i++){
   if(memcmp(&src[0].color,&src[i].color,sizeof(vec4))){b->flatColor=false;break;}
  }
 }
 b->dirty=true;
 b->lit=lit;b->src=s.vertices.data();b->hidden=false;b->fogByte=-1;b->alpha=o.uAlpha;b->darken=o.darken;b->self=s.unSelfIllum;
 b->du=scroll.x;b->dv=scroll.y;b->model=o.model;
 b->low=low;b->high=high;b->fogId=atmosphere?fogRevision:0;b->uFog=o.uFog;
 if(b->first!=drawPoints)memcpy(b->first,drawPoints,s.vertices.size()*sizeof(Point));
}

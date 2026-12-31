// Bounded static mesh cache. Retain world-space vertices and lighting only
// while all inputs other than the camera are identical. Recalculate fog and
// projected shadows for each view. Never cache an animated or warped mesh.
extern "C" unsigned gx_world_serial(void);
struct StaticBatch {
 const void* src;
 unsigned first,count;
 float alpha,darken,self,du,dv;
 mat4 model;
};
static StaticBatch batches[1024];
static Point baked[32768];
static unsigned nextFree,cacheStart;
static void begin_bake(){
 static unsigned world;
 static int count=-1;
 static LIGHTBLK last[MAX_LIGHTS];
 static float sh,mid;
 const auto& d=g_psw->lsmDefault;
 bool reset=world!=gx_world_serial()||count!=activeLights.numStaticLights||
            sh!=d.uShadow||mid!=d.uMidtone||unsigned(g_cframe-cacheStart)>=160;
 world=gx_world_serial();count=activeLights.numStaticLights;
 sh=d.uShadow;mid=d.uMidtone;
 for(int i=0;i<count;i++){
  unsigned ix=activeLights.staticLightIndices[i];
  if(ix>=lightBlk.size()){reset=true;continue;}
  const auto& light=lightBlk[ix];
  if(memcmp(&last[i],&light,sizeof light)!=0){last[i]=light;reset=true;}
 }
 if(reset){
  for(auto& b:batches)b.src=nullptr;
  nextFree=0;cacheStart=g_cframe;
 }
}
static StaticBatch* lookup(const SUBGLOB& s,const GLOB& g,const RO& o){
 if(g_ptvDrawContext||g.fDynamic||o.fDynamic||g.poseCount||s.cibnd||o.warpType||
   g.pwarpGlob||s.vertices.size()<8||s.vertices.size()>32768||
   (activeLights.numDynamicLights&&(o.fDynamicLight||o.trlk==TRLK_Dynamic)))return nullptr;
 unsigned ix=(uintptr_t(&s)*2654435761u)>>22;
 for(unsigned n=0;n<5;n++){
   auto& b=batches[(ix+n)&1023];
   if(!b.src||b.src==s.vertices.data())return &b;
 }
 return nullptr;
}
static bool hit(StaticBatch* b,const SUBGLOB& s,const RO& o,vec2 scroll){
 if(!b||!b->src||b->count!=s.vertices.size()||b->alpha!=o.uAlpha||
   b->darken!=o.darken||b->self!=s.unSelfIllum||b->du!=scroll.x||b->dv!=scroll.y||
   memcmp(&b->model,&o.model,sizeof(mat4)))return false;
 pts.resize(b->count);memcpy(pts.data(),baked+b->first,b->count*sizeof(Point));
 for(auto& p:pts)p.spec=(p.spec&0xffffff00u)|(atmosphere?byteval(fog(p.pos,o)):0);
 return true;
}
static void remember(StaticBatch* b,const SUBGLOB& s,const RO& o,vec2 scroll){
 if(!b)return;
 if(!b->src||b->count!=pts.size()){
  if(pts.size()>32768-nextFree)return;
  b->first=nextFree;b->count=unsigned(pts.size());nextFree+=b->count;
 }
 b->src=s.vertices.data();b->alpha=o.uAlpha;b->darken=o.darken;b->self=s.unSelfIllum;
 b->du=scroll.x;b->dv=scroll.y;b->model=o.model;
 memcpy(baked+b->first,pts.data(),pts.size()*sizeof(Point));
}
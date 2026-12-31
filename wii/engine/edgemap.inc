// Compact the work needed to draw the edge list, not the list itself.
// Cache exact aliases in immutable streams. If an allocation dies or a pose
// stream changes, rebuild from the data used by this particular draw.
namespace gxdraw {
struct EdgeMap {
 std::weak_ptr<const std::vector<CELPOINT>> mesh;
 std::weak_ptr<const std::vector<vec4>> deltas;
 unsigned start,count,poses,unique;
};
static EdgeMap maps[256];
static unsigned short remap[98304];
static unsigned cursor;
static const unsigned short* mapping(const GLOB& g,unsigned& unique){
 unique=0;
 const auto n=g.edgePoints.size();
 const auto* src=g.edgePoints.data();
 const auto* delta=g.edgePoseDpos.data();
 const unsigned poses=g.poseCount;
 if(n>65535 || n<24 || (poses&&n>g.edgePoseDpos.size()/poses))return nullptr;
 unsigned first=(uintptr_t(src)*2654435761u)>>24;
 EdgeMap* choice=nullptr;
 for(unsigned i=0;i<5;++i){
  EdgeMap& m=maps[(first+i)&255];
  if(!m.count||m.mesh.expired()){if(!choice)choice=&m;continue;}
  if(m.count==n&&m.poses==poses&&m.mesh.lock().get()==g.edgePoints.storage().get()&&
    (!poses||m.deltas.lock().get()==g.edgePoseDpos.storage().get())){unique=m.unique;return remap+m.start;}
 }
 if(cursor+n>sizeof(remap)/2){
  for(auto& m:maps)m={};
  cursor=0;choice=nullptr;
 }
 auto& m=choice?*choice:maps[first];
 m.mesh=g.edgePoints.storage();m.deltas=g.edgePoseDpos.storage();
 m.start=cursor;m.count=n;m.poses=poses;
 m.unique=0;
 auto* result=remap+cursor;cursor+=n;
 unsigned distinct=0;
 static unsigned short hash[4096];
 memset(hash,0,sizeof hash);
 for(unsigned i=0;i<n;++i){
  unsigned word[3];memcpy(word,&src[i].position,sizeof word);
  unsigned k=((word[0]*3u^word[1]*7u^word[2])*2654435761u)>>20;
  unsigned id=i;
  for(unsigned a=0;a<6;++a){
   auto& bucket=hash[(k+a)&4095];
   if(!bucket){bucket=i+1;break;}
   const unsigned j=bucket-1;
   if(!memcmp(src+i,src+j,sizeof(CELPOINT))&&(!poses||!memcmp(delta+i*poses,delta+j*poses,poses*sizeof(*delta)))){
    id=j;break;
   }
  }
  result[i]=id;
  distinct+=id==i;
 }
 // Original indices are always backward references. Resolve those once
 // and keep a compact list of the originals at the end of the index table.
 // Oversized or uncached pieces continue to use the direct-mapped fallback.
 if(distinct<=1024&&cursor+distinct<=sizeof(remap)/2&&n%4==0){
  auto ids=remap+cursor;
  for(unsigned i=0;i<n;i++){
   if(result[i]==i){ids[unique]=i;result[i]=unique++;}
   else result[i]=result[result[i]];
  }
  cursor+=unique;m.unique=unique;
 }
 return result;
}
}

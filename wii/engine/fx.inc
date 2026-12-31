void DrawDysh(RPL* r){
 using namespace gxdraw;
 auto d=r->pdysh;if(!d||!d->pshadowGen||d->shadowLayer<0)return;
 if(dyn>=8){d->shadowTex=0;return;}
 // Collapse each silhouette into an I8 texture, including the original skin matrices.
 alignas(32) static unsigned char mask[128*128];memset(mask,0,sizeof mask);
 auto m=d->pshadowGen->matWorldToUv*r->ro.model;
 static std::vector<vec3> uv;
 for(auto& g:d->globset.aglob)for(auto& s:g.asubglob){
  const unsigned count=s.vertices.size();
  if(!count||s.indices.empty())continue;
  if(uv.size()<count)uv.resize(count);
  const auto* src=s.vertices.data();
  for(unsigned i=0;i<count;++i){
   const auto& v=src[i];
   vec3 p=s.cibnd?skin(v.pos,nullptr,v.boneIndices,v.boneWeights,&d->globset):v.pos;
   vec4 q=m*vec4(p,1);
   uv[i]=vec3(vec2(q)*(128.f/(fabsf(q.w)>1e-6f?q.w:1e-6f)),v.color.a);
  }
  for(auto& tri:s.indices){
   auto a=uv[tri.v1],b=uv[tri.v2],c=uv[tri.v3];
   float area=(b.x-a.x)*(c.y-a.y)-(c.x-a.x)*(b.y-a.y);
   if(!std::isfinite(area)||fabsf(area)<1e-6f)continue;
   vec2 lo=glm::clamp(vec2(glm::min(a,glm::min(b,c))),vec2(1),vec2(126));
   vec2 hi=glm::clamp(vec2(glm::max(a,glm::max(b,c))),vec2(1),vec2(126));
   const bool flat=a.z==b.z&&a.z==c.z;
   const unsigned char shade=flat?(unsigned char)byteval(a.z):0;
   const int top=int(lo.y),bottom=int(hi.y);
   float sample=top+.5f;
   // Clip one horizontal span per scanline for large, constant-opacity triangles.
   // Keep the barycentric path for small triangles and interpolated vertex alpha.
   if(flat&&(hi.x-lo.x)*(hi.y-lo.y)>100.f){
    if(a.y>b.y)std::swap(a,b);
    if(b.y>c.y)std::swap(b,c);
    if(a.y>b.y)std::swap(a,b);
    float ab=b.y>a.y?(b.x-a.x)/(b.y-a.y):0.f;
    float ac=(c.x-a.x)/(c.y-a.y);
    float bc=c.y>b.y?(c.x-b.x)/(c.y-b.y):0.f;
    for(int y=top;y<=bottom;++y,sample+=1.f){
     if(sample<a.y||sample>c.y)continue;
     float x0=a.x+(sample-a.y)*ac;
     float x1=sample<b.y?a.x+(sample-a.y)*ab:b.x+(sample-b.y)*bc;
     if(x1<x0)std::swap(x0,x1);
     if(x0>126.5f||x1<1.5f)continue;
     const float startX=std::max(1.f,x0-.5f);
     int begin=int(startX),end=int(std::min(126.f,x1-.5f));
     begin+=float(begin)<startX;
     if(end>=begin)memset(mask+128*y+begin,shade,end-begin+1);
    }
   }else{
    // Half-integer pixel centres are exact throughout this 128x128 grid.
    // Advance those, not the barycentrics, so edge rounding cannot drift.
    const float invArea=1.f/area;
    const int left=int(lo.x),right=int(hi.x);
    const float start=left+.5f;
    for(int y=top;y<=bottom;++y,sample+=1.f){
     const float dy=sample-a.y;
     float sx=start;
     auto* row=mask+y*128;
     for(int x=left;x<=right;++x,sx+=1.f){
      const float dx=sx-a.x;
      float u=(dx*(c.y-a.y)-dy*(c.x-a.x))*invArea,v=((b.x-a.x)*dy-(b.y-a.y)*dx)*invArea;
      if(u>=0&&v>=0&&u+v<=1)row[x]=flat?shade:(unsigned char)byteval(a.z+u*(b.z-a.z)+v*(c.z-a.z));
     }
    }
   }
  }
 }
 d->shadowTex=cane_shadow(dyn++,mask);
}
// precompute edge aliases
void DrawCelBorder(RPLCEL* r){
 using namespace gxdraw;
 if(!r->pglob||!g_pcm)return;
 auto& g=*r->pglob;auto set=r->palo?&r->palo->globset:nullptr;
 auto col=r->rocel.celRgba;col.a*=r->rocel.uAlphaCelBorder;
 if(col.a<=0)return;
 unsigned rgba=pack(col);
 pts.clear();
 struct EdgeProjection { unsigned draw,index; vec3 world;vec2 screen;bool clipped; };
 static EdgeProjection projected[1024];
 static unsigned draw;
 if(!++draw){for(auto& p:projected)p.draw=0;++draw;}
 const auto* points=g.edgePoints.data();
 const size_t n=g.edgePoints.size();
 selectPoses(set,g);
 unsigned unique;
 const auto* aliases=mapping(g,unique);
 const bool skinned=set&&!g_fDisableSkin&&!set->boneMatrices.empty();
 if(unique){
  // Project each distinct edge point once, including rig and pose, then
  // consume the original four-point adjacency order directly.
  bool clipped=false;
  for(unsigned i=0;i<unique;i++){
   unsigned ix=aliases[n+i];
   const auto& e=points[ix];
   auto& dst=projected[i];
   vec3 v=pose(vec3(e.position),nullptr,set,g,ix);
   if(skinned)v=skin(v,nullptr,e.boneIndices,e.boneWeights,set);
   dst.world=vec3(r->rocel.model*vec4(v,1));
   vec4 q=g_pcm->matWorldToClip*vec4(dst.world,1);
   dst.clipped=q.w<=0;
   if(dst.clipped)clipped=true;
   else dst.screen=vec2(q)/q.w;
  }
  for(unsigned i=0;i<n;i+=4){
   const auto& a=projected[aliases[i]];
   const auto& b=projected[aliases[i+1]];
   const auto& c=projected[aliases[i+2]];
   const auto& d=projected[aliases[i+3]];
   if(clipped&&(a.clipped||b.clipped||c.clipped||d.clipped))continue;
   const vec2 dir=b.screen-a.screen;
   const auto cross=[](vec2 u,vec2 v){return u.x*v.y-u.y*v.x;};
   if(cross(dir,c.screen-b.screen)*cross(d.screen-b.screen,dir)>0)continue;
   pts.push_back({a.world,{},rgba,0});
   pts.push_back({b.world,{},rgba,0});
  }
 }else for(size_t i=0;i+3<n;i+=4){
  vec3 w[4];vec2 screen[4];bool back=false;
  for(unsigned j=0;j<4;j++){
   const unsigned index=aliases?aliases[i+j]:i+j;
   const auto& e=points[index];
   auto& hit=projected[index&1023];
   if(hit.draw!=draw||hit.index!=index){
    vec3 x=pose(vec3(e.position),nullptr,set,g,index);
    if(skinned)x=skin(x,nullptr,e.boneIndices,e.boneWeights,set);
    hit.world=vec3(r->rocel.model*vec4(x,1));
    vec4 q=g_pcm->matWorldToClip*vec4(hit.world,1);
    hit.draw=draw;hit.index=index;hit.clipped=q.w<=0;
    if(!hit.clipped)hit.screen=vec2(q)/q.w;
   }
   if(hit.clipped){back=true;break;}
   w[j]=hit.world;
   screen[j]=hit.screen;
  }
  if(back)continue;
  auto cross=[](vec2 x,vec2 y){return x.x*y.y-x.y*y.x;};
  vec2 d=screen[1]-screen[0];
  if(cross(d,screen[2]-screen[1])*cross(screen[3]-screen[1],d)>0)continue;
  for(int j=0;j<2;j++)pts.push_back({w[j],{},rgba,0});
 }
 if(pts.empty())return;
 openView();cane_pass(0,0,0,1,0,1,0,0,0);
 cane_batch(pts.data(),nullptr,pts.size(),1);
}
void DrawSw(SW* psw,CM* pcm){
 using namespace gxdraw;
 ByteStoreScope cast;
 SortRenderRpl();PrepareSwLights(psw,pcm);begin_bake();setupFog();
 auto pass=[](auto& q,int& count,int bm,int zm,int depth,int cut=0){
  blend=bm;zWrite=zm;zTest=depth;cutoff=cut;
  for(int i=0;i<count;++i){auto& r=q[i];if(r.PFNDRAWRPL){if(r.PFNDRAWRPL!=DrawGlob)closeView();r.PFNDRAWRPL(&r);}}
  count=0;
 };
 auto edge=[](auto& q,int& n){for(int i=0;i<n;i++)DrawCelBorder(&q[i]);n=0;};
 dyn=0;
 // PrepareSwShadows validates that each projector was submitted in this
 // frame. Keep the count until that check, including the empty frame.
 int submitted=g_dynamicTextureCount;
 pass(g_dynamicTexturePrpl,submitted,0,0,0);
 BindSwShadowTextures(psw);PrepareSwShadows(psw,pcm);
 g_dynamicTextureCount=0;
 pass(g_backGroundPrpl,g_backGroundCount,0,0,0);
 pass(g_backGroundBlendPrpl,g_backGroundBlendCount,1,0,0);
 pass(g_blotContextPrpl,g_blotContextCount,1,1,1);
 pass(g_opaquePrpl,g_opaqueCount,0,1,1);
 pass(g_cutOutBlendAddPrpl,g_cutOutBlendAddCount,2,0,1);
 pass(g_cutOutPrpl,g_cutOutCount,1,1,1);
 edge(g_celBorderPrpl,g_celBorderCount);
 pass(g_projVolumePrpl,g_projVolumeCount,2,0,1);
 pass(g_opaqueAfterProjVolumePrpl,g_opaqueAfterProjVolumeCount,0,1,1);
 pass(g_cutOutAfterProjVolumeAddPrpl,g_cutOutAfterProjVolumeAddCount,2,0,1);
 pass(g_cutOutAfterProjVolumePrpl,g_cutOutAfterProjVolumeCount,1,1,1);
 edge(g_celBorderAfterProjVolumePrpl,g_celBorderAfterProjVolumeCount);
 pass(g_murkClearPrpl,g_murkClearCount,1,1,1);
 pass(g_murkOpaquePrpl,g_murkOpaqueCount,0,1,1,26);
 pass(g_murkFillPrpl,g_murkFillCount,1,0,1);
 pass(g_translucentAddPrpl,g_translucentAddCount,2,0,1);
 pass(g_translucentPrpl,g_translucentCount,1,0,1);
 edge(g_translucentCelBorderPrpl,g_translucentCelBorderCount);
 if(g_blipCount){PrepareBlipGroups();pass(g_blipPrpl,g_blipCount,1,0,1);}
 pass(g_foreGroundPrpl,g_foreGroundCount,1,0,0);
 pass(g_worldMapPrpl,g_worldMapCount,1,1,1);
 pass(g_maxPrpl,g_maxCount,1,0,0);
 closeView();
 g_cFrameGlobs=g_cFrameCelGlobs=0;
}


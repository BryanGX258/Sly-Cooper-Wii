// QA only. Original selection and per-object normalization.
// Return whether an active dynamic light actually reaches these bounds.
// A moving light elsewhere in the same zone must not disable every cache hit.
static bool gatherReference(const RO& op,const vec3& low,const vec3& high,bool dynamicOnly=false){
 nNear=0;
 auto consider=[&](const LIGHTBLK& l){
  if(op.fDynamic==1&&!g_ptvDrawContext && op.trlk==TRLK_Dynamic){
   // Dynamic actors use their centre and object-local normals. Evaluate
   // the light attenuation only once per batch, as in glob.vert.
   if(l.fExcludeDynamicObjects)return;
   vec3 dir(l.dir);float k=1;
   if(l.lightk==LIGHTK_Position){
    dir=vec3(l.pos)-vec3(op.posCenter);
    float d=glm::dot(dir,dir);if(d<=1.e-8f)return;
    k=sat(l.constant+l.invDst*invlength(d));
   }else if(l.lightk>=LIGHTK_Frustrum){
    vec4 h=l.matFrustrum*vec4(vec3(op.posCenter),1);
    if(h.w<=0||fabsf(h.x)>h.w||fabsf(h.y)>h.w||fabsf(h.z)>h.w)return;
    vec2 q=glm::abs(vec2(h)/h.w);
    auto f=glm::clamp(l.falloffScale*vec4(q,glm::dot(q,q),h.w)+l.falloffBias,vec4(0),vec4(1));
    k=f.x*f.y*f.z*f.w;
   }
   if(k>0)nearLights[nNear++]={&l,normal(glm::transpose(glm::mat3(op.model))*dir),0,k,true,0,static_cast<unsigned char>(l.ru.z!=0||l.du.z!=0)};
   return;
  }
  if(l.fExcludeDynamicObjects&&op.fDynamic&&!g_ptvDrawContext)return;
  float range2=1.e36f;
  if(l.lightk==LIGHTK_Position&&l.constant<0.f&&l.invDst>0.f){
   float radius=-l.invDst/l.constant;
   range2=radius*radius*1.00001f;
   vec3 p(l.pos);vec3 d=p-glm::clamp(p,low,high);
   if(glm::dot(d,d)>range2)return;
  }else if(l.lightk>=LIGHTK_Frustrum){
   vec3 c=(low+high)*.5f,e=(high-low)*.5f;
   const auto& m=l.matFrustrum;vec4 h=m*vec4(c,1);
   vec4 pad=glm::abs(m[0])*e.x+glm::abs(m[1])*e.y+glm::abs(m[2])*e.z;
   float w=h.w+pad.w+.001f;
   if(w<0||fabsf(h.x)>w+pad.x||fabsf(h.y)>w+pad.y||fabsf(h.z)>w+pad.z)return;
  }
  bool positional=l.lightk==LIGHTK_Position;
  nearLights[nNear++]={&l,positional?vec3(0):normal(vec3(l.dir)),range2,1,false,
   static_cast<unsigned char>(positional),static_cast<unsigned char>(l.ru.z!=0||l.du.z!=0)};
 };
 if(g_ptvDrawContext){consider(wiiTvLights[g_ptvDrawContext==&g_tvRight?1:0]);return true;}
 else{
  if(!dynamicOnly)for(int i=0;i<activeLights.numStaticLights;i++){
   unsigned ix=activeLights.staticLightIndices[i];if(ix<lightBlk.size())consider(lightBlk[ix]);
  }
  const int before=nNear;
  if(op.fDynamicLight||op.trlk==TRLK_Dynamic)for(int i=0;i<activeLights.numDynamicLights;i++){
   unsigned ix=activeLights.dynamicLightIndices[i];if(ix<lightBlk.size())consider(lightBlk[ix]);
   if(dynamicOnly&&nNear!=before)return true;
  }
  return nNear!=before;
 }
}

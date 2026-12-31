 using namespace gxdraw;
 if(!group.cbatch||!g_pcm)return;
 camera();
 vec3 right=normal(g_pcm->mat[1]),up=normal(g_pcm->mat[2]);
 for(int k=0;k<group.cbatch;k++){
  auto& batch=s_ablipbatch[group.ibatchFirst+k];pts.clear();
  for(int i=0;i<batch.cinstance;i++){
   const auto& inst=s_ablipgpu[batch.baseInstance+i];
   float age=g_clock.t-inst.posCreated.w,scale=clq(pblipg->clqScale,age);
   vec4 c=inst.color;c.a*=sat(clq(pblipg->clqAlpha,age))*prplblip->ro.uAlpha;
   vec3 center(prplblip->ro.model*vec4(vec3(inst.posCreated),1));
   vec3 side=right*scale,vertical=up*scale;
   if(int(pblipg->blipok)==2){
    float co=cosf(inst.roll.x),si=sinf(inst.roll.x);
    side=(co*right+si*up)*scale;vertical=(co*up-si*right)*scale;
   }else if(int(pblipg->blipok)==1){
    vec3 line=glm::mat3(prplblip->ro.model)*vec3(inst.velocity)*(pblipg->rSFlying*g_clock.dt);
    vec2 d(glm::dot(line,right),glm::dot(line,up));float n=glm::length(d);
    auto axis=n>1e-5f?d/n:vec2(0,1);
    line+=std::max(0.f,2*fabsf(scale)-n)*(right*axis.x+up*axis.y);
    center+=.5f*line;vertical=.5f*line;side=scale*(axis.x*up-axis.y*right);
   }
   for(int j:{0,1,2,0,2,3}){
    float x=j==1||j==2?1:-1,y=j>=2?1:-1;
    pts.push_back({center+x*side+y*vertical,{(x+1)*.5f,(y+1)*.5f},pack(c),0});
   }
  }
  if(!group.fAdditive){
   cane_pass(batch.texture,0,0,1,1,1,230,0,0);cane_batch(pts.data(),nullptr,pts.size(),0);
  }
  cane_pass(batch.texture,0,0,group.fAdditive?2:1,0,1,group.fAdditive?0:-230,0,0);
  cane_batch(pts.data(),nullptr,pts.size(),0);
 }
 cane_restore();
}


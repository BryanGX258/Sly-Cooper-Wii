// Collision fixture for a private, writable test image, never compiled into game.dol.
void qaGeometry(int id){
 char path[32];snprintf(path,sizeof(path),"sd:/QA%04X.BIN",id);
 FILE* f=fopen(path,"wb");if(!f)return;
 auto put=[&](int oid,int flag,glm::vec3 a,glm::vec3 b,glm::vec3 n){
   float row[11]={float(oid),float(flag),a.x,a.y,a.z,b.x,b.y,b.z,n.x,n.y,n.z};
   fwrite(row,sizeof(row),1,f);
 };
 if(g_pjt)put(-1,0,g_pjt->xf.posWorld,g_pcm->pos,g_pcm->mat[0]);
 for(auto& obj:allWorldObjs){
   LO* lo=obj.get();if(!lo)continue;
   if(lo->pvtlo->cid==CID_WARP){glm::vec3 a;GetXfmPos(static_cast<WARP*>(lo),&a);put(lo->oid,-2,a,{},{});continue;}
   if(!FIsBasicDerivedFrom(lo,CID_SO))continue;
   SO* s=static_cast<SO*>(lo);auto& g=s->geomWorld;
   for(auto& e:g.aedge){
    if(e.aipos[0]>=g.apos.size()||e.aipos[1]>=g.apos.size()||e.aisurf[0]>=g.asurf.size()||e.aisurf[1]>=g.asurf.size())continue;
    glm::vec3 n;if(!FCheckJtSingleEdge(g_pjt,s,&e,&n))continue;
    auto a=g.apos[e.aipos[0]],b=g.apos[e.aipos[1]];
    if(glm::length(b-a)>15.f)put(s->oid,s->egk,a,b,n);
   }
 }
 fclose(f);
}
static float takeoff;
static int tick;
void qaJumpInput(){
 if(!g_pjt||!g_pcm)return;
 if(++tick==1&&qa_scan[9]!=0){ 
   auto p=glm::vec3(int(qa_scan[9]),int(qa_scan[10]),int(qa_scan[11]));
   TranslateSoToPos(g_pjt,&p);
   g_pjt->pvtalo->pfnSetAloVelocityVec(g_pjt,&g_vecZero);
   takeoff=-1;
 }
 if(tick<12||qa_scan[9]==0)return;
 float heading=atan2f(g_pcm->mat[0].y,g_pcm->mat[0].x)-int(qa_scan[12])*.0001f;
 if(qa_scan[18]&&tick>=int(qa_scan[18]))heading=atan2f(g_pcm->mat[0].y,g_pcm->mat[0].x)-int(qa_scan[19])*.0001f;
 g_joy.x=sinf(heading);g_joy.y=cosf(heading);g_joy.uDeflect=1.f;
 const bool reached=qa_scan[20]?g_pjt->xf.posWorld.y>=int(qa_scan[20]):tick>=12+int(qa_scan[13]);
 if(reached&&takeoff<0)takeoff=g_clock.t;
 if(takeoff>=0){
  float elapsed=g_clock.t-takeoff,second=qa_scan[14]*.001f;
  g_joy.current[BTN_CROSS]=elapsed<second-.062f||(elapsed>=second&&elapsed<second+.28f);
  if(g_pjt->jts==JTS_Edge)g_joy.current[BTN_CROSS]=g_clock.t-g_pjt->tJts>.16f;
 }
}
void qaJumpSample(){
 if(!g_pjt)return;
 auto p=g_pjt->xf.posWorld,v=g_pjt->xf.v;
 int mask=0,nxp=0,oid=-1;
 if(g_pjt->poxa)for(auto*o=g_pjt->poxa->pox;o;o=o->poxNext)for(auto*x=o->pxp;x;x=x->pxpNext){
  int i=(x->axpd[0].psoRoot!=g_pjt);
  if(unsigned(x->xpk)<7)mask|=1<<(int(x->xpk)*2+i);
  auto s=x->axpd[1-i].psoLeaf;if(s)oid=s->oid;
  ++nxp;
 }
 int z[]={0x7777,tick,int(p.x),int(p.y),int(p.z),int(v.x),int(v.y),int(v.z),int(g_pjt->jts),int(g_pjt->jtbs),int(g_pjt->fCanBoost),mask,nxp,oid,g_psw->cHandsOff,int(g_clock.t*1000),int(g_joy.current[BTN_CROSS]),int(g_pjt->radJoy*1000)};
 if(qa_scan[16]&&g_pjt->poxa){
  z[5]=-1;z[6]=-1;z[10]=0;z[12]=0;z[13]=0;z[14]=0;z[16]=0;z[17]=0;
  float top=g_pjt->posEdgeTarget.z;
  for(auto &v:g_pjt->geomWorld.apos)top=std::max(top,v.z-p.z);
  z[15]=top;
  for(auto*o=g_pjt->poxa->pox;o;o=o->poxNext)for(auto*x=o->pxp;x;x=x->pxpNext){
   if(x->xpk!=XPK_PointToSurface||x->axpd[0].psoRoot!=g_pjt||!x->psurf1||fabsf(x->psurf1->normal.z)>.65f)continue;
   SO* so=x->axpd[1].psoLeaf;if(!so)continue;
   z[5]=so->fFixedPhys;z[6]=so->egk;z[10]=so->fNoXpsSelf;
   auto& g=so->geomWorld;
   int k=0;float best=1.e30f;
   for(auto& e:g.aedge){
    glm::vec3 a=g.apos[e.aipos[0]],b=g.apos[e.aipos[1]];
    glm::vec2 ab(b-a),off(p-a);
    float l2=glm::dot(ab,ab);if(l2<.001f)continue;
    auto c=a+(b-a)*std::clamp(glm::dot(ab,off)/l2,0.f,1.f);
    float d=glm::distance(p,c);if(d>=best)continue;
    glm::vec3 n;
    if(!FCheckJtSingleEdge(g_pjt,so,&e,&n)||glm::dot(n,x->psurf1->normal)<.6f)continue;
    best=d;
    z[12]=glm::length(glm::vec2(p-c));z[13]=c.z-p.z;z[14]=glm::dot(n,p-c);
    auto clearance=c-n*60.f+g_normalZ*70.f;
    z[16]=FCheckJtEdgeNormal(g_pjt,&c,&n)+2*int(PbspPointInBspQuick(&clearance,so->bspc.absp.data())!=nullptr);
    z[17]=int(x->psurf1==&g.asurf[e.aisurf[0]]||x->psurf1==&g.asurf[e.aisurf[1]]);
   }
  }
 }
 for(int i=0;i<18;i++){qa_val[18+2*i]=z[i]>>8;qa_val[19+2*i]=z[i];}
}
// Only consume the exact prelit opaque combination. Other material passes
// remain on the upstream renderer until their GX equivalents are ready.
static bool TryWiiOpaque(RPL* p){
 if(!p || !g_pcm || p->rp!=RP_Opaque || g_ptvDrawContext || g_fogType!=0)return false;
 auto* g=p->pglob;
 if(!g||g->PFNDRAW!=DrawSubGlob||p->ro.warpType!=WARP_NONE||g->poseCount||
    (activeShadows.numShadows>0&&(p->ro.grfglob&3))||g->asubglob.empty())return false;
 const auto* gs=p->palo?&p->palo->globset:nullptr;
 for(const auto& s:g->asubglob){
  if(!s.pshd||s.pshd->shdk!=SHDK_Prelit||s.pshd->atex.empty()||s.indices.empty())return false;
  if(s.cibnd&&(!gs||gs->boneMatrices.empty()))return false;
  const auto& tx=s.pshd->atex[0];
  if(tx.glDiffuseMap.empty()||s.uvSai||!tx.glDiffuseMap[0])return false;
 }
 auto view=glm::inverse(g_pcm->matProj)*g_pcm->matWorldToClip;
 const auto mv=view*p->ro.model;
 cane_mesh_begin(glm::value_ptr(g_pcm->matProj));
 for(const auto& s:g->asubglob)
  if(!wii_mesh::diffuse(s,s.pshd->atex[0].glDiffuseMap[0],mv,p->ro.darken,p->ro.uAlpha,
     0,false,false,{0,0},gs?gs->boneMatrices.data():nullptr,gs?gs->boneMatrices.size():0))
    throw std::runtime_error("Wii prelit material references an unavailable GX texture");
 cane_mesh_end();
 return true;
}

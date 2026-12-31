// A point hitting the wall just below its top can be the only contact on
// the descending frame. Recover the upper edge of that very face. Keep
// the normal XP solver untouched, and prefer its edge/vertex contacts.
static bool WiiEdgeDisabled(SO* object){
    if(object->egk)return object->egk==2;
    for(ALO* parent=object->paloParent;parent;parent=parent->paloParent){
        if(!FIsBasicDerivedFrom(parent,CID_SO))continue;
        const int kind=static_cast<SO*>(parent)->egk;
        if(kind)return kind==2;
    }
    return false;
}

static bool WiiCatchWallTop(JT* jt){
    if (!jt->poxa || jt->xf.v.z >= 0.f || g_clock.t - jt->tJts < .15f ||
        jt->jts != JTS_Jump || jt->jtbs == JTBS_Jump_Dive || jt->jtbs == JTBS_Jump_Smash)
        return false;
    const auto center=jt->xf.posWorld;
    const auto reach=jt->posEdgeTarget;
    const float dt=std::clamp(g_clock.dt,0.f,1.f/30.f);
    // Sweep the top of the grab volume over one simulation tick. The
    // support height comes from the active actor, not a level-specific boost.
    const float top=center.z+reach.z-jt->xf.v.z*dt;
    float best=std::numeric_limits<float>::infinity();
    glm::vec3 point{},normal{};
    SO* hit=nullptr;EDGE* edge=nullptr;
    for(OX* ox=jt->poxa->pox;ox;ox=ox->poxNext){
        for(XP* x=ox->pxp;x;x=x->pxpNext){
            if(x->xpk!=XPK_PointToSurface || x->axpd[0].psoRoot!=jt || x->axpd[0].psoLeaf!=jt ||
               !x->psurf1 || fabsf(x->psurf1->normal.z)>=.55f)continue;
            SO* so=x->axpd[1].psoLeaf;
            if(!so || !so->fFixedPhys || so->fNoXpsSelf || so->bspc.absp.empty())continue;
            if(WiiEdgeDisabled(so))continue;
            // The solver can already have pushed Sly away from the wall by
            // the radius of his bumper. reach.x is the hanging pose offset,
            // not the width of the shape which made this contact.
            const float contact=glm::length(glm::vec2(x->axpd[1].pos-center));
            const float closing=std::max(0.f,-glm::dot(glm::vec2(jt->xf.v),glm::vec2(x->psurf1->normal)));
            const float span=std::max(reach.x,contact)+closing*dt+.125f;
            auto& g=so->geomWorld;
            for(int side=0;side!=2;++side){
                for(EDGE* e=side?x->psurf1->pedgeOther:x->psurf1->pedge;e;e=side?e->pedgeOtherNext:e->pedgeNext){
                    if(e->aipos[0]>=g.apos.size()||e->aipos[1]>=g.apos.size()||
                       e->aisurf[0]>=g.asurf.size()||e->aisurf[1]>=g.asurf.size())continue;
                    const auto a=g.apos[e->aipos[0]],b=g.apos[e->aipos[1]];
                    const glm::vec2 tangent(b-a),offset(center-a);
                    const float l2=glm::dot(tangent,tangent);
                    if(l2<.0001f)continue;
                    const float t=std::clamp(glm::dot(offset,tangent)/l2,0.f,1.f);
                    auto candidate=a+(b-a)*t;
                    if(candidate.z>top||candidate.z<center.z)continue;
                    const glm::vec2 diff(center-candidate);
                    float d2=glm::dot(diff,diff);
                    if(d2>span*span || d2>=best)continue;
                    glm::vec3 n;
                    if(!FCheckJtSingleEdge(jt,so,e,&n)||glm::dot(n,x->psurf1->normal)<.7f||
                       glm::dot(diff,glm::vec2(n))<0.f)continue;
                    auto clearance=candidate-n*XY_JtEdgeGrabCheck+g_normalZ*Z_JtEdgeGrabCheck;
                    if(PbspPointInBspQuick(&clearance,so->bspc.absp.data()))continue;
                    if(!FCheckJtEdgeNormal(jt,&candidate,&n))continue;
                    hit=so;edge=e;point=candidate;normal=n;best=d2;
                }
            }
        }
    }
    if(!hit)return false;
    jt->psoEdgeCur=hit;
    ConvertAloPos(nullptr,hit,&point,&jt->posEdgeLocal);
    jt->xpkEdge=XPK_EdgeToEdge;jt->pvEdge=edge;jt->normalEdgeCur=normal;
    SetJtJts(jt,JTS_Edge,JTBS_Nil);
    return true;
}

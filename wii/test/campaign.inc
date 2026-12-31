// Assisted progression test. Include after RunGameFrame inside the QA namespace.
// No production hooks or save slot. Simulates R1 on escort dialog.
// Each world has an approach, hub, six key missions returning to the hub,
// boss, and return to the hideout. 504 returns to 503, never directly to 505.
namespace campaign_qa {
#define QC_WORLD(b) b,b+1,b+2,b+1,b+3,b+1,b+4,b+1,b+5,b+1,b+6,b+1,b+7,b+1,b+8,4
constexpr int route[] = {
    2,3,4, QC_WORLD(0x100),QC_WORLD(0x200),QC_WORLD(0x300),QC_WORLD(0x400),
    0x500,0x502,0x503,0x504,0x503,0x505,0x506,0x508,4
};
#undef QC_WORLD
constexpr unsigned stages = sizeof(route)/sizeof(route[0]);
static_assert(stages==76);

// Decode qa_val[18..53] as 18 signed, big-endian 16-bit words.
//  0 0x7777, 1 phase (0 entering, 1 ready, 2 objectives, 3 exit, 4 result)
//  2 expected current ID, 3 expected next ID (-1 at end of range)
//  4 actual loaded ID, 5 assistance flags below, 6 exit method below
//  7 exit OID, 8 pre-trigger EXITS state, 9 armed warp, 10 armed target
// 11 KEY OID, 12 keys before, 13 keys after, 14 level flags, 15 world flags
// 16 GetGameProgress(), 17 CalculatePercentCompletion(). Missing values = -1.
// For phases 1/2 only, 7/8 report actor OID and readiness instead of exit.
// At a boss, 11 records the actor OID if its state callback was invoked.
// The final result describes the armed transition. Its actual arrival is
// verified by phase 1 or later at the NEXT index, not by this stamp alone.
enum Flags {
    Seeded=1, DirectLoad=2, KeyEvent=4, KeyOK=8, KeyMissing=16,
    BossEvent=32, BossOK=64, LockAssist=128, Triggered=256,
    WipeExitAssist=512, ScriptWarp=1024, FastBlack=2048, WrongTarget=4096,
    Arrived=8192, Recovered=16384
};
enum Method {
    None=0, Automatic=1, Trigger=2, ExitWarp=3, Script=4, Ending=5, Direct=6
};
int level(const LEVELINFO* p){return p?p->levelID:-1;}
int current(){return g_psw?level(g_transition.m_plevelCurrent):-1;}
int armed(){
    if(g_transition.m_fPending)return level(g_transition.m_plevelPending);
    if(g_wipe.trans.fSet && g_wipe.wipes==WIPES_WipingOut)return level(g_wipe.trans.plevel);
    return -1;
}
struct Sample {
    unsigned index;
    int id,to,flags;
    int method=None,exitOid=-1,exitState=-1,keyOid=-1,before=-1;
    int actor=-1,ready=-1;
    void emit(int phase)const{
        const int live=current();
        const bool valid=live==id && g_pwsCur && g_plsCur;
        int dst=armed();
        int warp=dst<0?-1:g_transition.m_fPending?int(g_transition.m_oidWarp):int(g_wipe.trans.oidWarp);
        const int payload[]={
            0x7777,phase,id,to,live,flags,method,
            phase==1||phase==2?actor:exitOid,phase==1||phase==2?ready:exitState,warp,dst,
            keyOid,before,valid?g_pwsCur->ckey:-1,valid?int(g_plsCur->grfls):-1,
            valid?int(g_pwsCur->fws):-1,int(GetGameProgress()),CalculatePercentCompletion(g_pgsCur)
        };
        qa_val[0]=211;qa_val[1]=54;
        qa_val[2]=id>>8;qa_val[3]=id;
        qa_val[4]=index>>8;qa_val[5]=index;
        static_assert(sizeof(payload)/sizeof(payload[0])==18);
        for(unsigned j=0;j<18;++j){
            qa_val[18+2*j]=unsigned(payload[j])>>8;
            qa_val[19+2*j]=payload[j];
        }
    }
    void finish()const{
        emit(4);
        // A transition is already pending. Do not call RunGameFrame again
        // until the next stage, or it would load under the previous ID.
        for(int j=0;j<3 && cane_alive();++j)cane_flip(0,0,0);
    }
};

void clearOutgoing(){
    g_transition.m_fPending=0;
    g_transition.m_plevelPending=nullptr;
    g_wipe.trans.fSet=g_wipe.transButton.fSet=0;
    SetWipeWipes(&g_wipe,WIPES_Idle);
}
void forceLoad(int id){
    clearOutgoing();
    g_transition.Set(PlevelInfoFromId(id),OID_Nil,OID_Nil,GRFTRANS_None);
}
// Only when starting a new run mid-route. These flags are fixtures,
// never counted as successful previous events. No slots are selected.
void seed(unsigned first){
    for(unsigned i=0;i<first;++i){
        const int id=route[i];
        WS& ws=g_pgsCur->aws[id>>8];
        LS& ls=ws.als[id&255];
        ws.fws|=FWS_Visited;
        ls.grfls|=FLS_Visited;
        if((TasksFromLevelID(id)&FLS_KeyCollected) && !(ls.grfls&FLS_KeyCollected)){
            ls.grfls|=FLS_KeyCollected;
            ++ws.ckey;
        }
        if((id&255)==8)SetWorldComplete(static_cast<GAMEWORLD>(id>>8));
    }
}
int list(CID cid,LO** objects){
    const int n=CploFindSwObjectsByClass(g_psw,517,cid,nullptr,64,objects);
    return n>64?64:n;
}
// 203 and 404 are the escort missions. Identify any other turret by its
// actual Murray link, not by level number (405 can have another player).
bool escort(Sample& s,bool activate){
    LO* objs[64]{};
    int n=list(CID_TURRET,objs);
    bool required=s.id==0x203 || s.id==0x404;
    s.ready=0;
    for(int j=0;j<n;++j){
        auto* t=static_cast<TURRET*>(objs[j]);
        auto* m=t->pmurray;
        s.actor=t->oid;s.ready=1;
        if(!m || !FIsBasicDerivedFrom(m,CID_MURRAY))continue;
        required=true;s.ready|=2;
        if(t->pzi.paloCollect!=m || !FIsLoInWorld(m))continue;
        s.ready|=4;
        if(!m->pasegCelebrateKey || m->sgs==SGS_Dying || m->sgs==SGS_Stun ||
           (m->sgs==SGS_PatrolWaypoint&&!m->pwaypoint))continue;
        s.ready|=8;
        if(PpoCur()!=t){
            // PosCplookAnchor uses PpoCur() when no anchor is specified.
            if(!t->psmaTurret)s.ready|=512;
            if(t->paloParent)s.ready|=1024;
            if(s.ready&1536)continue;
            s.ready|=16;
            if(activate && IppoFindPo(t)<0){
                // The turret may have been disabled during Sly's entry.
                // Use only the engine's own playable registration.
                SetPoPlayable(t,1);
                if(IppoFindPo(t)<0)AddPoToList(t);
            }
            if(IppoFindPo(t)<0)continue;
            s.ready|=32;
            if(activate)MakePoActive(t);
        }
        if(PpoCur()!=t || PpziCur()->paloCollect!=m)continue;
        s.ready|=64;
        if(!PpziCur()->fCollectEnabled)continue;
        s.ready|=128;
        return true;
    }
    return !required;
}
void boss(Sample& s){
    static constexpr CID kind[]={CID_Nil,CID_UBG,CID_MBG,CID_RUBY,CID_BHG,CID_CLKWRKDMG};
    const int w=s.id>>8;
    LO* objs[64]{};
    s.ready=0;
    if(w<1 || w>5 || (g_pwsCur->fws&FWS_Complete))return;
    int count=list(kind[w],objs);
    if(w==5 && !count){
        for(auto& obj:allWorldObjs)if(obj && obj->pvtlo->cid==CID_CLKWRKDMG){
            objs[0]=obj.get();++count;
        }
    }
    if(count!=1){s.ready=-10-count;return;}
    s.actor=objs[0]->oid;s.ready=1;
    // Defeat is assisted. Only the actual actor handler can award the flag.
    if(w==5){
        auto* a=static_cast<CLKWRKDMG*>(objs[0]);
        if(a->cwdk==CLKWRKDMGS_Defeated)return;
        s.flags|=BossEvent;s.keyOid=s.actor;
        SetClkwrkDmgState(a,CLKWRKDMGS_Defeated);
    }else{
        auto* a=static_cast<STEPGUARD*>(objs[0]);
        if(a->sgs==SGS_Dying || (a->sgs==SGS_PatrolWaypoint&&!a->pwaypoint) ||
           (a->pasegaSgs&&!a->pasegaSgs->paseg))return;
        s.flags|=BossEvent;s.keyOid=s.actor;
        SetStepguardSgs(a,SGS_Dying,nullptr);
    }
    s.ready=2;
    if(g_pwsCur->fws&FWS_Complete){s.flags|=BossOK;s.ready=3;}
}
void objectives(Sample& s){
    LO* objects[64]{};
    if(TasksFromLevelID(s.id)&FLS_KeyCollected){
        // In Murray's escort missions the turret receives the prize for
        // Murray. Do not ask Sly to collect it in the ladder sequence.
        if((s.id==0x203||s.id==0x404) && !escort(s,false)){
            s.flags|=KeyMissing;return;
        }
        const int n=list(CID_KEY,objects);
        if(n>0 && !(g_plsCur->grfls&FLS_KeyCollected)){
            KEY* k=static_cast<KEY*>(objects[0]);
            s.keyOid=k->oid;
            s.flags|=KeyEvent;
            SetKeyDprizes(k,DPRIZES_Collect);
        }
        if((s.flags&KeyEvent) && (g_plsCur->grfls&FLS_KeyCollected) &&
           g_pwsCur->ckey==s.before+1)s.flags|=KeyOK;
        else s.flags|=KeyMissing;
    }
    // Simulate the effect of the lock animation label 320 in jt.cpp, only
    // when the actual LOCKG's key requirement is satisfied. No free keys.
    if((s.id&255)==1 || ((s.id&255)==0 && s.id<0x500)){
        const int n=list(CID_LOCKG,objects);
        for(int i=0;i<n;++i){
            const LOCKG* l=static_cast<LOCKG*>(objects[i]);
            if(l->cplock>0 && g_pwsCur->ckey>=l->cplock &&
               (l->grfws&GRFWS_Lock_All) && !(l->grfws&~GRFWS_Lock_All) &&
               !(g_pwsCur->fws&l->grfws)){
                g_pwsCur->fws|=l->grfws;
                s.flags|=LockAssist;
            }
        }
    }
    if((s.id&255)==8)boss(s);
}
EXIT* choose(int target){
    LO* objects[64]{};
    int n=list(CID_EXIT,objects),best=-1;
    EXIT* found=nullptr;
    for(int i=0;i<n;++i){
        EXIT* e=static_cast<EXIT*>(objects[i]);
        if(!e->plevel || e->fUseDefaultExit || e->exits==EXITS_Disabled)continue;
        bool alt=e->plevelAlt &&
            ((e->edkAlt==EDK_CurrentKey && (g_plsCur->grfls & FLS_KeyCollected)) ||
             (e->edkAlt==EDK_DestinationKey &&
             (GrflsFromWid(static_cast<WID>(e->plevel->levelID))&FLS_KeyCollected)));
        if(level(alt?e->plevelAlt:e->plevel)!=target)continue;
        const bool ready=e->exits==EXITS_Enabled || e->exits==EXITS_Totals;
        int rank=(ready?8:0)+(e->cpaseg==0?4:0)+(e->oidWarp!=OID_Nil?2:0)+int(e->fDefault!=0);
        if(rank>best){best=rank;found=e;}
    }
    return found;
}
void advance(Sample& s){
    if(s.to<0)return;
    if(armed()==s.to)s.method=Automatic;
    if(armed()>=0 && armed()!=s.to){
        s.flags|=WrongTarget|Recovered;
        clearOutgoing();
    }
    if(s.method==None && current()==s.id){
        if(g_wipe.wipes!=WIPES_Idle)clearOutgoing();
        EXIT* e=choose(s.to);
        if(e){
            s.exitOid=e->oid;s.exitState=int(e->exits);
            if((e->exits==EXITS_Enabled || e->exits==EXITS_Totals) &&
               e->cpaseg==0 && g_clock.t>0.f){
                s.flags|=Triggered;s.method=Trigger;
                TriggerExit(e);
                for(int j=0;j<6 && armed()<0 && cane_alive();++j){
                    s.emit(3);RunGameFrame();
                }
            }
            // Preserve the authored warp and the alternate-exit logic even
            // if the approach animation or walk-in gate could not be run.
            if(armed()<0 && current()==s.id && !g_transition.m_fPending){
                if(s.flags&Triggered)s.flags|=Recovered;
                s.flags|=WipeExitAssist;s.method=ExitWarp;
                WipeExit(e);
            }
        }else if(s.id==0x508 && s.to==4 && (s.flags&BossOK)){
            s.flags|=ScriptWarp;s.method=Ending;
            PlayEndingFromCompletionFlag(2);
        }
    }
    if(armed()!=s.to){
        if(armed()>=0)s.flags|=WrongTarget;
        if(s.method!=None)s.flags|=Recovered;
        clearOutgoing();
        s.flags|=ScriptWarp;s.method=Script;
        // The hub selector unlocks the first movie as it dispatches the map.
        if(s.id==4 && s.to>=0x100)UnlockWorldCutscene(static_cast<GAMEWORLD>(s.to>>8));
        WipeToWorldWarp(PlevelInfoFromId(s.to),OID_Nil,WIPEK_Fade);
    }
    if(!g_transition.m_fPending && armed()==s.to){
        s.flags|=FastBlack;
        SetWipeWipes(&g_wipe,WIPES_Black);
    }
    if(!g_transition.m_fPending || armed()!=s.to){
        s.flags|=WrongTarget|Recovered|DirectLoad;s.method=Direct;
        forceLoad(s.to);
    }
}
} // namespace campaign_qa

void qaCampaignInput(){
    static unsigned step;
    int id=campaign_qa::current();
    if(id==0x203||id==0x404)g_joy.current[BTN_R1]=(++step%6)==0;
}
void qaCampaign(unsigned start,unsigned stop){
    using namespace campaign_qa;
    if(stop>stages)stop=stages;
    if(start>=stop || !g_pgsCur)return;
    g_saveData.pgsCurrentSave=nullptr;
    if(start)seed(start);
    for(unsigned i=start;i<stop && cane_alive();++i){
        Sample s{i,route[i],i+1<stop?route[i+1]:-1,start?Seeded:0};
        if(!g_transition.m_fPending || armed()!=s.id){
            s.flags|=DirectLoad;
            if(i!=start)s.flags|=Recovered;
            forceLoad(s.id);
        }
        // The outgoing wipe has already queued the real target and warp.
        // Shorten the incoming fade without altering the pending transition.
        g_ui.uisPlaying=UIS_Nil;
        s.emit(0);RunGameFrame();
        SetWipeWipes(&g_wipe,WIPES_Idle);
        if(current()==s.id && g_plsCur && g_pwsCur &&
           int(g_pgsCur->gameWorldCur)==(s.id>>8) &&
           int(g_pgsCur->worldLevelCur)==(s.id&255) && (g_plsCur->grfls&FLS_Visited)){
            s.flags|=Arrived;s.before=g_pwsCur->ckey;
            const bool escortStage=s.id==0x203||s.id==0x404;
            int event=escortStage?80:15;
            for(int f=1;f<event+9 && armed()<0 && cane_alive();++f){
                if(escortStage && f<event && escort(s,f==event-5) && f>15 && event>f+5)event=f+5;
                if(f==event)objectives(s);
                if(g_transition.m_fPending)break;
                s.emit(f<event?1:2);
                RunGameFrame();
            }
        }else s.flags|=Recovered;
        if(!cane_alive())return;
        advance(s);
        s.finish();
    }
}

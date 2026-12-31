"""Build a separate automated test of engine transitions, simulation and rendering.
Only test objects and levelscan.dol are written. Use after make.py --all.
"""
from pathlib import Path
import sys, re
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'engine'))
import make,link
def index_probe(make, threshold):
 # Recompile a dedicated QA object. Keep the normal render source and object intact.
 src=Path('Sly1-Release/render.cpp').read_text(encoding='utf8')
 key=' if(indexed&&n>=36){'
 if src.count(key)!=1:raise ValueError('Unexpected indexed draw path')
 src=src.replace(key,' if(indexed&&n>='+str(threshold)+'){')
 path=Path('Sly1-Release/qa_index.cpp')
 path.write_text(src,encoding='utf8')
 args=['-include','pch.h','-O3','-fno-math-errno','-fno-trapping-math']
 if make.use(args+['-c',str(path),'-o','objects/qa_index.o'],'qa_index').returncode:
  raise RuntimeError(Path('logs/qa_index.log').read_text(errors='replace')[-1200:])

def build(campaign=False):
 threshold=None
 if '--index-min' in sys.argv:
  i=sys.argv.index('--index-min')
  if i+1>=len(sys.argv) or sys.argv[i+1] not in ('12','18','24','36'):
   raise ValueError('Expected --index-min 12, 18, 24 or 36')
  threshold=int(sys.argv[i+1])
  allowed={'--sweep','--run-in','--capacity','--dual','--xfb','--inputs','--lockstep','--index-min',str(threshold)}
  if (set(sys.argv[1:])-allowed or sys.argv.count('--index-min')!=1 or
      ('--sweep' in sys.argv)==('--dual' in sys.argv) or
      ('--sweep' in sys.argv and {'--xfb','--inputs','--lockstep'} & set(sys.argv))):
   raise ValueError('Use --index-min with a normal --sweep or --dual --lockstep --xfb')
 main=Path('Sly1-Release/main.cpp').read_text(encoding='utf8')
 assert 'qaButtons' not in main and 'cane_mark(' not in main
 src=(make.here/'wii_host.c').read_text()
 main='#include "jt.h"\n#include "asega.h"\n#include "actseg.h"\n#include "jsg.h"\n#include "xform.h"\n'+main
 main=main.replace('bool s_runningFrame=false;',r'''
bool s_runningFrame=false;

extern "C" unsigned wii_mem2_used();
extern "C" unsigned char qa_val[54];
volatile unsigned qa_scan[52]={0x71616c76,0x526f7574,0x65737769,0x69000102,0,0};
static inline unsigned qaTick(){unsigned n;asm volatile("mftb %0":"=r"(n)::"memory");return n;}
static void qaTime(int n,unsigned x){x/=15188;qa_val[n]=x>255?255:x;}
void qaRun(){

 for(int i=5;i<51 && qa_scan[i] && cane_alive();i++){
    int id=qa_scan[i]; auto* l=PlevelInfoFromId(id);
    if(!l) break;
    g_ui.uisPlaying=UIS_Nil;
    g_wipe.wipes=WIPES_Idle;
    g_wipe.uBlack=0;
    g_transition.m_fPending=0;
    bool ledge=qa_scan[51]==0x1242;
    if(ledge&&id==257){g_pgsCur->aws[1].ckey=1;g_pgsCur->aws[1].fws=3;g_pgsCur->aws[1].als[0].grfls=3;}
    g_transition.Set(l,ledge?OID(int(qa_scan[15])):OID_Nil,OID_Nil, GRFTRANS_None);
    for(unsigned frame=0;frame<qa_scan[4] && cane_alive();frame++){
      qa_val[0]=0xd3;qa_val[1]=0x36;
      qa_val[2]=id>>8;qa_val[3]=id;
      qa_val[4]=frame>>8;qa_val[5]=frame;
      RunGameFrame();
      if(!g_psw||g_transition.m_plevelCurrent!=l||g_transition.m_fPending)break;
    }
 }
}
'''.replace('void qaRun(){','void RunGameFrame();\nvoid qaRun(){'))
 main=main.replace('while(cane_alive()&&!fQuitGame&&!WiiHomeRequested()) RunGameFrame();','qaRun();for(int f=0;f<2;f++)cane_flip(0,0,0);while(cane_alive()){}')
 main=main.replace('    g_joy.Update(nullptr);','    unsigned q0=qaTick(), q1=q0,q2=q0,q3=q0,q4=q0,q5;\n    g_joy.Update(nullptr);')
 for n,k in enumerate(['UpdateSw(g_psw, g_clock.dt);','RenderSw(g_psw, g_pcm);','DrawSw(g_psw, g_pcm);','DrawUi(&g_ui);'],1):
  assert k in main
  main=main.replace(k,'q%d=qaTick();\n        '%n+k)
 main=main.replace('    g_joy.Update(nullptr);','''    g_joy.Update(nullptr);
    if(qa_scan[51]==0x1235){
     static int qaFrame=0; ++qaFrame;
     if(g_ui.uis==UIS_Attract)g_joy.current[BTN_START]=(qaFrame%30)<3;
     if(g_ui.uis==UIS_Playing&&g_psw&&g_psw->cHandsOff==0&&g_clock.t>5.0f){g_joy.y=.95f;g_joy.uDeflect=.95f;}
    }''')
 main=main.replace('    q4=qaTick();\n        DrawUi(&g_ui);','    {q4=qaTick();DrawUi(&g_ui);}')
 main=main.replace('    cane_flip(rgbaSky.r',r'''    q5=qaTick();
    qaTime(6,q1-q0);qaTime(7,q2-q1);qaTime(8,q3-q2);qaTime(9,q4-q3);qaTime(10,q5-q4);
    qa_val[11]=wii_mem2_used()>>18;
    qa_val[12]=int(g_ui.uis);qa_val[13]=int(g_wipe.wipes);
    static unsigned prev=0;unsigned interval=(q0-prev)/6075;prev=q0;
    qa_val[14]=interval>>8;qa_val[15]=interval;
    unsigned cost=(q5-q0)/6075;qa_val[16]=cost>>8;qa_val[17]=cost;
    if(qa_scan[51]==0x1236 && g_pjt){
      int off=18;auto send=[&](int n){if(off<53){qa_val[off++]=n>>8;qa_val[off++]=n;}};
      send(0x7777);send(g_clock.t*100);auto* j=g_pjt->pjsgCur;send(j?j->oid:-1);send(j?j->cjsge:-1);send(j?j->ijsgeCur:-1);
      send(g_pjt->xf.posWorld.x);send(g_pjt->xf.posWorld.y);send(g_pjt->xf.posWorld.z);
      auto frame=qa_val[5];int index=(frame/2)%40;
      if(frame<=82){
       for(auto& a:g_psw->asegaOwners)if(a&&a->paseg&&a->paseg->oid==2608){
         int i=0;
         for(auto* es:{&a->paseg->aeaApply,&a->paseg->aeaFrame,&a->paseg->aeaRetract})
          for(auto& e:*es)if(i++==index){
           send(index);send(e.eatyp);send(e.tLocal*100);send(e.object.oid);send(e.showhide.oid);
           send(e.animation.peaa?e.animation.peaa->oidAseg:-1);send(e.splice.frame);send(e.sendusermessage.oid);send(e.puppet.oid);send(e.label.oidLabel);
          }
       }
      }else if(frame<113){
       WARP* w[64]={};int n=CploFindSwObjectsByClass(g_psw,517,CID_WARP,nullptr,64,reinterpret_cast<LO**>(w));
       int k=frame-83;send(n);
       if(k<n){glm::vec3 pos;GetXfmPos(w[k],&pos);send(w[k]->oid);send(pos.x);send(pos.y);send(pos.z);}
      }else{
       if(j)for(int k=0;k<j->cjsge&&k<4;k++){send(j->ajsge[k].jsgek);send(j->ajsge[k].oid);}
       for(auto& a:g_psw->asegaOwners)if(a&&a->paseg&&(a->fHandsOff||a->paseg->tMax>1&&a->tLocal<1)){send(a->paseg->oid);send(a->tLocal*100);}
      }
      while(off<53)send(0);
    }
    if((qa_scan[51]==0x1234 || qa_scan[51]==0x1235)&&g_pjt){
      int off=18;auto send=[&](int n){if(off<53){qa_val[off++]=n>>8;qa_val[off++]=n;}};
      send(0x7777);send(int(g_clock.t*100));auto p=g_pjt->xf.posWorld;send(p.x);send(p.y);send(p.z);send(g_pjt->jts);
      send(g_psw->cHandsOff);send(g_grfusr);
      for(auto& a:g_psw->asegaOwners)if(a&&a->paseg&&a->fHandsOff){
       send(a->paseg->oid);send(a->tLocal*100);send(a->paseg->tMax*100);send(a->ieaCur);
       for(auto* t=a->dlActseg.pactsegFirst;t;t=t->dleAsega.pactsegNext)if(t->palo==g_pjt){
        glm::vec3 x{},u{};GetActsegPositionGoal(t,0,&x,&u);
        send(t->palo->pactPos==t);send(t->ackPos);send(x.x);send(x.y);send(x.z);send(t->ichn);
       }
       break;
      }
      while(off<53)send(0);
    }
    if(qa_scan[51]==0x1240 && g_psw) {
     int off=18; auto send=[&](int n){qa_val[off++]=n>>8;qa_val[off++]=n;};
     auto count=[](CID c,LO** a){return CploFindSwObjectsByClass(g_psw,517,c,nullptr,64,a);};
     LO* temp[64];int nk=count(CID_KEY,temp);int koid=nk?temp[0]->oid:-1;
     int locks=count(CID_LOCKG,temp),n=count(CID_EXIT,temp);
     send(0x7777);send(nk);send(koid);send(locks);send(n);
     int idx=qa_val[5]%std::max(1,n);send(idx);
     if(idx<n){
      auto e=(EXIT*)temp[idx];send(e->oid);send(e->plevel?e->plevel->levelID:-1);send(e->oidWarp);
      send(e->plevelAlt?e->plevelAlt->levelID:-1);send(e->oidWarpAlt);send(e->edkAlt);
      send(e->exits);send(e->fDefault);send(e->fKeyed);send(e->fUseDefaultExit);send(e->cpaseg);send(e->wipek);
     }
    }
    if(qa_scan[51]==0x1237)qa_val[0]=0;
    cane_flip(rgbaSky.r''')
 src=src.replace('status_line[200]','status_line[512]').replace('((count++%120)<6)','1').replace('[19;0H','[5;0H')
 src=src.replace('void cane_flip(', 'unsigned char qa_val[54];\nvoid cane_flip(')
 a=src.rindex(' VIDEO_SetNextFramebuffer(dst);')
 src=src[:a]+r'''
 // Two lines of binary sample data, only in the instrumented level test.
 for(unsigned j=0;qa_val[0]&&j<(qa_val[18]?54:18);j++)for(unsigned bit=0;bit<8;bit++){
    unsigned x=16+((j%9)*8+bit)*8,y=4+(j/9)*10;
    unsigned word=(qa_val[j]&(128>>bit))?0xeb80eb80:0x10801080;
    for(unsigned row=0;row<8;row++){
      unsigned *p=(unsigned*)dst+(row+y)*320+x/2;
      p[0]=p[1]=p[2]=p[3]=word;
    }
 }
'''+src[a:]
 if not campaign:
  main=main.replace('static inline unsigned qaTick()', (here/'ledge.inc').read_text()+'\nstatic inline unsigned qaTick()')
  main=main.replace('    g_joy.Update(nullptr);','    g_joy.Update(nullptr);if(qa_scan[51]==0x1242)qaJumpInput();')
  main=main.replace('    if(qa_scan[51]==0x1237)', '''    if(qa_scan[51]==0x1241 && qa_val[5]==11)qaGeometry(qa_val[2]*256+qa_val[3]);
    if(qa_scan[51]==0x1242){qaJumpSample();if(qa_scan[17])qa_val[0]=0;}
    if(qa_scan[51]==0x1237)''')
 if campaign:
  main=(here/'campaign_headers.inc').read_text()+'\n'+main
  main=main.replace('void RunGameFrame();','void qaCampaignInput();\nvoid RunGameFrame();')
  main=main.replace('    g_joy.Update(nullptr);','    g_joy.Update(nullptr);qaCampaignInput();')
  main=main.replace('}\nint main(int argc', (here/'campaign.inc').read_text()+'\n}\nint main(int argc')
  main=main.replace('qaRun();for(int f=0;f<2;f++)','qaCampaign(qa_scan[4],qa_scan[5]);qa_val[4]=127;qa_val[5]=255;for(int f=0;f<5;f++)')
  main=main.replace('if(qa_scan[51]==0x1237)qa_val[0]=0;','')
  fmv=Path('Sly1-Release/fmv.cpp').read_text(encoding='utf8')
  assert 'PlayCutscene(*info, skippable[i]);' in fmv
  Path('Sly1-Release/qa_movie.cpp').write_text(fmv.replace('PlayCutscene(*info, skippable[i]);','(void)info; // route test skips queued movies'),encoding='utf8')
  if make.use(['-include','pch.h','-c','Sly1-Release/qa_movie.cpp','-o','objects/qa_movie.o'],'qa_movie').returncode:
   raise RuntimeError(Path('logs/qa_movie.log').read_text()[-950:])
 if '--run-in' in sys.argv:
  # Use the same forward input and jumps for pacing and image checks.
  assert '--sweep' in sys.argv or '--dialogue' in sys.argv or '--adpcm' in sys.argv or '--heap' in sys.argv or '--pipeline' in sys.argv or ('--lockstep' in sys.argv and '--xfb' in sys.argv)
  key='    g_joy.Update(nullptr);'
  assert main.count(key)==1
  main=main.replace(key,key+'''
    {
      static float startRun=-1.f;
      unsigned frame=256u*qa_val[4]+qa_val[5];
      if(!frame)startRun=-1.f;
      if(frame>=24 && g_ui.uis==UIS_Playing && g_psw && !g_psw->cHandsOff && g_pjt){
        if(startRun<0.f)startRun=g_clock.t;
        float t=g_clock.t-startRun;
        g_joy.x=0.f;g_joy.y=1.f;g_joy.uDeflect=1.f;
        g_joy.current[BTN_CROSS]=(t>=.65f && t<.88f)||(t>=1.02f && t<1.28f)
                              ||(t>=2.45f && t<2.68f)||(t>=2.82f && t<3.08f);
      }
    }''')
 if '--sweep' in sys.argv:
  # Accumulate every interval on Broadway itself. The XFB carries one
  # complete summary for each map, even if Dolphin drops intermediate dumps.
  main=main.replace('    q5=qaTick();','''    q5=qaTick();
    {
      static unsigned spans[256],last,start,work,draw,count,over,over60;
      unsigned i=256u*qa_val[4]+qa_val[5];
      if(!i){start=work=draw=count=over=over60=0;qa_val[18]=0;}
      unsigned end=qa_scan[4]-8;
      if(i>=18 && i<end){
       if(i==18)start=q0;
       work+=q5-q0; draw+=q4-q3;
       if(q5-q0>972000u)++over;
       if(q5-q0>1012500u)++over60;
      }
      if(i>18 && i<=end && count<256)spans[count++]=q0-last;
      if(i==end && count){
       std::sort(spans,spans+count);
       unsigned fields[]={count,q0-start,work,draw,spans[(count*95-1)/100],spans[count-1],over,spans[count/2]};
       qa_val[18]=qa_val[19]=119;
       for(unsigned j=0;j<8;j++)for(unsigned b=0;b<4;b++)qa_val[20+j*4+b]=fields[j]>>(24-8*b);
       qa_val[52]=0x80|(over60>>8);qa_val[53]=over60;
      }
      last=q0;
    }''')
 if '--heap' in sys.argv:
  import heapscan
  main=heapscan.instrument(make,main)
 if '--capacity' in sys.argv:
  if '--sweep' not in sys.argv or '--lockstep' in sys.argv or campaign:raise ValueError('Use --sweep --capacity with normal clock')
  import capacity
  main,src=capacity.instrument(main,src)
 if '--stream-check' in sys.argv:
  if '--lockstep' not in sys.argv or '--sweep' in sys.argv:raise ValueError('Use --stream-check with --lockstep only')
  import streamcheck
  streamcheck.instrument(make)
  main='extern "C" unsigned qaStream[8];\n'+main.replace('    q5=qaTick();','''    q5=qaTick();
    qa_val[18]=qa_val[19]=119;
    for(int i=0;i<8;i++){
     for(int j=0;j<4;j++)qa_val[20+i*4+j]=qaStream[i]>>(24-8*j);
     qaStream[i]=0;
    }''')
 if '--dual' in sys.argv:
  if '--xfb' not in sys.argv:raise ValueError('Use --dual with --lockstep --xfb')
  import dual
  dual.instrument(make,threshold)
  if '--inputs' in sys.argv:
   # Reuse the 12 timing bytes. --xfb still keeps its eight-frame window.
   main='extern "C" unsigned qaInput[3];\n'+main
   key='    if(qa_scan[51]==0x1237)qa_val[0]=0;'
   assert main.count(key)==1
   main=main.replace(key,'''    for(int i=0;i<3;++i)for(int j=0;j<4;++j)qa_val[6+4*i+j]=qaInput[i]>>(24-8*j);
    qaInput[0]=qaInput[1]=qaInput[2]=0;
'''+key)
  main='extern "C" {unsigned qaDirect=0;}\n'+main.replace('void qaRun(){','void qaRun(){qaDirect=qa_scan[51]&7;')
 if '--xfb' in sys.argv:
  if '--lockstep' not in sys.argv or '--sweep' in sys.argv:raise ValueError('Use --xfb with --lockstep only')
  import checkxfb
  src=checkxfb.instrument(src,'--areas' in sys.argv)
 if '--mixcheck' in sys.argv:
  import checkmix
  checkmix.instrument(make)
  main='extern "C" unsigned qaMix[8];\n'+main.replace('    q5=qaTick();','''    q5=qaTick();
    qa_val[18]=qa_val[19]=119;
    for(int i=0;i<8;i++)for(int j=0;j<4;j++)qa_val[20+i*4+j]=qaMix[i]>>(24-8*j);''')
 if '--dialogue' in sys.argv:
  import checkdialogue
  checkdialogue.instrument(make)
  main='extern "C" unsigned qaDialogue[8];\n'+main.replace('    q5=qaTick();',"""    q5=qaTick();
    qa_val[18]=qa_val[19]=119;
    for(int i=0;i<8;i++){
      unsigned x=__atomic_load_n(qaDialogue+i,__ATOMIC_RELAXED);
      for(int j=0;j<4;j++)qa_val[20+i*4+j]=x>>(24-8*j);
    }""")
 if '--adpcm' in sys.argv:
  import checkadpcm
  checkadpcm.instrument(make)
  main='extern "C" unsigned qaAdpcm[8];\n'+main.replace('    q5=qaTick();','''    q5=qaTick();
    qa_val[18]=qa_val[19]=119;
    for(int i=0;i<8;i++)for(int j=0;j<4;j++)qa_val[20+i*4+j]=qaAdpcm[i]>>(24-8*j);''')
 if '--envelope' in sys.argv:
  if any(opt in sys.argv for opt in ('--adpcm','--mixcheck','--pipeline','--sweep','--xfb','--pairs','--cost','--mesh-check','--stream-check','--before-tide')):
   raise ValueError('Run --envelope separately')
  import checkenvelope
  checkenvelope.instrument(make)
  main='extern "C" unsigned qaEnvelope[8];\n'+main.replace('    q5=qaTick();','''    q5=qaTick();
    qa_val[18]=qa_val[19]=119;
    for(int i=0;i<8;i++)for(int j=0;j<4;j++)qa_val[20+i*4+j]=qaEnvelope[i]>>(24-8*j);''')
 if '--pairs' in sys.argv:
  import checkpairs
  checkpairs.instrument(make)
  main='extern "C" unsigned qaPairs[8];\n'+main.replace('    q5=qaTick();','''    q5=qaTick();
    qa_val[18]=qa_val[19]=119;
    for(int i=0;i<8;i++)for(int j=0;j<4;j++)qa_val[20+i*4+j]=qaPairs[i]>>(24-8*j);''')
 if '--cost' in sys.argv:
  import cost
  cost.instrument(make)
  main='extern "C" unsigned cost05[17];\n'+main.replace('    q5=qaTick();','''    q5=qaTick();
    for(int i=0;i<17;++i){unsigned v=i<9?cost05[i]/6075:(i==9?cost05[i]:cost05[i]/10);
     qa_val[20+i*2]=v>>8;qa_val[21+i*2]=v;}
    qa_val[18]=qa_val[19]=119;''')
 if '--reason' in sys.argv:main=main.replace('cost05[i]/6075','cost05[i]')
 if '--tide' in sys.argv:main=main.replace('cost05[i]/10','cost05[i]')
 if '--mesh-check' in sys.argv:
  import meshcheck
  meshcheck.instrument(make)
  main='extern "C" unsigned meshQA[8];\n'+main.replace('    g_transition.Set(l,','    for(unsigned k=0;k<8;k++)meshQA[k]=0;\n    g_transition.Set(l,')
  main=main.replace('    q5=qaTick();','''    q5=qaTick();
    qa_val[18]=qa_val[19]=119;
    for(unsigned j=0;j<8;j++)for(unsigned b=0;b<4;b++)qa_val[20+j*4+b]=meshQA[j]>>(24-8*b);''')
 if '--pipeline' in sys.argv:
  import pipeline
  if any(opt in sys.argv for opt in ('--sweep','--xfb','--pairs','--dual','--cost','--mixcheck','--stream-check')):
   raise ValueError('Run pipeline diagnostics separately')
  main,src=pipeline.instrument(make,main,src)
 Path('Sly1-Release/qa_main.cpp').write_text(main,encoding='utf8')
 Path('qa_host.c').write_text(src,encoding='utf8')
 for n,args in [('qa_main',['-include','pch.h','Sly1-Release/qa_main.cpp']),('qa_host',make.native.inc+['qa_host.c'])]:
  if make.use(args+['-c','-o','objects/'+n+'.o'],n).returncode:
   print(Path('logs/'+n+'.log').read_text(errors='replace')[-2200:])
   raise SystemExit(1)
 rep={'main':'qa_main','wii_host':'qa_host'}
 if threshold and '--sweep' in sys.argv:
  index_probe(make,threshold)
  rep['render']='qa_index'
 if '--heap' in sys.argv:rep['arena']='qa_heap'
 if campaign:rep['fmv']='qa_movie'
 if '--lockstep' in sys.argv:
  # Rendering regression only. Never use this clock for performance comparisons.
  clock=Path('Sly1-Release/clock.cpp').read_text(encoding='utf8')
  assert clock.count('    pclock->dtReal = dt;')==1
  clock=clock.replace('    pclock->dtReal = dt;', '    dt=1.f/30.f; pclock->dtReal = dt;')
  Path('Sly1-Release/qa_clock.cpp').write_text(clock,encoding='utf8')
  if make.use(['-include','pch.h','-c','Sly1-Release/qa_clock.cpp','-o','objects/qa_clock.o'],'qa_clock').returncode:
   raise RuntimeError(Path('logs/qa_clock.log').read_text()[-950:])
  rep['clock']='qa_clock'
 if '--sticks' in sys.argv:
  import pad05
  pad05.build(make)
  rep['Input']='qa_pad'
 if '--mixcheck' in sys.argv:rep.update(mixer='qa_mix',hud='qa_tiles')
 if '--dual' in sys.argv:rep.update(render='qa_dual',raster='qa_dual_raster',glob='qa_glob',tv='qa_tv')
 if '--dialogue' in sys.argv:rep['sound']='qa_dialogue'
 if '--adpcm' in sys.argv:rep['sound']='qa_adpcm'
 if '--envelope' in sys.argv:rep['sound']='qa_envelope'
 if '--pairs' in sys.argv:rep['render']='qa_pairs'
 if '--cost' in sys.argv:rep['render']='qa_cost'
 if '--mesh-check' in sys.argv:rep['glob']='qa_mesh_audit'
 if '--pipeline' in sys.argv:rep.update(render='qa_pt_render',update='qa_pt_update',raster='qa_pt_raster')
 def obj(n):
  if '--before-tide' in sys.argv:
   if '--sweep' not in sys.argv:raise ValueError('Use --before-tide with --sweep')
   if n in ('bbmark','dzg','render','glob','gui','tv','binoc','sound'):return 'preTide/'+n+'.o'
  if '--lamp-reference' in sys.argv and n=='render' and '--pipeline' not in sys.argv:
   if '--sweep' not in sys.argv:raise ValueError('Use --lamp-reference with --sweep or --pipeline')
   return 'preLamp/render.o'
  if '--before-berth' in sys.argv:
   if n in ('mixer','glob') or ('--pipeline' not in sys.argv and n in ('raster','render')):
    return 'preHarbor/'+n+'.o'
  if n=='glob' and any(s in sys.argv for s in ('--pre-gun-graphics','--p2-ref','--baseline-p1')):
   return 'preHarbor/glob.o'
  if '--stream-check' in sys.argv and n=='raster':
   return 'objects/qa_stream.o'
  if '--pre-gun-graphics' in sys.argv and n in ('render','raster'):
   return 'preGun/'+n+'.o'
  if ('--pre-gun-physics' in sys.argv or '--p2-ref' in sys.argv) and n=='solve':
   return 'preGun/solve.o'
  if '--pre-gun-sound' in sys.argv and n=='mixer':
   return 'preGun/mixer.o'
  if '--p2-ref' in sys.argv and n in ('render','raster','hud','mixer','sound'):
   return 'prevTime/'+n+'.o'
  if '--baseline-p1' in sys.argv and n in ('render','raster'):
   return 'baselineP1/'+n+'.o'
  return 'objects/'+rep.get(n,n)+'.o'
 link.link([obj(n) for n in sorted(make.all_names(),key=lambda k:k+'.o')],'campaignscan' if campaign else 'levelscan')
if __name__=='__main__':build('--campaign' in sys.argv)

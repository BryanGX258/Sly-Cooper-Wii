from pathlib import Path
here=Path(__file__).resolve().parent
fat=here/'upstream/libfat'
files={'fat_'+p.stem:p for p in (fat/'source').glob('*.c')}
files['wii_host']=here/'wii_host.c'
inc=['-x','c','-Iplatform','-I'+str(fat/'include')]
def setup(write):
 write('platform/libfatversion.h',b'#define _LIBFAT_MAJOR_ 1\n#define _LIBFAT_MINOR_ 1\n#define _LIBFAT_PATCH_ 5\n#define _LIBFAT_STRING "libfat 1.1.5"\n')
def main(buf):
 s=buf.decode('utf-8-sig').replace('\r\n','\n')
 code=s[:s.index('bool g_fDeveloperDebugMode')]
 code+='''extern "C" {
 void cane_vi(void);
 void cane_sync(void);
 int cane_alive(void);
 void cane_flip(float,float,float);
 const char* cane_mount(void);
}
extern bool WiiHomeRequested();
bool g_fDeveloperDebugMode=false;
bool fQuitGame=false;
namespace {
bool s_runningFrame=false;
'''
 code+=s[s.index('void RunGameFrame()'):s.index('    static bool s_fF3WasDown')].replace('FlushTransitionFrame();','cane_sync();').replace('if (s_framePacer != nullptr)\n\t\t\ts_framePacer->Resync();','')
 code+='    g_joy.Update(nullptr);\n'
 a=s.index('    if (g_psw != nullptr)\n    {\n        UpdateUi')
 b=s.index('    if (g_fMsaa)',a)
 code+=s[a:b]
 code+='''    cane_flip(rgbaSky.r,rgbaSky.g,rgbaSky.b);
    ++g_cframe;
    s_runningFrame=false;
}
}
int main(int argc,char** argv){
 cane_vi();
 auto base=cane_mount();
 if(!base){std::fprintf(stderr,"No se encuentra Worlds/Splash/Splash.brx en apps/sly1\\n");return 1;}
 cane::g_dataOverride=base;
 cane::g_userOverride=cane::g_dataOverride/"save";
 std::filesystem::create_directories(cane::g_userOverride);
 RefreshContentPackage(cane::DataDirectory());
 g_gl.blotProjection=glm::ortho(0.f,640.f,480.f,0.f,-1.f,1.f);
 g_gl.renderWidth=g_gl.outputWidth=g_gl.presentWidth=640;
 g_gl.renderHeight=g_gl.outputHeight=g_gl.presentHeight=480;
 if(!StartupControllerInput())return 2;
 Startup();
 while(cane_alive()&&!fQuitGame&&!WiiHomeRequested()) RunGameFrame();
 if(g_psw)DeleteWorld(g_psw);
 ShutdownSound();ShutdownControllerInput();
 cane_sync();
 return 0;
}
void Startup(){
'''
 code+=s[s.index('    SetPhase(PHASE_Startup);',s.index('void Startup()')):s.rindex('bool fQuitGame;')]
 return code.encode()

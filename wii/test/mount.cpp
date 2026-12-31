#include <gccore.h>
#include <cstdio>
#include <cstring>
#include <cerrno>
#include <filesystem>
#include <fstream>
#include <vector>
#ifdef SAVE_TEST
#include "saving.h"
#endif
#include <sys/stat.h>
#include <unistd.h>
extern "C" const char *cane_mount();
extern "C" {
#include "samples.h"
}
namespace fs=std::filesystem;
static u8 fb[640*480*2] ATTRIBUTE_ALIGN(32);
static u8 fifo[128*1024] ATTRIBUTE_ALIGN(32);
static u8 display[2][640*480*2] ATTRIBUTE_ALIGN(32);
static u16 textLayer[640*480] ATTRIBUTE_ALIGN(32);
static int frame;
static void initGX(){
 DCFlushRange(fifo,sizeof fifo);GX_Init(MEM_K0_TO_K1(fifo),sizeof fifo);
 GX_SetCopyClear((GXColor){0,0,0,255},0xffffff);
 GX_SetViewport(0,0,640,480,0,1);GX_SetScissor(0,0,640,480);
 GX_SetDispCopyYScale(1);GX_SetDispCopySrc(0,0,640,480);GX_SetDispCopyDst(640,480);
 GX_SetCullMode(GX_CULL_NONE);GX_SetZMode(0,GX_ALWAYS,0);
 GX_ClearVtxDesc();GX_SetVtxDesc(GX_VA_POS,GX_DIRECT);GX_SetVtxDesc(GX_VA_TEX0,GX_DIRECT);
 GX_SetVtxAttrFmt(0,GX_VA_POS,GX_POS_XYZ,GX_F32,0);GX_SetVtxAttrFmt(0,GX_VA_TEX0,GX_TEX_ST,GX_F32,0);
 GX_SetNumChans(0);GX_SetNumTexGens(1);GX_SetNumTevStages(1);
 GX_SetTexCoordGen(GX_TEXCOORD0,GX_TG_MTX2x4,GX_TG_TEX0,GX_IDENTITY);
 GX_SetTevOrder(GX_TEVSTAGE0,GX_TEXCOORD0,GX_TEXMAP0,GX_COLORNULL);GX_SetTevOp(GX_TEVSTAGE0,GX_REPLACE);
 Mtx44 m;Mtx v;guOrtho(m,0,1,0,1,0,2);guMtxIdentity(v);
 GX_LoadProjectionMtx(m,GX_ORTHOGRAPHIC);GX_LoadPosMtxImm(v,GX_PNMTX0);GX_SetCurrentMtx(GX_PNMTX0);
}
static void present(){
 DCInvalidateRange(fb,sizeof fb);int i=0;
 for(int y=0;y<480;y+=4)for(int x=0;x<640;x+=4)for(int v=0;v<4;v++)for(int u=0;u<4;u++)
  textLayer[i++]=fb[2*((y+v)*640+x+u)]>=64?(y<89?0xff96:0xffff):0x0864;
 DCStoreRange(textLayer,sizeof textLayer);GX_InvalidateTexAll();
 GXTexObj t;
 GX_InitTexObj(&t,textLayer,640,480,GX_TF_RGB565,GX_CLAMP,GX_CLAMP,GX_FALSE);
 GX_SetBlendMode(GX_BM_NONE,GX_BL_ONE,GX_BL_ZERO,GX_LO_CLEAR);GX_LoadTexObj(&t,GX_TEXMAP0);
 GX_Begin(GX_QUADS,0,4);
 GX_Position3f32(0,0,0);GX_TexCoord2f32(0,0);
 GX_Position3f32(1,0,0);GX_TexCoord2f32(1,0);
 GX_Position3f32(1,1,0);GX_TexCoord2f32(1,1);
 GX_Position3f32(0,1,0);GX_TexCoord2f32(0,1);GX_End();
 void *out=MEM_K0_TO_K1(display[frame++&1]);
 GX_CopyDisp(out,GX_TRUE);GX_DrawDone();VIDEO_SetNextFramebuffer(out);VIDEO_Flush();VIDEO_WaitVSync();
}
static int total,nok;
static void check(int ok,const char* what){
 ++total;nok+=!!ok;
 printf("  %-48s  %-5s\n",what,ok?"OK":"FAIL");
 fflush(stdout);present();
}
static bool sample(const File& test){
 unsigned char buf[32];
 FILE *f=fopen(test.path,"rb");
 if(!f){printf("  fopen errno %d\n",errno);return false;}
 struct stat s;
 bool ok=stat(test.path,&s)==0&&s.st_size==(long)test.size&&fread(buf,1,32,f)==32&&!memcmp(buf,test.start,32);
 ok=ok && fseek(f,test.size-32,SEEK_SET)==0&&fread(buf,1,32,f)==32&&!memcmp(buf,test.end,32);
 fclose(f);
 return ok;
}
#ifdef SAVE_TEST
#include "save_test.inc"
#endif
int main(){
 VIDEO_Init();
 auto av=TVNtsc480IntDf;
 av.viTVMode=VI_TVMODE_NTSC_INT;av.fbWidth=av.viWidth=640;av.viHeight=av.xfbHeight=av.efbHeight=480;
 av.viXOrigin=(VI_MAX_WIDTH_NTSC-640)/2;av.viYOrigin=(VI_MAX_HEIGHT_NTSC-480)/2;
 auto p=MEM_K0_TO_K1(fb);
 VIDEO_Configure(&av);VIDEO_ClearFrameBuffer(&av,p,COLOR_BLACK);
 VIDEO_SetNextFramebuffer(p);VIDEO_SetBlack(false);VIDEO_Flush();VIDEO_WaitVSync();VIDEO_WaitVSync();
 console_init(p,32,28,576,420,1280);initGX();
 printf("\x1b[2;0H  PRUEBA SDHC / LIBFAT / 4 GiB\n\n");fflush(stdout);present();
 const char* base=cane_mount();
 check(base!=nullptr,"cane_mount / Splash PCBRX v17");
 if(base){
  printf("  %s\n",base);
  char cwd[192]={};getcwd(cwd,sizeof cwd);
  printf("  cwd %s\n",cwd);
#ifdef SAVE_TEST
  saveTest(base);
#else
  for(auto& f:files)check(sample(f),f.label);
  try {
   auto root=fs::path(base);
   check(fs::is_regular_file(root/"extraction_manifest.json"),"std::filesystem::is_regular_file");
   check(fs::is_directory(root/"save"),"std::filesystem::is_directory");
   std::ifstream f(root/"Worlds/Paris/Paris.brx",std::ios::binary);
   char hdr[8];
   check(f.read(hdr,8)&&!memcmp(hdr,"PCBR\x11\0\0\0",8),"std::ifstream PCBRX Paris");
   size_t count=0;
   for(auto& x:fs::recursive_directory_iterator(root))
     if(x.is_regular_file())++count;
   printf("  Archivos %u\n",(unsigned)count);
   check(count>=1521,"std::filesystem recursive scan");
  }catch(const std::exception& e){printf("  filesystem error: %.58s\n",e.what());}
 #endif
 }
 printf("\n  %d/%d\n\n",nok,total);fflush(stdout);present();
 while(SYS_MainLoop())present();
 return 0;
}


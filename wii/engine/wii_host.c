// Wii video, storage and presentation. The caller owns world updates and rendering.
#include <gccore.h>
#include <fat.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>
static u8 framebuffer[2][640*480*2] ATTRIBUTE_ALIGN(32);
static u8 gx_fifo[384*1024] ATTRIBUTE_ALIGN(32);
static GXRModeObj mode;
static unsigned page;
const char *cane_mount(void){
 static const char *roots[]={"sd:/apps/sly1","usb:/apps/sly1"};
 if(!fatInitDefault())return NULL;
 for(int i=0;i<2;i++){
  char path[96];snprintf(path,sizeof path,"%s/Worlds/Splash/Splash.brx",roots[i]);
  FILE *f=fopen(path,"rb");
  if(!f)continue;
  unsigned char header[8];int ok=fread(header,1,8,f)==8&&!memcmp(header,"PCBR\x11\0\0\0",8);
  fclose(f);
  if(ok&&chdir(roots[i])==0)return roots[i];
 }
 return NULL;
}
void cane_vi(void){
 VIDEO_Init();
 mode=TVNtsc480IntDf;
 mode.viTVMode=VI_TVMODE_NTSC_INT;mode.viWidth=mode.fbWidth=640;
 mode.viHeight=mode.efbHeight=mode.xfbHeight=480;
 mode.viXOrigin=(VI_MAX_WIDTH_NTSC-640)/2;
 mode.viYOrigin=(VI_MAX_HEIGHT_NTSC-480)/2;
 VIDEO_Configure(&mode);VIDEO_ClearFrameBuffer(&mode,MEM_K0_TO_K1(framebuffer[0]),COLOR_BLACK);
 VIDEO_SetNextFramebuffer(MEM_K0_TO_K1(framebuffer[0]));VIDEO_SetBlack(FALSE);VIDEO_Flush();VIDEO_WaitVSync();
 DCFlushRange(gx_fifo,sizeof(gx_fifo));GX_Init(MEM_K0_TO_K1(gx_fifo),sizeof(gx_fifo));
 GX_SetViewport(0,0,640,480,0,1);GX_SetScissor(0,0,640,480);
 GX_SetDispCopySrc(0,0,640,480);GX_SetDispCopyDst(640,480);
 GX_SetDispCopyYScale(1);GX_SetPixelFmt(GX_PF_RGB8_Z24,GX_ZC_LINEAR);
 GX_SetCopyFilter(0,mode.sample_pattern,1,mode.vfilter);
 GX_SetFieldMode(0,0);GX_SetDispCopyGamma(GX_GM_1_0);
 GX_SetCopyClear((GXColor){0,0,0,255},0xffffff);
 GX_CopyDisp(MEM_K0_TO_K1(framebuffer[1]),1);GX_DrawDone();
}
int cane_alive(void){return SYS_MainLoop();}
// Draw the next EFB while VI latches the previous XFB. Never submit over a
// pending page or copy to the buffer being scanned out. Keep GX_DrawDone:
// vertices, shadow maps and texture storage can be reused on return.
static void awaitPage(void){
 while(VIDEO_GetCurrentFramebuffer()!=VIDEO_GetNextFramebuffer())VIDEO_WaitVSync();
}
void cane_sync(void){GX_DrawDone();}
static char status_line[200];
void wii_status(const char* s){snprintf(status_line,sizeof(status_line),"%s",s);}
void cane_mark(const char* label){
 static unsigned counter;
 awaitPage();
 void *dst=MEM_K0_TO_K1(framebuffer[page^=1]);
 GX_CopyDisp(dst,1);GX_DrawDone();
 console_init(dst,16,32,608,416,1280);
 printf("\x1b[4;0H  Wii  %d    %s",++counter,label);fflush(stdout);
 VIDEO_SetNextFramebuffer(dst);VIDEO_Flush();VIDEO_WaitVSync();VIDEO_WaitVSync();
}
#ifdef SLY_PROFILER
#include "profiler.inc"
#endif
void wii_error(const char* s){
 awaitPage();
 void *dst=MEM_K0_TO_K1(framebuffer[page^=1]);
 GX_CopyDisp(dst,1);GX_DrawDone();
 VIDEO_ClearFrameBuffer(&mode,dst,COLOR_BLACK);
 console_init(dst,32,24,576,432,1280);
 VIDEO_SetNextFramebuffer(dst);VIDEO_Flush();VIDEO_WaitVSync();
 printf("\x1b[2;0HSLY RACCOON  /  ERROR DE CARGA\n\n%s\n",s);
 fflush(stdout);
 for(int i=0;i<520&&SYS_MainLoop();i++)VIDEO_WaitVSync();
}
void cane_flip(float r,float g,float b){
 awaitPage();
 void *dst=MEM_K0_TO_K1(framebuffer[page^=1]);
 GX_SetCopyClear((GXColor){r*255,g*255,b*255,255},0xffffff);
 GX_SetColorUpdate(1);GX_SetZMode(1,GX_LEQUAL,1);
 GX_CopyDisp(dst,1);GX_DrawDone();
 static unsigned count;
 if(status_line[0]&&((count++%120)<6)){
  console_init(dst,16,32,608,416,1280);
  printf("\x1b[19;0H%s",status_line);fflush(stdout);
 }
 VIDEO_SetNextFramebuffer(dst);VIDEO_Flush();
}

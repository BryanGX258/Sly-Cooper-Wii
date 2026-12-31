#include <gccore.h>
#include <ogc/audio.h>
#include <wiiuse/wpad.h>
#include <stdio.h>
#include <stdlib.h>
static u8 fb[640*480*2] ATTRIBUTE_ALIGN(32);
static GXRModeObj av;
static u8 fifo[262144] ATTRIBUTE_ALIGN(32),disp[2][640*480*2] ATTRIBUTE_ALIGN(32);
static u16 fontTex[640*480] ATTRIBUTE_ALIGN(32);
static int frame,freezeAt;
void console_stable(void){freezeAt=frame+5;}
void screen(void){
 VIDEO_Init();AUDIO_Init(NULL);AUDIO_SetDSPSampleRate(AI_SAMPLERATE_32KHZ);av=TVNtsc480IntDf;
 av.viTVMode=VI_TVMODE_NTSC_INT;
 av.efbHeight=av.xfbHeight=av.viHeight=480;
 av.fbWidth=av.viWidth=640;
 av.viXOrigin=(VI_MAX_WIDTH_NTSC-640)/2;
 av.viYOrigin=(VI_MAX_HEIGHT_NTSC-480)/2;
 void *ptr=MEM_K0_TO_K1(fb);
 VIDEO_Configure(&av);VIDEO_ClearFrameBuffer(&av,ptr,COLOR_BLACK);
 VIDEO_SetNextFramebuffer(ptr);VIDEO_SetBlack(FALSE);
 VIDEO_Flush();VIDEO_WaitVSync();VIDEO_WaitVSync();
 console_init(ptr,32,26,576,422,1280);
 
 DCFlushRange(fifo,sizeof(fifo));GX_Init(MEM_K0_TO_K1(fifo),sizeof(fifo));
 GX_SetCopyClear((GXColor){8,12,27,255},0xffffff);
 GX_SetViewport(0,0,640,480,0,1);GX_SetScissor(0,0,640,480);
 GX_SetDispCopyYScale(1);GX_SetDispCopySrc(0,0,640,480);GX_SetDispCopyDst(640,480);
 GX_SetCopyFilter(0,av.sample_pattern,1,av.vfilter);
 GX_SetFieldMode(GX_FALSE,GX_DISABLE);GX_SetPixelFmt(GX_PF_RGB8_Z24,GX_ZC_LINEAR);
}
static void reset_background(void){
 GX_SetCullMode(GX_CULL_NONE);GX_SetZMode(0,GX_ALWAYS,0);
 GX_ClearVtxDesc();GX_SetVtxDesc(GX_VA_POS,GX_DIRECT);GX_SetVtxDesc(GX_VA_TEX0,GX_DIRECT);
 GX_SetVtxAttrFmt(0,GX_VA_POS,GX_POS_XYZ,GX_F32,0);GX_SetVtxAttrFmt(0,GX_VA_TEX0,GX_TEX_ST,GX_F32,0);
 GX_SetNumChans(0);GX_SetNumTexGens(1);GX_SetNumTevStages(1);
 GX_SetTexCoordGen(GX_TEXCOORD0,GX_TG_MTX2x4,GX_TG_TEX0,GX_IDENTITY);
 GX_SetTevOrder(GX_TEVSTAGE0,GX_TEXCOORD0,GX_TEXMAP0,GX_COLORNULL);GX_SetTevOp(GX_TEVSTAGE0,GX_REPLACE);
 Mtx44 m;Mtx v;guOrtho(m,0,1,0,1,0,2);guMtxIdentity(v);
 GX_LoadProjectionMtx(m,GX_ORTHOGRAPHIC);GX_LoadPosMtxImm(v,GX_PNMTX0);GX_SetCurrentMtx(GX_PNMTX0);
}
extern int gx_bind(unsigned,unsigned);
static int padTex,lifeTex,coinTex;
void badges(int a,int b,int c){padTex=a;lifeTex=b;coinTex=c;}
static void atlas(int handle,float x,float y,float w,float h,float l,float t,float r,float b){
 if(!gx_bind(handle,0))return;
 GX_Begin(GX_QUADS,0,4);
 GX_Position3f32(x/640,y/480,0);GX_TexCoord2f32(l,t);
 GX_Position3f32((x+w)/640,y/480,0);GX_TexCoord2f32(r,t);
 GX_Position3f32((x+w)/640,(y+h)/480,0);GX_TexCoord2f32(r,b);
 GX_Position3f32(x/640,(y+h)/480,0);GX_TexCoord2f32(l,b);
 GX_End();
}
extern unsigned audio_level(void);
static float loud;
void wait_frame(void){
 if(frame%3==0){
  loud=loud*.55f+.45f*audio_level();
  int stable=freezeAt&&frame>=freezeAt;
  const int first=stable?404:0,last=stable?412:480;
  if(!stable)DCInvalidateRange(fb,sizeof(fb));
  unsigned i=first*640;
  for(int y=first;y<last;y+=4)for(int x=0;x<640;x+=4)for(int v=0;v<4;v++)for(int u=0;u<4;u++){
   const int xx=x+u,yy=y+v;u16 color=0x0864;
   if(xx>33&&xx<605&&yy>=36&&yy<=416)color=0x08c6;
   if(yy>37&&yy<91&&xx>=34&&xx<=604)color=0x09ca;
   if(yy>=36&&yy<39&&xx>=34&&xx<605)color=0x463f;
   if(yy>=120&&yy<312&&xx>=48&&xx<458&&((yy-120)/16)%2==1)color=0x1108;
   if(yy>=336&&yy<366&&xx>47&&xx<453)color=0x0969;
   if(xx>=54&&xx<441&&yy>404&&yy<=410&&xx%7<6)
    color=xx<54+(int)(loud/21)?0x366f:0x11ac;
   u8 l=fb[2*(yy*640+xx)];
   if(l>=64)color=yy<75?0xff96:yy>=336&&yy<369?0x774f:xx>=396&&yy>=101&&yy<296?0x576f:0xefff;
   fontTex[i++]=color;
  }
  DCStoreRange(fontTex+640*first,(last-first)*640*sizeof(u16));GX_InvalidateTexAll();
 }
 reset_background();
 GXTexObj t;
 GX_InitTexObj(&t,fontTex,640,480,GX_TF_RGB565,GX_CLAMP,GX_CLAMP,GX_FALSE);
 GX_SetBlendMode(GX_BM_NONE,GX_BL_ONE,GX_BL_ZERO,GX_LO_CLEAR);
 GX_LoadTexObj(&t,GX_TEXMAP0);
 GX_Begin(GX_QUADS,0,4);
 GX_Position3f32(0,0,0);GX_TexCoord2f32(0,0);
 GX_Position3f32(1,0,0);GX_TexCoord2f32(1,0);
 GX_Position3f32(1,1,0);GX_TexCoord2f32(1,1);
 GX_Position3f32(0,1,0);GX_TexCoord2f32(0,1);
 GX_End();
 if(padTex){
  GX_SetBlendMode(GX_BM_BLEND,GX_BL_SRCALPHA,GX_BL_INVSRCALPHA,GX_LO_CLEAR);
  atlas(lifeTex,491,108,72,49,0,.50f,92.f/512,.999f);
  atlas(coinTex,500,301,56,48,13.f/512,0,88.f/512,.99f);
  atlas(padTex,502,355,51,39,201.f/256,0,239.f/256,29.f/128);
 }
 extern void caption(void);
 if(padTex)caption();
 void *out=MEM_K0_TO_K1(disp[frame++&1]);
 GX_SetZMode(1,GX_LEQUAL,1);GX_CopyDisp(out,GX_TRUE);GX_DrawDone();VIDEO_SetNextFramebuffer(out);VIDEO_Flush();VIDEO_WaitVSync();
}
bool home_button(void){
 return !SYS_MainLoop();
}
void quit(void){SYS_ResetSystem(SYS_RETURNTOMENU,0,0);}

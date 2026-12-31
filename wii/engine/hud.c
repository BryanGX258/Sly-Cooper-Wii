#include <gccore.h>
extern int gx_gui_texture(unsigned handle,int point);
void hud_additive(void){GX_SetBlendMode(GX_BM_BLEND,GX_BL_SRCALPHA,GX_BL_ONE,GX_LO_CLEAR);}
void hud_depth(int enable){
 GX_SetViewport(0,0,640,480,0,enable==2?0.f:enable?.5f:1.f);
 GX_SetZMode(enable,GX_LESS,0);
}
static void textured(void){
 GX_SetTevOrder(0,GX_TEXCOORD0,GX_TEXMAP0,GX_COLOR0A0);
 GX_SetTevOp(0,GX_MODULATE);
}
void hud_bright(unsigned texture,const void *vertices){
 if(!gx_gui_texture(texture,0))return;
 textured();
 GX_SetTevColorOp(0,GX_TEV_ADD,GX_TB_ZERO,GX_CS_SCALE_2,GX_TRUE,GX_TEVPREV);
 const float *p=vertices;
 GX_Begin(GX_TRIANGLES,1,6);
 for(int i=0;i<6;i++,p+=9){
  GX_Position2f32(p[0],p[1]);GX_Color4u8(254,254,254,p[8]*255.f+.5f);GX_TexCoord2f32(p[3],p[4]);
 }
 GX_End();
}
extern void cane_gui_clip(int *);
static void drawArea(float x,float y,float right,float bottom){
 GX_Begin(GX_QUADS,1,4);
 GX_Position2f32(x,y);GX_Color4u8(255,255,255,255);GX_TexCoord2f32(0,0);
 GX_Position2f32(right,y);GX_Color4u8(255,255,255,255);GX_TexCoord2f32(1,0);
 GX_Position2f32(right,bottom);GX_Color4u8(255,255,255,255);GX_TexCoord2f32(1,1);
 GX_Position2f32(x,bottom);GX_Color4u8(255,255,255,255);GX_TexCoord2f32(0,1);
 GX_End();
}
static void plane(void){drawArea(0,0,640,480);}
// Scissor is set by PreTvContext. The near plane blocks everything except
// the far-depth aperture. Reserve the two extremes for coverage detection.
void hud_tv_plane(int mode){
 GX_SetViewport(0,0,640,480,mode==2?.015625f:mode==1?1.f:0,mode==2?.984375f:mode==1?1.f:0);
 GX_SetZMode(1,mode==2?GX_LEQUAL:GX_ALWAYS,1);
 GX_SetColorUpdate(mode==2);
 if(mode==0){
  GX_SetTevOrder(0,GX_TEXCOORDNULL,GX_TEXMAP_NULL,GX_COLOR0A0);GX_SetTevOp(0,GX_PASSCLR);
  plane();
 }
}
static u8 depths[640*480] ATTRIBUTE_ALIGN(32);
void hud_tv_seal(void){
 // A z8 copy can be sampled as intensity. Clear the TV-local Z rectangle
 // to far, then write near only where the speaker populated the Z buffer.
 // Copy only tiles covering the active aperture. GX samples one depth
 // texel per EFB pixel and scissoring still excludes the border tiles.
 int clip[4];cane_gui_clip(clip);
 int x=clip[0]&~7,y=(480-clip[1]-clip[3])&~3;
 int right=(clip[0]+clip[2]+7)&~7,bottom=(480-clip[1]+3)&~3;
 if(x<0||y<0||right>640||bottom>480||right<=x||bottom<=y){
  x=y=0;right=640;bottom=480;
 }
 const int w=right-x,h=bottom-y;
 GX_SetTexCopySrc(x,y,w,h);GX_SetTexCopyDst(w,h,GX_TF_Z8,GX_FALSE);
 GX_CopyTex(depths,GX_FALSE);GX_PixModeSync();GX_InvalidateTexAll();
 GX_SetColorUpdate(0);GX_SetZMode(1,GX_ALWAYS,1);
 GX_SetViewport(0,0,640,480,1,1);
 GX_SetTevOrder(0,GX_TEXCOORDNULL,GX_TEXMAP_NULL,GX_COLOR0A0);GX_SetTevOp(0,GX_PASSCLR);
 plane();
 GXTexObj z;
 GX_InitTexObj(&z,depths,w,h,GX_TF_I8,GX_CLAMP,GX_CLAMP,GX_FALSE);
 GX_InitTexObjLOD(&z,GX_NEAR,GX_NEAR,0,0,0,0,0,GX_ANISO_1);
 GX_LoadTexObj(&z,0);textured();
 GX_SetViewport(0,0,640,480,0,0);
 GX_SetZCompLoc(0);GX_SetAlphaCompare(GX_GREATER,0,GX_AOP_AND,GX_LESS,255);
 drawArea(x,y,right,bottom);
 GX_SetAlphaCompare(GX_ALWAYS,0,GX_AOP_AND,GX_ALWAYS,0);GX_SetZCompLoc(1);
 GX_SetColorUpdate(1);GX_SetViewport(0,0,640,480,0,1);
}


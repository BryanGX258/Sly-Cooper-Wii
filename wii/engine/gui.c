// Fixed-function equivalent of the engine's blot.vert + blot.frag on 640 x 480 GX.
#include <gccore.h>
#include <string.h>
#include <stdint.h>
extern int gx_gui_texture(unsigned handle,int point);
static int clip[4]={0,0,640,480};
void cane_gui_scissor(int x,int bottom,int w,int h){
 clip[0]=x;clip[1]=bottom;clip[2]=w;clip[3]=h;
 GX_SetScissor(x,480-bottom-h,w,h);
}
void cane_gui_clip(int *box){
 memcpy(box,clip,sizeof clip);
}
void cane_gui_begin(float width,float height){
 Mtx44 p;Mtx v;guOrtho(p,0,height,0,width,0,2);guMtxIdentity(v);
 GX_LoadProjectionMtx(p,GX_ORTHOGRAPHIC);GX_LoadPosMtxImm(v,GX_PNMTX0);GX_SetCurrentMtx(GX_PNMTX0);
 GX_SetCullMode(GX_CULL_NONE);GX_SetZMode(0,GX_ALWAYS,0);
 GX_SetBlendMode(GX_BM_BLEND,GX_BL_SRCALPHA,GX_BL_INVSRCALPHA,GX_LO_CLEAR);
 GX_SetColorUpdate(1);GX_SetAlphaCompare(GX_ALWAYS,0,GX_AOP_AND,GX_ALWAYS,0);
 GX_SetNumChans(1);GX_SetChanCtrl(GX_COLOR0A0,GX_DISABLE,GX_SRC_REG,GX_SRC_VTX,0,GX_DF_NONE,GX_AF_NONE);
 GX_SetNumTexGens(1);GX_SetNumTevStages(1);GX_SetNumIndStages(0);GX_SetTevDirect(GX_TEVSTAGE0);
 GX_SetTexCoordGen(GX_TEXCOORD0,GX_TG_MTX2x4,GX_TG_TEX0,GX_IDENTITY);
 GX_ClearVtxDesc();GX_SetVtxDesc(GX_VA_POS,GX_DIRECT);GX_SetVtxDesc(GX_VA_CLR0,GX_DIRECT);GX_SetVtxDesc(GX_VA_TEX0,GX_DIRECT);
 GX_SetVtxAttrFmt(GX_VTXFMT1,GX_VA_POS,GX_POS_XY,GX_F32,0);
 GX_SetVtxAttrFmt(GX_VTXFMT1,GX_VA_CLR0,GX_CLR_RGBA,GX_RGBA8,0);
 GX_SetVtxAttrFmt(GX_VTXFMT1,GX_VA_TEX0,GX_TEX_ST,GX_F32,0);
}
void cane_gui_end(void){
 GX_SetBlendMode(GX_BM_NONE,GX_BL_ONE,GX_BL_ZERO,GX_LO_CLEAR);
 GX_SetZMode(1,GX_LEQUAL,1);
}
static inline u8 channel(float f){return f>=1.f?255:f>0.f?(u8)(255.f*f+.5f):0;}
// Draw one transmitter's black distortion points with one GX primitive.
// Input is {x,y,u,v} per point. Reproduce rect()'s two triangle order.
void cane_tv_dots(const void* points,unsigned count,float side){
 if(!count||count>57*5)return;
 GX_SetTevOrder(GX_TEVSTAGE0,GX_TEXCOORDNULL,GX_TEXMAP_NULL,GX_COLOR0A0);
 GX_SetTevOp(GX_TEVSTAGE0,GX_PASSCLR);
 GX_Begin(GX_TRIANGLES,GX_VTXFMT1,6*count);
 const u8* src=points;
 for(unsigned i=0;i<count;++i,src+=16){
  float p[2];memcpy(p,src,sizeof p);
  float x=p[0]-side*.5f,y=p[1]-side*.5f,r=x+side,b=y+side;
#define TV_DOT(X,Y,U,V) GX_Position2f32(X,Y); GX_Color1u32(0x000000ff); GX_TexCoord2f32(U,V)
  TV_DOT(x,y,0,0);TV_DOT(r,y,1,0);TV_DOT(r,b,1,1);
  TV_DOT(x,y,0,0);TV_DOT(r,b,1,1);TV_DOT(x,b,0,1);
#undef TV_DOT
 }
 GX_End();
}
void cane_gui_triangles(unsigned tex,int point,const void *data,unsigned count){
 if(!count||count%3)return;
 if(tex){
  if(!gx_gui_texture(tex,point))return;
  GX_SetTevOrder(GX_TEVSTAGE0,GX_TEXCOORD0,GX_TEXMAP0,GX_COLOR0A0);
  GX_SetTevOp(GX_TEVSTAGE0,GX_MODULATE);
 }else{
  GX_SetTevOrder(GX_TEVSTAGE0,GX_TEXCOORDNULL,GX_TEXMAP_NULL,GX_COLOR0A0);
  GX_SetTevOp(GX_TEVSTAGE0,GX_PASSCLR);
 }
 const u8 *src=data;
 while(count){
  unsigned n=count>65535?65535:count;count-=n;
  GX_Begin(GX_TRIANGLES,GX_VTXFMT1,n);
  while(n--){
   float a[9];memcpy(a,src,sizeof a);src+=sizeof a;
   GX_Position2f32(a[0],a[1]);
   GX_Color4u8(channel(a[5]),channel(a[6]),channel(a[7]),channel(a[8]));
   GX_TexCoord2f32(a[3],a[4]);
  }
  GX_End();
 }
}


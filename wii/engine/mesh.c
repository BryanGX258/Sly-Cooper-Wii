// One-way diffuse path for a PCBRX SUBGLOB. libogc uploads matrices by row.
#include <gccore.h>
#include <stdint.h>
#include <string.h>
extern int gx_bind(unsigned,unsigned);
void cane_mesh_begin(const float *p){
 Mtx44 proj;
 for(unsigned i=0;i<4;i++)for(unsigned j=0;j<4;j++)
  proj[i][j]=(i==2?.5f*(p[4*j+2]-p[4*j+3]):p[4*j+i]);
 GX_LoadProjectionMtx(proj,p[15]==0?GX_PERSPECTIVE:GX_ORTHOGRAPHIC);
 GX_SetCurrentMtx(GX_PNMTX0);
 GX_SetNumChans(1);GX_SetChanCtrl(GX_COLOR0A0,GX_DISABLE,GX_SRC_REG,GX_SRC_VTX,0,GX_DF_NONE,GX_AF_NONE);
 GX_SetNumTexGens(1);GX_SetNumTevStages(1);GX_SetNumIndStages(0);GX_SetTevDirect(GX_TEVSTAGE0);
 GX_SetTexCoordGen(GX_TEXCOORD0,GX_TG_MTX2x4,GX_TG_TEX0,GX_IDENTITY);
 GX_SetTevOrder(GX_TEVSTAGE0,GX_TEXCOORD0,GX_TEXMAP0,GX_COLOR0A0);GX_SetTevOp(GX_TEVSTAGE0,GX_MODULATE);
 GX_ClearVtxDesc();GX_SetVtxDesc(GX_VA_POS,GX_DIRECT);GX_SetVtxDesc(GX_VA_CLR0,GX_DIRECT);GX_SetVtxDesc(GX_VA_TEX0,GX_DIRECT);
 GX_SetVtxAttrFmt(2,GX_VA_POS,GX_POS_XYZ,GX_F32,0);GX_SetVtxAttrFmt(2,GX_VA_CLR0,GX_CLR_RGBA,GX_RGBA8,0);
 GX_SetVtxAttrFmt(2,GX_VA_TEX0,GX_TEX_ST,GX_F32,0);
}
static inline u8 shade(float f){return f>=1.f?255:f>0.f?(u8)(255.f*f+.5f):0;}
int cane_mesh_draw(unsigned tex,const float *mv,const void *vertices,const void *triangles,
 unsigned count,float darken,float alpha,float cutoff,int blend,int twoSided,float u,float v){
 if(!count||count%3||!gx_bind(tex,0))return 0;
 Mtx mat;
 for(int i=0;i<3;i++)for(int j=0;j<4;j++)mat[i][j]=mv[4*j+i];
 GX_LoadPosMtxImm(mat,GX_PNMTX0);GX_SetCullMode(twoSided?GX_CULL_NONE:GX_CULL_BACK);
 GX_SetZMode(1,GX_LEQUAL,!blend);GX_SetZCompLoc(cutoff<=0);
 GX_SetAlphaCompare(GX_GEQUAL,shade(cutoff),GX_AOP_AND,GX_ALWAYS,0);
 GX_SetBlendMode(blend?GX_BM_BLEND:GX_BM_NONE,GX_BL_SRCALPHA,GX_BL_INVSRCALPHA,GX_LO_CLEAR);
 const u8 *t=triangles,*base=vertices;
 while(count){
  unsigned n=count>65535?65535:count;count-=n;
  GX_Begin(GX_TRIANGLES,2,n);
  while(n--){
   u16 idx;float f[12];memcpy(&idx,t,2);t+=2;
   memcpy(f,base+(size_t)idx*80,sizeof f);
   GX_Position3f32(f[0],f[1],f[2]);
   GX_Color4u8(shade(f[6]*darken),shade(f[7]*darken),shade(f[8]*darken),shade(f[9]*alpha));
   GX_TexCoord2f32(f[10]+u,f[11]+v);
  }
  GX_End();
 }
 return 1;
}
void cane_mesh_end(void){
 GX_SetZCompLoc(1);GX_SetZMode(1,GX_LEQUAL,1);GX_SetAlphaCompare(GX_ALWAYS,0,GX_AOP_AND,GX_ALWAYS,0);
 GX_SetCullMode(GX_CULL_NONE);
}


// Fixed function equivalents for ProjectCane world pass. Vertex data belongs to the CPU.
#include <gccore.h>
#include <limits.h>
#include <math.h>
#include <stddef.h>
#include <stdlib.h>
#include <string.h>
extern int gx_bind(unsigned,unsigned);
extern int gx_repoint(unsigned,unsigned,unsigned);
extern void cane_mesh_begin(const float*);
typedef struct {float x,y,z,u,v;u32 surface,spec;} RasterPoint;
static unsigned char masks[8][128*128] ATTRIBUTE_ALIGN(32);
static GXTexObj masktex[8];
unsigned cane_shadow(unsigned i,const unsigned char* coverage){
 if(i>=8)return 0;
 unsigned char* d=masks[i];
 for(int y=0;y<128;y+=4)for(int x=0;x<128;x+=8)
  for(int v=0;v<4;v++){memcpy(d,coverage+128*(y+v)+x,8);d+=8;}
 DCStoreRange(masks[i],128*128);
 GX_InitTexObj(masktex+i,masks[i],128,128,GX_TF_I8,GX_CLAMP,GX_CLAMP,0);
 GX_InvalidateTexAll();
 return 0x80000000u+i;
}
static int bind(unsigned id,int slot){
 if(id>=0x80000000u&&id<0x80000008u){GX_LoadTexObj(masktex+(id&7),slot);return 1;}
 return gx_bind(id,slot);
}
void cane_blend(int mode){
 GX_SetBlendMode(mode?GX_BM_BLEND:GX_BM_NONE,mode==4?GX_BL_DSTCLR:mode==5?GX_BL_ZERO:GX_BL_SRCALPHA,
   mode==4?GX_BL_ONE:mode==2?GX_BL_ONE:mode==5?GX_BL_INVSRCALPHA:GX_BL_INVSRCALPHA,GX_LO_CLEAR);
}
static int lastMix,lastFog,lastMode,lastDepth,lastCutoff;
static unsigned lastTex[3];
static int usingIndex;
static RasterPoint *arrayBase;
static void selectIndices(int indexed){
 if(usingIndex==indexed)return;
 usingIndex=indexed;
 unsigned mode=indexed?GX_INDEX16:GX_DIRECT;
 GX_SetVtxDesc(GX_VA_POS,mode);GX_SetVtxDesc(GX_VA_CLR0,mode);
 GX_SetVtxDesc(GX_VA_CLR1,mode);GX_SetVtxDesc(GX_VA_TEX0,mode);
}
#include "gxlist.inc"
void cane_page_start(void){begin_index_lists();GX_InvVtxCache();}
// Pages live through GX_DrawDone. Bind the four arrays once per page,
// then supply four identical indices for each vertex in the original order.
void cane_indexed(RasterPoint* page,unsigned start,const u16* ix,unsigned n,unsigned dirty){
 if(dirty){
  // Adjacent 28-byte vertex arrays can share a cache line.
  DCStoreRange(page+start,dirty*sizeof(RasterPoint));
  GX_InvVtxCache();
 }
 selectIndices(1);
 if(arrayBase!=page){
  arrayBase=page;
  GX_SetArray(GX_VA_POS,&page->x,sizeof(RasterPoint));
  GX_SetArray(GX_VA_CLR0,&page->surface,sizeof(RasterPoint));
  GX_SetArray(GX_VA_CLR1,&page->spec,sizeof(RasterPoint));
  GX_SetArray(GX_VA_TEX0,&page->u,sizeof(RasterPoint));
 }
 if(emit_index_list(ix,start,n))return;
 while(n){
  unsigned count=n>65535?65535:n;
  GX_Begin(GX_TRIANGLES,2,count);
  for(unsigned i=0;i<count;++i){
   unsigned v=(start+*ix++)*0x10001u;
   wgPipe->U32=v;wgPipe->U32=v;
  }
  GX_End();n-=count;
 }
}
void cane_view(const float *proj,const float *view){
 lastMix=lastFog=lastMode=lastDepth=-1;
 lastCutoff=INT_MIN;
 memset(lastTex,0,sizeof(lastTex));
 cane_mesh_begin(proj);usingIndex=0;arrayBase=NULL;
 Mtx v;
 for(int i=0;i<3;i++)for(int j=0;j<4;j++)v[i][j]=view[j*4+i];
 GX_LoadPosMtxImm(v,GX_PNMTX0);
 GX_SetVtxDesc(GX_VA_CLR1,GX_DIRECT);
 GX_SetVtxAttrFmt(2,GX_VA_CLR1,GX_CLR_RGBA,GX_RGBA8,0);
 GX_SetNumChans(2);
 GX_SetChanCtrl(GX_COLOR1A1,GX_DISABLE,GX_SRC_REG,GX_SRC_VTX,0,GX_DF_NONE,GX_AF_NONE);
 GX_SetTevSwapModeTable(GX_TEV_SWAP1,GX_CH_RED,GX_CH_RED,GX_CH_RED,GX_CH_ALPHA);
 GX_SetTevSwapModeTable(GX_TEV_SWAP2,GX_CH_GREEN,GX_CH_GREEN,GX_CH_GREEN,GX_CH_ALPHA);
 GX_SetTevSwapModeTable(GX_TEV_SWAP3,GX_CH_ALPHA,GX_CH_ALPHA,GX_CH_ALPHA,GX_CH_ALPHA);
 GX_SetLineWidth(7,GX_TO_ZERO);
}
static int slotBind(unsigned id,unsigned slot){
 if(id==0)return 0;
 if(lastTex[slot]==id)return 1;
 if(!gx_repoint(lastTex[slot],id,slot)&&!bind(id,slot))return 0;
 lastTex[slot]=id;return 1;
}
static void stage(int i,int map,int channel,int swap,int op){
 GX_SetTevOrder(i,map<0?GX_TEXCOORDNULL:GX_TEXCOORD0,map<0?GX_TEXMAP_NULL:map,channel);
 GX_SetTevDirect(i);
 GX_SetTevSwapMode(i,swap,GX_TEV_SWAP0);
 if(op==3)GX_SetTevColorIn(i,GX_CC_CPREV,GX_CC_C0,GX_CC_RASC,GX_CC_ZERO);
 else if(op==4)GX_SetTevColorIn(i,GX_CC_ZERO,GX_CC_TEXA,GX_CC_RASA,GX_CC_ZERO);
 else if(map<0)GX_SetTevColorIn(i,GX_CC_ZERO,GX_CC_ZERO,GX_CC_ZERO,GX_CC_RASC);
 else GX_SetTevColorIn(i,GX_CC_ZERO,GX_CC_TEXC,GX_CC_RASC,i?GX_CC_CPREV:GX_CC_ZERO);
 if(i)GX_SetTevAlphaIn(i,GX_CA_ZERO,GX_CA_ZERO,GX_CA_ZERO,GX_CA_APREV);
 else if(map<0)GX_SetTevAlphaIn(i,GX_CA_ZERO,GX_CA_ZERO,GX_CA_ZERO,GX_CA_RASA);
 else GX_SetTevAlphaIn(i,GX_CA_ZERO,GX_CA_TEXA,GX_CA_RASA,GX_CA_ZERO);
 GX_SetTevColorOp(i,GX_TEV_ADD,GX_TB_ZERO,GX_CS_SCALE_1,1,GX_TEVPREV);
 GX_SetTevAlphaOp(i,GX_TEV_ADD,GX_TB_ZERO,GX_CS_SCALE_1,1,GX_TEVPREV);
}
void cane_pass(unsigned mid,unsigned low,unsigned high,int mode,int zwrite,int ztest,int cutoff,u32 fog,int behind){
 int texture=slotBind(mid,0);
 int mix=texture&&low&&high&&slotBind(low,1)&&slotBind(high,2);
 int key=texture+2*mix+4*(mode==4);
 if(lastMix!=key||lastFog!=(int)fog){
 lastMix=key;lastFog=fog;
 stage(0,texture?0:-1,GX_COLOR0A0,mix?GX_TEV_SWAP2:GX_TEV_SWAP0,mode==4?4:0);
 int count=1;
 if(mix){stage(1,1,GX_COLOR0A0,GX_TEV_SWAP1,1);stage(2,2,GX_COLOR1A1,GX_TEV_SWAP0,1);count=3;}
 if(fog){
  GX_SetTevColor(GX_TEVREG0,(GXColor){fog>>24,fog>>16,fog>>8,255});
  stage(count++,-1,GX_COLOR1A1,GX_TEV_SWAP3,3);
 }
 GX_SetNumTevStages(count);
 }
 // Only consecutive batches in this view share depth and alpha registers.
 const int depth=!!ztest | (!!behind<<1) | (!!zwrite<<2);
 if(lastDepth!=depth){
  GX_SetZMode(ztest,behind?GX_EQUAL:GX_LEQUAL,zwrite);
  lastDepth=depth;
 }
 if(lastCutoff!=cutoff){
  if(lastCutoff==INT_MIN || (lastCutoff==0)!=(cutoff==0))GX_SetZCompLoc(cutoff==0);
  GX_SetAlphaCompare(cutoff<0?GX_LESS:GX_GEQUAL,abs(cutoff),GX_AOP_AND,GX_ALWAYS,0);
  lastCutoff=cutoff;
 }
 if(lastMode!=mode){GX_SetCullMode(GX_CULL_NONE);cane_blend(mode);lastMode=mode;}
}
static inline __attribute__((always_inline)) void emitPoint(const RasterPoint* a){
#if defined(HW_RVL) && !defined(CANE_SCALAR_FIFO)
 // Same GQR0 F32 transfer as libogc GX_LoadPosMtxImm. Load XY and ST in
 // pairs, keeping both RGBA8 words in integer registers for all bit patterns.
 // GX_DIRECT consumes XYZ, CLR0, CLR1, ST in that order, 28 bytes total.
 _Static_assert(sizeof(RasterPoint)==28 && offsetof(RasterPoint,z)==8 &&
                offsetof(RasterPoint,u)==12 && offsetof(RasterPoint,surface)==20 &&
                offsetof(RasterPoint,spec)==24, "unexpected GX point layout");
 float xy,st;
 u32 z,clr0,clr1;
 __asm__ volatile(
  "psq_l %[xy],0(%[src]),0,0\n\t"
  "lwz %[z],8(%[src])\n\t"
  "psq_l %[st],12(%[src]),0,0\n\t"
  "lwz %[c0],20(%[src])\n\t"
  "lwz %[c1],24(%[src])\n\t"
  "psq_st %[xy],0(%[fifo]),0,0\n\t"
  "stw %[z],0(%[fifo])\n\t"
  "stw %[c0],0(%[fifo])\n\t"
  "stw %[c1],0(%[fifo])\n\t"
  "psq_st %[st],0(%[fifo]),0,0"
  : [xy]"=&f"(xy),[st]"=&f"(st),[z]"=&r"(z),[c0]"=&r"(clr0),[c1]"=&r"(clr1)
  : [src]"b"(a),[fifo]"b"(wgPipe) : "memory");
#else
 GX_Position3f32(a->x,a->y,a->z);
 GX_Color1u32(a->surface);GX_Color1u32(a->spec);
 GX_TexCoord2f32(a->u,a->v);
#endif
}
void cane_batch(const RasterPoint* p,const unsigned short* ix,unsigned n,int kind){
 selectIndices(0);
 int prim=kind==1?GX_LINES:kind==2?GX_TRIANGLESTRIP:GX_TRIANGLES;
 while(n){
  unsigned count=n>65535?(kind?65534:65535):n;
  GX_Begin(prim,2,count);
  if(ix){
   // Read the next two indices together before the first FIFO store.
   unsigned j=0;
   for(;j+1<count;j+=2){
    const RasterPoint *a=p+ix[j],*b=p+ix[j+1];
    emitPoint(a);
    emitPoint(b);
   }
   if(j<count)emitPoint(p+ix[j]);
  }else{
   for(unsigned j=0;j<count;j++)emitPoint(p+j);
  }
  GX_End();
  // Restart a split strip with the last two vertices of the previous
  // (even-length) chunk, preserving both seam triangles and winding.
  unsigned step=kind==2 && n>count?count-2:count;
  n-=step;
  if(ix)ix+=step;else p+=step;
 }
}
void cane_restore(void){
 selectIndices(0);
 GX_SetTevSwapMode(0,0,0);GX_SetNumTevStages(1);
 GX_SetZCompLoc(1);GX_SetZMode(1,GX_LEQUAL,1);GX_SetAlphaCompare(GX_ALWAYS,0,GX_AOP_AND,GX_ALWAYS,0);
 cane_blend(0);
}


// Low-level texture backend. Handles use 1-based indexes, zero means no texture.
#include <gccore.h>
#include <stdlib.h>
#include <malloc.h>
#include <string.h>
#define POOL_BYTES (24*1024*1024)
#define MAX_TEX 4096
static GXTexObj textures[MAX_TEX] ATTRIBUTE_ALIGN(32);
// Within a view a slot that keeps the same complete sampling state
// needs only the new GX BP texture address. GUI and shadow binds are
// not interchangeable with world textures. Only slots 0..2 are used.
struct SlotLayout { u32 sample,address; };
static struct SlotLayout layouts[MAX_TEX];
static unsigned valid;
int gx_repoint(unsigned from,unsigned to,unsigned slot){
 if(!from||!to||from>valid||to>valid||slot>=3)return 0;
 const struct SlotLayout* a=&layouts[from-1];
 const struct SlotLayout* b=&layouts[to-1];
 if(!b->sample||a->sample!=b->sample)return 0;
 wgPipe->U8=0x61;
 wgPipe->U32=((0x94u+slot)<<24)|b->address;
 return 1;
}
static unsigned char *pool;
// Each block owns complete GX textures. It is safe to reuse only after DrawDone.
extern void* wii_pixels(void*,unsigned) __attribute__((weak));
extern void wii_free(void*) __attribute__((weak));
static unsigned char* blocks[MAX_TEX];
static unsigned blockCount,remaining,used,allocated;
extern void gx_bake_release(void) __attribute__((weak));
void gx_release(void){
 if(gx_bake_release)gx_bake_release();
 if(valid)GX_DrawDone();
 if(wii_free && wii_pixels){
  while(blockCount)wii_free(blocks[--blockCount]);
  remaining=allocated=0;pool=NULL;
 }
 valid=used=0;
}

unsigned gx_bytes(void){return used;}
int gx_mem2(void){return ((u32)pool>>28)==9;}
static unsigned serial;
unsigned gx_world_serial(void){return serial;}
int gx_level(unsigned demand){
 ++serial;
 if(demand>POOL_BYTES)return 0;
 gx_release();
 if(wii_pixels&&wii_free){
  allocated=demand;GX_InvalidateTexAll();return 1;
 }
 if(!pool){
  u32 low=((u32)SYS_GetArena2Lo()+31u)&~31u,high=(u32)SYS_GetArena2Hi();
  if(high>=low&&high-low>=POOL_BYTES){
   pool=(unsigned char*)low;
   SYS_SetArena2Lo((void*)(low+POOL_BYTES));allocated=POOL_BYTES;
  }
 }
 if(allocated<demand){
  if(pool&&!gx_mem2())free(pool);
  pool=memalign(32,demand);allocated=pool?demand:0;
 }
 used=0;valid=0;
 GX_InvalidateTexAll();
 return pool!=NULL;
}
int gx_bind(unsigned handle,unsigned unit){
 if(handle==0||handle>valid||unit>=8)return 0;
 GX_LoadTexObj(textures+handle-1,unit);return 1;
}
int gx_gui_texture(unsigned handle,int point){
 if(!handle||handle>valid)return 0;
 GXTexObj t=textures[handle-1];
 if(point)GX_InitTexObjLOD(&t,GX_NEAR,GX_NEAR,0,0,0,GX_FALSE,GX_FALSE,GX_ANISO_1);
 GX_LoadTexObj(&t,GX_TEXMAP0);return 1;
}
static u8 pairs(u8 v){return (v>>6)|((v>>2)&12)|((v<<2)&48)|(v<<6);}
static void cmpr(u8 *dst,const u8 *src,int w,int h){
 // PC DXT1 is raster-ordered. GX CMPR groups four blocks in each 8x8 macro-tile.
 int nx=(w+3)>>2,ny=(h+3)>>2;
 for(int by=0;by<ny;by+=2)for(int bx=0;bx<nx;bx+=2)
 for(int j=0;j<2;j++)for(int i=0;i<2;i++){
  if(bx+i>=nx||by+j>=ny){memset(dst,0,8);dst+=8;continue;}
  const u8 *p=src+((by+j)*nx+bx+i)*8;
  dst[0]=p[1];dst[1]=p[0];dst[2]=p[3];dst[3]=p[2];
  for(int l=4;l<8;l++)dst[l]=pairs(p[l]);
  dst+=8;
 }
}
static void unpack565(const u8* p,u8 *rgb){
 unsigned c=p[0]+256*p[1],r=c>>11,g=(c>>5)&63,b=c&31;
 rgb[0]=(r<<3)|(r>>2);rgb[1]=(g<<2)|(g>>4);rgb[2]=(b<<3)|(b>>2);
}
static void rgba(u8 *d,const u8 *p,int w,int h,int bc3){
 for(int y=0;y<h;y+=4)for(int x=0;x<w;x+=4){
  const u8 *block=p+((y/4)*((w+3)/4)+x/4)*16;
  u8 alpha[8],colors[4][3];
  if(bc3){
   alpha[0]=block[0];alpha[1]=block[1];alpha[6]=0;alpha[7]=255;
   int n=alpha[0]>alpha[1]?7:5;
   for(int k=1;k<n;k++)alpha[k+1]=((n-k)*alpha[0]+k*alpha[1])/n;
   unpack565(block+8,colors[0]);unpack565(block+10,colors[1]);
   for(int k=0;k<3;k++){
    colors[2][k]=(2*colors[0][k]+colors[1][k])/3;
    colors[3][k]=(colors[0][k]+2*colors[1][k])/3;
   }
  }
  for(int t=0;t<16;t++){
   int u=t%4,v=t/4;
   const u8 *rgb;u8 a;
   if(bc3){
    int sh=t*3,k=2+(sh>>3);
    a=alpha[((block[k]+256*block[k+1])>>(sh&7))&7];
    rgb=colors[(block[12+v]>>(2*u))&3];
   }else{
    int sx=x+u<w?x+u:w-1,sy=y+v<h?y+v:h-1;
    rgb=p+4*(sy*w+sx);a=rgb[3];
   }
   d[2*t]=a;d[2*t+1]=rgb[0];d[32+2*t]=rgb[1];d[33+2*t]=rgb[2];
  }
  d+=64;
 }
}
unsigned gx_size(unsigned w,unsigned h,unsigned fmt){
 return fmt==1?((w+7)/8)*((h+7)/8)*32:((w+3)/4)*((h+3)/4)*64;
}
unsigned gx_put(const u8 *src,unsigned w,unsigned h,unsigned fmt,unsigned flags){
 unsigned n=gx_size(w,h,fmt);
 if(!w||!h||fmt>2||valid>=MAX_TEX||n>allocated-used)return 0;
 u8* gpu;
 if(wii_pixels&&wii_free){
  if(n>remaining){
   unsigned sz=n>65536?n:65536;
   if(sz>allocated-used)sz=allocated-used;
   unsigned char* b=wii_pixels(NULL,sz);
   if(!b && sz!=n){sz=n;b=wii_pixels(NULL,n);}
   if(!b)return 0;
   blocks[blockCount++]=b;pool=b;remaining=sz;
  }
  gpu=pool;pool+=n;remaining-=n;
 }else{
  if(!pool)return 0;
  gpu=pool+used;
 }
 used+=n;
 if(fmt==1)cmpr(gpu,src,w,h);else rgba(gpu,src,w,h,fmt==2);
 DCStoreRange(gpu,n);
 GXTexObj* t=&textures[valid++];
 const unsigned clampX=(flags&1)||(w&(w-1)),clampY=(flags&2)||(h&(h-1));
 layouts[valid-1].sample=w&&h&&w<=1024&&h<=1024 ?
  w|(h<<11)|((fmt==1)<<22)|(clampX<<23)|(clampY<<24):0;
 layouts[valid-1].address=MEM_VIRTUAL_TO_PHYSICAL(gpu)>>5;
 GX_InitTexObj(t,gpu,w,h,fmt==1?GX_TF_CMPR:GX_TF_RGBA8,clampX?GX_CLAMP:GX_REPEAT,clampY?GX_CLAMP:GX_REPEAT,GX_FALSE);
 GX_InitTexObjLOD(t,GX_LINEAR,GX_LINEAR,0,0,0,GX_FALSE,GX_FALSE,GX_ANISO_1);
 return valid;
}

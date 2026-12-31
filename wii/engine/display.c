// All 17 streams of SCES-50917 use 640x480 4:2:0. The Wii VI accepts
// packed 4:2:2, so no intermediate RGB conversion or resolution reduction is needed.
#include <gccore.h>
#include <malloc.h>
static u8 *pictures;
static void *previous;
static unsigned frame;
int movie_begin(void){
 if(pictures)return 0;
 pictures=memalign(32,640*480*4);
 if(!pictures)return 0;
 previous=VIDEO_GetNextFramebuffer();frame=0;return 1;
}
void movie_end(void){
 if(!pictures)return;
 if(previous){
  VIDEO_SetNextFramebuffer(previous);VIDEO_Flush();
  VIDEO_WaitVSync();VIDEO_WaitVSync();
 }
 free(pictures);pictures=NULL;
}
int movie_pack(u32 *dest,u8 *const *planes,unsigned w,unsigned h){
 if(!planes||!dest||w!=640||h!=480)return 0;
 for(unsigned row=0;row<480;row++){
  const u8 *y=planes[0]+row*640,*u=planes[1]+(row/2)*320,*v=planes[2]+(row/2)*320;
  for(int i=0;i<320;i++)*dest++=((u32)y[2*i]<<24)|((u32)u[i]<<16)|((u32)y[2*i+1]<<8)|v[i];
 }
 return 1;
}
int movie_draw(u8 *const *planes,unsigned w,unsigned h){
 if(!pictures)return 0;
 void *p=pictures+((frame++&1)*640*480*2);
 if(!movie_pack(p,planes,w,h))return 0;
 DCStoreRange(p,640*480*2);
 VIDEO_SetNextFramebuffer(MEM_K0_TO_K1(p));VIDEO_Flush();VIDEO_WaitVSync();
 return 1;
}

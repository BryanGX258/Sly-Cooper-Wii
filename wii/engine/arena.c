// Use a single MEM2 arena for the variable per-level texture block and large C++ objects.
#include <gccore.h>
#include <ogc/lwp_heap.h>
#include <ogc/mutex.h>
#include <malloc.h>
#include <stdlib.h>
#include <stdint.h>
static heap_cntrl arena;
static mutex_t guard;
static unsigned start,end,used;
unsigned wii_mem2_used(void){return used;}
void wii_arena_open(void){
 if(start)return;
 unsigned lo=((unsigned)SYS_GetArena2Lo()+31)&~31u;
 unsigned hi=((unsigned)SYS_GetArena2Hi())&~31u;
 if(hi<lo+0x400000||LWP_MutexInit(&guard,true))return;
 // Allow space for peripherals and storage drivers that use Arena2 directly.
 hi-=0x100000;
 SYS_SetArena2Lo((void*)hi);
 if(__lwp_heap_init(&arena,(void*)lo,hi-lo,32)){start=lo;end=hi;}
}
static void* mem2_alloc(size_t n){
 if(!start||n>end-start-64)return NULL;
 LWP_MutexLock(guard);
 void* ptr=__lwp_heap_allocate(&arena,n+40);
 if(ptr)used+=n;
 LWP_MutexUnlock(guard);
 if(!ptr)return NULL;
 void **p=(void**)(((uintptr_t)ptr+39)&~31u);
 ((unsigned*)p)[-2]=n;
 p[-1]=ptr;
 return p;
}
void* wii_alloc(size_t n){
 void* p=NULL;
 if(n>=512)p=mem2_alloc(n);
 if(!p)p=malloc(n?n:1);
 if(!p&&n<512)p=mem2_alloc(n);
 return p;
}
void wii_free(void* p){
 if(!p)return;
 if((uintptr_t)p>=start&&(uintptr_t)p<end){
  LWP_MutexLock(guard);used-=((unsigned*)p)[-2];__lwp_heap_free(&arena,((void**)p)[-1]);LWP_MutexUnlock(guard);
 }else free(p);
}
// Optional pages for immutable vertex lighting. Keep room for streaming and effects.
void* wii_bake_alloc(unsigned n){
 if(!start||n+used+5*1024*1024u>end-start)return NULL;
 return mem2_alloc(n);
}
void* wii_pixels(void* old,unsigned n){
 if(old)wii_free(old);
 if(!n)n=32;
 void* p=mem2_alloc(n);
 return p?p:memalign(32,n);
}


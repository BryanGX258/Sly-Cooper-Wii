// Test build only. Sample the guest program counter on retrace, while the
// engine is running. Code and results are excluded from normal builds.
#include <tuxedo/thread.h>
static KThread* watch;
static volatile unsigned samples[16],samplecount,armed;
static void tick_qa(u32 retrace){
 if(!armed)return;
 unsigned pc=watch->ctx.pc;
 samples[samplecount%16]=pc;
 ++samplecount;
}
static void* report_qa(void* arg){
 while(1){
  usleep(100000);
  if(samplecount>300&&armed){
   armed=0;
   char msg[220],*p=msg;
   for(unsigned i=0;i<16;i++)p+=sprintf(p,"%08x%c",samples[i],i%4==3?10:32);
   FILE* trace=fopen("sd:/apps/sly1/stuck.txt","w");if(trace){fprintf(trace,"SlyWatchSample%08x %s",watch->ctx.lr,msg);fclose(trace);}
   void* dst=MEM_K0_TO_K1(framebuffer[page^=1]);
   VIDEO_ClearFrameBuffer(&mode,dst,COLOR_BLACK);
   console_init(dst,16,32,608,416,1280);
   printf("\\x1b[4;0H samples %08x\\n%s",watch->ctx.lr,msg);fflush(stdout);
   for(int i=0;i<4;++i){VIDEO_SetNextFramebuffer(dst);VIDEO_Flush();VIDEO_WaitVSync();}
  }
 }
 return NULL;
}
void watchdog_qa(void){
 static lwp_t key=LWP_THREAD_NULL;
 if(key==LWP_THREAD_NULL){
  watch=KThreadGetSelf();
  LWP_CreateThread(&key,report_qa,NULL,NULL,24576,116);
  VIDEO_SetPostRetraceCallback(tick_qa);
 }
 samplecount=0;armed=1;
}


// Optional local frame trace. The regular DOL does not include this unit.
extern "C" unsigned meterWait05, meterGX05, meterDrain05;
namespace meter05 {
static inline unsigned tick(){unsigned t;asm volatile("mftb %0":"=r"(t)::"memory");return t;}
static int id=-1;
static unsigned start,beginDraw,count,seq;
static unsigned samples[300];
static double total,work,draw,wait,gx,drain,active;
static unsigned maxActive,late;
static unsigned over;
static bool first=true;
static void flush(){
 if(!count)return;
 std::sort(samples,samples+count);
 FILE* csv=fopen("FPS05P2.CSV","a+");
 if(csv){
  fseek(csv,0,SEEK_END);
  if(ftell(csv)==0)fprintf(csv,"inicio,bloque,mapa,cuadros,fps,ms_total,ms_p95,ms_preparacion,ms_dibujo,ms_espera_vi,ms_copia_gx,mas_de_16_68_ms,ms_fin_dibujo_gx,ms_trabajo,ms_trabajo_max,trabajo_mayor_16ms\n");
  const double d=1./(60750.*count);
  fprintf(csv,"%s,%u,%03X,%u,%.2f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,%u,%.3f,%.3f,%.3f,%u\n",
         first?"inicio":"",seq++,id,count,std::min(60000./1001.,1000./(total*d)),total*d,
         samples[(95*count-1)/100]/60750.,work*d,draw*d,wait*d,gx*d,over,drain*d,active*d,maxActive/60750.,late);
  fclose(csv);
  first=false;
 }
 total=work=draw=wait=gx=drain=active=0;count=over=maxActive=late=0;
}
static void begin(){
 int next=(g_psw&&g_transition.m_plevelCurrent)?int(g_transition.m_plevelCurrent->levelID):-1;
 if(id!=next){flush();id=next;}
 beginDraw=start=tick();
}
static void end(unsigned beforeCopy){
 const unsigned dt=tick()-start;
 if(id<0||!dt)return;
 samples[count++]=dt;total+=dt;
 work+=beginDraw-start;draw+=beforeCopy-beginDraw;
 wait+=meterWait05;gx+=meterGX05;
 drain+=meterDrain05;
 const unsigned busy=dt-meterWait05;
 active+=busy;maxActive=std::max(maxActive,busy);late+=busy>972000u;
 over+=dt>1013513u;
 if(count==300)flush();
}
}

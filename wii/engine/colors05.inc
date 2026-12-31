// Per-view quantum settings from libogc CAST_SetGQR2(GQR_TYPE_U8,0).
// PSQ stores clamp to 0..255 and truncate. Preserve the original rounding
// bias and avoid eight floating-point to integer conversions via the stack.
struct ByteStoreScope {
 unsigned old;
 ByteStoreScope(){
  unsigned v=0x40004;
  asm volatile("mfspr %0,914\n\tmtspr 914,%1":"=&r"(old):"r"(v):"memory");
 }
 ~ByteStoreScope(){asm volatile("mtspr 914,%0"::"r"(old):"memory");}
};
static inline __attribute__((always_inline)) void storePair(void* out,float x,float y){
 float pair;
 asm volatile("ps_merge00 %0,%1,%2\n\tpsq_st %0,0(%3),0,2"
             :"=&f"(pair):"f"(x),"f"(y),"b"(out):"memory");
}
static inline __attribute__((always_inline)) void storeByte(unsigned char* out,float x){
 asm volatile("psq_st %0,0(%1),1,2"::"f"(x),"b"(out):"memory");
}
static inline __attribute__((always_inline)) void writeRgba(unsigned& out,float x,float y,float z,float a){
 auto* p=reinterpret_cast<unsigned char*>(&out);
 storePair(p,x*255.f+.5f,y*255.f+.5f);
 storePair(p+2,z*255.f+.5f,a*255.f+.5f);
}
static inline float clamp01(float x){
 float u,v;
 asm("fsel %0,%1,%2,%3":"=f"(u):"f"(x),"f"(x),"f"(0.f));
 asm("fsel %0,%1,%2,%3":"=f"(v):"f"(1.f-u),"f"(u),"f"(1.f));
 return v;
}

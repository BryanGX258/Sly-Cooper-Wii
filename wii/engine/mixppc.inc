// Sum a plain stereo submix in LR pairs. R*matrixR is rounded first,
// then L*matrixL is fused as in the scalar Broadway build of Route().
// The engine rejects sends to self and earlier stages. Iterating sends
// first retains their original accumulation order even for duplicate sends.
void WiiStereoSend(float* dest,const float* src,const float* matrix,float gain,unsigned count)
{
 if(!count)return;
 asm volatile(
  "psq_l 0,0(%[m]),0,0\n"
  "psq_l 1,8(%[m]),0,0\n"
  "ps_merge00 2,0,1\n"
  "ps_merge11 3,0,1\n"
  "ps_merge00 4,%[gain],%[gain]\n"
  "mtctr %[count]\n"
  "1:\n"
  "psq_l 5,0(%[src]),0,0\n"
  "psq_l 6,0(%[dest]),0,0\n"
  "ps_mul 5,5,4\n"
  "addi %[src],%[src],8\n"
  "ps_muls1 7,3,5\n"
  "ps_madds0 7,2,5,7\n"
  "ps_add 6,6,7\n"
  "psq_st 6,0(%[dest]),0,0\n"
  "addi %[dest],%[dest],8\n"
  "bdnz 1b\n"
  :[dest]"+&b"(dest),[src]"+&b"(src)
  :[gain]"f"(gain),[m]"b"(matrix),[count]"r"(count)
  :"fr0","fr1","fr2","fr3","fr4","fr5","fr6","fr7","ctr","memory");
}

// GQR6 reads signed 16-bit quantities with a 15-bit fractional part.
// Set and restore it only around the PCM16 voice, preserving GQR0 and
// the render thread's separate GQR2 color conversion.
struct WiiPcmScale {
 unsigned saved;
 WiiPcmScale(){
  unsigned value=0x0f070f07u;
  asm volatile("mfspr %0,918\n\tmtspr 918,%1":"=&r"(saved):"r"(value):"memory");
 }
 ~WiiPcmScale(){asm volatile("mtspr 918,%0"::"r"(saved):"memory");}
};

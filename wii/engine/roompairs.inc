// Check for bitwise +0 only. Do not suppress quiet samples or decay tails.
// Inspect eight words together to avoid two loads and a branch per float
// in the Wii C library's memcmp. memcpy keeps the aliasing well-defined.
static inline bool WiiRoomZero(const float* p,size_t n){
 while(n>=8){
  uint32_t v[8];
  std::memcpy(v,p,sizeof v);
  if((v[0]|v[1]|v[2]|v[3])|(v[4]|v[5]|v[6]|v[7]))return false;
  p+=8;n-=8;
 }
 static constexpr uint32_t zeros[8]={};
 return !n||!std::memcmp(p,zeros,n*sizeof(float));
}

// A zero input and zero filters cannot create a new sample in a block
// whose delay reads are also zero. Inspect both sides of each wrap before
// advancing any cursor. Untouched future echoes remain in their slots.
static bool WiiRoomSilent(const IXAudio2SubmixVoice& s,unsigned frames){
 if(!std::isfinite(s.damping))return false;
 for(const auto& d:s.delays)
  if(d.filtered!=0.f||!std::isfinite(d.feedback)||frames>d.data.size())return false;
 if(!WiiRoomZero(s.input.data(),2*frames))return false;
 for(const auto& d:s.delays){
  const size_t first=std::min<size_t>(frames,d.data.size()-d.position);
  if(!WiiRoomZero(d.data.data()+d.position,first)||
     !WiiRoomZero(d.data.data(),frames-first))return false;
 }
 return true;
}

// Run a left/right pair of independent delay lines up to the next wrap.
// Keep four additions per output channel, in the same order as Reverb().
// Frame input can be read directly. Reverb's source and destination differ.
static void WiiRoom(IXAudio2SubmixVoice& s,float* wet,unsigned frames){
 const float damping=s.damping,direct=1.f-damping,eighth=.125f;
 std::fill_n(wet,2*frames,0.f);
 if(WiiRoomSilent(s,frames)){
  for(auto& d:s.delays){
   d.position+=frames;
   if(d.position>=d.data.size())d.position-=d.data.size();
  }
  return;
 }
 for(unsigned i=0;i<4;i++){
  auto& left=s.delays[i];
  auto& right=s.delays[i+4];
  float coeff[]={left.feedback,right.feedback,left.filtered,right.filtered};
  unsigned done=0;
  while(done<frames){
   unsigned span=std::min<unsigned>(frames-done,std::min(left.data.size()-left.position,
                                                       right.data.size()-right.position));
   float* l=left.data.data()+left.position;
   float* r=right.data.data()+right.position;
   const float* src=s.input.data()+2*done;
   float* out=wet+2*done;
   asm volatile(R"ppc(
    psq_l 0,0(%[k]),0,0
    psq_l 1,8(%[k]),0,0
    ps_merge00 2,%[damp],%[damp]
    ps_merge00 3,%[dry],%[dry]
    ps_merge00 4,%[vol],%[vol]
    mtctr %[n]
   1:
    lfs 5,0(%[l])
    lfs 6,0(%[r])
    lfs 7,0(%[src])
    lfs 8,4(%[src])
    ps_mul 1,1,2
    ps_merge00 5,5,6
    psq_l 9,0(%[out]),0,0
    ps_add 7,7,8
    ps_madd 1,5,3,1
    ps_add 9,9,5
    ps_mul 7,7,4
    addi %[src],%[src],8
    ps_madd 7,1,0,7
    psq_st 9,0(%[out]),0,0
    addi %[out],%[out],8
    ps_merge11 8,7,7
    psq_st 7,0(%[l]),1,0
    psq_st 8,0(%[r]),1,0
    addi %[l],%[l],4
    addi %[r],%[r],4
    bdnz 1b
    psq_st 1,8(%[k]),0,0
   )ppc"
    :[l]"+&b"(l),[r]"+&b"(r),[src]"+&b"(src),[out]"+&b"(out)
    :[k]"b"(coeff),[n]"r"(span),[damp]"f"(damping),[dry]"f"(direct),[vol]"f"(eighth)
    :"fr0","fr1","fr2","fr3","fr4","fr5","fr6","fr7","fr8","fr9","ctr","memory");
   done+=span;left.position+=span;right.position+=span;
   if(left.position==left.data.size())left.position=0;
   if(right.position==right.data.size())right.position=0;
  }
  left.filtered=coeff[2];right.filtered=coeff[3];
 }
}

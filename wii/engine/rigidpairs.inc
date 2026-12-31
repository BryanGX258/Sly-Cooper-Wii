// Each full pair of normals is stored as xx yy zz, matching the three
// vector registers consumed by shadeBlock. The odd tail stays scalar.
static inline vec3 readNormal(const vec3* n,unsigned j,unsigned count,bool lanes){
 if(!lanes || j>=(count&~1u))return n[j];
 const auto* pair=n+(j&~1u);
 return (j&1)?vec3(pair[0].y,pair[1].x,pair[1].z):vec3(pair[0].x,pair[0].z,pair[1].y);
}
// Process two rigid vertices at a time. The matrix columns are broadcast.
// f15..17 hold the two transformed X, Y and Z components. Maintain one
// f31 retains both normal.x values loaded alongside position.z. Keep a
// bounding box per lane in f24..29, then merge them once at the end.
static __attribute__((noinline)) void rigidPairs(Point* dst,vec3* norm,const VERTICE* src,
 unsigned pairs,const mat4& m,vec2 scroll,vec3& low,vec3& high,bool keepUV,const unsigned char* runs){
 static_assert(sizeof(vec3)==12&&sizeof(Point)==28&&sizeof(VERTICE)==80&&
  offsetof(VERTICE,normal)==12&&offsetof(VERTICE,uv)==40&&sizeof(mat4)==64);
 unsigned repeat;
 const float constants[]={.5f,1.5f,1.e-8f,1.f,0.f};
 asm volatile(R"ppc(
 mtctr %[pairs]
 lfs 0,0(%[m])
 lfs 1,4(%[m])
 lfs 2,8(%[m])
 lfs 3,16(%[m])
 lfs 4,20(%[m])
 lfs 5,24(%[m])
 lfs 6,32(%[m])
 lfs 7,36(%[m])
 lfs 8,40(%[m])
 lfs 9,48(%[m])
 lfs 10,52(%[m])
 lfs 11,56(%[m])
 lfs 24,0(%[low])
 lfs 27,0(%[high])
 lfs 25,4(%[low])
 lfs 28,4(%[high])
 lfs 26,8(%[low])
 lfs 29,8(%[high])
 cmpwi %[keep],0
 psq_l 30,0(%[scroll]),0,0
1:
 psq_l 15,0(%[src]),0,0
 psq_l 16,80(%[src]),0,0
 psq_l 17,8(%[src]),0,0
 psq_l 18,88(%[src]),0,0
 ps_merge11 31,17,18
 ps_merge00 12,15,16
 ps_merge11 13,15,16
 ps_merge00 14,17,18
 ps_mul 15,3,13
 ps_mul 16,4,13
 ps_mul 17,5,13
 ps_madd 15,0,12,15
 ps_madd 16,1,12,16
 ps_madd 17,2,12,17
 ps_madd 18,6,14,9
 ps_madd 19,7,14,10
 ps_madd 20,8,14,11
 ps_add 15,15,18
 ps_add 16,16,19
 ps_add 17,17,20
 ps_merge00 18,15,16
 ps_merge11 19,15,16
 ps_merge11 20,17,17
 psq_st 18,0(%[dst]),0,0
 psq_st 17,8(%[dst]),1,0
 psq_st 19,28(%[dst]),0,0
 psq_st 20,36(%[dst]),1,0
 bne 2f
 psq_l 21,40(%[src]),0,0
 psq_l 22,120(%[src]),0,0
 ps_add 21,21,30
 ps_add 22,22,30
 psq_st 21,12(%[dst]),0,0
 psq_st 22,40(%[dst]),0,0
2:
 ps_sub 18,24,15
 ps_sub 21,27,15
 ps_sub 19,25,16
 ps_sub 22,28,16
 ps_sub 20,26,17
 ps_sub 23,29,17
 ps_sel 24,18,15,24
 ps_sel 27,21,27,15
 ps_sel 25,19,16,25
 ps_sel 28,22,28,16
 ps_sel 26,20,17,26
 ps_sel 29,23,29,17
 cmpwi cr1,%[runs],0
 beq cr1,3f
 lbz %[repeat],0(%[runs])
 addi %[runs],%[runs],1
 cmpwi cr1,%[repeat],0
 beq cr1,3f
 psq_l 15,-24(%[norm]),0,0
 psq_l 16,-16(%[norm]),0,0
 psq_l 17,-8(%[norm]),0,0
 b 4f
3:
 psq_l 15,16(%[src]),0,0
 psq_l 16,96(%[src]),0,0
 ps_merge00 13,15,16
 ps_merge11 14,15,16
 ps_mul 15,3,13
 ps_mul 16,4,13
 ps_mul 17,5,13
 ps_madd 15,0,31,15
 ps_madd 16,1,31,16
 ps_madd 17,2,31,17
 ps_madd 15,6,14,15
 ps_madd 16,7,14,16
 ps_madd 17,8,14,17
 lfs 19,0(%[constants])
 lfs 20,4(%[constants])
 ps_mul 18,16,16
 lfs 21,8(%[constants])
 lfs 22,12(%[constants])
 ps_madd 18,15,15,18
 lfs 23,16(%[constants])
 ps_madd 18,17,17,18
 ps_sub 21,21,18
 ps_sel 18,21,22,18
 ps_rsqrte 12,18
 ps_mul 13,18,19
 ps_mul 14,13,12
 ps_nmsub 14,14,12,20
 ps_mul 12,12,14
 ps_mul 14,13,12
 ps_nmsub 14,14,12,20
 ps_mul 12,12,14
 ps_sel 12,21,23,12
 ps_mul 15,15,12
 ps_mul 16,16,12
 ps_mul 17,17,12
4:
 psq_st 15,0(%[norm]),0,0
 psq_st 16,8(%[norm]),0,0
 psq_st 17,16(%[norm]),0,0
 addi %[norm],%[norm],24
 addi %[src],%[src],160
 addi %[dst],%[dst],56
 bdnz 1b
 ps_merge11 12,24,24
 ps_merge11 13,27,27
 ps_sub 14,24,12
 ps_sub 15,27,13
 ps_sel 16,14,12,24
 ps_sel 17,15,27,13
 psq_st 16,0(%[low]),1,0
 psq_st 17,0(%[high]),1,0
 ps_merge11 12,25,25
 ps_merge11 13,28,28
 ps_sub 14,25,12
 ps_sub 15,28,13
 ps_sel 16,14,12,25
 ps_sel 17,15,28,13
 psq_st 16,4(%[low]),1,0
 psq_st 17,4(%[high]),1,0
 ps_merge11 12,26,26
 ps_merge11 13,29,29
 ps_sub 14,26,12
 ps_sub 15,29,13
 ps_sel 16,14,12,26
 ps_sel 17,15,29,13
 psq_st 16,8(%[low]),1,0
 psq_st 17,8(%[high]),1,0
 )ppc"
 : [dst]"+&b"(dst),[norm]"+&b"(norm),[src]"+&b"(src),[runs]"+&b"(runs),[repeat]"=&r"(repeat)
 : [pairs]"r"(pairs),[m]"b"(&m),[scroll]"b"(&scroll),[low]"b"(&low),[high]"b"(&high),[constants]"b"(constants),[keep]"r"(keepUV)
 : "fr0","fr1","fr2","fr3","fr4","fr5","fr6","fr7","fr8","fr9","fr10","fr11","fr12","fr13","fr14","fr15","fr16","fr17","fr18","fr19","fr20","fr21","fr22","fr23","fr24","fr25","fr26","fr27","fr28","fr29","fr30","fr31","ctr","cr0","cr1","memory");
}

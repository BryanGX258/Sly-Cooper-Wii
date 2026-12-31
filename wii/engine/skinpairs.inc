
// A full influence contributes two XY and ZW lanes per column. Never
// re-associate weighted sums or normalize the position. The last lane of
// each column is discarded, as in applyBones. No paired value crosses
// the asm boundary, and only volatile floating-point registers are used.
static __attribute__((noinline)) vec3 blendLanes(vec3 x,vec3* n,const glm::uvec4& ids,
 const vec4& weights,const mat4* bones,unsigned count){
 static_assert(sizeof(mat4)==64&&sizeof(vec3)==12&&sizeof(glm::uvec4)==16);
 const float zero=0.f;
 unsigned idx,renorm;const mat4* m;
 vec3 result=x;
 asm volatile(R"ppc(
 lfs 13,0(%[zero])
 ps_mr 0,13
 ps_mr 1,13
 ps_mr 2,13
 ps_mr 3,13
 ps_mr 4,13
 ps_mr 5,13
 ps_mr 6,13
 ps_mr 7,13
 .irp j,0,4,8,12
 lwz %[idx],\j(%[w])
 rlwinm. %[idx],%[idx],0,1,31
 beq 1f
 lwz %[idx],\j(%[ids])
 lfs 12,\j(%[w])
 cmplw %[idx],%[count]
 bge 1f
 slwi %[idx],%[idx],6
 add %[m],%[base],%[idx]
 psq_l 8,0(%[m]),0,0
 psq_l 9,8(%[m]),0,0
 psq_l 10,16(%[m]),0,0
 psq_l 11,24(%[m]),0,0
 ps_madd 0,8,12,0
 ps_madd 1,9,12,1
 ps_madd 2,10,12,2
 ps_madd 3,11,12,3
 psq_l 8,32(%[m]),0,0
 psq_l 9,40(%[m]),0,0
 psq_l 10,48(%[m]),0,0
 psq_l 11,56(%[m]),0,0
 ps_madd 4,8,12,4
 ps_madd 5,9,12,5
 ps_madd 6,10,12,6
 ps_madd 7,11,12,7
 fadds 13,13,12
1:
 .endr
 lfs 8,0(%[zero])
 li %[renorm],0
 fcmpu cr0,13,8
 ble 4f
 lfs 8,0(%[pos])
 lfs 9,4(%[pos])
 lfs 10,8(%[pos])
 ps_mul 11,2,9
 ps_mul 12,3,9
 ps_madd 6,4,10,6
 ps_madd 7,5,10,7
 ps_madd 11,0,8,11
 ps_madd 12,1,8,12
 ps_add 11,11,6
 ps_add 12,12,7
 cmpwi %[n],0
 psq_st 11,0(%[pos]),0,0
 psq_st 12,8(%[pos]),1,0
 beq 4f
 li %[renorm],1
 lfs 8,0(%[n])
 lfs 9,4(%[n])
 lfs 10,8(%[n])
 ps_mul 11,2,9
 ps_mul 12,3,9
 ps_madd 11,0,8,11
 ps_madd 12,1,8,12
 ps_madd 11,4,10,11
 ps_madd 12,5,10,12
 psq_st 11,0(%[n]),0,0
 psq_st 12,8(%[n]),1,0
4:
 )ppc"
 : [renorm]"=&r"(renorm),[idx]"=&r"(idx),[m]"=&b"(m)
 : [pos]"b"(&result),[n]"b"(n),[w]"b"(&weights),[ids]"b"(&ids),
   [base]"b"(bones),[zero]"b"(&zero),[count]"r"(count)
 : "fr0","fr1","fr2","fr3","fr4","fr5","fr6","fr7","fr8","fr9","fr10","fr11","fr12","fr13","cr0","memory");
 if(renorm)*n=normal(*n);
 return result;
}

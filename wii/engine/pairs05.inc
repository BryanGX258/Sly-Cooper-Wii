// Work in pairs of vertices on Broadway. Position and normal lanes are
// (x0,x1), (y0,y1), (z0,z1). GQR0 is F32 and ByteStoreScope sets GQR2
// to unsigned bytes. All paired values live within a single asm block so
// the compiler cannot spill just the first lane as a scalar.
// FPR 22..26 hold 1, 0.5, 1.5, 255 and 0. lfs broadcasts in paired mode.
#define GX2_BASE " lfs 22,52(%[k])\n" \
 " lfs 23,56(%[k])\n" \
 " lfs 24,60(%[k])\n" \
 " lfs 25,64(%[k])\n" \
 " lfs 26,68(%[k])\n"
#define GX2_POS " psq_l 11,0(%[p]),0,0\n" \
 " psq_l 12,28(%[p]),0,0\n" \
 " lfs 13,8(%[p])\n" \
 " lfs 14,36(%[p])\n" \
 " ps_merge00 0,11,12\n" \
 " ps_merge11 1,11,12\n" \
 " ps_merge00 2,13,14\n"
// Squared distance in 14, reciprocal square root in 16, two Newton
// refinements using the same multiplication order as invlength().
#define GX2_DISTANCE " ps_mul 14,12,12\n" \
 " ps_madd 14,11,11,14\n" \
 " ps_madd 14,13,13,14\n"
#define GX2_INV " ps_rsqrte 16,14\n" \
 " ps_mul 15,14,23\n" \
 " ps_mul 17,15,16\n" \
 " ps_nmsub 17,17,16,24\n" \
 " ps_mul 16,16,17\n" \
 " ps_mul 17,15,16\n" \
 " ps_nmsub 17,17,16,24\n" \
 " ps_mul 16,16,17\n"
// Keep exact near clipping, alpha scaling, reciprocal/linear selection,
// and the small-distance fallback. Return the two fog factors in 21.
#define GX2_FOG " lfs 11,0(%[k])\n" \
 " lfs 12,4(%[k])\n" \
 " lfs 13,8(%[k])\n" \
 " ps_sub 11,11,0\n" \
 " ps_sub 12,12,1\n" \
 " ps_sub 13,13,2\n" GX2_DISTANCE " lfs 18,76(%[k])\n" \
 " lfs 19,12(%[k])\n" \
 " ps_sub 20,18,14\n" \
 " ps_sub 19,19,14\n" \
 " ps_mr 18,14\n" \
 " ps_sel 14,20,22,14\n" GX2_INV " ps_mr 14,18\n" \
 " lfs 17,80(%[k])\n" \
 " lfs 15,16(%[k])\n" \
 " lfs 18,20(%[k])\n" \
 " ps_sel 16,20,17,16\n" \
 " cmpwi %[kind],1\n" \
 " beq 5f\n" \
 " ps_msub 16,14,16,15\n" \
 " b 6f\n" \
 "5:\n" \
 " ps_sub 16,15,16\n" \
 "6:\n" \
 " lfs 11,24(%[k])\n" \
 " lfs 12,28(%[k])\n" \
 " lfs 13,32(%[k])\n" \
 " ps_mul 16,16,18\n" \
 " ps_sel 16,19,26,16\n" \
 " ps_sel 16,16,16,26\n" \
 " ps_sub 17,22,16\n" \
 " ps_sel 16,17,16,22\n" \
 " ps_mul 16,16,11\n" \
 " ps_mul 16,16,12\n" \
 " ps_mul 21,16,13\n"
#define GX2_REGS "fr0","fr1","fr2","fr11","fr12","fr13","fr14","fr15","fr16","fr17","fr18","fr19","fr20","fr21","fr22","fr23","fr24","fr25","fr26","cr0","ctr","memory"

struct PairConstants {
 float x,y,z,near2,offset,scale,maximum,strength,alpha;
 float shadow,mid,gain,opacity;
 float one=1.f,half=.5f,oneHalf=1.5f,quant=255.f,zero=0.f,eps=1e-12f,small=1.e-8f,farInv=1.e4f;
};
static_assert(sizeof(Point)==28 && offsetof(Point,spec)==24 && offsetof(PairConstants,farInv)==80);
static inline PairConstants pairConstants(vec3 eye,float strength){
 return {eye.x,eye.y,eye.z,fogNear2,fogOffset,fogScale,fogMax,strength,g_pcm->rgbaFog.a,0,0,0,0};
}
static __attribute__((noinline)) void fogPairs(Point* p,unsigned pairs,vec3 eye,float strength){
 const auto k=pairConstants(eye,strength);
 asm volatile(
 GX2_BASE
 " lfs 27,0(%[k])\n" \
 " lfs 28,4(%[k])\n" \
 " lfs 29,8(%[k])\n" \
 " lfs 30,12(%[k])\n" \
 " lfs 31,16(%[k])\n" \
 " lfs 18,20(%[k])\n" \
 " lfs 3,24(%[k])\n" \
 " lfs 4,28(%[k])\n" \
 " lfs 5,32(%[k])\n" \
 " mtctr %[pairs]\n" \
 "1:\n"
 GX2_POS " ps_sub 11,27,0\n" \
 " ps_sub 12,28,1\n" \
 " ps_sub 13,29,2\n" GX2_DISTANCE " ps_sub 19,30,14\n" \
 " ps_sel 14,19,22,14\n" GX2_INV " cmpwi %[kind],1\n" \
 " beq 5f\n" \
 " ps_msub 16,14,16,31\n" \
 " b 6f\n" \
 "5:\n" \
 " ps_sub 16,31,16\n" \
 "6:\n" \
 " ps_mul 16,16,18\n" \
 " ps_sel 16,19,26,16\n" \
 " ps_sel 16,16,16,26\n" \
 " ps_sub 17,22,16\n" \
 " ps_sel 16,17,16,22\n" \
 " ps_mul 16,16,3\n" \
 " ps_mul 16,16,4\n" \
 " ps_mul 21,16,5\n"
 " ps_madd 21,21,25,23\n" \
 " ps_merge11 20,21,21\n" \
 " psq_st 21,27(%[p]),1,2\n" \
 " psq_st 20,55(%[p]),1,2\n" \
 " addi %[p],%[p],56\n" \
 " bdnz 1b\n"
 : [p]"+&b"(p)
 : [pairs]"r"(pairs),[kind]"r"(g_fogType),[k]"b"(&k)
 : GX2_REGS,"fr27","fr28","fr29","fr30","fr31","fr3","fr4","fr5");
}

// Projectors retain the scalar clip/falloff path. For all other lights
// consume exactly the same order as gather(). A local light already has
// its direction and attenuation in object space.
static_assert(sizeof(VERTICE)==80 && offsetof(VERTICE,color)==24 && sizeof(vec3)==12);
static_assert(sizeof(LocalLight)==28 && offsetof(LocalLight,dir)==4 &&
              offsetof(LocalLight,range2)==16 && offsetof(LocalLight,weight)==20 &&
              offsetof(LocalLight,local)==24);
static_assert(offsetof(LIGHTBLK,pos)==16 && offsetof(LIGHTBLK,color)==48 &&
              offsetof(LIGHTBLK,constant)==64 && offsetof(LIGHTBLK,invDst)==68 &&
              offsetof(LIGHTBLK,ru)==80 && offsetof(LIGHTBLK,du)==96 && LIGHTK_Position==1);
static __attribute__((noinline)) void shadePairs(Point* p,const vec3* n,const VERTICE* v,
 unsigned pairs,float self,const RO& o,bool useFog){
 auto k=pairConstants(g_pcm->pos,o.uFog>=.001f?o.uFog:1.f);
 k.shadow=g_psw->lsmDefault.uShadow;
 k.mid=g_psw->lsmDefault.uMidtone+self*.000031f;
 k.gain=o.darken/3.f;k.opacity=o.uAlpha;
 const LocalLight* it;
 const LIGHTBLK* l;
 unsigned todo,tmp;
 asm volatile(
 GX2_BASE
 " mtctr %[pairs]\n" \
 "1:\n"
 GX2_POS
 " ps_mr 21,26\n" \
 " cmpwi %[kind],0\n" \
 " beq 7f\n"
 GX2_FOG
 "7:\n" \
 " psq_l 11,0(%[n]),0,0\n" \
 " psq_l 12,12(%[n]),0,0\n" \
 " lfs 13,8(%[n])\n" \
 " lfs 14,20(%[n])\n" \
 " ps_merge00 3,11,12\n" \
 " ps_merge11 4,11,12\n" \
 " ps_merge00 5,13,14\n" \
 " lfs 6,36(%[k])\n" \
 " lfs 7,40(%[k])\n" \
 " ps_mr 8,26\n" \
 " ps_mr 9,26\n" \
 " ps_mr 10,26\n" \
 " mr %[it],%[lights]\n" \
 " mr. %[todo],%[num]\n" \
 " beq 4f\n" \
 "2:\n" \
 " lwz %[l],0(%[it])\n" \
 " lbz %[tmp],24(%[it])\n" \
 " cmpwi %[tmp],0\n" \
 " bne 3f\n" \
 " lwz %[tmp],0(%[l])\n" \
 " cmpwi %[tmp],1\n" \
 " bne 3f\n" \
 " lfs 11,16(%[l])\n" \
 " lfs 12,20(%[l])\n" \
 " lfs 13,24(%[l])\n" \
 " ps_sub 11,11,0\n" \
 " ps_sub 12,12,1\n" \
 " ps_sub 13,13,2\n"
 GX2_DISTANCE
 " lfs 18,72(%[k])\n" \
 " lfs 19,16(%[it])\n" \
 " ps_sub 20,14,18\n" \
 " ps_sub 19,19,14\n" \
 " ps_sel 14,20,14,22\n"
 GX2_INV
 " lfs 17,68(%[l])\n" \
 " lfs 18,64(%[l])\n" \
 " ps_mul 11,11,16\n" \
 " ps_mul 12,12,16\n" \
 " ps_mul 13,13,16\n" \
 " ps_madd 15,17,16,18\n" \
 " ps_sel 15,20,15,26\n" \
 " ps_sel 15,19,15,26\n" \
 " ps_sel 15,15,15,26\n" \
 " ps_sub 14,22,15\n" \
 " ps_sel 15,14,15,22\n" \
 " b 8f\n" \
 "3:\n" \
 " lfs 11,4(%[it])\n" \
 " lfs 12,8(%[it])\n" \
 " lfs 13,12(%[it])\n" \
 " lfs 15,20(%[it])\n" \
 "8:\n" \
 " ps_mul 14,4,12\n" \
 " lfs 16,80(%[l])\n" \
 " lfs 17,96(%[l])\n" \
 " ps_madd 14,3,11,14\n" \
 " lfs 18,84(%[l])\n" \
 " lfs 19,100(%[l])\n" \
 " ps_madd 14,5,13,14\n" \
 " lfs 27,88(%[l])\n" \
 " lfs 28,104(%[l])\n" \
 " ps_mul 20,14,14\n" \
 " lfs 29,48(%[l])\n" \
 " lfs 30,52(%[l])\n" \
 " ps_madd 14,14,20,14\n" \
 " lfs 31,56(%[l])\n" \
 " addi %[it],%[it],28\n" \
 " ps_madd 16,16,14,17\n" \
 " ps_madd 18,18,14,19\n" \
 " ps_madd 27,27,14,28\n" \
 " ps_sel 16,16,16,26\n" \
 " ps_sel 18,18,18,26\n" \
 " ps_sel 27,27,27,26\n" \
 " ps_madd 6,16,15,6\n" \
 " ps_madd 7,18,15,7\n" \
 " ps_mul 27,27,15\n" \
 " addic. %[todo],%[todo],-1\n" \
 " ps_madd 8,29,27,8\n" \
 " ps_madd 9,30,27,9\n" \
 " ps_madd 10,31,27,10\n" \
 " bne 2b\n" \
 "4:\n" \
 " psq_l 11,24(%[v]),0,0\n" \
 " psq_l 12,104(%[v]),0,0\n" \
 " psq_l 13,32(%[v]),0,0\n" \
 " psq_l 14,112(%[v]),0,0\n" \
 " ps_merge00 15,11,12\n" \
 " ps_merge11 16,11,12\n" \
 " ps_merge00 17,13,14\n" \
 " ps_merge11 18,13,14\n" \
 " ps_add 15,15,16\n" \
 " lfs 19,44(%[k])\n" \
 " lfs 20,48(%[k])\n" \
 " ps_add 15,15,17\n" \
 " ps_sub 11,8,9\n" \
 " ps_mul 15,15,19\n" \
 " ps_sel 12,11,8,9\n" \
 " ps_mul 18,18,20\n" \
 " ps_sub 11,12,10\n" \
 " ps_sel 6,6,6,26\n" \
 " ps_sel 12,11,12,10\n" \
 " ps_sel 7,7,7,26\n" \
 " ps_sub 12,22,12\n" \
 " ps_sel 12,12,12,26\n" \
 " ps_sub 11,22,12\n" \
 " ps_sel 12,11,12,22\n" \
 " ps_sub 11,7,12\n" \
 " ps_sel 7,11,12,7\n" \
 " ps_sub 12,12,7\n" \
 " ps_sub 11,6,12\n" \
 " ps_sel 6,11,12,6\n" \
 " ps_mul 7,7,15\n" \
 " ps_mul 6,6,15\n" \
 " ps_sub 11,8,22\n" \
 " ps_sub 12,9,22\n" \
 " ps_sub 13,10,22\n" \
 " ps_sel 8,11,22,8\n" \
 " ps_sel 9,12,22,9\n" \
 " ps_sel 10,13,22,10\n" \
 " ps_mul 8,8,15\n" \
 " ps_mul 9,9,15\n" \
 " ps_mul 10,10,15\n" \
 " ps_madd 6,6,25,23\n" \
 " ps_madd 7,7,25,23\n" \
 " ps_madd 18,18,25,23\n" \
 " ps_madd 8,8,25,23\n" \
 " ps_madd 9,9,25,23\n" \
 " ps_madd 10,10,25,23\n" \
 " ps_madd 21,21,25,23\n" \
 " ps_merge00 11,6,7\n" \
 " ps_merge11 12,6,7\n" \
 " ps_merge00 13,26,18\n" \
 " ps_merge11 14,26,18\n" \
 " ps_merge00 15,8,9\n" \
 " ps_merge11 16,8,9\n" \
 " ps_merge00 17,10,21\n" \
 " ps_merge11 18,10,21\n" \
 " psq_st 11,20(%[p]),0,2\n" \
 " psq_st 12,48(%[p]),0,2\n" \
 " psq_st 13,22(%[p]),0,2\n" \
 " psq_st 14,50(%[p]),0,2\n" \
 " psq_st 15,24(%[p]),0,2\n" \
 " psq_st 16,52(%[p]),0,2\n" \
 " psq_st 17,26(%[p]),0,2\n" \
 " psq_st 18,54(%[p]),0,2\n" \
 " addi %[n],%[n],24\n" \
 " addi %[v],%[v],160\n" \
 " addi %[p],%[p],56\n" \
 " bdnz 1b\n"
 : [p]"+&b"(p),[n]"+&b"(n),[v]"+&b"(v),[it]"=&b"(it),[l]"=&b"(l),
   [todo]"=&r"(todo),[tmp]"=&r"(tmp)
 : [pairs]"r"(pairs),[kind]"r"(useFog?g_fogType:0),[k]"b"(&k),
   [lights]"b"(nearLights),[num]"r"(nNear)
 : GX2_REGS,"fr3","fr4","fr5","fr6","fr7","fr8","fr9","fr10","fr27","fr28","fr29","fr30","fr31","xer");
}
#undef GX2_REGS
#undef GX2_BASE
#undef GX2_POS
#undef GX2_DISTANCE
#undef GX2_INV
#undef GX2_FOG

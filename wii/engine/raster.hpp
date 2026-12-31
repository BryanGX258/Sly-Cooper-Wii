#pragma once
#include "cm.h"
#include "sqtr.h"
#include "gx_ui.h"
extern "C" {
 void cane_view(const float*,const float*);
 void cane_pass(unsigned,unsigned,unsigned,int,int,int,int,unsigned,int);
 void cane_page_start();
 void cane_indexed(const void*,unsigned,const void*,unsigned,unsigned);
 void cane_batch(const void*,const void*,unsigned,int);
 void cane_blend(int);
 void cane_restore();
 unsigned cane_shadow(unsigned,const unsigned char*);
}
namespace gxdraw {
using glm::vec3;using glm::vec4;using glm::vec2;using glm::mat4;
struct Point {vec3 pos;vec2 uv;unsigned color,spec;};
static_assert(sizeof(Point)==28);
inline float sat(float x){return x<=0?0:x>=1?1:x;}
inline unsigned byteval(float f){return unsigned(sat(f)*255.f+.5f);}
inline unsigned pack(vec4 c){return byteval(c.r)<<24|byteval(c.g)<<16|byteval(c.b)<<8|byteval(c.a);}
inline float clq(const CLQ& v,float t){return v.g0+t*(v.g1+t*v.g2);}
inline void camera(){
 const mat4 v=glm::inverse(g_pcm->matProj)*g_pcm->matWorldToClip;
 cane_view(glm::value_ptr(g_pcm->matProj),glm::value_ptr(v));
}
inline void strip(unsigned tex,const SQTRGPU* src,unsigned n,const mat4& m,bool add){
 if(n<3||!g_pcm)return;
 static std::vector<Point> pts;pts.resize(n);
 for(unsigned i=0;i<n;i++)pts[i]={vec3(m*vec4(src[i].pos,1)),src[i].uv,pack(src[i].rgba),0};
 camera();cane_pass(tex,0,0,add?2:1,0,1,0,0,0);cane_batch(pts.data(),nullptr,n,2);cane_restore();
}
}

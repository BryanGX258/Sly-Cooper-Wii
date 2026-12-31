#pragma once
#include "gx_ui.h"
#include <vector>

extern "C" {
void hud_additive();
void hud_depth(int enable);
void hud_tv_plane(int mode);
void hud_tv_seal();
void hud_bright(unsigned texture,const void *vertices);
}

namespace hud {
using V=BLOTLINEVERTEX;
using List=std::vector<V>;
inline V vertex(glm::vec2 a,glm::vec4 c){return {glm::vec3(a,0.f),{0,0},c};}
inline void begin(){cane_gui_begin(g_gl.width,g_gl.height);}
inline void end(){cane_gui_end();}
inline void plain(const List& a){cane_gui_triangles(0,0,a.data(),a.size());}
inline void draw(const List& a,bool additive=false){
 begin();if(additive)hud_additive();plain(a);end();
}
template<class T>inline void strip(const T* p,int n,glm::vec4 c){
 if(n<3)return;
 List a;a.reserve((n-2)*3);
 for(int i=2;i<n;i++)for(int j=i-2;j<=i;j++)a.push_back(vertex(p[j].pos,c));
 plain(a);
}
inline void line(const glm::vec2& l,const glm::vec2& r,glm::vec4 c,bool depth=false){
 glm::vec2 t=r-l;
 float len=glm::length(t);if(len<.00001f)return;
 glm::vec2 d=glm::vec2(-t.y,t.x)*(.5f/len);
 V a[]={vertex(l-d,c),vertex(l+d,c),vertex(r+d,c),vertex(l-d,c),vertex(r+d,c),vertex(r-d,c)};
 begin();if(depth)hud_depth(1);cane_gui_triangles(0,0,a,6);if(depth)hud_depth(0);end();
}
inline void bright(unsigned tex,const glm::mat4& m,float alpha){
 V a[6];int i=0;
 for(auto p:{glm::vec2(0,0),glm::vec2(1,0),glm::vec2(1,1),glm::vec2(0,0),glm::vec2(1,1),glm::vec2(0,1)})
  a[i++]={glm::vec3(m*glm::vec4(p,0,1)),p,{1,1,1,alpha}};
 begin();hud_bright(tex,a);end();
}
// Sutherland-Hodgman clip for the compass. This keeps glyph UVs continuous
// where text crosses an angled side of the original triangular aperture.
inline bool active=false;
inline glm::vec2 window[3]{};
struct Compass {
 Compass(glm::vec2 p,glm::vec2 s){
  window[0]=p;window[1]=p+glm::vec2(s.x,0);window[2]=p+glm::vec2(.5f*s.x,s.y);active=true;
 }
 ~Compass(){active=false;}
};
inline void triangles(unsigned tex,int point,const V* src,unsigned n){
 if(!active){cane_gui_triangles(tex,point,src,n);return;}
 List out;out.reserve(n*2);
 for(unsigned i=0;i+2<n;i+=3){
  V aa[10],bb[10],*a=aa,*b=bb;int count=3;
  std::copy_n(src+i,3,a);
  for(int side=0;side<3 && count>0;side++){
   auto u=window[side],d=window[(side+1)%3]-u;
   auto edge=[&](const V& q){return d.x*(q.position.y-u.y)-d.y*(q.position.x-u.x);};
   int next=0;
   for(int j=0;j<count;j++){
    const V& x=a[(j+count-1)%count];const V& y=a[j];
    float ex=edge(x),ey=edge(y);
    if((ex>=0)!=(ey>=0)){
     float t=ex/(ex-ey);
     b[next++]={glm::mix(x.position,y.position,t),glm::mix(x.uv,y.uv,t),glm::mix(x.color,y.color,t)};
    }
    if(ey>=0)b[next++]=y;
   }
   std::swap(a,b);count=next;
  }
  for(int j=2;j<count;j++){out.push_back(a[0]);out.push_back(a[j-1]);out.push_back(a[j]);}
 }
 cane_gui_triangles(tex,point,out.data(),out.size());
}
inline void packed(const std::vector<float>& data,const glm::mat4& model){
 List out;out.reserve(data.size()/6);
 for(size_t k=0;k+5<data.size();k+=6){
  auto p=glm::vec2(model*glm::vec4(data[k],data[k+1],0.f,1.f));
  out.push_back(vertex(p,{data[k+2],data[k+3],data[k+4],data[k+5]}));
 }
 begin();triangles(0,0,out.data(),out.size());end();
}
}

#pragma once
#include "gl.h"
extern "C" {
void cane_gui_begin(float,float);
void cane_gui_end();
void cane_gui_clip(int*);
void cane_gui_scissor(int,int,int,int);
void cane_gui_triangles(unsigned,int,const void*,unsigned);
}
namespace wii_gui {
static_assert(sizeof(BLOTLINEVERTEX)==9*sizeof(float));
inline unsigned texture=0;
inline bool point=false;
inline void quad(const glm::mat4& m,const glm::vec4& uv,const glm::vec4& c){
 BLOTLINEVERTEX v[6];
 const unsigned ids[] = {0,1,2,0,2,3};
 for(int i=0;i<6;i++){
  unsigned id=ids[i];
  bool right=id==1||id==2,down=id>=2;
  v[i]={glm::vec3(m*glm::vec4(float(right),float(down),0,1)),glm::vec2(right?uv.z:uv.x,down?uv.w:uv.y),c};
 }
 cane_gui_triangles(texture,point,v,6);
}
inline void rect(unsigned id,float x,float y,float w,float h,const glm::vec4& c){
 texture=id;point=false;
 quad(glm::translate(glm::mat4(1),glm::vec3(x,y,0))*glm::scale(glm::mat4(1),glm::vec3(w,h,1)),{0,0,1,1},c);
}
}

#pragma once
#include "glob.h"
static_assert(sizeof(VERTICE)==80 && offsetof(VERTICE,color)==24 && offsetof(VERTICE,uv)==40);
void ReadWiiSubglob(SUBGLOB*,CBinaryInputStream*);
extern "C" {
 void cane_mesh_begin(const float*);
 int cane_mesh_draw(unsigned,const float*,const void*,const void*,unsigned,float,float,float,int,int,float,float);
 void cane_mesh_end();
}
namespace wii_mesh {
inline bool diffuse(const SUBGLOB& s,unsigned texture,const glm::mat4& modelView,
 float darken,float alpha,float cut,bool blend,bool twoSided,glm::vec2 uv,
 const glm::mat4* bones=nullptr,unsigned boneCount=0){
 const VERTICE* data=s.vertices.data();
 std::vector<VERTICE> posed;
 if(s.cibnd>0&&boneCount&&bones){
  posed=s.vertices;
  // Match the skin matrix in glob.vert. Zero total weight keeps the bind position.
  for(auto& v:posed){
   glm::mat4 skin(0.f);float total=0;
   for(int i=0;i<4;i++){
    unsigned b=v.boneIndices[i];float w=v.boneWeights[i];
    if(w==0||b>=boneCount)continue;
    total+=w;skin+=bones[b]*w;
   }
   if(total>0){
    v.pos=glm::vec3(skin*glm::vec4(v.pos,1));
    glm::vec3 n=glm::mat3(skin)*v.normal;
    v.normal=glm::dot(n,n)>1.e-8f?glm::normalize(n):glm::vec3(0);
   }
  }
  data=posed.data();
 }
 return cane_mesh_draw(texture,glm::value_ptr(modelView),data,s.indices.data(),s.indices.size()*3,darken,alpha,cut,blend,twoSided,uv.x,uv.y);
}
}

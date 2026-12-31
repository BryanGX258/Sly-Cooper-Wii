#include "mesh.hpp"
#include "cm.h"
extern "C" {
 extern const uint8_t data_face[];
 unsigned gx_put(const uint8_t*,unsigned,unsigned,unsigned,unsigned);
}
static SUBGLOB faceParts[9];
static glm::mat4 faceTransforms[3];
static unsigned faceTextures[2];
static bool haveFace;
static bool loadFace(){
 CBinaryInputStream r;r.OpenMemory(SIZE_FACE,data_face);
 constexpr unsigned origin=11947454;
 auto root=r.ReadMatrix4();root[3]={0,0,0,1};
 r.Seek(11948591-origin);faceTransforms[0]=root*r.ReadMatrix4();
 r.Seek(12051621-origin);faceTransforms[1]=root*r.ReadMatrix4();
 r.Seek(12115467-origin);faceTransforms[2]=faceTransforms[1]*r.ReadMatrix4();
 const unsigned offsets[]={11948731,11955101,12051771,12058189,12064589,12070869,12075613,12115595,12127241};
 unsigned nv=0,nt=0;
 for(int j=0;j<9;j++){
  auto& sub=faceParts[j];
  r.Seek(offsets[j]-origin-16);ReadWiiSubglob(&sub,&r);
  if((sub.shdID!=472&&sub.shdID!=473)||sub.cibnd||sub.indices.empty())return false;
  nt+=sub.indices.size();nv+=sub.vertices.size();
 }
 faceTextures[0]=gx_put(data_face+SIZE_FACE-8704,128,128,1,4);
 faceTextures[1]=gx_put(data_face+SIZE_FACE-512,32,32,1,4);
 haveFace=nv==576&&nt==388&&faceTextures[0]&&faceTextures[1];
 return haveFace;
}
static void showFace(){
 if(!haveFace)return;
 static unsigned frame=0;
 const float az=.37f+.44f*sinf(frame++*.011f);
 glm::vec3 center{6,0,12},eye=center+glm::vec3(125*cosf(az),125*sinf(az),9);
 auto basis=ConvertGlCameraBasisToGame(glm::mat3(glm::inverse(glm::lookAt(eye,center,glm::vec3(0,0,1)))));
 glm::mat4 mv,proj;
 CombineEyeLookAtProj(eye,basis,glm::mat4(1),mv);
 BuildProjectionMatrix(glm::radians(92.f),640.f/480.f,20.f,320.f,proj);
 proj[2].x=1-2*526.f/640.f;proj[2].y=2*230.f/480.f-1;
 cane_mesh_begin(glm::value_ptr(proj));
 for(int j=0;j<9;j++){
  auto& s=faceParts[j];
  wii_mesh::diffuse(s,faceTextures[s.shdID-472],mv*faceTransforms[j<2?0:j<7?1:2],1,1,.1f,false,true,{0,0});
 }
 cane_mesh_end();
}

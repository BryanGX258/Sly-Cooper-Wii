// Split off unskinned geometry: its matrix, UV stride and normal policy
// remain invariant for the entire batch. Leave morphed meshes in part().
static inline float bigger(float a,float b){
 float out;asm("fsel %0,%1,%2,%3":"=f"(out):"f"(a-b),"f"(a),"f"(b));return out;
}
static inline float smaller(float a,float b){
 float out;asm("fsel %0,%1,%2,%3":"=f"(out):"f"(a-b),"f"(b),"f"(a));return out;
}
template<bool Local> static __attribute__((noinline)) bool rigid(
 Point* __restrict__ dst,vec3* __restrict__ normals,const VERTICE* __restrict__ src,unsigned count,
 const mat4& model,vec2 scroll,vec3& low,vec3& high,bool keepUV,const unsigned char* runs){
 bool lanes=false;
 if constexpr(!Local){
  if(count>=12){
   rigidPairs(dst,normals,src,count/2,model,scroll,low,high,keepUV,runs);
   if(!(count&1u))return true;
   lanes=true;
   src+=count-1;dst+=count-1;normals+=count-1;count=1;
  }
 }
 const vec3 a(model[0]),b(model[1]),c(model[2]),d(model[3]);
 vec3 lo=low,hi=high;
 for(unsigned j=0;j<count;++j){
  const auto& v=src[j];
  vec3 x=v.pos,n=v.normal;
  vec3 p=(a*x.x+b*x.y)+(c*x.z+d);
  dst[j].pos=p;dst[j].uv=v.uv+scroll;
  if constexpr(Local)normals[j]=n;
  else{
   normals[j]=normal((a*n.x+b*n.y)+c*n.z);
   for(unsigned k=0;k<3;++k){
    lo[k]=smaller(lo[k],p[k]);hi[k]=bigger(hi[k],p[k]);
   }
  }
 }
 low=lo;high=hi;
 return lanes;
}

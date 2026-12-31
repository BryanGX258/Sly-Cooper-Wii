// Without indexed poses or warps, identical records always receive the same
// transform and lighting. Preserve face order, winding, seams, colours and
// all skin fields. Never renumber the streams used by pose or warp data.
static void reuseRigidVertices(std::vector<VERTICE>& verts,std::vector<INDICE>& faces){
 static_assert(sizeof(VERTICE)==80 && offsetof(VERTICE,normal)==12);
 const unsigned n=verts.size();
 if(n<13||n>128||faces.empty())return;
 unsigned char slot[256]={},first[128],remap[128];
 unsigned used=0;
 for(unsigned i=0;i<n;i++){
  const VERTICE& v=verts[i];
  uint32_t p[3];
  memcpy(p,&v.pos,sizeof p);
  unsigned k=((p[0]*3u^p[1]*7u^p[2])*2654435761u)>>24;
  for(;;k=(k+1)&255u){
   if(!slot[k]){
    first[used]=i;slot[k]=++used;
    break;
   }
   if(!memcmp(&verts[first[slot[k]-1]],&v,sizeof v))break;
  }
  remap[i]=slot[k]-1;
 }
 if(used<12||used==n)return;
 // Representatives increase monotonically. Sources cannot be clobbered
 // by an earlier copy. Keep the allocation to avoid churn on level load.
 for(unsigned i=0;i<used;i++)if(first[i]!=i)verts[i]=verts[first[i]];
 verts.resize(used);
 for(auto& f:faces){
  f.v1=remap[f.v1];f.v2=remap[f.v2];f.v3=remap[f.v3];
 }
}

// Keep all render attributes at seams, but group identical position / normal /
// color tuples first. This makes it possible to shade just the prefix. Pair
// normal runs of similar length for the two lanes of Broadway's FPU.
static void orderRigid(std::vector<VERTICE>& v,std::vector<INDICE>& faces){
 const unsigned n=v.size();
 if(n<16||n>128||faces.empty())return;
 static_assert(offsetof(VERTICE,uv)==40);
 unsigned char slots[256]={},next[128]={},freq[128]={},group[128],later[128],order[128],to[128];
 unsigned groups=0,tails=0,used=0;
 for(unsigned i=0;i<n;i++){
  unsigned p[3];memcpy(p,&v[i].pos,sizeof p);
  unsigned k=((p[0]*3u^p[1]*7u^p[2])*2654435761u)>>24;
  while(slots[k]&&memcmp(&v[i],&v[slots[k]-1],40))k=(k+1)&255;
  if(slots[k]){later[tails++]=i;continue;}
  slots[k]=i+1;
  unsigned j=0;
  while(j<groups&&memcmp(&v[group[j]].normal,&v[i].normal,12))++j;
  if(j==groups){group[groups++]=i;freq[i]=1;}
  else{
   unsigned root=group[j];next[i]=next[root];next[root]=i+1;++freq[root];
  }
 }
 if(n-tails<12 || (n-tails-groups<4 && tails<4))return;
 // Stable counting sort of group roots, largest first.
 unsigned char offsets[129]={},rank[128];
 for(unsigned j=0;j<groups;j++)++offsets[freq[group[j]]-1];
 for(int i=n-1;i>=1;--i)offsets[i-1]+=offsets[i];
 for(unsigned j=0;j<groups;j++)rank[offsets[freq[group[j]]]++]=group[j];
 for(unsigned j=0;j<groups;j+=2){
  unsigned a=rank[j]+1,b=j+1<groups?rank[j+1]+1:0;
  while(a||b){
   if(a){order[used++]=a-1;a=next[a-1];}
   if(b){order[used++]=b-1;b=next[b-1];}
  }
 }
 for(unsigned j=0;j<tails;j++)order[used++]=later[j];
 // Permute whole records in place. The index stream retains its original
 // winding and triangle order. No index-dependent pose/warp reaches here.
 for(unsigned j=0;j<n;j++)to[order[j]]=j;
 for(unsigned j=0;j<n;j++){
  if(order[j]==j)continue;
  auto hold=v[j];unsigned i=j;
  while(order[i]!=j){auto from=order[i];v[i]=v[from];order[i]=i;i=from;}
  v[i]=hold;order[i]=i;
 }
 for(auto& f:faces){f.v1=to[f.v1];f.v2=to[f.v2];f.v3=to[f.v3];}
}

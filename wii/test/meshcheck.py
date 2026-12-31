"""Verify geometry at the Wii loader boundary. No resources are changed."""
from pathlib import Path
def instrument(make):
    path=Path('Sly1-Release/glob.cpp')
    src=path.read_text(encoding='utf8')
    key='if(rigid){reuseRigidVertices(decodedVertices,decodedTriangles);if(!subglob.cibnd)orderRigid(decodedVertices,decodedTriangles);}'
    assert src.count(key)==1
    body='''if(rigid){
      const auto old=decodedVertices;
      const auto before=decodedTriangles;
      ++meshQA[0];meshQA[1]+=old.size();meshQA[2]+=before.size();
      reuseRigidVertices(decodedVertices,decodedTriangles);
      if(!subglob.cibnd)orderRigid(decodedVertices,decodedTriangles);
      meshQA[3]+=decodedVertices.size();meshQA[4]+=decodedTriangles.size();
      if(old.size()!=decodedVertices.size())++meshQA[5];
      if(before.size()!=decodedTriangles.size())++meshQA[6];
      for(size_t j=0;j<std::min(before.size(),decodedTriangles.size());++j){
       const auto& a=before[j];const auto& b=decodedTriangles[j];
       auto check=[&](unsigned i,unsigned k){
        if(k>=decodedVertices.size()||memcmp(&old[i],&decodedVertices[k],sizeof(VERTICE)))++meshQA[6];
        ++meshQA[7];
       };
       check(a.v1,b.v1);check(a.v2,b.v2);check(a.v3,b.v3);
      }
    }'''
    src='extern "C" {unsigned meshQA[8]={};}\n'+src.replace(key,body)
    Path('Sly1-Release/qa_mesh_audit.cpp').write_text(src,encoding='utf8')
    if make.use(['-include','pch.h','-O3','-fno-math-errno','-fno-trapping-math','-c','Sly1-Release/qa_mesh_audit.cpp','-o','objects/qa_mesh_audit.o'],'qa_mesh_audit').returncode:
        raise RuntimeError(Path('logs/qa_mesh_audit.log').read_text()[-950:])
if __name__=='__main__':
    from check_levels import read,folder,names,out
    import sys,csv
    measured={}
    for f in sorted(folder(sys.argv[1]).glob('framedump_*.png')):
        h=read(f)
        if not h:continue
        a=read(f,True)
        if not a or a[0]!=0x7777:continue
        row=[((a[j]&65535)<<16)+(a[j+1]&65535) for j in range(1,17,2)]
        if row[6] or row[2]!=row[4] or row[7]!=3*row[2] or row[3]>row[1]:raise ValueError((h[:2],row))
        if h[0] not in measured or measured[h[0]][0]<h[1]:measured[h[0]]=(h[1],row)
    stages=names()
    if '--all' in sys.argv and any(k not in measured for k in stages if k>=256):raise ValueError('Missing maps')
    with (out/(sys.argv[1]+'-faces.csv')).open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow('id batches vertices_before triangles_before vertices_after triangles_after changed_batches differences corners'.split())
        rows=[]
        for k,(frame,r) in sorted(measured.items()):
            if k<256:continue
            if not r[2]:raise ValueError(k)
            w.writerow([k]+r);rows.append(r)
            if k==263:print('Gunboat',r)
        if not rows:raise ValueError('No measurements')
        print(len(rows),'maps',list(map(sum,zip(*rows))))

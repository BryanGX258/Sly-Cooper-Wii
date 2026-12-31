"""QA only. Compare eight independent channels of the CPU vertex stream prior to GX."""
from pathlib import Path
import sys
def instrument(make):
    prior='--pre-gun-graphics' in sys.argv
    src=Path('preGun/raster.c') if prior else make.here/'raster.c'
    s=src.read_text(encoding='utf8')
    header=r'''
unsigned qaStream[8];
static void checkStream(const RasterPoint* p,const unsigned short* ix,unsigned n,int kind){
 unsigned val[7];
 memcpy(val,qaStream,sizeof val);
 for(unsigned j=0;j<n;j++){
  const RasterPoint* a=p+(ix?ix[j]:j);
  u32 w[7];memcpy(w,a,sizeof w);
  for(unsigned k=0;k<7;k++) val[k]=(val[k]^w[k])*16777619u;
 }
 memcpy(qaStream,val,sizeof val);
 qaStream[7]=(qaStream[7]^(n*4u+kind))*16777619u;
}
'''
    if '--stream-kinds' in sys.argv:
        header=header[:header.index(' unsigned val')]+r'''
 unsigned group=ix?0:(kind==1?2:kind==2?4:6);
 qaStream[group]+=n;
 qaStream[group+1]=(qaStream[group+1]^n)*16777619u;
}
'''
    key='static unsigned char masks'
    assert key in s
    s=s.replace(key,header+key)
    key='void cane_batch(const RasterPoint* p,const unsigned short* ix,unsigned n,int kind){'
    assert s.count(key)==1
    s=s.replace(key,key+'\n checkStream(p,ix,n,kind);')
    key='void cane_indexed(RasterPoint* page,unsigned start,const u16* ix,unsigned n,unsigned dirty){'
    if key in s:s=s.replace(key,key+'\n checkStream(page+start,ix,n,0);')
    Path('qa_stream.c').write_text(s,encoding='utf8')
    if make.use(['-x','c','-iquote',str(make.here),'-O3','-fno-math-errno','-fno-trapping-math','-c','qa_stream.c','-o','objects/qa_stream.o'],'qa_stream').returncode:
        raise RuntimeError(Path('logs/qa_stream.log').read_text()[-900:])
if __name__=='__main__':
    from checkxfb import read_areas
    a,b=map(read_areas,sys.argv[1:3])
    keys=sorted(a.keys()&b.keys())
    if not keys:raise ValueError('No matched telemetry')
    print('Common',len(keys),'unmatched',len(a.keys()^b.keys()))
    for i,name in enumerate(('x','y','z','u','v','color','highlight/fog','batch size and topology')):
        dif=[f'{m:03x}.{f}' for m,f in keys if a[m,f][i]!=b[m,f][i]]
        print(name,len(dif),dif[:6])
    if any(a[k]!=b[k] for k in keys):raise SystemExit(1)

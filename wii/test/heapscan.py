"""Track the largest MEM2 request per frame in a dedicated levels.py diagnostic."""
from pathlib import Path
import subprocess,sys
def instrument(make,main):
    s=(make.here/'arena.c').read_text()
    key=' if(ptr)used+=n;'
    assert s.count(key)==1
    s='volatile unsigned qaHeap[8];\n'+s.replace(key,key+'''
 if(ptr){
  qaHeap[1]+=n;
  if(n>qaHeap[0]&&n>=4096){
   qaHeap[0]=n;
   unsigned *sp;
   asm volatile("mr %0,1":"=r"(sp));
   for(int j=2;j<8;j++){
    unsigned next=(unsigned)sp;
    if(!(next&7)&&((next>=0x80004000&&next<0x817ffff8)||(next>=0x90000000&&next<0x93fffff8))){
     sp=(unsigned*)sp[0];next=(unsigned)sp;
     if(!(next&7)&&((next>=0x80004000&&next<0x817ffff8)||(next>=0x90000000&&next<0x93fffff8))){
      qaHeap[j]=sp[1];continue;
     }
    }
    qaHeap[j]=0;sp=0;
   }
  }
 }''')
    Path('qa_heap.c').write_text(s)
    if make.use(['-x','c','-c','qa_heap.c','-o','objects/qa_heap.o'],'qa_heap').returncode:
        raise RuntimeError(Path('logs/qa_heap.log').read_text()[-900:])
    return 'extern "C" volatile unsigned qaHeap[8];\n'+main.replace('    q5=qaTick();','''    q5=qaTick();
    qa_val[18]=qa_val[19]=119;
    for(unsigned j=0;j<8;j++){
     unsigned a=qaHeap[j];qaHeap[j]=0;
     for(int k=0;k<4;k++)qa_val[20+j*4+k]=a>>(24-k*8);
    }''')

if __name__=='__main__':
    from check_levels import out,folder,read
    tag=sys.argv[1]
    tool=out.parents[3]/'toolchain/opt/devkitpro/devkitPPC/bin/powerpc-eabi-addr2line.exe'
    elf=out/(sys.argv[2]+'.elf')
    top={}
    for f in folder(tag).glob('framedump*.png'):
        r=read(f)
        if not r or r[1]<18:continue
        a=read(f,True)
        if not a or a[0]!=0x7777:continue
        d=[((a[i]&65535)<<16)+(a[i+1]&65535) for i in range(1,17,2)]
        top[tuple(r[:2])]=d+[r[-1]]
    for k in sorted({k for k,i in top}):
        ids=sorted((i for x,i in top if k==x),key=lambda i:-top[k,i][1])[:4]
        for i in ids:
            d=top[k,i]
            print(hex(k),i,'largest',d[0],'total',d[1],'ms',d[8])
            if d[0]:
                cmd=[str(tool),'-e',str(elf),'-f','-C']+[hex(x-4) for x in d[2:8] if x]
                print(' / '.join(a.split('(')[0][:100] for a in subprocess.check_output(cmd,text=True).splitlines()[::2]))

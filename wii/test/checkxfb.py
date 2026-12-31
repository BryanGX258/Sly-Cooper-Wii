"""Compare XFB bytes before VI scanout using a rolling window of per-frame checksums."""
from readlevels import folder,read

def instrument(src,areas=False):
    marker=' // Two lines of binary sample data'
    assert src.count(marker)==1
    if areas:
        return src.replace(marker,''' // Locate mismatches before displaying the QA overlay. Split the picture
 // into upper and lower halves with four 160 px columns in each.
 if(qa_val[0]){
   const unsigned* raw=(const unsigned*)dst;
   qa_val[18]=qa_val[19]=119;
   for(unsigned k=0;k<8;k++){
    unsigned sum=2166136261u;
    const unsigned* p=raw+240*320*(k/4)+80*(k%4);
    for(unsigned y=0;y<240;y++,p+=320)for(unsigned x=0;x<80;x++)sum=(sum^p[x])*16777619u;
    for(unsigned j=0;j<4;j++)qa_val[20+4*k+j]=sum>>(24-j*8);
   }
 }
'''+marker)
    return src.replace(marker,''' // Test-only, run on the uncached XFB after GX_DrawDone and before
 // the telemetry or scanout. Compare all 640x480 YUV pixels including HUD.
 if(qa_val[0]){
   static unsigned samples[8];
   unsigned frame=qa_val[4]*256u+qa_val[5];
   const unsigned* raw=(const unsigned*)dst;
   unsigned sum=2166136261u;
   for(unsigned i=0;i<640*480/2;i++)sum=(sum^raw[i])*16777619u;
   samples[frame&7]=sum;
   qa_val[18]=qa_val[19]=119;
   for(unsigned i=0;i<8;i++)for(unsigned j=0;j<4;j++)
    qa_val[20+i*4+j]=samples[(frame-i)&7]>>(24-j*8);
 }
'''+marker)

def read_samples(tag):
    d={}
    files=sorted(folder(tag).glob('framedump_*.png'),key=lambda p:int(p.stem[10:]))
    for f in reversed(files):
        r=read(f)
        if not r or all((r[0],r[1]-i) in d for i in range(min(8,r[1]+1))):continue
        a=read(f,True)
        if not a or a[0]!=0x7777:continue
        for i in range(min(r[1]+1,8)):
            val=((a[1+2*i]&65535)<<16)|(a[2+2*i]&65535)
            key=r[0],r[1]-i
            if key in d and d[key]!=val:raise ValueError(('bad scanout',tag,key))
            d[key]=val
    if len(set(d.values()))<4:raise ValueError('No valid XFB samples for '+tag)
    return d

def read_inputs(tag):
    # Only for --dual --inputs. Decode the timing fields as three raw words.
    import struct
    states={}
    for f in folder(tag).glob('framedump_*.png'):
        r=read(f)
        if not r:continue
        key=tuple(r[:2])
        raw=bytes([round(x*4) for x in r[2:8]]+r[8:10])+struct.pack('>HH',round(10*r[10]),round(10*r[11]))
        value=struct.unpack('>III',raw)
        if key in states and states[key]!=value:raise ValueError(('conflicting telemetry',tag,key))
        states[key]=value
    return states

def read_areas(tag):
    data={}
    for f in folder(tag).glob('framedump_*.png'):
        r=read(f)
        if not r:continue
        a=read(f,True)
        if a and a[0]==0x7777:
            data[tuple(r[:2])]=[a[i:i+2] for i in range(1,17,2)]
    return data

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('reference')
    parser.add_argument('candidate')
    parser.add_argument('--frames',type=int,help='Require this many complete frames for each stage')
    parser.add_argument('--inputs',action='store_true',help='Compare the camera, model matrices and number of parts in --dual --inputs captures.')
    parser.add_argument('--areas',action='store_true',help='Read a pair of --areas builds. Only matched frames are compared.')
    args=parser.parse_args()
    fetch=read_areas if args.areas else read_samples
    a,b=map(fetch,(args.reference,args.candidate))
    keys=sorted(a.keys()&b.keys())
    if not keys:raise ValueError('No common frames')
    mismatch=[k for k in keys if a[k]!=b[k]]
    if args.inputs:
        left,right=map(read_inputs,(args.reference,args.candidate))
    for w in sorted({w for w,f in keys}):
        matched=[f for stage,f in keys if stage==w]
        if args.frames and matched!=list(range(args.frames)):raise ValueError(('incomplete',hex(w),len(matched)))
        print(hex(w),len(matched),'frames, mismatches',[f for k,f in mismatch if k==w])
        if args.inputs:
            common=[k for k in keys if k[0]==w and k in left and k in right]
            print('  input frames',len(common),'camera/model/count changes',
                  [sum(left[k][i]!=right[k][i] for k in common) for i in range(3)],
                  'different output with equal inputs',sum(left[k]==right[k] and a[k]!=b[k] for k in common))
        if args.areas:
            for i in range(8):
                dif=[f for k,f in mismatch if k==w and a[k,f][i]!=b[k,f][i]]
                if dif:print('  area',i,'frames',dif)
    print(len(keys),'common,',len(mismatch),'different,',len(a.keys()^b.keys()),'unmatched')
    if mismatch or (not args.areas and a.keys()!=b.keys()):raise SystemExit(1)

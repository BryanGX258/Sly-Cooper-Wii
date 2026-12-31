"""Compare the timing breakdown in short windows, matched by map and frame.

Only the periodic on-console counters in sweep.py cover every interval. The
values here are approximate (quarter ms per section) and only cover matched
PNG frame identifiers. Diagnostic profiles add overhead and do not measure FPS.
"""
import argparse,csv
from statistics import mean
from check_levels import out,folder,read,names

def capture(tag,ids,frames,watch):
    data={}
    for f in sorted(folder(tag).glob('framedump_*.png'),key=lambda p:int(p.stem[10:])):
        h=read(f)
        if not h or h[0] not in ids or not 18<=h[1]<frames-8:continue
        k=tuple(h[:2])
        row=[*h[2:8],h[-1]]
        if watch:
            x=read(f,True)
            if not x or x[0]!=0x7777:raise ValueError((tag,k,'wrong profile'))
            x=[v&65535 for v in x[1:]]
            row+=x[:13]+[x[15],x[16]&32767,int(bool(x[16]&32768))]
        data[k]=row
    return data

def windows(a,b,ids,step,frames,watch):
    fields='input_ms update_ms prepare_ms draw_ms ui_ms mem2_MiB work_ms'.split()
    if watch:
        fields+=' phys_us objects_us skin_us rigid_us lit_us reuse_vtx calls binds tev fifo_KiB lists_KiB stores_KiB waitGX_us vertex_KiB page_age full'.split()
    stages=names()
    matched=sorted(a.keys()&b.keys())
    for level in ids:
        for lo in range(18,frames-8,step):
            hi=min(lo+step,frames-8)
            keys=[k for k in matched if k[0]==level and lo<=k[1]<hi]
            if not keys:raise ValueError((level,lo,hi,'no matching samples'))
            row=dict(id=hex(level),name=stages[level],first=lo,last=hi-1,matched=len(keys))
            for field,left,right in zip(fields,zip(*(a[k] for k in keys)),zip(*(b[k] for k in keys)),strict=True):
                row['a_'+field]=round(mean(left),4)
                row['b_'+field]=round(mean(right),4)
            yield row

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('reference')
    p.add_argument('candidate')
    p.add_argument('--ids',nargs='+',type=lambda s:int(s,0),required=True)
    p.add_argument('--frames',type=int,default=246)
    p.add_argument('--step',type=int,default=22)
    p.add_argument('--cache-watch',action='store_true')
    args=p.parse_args()
    if args.step<=0 or args.frames<27:p.error('Invalid measurement window')
    a,b=[capture(tag,args.ids,args.frames,args.cache_watch) for tag in (args.reference,args.candidate)]
    result=list(windows(a,b,args.ids,args.step,args.frames,args.cache_watch))
    target=out/(args.reference+'-vs-'+args.candidate+'-windows.csv')
    with target.open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=result[0])
        w.writeheader()
        w.writerows(result)
    print(target.name,len(result),'windows,',sum(r['matched'] for r in result),'matched captures')

"""Measure full frame throughput separately from the paced VI scanout.

Launch only a levels.py --sweep --capacity build. The front buffer remains
on screen during the measurement and every GX copy still completes. The
normal title, frame clock, asset set and game simulation are untouched.
"""
from pathlib import Path
import csv, sys
from check_levels import out,folder,names,read

def once(s,a,b):
    if s.count(a)!=1:raise ValueError(a)
    return s.replace(a,b)

def instrument(main,host):
    # q0 is captured before the controller update. The interval ends at
    # the next q0, after GX_CopyDisp and GX_DrawDone plus loop overhead.
    main='extern "C" unsigned qaBackOnly;\n'+main
    main=once(main,'unsigned end=qa_scan[4]-8;', '''unsigned end=qa_scan[4]-8;
      qaBackOnly=i>=17 && i<end;''')
    main=once(main,'if(q5-q0>972000u)++over;','')
    main=once(main,'if(q5-q0>1012500u)++over60;','')
    main=once(main,'spans[count++]=q0-last;', '''{
        const unsigned dt=q0-last;
        spans[count++]=dt;
        if(dt>810000u)++over;
        if(dt>1012500u)++over60;
      }''')
    main=once(main,'qa_val[18]=qa_val[19]=119;\n       for(unsigned j=0;j<8;j++)',
              'qa_val[18]=qa_val[19]=117;\n       for(unsigned j=0;j<8;j++)')
    # Do not let normal sweep.py interpret this run as a paced measurement.
    header,flip=host.split('void cane_flip(')
    flip=once(flip,'void *dst=MEM_K0_TO_K1(framebuffer[page^=1]);',
        '''void *dst=MEM_K0_TO_K1(framebuffer[page^1]);
 if(!qaBackOnly)page^=1;''')
    flip=once(flip,' GX_CopyDisp(dst,1);GX_DrawDone();',
        ''' GX_CopyDisp(dst,1);GX_DrawDone();
 if(qaBackOnly)return;''')
    return main,header+'unsigned qaBackOnly;\nvoid cane_flip('+flip

def collect(tag,frames):
    if not 27<=frames<=282:raise ValueError(frames)
    stages=names()
    rows={}
    for f in sorted(folder(tag).glob('framedump_*.png'),key=lambda p:-int(p.stem[10:])):
        h=read(f)
        if not h or h[1]<frames-8 or h[0] in rows:continue
        a=read(f,True)
        if a[0]!=0x7575:continue
        n,total,work,draw,p95,peak,slow75,p50=[((a[i]&65535)<<16)+(a[i+1]&65535) for i in range(1,17,2)]
        slow60=a[17]&32767
        if n!=frames-26 or a[17]>=0 or not (0<=slow60<=slow75<=n and peak>=p95>=p50>0 and total>=work>=draw>0):
            raise ValueError((h[:2],a))
        rows[h[0]]=[h[0],stages[h[0]],n,60750000*n/total,total/(60750*n),
                    work/(60750*n),draw/(60750*n),p50/60750,p95/60750,peak/60750,slow75,slow60]
    if not rows:raise ValueError('No capacity samples')
    with (out/(tag+'-capacity.csv')).open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow('id name n fps mean_ms work_ms draw_ms median_ms p95_ms max_ms over75 over60'.split())
        for k in sorted(rows):w.writerow(rows[k])
    print(tag,len(rows),'scenes',sum(r[2] for k,r in rows.items() if k>=256),'map intervals')
    for k,r in sorted(rows.items()):
        if k>=256 and r[3]<75:print(f'{k:03X} {r[3]:.2f} fps, {r[4]:.3f} ms, {r[10]}/{r[2]} > 13.333 ms')
    return rows

if __name__=='__main__':collect(sys.argv[1],int(sys.argv[2]))

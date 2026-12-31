"""Compare matching sample ranges including the wait for VI on each loaded map."""
import csv, json, sys
from statistics import mean, median
from check_levels import names,read,folder,out
def scan(tag):
    cache=out/(tag+'-frames.json')
    if cache.exists():
        return {int(k):{int(i):v for i,v in d.items()} for k,d in json.loads(cache.read_text()).items()}
    d={}
    for p in sorted(folder(tag).glob('framedump_*.png'),key=lambda p:int(p.stem[10:])):
        r=read(p)
        if not r:continue
        k,i=r[0:2]
        d.setdefault(k,{})[i]=r[2:]
    cache.write_text(json.dumps(d))
    return d

def compare(base,new,begin=18,end=56):
    a=scan(base); b=scan(new)
    rows=[]
    for k,label in names().items():
        if k not in a or k not in b:continue
        ids=sorted(set(a[k])&set(b[k])&set(range(begin,end)))
        if len(ids)<8:continue
        def measure(d):
            intervals=[d[k][i][-2] for i in ids]
            if min(intervals)<=0:raise ValueError((k,intervals))
            # VI cannot display more than its NTSC refresh rate. Timestamp
            # truncation and matching subsets may otherwise report >60.
            return min(60000/1001,1000/mean(intervals)),median(d[k][i][-1] for i in ids),sorted(intervals)[int(.95*len(intervals))]
        x,xc,xp=measure(a);y,yc,yp=measure(b)
        rows.append([k,label,len(ids),x,y,100*(y/x-1),xc,yc,xp,yp])
    return rows

if __name__=='__main__':
    a,b=sys.argv[1:3]
    rows=compare(a,b,*map(int,sys.argv[3:5]))
    with (out/(b+'-compare.csv')).open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow('id name n fps_base fps_build gain_pct cost_base cost_build p95_base p95_build'.split())
        w.writerows(rows)
    for k,label,n,x,y,p,xc,yc,xp,yp in rows:
        print(f'{k:03X} {n:2d} {x:4.1f}->{y:4.1f} {p:+5.1f}% {xc:4.1f}->{yc:4.1f} {label}')
    perf=[r[5] for r in rows if r[0]>=256]
    print(len(perf),'maps. Median',round(median(perf),1),'reached',sum(g>=60 for g in perf),'regressed',sum(g<0 for g in perf))

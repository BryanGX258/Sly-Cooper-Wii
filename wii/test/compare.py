"""Compare the frame work measured before cane_flip in two isolated profiles."""
import json,sys
from check_levels import names,read,folder,out
from statistics import median
def readings(profile):
    rows={}
    for f in sorted(folder(profile).glob('framedump_*.png'),key=lambda p:int(p.stem[10:])):
        r=read(f)
        if r:rows.setdefault(r[0],{})[r[1]]=r
    return rows

def compare(baseline,build):
    a,b=map(readings,(baseline,build))
    bench=[]
    for k,name in names().items():
        if k not in a or k not in b:continue
        frames=set(a[k])&set(b[k])&set(range(18,70))
        if len(frames)<25:raise ValueError((name,len(frames)))
        x,y=[median(d[k][j][-1] for j in frames) for d in (a,b)]
        print(hex(k),name,len(frames),round(x,2),round(y,2),round(100-100*y/x,1))
        bench.append((k,len(frames),x,y,100-100*y/x))
    print('median',median(row[4] for row in bench))
    return bench
if __name__=='__main__':
    result=compare(*sys.argv[1:3])
    (out/'bench04.json').write_text(json.dumps(result))

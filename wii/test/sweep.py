"""Decode the on-console summary from levels.py --sweep. Use fresh profiles."""
from pathlib import Path
import sys,csv
from statistics import median
from check_levels import out,read,names,folder
def collect(tag,frames):
 if not 27<=frames<=282:raise ValueError(frames)
 dest=out/(tag+'-sweep.csv')
 stages=names()
 rows={}
 files=sorted(folder(tag).glob('framedump_*.png'),key=lambda p:int(p.stem[10:]))
 for f in reversed(files):
  data=read(f)
  if not data:continue
  k,i=data[:2]
  if k in rows or i<frames-8 or k not in stages:continue
  a=read(f,True)
  if not a or a[0]!=0x7777:continue
  r=[((a[j]&65535)<<16)+(a[j+1]&65535) for j in range(1,17,2)]
  n,total,work,draw,p95,peak,over,p50=r
  assert n==frames-26 and total>0 and 0<=over<=n and peak>=p95>=p50>0,(k,i,r)
  ms=total/(n*60750)
  rows[k]=[k,stages[k],n,min(60000/1001,1000/ms),ms,work/(n*60750),draw/(n*60750),p50/60750,p95/60750,peak/60750,over]
 with dest.open('w',newline='') as file:
  w=csv.writer(file)
  w.writerow('id name n fps mean_ms work_ms draw_ms median_ms p95_ms max_ms work_over_16ms'.split())
  for k,r in sorted(rows.items()):w.writerow(r)
 print(tag,'scenes',len(rows),'samples',sum(r[2] for r in rows.values()))
 if len(rows)>8 and len(rows)<len(stages):print('missing',list(hex(k)for k in stages if k not in rows))
 return rows
def table(tag):
 with (out/(tag+'-sweep.csv')).open() as f:
  return {int(row['id']):row for row in csv.DictReader(f)}
def compare(a,b):
 left,right=table(a),table(b)
 gains=[]
 for k in sorted(left.keys()&right.keys()):
  x,y=left[k],right[k]
  assert x['n']==y['n']
  p,q=float(x['fps']),float(y['fps'])
  gain=100*(q/p-1)
  if k>=256:gains.append(gain)
  print(f"{k:03X} {p:4.1f}->{q:4.1f} {gain:+5.1f}% {float(x['work_ms']):4.1f}->{float(y['work_ms']):4.1f} {y['name']}")
 print('Maps',len(gains),'gain',median(gains),'regressed',sum(x<0 for x in gains))
if __name__=='__main__':
 if sys.argv[2].isdigit():collect(sys.argv[1],int(sys.argv[2]))
 else:compare(*sys.argv[1:3])

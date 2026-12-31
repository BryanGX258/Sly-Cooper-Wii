"""Compare matching test images without the telemetry strip. Use --lockstep only."""
import sys
from collections import defaultdict
from PIL import Image,ImageChops,ImageStat
from readlevels import read,folder
def index(profile):
 r={}
 for f in sorted(folder(profile).glob('framedump_*.png')):
  d=read(f)
  if d and d[1]>=12:
   # In 480i, match the same scan phase via the first white timing marker.
   with Image.open(f) as im:
    phase=next(y for y in range(15) if im.getpixel((19,y))[0]>125)
   r[(d[0],d[1],phase)]=f
 return r
def compare(a,b):
 ref=index(a)
 cur=index(b)
 rows=defaultdict(list)
 for k in sorted(ref.keys()&cur.keys()):
  if k[1]%2:continue
  with Image.open(ref[k]) as x, Image.open(cur[k]) as y:
   diff=ImageChops.difference(x.convert('RGB'),y.convert('RGB')).crop((0,65,x.width,x.height))
   value=ImageStat.Stat(diff)
   rows[k[0]].append((k[1],sum(value.mean)/3,max(z[1] for z in value.extrema)))
 for k,a in rows.items():
  print(hex(k),len(a),'equal',sum(m==0 for _,v,m in a),'worst',max(a,key=lambda u:u[1]))
 return rows
if __name__=='__main__':compare(*sys.argv[1:3])

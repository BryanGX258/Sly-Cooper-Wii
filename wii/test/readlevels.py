from pathlib import Path
import sys,statistics
from PIL import Image
def read(f,extra=False):
 with Image.open(f) as im:
  w,h=im.size
  row=im.convert('L')
  data=[sum((128>>k) for k in range(8) if row.getpixel((int(w*(20+(j%9*8+k)*8)/640),int(h*(8+10*(j//9))/480)))>127) for j in range(54 if extra else 18)]
  if data[:2]!=[211,54]:return None
  if extra:
   import struct
   return struct.unpack('>18h',bytes(data[18:]))
  return [256*data[2]+data[3],256*data[4]+data[5]]+[x/4 for x in data[6:12]]+data[12:14]+[(256*data[j]+data[j+1])/10 for j in (14,16)]
def folder(n):
 return Path(__file__).parent/('User-'+n)/'Dump/Frames'
def report(n,step=1):
 d={}
 for f in sorted(folder(n).glob('framedump_*.png'), key=lambda p:int(p.stem.split('_')[1]))[::step]:
  try:r=read(f)
  except OSError:continue
  if not r:continue
  d.setdefault(r[0],[]).append(r[1:])
 print(n,'level / last / input, update, prepare, draw, HUD, MEM2, UI, wipe, interval, cost (medians)')
 for k,rows in d.items():
  print(hex(k),rows[-1][0],*[round(statistics.median(x),2) for x in list(zip(*(rows[len(rows)//3:])))[1:]])
 return d
if __name__=='__main__':
 for n in sys.argv[1:]:report(n,5)

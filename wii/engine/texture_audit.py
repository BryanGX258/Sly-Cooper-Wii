"""Locate and validate the v17 bitmap directory in each original PCBRX file for off-console QA."""
from pathlib import Path
import json,struct,collections
worlds=Path(__file__).resolve().parent.parent/'disc/runtime/Worlds'
def table(p):
 with p.open('rb') as f:
  b=f.read(160000)
  f.seek(-8,2)
  k,x=struct.unpack('<4sI',f.read(8))
 end=p.stat().st_size-(x+8 if k==b'PLOC' else 0)
 for i in range(40,len(b)-40):
  if b[i+4:i+12]!=b'\x08\0\0\0\x08\0\0\0':continue
  n=struct.unpack_from('<I',b,i)[0]
  if not 1<n<8192 or i+4+n*32>len(b):continue
  a=list(struct.iter_unpack('<8I',b[i+4:i+4+n*32]))
  if not all(1<=w<=2048 and 1<=h<=2048 and c<=2 for w,h,z,m,r,o,l,c in a):continue
  start=end-max(t[4]+t[5] for t in a)
  if start%16:continue
  gx=0
  for w,h,z,m,r,o,l,c in a:
   assert 1<=m<=16
   size=0
   for level in range(m):
    size+=w*h*4 if c==0 else ((w+3)//4)*((h+3)//4)*(8 if c==1 else 16)
    gx+=((w+7)//8)*((h+7)//8)*32 if c==1 else ((w+3)//4)*((h+3)//4)*64
    w,h=max(1,w//2),max(1,h//2)
   assert size==r
  return dict(path=str(p.relative_to(worlds).as_posix()),directory=i,count=n,start=start,end=end,gx=gx,largest=max(max(t[0],t[1]) for t in a),mips=max(t[3] for t in a),formats=dict(collections.Counter(t[-1] for t in a)))
 raise ValueError(p)
if __name__=='__main__':
 a=[]
 for p in sorted(worlds.rglob('*.brx')):
  try:a.append(table(p))
  except ValueError:print('unknown',p.stem)
 print(len(a),sum(t['count'] for t in a),max(t['gx'] for t in a),max(t['largest'] for t in a),max(t['mips'] for t in a))
 Path(__file__).with_name('textures.json').write_text(json.dumps(a,indent=2))

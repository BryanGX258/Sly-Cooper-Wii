"""Private Dolphin SDHC fixture built from the user's local PAL export.

Writes a regular FAT32 image only, never opens volumes or replaces an existing
file. No admin privileges or extra Python packages needed. Use 'python sd.py'
once after layout.py. All tests use the image at wii/test/card/sd.raw.
"""
from pathlib import Path
import os,struct,json,hashlib,re,shutil,sys
here=Path(__file__).resolve().parent
runtime=here.parent/'disc/runtime'
card=here/'card'
save_test='--save-fixture' in sys.argv
image=card/('save-test.raw' if save_test else 'sd.raw')
block=512
sectors=(1 if save_test else 4)*1024*1024*1024//block
spc=16
cluster=block*spc
reserved=32
sectorsfat=4096
first=(reserved+2*sectorsfat)*block
clusters=(sectors-first//block)//spc
assert 65525<clusters<sectorsfat*block//4-2
def pack(a,pos,fmt,*args):
 struct.pack_into('<'+fmt,a,pos,*args)
def boot():
 a=bytearray(block)
 pack(a,0,'3s8sHBHBHHBHHHII',b'\xeb\x58\x90',b'MSWIN4.1',512,spc,reserved,2,0,0,248,0,63,255,0,sectors)
 pack(a,36,'IHHIHH',sectorsfat,0,0,2,1,6)
 pack(a,64,'BBBI11s8s',128,0,41,0x534c5931,b'SLY1TEST   ',b'FAT32   ')
 a[510:]=b'\x55\xaa'
 return a
def fsinfo(nextfree):
 a=bytearray(block)
 pack(a,0,'I',0x41615252)
 pack(a,484,'III',0x61417272,clusters-(nextfree-2),nextfree)
 pack(a,508,'I',0xaa550000)
 return a
def entries(name,alias,directory,head,length=0):
 short=alias.encode("ascii")
 assert len(short)==11
 if name:
  check=0
  for b in short:check=(((check>>1)|((check&1)<<7))+b)&255
  text=name.encode('utf-16le')
  assert 0<len(text)<=510
  if len(text)%26:
   text+=b'\x00\x00'
   text+=b'\xff'*((-len(text))%26)
  for pos in reversed(range(0,len(text),26)):
   record=bytearray(32)
   record[0]=1+pos//26+(0x40 if pos+26==len(text) else 0)
   record[1:11]=text[pos:pos+10]
   record[11]=0x0f
   record[13]=check
   record[14:26]=text[pos+10:pos+22]
   record[28:]=text[pos+22:pos+26]
   yield record
 rec=bytearray(32)
 rec[:11]=short
 rec[11]=16 if directory else 32
 date=(2026-1980)<<9 | 12<<5 | 14
 pack(rec,14,'HHHHHHHI',0,date,date,head>>16,0,date,head&0xffff,length)
 yield rec
def build():
 if image.exists():raise FileExistsError(f'Existing test card retained at {image}')
 manifest=json.loads((runtime.parent/'inventory.json').read_text())
 files={p.relative_to(runtime).as_posix():p for p in runtime.rglob('*') if p.is_file()}
 expected={e['path']:e['sha256'] for e in manifest['files']}
 assert set(files)==set(expected)|{'extraction_manifest.json'}
 card.mkdir(exist_ok=True)
 if shutil.disk_usage(card).free<sectors*block+1024**3:raise OSError('Not enough free space')
 # Build a small in-memory directory tree. Plan every cluster before writing.
 tree={'apps':{'sly1':{'save':{}}}}
 if save_test:
  tree['apps']['sly1']['SAVE_FIXTURE_ONLY']={}
  files={k:files[k] for k in ['extraction_manifest.json','Worlds/Splash/Splash.brx']}
 for name,p in sorted(files.items()):
  folder=tree['apps']['sly1']
  for component in name.split('/')[:-1]:folder=folder.setdefault(component,{})
  folder[p.name]=p
 fat=bytearray(sectorsfat*512)
 pack(fat,0,'II',0x0ffffff8,0x0fffffff)
 nextfree=2
 def alloc(size):
  nonlocal nextfree
  if not size:return 0
  count=(size+cluster-1)//cluster
  head=nextfree;nextfree+=count
  assert nextfree<=clusters+2
  for a in range(head,nextfree):pack(fat,4*a,'I',a+1 if a+1<nextfree else 0x0fffffff)
  return head
 dirs=[];payload=[]
 def folder(tree,parent):
  slots=3+sum(1+(len(name.encode('utf-16le'))+25)//26 for name in tree)
  start=alloc(slots*32)
  rows=[]
  if start!=2:
   rows.extend(entries('', '.          ',True,start))
   rows.extend(entries('', '..         ',True,parent if parent!=2 else 0))
  else:rows.append(b'SLY1TEST   '+b'\x08'+bytes(20))
  for j,(name,child) in enumerate(tree.items(),1):
   if isinstance(child,dict):
    alias=f'D{j:07d}   ';address=folder(child,start);length=0
   else:
    ext=re.sub('[^A-Z0-9]','',child.suffix.upper())[:3].ljust(3)
    alias=f'F{j:07d}{ext}';length=child.stat().st_size;address=alloc(length)
    payload.append((address,child,length))
   rows.extend(entries(name,alias,isinstance(child,dict),address,length))
  raw=b''.join(rows)
  assert len(raw)+32<=slots*32
  dirs.append((start,raw))
  return start
 assert folder(tree,0)==2
 print('FAT32',len(dirs),'folders,',len(payload),'files;',nextfree-2,'clusters used',flush=True)
 dst=image.with_suffix('.pending')
 def pos(n):return first+(n-2)*cluster
 with dst.open('xb') as f:
  f.truncate(sectors*block)
  for copy in (0,6):
   f.seek(copy*block);f.write(boot());f.write(fsinfo(nextfree))
  f.seek(reserved*block);f.write(fat);f.write(fat)
  for head,raw in sorted(dirs):
   f.seek(pos(head));f.write(raw)
  for head,p,length in payload:
   name=p.relative_to(runtime).as_posix()
   d=hashlib.sha256()
   if not length:continue
   f.seek(pos(head))
   with p.open('rb') as src:
    while data:=src.read(2**20):
     d.update(data);f.write(data)
   assert f.tell()==pos(head)+length
   if name in expected and d.hexdigest()!=expected[name]:
    raise ValueError('Content changed: '+name)
  f.flush();os.fsync(f.fileno())
 dst.rename(image)
 print('Ready',image,flush=True)
if __name__=='__main__':build()

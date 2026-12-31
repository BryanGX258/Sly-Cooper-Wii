"""Validate the single-language retail export and stage the on-device directory."""
from pathlib import Path
from collections import Counter
import struct,wave,hashlib,json,shutil,os
root=Path(__file__).resolve().parent
data=root/'pal-es'
target=root/'runtime'
def stage():
 files={}
 def add(p,d):
  if d in files: raise RuntimeError(d)
  files[d]=p
 kinds=Counter()
 video=set()
 voices=set()
 for p in sorted(data.rglob('*')):
  if not p.is_file():continue
  d=p.relative_to(data)
  ext=p.suffix
  if ext=='.brx':
   if not p.stem.endswith('_Rebuilt'):continue
   orig=p.stem[:-8];assert d.parent.parent.name==orig and d.parent.name=='Spanish',(orig,d)
   d=d.parent.parent/(orig+'.brx')
   with p.open('rb') as f: assert f.read(8)==b'PCBR\x11\0\0\0',p
  elif ext=='.wav':
   with wave.open(str(p)) as w:
    assert w.getframerate()>0 and w.getnframes()>0 and w.getsampwidth()==2
    assert w.getnframes()*2*w.getnchannels()<=p.stat().st_size
   if d.parts[0]=='Cutscenes':voices.add(p.stem)
   else:kinds[p.parent.name]+=1
  elif ext=='.m2v':
   video.add(p.stem)
   with p.open('rb') as f:assert b'\x00\x00\x01\xb3' in f.read(8192),p
  elif ext in ('.bnk','.mus'):
   with p.open('rb') as f:
    typ,n=struct.unpack('<II',f.read(8))
    assert 0<n<=32 and typ in (1,2,3),p
    for j in range(n):
     off,size=struct.unpack('<II',f.read(8))
     assert off+size<=p.stat().st_size,(p,j,off,size)
  else:continue
  add(p,d);kinds[ext]+=1
 assert video==voices,(video-voices,voices-video)
 assert (kinds['.brx'],kinds['.bnk'],kinds['.mus'],kinds['.m2v'],kinds['.wav'])==(46,7,38,17,1412),kinds
 print(kinds,flush=True)
 entries=[]
 for d,p in files.items():
  f=target/d;f.parent.mkdir(exist_ok=True,parents=True)
  if not f.exists():
   try:os.link(p,f)
   except OSError:shutil.copy2(p,f)
  with f.open('rb') as h:digest=hashlib.file_digest(h,'sha256').hexdigest()
  if not f.samefile(p):
   with p.open('rb') as h:assert digest==hashlib.file_digest(h,'sha256').hexdigest(),p
  entries.append(dict(path=d.as_posix(),size=f.stat().st_size,sha256=digest))
 manifest=dict(schemaVersion=1,levelFormat='PCBRX',levelFormatVersion=17,region='PAL',serial='SCES-50917',languages=['Spanish'],voiceLanguages=['Spanish'])
 (target/'extraction_manifest.json').write_text(json.dumps(manifest,indent=2))
 info=dict(counts=kinds,totalBytes=sum(e['size'] for e in entries),files=entries)
 (root/'inventory.json').write_text(json.dumps(info,indent=2))
 print('Files',len(entries),'bytes',info['totalBytes'])
if __name__=='__main__':stage()

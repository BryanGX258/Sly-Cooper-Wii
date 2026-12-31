from link import *
import struct
worlds=here.parent/'disc/runtime/Worlds'
def blobs():
 headers=bytearray()
 for p in sorted(worlds.rglob('*.brx')):
  with p.open('rb') as f:headers+=f.read(40)
 assert len(headers)==46*40
 with (worlds/'Paris/Paris.brx').open('rb') as f:
  f.seek(116182);paris=f.read(311701)
  assert struct.unpack_from('<H',paris,4)[0]==7116
  f.seek(11947454);face=f.read(12127475-11947454)
  f.seek(16863056+3251776);face+=f.read(8192)
  f.seek(16863056+3268672);face+=f.read(512)
  assert len(face)==188725
 with (worlds.parent/'Cutscenes/Cutscene_16.m2v').open('rb') as f:movie=f.read(600000)
 data=dict(face=face,movie=movie,splash=(worlds/'Splash/Splash.brx').read_bytes(),headers=headers,paris=paris,bank=(worlds/'Sound Banks/Common.bnk').read_bytes(),mus=(worlds/'Music/MUSID_15B.mus').read_bytes())
 asm='.section .rodata\n';hdr=''
 for name,b in data.items():
  Path(name+'.bin').write_bytes(b)
  asm+=f'.balign 32\n.global data_{name}\ndata_{name}:\n.incbin "{name}.bin"\n'
  hdr+=f'#define SIZE_{name.upper()} {len(b)}\n'
 Path('samples.S').write_text(asm);Path('sizes.h').write_text(hdr)
def obj(args,name):
 r=use([*args,'-o',name+'.o'],name)
 if r.returncode:print(r.stdout.decode('utf8','replace')[-1710:]);sys.exit(1)
if '--link' not in sys.argv:
 blobs()
 obj(['-c','samples.S'],'samples')
 obj(['-c','-x','c',str(here/'console.c')],'console')
 obj(['-c','-include','pch.h','-iquote','.',str(here/'probe.cpp')],'probe')
link(['probe.o','console.o','samples.o']+['objects/'+n+'.o' for n in ['bis','geom','jump','util','mixer','runtime_error','clock','math','shd','gl','gx','mesh','glob','cm','gui','font','Input','ps2input','game','movie','display']]+['objects/'+n+'.o' for n in video.extra if n.startswith('mp_')],'check')

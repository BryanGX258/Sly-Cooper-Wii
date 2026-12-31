"""Cross-compile the original Sly1-safehouse single-player sources for Wii."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import sys,os,subprocess,shutil,re,json,time
here=Path(__file__).resolve().parent
root=here.parents[1]
sdk=Path(os.environ.get('DEVKITPRO',root.parent/'toolchain/opt/devkitpro'))
cc=str(sdk/'devkitPPC/bin/powerpc-eabi-g++.exe')
os.environ['PATH']=str(sdk/'devkitPPC/bin')+';'+os.environ['PATH']
os.environ['DEVKITPRO']=str(sdk)
src=root/'src'; game=src/'Sly1-Release'
out=here/'out'
out.mkdir(exist_ok=True)
sys.path.insert(0,str(here))
os.chdir(out)
for d in ('Sly1-Release','platform','objects','logs'): Path(d).mkdir(exist_ok=True)
flags=['-Os','-std=gnu++20','-DHW_RVL','-DGEKKO','-DCANE_WII','-DGLFW_INCLUDE_NONE','-DGLM_ENABLE_EXPERIMENTAL','-DGLM_FORCE_PURE','-mrvl','-mcpu=750','-meabi','-mhard-float','-fno-strict-aliasing','-Wno-invalid-offsetof','-ffunction-sections','-fdata-sections','-fmax-errors=10','-Wno-psabi','-isystem',str(src/'Libraries/include'),'-isystem',str(sdk/'libogc/include'),'-I',str(root/'ps2wii/wii-input/include'),'-iquote','Sly1-Release','-iquote','platform']
def write(path,buf):
 p=Path(path)
 if p.exists() and p.read_bytes()==buf:return
 p.parent.mkdir(exist_ok=True,parents=True)
 p.write_bytes(buf)
from adapt import amend,shaders
import sim05
import geometry_memory,bsp_port,fields,audio_port,video,native,gui,window,saving,mesh,world,hud,renderer,boot
def prepare():
 renderer.setup(write)
 world.setup(write)
 hud.setup(write)
 mesh.setup(write)
 gui.setup(write)
 audio_port.setup(write)
 video.generate(write)
 native.setup(write)
 write("Sly1-Release/embedded_shaders.h",shaders(game))
 for s in [src/'platform'/'platform.h',*game.rglob('*.h'),*game.glob('*.cpp')]:
  dest=s.relative_to(src)
  buf=s.read_bytes()
  if s.name=='platform.h':
   buf=re.sub(b'    std::vector<char> path\\(4096\\);.*?return fs::current_path\\(\\);',b'    return fs::path("sd:/apps/sly1");\n#endif',buf,flags=re.S)
  buf=mesh.apply(s.name,saving.apply(s.name,gui.apply(s.name,buf)))
  prepared=audio_port.wavadapt(buf.decode('utf-8-sig')).encode() if s.name=='sound.cpp' else native.main(buf) if s.name=='main.cpp' else video.patch(buf) if s.name=='fmv.cpp' else amend(s.name,buf)
  write(dest,sim05.apply(s.name,geometry_memory.apply(s.name,fields.apply(s.name,bsp_port.apply(s.name,boot.apply(s.name,renderer.apply(s.name,world.apply(s.name,hud.apply(s.name,window.apply(s.name,prepared))))))))))
 heads=['platform/platform.h']+['Sly1-Release/'+name+'.h' for name in 'sw save freeze act wr shadow fader splicemap gc'.split()]
 write('pch.h',(''.join('#include "'+h+'"\n' for h in heads)).encode())
def use(args,log):
 actual=[f for f in flags if f not in ('-std=gnu++20','-Wno-invalid-offsetof')] if '-x' in args and 'c' in args else flags
 r=subprocess.run([cc,*actual,*args],stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 Path('logs/'+log+'.log').write_bytes(r.stdout)
 return r
def build(name):
 target='objects/'+name+'.o'
 args=['-include','pch.h'] if name!='alo' else ['-DALO_IMPLEMENTATION']
 paths={'mixer':Path('platform/mixer.cpp'),'ps2input':root/'ps2wii/wii-input/src/input.cpp'}
 paths.update({i:here/(i+'.c') for i in ['gx','raster','hud','arena']})
 paths['alloc']=here/'alloc.cpp'
 paths['mesh']=here/'mesh.c'
 paths['gui']=here/'gui.c'
 paths.update(video.extra)
 paths.update(native.files)
 if name in paths:args=['-x','c'] if name in ('gx','gui','mesh','arena','hud','raster') else []
 if name in native.files:args=native.inc
 if name=='wii_host' and os.environ.get('SLY_PROFILER'):args=args+['-DSLY_PROFILER']
 if name in video.extra:args=video.inc+(['-x','c','-O3'] if name!='movie' else ['-iquote','.'])
 if name in ('sound','gx','arena','alloc'):args+=['-O3']
 if name in ('mixer','render','raster','mesh','ms','light','glob','shadow','hud','gui','alo','math','jt','mark','so','update','tail','act','asega','geom','xp','bsp','cm','solve','step','cptn','sma','wr','freeze','splat','dzg','bbmark','tv','binoc'):args+=['-O3','-fno-math-errno','-fno-trapping-math']
 r=use([*args,'-c',str(paths.get(name,'Sly1-Release/'+name+'.cpp')),'-o',target],name)
 if r.returncode:
  Path(target).unlink(missing_ok=True)
  print(name,next((l for l in r.stdout.decode(errors='replace').splitlines() if 'error:' in l),str(r.returncode))[:210],flush=True)
  return False
 return True
def all_names():
 return [p.stem for p in game.glob('*.cpp') if p.stem!='spu_reverb_xapo']+['mixer','ps2input','gx','gui','mesh','raster','hud','arena','alloc']+list(video.extra)+list(native.files)
def main():
 args=sys.argv[1:]
 prepare()
 if '--reuse' not in args:
  r=use(['-x','c++-header','pch.h','-o','pch.h.gch'],'pch')
  if r.returncode:print(r.stdout.decode(errors='replace')[-3200:]);sys.exit(1)
  print('PCH ready',flush=True)
 if not args:return
 names=all_names()
 if '--all' not in args:names=[v for v in args if not v.startswith('--')]
 if '--missing' in args:names=[n for n in names if not Path('objects/'+n+'.o').exists()]
 with ThreadPoolExecutor(max_workers=9) as pool:
  ok=list(pool.map(build,names))
 print('compiled',sum(ok),'of',len(ok))
 if not all(ok):sys.exit(1)
if __name__=='__main__':main()

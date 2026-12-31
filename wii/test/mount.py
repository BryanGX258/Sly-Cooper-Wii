"""Build an independent Wii read test against the current libfat and cane_mount objects."""
from pathlib import Path
import subprocess,os,sys
here=Path(__file__).resolve().parent
root=here.parent
sdk=Path(os.environ.get('DEVKITPRO',root.parents[1]/'toolchain/opt/devkitpro')).resolve()
objs=root/'engine/out/objects'
build=here/'probe'
runtime=root/'disc/runtime'
build.mkdir(exist_ok=True)
os.environ['PATH']=str(sdk/'devkitPPC/bin')+';'+os.environ['PATH']
os.environ['DEVKITPRO']=str(sdk)
files=[('Manifest / nombre largo',runtime/'extraction_manifest.json'),('Splash',runtime/'Worlds/Splash/Splash.brx'),('Paris',runtime/'Worlds/Paris/Paris.brx'),('Musica',runtime/'Worlds/Music/MUSID_15B.mus'),('Banco Common',runtime/'Worlds/Sound Banks/Common.bnk'),('Video 266 MB, inicio + final',runtime/'Cutscenes/Cutscene_02.m2v'),('Ruta mas larga',max((p for p in runtime.rglob('*') if p.is_file()),key=lambda p:len(str(p))))]
data='struct File{const char* label,*path;unsigned size;unsigned char start[32],end[32];};\nstatic const File files[]={\n'
for label,p in files:
 with p.open('rb') as h:
  start=h.read(32);h.seek(-32,2);end=h.read(32)
 data+='{"'+label+'","'+p.relative_to(runtime).as_posix()+'",'+str(p.stat().st_size)+',{'+','.join(map(str,start))+'},{'+','.join(map(str,end))+'}},\n'
(build/'samples.h').write_text(data+'};\n')
cxx=sdk/'devkitPPC/bin/powerpc-eabi-g++.exe'
flags=['-Os','-std=gnu++20','-DHW_RVL','-DGEKKO','-mrvl','-mcpu=750','-meabi','-mhard-float','-Wall','-Wl,--gc-sections','-ffunction-sections','-fdata-sections','-isystem',str(sdk/'libogc/include'),'-L'+str(sdk/'libogc/lib/wii'),'-I.']
mode='mount'
if '--save' in sys.argv:
 mode='save'
 src=(root/'engine/out/Sly1-Release/save.cpp').read_text('utf-8-sig')
 def piece(start,stop):
  a=src.index(start)
  return src[a:src.index(stop,a)+len(stop)]+'\n'
 code=piece('constexpr char kSaveMagic','kSettingsVersion = 15;')+piece('struct SaveFileHeader','};')+piece('struct SettingsFileHeader','};')
 code+=piece('uint32_t SaveChecksum(','\n}')+piece('namespace wii_save {','\n}\n}')
 (build/'saving.h').write_text(code)
 flags+=['-DSAVE_TEST']
subprocess.run([cxx,*flags,here/'mount.cpp',objs/'wii_host.o',*objs.glob('fat_*.o'),'-logc','-lm','-o',mode+'.elf'],cwd=build,check=True)
subprocess.run([sdk/'tools/bin/elf2dol.exe',mode+'.elf',mode+'.dol'],cwd=build,check=True)

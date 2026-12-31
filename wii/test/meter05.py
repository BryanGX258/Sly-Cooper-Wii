"""Optional Homebrew Channel instrument. Uses the installed data in apps/sly1."""
from pathlib import Path
import sys,zipfile,os
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'engine'))
import make,link
def build():
 main=Path('Sly1-Release/main.cpp').read_text(encoding='utf8')
 code=(here/'meter05.inc').read_text(encoding='utf8')
 main=main.replace('namespace {\nbool s_runningFrame',code+'\nnamespace {\nbool s_runningFrame')
 assert 'namespace meter05' in main
 main=main.replace('    g_joy.Update(nullptr);','    meter05::begin();g_joy.Update(nullptr);')
 main=main.replace('        if (g_fRenderModels == true','        meter05::beginDraw=meter05::tick();\n        if (g_fRenderModels == true')
 main=main.replace('    cane_flip(rgbaSky.r,rgbaSky.g,rgbaSky.b);','    unsigned beforeCopy=meter05::tick();cane_flip(rgbaSky.r,rgbaSky.g,rgbaSky.b);meter05::end(beforeCopy);')
 main=main.replace(' if(g_psw)DeleteWorld(g_psw);',' meter05::flush();if(g_psw)DeleteWorld(g_psw);')
 host=(make.here/'wii_host.c').read_text()
 idx=host.index('void cane_flip(')
 host=host[:idx]+'''unsigned meterWait05,meterGX05,meterDrain05;
static inline unsigned stamp05(void){unsigned x;asm volatile("mftb %0":"=r"(x)::"memory");return x;}
'''+host[idx:].replace(' awaitPage();',' unsigned t0=stamp05();GX_DrawDone();meterDrain05=stamp05()-t0;t0=stamp05();awaitPage();meterWait05=stamp05()-t0;').replace(' GX_CopyDisp(dst,1);GX_DrawDone();',' unsigned t1=stamp05();GX_CopyDisp(dst,1);GX_DrawDone();meterGX05=stamp05()-t1;')
 Path('Sly1-Release/meter_main.cpp').write_text(main,encoding='utf8')
 Path('meter_host.c').write_text(host,encoding='utf8')
 for obj,flags in [('meter_main',['-include','pch.h','Sly1-Release/meter_main.cpp']),('meter_host',make.native.inc+['meter_host.c'])]:
  if make.use(flags+['-c','-o','objects/'+obj+'.o'],obj).returncode:raise RuntimeError(Path('logs/'+obj+'.log').read_text()[-1080:])
 rep={'main':'meter_main','wii_host':'meter_host'}
 link.link(['objects/'+rep.get(n,n)+'.o' for n in sorted(make.all_names(),key=lambda k:k+'.o')],'meter05')
if __name__=='__main__':build()

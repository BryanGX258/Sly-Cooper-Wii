"""Minimal platform changes applied to a clean copy of 7d4e9ef."""
import subprocess, sys, re
from pathlib import Path
here=Path(__file__).resolve().parent
def sub(s,a,b):
 if a not in s: raise ValueError(a)
 return s.replace(a,b)
def amend(name,buf):
 if name in ['blot.h','resp.h','blot.cpp','prompt.cpp']:
  src=here.parents[1]/'src/Sly1-Release'
  h='blot.h' if name.startswith('blot') else 'resp.h'
  header=(src/h).read_text(encoding='utf-8-sig')
  key='inline std::unordered_map<int, BLOT*> s_apblot' if h=='blot.h' else 'inline PRD s_mpprkprd[PRK_Max]'
  a=header.index(key)
  b=header.index('\n};',a)+3
  if name.endswith('.h'):return (header[:a]+'extern '+key[7:]+';'+header[b:]).encode()
  return buf+b'\n'+header[a+7:b].encode()+b'\n'
 if name in ['basic.h','basic.cpp','shdanimdec.h','shdanim.cpp','cpman.h','cpman.cpp']:
  # The upstream header builds independent class tables in every translation unit.
  # Allocate a single instance per class, in superclass order, preserving the CID table.
  own=name.split('.')[0]
  h='shdanimdec' if own=='shdanim' else own
  src=here.parents[1]/'src/Sly1-Release'
  header=(src/(h+'.h')).read_text(encoding='utf-8-sig')
  pattern=r'^(?:inline|static) (VT\w+\s+\w+;)'
  defs='\n'.join(re.findall(pattern,header,re.M))+'\n'
  header=re.sub(pattern,r'extern \1',header,flags=re.M)
  if h=='basic':
   a=header.index('static std::unordered_map <CID, void*> g_mpcidpvt')
   z=header.index('\n};',a)+3
   defs+=header[a+7:z]
   header=header[:a]+'extern std::unordered_map <CID, void*> g_mpcidpvt;'+header[z:]
  if name.endswith('.h'):return header.encode()
  return buf+b'\n'+defs.encode()+b'\n'
 if name=='shd.cpp':
  s=buf.decode('utf-8-sig')
  a=s.index('void UnloadShaders()')
  b=s.index('    g_cshd = 0;',a)
  s=s[:a]+'extern "C" void gx_release();\nvoid UnloadShaders(){\n    gx_release();\n'+s[b:]
  a=s.index('void LoadTexturesFromBrx(')
  b=s.index('    auto ImageHandle =',a)
  s=s[:a]+(here/'textures.inc').read_text()+s[b:]
  return s.replace('    ReportTextureMods();','').encode()
 if name=='bis.cpp':return (here.parent/'storage/bis.cpp').read_bytes()
 if name=='Input.cpp':
  subprocess.run([sys.executable,str(here.parent/'pad/generate.py')],check=True)
  return (here.parent/'pad/InputWii.cpp').read_bytes()
 if name not in ['transition.cpp','content.cpp','geom.cpp','glshaders.cpp']:return buf
 s=buf.decode('utf8')
 if name=='transition.cpp':
  begin=s.index('    std::ifstream input(path, std::ios::binary);')
  end=s.index('\n}',begin)
  s=s[:begin]+"""    try {
        CBinaryInputStream source(path.string());
        if (source.Remaining()<8 || source.U32Read()!=kPcBrxMagic) return false;
        const auto version = source.U32Read();
        return version>=17 && version<=19;
    } catch (const std::exception&) { return false; }"""+s[end:]
 elif name=='content.cpp':
  s=s.replace('\r\n','\n').replace('bool FLocalizedContent()\n{','bool FLocalizedContent()\n{\n    if(s_contentPackage.language == CONTENT_LANGUAGE::Spanish) return true;')
  k='        s_contentPackage.voiceLanguageMask = 0;'
  s=s.replace(k,"""        if (region==CONTENT_REGION::Pal &&
            s_contentPackage.languageMask==LanguageBit(CONTENT_LANGUAGE::Spanish))
            s_contentPackage.defaultLanguage=CONTENT_LANGUAGE::Spanish;
"""+k,1)
 elif name=='geom.cpp':
  # Collision debug VAOs are optional PC developer overlays, never the game mesh.
  a=s.index('if (g_fDeveloperDebugMode && !pgeom->apos.empty())')
  b=s.index('\n}',a)
  s=s[:a]+'#ifndef CANE_WII\n    '+s[a:b]+'\n#endif'+s[b:]
 elif name=='glshaders.cpp':
  s='#define CANE_PORTABLE_SHADERS 1\n'+s
 return s.encode('utf8')
def shaders(game):
 code=['#pragma once','#include <stdexcept>','#include <string>','inline std::string CaneEmbeddedShader(const std::string& name){']
 for p in sorted(game.iterdir()):
  if p.suffix in ('.frag','.vert','.geom'):
   code.append('if(name=="'+p.name+'") return R"CANESHADER('+p.read_text(encoding='utf-8-sig')+')CANESHADER";')
 code.append('throw std::runtime_error("unknown shader "+name);}')
 return '\n'.join(code).encode('utf8')

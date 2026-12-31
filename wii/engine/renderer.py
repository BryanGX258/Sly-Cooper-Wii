"""Native Wii render queues and TEV passes. Operates after platform and world patches."""
from pathlib import Path
import re
here=Path(__file__).resolve().parent
def setup(write):
 write('Sly1-Release/raster.hpp',(here/'raster.hpp').read_bytes())
def apply(name,buf):
 if name=='dysh.cpp':
  k=b'g_dynamicTextureCount++;'
  assert buf.count(k)==1
  return buf.replace(k,b'// SubmitRpl increments only after writing a valid entry.')
 if name=='alo.cpp':
  k=b'AppendDlEntry(&g_dlShadowPending, palo->pshadow.get());'
  assert buf.count(k)==1
  return b'#include "dysh.h"\n#include "shadow.h"\n'+buf.replace(k,b'''// No pending queue consumes this shadow on Wii. Detach its
            // projector before dropping the last shared owner.
            if (auto *dy = palo->pshadow->pdysh; dy && dy->pshadowGen == palo->pshadow.get())
                SetDyshShadow(dy, nullptr);''')
 if name not in ['render.cpp','main.cpp','stepzap.cpp','sqtr.cpp','ui.cpp']:return buf
 s=buf.decode('utf-8-sig').replace('\r\n','\n')
 def span(first,next,sub):
  nonlocal s
  a=s.index(first);b=s.index(next,a+1)
  s=s[:a]+sub+s[b:]
 if name=='ui.cpp':
  s=s.replace('g_prompt.blots == BLOTS_Hidden && fSaveManagerFinished','dtUis >= 7.0f && g_prompt.blots == BLOTS_Hidden && fSaveManagerFinished')
  s=s.replace('//DrawUiSelf(pui);','DrawUiSelf(pui);')
  s=s.replace('            TriggerExit(PexitDefault());','''        {
            // A repeated call rewinds the exit animation and re-arms tWipe every tick.
            EXIT* e=PexitDefault();
            if(e && e->exits!=EXITS_Exiting)TriggerExit(e);
            // The splash pauses world objects. Advance its own exit on the UI clock.
            if(e && e->exits==EXITS_Exiting && e->tWipe>0 && g_clock.t>e->tWipe){
                WipeExit(e);
                e->tWipe=0.f;
            }
        }''')
 if name=='main.cpp':
  # The collision and dialogue-volume overlays are development tools on PC.
  span('        if (g_fRenderCollision == true','        if (!fCoopViews)\n            DrawUi','')
 if name=='render.cpp':
  pre=s[:s.index('// Upper bound on this frame')]
  pre=re.sub(r'g_(\w+)Prpl.resize\([0-9]+\);',r'g_\1Prpl.clear();',pre)
  pre=re.sub(r'(\s+)(g_(\w+)Prpl)\[(g_\3Count)\] = \*',r'\1if(\4>=int(\2.size()))\2.resize(\4+16);\1\2[\4] = *',pre)
  draw=(here/'draw.inc').read_text().replace('// static lighting cache',(here/'lighting.inc').read_text())
  draw=draw.replace('// paired influences',(here/'skinpairs.inc').read_text())
  draw=draw.replace('// paired calculations',(here/'pairs05.inc').read_text())
  draw=draw.replace('// fast byte stores',(here/'colors05.inc').read_text())
  draw=draw.replace('// rigid transforms',(here/'rigidpairs.inc').read_text()+(here/'rigid05.inc').read_text())
  particle=s[s.index('namespace\n{\nstruct alignas(16) BLIPGPU'):s.index('\tif (s_ablipgpu.empty())')]+'}\n}\n'
  particle+=s[s.index('void DrawBlip(RPL* prplblip)'):s.index('\t// DrawBlipg selected')]+(here/'blip.inc').read_text()
  sort=s[s.index('void SortRenderRpl()'):s.index('inline bool compareZ')]
  state=s[s.index('int numRo = 0;'):s.index('// Debug overlay (upstream ProjectCane)')]
  s=pre+'}\n'+sort+draw+particle+(here/'fx.inc').read_text().replace('// precompute edge aliases',(here/'edgemap.inc').read_text())+state
 if name=='sqtr.cpp':
  span('    glGlobShader.Use();','\n}', '    gxdraw::strip(diffuseTexture,vertices,vertexCount,prpl->ro.model,!prpl->fTransluscentSort);')
  s='#include "raster.hpp"\n'+s
 if name=='stepzap.cpp':
  span('    glGlobShader.Use();','    for (int pass = 0; pass < 2; ++pass)','')
  span('        BindGlobOneWayTexture(texture);','\n}\n\nvoid RenderJtSelfZap','        gxdraw::strip(texture,vertices.data(),vertices.size(),prpl->ro.model,true);\n    }')
  s='#include "raster.hpp"\n'+s
 return s.encode()


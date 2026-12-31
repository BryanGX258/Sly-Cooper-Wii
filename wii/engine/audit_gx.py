"""Audit the former desktop GL references in the linked PowerPC executable."""
from pathlib import Path
import os, re, json, subprocess, collections, hashlib
here=Path(__file__).resolve().parent
out=here/'out'
sdk=Path(os.environ.get('DEVKITPRO',here.parents[2]/'toolchain/opt/devkitpro'))
nm=sdk/'devkitPPC/bin/powerpc-eabi-nm.exe'
old=json.loads((here/'desktop_refs.json').read_text())
new=json.loads((out/'game.json').read_text())
dol=(out/'game.dol').read_bytes()
elf=str(out/'game.elf')
symbols=subprocess.check_output([nm,elf]).decode(errors='replace')
undefined=subprocess.check_output([nm,'-u',elf]).decode().strip()
assert not undefined and new['linked'] and new['bytes']==len(dol)
assert not any(x in symbols for x in ('qaButtons', 'watchdog_qa', 'SlyWatchSample', 'qa_scan','qa_val', 'qaRun', 'qaPairs', 'meter05', 'cost05', 'qaCampaign', 'qaJump', 'vanqa.txt'))
assert 'glad_gl' not in symbols and len(set(old['symbols']))==102
assert not (out/'game.unresolved').read_text().strip()
assert not re.search(rb'transition begin\x00|watchdog_qa|SlyWatchSample|world ready\x00|Input %u GC %d',dol)
for key in ['GX_Begin','GX_DrawDone','GX_CopyDisp','GX_SetTevColorIn','GX_SetViewport','GX_LoadTexObj','GX_SetZMode','GX_SetAlphaCompare','GX_SetBlendMode','GX_SetVtxDesc']:
 assert key in symbols,key
groups=[
 ('Herramientas de PC',r'Get|Is|CheckFramebufferStatus','Las consultas y los diagnósticos de OpenGL quedan fuera del ejecutable. La plataforma define las dimensiones y sigue el estado GX.'),
 ('Esténcil y canales',r'.*Stencil|ColorMask','Adaptación parcial. Se usan geometría, alfa y pasos de dibujo para las transiciones y las sombras. Falta comparar las máscaras y los casos de superposición.'),
 ('Pantalla',r'.*Framebuffer|DrawBuffer|ReadBuffer|Viewport|Scissor|Clear','wii_host.c, display.c y hud.c usan el EFB, dos XFB y copias GX. Los destinos auxiliares y los efectos de pantalla requieren pruebas adicionales.'),
 ('Materiales',r'.*Shader|.*Program|Uniform','draw.inc calcula transformaciones e iluminación y raster.c configura el combinador TEV. Los programas GLSL de PC se retiran. Hay diferencias posibles en brillo, niebla y transparencias.'),
 ('Texturas',r'.*Texture|Tex','gx.c y textures.inc convierten y enlazan CMPR o RGBA8. Las sombras se organizan por ranura en vez de usar matrices de texturas de PC.'),
 ('Profundidad y mezcla',r'Blend|Depth|FrontFace|Enable$|Disable$|LineWidth|PointSize','raster.c y gui.c establecen los modos Z, mezcla, alfa y primitivas de GX. Algunas operaciones de mezcla avanzadas son aproximadas.'),
 ('Sincronización',r'.*Sync|MemoryBarrier','GX_DrawDone y el vaciado de caché coordinan el procesador, la presentación y las texturas.'),
 ('Mallas y dibujo',r'.*Buffer|.*Vertex|Draw','mesh.py, geometry_memory.py y draw.inc conservan los datos de las mallas. GX_Begin envía las primitivas y el procesador resuelve las instancias y los huesos.'),
]
rows=collections.defaultdict(list)
for ref in sorted(old['symbols']):
 name=ref.removeprefix('glad_gl')
 group=next((g for g,pattern,_ in groups if re.match(pattern,name)),None)
 assert group,ref
 rows[group].append((ref,', '.join(k for k,v in old['sources'].items() if ref in v)))
report=['# Sly Raccoon · Auditoría gráfica de Wii 0.5, prueba 2','',
 'La primera compilación dejó 102 símbolos de GLAD sin resolver. La compilación actual enlaza '+str(new['objects'])+' objetos. El examen de game.elf con powerpc-eabi-nm encontró cero referencias a glad_gl y cero símbolos externos pendientes.',
 '', 'La tabla identifica las dependencias eliminadas y los archivos que las requerían. Es una comprobación de enlace. La correspondencia visual con PS2 sigue pendiente, igual que las pruebas de cada nivel en una Wii física.',
 '', 'El SHA-256 de boot.dol es `'+hashlib.sha256(dol).hexdigest()+'`.','']
for g,_,note in groups:
 report+=['## '+g+' · '+str(len(rows[g])),'',note,'','| Símbolo de PC | Archivos de origen |','|---|---|']
 report+=['| `'+ref+'` | '+source+' |' for ref,source in rows[g]]
 report+=['']
(here.parent/'GX-102.md').write_text('\n'.join(report),encoding='utf8')
print('Auditoría completada',sum(map(len,rows.values())),new,hashlib.sha256(dol).hexdigest())

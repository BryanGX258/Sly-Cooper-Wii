"""Select the prior or current submission path without moving any code or heap data."""
from pathlib import Path
import sys

def instrument(make,threshold=None):
    raster=(make.here/'raster.c').read_text(encoding='utf8')
    branch='if(!gx_repoint(lastTex[slot],id,slot)&&!bind(id,slot))'
    assert raster.count(branch)==1
    raster='extern unsigned qaDirect;\n'+raster.replace(branch,
        'if(((qaDirect&4)||!gx_repoint(lastTex[slot],id,slot))&&!bind(id,slot))')
    Path('qa_dual_raster.c').write_text(raster,encoding='utf8')
    if make.use(['-O3','-x','c','-iquote',str(make.here),'-c','qa_dual_raster.c','-o','objects/qa_dual_raster.o'],'qa_dual_raster').returncode:
        raise RuntimeError(Path('logs/qa_dual_raster.log').read_text()[-900:])
    # Keep the loader and the control path in a single executable.
    src=Path('Sly1-Release/glob.cpp').read_text(encoding='utf8')
    key='if(rigid)'
    assert src.count(key)==1
    src='extern "C" unsigned qaDirect;\n'+src.replace(key,'if(!(qaDirect&2)&&rigid&&(!(qaDirect&4)||!subglob.cibnd))')
    src=src.replace('if(!subglob.cibnd)orderRigid','if(!(qaDirect&4)&&!subglob.cibnd)orderRigid')
    src=src.replace('!glob.poseCount&&!glob.pwrbg);','!glob.poseCount&&!glob.pwrbg&&(!(qaDirect&4)||!glob.fDynamic));')
    Path('Sly1-Release/qa_glob.cpp').write_text(src,encoding='utf8')
    if make.use(['-include','pch.h','-O3','-fno-math-errno','-fno-trapping-math','-c','Sly1-Release/qa_glob.cpp','-o','objects/qa_glob.o'],'qa_glob').returncode:
        raise RuntimeError(Path('logs/qa_glob.log').read_text()[-900:])
    # Exercise the old strip and point commands in the same binary.
    tv=Path('Sly1-Release/tv.cpp').read_text(encoding='utf8')
    bands='        for(unsigned index:{0u,1u,2u,1u,2u,3u})'
    dots='        cane_tv_dots(distortionPoints,distortionPointCount,std::max(1.f,TvUiScale()));'
    assert tv.count(bands)==tv.count(dots)==1
    tv='extern "C" unsigned qaDirect;\n'+tv.replace(bands,'        if(qaDirect&4)hud::strip(verts,4,color);else\n'+bands)
    tv=tv.replace(dots,'''        if(qaDirect&4){
            const float side=std::max(1.f,TvUiScale());
            for(int i=0;i<distortionPointCount;i++){
                const auto p=distortionPoints[i].pos-glm::vec2(side*.5f);
                wii_gui::rect(0,p.x,p.y,side,side,distortionPointColor);
            }
        }else
'''+dots)
    Path('Sly1-Release/qa_tv.cpp').write_text(tv,encoding='utf8')
    if make.use(['-include','pch.h','-O3','-fno-math-errno','-fno-trapping-math','-c','Sly1-Release/qa_tv.cpp','-o','objects/qa_tv.o'],'qa_tv').returncode:
        raise RuntimeError(Path('logs/qa_tv.log').read_text()[-900:])
    src=Path('Sly1-Release/render.cpp').read_text(encoding='utf8')
    def replace(k,r):
        nonlocal src
        assert src.count(k)==1,k
        src=src.replace(k,r)
    src='extern "C" unsigned qaDirect;\n'+src
    if '--inputs' in sys.argv:
        # Capture camera and world matrices before any light selection.
        src='''extern "C" {unsigned qaInput[3]={};}
static void qaHash(unsigned &h,const void* ptr,unsigned size){
 const unsigned char* b=(const unsigned char*)ptr;
 for(unsigned j=0;j<size;++j)h=(h^b[j])*16777619u;
}
'''+src
        key='static void part(RPL& r,const SUBGLOB& s,const GLOBSET* set){'
        replace(key,key+'''
 if(!qaInput[2]){
  qaInput[0]=qaInput[1]=2166136261u;
  qaHash(qaInput[0],&g_pcm->matWorldToClip,sizeof(mat4));
 }
 ++qaInput[2];
 qaHash(qaInput[1],&r.ro.model,sizeof(mat4));
''')
    replace('  if(saved&&saved->src&&saved->first&&saved->count==workCount&&!localLight){',
            '  if(!(qaDirect&4)&&saved&&saved->src&&saved->first&&saved->count==workCount&&!localLight){')
    replace(' return blendLanes(x,n,ids,w,bones,count);',
            ' if(qaDirect&4)return blendBones(x,n,ids,w,bones,count); return blendLanes(x,n,ids,w,bones,count);')
    replace(' if(distinct<=1024&&', ' if(!(qaDirect&4)&&distinct<=1024&&')
    replace('     begin+=float(begin)<startX;', '     if(qaDirect&4)begin=int(ceilf(startX));else begin+=float(begin)<startX;')
    replace(' if(streaming)indexed=&streamBatch;', ' if(!(qaDirect&4)&&streaming)indexed=&streamBatch;')
    if threshold is None:
        replace(' if(indexed&&n>=36){',' if(!(qaDirect&1)&&indexed&&n>=36){')
    else:
        # With an explicit cutoff, mode direct selects the stock policy
        # in this very same binary. Other switches retain their usual meaning.
        replace(' if(indexed&&n>=36){',
                ' if(indexed&&n>=((qaDirect&1)?36u:'+str(threshold)+'u)){')
    key=' unsigned ix=(uintptr_t(&s)*2654435761u)>>21;'
    replace(key,key+'''
 if(qaDirect&2){
    for(unsigned n=0;n<5;n++){
       auto& b=batches[(ix+n)&2047];
       if(!b.src||b.src==s.vertices.data())return &b;
    }
    return nullptr;
 }''')
    # Same binary and heap, but the original light selection, scalar rigid
    # transforms and scalar vertex shader. Exercise redundant fog writes too.
    reference=Path(__file__).with_name('light_reference.inc').read_text(encoding='utf8')
    key='static bool gather(const RO& op,const vec3& low,const vec3& high,bool dynamicOnly=false){'
    replace(key,reference+key+'\n if(qaDirect&4)return gatherReference(op,low,high,dynamicOnly);')
    replace(' if(count>=10){\n  bool paired=true;', ' if(!(qaDirect&4)&&count>=10){\n  bool paired=true;')
    replace('  if(count>=12){\n   rigidPairs','  if(!(qaDirect&4)&&count>=12){\n   rigidPairs')
    replace(' if(count>=14 && fogNear2>=1.e-8f){',' if(!(qaDirect&4)&&count>=14 && fogNear2>=1.e-8f){')
    replace('if(uniform>=0 && b.fogByte==uniform)return;', 'if(!(qaDirect&4)&&uniform>=0 && b.fogByte==uniform)return;')
    replace('bool sameMatrix(const mat4& a,const mat4& b){',
            'bool sameMatrix(const mat4& a,const mat4& b){if(qaDirect&4)return !memcmp(&a,&b,sizeof(mat4));')
    replace('bool plain=!volume&&', 'bool plain=!(qaDirect&4)&&!volume&&')
    replace('bool flat=saved &&', 'bool flat=!(qaDirect&2u) && saved &&')
    replace('bool simple=nNear>0', 'bool simple=!(qaDirect&2u)&&nNear>0')
    # Evaluate even unreachable pairs when exercising the original path.
    replace(' " bgt 11f\\n"', ' " ble 81f\\n" " cmpwi %[always],0\\n" " beq 11f\\n" " 81:\\n"')
    # Retain all RGB work in the earlier path, even for zero-strength highlights.
    replace(' " beq 9f\\n"', ' " bne 10f\\n" " cmpwi %[always],0\\n" " beq 9f\\n" "10:\\n"')
    replace('[num]"r"(nNear)','[num]"r"(nNear),[always]"r"(qaDirect&2u)')
    Path('Sly1-Release/qa_dual.cpp').write_text(src,encoding='utf8')
    if make.use(['-include','pch.h','-O3','-fno-math-errno','-fno-trapping-math','-c','Sly1-Release/qa_dual.cpp','-o','objects/qa_dual.o'],'qa_dual').returncode:
        raise RuntimeError(Path('logs/qa_dual.log').read_text()[-900:])

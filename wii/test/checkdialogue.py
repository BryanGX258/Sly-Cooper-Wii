"""QA-only paired decode, transfer and voice submission. Never use for timing."""
from pathlib import Path

def instrument(make):
    src=Path('Sly1-Release/sound.cpp').read_text(encoding='utf8')
    src='extern "C" {unsigned qaDialogue[8]={};}\n'+src
    def after(marker,body):
        nonlocal src
        assert src.count(marker)==1, marker
        src=src.replace(marker,marker+'\n'+body)
    after('warm.path=std::move(path);',"""
        SoundWaveFormat ref{};
        std::vector<uint8_t> expected;
        ++qaDialogue[0];
        const auto& fmt=warm.format;
        if(!LoadPcmWave(warm.path,ref,expected) || expected!=warm.pcm ||
           fmt.formatTag!=ref.formatTag || fmt.channels!=ref.channels ||
           fmt.samplesPerSec!=ref.samplesPerSec || fmt.avgBytesPerSec!=ref.avgBytesPerSec ||
           fmt.blockAlign!=ref.blockAlign || fmt.bitsPerSample!=ref.bitsPerSample) ++qaDialogue[1];
        qaDialogue[2]=warm.pcm.size();
    """)
    after('request.pcm=std::move(wiiDialogue.pcm);',"""
        __atomic_add_fetch(qaDialogue+3,1u,__ATOMIC_RELAXED);
        __atomic_store_n(qaDialogue+4,unsigned(request.pcm.size()),__ATOMIC_RELAXED);
    """)
    after('s_vagStream = std::move(replacement);',"""
        if(s_vagStream.pcm.size()==qaDialogue[2])++qaDialogue[5];
    """)
    after('s_vagStream.started = true;',"""
        if(s_vagStream.pcm.size()==qaDialogue[2])++qaDialogue[6];
    """)
    Path('Sly1-Release/qa_dialogue.cpp').write_text(src,encoding='utf8')
    if make.use(['-include','pch.h','-O3','-c','Sly1-Release/qa_dialogue.cpp','-o','objects/qa_dialogue.o'],'qa_dialogue').returncode:
        raise RuntimeError(Path('logs/qa_dialogue.log').read_text()[-1024:])

if __name__=='__main__':
    import sys
    from readlevels import folder,read
    rows={}
    for f in sorted(folder(sys.argv[1]).glob('framedump_*.png'),key=lambda p:int(p.stem[10:])):
        a=read(f,True)
        if not a or a[0]!=0x7777:continue
        data=[((a[i]&65535)<<16)+(a[i+1]&65535) for i in range(1,17,2)]
        level,frame=read(f)[:2]
        if data!=rows.get(level):
            print(hex(level),frame,data)
            rows[level]=data
    if not rows or any(x[0]<1 or x[1] or not x[2] for x in rows.values()):raise SystemExit(1)
    if '--pier' in sys.argv:
        x=rows.get(0x107)
        if not x or not x[3] or x[2]!=1859088 or x[2]!=x[4] or not x[5] or not x[6]:raise SystemExit(1)

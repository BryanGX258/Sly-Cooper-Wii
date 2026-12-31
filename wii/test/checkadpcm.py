"Run the engine's old and new effect decoders on exactly the same bank data."
from pathlib import Path

def instrument(make):
    src=Path('Sly1-Release/sound.cpp').read_text(encoding='utf8')
    old=(make.game/'sound.cpp').read_text(encoding='utf-8-sig')
    key='bool DecodeEffectAdpcm('
    end='void SetEffectVoicePan('
    a=old.index(key)
    ref=old[a:old.index(end,a)].replace(key,'bool ReferenceAdpcm(',1)
    a=src.index('__attribute__((optimize("O3"))) '+key)
    b=src.index(end,a)
    instrumented=src[a:b].replace(key,'bool FastAdpcm(',1)
    wrapper='''
bool DecodeEffectAdpcm(const EFFECTBANK& bank, uint32_t first, uint32_t end, DecodedEffectSample& result, bool probe)
{
    DecodedEffectSample ref;
    const bool accepted=FastAdpcm(bank,first,end,result,probe);
    // A failed probe is a legitimate cache miss. Compare its normal
    // fallback against the original too, without installing that result.
    if (probe && !accepted) result=DecodedEffectSample{};
    const bool ok=(probe && !accepted)?FastAdpcm(bank,first,end,result,false):accepted;
    const bool was=ReferenceAdpcm(bank,first,end,ref);
    ++qaAdpcm[0];
    if(ok!=was)++qaAdpcm[1];
    if(ok&&was){
        qaAdpcm[2]+=result.pcm.size();
        if(result.pcm!=ref.pcm)++qaAdpcm[3];
        if(result.loop)++qaAdpcm[4];
        if(result.loop!=ref.loop||result.loopBegin!=ref.loopBegin||result.loopLength!=ref.loopLength)++qaAdpcm[5];
    }
    return accepted;
}
'''
    src='extern "C" {unsigned qaAdpcm[8]={};}\n'+src[:a]+ref+instrumented+wrapper+src[b:]
    # A warmed sample is copied into a private voice buffer. Check the copy
    # against direct decoding, including the loop that follows the transient.
    key = 'out.loopLength = entry.loopLength;'
    assert src.count(key) == 1
    src = src.replace(key,key+'''
        DecodedEffectSample original;
        ++qaAdpcm[6];
        if (!ReferenceAdpcm(bank, first, end, original) || out.pcm != original.pcm ||
            out.loop != original.loop || out.loopBegin != original.loopBegin ||
            out.loopLength != original.loopLength) ++qaAdpcm[7];
''')
    Path('Sly1-Release/qa_adpcm.cpp').write_text(src,encoding='utf8')
    if make.use(['-include','pch.h','-O3','-c','Sly1-Release/qa_adpcm.cpp','-o','objects/qa_adpcm.o'],'qa_adpcm').returncode:
        raise RuntimeError(Path('logs/qa_adpcm.log').read_text()[-1024:])

if __name__=='__main__':
    import sys
    from readlevels import folder,read
    for f in sorted(folder(sys.argv[1]).glob('framedump_*.png'),key=lambda p:-int(p.stem[10:])):
        a=read(f,True)
        if not a or a[0]!=0x7777:continue
        r=[((a[i]&65535)<<16)+(a[i+1]&65535) for i in range(1,17,2)]
        print(read(f)[:2],'decodes, failed states, samples, changed buffers, loops, changed loops, cache hits, changed hits',r)
        if min(r[0],r[2],r[4])==0 or any(r[1::2]) or ('--require-cache' in sys.argv and not r[6]):raise SystemExit(1)
        break
    else:raise ValueError('Missing telemetry')

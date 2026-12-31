"""Compare every ADSR field with single-sample stepping in a --envelope build."""
from pathlib import Path
import re

fields = ('Bits', 'Counter', 'Phase', 'Shift', 'Step', 'Level', 'Target', 'Exponential', 'Decreasing')
cases = 4096


def instrument(make):
    src = Path('Sly1-Release/sound.cpp').read_text(encoding='utf8')
    original = (make.game/'sound.cpp').read_text(encoding='utf-8-sig')
    for key, anchor in [('void StepEffectEnvelope(', 'static bool ReserveEffectHardwareVoice('),
                        ('void StepMusicEnvelope(', 'void UpdateMusicEnvelopes()')]:
        ref = original[original.index(key):original.index(anchor, original.index(key))]
        assert ref in src
    # Mirror only the ADSR fields. Copying the complete voice also duplicates
    # large PCM vectors and can exhaust the level's remaining arena.
    mirror = '\n'.join(f'    ref.envelope{f} = a.envelope{f};' for f in fields)
    tests = '\n'.join(f'    if (ref.envelope{f} != a.envelope{f}) mismatch |= 1u << {i};'
                      for i, f in enumerate(fields))
    check = f'''
static void CompareEffectEnvelope(EFFECTVOICE& a, unsigned count)
{{
    EFFECTVOICE ref;
{mirror}
    const auto phase = a.envelopePhase;
    for (unsigned i=0; i<count; ++i) StepEffectEnvelope(ref);
    WiiAdvanceEffectEnvelope(a, count);
    unsigned mismatch = 0;
{tests}
    unsigned* stats = qaEffectStats;
    ++stats[0];
    if (mismatch) ++stats[1];
    stats[2] |= mismatch;
    stats[3] += (phase != ref.envelopePhase);
}}

static void CheckEffectEnvelope(EFFECTVOICE& a)
{{
    if (!qaEffectStats[0]) {{
        unsigned state = 17;
        auto next = [&]() {{state = state*1664525u + 1013904223u; return state;}};
        const int edges[] = {{0,1,0x5fff,0x6000,0x6001,0x7ffe,0x7fff}};
        const int phases[] = {{EffectEnvelope_Attack,EffectEnvelope_Decay,EffectEnvelope_Sustain,
                              EffectEnvelope_Release,EffectEnvelope_Stopped}};
        for (unsigned i=0; i<{cases}; ++i) {{
            EFFECTVOICE v;
            v.envelopeBits = next();
            v.envelopePhase = phases[i%5];
            ConfigureEffectEnvelope(v);
            v.envelopeLevel = i%8 == 7 ? int(next() >> 17) : edges[i%8];
            v.envelopeCounter = i%3 == 0 ? 0 : (i%3 == 1 ? 0x7fffff : next() >> 9);
            CompareEffectEnvelope(v, i%2 == 0 ? 200 : 1 + next()%200);
        }}
    }}
    CompareEffectEnvelope(a, 200);
    PublishEffectStats();
}}
'''
    music = check.replace('EFFECTVOICE', 'MusicEnvelope').replace('EffectEnvelope_', 'MusicEnvelopePhase::')
    music = music.replace('EffectEnvelope(', 'MusicEnvelope(').replace('EffectStats', 'MusicStats')
    music = music.replace('const int phases[]', 'const MusicEnvelopePhase phases[]')
    music = re.sub(r'\.envelope([A-Z])', lambda m: '.'+m[1].lower(), music)
    for lane, voice, anchor, block in (
        ('Effect','active','static bool ReserveEffectHardwareVoice(',check),
        ('Music','active.envelope','void UpdateMusicEnvelopes()',music)):
        old = f'WiiAdvance{lane}Envelope({voice}, 200);'
        assert src.count(anchor) == src.count(old) == 1
        src = src.replace(anchor,block+anchor).replace(old,f'Check{lane}Envelope({voice});')
    # The sequencer may run on an audio thread. Keep its counters separate,
    # then publish a copy to the main thread that writes the telemetry.
    src = '''
extern "C" { unsigned qaEnvelope[8] = {}; }
static unsigned qaEffectStats[4], qaMusicStats[4], qaMusicPublished[4];
static void PublishMusicStats() {
    for (int i=3; i>=0; --i)
        __atomic_store_n(qaMusicPublished+i,qaMusicStats[i],__ATOMIC_RELEASE);
}
static void PublishEffectStats() {
    for (int i=0; i<4; ++i) {
        qaEnvelope[i] = qaEffectStats[i];
        qaEnvelope[i+4] = __atomic_load_n(qaMusicPublished+i,__ATOMIC_ACQUIRE);
    }
}
''' + src
    Path('Sly1-Release/qa_envelope.cpp').write_text(src,encoding='utf8')
    if make.use(['-include','pch.h','-O3','-c','Sly1-Release/qa_envelope.cpp','-o','objects/qa_envelope.o'],'qa_envelope').returncode:
        raise RuntimeError(Path('logs/qa_envelope.log').read_text()[-1024:])


if __name__ == '__main__':
    import sys
    from readlevels import read, folder
    for f in sorted(folder(sys.argv[1]).glob('framedump_*.png'), key=lambda p: -int(p.stem[10:])):
        a = read(f, True)
        if not a or a[0] != 0x7777:
            continue
        r = [((a[i]&65535)<<16) + (a[i+1]&65535) for i in range(1,17,2)]
        for lane, (total, failed, mask, changes) in [('effects',r[:4]),('music',r[4:])]:
            print(read(f)[:2], lane, 'live ticks, synthetic, failed, transitions', total-cases, cases, failed, changes)
            if mask:
                print('Different fields', [f for i,f in enumerate(fields) if mask & (1 << i)])
            if total <= cases or failed or mask or not changes:
                raise SystemExit(1)
        break
    else:
        raise ValueError('No ADSR telemetry')

"""Host regression for the Wii span mixer. No disc data or console needed."""
import os
from pathlib import Path
import subprocess
import tempfile

here = Path(__file__).resolve().parent
engine = here.parent / 'engine'
source = (engine/'upstream/sw_audio_switch.cpp').read_text(encoding='utf8')
zig = Path(os.environ['ZIG']).resolve()

def piece(start, end):
    a = source.index(start)
    return source[a:source.index(end, a + len(start))]

def test():
    code = (here/'mixspan_test.cpp').read_text(encoding='utf8')
    fragment = (
        piece('struct Region\n', 'std::vector<IXAudio2SourceVoice*> g_passVoices')
        + piece('void IXAudio2Voice::Route(', 'void IXAudio2MasteringVoice::DestroyVoice()')
        + piece('bool Advance(IXAudio2SourceVoice&', '// The bytes the voice lacks').replace('void MixVoice(', 'void Reference(')
        + (engine/'mixspan.inc').read_text(encoding='utf8')
    )
    with tempfile.TemporaryDirectory(prefix='mixspan_', dir=here,ignore_cleanup_errors=True) as tmp:
        p = Path(tmp)
        (p/'test.cpp').write_text(code.replace('// INSERT MIXER', fragment.replace('std::','testshim::')), encoding='utf8')
        env = dict(os.environ, ZIG_GLOBAL_CACHE_DIR=str(p/'cache'), ZIG_LOCAL_CACHE_DIR=str(p/'local'),
                   TMP=str(p), TEMP=str(p))
        subprocess.run([zig,'c++','-std=c++20','-O3','-ffp-contract=off','-fno-exceptions','-fno-rtti',
                        '-nostdlib++','test.cpp','-o','test.exe'], cwd=p, env=env, check=True)
        subprocess.run([p/'test.exe'], cwd=p, check=True)

if __name__ == '__main__':
    test()

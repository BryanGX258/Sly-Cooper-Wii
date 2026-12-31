from pathlib import Path
import re
here=Path(__file__).resolve().parent
mpeg=here/'upstream/libmpeg2-0.5.1'
inc=['-Iplatform','-I'+str(mpeg/'include'),'-I'+str(mpeg/'libmpeg2')]
files='alloc header decode slice motion_comp idct cpu_accel cpu_state'.split()
extra={'mp_'+n:mpeg/'libmpeg2'/(n+'.c') for n in files}
extra['movie']=here/'movie.cpp'
extra['display']=here/'display.c'
def patch(buf):
 s=buf.decode('utf-8-sig')
 a=s.index('extern "C"')
 b=s.index('extern std::string file;',a)
 s=s[:a]+'''extern bool WiiPlayMovie(const char*,const char*,bool(*)(),float);
extern bool WiiHomeRequested();
'''+s[b:]
 a=s.index('    std::string AvError(')
 b=s.index('    std::string Utf8Path(',a)
 s=s[:a]+s[b:]
 a=s.index('    bool PresentCutsceneFrame(')
 b=s.index('    bool PlayCutscene(',a)
 s=s[:a]+s[b:]
 a=s.index('        AVFormatContext* format')
 b=s.index('        // The retail game',a)
 s=s[:a]+s[b:]
 a=s.index('        SetFmvAudioMode(true);')
 b=s.index('        SetMasterVolume(masterVolumeBeforeMovie);',a)
 s=s[:a]+'''        SetFmvAudioMode(true);
        auto pollSkip=[](){g_joy.Update(nullptr); return WiiHomeRequested() || SkipPressed();};
        auto poll=[](){g_joy.Update(nullptr); return WiiHomeRequested();};
        const bool played=WiiPlayMovie(Utf8Path(videoPath).c_str(),Utf8Path(audioPath).c_str(),
            skippable ? +pollSkip : +poll,masterVolumeBeforeMovie);
        if(!played)ReportRuntimeError("FMV","Wii could not decode %s",info.videoFileName);
        SetFmvAudioMode(false);
'''+s[b:]
 return s.encode('utf8')
def generate(write):
 write('platform/config.h',b"""#define WORDS_BIGENDIAN 1
#define HAVE_INTTYPES_H 1
#define HAVE_STDINT_H 1
#define ATTRIBUTE_ALIGNED_MAX 32
#define HAVE_MALLOC_H 1
#define HAVE_MEMALIGN 1
""")

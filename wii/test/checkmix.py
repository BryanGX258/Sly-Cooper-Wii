"""QA only. Validate Broadway PCM and stereo routing and count GX depth tiles."""
from pathlib import Path

def instrument(make):
    s = Path('platform/mixer.cpp').read_text(encoding='utf8')
    s = 'extern "C" { unsigned qaMix[8]={}; }\n'+s
    read = '        return sample;'
    assert s.count(read)==1
    s = s.replace(read,'''        short ref;
        memcpy(&ref,p,2);
        ++qaMix[0];
        if(sample!=float(ref)/32768.f)++qaMix[1];
'''+read)
    # A private sequence of varied samples and silence exercises both channels even
    # when the current route has no sends to the effects bus.
    entry='void IXAudio2::Mix(float* output, unsigned frames)\n{'
    assert s.count(entry)==1
    s=s.replace(entry,entry+'''
    static bool checkedRoom;
    if(!checkedRoom){
        checkedRoom=true;
        IXAudio2SubmixVoice fast(this,2,kOutputRate),slow(this,2,kOutputRate);
        static float checks[2*kFrames];
        unsigned seed=374;
        for(unsigned pass=0;pass<16;++pass){
            unsigned n=pass%3==0?503:1024;
            fast.damping=slow.damping=pass<9?.4f:.67f;
            for(unsigned j=0;j<2*n;j++){
                seed=seed*1664525u+1013904223u;
                fast.input[j]=pass<8?float(int(seed>>16)-32768)*.0000152587890625f:0.f;
            }
            WiiRoom(fast,checks,n);
            for(unsigned j=0;j<2*n;j+=2){
                float l=0,r=0;
                slow.Reverb(fast.input[j],fast.input[j+1],l,r);
                if(l!=0||r!=0)++qaMix[5];
                if(l!=checks[j]||r!=checks[j+1])++qaMix[4];
            }
            for(unsigned i=0;i<8;i++){
                const auto& a=fast.delays[i];const auto& b=slow.delays[i];
                if(a.position!=b.position||a.filtered!=b.filtered||a.data!=b.data)++qaMix[4];
            }
        }
    }''')
    room='WiiRoom(*s,wet,frames);'
    assert s.count(room)==1
    s=s.replace(room,'''auto previous=s->delays;
                '''+room+'''
                auto optimized=std::move(s->delays);
                s->delays=std::move(previous);
                for(unsigned j=0;j<2*frames;j+=2){
                    float l=0,r=0;
                    s->Reverb(s->input[j],s->input[j+1],l,r);
                    if(l!=0||r!=0)++qaMix[5];
                    if(l!=wet[j]||r!=wet[j+1])++qaMix[4];
                }
                for(unsigned i=0;i<8;i++){
                    const auto& a=s->delays[i];const auto& b=optimized[i];
                    if(a.position!=b.position||a.filtered!=b.filtered||a.data!=b.data)++qaMix[4];
                }
                s->delays=std::move(optimized);''')
    route = 'WiiStereoSend(dest,source,send.matrix.data(),levels.volume,frames);'
    assert s.count(route)==1
    s = s.replace(route,'''static float backup[2*kFrames];
                if(frames>kFrames)abort();
                const auto& m=send.matrix;
                for(unsigned j=0;j<2*frames;j+=2){
                    const float l=source[j]*levels.volume,r=source[j+1]*levels.volume;
                    backup[j]=dest[j]+(l*m[0]+r*m[1]);
                    backup[j+1]=dest[j+1]+(l*m[2]+r*m[3]);
                }
                '''+route+'''
                for(unsigned j=0;j<2*frames;++j){
                    ++qaMix[2];
                    if(dest[j]!=backup[j]){
                        ++qaMix[3];
                        float diff=dest[j]-backup[j];
                        if(!(diff<1.f/32768 && diff>-1.f/32768))++qaMix[4];
                    }

                }''')
    hud = (Path(__file__).resolve().parent.parent/'engine/hud.c').read_text(encoding='utf8')
    size = 'const int w=right-x,h=bottom-y;'
    assert hud.count(size)==1
    hud = hud.replace(size,size+'extern unsigned qaMix[8];++qaMix[6];qaMix[7]+=w*h;')
    for f,src,args in [('qa_mix',s,[]),('qa_tiles',hud,['-x','c'])]:
        name = f+('.c' if args else '.cpp')
        Path(name).write_text(src,encoding='utf8')
        if make.use(args+['-O3','-fno-math-errno','-fno-trapping-math','-c',name,'-o','objects/'+f+'.o'],f).returncode:
            raise RuntimeError(Path('logs/'+f+'.log').read_text()[-1280:])

if __name__=='__main__':
    import sys
    from readlevels import folder,read
    files=sorted(folder(sys.argv[1]).glob('framedump_*.png'),key=lambda p:int(p.stem[10:]))
    for f in reversed(files):
        a=read(f,True)
        if not a or a[0]!=0x7777:continue
        r=[((a[i]&65535)<<16)+(a[i+1]&65535) for i in range(1,17,2)]
        print(read(f)[:2],'samples, mismatches, stereo channels, unequal, reverb errors or differences >= 1 PCM step, nonzero reverb frames, GX copies, pixels',r)
        if r[6]:print('GX depth bytes saved %.2f%%'%(100*(1-r[7]/(r[6]*640*480))))
        if r[1] or r[3] or r[4] or min(r[0],r[2],r[5])<1024:raise SystemExit(1)
        break
    else:raise ValueError('No telemetry')

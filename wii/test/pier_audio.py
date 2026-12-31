"""Look for the dock line in the actual emulator mix. This is independent
of the loader test, and intentionally does not expect sample-identical music
or the same startup time in different Dolphin processes.
"""
import sys, wave
from pathlib import Path
import numpy as np
from readlevels import folder

def mono(path):
    with wave.open(str(path),'rb') as w:
        assert w.getsampwidth()==2
        pcm=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2')
        return w.getframerate(),pcm.reshape(-1,w.getnchannels()).mean(1)

def dock(tag):
    root=Path(__file__).resolve().parent.parent/'disc/runtime/Worlds'
    source,=root.glob('*/The Gunboat Graveyard/Spanish/Dialogs/VAG_01EF_004398.wav')
    hz,x=mono(source)
    target,y=mono(max(folder(tag).parents[1].glob('dspdump*.wav'),key=lambda f:f.stat().st_size))
    x=np.interp(np.arange(target)*hz/target,np.arange(len(x)),x)
    x-=x.mean()
    n=len(x)
    assert len(y)>n and np.linalg.norm(x)>0
    length=1<<(len(y)+n-2).bit_length()
    dot=np.fft.irfft(np.fft.rfft(y,length)*np.fft.rfft(x[::-1],length),length)[n-1:len(y)]
    def window(z):
        sums=np.cumsum(np.r_[0.,z])
        return sums[n:]-sums[:-n]
    energy=window(y*y)-window(y)**2/n
    similarity=dot/np.sqrt(np.maximum(energy,1.)*np.dot(x,x))
    i=int(similarity.argmax())
    print(tag,"peak correlation",round(float(similarity[i]),5),"offset in dump",round(i/target,5),"s")
    return similarity[i]

if __name__=='__main__':
    if len(sys.argv)<3:raise SystemExit('pier_audio.py stationary moving [moving...]')
    # The stationary input serves as the negative control.
    scores=[dock(t) for t in sys.argv[1:]]
    if scores[0]>=0.25 or min(scores[1:])<=0.85:raise SystemExit(1)

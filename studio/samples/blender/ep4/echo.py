# is the voice smeared? pulse sharpness of the raw take, the version before and the final narration: a big drop from raw is heard as echo
import soundfile as sf,numpy as np,librosa
from scipy.stats import kurtosis
def load(f,sr=16000): y,s=sf.read(f,always_2d=True); return librosa.resample(y.mean(1).astype(float),orig_sr=s,target_sr=sr)
def k(y,sr=16000):      # how sharp each voice pulse is: room or smear blurs the pulses, so the number falls
    o=[]; n=int(.032*sr); R=np.sqrt((y**2).mean())
    for i in range(0,len(y)-n,n//2):
        x=y[i:i+n]
        if np.sqrt((x**2).mean())<.5*R: continue
        a=librosa.lpc(x*np.hanning(n)+1e-9*np.random.randn(n),order=16); e=np.convolve(x,a)[16:n]; o.append(kurtosis(e))
    return round(float(np.median(o)),2)
T=dict(open=4,ice=1,hitch=1,link2=4,battery=2,end=4,tease=1,link1=1)
for p,t in T.items(): print(p.ljust(8),'raw',k(load(f'/root/vt/ep4/vo/{p}/take{t}.wav')),' old',k(load(f'/root/vt/ep4_old/{p}/narration.wav')),' new',k(load(f'/root/vt/ep4/{p}/narration.wav')))
for p in('tire','gas','train'): print('ep3',p,k(load(f'/root/vt/ep3/{p}/narration.wav')))

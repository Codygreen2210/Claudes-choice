# the narrator's Qwen takes: python3 vo4.py score PART      python3 vo4.py use PART TAKE [speed]  -> /root/vt/ep4/PART/{narration.wav,times.json,lines.json}
import sys,os,json,re,glob,difflib,subprocess,numpy as np,soundfile as sf; HD='/home/claude/claudes-choice/studio/samples/blender/'
S=json.load(open(HD+'ep4/script.json')); mode,PART=sys.argv[1:3]; R='/root/vt/ep4/'
NUM={'twenty twenty-six':'2026','twenty twenty-two':'2022'}
def norm(t):
    t=t.lower().replace('-',' ').replace('’',"'")
    for a,b in(('2026','twenty twenty six'),('2022','twenty twenty two'),('70','seventy'),('23','twenty three'),('13','thirteen'),('10','ten'),('15','fifteen'),('20','twenty')): t=re.sub(r'\b'+a+r'\b',b,t)
    return re.sub(r"[^a-z' ]",' ',t).split()
def quiet(y,sr,mn=.24,h=.01):
    n=int(h*sr); e=np.array([np.sqrt((y[i:i+n]**2).mean()) for i in range(0,len(y)-n,n)]); q=e<np.percentile(e,95)*.05; o=[]; i=0
    while i<len(q):
        if q[i]:
            j=i
            while j<len(q) and q[j]: j+=1
            if (j-i)*h>=mn: o.append((i*h,(j-i)*h))
            i=j
        else: i+=1
    return o
def hear(y,sr):
    import sherpa_onnx,librosa; d='/root/vt/doc7/asr/sherpa-onnx-whisper-small.en/small.en-'; r=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=d+'encoder.int8.onnx',decoder=d+'decoder.int8.onnx',tokens=d+'tokens.txt',num_threads=2); z=librosa.resample(y.astype(np.float32),orig_sr=sr,target_sr=16000); g=quiet(y,sr,.2); out=[]; a=0.; T=len(y)/sr
    while a<T:
        c=[x[0]+x[1]/2 for x in g if a+12<x[0]<a+26]; b=c[-1] if c and T-a>27 else T; s=r.create_stream(); s.accept_waveform(16000,z[int(a*16000):int(b*16000)]); r.decode_stream(s); out.append(s.result.text); a=b
    return ' '.join(out)
if mode=='score':
    import librosa
    for f in sorted(glob.glob(f'{R}vo/{PART}/take*.wav')):
        y,sr=sf.read(f); A=norm(' '.join(S[PART]['L'])); B=norm(hear(y,sr)); m=difflib.SequenceMatcher(None,A,B,autojunk=False); bad=[(' '.join(A[a:b]),' '.join(B[c:d])) for o,a,b,c,d in m.get_opcodes() if o!='equal']; f0,vf,_=librosa.pyin(y,fmin=60,fmax=320,sr=sr,frame_length=2048); n=len(f0)//4; md=[round(float(np.nanmedian(f0[i*n:(i+1)*n]))) for i in range(4)]; lv=[round(float(20*np.log10(np.sqrt((y[i*len(y)//4:(i+1)*len(y)//4]**2).mean())+1e-9)),1) for i in range(4)]; g=quiet(y,sr)
        print(os.path.basename(f),f'{len(y)/sr:.1f}s','words/s',round(len(A)/(len(y)/sr-sum(x[1] for x in g)),2),'pitch by quarter',md,'spread',round(float(np.nanstd(f0))),'level',lv,'pauses',len(g),'longest',round(max([x[1] for x in g[1:-1]] or [0]),2),'WRONG',bad)
    sys.exit()
take=sys.argv[3]; sp=float(sys.argv[4]) if len(sys.argv)>4 else 1.
y,sr=sf.read(f'{R}vo/{PART}/take{take}.wav'); g=quiet(y,sr,.13); h0=g[0][1] if g and g[0][0]<.02 else 0.; t1=g[-1][0] if g and g[-1][0]+g[-1][1]>len(y)/sr-.05 else len(y)/sr; o=[]; p=max(0,h0-.03)
for a,d in g:
    if a<=h0 or a>=t1-.01 or d<.24: continue
    nd=.15+.24*d; c=a+d/2; k=(d-nd)/2; seg=y[int(p*sr):int((c-k)*sr)].copy(); f=int(.008*sr); seg[-f:]*=np.linspace(1,0,f); seg[:f]*=np.linspace(0,1,f); o.append(seg); p=c+k
seg=y[int(p*sr):int(min(len(y)/sr,t1+.10)*sr)].copy(); f=int(.03*sr); seg[-f:]*=np.linspace(1,0,f); o.append(seg); y=np.concatenate(o)
if sp!=1.:      # pulse by pulse (PSOLA): rubberband's default smeared the word tails and he heard it as echo (Dec 31)
    import parselmouth; from parselmouth.praat import call; m_=call(parselmouth.Sound(y,sr),'To Manipulation',.01,60,320); d_=call('Create DurationTier','d',0,len(y)/sr); call(d_,'Add point',0,1/sp); call([m_,d_],'Replace duration tier'); y=call(m_,'Get resynthesis (overlap-add)').values[0]
DIR=R+PART; L=S[PART]['L']; json.dump([{'text':t} for t in L],open(DIR+'/lines.json','w'),indent=0); src=open(HD+'gem3d/voice_flow.py').read().split('import librosa, subprocess')[0]; av=sys.argv; exec(src); assert SR==sr,(SR,sr)
import librosa, subprocess, pyloudnorm as pyln
from scipy import signal as sg
CF=S[PART]; BK=[(0,len(L),[])]; GAPB=[]; TAIL=CF['tail']; Zs=[y]; body=open(HD+'ep3/vo.py').read(); body=body[body.index("ts=[.12]"):]
PH={"pickup's":'P IH K AH P S','twentysix':'T W EH N T IY S IH K S','twentytwo':'T W EH N T IY T UW','twentythreeyearold':'T W EH N T IY TH R IY Y IH R OW L D','peels':'P IY L Z','swelled':'S W EH L D','hindenburg':'HH IH N D AH N B ER G','yank':'Y AE NG K','windshield':'W IH N D SH IY L D','windshields':'W IH N D SH IY L D','cannonball':'K AE N AH N B AO L','eyebrows':'AY B R AW Z',"tire's":'T AY ER Z'}
body=body.replace("\nW=[]","\nfor w in {re.sub(r\"[^a-z']\",'',w.lower()) for w in ' '.join(L).split()}:\n    if dec.lookup_word(w) is None: print('ADD',w); dec.add_word(w,PH[w],True)\nW=[]",1); exec(body)

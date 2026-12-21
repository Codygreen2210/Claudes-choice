# The fluid read (Dec 21 2026): each half of the script is ONE model pass, so pitch and pauses carry across sentences. No stretching, no per-line
# leveling; only the silence at sentence ends is nudged to meet the picture. Then real word times for the captions (times.json "words").
#   GB='[0.06,0.2,0.12,0.06]' SB=1.07 python3 voice_flow.py      -> /root/vt/gem/vo3
import json,re,sys,os,numpy as np,soundfile as sf
sys.path.insert(0,'/root/vt')
from kokoro_onnx import Kokoro
SR=24000; V='/root/vt/v/'
k=Kokoro(V+'kokoro-v1.0.onnx',V+'voices-v1.0.bin')
st=k.get_voice_style('am_fenrir')*.65+k.get_voice_style('am_puck')*.35
say={w:p for w,p in json.load(open('/home/claude/claudes-choice/studio/voice/say.json')).items() if not w.startswith('_')}
def ph(t):
    p=k.tokenizer.phonemize(t,'en-us')
    for w,f in say.items():
        if re.search(r'\b'+re.escape(w)+r'\b',t,re.I): p=p.replace(k.tokenizer.phonemize(w,'en-us').strip(),f)
    return re.sub(r'\bwɜː\b','wɚ',p).replace('ɜː','ɜɹ')
def read(t,sp):
    p=ph(t); tok=k.tokenizer.tokenize(p); assert len(tok)<510,len(tok)
    return k._create_audio(p,st,sp)[0],len(tok)
def gaps(y,db=-36,mn=.07):
    e=np.sqrt(np.convolve(y.astype(float)**2,np.ones(240)/240,'same')); q=e<e.max()*10**(db/20); r=[];i=0
    while i<len(q):
        if q[i]:
            j=i
            while j<len(q) and q[j]:j+=1
            if j-i>mn*SR: r.append((i/SR,(j-i)/SR))
            i=j
        else:i+=1
    return r

import librosa, subprocess, pyloudnorm as pyln
from scipy import signal as sg
A="Two astronauts just told NASA there's a UFO outside their window. It's December nineteen sixty five, and Gemini six is heading home when Tom Stafford gets on the radio and says it's flying north to south, really low. Houston has no clue what it is. Then he says to stand by, because it's trying to send a signal."
B="That's Wally Schirra, on a harmonica smaller than his thumb, and Stafford is shaking the bells. There was never a UFO. They were just pretending to see Santa Claus. They kept it a secret from everyone in Houston, who told them, you're too much! And that little prank made Jingle Bells the first song ever played in space. Follow for more true stories that sound made up."
SA,SB=float(os.environ.get('SA','1.1')),float(os.environ.get('SB','1.05'))
def block(t,sp,adj):
    """One read; adj = seconds added to (or taken from) the quiet at the k-th sentence end, in the middle of the silence."""
    y,_=read(t,sp); g=gaps(y,mn=.14); head=g[0][0]+g[0][1]; tail=g[-1][0]; inner=[x for x in gaps(y,mn=.14) if x[0]>head+.1 and x[0]<tail-.1]
    print('gaps',[(round(a-head,2),round(b,2)) for a,b in inner]); assert len(inner)>=len(adj),(len(inner),len(adj))
    ends=sorted(sorted(inner,key=lambda q:-q[1])[:len(adj)]); out=[];p=int((head-.04)*SR)
    for (a,b),d in zip(ends,adj):
        m=int((a+b/2)*SR)
        if d>=0: out+=[y[p:m],np.zeros(int(d*SR))]; p=m
        else: c=int(-d*SR/2); out+=[y[p:m-c]]; p=m+c
    out.append(y[p:int((tail+.09)*SR)]); z=np.concatenate(out).astype(float); f=int(.012*SR); z[:f]*=np.linspace(0,1,f); z[-f*3:]*=np.linspace(1,0,f*3); return z
a=block(A,SA,json.loads(os.environ.get('GA','[-0.04,-0.08,0.0]')))
b=block(B,SB,json.loads(os.environ.get('GB','[0.08,0.24,0.14,0.08]')))
t0,t1=0.14,float(os.environ.get('T1','21.2')); TOTAL=39.88340136054422
y=np.zeros(int(TOTAL*SR)+1); y[int((t0-.04)*SR):int((t0-.04)*SR)+len(a)]+=a; i=int((t1-.04)*SR); y[i:i+len(b)]+=b
print('A',t0,round(t0-.04+len(a)/SR,2),'B',t1,round(t1-.04+len(b)/SR,2))
# the house tone: match the reference read, gentle compression, the same EQ; one fixed gain (no riding, so the read keeps its own ups and downs)
ltas=lambda s:(lambda f,p:(f,10*np.log10(p+1e-14)))(*sg.welch(s,SR,nperseg=2048))
ref,_=librosa.load(V+'beer_ref.wav',sr=SR); f,Lr=ltas(ref); _,Ly=ltas(np.r_[a,b]); d=np.clip(sg.savgol_filter(Lr-Ly-np.mean((Lr-Ly)[(f>300)&(f<3000)]),101,2),-5,5); d[f<70]=-12
y=sg.lfilter(sg.minimum_phase(sg.firwin2(513,f/(SR/2),10**(d/20)),method='homomorphic'),[1.0],y)
ab=np.abs(y); env=np.zeros_like(ab); e=0.; ka,kr=np.exp(-1/(.005*SR)),np.exp(-1/(.12*SR))
for j,v in enumerate(ab): e=ka*e+(1-ka)*v if v>e else kr*e+(1-kr)*v; env[j]=e
th=10**(-20/20)*env.max(); y=y*np.where(env>th,(th+(env-th)/2.0)/(env+1e-9),1.0)
O='/root/vt/gem/vo3'; os.makedirs(O,exist_ok=True); sf.write(O+'/raw.wav',y/np.abs(y).max()*.7,SR)
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',O+'/raw.wav','-af','equalizer=f=450:t=o:w=1.3:g=-5,equalizer=f=150:t=o:w=1:g=2','-ar','44100',O+'/eq.wav'],check=True)
z,s=sf.read(O+'/eq.wav'); z*=10**((-18-pyln.Meter(s).integrated_loudness(z))/20); sf.write(O+'/pre.wav',z,s); print('crest in',round(20*np.log10(np.abs(z).max())+18,1))
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',O+'/pre.wav','-af','alimiter=limit=0.5:attack=4:release=70:level=false','-c:a','pcm_s24le',O+'/narration.wav'],check=True); z,s=sf.read(O+'/narration.wav')     # only the few sharpest peaks
# word timings
from pocketsphinx import Decoder,get_model_path
mp=get_model_path(); dec=Decoder(hmm=os.path.join(mp,'en-us','en-us'),dict=os.path.join(mp,'en-us','cmudict-en-us.dict'),lm=None,loglevel='FATAL')
for w,p in (('schirra','SH IH R AA'),('stafford','S T AE F ER D'),('ufo','Y UW EH F OW')):
    if dec.lookup_word(w) is None or w=='ufo': dec.add_word(w+('' if dec.lookup_word(w) is None else '(9)'),p,True)
W=[]
for t,(lo,hi) in ((A,(0,17.0)),(B,(t1-.15,39.8))):
    ws=[re.sub(r"[^a-z']",'',w.lower()) for w in t.split()]; dec.set_align_text(' '.join(ws)); q=librosa.resample(z[int(lo*s):int(hi*s)],orig_sr=s,target_sr=16000); dec.start_utt(); dec.process_raw((np.clip(q,-1,1)*32767).astype(np.int16).tobytes(),full_utt=True); dec.end_utt()
    r=[(x.word,lo+x.start_frame/100,lo+(x.end_frame+1)/100) for x in dec.seg() if not x.word.startswith('<') and x.word not in('(NULL)',)]; assert len(r)==len(ws),(len(r),len(ws)); W+=[(o,u,v) for o,(_,u,v) in zip(t.split(),r)]
json.dump(W,open(O+'/words.json','w'))
print(' '.join(f'{o}@{u:.2f}' for o,u,v in W))

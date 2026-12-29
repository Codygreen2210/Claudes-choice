# the show's narration, one part at a time:  python3 vo.py PART   (script.json) -> /root/vt/ep2/PART/{lines,times}.json + narration.wav
import sys,os,json,re,numpy as np,soundfile as sf
src=open('/home/claude/claudes-choice/studio/samples/blender/gem3d/voice_flow.py').read().split('import librosa, subprocess')[0]; exec(src)
PART=sys.argv[1]; CF=json.load(open('/home/claude/claudes-choice/studio/samples/blender/ep2/script.json'))[PART]; L=CF['L']; DIR='/root/vt/ep2/'+PART; os.makedirs(DIR,exist_ok=True)
json.dump([{'text':t} for t in L],open(DIR+'/lines.json','w'),indent=0)
import librosa, subprocess, pyloudnorm as pyln
from scipy import signal as sg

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

_e=[0]+CF['B']; BK=[(a,b,[]) for a,b in zip(_e,_e[1:])]; GAPB=CF.get('gap',[.26]*(len(BK)-1)); TAIL=CF['tail']
for x,z,_ in BK: print(len(k.tokenizer.tokenize(ph(' '.join(L[x:z])))),end=' ')
Zs=[block(' '.join(L[x:z]),1.28,adj) for x,z,adj in BK]; lv=[np.sqrt((q[np.abs(q)>.02]**2).mean()) for q in Zs]; Zs=[q*(np.median(lv)/l) for q,l in zip(Zs,lv)]; print('levels',np.round(lv,3))
ts=[.12]
for q,g_ in zip(Zs,GAPB): ts.append(ts[-1]-.04+len(q)/SR-.09+g_)
TOTAL=round(ts[-1]-.04+len(Zs[-1])/SR+TAIL,2); y=np.zeros(int(TOTAL*SR)+1); a=np.concatenate(Zs); b=a[:1]
for q,t in zip(Zs,ts): i=int((t-.04)*SR); y[i:i+len(q)]+=q
print('TOTAL',TOTAL,np.round(ts,2))
# the house tone: match the reference read, gentle compression, the same EQ; one fixed gain (no riding, so the read keeps its own ups and downs)
ltas=lambda s:(lambda f,p:(f,10*np.log10(p+1e-14)))(*sg.welch(s,SR,nperseg=2048))
ref,_=librosa.load(V+'beer_ref.wav',sr=SR); f,Lr=ltas(ref); _,Ly=ltas(np.r_[a,b]); d=np.clip(sg.savgol_filter(Lr-Ly-np.mean((Lr-Ly)[(f>300)&(f<3000)]),101,2),-5,5); d[f<70]=-12
y=sg.lfilter(sg.minimum_phase(sg.firwin2(513,f/(SR/2),10**(d/20)),method='homomorphic'),[1.0],y)
ab=np.abs(y); env=np.zeros_like(ab); e=0.; ka,kr=np.exp(-1/(.005*SR)),np.exp(-1/(.12*SR))
for j,v in enumerate(ab): e=ka*e+(1-ka)*v if v>e else kr*e+(1-kr)*v; env[j]=e
th=10**(-20/20)*env.max(); y=y*np.where(env>th,(th+(env-th)/2.0)/(env+1e-9),1.0)
O=DIR; os.makedirs(O,exist_ok=True); sf.write(O+'/raw.wav',y/np.abs(y).max()*.7,SR)
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',O+'/raw.wav','-af','equalizer=f=450:t=o:w=1.3:g=-5,equalizer=f=150:t=o:w=1:g=2','-ar','44100',O+'/eq.wav'],check=True)
z,s=sf.read(O+'/eq.wav'); z*=10**((-18-pyln.Meter(s).integrated_loudness(z))/20); sf.write(O+'/pre.wav',z,s); print('crest in',round(20*np.log10(np.abs(z).max())+18,1))
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',O+'/pre.wav','-af','alimiter=limit=0.5:attack=4:release=70:level=false','-c:a','pcm_s24le',O+'/narration.wav'],check=True); z,s=sf.read(O+'/narration.wav')     # only the few sharpest peaks

from pocketsphinx import Decoder,get_model_path
mp=get_model_path(); dec=Decoder(hmm=os.path.join(mp,'en-us','en-us'),dict=os.path.join(mp,'en-us','cmudict-en-us.dict'),lm=None,loglevel='FATAL')
for w,p in(('skydivers','S K AY D AY V ER Z'),('yank','Y AE NG K'),('parachute','P EH R AH SH UW T'),('chute','SH UW T'),('tumbling','T AH M B L IH NG'),('squishing','S K W IH SH IH NG'),('stomp','S T AA M P')):
    if dec.lookup_word(w) is None: dec.add_word(w,p,True)
W=[]
for (x,z_,_),t0_,q_ in zip(BK,ts,Zs):
    LL=L[x:z_]; lo,hi=max(0,t0_-.12),t0_+len(q_)/SR+.02
    ws=[re.sub(r"[^a-z']",'',w.lower()) for w in ' '.join(LL).split()]; dec.set_align_text(' '.join(ws)); q=librosa.resample(z[int(lo*s):int(hi*s)],orig_sr=s,target_sr=16000); dec.start_utt(); dec.process_raw((np.clip(q,-1,1)*32767).astype(np.int16).tobytes(),full_utt=True); dec.end_utt()
    sg_=[(re.sub(r'\(\d+\)','',v.word),lo+v.start_frame/100,lo+(v.end_frame+1)/100) for v in dec.seg() if not v.word.startswith('<') and v.word!='(NULL)' and not v.word.startswith('[')]; import difflib; r=[None]*len(ws)
    for o,a1,a2,b1,b2 in difflib.SequenceMatcher(None,ws,[g[0] for g in sg_],autojunk=False).get_opcodes():
        if o=='equal':
            for q1,q2 in zip(range(a1,a2),range(b1,b2)): r[q1]=sg_[q2][1:]
    for i_ in range(len(r)):
        if r[i_] is None: print('MISSED WORD',ws[i_]); e_=r[i_-1][1] if i_ else lo+.12; n_=next((x[0] for x in r[i_+1:] if x),hi); r[i_]=(e_,max(e_+.05,n_))
    k_=0
    for l in LL: n=len(l.split()); W.append([list(map(lambda v:round(v,3),q)) for q in r[k_:k_+n]]); k_+=n
st=[w[0][0] for w in W]; json.dump(dict(total=TOTAL,starts=st,voice=[[w[0][0],w[-1][1]] for w in W],durs=[round(b-a,3) for a,b in zip(st,st[1:]+[TOTAL])],words=W),open(DIR+'/times.json','w'))
for l,w in zip(L,W): print(' '.join(f'{o}@{u[0]:.2f}' for o,u in zip(l.split(),w)))

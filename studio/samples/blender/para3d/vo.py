# one flowing read (Kokoro, default narrator), then real word times by aligning with pocketsphinx
import sys,os,json,re,numpy as np,soundfile as sf
src=open('/home/claude/claudes-choice/studio/samples/blender/gem3d/voice_flow.py').read().split('import librosa, subprocess')[0]; exec(src)
L=['You pull your parachute, and it comes out in a knot.', "You're still falling at a hundred and twenty miles an hour, and the ground is seventeen seconds away.", "You've got a spare on your back, but don't pull it yet, because it can wrap right around the bad one.", 'So grab the red handle by your right ribs, and rip it off, and that cuts the bad chute loose.', "Now you go for the silver one on your left, but you're tumbling, and you can't find it.", "And that's when a little box on your back saves your life.", "It's been watching how fast you drop, and at seven hundred and fifty feet, it fires a tiny blade that cuts the spare free.", 'The spare slams open with only about two seconds left, and you land on your feet.', 'So before you jump, make sure that little box is switched on.']
json.dump([{'text':t} for t in L],open('lines.json','w'),indent=0)


import librosa, subprocess, pyloudnorm as pyln
from scipy import signal as sg
A=' '.join(L[:4]); B=' '.join(L[4:]); SA,SB=1.05,1.05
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

ADJB=json.loads(os.environ.get("ADJ","[0,0,0.22,0]"))
a=block(A,SA,[.0,.0,.0]); b=block(B,SB,ADJB)
def ins(z,at,d,wn=.10):
    i0,i1=int((at-wn)*SR),int((at+wn)*SR); e=np.convolve(z[i0:i1]**2,np.ones(360)/360,'same'); m=i0+int(np.argmin(e[200:-200]))+200; f=int(.008*SR); l,r=z[:m].copy(),z[m:].copy(); l[-f:]*=np.linspace(1,0,f); r[:f]*=np.linspace(0,1,f); print('ins',m/SR,'rms',np.sqrt(e.min())); return np.concatenate([l,np.zeros(int(d*SR)),r])
t0,t1=.12,.12-.04+len(a)/SR+.16; TOTAL=round(t1-.04+len(b)/SR+1.0,2)
y=np.zeros(int(TOTAL*SR)+1); i=int((t0-.04)*SR); y[i:i+len(a)]+=a; i=int((t1-.04)*SR); y[i:i+len(b)]+=b; print('t1',t1,'TOTAL',TOTAL)
# the house tone: match the reference read, gentle compression, the same EQ; one fixed gain (no riding, so the read keeps its own ups and downs)
ltas=lambda s:(lambda f,p:(f,10*np.log10(p+1e-14)))(*sg.welch(s,SR,nperseg=2048))
ref,_=librosa.load(V+'beer_ref.wav',sr=SR); f,Lr=ltas(ref); _,Ly=ltas(np.r_[a,b]); d=np.clip(sg.savgol_filter(Lr-Ly-np.mean((Lr-Ly)[(f>300)&(f<3000)]),101,2),-5,5); d[f<70]=-12
y=sg.lfilter(sg.minimum_phase(sg.firwin2(513,f/(SR/2),10**(d/20)),method='homomorphic'),[1.0],y)
ab=np.abs(y); env=np.zeros_like(ab); e=0.; ka,kr=np.exp(-1/(.005*SR)),np.exp(-1/(.12*SR))
for j,v in enumerate(ab): e=ka*e+(1-ka)*v if v>e else kr*e+(1-kr)*v; env[j]=e
th=10**(-20/20)*env.max(); y=y*np.where(env>th,(th+(env-th)/2.0)/(env+1e-9),1.0)
O='/root/vt/para/vo'; os.makedirs(O,exist_ok=True); sf.write(O+'/raw.wav',y/np.abs(y).max()*.7,SR)
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',O+'/raw.wav','-af','equalizer=f=450:t=o:w=1.3:g=-5,equalizer=f=150:t=o:w=1:g=2','-ar','44100',O+'/eq.wav'],check=True)
z,s=sf.read(O+'/eq.wav'); z*=10**((-18-pyln.Meter(s).integrated_loudness(z))/20); sf.write(O+'/pre.wav',z,s); print('crest in',round(20*np.log10(np.abs(z).max())+18,1))
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',O+'/pre.wav','-af','alimiter=limit=0.5:attack=4:release=70:level=false','-c:a','pcm_s24le',O+'/narration.wav'],check=True); z,s=sf.read(O+'/narration.wav')     # only the few sharpest peaks

from pocketsphinx import Decoder,get_model_path
mp=get_model_path(); dec=Decoder(hmm=os.path.join(mp,'en-us','en-us'),dict=os.path.join(mp,'en-us','cmudict-en-us.dict'),lm=None,loglevel='FATAL')
for w,p in(('yank','Y AE NG K'),('parachute','P EH R AH SH UW T'),('chute','SH UW T'),('tumbling','T AH M B L IH NG'),('squishing','S K W IH SH IH NG'),('stomp','S T AA M P')):
    if dec.lookup_word(w) is None: dec.add_word(w,p,True)
W=[]
for LL,(lo,hi) in((L[:4],(0,t1-.02)),(L[4:],(t1-.1,TOTAL-.6))):
    ws=[re.sub(r"[^a-z']",'',w.lower()) for w in ' '.join(LL).split()]; dec.set_align_text(' '.join(ws)); q=librosa.resample(z[int(lo*s):int(hi*s)],orig_sr=s,target_sr=16000); dec.start_utt(); dec.process_raw((np.clip(q,-1,1)*32767).astype(np.int16).tobytes(),full_utt=True); dec.end_utt()
    r=[(lo+x.start_frame/100,lo+(x.end_frame+1)/100) for x in dec.seg() if not x.word.startswith('<') and x.word!='(NULL)']; assert len(r)==len(ws),(len(r),len(ws)); k=0
    for l in LL: n=len(l.split()); W.append([list(map(lambda v:round(v,3),q)) for q in r[k:k+n]]); k+=n
st=[w[0][0] for w in W]; json.dump(dict(total=TOTAL,starts=st,voice=[[w[0][0],w[-1][1]] for w in W],durs=[round(b-a,3) for a,b in zip(st,st[1:]+[TOTAL])],words=W),open('times.json','w'))
for l,w in zip(L,W): print(' '.join(f'{o}@{u[0]:.2f}' for o,u in zip(l.split(),w)))

# shared sound tools for the falling episode: real recordings (Sonniss GDC) on the scene's own timing, a light pulse, voice always on top
import sys,os,json,math,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,resample_poly
sys.path.insert(0,'/home/claude/claudes-choice/studio/senses'); from sfxlib import Lib,Bus,SR
L=Lib(); BY={}
for e in L.items: BY.setdefault(e['file'].rsplit('.',1)[0],e)
db=lambda d:10**(d/20)
def ss(a,b,x): u=min(1,max(0,(x-a)/(b-a))); return u*u*(3-2*u)
lerp=lambda a,b,k:a+(b-a)*k
def ld(f,a=0,b=None,fi=.004,fo=.05,pk=True):
    x=L.load(BY[f]); D=len(x)/SR; b=D if b is None else b; w=min(b-a,D); a=a if a+min(w,1.)<=D else max(0,D-w); b=min(D,a+w); x=x[int(a*SR):int(b*SR) if b else None].astype(float).copy(); n=min(len(x),max(1,int(fi*SR))); x[:n]*=np.linspace(0,1,n)[:,None]; n=min(len(x),int(fo*SR)); x[-n:]*=np.linspace(1,0,n)[:,None]; return x/np.abs(x).max() if pk else x
rmsn=lambda x:x/np.sqrt((x**2).mean()+1e-12)
def filt(x,lo=None,hi=None,o=2):
    if lo: x=sosfilt(butter(o,lo,'hp',fs=SR,output='sos'),x,axis=0)
    if hi: x=sosfilt(butter(o,hi,'lp',fs=SR,output='sos'),x,axis=0)
    return x
def loop(x,n,xf=.5):
    m=int(min(xf*SR,len(x)//3)); w=np.sin(np.linspace(0,np.pi/2,m))[:,None]; y=np.zeros((n+len(x),2)); p=0
    while p<n: z=x.copy(); z[:m]*=w; z[-m:]*=w[::-1]; y[p:p+len(z)]+=z; p+=len(z)-m
    return y[:n]
def warp(x,rate): ph=np.cumsum(rate); Lx=loop(x,int(ph[-1])+SR); i=ph.astype(int); f=(ph-i)[:,None]; return Lx[i]*(1-f)+Lx[i+1]*f
class Mix:
    def __init__(s,part):
        s.part=part; s.R=f'/root/vt/ep2/{part}/'; s.TOT=json.load(open(s.R+'times.json'))['total']; s.N=int(s.TOT*SR); s.T=np.arange(s.N)/SR; s.tt=np.arange(0,s.TOT+.01,.01); s.FX=Bus(s.TOT+4); s.BED=np.zeros((s.N,2)); s.MU=np.zeros((s.N+SR*5,2)); s.rng=np.random.default_rng(5); s.DB=-17.
    def cur(s,f): return np.interp(s.T,s.tt,[f(t) for t in s.tt])
    def fx(s,x,t,d,pan=0.,rate=1.): s.FX.put(x.astype(np.float32),max(0,t),d,pan,rate)
    def bed(s,x,curve,g): s.BED+=rmsn(x)[:s.N]*s.cur(curve)[:,None]*g
    def note(s,m,t,d,g,bright=700,det=.004):
        n=int((d+.25)*SR); q=np.arange(n)/SR; f=440*2**((m-69)/12); en=np.minimum(1,q/.006)*np.exp(-q/d*1.6)*np.minimum(1,(n/SR-q)/.1)
        for c,sg in((0,1-det),(1,1+det)): y=sum(np.sin(2*np.pi*f*sg*h*q)/h**1.25*np.exp(-q*h*1.4)*(1 if f*h<bright*3 else 0) for h in range(1,9)); a=int(t*SR); k=min(n,len(s.MU)-a); s.MU[a:a+k,c]+=(y*en*g)[:k]
    def kick(s,t,g): n=int(.35*SR); q=np.arange(n)/SR; y=np.sin(2*np.pi*(46*q+(90/28)*(1-np.exp(-q*28))))*np.exp(-q*11); a=int(t*SR); s.MU[a:a+n]+=(y*g)[:,None]
    def tick(s,t,g): n=int(.05*SR); y=filt(s.rng.standard_normal((n,2)),6000)*np.exp(-np.arange(n)/SR*90)[:,None]; a=int(t*SR); s.MU[a:a+n]+=y*g
    def pulse(s,lev,t0=0.,t1=None,bpm=126.,prog=(38,38,41,36,38,38,43,45)):
        sp=60/bpm/2; i=0; t=t0
        while t<(t1 or s.TOT-.4):
            lv=lev(t); root=prog[int(i//16)%len(prog)]
            if lv>.05:
                s.note(root+(12 if i%8 in(3,6) else 0),t,.20,.16*lv,600)
                if i%4==0: s.kick(t,.34*lv)
                if i%2==1: s.tick(t,.05*lv)
                if i%16==0: [s.note(root+24+k,t,2.4,.035*lv,900) for k in(0,3,7)]
            i+=1; t+=sp
    def chord(s,t,ms=(50,57,62,66,69),d=3.4,g=.18): [s.note(m,t+j*.035,d,g,1100,.003) for j,m in enumerate(ms)]
    def out(s,path,under=16.5,rest=6.5,mus=19.,mrest=13.,seam=True,vo=None):
        N,T,DB=s.N,s.T,s.DB; vp=vo or s.R+'narration.wav'; v,s0=sf.read(vp,always_2d=True); v=v.mean(1); v=resample_poly(v,SR,s0) if s0!=SR else v; v=np.pad(v,(0,max(0,N-len(v))))[:N]; k=int(.10*SR)
        env=lambda x,w:np.sqrt(np.convolve(x**2,np.ones(int(w*SR))/int(w*SR),'same')+1e-12)
        ve=env(v,.20); vr=np.sqrt((v[ve>ve.max()*.25]**2).mean()); v=v/vr*db(DB); talk=(env(v,.12)>db(-41)).astype(float); talk=np.convolve(np.pad(talk,(k,k)),np.ones(k)/k,'same')[k:-k]; talk=np.maximum(talk,np.maximum(np.roll(talk,-k),np.roll(talk,k)))
        bed=s.BED+s.FX.y[:N].astype(float)*.17; be=env(bed.mean(1),.18)
        def lev(tgt): g=np.minimum(2.2,tgt/be); return np.convolve(np.pad(g,(k//2,k//2),'edge'),np.ones(k//2)/(k//2),'same')[k//2:-(k//2)]
        tgt=np.where(talk>.5,db(DB-under),db(DB-rest)); tgt=np.convolve(np.pad(tgt,(k,k),'edge'),np.ones(k)/k,'same')[k:-k]; g=lev(tgt); sf.write(s.R+'stem.wav',(bed*lev(np.full(N,db(DB-6.5)))[:,None]).astype(np.float32),SR)
        m=s.MU[:N]*np.clip((s.TOT-T)/.35,0,1)[:,None]; m=m/np.sqrt((m**2).mean()+1e-12); mg=np.where(talk>.5,db(DB-mus),db(DB-mrest)); mg=np.convolve(np.pad(mg,(4*k,4*k),'edge'),np.ones(2*k)/(2*k),'same')[4*k:-4*k]
        y=v[:,None]*np.ones(2)+bed*g[:,None]+m*mg[:,None]; n=int(.004*SR); y[-n:]*=np.linspace(1,0,n)[:,None]; y[:n]*=np.linspace(0,1,n)[:,None]; O=Bus(s.TOT); O.y[:N]=y; o=O.render(s.TOT,-14.,-1.6); sf.write(path,o,SR,subtype='PCM_16'); print('ok',path,len(o)/SR)
def track(st,k): J=json.load(open(f'/root/vt/ep2/{ {"esc":"escal","heat":"heater","wire":"wirest"}.get(st,st)}/dat/anim.json')); o,n,d=J['tracks'][k][:3]; return np.frombuffer(open(f'/root/vt/ep2/{ {"esc":"escal","heat":"heater","wire":"wirest"}.get(st,st)}/dat/anim.bin','rb').read(),np.float32,n,o).reshape(-1,d)
W1_,W2_,W3_='20261114-201109_r1_00054','r6_00046','20261114-201115_r6_00050'
def whooshes(M,ev):
    wh=[ld(W1_,.1,1.6,fi=.15,fo=.5),ld(W2_,fi=.1,fo=.3),ld(W3_,.6,2.4,fi=.2,fo=.6)]
    for i,(q,d,g) in enumerate(ev): x=wh[i%3]; M.fx(x,q,g,.3*(-1)**i,len(x)/SR/(d+.35))

# sound for the brakes Short: real recordings (Sonniss GDC, royalty-free) put on the scene's own timing, a quiet pulse, the voice on top.  python3 sound.py OUT.wav
import sys,os,json,math,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,sosfiltfilt,resample_poly
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../senses')); from sfxlib import Lib,Bus,SR
from path import mph,T_G,T_STOP
src=open('story.py').read(); from numpy import clip
def ss(a,b,x): u=min(1,max(0,(x-a)/(b-a))); return u*u*(3-2*u)
def key(t,K):
    for (a,u),(b,v) in zip(K,K[1:]):
        if t<b: return u+(v-u)*ss(a,b,t) if t>a else u
    return K[-1][1]
lerp=lambda a,b,k:a+(b-a)*k
exec([l for l in src.split('\n') if 'PUMPS=' in l][0]); exec(src[src.index('def pedal(t):'):src.index('FO=json')].replace('clampf','(lambda x:min(1,max(0,x)))'))
TOT=json.load(open('times.json'))['total']; TL=TOT-.55; N=int(TOT*SR); L=Lib(); BY={}
for e in L.items: BY.setdefault(e['file'],e)
rng=np.random.default_rng(5)
def ld(f,a=0,b=None,fi=.004,fo=.05,pk=True):
    x=L.load(BY[f]); x=x[int(a*SR):int(b*SR) if b else None].copy(); n=int(fi*SR); x[:n]*=np.linspace(0,1,n)[:,None]; n=min(len(x),int(fo*SR)); x[-n:]*=np.linspace(1,0,n)[:,None]
    return x/np.abs(x).max() if pk else x
def rmsn(x): return x/np.sqrt((x**2).mean()+1e-12)
def filt(x,lo=None,hi=None,o=2):
    if lo: x=sosfilt(butter(o,lo,'hp',fs=SR,output='sos'),x,axis=0)
    if hi: x=sosfilt(butter(o,hi,'lp',fs=SR,output='sos'),x,axis=0)
    return x
def loop(x,n,xf=.5):                              # endless texture from a clip
    m=int(xf*SR); w=np.sin(np.linspace(0,np.pi/2,m))[:,None]; y=np.zeros((n+len(x),2)); p=0
    while p<n: z=x.copy(); z[:m]*=w; z[-m:]*=w[::-1]; y[p:p+len(z)]+=z; p+=len(z)-m
    return y[:n]
def warp(x,rate):                                 # play a looping clip at a changing speed
    ph=np.cumsum(rate); Lx=loop(x,int(ph[-1])+SR); i=ph.astype(int); f=(ph-i)[:,None]; return Lx[i]*(1-f)+Lx[i+1]*f
T=np.arange(N)/SR; ct=np.where(T<TL,T,T-TOT); tt=np.arange(0,TOT+.01,.01)
cur=lambda f:np.interp(T,tt,[f(t if t<TL else t-TOT) for t in tt])
db=lambda d:10**(d/20)
FX=Bus(TOT+2); fx=lambda x,t,d,pan=0.,rate=1.: FX.put(x.astype(np.float32),t,d,pan,rate)
v=cur(mph); moving=np.clip(v/75,0,1.1); outside=cur(lambda t:1-ss(1.8,2.4,t)*(1-ss(18.7,19.1,t))*.55)
# ---- road, wind and engine follow the car's real speed; they die as the gravel stops it
road=rmsn(ld('20261114-201109_r7_00017.ogg',1.,7.5)); r=warp(road,.72+.38*moving); lo=filt(r,85,1100); r=lo+(filt(r,900)*outside[:,None])
on=np.where(T<T_G,1.,np.exp(-np.maximum(0,T-T_G)*3.))[:,None]; BEDR=r*(moving[:,None]**1.6)*on*.10
eng=rmsn(ld('20261114-201112_r10_00043.ogg',3.,7.6)); gr=cur(lambda t:{5:1.,4:1.28,3:1.72,2:2.35}[gear(t)]); k=int(.09*SR); gr=np.convolve(np.pad(gr,(k,k),'edge'),np.ones(k)/k,'same')[k:-k]
ev=cur(lambda t:.30+.75*ss(14.9,15.7,t)*(1-ss(18.,20.,t))+.12*ss(18.9,19.4,t)); e=filt(warp(eng,np.clip(gr*(v/74)*.92,.25,3)),60,5200); idle=np.where(T>T_STOP-.7,np.exp(-(T-T_STOP+.7)*2.2),1.); BEDE=e*(ev*np.where(T<T_G,1,np.clip(1-(T-T_G)*.35,0,1))*idle)[:,None]*.075
st=T>=TL; BEDE[st]=BEDE[:st.sum()][:st.sum()] if 0 else BEDE[st]
# ---- hot brakes hiss while they show; smoke
his=rmsn(ld('20261114-201106_r2_00057.ogg',1.,7.5)); hz=cur(lambda t:.55*(1-ss(1.9,2.6,t))+1.*ss(5.8,6.6,t)*(1-ss(10.9,11.3,t))*.8+.0); BEDH=filt(loop(his,N),700)*hz[:,None]*.030
bub=rmsn(ld('20261114-201112_r8_00055.ogg',.2,7.8)); bz=cur(lambda t:ss(6.7,8.3,t)*(1-ss(9.4,9.6,t))*1.+.55*ss(10.0,10.1,t)*(1-ss(10.85,11.1,t))); BEDB=filt(loop(bub,N),160)*bz[:,None]*.075
# ---- the pedal
PD=['r10_00037.flac']; stompx=ld('r10_00037.flac',.14,.60); thud=ld('20261114-201109_r1_00005.ogg',0,1.2,fo=.5); squeak=ld('20261114-201106_r3_00078.ogg',4.2,4.7); clunk=ld('20261114-201106_r3_00078.ogg',1.38,1.65)
fx(stompx,3.12,-3); fx(filt(thud,None,900),3.20,-9)
fx(stompx,4.28,-1,rate=.9); fx(filt(thud,None,700),4.52,-3); fx(clunk,4.54,-3); fx(ld('20261114-201115_r1_00028.ogg'),4.50,-15)
# find each pump from the scene's pedal curve
ts=np.arange(11.0,14.2,1/120); pk=np.array([pedal(t) for t in ts]); dn=[ts[i] for i in range(1,len(ts)-1) if pk[i]>=pk[i-1] and pk[i]>pk[i+1]+1e-9 and pk[i]>.4]; print('pumps',np.round(dn,2))
sq=[ld('20261114-201106_r4_00124.ogg',a,b,fo=.12) for a,b in((.05,.55),(2.95,3.45),(4.9,5.45))]
for i,t in enumerate(dn): fx(stompx,t-.10,-3+rng.uniform(-1,1),rate=1.05+.04*(i%3)); fx(filt(thud,None,800),t-.03,-9); fx(sq[i%3],t-.08,-14); fx(filt(clunk,200),t+.12,-13,rate=1.2)
# ---- the piston squashing bubbles
for i,t in enumerate((9.62,10.26)): fx(sq[2] if i==0 else sq[0],t,1.5); fx(filt(sq[1],None,1800),t+.04,-3,rate=.7); fx(filt(thud,None,600),t+.12,-12)
for t in(9.95,10.62): fx(filt(sq[1],500),t,-10,rate=1.5)
# ---- gears: a click each, the engine jumps up with it
gk=[ld('20261114-201115_r3_00004.ogg',a,b,fo=.1) for a,b in((4.42,4.85),(5.32,5.72),(6.5,6.85))]
for i,(t,_) in enumerate(GEAR[1:]): fx(gk[i],t-.05,-2); fx(filt(thud,None,500),t,-13)
fx(filt(ld('20261114-201109_r1_00241.ogg',1.2,2.75,fi=.2,fo=.5),120,6000),15.62,-12)
# ---- parking brake: slow clicks as the lever comes up
ck=ld('20261114-201106_r3_00057.ogg',4.78,4.86,fo=.03); hb=[ld('20261114-201106_r3_00057.ogg',a,a+.085,fo=.03) for a in(4.78,4.88,4.97,5.05)]
for i in range(9): t=17.05+(18.35-17.05)*(i+.5)/9; fx(hb[i%4],t,-3+rng.uniform(-1.5,1),-.25)
fx(ld('20261114-201106_r1_00090.ogg' if 0 else '20261114-201109_r3_00017.ogg',.2,.6),16.86,-16)
# ---- the yank: seven teeth at once, then the red car spins away screaming and hops the rail
fx(ld('20261114-201115_r5_00039.ogg'),18.84,-1); scr=filt(ld('20261114-201106_r5_00093.ogg',3.7,5.6,fi=.03,fo=.7),500); fx(scr,19.16,-2,.15); fx(filt(ld('20261114-201106_r5_00093.ogg',1.3,2.4,fo=.5),700),19.35,-10,.5)
fx(filt(thud,None,1200),20.05,-6,.5); fx(ld('20261114-201115_r2_00049.ogg'),20.06,-9,.55); fx(ld('20261114-201109_r1_00054.ogg',.2,1.5,fi=.1,fo=.5),20.25,-12,.7,.8)
# ---- the gravel: a hit, a roar that fades with the speed, stones raining, then the last trickle
fx(ld('20261114-201109_r1_00005.ogg',0,2.4,fo=1.),T_G-.01,0); fx(ld('20261114-201106_r5_00074.ogg',.38,3.6,fo=1.),T_G,-2); fx(ld('20261114-201106_r1_00126.ogg',2.78,3.15),T_G+.02,-3)
peb=rmsn(ld('20261114-201112_r13_00038.ogg',.2,7.6)); dr=rmsn(ld('r10_00036.flac',2.5,7.8)); gz=np.where(T>=T_G-.02,np.clip(v/45,0,1)**.8,0)*(T<TL)*np.minimum(1,np.maximum(0,(T-T_G+.02)/.05)); wob=1+.35*np.sin(2*np.pi*np.cumsum(v*.447/1.9)/SR); pr=warp(peb,.55+.6*np.clip(v/45,0,1))
BEDG=(filt(pr,120,9000)*.115+filt(warp(dr,.6+.6*np.clip(v/45,0,1)),40,2500)*.075)*(gz*wob)[:,None]
for i in range(26): t=T_G+.35+rng.gamma(2.2,.55); fx(ld('20261114-201115_r8_00008.ogg'),min(t,26.9),-15+rng.uniform(-4,3),rng.uniform(-.6,.6),rng.uniform(.8,1.6))
fx(ld('20261114-201112_r8_00069.ogg',1.9,4.1,fo=1.2),26.15,-9); fx(filt(ld('20261114-201115_r2_00043.ogg' if 0 else '20261114-201106_r1_00126.ogg',.8,1.1),None,2500),T_STOP-.05,-9)
# ---- steam: it sighs when it stops, then the last blast covers the jump back to the road
sb=ld('20261114-201106_r1_00080.ogg',.0,3.4,fi=.3,fo=1.); fx(filt(sb,500),26.75,-9,.2); fx(filt(ld('20261114-201106_r2_00057.ogg',1.,4.6,fi=.6,fo=.8),600),26.9,-6,.2); ST=filt(ld('20261114-201106_r1_00080.ogg',.0,2.,fi=.75,fo=.55),300); fx(ST,28.80,4)
# ---- camera moves
wh=[ld('20261114-201109_r1_00054.ogg',.1,1.6,fi=.15,fo=.5),ld('r6_00046.flac',fi=.1,fo=.3),ld('20261114-201115_r6_00050.ogg',.6,2.4,fi=.2,fo=.6)]
for i,(t,d,g) in enumerate(((1.75,1.,-9),(5.55,.8,-9),(9.05,.7,-13),(10.75,.6,-9),(13.75,.7,-9),(16.05,.6,-9),(18.45,.8,-10),(22.1,.9,-12),(26.9,1.,-13))): w_=wh[i%3]; fx(w_,t,g,.3*(-1)**i,len(w_)/SR/(d+.35))
fxb=FX.y[:N].astype(float); beds=BEDR+BEDE+BEDH+BEDB+BEDG
# ---- a low pulse that keeps pace with the trouble and lets go when he stops
MU=np.zeros((N+SR*4,2)); bpm=126.; sp=60/bpm/2
def note(m,t,d,g,bright=700,det=.004):
    n=int((d+.25)*SR); q=np.arange(n)/SR; f=440*2**((m-69)/12); en=np.minimum(1,q/.006)*np.exp(-q/d*1.6)*np.minimum(1,(n/SR-q)/.1)
    for c,s in((0,1-det),(1,1+det)):
        y=sum(np.sin(2*np.pi*f*s*h*q)/h**1.25*np.exp(-q*h*1.4)*(1 if f*h<bright*3 else 0) for h in range(1,9)); a=int(t*SR); MU[a:a+n,c]+=y*en*g
def kick(t,g):
    n=int(.35*SR); q=np.arange(n)/SR; y=np.sin(2*np.pi*(46*q+ (90/28)*(1-np.exp(-q*28))))*np.exp(-q*11); a=int(t*SR); MU[a:a+n]+=(y*g)[:,None]
def tick(t,g):
    n=int(.05*SR); y=filt(rng.standard_normal((n,2)),6000)*np.exp(-np.arange(n)/SR*90)[:,None]; a=int(t*SR); MU[a:a+n]+=y*g
prog=[38,38,41,36,38,38,43,45]; i=0; t=0.
while t<T_G-.3:
    bar=int(i//16); root=prog[bar%8]; lv=.75 if t<11 else 1.; note(root+(12 if i%8 in(3,6) else 0),t,.20,.16*lv,600)
    if i%4==0: kick(t,.34*lv)
    if i%2==1: tick(t,.05)
    if i%16==0: [note(root+24+k,t,2.4,.035,900) for k in(0,3,7)]
    i+=1; t+=sp
[kick(T_G,.6)]; [note(38+k,T_G,2.6,.10,700) for k in(0,12,19)]
[note(m,26.70+j*.05,3.4,.20,1100,.003) for j,m in enumerate((50,57,62,66,69))]; [note(m,28.2+j*.03,2.,.16,1100,.003) for j,m in enumerate((55,62,67,71))]
q=np.clip((TOT-T)/.35,0,1); MUS=MU[:N]*q[:,None]*np.where(T>TL-.2,np.clip((TL+.1-T)/.3,0,1),1)[:,None]
# ---- put together: the bed is held under the voice wherever he speaks, louder in the gaps, transients kept
vo,s0=sf.read('/root/vt/brk/vo/narration.wav',always_2d=True); vo=resample_poly(vo.mean(1),SR,s0) if s0!=SR else vo.mean(1); vo=np.pad(vo,(0,max(0,N-len(vo))))[:N]
def env(x,w): k=int(w*SR); return np.sqrt(np.convolve(x**2,np.ones(k)/k,'same')+1e-12)
ve=env(vo,.20); vr=np.sqrt((vo[ve>ve.max()*.25]**2).mean()); vo=vo/vr*db(-17.); talk=(env(vo,.12)>db(-41)).astype(float); k=int(.10*SR); talk=np.convolve(np.pad(talk,(k,k)),np.ones(k)/k,'same')[k:-k]; talk=np.maximum(talk,np.maximum(np.roll(talk,-int(.10*SR)),np.roll(talk,int(.10*SR))))
bed=beds+fxb*.17; bd=bed.mean(1); be=env(bd,.18); tgt=np.where(talk>.5,db(-17-float(os.environ.get('UNDER',15.2))),db(-17-6.5)); tgt=np.convolve(np.pad(tgt,(k,k),'edge'),np.ones(k)/k,'same')[k:-k]; g=np.minimum(2.2,tgt/be); g=np.convolve(np.pad(g,(k//2,k//2),'edge'),np.ones(k//2)/(k//2),'same')[k//2:-(k//2)]
m=MUS/np.sqrt((MUS**2).mean()); mg=np.where(talk>.5,db(-17-19.),db(-17-13.)); mg=np.convolve(np.pad(mg,(4*k,4*k),'edge'),np.ones(2*k)/(2*k),'same')[4*k:-4*k]
OUTB=Bus(TOT); y=vo[:,None]*np.ones(2)+bed*g[:,None]+m*mg[:,None]; n=int(.004*SR); y[-n:]=y[-n:]*np.linspace(1,0,n)[:,None]+y[0]*np.linspace(0,1,n)[:,None]
OUTB.y[:N]=y; out=OUTB.render(TOT,-14.,-1.3); sf.write(sys.argv[1],out,SR,subtype='PCM_16'); sf.write('/root/vt/brk/bed.wav',(bed*g[:,None]+m*mg[:,None]).astype(np.float32),SR); print('ok',len(out)/SR)

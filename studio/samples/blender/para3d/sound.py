# sound for the parachute Short: a real jumper's chest mic, a real canopy opening, real gear (Sonniss GDC, royalty-free) on the scene's own timing.  python3 sound.py OUT.wav
import sys,os,json,math,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,sosfiltfilt,resample_poly
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../senses')); from sfxlib import Lib,Bus,SR
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from tmap import st as SC,Ti,BOX0,BOX1
def ss(a,b,x): u=min(1,max(0,(x-a)/(b-a))); return u*u*(3-2*u)
lerp=lambda a,b,k:a+(b-a)*k
TOT=json.load(open('/root/vt/para/times.json'))['total']; N=int(TOT*SR); L=Lib(); BY={}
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
T=np.arange(N)/SR; tt=np.arange(0,TOT+.01,.01)
cur=lambda f:np.interp(T,tt,[f(SC(t)) for t in tt]); curT=lambda f:np.interp(T,tt,[f(t) for t in tt]); db=lambda d:10**(d/20)          # cur: scene time, curT: screen time
FX=Bus(TOT+3); fT=lambda x,t,d,pan=0.,rate=1.: FX.put(x.astype(np.float32),max(0,t),d,pan,rate); fx=lambda x,t,d,pan=0.,rate=1.: fT(x,Ti(max(0,t)),d,pan,rate)
S1='20261114-201115_r'
# ---- the wind he falls through: a jumper's own chest mic. Muffled inside the pack, gone under the open spare
air=rmsn(ld(S1+'6_00058.ogg',4.2,7.7)); w=loop(air,N,.8); lo_=filt(w,60,700); full=filt(w,60)
lev=cur(lambda t:lerp(.80,1.,ss(14.7,15.2,t))*(1-.62*ss(22.0,22.5,t)*(1-ss(26.75,26.95,t)))*(1-ss(28.1,28.5,t)*.80)*(1-ss(29.7,30.3,t)*.95)*(1+.25*math.sin(t*7.5)*ss(16.4,17,t)*(1-ss(19.6,20,t))))*curT(lambda T:1-.70*ss(11.3,12.2,T)*(1-ss(23.9,24.4,T))); muf=np.maximum(cur(lambda t:ss(22.0,22.5,t)*(1-ss(26.75,26.95,t))),curT(lambda T:ss(11.3,12.2,T)*(1-ss(23.9,24.4,T))))
BEDW=(full*(1-muf)[:,None]+lo_*1.3*muf[:,None])*lev[:,None]*.085
rol=cur(lambda t:.55*math.sin((t-16.4)*4.4)*ss(16.4,17.,t)*(1-ss(19.6,20.,t))); BEDW[:,0]*=1-rol; BEDW[:,1]*=1+rol
mead=rmsn(ld('r8_00063.flac',.5,6.5)); BEDM=filt(loop(mead,N,1.),250)*cur(lambda t:ss(29.8,30.6,t))[:,None]*.030
# ---- the bad chute cracking like a sail, whenever we can see it
sail=ld(S1.replace('115_r','112_r')+'7_00077.ogg'); shirt=[ld('r8_00057.flac',0,.95,fo=.15),ld('r8_00057.flac',1.32,1.95,fo=.15),ld('r8_00058.flac',0,.6,fo=.1),ld('r8_00058.flac',.75,1.2,fo=.1)]; flp=ld('r7_00074.flac')
t=0.; TC=Ti(14.7)
while t<TC:
    if 11.7<t<24.2: t+=.1; continue
    near=1. if t<6.9 or 9.4<t<11.4 else .35
    fT(filt(sail,160),t,-11+20*math.log10(near)+rng.uniform(-3,2),rng.uniform(-.35,.35),rng.uniform(1.15,1.75)); fT(shirt[int(rng.integers(4))],t+.09,-15+20*math.log10(near),rng.uniform(-.4,.4),rng.uniform(.9,1.3)); t+=rng.uniform(.17,.33)
dep=ld(S1+'6_00060.ogg',2.45,4.6,fi=.03,fo=.9); thud=ld('20261114-201109_r1_00005.ogg',0,1.6,fo=.8); strap=ld('20261114-201109_r1_00089.ogg'); glove=ld('20261114-201109_r1_00090.ogg'); rope=ld('20261114-201106_r5_00148.ogg',.25,1.0); gear=ld('20261114-201106_r3_00012.ogg'); rip=ld('20261114-201115_r2_00127.ogg',.0,.17); rip2=ld('20261114-201106_r6_00070.ogg')
fx(strap,.0,-4); fx(rope,.12,-7); fx(flp,.35,-8); fx(gear,.42,-9)
fx(dep,1.10,-3); fx(sail,1.18,-1); fx(filt(thud,None,500),1.20,-5); fx(gear,1.27,-10); fx(rope,1.5,-10,.2,.8)
# ---- the picture moves
wh=[ld('20261114-201109_r1_00054.ogg',.1,1.6,fi=.15,fo=.5),ld('r6_00046.flac',fi=.1,fo=.3),ld(S1+'6_00050.ogg',.6,2.4,fi=.2,fo=.6)]
for i,(q,d,g) in enumerate(((2.35,1.,-9),(6.85,.9,-9),(8.95,.8,-13),(13.95,.4,-14),(19.5,1.1,-9),(22.0,.5,-13),(24.88,.4,-13),(26.72,.6,-9),(29.18,.6,-3),(31.3,1.3,-15))): x=wh[i%3]; fx(x,q,g,.3*(-1)**i,len(x)/SR/(d+.35))
# ---- inside the box: the dive in, the lid clicks off, bits of air tick on the sensor (more and more), numbers roll, the alarm, a zip down the wire, the lid snaps back, whoosh out
bp=ld('20261114-201106_r1_00033.ogg',0,.055,fo=.02); bp2=ld('r8_00036.flac'); vel_=ld('r8_00045.flac'); zipr=ld('r7_00065.flac',1.25,1.95,fi=.02,fo=.1); wire_=ld('r7_00063.flac',2.0,2.5,fo=.2); kn_=ld('20261114-201106_r3_00083.ogg'); cork_=ld('20261114-201106_r1_00068.ogg')
fT(wh[0],10.95,-6,0,1.35); fT(wh[2],11.9,-10,0,1.6); fT(kn_,13.02,-5,0,1.3); fT(glove,13.10,-9,0,1.3); fT(wh[1],13.12,-12,0,1.5); fT(kn_,13.98,-12,0,1.7); fT(bp2,13.40,-14)
from para3d_dens import dens
q=14.35
while q<20.4: fT(bp,q,-15+5*dens(q)-6*ss(19.9,20.4,q)+rng.uniform(-3,1),rng.uniform(-.5,.5),rng.uniform(1.5,2.6)); q+=rng.uniform(.6,1.4)*lerp(.26,.045,dens(q))
for q in np.arange(14.6,16.9,.1): fT(bp,q,-17,.0,.8)
fT(bp2,17.85,-7,0,1.0); fT(bp2,18.95,-6,0,1.2)
for n_ in range(int(20.75*30/14)+1,int(23.6*30/14)): q=n_*14/30; hi=q>22.3; fT(bp2,q,-4+hi,0,.95 if hi else .75); fT(bp2,q+.09,-6+hi,0,.95 if hi else .75)          # one alarm beep each time the screen lights up
fT(zipr,23.10,-6,.2,1.3); fT(wire_,23.55,-7,.3,1.2); fT(kn_,23.92,-4,0,1.1); fT(cork_,23.93,-10,0,1.2); fT(wh[0],24.0,-3,0,1.3)
# ---- the spare that would wrap: one swirl of cloth a turn
for i,q in enumerate((9.2,9.55,9.88,10.2,10.52)): fx(filt(strap,200),q,-8,.5*(-1)**i,.55+.05*i); fx(flp,q+.05,-13,.5*(-1)**i,.8)
fx(filt(sail,None,2500),10.72,-7,0,.8)
# ---- red handle: reach, grab, two tugs, rip; the rings let go one after another
fx(glove,12.35,-11,-.2); fx(shirt[2],12.45,-12,-.2); fx(gear,13.02,-6,-.2); fx(filt(thud,None,700),13.03,-11); fx(flp,13.28,-12,-.2,1.2)
vel=ld('r8_00045.flac'); fx(vel,13.84,-1,-.1); fx(rip2,13.86,-3,-.1,1.1); fx(vel,13.93,-4,-.1,1.25); fx(strap,13.98,-6,-.3)
car=ld('r6_00024.flac',3.28,3.75,fo=.12)
for i,q in enumerate((14.66,14.72,14.77)): fx(car,q,-3-i,(-.3,.3,0)[i],1.25+.2*i)
fx(rope,14.72,-2,0,1.5); fx(sail,14.76,-4,0,1.5); fx(wh[1],14.74,-3); fx(filt(thud,None,400),14.76,-7)
# ---- tumbling: the air swings round him, his hand slaps at the wrong places
for i,q in enumerate((16.75,17.45,18.15,18.85)): fx(wh[(i+1)%3],q,-9,.7*(-1)**i,1.6)
for q in(17.02,18.10,19.08): fx(glove,q-.05,-3,.25,.9); fx(filt(thud,None,900),q-.01,-9,.25,1.3); fx(shirt[3],q+.04,-9,.25)
fx(wh[0],15.75,-8,0,1.3)
# ---- the box: a tick for every step down, faster near the line, then it decides
bp=ld('20261114-201106_r1_00033.ogg',0,.055,fo=.02); bp2=ld('r8_00036.flac'); fx(bp2,20.95,-14)
q=22.45; fx(bp2,22.5,-10)
while q<24.72: fx(bp,q,-15+4*ss(22.4,24.7,q),.0,.9); q+=lerp(.30,.115,ss(22.4,24.7,q))
fx(bp2,24.80,-8,0,1.15); fx(bp2,25.02,-7,0,1.3)
# ---- the charge, the slug sliding, the cut, the pin springing off
pis=ld('20261114-201106_r3_00024.ogg'); cork=ld('20261114-201106_r1_00068.ogg'); swd=ld('r6_00040.flac',0,.55,fi=.02,fo=.25); kn=ld('20261114-201106_r3_00083.ogg'); wire=ld('r7_00063.flac',2.0,2.5,fo=.2)
fx(pis,25.27,0,0,.8); fx(cork,25.27,-3,0,.7); fx(filt(thud,None,500),25.28,-4,0,1.2); fx(swd,25.34,-9,.2,.85); fx(filt(swd,1500),25.85,-13,-.1,1.1)
fx(kn,26.08,-2,0,.9); fx(rip,26.13,-1); fx(filt(rip2,400),26.13,-6,0,1.5); fx(wire,26.18,-8); fx(rope,26.45,-8,0,1.4)
tape=ld('r7_00065.flac',1.25,1.95,fi=.02,fo=.1)
fx(wire,26.78,-5,0,.8); fx(sail,26.80,-3,0,1.3); fx(strap,26.82,-3); fx(wh[1],26.85,-5); fx(tape,27.05,-9,0,.85); fx(rope,27.3,-8,0,1.2); fx(flp,27.55,-9,.1)
# ---- it slams open
fx(dep,27.98,1); fx(sail,28.06,1); fx(sail,28.16,0,.2,.8); fx(thud,28.10,-1); fx(filt(thud,None,300),28.14,0); fx(gear,28.2,-8); fx(rope,28.3,-10,0,.8)
for i in range(7): fx(filt(sail,250),28.55+i*.21+rng.uniform(0,.06),-15,rng.uniform(-.5,.5),rng.uniform(1.3,1.8))
# ---- down: two boots in grass, gear settling, nylon folding up beside him
st=[ld('20261114-201109_r3_00040.ogg'),ld('20261114-201112_r13_00077.ogg'),ld('20261114-201109_r3_00041.ogg')]
fx(st[0],30.31,0,-.1); fx(st[1],30.35,-1,.1); fx(filt(thud,None,500),30.34,-6); fx(gear,30.40,-9); fx(st[2],30.72,-9,.1)
for i,q in enumerate((30.75,31.05,31.4,31.75,32.1)): fx(shirt[i%4],q,-12-i,-.5,.75); fx(filt(sail,None,1800),q+.1,-15-1.5*i,-.5,.7)
fx(bp2,33.50,-6,.15,1.15); fx(bp2,33.68,-8,.15,1.5)
fxb=FX.y[:N].astype(float); beds=BEDW+BEDM
# ---- a low pulse while he falls; it lets go when the spare opens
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
while t<Ti(27.6):
    u=SC(t); root=prog[int(i//16)%8]; lv=.8 if u<14.7 else 1.; q_=22.3<u<26.7; inb=11.6<t<24.2
    if not q_: note(root+(12 if i%8 in(3,6) else 0),t,.20,(.09 if inb else .16)*lv,600 if not inb else 400)
    if i%4==0 and not(inb and i%8): kick(t,(.18 if inb else .34)*lv)
    if i%2==1 and not q_: tick(t,.03 if inb else .05)
    if i%16==0: [note(root+24+k,t,2.4,.035,900) for k in(0,3,7)]
    i+=1; t+=sp
kick(Ti(28.10),.6); [note(m,Ti(28.12)+j*.04,3.6,.20,1100,.003) for j,m in enumerate((50,57,62,66,69))]; [note(m,Ti(30.36)+j*.03,3.,.16,1100,.003) for j,m in enumerate((55,62,67,71))]; [note(m,Ti(33.2)+j*.03,1.6,.16,1100,.003) for j,m in enumerate((50,57,62,66))]
MUS=MU[:N]*np.clip((TOT-T)/.35,0,1)[:,None]
vo,s0=sf.read('/root/vt/para/vo/narration.wav',always_2d=True); vo=resample_poly(vo.mean(1),SR,s0) if s0!=SR else vo.mean(1); vo=np.pad(vo,(0,max(0,N-len(vo))))[:N]
def env(x,w): k=int(w*SR); return np.sqrt(np.convolve(x**2,np.ones(k)/k,'same')+1e-12)
ve=env(vo,.20); vr=np.sqrt((vo[ve>ve.max()*.25]**2).mean()); vo=vo/vr*db(-17.); talk=(env(vo,.12)>db(-41)).astype(float); k=int(.10*SR); talk=np.convolve(np.pad(talk,(k,k)),np.ones(k)/k,'same')[k:-k]; talk=np.maximum(talk,np.maximum(np.roll(talk,-int(.10*SR)),np.roll(talk,int(.10*SR))))
bed=beds+fxb*.17; bd=bed.mean(1); be=env(bd,.18); tgt=np.where(talk>.5,db(-17-float(os.environ.get('UNDER',15.2))),db(-17-6.5)); tgt=np.convolve(np.pad(tgt,(k,k),'edge'),np.ones(k)/k,'same')[k:-k]; g=np.minimum(2.2,tgt/be); g=np.convolve(np.pad(g,(k//2,k//2),'edge'),np.ones(k//2)/(k//2),'same')[k//2:-(k//2)]
gs=np.minimum(2.2,db(-17-6.5)/be); gs=np.convolve(np.pad(gs,(k//2,k//2),'edge'),np.ones(k//2)/(k//2),'same')[k//2:-(k//2)]; sf.write('/root/vt/para/stem.wav',(bed*gs[:,None]).astype(np.float32),SR)
m=MUS/np.sqrt((MUS**2).mean()); mg=np.where(talk>.5,db(-17-19.),db(-17-13.)); mg=np.convolve(np.pad(mg,(4*k,4*k),'edge'),np.ones(2*k)/(2*k),'same')[4*k:-4*k]
OUTB=Bus(TOT); y=vo[:,None]*np.ones(2)+bed*g[:,None]+m*mg[:,None]; n=int(.004*SR); y[-n:]=y[-n:]*np.linspace(1,0,n)[:,None]+y[0]*np.linspace(0,1,n)[:,None]
OUTB.y[:N]=y; out=OUTB.render(TOT,-14.,-1.3); sf.write(sys.argv[1],out,SR,subtype='PCM_16'); sf.write('/root/vt/para/bed.wav',(bed*g[:,None]+m*mg[:,None]).astype(np.float32),SR); print('ok',len(out)/SR)

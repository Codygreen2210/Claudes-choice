# the loop's sound.  Everything is timed by chor.py (the same file that moves the picture) and written onto a ring of tape exactly 10 s round, so every tail runs on over the join.
# The machine plays its own tune: each block that locks strikes one note.   python3 sound.py OUT.wav
import sys,os,numpy as np,soundfile as sf,math
from scipy.signal import butter,sosfilt,resample_poly
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../senses')); from sfxlib import Lib,SR
import chor as C
N=int(10*SR); L=Lib(); BY={}
for e in L.items: BY.setdefault(e['file'],e)
rng=np.random.default_rng(2); db=lambda d:10**(d/20)
def ld(f,a=0,b=None,fi=.002,fo=.03,rate=1.,lo=None,hi=None):
    x=L.load(BY[f]).astype(float); x=x[int(a*SR):int(b*SR) if b else None].copy()
    if rate!=1.: i=np.arange(0,len(x)-1,rate); k=i.astype(int); q=(i-k)[:,None]; x=x[k]*(1-q)+x[k+1]*q
    if lo: x=sosfilt(butter(2,lo,'hp',fs=SR,output='sos'),x,axis=0)
    if hi: x=sosfilt(butter(2,hi,'lp',fs=SR,output='sos'),x,axis=0)
    n=max(1,int(fi*SR)); x[:n]*=np.linspace(0,1,n)[:,None]; n=min(len(x),max(1,int(fo*SR))); x[-n:]*=np.linspace(1,0,n)[:,None]; return x/np.abs(x).max()
class Ring:
    def __init__(s): s.y=np.zeros((N,2))
    def put(s,x,t,d=0.,pan=0.):
        if x.ndim==1: x=np.c_[x,x]
        a=(pan+1)*math.pi/4; g=np.array([math.cos(a),math.sin(a)])*math.sqrt(2)*db(d); i=(int(round(t*SR))+np.arange(len(x)))%N; np.add.at(s.y,i,x*g)
FXR,TUNE,PAD,LOW=Ring(),Ring(),Ring(),Ring()
def room(x,sec,hi,seed,pre=.012):                      # a hall on the same ring: circular convolution, so the last echo is still there at the start
    r=np.random.default_rng(seed); n=int(sec*2.2*SR); t=np.arange(n)/SR; h=r.standard_normal((n,2))*np.exp(-t*6.9/sec)[:,None]*np.minimum(1,t/.004)[:,None]; h=sosfilt(butter(1,hi,'lp',fs=SR,output='sos'),h,axis=0); h=sosfilt(butter(1,180,'hp',fs=SR,output='sos'),h,axis=0); H=np.zeros((N,2)); k=int(pre*SR); H[k:k+n]=h/np.sqrt((h**2).sum(0)); return np.fft.irfft(np.fft.rfft(x,axis=0)*np.fft.rfft(H,axis=0),N,axis=0)
# ---- where a block is on screen, for left and right
cr=np.cross([0,0,1],C.CDIR); cr/=np.linalg.norm(cr)
def pan(i,tau): x,_=C.block(i,tau); return float(np.clip((C.Rz(C.SPIN*tau)@x*C.scale(tau))@cr/3.2,-.75,.75))
# ---- notes: four chords of 2.5 s that lead round into each other (Dm9, Bbmaj7, Fmaj9, C6/9)
CH=[(38,[62,65,69,72,76,77]),(34,[62,65,69,70,74,77]),(41,[60,64,67,69,72,76]),(36,[62,64,67,69,72,74])]
f_=lambda m:440*2**((m-69)/12)
def box(m,d=1.7,br=1.):                                 # a tuned steel comb tooth: clear, a little glassy
    n=int(d*2.0*SR); t=np.arange(n)/SR; f=f_(m); y=sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t*k/d) for r,a,k in((1,1.,2.6),(2.0,.34*br,4.2),(3.01,.13*br,7.),(5.42,.09*br,13.),(8.93,.035*br,24.))); return y*np.minimum(1,t/.0015)*np.clip((n/SR-t)/.05,0,1)
def pad(m,t0,d,g):
    n=int((d+1.6)*SR); t=np.arange(n)/SR; e=np.clip(t/1.0,0,1)**1.4*np.clip((d+1.6-t)/1.6,0,1)**1.4; f=f_(m)
    for c,dt in((0,.9972),(1,1.0029)):
        y=sum(np.sin(2*np.pi*f*dt*h*t+h*1.3+c)/h**1.9 for h in range(1,7)); z=np.zeros((n,2)); z[:,c]=y*e; PAD.put(z,t0,20*math.log10(g))
for k,(b,ns) in enumerate(CH):
    for m in ns[:4]: pad(m-12 if m>69 else m,k*2.5-.35,2.5,.05)
    pad(b+12,k*2.5-.25,2.5,.085)
    for q in range(4):                                  # a soft heartbeat on every beat
        n=int(.5*SR); t=np.arange(n)/SR; y=np.sin(2*np.pi*(f_(b)*t+ (18/22)*(1-np.exp(-t*22))))*np.exp(-t*(7. if q else 5.))*np.minimum(1,t/.004); LOW.put(y+.25*np.sin(2*np.pi*2*f_(b)*t)*np.exp(-t*8)*np.minimum(1,t/.004),k*2.5+q*.625,-11 if q else -8)
# ---- the watch in it all: a tick on every eighth, tick and tock
tk=[ld('20261114-201112_r7_00003.ogg',a,a+.10,lo=900) for a in(.195,.395,.595,.795)]
for k in range(32): FXR.put(tk[k%2],k*.3125,-21 if k%2 else -18,.12*(-1)**k)
# ---- every lock
thunk=ld('r7_00064.flac',.012,.18); cog=ld('20261114-201112_r3_00003.ogg',.012,.12); hit=ld('20261114-201109_r1_00108.ogg',.150,.47,fo=.12); ring=ld('20261114-201109_r3_00013.ogg',0,.6,fo=.2); lev=ld('20261114-201115_r1_00026.ogg',.125,.33); tinyx=ld('20261114-201115_r1_00119.ogg',0,.22); mv=ld('20261114-201109_r2_00126.ogg',0,.15); rat=[ld('20261114-201112_r6_00099.ogg',a,a+.045,lo=700) for a in(6.80,6.95,7.12,7.30)]
def low(f0,f1,d,k): n=int(d*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*(f1*t+(f0-f1)/k*(1-np.exp(-t*k))))*np.exp(-t*5/d)*np.minimum(1,t/.002)
def warp(x,r): i=np.arange(0,len(x)-1,r); k=i.astype(int); q=(i-k)[:,None]; return x[k]*(1-q)+x[k+1]*q
def swish(d,f0,f1,seed):
    n=int(d*SR); r=np.random.default_rng(seed); y=r.standard_normal((n,2)); t=np.arange(n)/n; out=np.zeros((n,2)); z=np.zeros((2,2)); lp=np.zeros(2); bp=np.zeros(2)
    f=f0*(f1/f0)**t; g=2*np.sin(np.pi*np.minimum(f,9000)/SR)
    for i in range(n): lp=lp+g[i]*bp; hp=y[i]-lp-.55*bp; bp=bp+g[i]*hp; out[i]=bp
    out*=(np.sin(np.pi*t**1.6)**1.5)[:,None]; return out/np.abs(out).max()
SW=[swish(.34,500,2600,s) for s in range(4)]; last=None
for n,i in enumerate(C.ORD):
    d=C.DT[i]; t=10+d; s=C.scale(d); p=pan(i,d); r=1.22-.16*s+rng.uniform(-.03,.03); fin=n==25; kind=sum(abs(v) for v in C.CELLS[i]); g=-1.+rng.uniform(-1,1)
    FXR.put(SW[n%4],t-.27,-20+3*fin,p*1.2)
    FXR.put(warp(thunk,r),t,-7+g,p); FXR.put(warp([cog,lev,hit][n%3],r*1.02),t,-13+g,p); FXR.put(low(120,50+8*(2.5-s),.26,38),t,-9+g,p*.4); FXR.put(warp(ring,1.35+.1*(n%3)),t+.002,-25,p)
    for q in range(5): FXR.put(rat[q%4],t+.05+.045*q,-24+q,p)                                     # the dials turn home
    FXR.put(tinyx,t+.285,-21,p)
    k=int((t%10)//2.5); ns=CH[k][1]; pool=[m+12 for m in ns]+ns[3:]; pool=[m for m in pool if m!=last]; want=81-7*math.cos(n/25*2*math.pi)+4*((n*5)%3-1); m=min(pool,key=lambda v:abs(v-want)); last=m; TUNE.put(box(m),t,-10+(3 if fin else 0),p*.8)
    if kind==1 or fin: TUNE.put(box(m-12,2.2,.6),t,-15,p*.5)
t=10+C.DOCK[-1]                                         # the last block closes the cube: one deep, full sound, then the light runs round
FXR.put(ld('20261114-201109_r1_00045.ogg',0,2.1,fo=1.2,hi=3500),t,-10); FXR.put(ld('r10_00016.flac',.02,2.6,fo=1.6),t,-9); FXR.put(low(95,38,.9,16),t,-4)
for j,m in enumerate((74,77,81,86,89,93)): TUNE.put(box(m,1.4),t+.10+.055*j,-19-j*.6,-.5+.2*j)
# ---- the twists: detents running by, faster in the middle, and a firm stop
stp=ld('20261114-201115_r7_00005.ogg',.60,.82,lo=90); cl=ld('20261114-201112_r3_00001.ogg',.315,.44)
for j,(ax,side,q,a,b) in enumerate(C.TW):
    base=0. if a<0 and b<0 else 0.; pn=(-.25,.3,-.3,.2)[j]
    ta=np.linspace(a,b,400); u=np.array([C.turn((x-a)/(b-a)) for x in ta]); K=11
    for k in range(K): x=float(np.interp((k+.5)/K,np.maximum.accumulate(u),ta)); FXR.put(warp(rat[k%4],.85+.03*k),x%10,-15+3*math.sin(math.pi*(k+.5)/K),pn)
    FXR.put(swish(b-a,260,900,20+j)*1.,a%10,-19,pn); FXR.put(warp(thunk,.80),b%10,-4,pn); FXR.put(warp(hit,.85),b%10,-14,pn); FXR.put(cl,b%10,-17,pn); FXR.put(low(110,46,.32,30),b%10,-6,pn*.4); FXR.put(stp,b%10+.03,-19,pn)
    k=int((b%10)//2.5); ns=CH[k][1]
    for z,m in enumerate((ns[0],ns[2],ns[4]+12)): TUNE.put(box(m,2.,.7),b%10+.012*z,-15,pn+.2*(z-1))
# ---- big blocks coming past
for i in range(26):
    p=C.P[str(i)]; tl=C.DT[i]-C.HOVER-C.SNAP-p['T']*.55; w=SW[i%4]; FXR.put(warp(w,.42)*1.,(10+tl)%10,-27+3*(C.scale(C.DT[i])>1.9),pan(i,tl))
# ---- together
def shape(x,g): X=np.fft.rfft(x,axis=0); f=np.fft.rfftfreq(N,1/SR); return np.fft.irfft(X*g(np.maximum(f,1.))[:,None],N,axis=0)
dip=lambda x:shape(x,lambda f:db(-5.*np.exp(-(np.log2(f/480)/1.0)**2)+4.*(1/(1+(2600/f)**2))))                 # thin the crowded middle, open the top
tilt=lambda x:shape(x,lambda f:db(-3.*np.exp(-(np.log2(f/420)/.9)**2)+5.*(1/(1+(3000/f)**2))))
rms=lambda x:np.sqrt((x**2).mean()); mix=tilt(FXR.y)*1.55+room(FXR.y,1.1,6500,1)*.20+dip(TUNE.y)*.36+dip(room(TUNE.y,2.4,8000,2))*.20+dip(PAD.y)*.80+dip(room(PAD.y,3.,4000,3))*.25+LOW.y*1.25
def ringfilt(x,lo,hi):                                  # tidy the ends of the spectrum without leaving the ring
    X=np.fft.rfft(x,axis=0); f=np.fft.rfftfreq(N,1/SR); X*=(1/(1+(lo/np.maximum(f,1e-3))**4)*1/(1+(f/hi)**4))[:,None]; return np.fft.irfft(X,N,axis=0)
mix=ringfilt(mix,32,16500)
import pyloudnorm as pyln
def loud(x): return pyln.Meter(SR).integrated_loudness(np.vstack([x]*3))
def tp(x): z=np.vstack([x[-2000:],x,x[:2000]]); return 20*np.log10(np.abs(resample_poly(z,4,1,axis=0)).max())
y=mix*db(-14-loud(mix)); 
for _ in range(6):                                      # round the peaks off softly: no memory, so the join can't hear it
    c=db(-1.9); a=np.abs(y); k=.55*c; y=np.where(a>k,np.sign(y)*(k+(c-k)*np.tanh((a-k)/(c-k))),y); y*=db(min(1.5,-14-loud(y)))
if tp(y)>-1.2: y*=db(-1.2-tp(y))
print('loudness',round(loud(y),1),'peak',round(tp(y),2),'join step',np.abs(y[0]-y[-1]).max().round(4),'usual step',np.abs(np.diff(y,axis=0)).mean().round(4))
f=lambda x:20*np.log10(rms(x)+1e-9); print('parts dB: effects',round(f(FXR.y),1),'tune',round(f(TUNE.y*.62),1),'pad',round(f(PAD.y),1),'low',round(f(LOW.y*.62),1))
print('every quarter second:',' '.join(str(round(f(y[int(q*SR/4):int((q+1)*SR/4)]))) for q in range(40)))
sf.write(sys.argv[1],y,SR,subtype='PCM_24')

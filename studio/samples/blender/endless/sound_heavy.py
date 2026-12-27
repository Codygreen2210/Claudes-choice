# the loop's sound, third version (Cody: deeper strong clicks, heavier gear turns).  No music: only close recordings of real latches, bolts,
# ratchets and gears, each put on the exact moment chor.py moves something.  Written on a 10 s ring like sound.py, so the end runs into the start.   python3 sound_heavy.py OUT.wav
import sys,os,numpy as np,soundfile as sf,math
from scipy.signal import butter,sosfilt,resample_poly
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../senses')); from sfxlib import Lib,SR
import chor as C
N=int(10*SR); L=Lib(); BY={}
for e in L.items: BY.setdefault(e['file'],e)
rng=np.random.default_rng(8); db=lambda d:10**(d/20); PRE=int(.0015*SR); _c={}
def raw(f):
    if f not in _c: _c[f]=L.load(BY[f]).astype(float)
    return _c[f]
def flt(x,lo=None,hi=None):
    if lo: x=sosfilt(butter(2,lo,'hp',fs=SR,output='sos'),x,axis=0)
    if hi: x=sosfilt(butter(2,hi,'lp',fs=SR,output='sos'),x,axis=0)
    return x
def click(f,at,d=.12,w=.035,lo=60,hi=None):             # one click cut on its real attack: the hit lands PRE samples in, always
    x=flt(raw(f),lo,hi); m=np.abs(x).max(1); a=max(0,int((at-w)*SR)); z=m[a:int((at+w)*SR)]; p=a+int(np.argmax(z)); th=.22*m[p]; k=p
    while k>a and m[max(0,k-int(.004*SR)):k].max(initial=0)>th: k-=1
    y=x[max(0,k-PRE):k-PRE+int(d*SR)] if k>=PRE else np.vstack([np.zeros((PRE-k,2)),x[:int(d*SR)]]); y=y.copy(); y[:PRE]*=np.linspace(0,1,PRE)[:len(y),None]; n=int(len(y)*.45); y[-n:]*=(np.linspace(1,0,n)**1.5)[:,None]; return y/np.abs(y).max()
def part(f,a,b,fi=.004,fo=.02,lo=60,hi=None): y=flt(raw(f),lo,hi)[int(a*SR):int(b*SR)].copy(); n=int(fi*SR); y[:n]*=np.linspace(0,1,n)[:,None]; n=int(fo*SR); y[-n:]*=np.linspace(1,0,n)[:,None]; return y/np.abs(y).max()
def warp(x,r): r=float(r); i=np.arange(0,len(x)-1,r); k=i.astype(int); q=(i-k)[:,None]; return x[k]*(1-q)+x[k+1]*q
Y=np.zeros((N,2)); LOG=[]
def put(x,t,d=0.,pan=0.,hit=True):                       # hit: the attack itself falls on t
    x=np.c_[x,x] if x.ndim==1 else x; a=(pan+1)*math.pi/4; g=np.array([math.cos(a),math.sin(a)])*math.sqrt(2)*db(d); m=x.mean(1,keepdims=True); x=m*.6+x*.4; i=(int(round(t*SR))-(PRE if hit else 0)+np.arange(len(x)))%N; np.add.at(Y,i,x*g)
cr=np.cross([0,0,1],C.CDIR); cr/=np.linalg.norm(cr)
def pan(i,tau): x,_=C.block(i,tau); return float(np.clip((C.Rz(C.SPIN*tau)@x*C.scale(tau))@cr/3.4,-.7,.7))
def thump(f0,f1,d,k): n=int(d*SR); t=np.arange(n)/SR; return np.tanh(2.2*np.sin(2*np.pi*(f1*t+(f0-f1)/k*(1-np.exp(-t*k))))*np.exp(-t*5/d))/.97*np.minimum(1,t/.0012)
# ---------------------------------------------------------------- the drawer of parts
SVD,DE,HC,SO,TS='20261114-201115_r1_00152.ogg','20261114-201115_r4_00005.ogg','20261114-201115_r4_00012.ogg','20261114-201109_r2_00173.ogg','20261114-201115_r1_00120.ogg'
SNAP=[click(SVD,.68,.13),click('20261114-201106_r3_00096.ogg',.18,.14),click(DE,1.10,.14,.06),click('r6_00013.flac',.12,.12),click(SVD,3.86,.13,.05),click('20261114-201115_r9_00007.ogg',.13,.13),click(DE,4.76,.14,.07),click('20261114-201112_r3_00022.ogg',.89,.15),click(SVD,7.05,.13,.05),click('20261114-201112_r6_00069.ogg',.26,.12),click(DE,2.58,.13,.06),click('20261114-201109_r1_00081.ogg',.46,.11)]
CLACK=[click(HC,t,.09,.06,150) for t in(.33,1.98,3.10,4.22,5.65,7.02)]+[click('20261114-201106_r6_00090.ogg',.03,.10),click('20261114-201106_r3_00096.ogg',.08,.07,.03)]
BODY=[part('20261114-201109_r6_00036.ogg',.130,.42,.001,.12),part('20261114-201115_r1_00109.ogg',.085,.42,.001,.14),part('r7_00062.flac',.055,.24,.001,.06),part('20261114-201115_r1_00099.ogg',.070,.26,.001,.06),part('20261114-201115_r1_00027.ogg',.075,.42,.001,.14)]
IRON=click('20261114-201112_r3_00003.ogg',.025,.11); THUNK=click('r7_00064.flac',.03,.16)
SLIDE=[part('20261114-201109_r5_00101.ogg',.38,.60,.01,.02,200),part('20261114-201112_r7_00163.ogg',.40,.64,.02,.02,200),part('20261114-201115_r1_00152.ogg',3.0,3.3,.01,.03,200),part('r7_00065.flac',1.40,1.66,.02,.03,250),part('20261114-201109_r5_00101.ogg',.63,.90,.01,.03,200)]
RAT=[click(SO,t,.055,.05,300) for t in(1.78,1.96,2.25,2.46,2.64,2.76,2.90,3.08,3.22,3.38,3.56,3.74)]
FINE=[click(TS,t,.045,.04,400) for t in(.82,.90,.98,1.08,1.18,1.32,1.52,1.72)]
KNOB=[click('20261114-201106_r6_00031.ogg',t,.07,.03,200) for t in(.02,.21,.475)]; CARA=[click('r6_00023.flac',t,.07,.04,250) for t in(.10,.31,1.72,1.86,2.04,2.17,2.36,2.48,2.71)]; TOG=[click('r8_00028.flac',.02,.09),click('r7_00073.flac',.03,.07),click('20261114-201112_r13_00019.ogg',.035,.08)]
COG=flt(raw('20261114-201112_r3_00000.ogg'),120)[int(1.0*SR):int(7.6*SR)]; COG=COG/np.sqrt((COG**2).mean())
SEQ=[click('20261114-201115_r1_00118.ogg',t,.05,.03,500) for t in(.33,.42,.56,.66,.76,.90)]
def DOWN(A,v):
    o=[]
    for x in A: y=warp(x,v); e=flt(x,1800)*.34; y[:len(e)]+=e[:len(y)]; o.append(y/np.abs(y).max())
    return o
#                 # Cody: deeper, stronger
SNAP=DOWN(SNAP,.66); CLACK=DOWN(CLACK,.64); BODY=DOWN(BODY,.70); RAT=DOWN(RAT,.52); FINE=DOWN(FINE,.50); KNOB=DOWN(KNOB,.60); CARA=DOWN(CARA,.55); TOG=DOWN(TOG,.62); SEQ=DOWN(SEQ,.48)
def tooth(v,seed=0): y=np.zeros((int(.24*SR),2)); a=warp(IRON,v); b=warp(THUNK,v*1.15); y[:min(len(a),len(y))]+=a[:len(y)]; y[:min(len(b),len(y))]+=.9*b[:len(y)]; h=thump(230*v/.45,105*v/.45,.12,40); y[PRE:PRE+len(h)]+=.30*h[:,None]; y[-600:]*=np.linspace(1,0,600)[:,None]; return y/np.abs(y).max()
TOOTH=[tooth(v) for v in(.44,.40,.47,.42,.38)]
def grind(n,rate,seed):                                 # big cast iron wheels running: the real recording slowed right down, its low half driven so a phone can still say it
    ph=np.cumsum(rate)+seed*SR*1.3; k=ph.astype(int)%(len(COG)-2); x=COG[k]; lo=flt(x,70,420); lo=np.tanh(lo*1.6); return (.62*flt(x,300,2600)+1.15*lo)
pick=lambda A,k:A[k%len(A)]
# ---------------------------------------------------------------- the wheels: they never stop, so neither does the ticking
for k in range(64): put(warp(pick(SEQ,k*5),1.06 if k%2 else .97),k*C.SIX,-19+rng.uniform(-1,1),.35*math.sin(k*.8))
for k in range(32): put(warp(pick(TOOTH,k),1.12 if k%2 else .98),k*2*C.SIX,(-15.5 if k%2 else -12.5),.18*(-1)**k)
# ---------------------------------------------------------------- every block: ratchet in, a click as it lines up, the slide, KA-CHUNK, then its dials wind home and snap
for n,i in enumerate(C.ORD):
    d=C.DT[i]; t=10+d; s=C.scale(d); lk=t-C.HOVER-C.SNAP; fin=n==25; big=s/2.4; r=1.18-.20*big; g=rng.uniform(-.8,.8)+(1.2 if (C._pat[n]%4==0) else -.4)
    p0,p=pan(i,lk-10),pan(i,d)
    for q in range(7): put(warp(pick(FINE,q+n),1+.02*q),lk-.50+.40*(q/6)**.8,-23+.8*q,p0)
    put(pick(KNOB,n),lk+.01,-13,p0); put(pick(TOG,n),lk+.13,-19,p0)
    sl=pick(SLIDE,n); sl=warp(sl,len(sl)/SR/(C.SNAP-.012)); sl=sl*(np.linspace(.25,1,len(sl))**1.3)[:,None]; put(sl,t-C.SNAP,-13+2*fin,(p+p0)/2,False)
    put(warp(pick(SNAP,n*5),r*rng.uniform(.97,1.03)),t,-1.5+g,p); put(warp(pick(BODY,n*3),r*.95),t+.001,-5.5+g,p*.7,False); put(pick(TOOTH,n),t,-4+g,p*.6); put(warp(THUNK,r*.60),t,-4.5+g,p*.6); put(thump(210,84-10*big,.17,34),t,-12.5+g+1.5*big,p*.3,False)
    put(warp(pick(CLACK,n*3+1),r),t+.066+.004*(n%3),-5.5+g,p*1.1)                                                      # the second half of the latch
    m=6
    for q in range(m): put(warp(pick(RAT,q+n*2),1.0+.015*q),t+.085+.185*(q/(m-1))**1.15,-14+.6*q+g*.4,p)               # the dials turn
    dn=int(.23*SR); put(grind(dn,np.full(dn,.42),n)*np.sin(np.pi*np.arange(dn)/dn)[:,None]**.7,t+.08,-27,p,False)
    put(warp(pick(TOG+KNOB,n),1.05),t+.300,-10+g*.5,p); put(pick(CARA,n*2),t+.306,-14,p)
t=10+C.DOCK[-1]                                          # the last block: everything the machine has, then latches running round the cube with the light
put(warp(SNAP[0],.86),t,2.); put(warp(part('20261114-201115_r1_00027.ogg',.075,.95,.001,.4),.88),t,-6,0,False); put(warp(part('20261114-201115_r1_00109.ogg',.085,.60,.001,.25),.80),t,-9.5,0,False); put(thump(190,62,.42,22),t,-6.5,0,False); put(TOOTH[4],t,-1); put(warp(click(DE,4.76,.2,.07),.8),t+.075,-2)
put(part('20261114-201109_r1_00045.ogg',0,1.1,.001,.7,90,2600),t,-19,0,False)
for q in range(14): put(warp(pick(CARA+KNOB,q*3),1.0+.018*q),t+.16+.036*q,-12-.35*q,.7*math.cos(q*.9))
# ---------------------------------------------------------------- the twists: cast iron running, one click for every tooth, a hard stop and the catch dropping in
for j,(ax,side,q_,a,b) in enumerate(C.TW):
    pn=(-.2,.3,-.3,.2)[j]; ta=np.linspace(a,b,600); u=np.maximum.accumulate([C.turn((x-a)/(b-a)) for x in ta]); K=10
    n=int((b-a)*SR); sp=np.interp(np.arange(n)/n,np.linspace(0,1,599),np.diff(u)); sp=np.clip(sp/sp.max(),0,1); put(grind(n,.20+.42*sp,j*1.4)*(sp**.55*np.minimum(1,np.arange(n)/400)*np.minimum(1,(n-np.arange(n))/900))[:,None],a%10,-13.5,pn*.6,False)
    put(warp(TOG[0],.9),a%10,-9,pn); put(warp(CLACK[j],.95),a%10+.012,-12,pn)
    for k in range(K): x=float(np.interp((k+.5)/K,u,ta)); e=math.sin(math.pi*(k+.5)/K); put(warp(pick(RAT+CARA,k*3+j),.80+.10*e),x%10,-15+3*e,pn+.15*math.cos(k)); put(warp(pick(TOOTH,k+j),.95+.14*e),x%10,-6+3*e,pn*.7)
    e=b%10; put(warp(pick(SNAP,j*4+2),.86),e,.5,pn); put(warp(pick(BODY,j+1),.85),e,-4.5,pn*.5,False); put(warp(pick(TOOTH,j),.85),e,-1.5,pn*.4); put(warp(THUNK,.8),e,-7,pn*.5); put(thump(200,70,.24,28),e,-9.5,0,False); put(warp(pick(CLACK,j*2+1),.92),e+.076,-4,pn)
    for q in range(3): put(pick(FINE,q+j),e+.115+.04*q,-19-q,pn)
# ---------------------------------------------------------------- the spring winds back up in the two short rests, so the hands never leave the machine
for a,b,n,p in((1.03,1.50,11,.25),(7.10,7.46,9,-.2),(9.45,9.72,7,-.25),(8.12,8.20,2,.2)):
    for q in range(n): put(warp(pick(RAT if q%2 else CARA,q*2),.92+.03*q),a+(b-a)*(q/max(1,n-1))**.85,-13+.5*q,p)
    dn=int((b-a+.06)*SR); put(grind(dn,.22+.25*np.linspace(0,1,dn),a)*np.sin(np.pi*np.arange(dn)/dn)[:,None]**.6,a,-23,p,False)
# ---------------------------------------------------------------- a small hard room, just enough to sit it all in one place
def ringfft(x,g): X=np.fft.rfft(x,axis=0); f=np.fft.rfftfreq(N,1/SR); return np.fft.irfft(X*g(np.maximum(f,1.))[:,None],N,axis=0)
def room(x,sec,hi,seed): r=np.random.default_rng(seed); n=int(sec*2*SR); t=np.arange(n)/SR; h=r.standard_normal((n,2))*np.exp(-t*6.9/sec)[:,None]*np.minimum(1,t/.002)[:,None]; h=flt(h,300,hi); H=np.zeros((N,2)); k=int(.007*SR); H[k:k+n]=h/np.sqrt((h**2).sum(0)); return np.fft.irfft(np.fft.rfft(x,axis=0)*np.fft.rfft(H,axis=0),N,axis=0)
mix=Y+room(Y,.38,7000,3)*.13
mix=ringfft(mix,lambda f:1/(1+(34/f)**4)/(1+(f/17500)**6)*db(-1./(1+(5200/f)**3)+.8*np.exp(-(np.log2(f/2400)/.8)**2)+3.5*np.exp(-(np.log2(f/480)/.8)**2)+0.*f-2*np.exp(-(np.log2(f/75)/.6)**2)))
import pyloudnorm as pyln
loud=lambda x:pyln.Meter(SR).integrated_loudness(np.vstack([x]*3))
tp=lambda x:20*np.log10(np.abs(resample_poly(np.vstack([x[-2000:],x,x[:2000]]),4,1,axis=0)).max())
from scipy.ndimage import minimum_filter1d,uniform_filter1d
T=float(os.environ.get('LUFS',-15.)); y=mix*db(T-loud(mix)); print('peaks before',round(tp(y),1))
def limit(x,top):                                       # looks 2 ms ahead and turns the level down for a moment instead of flattening the hit; works round the ring
    g=np.minimum(1,top/np.maximum(np.abs(x).max(1),1e-9)); w=int(.004*SR)|1; g=minimum_filter1d(g,w,mode='wrap'); g=uniform_filter1d(uniform_filter1d(g,w,mode='wrap'),w//2|1,mode='wrap'); return x*g[:,None],g
for _ in range(4):
    c=db(.0); a=np.abs(y); k=.7*c; y=np.where(a>k,np.sign(y)*(k+(c-k)*np.tanh((a-k)/(c-k))),y); y,g=limit(y,db(-2.6)); y*=db(np.clip(T-loud(y),-1.5,1.5))
y,g=limit(y,db(-2.6)); print('most turned down',round(20*np.log10(g.min()),1),'dB, for',round((g<db(-3)).mean()*100,1),'% of the time')
if tp(y)>-2.: y*=db(-2.-tp(y))          # AAC adds up to half a dB of peak
f=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
print('loudness',round(loud(y),1),'peak',round(tp(y),2),'join step',np.abs(y[0]-y[-1]).max().round(4),'usual',np.abs(np.diff(y,axis=0)).mean().round(4),'largest',np.abs(np.diff(y,axis=0)).max().round(3))
print('every quarter second:',' '.join(str(round(f(y[int(q*SR/4):int((q+1)*SR/4)]))) for q in range(40)))
sf.write(sys.argv[1],y,SR,subtype='PCM_24')

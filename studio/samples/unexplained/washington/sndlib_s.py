# sound for Still Unexplained: recorded effects placed off the picture's own cue sheet (events.py) + a small tense score, both held under the voice
import sys,json,math,numpy as np,soundfile as sf,librosa,pyloudnorm as pyln
from scipy import signal as sg
sys.path.insert(0,'/home/claude/claudes-choice/studio/senses'); from sfxlib import Lib
SR=48000; D='/root/vt/doc7/'; SHT=True; WJ=json.load(open(D+('voS' if SHT else 'vo')+'/words.json')); T=WJ['total']; N=int(T*SR); L=Lib(); rng=np.random.default_rng(1); CS=json.load(open(D+('events_s' if SHT else 'events')+'.json')); EV=CS['ev']; SH=CS['shots']
fx=np.zeros((N+SR*8,2),np.float32); mu=np.zeros((N+SR*8,2),np.float32); wet=np.zeros((N+SR*8,2),np.float32)
bp=lambda x,lo,hi:sg.sosfilt(sg.butter(2,[lo,hi],'bp',fs=SR,output='sos'),x,axis=0)
def put(b,x,t,db,pan=0.):
    x=np.asarray(x,float); x=np.repeat(x[:,None],2,1) if x.ndim==1 else x; i=int(t*SR)
    if i<0: x=x[-i:]; i=0
    x=x[:max(0,len(b)-i)]; b[i:i+len(x)]+=x*(10**(db/20))*[min(1,1-pan),min(1,1+pan)]
_c={}
def rec(q,t,db,dur=None,pan=0,pitch=0,at='peak',fin=.004,fout=None,lp=None,hp=None,start=0.,env=None,k=0):
    start=start%4.5
    key=(q,start,pitch,lp,hp,k)
    if key not in _c:
        c=[e for e in L.items if q in e['src']]; 
        if not c: raise LookupError(q)
        x=L.load(c[k]).astype(float); x=x[int(min(start,max(0,len(x)/SR-2.2))*SR):]
        if pitch: r=2**(pitch/12); x=sg.resample_poly(x,1000,int(1000*r))
        if lp: x=sg.sosfilt(sg.butter(2,lp,'lp',fs=SR,output='sos'),x,axis=0)
        if hp: x=sg.sosfilt(sg.butter(2,hp,'hp',fs=SR,output='sos'),x,axis=0)
        a=np.abs(x).max(); s=int(np.argmax(np.abs(x).max(1)>a*.12)); _c[key]=(x[max(0,s-200):]/a)
    x=_c[key]
    if at=='peak': m=int(np.argmax(np.abs(x).max(1)[:int(1.2*SR)])); t=t-min(m/SR,.35); x=x[max(0,m-int(.35*SR)):]
    x=x.copy()
    if dur:
        while len(x)<dur*SR and len(x)>2*SR: n=SR//2; w=np.linspace(0,1,n)[:,None]; x=np.vstack([x[:-n],x[-n:]*(1-w)+x[:n]*w,x[n:]])      # long beds: loop with a crossfade
        x=x[:int(dur*SR)]; n=min(len(x),int((fout if fout else min(.35,dur*.4))*SR)); x[-n:]*=np.linspace(1,0,n)[:,None]**1.5
    n=int(fin*SR); x[:n]*=np.linspace(0,1,n)[:,None]
    if env: x*=np.interp(np.arange(len(x))/SR,[e[0] for e in env],[e[1] for e in env])[:,None]
    put(fx,x,t,db,pan)
def nz(d,lo,hi,sh): n=int(d*SR); x=bp(rng.standard_normal(n),lo,hi); x/=np.abs(x).max(); return x*np.interp(np.linspace(0,1,n),np.linspace(0,1,len(sh)),sh)
def swish(t,db,d=.28,lo=400,hi=4000,pan=0): put(fx,nz(d,lo,hi,[0,.3,1,.35,0]),t-d*.5,db,pan)
def thud(t,db,f=52,d=.55,b=None): n=int(d*SR); q=np.arange(n)/SR; x=np.sin(2*np.pi*(f*q+f*1.2*.045*(1-np.exp(-q/.045))))*np.exp(-q/(d*.28)); x+=.22*nz(d,200,1500,[1,.1,0,0,0]); put(fx if b is None else b,x,t,db)
# ---------- score instruments (all built here)
hz=lambda m:440*2**((m-69)/12)
def piano(t,m,db,d=4.5,pan=0,soft=.6):
    n=int(d*SR); q=np.arange(n)/SR; f=hz(m); x=np.zeros(n)
    for h in range(1,11):
        fh=f*h*math.sqrt(1+.0004*h*h)
        if fh>9000: break
        x+=np.sin(2*np.pi*fh*q+h)*(h**-(1.25+soft))*(.7*np.exp(-q*(1.1+.55*h)*(f/260)**.4)+.3*np.exp(-q*(.35+.22*h)))
    x+=.05*nz(d,300,1800,[1]+[0]*40); x*=np.minimum(1,q/.004)*np.minimum(1,(d-q)/.3); x/=np.abs(x).max(); put(mu,x,t,db,pan); put(wet,x,t,db-7,-pan)
def pad(t0,t1,notes,db,br=700,a=1.2,r=1.6,trem=0):
    d=t1-t0+r; n=int(d*SR); q=np.arange(n)/SR; o=np.zeros((n,2))
    for m in notes:
        for c,p in((-.0035,-.7),(0,0),(.0038,.7),(.0012,.3)):
            f=hz(m)*(1+c); s=sg.sawtooth(2*np.pi*np.cumsum(f*(1+.0016*np.sin(2*np.pi*(4.6+c*90)*q+m)))/SR+rng.uniform(0,6)); o+=s[:,None]*[1-p*.6,1+p*.6]
    o=sg.sosfilt(sg.butter(2,[70,br],'bp',fs=SR,output='sos'),o,axis=0); o/=np.abs(o).max(); e=np.minimum(1,q/a)*np.minimum(1,(d-q)/r)*(1+trem*np.sin(2*np.pi*6.2*q)); put(mu,o*e[:,None],t0,db); put(wet,o*e[:,None],t0,db-10)
def pulse(t,m,db,d=.34,br=900): n=int(d*SR); q=np.arange(n)/SR; f=hz(m); x=sg.sawtooth(2*np.pi*f*q)+.6*sg.sawtooth(2*np.pi*f*1.006*q); x=sg.sosfilt(sg.butter(2,br,'lp',fs=SR,output='sos'),x)*np.exp(-q/(d*.3))*np.minimum(1,q/.004); put(mu,x/np.abs(x).max(),t,db); put(wet,x/np.abs(x).max(),t,db-14)
def tick(t,db,f=3400,pan=.25): n=int(.05*SR); q=np.arange(n)/SR; put(mu,(np.sin(2*np.pi*f*q)*.4+nz(.05,2500,8000,[1,.2,0,0]))*np.exp(-q/.007),t,db,pan)
def tom(t,db,f=70,d=.7): n=int(d*SR); q=np.arange(n)/SR; x=np.sin(2*np.pi*(f*q+f*.7*.03*(1-np.exp(-q/.03))))*np.exp(-q/(d*.25))+.2*nz(d,500,2400,[1,.05,0,0,0,0]); put(mu,x/1.2,t,db); put(wet,x/1.2,t,db-10)
def boom(t,db): thud(t,db,38,1.8,mu); rec('Trailer Hit Cavernous 10 Filtered',t,db-3,3.2,fout=2.); piano(t,38,db-1,5); piano(t,26,db-1,5)
def swell(t,d,db): n=int(d*SR); q=np.linspace(0,1,n); x=bp(rng.standard_normal((n,2)),180,2600)*(q**3)[:,None]; put(mu,x/np.abs(x).max(),t-d,db)
Dm,Bb,Gm,A7,F,C,Eb=(50,57,65),(46,53,62),(43,58,62),(45,52,61),(41,57,60),(48,55,64),(51,55,58)
MEL={Dm:(74,69,65,69),Bb:(74,70,65,70),Gm:(74,70,67,62),A7:(73,69,64,69),F:(72,69,65,69),C:(72,67,64,67),Eb:(75,70,67,70)}
def bed(t0,t1,mood,prog,bar,db=0):
    """one stretch of score. mood: pulse / drive / mystery / sad / light"""
    k=0; t=t0
    while t<t1-.4:
        c=prog[k%len(prog)]; e=min(t1,t+bar); b=bar/8
        pad(t,e,[c[0],c[1],c[2]] if mood!='drive' else [c[0],c[0]+12,c[1]],dict(pulse=-23,drive=-22,mystery=-21,sad=-20,light=-25)[mood]+db,dict(pulse=620,drive=900,mystery=700,sad=800,light=650)[mood])
        for i in range(8):
            u=t+i*b
            if u>=e-.05: break
            if mood in('pulse','drive'):
                pulse(u,c[0]-(0 if c[0]<48 else 12)+(12 if i in(3,6) else 0),(-19 if i%4==0 else -23)+db,min(.42,b*1.5),700 if mood=='pulse' else 1300)
                if i%2: tick(u,-30+db,pan=.3*(-1)**(i//2))
                if mood=='drive':
                    pulse(u+b/2,c[0],-25+db,b*.8,1100)
                    if i in(0,3,6): tom(u,-17+db-(i>0)*2,66 if i==0 else 84)
                elif i==0: tom(u,-20+db,58)
            if mood=='mystery' and i in((0,3,5) if k%2==0 else (0,4,7)): piano(u+.01*i,MEL[c][{0:0,3:1,5:2,4:3,7:1}[i]]+(12 if k%4==3 and i==0 else 0),-20-(i>0)*2+db,4.5,.3*(-1)**i)
            if mood=='mystery' and i==0: piano(u,c[0]-12,-21+db,5)
            if mood=='sad': piano(u+rng.uniform(0,.012),((c[0]-(12 if c[0]>47 else 0)),c[1],c[2],c[2]+(4 if c in(Bb,F,C,Eb) else 3),MEL[c][0],c[2],MEL[c][1],c[1])[i],-20-(i%4>0)*3+db,3.6,.25*(-1)**i,.7)
            if mood=='light' and i in(0,2,3,5,6): pulse(u,(c[0],c[1],c[2],0,0,c[1],c[2])[i]+12 if i!=3 else c[2]+12,-22+db-(i>0)*2,.26,1900); 
            if mood=='light' and i in(2,6): tick(u,-29+db)
        t+=bar; k+=1
P1=(Dm,Dm,Bb,A7); P2=(Dm,Gm,Bb,A7); P3=(Dm,Bb,F,C); P4=(Dm,Eb,Dm,A7)
PAP=['A4 Printing Paper Rattle Page Turn Tail','NOTEPAD_Page_Turn_4','turn_page_thick_magazine_002','CATALOGUE_Page_Turn_9','PAPRHndl_Game Play Cards Dry Show Flip','PM_BA_BOOK_0_29']
kx=L.load(next(e for e in L.items if 'Typewriter_t5_Halda' in e['src'])).astype(float); kx/=np.abs(kx).max(); en=np.abs(kx).max(1); pk,_=sg.find_peaks(np.convolve(en,np.ones(200)/200,'same'),distance=int(.14*SR),prominence=.05); KEY=[kx[max(0,p-900):p+3800]*np.r_[np.linspace(0,1,150),np.ones(2700),np.linspace(1,0,len(kx[max(0,p-900):p+3800])-2850)][:,None] for p in pk if 900<p<len(kx)-3800]; KEY=sorted(KEY,key=lambda k:-np.abs(k).max())[:10]; KEY=[k/np.abs(k).max() for k in KEY]; print('keys',len(KEY))
for j,e in enumerate(EV):
    t=e['t']; pan=.25*(-1)**j; k=e['k']
    if k=='drop': rec(PAP[j%6],t+.2,-15,.6,pan); thud(t+.2,-24,95,.16)
    elif k=='hl': rec('marker_2',t,-19,min(.75,e['d']),pan*.6,(-2,0,1,-1)[j%4],at='start',fin=.02)
    elif k in('ring','arrow'): rec(('colorpencil_6','ballpoint_pen_4','felt-tip_pencil_24')[j%3],t,-15,.45,pan*.6,at='start',fin=.01); 
    elif k=='stamp': rec('OBJPack_Big Cardboard Box Impact_ 02',t+.02,-14,.5,pitch=-3); thud(t+.02,-15,60,.5)
    elif k=='type':
        n=min(e['n'],max(3,int(e['d']*13))); 
        for i in range(n): put(fx,KEY[int(rng.integers(len(KEY)))],t+e['d']*i/n+rng.uniform(-.008,.008),-20+rng.uniform(-2.5,1.5),rng.uniform(-.2,.2))

def w(b,word,k=0): c=[x for x in WJ['words'] if x[3]==b and (x[0].strip('.,?!:')==word or word[0].islower() and x[0].lower().strip('.,?!:')==word)]; return c[k][1]
A_=lambda i:SH[i][0]
STP=['Slow Shuffling 2 Leaves Foley','PM_SDNG_Single_Step_Footstep_46','PM_SDNG_Single_Step_Footstep_19','forest_tree_branch_leaf_foliage_impact_short_012','Dry Tree Branches Contact 024','leaves_pile_pick_up_04']
def steps(t0,t1,rate,db,men=1,ph=0.):
    """leaf-and-twig footsteps on the drawing's own step rate"""
    for m in range(men):
        s=0
        while True:
            t=t0+(s+m*.37+ph)/rate; s+=1
            if t>t1-.06: break
            rec(STP[1+(s+m)%2],t,db-2*m+(s%2),.30,.22*(-1)**m,-2,lp=5200)
            if s%3==m%3: rec(STP[3],t+.03,db-7-m,.35,-.2*(-1)**m)
            if s%7==3: rec(STP[4],t+.05,db-8,.3,.3*(-1)**m)
def hum(t0,t1,db,f=62,env=None,br=0.):
    """the light itself: a low electric hum that swells with its brightness"""
    n=int((t1-t0)*SR); q=np.arange(n)/SR; x=sum(a*np.sin(2*np.pi*f*k*q+k+.6*np.sin(2*np.pi*.31*k*q)) for k,a in((1,1),(1.503,.5),(2.01,.45),(3.02,.2),(6.05,.10+br))); x/=np.abs(x).max(); e=np.interp(q,[p[0] for p in env],[p[1] for p in env]) if env else np.ones(n); e=e*np.minimum(1,q/.15)*np.minimum(1,(q[-1]-q)/.25+1e-6); st=np.stack([x*(1+.25*np.sin(2*np.pi*.7*q)),x*(1-.25*np.sin(2*np.pi*.7*q))],1)*e[:,None]; put(fx,st,t0,db); put(wet,st,t0,db-12)
def ping(t,m,db,d=1.4,pan=0): n=int(d*SR); q=np.arange(n)/SR; f=hz(m); x=(np.sin(2*np.pi*f*q)+.35*np.sin(2*np.pi*f*2.76*q)*np.exp(-q*5)+.2*np.sin(2*np.pi*f*1.005*q))*np.exp(-q*3.2)*np.minimum(1,q/.006); put(fx,x/np.abs(x).max(),t,db,pan); put(wet,x/np.abs(x).max(),t,db-8,-pan)
def geig(t0,t1,rate,db):
    t=t0
    while t<t1:
        r=rate(t); t+=max(.018,rng.exponential(1/r)); n=int(.012*SR); q=np.arange(n)/SR; x=(np.sin(2*np.pi*2300*q)+.8*rng.standard_normal(n))*np.exp(-q/.0016); put(fx,x/np.abs(x).max(),t,db+rng.uniform(-3,1),.2)
def rclick(t,db=-13): rec('MECHLtch_Click Deep Mechanism Latch',t,db,.2); put(fx,KEY[3],t+.04,db-4)
def tapeh(t0,d,db=-31): n=int(d*SR); x=bp(rng.standard_normal((n,2)),1500,9000); q=np.arange(n)/SR; put(fx,x/np.abs(x).max()*(np.minimum(1,q/.05)*np.minimum(1,(d-q)/.1))[:,None],t0,db)
def clunk(t): rec('MECHLtch_Click Deep Mechanism Latch',t+.02,-17,.22,.1); rec('Camera Shutter Click Design Simple',t+.05,-25,.3,-.1,lp=5000); swish(t,-25,.25)
Y='Yeti Monster/MONSTER Yeti '
def yeti(kind,t,db,d=None,pan=0,pitch=-3,k=0,lp=5200): rec(Y+kind,t,db,d,pan,pitch,at='start',fin=.02,lp=lp,k=k)
def mudstep(t,db,pan=0): rec('mud_splat_heavy_03',t,db,.45,pan,-2,lp=4200); thud(t,db-4,58,.25)
def squelch(t,db,d=.7,pan=0): rec('Squish, Slow, Soft Strength, Wet',t,db,d,pan,-4,lp=4000)
def crackle(t0,t1,db): rec('Branches in Fire, Crackling',t0,db,t1-t0,-.2,at='start',fin=.15,fout=.3,lp=7000)
def projector(t0,t1,db): rec('Projector_Antique_A_Run_01',t0,db,t1-t0,0,at='start',fin=.06,fout=.15,start=2.,lp=6000)
def paddle(t0,t1,off,db):
    k=0
    while True:
        t=t0+(math.pi/2+2*math.pi*k)/2.1-off; k+=1
        if t>t1-.2: break
        if t>t0: rec('ayak,paddle,calm',t,db,1.3,.35,at='start',fin=.08,fout=.6,start=3.+1.7*(k%4),lp=6000)
def finish(gate):
    global fx,mu,wet
    import gc; _c.clear(); gc.collect(); oa=lambda x,h:sg.oaconvolve(x,h.astype(np.float32))[:len(x)].astype(np.float32)
    v,s=sf.read(D+'voS/narration.wav'); v=v if v.ndim==1 else v.mean(1); v=librosa.resample(v,orig_sr=s,target_sr=SR); v=np.pad(v,(0,max(0,N-len(v))))[:N]; v=sg.sosfilt(sg.butter(2,75,'hp',fs=SR,output='sos'),v); v*=10**((-15.6-pyln.Meter(SR).integrated_loudness(v))/20); np.save(D+'out/s_v.npy',v.astype(np.float32)); del v; gc.collect()
    n=int(2.6*SR); ir=rng.standard_normal((n,2))*np.exp(-np.arange(n)/SR/.52)[:,None]; ir=bp(ir,220,4200); ir/=np.sqrt((ir**2).sum(0))
    for c in(0,1): mu[:,c]+=oa(wet[:,c],ir[:,c])
    wet=None; gc.collect(); n=int(.5*SR); ir=rng.standard_normal((n,2))*np.exp(-np.arange(n)/SR/.09)[:,None]; ir=bp(ir,250,5000); ir/=np.sqrt((ir**2).sum(0))
    for c in(0,1): fx[:,c]+=.10*oa(fx[:,c],ir[:,c])
    fx,mu=fx[:N],mu[:N]
    for c in(0,1): mu[:,c]=sg.sosfilt(sg.butter(2,32,'hp',fs=SR,output='sos'),mu[:,c])
    if gate: mu*=np.interp(np.arange(N)/SR,*zip(*gate)).astype(np.float32)[:,None]
    np.save(D+'out/s_fx.npy',fx); np.save(D+'out/s_mu.npy',mu)

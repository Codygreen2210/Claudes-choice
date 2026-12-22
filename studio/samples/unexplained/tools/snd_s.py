# sound for Still Unexplained: recorded effects placed off the picture's own cue sheet (events.py) + a small tense score, both held under the voice
import sys,json,math,numpy as np,soundfile as sf,librosa,pyloudnorm as pyln
from scipy import signal as sg
sys.path.insert(0,'/home/claude/claudes-choice/studio/senses'); from sfxlib import Lib
SR=48000; D='/root/vt/doc/'; WJ=json.load(open(D+'voS/words.json')); T=WJ['total']; N=int(T*SR); L=Lib(); rng=np.random.default_rng(1); CS=json.load(open(D+'events_s.json')); EV=CS['ev']; SH=CS['shots']
fx=np.zeros((N+SR*8,2)); mu=np.zeros((N+SR*8,2)); wet=np.zeros((N+SR*8,2))
bp=lambda x,lo,hi:sg.sosfilt(sg.butter(2,[lo,hi],'bp',fs=SR,output='sos'),x,axis=0)
def put(b,x,t,db,pan=0.):
    x=np.asarray(x,float); x=np.repeat(x[:,None],2,1) if x.ndim==1 else x; i=int(t*SR)
    if i<0: x=x[-i:]; i=0
    x=x[:max(0,len(b)-i)]; b[i:i+len(x)]+=x*(10**(db/20))*[min(1,1-pan),min(1,1+pan)]
_c={}
def rec(q,t,db,dur=None,pan=0,pitch=0,at='peak',fin=.004,fout=None,lp=None,hp=None,start=0.,env=None,k=0):
    key=(q,start,pitch,lp,hp,k)
    if key not in _c:
        c=[e for e in L.items if q in e['src']]; 
        if not c: raise LookupError(q)
        x=L.load(c[k]).astype(float)[int(start*SR):]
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

bed(0,16.6,'drive',(Dm,Dm,Bb,A7,Dm,Dm,Eb,A7),2.1,1); bed(16.6,24.1,'mystery',(Dm,Eb,A7),2.5,1); swell(25.35,.9,-24); boom(25.38,-11)
bed(24.6,31.8,'mystery',(Dm,Eb,A7),2.4,1); bed(31.8,38.1,'drive',(Dm,Dm,Eb,A7),1.6,2); 
for t,m in((38.95,62),(39.5,69)): piano(t,m,-17,4)
bed(39.15,46.1,'pulse',(Dm,Bb,A7),2.3,1.5); bed(46.1,53.5,'drive',(Dm,Bb,Gm,A7),1.9,0); bed(53.5,57.2,'pulse',(Bb,A7),1.9,1.5); pad(57.0,58.9,(45,52,57,61),-19,1200,.8,.2,.2); swell(58.95,1.4,-17); boom(58.95,-7); [piano(58.95+.0*j,m,-15,1.15) for j,m in enumerate((50,57,62,65))]
PAP=['A4 Printing Paper Rattle Page Turn Tail','NOTEPAD_Page_Turn_4','turn_page_thick_magazine_002','CATALOGUE_Page_Turn_9','PAPRHndl_Game Play Cards Dry Show Flip','PM_BA_BOOK_0_29']
kx=L.load(next(e for e in L.items if 'Typewriter_t5_Halda' in e['src'])).astype(float); kx/=np.abs(kx).max(); en=np.abs(kx).max(1); pk,_=sg.find_peaks(np.convolve(en,np.ones(200)/200,'same'),distance=int(.14*SR),prominence=.05); KEY=[kx[max(0,p-900):p+3800]*np.r_[np.linspace(0,1,150),np.ones(2700),np.linspace(1,0,len(kx[max(0,p-900):p+3800])-2850)][:,None] for p in pk if 900<p<len(kx)-3800]; KEY=sorted(KEY,key=lambda k:-np.abs(k).max())[:10]; KEY=[k/np.abs(k).max() for k in KEY]; print('keys',len(KEY))
for j,e in enumerate(EV):
    t=e['t']; pan=.25*(-1)**j; k=e['k']
    if k=='drop': rec(PAP[j%6],t+.2,-15,.6,pan); thud(t+.2,-24,95,.16)
    elif k=='hl': rec('marker_2',t,-19,min(.75,e['d']),pan*.6,(-2,0,1,-1)[j%4],at='start',fin=.02)
    elif k in('ring','arrow'): rec(('colorpencil_6','ballpoint_pen_4','felt-tip_pencil_24')[j%3],t,-15,.45,pan*.6,at='start',fin=.01); 
    elif k=='type':
        n=min(e['n'],max(3,int(e['d']*13))); 
        for i in range(n): put(fx,KEY[int(rng.integers(len(KEY)))],t+e['d']*i/n+rng.uniform(-.008,.008),-20+rng.uniform(-2.5,1.5),rng.uniform(-.2,.2))
def jet(t0,d,db,lp=None,env=None,far=False):
    rec('AEROJet_Blast Off Clean',t0,db,d,at='start',start=1.2,fin=.12,fout=.25,lp=lp,env=env); rec('Steampunk Weapons - Firestorm Flamer',t0,db-6,d,at='start',start=.5,fin=.15,fout=.25,lp=lp,env=env); rec('FIREBurn_Loop Elements',t0,db-7,d,at='start',fin=.1,fout=.25,lp=lp,env=env)
def steps(t0,off,d,db):
    s=math.ceil(off*3.1)
    while (s/3.1-off)<d-.05: rec(('PM_SDNG_Single_Step_Footstep_46','PM_SDNG_Single_Step_Footstep_19')[s%2],t0+s/3.1-off,db+(s%2),.32,.12*(-1)**s); s+=1

for i,x in enumerate((11.1,28.0,51.4)): rec(PAP[(i*5+1)%6],x+.1,-16,.8,.2*(-1)**i)
for x in(21.1,22.8,38.95,44.3): rec('MECHLtch_Click Deep Mechanism Latch',x+.02,-14,.22,.1); rec('Camera Shutter Click Design Simple',x+.05,-22,.3,-.1,lp=5000); swish(x,-22,.25)
[put(fx,KEY[i%8],.2+i*.045*1.6,-17) for i in range(6)]
jet(0,1.45,-8); thud(.02,-7,42,1.2); jet(1.45,1.4,-15,1400); jet(2.85,1.95,-9); steps(1.45,.15,1.4,-9)
rec('pontiac_gto_t13_onbrd_drive_steady',7.3,-13,3.8,at='start',fin=.08,lp=5200); jet(8.8,2.3,-13,800); thud(8.8,-10,40,1.2); 
rec('pontiac_gto_t12_ext_away_bys',13.7,-13,2.9,at='start',fin=.05,fout=.4,lp=4500); rec('VEHSkid_Tire Skids on Gravel',13.75,-12,1.0,at='start',fin=.04); rec('Pebbles - DROP - Dense',14.9,-18,1.2,.3,at='start')
rec('VEHSkid_Tire Skids on Gravel',21.35,-15,.8); rec('VEHDoor_Car Foley Car Door Open and Close',22.9,-12,1.2,at='start')
jet(31.75,1.1,-6,env=[(0,.6),(.5,.7),(1.1,1)]); thud(31.77,-8,40,1.4); jet(32.85,3.15,-12,3500); steps(32.85,0,1.9,-9); steps(34.75,2.6,1.1,-9)
rec('Hand-to-Hand Combat - Body Hits - Body Slam Floor',33.5,-9,.4,pitch=-3); rec('drinks_glasses_touching_003',34.0,-15,.3,.4); rec('drinks_glasses_touching_003',34.4,-21,.3,.5,3)
swish(34.95,-12,.45,300,3000); rec('Hand-to-Hand Combat - Body Hits - Body Slam Floor',35.55,-9,.4,pitch=-5); rec('dirt_collapse_05',35.55,-15,.9); jet(36.0,1.9,-14,1500,env=[(0,1),(.6,.7),(1.9,0)]); swish(37.1,-17,.9,250,1800,-.2)
for t in(47.4,48.5,50.9): rec('marker_2',t,-13,.4,at='start'); thud(t+.02,-15,85,.25)
for t in(46.8,47.9,49.6): put(fx,KEY[0],t,-18); put(fx,KEY[1],t+.09,-19); put(fx,KEY[2],t+.18,-19)
rec('heavy hit',58.97,-11,.4); rec('OBJPack_Big Cardboard Box Impact_ 02',58.97,-7,.5,pitch=-3); thud(58.97,-7,60,.5)
# ---------- mix
v,s=sf.read(D+'voS/narration.wav'); v=v if v.ndim==1 else v.mean(1); v=librosa.resample(v,orig_sr=s,target_sr=SR); v=np.pad(v,(0,max(0,N-len(v))))[:N]; v=sg.sosfilt(sg.butter(2,75,'hp',fs=SR,output='sos'),v); v*=10**((-15.6-pyln.Meter(SR).integrated_loudness(v))/20)
n=int(2.6*SR); ir=rng.standard_normal((n,2))*np.exp(-np.arange(n)/SR/.52)[:,None]; ir=bp(ir,220,4200); ir/=np.sqrt((ir**2).sum(0)); hall=np.stack([sg.fftconvolve(wet[:,c],ir[:,c])[:len(wet)] for c in(0,1)],1); mu+=1.0*hall
n=int(.5*SR); ir=rng.standard_normal((n,2))*np.exp(-np.arange(n)/SR/.09)[:,None]; ir=bp(ir,250,5000); ir/=np.sqrt((ir**2).sum(0)); fx+=.10*np.stack([sg.fftconvolve(fx[:,c],ir[:,c])[:len(fx)] for c in(0,1)],1)
fx,mu=fx[:N],mu[:N]; mu=sg.sosfilt(sg.butter(2,32,'hp',fs=SR,output='sos'),mu,axis=0); mu*=np.interp(np.arange(N)/SR,[0,38.0,38.3,38.95,39.15,T],[1,1,.12,.12,1,1])[:,None]
np.save(D+'out/s_fx.npy',fx.astype(np.float32)); np.save(D+'out/s_mu.npy',mu.astype(np.float32)); np.save(D+'out/s_v.npy',v.astype(np.float32))

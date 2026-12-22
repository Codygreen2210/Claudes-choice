# sound for Still Unexplained: recorded effects placed off the picture's own cue sheet (events.py) + a small tense score, both held under the voice
import sys,json,math,numpy as np,soundfile as sf,librosa,pyloudnorm as pyln
from scipy import signal as sg
sys.path.insert(0,'/home/claude/claudes-choice/studio/senses'); from sfxlib import Lib
SR=48000; D='/root/vt/doc/'; WJ=json.load(open(D+'vo/words.json')); T=WJ['total']; N=int(T*SR); L=Lib(); rng=np.random.default_rng(1); CS=json.load(open(D+'events.json')); EV=CS['ev']; SH=CS['shots']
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
# ---------- the score, chapter by chapter
P1=(Dm,Dm,Bb,A7); P2=(Dm,Gm,Bb,A7); P3=(Dm,Bb,F,C); P4=(Dm,Eb,Dm,A7)
bed(0,13.1,'drive',(Dm,Dm,Eb,A7),2.62); bed(13.1,24.5,'pulse',P4,2.85); bed(24.5,36.3,'mystery',(Dm,Bb,Gm,A7),2.95); bed(36.3,45.1,'drive',(Dm,Eb,Gm,A7),2.2); swell(45.55,1.6,-17)
boom(45.57,-9)
for t,m in((46.2,74),(46.75,69),(47.3,65),(47.85,64),(48.3,62)): piano(t,m,-17,4.5)
pad(45.6,49.6,Dm,-19)
bed(50.2,64.1,'light',P3,2.8,1); bed(64.1,77.6,'pulse',P2,2.7); bed(77.6,104.6,'drive',(Dm,Dm,Bb,Gm,Dm,Eb,A7,A7),2.24); 
bed(107.6,124.3,'pulse',P4,2.4,1); bed(124.3,143.6,'mystery',P4,2.75); bed(143.6,150.9,'pulse',(Eb,A7),1.9,1); pad(148.8,151.7,(73,74),-29,3000,1.6,.3,.35); swell(151.75,1.5,-19); tom(151.75,-12,50,1.6); piano(151.75,38,-14)
bed(152.2,165.0,'mystery',(Dm,Eb,Gm,A7),3.2,1)
bed(165.2,176.9,'drive',(Dm,Dm,Eb,Eb,A7,A7),1.95,2); pad(176.9,181.0,(38,45),-20,420,.4,1.0)
pad(185.3,196.0,(62,69,74),-25,1500,3.5,2.5); 
for t,m in((186.6,81),(188.9,77),(191.3,76),(193.4,74),(195.6,69),(197.6,62)): piano(t,m,-19,5)
pad(191,198.6,(43,50,58),-21,700,2.,1.2)
bed(201.55,218.25,'mystery',P2,2.8); bed(218.25,235.15,'pulse',P1,2.6); bed(235.15,258.7,'mystery',P4,2.95)
bed(261.85,278.9,'light',P3,2.45,2); bed(278.9,292.2,'pulse',(Dm,Bb,Gm,A7),2.7); bed(292.2,303,'mystery',P3,2.7); bed(303,319.6,'pulse',P2,2.35,1)
bed(322.6,340,'mystery',P4,2.9); bed(340,354.4,'pulse',P1,2.5,1)
bed(357.45,375.4,'drive',P1,2.5,-1.5); bed(375.4,391.3,'pulse',P2,2.3,1); bed(391.35,409.1,'light',P3,2.5,2); bed(409.1,426.7,'pulse',P1,2.4,1); bed(426.75,443.8,'mystery',P3,2.8); bed(443.8,458.8,'light',P2,2.5,1.5)
bed(461.85,470.6,'mystery',P4,2.9); bed(470.6,479.7,'drive',(Dm,Bb,Gm,A7),2.27); bed(479.7,489.7,'mystery',P2,2.6)
bed(489.75,514.9,'sad',(Dm,Bb,F,C,Gm,Dm,A7,Dm),3.15,1); bed(514.9,527,'pulse',P1,2.5); bed(527,531.7,'mystery',(Gm,A7),2.35,1)
swell(531.75,1.2,-19); tom(531.75,-12,46,1.8); pad(531.8,539.3,Dm,-19,700,.8,.4)
for t,m in((534.3,74),(534.95,69),(535.6,65),(536.25,64),(536.9,62),(537.6,57),(538.3,50)): piano(t,m,-15 if t<535 else -17,min(4,T-t-.1))
# ---------- effects driven by the cue sheet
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
B=[48.75,104.6,198.7,258.75,319.6,354.5,458.9]                                # evidence board: move over it, string pulled, pin in, number card
for i,(t,e) in enumerate(zip(B,(50.35,107.6,201.55,261.85,322.6,357.45,461.85))):
    d=e-t; rec('WHSH_Whoosh Low 07',t+d*.35,-17,min(1.6,d*.8),0,at='peak'); 
    if i: rec('Whoosh_Source_Rope_03',t+.3,-20,.9,.2); rec('medium_wooden_pieces_on_cardboard_7',t+.25+d*.55,-13,.3); thud(t+.25+d*.55,-20,110,.14)
    h=t+(d*.62 if i else .55); boom(h,-13); swell(h,min(1.1,d*.35),-22); [piano(h+.45*j,m,-19,3.5) for j,m in enumerate((74,69,65))]
# pictures that fill the screen: slide-projector clunk as each one lands
for a,b in SH:
    if any(abs(a-x)<.03 for x in(8.2,24.45,50.35,53.55,60.2,77.6,116.0,141.45,212.9,215.4,225.0,228.35,233.0,246.2,278.9,290.65,292.15,296.45,297.85,362.75,391.35,398.9,418.05,423.0,441.55,489.75,499.6,507.05,525.6,75.0)): rec('MECHLtch_Click Deep Mechanism Latch',a+.02,-17,.22,.1); rec('Camera Shutter Click Design Simple',a+.05,-25,.3,-.1,lp=5000); swish(a,-25,.25)
# pages that the camera moves over: a sheet sliding under the lamp
for i,x in enumerate((20.0,30.25,43.55,68.75,80.55,94.25,98.5,124.35,137.45,144.75,151.75,159.2,207.9,218.25,230.2,235.15,240.6,251.3,269.9,283.4,312.75,324.4,328.95,333.55,335.45,337.75,383.4,409.05,431.95,461.85,527.05)): rec(PAP[(i*5+1)%6],x+.12,-18,.8,.2*(-1)**i)
# the map's red route and other pen work
for t,d in((81.2,2.3),(99.6,2.4),(137.8,3.2)): rec('Writing With Pencil 04',t,-21,d,at='start',fin=.1)
# ---------- the re-creations
def jet(t0,d,db,lp=None,env=None,far=False):
    rec('AEROJet_Blast Off Clean',t0,db,d,at='start',start=1.2,fin=.12,fout=.25,lp=lp,env=env); rec('Steampunk Weapons - Firestorm Flamer',t0,db-6,d,at='start',start=.5,fin=.15,fout=.25,lp=lp,env=env); rec('FIREBurn_Loop Elements',t0,db-7,d,at='start',fin=.1,fout=.25,lp=lp,env=env)
jet(0,5.72,-8,env=[(0,1),(3,.9),(5.7,.65)]); thud(.02,-10,42,1.2); jet(10.35,2.65,-13); jet(13.0,2.35,-17,1200)
def steps(t0,off,d,db):
    s=math.ceil(off*3.1)
    while (s/3.1-off)<d-.05: rec(('PM_SDNG_Single_Step_Footstep_46','PM_SDNG_Single_Step_Footstep_19')[s%2],t0+s/3.1-off,db+(s%2),.32,.12*(-1)**s); s+=1
steps(13.0,.3,2.35,-11); steps(172.15,0,4.6,-10)
rec('Radio Static 9',15.4,-24,2.1,at='start',fin=.05,hp=400); rec('SBvr_Power Button 003',15.45,-16,.3); rec('Radio Static 9',18.35,-22,1.45,at='start',start=3.,fin=.03,hp=400); rec('SBvr_Power Button 003',19.85,-17,.25)
rec('pontiac_gto_t13_onbrd_drive_steady',83.55,-15,10.7,at='start',fin=.15,fout=.4,lp=5200); rec('PM_SDNG_Stereo_Walk',0,-90,.1) ; jet(88.75,5.5,-15,700,env=[(0,0),(.6,1),(5,.9)]); thud(88.75,-12,40,1.3)
rec('pontiac_gto_t13_onbrd_drive_steady',102.3,-16,2.3,at='start',start=3.,fin=.05,lp=5200); rec('VEHSkid_Tire Skids on Gravel',102.45,-15,1.6)
rec('pontiac_gto_t12_ext_away_bys',107.6,-15,8.4,at='start',fin=.1,fout=.5,lp=4200,env=[(0,.5),(1.4,1),(2.1,.45),(3.2,.4),(4.4,1.),(5.1,.4),(5.8,.45),(7.0,1),(8.3,.4)])
for t,d in((109.0,.95),(112.0,.95),(114.2,1.0)): rec('VEHSkid_Tire Skids on Gravel',t,-13,d,at='start',fin=.05); rec('Pebbles - DROP - Dense',t+.25,-21,.9,.3,at='start')
rec('pontiac_gto_t13_onbrd_drive_steady',137.6,-19,3.5,at='start',start=2.,fin=.15,fout=.5,lp=4000); rec('VEHSkid_Tire Skids on Gravel',140.65,-18,.8)
rec('VEHDoor_Car Foley Car Door Open and Close',141.75,-13,1.4,at='start'); rec('COMTelph_Antique Telephone Ear Piece Falling Down',143.75,-14,.9)
for i,t in enumerate((145.55,146.05,146.62)): rec('pontiac_gto_t25_var_sfx_onbrd_door_close_hard',t,-9-(i==1)*2,.5,.1*(-1)**i,-5,lp=900); thud(t,-10,58,.45)
boom(148.9,-13); swish(155.1,-19,.5)
# figure turns, jumps
swish(132.9,-20,.35,300,2500); piano(133.0,75,-16,3); rec('PM_SDNG_Single_Step_Footstep_46',135.35,-16,.4); piano(134.95,76,-15,3); tom(135.0,-14,60)
jet(165.15,7.0,-9,env=[(0,.55),(.9,.6),(1.5,1),(3.2,.75),(6.9,.75)]); thud(165.17,-11,40,1.6); boom(165.2,-16); jet(172.15,4.75,-12,3500,env=[(0,1),(4.7,.7)])
rec('Hand-to-Hand Combat - Body Hits - Body Slam Floor',172.75,-9,.4,pitch=-3); rec('volvo_pv544_sport_t18_var_sfx_onbrd_door_close' if 0 else 'heavy hit',172.76,-16,.35); rec('drinks_glasses_touching_003',174.35,-18,.3,.4); rec('drinks_glasses_touching_003',174.85,-24,.3,.5,3); swish(174.4,-17,.4,pan=.3)
swish(176.75,-13,.45,300,3000); rec('Hand-to-Hand Combat - Body Hits - Body Slam Floor',177.3,-10,.4,pitch=-5); rec('dirt_collapse_05',177.3,-16,1.2); jet(176.9,4.95,-13,420,env=[(0,1),(3.,.8),(4.3,.35),(4.95,0)])
q=np.arange(int(1.25*SR))/SR; f=np.interp(q,[0,.25,1.25],[2500,3300,2050]); x=(np.sin(2*np.pi*np.cumsum(f)/SR)+.3*np.sin(2*np.pi*np.cumsum(f*2.01)/SR))*np.interp(q,[0,.12,.7,1.25],[0,1,.7,0]); put(fx,x,182.25,-23); put(wet,x,182.25,-34)
swish(190.9,-22,.9,250,1800,-.2)
# photo shots with a cause in the picture
rec('AEROJet_Blast Off Clean',60.25,-20,3.8,at='start',start=1.,fin=.2,fout=.8,lp=1500)
rec('Skids_Tarmac_t5_exterior_rolling_with_flat_tire',273.3,-20,1.9,at='start',fin=.1); rec('FIREBurn_Loop Elements',406.55,-24,2.4,at='start',fin=.2,hp=900)
# tick lists, stamps, counters
for t in(375.6,376.2,376.7): rec('ballpoint_pen_4',t+.1,-14,.3,at='start'); thud(t+.12,-22,130,.12)
for t in(379.6,380.6): rec('marker_2',t+.1,-13,.35,at='start'); thud(t+.12,-17,70,.3)
for t in(304.3,307.0,310.3,312.2): rec('marker_2',t,-15,.4,at='start'); thud(t+.02,-18,85,.25)
for t in(303.8,306.0,309.2,311.1): put(fx,KEY[0],t,-20); put(fx,KEY[1],t+.09,-21); put(fx,KEY[2],t+.18,-21)
for i in range(4): rec('marker_2',347.0+i*.175,-14,.2,at='start',pitch=-3)
for t,db in((350.45,-8),(505.45,-6)): rec('heavy hit',t,db-5,.4); rec('OBJPack_Big Cardboard Box Impact_ 02',t,db,.5,pitch=-3); thud(t,db,60,.5)
for t in(418.4,419.6,421.2,344.6): swish(t+.03,-19,.25); thud(t+.08,-16,75,.35)
for t in(454.9,455.4,456.0,456.5): rec('MECHLtch_Click Deep Mechanism Latch',t,-16,.2); put(fx,KEY[3],t+.05,-20)
for i in range(46): tick2=470.75+3.15*i/46; put(fx,KEY[i%len(KEY)][:1500]*np.linspace(1,0,1500)[:,None],tick2,-24+i*.08,.3*math.sin(i))
thud(473.95,-13,60,.6); swell(477.0,1.6,-22); boom(477.35,-18); rec('DSGNBass_Bass Drop & Downer Fast 16',475.1,-26,2.,at='start',fin=.2)
rec('Switch,ElectricalPanelBreaker,On',45.52,-10,.3); rec('MECHClik_USALightSwitch_On05',45.72,-18,.2); rec('MECHClik_USALightSwitch_On05',539.62,-8,.25); thud(539.63,-17,70,.3)
boom(534.3,-21)
# ---------- mix
v,s=sf.read(D+'vo/narration.wav'); v=v if v.ndim==1 else v.mean(1); v=librosa.resample(v,orig_sr=s,target_sr=SR); v=np.pad(v,(0,max(0,N-len(v))))[:N]; v=sg.sosfilt(sg.butter(2,75,'hp',fs=SR,output='sos'),v); v*=10**((-15.6-pyln.Meter(SR).integrated_loudness(v))/20)
n=int(2.6*SR); ir=rng.standard_normal((n,2))*np.exp(-np.arange(n)/SR/.52)[:,None]; ir=bp(ir,220,4200); ir/=np.sqrt((ir**2).sum(0)); hall=np.stack([sg.fftconvolve(wet[:,c],ir[:,c])[:len(wet)] for c in(0,1)],1); mu+=1.0*hall
n=int(.5*SR); ir=rng.standard_normal((n,2))*np.exp(-np.arange(n)/SR/.09)[:,None]; ir=bp(ir,250,5000); ir/=np.sqrt((ir**2).sum(0)); fx+=.10*np.stack([sg.fftconvolve(fx[:,c],ir[:,c])[:len(fx)] for c in(0,1)],1)
fx,mu=fx[:N],mu[:N]; mu=sg.sosfilt(sg.butter(2,32,'hp',fs=SR,output='sos'),mu,axis=0); mu*=np.interp(np.arange(N)/SR,[0,183.35,183.6,185.2,185.4,539.5,539.7],[1,1,0,0,1,1,.0])[:,None]
np.save(D+'out/fx.npy',fx.astype(np.float32)); np.save(D+'out/mu.npy',mu.astype(np.float32)); np.save(D+'out/v.npy',v.astype(np.float32))

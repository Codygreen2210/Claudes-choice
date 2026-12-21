# sound for the manga Short: recorded effects tied to what's on the page + a small taiko / koto / low-string score, both held under the voice
import sys,json,numpy as np,soundfile as sf,librosa,pyloudnorm as pyln
from scipy import signal as sg
sys.path.insert(0,'/home/claude/claudes-choice/studio/senses'); from sfxlib import Lib
SR=48000; M='/root/vt/manga/'; T=json.load(open(M+'vo/words.json'))['total']; N=int(T*SR); L=Lib(); rng=np.random.default_rng(1)
fx=np.zeros((N+SR*6,2)); mu=np.zeros((N+SR*6,2))
def put(b,x,t,db,pan=0.):
    x=np.asarray(x,float); x=np.repeat(x[:,None],2,1) if x.ndim==1 else x; i=int(t*SR); 
    if i<0: x=x[-i:]; i=0
    g=10**(db/20); b[i:i+len(x)]+= (x*[g*min(1,1-pan),g*min(1,1+pan)])[:max(0,len(b)-i)]
def rec(q,t,db,dur=None,pan=0,pitch=0,at='peak',fin=.004,lp=None,hp=None,k=0,start=0.):
    e=next((e for e in L.items if q in e['src']),None) or L.find(q)[k]; x=L.load(e).astype(float); x=x[int(start*SR):]
    if pitch: r=2**(pitch/12); x=sg.resample_poly(x,1000,int(1000*r))
    if lp: x=sg.sosfilt(sg.butter(2,lp,'lp',fs=SR,output='sos'),x,axis=0)
    if hp: x=sg.sosfilt(sg.butter(2,hp,'hp',fs=SR,output='sos'),x,axis=0)
    pk=np.abs(x).max(1); a=pk.max(); s=int(np.argmax(pk>a*.12)); x=x[max(0,s-200):]; 
    if at=='peak': m=int(np.argmax(np.abs(x).max(1)[:int(1.2*SR)])); t=t-min(m/SR,.35); x=x[max(0,m-int(.35*SR)):]
    if dur: x=x[:int(dur*SR)].copy(); n=min(len(x),int(min(.35,dur*.4)*SR)); x[-n:]*=np.linspace(1,0,n)[:,None]**1.5
    n=int(fin*SR); x[:n]*=np.linspace(0,1,n)[:,None]; put(fx,x/a,t,db,pan)
def nz(d,lo,hi,sh): n=int(d*SR); x=sg.sosfilt(sg.butter(2,[lo,hi],'bp',fs=SR,output='sos'),rng.standard_normal(n)); x/=np.abs(x).max(); return x*np.interp(np.linspace(0,1,n),np.linspace(0,1,len(sh)),sh)
def swish(t,db,d=.28,lo=500,hi=5000,pan=0): put(fx,nz(d,lo,hi,[0,.3,1,.35,0]),t-d*.5,db,pan)
def thud(t,db,f=52,d=.55): n=int(d*SR); q=np.arange(n)/SR; x=np.sin(2*np.pi*(f*q+f*1.2*.045*(1-np.exp(-q/.045))))*np.exp(-q/(d*.28)); x+=.25*nz(d,200,1500,[1,.1,0,0,0]); put(fx,x,t,db)
def slam(t,db=-15,pan=0): swish(t-.05,db-4,.22,700,6000,pan); thud(t+.02,db,62,.35); rec('Encyclopedia Glossy Page Turn Muted',t,db-5,.4,pan)
# --- score instruments
def taiko(t,db,f=68,d=.9,br=.25): n=int(d*SR); q=np.arange(n)/SR; x=np.sin(2*np.pi*(f*q+f*.75*.03*(1-np.exp(-q/.03))))*np.exp(-q/(d*.26))+.35*np.sin(2*np.pi*f*1.59*q)*np.exp(-q/.09)+br*nz(d,900,4200,[1,.05,0,0,0,0,0]); put(mu,x/1.4,t,db,rng.uniform(-.15,.15))
def rim(t,db,f=920): n=int(.12*SR); q=np.arange(n)/SR; put(mu,(np.sin(2*np.pi*f*q)+.6*np.sin(2*np.pi*f*2.41*q))*np.exp(-q/.018),t,db,.25)
def koto(t,m,db,d=1.6,pan=0,b=mu,bright=.5):
    f=440*2**((m-69)/12); p=int(SR/f); n=int(d*SR); y=np.zeros(n+p); y[:p]=sg.lfilter([1-.5*(1-bright)],[1,-.5*(1-bright)],rng.uniform(-1,1,p)); a=.996**(1)
    ex=np.zeros(n); ex[:p]=y[:p]; den=np.zeros(p+2); den[0]=1; den[p]=-.5*.9965; den[p+1]=-.5*.9965; y=sg.lfilter([1],den,ex); y*=np.exp(-np.arange(n)/SR/(d*.35)); y=y/np.abs(y).max(); y[-400:]*=np.linspace(1,0,400); put(b,y,t,db,pan)
def low(t,d,m,db,mv=0): n=int(d*SR); q=np.arange(n)/SR; f=440*2**((m-69)/12); x=sum(sg.sawtooth(2*np.pi*f*(1+c)*q+p) for c,p in((0,0),(.004,1.),(-.0045,2.2))); x=sg.sosfilt(sg.butter(2,[60,900],'bp',fs=SR,output='sos'),x); e=np.minimum(1,q/.05)*np.minimum(1,(d-q)/.12).clip(0); x=x/np.abs(x).max()*e*(1-mv*.5+mv*.5*np.sin(2*np.pi*9*q)); put(mu,x,t,db)
IN=[50,51,55,57,58,62,63,67,69,70,74]      # in-sen: D Eb G A Bb
def drive(t0,t1,bpm,db,riff=True,bass=True,seed=0):
    b=60/bpm/2; k=0; t=t0; pat=[1,0,0,1,0,0,1,0]; r=[5,4,3,4,2,3,1,2,5,7,6,5,4,3,4,2]
    while t<t1-.03:
        i=k%8
        if pat[i]: taiko(t,db+(2 if i==0 else 0),64 if i==0 else 78)
        else: rim(t,db-10)
        if i in(5,7): taiko(t,db-7,110,.35,.4)
        if riff: koto(t,IN[r[(k+seed)%16]]+12,db-5.5+(2 if i%4==0 else 0),.7,.35*(-1)**k)
        if bass and i%2==0: low(t,b*1.7,38+(1 if (k//8)%4==3 else 0),db-7)
        t+=b; k+=1
drive(.02,4.12,152,-13)
for t,m in((4.32,62),(4.9,58),(5.5,57),(6.1,55),(6.5,62),(7.1,63),(7.7,62),(8.24,57),(8.8,51)): koto(t,m+12,-15,2.4,.2); koto(t,m,-19,2.4,-.2)
low(4.3,4.8,38,-22,.0); taiko(4.32,-15); taiko(6.5,-17); taiko(8.24,-17)
low(9.2,1.85,26+12,-20,.8); [taiko(9.95+i*.55*.8**i,-19+i,58,.6,.05) for i in range(4)]
taiko(11.05,-7,54,1.4); taiko(11.08,-10,82,.8)
drive(13.05,17.3,160,-12,seed=4); drive(17.35,21.35,160,-11,seed=9); 
for i in range(9): taiko(21.45+i*.14,-14+i*.4,90+i*4,.3,.4)
taiko(22.74,-11,50,1.4)
for t,m in((24.0,62),(24.9,57),(25.75,51)): koto(t,m+12,-15,2.6,0.)
for i in range(18): taiko(26.38+1.15*(1-(1-i/18)**1.5),-19+i*.45,74+i*2,.28,.4)
taiko(27.62,-6,50,1.6)
for i,(t,c) in enumerate(((30.05,(50,57,62)),(30.75,(55,62,67)),(31.25,(57,62,69)))):
    for m in c: low(t,.95 if i<2 else .5,m,-21)
    koto(t,c[2]+12,-14,1.6); taiko(t,-16)
low(31.7,2.7,50,-25,1.); low(31.7,2.7,51,-27,1.)
for t,m in((34.5,74),(35.25,70),(35.42,69),(35.6,67),(35.85,62),(36.7,63),(37.1,62),(37.5,51)): koto(t,m,-15,1.0)
for t in(38.98,39.14,39.3,39.98,40.14,40.3): rim(t+.07,-13,760)
drive(41.1,T-.02,152,-13,seed=0)
# --- effects: every one has its cause on the page
for i in range(int(3.1/.333)):
    t=.05+i*.333; rec('footstep boot concrete' if 0 else 'brick_impact_debris_02',t,-21-(i%2)*2,.22,.1*(-1)**i,pitch=-3+(i%3)); 
for t in(.1,.75,1.5,2.2,2.8): rec('annihilation_debris_falling_rock_001',t,-17,1.4,-.4,k=0)
slam(1.4,-15,-.3); put(fx,np.sin(2*np.pi*3100*np.arange(int(.5*SR))/SR)*np.exp(-np.arange(int(.5*SR))/SR/.11),1.82,-27,.2)
swish(3.14,-13,.5,300,4500); rec('foley_soldier_gear_equipment_metal_cloth_heavy_movement_light_08',3.2,-15,.9); rec('rock debris',3.35,-18,1.4,-.4,k=2)
swish(4.32,-17,.3); rec('many_coins_12',4.7,-25,.5,.3); slam(6.5,-15,.3); slam(8.24,-15,-.3); rec('METLFric_Designed Metal Sword Sheath 04',8.3,-20,.5,-.2)
rec('EXPLDsgn_Explosion Rumble',10.0,-14,1.05,at='start',fin=.25,lp=500); rec('Rock_Impact_Slide_Various',9.98,-17,.7); rec('CREABeast_Creature Werewolf Growl Menacing',10.05,-15,1.0,at='start',pitch=-6,fin=.1)
rec('DESTRClpse_Massive Wall Collapsing',11.05,-13,1.9,at='start'); thud(11.05,-7,44,1.0)
rec('CREAMnstr_Designed Sea Beast Creature Pain Intense',11.35,-5,1.65,at='start',pitch=-4,fin=.02); rec('MonsterPack2_LargeMonster11_Roar03',11.38,-8,1.3,at='start',pitch=-7); 
swish(13.05,-15,.3); rec('FIREWhsh_Whoosh Fire Deep Growl Monster',13.45,-9,1.9); rec('Steampunk Weapons - Firestorm Flamer',13.4,-13,2.3,at='start',fin=.15); slam(13.9,-13,.3); rec('FIREBurn_Loop Elements',13.7,-17,3.6,at='start',fin=.2); rec('METLImpt_Metal Old File',14.05,-19,.3)
rec('FIREWhsh_Whoosh Fire Deep Growl Monster',16.0,-11,1.9,pitch=2); [rec('footstep_ice_crunchy_run_01',15.75+i*.29,-22,.25,pitch=-5) for i in range(5)]
slam(17.35,-14,-.3); rec('Sword Slide Swish',18.02,-10,.9); swish(18.05,-11,.42,400,5200); slam(19.2,-12,.4); rec('MonsterPack2_Monster10_Call09',19.25,-14,.9,at='start',pitch=-7); rec('SWSH_Sword Slash Impact V2',19.42,-13,.7)
rec('metal_hit_004',20.55,-6,.6); rec('METLRing' if 0 else 'Metal_Ringout_MKH8060_14',20.56,-9,.35,pitch=-3); thud(20.55,-9,58,.5); [put(fx,np.sin(2*np.pi*f*np.arange(int(.8*SR))/SR)*np.exp(-np.arange(int(.8*SR))/SR/.2),20.57,-22) for f in(2380,3510,5230)]
swish(21.62,-8,.4,250,4200,-.2); rec('Melee_Sword_Attack_04',21.7,-12,.8); rec('Dragon Tail 1',21.5,-13,1.1,at='start'); swish(22.3,-14,.5,300,3000,-.5)
rec('building_collapse_debris_falling_rock_rubble_glass_010',22.80,-9,1.5); thud(22.74,-9,46,.9); rec('Building_Collapse' if 0 else 'annihilation_debris_falling_rock_001',22.9,-12,1.4)
rec('Heartbeat,Sound Design,Pulse',23.75,-14,2.5,at='start',fin=.05); rec('METLImpt_Metal Old File',23.7,-17,.4); slam(25.2,-17,.3); rec('METLFric_Designed Metal Sword Sheath 04',25.6,-17,.5); put(fx,np.sin(2*np.pi*3100*np.arange(int(.6*SR))/SR)*np.exp(-np.arange(int(.6*SR))/SR/.13),25.75,-25)
swish(26.42,-10,.55,250,4000); rec('foley_soldier_gear_equipment_metal_cloth_heavy_movement_light_08',26.5,-14,.8); swish(27.15,-17,.6,200,1500)
rec('Sword Slide Swish',27.64,-5,.9); swish(27.66,-6,.35,700,8000); thud(27.64,-6,50,.8); rec('Rock_Impact_Slide_Various',27.86,-9,.8); rec('CREAMnstr_Designed Sea Beast Creature Pain Intense',27.95,-9,1.05,at='start',pitch=-2,start=.35)
swish(29.3,-14,.7,150,1400); rec('DESTRClpse_Massive Wall Collapsing',29.6,-7,1.8,at='start'); thud(29.58,-4,42,1.1); rec('many_coins_12',29.85,-15,.5,.3); rec('Coins',30.0,-19,.6,-.3,k=5)
rec('Creepy Door, Slow Creak_03',31.78,-11,1.25,at='start',fin=.02,pitch=-2); rec('Tin Lid Open',31.74,-16,.4); slam(32.86,-15,.2); rec('foley_soldier_gear_equipment_metal_cloth_heavy_movement_light_08',33.1,-19,.8)
[koto(33.62+i*.07,m,-15,.6,0,fx) for i,m in enumerate((74,80))]
rec('Encyclopedia Glossy Page Turn Muted',34.55,-11,.4); rec('Encyclopedia Glossy Page Turn Muted',34.95,-14,.4,pitch=3); rec('Paper,Tear',34.8,-19,.4)
for t,d in((35.2,.13),(35.36,.13),(35.55,.13)): put(fx,nz(.15,1200,6500,[0,1,.6,.9,0]),t,-20)
for i in range(12): put(fx,nz(.045,1500,7000,[0,1,.5,0]),35.8+i*.054,-24)
for i in range(14): put(fx,nz(.05,1500,7000,[0,1,.5,0]),36.68+i*.064,-24)
swish(38.38,-18,.3); slam(38.75,-17); rec('SingleDrip03',39.4,-13,.2); rec('CREABeast_Creature Werewolf Growl Menacing',39.95,-18,1.0,at='start',pitch=-7,fin=.1)
swish(41.1,-13,.3); 
for i in range(int(3.2/.333)): rec('brick_impact_debris_02',41.13+i*.333,-21-(i%2)*2,.22,.1*(-1)**i,pitch=-3+(i%3))
rec('MonsterPack2_LargeMonster11_Roar03',41.25,-9,1.3,at='start',pitch=-6); rec('CREAMnstr_Designed Sea Beast Creature Pain Intense',43.0,-11,1.2,at='start',pitch=-4,fin=.02)
for t in(41.4,42.1,42.8,43.4): rec('annihilation_debris_falling_rock_001',t,-17,1.2,-.4)
rec('Rock_Impact_Slide_Various',28.35,-14,.7,.4); rec('annihilation_debris_falling_rock_001',28.45,-12,.9,.3)      # the cut horn lands
rec('Mechanical Wave - Cardboard and Paper',37.95,-19,.4) ; koto(38.0,50,-15,1.2); koto(38.02,57,-17,1.2); koto(34.08,51,-14,1.2)
rec('CREABeast_Creature Werewolf Growl Menacing',40.35,-12,.75,at='start',pitch=-7,fin=.05)
low(26.4,1.2,38,-14,.7)
# --- mix
v,s=sf.read(M+'vo/narration.wav'); v=v if v.ndim==1 else v.mean(1); v=librosa.resample(v,orig_sr=s,target_sr=SR); v=np.pad(v,(0,max(0,N-len(v))))[:N]; v*=10**((-15.8-pyln.Meter(SR).integrated_loudness(v))/20)
# room on the score only
ir=rng.standard_normal((int(.9*SR),2))*np.exp(-np.arange(int(.9*SR))/SR/.18)[:,None]; ir=sg.sosfilt(sg.butter(2,[200,5000],'bp',fs=SR,output='sos'),ir,axis=0); ir/=np.sqrt((ir**2).sum(0)); mu+=.16*np.stack([sg.fftconvolve(mu[:,c],ir[:,c])[:len(mu)] for c in(0,1)],1); fx+=.07*np.stack([sg.fftconvolve(fx[:,c],ir[:,c])[:len(fx)] for c in(0,1)],1)
for b in(fx,mu): b[:SR//2]+=b[N:N+SR//2]*np.linspace(1,0,SR//2)[:,None]*.6      # tails carry over the loop
fx,mu=fx[:N],mu[:N]; e=np.sqrt(sg.fftconvolve(v**2,np.ones(int(.03*SR))/(.03*SR),'same').clip(0)); on=(e>e.max()*.05).astype(float); w=int(.24*SR); on=np.convolve(on,np.ones(w),'same').clip(0,1); a=np.hanning(int(.16*SR)); on=sg.fftconvolve(on,a/a.sum(),'same').clip(0,1)[:,None]
FXU,MUU,FXD,MUD=map(float,(sys.argv[1:] or ['-1','-4','-9.5','-11'])); 
mid=lambda x:x-.35*sg.sosfilt(sg.butter(2,[900,3800],'bp',fs=SR,output='sos'),x,axis=0)
bed=fx*10**((FXU*(1-on)+FXD*on)/20)*1+mu*10**((MUU*(1-on)+MUD*on)/20); bed=bed*(1-on)+mid(bed)*on
y=bed+v[:,None]
def lim(y,c):   # look-ahead limiter
    g=np.minimum(1,c/np.maximum(np.abs(y).max(1),1e-9)); from scipy.ndimage import minimum_filter1d; k=int(.004*SR); g=minimum_filter1d(g,2*k+1); h=np.hanning(2*k+1); g=np.convolve(np.pad(g,k,'edge'),h/h.sum(),'valid'); return y*g[:,None]
y=lim(y,.60); sf.write(M+'out/mix.wav',y,SR,subtype='PCM_24'); sf.write(M+'out/voice.wav',v,SR,subtype='PCM_24'); print('LUFS',round(pyln.Meter(SR).integrated_loudness(y),1),'peak',round(20*np.log10(np.abs(y).max()),1))

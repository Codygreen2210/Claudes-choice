exec(open('/root/vt/doc7/tools/sndlib.py').read())
w=lambda b,word,k=0:[x for x in WJ['words'] if x[3]==b and x[0].lower().strip('.,?!:')==word.lower()][k][1]
EB=lambda b:WJ['starts'][b][1]; SB=lambda b:WJ['starts'][b][0]; Q=CS['cue']; ed=lambda i:SH[i][1]; nm=lambda i:SH[i][2]
idx=lambda t:max(i for i in range(len(SH)) if SH[i][0]<=t+1e-3)
_l={}
def loop(q,t0,t1,db,pan=0,fin=.3,fout=.5,start=0.,**k): rec(q,t0,db,t1-t0,pan,at='start',fin=fin,fout=fout,start=start,**k)
# ---------- dots: a soft tone each time the turning line lights one up
for e in EV:
    if e['k']=='ping': ping(e['t'],(81 if e['cx']<.6 else 86)-int(5*e['r']),-25,.9,max(-.5,min(.5,e['p']*.6+(e['cx']-.5))))
    elif e['k']=='path': loop('colorpencil_6',e['t'],min(e['t']+3.4,T-1),-20,.2,.02,.2); 
    elif e['k']=='draw' and e['i'] in(1,2,3,4,5) and nm(e['shot'])=='sketch_warm' and SH[e['shot']][1]-SH[e['shot']][0]>10: rec(('colorpencil_6','ballpoint_pen_4','felt-tip_pencil_24')[e['i']%3],e['t'],-17,.9,-.3+.15*e['i'],at='start',fin=.02)
# ---------- places
F94S=('Jet,Fighter,CT-114,Tutor','Jet,Fighter,F-16,Fighting Falcon,Medium Distant')
prev=None
for i,(a,b,n) in enumerate(SH):
    d=b-a; pn=SH[i-1][2] if i else ''
    if n in('sketch_room','sketch_crowd'): loop('Room Tone Medium Computer Room Fans',a,b,-27,0,.12,.25,1.2*(i%3)); rec('MECHClik_USALightSwitch_On05',a+.05,-30,.2)
    if n in('sketch_scope','sketch_twin'): hum(a,b,-33,60)
    if n.startswith('reel') and not any(a-.05<=q[1] and q[2]<=b+.05 for q in WJ['film']): projector(a,b,-20 if 'un5' in n else -25)
    elif n.startswith('reel'): projector(a,b,-32)
    if n.startswith('photo'): clunk(a+.02)
    if n in('sketch_jets',): loop(F94S[0],a-.15,b+.1,-15,.1,.25,.5,.5+.7*(i%3))
    if n=='sketch_chase': loop(F94S[1],a-.1,b+.15,-18,-.05,.2,.5,1.0); loop('Jet,Fighter,F-16C',a,b,-26,0,.3,.4,2.,lp=1800)
    if n=='sketch_round': loop(F94S[0],a-.1,b+.1,-18,0,.2,.4,2.); hum(a,b,-27,74,[(0,.2),(1.4,1),(d,1)])
    if n=='sketch_out': loop('Jet,Fighter,F-16C',a-.1,b,-15,0,.2,.6,2.,lp=2600)
    if n=='sketch_dc4': loop('Boeing_B17_t2_Ext_Take_Off',a,b,-24,0,.3 if pn!=n else .05,.3,.2+.4*(i%3),lp=1500,pitch=-1)
    if n=='sketch_b25': loop('Boeing_B17_t2_Ext_Take_Off',a,b,-19,0,.3,.4,1.,lp=2600)
    if n=='sketch_roof': loop('Crickets 17',a,b,-29,-.2,.4,.4,1.); hum(a,b,-25,55,[(0,.3),(1.5,1),(d,.8)])
    if n=='sketch_tower': loop('Room Tone Light Household 2',a,b,-32,0,.2,.4)
    if n=='sketch_hill': 
        loop('Crickets quiet lime hill',a+.6,Q['eyes']-.05,-27,.1,.9,.12); steps(a+1.2,Q['eyes']+.5,1.75,-21,2)
# ---------- things that happen once
for k,s in enumerate(Q['s']): swish(s+.75,-17,1.3,500,3600,(-.3,.3,0)[k]); ping(s+.2,88+k,-24,1.6,(-.4,.4,0)[k])
swish(Q['mt']+.4,-19,.8,700,5000,.2); ping(Q['mt']+.1,91,-26,1.2,.3)
q=w('a2','bunch')-.2
rec('Transition Alien Sonar 03',Q['j9'],-24,1.2,.3,at='start'); swish(Q['j9']+.1,-22,.5,300,2400,.3)
u=np.arange(int(4.2*SR))/SR; x=np.sin(2*np.pi*np.cumsum(240+110*u)/SR)*np.minimum(1,u/.1)*np.minimum(1,(4.2-u)/.15)*(.6+.4*np.sin(2*np.pi*11*u)); put(fx,x,Q['run'],-28,.25); thud(Q['run']+4.,-15,60,.6); ping(Q['run']+4.,93,-20,1.6,.3)
for t in(Q['jump'][0],): swish(t+.15,-22,.4,300,2400,.3)
ping(Q['jump'][1],90,-17,1.6,-.1)
rec('COMTelph_Antique Telephone Pick Up',w('a5','calls')-.1,-17,1.6,-.2,at='start'); rec('COMTelph_Antique Telephone Rotary Dial',w('a10','keeps')-.1,-18,2.2,.2,at='start')
i=idx(w('b11','Tuesday')); 
for r in(0,1.): # an old bell phone
    n=int(.85*SR); u=np.arange(n)/SR; tr=(.5+.5*np.sign(np.sin(2*np.pi*20*u))); x=sum(a_*np.sin(2*np.pi*f_*u) for f_,a_ in((1250,1),(1580,.8),(2900,.35),(4100,.15)))*(.35+.65*tr)*np.minimum(1,u/.004)*np.minimum(1,(.85-u)/.25); put(fx,x/np.abs(x).max(),w('b11','rings') if 0 else w('b11','Tuesday')+.55+r*1.05,-22-3*r,.15); put(wet,x/np.abs(x).max(),w('b11','Tuesday')+.55+r*1.05,-34,.1)
for k in range(4): t=Q['out']+.9+.42*k; swish(t,-24,.3,200,1800,(-.4,-.15,.1,.35)[k]); ping(t-.05,(79,76,74,69)[k],-20,1.3,(-.4,-.15,.1,.35)[k])
# ---------- music, by stretches. quiet under the talk, and out of the way for the old film and the big silences
fl={q[0]:q for q in WJ['film']}
def mu_(t0,t1,mood,prog,bar,db=0): bed(t0,t1,mood,prog,bar,db)
A=lambda i:SH[i][0]
mu_(0,SB('cold2')-.3,'mystery',P4,2.6,1); mu_(SB('cold2')-.2,SB('cold3')-.4,'pulse',(Dm,Eb),2.3,1); c3_=SB('cold3')-.25; c4_=SB('cold4')-.2; boom(c3_,-16); mu_(c3_,c4_-.1,'drive',(Dm,Eb,A7),2.3,-1); mu_(fl['@A'][2]+.4,Q['tm']-.1,'mystery',(Dm,A7),2.6,1); mu_(c4_,fl['@A'][1]-.5,'pulse',(Dm,Eb),2.2,1)
tm=Q['tm']; mu_(tm,tm+1.4,'mystery',(Dm,),2.,-2); swell(tm+1.55,1.3,-16); boom(tm+1.55,-8.5); rec('MECHClik_USALightSwitch_On05',tm+1.5,-12,.2)
for t,m in((2.0,74),(2.45,69),(2.9,65),(3.35,64),(4.2,62),(5.1,57)): piano(tm+t,m,-16.5,3.4)
pad(tm+1.6,tm+6.7,Dm,-19)
a=lambda b:SB(b)-.25
mu_(a('a0'),w('a0','within')-.3,'light',P3,2.7,1); mu_(w('a0','within')-.2,a('a1')-.2,'pulse',P2,2.6,1); mu_(a('a1'),a('a2')-.2,'light',(F,C,Dm,A7),2.6,1); mu_(a('a2'),a('a3')-.1,'mystery',(Dm,Eb),2.5,1); mu_(a('a3'),a('a4')-.1,'pulse',P2,2.5,.5); mu_(a('a4'),a('a5')-.1,'mystery',P1,2.75,1); mu_(a('a5'),A(29) if 0 else SB('a6')-.3,'pulse',(Dm,Eb),2.5,1)
mu_(SB('a6')-.25,Q['run']-.1,'mystery',(Dm,),1.6,0); mu_(Q['run']+4.2,EB('a6')+1.3,'pulse',P4,2.5,1); mu_(a('a7'),a('a8')-.1,'mystery',(Dm,Eb,Dm,A7),2.7,1); mu_(a('a8'),EB('a8')+.2,'pulse',P1,2.6,1); mu_(a('a9'),a('a10')-.2,'mystery',(Dm,Eb),2.8,1); mu_(a('a10'),EB('a10')+.2,'light',P2,2.6,1.5); mu_(a('a11')-.5,EB('a11')+.2,'sad',(Dm,Bb,F,A7),2.8,1)
def bumper(i):
    t,e=SH[i][:2]; rec('WHSH_Whoosh Low 07',t+.5,-18,1.4); swell(t+1.0,.9,-21); boom(t+1.1,-13 if i!=BU[-1] else -17); [piano(t+1.1+.42*j,m,-18,3.) for j,m in enumerate((74,69,65))]; pad(t+1.1,e-.3,Dm,-21,600,.1,.6)
BU=[i for i,(x,y,n) in enumerate(SH) if n=='desk' and any(abs(x-(EB(k)+g))<.12 for k,g in(('a11',.45),('b11',.5),('c11',.55)))]; print('bumpers',BU); [bumper(i) for i in BU]
mu_(a('r1'),a('r2')-.1,'light',P3,2.5,1.5); mu_(a('r2'),a('r3')-.2,'light',P2,2.6,1.5); mu_(a('r3'),a('b1')-.2,'mystery',(Dm,Eb),2.,1.5); mu_(a('b1'),a('b3')-.1,'pulse',P1,2.6,1); mu_(a('b3'),a('b4')-.1,'mystery',P4,2.6,1); mu_(a('b4'),a('b5')-.1,'drive',(Dm,Eb,Gm,A7),2.6,-1); mu_(a('b5'),EB('b5')+1.,'light',(Dm,A7),2.4,1); mu_(a('b6')-.1,w('b6','see')+.6,'drive',(Dm,Eb,Gm,A7),2.3,-1); mu_(a('b7'),EB('b7')+.2,'mystery',(Dm,Eb),2.4,1); mu_(a('b8'),EB('b8')+.4,'drive',(Dm,Eb,Gm,A7),2.4,-1)
mu_(a('b9'),w('b9',"They're")-.4,'pulse',(Dm,Eb),2.5,1); pad(w('b9',"They're")-.3,w('b9','looked')-.2,(38,45,51),-20,520,.4,.8); boom(w('b9','looked')-.05,-17); mu_(a('b10'),w('b10','Lights')-.3,'mystery',(Dm,),1.6,0)
mu_(a('b11'),w('b11','White')-.3,'pulse',P1,2.6,1); boom(w('b11','White')-.05,-16); mu_(w('b11','White')+.1,EB('b11')+.2,'sad',(Bb,A7),2.7,1)
mu_(a('c1'),fl['@B'][1]-.5,'pulse',P2,2.6,1); mu_(fl['@B'][2]+.4,fl['@C'][1]-.5,'mystery',(Dm,Eb),2.7,.5); mu_(fl['@C'][2]+.5,a('c4')-.1,'light',P3,2.7,1.5); mu_(a('c4'),a('c5')-.1,'pulse',P2,2.6,.5); mu_(a('c5'),a('c6')-.1,'light',(F,C,Dm,A7),2.6,1.5); mu_(a('c6'),EB('c6')+2.6,'light',P2,2.6,1.5); mu_(a('c7'),a('c9')-.1,'mystery',P4,2.75,1); mu_(a('c9'),a('c10')-.1,'pulse',(Dm,Eb,A7),2.6,1); mu_(a('c10'),fl['@E'][1]-.5,'mystery',(Dm,A7),2.6,1); mu_(fl['@E'][2]+.6,EB('c11')+.4,'mystery',(Dm,),2.4,1)
mu_(a('d1'),a('d2')-.1,'sad',(Dm,Bb,F,A7),2.7,1); mu_(a('d2'),a('d3')-.2,'sad',(Bb,F,Gm,A7,Dm),2.7,1); mu_(a('d3'),EB('d3')+1.,'mystery',P4,2.9,1); mu_(a('d4')-.1,w('d4','or')-.2,'pulse',(Dm,A7),2.,1); te=EB('d4')+.15; boom(te,-15); [piano(te+.5*j,m,-17,2.6) for j,m in enumerate((74,69,65))]; pad(w('d4','or')-.1,Q['R2']-.1,Dm,-20,700,.3,.5)
ey=Q['eyes']; mu_(a('next')+.2,ey-.2,'mystery',(Dm,Eb),2.6,1); swell(ey,1.4,-20); boom(ey+.02,-18); Rr=Q['roar']; pad(ey+.1,Rr+.1,(38,45,51),-18,520,.2,.3)
rec('MONSTER Yeti breathe 05',ey+.15,-27,Rr-ey,.1,-5,at='start',fin=.2,fout=.2,lp=1800)          # breathing under the last words
swell(Rr-.02,.5,-20); boom(Rr+.03,-9)                                                            # then he rears up
rec('Large Beast - Taunt2Stun03',Rr,-5,2.7,0,-4,at='start',fin=.01,fout=.5); rec('DRY_T-Rex_roar_03',Rr+.04,-7,2.0,.12,-7,at='start',fin=.01,fout=.5); rec('Monster Growls 4',Rr+.1,-11,2.5,-.12,-3,at='start',fin=.05,fout=.4); rec('snake_hiss_03',Rr+.25,-15,1.9,.2,-5,at='start',fin=.08,fout=.4)
boom(Rr+2.62,-10); rec('MECHClik_USALightSwitch_On05',Rr+2.6,-12,.25)                             # cut to black
# ---------- the general's own voice: 1952 film sound, hiss cut, level matched
g,s=sf.read(D+'raw/s48.wav'); g=g if g.ndim==1 else g.mean(1); g=sg.sosfilt(sg.butter(4,[110,5200],'bp',fs=s,output='sos'),g)
ST_=lambda z:sg.stft(z.astype(np.float32),s,nperseg=2048,noverlap=1536)[2]
no=np.abs(ST_(g[int(255*s):int(262*s)])).mean(1)[:,None]
def clean(z): X=ST_(z); G=np.clip(1-1.7*(no/np.maximum(np.abs(X),1e-9)),.10,1); G=sg.convolve2d(G,np.ones((3,5))/15,'same','symm'); return sg.istft(X*G,s,nperseg=2048,noverlap=1536)[1][:len(z)]
flm=np.zeros(N+SR*8,np.float32)
for n_,a0,b0,i0,o0 in WJ['film']:
    y=clean(g[int((i0-.10)*s):int((o0+.22)*s)]); y*=10**((-15.8-pyln.Meter(s).integrated_loudness(y))/20); m=int(.08*s); y[:m]*=np.linspace(0,1,m); y[-2*m:]*=np.linspace(1,0,2*m); c=.5; y=np.where(np.abs(y)>c*.6,np.sign(y)*(c*.6+(c*.4)*np.tanh((np.abs(y)-c*.6)/(c*.4))),y); i=int((a0-.10)*SR); flm[i:i+len(y)]+=y
finish([(0,1),(T-.6,1),(T-.45,0),(T,0)])
v=np.load(D+'out/v.npy').astype(float); v+=flm[:N]; np.save(D+'out/v.npy',v.astype(np.float32)); print('sound ok')

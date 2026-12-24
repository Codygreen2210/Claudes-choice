exec(open('/root/vt/doc3/tools/sndlib.py').read())
ed=lambda i:SH[i][1]; EN=lambda b:WJ['starts'][b][1]
def ch(i0,i1,mood,prog,bar,db=0): bed(A_(i0),ed(i1),mood,prog,bar,db)
SHOT=next(e['src'] for e in L.items if 'Take 1 - 3m Behind Left' in e['src'])
def gun(t,db,pan=.1): rec(SHOT,t,db,2.4,pan,-3,fout=1.6,lp=3000); thud(t,db-3,50,.5)
ins=lambda t0,t1,db:None
# ---------- score
stu=w('cold1','stands')
bed(0,A_(1),'pulse',(Dm,Eb),2.3,1); bed(A_(1),stu-.1,'mystery',(Dm,Eb),2.6,1); swell(stu-.05,1.4,-18); boom(stu,-18); bed(stu,ed(1),'drive',(Dm,Eb,A7),2.35,0)
bed(A_(2),ed(3),'mystery',P4,2.4,1); bed(A_(4),ed(5),'pulse',(Dm,Bb,A7),2.6,1); swell(w('cold4','And'),1.2,-19); boom(w('cold4','And')+.4,-13); bed(w('cold4','And')+.4,ed(6),'drive',(Dm,Eb),1.75,1)
t7=A_(7); swell(t7+.35,.9,-17); boom(t7+.35,-9)
for t,m in((t7+.8,74),(t7+1.25,69),(t7+1.7,65),(t7+2.15,64)): piano(t,m,-17,3.4)
pad(t7+.4,ed(7)+.2,Dm,-19)
ch(9,14,'light',P3,2.5,1); ch(15,16,'light',(F,C,Dm,A7),2.4,1.5); ch(17,20,'pulse',P1,2.65,1)
ch(22,25,'pulse',P2,2.35,1); ch(26,28,'mystery',P4,2.45,1); bed(A_(29),ed(30),'drive',(Dm,Eb,Gm,A7),2.45,-1); ch(31,31,'mystery',(Dm,A7),1.7,1); bed(A_(32),ed(34),'drive',(Dm,Eb),2.0,1); ch(35,37,'sad',(Dm,Bb,A7),3.1,1)
ch(39,39,'mystery',(Dm,Eb,Gm,A7),2.85,1); ch(40,41,'pulse',P1,2.7,1); ch(42,44,'pulse',(Dm,Eb,Bb,A7),2.9,1); ch(45,46,'light',(Dm,A7,Bb,A7),2.6,1.5)
ch(48,50,'light',(Dm,Bb,F,A7),2.5,1.5); ch(51,51,'mystery',(Dm,A7),2.9,1); ch(52,53,'mystery',(Dm,Eb,A7),2.2,1); bed(A_(54),ed(56),'drive',(Dm,Eb,A7),2.5,0); ch(57,57,'mystery',(Dm,),2.8,1); ch(58,60,'light',P2,3.1,1.5)
ch(62,64,'sad',(Dm,Bb,Gm,A7),2.46,1); ch(65,65,'pulse',(Dm,),1.8,1); g0=w('film2','And')-.1; bed(A_(66),g0,'mystery',(Dm,Eb),2.5,1); bed(g0,w('film2','gone')+.1,'drive',(Dm,Eb,A7),2.0,0); pad(w('film2','gone')+.2,ed(66)+.2,(38,45),-22,420,.3,.6); ch(67,69,'pulse',P2,2.6,1); ch(70,70,'mystery',(Dm,Bb,A7),2.1,1)
ch(72,74,'pulse',P1,2.95,1); b2_=w('shoe2','And'); bed(A_(75),b2_-.1,'mystery',(Dm,),2.4,1); swell(b2_,1.2,-18); boom(b2_+.35,-12); bed(b2_+.35,ed(76),'drive',(Dm,Eb,A7),2.3,0); ch(77,78,'pulse',P2,2.5,1); ch(79,80,'mystery',(Dm,A7),2.5,1)
ch(82,85,'pulse',P4,2.55,1); ch(86,86,'mystery',(Dm,A7),1.9,1); ch(87,88,'light',(Dm,Bb,A7),3.2,1.5); ch(89,91,'pulse',P1,2.6,1); ch(92,92,'drive',(Dm,A7),1.56,-1); ch(93,94,'light',P3,2.3,1.5); ch(95,97,'sad',(Dm,Bb,F,A7),3.05,1)
ch(98,98,'mystery',(Dm,Bb,A7),2.4,1); bed(A_(99),ed(103)-.3,'sad',(Dm,Bb,F,A7,Dm),2.9,1); te=w('end3','This')-.15; bed(A_(104),te-.2,'pulse',(Dm,A7),1.5,1); swell(te,1.,-20); boom(te,-15); pad(te,T-.9,Dm,-19,700,.5,.4)
for j,m in enumerate((74,69,65,64,62,57,50)): piano(te+.65*j,m,-16,min(4,max(.3,T-te-.65*j-.1)))
# ---------- boards, slides
BI=[8,21,38,47,61,71,81]
for i,s in enumerate(BI):
    t,e=SH[s]; d=e-t; rec('WHSH_Whoosh Low 07',t+d*.35,-17,min(1.6,d*.8))
    if i: rec('Whoosh_Source_Rope_03',t+.3,-20,.9,.2); rec('medium_wooden_pieces_on_cardboard_7',t+.25+d*.55,-13,.3); thud(t+.25+d*.55,-20,110,.14)
    h=t+(d*.62 if i else .55); boom(h,-14.5); swell(h,min(1.1,d*.35),-22); [piano(h+.45*j,m,-19,3.5) for j,m in enumerate((74,69,65))]
for i in(4,5,9,11,12,13,16,18,20,23,27,28,31,35,44,50,63,64,70,72,73,74,82,87,89,94,97): clunk(A_(i))
for j,i in enumerate((15,17,19,42,53,58,62,69,77,79,85,91,93,95)): rec(PAP[(j*5+1)%6],A_(i)+.12,-18,.8,.2*(-1)**j)
# ---------- the walk in
steps(0,A_(1),1.37,-12,2); rec('Gentle Tree Creaks',1.2,-20,2.6,.4,at='start',start=1.); steps(A_(25),ed(25),1.37,-12,2); steps(A_(100),ed(100),1.37,-13,2)
# on all fours, then up
a=A_(1); yeti('sniff 04',a+.25,-15,3.4,-.2); squelch(a+.9,-18); squelch(a+2.5,-19)
yeti('groan 21',EN('cold1')-.12,-10,3.0,0,-4); [rec(STP[3],stu+.2+.35*k,-16-k,.5,.2*(-1)**k) for k in range(4)]; mudstep(stu+.9,-15); mudstep(stu+1.7,-13)
tt=w('cold2','turns'); [mudstep(tt+x,-12,.2*(-1)**k) for k,x in enumerate((.35,.95,1.6))]; yeti('breathe 05',w('cold2','looks')-.2,-11,3.4,0,-4); thud(w('cold2','yellow'),-14,44,1.)
# lantern boat, plaster, reel
for i,o in((2,0),(103,.6)): rec('ayak,paddle,calm',A_(i)+.2,-18,min(3.6,ed(i)-A_(i)-.3),.2,at='start',fin=.3,fout=.8,start=1.); rec('Wood_Creak_Basket',A_(i)+.6,-19,1.6,.3,at='start',lp=4500)
for i in(3,41): d=ed(i)-A_(i); rec('Water_Pouring_02',A_(i)+.15,-14,d-.3,.05,at='start',fin=.1,fout=.4,lp=5200,pitch=-2)
rec('Water_Pouring_02',A_(45)+.1,-19,1.,.05,at='start',lp=4000); squelch(A_(45)+.7,-17)
for i in(4,63): projector(A_(i)+.1,ed(i)-.1,-19)
# the shoe
def shoefx(i,turn): thud(A_(i)+.1,-16,90,.25); rec('Wood_Creak_Basket',A_(i)+.3,-19,1.,.2,at='start',lp=4500); swish(turn+.6,-14,1.1,250,2600,.2); rec('heavy hit',turn+1.5,-15,.4)
shoefx(6,w('cold4','And')); shoefx(75,w('shoe2','And')); 
for wd in('Three','claws','plastic'): thud(w('shoe2',wd)-.05,-17,80,.25)
swish(A_(86)+.8,-19,1.2,200,1800)
rec('MECHClik_USALightSwitch_On05',t7+.31,-10,.2)
# the swamp
rec('snake_hiss_03',A_(12)+.15,-15,1.2,-.2,pitch=-5); rec('Piggy bestial',A_(13)+.05,-17,1.3,.2,at='start',pitch=2); paddle(*SH[14],.4,-12); rec('ayak,paddle,calm',A_(14),-15,ed(14)-A_(14),0,at='start',fin=.05,start=.5)
for k in range(5): n=int(1.1*SR); q=np.arange(n)/SR; f0=205+14*k; x=sg.sawtooth(2*np.pi*np.cumsum(f0*(1+.05*np.sin(2*np.pi*1.7*q+k)))/SR)*np.hanning(n); put(fx,bp(x,180,2600)/3,A_(15)+.5+.8*k,-17,.6*math.sin(k*2.))
# plane, boat, on foot
rec('Single-Engine,Medium Distant',A_(22)+.05,-13,ed(22)-A_(22)-.05,-.2,at='start',fin=.4,fout=.6,start=1.,lp=5000)
paddle(*SH[24],4.2,-11); rec('ayak,paddle,calm',A_(24),-14,ed(24)-A_(24),0,at='start',fin=.05,start=2.5)
yeti('sniff 04',A_(26)+.3,-13,1.7,-.2); squelch(A_(26)+1.1,-17)
rec('Piggy bestial',w('stood2','big')-.1,-17,1.4,.2,at='start',pitch=1); rec('bear_pain_hurt',w('stood2','bear')-.1,-15,1.1,-.2,at='start',pitch=-3)
yeti('groan 21',A_(29)+.3,-10,2.1,0,-4,0); [mudstep(A_(29)+x,-12) for x in(.8,1.4,1.9)]; yeti('breathe 05',A_(30)+.1,-13,6.8,0,-4)
for wd in('Seven','gray','yellow','smell'): thud(w('stood3',wd)-.15,-17,75,.3)
yeti('grumble 02',A_(32)+.1,-9,.9,0,-4); yeti('breathe 05',A_(33),-13,.95,-.5,-5)
for k in range(9):
    x=A_(34)+.62+k*.70/ (1+.05*k)
    if x<ed(34)-.05: mudstep(x,-8-k*.7,.1+.08*k)
for k in range(5): rec(STP[3],A_(34)+.8+.27*k,-9-k,.5,.2+.12*k); 
rec('THUN_InsJ_Thunder_Distant_01_EQ',A_(36)-.3,-13,3.6,0,fout=1.4); rec('rain_steady rain_forest',A_(36)+.1,-15,ed(36)-A_(36)-.1,0,at='start',fin=.4,fout=.3,lp=7500)
# the boar and the tracks
squelch(A_(39)+1.2,-17); steps(A_(39)+.1,A_(39)+1.4,1.3,-15,1); rec('Gentle Tree Creaks',A_(39)+3.,-21,3.,-.3,at='start',start=3.); squelch(w('tracks1','tracks')-.1,-15); thud(w('tracks1','cut'),-15,60,.4)
rec('snake_hiss_03',w('tracks3','alligator')-.1,-15,1.3,.2,pitch=-6)
# television
rec('MECHClik_USALightSwitch_On05',A_(49)+.05,-10,.2); rec('Radio Static 9',A_(49)+.08,-19,.6,0,at='start',fout=.4); swish(w('mania1','In')-.2,-17,.5)
# tree blind
rec('goat_call_03',A_(51)+.5,-14,.6,-.4); rec('goat_call_03',w('mania2','bait')+.05,-15,.6,-.4,pitch=-1); rec('Wood_Creak_Basket',w('mania2','tree')-.1,-15,1.4,.4,at='start',lp=5000); rec('goat_call_03',A_(65)+.7,-16,.6,-.4)
# camp
for i in(52,54,56,57): crackle(*SH[i],-19)
x=w('mania3','eyes'); ping(x-.05,50,-15,2.2,.1); yeti('breathe 05',x+.1,-16,2.4,.1,-5,lp=2600); steps(A_(54)+1.2,ed(54),1.55,-12,1)
for s_ in(11.6,12.35): t=w('mania3','shots')-.1+(s_-11.55); (gun(t,-7) if t<ed(56)-.05 else None)
thud(w('mania3','scared'),-15,46,.8)
# 32 cards
T0=w('mania4','thirty')-1.5
for k in range(32): rec(PAP[5],T0+1.9*(k+1)/32,-21+rng.uniform(-2,1),.14,.5*math.sin(k)); 
rec('heavy hit',w('mania4','stories')-.2,-13,.4)
# the film
for i in(66,67,68): projector(*SH[i],-18)
rec('MECHLtch_Click Deep Mechanism Latch',A_(66)+.03,-11,.25)
s0=w('film2','something'); d_=(w('film2','gone')-s0)/7
for k in range(7): thud(s0+d_*k,-15,62,.3); rec('CLOCKTick_Crooked Antique Clock',s0+d_*k,-17,.2)
thud(w('film2','gone')+.05,-12,42,1.2)
rec('heavy hit',w('film3','Bigsuit'),-14,.4)
# mud print
def stompfx(t,db=-7): mudstep(t,db); squelch(t+.05,db-4,.8); thud(t,db-2,46,.7); [rec('mud_splat_heavy_03',t+.12+.1*k,db-10,.3,.3*(-1)**k,3) for k in range(3)]
stompfx(w('shoe2','step')+.15); squelch(w('shoe2','mud')+.75,-10,1.2)
squelch(A_(84)+.4,-11,1.3); stompfx(A_(101)+1.15,-9)
thud(w('shoe4','hoax'),-12,50,.7)
# gator, creature, last boat
rec('snake_hiss_03',A_(89)+.2,-16,1.3,-.2,pitch=-6)
for i in range(3): ping(A_(90)+.8+.5*i,76+2*i,-19,.7)
yeti('groan 21',w('left3','stand')-.1,-10,2.6,0,-4); mudstep(w('left3','stand')+.5,-12)
yeti('sniff 04',A_(99)+.1,-14,1.2); yeti('groan 21',A_(99)+.9,-12,1.3,0,-4); yeti('breathe 05',A_(102)+.05,-11,3.1,0,-4)
x=w('end2','trying')-.2; ping(x+.4,50,-14,2.6,-.3); yeti('breathe 05',x+.7,-15,2.6,-.4,-5,lp=2400)
rec('MECHClik_USALightSwitch_On05',T-.95,-8,.25); thud(T-.94,-17,70,.3)
finish([(0,1),(T-1.0,1),(T-.85,0),(T,0)])

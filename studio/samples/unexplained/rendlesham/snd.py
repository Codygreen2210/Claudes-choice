exec(open('/root/vt/doc2/tools/sndlib.py').read())
# ---------- score
ed=lambda i:SH[i][1]
bed(0,14.2,'drive',P4,2.6); bed(14.2,23.95,'pulse',P1,2.45); bed(23.95,31.55,'drive',(Dm,Eb,A7),2.5); bed(31.55,39.7,'drive',(Dm,Eb,Gm,A7),2.05); swell(40.17,1.5,-17); boom(40.17,-9)
for t,m in((40.8,74),(41.3,69),(41.8,65),(42.3,64)): piano(t,m,-17,4)
pad(40.2,43.6,Dm,-19)
def ch(i0,i1,mood,prog,bar,db=0): bed(A_(i0),ed(i1),mood,prog,bar,db)
ch(15,17,'light',P3,2.55,1); ch(18,19,'pulse',P2,2.6,1); ch(20,21,'mystery',P4,2.7,1); ch(22,22,'drive',(Dm,Eb),2.6,1); ch(23,24,'pulse',P1,2.3,1)
ch(26,26,'mystery',(Dm,),2.2,1); bed(A_(27),A_(27)+4.0,'pulse',(Dm,Eb),2.0,0); bed(A_(27)+4.0,ed(27),'drive',(Dm,Eb,A7),1.85,2); ch(28,29,'mystery',P4,2.8,1); ch(30,32,'pulse',P2,2.6,1); ch(33,34,'mystery',(Dm,Bb,A7),2.75,1)
ch(36,37,'pulse',P1,2.65,1); ch(38,39,'light',P2,2.45,1.5)
ch(41,44,'pulse',P1,2.7,1); ch(45,46,'light',(Dm,Bb,A7,Dm),2.9,1.5); ch(47,47,'mystery',P4,2.4); 
bed(A_(49),ed(49),'mystery',(Dm,Eb,Gm,A7),2.6,1); bed(A_(50),A_(50)+16.9,'pulse',P4,2.42,1); swell(A_(50)+17.0,1.6,-19); boom(A_(50)+17.05,-15); pad(A_(50)+17,ed(50),Eb,-19,900,.3,.8); ch(51,51,'mystery',(Dm,A7),3.2,1)
ch(53,54,'pulse',P1,2.55,1); ch(55,57,'drive',P1,2.45,-1)
ch(59,62,'pulse',P2,2.45,1); ch(63,67,'mystery',P3,2.9,1); ch(68,68,'pulse',(Dm,A7),2.5,1); pad(A_(69),ed(69),(38,45),-22,420,.5,.8); ch(70,70,'mystery',P3,2.55,1); ch(71,72,'light',P1,2.25,1.5)
ch(73,76,'mystery',P4,2.85,1); 
ch(78,81,'pulse',P2,2.6,1); ch(82,82,'mystery',P4,2.6,1)
ch(83,90,'sad',(Dm,Bb,F,C,Gm,Dm,A7,Dm),2.97,1); bed(A_(91),w('end3','This')-.2,'pulse',(Dm,A7),1.6,1)
te=w('end3','This')-.15; swell(te,1.,-20); boom(te,-15); pad(te,T-.9,Dm,-19,700,.5,.4)
for j,m in enumerate((74,69,65,64,62,57,50)): piano(te+.65*j,m,-16,min(4,max(.3,T-te-.65*j-.1)))
# ---------- boards, slides, pages
BT=[13+0]; BI=[14,25,35,40,52,58,77]
for i,s in enumerate(BI):
    t,e=SH[s]; d=e-t; rec('WHSH_Whoosh Low 07',t+d*.35,-17,min(1.6,d*.8))
    if i: rec('Whoosh_Source_Rope_03',t+.3,-20,.9,.2); rec('medium_wooden_pieces_on_cardboard_7',t+.25+d*.55,-13,.3); thud(t+.25+d*.55,-20,110,.14)
    h=t+(d*.62 if i else .55); boom(h,-14.5); swell(h,min(1.1,d*.35),-22); [piano(h+.45*j,m,-19,3.5) for j,m in enumerate((74,69,65))]
for i in(3,5,11,15,16,18,19,20,21,34,37,39,42,47,51,57,64,66,71,73,82,83,84,85,86,87,88,90): clunk(A_(i))
for j,i in enumerate((10,17,28,53,55,56,65)): rec(PAP[(j*5+1)%6],A_(i)+.12,-18,.8,.2*(-1)**j)
# ---------- things in the pictures
for i in(3,11): rclick(A_(i)+.25); tapeh(A_(i)+.3,SH[i][1]-A_(i)-.35)
rec('MECHClik_USALightSwitch_On05',40.12,-10,.2)
rec('METAL CHAIN Old Barn',14.35,-20,1.5,.2); rec('Metal Gate Spring Latch',75.1,-21,1.2,-.2); rec('METAL CHAIN Old Barn',76.4,-21,1.6,.2)
rec('Jet,Fighter,F-22,Raptor,By,Slow',A_(18)+1.2,-15,5.,fin=.2,fout=1.4,lp=6500); rec('AEROHeli_InsJ_Helicopter_Flyby_Close_03',A_(19)+.05,-16,4.9,at='start',fin=.25,fout=1.2)
rec('Jet,Fighter,F-22,Raptor,By,Slow',5.0,-19,2.3,fin=.1,fout=.6,lp=5000)
# red light walks
def winkfx(t0,t1,off,db=-13,torch=True):
    steps(t0,t1,1.08,db); L=[]; q=0.
    for t in np.arange(0,t1-t0,.05): L.append((t,.10+max(0,math.sin((t+off)*2.6+.6))**.7))
    hum(t0,t1,-21,58,L,.05)
    t=t0-off
    while t<t1:
        pk=t+(math.pi/2-.6)/2.6; t+=2*math.pi/2.6
        if t0+.1<pk<t1-.1: ping(pk,62,-22,1.3,.15)
winkfx(0,4.7,0); winkfx(11.35,14.2,5.3); winkfx(19.6,23.95,9.); winkfx(*SH[49],.2); winkfx(*SH[63],2.2)
thud(.03,-13,44,1.2)
for i,o in((2,.2),(6,2.8),(24,.4),(44,1.),(76,.2)): steps(*SH[i],1.46,-13,2 if i!=2 else 3)
steps(*SH[8],2.93,-10,3); hum(*SH[8],-20,74,[(t,.55+.45*math.sin(t*9)) for t in np.arange(0,5,.05)],.08); swish(23.95,-14,.6,300,2600)
# it comes down
for i,o,d in((22,0,5.28),(60,.4,3.07)):
    t=A_(i); hum(t,t+d,-15,88,[(0,.5),(4.6-o,1.),(5.2-o,.5)],.12); rec('AEROJet_Unidentified Encounter',t,-19,min(d,4.8-o),at='start',fin=.2,fout=.8,lp=3500)
# the woods light up, the animals, the ground
t=A_(27); steps(t,t+4.0,2.23,-11,3); steps(t+4.2,t+7.7,.83,-14,3); thud(t+4.0,-10,40,1.6); boom(t+4.0,-16); rec('ELECMisc_Impact Electric Tonal Deep',t+4.0,-15,1.8); hum(t+4.0,ed(27),-15,55,[(0,1.),(1.5,.65),(3.8,.6),(4.1,1.),(5.5,.7)],.10)
rec('VO_001_Female_Scream_High_03',t+2.35,-25,1.2,-.5,lp=1500,hp=350); rec('Lamps.wav',t+5.4,-21,2.6,.5,at='start',lp=4500); rec('goat_call_03',t+6.1,-21,1.2,-.5,lp=4500); rec('ANMLHors_Horse, Quarter Horse, Mare, Snort_Uberduo_HORS_Stereo',t+6.7,-20,1.2,.4); rec('Dog_small_far_barking_echo',t+5.9,-22,3.,-.4,at='start')
for k in range(3): x=t+8.15+.14*k; rec('Hand-to-Hand Combat - Body Hits - Body Slam Floor',x,-10-k,.4,.25*(k-1),-4); rec('leaves_pile_pick_up_04',x+.05,-15,.6,.25*(k-1))
# the thing between the trees
for i,o in((9,2.),(29,0.)):
    a,b=SH[i]; q=np.arange(0,b-a,.05); f=lambda t:(1-max(0,min(1,(t+o-16.3)/.9))); hum(a,b,-15,52,[(t,(.45+.55*max(0,math.sin((t+o)*3.4))**2)*f(t)) for t in q],.06)
    k=0
    while True:
        p=(math.pi/2+2*math.pi*k)/3.4-o; k+=1
        if p>b-a or p+o>16: break
        if p>0: ping(a+p,57,-23,1.2,.1)
a=A_(29); steps(a+1.2,a+5.6,.83,-16); rec('AEROJet_Unidentified Encounter',a+13.3,-14,3.2,.3,at='start',fin=.4,fout=1.,lp=4500); swish(a+14.6,-13,1.8,200,2200,.4)
# lighthouse flashes
for i,o,ln in((33,.1,6.47),(67,2.2,3.01)):
    a,b=SH[i]; steps(a,b,1.34,-15,2)
    for k in range(3):
        x=a+(1.4+5*k)-o
        if a<x<b: swish(x,-14,.7,250,2400); ping(x,69,-20,1.6)
for k in range(2):
    x=A_(65)+(-1.1)+5*k
    if A_(65)<x<ed(65): ping(x,69,-22,1.4,.3)
# holes and the meter
a,b=SH[46]; tm=w('tape2','needle')+.55; geig(w('tape2','meter')-.15,b-.05,lambda t:5+26*math.exp(-((t-tm)/.42)**2),-15); steps(a,a+1.5,1.2,-16); 
# farm animals start again, then stop
a=w('tape3','farm'); rec('Lamps.wav',a+.1,-19,4.2,.4,at='start',fout=.12,lp=5000); rec('goat_call_03',a+1.0,-19,1.2,-.4); rec('Dog_small_far_barking_echo',a+.6,-22,4.,-.5,at='start',fout=.12); rec('Amb_Countryside_Night_Birds_Cow_Cricket',a+1.2,-22,3.3,.1,at='start',fout=.12)
# field, stars, beam
a,b=SH[50]; steps(a,a+4,1.4,-13,3); swish(a+4.4,-17,1.4,250,1800)
for t,m in((4.9,81),(5.6,76),(7.0,83),(8.4,78),(9.9,81)): ping(a+t,m,-22,1.8,-.4)
ping(a+11.3,88,-20,2.2,.4); swish(a+10.8,-17,1.4,250,1800); ping(a+13.8,86,-22,2,.3); thud(a+17.05,-13,42,1.4); hum(a+16.8,b,-13,66,[(0,0),(.6,1.),(3.2,.85)],.2); rec('ELECMisc_Impact Electric Tonal Deep',a+17.05,-17,1.8)
hum(*SH[51],-24,66,[(0,.4),(3,.9),(6.5,.3)],.05)
# stamps on cards
for t in(w('memo2','no'),w('memo2','Nobody')): rec('marker_2',t+.1,-13,.35,at='start'); thud(t+.12,-17,70,.3)
rec('heavy hit',w('memo3','front')-.1,-12,.4); thud(w('memo3','front')-.1,-9,60,.5)
# fireball
a=w('sus1','meteor')-.35; rec('AEROJet_Blast Off Clean',a,-13,2.9,at='start',start=1.2,fin=.15,fout=1.,lp=5200,env=[(0,.3),(1.4,1),(2.9,0)]); rec('FIREBurn_Loop Elements',a,-18,2.8,at='start',fin=.2,fout=.8); swish(a+1.5,-12,2.2,250,3000,.2)
# five seconds
c0=w('sus3','there')-.05
for i in range(5): rec('CLOCKTick_Crooked Antique Clock',c0+i+1,-13,.25); thud(c0+i+1,-15,80,.3)
for i in range(10): tick(c0+.5*i,-24)
ping(c0,69,-17,1.6); ping(c0+5,69,-15,2.); swish(c0,-17,.6); swish(c0+5,-15,.7)
# star
a=w('sus4','Sirius'); ping(a-.1,86,-17,2.4)
for j,t in enumerate(np.arange(w('sus4','When')+1.2,ed(70)-.3,.62)): ping(t,(86,90,83,88,81,93)[j%6],-24,1.1,.35*(-1)**j)
thud(w('sus4','looks')-.05,-17,80,.3)
rec('dirt_collapse_05',w('sus5','rabbit'),-19,1.); geig(A_(72)+.1,ed(72)-.2,lambda t:6,-21)
boom(A_(73)+.38,-15); rec('heavy hit',w('but1',"isn't"),-14,.4)
# the blue streak
x=w('but2','streaking')-.2; swish(x+.6,-10,1.3,400,5200,.3); hum(x,x+1.4,-15,110,[(0,.2),(.7,1.),(1.4,0)],.2)
# later stories
rec('Writing With Pencil 04',w('grow1','full')-.2,-19,3.3,at='start',fin=.1); 
for t in(A_(80)+.35,w('grow2','world')): rec('heavy hit',t,-15,.4); thud(t,-14,65,.4)
# the end of the lighthouse
rec('METAL CHAIN Old Barn',A_(85)+.3,-22,1.4); rec('Medium Waves at Pebble Beach',A_(87),-20,4.4,at='start',fin=.3,fout=.5); x=w('end1','off'); rec('Switch,ElectricalPanelBreaker,On',x,-10,.4); thud(x,-15,55,.5)
x=w('end1','tore')-.15; rec('building_collapse_debris_falling_rock_rubble_008',x,-12,2.2,fout=1.); thud(x,-10,42,1.2)
steps(*SH[89],1.4,-15,2); rec('Medium Waves at Pebble Beach',A_(90),-21,3.1,at='start',fin=.3,fout=.6)
rec('MECHClik_USALightSwitch_On05',T-.95,-8,.25); thud(T-.94,-17,70,.3)
finish([(0,1),(T-1.0,1),(T-.85,0),(T,0)])

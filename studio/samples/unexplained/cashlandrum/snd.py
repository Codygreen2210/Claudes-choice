exec(open('/root/vt/doc5/tools/sndlib.py').read()); exec(open('/root/vt/doc5/tools/scn.py').read())
ed=lambda i:SH[i][1]; EN=lambda b:WJ['starts'][b][1]; ST=lambda b:WJ['starts'][b][0]
def ch(i0,i1,mood,prog,bar,db=0): bed(A_(i0),ed(i1),mood,prog,bar,db)
# ---------- score
fr=w('cold2','fire')-.15
bed(0,A_(1),'pulse',(Dm,Eb),2.6,1); bed(A_(1),fr-.05,'mystery',(Dm,Eb),1.85,1); swell(fr,1.3,-18); boom(fr,-18); bed(fr,ed(2),'drive',(Dm,Eb,A7),2.2,0); ch(3,3,'sad',(Dm,A7),2.5,1); ch(4,4,'pulse',(Dm,A7),1.65,1)
x=w('cold4','twenty')-.1; bed(A_(5),x-.1,'pulse',(Dm,Eb),2.1,1); swell(x,1.2,-19); boom(x,-17); bed(x,ed(5),'drive',(Dm,Eb),1.0,1)
t7=A_(6); swell(t7+.35,.9,-17); boom(t7+.35,-9)
for t,m in((t7+.8,74),(t7+1.25,69),(t7+1.7,65),(t7+2.15,64)): piano(t,m,-17,3.4)
pad(t7+.4,ed(6)+.2,Dm,-19)
ch(8,9,'light',P3,2.5,1); ch(10,13,'light',(F,C,Dm,A7),2.5,1.5); ch(14,14,'mystery',(Dm,Eb),2.6,1)
ch(16,16,'pulse',P1,2.1,1); ch(17,17,'mystery',(Dm,Eb),2.4,1); ch(18,18,'drive',(Dm,Eb,A7),2.05,-1); ch(19,21,'mystery',P4,2.5,1); ch(22,22,'sad',(Dm,Bb,Gm,A7),2.45,1); ch(23,25,'pulse',P2,2.3,1)
ch(27,28,'drive',(Dm,Eb,Gm,A7),2.6,-2); ch(29,30,'pulse',P1,2.4,1); ch(31,31,'mystery',(Dm,Bb,A7),2.25,1); ch(32,32,'sad',(Dm,),2.6,1)
ch(34,36,'sad',(Dm,Bb,Gm,A7),2.45,1); ch(37,39,'sad',(Dm,Bb,F,A7),2.75,1); ch(40,40,'mystery',(Dm,Eb),1.7,1); ch(41,42,'pulse',P4,2.3,1)
ch(44,46,'light',P2,2.65,1.5); ch(47,49,'pulse',P1,2.9,1); ng=w('army3','negative')-.02; bed(A_(50),ng-.1,'mystery',(Dm,),2.2,1); boom(ng,-17); pad(ng,ed(50),(38,45,50),-21,500,.2,.6); ch(51,52,'pulse',P2,2.6,1); ch(53,54,'drive',(Dm,Eb,A7),2.55,-1); ch(55,55,'mystery',(Dm,Bb),2.4,1)
ch(57,58,'pulse',P1,2.35,1); ch(59,60,'pulse',P4,2.6,1); tx=w('court3','threw')+.1; bed(A_(61),tx-.1,'mystery',(Dm,Eb),1.75,1); boom(tx,-16); bed(tx,ed(62),'sad',(Dm,Bb,A7),2.5,1)
ch(64,66,'light',P3,2.75,1.5); ch(67,69,'sad',(Dm,Bb,F,A7),2.65,1); ch(70,72,'light',P2,2.75,1.5); ch(73,74,'pulse',P1,2.45,1); ch(75,76,'mystery',(Dm,Bb,A7),2.7,1); ch(77,77,'sad',(Dm,Bb,A7),2.3,1)
ch(79,81,'pulse',P4,2.2,1); ch(82,84,'sad',(Dm,Bb,F,A7),2.8,1); te=w('end3','This')-.15; bed(A_(85),te-.2,'pulse',(Dm,A7),1.5,1); swell(te,1.,-20); boom(te,-15); pad(te,T-.9,Dm,-19,700,.5,.4)
for j,m in enumerate((74,69,65,64,62,57,50)): piano(te+.65*j,m,-16,min(4,max(.3,T-te-.65*j-.1)))
# ---------- boards, slides
BI=[7,15,26,33,43,56,63,78]
for i,s in enumerate(BI):
    t,e=SH[s][:2]; d=e-t; rec('WHSH_Whoosh Low 07',t+d*.35,-17,min(1.6,d*.8))
    if i: rec('Whoosh_Source_Rope_03',t+.3,-20,.9,.2); rec('medium_wooden_pieces_on_cardboard_7',t+.25+d*.55,-13,.3); thud(t+.25+d*.55,-20,110,.14)
    h=t+(d*.62 if i else .55); boom(h,-14.5); swell(h,min(1.1,d*.35),-22); [piano(h+.45*j,m,-19,3.5) for j,m in enumerate((74,69,65))]
for i in(4,8,11,13,30,38,42,59,61,66,70,74): clunk(A_(i))
for j,i in enumerate((9,12,47,48,49,50,81)): rec(PAP[(j*5+1)%6],A_(i)+.12,-18,.8,.2*(-1)**j)
rec('MECHClik_USALightSwitch_On05',t7+.31,-10,.2)
scenes()
# maps: the pencil runs with the red line
rec('colorpencil_6',A_(12)+.12,-15,1.3,.1,at='start',fin=.02)
# count-ups tick
def tick_up(t0,d,n,db=-19):
    for k in range(n): put(fx,KEY[k%len(KEY)],t0+d*k/n,db,.4)
    thud(t0+d,-13,70,.4)
tick_up(w('cold3','twenty')-.5,.75,12); tick_up(w('helo2','counts')-.1,.8,12); tick_up(w('army4','twelve')-.3,.5,8)
# tape recorder, radiation meter
rclick(A_(45)+.10); rec('Projector_Antique_A_Run_01',A_(45)+.2,-27,ed(45)-A_(45)-.3,.4,at='start',fin=.1,fout=.2,start=2.,lp=2600)
geig(A_(42)+.1,ed(42)-.1,lambda t:9+22*(t-A_(42))/(ed(42)-A_(42)),-19); geig(A_(66)+.1,ed(66)-.1,lambda t:26-3*(t-A_(66)),-20); geig(A_(70)+.1,ed(70)-.1,lambda t:3.,-20)
rec('MECHClik_USALightSwitch_On05',T-.95,-8,.25); thud(T-.94,-17,70,.3)
finish([(0,1),(T-1.0,1),(T-.85,0),(T,0)])

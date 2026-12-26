exec(open('/root/vt/doc6/tools/sndlib.py').read()); exec(open('/root/vt/doc6/tools/scn.py').read())
ed=lambda i:SH[i][1]; ST=lambda b:WJ['starts'][b][0]; EN=lambda b:WJ['starts'][b][1]
def ch(i0,i1,mood,prog,bar,db=0): bed(A_(i0),ed(i1),mood,prog,bar,db)
# ---------- cold open
ch(0,0,'pulse',(Dm,Eb),2.4,1); swell(A_(1)+.1,1.2,-18); boom(A_(1)+.1,-17); ch(1,2,'mystery',(Dm,Eb),2.1,1); ch(3,3,'drive',(Dm,Eb,Gm,A7),1.7,0); ch(4,5,'pulse',(Dm,Bb,A7),2.3,1); boom(A_(6),-15); ch(6,7,'sad',(Dm,A7),2.3,1); ch(8,9,'mystery',(Dm,Eb),1.9,1)
t7=A_(10); swell(t7+.35,.9,-17); boom(t7+.35,-9)
for t,m in((t7+.8,74),(t7+1.25,69),(t7+1.7,65),(t7+2.15,64)): piano(t,m,-17,3.4)
pad(t7+.4,ed(10)+.2,Dm,-19)
# ---------- chapters
ch(12,15,'light',P3,2.6,1); ch(16,17,'pulse',P2,2.5,1); ch(18,18,'mystery',(Dm,Eb),1.7,1); ch(19,20,'light',(F,C,Dm,A7),2.55,1.5)
ch(22,22,'pulse',(Dm,Eb),1.55,1); x=A_(23); swell(x,1.2,-18); boom(x,-15); ch(23,24,'mystery',(Dm,Eb),2.3,1); ch(25,28,'mystery',P4,2.5,1); ch(29,29,'pulse',(Dm,Eb),2.2,1)
ch(31,35,'drive',(Dm,Eb,Gm,A7),1.95,-1); ch(36,36,'pulse',(Dm,A7),1.5,1); ch(37,37,'drive',(Dm,Eb,A7),2.5,-1); ch(38,39,'mystery',P4,2.6,1)
ch(41,42,'light',P3,2.35,1.5); ch(43,44,'pulse',P1,2.7,1); ch(45,46,'pulse',P4,1.85,1); ch(47,47,'mystery',(Dm,Eb,Dm,A7),2.25,1); ch(48,48,'light',P2,2.55,1); ch(49,50,'drive',(Dm,Eb,Gm,A7),2.5,-2)
x=w('town5','Mothman')-.02; ch(51,51,'light',P2,2.1,1.5); bed(A_(52),x-.05,'pulse',(Dm,A7),1.7,1); boom(x,-15); pad(x,ed(52),Dm,-20,700,.1,.5)
ch(54,55,'sad',(Dm,Bb,F,A7),2.95,1); ch(56,57,'pulse',P1,2.4,1); x=w('bridge3','crack')+.02; bed(A_(58),x-.1,'mystery',(Dm,),1.1,0); pad(x+.3,ed(59),(38,45,50),-19,500,.3,1.); ch(60,61,'sad',(Dm,Bb,Gm,A7),2.55,1.5)
ch(63,64,'mystery',P4,2.2,1); ch(65,65,'pulse',P1,1.65,1); ch(66,66,'light',(F,C,Dm,A7),2.25,1.5); ch(67,67,'light',P2,2.25,1.5); ch(68,68,'mystery',(Dm,Eb),2.05,1); x=w('cause4','broke'); bed(A_(69),x-.1,'pulse',(Dm,),1.1,0); pad(x+.2,ed(70),(38,45,50),-19,500,.3,.8); ch(71,73,'sad',(Bb,F,Gm,A7,Dm),2.5,1.5)
ch(75,78,'light',P3,2.75,1.5); ch(79,79,'mystery',(Dm,Eb),2.8,1); ch(80,81,'mystery',P4,2.05,1); ch(82,83,'pulse',P2,2.3,1); ch(84,86,'pulse',P1,2.45,1)
ch(88,90,'sad',(Dm,Bb,F,A7),2.45,1); ch(91,92,'mystery',P4,2.3,1); te=w('end3','This')-.15; bed(A_(93),te-.2,'pulse',(Dm,A7),1.6,1); swell(te,1.,-20); boom(te,-15); pad(te,T-.9,Dm,-19,700,.5,.4)
for j,m in enumerate((74,69,65,64,62,57,50)): piano(te+.65*j,m,-16,min(4,max(.3,T-te-.65*j-.1)))
# ---------- boards, slides
BI=[11,21,30,40,53,62,74,87]
for i,s in enumerate(BI):
    t,e=SH[s][:2]; d=e-t; rec('WHSH_Whoosh Low 07',t+d*.35,-17,min(1.6,d*.8))
    if i: rec('Whoosh_Source_Rope_03',t+.3,-20,.9,.2); rec('medium_wooden_pieces_on_cardboard_7',t+.25+d*.55,-13,.3); thud(t+.25+d*.55,-20,110,.14)
    h=t+(d*.62 if i else .55); boom(h,-14.5); swell(h,min(1.1,d*.35),-22); [piano(h+.45*j,m,-19,3.5) for j,m in enumerate((74,69,65))]
for i in(12,13,14,16,17,41,55,56,71,72,77,78,83,89): clunk(A_(i))
for j,i in enumerate((20,24,38,42,44,48,60,76,79,86,90)): rec(PAP[(j*5+1)%6],A_(i)+.12,-18,.8,.2*(-1)**j)
rec('MECHClik_USALightSwitch_On05',t7+.31,-10,.2)
scenes()
for t in(w('chase1','Route')-.1,ST('town3')+.4,w('cause1','Thirteen')-.1,w('end1','tied')-.2): rec('colorpencil_6',t,-15,1.2,.1,at='start',fin=.02)
rec('MECHClik_USALightSwitch_On05',T-.95,-8,.25); thud(T-.94,-17,70,.3)
finish([(0,1),(T-1.0,1),(T-.85,0),(T,0)])

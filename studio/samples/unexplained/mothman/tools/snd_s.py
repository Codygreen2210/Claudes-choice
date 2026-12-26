exec(open('/root/vt/doc6/tools/sndlib.py').read()); exec(open('/root/vt/doc6/tools/scn.py').read())
ed=lambda i:SH[i][1]; ts=WJ['starts']['s8'][1]+.12; N_=[s[2] for s in SH]; print(list(enumerate(N_)))
S=lambda k:WJ['starts'][f's{k}'][0]-.12
boom(.02,-19); bed(0,S(2),'drive',(Dm,Eb),1.55,1); hit=w('s2','their')-.1; bed(S(2),hit-.05,'pulse',(Dm,Eb),2.0,1.5); swell(hit,1.,-18); boom(hit,-15); bed(hit,S(3),'mystery',P4,1.7,1.5); bed(S(3),S(4),'drive',(Dm,Eb,Gm,A7),1.45,0)
mm=w('s4','Mothman')-.04; bed(S(4),mm-.05,'pulse',P1,1.75,1.5); boom(mm,-13); pad(mm,S(5),Dm,-19,700,.1,.4); ck=w('s5','crack'); bed(S(5),ck-.05,'pulse',(Dm,Bb,A7),1.8,1.5); pad(ck+.2,S(6),(38,45,50),-18,600,.2,.6); bed(w('s5','Forty')-.1,S(6),'sad',(Dm,),1.9,2)
bed(S(6),S(7),'mystery',(Dm,Eb,A7),1.6,1.5); bed(S(7),S(8),'pulse',(Dm,Bb,A7),1.9,1.5); bn=w('s8','But')-.1; bed(S(8),bn,'sad',(Dm,),1.1,1); swell(bn,.8,-18); boom(bn,-16); bed(bn,ts,'drive',(Dm,Eb),1.3,0); swell(ts,1.2,-17); boom(ts,-8); [piano(ts,m,-15,1.2) for m in(50,57,62,65)]
scenes(1.)
for i,n in enumerate(N_):
    if not n: clunk(A_(i))
rec('heavy hit',ts+.02,-11,.4); rec('OBJPack_Big Cardboard Box Impact_ 02',ts+.02,-7,.5,pitch=-3); thud(ts+.02,-7,60,.5)
finish(None)

exec(open('/root/vt/doc5/tools/sndlib.py').read()); exec(open('/root/vt/doc5/tools/scn.py').read())
ed=lambda i:SH[i][1]; ts=WJ['starts']['s8'][1]+.12; A2=WJ['starts']['s2'][0]-.12; N_=[s[2] for s in SH]; print(list(enumerate(N_)))
S=lambda k:WJ['starts'][f's{k}'][0]-.12
boom(.02,-20); bed(0,S(2),'drive',(Dm,Eb),2.0,1); bed(S(2),S(3),'mystery',P4,1.7,1.5); tc=w('s3','touch'); bed(S(3),tc-.05,'pulse',(Dm,Eb),2.1,1.5); boom(tc,-19); bed(tc,S(4),'mystery',(Dm,),1.4,1)
bed(S(4),S(5),'drive',(Dm,Eb,Gm,A7),1.75,0); bed(S(5),S(6),'sad',(Dm,Bb,Gm,A7),2.4,2); x=w('s6','twenty')-.1; bed(S(6),x-.05,'pulse',P1,1.8,1.5); swell(x,1.,-18); boom(x,-16); bed(x,S(7),'drive',(Dm,),1.4,1)
ng=w('s7','none')-.05; bed(S(7),ng-.05,'mystery',(Dm,),1.8,1.5); boom(ng,-16); bed(ng+.1,S(8),'pulse',(Dm,Eb,A7),1.7,1.5); bed(S(8),ts-.4,'sad',(Dm,Bb,A7),2.2,2); swell(ts,1.2,-17); boom(ts,-8); [piano(ts,m,-15,1.2) for m in(50,57,62,65)]
scenes(0.)
for i,n in enumerate(N_):
    if not n: clunk(A_(i))
def tick_up(t0,d,n,db=-16):
    for k in range(n): put(fx,KEY[k%len(KEY)],t0+d*k/n,db,.3)
    thud(t0+d,-10,70,.4)
tick_up(w('s4','twenty')-.45,.6,10)
rec('heavy hit',ts+.02,-11,.4); rec('OBJPack_Big Cardboard Box Impact_ 02',ts+.02,-7,.5,pitch=-3); thud(ts+.02,-7,60,.5)
finish(None)

from kit_snd import *
M=Mix('wire'); fx=M.fx; TJ,TLD=29.02,30.62; box=lambda t,*w:max([ss(a-.12,a+.08,t)*(1-ss(b-.08,b+.12,t)) for a,b in w])
rain=ld(A+'1106_r3_00110',10,60,pk=False); rcar=ld(A+'1109_r5_00142',5,55,pk=False); arc=ld(A+'1106_r3_00175',.3,9,pk=False); arc2=ld(A+'1106_r3_00176',1,15,pk=False); hum=ld(A+'1106_r7_00012',2,28,pk=False); fire=ld(A+'1106_r5_00014',10,60,pk=False); th=[ld(A+'1106_r5_00190',0,6,fo=3.),ld(A+'1106_r5_00192',0,6,fo=3.),ld('r8_00004',0,8,fo=3.)]; cable=ld(A+'1106_r1_00089',0,1.4,fo=.5); whoof=ld('r7_00031'); dopen=ld('r10_00034',0,1.1,fo=.3); buzz=ld(A+'1109_r1_00177'); splash=ld(A+'1106_r5_00166',0,1.2,fo=.5)
M.bed(loop(rain,M.N,1.),lambda t:.9 if not(4.4<t<8 or 18.7<t<21.3) else .35,.055); M.bed(loop(rcar,M.N,1.),lambda t:box(t,(4.4,8.),(18.7,21.3)),.06); near=lambda t:1.2 if t<4 else .55 if t<8 else .9 if t<14.1 else .6 if t<18.6 else .4 if t<21.3 else .7 if t<27 else .5 if t<31.7 else .35 if t<41 else .2
M.bed(filt(loop(arc,M.N,.5),150),lambda t:ss(.62,.74,t)*near(t)*(.7+.3*math.sin(t*5.3)*math.sin(t*3.1)),.075); M.bed(filt(loop(arc2,M.N,.6),200),lambda t:ss(.62,.74,t)*near(t)*.8,.05); M.bed(filt(loop(hum,M.N,1.),None,1800),lambda t:box(t,(8.6,13.9),(15.3,18.4),(32.2,36.8),(38.7,41.3))+.35*box(t,(41.5,47.5)),.09); M.bed(loop(fire,M.N,1.),lambda t:ss(24.6,25.4,t)*(1 if t<31.7 else .45 if t<41 else .3),.075)
whips(M,(14.12,18.62,36.82,41.45,44.62)); whooshes(M,((4.2,.7,-9),(8.3,.7,-9),(21.2,.7,-10),(23.9,.7,-9),(32.3,1.1,-6)))
fx(th[0],.28,-2,-.3); fx(cable,.35,-3); fx(W1,.32,-1,-.3,1.4); fx(filt(thud,None,600),.70,2); fx(plate,.70,0); fx(buzz,.70,1); fx(spk,.72,-1); fx(snap,.70,0); fx(gasp,.95,-6,.2); fx(spk,1.6,-6,.3); fx(buzz,2.7,-7)
fx(glove,5.3,-2); fx(clk,5.4,-3); fx(lever2,5.7,-6); fx(ld(A+'1109_r1_00090'),7.25,-5); fx(buzz,7.4,-3)
fx(W3,8.6,-4); [fx(btn,q,-4,p) for q,p in((9.1,-.3),(9.7,-.1),(10.2,.1),(10.9,.3),(11.1,.4))]; fx(filt(thud,None,400),11.15,-4)
fx(dopen,14.15,-2); fx(body[1],14.85,-4); fx(splash,14.85,-8); fx(buzz,15.6,1); fx(spk,15.65,-2); fx(filt(thud,None,450),15.6,-1); fx(spk,16.6,-6,.3); fx(buzz,17.6,-3,0,.9)
for i,q in enumerate((19.84,20.08,20.31)): fx(ld('r8_00035',0,.18),q+.2,-3,0,1.+.12*i)
for q in (21.37,22.24): fx(filt(thud,150,1800),q,-3,0,1.3); fx(body[1],q,-9,0,1.5)
fx(th[1],22.8,-5,.4); fx(whoof,24.68,2); fx(filt(thud,None,500),24.7,1); fx(whoof,25.3,-5,.2,.8)
fx(lever,26.9,-2); fx(clk,26.92,0); fx(dopen,26.95,1); fx(creak,27.2,-7,0,1.2); fx(metal,27.75,-5); fx(cloth,27.9,-6); fx(body[1],28.4,-9,0,1.3); fx(cloth,28.8,-6)
fx(W2,TJ+.05,-2); fx(cloth,TJ+.1,-5); fx(body[0],TLD,1); fx(filt(thud,None,600),TLD,1); fx(splash,TLD+.02,-3); fx(gasp,TLD+.4,-9)
fx(W3,32.2,-2); [fx(clk,33.0+.28*i,-5+.0*i,.4*(-1)**i,1.3-.07*i) for i in range(10)]; fx(th[2],33.0,-5)
fx(body[1],37.72,-3,0,1.2); fx(splash,37.72,-7); fx(buzz,38.75,2); fx(spk,38.8,-1); fx(filt(thud,None,450),38.75,0); fx(buzz,40.1,-3,.2,.9); fx(spk,40.5,-6)
scuff=ld(A+'1109_r1_00090',0,.3,fo=.1); k=0; t=41.6
while t<50.2: fx(filt(cloth[:int(.35*SR)],600),t+.10,-3,.25*(-1)**k,1.3); fx(filt(body[0],None,1800),t+.38,-13,.25*(-1)**k,1.5); fx(splash[:int(.3*SR)],t+.2,-14,.2*(-1)**k,1.4); k+=1; t+=.44
fx(clk,47.0,1); fx(ring,47.05,-8); fx(cloth,50.5,-8); fx(th[2],50.0,-9,-.4)
lev=lambda t:(0 if t<.7 else 1. if t<4.2 else .75 if t<8.1 else .85 if t<15.5 else .95 if t<18.6 else .7 if t<24.6 else 1. if t<28.9 else 0 if t<TLD else .5 if t<32 else .85 if t<38.7 else 1. if t<41.4 else .8 if t<47.6 else .6)
fx(W3,51.0,-4); fx(th[1],51.2,-6,.3); M.pulse(lev,0.,51.8,132.,(38,38,41,36,38,38,43,45)); [M.kick(q,.9) for q in(.70,15.6,24.7,TLD,38.75)]; M.chord(TLD+.05,(50,57,62,65)); M.chord(47.05,(50,57,62,66,69)); M.chord(49.9,(50,57,62,66,69),1.9,.16)
M.out(M.R+'mix.wav',float(os.environ.get('UNDER',16.5)))

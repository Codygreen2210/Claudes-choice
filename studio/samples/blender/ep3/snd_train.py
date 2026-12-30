from snd_lib3 import *
M=Mix('train'); fx=M.fx; whips(M,(4.78,9.18,11.84,12.50,14.05,18.30,22.98,28.48,35.20,38.56,40.96))
bell=ld(A+'1109_r6_00074',0,8,pk=False); fr=ld(A+'1109_r1_00245',0,8,pk=False); dsl=ld(A+'1109_r1_00244',3,8,pk=False); gate=ld(A+'1112_r3_00000',2.,7.4,pk=False); wind=ld(A+'1106_r7_00016',1,30,pk=False)
M.bed(loop(bell,M.N,.3),lambda t:box(t,(0,4.7),(9.2,11.8),(12.5,18.2),(18.4,28.4),(35.3,45.9))*(1 if t<18 else .45 if t<29 else .7)+.35*box(t,(4.8,9.1),(11.9,12.45)),.085); M.bed(loop(gate,M.N,.5),lambda t:box(t,(1.0,3.9)),.06)
tx=cur2('train','tx'); near=lambda t:math.exp(-max(0,abs(tx(t))-4)/45.); M.bed(loop(fr,M.N,.8),lambda t:near(t)*(0 if t<4 else 1)*(1 if not 40.2<t<40.9 else .3),.16); M.bed(loop(dsl,M.N,.8),lambda t:near(t)*(0 if t<4 else 1),.13)
# it dies, the lights and the gates
eng=ld(A+'1106_r4_00033',2.4,7.6,pk=False); M.bed(warp(eng,M.cur(lambda t:max(.12,1-1.05*min(1,t/.9)))),lambda t:1-ss(.55,1.0,t),.13); fx(lever,.95,-1); fx(creak,1.0,-6); fx(ld(A+'1109_r5_00072',.6,2.8),.35,-3); fx(air,1.2,-9,0,.7); fx(clk,2.05,-1); fx(plate,3.9,-6); fx(clk,3.92,-1)
# the key, again and again
crk=ld(A+'1109_r4_00061',.35,1.7); kj=ld(A+'1106_r4_00084',5.,5.6); fx(kj,4.85,-3); [(fx(clk,q,-1),fx(crk[:int(.42*SR)]*np.linspace(1,.0,int(.42*SR))[:,None]**.4,q+.03,1,0,.9)) for q in(5.18,5.92)]; fx(kj,6.5,-4); fx(cloth,6.85,-6); fx(gasp,6.95,-8); fx(horn(1.5),7.55,-9,.5)
# twenty seconds: belt, door, out
fx(horn(1.1),9.5,-7,.5); [fx(clk,q,-3,.3*(-1)**i,1.1) for i,q in enumerate((10.9,11.15,11.4,11.65))]; blt=ld(A+'1106_r5_00144',0,.5); fx(blt,12.03,3); fx(btn,12.04,0); fx(ld(A+'1106_r4_00034'),12.62,1); fx(door,12.95,-4); fx(cloth,13.1,-4); fx(body[1],14.0,0); steps(M,(13.98,),0)
ft=feet('train'); steps(M,ft(14.1,18.25),1); fx(horn(1.6,(1.,1.02)),15.5,-4,.3); [fx(gasp,q,-13,0,1.1) for q in(14.9,16.7)]; fx(filt(thud,None,500),17.2,-2)
# the hits
def hit(q,g=0):
    fx(boom,q-.02,4+g); fx(thud,q,3+g); fx(crash,q,3+g); fx(mcr,q+.05,1+g,-.3,.8); fx(gls,q+.03,1+g,.4); fx(gls2,q+.2,-1+g,-.4); fx(plate,q+.02,1+g); fx(coll2,q+.15,-2+g,.2,1.2); fx(crash,q+.55,-1+g,-.4,.8); fx(mcr,q+.95,-1+g,-.5,.7); fx(filt(thud,None,500),q+.9,0+g,-.4); fx(ring,q+.3,-5,-.3)
sqb=filt(ld(A+'1109_r1_00157',4.5,8,pk=False),1200); M.bed(loop(sqb,M.N,.6),lambda t:max(box(t,(18.9,22.9)),.8*box(t,(26.8,28.4),(33.0,35.1)),.7*box(t,(39.3,40.8))),.05)
fx(horn(1.0),17.85,-1,.2); hit(18.80); fx(crash,20.6,-3,-.5,.7); fx(plate,21.0,-3,-.5); fx(rat,20.2,-5,-.3,1.2); fx(clk,21.62,1); fx(filt(thud,None,500),21.62,0)
steps(M,ft(23.05,28.4),0); fx(horn(1.4,(1.02,1.)),24.9,-4,-.4); hit(26.72,-2); fx(W3,27.2,-4,.4)
# utah
M.bed(loop(wind,M.N,1.),lambda t:.5*box(t,(28.5,31.)),.04); fx(cloth,29.2,-3); fx(strain,29.8,-7); steps(M,ft(28.7,33.4),-1); [fx(ld(A+'1106_r3_00012'),q,-6,.2) for q in(30.3,31.3,32.2)]; fx(gasp,30.6,-7,0,.95); fx(horn(1.5,(1.,1.03)),31.45,-2,-.3); hit(32.94); fx(lever2,33.8,-3); fx(clk,34.5,-2)
# the blue sign
fx(clk,36.9,0); fx(W2,36.5,-9,0,1.2); [fx(btn,q,-2,.2,1.1+.1*(i%3)) for i,q in enumerate((38.6,38.72,38.84,38.96))]; fx(cloth,38.95,-5); fx(horn(.7),39.3,-12,.4); fx(air,40.35,-4,.4,.8)
# the way nobody runs
steps(M,ft(41.05,45.7),1); fx(horn(1.7,(1.03,.96)),42.7,-2,.3); [fx(gasp,q,-13,0,1.1) for q in(41.8,43.4)]
lev=lambda t:(.6 if t<4.7 else .75 if t<9.1 else .95 if t<18.7 else .5 if t<22.9 else .95 if t<28.4 else .8 if t<32.9 else .5 if t<35.1 else .55 if t<40.9 else 1.)
M.pulse(lev,0.,45.2,138.,(38,38,41,43,38,38,46,45)); [M.kick(q,.9) for q in(18.8,26.72,32.94)]; M.chord(40.3,(50,57,62,65,69)); M.chord(44.45,(50,57,62,66,69),1.4,.18)
M.out(M.R+'mix.wav',float(os.environ.get('UNDER',16.5)))

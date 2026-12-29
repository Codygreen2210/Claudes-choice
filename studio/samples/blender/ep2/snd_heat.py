from kit_snd import *
M=Mix('heat'); fx=M.fx; TA,TR,TL,TS=2.60,5.88,27.45,43.70; box=lambda t,*w:max([ss(a-.12,a+.08,t)*(1-ss(b-.08,b+.12,t)) for a,b in w])
boil=ld(A+'1106_r2_00057',2,20,pk=False); steam=ld(A+'1106_r2_00056',4,44,pk=False); rattle=ld(A+'1106_r1_00089',.5,6,pk=False); hum=ld('r6_00010',4,50,pk=False); birds=ld(A+'1106_r1_00149',10,60,pk=False); jet=ld('r6_00043',.2,8,pk=False); pour=ld(A+'1106_r6_00032',1,9,pk=False); deb=ld(A+'1109_r2_00082',10,22,fo=2.); w1=ld(A+'1109_r2_00153'); w2=ld(A+'1115_r1_00072'); w3=ld(A+'1112_r7_00029'); w4=ld(A+'1109_r2_00154'); blast=ld(A+'1106_r1_00080'); rocket=ld('r6_00043',.0,6.5,fo=2.); shot=ld(A+'1106_r5_00136'); drip=ld(A+'1115_r1_00086'); drip0=ld(A+'1115_r1_00085'); beep=ld('r8_00035'); stb=ld(A+'1109_r6_00077',0,2.4,fo=.8); ringing=ld(A+'1106_r1_00081',4,9,pk=False)
M.bed(loop(rattle,M.N,.4),lambda t:(.35+.65*ss(.2,2.4,t))*box(t,(0,2.6))+.5*ss(17,19.5,t)*(1-ss(22.3,22.5,t))+.4*box(t,(40.2,42.0)),.10); M.bed(filt(loop(steam,M.N,1.),200),lambda t:.4*box(t,(.0,2.6))+box(t,(2.7,7.5))+box(t,(22.4,29.4))*(1.2 if t<24.6 or t>27.4 else .6)+.8*box(t,(34.6,36.6))+.6*box(t,(52.0,54.8)),.085)
M.bed(loop(boil,M.N,1.),lambda t:.3*box(t,(7.6,13))+(.4+.6*ss(14,21,t))*box(t,(13,22.3)),.085); M.bed(filt(loop(hum,M.N,1.),None,2500),lambda t:.7*box(t,(7.6,22.3))+.35*box(t,(29.5,42.)),.05); M.bed(loop(birds,M.N,1.),lambda t:box(t,(42.1,43.7))+.5*box(t,(46.2,48.9)),.05); M.bed(filt(loop(jet,M.N,.8),90),lambda t:box(t,(3.0,7.5))*(.5+.5*ss(5.4,6,t))+1.2*box(t,(27.5,29.4))+box(t,(43.7,46.0)),.095); M.bed(loop(pour,M.N,.6),lambda t:box(t,(34.7,36.65))+.9*box(t,(51.9,54.75)),.10)
whips(M,(7.55,29.45,42.02,46.75,48.95)); whooshes(M,((9.0,.7,-11),(19.4,.7,-10),(21.9,.5,-10),(24.4,.6,-11),(34.2,.5,-11),(41.0,.6,-12)))
for q in (.35,.8,1.2,1.55,1.85,2.1,2.3,2.45): fx(w1 if q>1.5 else clk,q,-9 if q<1.5 else -7,.4*(-1)**int(q*9),1.1)
# up through the floor, then the roof
fx(w2,TA-.03,2); fx(w3,TA,1,.2); fx(w1,TA+.05,0,-.2); fx(filt(thud,None,500),TA,3); fx(shot,TA,-1); fx(deb,TA+.15,-5,.2); fx(w4,TA+.12,-3,.3); fx(gasp,2.95,-5,-.5); fx(cloth,2.95,-6,-.5); fx(body[3],3.3,-8,.4); fx(w1,3.55,-7,.5,.8); fx(creak,4.3,-9,.2); fx(w2,5.60,-1); fx(w4,5.62,-3); fx(w2,TR,2); fx(w3,TR+.03,1); fx(filt(thud,None,500),TR,3); fx(blast,TR,-3); fx(w1,6.5,-8,.4)
# stuck switch, heat, pressure
for i,q in enumerate((8.75,9.35,9.95)): fx(clk,q,-3,.3,1.2)
fx(spk,10.25,-4,.3); fx(sw,10.25,-2,.3); fx(spk,11.2,-8,.3,1.2); fx(clk,11.0,0,.3); fx(sq,12.3,-14,0,1.3); fx(beep,14.25,-8); fx(creak,16.5,-9,0,.8); fx(strain,18.6,-9); fx(creak,20.2,-6,0,.9); fx(clk,20.18,-3); fx(clk,20.62,-2); fx(strain,21.0,-5,0,.9); fx(ld(A+'1115_r2_00062'),19.8,-10)
fx(door,22.34,2); fx(plate,22.35,2); fx(filt(thud,None,450),22.36,3); fx(blast,22.38,0); fx(stb,22.45,-1); fx(snap,22.34,0); fx(ring,22.5,-5,.3)
fx(stb,24.0,-4); fx(drip,24.6,1); 
for i in range(16): fx(btn,25.6+.075*i,-5+.2*i,.5*math.sin(i),.8+.045*i)
fx(W3,25.7,-3); fx(filt(thud,None,500),26.9,-2)
fx(rocket,TL-.05,1); fx(shot,TL,0); fx(filt(thud,None,450),TL,3); fx(barrel,TL+.02,-3); fx(w2,TL+.95,2); fx(w3,TL+.98,0); fx(deb,TL+1.1,-6)
# the little valve
fx(clk,30.1,-2); fx(lever2,32.05,-6); fx(creak,33.3,-12,0,1.3); fx(lever,34.52,2); fx(clk,34.56,1); fx(stb,34.58,-2); fx(blast,34.6,-6); fx(lever,36.6,-2)
for q in (37.05,37.32,37.62,37.98,38.25): fx(drip0,q,3,0,1.); fx(drip,q+.05,-7)
for i in range(6): fx(rat[:int(.16*SR)],38.45+.12*i,-3,0,1.5)
fx(clk,39.16,2); fx(plate,39.17,-6); fx(strain,40.4,-7); fx(creak,41.1,-7,0,.8)
# out of the house, across the yards
fx(w2,TS-.02,2); fx(w3,TS,1); fx(filt(thud,None,450),TS,3); fx(shot,TS,0); fx(blast,TS,-1); fx(rocket,TS+.05,-3); fx(deb,TS+.3,-8); fx(W3,45.2,-2,.4); fx(tank,TS+2.33,3); fx(filt(thud,None,500),TS+2.35,3); fx(barrel,TS+2.62,-3); fx(barrel,TS+2.95,-9,.2,1.1)
fx(cloth,47.3,-6); fx(glove,47.9,-9); fx(w1,48.3,-12,.5,.9)
# the yearly test
fx(ld(A+'1112_r8_00011',0,1.,fo=.3),49.5,-7); fx(barrel[:int(.5*SR)],50.02,-7,0,1.6); fx(glove,51.62,-3); fx(lever,51.80,1); fx(clk,51.9,1); fx(stb,51.95,-6); fx(lever,54.62,0); fx(clk,54.9,1); fx(drip,55.1,-3); fx(drip0,55.5,1); fx(beep,54.95,-9); fx(cloth,55.7,-10)
lev=lambda t:(.6 if t<2.5 else 0 if t<3.2 else .9 if t<7.5 else .65 if t<13 else .85 if t<22.2 else 0 if t<23.4 else .85 if t<27.4 else 0 if t<28 else .9 if t<29.4 else .7 if t<42 else .3 if t<43.6 else 0 if t<44.1 else .9 if t<46.6 else .55 if t<49 else .65)
fx(W1,56.95,-4,-.3,.9); fx(drip,57.1,-2); fx(drip0,57.35,3); fx(cloth,57.15,-5); M.bed(filt(loop(hum,M.N,1.),None,2500),lambda t:ss(55.,55.4,t),.05); M.pulse(lev,0.,57.6,126.,(40,40,43,38,40,40,45,47)); [M.kick(q,.9) for q in(TA,TR,22.36,TL,TS,TS+2.35)]; M.chord(46.95,(52,59,64,68,71)); M.chord(54.9,(52,59,64,68,71),2.4,.15)
M.out(M.R+'mix.wav',float(os.environ.get('UNDER',16.5)))

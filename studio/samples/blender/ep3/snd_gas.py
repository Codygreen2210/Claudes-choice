from snd_lib3 import *
M=Mix('gas'); fx=M.fx; kit_=((0,8.9),(18.2,24.0),(39.2,44.1),(47.6,51)); whips(M,(8.97,12.95,18.12,24.05,29.10,33.55,37.62,39.18,44.12,47.55))
hum=filt(ld('r8_00008',0,8,pk=False),None,1800); hiss=filt(ld(A+'1106_r1_00067',1,7,pk=False),1800); tick=ld('r6_00015',0,8,pk=False); night=ld('r6_00011',0,8,pk=False); M.bed(loop(hum,M.N,1.),lambda t:box(t,*kit_)*.7,.05); M.bed(loop(tick,M.N,.3),lambda t:box(t,(0,8.9),(47.6,51)),.05)
M.bed(loop(hiss,M.N,.8),lambda t:max(box(t,*kit_)*(.35+.65*box(t,(5.9,8.3),(42.1,43.0))),0)*(0 if 22.4<t<24.1 else 1),.075); M.bed(loop(night,M.N,1.),lambda t:.6*box(t,(24.1,26.1),(29.1,33.5),(37.65,39.1),(44.15,47.5)),.05)
# in he walks, he smells it, his hand goes for the switch
steps(M,(.12,.62,1.12,1.6,1.95),-3,0,'s'); fx(creak,.05,-9,-.4,1.1); snf=ld(A+'1106_r1_00010',0,1.2,fo=.2); fx(snf,1.75,-5,0,1.7); fx(cloth,1.7,-5); fx(gasp,2.6,-6); fx(cloth,3.1,-5); fx(W2,3.9,-8,.2,.9); fx(ring,4.75,-5,0,.8); fx(filt(thud,None,500),4.98,-1); fx(clk,4.98,1)
[fx(clk,q,-6,.4*(-1)**i,1.2) for i,q in enumerate(np.linspace(6.7,8.7,9))]
# the pipe: stink goes in
bub=ld(A+'1106_r2_00057',2,7,pk=False); M.bed(loop(bub,M.N,.6),lambda t:box(t,(9.0,12.9)),.05); M.bed(loop(filt(hiss,None,5000),M.N,.8),lambda t:.6*box(t,(9.0,12.9)),.05); fx(lever2,10.35,-1); fx(clk,10.4,0); fx(air,10.45,-6,0,1.3); [fx(ld('r8_00012') if 0 else btn,q,-9,.3*(-1)**i,1.3) for i,q in enumerate((10.9,11.3,11.7,12.1,12.5))]
# inside the switch: ten times life size
lsw=ld('r8_00028'); fx(lsw,13.02,-2); fx(plate,13.3,-8,0,1.2); fx(lever,14.45,-1); fx(strain,14.6,-5,0,1.4); fx(creak,15.2,-8,0,1.4); zap=ld(A+'1109_r1_00178',.2,1.6,pk=False); M.bed(loop(zap,M.N,.2),lambda t:box(t,(16.12,17.85)),.09); fx(spk,16.1,1); fx(spk,16.9,-2,.2,1.2); fx(plate,18.02,-1); fx(clk,18.02,1)
# lights on: nothing.  then the gas, and one spark
fx(lsw,18.25,3); fx(ring,18.3,-7,0,1.2); fx(lsw,19.3,1); fx(W3,20.4,-7); fx(lsw,22.12,3); fx(spk,22.16,2); fw=ld('r7_00031'); fx(fw,22.45,1,0,.9); flm=ld('r7_00081',0,8,pk=False); M.bed(loop(flm,M.N,.8),lambda t:max(ss(22.4,23.6,t)*(1-ss(23.98,24.1,t)),box(t,(26.2,29.0)),.7*box(t,(35.4,36.6))),.12); fx(shot,22.5,-2,0,.6); fx(W3,23.0,-3,0,.8)
# the house
fx(creak,24.6,-7,0,.7); fx(strain,25.2,-3,0,.8); fx(creak,25.7,-4,.3,.8); fx(boom2,26.12,4); fx(thud,26.12,2); fx(wcr,26.2,0,-.3); fx(gls,26.22,0,.4); fx(gls2,26.35,-2,-.4); fx(wbr,26.6,-1,.3,.8); fx(wcr,27.05,0,.3,.8); fx(W1,27.1,-3,0,.8); fx(wbr,27.5,0,-.2,.7); fx(coll,27.75,3); fx(boom,28.1,1,0,.8); fx(coll2,28.35,2,-.3); fx(wcr,28.5,-1,.3,.9)
# pennsylvania
fx(W3,29.3,-9); fx(creak,31.5,-12); steps(M,(33.7,34.15),-6,0,'s'); fx(cloth,34.3,-6); fx(lsw,35.02,4); fx(spk,35.08,0); fx(boom2,35.36,4,0,1.1); fx(thud,35.36,2); fx(wcr,35.42,0,.3); fx(gls,35.45,-1,-.4); fx(gasp,35.6,-3); fx(coll2,35.75,1); fx(wbr,35.9,-1,-.3); fx(coll,36.1,0,0,1.1); fx(body[0],36.72,2); fx(wcr,36.75,-2); fx(filt(thud,None,500),36.72,0)
fx(cloth,37.75,-3); fx(glove,37.85,0); fx(ld(A+'1112_r7_00103',1.2,4.),37.7,-6); fx(gasp,38.0,-6,.3,.95); fx(strain,38.1,-9); fx(cloth,38.5,-4); steps(M,(38.75,39.0),-5)
# don'ts
[(fx(thud,q,-3,0,1.3),fx(clk,q,1),fx(plate,q,-7)) for q in(39.57,41.44,42.44,43.38)]; fx(lsw,39.9,0); fx(lsw,40.45,0,0,.9); fx(metal,42.3,-7); fx(cloth,43.2,-6)
# outside, down the street
steps(M,feet('gas',st=.68)(44.2,47.5),-2); fx(door,44.2,-3,-.4); fx(btn,46.12,-3,.2); [fx(btn,q,-4,.2,1.2+.1*i) for i,q in enumerate((46.45,46.7,46.95))]
fx(cloth,48.95,-4); fx(W2,49.1,-8); fx(gasp,49.9,-9,0,.9); steps(M,(50.55,50.9),-4,0,'s')
lev=lambda t:(.6 if t<4.7 else 0 if t<5.9 else .55 if t<12.9 else .75 if t<18.1 else .5 if t<20 else .85 if t<22.1 else 0 if t<22.5 else 1. if t<29.0 else .55 if t<35. else 1. if t<37.6 else .6 if t<39.1 else .9 if t<44. else .6)
M.pulse(lev,0.,50.2,122.,(38,38,39,43,38,38,44,43)); [M.kick(q,.9) for q in(4.98,26.12,35.36)]; M.chord(38.6,(50,57,62,66,69)); M.chord(49.55,(50,57,62,65,69),1.6,.16)
M.out(M.R+'mix.wav',float(os.environ.get('UNDER',16.5)))

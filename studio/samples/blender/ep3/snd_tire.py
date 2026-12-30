from snd_lib3 import *
M=Mix('tire'); fx=M.fx; vel=cur2('tire','scroll'); V_=lambda t:max(0,(vel(t+.02)-vel(t-.02))/.04)/31.3
road=ld(A+'1112_r4_00032',4.,7.6,pk=False); eng=ld(A+'1106_r4_00033',2.4,7.6,pk=False); flat=ld(A+'1106_r5_00095',0,2.8,pk=False); skid=ld(A+'1106_r5_00093',1.,4.6,pk=False); rate=M.cur(lambda t:max(.35,min(1.25,.45+.7*V_(t)))); rf=M.cur(lambda t:max(.25,min(1.5,.3+1.1*V_(t))))
out=((0,43.0),); M.bed(warp(road,rate)[:M.N],lambda t:min(1,V_(t)*1.2)*box(t,*out),.10); M.bed(warp(filt(eng,None,1500),rate)[:M.N],lambda t:(.35+.6*min(1,V_(t)))*box(t,*out),.07)
M.bed(warp(flat,rf)[:M.N],lambda t:min(1,V_(t)*1.4)*max(box(t,(.62,5.1),(9.7,15.0),(15.1,20.3),(25.,34.3)),box(t,(37.1,43.0)),.35*box(t,(5.2,9.6),(20.4,25.))),.17); M.bed(loop(skid,M.N,.3),lambda t:max(.9*box(t,(3.35,4.7)),box(t,(7.8,8.45)),box(t,(19.15,20.3)),.6*box(t,(41.75,42.95))),.15)
whips(M,(5.15,7.62,9.66,15.08,20.36,24.98,34.37,43.02,49.02))
# it blows
for q in(.55,37.05): fx(boom,q-.01,3,0,1.5); fx(shot,q,2,.2,1.1); fx(plate,q,-1); fx(air,q+.05,-3,.2); fx(rat,q+.12,-6,.3,1.5); fx(thud,q,1)
fx(gasp,.85,-5); fx(cloth,.8,-6); fx(thorn(1.3,(1.02,.94)),3.55,-3,.7); fx(ld('r10_00041',.6,3.6),3.0,-5,.7); fx(glove,1.3,-8); fx(creak,3.7,-10)
# the foot, the flip
fx(cloth,5.5,-5); fx(creak,6.2,-9,0,1.3); fx(gasp,6.6,-9,0,1.05); fx(clk,6.5,-3)
fx(W1,8.35,-1,0,1.2); fx(crash,8.62,1); fx(gls,8.66,0,-.3); fx(mcr,8.9,0,.3,.8); fx(thud,8.62,1); fx(plate,9.05,0,.3); fx(gls2,9.08,-3,.4); fx(crash,9.3,-3,-.3,.8)
# why: slow dragging, the pull
[fx(spk,q,-6,.3*(-1)**i,.9+.05*i) for i,q in enumerate((10.0,10.9,11.8,12.5))]; fx(rat,10.7,-7,.2,.7); fx(strain,11.3,-6); fx(lever,13.9,-3); fx(W2,13.3,-5,0,.8); fx(creak,14.0,-6); fx(clk,11.25,-3)
# brake: the nose dives, the dead tire digs in, around it goes
fx(btn,15.12,0); fx(lever2,15.15,-2); fx(strain,15.6,-4,0,.8); fx(creak,16.3,-6,0,.8); fx(W1,16.4,-6,0,.8); [fx(spk,q,-5,.3*(-1)**i) for i,q in enumerate((17.2,17.8,18.3,18.8))]; fx(plate,18.72,-1); fx(sq,18.8,-2,0,.8); fx(gasp,19.35,-6); fx(W1,19.2,-3,-.4,.9); fx(W3,19.6,-5)
# hands, gas, easing off
fx(glove,20.62,1,-.3); fx(glove,20.70,1,.3); fx(filt(thud,None,900),20.66,-8); fx(creak,22.0,-10,0,1.2); fx(btn,23.05,-4); fx(cloth,22.7,-8); fx(clk,31.45,-3); fx(btn,32.05,-4); fx(sq,32.4,-13,0,.7); fx(ld('r10_00036',0,2.),33.2,-9); fx(creak,34.1,-10)
# the test
[fx(W2,q,-9,.6*(-1)**i,1.6) for i,q in enumerate((34.9,35.4,35.9,36.4))]; fx(gasp,37.35,-9); fx(cloth,38.6,-3); fx(glove,38.62,-3); fx(cloth,42.1,-5); fx(glove,42.45,-1); fx(btn,41.68,-2); fx(gasp,42.0,-7); fx(W1,41.9,-4,.4)
# inside a soft tire
rub_=filt(ld(A+'1106_r5_00091',.3,2.6,pk=False),None,1600); M.bed(loop(rub_,M.N,.4),lambda t:box(t,(43.1,49.0))*(.4+.5*ss(44.3,45.6,t)),.06); fx(air,44.35,-6,0,.7); fx(strain,44.9,-6,0,.7); fx(ld('r8_00048',1,5,pk=True),46.8,-8,0,1.0); [fx(sq,q,-13,0,.55) for q in(45.9,46.9,47.8)]
# the check
fx(clk,49.75,0,.3); fx(lever2,49.8,-4); fx(air[:int(.22*SR)]*np.linspace(1,0,int(.22*SR))[:,None],49.85,-3,.2,1.4); fx(cloth,49.3,-6); fx(clk,51.05,-2); fx(glove,51.9,-7); fx(ld('r7_00090',0,2.) if 0 else cloth,53.0,-9)
M.bed(loop(ld('r6_00011',0,8,pk=False),M.N,1.),lambda t:ss(49.0,49.5,t),.05)
lev=lambda t:(.8 if t<.5 else 1. if t<9.6 else .65 if t<15.05 else 1. if t<20.3 else .7 if t<34.3 else .8 if t<37.0 else .95 if t<43. else .65 if t<49. else .55)
M.pulse(lev,0.,54.2,134.,(38,38,41,43,38,38,45,46)); [M.kick(q,.9) for q in(.55,8.62,18.75,37.05)]; M.chord(28.3,(50,57,62,65,69)); M.chord(51.7,(50,57,62,66,69),2.6,.16)
M.out(M.R+'mix.wav',float(os.environ.get('UNDER',16.5)))

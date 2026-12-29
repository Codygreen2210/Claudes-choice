from mixer import *
M=Mix('ski'); fx=M.fx; vel=np.abs(track('ski','mph')[:,0]); tv=np.arange(len(vel))/30; vm=lambda t:float(np.interp(t,tv,vel)); print('mph max',vel.max()); rng=M.rng
A='20261114-20'
lift=ld(A+'1109_r2_00007',2.2,7.4,pk=False); hum=ld(A+'1106_r8_00015',1.3,5.2,pk=False); gear=ld(A+'1112_r3_00000',2.,7.4,pk=False); thud=ld(A+'1109_r1_00005',0,1.6,fo=.8); metal=ld(A+'1109_r1_00045'); door=ld(A+'1109_r1_00046',0,2.6,fo=1.2); barrel=ld(A+'1109_r1_00048'); plate=ld(A+'1115_r1_00070',0,1.2,fo=.6)
snap=ld(A+'1112_r8_00034',4.75,5.3,fo=.2); lever=ld(A+'1115_r1_00027'); lever2=ld(A+'1115_r1_00028'); clk=ld('r7_00064'); sq=ld(A+'1112_r8_00023',.7,2.1,fo=.4); spk=ld(A+'1109_r1_00178',.2,1.0,fo=.4); rat=ld(A+'1112_r6_00099',4.4,7.2); chain=ld(A+'1112_r7_00203'); ring=ld(A+'1109_r3_00013'); glove=ld(A+'1109_r1_00090'); cloth=ld(A+'1106_r3_00012'); snowst=ld(A+'1106_r1_00126',.0,.4,fo=.15); snowst2=ld(A+'1106_r1_00126',2.8,3.6,fo=.3); snowhit=ld(A+'1109_r6_00114'); snowhard=ld(A+'1106_r5_00162'); slide=ld(A+'1109_r2_00048',.8,2.6,fi=.05,fo=.8); carve=ld(A+'1109_r2_00047',.6,1.5,fo=.3); fall=ld(A+'1109_r2_00048',.8,4.4,fo=1.); sw=ld(A+'1106_r6_00090'); btn=ld(A+'1106_r3_00195'); gasp=ld(A+'1115_r9_00020'); hyd=ld(A+'1112_r8_00035',1.2,2.0,fo=.3)
rate=M.cur(lambda t:max(.02,min(1.6,.35+vm(t)/14)) if vm(t)>.15 else .02); run=lambda t:min(1,vm(t)/3.); eng=lambda t:1-ss(6.98,7.05,t)
M.bed(warp(hum,rate)[:M.N],lambda t:run(t)*(1-ss(2.2,2.45,t)*(1-ss(2.6,3.4,t)))*(1-.35*ss(48,49,t)),.050)                              # the rope and the chairs rolling
M.bed(warp(gear,rate*.8)[:M.N],lambda t:run(t)*(ss(5.0,5.8,t)*(1-ss(10.2,10.9,t))+ss(17.3,18,t)*(1-ss(23.8,24.3,t))+ss(40.9,41.5,t)*(1-ss(43.7,44.1,t))+ss(45.5,45.7,t)*(1-ss(46.9,47.,t))),.060)   # inside the machine room
wind=ld(A+'1106_r7_00016',1,7,pk=False); M.bed(filt(loop(wind,M.N,1.),200,3500),lambda t:.6*(ss(10.3,11.2,t)*(1-ss(17,17.8,t)))+.5*ss(47.6,48.5,t)*(1-ss(54,55,t))+.25*(1-ss(5,5.6,t)),.030)
whooshes(M,((3.9,.8,-10),(4.85,.7,-9),(10.0,1.0,-9),(17.1,.9,-9),(23.75,.7,-9),(28.0,.8,-9),(36.1,.8,-13),(38.8,.5,-12),(41.0,.6,-10),(43.65,.5,-9),(45.38,.3,-9),(47.3,.9,-10),(54.1,.8,-11)))
# stop with a jolt, swing, then it creeps the wrong way
fx(thud,.42,-7); fx(chain,.46,-5,.2); fx(metal,.44,-9); fx(cloth,.55,-9); fx(sq,1.0,-13,0,.7); fx(sq,1.7,-16,.2,.6); fx(gasp,3.05,-9,-.1); fx(rat,2.55,-11,0,.8)
# the shaft lets go
fx(sq,6.35,-6,0,1.25); fx(plate,6.98,1); fx(snap,6.99,0); fx(door,7.0,-1); fx(filt(thud,None,500),6.98,1); fx(spk,7.02,-4); fx(ring,7.3,-6,.3); fx(ring,7.62,-9,.4,1.2); fx(metal,7.9,-12,.3,1.3)
fx(hyd,8.35,-7); fx(lever,8.75,-3); fx(metal,8.9,-5); 
for q in (9.35,9.7,10.0): fx(sq,q,-14,0,1.8)
# full side, empty side, sinking faster
fx(thud,12.24,-7); fx(chain,12.3,-9,-.4); fx(ring,14.5,-10,.5); fx(btn,14.5,-8,.4); fx(sq,15.6,-12,-.3,.7)
# the backup bar: what it should do, then the switch that never tells it
fx(rat,17.9,-10,0,.9); fx(lever2,19.30,-4); fx(metal,19.52,-2); fx(door,19.52,-6); fx(chain,20.7,-6); fx(sw,22.18,0); fx(spk,22.25,-8,0,1.4); fx(sw,22.55,-4,0,.8); fx(filt(thud,None,400),23.10,-6); fx(rat,23.2,-9)
# the bottom wheel whips chairs round
for i,q in enumerate((24.6,25.26,25.95,26.6,27.2)): fx(ld(W2_,fi=.1,fo=.3),q,-5,.6*(-1)**i,1.3); fx(chain,q+.18,-7,.5*(-1)**i); fx(metal,q+.2,-12,.5*(-1)**i,1.2)
# people jump and get thrown
for i,q in enumerate((30.4,31.98,32.60,33.55)): fx(ld(W3_,.6,2.4,fi=.2,fo=.6),q-.25,-6,.5*(-1)**i,1.4); fx(snowst2,q+.42,-1,.4*(-1)**i); fx(fall,q+.45,-6,.4*(-1)**i,1.2); fx(filt(thud,None,600),q+.42,-6)
# bar up, poles gone, slide off
fx(lever,34.38,-4); fx(rat,34.45,-9,0,1.4); fx(metal,34.98,-5,0,1.2); fx(glove,35.2,-6); fx(ring,35.35,-7,-.2,1.3); fx(ring,35.5,-9,-.3,1.6); fx(snowhard,36.25,-4,-.3); fx(snowst,36.35,-7,-.3); fx(cloth,36.9,-9); fx(cloth,37.9,-8); fx(glove,38.35,-9)
fx(snowst2,38.93,0); fx(filt(thud,None,500),38.93,-4); fx(slide,39.0,-1,-.1); fx(carve,39.9,-4,-.3); fx(carve,40.5,-6,-.4); fx(ld(W2_,fi=.1,fo=.3),40.0,-6,.5)
# last brake
fx(hyd,41.6,-5); fx(lever2,41.9,-5); fx(metal,42.75,-6); fx(ld(W2_,fi=.1,fo=.3),44.85,-8,0,1.4); fx(btn,45.15,2); fx(sw,45.16,1); fx(clk,45.16,1); fx(filt(thud,None,700),45.16,-2)
fx(hyd,45.45,-2,0,1.2); fx(door,45.70,0); fx(metal,45.70,1); fx(filt(thud,None,500),45.70,1); fx(sq,45.78,-1,0,.9); fx(sq,46.2,-4,0,.65); fx(spk,45.75,-5); fx(thud,46.93,-3); fx(chain,47.0,-6); fx(chain,47.5,-10,.3)
fx(btn,48.57,-3); fx(clk,50.5,-1); fx(clk,51.88,-1); fx(clk,53.6,-2); fx(clk,55.71,-1); fx(btn,56.6,-3)
fx(ld(W3_,.6,2.4,fi=.2,fo=.5),56.75,2); fx(ld(W2_,fi=.1,fo=.3),57.2,2,.2); fx(sq,57.0,-9,0,.6)
q4=lambda t:(1. if t<41 else .9)*(1-.8*ss(22.9,23.1,t)*(1-ss(24.2,24.4,t)))*(.55 if 47<t<54.8 else 1)*(1-ss(46.9,47.0,t)*(1-ss(48.0,48.2,t)))*(ss(.3,.5,t))
M.pulse(q4,0.,54.8,128.); M.kick(7.0,.7); M.kick(45.7,.7); M.chord(46.95,(50,57,62,66,69)); M.chord(55.75,(50,57,62,66),2.2,.16); M.chord(56.95,(38,50,57,62),1.6,.3)
M.out('/root/vt/fall/ski/mix.wav',float(os.environ.get('UNDER',16.5)))

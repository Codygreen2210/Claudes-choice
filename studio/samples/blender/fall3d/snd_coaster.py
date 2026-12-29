from mixer import *
EP='EP' in os.environ; M=Mix('coasterep' if EP else 'coaster');     # EP=1: the episode's ending, on the bucket
fx=M.fx; mp=np.abs(track('coaster','mph')[:,0]); tv=np.arange(len(mp))/30; sp=lambda t:float(np.interp(t,tv,mp)); print('mph',mp.max()); rng=M.rng; A='20261114-20'
rail=ld('r7_00015',5.2,7.6,pk=False); wood=ld(A+'1112_r6_00105',4.6,7.2,pk=False); cheer=ld(A+'1109_r7_00031',2.4,7.4,fi=.05,fo=.5); idle=ld(A+'1106_r7_00004',.3,5.4,pk=False); wind=ld(A+'1106_r7_00016',1,7,pk=False); crane=ld('r10_00028',1.4,6.8,pk=False); gear=ld(A+'1112_r3_00000',2.,7.4,pk=False)
thud=ld(A+'1109_r1_00005',0,1.6,fo=.8); metal=ld(A+'1109_r1_00045'); door=ld(A+'1109_r1_00046',0,2.6,fo=1.2); plate=ld(A+'1115_r1_00070',0,1.2,fo=.6); snap=ld(A+'1112_r8_00034',4.75,5.3,fo=.2); lever=ld(A+'1115_r1_00027'); lever2=ld(A+'1115_r1_00028'); clk=ld('r7_00064'); sq=ld(A+'1112_r8_00023',.7,2.1,fo=.4); spk=ld(A+'1109_r1_00178',.2,1.0,fo=.4); rat=ld(A+'1112_r6_00099',4.4,7.2); chain=ld(A+'1112_r7_00203'); ring=ld(A+'1109_r3_00013'); glove=ld(A+'1109_r1_00090'); cloth=ld(A+'1106_r3_00012'); sw=ld(A+'1106_r6_00090'); btn=ld(A+'1106_r3_00195'); gasp=ld(A+'1115_r9_00020'); hyd=ld(A+'1112_r8_00035',1.2,2.0,fo=.3); creak=ld(A+'1106_r5_00091',.3,2.6,fi=.1,fo=.6); strain=ld(A+'1109_r2_00043',1.8,3.6,fo=.4); down=ld(A+'1112_r7_00254'); hb=ld(A+'1106_r1_00086',0,.8,fo=.1); carb=ld('r6_00024',3.28,3.75,fo=.12); scr=ld('r6_00023',1.5,2.7,fi=.02,fo=.2); rope=ld(A+'1106_r5_00148',.25,1.0); ahh=ld(A+'1112_r6_00010'); strap=ld(A+'1109_r1_00089'); crack=ld(A+'1112_r7_00047'); scr2=ld(A+'1109_r1_00020',.0,2.2,fo=.8)
sm_=lambda t:min(1,sp(t)/18); rate=M.cur(lambda t:max(.05,min(1.8,.4+sp(t)/38)))
M.bed(warp(rail,rate)[:M.N],lambda t:sm_(t)*(1-ss(3.1,3.25,t)),.16); M.bed(warp(wood,rate)[:M.N],lambda t:sm_(t)*(1-ss(3.1,3.25,t)),.12)
M.bed(filt(loop(wind,M.N,1.),180,3200),lambda t:.45*ss(3.4,4.2,t)*(1-ss(9.0,10.,t))+.35*ss(36.2,37,t)*(1-ss(40,41,t))+.5*ss(45.6,46.5,t)*(1-ss(51.5,52.2,t))+.35*ss(51.8,52.6,t),.030)
M.bed(warp(crane,np.full(M.N,.9))[:M.N],lambda t:ss(45.2,45.5,t)*(1-ss(47.7,48.,t)),.075)              # the bucket rising
M.bed(loop(idle,M.N,1.),lambda t:ss(52.,52.8,t)*(1 if EP else 1-ss(56.6,57.3,t)),.030)                               # the park, only while we see it
fx(cheer,.0,-3); fx(scr2,1.35,-12,.3,1.1)
whooshes(M,((.9,.9,-7),(2.4,.7,-7),(5.35,.7,-9),(7.0,.6,-10),(9.3,1.,-9),(16.6,1.,-9),(20.6,.6,-10),(23.6,.7,-9),(30.,.6,-9),(36.1,.6,-11),(40.7,.6,-11),(45.2,.9,-9),(51.9,1.1,-9),(57.0,.6,-9)))
# slam to a stop at the top
fx(sq,2.75,-3,0,1.2); fx(door,3.16,0); fx(plate,3.17,0); fx(filt(thud,None,500),3.18,1); fx(chain,3.25,-4); fx(cloth,3.22,-5); fx(gasp,3.5,-5); fx(creak,3.8,-9,.2,.9); fx(cloth,4.3,-9,-.2); fx(creak,5.6,-11,-.3,.7); fx(glove,7.65,-9,-.2)
fx(filt(strain,None,3000),8.1,-9); fx(rat,8.75,-10)
# three sets of wheels
fx(btn,11.45,-3); 
for q,p in ((12.47,1.0),(13.47,1.12),(14.37,1.25)): fx(clk,q,1,0,p); fx(ring,q+.02,-7,0,p*1.1); fx(btn,q,-2,0,p)
fx(lever2,15.18,-3); fx(metal,15.22,-5)
# why it's stuck
fx(creak,17.9,-10); fx(sq,19.2,-8,0,1.4); fx(crack,19.70,2); fx(plate,19.72,0); fx(snap,19.72,-1); fx(filt(thud,None,600),19.72,0); fx(spk,19.76,-3); fx(ring,19.95,-7,.3,1.4); fx(ring,20.2,-10,-.2,1.7); fx(sq,20.5,-6,0,.6); fx(down,21.6,-6); fx(creak,22.4,-10,0,.8)
# two locks, no power needed
for q in (25.40,25.80): fx(rat,q-.35,-7,(-.4 if q<25.6 else .4),1.3); fx(lever,q,-2,(-.4 if q<25.6 else .4)); fx(clk,q+.03,0)
fx(sw,28.45,-2); fx(spk,28.47,-9); fx(sw,28.70,1); fx(down,28.70,0); fx(filt(thud,None,400),28.72,-3); fx(lever2,29.45,-2); fx(metal,29.52,-3); fx(clk,29.55,0)
# his heart, on the beat we see
q=30.45; k=0
bt=lambda n:(math.pi/2+math.pi*n)/7.2
n0=int(30.4*7.2/math.pi)
for n in range(n0,int(34*7.2/math.pi)+1):
    if 30.4<bt(n)<36.1 and n%2==0: fx(hb,bt(n)-.05,-1)
for n in range(int(34*5.4/math.pi)+1,int(41*5.4/math.pi)):
    q=(math.pi/2+math.pi*n)/5.4
    if 34.2<q<40.6 and n%2==0: fx(hb,q-.05,-1 if q<36.3 else -5)
fx(strain,38.4,-13,0,.7); fx(gasp,39.6,-9)
# he yanks the bar: the locks don't care
for n in range(0,3):
    q=41.05+(math.pi/2+2*math.pi*n)/9.5
    if q<42.6: fx(chain,q-.12,-4); fx(metal,q,-4,0,1.2); fx(clk,q,-1); fx(cloth,q-.15,-8)
fx(glove,43.2,-7); fx(ahh,44.05,-9)
# the bucket
fx(hyd,45.25,-3); fx(filt(thud,None,500),47.85,-4); fx(metal,47.88,-9); fx(rope,47.05,-3); fx(strap,47.2,-3); fx(scr,47.35,-6); fx(carb,47.42,1); fx(carb,48.75,-3,.2,1.2); fx(glove,48.95,-6)
fx(rat,49.05,-3,0,1.5); fx(lever,49.60,1); fx(clk,49.62,1); fx(metal,49.64,-4); fx(ld(W2_,fi=.1,fo=.3),49.65,-5); fx(chain,50.2,-7); fx(strap,50.05,-2); fx(rope,50.25,-5,0,.8); fx(ld(W3_,.6,2.4,fi=.2,fo=.6),50.2,-8); fx(cloth,50.8,-5); fx(filt(thud,None,600),51.40,-2); fx(plate,51.42,-11,0,.8); fx(cloth,51.55,-7)
fx(btn,51.80,-3); fx(clk,52.6,-1); fx(clk,54.5,-1); fx(clk,55.1,-3); fx(clk,56.72,-1); fx(creak,58.3,-9)
if not EP: fx(lever2,57.35,-3); fx(metal,57.42,-6); fx(clk,59.1,-1)
if not EP: fx(ld(W3_,.6,2.4,fi=.2,fo=.5),59.75,1); fx(ld(W2_,fi=.1,fo=.3),60.2,1,.2)
else: fx(rope,59.3,-6,-.2); fx(chain,59.9,-9,.3); fx(cloth,60.3,-8)
lev=lambda t:(1. if t<3.1 else 0 if t<4.3 else .8 if t<9.3 else .9 if t<19.6 else 0 if t<20.6 else .8 if t<28.6 else 0 if t<29.6 else .45 if t<41 else .85 if t<51.4 else .5 if t<57 else .7)
M.pulse(lev,0.,59.2,126.,(40,40,43,38,40,40,45,47)); M.kick(3.18,.8); M.kick(19.72,.7); M.kick(28.7,.6); M.chord(51.45,(52,59,64,68,71)); M.chord(59.15,(52,59,64,68),1.7,.16)
M.out(M.R+'mix.wav',float(os.environ.get('UNDER',16.5)))

from kit_snd import *
M=Mix('esc'); fx=M.fx; vel=cur2('esc','vel'); S0=[0,4.62,10.14,15.36,26.1,30.62,35.66,40.36,44.3,51.42]
ride=ld(A+'1115_r5_00012',20,60,pk=False); mach=ld('r7_00116',5,45,pk=False); rail=ld('r7_00015',5.2,7.6,pk=False); gear=ld(A+'1112_r3_00000',2.,7.4,pk=False); hall=ld(A+'1109_r7_00026',8,60,pk=False); wood=ld(A+'1112_r6_00105',4.6,7.2,pk=False)
box=lambda t,*w:max([ss(a-.12,a+.08,t)*(1-ss(b-.08,b+.12,t)) for a,b in w]); rate=M.cur(lambda t:max(.5,min(1.7,.72+.30*vel(t)))); r2=M.cur(lambda t:max(.05,min(1.9,.35+.45*vel(t))))
M.bed(warp(ride,rate)[:M.N],lambda t:(.55+.25*min(3,vel(t)))*box(t,(0,4.7),(10.1,15.4),(26.1,35.6),(35.7,40.3),(40.4,44.3),(51.4,60))*(1 if vel(t)>.05 else .1),.10)
M.bed(warp(wood,r2)[:M.N],lambda t:min(1,max(0,vel(t)-.7)/2)*box(t,(0,4.7),(10.1,15.4),(26.1,35.6),(35.7,40.3),(40.4,44.3)),.09)
M.bed(warp(gear,r2)[:M.N],lambda t:min(1,.35+vel(t)/2.4)*box(t,(4.6,10.1),(18.4,22.4),(44.3,51.4))*(1 if vel(t)>.05 else 0),.11); M.bed(loop(mach,M.N,1.),lambda t:box(t,(4.6,9.4),(15.4,16.6)),.07)
whips(M,(26.1,30.62,35.66,40.36,44.3,51.42)); whooshes(M,((3.95,1.0,-5),(4.5,.7,-6),(10.0,1.1,-6),(15.35,.9,-6),(18.7,.6,-10),(24.0,.7,-9)))
# the steps let go
fx(plate,1.98,1); fx(filt(thud,None,600),2.0,1); fx(snap,2.0,-2); fx(rat,2.05,-5,0,1.3); fx(gasp,2.22,-4,.3); fx(ld(A+'1109_r1_00020'),2.35,-13,.45,.95); fx(cloth,2.15,-6); fx(ld(A+'1106_r1_00084',0,1.6,fo=.5),2.9,-14,-.4)
# motor, chain, wheel, snap
fx(btn,5.0,-3); fx(chain2,5.55,-6); fx(chain,6.4,-9,0,1.2); fx(lever2,7.05,-6); fx(clk,7.25,-3); fx(sq,8.6,-13,0,.8); fx(ld(A+'1109_r2_00154'),9.38,-3,0,1.1); fx(snap,9.40,2); fx(plate,9.40,1); fx(filt(thud,None,600),9.41,2); fx(chain,9.48,1,.2); fx(chain2,9.62,-1,-.3); fx(spk,9.42,-4); fx(ring,9.5,-4,.3,1.3); fx(chain,9.95,-1,-.2,.8); fx(metal,10.0,-5)
fx(gasp,11.0,-10,-.4); fx(ld(A+'1109_r1_00020'),12.9,-15,.5,1.05); [fx(clk,q,-7,(-1)**i*.5,1.+.05*i) for i,q in enumerate((12.1,12.75,13.3,13.8,14.25,14.65,15.0))]
# main brake grabs a dead motor
fx(plate,16.50,0); fx(clk,16.52,1); fx(sq,16.58,-5,0,.8); fx(metal,16.56,-4); fx(ring,16.7,-8); fx(clk,18.6,-6); fx(gear[:int(1.2*SR)]/np.abs(gear).max(),18.9,-6,0,1.3)
# the wedge
fx(lever,21.76,0); fx(strain,21.95,-4,0,1.3); fx(door,22.04,2); fx(plate,22.05,1); fx(filt(thud,None,500),22.05,2); fx(sq,22.08,-1,0,.7); fx(spk,22.02,-3); fx(spk,22.35,-6,.3,1.2); fx(metal,22.6,-2,0,.7); fx(filt(thud,None,400),22.62,0); fx(creak,22.9,-10,0,.8); fx(clk,23.45,-3); fx(clk,24.12,-3,.2)
# people landing: read straight from the scene
J=json.load(open('/root/vt/ep2/escal/dat/anim.json')); cf=track('esc','cf').reshape(-1,J['NC'],3)[...,0]; F0=min(json.load(open(f'/root/vt/ep2/crowd/web/{w}.json'))['clips']['fallF'][0] for w in 'ABCDE'); hits=[]
for i in range(J['NC']):
    f=cf[:,i]>=F0; f&=cf[:,i]<F0+66; on=np.nonzero(f[1:]&~f[:-1])[0]; hits+=[(o+1)/30 for o in on]
hits=sorted(h for h in hits if 26<h<44.4); print('landings',len(hits)); last=0
for i,h in enumerate(hits):
    fx(body[i%4],h+.50,-4 if h-last>.12 else -8,.5*(-1)**i,.92+.04*(i%5)); last=h
    if i%4==0: fx(cloth,h+.2,-9,.4*(-1)**i)
fx(gasp,26.6,-7,.3); fx(ld(A+'1109_r1_00020'),27.4,-14,-.4); fx(gasp,29.2,-8,-.3,.9); fx(gasp,41.7,-8,.2,.95); fx(ld(A+'1106_r1_00084',0,1.6,fo=.5),42.6,-15,.3)
# he grabs the rail, plants, and the brake hits
fx(glove,31.55,1,-.3); fx(filt(thud,None,900),31.58,-6); fx(body[1],32.28,-4,0,1.2); fx(filt(thud,None,500),32.3,-4); fx(door,34.44,1); fx(sq,34.46,1,0,.75); fx(filt(thud,None,500),34.47,2); fx(plate,34.46,0); fx(cloth,34.55,-3); fx(gasp,34.66,-6); fx(glove,34.6,-4); fx(creak,35.0,-9,0,.8)
# the red button
fx(cloth,38.6,-8); fx(clk,39.66,3); fx(btn,39.66,2); fx(lever,39.68,1); fx(plate,39.74,-3); fx(sq,39.78,-3,.2,.85); fx(filt(thud,None,500),40.08,-2)
# plastic ties
z=ld(A+'1109_r7_00008',0,.5)
for i,q in enumerate((47.42,47.72,48.02)): fx(rat[:int(.22*SR)],q-.14,-3,.2*(i-1),2.1); fx(clk,q+.04,-1,.2*(i-1),1.5)
fx(creak,49.2,-8,0,.9); fx(sq,50.5,-12,0,.6); fx(glove,51.75,0,-.2); fx(clk,51.8,-6); fx(cloth,53.4,-10)
lev=lambda t:(.7 if t<2 else 1. if t<9.36 else 0 if t<10.0 else 1. if t<21.7 else 0 if t<22.8 else .6 if t<26 else 1. if t<34.4 else 0 if t<35.4 else .75 if t<40.2 else .95 if t<51.3 else .55)
M.pulse(lev,0.,54.0,132.,(38,38,41,43,38,38,45,46)); M.kick(2.0,.8); M.kick(9.4,.9); M.kick(22.05,.9); M.kick(34.46,.9); M.chord(35.1,(50,57,62,65,69)); M.chord(51.6,(50,57,62,66,69),2.6,.16)
M.out(M.R+'mix.wav',float(os.environ.get('UNDER',16.5)))

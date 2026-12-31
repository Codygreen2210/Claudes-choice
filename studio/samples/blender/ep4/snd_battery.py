from snd_lib4 import *; from ev import ev
E,S,w,J=ev('battery'); M=Mix('battery'); fx=M.fx; end=M.TOT; CL=J['CLT']
eng=filt(ld(A+'1106_r4_00033',2.4,7.6,pk=False),None,1300); bub=ld(A+'1106_r2_00057',2,7,pk=False); hiss=filt(ld(A+'1106_r1_00067',1,7,pk=False),1800); zap=ld(A+'1109_r1_00178',.2,1.6,pk=False); wind=ld(A+'1106_r7_00016',1,30,pk=False); water=ld(A+'1106_r2_00057',2,7,pk=False)
yard=((0,E['B']),(S[3],E['MA']),(S[4],E['B2']),(S[5],S[6]),(S[7],end)); M.bed(loop(eng,M.N,.6),lambda t:.6*box(t,*yard),.07); M.bed(loop(bub,M.N,.6),lambda t:box(t,(S[2],E['HI']),(E['LK'],S[3])),.07); M.bed(loop(hiss,M.N,.8),lambda t:max(.9*box(t,(E['LK'],S[3])),.45*box(t,(S[1],E['B']),(E['MA'],S[4])),.3*box(t,(S[2],E['HI']))),.06); M.bed(loop(wind,M.N,1.),lambda t:box(t,(E['HI'],E['LK'])),.07); M.bed(loop(zap,M.N,.2),lambda t:box(t,(E['TO'],E['B']-.02),(E['FI'],E['FI']+.5),(E['S3']-.5,S[4]-.05),(E['B2']-.12,E['B2']-.01),(E['ON4'],E['ON4']+.5),(E['ST']+.2,E['ST']+1.0)),.10)
whips(M,[E['C1'],E['C2'],S[1],S[2],E['HI'],E['LK'],S[3],E['MA'],S[4],S[5],E['ST'],S[6],E['EY'],S[7]])
fx(cloth,.1,-5); fx(lever,.35,-5); fx(gasp,.55,-9,0,.8); fx(clk,w(0,'click'),4); fx(clk,w(0,'click')+.16,1,0,.9); fx(filt(thud,None,900),w(0,'click'),-2); fx(chain2,w(0,'jumper'),-8); fx(lever2,E['C2']+.35,-1); fx(sq,E['C2']+.3,-9,0,1.4)
def touch(q): fx(plate,q,-1,0,1.4); fx(spk,q+.02,3); fx(spk,q+.35,0,.2,1.2); fx(spk,q+.7,1,-.2,.9)
def blow(q): fx(boom2,q-.01,5,0,1.2); fx(shot,q-.01,5,0,.8); fx(boom,q,3); fx(thud,q,3); fx(coll,q+.02,1); fx(wcr,q+.03,1,.3); [fx(coll2,q+.45+i*.17,-4-i*.5,.5*(-1)**i,.9+.1*(i%4)) for i in range(8)]; fx(air,q+.08,-3); fx(plate,q+1.05,-3,.4,.8); fx(plate,q+1.5,-6,-.4,1.1)
fx(cloth,S[1]+.2,-5); touch(E['TO']); fx(W3,E['B']-.45,-1); blow(E['B']); fx(gasp,E['B']+.32,-3); steps(M,(E['B']+.30,E['B']+.60),-1)
# inside
fx(plate,S[2]+.05,-5,0,1.1); [fx(btn,w(2,'acid')+i*.33,-9,.3*(-1)**i,1.4) for i in range(4)]; fx(zap[:int(.5*SR)],w(2,'power'),-4); fx(filt(boom2,None,400),E['HI']+.15,-5,0,.7); fx(W1,E['HI']+.4,-5,0,.5); fx(air,w(2,'leaks'),-1,0,.8); fx(air,w(2,'leaks')+.6,-4,.2,.9)
# the loop closes
[fx(btn,S[3]+.4+i*.28,-7,-.6+.12*i,1.+.05*i) for i in range(10)]; fx(plate,E['FI'],0,0,1.3); fx(spk,E['FI'],3); fx(lever,E['FI']-.6,-4); fx(spk,E['S3']-.5,3); fx(spk,E['S3'],3,.2,1.2); fx(ring,E['S3'],-5,0,1.4)
# the car writer
steps(M,(S[4]+.2,S[4]+.7),-6); fx(lever2,S[4]+1.0,-4); fx(cloth,w(4,'still'),-5); fx(plate,E['B2']-.13,0,0,1.4); fx(spk,E['B2']-.12,4); blow(E['B2']); fx(gasp,E['B2']+.35,-4,0,.95); [fx((plate,coll2,gls2)[i%3],E['PC']+.15+i*.2,-6-i*.4,.6*(-1)**i,1.+.12*(i%4)) for i in range(8)]
# one, two, three, four
for i,q in enumerate(CL[:3]+[E['ON4']]): fx(W2,q-.42,-8,.3*(-1)**i,1.2); fx(lever,q+.02,1); fx(clk,q+.10,2); fx(sq,q-.1,-11,0,1.5)
fx(spk,E['ON4']+.03,3); fx(spk,E['ST']+.22,3); fx(spk,E['ST']+.6,0,.2,1.2); M.chord(w(5,'light')-.1,(50,57,62,66,69),2.4,.14)
# frozen, and eyes
[fx(spk,S[6]+.25+i*.16,-7,.3*(-1)**i,1.6+.1*(i%3)) for i in range(7)]; fx(creak,w(6,'swelled')-.2,-1,0,1.2); fx(strain,w(6,'swelled')-.1,-5,0,1.4); fx(thud,w(6,"don't"),2,0,1.3); fx(clk,w(6,"don't"),2); fx(lever2,E['RN']-.35,-2); M.bed(loop(filt(water,700),M.N,.5),lambda t:box(t,(E['RN']-.15,S[7]-.05)),.10); [fx(clk,w(6,'twenty')-.35+i*.13,-6,.4,1.4) for i in range(11)]; fx(ring,w(6,'minutes')+.05,0,.4,1.5); fx(ring,w(6,'minutes')+.2,-2,.4,1.5)
# eyebrows
steps(M,(S[7]+.1,S[7]+.5),-6); fx(filt(eng,None,900)[:int(1.2*SR)] if 0 else door,S[7]+.15,-9); fx(cloth,S[7]+.7,-4); [fx(cloth,S[7]+1.45+i*.32,-10,0,1.6) for i in range(4)]
lev=lambda t:(.7 if t<S[1] else .95 if t<E['B'] else 1. if t<S[2] else .6 if t<S[3] else .8 if t<S[4] else .65 if t<E['B2'] else .9 if t<S[5] else .7 if t<S[6] else .6)
M.pulse(lev,0.,end-.4,122.,(38,38,39,43,38,38,44,43)); [M.kick(q,.9) for q in(E['TO'],E['B'],E['B2'])]; M.chord(end-1.9,(50,57,62,66,69),2.2,.16)
M.out(M.R+'mix.wav',float(os.environ.get('UNDER',16.5)))

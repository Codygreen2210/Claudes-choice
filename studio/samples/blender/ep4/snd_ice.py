from snd_lib4 import *; from ev import ev
E,S,w,J=ev('ice'); M=Mix('ice'); fx=M.fx; sc=cur2('ice','scroll'); V_=lambda t:max(0,(sc(t+.02)-sc(t-.02))/.04)/31.3; end=M.TOT
road=ld(A+'1112_r4_00032',4.,7.6,pk=False); eng=ld(A+'1106_r4_00033',2.4,7.6,pk=False); wind=ld(A+'1106_r7_00016',1,30,pk=False); skid=ld(A+'1106_r5_00093',1.,4.6,pk=False); rate=M.cur(lambda t:max(.35,min(1.25,.45+.7*V_(t))))
hw=((0,S[2]),(S[3],E['SH']),(S[6],S[8])); M.bed(warp(road,rate)[:M.N],lambda t:min(1,.25+V_(t)*1.2)*box(t,*hw),.10); M.bed(warp(filt(eng,None,1500),rate)[:M.N],lambda t:(.35+.6*min(1,V_(t)))*box(t,(0,S[2]),(S[4],E['SH']),(S[6],S[8])),.07); M.bed(loop(wind,M.N,1.),lambda t:box(t,(0,E['IN']),(S[2],S[4]))*(.5+.5*ss(S[3]+.4,E['LET'],t)*(t>S[3])),.07)
whips(M,[E['IN'],S[1],E['Y2'],S[2],S[3],S[4],S[5],E['SEAT'],E['SH'],S[6],E['FT'],E['OUT'],S[7],S[8]])
# it flaps, tears loose, and comes
[fx(creak,q,-6+2*(i%2),.2,1.3+.1*i) for i,q in enumerate((.10,1.3,2.5))]; [fx(filt(plate,300),q,-9,.2,1.5) for q in(.35,1.05,1.75,2.4,3.0,3.4)]; fx(wcr,E['P']-.05,-1); fx(plate,E['P'],0); fx(ring,E['P'],-7,.2,1.4); fx(W1,E['P']+.25,-1,.2,.9); fx(W3,E['P']+.6,-3,0,.8); fx(W1,E['IN']+.35,-2,0,.7); fx(W3,S[1]-.75,2,0,1.); fx(gasp,S[1]-.55,-5)
# the yank
fx(glove,S[1]+.15,1); fx(cloth,S[1]+.2,-3); fx(gasp,S[1]+.35,-7,0,1.05); M.bed(loop(skid,M.N,.3),lambda t:max(box(t,(S[1]+.5,E['Y2']+.6)),.9*box(t,(E['Y2']+.6,S[2]-.05))),.15); fx(creak,E['Y2']+.5,-3,.2,.7); fx(strain,w(1,'roll'),-3,0,.8); fx(W1,E['Y2']+1.0,-3,-.4,.8); fx(thorn(1.4,(1.02,.95)),w(1,'under')-.35,-3,.6)
# the parked trailer: snow, drips, freeze
[fx(btn,S[2]+1.75+i*.21,-13+(i%3),.4*(-1)**i,1.5+.15*(i%4)) for i in range(9)]; [fx(spk,w(2,'froze')+i*.17,-9,.3*(-1)**i,1.5+.1*i) for i in range(5)]; fx(ring,w(2,'turned'),-6,0,1.6); fx(lever,w(2,'thirteen')-.05,-3); fx(W2,w(2,'thirteen')-.1,-6); fx(clk,w(2,'thirteen')+.65,0)
# the wind gets under it
[fx(filt(plate,300),S[3]+.6+i*.24,-10+i*.7,.2*(-1)**i,1.4) for i in range(int((E['LET']-S[3]-.7)/.24))]; fx(creak,S[3]+.9,-5,0,1.2); fx(strain,E['LET']-.5,-4,0,1.2); fx(wcr,E['LET'],0,0,1.1); fx(W1,E['LET']+.1,0,.3,.8); fx(W3,E['LET']+.35,0)
# you fly at it
fx(W2,S[4]+.25,-6,-.3,.6); fx(W2,S[4]+1.6,-7,.3,.55); fx(W3,w(4,"you're")+.0,-3,0,.7); fx(W1,S[5]-1.0,0,0,.6); fx(thorn(.9),S[5]-1.0,-8)
# New York
fx(W1,E['HIT']-.55,-1); fx(boom,E['HIT']-.02,3); fx(gls,E['HIT'],3,-.2); fx(gls2,E['HIT']+.06,2,.3); fx(crash,E['HIT'],1); fx(thud,E['HIT'],2); fx(gls2,E['HIT']+.5,-3,-.4,1.2); fx(body[0],E['SEAT']+.05,0); fx(gasp,E['SEAT']+.25,-5); [fx(gls2,E['SEAT']+.5+i*.55,-11,.3*(-1)**i,1.5) for i in range(5)]; M.bed(loop(skid,M.N,.3),lambda t:.45*box(t,(E['SEAT']+.6,E['SEAT']+2.0)),.12); [fx(clk,E['SH']+.1+i*.66,-3,.3,1.1) for i in range(int((S[6]-E['SH'])/.66))]; fx(ld('r10_00036',0,2.),E['SH']+1.0,-9); fx(thorn(1.3,(.97,.9)),S[6]-1.5,-9,-.3)
# hold it straight
fx(glove,S[6]+.30,1,-.3); fx(glove,S[6]+.38,1,.3); fx(cloth,E['FT']+.3,-5); fx(btn,E['FT']+.55,-1); fx(creak,E['FT']+.6,-8,0,1.4); fx(W1,E['H2']-.5,-2); fx(gls,E['H2'],1); fx(thud,E['H2'],2); fx(plate,E['H2']+.03,0); fx(gls2,E['H2']+.25,-2,.3)
# six seconds
[fx(btn,S[7]+1.05+i*.23,-2,.1*i-.3,1.+.08*i) for i in range(6)]; fx(wcr,E['FALL'],-3); fx(W1,E['FALL']+.3,-3,.2,.8); fx(W3,E['LAND']-.8,-4,0,1.1); fx(gls,E['LAND'],2); fx(crash,E['LAND'],1); fx(thud,E['LAND'],1); fx(gls2,E['LAND']+.12,1,.3); fx(gls2,E['LAND']+.5,-4,-.3,1.3); [fx(gls2,E['LAND']+1.1+i*.33,-12,.3*(-1)**i,1.6) for i in range(5)]
[(fx(gls2,E['NEAR']+.10+i*.10,-3-i*.6,.3*(-1)**i,.8+.12*i),fx(plate,E['NEAR']+.12+i*.12,-6,0,1.2)) for i in range(6)]
# his own roof
br=filt(ld(A+'1106_r3_00012'),900); [(fx(br,S[8]+.10+i*1.35,0,-.1,.75),fx(filt(thud,None,900),S[8]+.62+i*1.35,-2,-.3),fx(cloth,S[8]+.55+i*1.35,-5,-.3,.8)) for i in range(3)]; fx(clk,end-.45,-6)
lev=lambda t:(.7 if t<E['P'] else 1. if t<S[2] else .6 if t<S[3] else .85 if t<S[4] else .7 if t<S[5] else 1. if t<E['SH'] else .55 if t<S[6] else .85 if t<S[7] else .75 if t<S[8] else .6)
M.pulse(lev,0.,end-.35,134.,(38,38,41,43,38,38,45,46)); [M.kick(q,.9) for q in(E['P'],E['HIT'],E['H2'],E['LAND'])]; M.chord(w(5,'lived'),(50,57,62,65,69)); M.chord(end-1.9,(50,57,62,66,69),2.2,.16)
M.out(M.R+'mix.wav',float(os.environ.get('UNDER',16.5)))

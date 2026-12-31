from snd_lib4 import *; from ev import ev
E,S,w,J=ev('hitch'); M=Mix('hitch'); fx=M.fx; end=M.TOT
eng=ld(A+'1106_r4_00033',2.4,7.6,pk=False); skid=filt(ld(A+'1106_r5_00093',1.,4.6,pk=False),None,2200); road=ld(A+'1112_r4_00032',4.,7.6,pk=False); wind=ld(A+'1106_r7_00016',1,30,pk=False); rop=ld(A+'1106_r5_00091',.3,2.6,pk=False)
rv=lambda t:1.35+.25*math.sin(t*5) if t<E['BK'] else .8 if t<E['GO'] else 1.2+.5*min(1,(t-E['GO'])/1.5) if t<S[2] else .75 if t<S[3] else .8+.9*ss(S[3],E['SN'],t) if t<S[4] else .7 if t<E['PU'] else .75+.35*ss(E['PU'],E['PU']+2,t)
M.bed(warp(filt(eng,None,1700),M.cur(rv))[:M.N],lambda t:max(box(t,(0,E['DR'])),.35*box(t,(E['DR'],E['GO'])),box(t,(E['GO'],S[2]-.4)),.45*box(t,(S[3],E['WN'])),.6*box(t,(S[3]+.6,E['SN'])),.8*box(t,(E['PU'],E['EN'])),.35*box(t,(E['EN'],end)),.5*box(t,(E['TR'],E['YK']))),.12); M.bed(loop(skid,M.N,.3),lambda t:max(.8*box(t,(0,E['BK']-.1)),box(t,(E['GO']+.15,E['BG'])),.5*box(t,(S[3]+.5,E['SN']))),.12); M.bed(loop(road,M.N,.5),lambda t:.8*box(t,(E['TR'],E['YK'])),.09); M.bed(loop(wind,M.N,1.),lambda t:.9*box(t,(S[4],S[5])),.05)
whips(M,[E['BK'],E['DR'],E['GO'],S[1],S[2],E['TR'],E['YK'],S[3],S[5],E['H1'],E['H2'],S[6],E['PE'],S[7],E['PU'],E['EN']])
mud=filt(thud,None,900); [fx(mud,q,-6+(i%3),.4*(-1)**i,1.2+.15*(i%4)) for i,q in enumerate(np.arange(.12,E['BK'],.17))]; fx(sq,E['DR']-.25,-8,0,.8); fx(cloth,E['DR']+.12,-1); fx(glove,E['DR']+.40,-1); fx(filt(thud,None,700),E['DR']+.76,-3); fx(chain,E['DR']+.72,-6); fx(W2,E['GO']+.05,-3); [fx(mud,E['GO']+.2+i*.16,-7+(i%3),.4*(-1)**i,1.2+.12*(i%4)) for i in range(8)]
# tight, tighter, bang
def tight(t0,t1): fx(filt(thud,None,1200),t0,2); fx(strain,t0+.03,-1,0,1.1); fx(rop,t0+.1,-3,0,.8); fx(creak,(t0+t1)/2,-1,0,1.3); fx(sq,t1-.45,-3,0,.9)
def snap_(q): fx(shot,q-.01,4); fx(boom,q-.01,3,0,1.4); fx(plate,q,3); fx(metal,q+.01,1); fx(ring,q+.04,-2,.2,1.1); fx(coll2,q+.05,-3,.2)
tight(E['TI'],E['BG']); fx(gasp,E['BG']+.35,-6); snap_(E['BG']); L_=S[2]-E['BG']; [fx((W2,W1)[i%2],E['BG']+.25+i*.42,-3+i*.6,.3*(-1)**i,.75) for i in range(int((L_-.5)/.42))]; fx(W3,S[2]-.8,2,0,.9)
# what it is for
fx(ring,S[2]+.25,-5,0,1.1); fx(clk,w(2,'toughest'),-3); [fx(lever2,E['TR']+.5+i*.62,-9,.3,1.1) for i in range(int((E['YK']-E['TR']-.6)/.62))]; fx(W2,w(2,'nice'),-9); tight(E['YK']+.62,S[3]-.15)
# the rubber band
fx(rop,S[3]+.4,-1,0,.7); fx(strain,S[3]+1.4,-3,0,.9); fx(creak,E['SN']-1.6,-2,0,1.1); fx(rop,E['SN']-1.3,0,0,1.1); fx(sq,E['SN']-.6,-2,0,1.1); snap_(E['SN']); n=int((E['WN']-E['SN']-.3)/.38); [fx((W2,W1)[i%2],E['SN']+.2+i*.38,-4+i*.7,.4-.8*i/max(1,n),.8) for i in range(n)]; fx(W3,E['WN']-.62,2,-.2,1.); fx(boom,E['WN']-.02,3); fx(gls,E['WN'],3); fx(gls2,E['WN']+.08,2,.3); fx(crash,E['WN'],1); fx(metal,E['WN']+.35,-2,.3,.8); fx(gls2,E['WN']+.6,-5,-.3,1.3)
# the dad: wind, blinkers, and one far crack.  no more than that
fx(filt(shot,None,900),w(4,'broke'),-7); fx(filt(boom,None,500),w(4,'broke'),-5); [fx(clk,E['D3']+.3+i*.77,-7,.3,.95) for i in range(int((S[5]-E['D3']-.4)/.77))]
# the right way
fx(thud,w(5,'never'),1,0,1.3); fx(clk,w(5,'never'),2); fx(ring,w(5,'steel'),-4,0,.9); fx(clk,w(5,'steel')+.02,-1); fx(plate,E['H2']+.2,-5,0,1.2); fx(lever,E['H2']+.35,-2); fx(plate,E['H2']+1.50,0,0,.9); fx(lever2,E['H2']+1.54,-1); fx(ring,E['H2']+1.95,-4,.2,1.2); fx(clk,E['H2']+2.0,2,.2)
fx(W2,w(6,'heavy')-.2,-6,0,.8); fx(cloth,E['L6']+1.05,2,0,.7); fx(filt(thud,None,700),E['L6']+1.12,-2); steps(M,[E['PE']+.15+i*.24 for i in range(6)],-4,.4); fx(W2,E['PE']+1.0,-6,.2,.7); fx(lever,E['PE']+1.25,-4)
# dig, then easy
d=0; t=S[7]+.05
while t+.9<E['PU']: fx(filt(coll2,None,3500),t+.22,-1,.2,.8); fx(mud,t+.30,0,.2); fx(cloth,t+.55,-7,.2); fx(mud,t+1.15,-2,.3,1.1); fx(gasp,t+.62,-13,.1,.9); t+=1.55
fx(rop,E['PU']+.35,-5,0,.7); fx(filt(thud,None,700),E['PU']+.5,-2); [fx(mud,E['PU']+.7+i*.3,-7,.2*(-1)**i,1.0+.1*(i%3)) for i in range(5)]; fx(ring,E['EN']+.1,-7,.1,.8); fx(metal,E['EN']+.08,-9)
lev=lambda t:(.75 if t<S[1] else 1. if t<E['BG'] else .8 if t<S[2] else .6 if t<S[3] else .9 if t<S[4] else 0. if t<S[5] else .6 if t<S[7] else .7)
M.pulse(lev,0.,end-.3,126.,(38,38,41,43,38,38,45,46)); [M.kick(q,.9) for q in(E['TI'],E['BG'],E['SN'],E['WN'])]; M.chord(S[4]+.2,(38,50,57,62,65),6.,.16); M.chord(w(4,'killed')-.1,(36,48,55,60,63),6.,.16); M.chord(end-1.7,(50,57,62,66,69),1.9,.16)
M.out(M.R+'mix.wav',float(os.environ.get('UNDER',16.5)))

# sound for the show parts, from each story's own recorded effects.  python3 snd_show.py
from kit_snd import *; from edl import cuts,SPLIT,TT
import os; R='/root/vt/ep2/'; ST={k:sf.read(R+f'{k}/stem.wav',always_2d=True)[0].astype(float) for k in('esc','heat','wire')}; LIM={k:TT(k) for k in ST}
def lay(M,p):
    t=0.
    for i,(s,a,d) in enumerate(cuts(p)):
        if s!='split' and a>=LIM[s]-.05: q=[]                                  # extra shots have their own sound below
        else: q=[(k,v[0]) for k,v in SPLIT.items()] if s=='split' else [(s,a)]
        for k,a0 in q: x=ST[k][int(a0*SR):int((a0+d)*SR)].copy(); n=int(.03*SR); x[:n]*=np.linspace(0,1,n)[:,None]; x[-n:]*=np.linspace(1,0,n)[:,None]; i0=int(t*SR); x=x[:max(0,M.N-i0)]; M.BED[i0:i0+len(x)]+=x*(.6 if s=='split' else 1)
        if i: M.fx((W1,W2)[i%2],t-.16,-9,.3*(-1)**i,1.5)
        t+=d
def part(p,f,under=16.5): M=Mix(p); lay(M,p); f(M); M.out(R+f'{p}/mix.wav',under)
def f_open(M): M.pulse(lambda t:.75 if t<6.9 else 1.,0.,12.3,132.); [M.kick(q,.7) for q in(1.05,2.6,4.0,5.2,7.4)]; M.fx(W3,12.2,-4)
def f_l1(M):
    x=loop(ST['esc'][int(52.*SR):int(54.1*SR)],int(2.75*SR),.5); x[-int(.12*SR):]*=np.linspace(1,0,int(.12*SR))[:,None]; M.BED[:len(x)]+=x*.8; hum=filt(loop(ld('r6_00010',4,50,pk=False),M.N,1.),None,2500); M.bed(hum,lambda t:ss(2.5,2.8,t),.05); boil=ld(A+'1106_r2_00057',2,20,pk=False); M.bed(loop(boil,M.N,1.),lambda t:.5*ss(2.6,3.,t),.04)
    M.pulse(lambda t:.75,0.,6.95,126.); M.fx(W3,6.25,-4); M.fx(ld(A+'1106_r1_00089',0,1.,fo=.1),6.3,-7); M.fx(clk,.95,-3); M.fx(W2,2.40,-3); M.fx(clk,4.12,1); M.fx(lever2,4.15,-6); M.fx(creak,5.2,-11); M.kick(6.0,.6); M.fx(clk,6.2,-3)
def f_l2(M):
    x=ST['heat'][int(56.3*SR):int(57.6*SR)]; M.BED[:len(x)]+=x*.5; rain=ld(A+'1106_r3_00110',10,60,pk=False); wind=ld(A+'1106_r7_00016',1,30,pk=False); M.bed(loop(rain,M.N,1.),lambda t:ss(1.45,1.7,t),.06); M.bed(loop(wind,M.N,1.),lambda t:ss(1.45,1.7,t),.05); hum=ld(A+'1106_r7_00012',2,28,pk=False); M.bed(filt(loop(hum,M.N,1.),None,1800),lambda t:.6*ss(1.5,1.8,t)*(1-ss(3.9,4.0,t)),.05)
    M.fx(W2,1.40,-1); M.fx(clk,.05,0); M.fx(cloth,.1,-4); M.bed(filt(loop(ld('r6_00010',4,50,pk=False),M.N,1.),None,2500),lambda t:1-ss(1.4,1.6,t),.06); M.fx(ld(A+'1106_r5_00190',0,4,fo=2.),2.55,-1,-.2); M.fx(snap,3.92,2); M.fx(plate,3.92,0); M.fx(ld(A+'1109_r1_00177'),3.93,1); M.fx(spk,3.98,-2,-.3); M.fx(W1,4.3,-2,.3,.8); M.fx(ld(A+'1106_r1_00089',0,1.2,fo=.4),4.4,-5); M.pulse(lambda t:.75 if t<3.8 else 0,0.,5.2,126.); M.kick(3.92,.9)
def f_end(M):
    M.pulse(lambda t:.65 if t<9.2 else .85,0.,12.6,126.,(38,38,45,43,38,38,43,45)); [M.fx(clk,q,1) for q in(.3,1.5,2.85)]; M.kick(4.87,.7); M.chord(6.9,(50,57,62,66,69)); M.fx(W3,9.1,-3); M.chord(12.55,(50,57,62,66,69),2.,.2)
part('open',f_open); part('link1',f_l1); part('link2',f_l2); part('end',f_end); part('tease',lambda M:(M.pulse(lambda t:.85,0.,M.TOT-.6,126.),M.kick(2.45,.8),M.fx(W1,.02,-7,-.3,1.3),M.fx(clk,.36,0,-.3),M.chord(M.TOT-.75,(50,57,62,66),1.2,.16)))
os.makedirs(R+'title',exist_ok=True); json.dump(dict(total=2.4),open(R+'title/times.json','w')); sf.write(R+'title/narration.wav',np.zeros((int(2.4*SR),1)),SR); M=Mix('title'); s,a,d=cuts('title')[0]; x=ST[s][int(a*SR):int(a*SR)+M.N]; M.kick(.02,1.); M.chord(.02,(38,50,57,62,65,69),3.,.22); M.fx(thud,.0,0); M.fx(door,.0,-3); y=x*1.0+M.FX.y[:M.N]*.12+M.MU[:M.N]*.16; y[-int(.1*SR):]*=np.linspace(1,.0,int(.1*SR))[:,None]; O=Bus(2.4); O.y[:M.N]=y; sf.write(R+'title/mix.wav',O.render(2.4,-15.,-1.8),SR,subtype='PCM_16')

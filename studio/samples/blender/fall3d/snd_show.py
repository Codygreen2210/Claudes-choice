# sound for the show parts: each picture brings its own recorded effects, plus a theme.  python3 snd_show.py
from mixer import *; from edl import cuts,SPLIT
ST={k:sf.read('/root/vt/para/stem.wav' if k=='para' else f'/root/vt/fall/{k}/stem.wav',always_2d=True)[0].astype(float) for k in('ski','coaster','para','coasterep')}
A='20261114-20'; thud=ld(A+'1109_r1_00005',0,1.6,fo=.8); door=ld(A+'1109_r1_00046',0,2.6,fo=1.2); clk=ld('r7_00064'); btn=ld(A+'1106_r3_00195'); whs=[ld(W1_,.1,1.6,fi=.15,fo=.5),ld(W2_,fi=.1,fo=.3)]
def lay(M,p):
    t=0.
    for i,(s,a,d) in enumerate(cuts(p)):
        for q in SPLIT[a].items() if s=='split' else ((s,a),):
            q=(q[0],56.9) if q[0]=='coasterep' else q; x=ST[q[0]][int(q[1]*SR):int((q[1]+d)*SR)].copy(); n=int(.03*SR); x[:n]*=np.linspace(0,1,n)[:,None]; x[-n:]*=np.linspace(1,0,n)[:,None]; i0=int(t*SR); x=x[:max(0,M.N-i0)]; M.BED[i0:i0+len(x)]+=x*(.6 if s=='split' else 1)
        if i: M.fx(whs[i%2],t-.16,-11,.3*(-1)**i,1.5)
        t+=d
def part(p,f,under=16.5):
    M=Mix(p); lay(M,p); f(M); M.out(f'/root/vt/fall/{p}/mix.wav',under)
def f_open(M): M.pulse(lambda t:.7 if t<5.7 else 0 if t<6.1 else 1.,0.,11.6,132.); M.kick(4.72,.6); M.kick(8.2,.6); M.fx(ld(W3_,.6,2.4,fi=.3,fo=.2),11.1,-6)
def f_l1(M):
    M.pulse(lambda t:.8,0.,6.4,126.); [M.fx(btn,q,-1) for q in(.55,.75,.95,1.15)]; [M.fx(clk,q,1) for q in(1.95,2.15,2.38)]
def f_l2(M): M.pulse(lambda t:.8,0.,5.4,126.); M.kick(4.8,.6)
def f_end(M):
    M.pulse(lambda t:.6 if t<14.7 else .8,0.,16.9,126.,(38,38,45,43,38,38,43,45)); M.fx(clk,4.93,1); M.fx(clk,8.51,1); M.chord(10.8,(50,57,62,66,69)); M.chord(17.2,(50,57,62,66,69),2.4,.2)
part('open',f_open); part('link1',f_l1); part('link2',f_l2); part('end',f_end)
for p in('tease_ski','tease_coaster','tease_para'): part(p,lambda M:(M.pulse(lambda t:.8,0.,M.TOT-.6,126.),M.chord(M.TOT-.75,(50,57,62,66),1.2,.16)))
# title card: the train roars by, one big hit, no words
import os; os.makedirs('/root/vt/fall/title',exist_ok=True); json.dump(dict(total=2.4),open('/root/vt/fall/title/times.json','w')); sf.write('/root/vt/fall/title/narration.wav',np.zeros((int(2.4*SR),1)),SR)
M=Mix('title'); x=ST['coaster'][:M.N]; M.kick(.02,1.); M.chord(.02,(38,50,57,62,65,69),3.,.22); M.fx(thud,.0,0); M.fx(door,.0,-3); y=x*1.2+M.FX.y[:M.N]*.12+M.MU[:M.N]*.16; y[-int(.1*SR):]*=np.linspace(1,.0,int(.1*SR))[:,None]; O=Bus(2.4); O.y[:M.N]=y; sf.write('/root/vt/fall/title/mix.wav',O.render(2.4,-15.,-1.8),SR,subtype='PCM_16')

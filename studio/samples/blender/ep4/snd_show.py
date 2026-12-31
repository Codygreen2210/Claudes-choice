# sound for the show parts, from each story's own recorded effects.  python3 snd_show.py [part]
from snd_lib4 import *; from edl import cuts,SPLIT,TT; from labels import W,SUB_END,SUB_TZ
R='/root/vt/ep4/'; ST={k:sf.read(R+f'{k}/stem.wav',always_2d=True)[0].astype(float) for k in('ice','hitch','battery')}; LIM={k:TT(k) for k in ST}; eng=filt(ld(A+'1106_r4_00033',2.4,7.6,pk=False),None,1300); wind=ld(A+'1106_r7_00016',1,30,pk=False); br=filt(ld(A+'1106_r3_00012'),900)
def lay(M,p):
    t=0.
    for i,(s,a,d) in enumerate(cuts(p)):
        q=[(k,v[0]) for k,v in SPLIT.items()] if s=='split' else [(s,a)]
        for k,a0 in q:
            x=ST[k][int(a0*SR):int((a0+d)*SR)].copy()
            if len(x)<int(.1*SR): continue
            n=int(.03*SR); x[:n]*=np.linspace(0,1,n)[:,None]; x[-n:]*=np.linspace(1,0,n)[:,None]; i0=int(t*SR); x=x[:max(0,M.N-i0)]; M.BED[i0:i0+len(x)]+=x*(.5 if s=='split' else 1)
        if i: M.fx((W1,W2)[i%2],t-.16,-9,.3*(-1)**i,1.5)
        t+=d
def part(p,f,under=16.5): M=Mix(p); lay(M,p); f(M); M.out(R+f'{p}/mix.wav',under)
def sub(M,t): M.fx(btn,t+.02,-2); M.fx(clk,t+.96,3); M.fx(ld(A+'1106_r3_00195'),t+.97,0); M.fx(ld('r6_00061',0,1.4,fo=.7),t+1.12,-3)
CT=lambda p:np.cumsum([0]+[c[2] for c in cuts(p)])
def f_open(M): c=CT('open'); M.pulse(lambda t:.75 if t<8.6 else 1.,0.,M.TOT-.3,134.); [M.kick(q,.7) for q in(.02,c[2],c[4],c[6])]; M.fx(W3,M.TOT-.45,-4)
def f_l1(M): M.fx(br,.2,-1,0,.75); M.fx(cloth,.75,-4); M.fx(filt(thud,None,900),.9,-4); c=CT('link1'); M.fx(ring,c[1]+.2,-5,0,1.1); M.bed(loop(eng,M.N,.6),lambda t:ss(c[1]+1.9,c[1]+2.2,t),.06); [M.fx(lever2,c[1]+2.3+i*.5,-8,.3,1.1) for i in range(3)]; M.pulse(lambda t:.7,0.,M.TOT-.2,126.)
def f_l2(M): c=CT('link2'); M.bed(loop(eng,M.N,.6),lambda t:1-ss(c[1]-.1,c[1]+.1,t),.06); M.fx(ring,.3,-8); M.fx(spk,c[1]+.35,1); M.fx(spk,c[1]+1.3,3); M.fx(plate,c[1]+1.3,-1,0,1.4); M.pulse(lambda t:.7 if t<c[1] else 1.,0.,M.TOT-.2,138.); M.kick(c[1],.9)
def f_end(M): c=CT('end'); w=W('end'); M.pulse(lambda t:.65 if t<c[5] else .85,0.,M.TOT-.9,126.,(38,38,45,43,38,38,43,45)); [M.kick(q,.7) for q in(.1,c[1],c[2])]; M.chord(w(1,'sitting'),(50,57,62,66,69)); M.fx(W3,c[5]-.4,-3); sub(M,SUB_END); M.chord(M.TOT-1.5,(50,57,62,66,69),2.,.2)
def f_tz(M): c=CT('tease'); M.pulse(lambda t:.85,0.,M.TOT-.6,126.); [M.kick(q,.8) for q in c[1:4]]; sub(M,SUB_TZ); M.fx(clk,c[2]+.2,0,-.3); M.chord(M.TOT-.75,(50,57,62,66),1.2,.16)
for p_,f_ in(('open',f_open),('link1',f_l1),('link2',f_l2),('end',f_end),('tease',f_tz)):
    if not sys.argv[1:] or p_ in sys.argv[1:]: part(p_,f_,18.5 if p_=='link2' else 16.5)
    if p_=='end' and (not sys.argv[1:] or p_ in sys.argv[1:]): y,q=sf.read(R+'end/mix.wav',always_2d=True); n=int(.55*SR); y[-n:]*=(np.linspace(1,0,n)**1.5)[:,None]; sf.write(R+'end/mix.wav',y,q,subtype='PCM_16')
if sys.argv[1:]: sys.exit()
os.makedirs(R+'title',exist_ok=True); json.dump(dict(total=2.4),open(R+'title/times.json','w')); sf.write(R+'title/narration.wav',np.zeros((int(2.4*SR),1)),SR); M=Mix('title'); s,a,d=cuts('title')[0]; x=ST[s][int(a*SR):int(a*SR)+M.N]; M.kick(.02,1.); M.chord(.02,(38,50,57,62,65,69),3.,.22); M.fx(thud,.0,0); M.fx(door,.0,-3); y=x*1.0+M.FX.y[:M.N]*.12+M.MU[:M.N]*.16; y[-int(.1*SR):]*=np.linspace(1,.0,int(.1*SR))[:,None]; O=Bus(2.4); O.y[:M.N]=y; sf.write(R+'title/mix.wav',O.render(2.4,-15.,-1.8),SR,subtype='PCM_16')

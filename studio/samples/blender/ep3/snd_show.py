# sound for the show parts, from each story's own recorded effects.  python3 snd_show.py
from snd_lib3 import *; from edl import cuts,SPLIT,TT,TG,TR_
import os,sys; R='/root/vt/ep3/'; ST={k:sf.read(R+f'{k}/stem.wav',always_2d=True)[0].astype(float) for k in('tire','gas','train')}; LIM={k:TT(k) for k in ST}
bell=ld(A+'1109_r6_00074',0,8,pk=False); fr=ld(A+'1109_r1_00245',0,8,pk=False); night=ld('r6_00011',0,8,pk=False)
def headon(M,t0,d,g=1.):
    """the train coming straight at us"""
    c=lambda t:min(1,max(0,(t-t0)/d))**1.6*(1 if t0<=t<=t0+d else 0); M.bed(loop(fr,M.N,.8),lambda t:g*(.12+.88*c(t))*(1 if t0<=t<=t0+d else 0),.17); M.bed(loop(bell,M.N,.3),lambda t:.8*(1 if t0<=t<=t0+d else 0),.06); M.fx(horn(1.0),t0+.35,-7); M.fx(horn(1.5,(1.,1.03)),t0+1.7,-1)
def lay(M,p):
    t=0.
    for i,(s,a,d) in enumerate(cuts(p)):
        if s!='split' and a>=LIM[s]-.05: q=[]                                  # extra shots have their own sound below
        else: q=[(k,v[0]) for k,v in SPLIT.items()] if s=='split' else [(s,a)]
        for k,a0 in q: x=ST[k][int(a0*SR):int((a0+d)*SR)].copy(); n=int(.03*SR); x[:n]*=np.linspace(0,1,n)[:,None]; x[-n:]*=np.linspace(1,0,n)[:,None]; i0=int(t*SR); x=x[:max(0,M.N-i0)]; M.BED[i0:i0+len(x)]+=x*(.5 if s=='split' else 1)
        if i: M.fx((W1,W2)[i%2],t-.16,-9,.3*(-1)**i,1.5)
        t+=d
def part(p,f,under=16.5): M=Mix(p); lay(M,p); f(M); M.out(R+f'{p}/mix.wav',under)
def f_open(M): M.pulse(lambda t:.75 if t<8. else 1.,0.,12.3,134.); [M.kick(q,.7) for q in(.45,2.38,5.42,8.16)]; M.fx(W3,12.2,-4)
def f_l1(M): M.fx(clk,.15,-1); M.fx(cloth,.3,-3); M.fx(lever2,1.0,-5); M.fx(glove,1.6,-5); M.fx(W2,2.42,-3); M.bed(loop(night,M.N,1.),lambda t:ss(2.5,2.8,t)*.8,.05); M.bed(filt(loop(ld(A+'1106_r1_00067',1,7,pk=False),M.N,.8),1800),lambda t:ss(2.6,3.4,t)*.8,.05); M.fx(creak,3.5,-9,0,.8); M.pulse(lambda t:.7,0.,4.6,126.); M.fx(W3,4.1,-5)
def f_l2(M): steps(M,(.15,.62,1.08,1.5),-2,-.2,'s'); M.fx(cloth,.1,-4); M.fx(creak,1.2,-9,-.4,1.1); M.fx(W2,1.80,-1); headon(M,1.96,M.TOT-1.96); M.pulse(lambda t:.7 if t<1.9 else 1.,0.,5.7,138.); M.kick(1.96,.9)
def f_end(M):
    M.pulse(lambda t:.65 if t<9.2 else .85,0.,12.6,126.,(38,38,45,43,38,38,43,45)); [M.kick(q,.7) for q in(.12,1.1,2.2)]; M.chord(5.6,(50,57,62,66,69)); M.fx(W3,7.75,-3); M.fx(btn,9.32,-2); M.fx(clk,10.26,3); M.fx(ld(A+'1106_r3_00195'),10.27,0); M.fx(ld('r6_00061',0,1.6,fo=.8),10.42,-3); M.chord(12.55,(50,57,62,66,69),2.,.2)
def f_tz(M):
    M.pulse(lambda t:.85,0.,M.TOT-.6,126.); t1=1.28+1.56+2.36; headon(M,t1,M.TOT-t1,.6); M.kick(1.28,.8); M.kick(3.2,.8); M.fx(btn,6.02,-2); M.fx(clk,6.96,3); M.fx(ld('r6_00061',0,1.4,fo=.7),7.1,-3); M.fx(clk,4.5,0,-.3); M.chord(M.TOT-.75,(50,57,62,66),1.2,.16)
for p_,f_ in(('open',f_open),('link1',f_l1),('link2',f_l2),('end',f_end),('tease',f_tz)):
    if not sys.argv[1:] or p_ in sys.argv[1:]: part(p_,f_)
    if p_=='end' and (not sys.argv[1:] or p_ in sys.argv[1:]): y,q=sf.read(R+'end/mix.wav',always_2d=True); n=int(.55*SR); y[-n:]*=(np.linspace(1,0,n)**1.5)[:,None]; sf.write(R+'end/mix.wav',y,q,subtype='PCM_16')      # the last chord fades out
if sys.argv[1:]: sys.exit()
os.makedirs(R+'title',exist_ok=True); json.dump(dict(total=2.4),open(R+'title/times.json','w')); sf.write(R+'title/narration.wav',np.zeros((int(2.4*SR),1)),SR); M=Mix('title'); s,a,d=cuts('title')[0]; x=ST[s][int(a*SR):int(a*SR)+M.N]; M.kick(.02,1.); M.chord(.02,(38,50,57,62,65,69),3.,.22); M.fx(thud,.0,0); M.fx(door,.0,-3); y=x*1.0+M.FX.y[:M.N]*.12+M.MU[:M.N]*.16; y[-int(.1*SR):]*=np.linspace(1,.0,int(.1*SR))[:,None]; O=Bus(2.4); O.y[:M.N]=y; sf.write(R+'title/mix.wav',O.render(2.4,-15.,-1.8),SR,subtype='PCM_16')

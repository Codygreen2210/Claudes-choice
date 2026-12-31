# sounds shared by episode 4's stories
from kit_snd import *
def horn(d,dop=(1.,1.),chord=(311.,370.,415.,494.,622.),seed=2):
    """a train's five-note air horn"""
    n=int(d*SR); q=np.arange(n)/SR; r=np.linspace(dop[0],dop[1],n); rng=np.random.default_rng(seed); y=np.zeros((n,2))
    for i,f in enumerate(chord):
        ph=2*np.pi*np.cumsum(f*r*(1+.0025*np.sin(2*np.pi*(5.1+i*.4)*q+i)))/SR; v=sum(np.sin(h*ph+.3*h*i)/h**.85*(1 if f*h<5200 else 0) for h in range(1,13)); y[:,0]+=v*(1-.10*i); y[:,1]+=v*(.6+.10*i)
    y=np.tanh(y*.42)+filt(rng.standard_normal((n,2)),900,5200)*.035; e=np.minimum(1,q/.10)*np.minimum(1,(d-q)/.22); return y*e[:,None]/np.abs(y).max()
def thorn(d=1.2,dop=(1.,1.)): return horn(d,dop,(233.,294.,349.))          # the big truck's horn
def steps(M,ts,db_,pan=0.,kind='g'):
    src=ld(A+'1109_r6_00067',0,8,pk=False); on=[.05,.45,1.55,2.4,2.75,3.6,4.35,4.75,5.6]
    for i,t in enumerate(ts): a=on[i%len(on)]; x=src[int(a*SR):int((a+.30)*SR)].copy(); x=x/np.abs(x).max(); k=int(.10*SR); x[-k:]*=np.linspace(1,0,k)[:,None]; x[:80]*=np.linspace(0,1,80)[:,None]; M.fx(x if kind=='g' else filt(x,None,2600),t,db_+(i%2),pan,.95+.04*(i%4))
def feet(part,k='hero',st=1.31):
    """when his feet land, from how far he has gone"""
    h=track(part,k)[:,:2].astype(float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(h,axis=0),axis=1))]; return lambda a,b_:[i/30 for i in range(int(a*30)+1,int(b_*30)) if int(d[i]/st)!=int(d[i-1]/st)]
box=lambda t,*w:max([ss(a-.10,a+.06,t)*(1-ss(b-.06,b+.10,t)) for a,b in w])
boom=ld(A+'1106_r3_00011'); boom2=ld(A+'1106_r4_00090',0,3.,fo=1.); wcr=ld(A+'1115_r1_00072'); coll=ld(A+'1112_r7_00105'); coll2=ld(A+'1112_r7_00102'); gls=ld(A+'1112_r7_00234'); gls2=ld(A+'1109_r1_00038'); air=ld(A+'1109_r1_00187',.9,2.); crash=ld(A+'1109_r1_00143'); shot=ld(A+'1106_r5_00136'); mcr=ld(A+'1115_r2_00049'); wbr=ld(A+'1109_r2_00154')

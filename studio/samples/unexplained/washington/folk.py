from gx import *
MS='/home/claude/claudes-choice/studio/samples/blender/mothsketch/'
def eul(r): (a,b,c)=r; ca,sa,cb,sb,cc,sc=math.cos(a),math.sin(a),math.cos(b),math.sin(b),math.cos(c),math.sin(c); return np.array([[cc,-sc,0],[sc,cc,0],[0,0,1]])@np.array([[cb,0,sb],[0,1,0],[-sb,0,cb]])@np.array([[1,0,0],[0,ca,-sa],[0,sa,ca]])
def T(p=(0,0,0),r=(0,0,0),R=None): M=np.eye(4); M[:3,:3]=eul(r) if R is None else R; M[:3,3]=p; return M
def between(a,b):
    a,b=a/np.linalg.norm(a),b/np.linalg.norm(b); v=np.cross(a,b); c=a@b; K_=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K_+K_@K_/(1+c+1e-9)
# material block for one person: skin eye hair top leg shoe pupil
PEO=lambda hair=(.05,.04,.03),top=(.62,.62,.64),leg=(.10,.10,.11),skin=(.86,.66,.54):[[*skin,0,0,0,.06,.15],[.75,.74,.70,0,0,0,.3,0],[*hair,0,0,0,.25,.2],[*top,0,0,0,.02,.1],[*leg,0,0,0,.02,.1],[.06,.05,.05,0,0,0,.4,.1],[.012,.012,.012,0,0,0,1.2,0]]
ORD=dict(s1=['skin','eye','suit','shoe','hair'],s2=['skin','eye','suit','shoe','hair'],s3=['skin','eye','suit','shoe','hair'],man=['skin','eye','suit','shoe','hair'],guy=['skin','eye','suit','shoe','hair'],gal=['skin','hair','eye','suit','shoe'],gal2=['skin','eye','suit','hair','shoe'],tot=['skin','hair','eye','suit','shoe'])
class Folk:
    def __init__(s,f,x=0,y=0,yaw=0,mat0=0,size=1.,tie=False):
        s.x,s.y,s.yaw,s.sz=x,y,yaw,size; d={k:v for k,v in np.load(('/root/vt/doc7/ppl/' if f in('s1','s2','s3') else MS)+f+'.npz').items()}; J={n:np.float64(v) for n,v in zip(d['JN'],d['J'])}; s.J=J; hz=J['spine05']; s.hz=hz; s.cz=np.array([0,-.01,hz[2]+.12]); s.V=d['V0'].astype(np.float64); s.W=d['W'].astype(np.float64); F=d['F']; ob,pc=d['M']//100,d['M']%100; o=ORD[f]; fc=s.V[np.maximum(F,0)].mean(1); at=lambda k:ob==o.index(k); mi=np.zeros(len(F),np.int64); mi[at('eye')]=1; mi[at('hair')]=2; mi[at('shoe')]=5; su=at('suit')
        for q in np.unique(pc[su]): sel=su&(pc==q); mi[sel]=3 if fc[sel][:,2].max()>hz[2]+.25 else 4
        if f[0]=='s':
            dm=s.W[np.maximum(F,0)].mean(1).argmax(1); arm=dm>=9; wz=hz[2]+.055; mi[su]=np.where(arm[su]|(fc[su,2]>wz+.035),3,4); mi[su&~arm&(fc[:,2]>wz)&(fc[:,2]<=wz+.035)]=5
        ez=s.V[np.unique(F[at('eye')])]; ex=ez[:,1].max(); ey=ez[:,2].mean(); keep=np.ones(len(F),bool)
        if f=='gal': keep&=~(at('hair')&(fc[:,1]>ex-.022)&(fc[:,2]<ey+.030)&(np.abs(fc[:,0])<.062))
        F,mi,ob=F[keep],mi[keep],ob[keep]; s.pose()
        Rs=s.mats(True); s.inv=[np.linalg.inv(m) for m in Rs]; m=Mesh(); base=s.V; q=F; tri=q[:,3]>=0; s.Tr=np.vstack([q[:,:3],q[tri][:,[0,2,3]]]); s.Mt=np.r_[mi,mi[tri]]+mat0; s.Ob=np.r_[mi,mi[tri]]
        # pupils ride with the head
        P=[];pf=[];n=len(s.V)
        for k in(-1,1): e=ez[ez[:,0]*k>0]; c=e.mean(0); r=(e[:,1].max()-e[:,1].min())/2; v,ff=ball((c[0],e[:,1].max()-r*.10,c[2]),r*.50,12,(1,.42,1)); tr=np.vstack([ff[:,:3],ff[:,[0,2,3]]]); pf.append(tr+n); P.append(v); n+=len(v)
        s.V=np.vstack([s.V]+P); w=np.zeros((n-len(s.W),s.W.shape[1])); w[:,2]=1; s.W=np.vstack([s.W,w]); a=np.vstack(pf); s.Tr=np.vstack([s.Tr,a]); s.Mt=np.r_[s.Mt,np.full(len(a),6+mat0)]; s.Ob=np.r_[s.Ob,np.full(len(a),6)]
        if f[0]=='s':          # a real belt over the join of shirt and trousers
            bz=hz[2]+.062; vs=np.unique(q[(ob==o.index('suit'))]); vs=vs[vs>=0]; vs=vs[(s.W[vs].argmax(1)<9)]; c=base[vs]; c=c[np.abs(c[:,2]-bz)<.05]; cx,cy=0.,(c[:,1].max()+c[:,1].min())/2; an=np.arctan2(c[:,1]-cy,c[:,0]); rr=np.hypot(c[:,0],c[:,1]-cy); th=np.arange(48)*2*np.pi/48; R_=np.array([rr[np.abs((an-a+np.pi)%(2*np.pi)-np.pi)<.16].max() for a in th]); R_=np.convolve(np.r_[R_[-3:],R_,R_[:3]],np.ones(7)/7,'valid')+.010
            P=np.vstack([np.column_stack([R_*k*np.cos(th),cy+R_*k*np.sin(th),np.full(48,bz+dz)]) for dz,k in((.031,.96),(.029,1.),(-.029,1.),(-.031,.96))]); ff=grid_f(4,48,flip=True); n0=len(s.V); w=np.zeros((len(P),s.W.shape[1])); w[:,0]=1; s.V=np.vstack([s.V,P]); s.W=np.vstack([s.W,w]); g=np.vstack([ff[:,:3],ff[:,[0,2,3]]])+n0; s.Tr=np.vstack([s.Tr,g]); s.Mt=np.r_[s.Mt,np.full(len(g),5+mat0)]; s.Ob=np.r_[s.Ob,np.full(len(g),8)]
        if tie:
            sv=np.unique(q[ob==o.index('suit')]); sv=sv[sv>=0]; SV=base[sv]; col=SV[(np.abs(SV[:,0])<.03)&(SV[:,1]>0)]; zt,zb=J['neck02'][2]-.075,hz[2]+.10; zz=np.linspace(zt,zb,16); wd=np.interp(np.linspace(0,1,16),[0,.06,.10,.85,1],[.024,.020,.017,.040,.004]); P=[]
            yy=[]
            for z_ in zz: c=col[np.abs(col[:,2]-z_)<.035]; yy.append(c[:,1].max() if len(c) else yy[-1])
            yy=np.convolve(np.pad(yy,2,'edge'),np.ones(5)/5,'valid'); yy=np.maximum(yy,np.minimum.accumulate(yy))+.013
            for z_,y_,w_ in zip(zz,yy,wd): P+=[(-w_,y_-.004,z_),(0,y_+.004,z_),(w_,y_-.004,z_)]
            P=np.array(P); n0=len(s.V); near=sv[((SV[None]-P[:,None])**2).sum(2).argmin(1)]; s.V=np.vstack([s.V,P]); s.W=np.vstack([s.W,s.W[near]]); g=[]
            for i in range(15):
                for j in(0,1): a0=i*3+j; g+=[(a0,a0+1,a0+4),(a0,a0+4,a0+3),(a0,a0+4,a0+1),(a0,a0+3,a0+4)]
            g=np.array(g)[::1]; g=np.array([x for i,x in enumerate(g) if i%4<2])+n0; s.Tr=np.vstack([s.Tr,g]); s.Mt=np.r_[s.Mt,np.full(len(g),2+mat0)]; s.Ob=np.r_[s.Ob,np.full(len(g),9)]
    def pose(s,ph=0.,amp=0.,lean=0.,look=0.,nod=0.,roll=0.,t=0.,twist=0.,arms=None,z0=0.,bend=0.):
        w=math.sin(ph); br=.010*math.sin(t*1.7+s.x*3); J=s.J; s.z0=z0; s.rx=dict(hip=((.012*w*amp,0,-.010-.028*amp+.020*abs(math.cos(ph))*amp),(-lean*.4-bend,-.03*w*amp,.09*w*amp)),ch=(-lean*.7-.04*amp+br,.02*w*amp,twist-.16*w*amp),hd=(lean*.8-nod,roll,look+.10*w*amp)); s.lg=[]; s.am=[]
        for k in(1,-1): q=k*w; th=.46*q*amp+.03*amp+bend; kn=-(max(0,-math.cos(ph)*k)**1.3+.10)*amp-.03; s.lg.append(((th,0,0),(kn,0,0),(-(th+kn)*(1-.55*max(0,-math.cos(ph)*k)*amp),0,0)))
        for i in range(2): q=(-w if i==0 else w); s.am.append(((.40*q*amp+.05,(-1 if i==0 else 1)*-.03,0),(.20+.25*amp+.15*max(0,q)*amp,0,0),(0,0,0)))
        if arms: s.am=[a if a is not None else b for a,b in zip(arms,s.am)]
        return s
    def mats(s,rest=False):
        J=s.J; z=(0,0,0); g=lambda k:z if rest else k; ro=T() if rest else T((s.x,s.y,s.z0),(0,0,s.yaw)); ro=ro if rest else ro@np.diag([s.sz,s.sz,s.sz,1]); hip=ro@T(s.hz+(0 if rest else np.array(s.rx['hip'][0])),g(s.rx['hip'][1])); ch=hip@T(s.cz-s.hz,g(s.rx['ch'])); hd=ch@T(J['neck02']-s.cz,g(s.rx['hd'])); L=[]; A=[]
        for i,S in enumerate('LR'):
            a=hip@T(J['upperleg01.'+S]-s.hz,g(s.lg[i][0])); b=a@T(J['lowerleg01.'+S]-J['upperleg01.'+S],g(s.lg[i][1])); c=b@T(J['foot.'+S]-J['lowerleg01.'+S],g(s.lg[i][2])); L+=[a,b,c]
            q=s.am[i]; mk=lambda p,r:T(p,R=r) if (not rest and isinstance(r,np.ndarray)) else T(p,g(r)); a=ch@mk(J['upperarm01.'+S]-s.cz,q[0]); b=a@mk(J['lowerarm01.'+S]-J['upperarm01.'+S],q[1]); c=b@mk(J['wrist.'+S]-J['lowerarm01.'+S],q[2]); A+=[a,b,c]
        s.chm=ch; return [hip,ch,hd]+L+A
    def reach(s,i,P,pole):                 # wrist i to world point P, elbow toward pole
        J=s.J; S='LR'[i]; s.mats(); M=np.linalg.inv(s.chm); p=(M@np.r_[P,1])[:3]; pol=M[:3,:3]@np.float64(pole); pol/=np.linalg.norm(pol); S0=J['upperarm01.'+S]-s.cz; e0=J['lowerarm01.'+S]-J['upperarm01.'+S]; w0=J['wrist.'+S]-J['lowerarm01.'+S]; l1,l2=np.linalg.norm(e0),np.linalg.norm(w0); d=p-S0; Lr=min(np.linalg.norm(d),(l1+l2)*.995); u=d/np.linalg.norm(d); c=(l1*l1+Lr*Lr-l2*l2)/(2*l1*Lr); q=pol-u*(pol@u); q/=np.linalg.norm(q); e=u*l1*c+q*l1*math.sqrt(max(0,1-c*c)); r=between(e0,e); s.am[i]=(r,between(w0,r.T@(u*Lr-e)),s.am[i][2]); return s
    def mesh(s):
        M=np.array([a@b for a,b in zip(s.mats(),s.inv)]); X=np.einsum('vs,sij->vij',s.W,M[:,:3,:4]); P=np.einsum('vij,vj->vi',X[:,:,:3],s.V)+X[:,:,3]; o=Mesh(); o.X=f4(P); o.Nr=f4(normals(P,s.Tr)); o.Tr=np.ascontiguousarray(s.Tr,np.int32); o.Mt=np.ascontiguousarray(s.Mt,np.int32); o.Ob=np.ascontiguousarray(s.Ob,np.int32); s.P=P; return o
I3=np.eye(3)

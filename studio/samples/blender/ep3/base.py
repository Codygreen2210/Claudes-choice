# shared by episode 3's stories: the pickup's seat, wheel and door, a man who can sit, stand, squat, walk and run, and his hands.   exec after setting ST (folder name)
import os,sys; EP='/root/vt/ep3/'; OUT=EP+ST+'/'; BLEND='/root/vt/brk/man.blend'; exec(open('/home/claude/claudes-choice/studio/samples/blender/fall3d/core.py').read())
QUICK='--cam' in sys.argv; FITS='--fit' in sys.argv; hands_on('skin'); b=math.radians; V=lambda x,y,z:Vector((x,y,z)); AN=hd('foot.L').z; HIP=hd('upperleg01.L').z+.02
FLZ=.58; SEAT=.905; HG=V(.95,-.62,0); DL=1.17; SWC=V(.42,-.20,1.255); SWR=.185; SWT=b(-26); PS=V(.42,.30,SEAT+.105)
swF=lambda an:SWC+V(math.cos(an)*SWR,math.sin(an)*SWR*math.sin(SWT),math.sin(an)*SWR*math.cos(SWT)); tng=lambda an:V(-math.sin(an),math.cos(an)*math.sin(SWT),math.cos(an)*math.cos(SWT)); AL,AR=b(30),b(150)
def Wm(d): return Matrix.Translation(d['p'])@Matrix.Rotation(b(d['yaw']),4,'Z')@Matrix.Rotation(b(d['lean']),4,'X')@Matrix.Rotation(b(d.get('tilt',0)),4,'Y')@Matrix.Translation((0,0,-HIP))
SIT=lambda **k:dict(dict(p=PS.copy(),yaw=0.,lean=-4.5,hunch=6.,twist=0.,look=0.,nod=4.,feet=[V(.60,-.47,FLZ+AN+.045),V(.30,-.485,FLZ+AN+.045)],fp=[-28.,-28.],knee=.34,kz=.35),**k)
STAND=lambda x=0,y=0,yaw=0.,**k:dict(dict(p=V(x,y,HIP-.03),yaw=yaw,lean=0.,hunch=4.,twist=0.,look=0.,nod=2.,feet=None,fp=[0.,0.],knee=.16,kz=-.1,sp=.10),**k)
def torso(d):
    """body, neck and legs from a pose; returns the body's matrix"""
    W=Wm(d); reset(); yw=Matrix.Rotation(b(d['yaw']),3,'Z'); lk,nd=d['look'],d['nod']
    if d['feet'] is None: d['feet']=[V(d['p'].x,d['p'].y,0)+yw@V(s*d['sp'],0,AN+.012) for s in(1,-1)]
    for n,w_ in(('spine04',.3),('spine03',.35),('spine02',.35)): rx(n,(1,0,0),b(d['hunch']*w_)); rx(n,(0,0,1),b((lk*.12+d['twist'])*w_)); rx(n,(0,1,0),b(d.get('side',0)*w_))
    nk=-d['lean']*.6-d['hunch']*.35; rx('neck01',(1,0,0),b((nd+nk)*.4)); rx('head',(1,0,0),b((nd+nk)*.6)); rx('neck01',(0,0,1),b((lk-d['twist'])*.38)); rx('head',(0,0,1),b((lk-d['twist'])*.52)); I=W.inverted()
    for sg,k,f_,fp in((1,'L',d['feet'][0],d['fp'][0]),(-1,'R',d['feet'][1],d['fp'][1])):
        kn=d.get('knees'); pol=(d['p']+yw@V(sg*d['knee'],-2.,d['kz'])) if not kn else kn[0 if sg>0 else 1]; limb('upperleg01.'+k,'lowerleg01.'+k,'foot.'+k,I@f_,I@pol); fy=d.get('fyaw',(0,0))[0 if sg>0 else 1]; Rw=yw@Matrix.Rotation(b(fy),3,'Z')@Matrix.Rotation(b(fp),3,'X'); q=(I.to_3x3()@Rw@(gm('foot.'+k)@REST_['foot.'+k].inverted()).to_3x3().transposed()).to_quaternion(); turn('foot.'+k,q)
    return W
# ---------- hands: every one is (wrist point, turn/bend/side, shape, elbow pole), all in the body's own space
def hw(W,k,T,pole,palm,fing,shape): I=W.inverted(); R=I.to_3x3(); return aim(k,I@T,I@pole,R@palm,R@fing,shape)
def cand(W,k,T,pole,palm,fing,shape): a_,_=hw(W,k,T,pole,palm,fing,None); I=W.inverted(); return (I@T,a_,mix(shape,shape,0),I@pole)
def loc(k,T,pole,palm,fing,shape): a_,_=aim(k,T,pole,palm,fing,None); return (T,a_,mix(shape,shape,0),pole)
def bl(A,B_,w,arc=V(0,0,0)):
    if w<=0: return A
    if w>=1: return B_
    return (A[0].lerp(B_[0],w)+arc*math.sin(math.pi*w),tuple(x+(y-x)*w for x,y in zip(A[1],B_[1])),mix(A[2],B_[2],w),A[3].lerp(B_[3],w))
def setq(k,q): arm(k,q[0],q[3]); set_hand(k,*q[1],q[2])
def chest(): CH=gm('spine02')@REST_['spine02'].inverted(); return CH,CH.to_3x3()
def straight(k,x,y,z,px,py,pz,palm,shape):
    """a hand at a chest-space point with a straight wrist, so it can swing without ever twisting"""
    sg=1 if k=='L' else -1; CH,C3=chest(); T=CH@V(sg*x,y,z); pole=CH@V(sg*px,py,pz); arm(k,T,pole); f=(hd('wrist.'+k)-hd('lowerarm01.'+k)).normalized(); a_,_=aim(k,T,pole,C3@V(sg*palm[0],palm[1],palm[2]),f,None); return (T.copy(),a_,mix(shape,shape,0),pole)
def hang(k,u=0.): sg=1 if k=='L' else -1; return loc(k,V(sg*(.29+.008*math.sin(u)),-.03+.012*math.sin(u+1),HIP-.10),V(sg*.6,1.2,1.1),V(-sg,.15,0),V(0,-.25,-1),'relaxed')
def lids(c):
    for k in 'LR': rx('orbicularis03.'+k,(1,0,0),b(27*c)); rx('orbicularis04.'+k,(1,0,0),b(-9*c))
blink=lambda t:max(0,1-abs(((t*.37+.3)%1)*2.7-.12)/.10)
GR={}; HOV=[]
import pickle,hashlib
en=lambda x:('M',[list(r) for r in x]) if isinstance(x,Matrix) else ('V',list(x)) if isinstance(x,Vector) else ('T',[en(y) for y in x]) if isinstance(x,tuple) else ('L',[en(y) for y in x]) if isinstance(x,list) else ('D',{k:en(y) for k,y in x.items()}) if isinstance(x,dict) else ('S',x)
de=lambda x:Matrix(x[1]) if x[0]=='M' else Vector(x[1]) if x[0]=='V' else tuple(de(y) for y in x[1]) if x[0]=='T' else [de(y) for y in x[1]] if x[0]=='L' else {k:de(y) for k,y in x[1].items()} if x[0]=='D' else x[1]
def fit(name,k,d,c,ax,r,palms,fins,poles,h=.06,start='cup'):
    """grips are slow to find, so each one is kept on disk"""
    q=EP+'grip_'+hashlib.md5(repr((k,sorted((a,str(x)) for a,x in d.items()),str(c),str(ax),r,str(palms),str(fins),str(poles),h,str(start))).encode()).hexdigest()[:12]+'.pkl'
    if os.path.exists(q): GR[name]=de(pickle.load(open(q,'rb'))); torso(dict(d)); return
    _fit(name,k,d,c,ax,r,palms,fins,poles,h,start); pickle.dump(en(GR[name]),open(q,'wb'))
def _fit(name,k,d,c,ax,r,palms,fins,poles,h=.06,start='cup'):
    best=None; W=torso(dict(d)); I=W.inverted(); R3=I.to_3x3(); c_=I@c; a_=(R3@ax).normalized()
    for po in poles:
        for palm in palms:
            for fin in fins:
                torso(dict(d))
                try: off,sh,_=hold_bar(k,c_,a_,r,(R3@V(*palm)).normalized(),(R3@V(*fin)).normalized(),I@V(*po),h=h,start=start,say=False)
                except Exception: continue
                rel=hold_bar.rel; G=handframe(k); D_=bar_d(c_,a_,r,h); tips=[D_(hskin(k,fsel(k,i,3))).min() for i in(1,2,3,4,5)]; rd=_read(k); al=abs(G.col[0].dot(a_)); q=-al+sum(min(.03,max(0,x))*14 for x in tips)+.5*(rd[1]/45)**2+.35*(rd[0]/70)**2
                if best is None or q<best[0]: best=(q,sh,rel,I@V(*po),round(al,2),[round(x*1000) for x in tips],[round(x) for x in rd],V(*po))
    print('grip',name,round(float(best[0]),2),'across',best[4],'tips mm',best[5],'turn/bend/side',best[6]); GR[name]=best
def barM(W,c,ax): I=W.inverted(); x=(I.to_3x3()@ax).normalized(); z=V(0,0,1) if abs(x.z)<.8 else V(0,1,0); y=z.cross(x).normalized(); z=x.cross(y); A=Matrix((x,y,z)).transposed().to_4x4(); A.translation=I@c; return A
def held(name,k,W,c,ax,pole=None): g=GR[name]; I=W.inverted(); po=I@(pole or g[7]); T_,tb,ov=lock(k,barM(W,c,ax),g[2],po,g[1]); HOV.append((round(ov,1),name)); return (T_.copy(),tb,g[1],po)
WAX=V(0,-math.cos(SWT),math.sin(SWT)); WF={}
def wrot(st): return Matrix.Translation(SWC)@Matrix.Rotation(st,4,WAX)@Matrix.Translation(-SWC)
def fit_wheel():
    pk=EP+'wheel.pkl'
    if os.path.exists(pk): q=de(pickle.load(open(pk,'rb'))); GR.update(q[0]); WF.update(q[1]); return
    _fit_wheel(); pickle.dump(en(({k:GR[k] for k in('wheelL','wheelR')},WF)),open(pk,'wb'))
def _fit_wheel():
    """the hands are fixed to the rim and turn with it.  Of every way to hold it, keep the one a real wrist can hold through the whole turn"""
    for k,A,po in(('L',AL,((1.0,.35,.75),(.85,.5,.6),(1.0,.1,.55))),('R',AR,((-.16,.35,.75),(0.,.5,.6),(-.16,.1,.55)))):
        sg=1 if k=='L' else -1; W=torso(SIT()); W0=W.copy(); c,ax=swF(A),tng(A); F0=W0@barM(W0,c,ax); best=None
        for p_ in po:
            f0=(c-V(*p_)); f0=V(f0.x,f0.y,f0.z).normalized()
            for df in(V(0,0,0),V(0,0,.35),V(0,-.3,-.1)):
                f_=(f0+df).normalized()
                for s2 in(-1,):
                    pl=ax.cross(f_)*s2
                    if pl.y>-.1 and pl.z>-.1: continue
                    fit('w_',k,SIT(),c,ax,.0152,[tuple(pl)],[tuple(f_)],[p_],h=.05); g=GR['w_']; ov=[]
                    for st in np.linspace(-24,24,9)*b(1): torso(SIT()); I=W0.inverted(); T_,tb,o=lock(k,I@wrot(st)@F0,g[2],I@V(*p_),g[1]); ov.append(o)
                    q=g[0]+max(ov)*.12+sum(ov)*.02
                    if best is None or q<best[0]: best=(q,g,p_,[round(o) for o in ov])
        GR['wheel'+k]=best[1]; WF[k]=(F0,V(*best[2])); print('WHEEL',k,round(best[0],2),'tips',best[1][5],'turn/bend/side',best[1][6],'give over the turn',best[3])
def wheel(W,k,st=0.):
    F0,p_=WF[k]; I=W.inverted(); g=GR['wheel'+k]; T_,tb,ov=lock(k,I@wrot(st*.8)@F0,g[2],I@p_,g[1]); HOV.append((round(ov,1),'wheel'+k)); return (T_.copy(),tb,g[1],I@p_)
# ---------- walking and running: feet stay where they land.  s = metres along the path, path(s) -> (x, y, heading in degrees)
GAIT=dict(walk=dict(st=1.36,du=.62,lift=.11,h=-.045,bob=.018,lean=3.,hun=5.,wd=.075,sw=1.),run=dict(st=2.62,du=.34,lift=.34,h=-.085,bob=.035,lean=11.,hun=9.,wd=.055,sw=1.))
def gait(path,s,kind='run',amp=1.):
    g=GAIT[kind]; x,y,hd_=path(s); F=[]; P_f=[]; P2=0
    for off in(0.,.5):
        c=s/g['st']+off; k=math.floor(c); u=c-k; mid=lambda j:(j-off+g['du']/2)*g['st']; a=u<g['du']
        if a: q=mid(k); z=0.; w=u/g['du']; pt=(38 if kind=='run' else 26)*ss(.62,1.,w)-(8 if kind=='run' else 16)*(1-ss(0,.22,w))
        else: w=(u-g['du'])/(1-g['du']); q=lerp(mid(k),mid(k+1),sm(0,1,w)); z=g['lift']*math.sin(math.pi*w**.8)*(1. if kind=='run' else .55+.45*(1-w)); pt=lerp(38 if kind=='run' else 26,-8 if kind=='run' else -16,ss(0,1,w))+(34 if kind=='run' else 10)*math.sin(math.pi*min(1,w*1.5))*(w<.67)
        fx,fy,fh=path(q); sg=1 if off==0 else -1; rz=Matrix.Rotation(b(fh),3,'Z'); lift=max(0,math.sin(b(max(0,pt))))*.115; F.append(V(fx,fy,0)+rz@V(sg*g['wd'],0,AN+.012+z+lift)); P_f.append(pt); 
        if off==0: ph=u
    T=2*math.pi; bob=g['bob']*math.cos(2*T*(ph-g['du']/2-(.5-g['du'])/2-(0 if kind=='run' else .25)))
    sw=math.cos(T*(ph-.02)); d=STAND(yaw=hd_); d.update(p=V(x,y,HIP+g['h']+bob),lean=g['lean'],hunch=g['hun'],twist=-9*sw*amp if kind=='run' else -5*sw,feet=F,fp=P_f,knee=.10,kz=-.05,nod=-2.); d['sw']=sw; return d
def swing(k,sw,kind='run'):
    """arms for a walk or run, opposite the leg on the same side"""
    a=(-sw if k=='L' else sw)*.5+.5
    if kind=='run': f=(.150,-.330,1.300); r=(.300,.020,1.010); q=[lerp(x,y,a) for x,y in zip(r,f)]; q[1]-=.10*math.sin(math.pi*a); q[0]+=.05*math.sin(math.pi*a); return straight(k,*q,.55,.95,.95,(-1,.10,-.05),mix('fist','loose',.35))
    f=(.245,-.255,1.000); r=(.300,.130,.905); q=[lerp(x,y,a) for x,y in zip(r,f)]; q[2]-=.03*math.sin(math.pi*a); return straight(k,*q,.55,1.3,1.05,(-1,.15,0),'relaxed')
def bake(POSE,NF,more=lambda i,t,W:{}):
    A={}; t0=time.time()
    for i in range(NF):
        t=i/30; W=POSE(t); r=dict(skin=skinW(W)[:,:3].reshape(-1),hero=np.array(W.translation)*np.array([1,1,0]),**more(i,t,W)); [A.setdefault(k,[]).append(np.asarray(v,np.float32).reshape(-1)) for k,v in r.items()]
    TR={k:np.array(v_,np.float32) for k,v_ in A.items()}; np.savez(OUT+'dat/raw.npz',**TR); print('baked',NF,round(time.time()-t0,1),'s; worst grip give',max(HOV) if HOV else None); return TR
def frames(d0): os.makedirs(OUT+'dat',exist_ok=True)
# ---------- a seat belt that lies on his shirt: points picked on the resting shirt, then carried by it.  -> world points and outward directions, per frame
from mathutils.bvhtree import BVHTree as _BVT
def belt_pts():
    Vc=SKZ['V_cloth'].astype(float); Tc=SKZ['T_cloth']; B=_BVT.FromPolygons(Vc.tolist(),Tc.tolist()); out=[]
    ch=[(lerp(.150,-.150,u),lerp(1.455,1.035,u**.9)) for u in np.linspace(0,1,15)]; lp=[(lerp(-.165,.165,u),1.005-.018*math.sin(math.pi*u)) for u in np.linspace(0,1,11)]
    for L_ in(ch,lp):
        q=[]
        for x,z in L_: h,n,i,_=B.ray_cast(Vector((x,-1.,z)),Vector((0,1,0))); (h,n,i,_)=(h,n,i,_) if i is not None else B.find_nearest(Vector((x,-.10,z))); T_=Tc[i]; A=np.c_[Vc[T_].T,]; q.append((T_,np.linalg.lstsq(np.vstack([Vc[T_].T,np.ones(3)]),np.r_[np.array(h),1.],rcond=None)[0]))
        out.append(q)
    return out
def belt_track(skin,on,A3,off=.011):
    """A3(t)-> world places of: shoulder guide, buckle, outer lap anchor"""
    P=belt_pts(); Wc=SKZ['W_cloth'].astype(float); Vc=np.c_[SKZ['V_cloth'],np.ones(len(SKZ['V_cloth']))].astype(float); R=[]; n=len(P[0])+len(P[1])+4; last=np.zeros((n,6))
    for i in range(NF):
        t=i/30
        if on(t):
            S=skin[i].reshape(-1,3,4).astype(float); a=A3(t); rows=[]
            for q,(e0,e1) in zip(P,((a[0],a[1]),(a[1],a[2]))):
                pp=[]; nn=[]
                for T_,w in q: X=np.einsum('vb,bij,vj->vi',Wc[T_],S,Vc[T_]); m=np.cross(X[1]-X[0],X[2]-X[0]); m/=np.linalg.norm(m); pp.append(X.T@w); nn.append(m)
                nn=np.array(nn); nn=np.array([nn[max(0,j-2):j+3].mean(0) for j in range(len(nn))]); nn/=np.linalg.norm(nn,axis=1,keepdims=True); pp=np.array(pp)+nn*off; pp[1:-1]=pp[1:-1]*.5+(pp[:-2]+pp[2:])*.25
                rows+=[np.r_[e0,nn[0]]]+[np.r_[p_,m_] for p_,m_ in zip(pp,nn)]+[np.r_[e1,nn[-1]]]
            last=np.array(rows)
        R.append(last.reshape(-1).copy())
    return np.array(R,np.float32)

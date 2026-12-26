# exec'd inside scene.py: MakeHuman bodies (CC0) skinned onto a few empties. facing +y, own left = -x
def T4(e): return np.array(e.matrix_world)
SK=mat('skin',(.60,.42,.32),None,.6,.35); PUP=mat('pup',(.02,.015,.012),None,.2,.6); EYW=mat('eyew',(.75,.72,.66),None,.3,.5); DKH=mat('dkh',(.055,.036,.024),None,.5,.4); GYH=mat('gyh',(.40,.38,.35),None,.6,.3); BRH=mat('brh',(.12,.075,.04),None,.6,.3)
LEA=vary(mat('leather',(.20,.105,.055),None,.42,.5),(.13,.066,.035),7,.4,.6,.25,26,True,.01); SLK=mat('slk',(.12,.13,.17)); SWT=vary(mat('sweater',(.36,.37,.44)),(.27,.28,.34),9,.4,.6,.3,60,True,.006); PT2=mat('pt2',(.17,.15,.14)); STR=vary(mat('kid',(.50,.40,.28)),(.40,.31,.21),9,.4,.6,.2,60,True,.005); JNS=mat('jns',(.10,.13,.20)); SHO=mat('sho',(.10,.075,.055),None,.5,.4)
SHB=vary(mat('plaid',(.34,.36,.42)),(.24,.25,.30),8,.4,.6,.2,60,True,.005); COA=vary(mat('coat',(.42,.38,.31)),(.33,.30,.24),8,.4,.6,.2,50,True,.005); WRK=vary(mat('work',(.30,.31,.33)),(.22,.23,.25),8,.4,.6,.25,50,True,.006); KHK=mat('khk',(.36,.32,.24)); TAN=vary(mat('tan',(.46,.40,.28)),(.38,.33,.23),8,.4,.6,.2,50,True,.005); DRS=vary(mat('drs',(.44,.36,.36)),(.34,.27,.27),8,.4,.6,.2,60,True,.005); GRN_=mat('dgr',(.22,.21,.20))
FILE=dict(roger='guy',steve='guy',linda='gal',mary='gal2',marcella='gal2',tina='tot',digger='man',digger2='man',newell='man',deputy='man',man='man')
_G=['skin','eye','suit','shoe','hair']; _B=['skin','hair','eye','suit','shoe']; _P=['skin','eye','suit','hair','shoe']
WHO=dict(roger=(_G,[BRH,SHB,JNS]),steve=(_G,[DKH,COA,GRN_]),linda=(_B,[BRH,SWT,PT2]),mary=(_P,[DKH,DRS,PT2]),marcella=(_P,[BRH,COA,GRN_]),tina=(_B,[BRH,DRS,GRN_]),digger=(_G,[DKH,WRK,WRK]),digger2=(_G,[GYH,TAN,WRK]),newell=(_G,[DKH,SHB,WRK]),deputy=(_G,[DKH,TAN,KHK]),man=(_G,[DKH,WRK,GRN_]))
def ik(a,f,S,E0,W0,T,pole):
    l1,l2=E0.length,W0.length; d=T-S; L=min(d.length,(l1+l2)*.995); u=d.normalized(); c=(l1*l1+L*L-l2*l2)/(2*l1*L); q=(pole-u*pole.dot(u)).normalized(); e=u*l1*c+q*l1*math.sqrt(max(0,1-c*c)); r=E0.rotation_difference(e); a.rotation_euler=r.to_euler(); w=r.inverted()@(u*L-e); f.rotation_euler=W0.rotation_difference(w).to_euler()
class Person:
    floor=None
    def __init__(s,name,x=0,y=0,yaw=0,hand=0):
        s.x,s.y,s.yaw,s.name=x,y,yaw,name; d={k:v for k,v in np.load(TD+'/'+FILE[name]+'.npz').items()}; J={n:Vector(v) for n,v in zip(d['JN'],d['J'])}; s.J=J; s.root=emp(); hz=J['spine05']; s.hz=hz.z; s.hip=emp(s.root,hz); cz=Vector((0,-.01,hz.z+.12)); s.cz=cz; s.ch=emp(s.hip,cz-hz); s.hd=emp(s.ch,J['neck02']-cz); s.leg=[];s.arm=[];s.ft=[];s.ha=[]
        for S in 'LR':
            l=emp(s.hip,J['upperleg01.'+S]-hz); n=emp(l,J['lowerleg01.'+S]-J['upperleg01.'+S]); f=emp(n,J['foot.'+S]-J['lowerleg01.'+S]); s.leg.append((l,n)); s.ft.append(f)
            a=emp(s.ch,J['upperarm01.'+S]-cz); b=emp(a,J['lowerarm01.'+S]-J['upperarm01.'+S]); h=emp(b,J['wrist.'+S]-J['lowerarm01.'+S]); s.arm.append((a,b)); s.ha.append(h)
        s.segs=[s.hip,s.ch,s.hd,s.leg[0][0],s.leg[0][1],s.ft[0],s.leg[1][0],s.leg[1][1],s.ft[1],s.arm[0][0],s.arm[0][1],s.ha[0],s.arm[1][0],s.arm[1][1],s.ha[1]]; bpy.context.view_layer.update(); R0=np.linalg.inv(T4(s.root)); s.inv=[np.linalg.inv(R0@T4(e)) for e in s.segs]
        s.V=d['V%d'%min(hand,sum(k[0]=='V' for k in d)-1)].astype(np.float64); s.W=d['W'].astype(np.float64); F=d['F']; ob,pc=d['M']//100,d['M']%100; order,(hm,top,leg)=WHO[name]; fc=s.V[np.maximum(F,0)].mean(1); ms=[SK,EYW,hm,top,leg,SHO]; kind=np.array([order.index('skin'),0,0]); mi=np.zeros(len(F),np.int32); at=lambda k:ob==order.index(k)
        mi[at('eye')]=1; mi[at('hair')]=2; su=at('suit'); wz=fc[su][:,2]; 
        for q in np.unique(pc[su]): sel=su&(pc==q); mi[sel]=3 if fc[sel][:,2].max()>s.hz+.25 else 4
        mi[at('shoe')]=5; keep=np.ones(len(F),bool); ez=s.V[np.unique(F[at('eye')])]; ey,ex=ez[:,2].mean(),ez[:,1].max(); s.eyez=ey
        if FILE[name] in('gal',): keep&=~(at('hair')&(fc[:,1]>ex-.022)&(fc[:,2]<ey+.030)&(np.abs(fc[:,0])<.062))       # a fringe cut above the eyes
        s.F=F[keep]; s.o=mesh(name,s.V,[tuple(int(q) for q in f if q>=0) for f in s.F],ms,ix=2); s.o.data.polygons.foreach_set('material_index',mi[keep]); s.o.data.update(); s.eye=(ex,ey)
        for k in(-1,1):
            q=ez[ez[:,0]*k>0]; m=q.mean(0); r_=(q[:,1].max()-q[:,1].min())/2; b=ball(s.hd,Vector((m[0],q[:,1].max()-r_*.10,m[2]))-J['neck02'],r_*.52,PUP,(1,.42,1),ix=2)
        s.pose()
    def limb(s,i,T,pole,w=None):       # hand i (0 left 1 right) to a world point
        bpy.context.view_layer.update(); S='LR'[i]; a,f=s.arm[i]; M=s.ch.matrix_world.inverted(); J=s.J; ik(a,f,Vector(a.location),J['lowerarm01.'+S]-J['upperarm01.'+S],J['wrist.'+S]-J['lowerarm01.'+S],M@Vector(T),(M.to_3x3()@Vector(pole)))
        if w is not None: s.ha[i].rotation_euler=w
    def handto(s,i,m3):                 # turn hand i so its rest frame (fingers -z, palm in) takes world rotation m3
        bpy.context.view_layer.update(); p=s.arm[i][1].matrix_world.to_3x3(); s.ha[i].rotation_euler=(p.inverted()@m3).to_euler()
    def pose(s,ph=0.,amp=0.,lean=0.,look=0.,tilt=0.,roll=0.,z0=0.,t=0.,sit=0.,arms=None,twist=0.,side=0.):
        s.root.location=(s.x,s.y,z0); s.root.rotation_euler=(0,0,s.yaw); w=math.sin(ph); br=.010*math.sin(t*2.2)
        s.hip.location=(.012*w*amp,0,s.hz-.010-.028*amp+.020*abs(math.cos(ph))*amp); s.hip.rotation_euler=(-lean*.4+.12*sit,-.03*w*amp,.09*w*amp); s.ch.rotation_euler=(-lean*.7-.04*amp+br+.06*sit,side+.02*w*amp,twist-.16*w*amp)
        for (h,n),f,k in zip(s.leg,s.ft,(1,-1)):
            q=k*w; th=.46*q*amp+.03*amp+1.38*sit; kn=-(max(0,-math.cos(ph)*k)**1.3+.10)*amp-1.05*sit-.03; h.rotation_euler=(th,-k*.05*sit,0); n.rotation_euler=(kn,0,0); f.rotation_euler=(-(th+kn)*(1-.55*max(0,-math.cos(ph)*k)*amp)*(1-.3*sit),0,0)
        for i,(a,f) in enumerate(s.arm): q=(-w if i==0 else w); a.rotation_euler=(.40*q*amp+.05,(-1 if i==0 else 1)*-.03,0); f.rotation_euler=(.20+.25*amp+.15*max(0,q)*amp,0,0); s.ha[i].rotation_euler=(0,0,0)
        if arms: [setattr(o,'rotation_euler',r) for o,r in zip((s.arm[0][0],s.arm[0][1],s.arm[1][0],s.arm[1][1]),arms)]
        s.hd.rotation_euler=(lean*.8+tilt,roll,look+.10*w*amp)
    def put(s):
        bpy.context.view_layer.update(); M=np.array([T4(e)@i for e,i in zip(s.segs,s.inv)]); X=np.einsum('vs,sij->vij',s.W,M[:,:3,:4]); P=np.einsum('vij,vj->vi',X[:,:,:3],s.V)+X[:,:,3]; s.P=P=P if s.floor is None else np.column_stack([P[:,:2],np.maximum(P[:,2],s.floor+.02*np.tanh((P[:,2]-s.floor)*3+1))]); s.o.data.vertices.foreach_set('co',P.astype(np.float32).ravel()); s.o.data.update(); return P

def odd(b,p):
    r=0
    for d in(Vector((.31,.52,.79)),Vector((-.6,.2,-.77)),Vector((.7,-.7,.1))):
        n=0; q=p.copy()
        for _ in range(12):
            h=b.ray_cast(q,d)
            if h[0] is None: break
            n+=1; q=h[0]+d*1e-4
        r+=n%2
    return r>=2
def part(a,b,gap=.003,zmin=.60):      # cloth and skin give way: whatever of a is inside b is laid back on b's surface
    from mathutils.bvhtree import BVHTree
    t=BVHTree.FromPolygons([Vector(p) for p in b.P],[tuple(int(q) for q in f if q>=0) for f in b.F]); lo,hi=b.P.min(0),b.P.max(0); c=np.nonzero(((a.P>lo)&(a.P<hi)).all(1)&(a.P[:,2]>zmin))[0]; m=0
    for i in c:
        v=Vector(a.P[i]); h=t.find_nearest(v,.09)
        if h[0] is None: continue
        if odd(t,v): a.P[i]=h[0]+(h[0]-v).normalized()*gap; m=max(m,h[3])
    a.o.data.vertices.foreach_set('co',a.P.astype(np.float32).ravel()); a.o.data.update(); return m

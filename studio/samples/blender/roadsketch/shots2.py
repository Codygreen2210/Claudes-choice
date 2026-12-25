from mathutils.bvhtree import BVHTree
def bvh(o,world=True): bpy.context.view_layer.update(); e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me=e.to_mesh(); M=o.matrix_world; b=BVHTree.FromPolygons([M@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]); e.to_mesh_clear(); return b
def fleet(n,nbig): navs(); return [Heli(i%23 in(0,1,3,4,6,7,9,10,12,13,15,16,18,20) if n==23 else True,i) for i in range(n)]
def only(lights,roots):      # these lights touch only the aircraft
    k=bpy.data.collections.new('air')
    for o in list(bpy.data.objects):
        q=o
        while q.parent: q=q.parent
        if q in roots and o.type=='MESH': k.objects.link(o)
    for l in lights: l.light_linking.receiver_collection=k
def seen(Q): bpy.context.view_layer.update(); from bpy_extras.object_utils import world_to_camera_view as w_; c=[w_(sc,co,q) for q in Q]; return sum(.02<p[0]<.98 and .04<p[1]<.97 and p[2]>0 for p in c)
def slot23(i):            # three rings, stacked, 23 places, no two closer than 30 m
    k,j,m=(0,i,7) if i<7 else (1,i-7,8) if i<15 else (2,i-15,8); return (44,52,60)[k],6.2832*j/m+k*.42,(-13,3,19)[k]
def nearest(P): return min((P[i]-P[j]).length for i in range(len(P)) for j in range(i))
if shot=='swarm':
    night(.022,.30); road(-140,200); pines(); forest(-90,170,27,30,5.); dm=Diamond(); FL=fleet(23,14); KW=lamp('AREA',0,(.92,.95,1),40); KW.data.energy=420000; aimat(KW,(-70,-30,60),(0,75,62)); GL=lamp('POINT',0,(.95,.97,1),6); only([KW],[h.root for h in FL]+[dm.root])
    def pose(t):
        f=max(burst(t,[(-.3,1.8)]),.55*burst(t,[(5.2,6.6)])); z=lerp(30,62,ss(0,6,t)); dm.pose((0,75,z),f,t,0,1,16); GL.location=(0,75,z); GL.data.energy=60000; L=dm.lights(.5); Q=[]
        for i,h in enumerate(FL):
            r,a,dz=slot23(i); w=.085; T0=.1+2.9*((i*7)%23)/22; u=clampf((t-T0)/3.4); u=1-(1-u)**2.2; rr=lerp(250,r,u); aa=a+w*t+.35*(1-u); p=V3(rr*math.sin(aa),75+rr*math.cos(aa)*1.0,lerp(70,62+dz,u)+1.2*math.sin(t*.9+i)); 
            q=V3((rr-6*(1-u))*math.sin(aa+.02),75+(rr-6*(1-u))*math.cos(aa+.02),p.z); d=(q-p); mix=ss(.75,1,u); hd=math.atan2(-d.x,d.y); h.pose(p,hd,.16*mix+.05*math.sin(t+i),-.12*(1-mix)-.05,t); Q.append(p); L+=h.lights(t,.8)
        s_=ss(0,9,t); look((.8+wob(t,.10,.4),-88+4*s_,2.4+wob(t,.05,.5,4)),(0,75,lerp(35,66,ss(0,4.5,t))+(6 if VT else 0)),wob(t,.008,.5,3),lerp(18.5,23,ss(1,5.5,t)) if not VT else 22); return dict(L=L,stars=1,near=nearest(Q),seen=seen(Q))
if shot=='leave':
    FL=fleet(23,14); P1=Person('betty',.25,1.25,.05); P2=Person('vickie',3.15,1.05,-.02); KW=lamp('AREA',0,(.92,.95,1),40); only([KW],[h.root for h in FL]+[dm.root])
    def pose(t):
        g=ss(0,10,t)*.55*t; y=95+.9*t*t*1.5; z=44+3.2*t; dm.pose((-.10*t*t,y,z),.75*burst(t,[(.1,1.9),(3.6,5.0)]),t,0,1,14); aimat(KW,(-50,y-70,z+40),(0,y,z)); KW.data.energy=420000; L=dm.lights(.5)
        for i,h in enumerate(FL): r,a,dz=slot23(i); aa=a+.05*t; h.pose((dm.p.x+r*math.sin(aa)*.95,y+r*math.cos(aa),z+dz*.75+math.sin(t+i)),wob(t,.06,.3,i),.03*math.sin(t+i),-.16,t); L+=h.lights(t,.8*(1-ss(7,11,t)))
        car.set(doors=(1.02,1.02)); P1.pose(0,0,-.03,.05*math.sin(t*.5),.12,0,0,t); P1.put(); P2.pose(0,0,-.03,-.12,.12,0,0,t); P2.put(); q=ss(0,10,t)
        look((.35+.5*q+wob(t,.03,.4),-13.5+1.2*q,2.35+wob(t,.025,.5,4)),(.6,20,6.6 if not VT else 4.6),wob(t,.006,.5,3),22 if not VT else 22); return dict(L=L+carL(car,0,.55),stars=1)
if shot=='empty':
    dm.pose((0,0,-90),0,0); [setattr(o,'hide_render',True) for o in bpy.data.objects if o.parent==dm.root or o in(dm.G,)]
    def pose(t):
        d=max(0,t-.4); y=.9*d*d if d<6 else 32.4+10.8*(d-6); br=1-ss(.1,.6,t); car.set(1.7,y,0,0,.012*ss(.3,1,t)*(1-ss(2,3.5,t)),0,(0,0),y); q=ss(0,12,t); look((.35+.3*q+wob(t,.03,.35),-12+1.6*q,2.1+wob(t,.025,.45,4)),(.75,20,4.4 if not VT else 3.8),wob(t,.006,.5,3),24 if not VT else 25); return dict(L=carL(car,0,(.6+.5*br)*(1-.6*ss(6,14,t))),stars=1)
if shot in('chin','twelve'):
    night(.026,.42); road(-60,220); pines(); forest(-30,220,22 if shot=='chin' else 34,34,4.8,clear=(lambda x,y:y<62 and x<0 or x<0 and y<95 and x>-70) if shot=='chin' else None); navs()
if shot=='chin':
    h=Heli(True,0); KW=lamp('AREA',0,(.92,.95,1),14); FF=lamp('AREA',0,(1,.60,.28),14); only([KW,FF],[h.root])
    def pose(t):
        p=V3(-62+9.6*t,78-3.0*t,27-.30*t+.4*math.sin(t*1.1)); h.pose(p,math.atan2(-9.6,-3.0)+.02*math.sin(t),-.05,-.06,t); aimat(KW,(p.x-22,p.y-30,p.z+26),p); KW.data.energy=60000; aimat(FF,(p.x+26,p.y-14,p.z-14),p); FF.data.energy=14000
        look((.6+wob(t,.04,.5),2,2.2+wob(t,.03,.6,4)),(p.x*.93+wob(t,.5,.5,2),p.y,p.z-1.5+wob(t,.3,.5,6)),wob(t,.010,.6,3),(50 if not VT else 32)); return dict(L=h.lights(t),stars=1,P2=[tuple(wc_(q)) for q in()])
if shot=='twelve':
    car=Car(1.7,0); HD=heads(car,900); FL=fleet(12,12); KW=lamp('AREA',0,(.80,.88,1),60); only([KW],[h.root for h in FL])
    def pose(t):
        L=[]; Q=[]; car.set(1.7,2.2*t,0,0,0,.006*math.sin(t*5),dist=2.2*t)
        for i,h in enumerate(FL): r,c=divmod(i,4); p=V3(-104+11.*t+c*35+(r%2)*13,96+r*32+3*math.sin(i*2.1),44+r*4.5+2.2*math.sin(i*1.7)+.8*math.sin(t*.8+i)); h.pose(p,-math.pi/2+.05*math.sin(i),.03*math.sin(t+i),-.12,t); L+=h.lights(t,.9); Q.append(p)
        aimat(KW,(-60,-10,50),(0,120,48)); KW.data.energy=700000; q=ss(0,9,t); look((.3+.3*q+wob(t,.04,.4),-11.5+2.2*t,2.1+wob(t,.03,.5,4)),(.9+2*q,40+2.2*t,11.5 if not VT else 10.5),wob(t,.006,.5,3),22 if not VT else 16.5); return dict(L=L+carL(car,0,.6),stars=1,near=nearest(Q),seen=seen(Q))
if shot=='handle':
    night(.030,.06); car=Car(0,0); P1=Person('betty',-1.27,-.31,-math.pi/2); _d=np.load(TD+'/betty.npz'); P1.V=_d['V1'].astype(np.float64)*.62+_d['V0'].astype(np.float64)*.38; KEY=lamp('AREA',0,(1,.56,.22),1.2); KW=lamp('AREA',0,(.92,.95,1),1.5); HP=V3(*(car.door[0][0].location+car.hl)); road(-8,8)
    hs=[bvh(o) for o in car.door[0][0].children]; sel=np.nonzero(P1.W[:,14]>.3)[0]
    MITT=vary(mat('mitt',(.20,.105,.055),None,.42,.5),(.12,.060,.032),30,.4,.6,.35,60,True,.006); fr=np.random.default_rng(4); V=[];nr,nj=26,40
    hb0=[]; bpy.context.view_layer.update(); P1.pose(); P1.put(); m0=P1.ha[1].matrix_world.inverted(); hb0=np.array([m0@Vector(p) for p in P1.P[P1.W[:,14]>.5]]); hb0=hb0[hb0[:,2]<.03]; ha_=np.arctan2(hb0[:,1]-.004,hb0[:,0]); hr_=np.hypot(hb0[:,0],hb0[:,1]-.004); zb=hb0[:,2].min(); RR=np.zeros((nr+1,nj))
    for i in range(nr+1):
        z=.085-(.105-zb)*i/nr
        for j in range(nj): a=6.2832*j/nj; da=np.abs((ha_-a+math.pi)%(2*math.pi)-math.pi); q=(da<.42)&(hb0[:,2]>z-.022)&(hb0[:,2]<z+.17); RR[i,j]=max(.050 if z>-.02 else .030,hr_[q].max() if q.any() else 0)
    for _ in range(3): RR=np.maximum(RR,(np.roll(RR,1,1)+np.roll(RR,-1,1)+np.vstack([RR[:1],RR[:-1]])+np.vstack([RR[1:],RR[-1:]]))/4)
    for i in range(nr+1):
        u=i/nr; z=.085-(.105-zb)*u; e=math.sqrt(max(0,1-max(0,(z-(zb-.004))/-.016)**2)) if z<zb-.004 else 1.
        for j in range(nj): a=6.2832*j/nj; w_=1.10+.05*math.sin(5*a+9*u+1.5*math.sin(7*u))+.035*math.sin(3*a-14*u)+.02*math.sin(21*u+2*a); q=(RR[i,j]+.006)*w_*e; V.append((q*math.cos(a),.004+q*math.sin(a),z))
    mf=[(i*nj+j,i*nj+(j+1)%nj,(i+1)*nj+(j+1)%nj,(i+1)*nj+j) for i in range(nr) for j in range(nj)]; ML=mesh('mitt',V,mf,MITT,P=P1.ha[1],ix=2); sd=ML.modifiers.new('s','SUBSURF'); sd.levels=sd.render_levels=1; sd=ML.modifiers.new('o','SOLIDIFY'); sd.thickness=.004
    def reach(t):   # distance of the wrist from the handle, along her reach
        a=ss(0,1.55,t); b=ss(1.72,1.92,t); c=ss(3.6,5.0,t); return a,b,c
    DR=V3(.75,.0,-.66).normalized(); OFF_=V3(-.020,.0,.012)-DR*.175; HM=Matrix(((.66,0,-.75),(0,1,0),(.75,0,.66)))
    def place(p,tw=0.): P1.limb(1,p,(-.7,-.7,-.4)); P1.handto(1,Matrix.Rotation(tw,3,DR)@HM); return P1.put()
    def pose(t):
        a,b,c=reach(t); fl=.8+.2*math.sin(t*29)*math.sin(t*13); aimat(KEY,(-1.75,1.9,1.55),HP); KEY.data.energy=70*fl; aimat(KW,(-1.9,-1.8,1.9),HP); KW.data.energy=16
        away=(1-a)*.20+b*(1-c)*(.15+.012*math.sin((t-1.9)*34)*math.exp(-max(0,t-1.9)*3)); cv=ss(2.6,3.4,t); ML.hide_render=cv<.02; ML.scale=(1,1,1) ; pull=.012*math.sin(clampf((t-5.4)/1.2)*math.pi) if t>5.4 else 0
        P1.pose(0,0,.16,-.2,-.25,0,0,t); g=lerp(CLR,CLR2,cv); place(HP+OFF_-DR*(away+g)+V3(-pull,0,.25*away),TW+.10*b*(1-c)*math.sin((t-1.9)*30)*math.exp(-max(0,t-1.9)*3))
        if cv>=.02 and cv<1: ML.location=(0,0,.16*(1-cv))
        else: ML.location=(0,0,0)
        q=ss(0,8,t); look((-1.50+.06*q+wob(t,.006,.5),-1.20+.06*q,1.10+wob(t,.005,.6,4)),HP+V3(-.075,.03,.045),wob(t,.006,.5,3),52 if not VT else 42); return dict(L=[],gap=mingap(hs,P1.P[sel]))
    def mingap(B,P): return min((b.find_nearest(Vector(p))[3] or 9) for b in B for p in P[::2])
    CLR=0.;CLR2=0.;TW=float(os.environ.get('TW','1.0'))
    pose(1.6); lo=mingap(hs,P1.P[sel]); 
    for q in np.arange(.10,-.08,-.002):       # bring the hand in from outside until the nearest finger is about 2 mm short of the metal
        CLR=float(q); pose(1.6); lo=mingap(hs,P1.P[sel])
        if lo<=.0030: break
    CLR2=CLR+.012; pose(5.); print('handle gap mm',round(lo*1000,2),'slide',CLR,flush=True)
if shot=='dash':
    night(.030,.0); d=dict(np.load(TD+'/vickie.npz')); V1,V0,W=[d[k].astype(np.float64) for k in('V1','V0','W')]; J={n:v.astype(np.float64) for n,v in zip(d['JN'],d['J'])}; F=d['F']; m_=(W[:,12]+W[:,13]+W[:,14])>.6; m_&=(V1[:,2]<J['lowerarm01.R'][2]+.02); keep=m_[np.maximum(F,0)].all(1); fc=F[keep]; use=np.unique(fc[fc>=0]); mp=-np.ones(len(V1),int); mp[use]=np.arange(len(use)); X=V1[use]-J['wrist.R']; X0=V0[use]-J['wrist.R']; wh=W[use][:,14]; wh=wh/np.maximum(W[use][:,12:15].sum(1),1e-6)
    hv=X[wh>.9]; tip=hv[hv[:,2]<np.quantile(hv[:,2],.10)].mean(0); fd=tip/np.linalg.norm(tip); pn=(X0-X)[wh>.9].mean(0); pn-=fd*pn.dot(fd); pn/=np.linalg.norm(pn); sx=np.cross(fd,-pn); B3=np.stack([sx,fd,-pn]); X=X@B3.T           # x across, y along the fingers, z up from the back of the hand
    ell=(J['lowerarm01.R']-J['wrist.R'])@B3.T; tl=.42; c_,s_=math.cos(tl),math.sin(tl); el=np.stack([X[:,0],X[:,1]*c_+X[:,2]*s_,-X[:,1]*s_+X[:,2]*c_],1); X=X*wh[:,None]+el*(1-wh[:,None]); ang=.10; X[:,2]+=.0
    ob=d['M'][keep]//100; order=WHO['vickie'][0]; hn=mesh('hand',X,[tuple(int(mp[q]) for q in f if q>=0) for f in fc],[SK,SWT],ix=2); hn.data.polygons.foreach_set('material_index',np.where(ob==order.index('skin'),0,1).astype(np.int32)); hn.data.update(); sd=hn.modifiers.new('s','SUBSURF'); sd.levels=sd.render_levels=2
    nx,ny=300,240; U=np.linspace(-.42,.42,nx); Vv=np.linspace(-.17,.33,ny); gu,gv=np.meshgrid(U,Vv); base=lambda x,y:.030*(1-((y-.10)/.30)**2)-.30*np.maximum(0,-(y+.095))**1.35-.06*np.maximum(0,y-.24); BZ=base(gu,gv); BZ=BZ-.0035*np.exp(-((gv-.215)/.0035)**2)-.0035*np.exp(-((gv+.075)/.0035)**2)
    bh=bvh(hn); ENV=np.full(BZ.shape,.5)
    for j in range(ny):
        for i in range(nx):
            if abs(U[i])<.15 and -.13<Vv[j]<.25:
                h_=bh.ray_cast(Vector((U[i],Vv[j],-.3)),Vector((0,0,1))); 
                if h_[0]: ENV[j,i]=h_[0].z
    G_=(ENV-BZ); low=np.quantile(G_[ENV<.4],.02); PRS=.013; DN=-low-PRS       # hand height that sinks the lowest parts 13 mm
    IND=np.clip(BZ-(ENV+DN),0,.03); IND[ENV>.4]=0; IND=cv2.GaussianBlur(IND.astype(np.float32),(0,0),1.0); IND=np.maximum(IND,np.clip(BZ-(ENV+DN)+.0008,0,.03)*(ENV<.4)); COV=cv2.GaussianBlur(((ENV<.4)&(ENV+DN<BZ+.034)).astype(np.float32),(0,0),1.6); COV=np.clip((COV-.35)*2.4,0,1); IND=np.maximum(IND,PRS*COV*np.clip(1-np.maximum(0,ENV+DN-BZ+PRS*.4)/.060,.55,1)*(ENV<.45)); IND=cv2.GaussianBlur(IND.astype(np.float32),(0,0),1.0); RIM=np.clip(cv2.GaussianBlur(IND,(0,0),7)*1.0-IND,0,.004)*.9
    DSH=vary(mat('dashm',(.115,.085,.066),None,.45,.5),(.085,.062,.048),30,.4,.6,.10,260,True,.002); PD=mesh('pad',np.dstack([gu,gv,BZ]).reshape(-1,3),[(j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i) for j in range(ny-1) for i in range(nx-1)],DSH); 
    v,f=[],[]; tube(v,f,[V3(x,.345,-.012) for x in np.linspace(-.6,.6,20)],.014,.014,8); mesh('sill',v,f,CHR); [box(None,(x,.300,-.004),(.17,.030,.008),BLK,(0,0,0),.003) for x in(-.2,.2)]; HOOD=box(None,(0,1.35,-.10),(1.6,1.9,.05),PNT,(0,0,0),.02); rl=np.sort(np.argsort(-(X@(el[wh<.1].mean(0)/np.linalg.norm(el[wh<.1].mean(0)))))[:1]); ea=np.array([0,-c_,s_]); ea=(X[wh<.02].mean(0)); ea/=np.linalg.norm(ea); pj=X@ea; rg=X[pj>pj.max()-.012]; cc=rg.mean(0); e1=np.cross(ea,[1,0,0]); e1/=np.linalg.norm(e1); e2=np.cross(ea,e1); an=np.arange(28)*6.2832/28; rr=np.linalg.norm(rg-cc-np.outer((rg-cc)@ea,ea),axis=1).max()*1.0; ex_=mesh('slv',[cc+(e1*math.cos(a)+e2*math.sin(a))*rr*(1+.06*q+.02*math.sin(3*a+q*5))+ea*(q*.55-.02) for q in np.linspace(0,1,9) for a in an],[(i*28+j,i*28+(j+1)%28,(i+1)*28+(j+1)%28,(i+1)*28+j) for i in range(8) for j in range(28)],SWT,P=hn,ix=2)
    KEY=lamp('AREA',0,(1,.56,.22),.45); KW=lamp('AREA',0,(.92,.95,1),.7)
    def pose(t):
        dn=ss(0,1.0,t); up=ss(4.2,5.6,t); pr=clampf((t-.85)/.45)*(1); hz=DN+.055*(1-dn)+.004*(1-ss(.85,1.3,t))*0+.16*up+PRS*(1-ss(.85,1.35,t))*(dn>=0); hn.location=(-.02*up,-.10*(1-dn)-.26*up,hz); hn.rotation_euler=(-.20*(1-dn)-.25*up,0,0)
        sink=clampf((PRS-(hz-DN))/PRS) if t<4.2 else 1.; z=BZ-np.maximum(IND*ss(.85,1.3,t),np.clip(BZ-(ENV+hz)+.0008,0,.03)*(ENV<.4)) if t<1.4 else BZ-IND*(1-.12*ss(5,9,t)); z=z+RIM*sink; PD.data.vertices.foreach_set('co',np.dstack([gu,gv,z]).astype(np.float32).ravel()); PD.data.update()
        fl=.82+.18*math.sin(t*29)*math.sin(t*13); aimat(KEY,(-.42,1.05,.38),(0,.08,0)); KEY.data.energy=9.5*fl; aimat(KW,(.7,.9,.7),(0,.05,0)); KW.data.energy=2.4; q=ss(0,8,t); look((.20-.10*q+wob(t,.004,.5),-.40+.06*q,.46+wob(t,.003,.6,4)),(.0,.065,.0),wob(t,.006,.5,3),40 if not VT else 33); return dict(L=[],P=dict(tp=(0,.17,.03)))
if shot in('brush','bed'):
    sky((.80,.84,.88),.55,2.2,(1,.94,.84),-48,38); SHT=vary(mat('sheet',(.80,.80,.78),None,.9),(.74,.74,.72),3); WHT=mat('wht',(.78,.78,.76),None,.6); STL=mat('stl',(.45,.46,.48),None,.3,.7)
def strands(n,L,wd,curl,m,sd,wid=.00042):
    g=np.random.default_rng(sd); P=[];k=12
    for _ in range(n):
        o=g.normal(0,wd,3)*[1,1,.45]; a=g.normal(0,.13); c=curl*g.uniform(.6,1.5); l=L*g.uniform(.6,1.15); p=np.array([-l*.42,0,0])+o; h=a
        for i in range(k): P.append(p.copy()); h+=c/k*(1+.6*math.sin(i*.9+a*4)); p=p+np.array([math.cos(h),math.sin(h),.10*math.sin(i*.7+a*9)])*l/k
    cu=bpy.data.hair_curves.new('st'); cu.add_curves([k]*n); P=np.array(P); P[:,2]-=P[:,2].min(); P[:,:2]-=P[:,:2].mean(0); cu.attributes['position'].data.foreach_set('vector',np.float32(P).ravel()); ra=cu.attributes.get('radius') or cu.attributes.new('radius','FLOAT','POINT'); ra.data.foreach_set('value',np.tile(np.linspace(wid,wid*.4,k),n).astype(np.float32)); cu.materials.append(m); return cu,P
if shot=='brush':
    cz=lambda x,y:.010*nz(x,y,.11,3)+.022*nz(x,y,.33,5)+.006*math.sin((x*.8+y)*26+3*nz(x,y,.2,8))*.5; xs=np.linspace(-.75,.75,170); ys=np.linspace(-.45,1.1,170); mesh('cloth',[(x,y,cz(x,y)) for y in ys for x in xs],[(j*170+i,j*170+i+1,(j+1)*170+i+1,(j+1)*170+i) for j in range(169) for i in range(169)],SHT)
    BR=emp(None,(.035,.045,.030),(0,0,-.75)); WDN=vary(mat('wdn',(.20,.105,.05),None,.35,.5),(.13,.066,.03),9,.4,.6,0,None,True); v,f=loft([[V3(w_*math.cos(a),y,h_*math.sin(a)) for a in np.linspace(0,6.2832,25)[:-1]] for y,w_,h_ in((-.170,.004,.003),(-.166,.010,.007),(-.10,.0115,.008),(-.03,.0095,.0085),(-.005,.018,.009),(.015,.033,.009),(.045,.042,.009),(.080,.042,.009),(.110,.033,.0085),(.128,.016,.006),(.133,.003,.002))]); mesh('br',v,f,WDN,P=BR,ix=3); PAD=mat('pad',(.05,.045,.045),None,.6); ball(BR,(0,.060,.008),1,PAD,(.035,.056,.007),3); BS=mat('bris',(.09,.085,.08),None,.5)
    for iy in range(9):
        for ix_ in range(-4,5):
            y=.018+iy*.0105; x=ix_*.0068
            if (x/.032)**2+((y-.060)/.052)**2<1: cap(BR,(x,y,.012),(x*1.15,y,.030),.0007,BS,ix=3)
    HR=mat('hr',(.045,.030,.020),None,.4,.5); cu,_=strands(46,.120,.011,5.0,HR,3,.00034); o=bpy.data.objects.new('hb',cu); C.objects.link(o); o.parent=BR; o.location=(-.004,.058,.016); o.pass_index=3; CLP=[]
    for i,(x,y,rz,T0) in enumerate(((-.13,.080,.5,.5),(.12,-.075,2.6,1.7),(-.19,-.045,1.2,3.0),(.21,.09,3.9,4.3))):
        cu,P=strands(64,.19,.0042,1.7,HR,20+i,.00034); o=bpy.data.objects.new('cl',cu); C.objects.link(o); o.pass_index=3; zt=max(cz(x+c*math.cos(rz),y+c*math.sin(rz)) for c in np.linspace(-.06,.06,9)); CLP.append((o,x,y,rz,T0,zt+.001))
    def pose(t):
        for o,x,y,rz,T0,zt in CLP: u=clampf((t-T0)/1.15); u2=u*u*(3-2*u); o.location=(x+.035*math.sin(u*5)*(1-u),y+.02*math.cos(u*4)*(1-u),zt+.52*(1-u2)); o.rotation_euler=(.9*(1-u2)*math.sin(u*6+1),.7*(1-u2)*math.cos(u*5),rz+1.4*(1-u2)); o.hide_render=u<=0
        q=ss(0,8,t); look((-.03+.05*q+wob(t,.003,.5),-.27+.03*q,.56-.03*q+wob(t,.002,.6,4)),(.010,.020 if not VT else .020,.0),wob(t,.005,.5,3),38 if not VT else 33); return dict(L=[],ref=.62)
if shot=='bed':
    TIL=mat('til',(.62,.64,.62)); WAL=mat('wal',(.70,.73,.70)); box(None,(0,0,-.02),(9,9,.04),TIL); box(None,(0,-1.32,1.6),(9,.06,3.3),WAL); [box(None,(0,-1.285,z),(9,.012,.05),STL) for z in(1.0,)]; box(None,(1.75,-1.28,1.75),(1.15,.05,1.30),mat('win',(.9,.9,.9),(1.7,1.75,1.8))); [box(None,(1.75+x,-1.25,1.75),(.04,.05,1.32),WHT) for x in(-.57,0,.57)]; [box(None,(1.75,-1.25,1.75+z),(1.18,.05,.04),WHT) for z in(-.65,0,.65)]
    BT=.62; box(None,(0,.0,BT-.09),(.92,2.02,.18),SHT,(0,0,0),.05,seg=3); box(None,(0,0,.38),(.90,2.0,.06),STL,(0,0,0),.01); [cap(None,(x,y,.05),(x,y,.38),.022,STL) for x in(-.40,.40) for y in(-.92,.92)]
    for y,h_ in((-1.05,1.15),(1.05,.95)): v,f=[],[]; tube(v,f,[V3(-.44,y,.1),V3(-.44,y,h_-.1),V3(-.36,y,h_),V3(.36,y,h_),V3(.44,y,h_-.1),V3(.44,y,.1)],.018,.018,8); mesh('rail',v,f,STL); [cap(None,(x,y,.45),(x,y,h_),.010,STL) for x in np.linspace(-.3,.3,5)]
    P1=Person('betty'); P1.pose(0,0,0,0,0,0,0,0); P1.arm[0][0].rotation_euler=(.10,.10,0); P1.arm[1][0].rotation_euler=(.10,-.10,0); P1.arm[0][1].rotation_euler=(.18,0,0); P1.arm[1][1].rotation_euler=(.18,0,0); P1.hd.rotation_euler=(.34,.0,.16); P1.root.rotation_euler=(math.pi/2,0,0); P1.root.location=(0,.70,0); P0=P1.put(); dz=BT+.004-P0[(P0[:,1]>-.55)&(P0[:,1]<.0)][:,2].min(); P1.root.location=(0,.72,dz); P0=P1.put(); hd=P0[P1.W[:,2]>.9]; hb=hd[:,2].min(); hy=(hd[:,1].min()+hd[:,1].max())/2; print('bed head low',hb,'y',hy,P0[:,1].min(),P0[:,1].max(),flush=True)
    n=70; u=np.linspace(-1,1,n); gx,gy=np.meshgrid(u,u); th=(1-np.abs(gx)**3.2)*(1-np.abs(gy)**3.2); bb=bvh(P1.o); xs_=gx*.34; ys_=gy*.21+hy; zt=BT+.004+.135*np.clip(th,0,1)**.45
    for j in range(n):
        for i in range(n): h_=bb.ray_cast(Vector((xs_[j,i],ys_[j,i],BT-.1)),Vector((0,0,1))); zt[j,i]=min(zt[j,i],h_[0].z-.002) if h_[0] else zt[j,i]
    zt=np.minimum(zt,cv2.GaussianBlur(zt.astype(np.float32),(0,0),2.2)+.004); mesh('pil',np.dstack([xs_,ys_,zt]).reshape(-1,3),[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(n-1) for i in range(n-1)],WHT)
    nx,ny=120,170; X_=np.linspace(-.66,.66,nx); Y_=np.linspace(-.40,1.03,ny); Z=np.zeros((ny,nx)); 
    for j,y in enumerate(Y_):
        for i,x in enumerate(X_): h_=bb.ray_cast(Vector((x,y,2)),Vector((0,0,-1))); Z[j,i]=max(h_[0].z if h_[0] and h_[0].z>BT else 0,BT+.006 if abs(x)<.465 else BT-.30*ss(.46,.66,abs(x))-.02)
    Zd=cv2.dilate(Z.astype(np.float32),np.ones((5,5))); Zs=cv2.GaussianBlur(Zd,(0,0),3.0); Zs=np.maximum(Zs,Zd-.004)+.012; fold=np.array([[.007*math.sin(y*9+5*nz(x,y,.4,2))*math.sin(x*4+1)+.006*nz(x,y,.12,4) for x in X_] for y in Y_]); Zs+=np.maximum(fold,-.004); XX=np.tile(X_,(ny,1)); XX=np.where(abs(XX)>.47,np.sign(XX)*(.47+.05*(abs(XX)-.47)/.19),XX); BLK_=vary(mat('blanket',(.55,.56,.54),None,.95),(.47,.48,.47),7); BL=mesh('bl',np.dstack([XX,np.tile(Y_[:,None],(1,nx)),Zs]).reshape(-1,3),[(j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i) for j in range(ny-1) for i in range(nx-1)],BLK_); BZ=np.dstack([XX,np.tile(Y_[:,None],(1,nx)),Zs]).reshape(-1,3); print('blanket over body mm',round(1000*float((Zs-Z)[abs(XX)<.45].min()),1),flush=True)
    eyew=[P1.hd.matrix_world@Vector((0,0,0))]; ev=P1.P[np.unique(P1.F[(np.abs(P1.V[P1.F[:,0]][:,2]-P1.eyez)<.012)&(P1.V[P1.F[:,0]][:,1]>P1.eye[0]-.02)])]; ec=ev.mean(0); nn=40; g1,g2=np.meshgrid(np.linspace(-.095,.095,nn),np.linspace(-.030,.030,24)); cz_=np.zeros(g1.shape)
    for j in range(24):
        for i in range(nn): h_=bb.ray_cast(Vector((ec[0]+g1[j,i],ec[1]+g2[j,i],2)),Vector((0,0,-1))); cz_[j,i]=max(h_[0].z,hb+.05) if h_[0] else hb+.05
    cz_=cv2.GaussianBlur(cv2.dilate(cz_.astype(np.float32),np.ones((3,3))),(0,0),1.5); cz_=cz_+.006; o=mesh('cloth',np.dstack([ec[0]+g1,ec[1]+g2,cz_]).reshape(-1,3),[(j*nn+i,j*nn+i+1,(j+1)*nn+i+1,(j+1)*nn+i) for j in range(23) for i in range(nn-1)],WHT,ix=3); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.007; so.offset=1
    cap(None,(-.72,-.75,.05),(-.72,-.75,1.95),.012,STL); [cap(None,(-.72,-.75,.06),(-.72+.26*math.cos(a),-.75+.26*math.sin(a),.03),.012,STL) for a in np.linspace(0,6.28,6)[:-1]]; cap(None,(-.84,-.75,1.95),(-.60,-.75,1.95),.007,STL); BAG=box(None,(-.60,-.75,1.72),(.13,.045,.24),mat('bag',(.75,.80,.82),None,.2,.6),(0,0,0),.02); v,f=[],[]; tube(v,f,[V3(-.60,-.75,1.58),V3(-.605,-.72,1.30),V3(-.60,-.62,1.0),V3(-.57,-.42,.80),V3(-.53,-.20,.70),V3(-.40,-.05,.73)],.004,.004,6); mesh('tb',v,f,STL); DRP=ball(None,(-.60,-.75,1.55),.006,STL)
    [setattr(o,'pass_index',3) for o in bpy.data.objects if o.name.startswith(('bl','rail','pil'))]
    def pose(t):
        br=.006*(.5+.5*math.sin(t*1.7)); w_=np.exp(-((BZ[:,1]+.12)/.22)**2)*(abs(BZ[:,0])<.4); Q=BZ.copy(); Q[:,2]+=br*w_; BL.data.vertices.foreach_set('co',Q.astype(np.float32).ravel()); BL.data.update(); d_=(t%.9)/.9; DRP.location=(-.60,-.75,1.572-.05*max(0,d_-.6)); q=ss(0,9,t)
        look((1.55-.35*q+wob(t,.01,.4),1.05-.35*q,1.62-.05*q+wob(t,.008,.5,4)),(-.12,-.38,.80 if not VT else .85),wob(t,.004,.5,3),36 if not VT else 28); return dict(L=[],ref=.60)

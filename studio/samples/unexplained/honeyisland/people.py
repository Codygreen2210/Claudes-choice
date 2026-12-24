# exec'd inside scene.py: real human bodies (MakeHuman, CC0) skinned onto the same empties the old figures used
def T4(e): return np.array(e.matrix_world)
def loadnpz(n): return {k:v for k,v in np.load(TD+'/'+n+'.npz').items()}
def smo(o): o.data.shade_smooth(); return o
class Skinned:
    """vertices follow a few empties; rest pose = every empty unrotated"""
    def bind(s,segs): s.segs=segs; bpy.context.view_layer.update(); R0=T4(s.root); s.inv=[np.linalg.inv(np.linalg.inv(R0)@T4(e)) for e in segs]
    def mats(s): bpy.context.view_layer.update(); return np.array([T4(e)@i for e,i in zip(s.segs,s.inv)])
    def put(s,o,V,W,M): X=np.einsum('vs,sij->vij',W,M[:,:3,:4]); P=np.einsum('vij,vj->vi',X[:,:,:3],V)+X[:,:,3]; o.data.vertices.foreach_set('co',P.astype(np.float32).ravel()); o.data.update(); return X
def ik(a,f,S,E0,W0,T,pole):
    """a at S (parent space), rest elbow E0 and rest wrist W0 as offsets; reach T with the elbow toward pole"""
    l1,l2=E0.length,W0.length; d=T-S; L=min(d.length,(l1+l2)*.995); u=d.normalized(); c=(l1*l1+L*L-l2*l2)/(2*l1*L); q=(pole-u*pole.dot(u)).normalized(); e=u*l1*c+q*l1*math.sqrt(max(0,1-c*c)); r=E0.rotation_difference(e); a.rotation_euler=r.to_euler(); w=r.inverted()@(u*L-e); f.rotation_euler=W0.rotation_difference(w).to_euler()
EYW=mat('eyew',(.75,.72,.66),None,.3,.5); FELT=vary(mat('felt',(.20,.135,.080),None,.9),(.13,.085,.05),9,.4,.6,.2,60,True); SHIRT=mat('shirt',(.42,.36,.28)); HAIR=mat('hair',(.045,.032,.022),None,.6,.4)
class Man(Skinned):
    def __init__(s,x,y,yaw=0,k=0,gun=True):
        s.x,s.y,s.yaw=x,y,yaw; d=loadnpz('man%d'%(k%2)); J={n:Vector(v) for n,v in zip(d['JN'],d['J'])}; s.root=emp(); hz=J['spine05']; s.hz=hz.z; s.hip=emp(s.root,hz); cz=Vector((0,-.01,hz.z+.12)); s.cz=cz-hz; s.ch=emp(s.hip,cz-hz); s.hd=emp(s.ch,J['neck02']-cz); s.leg=[]; s.arm=[]; s.ft=[]; s.ha=[]; s.J=J
        for S in 'LR':
            l=emp(s.hip,J['upperleg01.'+S]-hz); n=emp(l,J['lowerleg01.'+S]-J['upperleg01.'+S]); f=emp(n,J['foot.'+S]-J['lowerleg01.'+S]); s.leg.append((l,n)); s.ft.append(f)
            a=emp(s.ch,J['upperarm01.'+S]-cz); b=emp(a,J['lowerarm01.'+S]-J['upperarm01.'+S]); h=emp(b,J['wrist.'+S]-J['lowerarm01.'+S]); s.arm.append((a,b)); s.ha.append(h)
        s.bind([s.hip,s.ch,s.hd,s.leg[0][0],s.leg[0][1],s.ft[0],s.leg[1][0],s.leg[1][1],s.ft[1],s.arm[0][0],s.arm[0][1],s.ha[0],s.arm[1][0],s.arm[1][1],s.ha[1]])
        s.V=d['V1' if gun else 'V0'].astype(np.float64); s.W=d['W'].astype(np.float64); ct,pt=CO[k%2],PT[k%2]; ob,pc=d['M']//100,d['M']%100
        if k%2==0: ms=[SK,FELT,EYW,ct,pt,SHIRT,BT,HAIR]; mi=np.select([ob==0,ob==1,ob==2,(ob==3)&(pc==0),(ob==3)&(pc==1),ob==3,ob==4],[0,1,2,3,4,5,6],7)
        else:
            fz=s.V[np.maximum(d['F'],0)][:,:,2].mean(1); ms=[SK,EYW,ct,pt,BT,HAIR]; mi=np.select([ob==0,ob==1,(ob==2)&(fz>.99),ob==2,ob==3],[0,1,2,3,4],5)
        keep=np.ones(len(ob),bool)
        s.o=mesh('man',s.V,[tuple(int(q) for q in f if q>=0) for f in d['F']],ms); s.o.data.polygons.foreach_set('material_index',mi.astype(np.int32)); s.o.data.update(); s.o.pass_index=2
        if k%2:       # a work cap: crown, button and a curved bill
            hv=s.V[(s.W[:,2]>.9)]-np.array(J['neck02']); c=np.array([(hv[:,0].min()+hv[:,0].max())/2,0,0]); top=hv[:,2].max(); mid=hv[hv[:,2]>top-.12]; yc=(mid[:,1].min()+mid[:,1].max())/2; ry=(mid[:,1].max()-mid[:,1].min())/2+.007; rx=(mid[:,0].max()-mid[:,0].min())/2+.007; V=[];F=[]; z0=top-.085
            for i in range(9):
                a=i/8*math.pi/2
                for j in range(28): b=6.2832*j/28; V.append((rx*math.cos(b)*math.cos(a)**.75,yc+ry*math.sin(b)*math.cos(a)**.75,z0+.012*math.sin(b)+(top+.016-z0)*math.sin(a)))
            F=[(i*28+j,i*28+(j+1)%28,(i+1)*28+(j+1)%28,(i+1)*28+j) for i in range(8) for j in range(28)]; o=mesh('cap',V,F,CP[1]); o.parent=s.hd; o.pass_index=2; V=[];F=[]
            for i in range(7):
                for j in range(17): b=math.pi*(.13+.74*j/16); q=i/6; V.append((rx*math.cos(b)*(1+.03*q),yc+ry*math.sin(b)+.075*q*math.sin(b)**.6,z0+.012*math.sin(b)-.030*q-.020*math.cos(b)**2*q+.004*math.sin(math.pi*q)))
            F=[(i*17+j,i*17+j+1,(i+1)*17+j+1,(i+1)*17+j) for i in range(6) for j in range(16)]; o=mesh('bill',V,F,CP[1]); o.parent=s.hd; o.pass_index=2; m_=o.modifiers.new('s','SOLIDIFY'); m_.thickness=.004
        s.gun=None
        if gun:
            g=s.gun=emp(s.ch,(0,.27,.16)); cap(g,(0,.10,.006),(0,.66,.006),.0085,MET); cap(g,(0,.10,-.012),(0,.52,-.010),.0085,MET); cap(g,(0,.17,-.014),(0,.36,-.014),.021,WD,None,(.8,1,1)); box(g,(0,.02,-.002),(.026,.20,.052),MET,(0,0,0),.006); cap(g,(0,-.09,-.012),(0,-.18,-.030),.018,WD,.020,(.75,1,1.1)); cap(g,(0,-.19,-.032),(0,-.40,-.070),.022,WD,.046,(.45,1,1.15)); cap(g,(0,.655,.010),(0,.655,.022),.003,MET); cap(g,(0,-.035,-.040),(0,-.075,-.034),.005,MET); cap(g,(.018,-.01,.0),(.040,-.03,-.004),.006,MET)
    def pose(s,ph=0.,amp=0.,lean=0.,look=0.,tilt=0.,aim=0.,crouch=0.,t=0.,z0=None,arms=None):
        z=H(s.x,s.y) if z0 is None else z0; s.root.location=(s.x,s.y,z); s.root.rotation_euler=(0,0,s.yaw); w=math.sin(ph); br=.010*math.sin(t*2); hp=-lean*.4; s.hip.location=(.012*w*amp,0,s.hz-.012-.030*amp+.022*abs(math.cos(ph))*amp-crouch*.30); s.hip.rotation_euler=(hp,-.03*w*amp,.09*w*amp); s.ch.rotation_euler=(-lean-.04*amp-crouch*.3+br,.02*w*amp,-.16*w*amp)
        for (h,n),f,k in zip(s.leg,s.ft,(1,-1)):
            q=k*w; th=.46*q*amp+crouch*1.05+.03*amp; kn=-(max(0,-math.cos(ph)*k)**1.3*1.0+.10)*amp-crouch*1.75-.03; h.rotation_euler=(th,0,0); n.rotation_euler=(kn,0,0); sw=max(0,-math.cos(ph)*k); f.rotation_euler=(-(hp+th+kn)*(1-.55*sw*amp)+.22*max(0,q)*amp-.30*max(0,-q)*sw*amp,0,0)
        (al,fl),(ar,fr)=s.arm; J=s.J
        if s.gun:
            s.gun.location=(lerp(.03,.115,aim),lerp(.25,.25,aim),lerp(.13,.40,aim)); s.gun.rotation_euler=(lerp(-.32,.0,aim)+.03*w*amp,0,lerp(.62,.0,aim)); G=s.gun.matrix_basis if False else Matrix.LocRotScale(s.gun.location,s.gun.rotation_euler,None); cz=s.cz
            if not arms:
                for (a,f),S,tg,po in((s.arm[0],'L',Vector((-.035,.235,-.050)),Vector((-.55,-.2,-1))),(s.arm[1],'R',Vector((.040,-.135,-.055)),Vector((.75,-.35,-.8)))): ik(a,f,Vector(a.location),J['lowerarm01.'+S]-J['upperarm01.'+S],J['wrist.'+S]-J['lowerarm01.'+S],G@tg,po)
                s.ha[0].rotation_euler=(.35,.9,.2); s.ha[1].rotation_euler=(.35,-.6,-.1)
        else:
            for i,(a,f) in enumerate(s.arm): q=(-w if i==0 else w); a.rotation_euler=(.40*q*amp+.05,0,0); f.rotation_euler=(.22+.25*amp+.15*max(0,q)*amp,0,0)
        if arms: [setattr(o,'rotation_euler',r) for o,r in zip((al,fl,ar,fr),arms)]
        s.hd.rotation_euler=(lean*.8+tilt+crouch*.2,0,look+.10*w*amp); s.put(s.o,s.V,s.W,s.mats())
def bump3(V,c,sg,amt): d=((V-np.array(c))/np.array(sg)); g=np.exp(-.5*(d**2).sum(1)); return g[:,None]*np.array(amt)
class Beast(Skinned):
    Q=dict(z=.72,hp=-.10,c=-1.22,arm=(1.52,1.10),el=(.10,.40),wr=-.35,lg=(1.15,.62),kn=(-1.50,-1.25),hd=.62); S=dict(z=.0,hp=.0,c=-.20,arm=(.14,.05),el=(.36,.46),wr=0.,lg=(.10,.02),kn=(-.22,-.20),hd=.12)
    def __init__(s,x,y,yaw=0,fd=1.):
        s.x,s.y,s.yaw=x,y,yaw; d=loadnpz('beast'); J={n:v.astype(np.float64) for n,v in zip(d['JN'],d['J'])}; V=d['V0'].astype(np.float64); W=d['W'].astype(np.float64); F=d['F']; nJ={}
        # new build: short thick legs, long heavy arms, a barrel chest, the head low and forward
        P0=J['spine05']; A=[]; hz=J['upperleg01.L'][2]-.0; LS,US=.87,1.0
        def aff(c0,sc,c1): sc=np.array(sc,float); return np.hstack([np.diag(sc),(np.array(c1)-sc*np.array(c0))[:,None]])
        gz=J['foot.L'][2]; k_z=gz*1.2+(J['lowerleg01.L'][2]-gz)*LS; h_z=k_z+(J['upperleg01.L'][2]-J['lowerleg01.L'][2])*LS; dz=h_z-J['upperleg01.L'][2]; pel=P0+[0,0,dz]; nJ['pel']=pel; A.append(aff(P0,(1.30,1.22,1.05),pel)); c0=np.array([0,-.02,P0[2]+.10]); c1=c0+[0,0,dz+.005]; nJ['ch']=c1; A.append(aff(c0,(1.52,1.36,1.10),c1)); n0=J['neck02']; n1=np.array([0,n0[1]+.115,c1[2]+(n0[2]-c0[2])*1.10-.075]); nJ['hd']=n1; A.append(aff(n0,(1.22,1.22,1.16),n1))
        for S,k in(('L',-1),('R',1)):
            a,b,c=J['upperleg01.'+S],J['lowerleg01.'+S],J['foot.'+S]; a1=pel+(a-P0)*[1.45,1.1,1]; a1[2]=h_z; b1=np.array([a1[0]*1.05,b[1],k_z]); e1=np.array([a1[0]*1.05,c[1],gz*1.2]); nJ['th'+S],nJ['sh'+S],nJ['ft'+S]=a1,b1,e1; A+=[aff(a,(1.42,1.36,LS),a1),aff(b,(1.36,1.34,LS),b1),aff(c,(1.42,1.36,1.2),e1)]
        for S,k in(('L',-1),('R',1)):
            a,b,c=J['upperarm01.'+S],J['lowerarm01.'+S],J['wrist.'+S]; a1=c1+(a-c0)*[1.56,1.2,1.10]; b1=a1+(b-a)*1.32; e1=b1+(c-b)*1.32; nJ['ua'+S],nJ['fa'+S],nJ['ha'+S]=a1,b1,e1; A+=[aff(a,(1.55,1.50,1.32),a1),aff(b,(1.50,1.50,1.32),b1),aff(c,(1.42,1.42,1.38),e1)]
        X=np.einsum('vs,sij->vij',W,np.array(A)); V=np.einsum('vij,vj->vi',X[:,:,:3],V)+X[:,:,3]
        # ape skull, in head space
        h=W[:,2]>.6; hv=V-n1; top=hv[h][:,2].max(); fy=hv[h][:,1].max(); chin=hv[h&(hv[:,1]>fy*.55)][:,2].min(); HT=top-chin; ez=chin+HT*.52; mz=chin+HT*.20; nzv=chin+HT*.33; s.dbg=(top,fy,chin,ez); w_=W[:,2:3]; u=HT/.26
        dv=bump3(hv,(0,fy-.030*u,ez+.034*u),(.052*u,.045*u,.016*u),(0,.030*u,-.004*u))+bump3(hv,(0,fy-.010*u,mz+.012*u),(.044*u,.060*u,.036*u),(0,.044*u,0))+bump3(hv,(0,fy,nzv+.01*u),(.014*u,.03*u,.018*u),(0,-.030*u,.006*u)); f_=np.clip((hv[:,2]-(ez+.045*u))/(.08*u),0,1)*np.clip((hv[:,1]+.02)/(.08),0,1); dv[:,1]-=.050*u*f_; dv[:,2]-=.012*u*f_
        for k in(-1,1): dv+=bump3(hv,(k*.033*u,fy-.028*u,ez),(.016*u,.03*u,.012*u),(0,-.012*u,0))+bump3(hv,(k*.016*u,fy-.006*u,nzv),(.010*u,.02*u,.010*u),(k*.010*u,.004*u,.004*u))+bump3(hv,(k*.062*u,fy-.07*u,mz-.005*u),(.024*u,.05*u,.04*u),(k*.012*u,.012*u,0))
        dv[:,0]+=hv[:,0]*.22*np.exp(-.5*(((hv[:,2]-mz)/(.035*u))**2+((hv[:,1]-fy)/(.05*u))**2)); V=V+dv*w_; hv=V-n1; s.ez,s.u=ez,u
        fm=np.exp(-.5*((hv[:,0]/(.058*u))**4+((hv[:,2]-(ez-.035*u))/(.082*u))**4))*(hv[:,1]>fy*.30)*(W[:,2]>.5); s.root=emp(); E=lambda p,n,q:emp(p,Vector(nJ[n]-(nJ[q] if q else 0)))
        s.hip=E(s.root,'pel',None); s.ch=E(s.hip,'ch','pel'); s.hd=E(s.ch,'hd','ch'); s.leg=[];s.arm=[]; s.zs=nJ['pel'][2]
        for S in 'LR': l=E(s.hip,'th'+S,'pel'); n=E(l,'sh'+S,'th'+S); f=E(n,'ft'+S,'sh'+S); s.leg.append((l,n,f)); a=E(s.ch,'ua'+S,'ch'); e=E(a,'fa'+S,'ua'+S); q=E(e,'ha'+S,'fa'+S); s.arm.append((a,e,q))
        s.bind([s.hip,s.ch,s.hd,*s.leg[0],*s.leg[1],*s.arm[0],*s.arm[1]]); s.V,s.W=V,W; Fl=[tuple(int(q) for q in f if q>=0) for f in F]; s.o=mesh('beast',V,Fl,HIDE); s.o.pass_index=1; sd=s.o.modifiers.new('s','SUBSURF'); sd.levels=sd.render_levels=1
        s.eye=[emp(s.hd,(k*.0325*u,fy-.0445*u,ez-.002*u)) for k in(-1,1)]; [(ball(e,(0,0,0),.0122*u,EYE),ball(e,(0,.0102*u,.0),.0050*u,PUP,(1,.6,1.1))) for e in s.eye]
        # hair: roots on the skin, combed down, gathered in locks
        Q4=np.array([f if f[3]>=0 else (*f[:3],f[2]) for f in F]); a,b,c,e=[V[Q4[:,i]] for i in range(4)]; nn=np.cross(c-a,e-b); ar=np.linalg.norm(nn,axis=1); fw=ar.copy(); skip=np.maximum(fm[Q4].mean(1),0); hnd=W[:,[11,14]].max(1)[Q4].mean(1); fot=W[:,[5,8]].max(1)[Q4].mean(1); fw*=np.clip(1-skip*2.2,0,1)*np.clip(1.15-hnd*1.2,.0,1)*np.clip(1.1-fot*1.2,.0,1); hdq=W[:,2][Q4].mean(1); fw*=1+1.2*hdq
        n=int(42000*fd); g=np.random.default_rng(11); fi=g.choice(len(Q4),n,p=fw/fw.sum()); r1,r2=g.random((2,n,1)); p=(a[fi]*(1-r1)+b[fi]*r1)*(1-r2)+(e[fi]*(1-r1)+c[fi]*r1)*r2; N=nn[fi]/np.maximum(np.linalg.norm(nn[fi],axis=1,keepdims=True),1e-9); w4=W[Q4[fi]].mean(1); w4/=w4.sum(1,keepdims=True)
        cen=(nJ['ch']+nJ['pel'])/2; L=np.full(n,.088); L+=.045*(w4[:,1]>.5)*(p[:,2]>nJ['ch'][2]+.28)*(N[:,1]<.5); L+=.045*w4[:,[10,13]].max(1); L-=.020*(w4[:,1]>.4)*(N[:,1]>.4); L-=.020*w4[:,[9,12]].max(1)*(np.abs(N[:,0])>.5)*(np.sign(N[:,0])!=np.sign(p[:,0])); hh=w4[:,2]>.55; hp_=p-n1; L[hh]=np.where(hp_[hh][:,1]>fy*.25,.050,.105)*1.0; near=np.exp(-.5*((hp_[:,0]/(.075*u))**2+((hp_[:,2]-(ez-.03*u))/(.10*u))**2))*(hp_[:,1]>0)*hh; L*=1-.45*near; L*=g.uniform(.65,1.3,n)
        dn=np.tile([0.,-.10,-1.],(n,1)); dn[hh]=[0,-.95,-.62]; dn[:,0]+=.25*np.sign(p[:,0])*hh; tn=dn-N*(dn*N).sum(1,keepdims=True); tn/=np.maximum(np.linalg.norm(tn,axis=1,keepdims=True),1e-6); lf=np.where(hh,.20,.30)[:,None]; di=N*lf+tn*.94; di+=g.normal(0,.12,(n,3))
        gi=g.choice(n,max(60,n//16),replace=False); from scipy.spatial import cKDTree; _,ck=cKDTree(p[gi]).query(p); ck=gi[ck]; tipg=p[ck]+di[ck]*L[ck][:,None]; tip=p+di*L[:,None]; same=(np.linalg.norm(p[ck]-p,axis=1)<.07)[:,None]; tip=np.where(same,tip*.36+tipg*.64+g.normal(0,.006,(n,3)),tip); tip[:,2]-=.020*L/.12
        q1=p-N*.006; m1=p+(tip-p)*.33+N*(L*.16)[:,None]; m2=p+(tip-p)*.68+N*(L*.11)[:,None]; s.hp=np.stack([q1,m1,m2,tip],1); s.hw=w4; s.cu=[]; lt=g.random(n)<.36
        for sel,m in((~lt,FUR),(lt,FUR2)):
            k=int(sel.sum()); cu=bpy.data.hair_curves.new('fur'); cu.add_curves([4]*k); ra=cu.attributes.get('radius') or cu.attributes.new('radius','FLOAT','POINT'); ra.data.foreach_set('value',np.tile(np.float32([.0030,.0029,.0021,.0005]),k)); cu.materials.append(m); o=bpy.data.objects.new('fur',cu); C.objects.link(o); o.pass_index=1; s.cu.append((cu,sel,o))
    def pose(s,u=1.,t=0.,ph=None,amp=0.,look=0.,tilt=0.,lean=0.,z0=None):
        q={k:(tuple(lerp(a,b,u) for a,b in zip(s.Q[k],s.S[k])) if isinstance(s.Q[k],tuple) else lerp(s.Q[k],s.S[k],u)) for k in s.Q}; br=math.sin(t*2.3)*.022; g=H(s.x,s.y) if z0 is None else z0; w=math.sin(ph) if ph is not None else 0; cw=math.cos(ph) if ph is not None else 0; zc=lerp(s.Q['z'],s.zs-.015,u)
        s.root.location=(s.x,s.y,g); s.root.rotation_euler=(0,0,s.yaw); s.hip.location=(.02*w*amp,0,zc-.05*amp+.03*abs(cw)*amp); s.hip.rotation_euler=(q['hp'],-.04*w*amp,.10*w*amp); s.ch.rotation_euler=(q['c']+br-lean,.03*math.sin(t*1.1),-.18*w*amp); s.ch.scale=(1+br*.7,1+br,1); s.hd.rotation_euler=(q['hd']+tilt+lean*.7,0,look)
        for i,(a,e,h) in enumerate(s.arm): k=-1 if i==0 else 1; a.rotation_euler=(q['arm'][i]+br+(w*(-k))*.62*amp*-1,-k*.09*u,0); e.rotation_euler=(q['el'][i]+.35*amp,0,0); h.rotation_euler=(q['wr'],0,0)
        for i,(l,n,f) in enumerate(s.leg): k=1 if i==0 else -1; th=q['lg'][i]+.62*w*k*amp; kn=q['kn'][i]-max(0,-cw*k)*1.0*amp; l.rotation_euler=(th,0,0); n.rotation_euler=(kn,0,0); f.rotation_euler=(-(q['hp']+th+kn)*(1-.5*max(0,-cw*k)*amp),0,0)
        M=s.mats(); s.put(s.o,s.V,s.W,M); X=np.einsum('vs,sij->vij',s.hw,M[:,:3,:4]); P=np.einsum('vij,vkj->vki',X[:,:,:3],s.hp)+X[:,None,:,3]
        for cu,sel,o in s.cu: cu.attributes['position'].data.foreach_set('vector',P[sel].astype(np.float32).ravel()); cu.update_tag()

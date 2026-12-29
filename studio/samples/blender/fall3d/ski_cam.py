# exec'd by ski.py: rider bakes, camera, tracks
def rider_bake():
    """two still riders for the full chairs: one sitting with both hands on the bar, one flung with arms and legs out. Few triangles, colour per vertex, alpha 1 where the jacket colour goes"""
    out={}; lin=lambda h:[((int(h[i:i+2],16)/255)**2.2) for i in(0,2,4)]
    def seated():
        body(5.); legs(5.); rx('head',(0,0,1),b(40)); 
        for k,rl,sh,po,x in(('L',RELL,SHL,PoL,XL),('R',RELR,SHR,PoR,XR)): c,_=bar_at(5,x); lock(k,BF(c),rl,po,sh)
    def flail():
        reset(); 
        for n in('spine04','spine03','spine02'): rx(n,(1,0,0),b(-6))
        rx('head',(1,0,0),b(-10))
        for s,k in((1,'L'),(-1,'R')): limb('upperleg01.'+k,'lowerleg01.'+k,'foot.'+k,Vector((.34*s,-.22-.16*s,.40)),Vector((.4*s,-1.4,.7))); foot_to(k,(.25*s,-1,.45),(0,.4,1)); arm(k,Vector((.56*s,-.18+.06*s,1.56)),Vector((.8*s,.3,1.1))); set_hand(k,*face(k,Vector((0,-1,-.2))),mix('relaxed','brace',.8))
    col=dict(suit=None,sleeves=None,gloves=lin('1b1e24'),gaiter=lin('15161a'),helmet=lin('eef0f2'),visor=lin('07080b'),shellL=lin('d8dce1'),cuffL=lin('d8dce1'),shellR=lin('d8dce1'),cuffR=lin('d8dce1'),skiL=lin('16406f'),skiR=lin('16406f'),bindL0=lin('15171b'),bindR0=lin('15171b'),bindL1=lin('15171b'),bindR1=lin('15171b')); keep=dict(suit=.10,sleeves=.20,gloves=.14,helmet=.06,visor=.05,gaiter=.1,shellL=.2,shellR=.2,cuffL=.3,cuffR=.3)
    for nm,f in(('seated',seated),('flail',flail)):
        f(); S=skinB(); S=np.concatenate([S[:,:3],np.tile([[[0,0,0,1.]]],(len(S),1,1))],1); P=[];C=[];T=[];N=[];o=0
        for m,c in col.items():
            v_=sv(S,m); tr=SKZ['T_'+m]; me=D.meshes.new(m); me.from_pydata(v_.tolist(),[],tr.tolist()); at=me.attributes.new('top','FLOAT','POINT'); at.data.foreach_set('value',(SKZ['V_'+m][:,2]>.958).astype(np.float32)); ob=D.objects.new('b_'+m,me); bpy.context.scene.collection.objects.link(ob)
            if m in keep: q=ob.modifiers.new('d','DECIMATE'); q.ratio=keep[m]
            e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles(); V=np.empty(len(e.vertices)*3); e.vertices.foreach_get('co',V); V=V.reshape(-1,3); tt=np.array([x.vertices[:] for x in e.loop_triangles]); top=np.empty(len(V),np.float32); e.attributes['top'].data.foreach_get('value',top); D.objects.remove(ob)
            n=np.zeros_like(V); fn=np.cross(V[tt[:,1]]-V[tt[:,0]],V[tt[:,2]]-V[tt[:,0]]); [np.add.at(n,tt[:,i],fn) for i in range(3)]; n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
            cc=np.zeros((len(V),4),np.float32); cc[:,:3]=c if c else lin('0d1118'); cc[:,3]=0 if c else top; P.append(V);N.append(n);C.append(cc);T.append(tt+o);o+=len(V)
        out[nm]=[np.vstack(P).astype(np.float32),np.vstack(N).astype(np.float32),np.vstack(C).astype(np.float32),np.vstack(T).astype(np.uint32)]; print('rider',nm,len(out[nm][3]),'triangles')
    return out
RD=rider_bake()
# ================= camera.  W world, H the chair he is on (chest height), F him after he lets go
def frame_M(f,t):
    if f=='W': return np.eye(3),np.zeros(3)
    if f=='H': d=hs(min(t,T_SL)); return np.eye(3),np.array([0,-d-2.4*math.sin(phi(t))*.75,zr(d)-2.32+.06*rnd(t,3,1.1)*(1 if t<4 else 0)])
    M=free_W(max(t,T_SL)); return np.eye(3),np.array(M@Vector((0,0,1.0)))
CK=[(0.,'H',P_(-1.55,-3.35,-.55),P_(.05,-.05,.02),42,UPZ,.006),(2.3,'H',P_(-1.35,-3.0,-.30),P_(.03,-.05,.06),41,UPZ,.006),(3.85,'H',P_(-1.9,-3.6,.10),P_(.0,.0,.05),44,UPZ,.005),
 (5.75,'W',P_(5.3,2.9,5.5),P_(2.4,-.3,4.75),46,UPZ,.004),(6.75,'W',P_(4.15,1.55,4.62),P_(2.4,-.02,4.30),38,UPZ,.006),(7.75,'W',P_(4.05,1.35,4.60),P_(2.4,-.05,4.34),38,UPZ,.006),(8.45,'W',P_(4.35,.35,6.0),P_(2.40,-1.05,5.42),38,UPZ,.006),(9.75,'W',P_(4.45,.10,6.05),P_(2.40,-1.05,5.40),38,UPZ,.006),
 (11.2,'W',P_(-2.5,9.5,12.5),P_(2.0,-22.,5.2),52,UPZ,.0),(16.6,'W',P_(-6.0,4.5,10.5),P_(1.6,-26.,7.4),50,UPZ,.0),
 (18.1,'W',P_(4.35,.55,4.50),P_(2.4,-1.42,4.28),42,UPZ,.005),(21.4,'W',P_(4.25,.30,4.40),P_(2.4,-1.42,4.22),40,UPZ,.005),(22.25,'W',P_(3.15,-.42,4.42),P_(2.56,-1.42,4.33),36,UPZ,.004),(23.5,'W',P_(3.08,-.50,4.42),P_(2.56,-1.42,4.33),36,UPZ,.004),
 (24.5,'W',P_(-7.0,17.2,4.3),P_(3.0,4.8,1.4),50,UPZ,.0),(27.7,'W',P_(-8.4,15.6,3.7),P_(3.0,5.2,1.3),50,UPZ,.0),
 (28.9,'H',P_(-1.55,-2.65,.70),P_(.25,.6,-.12),46,UPZ,.004),(33.8,'H',P_(-1.9,-2.45,.62),P_(.12,.3,-.10),46,UPZ,.004),(34.7,'H',P_(-2.25,-2.75,.42),P_(.0,-.10,.12),46,UPZ,.005),(35.9,'H',P_(-2.5,-2.5,.10),P_(-.05,-.15,-.10),46,UPZ,.005),(37.0,'H',P_(-3.5,-1.3,-1.15),P_(.0,-.30,-.62),46,UPZ,.004),(38.5,'H',P_(-3.6,-.9,-1.15),P_(.0,-.25,-.55),46,UPZ,.004),
 (39.3,'F',P_(-3.0,2.9,.45),P_(.0,.0,-.12),46,UPZ,.004),(40.5,'F',P_(-2.3,3.6,.55),P_(.2,.0,-.05),46,UPZ,.004),
 (41.6,'W',P_(3.75,-.55,4.30),P_(2.40,-1.98,3.50),40,UPZ,.005),(43.5,'W',P_(3.65,-.60,4.12),P_(2.40,-1.98,3.50),38,UPZ,.005),(44.25,'W',P_(-2.70,-2.05,1.36),P_(-1.84,-1.18,1.25),38,UPZ,.005),(45.32,'W',P_(-2.60,-1.95,1.34),P_(-1.80,-1.16,1.23),36,UPZ,.005),(45.62,'W',P_(3.70,-.75,4.02),P_(2.40,-1.98,3.52),40,UPZ,.005),(47.0,'W',P_(3.60,-.85,3.95),P_(2.40,-1.98,3.50),38,UPZ,.005),
 (48.4,'W',P_(-7.6,-4.9,2.5),P_(-2.4,-14.,1.6),52,UPZ,.0),(53.8,'W',P_(-8.8,-2.7,3.9),P_(-2.2,-14.5,1.7),50,UPZ,.0),(55.0,'W',P_(-2.95,-.62,1.52),P_(-1.74,-1.145,1.215),32,UPZ,.004),(TOTAL,'W',P_(-2.45,-.90,1.33),P_(-1.74,-1.145,1.212),30,UPZ,.004)]
cam=np.zeros((NF,11),np.float32); ap=np.zeros(NF,np.float32)
for i in range(NF):
    t=i/30; cam[i],ap[i]=camera_path(CK,frame_M,t); d=np.linalg.norm(cam[i,:3]-cam[i,3:6]); a=.0022+sum(h*math.exp(-(t-q)/.16) for q,h in((.45,.012),(6.98,.020),(35.3,.004),(38.95,.018),(45.16,.012),(45.7,.016)) if t>=q); a+=.004*ss(2.6,3.4,t)*(1-ss(4.0,4.4,t))+.004*ss(28.3,28.8,t)*(1-ss(38.6,38.8,t)); cam[i,3:6]+=a*min(d,6)*np.array([rnd(t,3,11),rnd(t,5,12),rnd(t,8,10)])
tt=np.arange(NF)/30; f=lambda g:np.array([g(x) for x in tt],np.float32)
def feet(t): 
    if t<T_SL: return [0,0,0]
    p=free_W(t).translation; return [p.x,p.y,zg(-p.y)]
def gap(t): return max(0.,(zr(hs(t))-3.6+.385-.128-zg(hs(t)))*3.281) if t<T_SL else 0.
def was(t): return off0(min(t,6.98))/2.4+(float(v(6.98))/2.4*.45*(1-math.exp(-max(0,t-6.98)/.45)) if t>6.98 else 0)
def shad(t):
    for a,c_,r in((4.4,'H',2.2),(10.2,(2.4,-1.0,4.3),3.2),(17.2,(2.4,-20,4),34),(23.9,(2.4,-1.4,4.4),1.8),(28.3,(1.5,2.5,1.5),10),(38.6,'H',2.4),(40.9,'F',3.4),(43.85,(2.4,-1.9,3.6),1.6),(45.45,(-1.9,-1.1,1.2),.9),(47.4,(2.4,-1.9,3.6),1.6),(54.4,(-3,-11,3),13),(99,(-1.74,-1.145,1.2),.6)):
        if t<a: return [*(frame_M(c_,t)[1]+(np.array([0,-.2,-.2]) if c_=='H' else 0) if isinstance(c_,str) else c_),r]
cuts=lambda t,*w:any(a<t<b_ for a,b_ in w)
TR.update(cam=cam,ap=ap,o0=f(off0),off=f(off),phi=f(phi),vel=f(v),hs=f(hs),who=f(lambda t:1 if 43.3<t<47.45 else 0),hv=f(lambda t:1),pv=f(lambda t:0 if t>41 else 1),rid=f(lambda t:1),was=f(was),press=f(lambda t:.016*ss(45.13,45.18,t)*(1-ss(46.5,46.9,t)) if t<48 else 0),feet=f(feet),fl=f(lambda t:0 if 5.4<t<10.2 or 17.6<t<23.9 or 41.<t<43.7 or 45.4<t<47.2 else 1),
 gap=f(gap),mph=f(lambda t:abs(v(t))*2.237),near=f(lambda t:.06),shut=f(lambda t:.8 if 10<t<17 else 1.),expo=f(lambda t:1.0+.10*(1 if 4.6<t<10 or 17.3<t<24 or 41<t<47.2 else 0)),nsub=f(lambda t:1.6 if cuts(t,(4.0,5.7),(9.9,11.0),(16.8,18.),(23.7,24.5),(27.8,28.8),(40.6,41.5),(43.6,44.2),(45.35,45.6),(47.1,48.2),(53.9,54.8)) else 1),shad=f(shad),focus=np.linalg.norm(cam[:,:3]-cam[:,3:6],axis=1))
# put the riders in the same file
J_=dict(rider={},pv=[float(x) for x in PV]); write_=write
def write(TR,extra):
    write_({k:v_ for k,v_ in TR.items() if k!='chest'},extra=extra); J=json.load(open(OUT+'dat/anim.json')); buf=bytearray(open(OUT+'dat/anim.bin','rb').read())
    def pu(a):
        while len(buf)%4: buf.append(0)
        q=len(buf); buf.extend(a.tobytes()); return [q,int(a.size)]
    for k,(p,n,c,t_) in RD.items(): J['rider'][k]=dict(pos=pu(p),nrm=pu(n),col=pu(c),idx=pu(t_))
    json.dump(J,open(OUT+'dat/anim.json','w')); open(OUT+'dat/anim.bin','wb').write(buf)
write(TR,J_); print('hero gap ft at jump',round(gap(T_SL-.01),1),'d28',round(hs(28.9),1))

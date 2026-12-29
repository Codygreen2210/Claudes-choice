# exec'd by coaster.py: other riders, rescue moves, camera, tracks
from PIL import Image; from mathutils.kdtree import KDTree
MJ=json.load(open(OUT+'dat/mesh.json')); MB=open(OUT+'dat/mesh.bin','rb').read(); UVS={m['name']:np.frombuffer(MB,np.float32,m['uv'][1],m['uv'][0]).reshape(-1,2) for m in MJ['meshes']}; TXD='/home/claude/claudes-choice/studio/samples/web/para3d/tex/'
def paint(m,img): a=np.asarray(Image.open(TXD+img).convert('RGB')).astype(np.float32)/255; u=UVS[m]; h,w=a.shape[:2]; return a[np.clip(((1-u[:,1]%1)*h).astype(int),0,h-1),np.clip((u[:,0]%1*w).astype(int),0,w-1)]**2.2
def rider_bake():
    """still riders for the other seats: hands on the handles, or arms hanging. colours come from his own textures; alpha 1 where a shirt colour goes"""
    out={}; keep=dict(skin=.5,cloth=.22,shoes=.10,hair=.9,eyes=.15)
    def grip_(): pose(10.); rx('head',(0,0,1),b(8))
    def dang():
        pose(10.); 
        for s,k in((1,'L'),(-1,'R')): aim(k,Vector((.36*s,-.27-.09*s,1.80)),Vector((1.0*s,-.10,1.55)),Vector((-.5*s,-.75,-.1)),Vector((.05*s,-.2,1)),mix('relaxed','loose',.5))
        rx('head',(1,0,0),b(-12))
    for nm,f_ in(('grip',grip_),('dangle',dang)):
        f_(); S=skinB(); S=np.concatenate([S[:,:3],np.tile([[[0,0,0,1.]]],(len(S),1,1))],1); V=[];N=[];C=[];T=[];o=0
        for m,im in dict(skin='man_skin.jpg',cloth='man_cloth.jpg',shoes='man_shoes.jpg',hair=None,eyes='man_eye.jpg').items():
            v_=sv(S,m); t_=SKZ['T_'+m]; t_=t_[~((UVS[m][t_][:,:,0]>.86)&(UVS[m][t_][:,:,1]<.14)).all(1)] if m=='eyes' else t_; col=paint(m,im) if im else np.tile(np.array([.016,.010,.007]) if m=='hair' else np.array([.5,.5,.5]),(len(v_),1)); al0=1; al=((SKZ['V_cloth'][:,2]>.965)).astype(np.float32) if m=='cloth' else np.zeros(len(v_),np.float32)
            if m=='cloth': col=np.where(al[:,None]>.5,.16,col)
            # weld the texture seams so the mesh thins out cleanly
            key=np.round(v_*1e5).astype(np.int64); _,fi_,iv=np.unique(key,axis=0,return_index=True,return_inverse=True); w_=v_[fi_]; tw=iv.reshape(-1)[t_]; tw=tw[(tw[:,0]!=tw[:,1])&(tw[:,1]!=tw[:,2])&(tw[:,0]!=tw[:,2])]; me=D.meshes.new(m); me.from_pydata(w_.tolist(),[],tw.tolist()); ob=D.objects.new('b_'+m,me); bpy.context.scene.collection.objects.link(ob); q=ob.modifiers.new('d','DECIMATE'); q.ratio=keep[m]; e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles(); X=np.empty(len(e.vertices)*3); e.vertices.foreach_get('co',X); X=X.reshape(-1,3); tt_=np.array([x.vertices[:] for x in e.loop_triangles]); D.objects.remove(ob)
            kd=KDTree(len(v_)); [kd.insert(p_,i) for i,p_ in enumerate(v_)]; kd.balance(); ni=np.array([kd.find(p_)[1] for p_ in X]); n=np.zeros_like(X); fn=np.cross(X[tt_[:,1]]-X[tt_[:,0]],X[tt_[:,2]]-X[tt_[:,0]]); [np.add.at(n,tt_[:,i],fn) for i in range(3)]; n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12); V.append(X);N.append(n);C.append(np.c_[col[ni],al[ni]]);T.append(tt_+o);o+=len(X)
        out[nm]=[np.vstack(V).astype(np.float32),np.vstack(N).astype(np.float32),np.vstack(C).astype(np.float32),np.vstack(T).astype(np.uint32)]; print('rider',nm,len(out[nm][3]),'triangles')
    q=np.load(OUT+'rescuer.npz'); out['rescuer']=[q['pos'],q['nrm'],q['col'],q['idx']]; return out
RD=rider_bake(); HOME=np.array(seatM(60.)@Vector((0,0,.95))); xh,yh,zh=HOME; BKP=np.array([xh+.42,yh+.62,BZ]); print('hero hangs at',HOME.round(2))
bz=lambda t:lerp(4.5,BZ,sm(44.5,47.5,t)) if t<T_BACK else 4.5
# ================= camera.  W world, C him (his own axes), K his car
def frame_M(f,t):
    if f=='W': return np.eye(3),np.zeros(3)
    M=np.array(seatM(t) if f=='C' else carM(HC_,t)); return M[:3,:3],M[:3,3]
DN,UP_,FWD=P_(0,0,-1),P_(0,0,1),P_(0,-1,0); W1=lambda x,y,z:P_(x,y,z)
WL=lambda t,k:P_(0,2.,10.5)*(1-k)+np.array(carM(HC_,t))[:3,3]*k
CK=[(0.,'W',W1(8.6,-7.2,4.4),WL(0.,.9),62,UPZ,.0),(.7,'W',W1(10.6,-5.6,7.6),WL(.7,.85),58,UPZ,.0),(1.4,'W',W1(10.2,-3.8,12.4),WL(1.4,.85),56,UPZ,.0),(2.1,'W',W1(8.6,-2.0,16.4),WL(2.1,.9),52,UPZ,.0),(2.8,'W',W1(7.0,-.6,18.2),WL(2.8,1.),50,UPZ,.0),(3.7,'C',P_(1.05,-2.25,1.50),P_(.0,-.12,1.20),46,DN,.006),(5.05,'C',P_(.80,-1.95,1.46),P_(.0,-.12,1.28),44,DN,.006),
 (5.95,'C',P_(1.75,-1.25,-.10),P_(.25,-.45,2.30),60,P_(.25,-1,.0),.002),(6.75,'C',P_(1.70,-1.35,-.20),P_(.25,-.45,2.30),60,P_(.25,-1,.0),.002),(7.75,'C',P_(.72,-1.50,1.34),P_(.0,-.20,1.20),40,DN,.006),(8.95,'C',P_(.50,-1.42,1.32),P_(.0,-.20,1.20),39,DN,.006),
 (10.6,'K',P_(2.10,-2.10,.55),P_(.60,-.95,.06),36,UP_,.004),(12.3,'K',P_(1.62,-1.62,.42),P_(.60,-.95,.05),32,UP_,.004),(13.9,'K',P_(1.72,-1.50,.18),P_(.60,-.95,.03),32,UP_,.004),(16.2,'K',P_(1.66,-1.56,-.30),P_(.60,-.95,.02),32,UP_,.004),
 (18.0,'K',P_(1.65,.35,.34),P_(.64,.95,.03),30,UP_,.004),(19.9,'K',P_(1.45,.50,.28),P_(.66,.95,.02),28,UP_,.004),(21.0,'K',P_(1.75,.0,-.35),P_(.45,.85,.0),36,UP_,.004),(22.1,'K',P_(1.55,-1.9,-1.15),P_(.0,-.1,.10),46,UP_,.003),(23.2,'K',P_(1.40,-2.0,-1.10),P_(.0,-.1,.10),46,UP_,.003),
 (24.6,'C',P_(.62,1.42,1.74),P_(.0,.25,1.42),54,UP_,.004),(26.6,'C',P_(.40,1.30,1.66),P_(.0,.25,1.42),54,UP_,.004),(29.7,'C',P_(.15,1.34,1.64),P_(.0,.25,1.40),55,UP_,.004),
 (31.0,'C',P_(.72,-1.85,1.40),P_(.0,-.06,1.36),40,DN,.005),(35.6,'C',P_(.36,-1.80,1.44),P_(.0,-.06,1.42),38,DN,.005),(36.8,'C',P_(.46,-.98,1.64),P_(.0,-.09,1.555),33,DN,.008),(40.4,'C',P_(.26,-.92,1.63),P_(.0,-.09,1.565),32,DN,.008),
 (41.3,'C',P_(-.70,-1.95,1.32),P_(.0,-.14,1.20),42,DN,.006),(45.0,'C',P_(-.40,-1.85,1.38),P_(.0,-.14,1.26),42,DN,.006),
 (46.2,'W',W1(xh+7.6,yh-3.6,13.6),W1(xh+.7,yh+.5,14.4),58,UPZ,.0),(47.9,'W',W1(xh+5.0,yh-2.9,17.0),W1(xh+.4,yh+.35,18.4),50,UPZ,.002),(49.4,'W',W1(xh+3.5,yh-2.3,18.3),W1(xh+.30,yh+.25,18.75),48,UPZ,.003),(50.4,'W',W1(xh+3.7,yh-2.2,18.2),W1(xh+.4,yh+.4,18.3),48,UPZ,.003),(51.7,'W',W1(xh+3.5,yh-2.0,18.2),W1(xh+.65,yh+.65,17.85),44,UPZ,.003),
 (53.2,'W',W1(23.,25.,7.5),W1(1.0,yh+1.0,11.8),50,UPZ,.0),(56.6,'W',W1(26.,21.,6.0),W1(1.0,yh+.5,11.6),50,UPZ,.0),(57.9,'C',P_(.80,-1.75,1.42),P_(.0,-.16,1.28),38,DN,.006),(TOTAL,'C',P_(.42,-1.42,1.40),P_(.0,-.18,1.32),35,DN,.006)]
if EP: CK=CK[:[k[0] for k in CK].index(56.6)+1]+[(59.7,'W',W1(xh+4.6,yh-2.5,18.5),W1(xh+.45,yh+.55,18.25),50,UPZ,.002),(TOTAL,'W',W1(xh+3.9,yh-2.6,18.35),W1(xh+.45,yh+.55,18.2),47,UPZ,.002)]
cam=np.zeros((NF,11),np.float32); ap=np.zeros(NF,np.float32)
for i in range(NF):
    t=i/30; cam[i],ap[i]=camera_path(CK,frame_M,t); d=np.linalg.norm(cam[i,:3]-cam[i,3:6]); a=.0018+sum(h*math.exp(-(t-q)/.18) for q,h in((3.18,.030),(19.75,.022),(28.75,.004),(49.62,.010)) if t>=q)+.006*(1-ss(2.6,3.2,t)); cam[i,3:6]+=a*min(d,8)*np.array([rnd(t,3,11),rnd(t,5,12),rnd(t,8,10)])
tt=np.arange(NF)/30; f=lambda g:np.array([g(x) for x in tt],np.float32)
def shad(t):
    M=np.array(carM(HC_,min(t,60))); C=M[:3,3]; h=np.array(seatM(t)@Vector((0,-.2,1.1)))
    for a,c_,r in((3.3,np.array(carM(HC_,t))[:3,3],10),(9.4,h,1.9),(17.0,(M@np.array([.6,-.95,0,1]))[:3],.75),(21.2,(M@np.array([.6,.95,0,1]))[:3],.75),(23.6,(M@np.array([0,0,0,1]))[:3],1.9),(30.1,np.array(seatM(t)@Vector((0,.2,1.45))),.7),(45.4,h,1.5),(52.0,np.array([xh+.3,yh+.6,18.2]),3.4),(57.2,np.array([1.,yh,11.]),17),(99,h,1.5)):
        if t<a: return [*c_,r]
cuts=lambda t,*w:any(a<t<b_ for a,b_ in w)
TR.update(cam=cam,ap=ap,bz=f(bz),mph=f(lambda t:abs(DS_(t+.02)-DS_(t-.02))/.04*2.237 if t<3.6 else 0),opn=f(opn),str=np.array([(np.array(World(x)@STRt(x))) for x in tt],np.float32),strz=np.array([(np.array(World(x).to_3x3()@Vector((0,0,1)))) for x in tt],np.float32),
 flush=f(lambda t:(.15*ss(8,20,t)+.35*ss(31,36,t)+.5*ss(36,39.5,t))*(1-ss(50.5,56,t)) if t<T_BACK else .55),xr=f(lambda t:ss(30.15,30.7,t)*(1-ss(35.9,36.35,t))),pw=f(lambda t:0 if 28.72<t<30.2 else (1 if not 28.45<t<28.72 else (.3 if int(t*30)%4<2 else 1))),near=f(lambda t:.03),shut=f(lambda t:1.),expo=f(lambda t:(1.0+.12*(1 if 9.6<t<23.4 else 0))*(1-.62*ss(28.70,28.80,t)*(1-ss(29.95,30.25,t)))),
 ro=f(lambda t:-DS_(t)),nsub=f(lambda t:1.7 if t<3.4 or cuts(t,(5.1,5.9),(7.0,7.7),(9.1,10.4),(16.4,17.7),(23.4,24.4),(29.9,30.8),(36.,36.7),(40.6,41.2),(45.2,46.2),(49.8,51.2),(51.9,53.),(56.8,57.8)) else 1),shad=f(shad),focus=np.linalg.norm(cam[:,:3]-cam[:,3:6],axis=1))
idx=np.arange(0,len(P),20); write_=write
def writeall():
    global NF
    f0=0
    if EP: f0=1698; [TR.__setitem__(k,np.asarray(v)[f0:]) for k,v in list(TR.items())]; NF-=f0
    write_({k:v_ for k,v_ in TR.items()},extra=dict(f0=f0,tback=T_BACK,rider={},pv=[float(x) for x in PV],seat=[SX,SY,SEAT_Z],home=[float(x) for x in HOME],bk=[float(x) for x in BKP],strl=[float(x) for x in STR],lift=float(LIFT(20)),s1=float(ST[S1]),s0=float(ST[S0]))); J=json.load(open(OUT+'dat/anim.json')); buf=bytearray(open(OUT+'dat/anim.bin','rb').read())
    def pu(a):
        while len(buf)%4: buf.append(0)
        q=len(buf); buf.extend(a.tobytes()); return [q,int(a.size)]
    for k,(p,n,c,t_) in RD.items(): J['rider'][k]=dict(pos=pu(p),nrm=pu(n),col=pu(c.astype(np.float32)),idx=pu(t_))
    J['track']=pu(np.c_[Xs[idx],P[idx]].astype(np.float32)); json.dump(J,open(OUT+'dat/anim.json','w')); open(OUT+'dat/anim.bin','wb').write(buf)
writeall()

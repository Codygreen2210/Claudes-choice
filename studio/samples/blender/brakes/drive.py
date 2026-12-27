# exec'd after man.py: the driver in the seat. car space = the car as modelled (nose to -y, wheels on z 0); RIG sits still in it
from mathutils.bvhtree import BVHTree
HIP=Vector((0,-.655,.245)); RIG.location=HIP-REST_['spine05'].translation; RIG.rotation_euler=(0,0,0); OFF=RIG.location.copy(); A_=lambda p:Vector(p)-OFF      # car -> armature
def tree(ns):
    P=[];F=[]
    for n in ns: o=D.objects[n]; b=len(P); m=o.matrix_world; P+=[m@v.co for v in o.data.vertices]; F+=[tuple(b+i for i in p.vertices) for p in o.data.polygons]
    return BVHTree.FromPolygons(P,F)
WUP=Vector((0,-.32,.947)); WC=Vector((0,-.933,.652))
def _rim():
    V=np.array([D.objects[n].matrix_world@v.co for n in('InteriorSteeringWheel01','InteriorSteeringWheel02') for v in D.objects[n].data.vertices])-np.array(WC); u=np.array(WUP); x,y=V[:,0],V@u; r=np.hypot(x,y); k=r>.108; V,x,y,r=V[k],x[k],y[k],r[k]; th=np.arctan2(y,x); P=[];R=[]
    for k in range(48):
        c=-math.pi+(k+.5)*2*math.pi/48; m=(abs((th-c+math.pi)%(2*math.pi)-math.pi)<.10)
        if m.sum()<8: continue
        q=V[m]; f=(q.max(0)+q.min(0))/2; P.append(f); R.append((q[:,0].max()-q[:,0].min())/2)
    return np.array(P)+np.array(WC),np.array(R)
RIMP,RIMR=_rim()
SOLID=[]
def _solid(ns,vox,keep):
    V=[];F=[]
    for n in ns: o=D.objects[n]; b=len(V); m=o.matrix_world; V+=[m@v.co for v in o.data.vertices]; F+=[tuple(b+i for i in p.vertices) for p in o.data.polygons]
    me=D.meshes.new('sol'); me.from_pydata(V,[],F); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=0); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); o=D.objects.new('sol',me); C.objects.link(o); r=o.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=vox; r.use_smooth_shade=True; bpy.context.view_layer.update(); e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m2=e.to_mesh(); P=[v.co.copy() for v in m2.vertices]; Q=[tuple(p.vertices) for p in m2.polygons]; Q=[f for f in Q if keep(P[f[0]])]; e.to_mesh_clear(); D.objects.remove(o); k=D.meshes.new('solid'); k.from_pydata(P,[],Q); k.update(); q=D.objects.new('solid',k); C.objects.link(q); q.parent=CAR; q.hide_render=True; SOLID.append(q); return BVHTree.FromPolygons(P,Q)
RIMT=_solid(['InteriorSteeringWheel01','InteriorSteeringWheel02','InteriorSteeringWheel03','InteriorSteeringCylinder'],.0016,lambda p:True); SPKT=_solid(['InteriorSteeringWheel04'],.0014,lambda p:True)       # rim, spokes and hub in one skin
def treed(t):
    def f(X):
        r=np.empty(len(X))
        for i,x in enumerate(X): p=Vector(x)+OFF; h=t.find_nearest(p); r[i]=h[3]*(1 if (p-h[0]).dot(h[1])>=0 else -1)
        return r
    return f
_r1,_r2=treed(RIMT),treed(SPKT); rimd=lambda X:np.minimum(_r1(X),_r2(X))
# the parking brake: a lever on his right, pivot low by the seat, a round grip on top
LV0=Vector((-.350,-.50,.17)); LVR=.0185
def lever(k): a=lerp(.42,1.02,k); d=Vector((0,-math.cos(a),math.sin(a))); return LV0,d,LV0+d*.36        # pivot, direction, top; k 0 down .. 1 pulled
FING={}
def seat(t=0,brace=0.):
    reset(); X=(1,0,0); sh=wob(t,.006,5.,3); turn('root',Quaternion(Vector(X),-.40)); setm('root',Matrix.Translation(A_(HIP)-hd('spine05'))@gm('root')); rx('spine04',X,-.16); rx('spine02',X,-.12+sh+.05*brace); rx('spine01',X,.05+.04*brace)
def head(yaw=0,pitch=0,roll=0):
    for n,k in(('neck01',.3),('neck02',.3),('head',.4)): rx(n,(1,0,0),(.62+pitch)*k); rx(n,(0,0,1),yaw*k); rx(n,(0,1,0),roll*k)
def leg(s,ank,toe,pole): limb('upperleg01.'+s,'lowerleg01.'+s,'foot.'+s,A_(ank),A_(pole)); d=(hd('toe2-1.'+s)-hd('foot.'+s)); d.x*=.4; turn('foot.'+s,d.rotation_difference(Vector(toe)))
PTR,PBK=.40,.105
def pedal_pt(k): a=PTR*k; c,s_=math.cos(a),math.sin(a); y,z=-1.512+1.58,.232-.44; return Vector((.077,-1.58+PBK+y*c+z*s_,.44-y*s_+z*c)),a          # the pad turns about its pivot at the top of the arm
ORI={}
def grip_wheel(s):                                    # hand at nine / three o'clock
    x=1 if s=='L' else -1; i=int(np.argmin(np.linalg.norm(RIMP-np.array(WC+WUP*float(os.environ.get('GUP','.018'))+Vector((x*.165,0,0))),axis=1))); P=Vector(RIMP[i]); t=Vector(RIMP[(i+1)%len(RIMP)]-RIMP[i-1]).normalized(); t=t if t.dot(WUP)>0 else -t; ph,ti=ORI.get(s,(0,0)); n=Vector((-x,0,0)); n=(n-t*n.dot(t)).normalized(); n=Quaternion(t,ph*x)@n; return P,Quaternion(n,ti*x)@t,n
def bend(s): f=(hd('wrist.'+s)-hd('lowerarm01.'+s)).normalized(); F=handframe(s); return math.degrees(f.angle(Vector(F.col[1]))),F,f
def straighten(s):
    best=None
    for ph in np.arange(-.2,1.3,.1):
        for ti in np.arange(-.5,.51,.1):
            ORI[s]=(ph,ti); P,a,n=grip_wheel(s); place_hand(s,P,a,n,.012,POLE[s]); w=bend(s)[0]; c=w+14*abs(ti)+10*max(0,ph-.75)**2*10
            if best is None or c<best[0]: best=(c,(ph,ti),w)
    ORI[s]=best[1]; print('wrist',s,'turn/tilt',[round(v,2) for v in best[1]],'bend deg',round(best[2]))
def grip_lever(k):                                    # palm over the lever, thumb toward its tip
    p,d,top=lever(k); ph,ti=ORI.get('lev',(0,0)); n=Vector((0,0,-1)); n=(n-d*n.dot(d)).normalized(); n=Quaternion(d,ph)@n; return top-d*.058,Quaternion(n,ti)@d,n
def straighten_lever():                               # try every way round the grip; keep the one with the palm close on it and the wrist straight
    best=None; p0,dd,top=lever(.5); f=lambda X:cyl_d(X,A_(top),dd,LVR); sel=nothumb('R'); FOP=None
    for po in((-.75,.10,.35),(-.95,-.20,.35),(-.70,.15,.15)):
        LPOLE[:]=po
        for ph in np.arange(-3.1,3.1,.26):
            for ti in(-.2,0.,.2):
                ORI['lev']=(ph,ti); P,a,n=grip_lever(.5); place_hand('R',P,a,n,.02,LPOLE)
                if FOP is None: openhand('R'); FOP={k:v.copy() for k,v in BAS.items() if k.startswith('finger') and k.endswith('.R')}
                BAS.update(FOP); MC.clear(); w=bend('R')[0]; g=f(hskin('R',sel)).min(); c=w+1200*max(0,.0015-g)+10*abs(ti)
                if best is None or c<best[0]: best=(c,(ph,ti),w,po,g)
    ORI['lev']=best[1]; LPOLE[:]=best[3]; print('wrist lever',[round(float(v),2) for v in best[1]],'bend',round(best[2]),best[3],'skin gap mm',round(best[4]*1000,1))
DSH={}
def place_hand(s,P,a,n,rad,pole):                     # the palm's skin laid on a round grip through P along a
    for _ in range(3):
        W=hd('wrist.'+s); G=handframe(s); k=(hd('finger2-1.'+s)+hd('finger5-1.'+s)+hd('finger3-1.'+s)+hd('finger4-1.'+s))/4; T=hd('wrist.'+s)
        limb('upperarm01.'+s,'lowerarm01.'+s,'wrist.'+s,getattr(place_hand,'T',{}).get(s,A_(P)),A_(pole)); hand_to(s,a,n); F=handframe(s); d_,n_=Vector(F.col[1]),Vector(F.col[2]); k=(hd('finger2-1.'+s)+hd('finger5-1.'+s))/2
        # wanted: the grip sits just in front of the knuckles, on the palm side
        want=A_(P)-n_*(rad+.0135)-d_*DSH.get(s,.0); T=hd('wrist.'+s)+(want-k); place_hand.T=dict(getattr(place_hand,'T',{}),**{s:T})
def fingers(s,key,k=1.):
    for n,q in FING[key].items(): BAS[n]=Quaternion((1,0,0,0)).slerp(q.to_quaternion(),k).to_matrix().to_4x4()
    MC.clear()
OFFS={}
def nothumb(s): nm,V,W=SKN[s]; return np.nonzero(sum(W[:,i] for i,n in enumerate(nm) if n.startswith('finger1'))<.12)[0]
def openhand(s):                                # fingers straight out along the palm, before they close
    F=handframe(s); d,n=Vector(F.col[1]),Vector(F.col[2])
    for i in(2,3,4,5):
        for j in(1,2,3): b=f'finger{i}-{j}.{s}'; v=tl(b)-hd(b); w=v-n*v.dot(n); turn(b,v.rotation_difference(w-n*.12*w.length if j==1 else w))
def seatpalm(s,key,dist,P,a,n,pole,gap=-.0030):   # skin may press in a little: squash() lays it back on the surface.  the grip lies across the roots of the fingers; back the open hand off until no skin is inside
    for i in range(1,6):
        for j in(1,2,3): BAS.pop(f'finger{i}-{j}.{s}',None)
    MC.clear(); sel=nothumb(s); best=None
    for sh in(.0,.008,.016,.022):
        DSH[s]=-sh; place_hand(s,P,a,n,.03,pole)
        if sh==0: openhand(s)
        for r in np.arange(.004,.06,.0015):
            place_hand(s,P,a,n,r,pole)
            if dist(hskin(s,sel)).min()>gap: break
        c=r+.25*sh
        if best is None or c<best[0]: best=(c,r,-sh)
    OFFS[key]=float(best[1]); DSHK[key]=DSH[s]=float(best[2]); place_hand(s,P,a,n,best[1],pole); print('palm',key,'mm off the grip centre',round(best[1]*1000+13.5,1),'shift',best[2]); return best[1]
DSHK={}
def fit(s,key,dist,gap=-.0036):
    w=grasp(s,dist,gap); F=handframe(s); a,d,n=(Vector(F.col[i]) for i in range(3)); keep=dict(BAS); al=fall(s,1,.10); pos={v:k for k,v in enumerate(al)}; S=[np.array([pos[v] for v in fsel(s,1,j) if v in pos]) for j in(1,2,3)]; oth=np.vstack([hskin(s,fsel(s,i,j)) for i in(2,3) for j in(1,2,3)]); best=None; x3=(hd('finger1-3.'+s)-hd('finger1-1.'+s)).normalized()
    def tryit(x,y,z,z2):
        BAS.clear(); BAS.update(keep); MC.clear(); rx('finger1-1.'+s,a,x); rx('finger1-1.'+s,d,y); ax=(tl('finger1-3.'+s)-hd('finger1-2.'+s)).cross(n).normalized(); rx('finger1-2.'+s,ax,z); rx('finger1-3.'+s,ax,z2); X=hskin(s,al); q=dist(X); m=q.min(); near=np.sqrt(((X[S[2]][:,None]-oth[None])**2).sum(-1)).min()
        return 9000*max(0,gap-m)+(4 if m<gap else 0)+70*min(max(0,q[S[2]].min()-gap),.04)+25*min(max(0,q[S[1]].min()-gap),.04)+900*max(0,.0025-near)+.7*(x*x+y*y)+.25*(z-.2)**2+.25*(z2-.2)**2,dict(BAS),(x,y,z,z2),m,near
    for x in np.linspace(-.6,.6,7):
        for y in np.linspace(-.8,.8,9):
            for z in(0.,.4,.8): c=tryit(x,y,z,z*.7); best=c if best is None or c[0]<best[0] else best
    st=.1
    while st>.012:
        p=best[2]; imp=False
        for q in range(4):
            for zz in(-st,st): u=list(p); u[q]+=zz; u[2]=max(-.1,u[2]); u[3]=max(-.1,u[3]); c=tryit(*u); (best,imp)=((c,True) if c[0]<best[0]-1e-6 else (best,imp))
        if not imp: st*=.5
    BAS.clear(); BAS.update(best[1]); MC.clear(); FING[key]={k:v.copy() for k,v in BAS.items() if k.startswith(('finger','metacarpal')) and k.endswith('.'+s)}; print('fit',key,'fingers closest mm',round(w*1000,1),'thumb',[round(float(v),2) for v in best[2]],'closest mm',round(best[3]*1000,1),'thumb to fingers mm',round(best[4]*1000,1),flush=True)
POLE=dict(L=Vector((.62,-.55,.05)),R=Vector((-.62,-.55,.05)))
def arms_wheel():
    for s in 'LR': P,a,n=grip_wheel(s); DSH[s]=DSHK.get(s+'wheel',0); place_hand(s,P,a,n,OFFS.get(s+'wheel',.015),POLE[s])
HJ=TD+'/hands.json'
def prefit():
    if os.path.exists(HJ) and not os.environ.get('REFIT'):
        j=json.load(open(HJ)); OFFS.update(j['OFFS']); DSHK.update(j['DSHK']); [ORI.__setitem__(k,tuple(v)) for k,v in j['ORI'].items()]; LPOLE[:]=j['LPOLE']; [FING.__setitem__(k,{b:Matrix(m) for b,m in v.items()}) for k,v in j['FING'].items()]; return
    seat(); head()
    for s in 'LR': straighten(s); P,a,n=grip_wheel(s); seatpalm(s,s+'wheel',rimd,P,a,n,POLE[s]); fit(s,s+'wheel',rimd)
    straighten_lever(); P,a,n=grip_lever(.5); p0,dd,top=lever(.5); f=lambda X:cyl_d(X,A_(top),dd,LVR); seatpalm('R','Rlever',f,P,a,n,LPOLE); fit('R','Rlever',f)
    json.dump(dict(OFFS=OFFS,DSHK=DSHK,ORI={k:[float(x) for x in v] for k,v in ORI.items()},LPOLE=list(LPOLE),FING={k:{b:[list(r) for r in m] for b,m in v.items()} for k,v in FING.items()}),open(HJ,'w'))
LPOLE=Vector((-.95,-.20,.35))
def arm_lever(k): P,a,n=grip_lever(k); DSH['R']=DSHK['Rlever']; place_hand('R',P,a,n,OFFS['Rlever'],LPOLE)

def squash():                                          # flesh gives way: any hand skin that would end up inside the wheel or the lever is laid on its surface
    o=D.objects['Human']; g=o.vertex_groups.new(name='handskin'); nm=[n for n in BN if n.startswith(('finger','wrist','metacarpal'))]; gi={v.index for v in o.vertex_groups if v.name in nm}; g.add([v.index for v in o.data.vertices if sum(x.weight for x in v.groups if x.group in gi)>.25],1.,'REPLACE')
    q=ball(None,(0,0,0),1.,BRS); D.objects.remove(q); v,f=shell((0,0,.245),(0,0,.36),.0185,n=40); L_=mesh('leversolid',v,f,BRS,P=LEV); L_.hide_render=True
    for t in SOLID+[L_]: m=o.modifiers.new('squash','SHRINKWRAP'); m.target=t; m.wrap_method='NEAREST_SURFACEPOINT'; m.wrap_mode='OUTSIDE'; m.offset=.0024; m.vertex_group='handskin'

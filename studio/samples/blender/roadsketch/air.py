# exec'd inside scene.py: the big two-rotor helicopter, a smaller one, and the diamond
OLV=vary(mat('olive',(.120,.125,.095),None,.6,.4),(.085,.09,.07),.6,.4,.6,0,None,True); ROT=mat('rot',(.05,.05,.052),None,.5,.4); GLS=mat('gls',(.03,.035,.04),None,.08,.9); TIPM=mat('tip',(.30,.30,.28),(.10,.10,.10)); NAVR=mat('navr',(1,.05,.03),(9,.5,.3)); NAVG=mat('navg',(.05,1,.2),(.5,7,1.2)); NAVW=mat('navw',(1,1,.9),(9,8.6,7.4))
def srect(w,z0,z1,y,n=20,p=3.2):
    r=[]; cz,hz_=(z0+z1)/2,(z1-z0)/2
    for j in range(n): a=6.2832*j/n; c,s=math.cos(a),math.sin(a); r.append(V3(w*math.copysign(abs(c)**(2/p),c),y,cz+hz_*math.copysign(abs(s)**(2/p),s)))
    return r
AIRM={}
def rotor_me(R_,n=3,ch=.42):
    k=(R_,n)
    if k in AIRM: return AIRM[k]
    V=[];F=[]
    for i in range(n):
        a=6.2832*i/n; c,s=math.cos(a),math.sin(a); 
        for r0,r1,q in((.25,R_,ch),):
            b=len(V); pts=[(r0,-q*.25),(r1,-q*.5),(r1,q*.5),(r0,q*.25)]; dr=lambda r:-.35*(r/R_)**2+.18
            for h in(0,.07): V+=[(p*c-w_*s,p*s+w_*c,dr(p)+h) for p,w_ in pts]
            F+=[(b,b+1,b+2,b+3),(b+4,b+7,b+6,b+5)]+[(b+j,b+4+j,b+4+(j+1)%4,b+(j+1)%4) for j in range(4)]
    AIRM[k]=mesh('rotor',V,F,ROT,False,False); return AIRM[k]
def ring_me(R_):
    k=('ring',R_)
    if k not in AIRM: v,f=[],[]; tube(v,f,[V3(R_*math.cos(a),R_*math.sin(a),-.17) for a in np.linspace(0,6.2832,49)],.035,.035,5); AIRM[k]=mesh('ring',v,f,TIPM,False,False)
    return AIRM[k]
def join(objs):       # freeze a set of parts into one mesh (many copies, one memory)
    V=[];F=[];K=[];ms=[]; dg=bpy.context.evaluated_depsgraph_get()
    for o in objs:
        e=o.evaluated_get(dg); me=e.to_mesh(); b=len(V); V+=[tuple(o.matrix_world@v.co) for v in me.vertices]
        for p in me.polygons:
            m=o.data.materials[min(p.material_index,len(o.data.materials)-1)]; 
            if m not in ms: ms.append(m)
            F.append(tuple(q+b for q in p.vertices)); K.append(ms.index(m))
        e.to_mesh_clear()
    me=bpy.data.meshes.new('j'); me.from_pydata(V,[],F); [me.materials.append(m) for m in ms]; me.polygons.foreach_set('material_index',np.array(K,np.int32)); me.shade_smooth(); me.set_sharp_from_angle(angle=.7); [bpy.data.objects.remove(o) for o in objs]; return me
def chin_me():
    if 'chin' in AIRM: return AIRM['chin']
    P=emp(); S=[(8.05,.35,1.05,1.75),(7.8,.85,.75,2.25),(7.2,1.25,.55,2.75),(6.3,1.62,.45,3.05),(5.2,1.85,.42,3.12),(3,1.88,.42,3.12),(-3.5,1.88,.42,3.12),(-5.4,1.86,.95,3.12),(-7.0,1.75,1.75,3.12),(-7.9,1.30,2.35,3.05)]; v,f=loft([srect(w_,a,b,y) for y,w_,a,b in S]); mesh('fus',v,f,OLV,P=P)
    v,f=loft([srect(w_,a,b,y,16,2.6) for y,w_,a,b in((6.9,.35,2.6,3.3),(6.3,.75,2.7,4.05),(5.3,.80,2.7,4.25),(4.3,.62,2.8,3.95),(2.8,.40,2.9,3.35))]); mesh('fp',v,f,OLV,P=P); v,f=loft([srect(w_,a,b,y,16,2.6) for y,w_,a,b in((-2.8,.30,2.9,3.3),(-4.6,.55,2.9,4.3),(-5.9,.66,2.9,5.65),(-7.2,.60,2.9,5.75),(-8.0,.32,3.0,5.35))]); mesh('ap',v,f,OLV,P=P)
    for k in(-1,1):
        v,f=loft([srect(w_,a,b,y,14,2.8) for y,w_,a,b in((4.6,.10,.75,1.35),(3.9,.42,.42,1.55),(-3.2,.42,.42,1.55),(-4.2,.12,.70,1.35))]); o=mesh('spn',v,f,OLV,P=P); o.location=(k*2.0,0,0); v,f=loft([srect(w_,a,b,y,16,2.) for y,w_,a,b in((-4.0,.32,3.35,4.05),(-4.3,.44,3.2,4.2),(-6.2,.44,3.2,4.2),(-6.7,.30,3.35,4.05))]); o=mesh('eng',v,f,OLV,P=P); o.location=(k*1.05,0,0)
        [cyl(P,(k*1.95,y,.30),.38,.32,TIR,'x',18) for y in(3.1,-4.3)]; [ball(P,(k*1.87,y,2.15),.22,GLS,(.25,1,1)) for y in(3.6,2.2,.8,-.6,-2.)]
        v=[(k*1.24,7.20,1.75),(k*1.66,6.25,1.75),(k*1.60,6.25,2.55),(k*1.10,7.10,2.45)]; mesh('w1',[(p[0]*1.02,p[1]+.05,p[2]) for p in v],[(0,1,2,3) if k>0 else (3,2,1,0)],GLS,False,P=P)
    mesh('ws',[(-.80,7.86,1.70),(.80,7.86,1.70),(1.0,7.28,2.58),(-1.0,7.28,2.58)],[(0,1,2,3)],GLS,False,P=P).location=(0,.05,.03); cyl(P,(0,5.35,4.45),.30,.55,ROT,'z',16); cyl(P,(0,-6.55,5.95),.30,.60,ROT,'z',16)
    bpy.context.view_layer.update(); AIRM['chin']=join([o for o in P.children]); return AIRM['chin']
def huey_me():
    if 'huey' in AIRM: return AIRM['huey']
    P=emp(); v,f=loft([srect(w_,a,b,y,18,2.7) for y,w_,a,b in((3.9,.25,.75,1.2),(3.5,.75,.50,1.75),(2.6,1.20,.38,2.25),(1.4,1.30,.35,2.40),(-1.2,1.28,.38,2.40),(-2.4,.85,.75,2.30),(-3.4,.42,1.15,2.10),(-8.6,.16,1.75,2.15))]); mesh('f',v,f,OLV,P=P); v,f=loft([srect(w_,a,b,y,14,2.5) for y,w_,a,b in((.9,.3,2.2,2.6),(.2,.62,2.2,3.0),(-1.9,.60,2.2,3.0),(-2.8,.3,2.1,2.6))]); mesh('m',v,f,OLV,P=P); mesh('fin',[(0,-8.0,2.0),(0,-9.0,2.0),(0,-9.6,3.9),(0,-9.0,3.9)],[(0,1,2,3)],OLV,False,P=P); cyl(P,(0,-.6,3.2),.12,.6,ROT,'z',10)
    for k in(-1,1): v,f=[],[]; tube(v,f,[V3(k*1.25,y,z) for y,z in((3.0,.05),(2.6,-.12),(-1.6,-.12))],.05,.05,6); mesh('sk',v,f,ROT,P=P); [cap(P,(k*1.25,y,-.1),(k*.7,y,.5),.04,ROT) for y in(1.6,-.9)]; mesh('w',[(k*.95,3.32,1.25),(k*1.27,2.4,1.25),(k*1.22,2.4,2.05),(k*.85,3.0,2.0)],[(0,1,2,3) if k>0 else (3,2,1,0)],GLS,False,P=P).location=(k*.03,.05,0)
    bpy.context.view_layer.update(); AIRM['huey']=join([o for o in P.children]); return AIRM['huey']
class Heli:
    def __init__(s,big=True,sd=0):
        s.big=big; s.root=emp(); s.sd=sd; s.b=inst(chin_me() if big else huey_me(),s.root,ix=3); s.r=[]; hubs=[((0,5.35,4.75),9.1,1),((0,-6.55,6.28),9.1,-1)] if big else [((0,-.6,3.5),7.3,1)]
        for p,r_,d in hubs: a=inst(rotor_me(r_,3 if big else 2),s.root,p,ix=3); inst(ring_me(r_),s.root,p,ix=3); s.r.append((a,d))
        s.nav=[inst(NVM[0],s.root,(-2.35 if big else -1.35,0,1.3)),inst(NVM[1],s.root,(2.35 if big else 1.35,0,1.3)),inst(NVM[2],s.root,(0,6.6 if big else 3.2,.25))]; s.lp=[(-2.35,0,1.3) if big else (-1.35,0,1.3),(2.35,0,1.3) if big else (1.35,0,1.3),(0,6.6,.25) if big else (0,3.2,.25)]
    def pose(s,p,yaw=0,bank=0,pitch=-.10,t=0,sc=1.):
        s.p=Vector(p); s.M=Matrix.LocRotScale(s.p,Euler((pitch,bank,yaw),'YXZ'),Vector((sc,)*3)); s.root.location=p; s.root.rotation_mode='YXZ'; s.root.rotation_euler=Euler((pitch,bank,yaw),'YXZ'); s.root.scale=(sc,)*3; [setattr(a,'rotation_euler',(0,0,d*(t*(23.56 if s.big else 34.)+s.sd*1.7+(.5 if d<0 else 0)))) for a,d in s.r]
    def lights(s,t,v=1.):
        M=s.M; b=.5+.5*(math.sin(t*6+s.sd*2.1)>0); return [(*(M@Vector(q)),1,v*k,c,r_) for q,c,k,r_ in zip(s.lp,('red','grn','white'),(.85*b,.65*b,.95),(5,5,8))]
NVM=[None]*3
def navs():
    for i,m in enumerate((NAVR,NAVG,NAVW)): o=ball(None,(0,0,0),(.16,.15,.26)[i],m); NVM[i]=o.data; bpy.data.objects.remove(o)
ALU=vary(mat('alu',(.52,.53,.55),(.42,.44,.47),.34,.85),(.40,.41,.43),.22,.38,.62,.10,.9,True,.05); BLU=mat('blu',(.7,.85,1),(3.2,4.4,6.5)); FLM=[mat(f'fl{k}',(1,.5,.1),c) for k,c in enumerate(((2.6,.62,.05),(3.6,1.35,.14),(4.4,3.0,.95)))]
class Diamond:
    """an upright diamond, top and bottom cut flat, about 15 m tall. origin = its middle"""
    HT,RW_=7.6,5.0
    def __init__(s):
        s.root=emp(); n=4; h,r=s.HT,s.RW_; rows=[(-h,.16*r),(-h+.25,.20*r),(-.45,.965*r),(-.12,r),(.12,r),(.45,.965*r),(h-.25,.20*r),(h,.16*r)]; S=[]
        for z,q in rows: S.append([V3(q*math.cos(a),q*math.sin(a),z) for a in [math.pi/4*0+math.pi/2*j for j in range(4)]])
        SS=[]; [SS.append([S[i][j].lerp(S[i][(j+1)%4],u/6) for j in range(4) for u in range(6)]) for i in range(len(S))]; v,f=loft(SS); s.o=mesh('dia',v,f,ALU,False,P=s.root,ix=3)
        s.sh=emp(s.root); [box(s.root,V3(*p),(.05,.05,l),ROT,(0,0,0),0,ix=3) for p,l in()]
        for j in range(4):          # thin seams so its turning can be read
            for u in(.33,.66):
                for z0,z1,q0,q1 in((-h+.25,-.45,.2*r,.965*r),(.45,h-.25,.965*r,.2*r)): a,b=[V3(q*math.cos(math.pi/2*j),q*math.sin(math.pi/2*j),z).lerp(V3(q*math.cos(math.pi/2*(j+1)),q*math.sin(math.pi/2*(j+1)),z),u)*1.004 for z,q in((z0,q0),(z1,q1))]; v,f=[],[]; tube(v,f,[a,b],.03,.03,4); mesh('seam',v,f,ROT,P=s.root,ix=3)
        s.bl=[]; 
        for j in range(4):
            for u in(.125,.375,.625,.875): p=V3(r*math.cos(math.pi/2*j),r*math.sin(math.pi/2*j),0).lerp(V3(r*math.cos(math.pi/2*(j+1)),r*math.sin(math.pi/2*(j+1)),0),u)*1.012; ball(s.root,p,.17,BLU); s.bl.append(p)
        s.L=[lamp('POINT',0,(1,.52,.18),.9) for _ in range(2)]; s.G=lamp('POINT',0,(.92,.95,1),3.)
    def pose(s,p,f=0.,t=0,yaw=0.,glow=1.,L=14.,E=1.):
        """f 0..1 how hard it is burning, L flame length"""
        s.p=p=Vector(p); s.root.location=p; s.root.rotation_euler=(.02*math.sin(t*.9),.02*math.sin(t*.7+1),yaw+.10*t); b=p.z-s.HT; ln=L*(.25+.75*f); s.ln=ln; s.f=f
        fk=f*(1+.13*math.sin(t*31)+.10*math.sin(t*19.7+1)+.08*math.sin(t*47)); s.fk=fk
        for i,l in enumerate(s.L): l.location=(p.x,p.y,b-.6-ln*(.30,.72)[i]); l.data.energy=E*(9000,14000)[i]*fk
        s.G.location=(p.x,p.y,p.z); s.G.data.energy=0
    def fire(s): b=s.p.z-s.HT; return dict(a=(s.p.x,s.p.y,b+.1),b=(s.p.x,s.p.y,b-s.ln),w0=.95,w1=.95+.30*s.ln,f=s.f)
    def lights(s,g=.55):
        b=s.p.z-s.HT; o=[(s.p.x,s.p.y,s.p.z,1,g,'white',60)]
        if s.fk>.05: o+=[(s.p.x,s.p.y,b-2.5,1,min(1.2,s.fk)*.62,'fire',44),(s.p.x,s.p.y,b-7,1,min(1.2,s.fk)*.55,'fire',70)]
        return o

# night re-creations for Rendlesham: pine forest, three airmen, a light. Rendered as light + depth + normal, then drawn as chalk on black paper in ink.py
import bpy,math,sys,random,numpy as np,os,time,json
from mathutils import Vector,noise,Matrix
VT=bool(os.environ.get('VERT')); RX,RY=(540,960) if VT else (960,540); SPP=int(os.environ.get('SPP',6)); OUT='/root/vt/doc2/art/'; PX='v_' if VT else ''
shot=sys.argv[1]; FR=[int(a) for a in sys.argv[2].split(',')] if len(sys.argv)>2 else None
DUR=dict(wink=13.5,glow=17.4,descend=8.0,drop=10.5,beacon=9.0,beam=20.0,walk=6.0,holes=7.5,run=8.0); FPS=dict(wink=12,glow=10,descend=10,drop=12,beacon=8,beam=8,walk=12,holes=8,run=12); DUR,FPS=DUR[shot],FPS[shot]; NF=int(DUR*FPS); FIELD=shot in('beacon','beam'); GATE=shot=='descend'
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; C=bpy.context.collection
ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(min(1,max(0,(x-a)/(b-a))))
nz=lambda x,y,s,sd=0:noise.noise(Vector((x/s+sd*17.3,y/s-sd*9.1,sd*3.7)))
wob=lambda t,a,f=1.,s=0:a*(noise.noise(Vector((t*f+s*13.7,s*5.1,0)))+.5*noise.noise(Vector((t*f*2.3+s*3.1,9,s))))
DENT=[(-1.35,8.2),(1.45,8.6),(.1,10.9)]
def H(x,y):
    h=.5*nz(x,y,22)+.16*nz(x,y,5,1)+.05*nz(x,y,1.3,2)
    if FIELD and y>2: h=h*.35+.05*math.sin(x*5.2)*ss(2,6,y)
    if GATE and abs(x-.4)<3.2: h*=.12
    if shot=='holes':
        for a,b in DENT: r=math.hypot(x-a,y-b); h-=.075*(1-ss(.10,.24,r)); h+=.035*math.exp(-((r-.29)/.07)**2)
    return h
def mat(n,c,emit=None,rough=1.):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=rough
    if emit: b.inputs['Emission Color'].default_value=(*emit,1); b.inputs['Emission Strength'].default_value=1
    return m
def mesh(n,V,F,m,smooth=True,link=True):
    me=bpy.data.meshes.new(n); me.from_pydata([tuple(v) for v in V],[],F); me.materials.append(m); me.update()
    if smooth: me.shade_smooth()
    if not link: return me
    o=bpy.data.objects.new(n,me); C.objects.link(o); return o
GRD=mat('g',(.46,.45,.44)); BK=mat('bark',(.62,.60,.58)); ND=mat('needle',(.24,.25,.24)); FERN=mat('fern',(.40,.39,.37)); CO=mat('coat',(.62,.63,.60)); PT=mat('pants',(.46,.47,.45)); SK=mat('skin',(.75,.72,.70)); BT=mat('boot',(.08,.08,.08)); CAP=mat('cap',(.10,.10,.11)); MET=mat('metal',(.10,.10,.11),None,.35); FE=mat('fence',(.62,.62,.62)); WD=mat('wood',(.55,.54,.52)); HS=mat('house',(.50,.50,.49)); WIN=mat('win',(.9,.8,.5),(1.2,.95,.45)); RL=mat('rl',(1,.1,.05),(3,.10,.05)); BL=mat('bl',(.2,.4,1),(.30,.75,3.0)); WL=mat('wl',(1,1,1),(2.4,2.4,2.3))
def axis(c,near,far,d0,g):
    a=[0.]; d=d0
    while a[-1]<far: a.append(a[-1]+d); d=d if a[-1]<near else d*g
    return sorted(set([c-v for v in a]+[c+v for v in a]))
xs=axis(0,7,420,.10 if shot=='holes' else .22,1.09); ys=axis(9 if shot=='holes' else 8,6 if shot=='holes' else 12,520,.06 if shot=='holes' else .22,1.08)
V=[(x,y,H(x,y)) for y in ys for x in xs]; n=len(xs); mesh('ground',V,[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(len(ys)-1) for i in range(n-1)],GRD)
R=random.Random(11)
def tube(V,F,P,r0,r1,k=7):
    b=len(V); 
    for i,p in enumerate(P):
        d=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized(); u=d.cross(Vector((.3,.9,.1))).normalized(); w=d.cross(u); r=r0+(r1-r0)*i/(len(P)-1)
        for j in range(k): a=6.2832*j/k; V.append(p+u*(r*math.cos(a))+w*(r*math.sin(a)))
    for i in range(len(P)-1):
        for j in range(k): F.append((b+i*k+j,b+i*k+(j+1)%k,b+(i+1)*k+(j+1)%k,b+(i+1)*k+j))
TR=[]
for q in range(6):         # tall plantation pine: bare trunk with dead stubs, dark crown
    V=[];F=[]; Ht=R.uniform(16,21); bend=Vector((R.uniform(-.5,.5),R.uniform(-.5,.5),0)); P=[Vector((0,0,-.4))+Vector((bend.x*(i/10)**2,bend.y*(i/10)**2,(Ht+.4)*i/10)) for i in range(11)]; tube(V,F,P,.19,.05,9); at=lambda z:P[min(10,int(z/Ht*10))].lerp(P[min(10,int(z/Ht*10)+1)],z/Ht*10%1)
    for _ in range(26): z=R.uniform(2.2,Ht*.55); a=R.random()*6.28; L=R.uniform(.35,1.5); p=at(z); d=Vector((math.cos(a),math.sin(a),R.uniform(-.25,.25))); tube(V,F,[p,p+d*L*.5,p+d*L+Vector((0,0,R.uniform(-.2,.15)))],.022,.006,4)
    tr=mesh('trunk',V,F,BK,True,False); V=[];F=[]
    for _ in range(46):
        z=R.uniform(Ht*.52,Ht*.99); a=R.random()*6.28; L=(1.15-(z/Ht))*R.uniform(2.6,5.2)+.3; p=at(z); d=Vector((math.cos(a),math.sin(a),R.uniform(-.1,.35)))
        for _ in range(30):
            c=p+d*L*R.uniform(.25,1)+Vector([R.uniform(-.38,.38) for _ in range(3)]); e=R.uniform(.10,.24); u=Vector([R.uniform(-1,1) for _ in range(3)]).normalized()*e; w=Vector([R.uniform(-1,1) for _ in range(3)]).normalized()*e*.35; b=len(V); V+=[c-u-w,c+u-w,c+u+w,c-u+w]; F.append((b,b+1,b+2,b+3))
    TR.append((tr,mesh('crown',V,F,ND,False,False)))
FM=[]
for q in range(4):         # dead bracken
    V=[];F=[]
    for s in range(16):
        a=R.random()*6.28; L=R.uniform(.45,.95); d=Vector((math.cos(a),math.sin(a),R.uniform(.5,1.4))).normalized(); p=Vector((0,0,0)); 
        for j in range(6):
            q0=p+d*L/6; d=(d+Vector((0,0,-.20))).normalized(); u=Vector((-math.sin(a),math.cos(a),0))*(.17*(1-j/6.5)); b=len(V); V+=[p-u*.9,p+u*.9,q0+u*.5,q0-u*.5]; F.append((b,b+1,b+2,b+3)); p=q0
    FM.append(mesh('fern',V,F,FERN,False,False))
def inst(me,x,y,s,sink=0,rz=None): o=bpy.data.objects.new('i',me); o.location=(x,y,H(x,y)-sink); o.rotation_euler=(0,0,R.random()*6.28 if rz is None else rz); o.scale=(s,s,s); C.objects.link(o); return o
def tree(x,y,s=1): t,c=R.choice(TR); r=R.random()*6.28; inst(t,x,y,s,0,r); inst(c,x,y,s,0,r)
def clear(x,y):
    if shot=='holes': return math.hypot(x-.1,y-9)<5.2 or (abs(x)<1.6 and y<9)
    if shot in('wink','walk','run'): return abs(x-.5*math.sin(y/9))<1.55 and y<46
    if shot=='glow': return (abs(x)<1.5 and y<12) or math.hypot(x-.4,y-17)<3.9
    if shot=='drop': return (abs(x)<2.6 and y<17) or (abs(x-.5)<1.4 and y<40)
    if GATE: return y<30 or abs(x-.4)<3.6
    return y>1 if FIELD else False
if FIELD:
    for i in range(170): x=R.uniform(-60,60); y=R.uniform(-16,0); (tree(x,y,R.uniform(.8,1.1)) if abs(x)>3.0 or y>-3 and abs(x)>2.4 else 0)
    for i in range(520): tree(R.uniform(-420,420),R.uniform(255,330),R.uniform(.55,.8))
    for i in range(240): x=R.uniform(-60,60); y=R.uniform(-9,1.6); inst(R.choice(FM),x,y,R.uniform(.7,1.3))
    hx,hy=-46,190; z=H(hx,hy)
    for c,s,m in(((hx,hy,z+2.6),(15,8,5.4),HS),((hx+12,hy+1,z+1.7),(9,6,3.6),HS)): bpy.ops.mesh.primitive_cube_add(size=1,location=c); o=bpy.context.object; o.scale=s; o.data.materials.append(m)
    mesh('roof',[(hx-8,hy-4.4,z+5.2),(hx+8,hy-4.4,z+5.2),(hx+8,hy+4.4,z+5.2),(hx-8,hy+4.4,z+5.2),(hx-8,hy,z+9),(hx+8,hy,z+9)],[(0,1,5,4),(2,3,4,5),(0,4,3),(1,2,5)],WD,False)
    for wx,wz in((-4,1.8),(3.4,1.8),(-4,4.2)): bpy.ops.mesh.primitive_cube_add(size=1,location=(hx+wx,hy-4.05,z+wz)); o=bpy.context.object; o.scale=(1.3,.1,1.3); o.data.materials.append(WIN)
else:
    y=1.5 if not GATE else 32
    while y<(95 if not GATE else 120):
        x=-46-(y if GATE else 0)*.4
        while x<46+(y if GATE else 0)*.4:
            a,b=x+R.uniform(-.8,.8),y+R.uniform(-.8,.8)
            if not clear(a,b) and R.random()<.86: tree(a,b,R.uniform(.8,1.15))
            x+=4.0 if not GATE else 4.6
        y+=3.4 if not GATE else 5
    for i in range(1500 if not GATE else 1300):
        x=R.gauss(0,14); y=R.uniform(.8,46) if not GATE else R.uniform(3,34)
        if shot in('wink','walk','run') and abs(x-.5*math.sin(y/9))<.75 or shot=='holes' and (math.hypot(x-.1,y-9)<3.6 or y<7) or shot=='glow' and math.hypot(x-.4,y-17)<2.4 or shot=='drop' and abs(x)<1.9 and y<15 or GATE and abs(x-.4)<3.4: continue
        inst(R.choice(FM),x,y,R.uniform(.6,1.35))
if GATE:                    # chain gate and fence with angled tops
    def bar(a,b,r,m=FE): V=[];F=[]; tube(V,F,[Vector(a),(Vector(a)+Vector(b))/2,Vector(b)],r,r,6); mesh('bar',V,F,m)
    GY=11.
    for x in(-3,.4,.55,3.9): bar((x,GY,0),(x,GY,2.7),.05)
    for z in(.25,1.35,2.5): bar((-3,GY,z),(.4,GY,z),.035); bar((.55,GY,z),(3.9,GY,z),.035)
    for s in(-1,1):
        for k in range(9): x=(-3.1 if s<0 else 4.0)+s*k*2.6; bar((x,GY,0),(x,GY,2.6),.06,WD); bar((x,GY,2.6),(x,GY-.45,3.05),.045,WD)
        for z,dy in((2.62,0),(2.8,-.18),(3.02,-.42)): bar((-3.1 if s<0 else 4.0,GY+dy,z),((-3.1 if s<0 else 4.0)+s*21,GY+dy,z),.012)
    V=[];F=[]
    def wire(a,b): u=Vector((0,0,0)); p,q=Vector(a),Vector(b); w=Vector((.009,0,0)); k=len(V); V.extend([p-w,p+w,q+w,q-w]); F.append((k,k+1,k+2,k+3))
    x=-24.
    while x<25:
        wire((x,GY,.1),(x+2.4,GY,2.5)); wire((x+2.4,GY,.1),(x,GY,2.5)); x+=.30
    mesh('mesh',V,F,FE,False); bar((5.6,9.2,0),(5.6,9.2,5.2),.07,WD); bar((5.6,9.2,5.2),(4.9,9.2,5.3),.05,WD); bpy.ops.mesh.primitive_cube_add(size=1,location=(4.75,9.2,5.24)); o=bpy.context.object; o.scale=(.5,.28,.12); o.data.materials.append(WL)
# ---- airmen: jointed, field jacket, beret, flashlight
def cap(P,a,b,r,m,r2=None):
    a,b=Vector(a),Vector(b); V=[];F=[]; d=(b-a).normalized(); u=d.cross(Vector((.31,.9,.12))).normalized(); w=d.cross(u); r2=r if r2 is None else r2; rows=[]
    for k in range(5): t=k/4*math.pi/2; rows.append((a-d*r*math.cos(t),r*math.sin(t)))
    for k in range(5): t=k/4*math.pi/2; rows.append((b+d*r2*math.sin(t),r2*math.cos(t)))
    for c,q in rows:
        for j in range(12): g=6.2832*j/12; V.append(c+u*q*math.cos(g)+w*q*math.sin(g))
    for i in range(len(rows)-1):
        for j in range(12): F.append((i*12+j,i*12+(j+1)%12,(i+1)*12+(j+1)%12,(i+1)*12+j))
    o=mesh('cap',V,F,m); o.parent=P; return o
def emp(P=None,loc=(0,0,0)): e=bpy.data.objects.new('e',None); C.objects.link(e); e.parent=P; e.location=loc; return e
class Man:             # faces +y
    def __init__(s,x,y,yaw=0,ph=0,torch=True,meter=False):
        s.x,s.y,s.yaw,s.ph=x,y,yaw,ph; s.root=emp(); s.hip=emp(s.root,(0,0,.95)); B=s.hip
        s.chest=emp(B,(0,0,.08)); cap(B,(-.08,0,.0),(.08,0,.0),.145,PT); t=cap(s.chest,(0,0,.04),(0,.0,.40),.185,CO,.20); t.scale=(1.12,.78,1); cap(s.chest,(-.17,0,.43),(.17,0,.43),.085,CO); cap(s.chest,(0,0,.50),(0,.01,.56),.062,SK); cap(s.chest,(-.05,-.03,.50),(.05,-.03,.50),.075,CO)
        s.head=emp(s.chest,(0,.02,.60)); cap(s.head,(0,.0,.05),(0,.015,.12),.092,SK,.10); c=cap(s.head,(-.02,-.01,.185),(.05,0,.175),.098,CAP,.075); c.scale=(1.05,1.08,.62); c.location=(0,0,.075); cap(s.head,(-.06,-.005,.135),(.06,-.005,.135),.085,CAP)
        s.leg=[]; s.arm=[]
        for k in(-1,1):
            h=emp(B,(k*.095,0,-.02)); cap(h,(0,0,0),(0,0,-.42),.088,PT,.066); kn=emp(h,(0,0,-.44)); cap(kn,(0,0,0),(0,0,-.36),.064,PT,.052); cap(kn,(0,-.02,-.42),(0,.13,-.445),.052,BT,.045); s.leg.append((h,kn))
            a=emp(s.chest,(k*.235,0,.42)); cap(a,(0,0,0),(k*.02,0,-.25),.062,CO,.052); el=emp(a,(k*.02,0,-.27)); cap(el,(0,0,0),(0,0,-.21),.051,CO,.042); cap(el,(0,0,-.26),(0,.01,-.30),.036,SK); s.arm.append((a,el))
        s.torch=torch; s.tw=None
        if torch:
            T=emp(s.arm[1][1],(0,.0,-.31)); cap(T,(0,-.05,0),(0,.13,0),.022,MET); l=bpy.data.lights.new('torch','SPOT'); l.energy=900; l.spot_size=math.radians(30); l.spot_blend=.55; l.shadow_soft_size=.03; l.color=(1,.95,.85); s.lo=bpy.data.objects.new('torch',l); C.objects.link(s.lo); s.light=l
        if meter: M=emp(s.arm[0][1],(.0,.04,-.33)); bpy.ops.mesh.primitive_cube_add(size=1,location=(0,.03,-.06)); o=bpy.context.object; o.scale=(.13,.22,.13); o.data.materials.append(MET); o.parent=M; cap(M,(0,-.05,.05),(0,.10,.05),.012,MET)
    def pose(s,ph,amp=1.,lean=0.,aim=None,prone=0.,crouch=0.,look=0.):
        z=H(s.x,s.y); s.root.location=(s.x,s.y,z); s.root.rotation_euler=(0,0,s.yaw); w=math.sin(ph); 
        up=.02*abs(math.cos(ph))*amp-crouch*.30; s.hip.location=(0,0,.95+up); s.hip.rotation_euler=(-lean*.4,0,.07*w*amp); s.chest.rotation_euler=(-lean-.05*amp-crouch*.45,0,-.12*w*amp)
        for k,(h,kn) in zip((1,-1),s.leg): q=k*w; h.rotation_euler=(.52*q*amp+crouch*1.05,0,0); kn.rotation_euler=(-(max(0,-math.cos(ph)*k)*.85+.10)*amp-crouch*1.75,0,0)
        for i,(a,el) in enumerate(s.arm):
            q=(-w if i==0 else w); a.rotation_euler=(.42*q*amp+.10,0,0); el.rotation_euler=(.35+.25*amp,0,0)
        if s.torch: a,el=s.arm[1]; a.rotation_euler=(.55+.06*w,0,-.10); el.rotation_euler=(.95,0,0)
        s.head.rotation_euler=(lean*.5,0,look)
        if prone>0:       # goes down on his front
            s.hip.location=(0,-.10*prone+.35*prone,(.95+up)*(1-prone)+.17*prone); s.hip.rotation_euler=(-1.42*prone,0,.05); s.chest.rotation_euler=(.16*prone,0,0); s.head.rotation_euler=(.75*prone,0,look)
            for k,(h,kn) in zip((1,-1),s.leg): h.rotation_euler=(.12*prone*(k>0),0,k*.16*prone); kn.rotation_euler=(-.12,0,0)
            for i,(a,el) in enumerate(s.arm): a.rotation_euler=(2.35*prone+.2*(1-prone),0,(.5 if i==0 else -.5)*prone); el.rotation_euler=(.75,0,(-.9 if i==0 else .9)*prone)
        s.aim=aim
    def beam(s,t):
        if not s.torch: return None
        bpy.context.view_layer.update(); p=s.arm[1][1].matrix_world@Vector((0,.13,-.31)); d=(Vector(s.aim)-p).normalized(); s.lo.location=p+d*.12; s.lo.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); return p,p+d*11
def plight(e,col,size=.3): l=bpy.data.lights.new('p','POINT'); l.energy=e; l.color=col; l.shadow_soft_size=size; o=bpy.data.objects.new('p',l); C.objects.link(o); return o
# a dim cold sky so shapes never vanish
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.70,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.012 if not FIELD else .03
mn=bpy.data.lights.new('moon','SUN'); mn.energy=.42 if not FIELD else .40; mn.color=(.7,.82,1); mo=bpy.data.objects.new('moon',mn); mo.rotation_euler=(math.radians(52),0,math.radians(-28)); C.objects.link(mo)
cam=bpy.data.cameras.new('c'); cam.clip_end=9000; cam.clip_start=.05; co=bpy.data.objects.new('c',cam); C.objects.link(co); sc.camera=co; cam.sensor_width=36
def look(p,t,roll=0,lens=35):
    p=Vector(p); q=(Vector(t)-p).to_track_quat('-Z','Y'); co.location=p; co.rotation_euler=(q.to_matrix()@Matrix.Rotation(roll,3,'Z')).to_euler(); cam.lens=lens
M=[]; UFO=None
if shot=='wink': HT=[plight(0,(1,.95,.85)) for _ in range(0)]; tl=bpy.data.lights.new('t','SPOT'); tl.energy=750; tl.spot_size=math.radians(34); tl.spot_blend=.6; tl.shadow_soft_size=.03; to=bpy.data.objects.new('t',tl); C.objects.link(to); M=[Man(-1.0,5.0,0,0),Man(.95,6.6,0,1.7,True)]; GLOW=plight(0,(1,.10,.05),.2)
if shot=='walk': M=[Man(-.75,3.4,0,0),Man(.55,4.3,0,2.1),Man(-.15,6.0,0,4.0)]; GLOW=plight(0,(.75,.85,1),1)
if shot=='run': M=[Man(-.8,3.4,0,0),Man(.75,4.6,0,2.1),Man(-.25,6.6,0,4.0)]; GLOW=plight(0,(1,.35,.30),.6); GLO2=plight(0,(.35,.5,1),.6)
if shot=='drop': M=[Man(-1.25,6.2,0,0),Man(.25,7.4,0,2.2),Man(1.55,5.6,0,4.1)]; GLOW=plight(0,(.85,.92,1),.8)
if shot=='glow':
    M=[Man(-1.15,4.0,0,.3,False)]; UFO=emp(); 
    V=[(-1.35,-1.1,0),(1.35,-1.1,0),(1.35,1.1,0),(-1.35,1.1,0),(-.16,-.12,1.9),(.16,-.12,1.9),(.16,.12,1.9),(-.16,.12,1.9),(-1.15,-.9,-.22),(1.15,-.9,-.22),(1.15,.9,-.22),(-1.15,.9,-.22)]; o=mesh('ufo',V,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7),(8,9,1,0),(9,10,2,1),(10,11,3,2),(11,8,0,3),(11,10,9,8)],mat('hull',(.80,.82,.85),(.16,.18,.20),.35),False); o.parent=UFO
    for k in range(6): bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,radius=.075,location=(-.98+k*.392,-1.02,-.11)); b=bpy.context.object; b.data.materials.append(BL); b.parent=UFO
    bpy.ops.mesh.primitive_uv_sphere_add(segments=14,ring_count=10,radius=.13,location=(0,0,2.02)); RB=bpy.context.object; RB.data.materials.append(RL); RB.parent=UFO
    for sx,sy in((-1,-1),(1,-1),(0,1)): cap(UFO,(sx*.85,sy*.6,-.2),(sx*1.0,sy*.72,-1.0),.035,MET)
    GLOW=plight(0,(.92,.96,1),.7); BLUE=plight(0,(.15,.45,1),.4); REDL=plight(0,(1,.08,.04),.2); BACK=plight(0,(.85,.92,1),1.2); FRT=plight(0,(.9,.95,1),.6)
if shot=='descend': GLOW=plight(0,(.9,.95,1),1.5); M=[Man(-1.7,7.0,.0,0,False),Man(-2.7,7.6,-.2,1,False)]; LAMP=plight(700,(1,.9,.7),.15); LAMP.location=(4.75,9.1,5.05)
if FIELD: M=[Man(-2.3,7.5,0,0,shot=='beam'),Man(-.9,9.2,0,1.7,False),Man(1.7,8.2,0,3.1,False)]+([Man(3.0,10.4,.1,4.4,False)] if shot=='beam' else []); GLOW=plight(0,(.9,.95,1),.5)
if shot=='holes':
    M=[Man(-2.9,12.0,-1.35,0,True),Man(2.7,12.9,2.3,1.,False,True)]; GLOW=plight(0,(1,1,1),.3)
    for a,b in DENT: V=[];F=[]; tube(V,F,[Vector((a+.42,b+.1,H(a+.42,b+.1)-.1)),Vector((a+.43,b+.1,.25)),Vector((a+.45,b+.12,H(a+.42,b)+.62))],.022,.018,6); mesh('stake',V,F,WD)
    kl=bpy.data.lights.new('k','SPOT'); kl.energy=1500; kl.spot_size=math.radians(76); kl.spot_blend=.7; kl.shadow_soft_size=.04; ko=bpy.data.objects.new('k',kl); C.objects.link(ko)
from bpy_extras.object_utils import world_to_camera_view as wc
def aimspot(o,p,t): o.location=p; o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
def pose(i):
    t=i/FPS; ex=dict(L=[],B=[]); bm=[]
    if shot=='wink':
        y=.95*t; st=t*3.4; p=(.12*math.sin(st*.5)+wob(t,.15,.5),y-1.2,1.62+H(0,y)+.045*abs(math.sin(st))); 
        lz=1.9+wob(t,.5,.35,8); lx=1.1+2.6*math.sin(t*.42+.4)+wob(t,.8,.5,7); ly=62; pul=max(.0,math.sin(t*2.6+.6))**.7*(.6+.4*noise.noise(Vector((t*5,0,0)))+.2)+.10; r=(lx,ly,lz+1.2)
        look(p,(.45*lx*.2+wob(t,.9,.45,2),y+22,1.75+wob(t,.5,.6,3)),wob(t,.035,1.2,5),36)
        aimspot(to,(p[0]+.25,p[1]+.1,p[2]-.35),(2.6*math.sin(t*1.15+1.2)+wob(t,1.5,.9,9),y+13,1.2+wob(t,1.6,.8,4)))
        for k,m in enumerate(M): m.y=[4.6,6.4][k]+.95*t; m.x=[-1.02,.92][k]+.5*math.sin(m.y/9)*.8; m.pose(st+k*1.7,.75,.05,(m.x+wob(t,3.0,.7,20+k)+(-1.5 if k==0 else 1.8),m.y+9,.9+wob(t,1.2,.7,30+k)))
        GLOW.location=r; GLOW.data.energy=5200*pul; ex['L'].append((*r,1,pul,'red',26)); ex['pul']=pul
    elif shot=='walk':
        st=t*4.6
        for k,m in enumerate(M): m.y=[3.0,4.0,5.8][k]+1.35*t; m.x=[-.8,.6,-.1][k]+.5*math.sin(m.y/9); m.pose(st+k*2.1,1.,.06,(m.x+wob(t,3.4,.8,20+k),m.y+9,.9+wob(t,1.6,.8,30+k)))
        look((.1+wob(t,.12,.6),-1.6+.55*t,1.75),(.35,14+t,1.75+wob(t,.2,.6,2)),wob(t,.01,1,3),38); fl=.55+.45*noise.noise(Vector((t*2.2,3,0))); GLOW.location=(5,74,9); GLOW.data.energy=52000*fl; ex['L'].append((5,74,7,1,.8*fl,'white',40))
    elif shot=='run':
        st=t*9.2; Yr=2.9*t; px=lambda y:.5*math.sin(y/9)
        for k,m in enumerate(M): m.y=[3.6,4.9,7.0][k]+Yr*[1,1.02,.98][k]; m.x=[-.85,.8,-.2][k]+px(m.y); m.pose(st+k*2.1,1.45,.24,(m.x+wob(t,3.2,1.3,20+k),m.y+9,1.0+wob(t,1.6,1.3,30+k)))
        cy=.4+Yr; look((px(cy)+.05+wob(t,.22,1.6),cy,1.5+H(0,cy)+.07*abs(math.sin(st*.5+.4))),(px(cy+12)*.6+.25+wob(t,.7,1.2,4),cy+15,(1.75 if not VT else 1.6)+wob(t,.5,1.5,5)),wob(t,.06,1.6,3),30 if not VT else 27)
        a=.75+.25*math.sin(t*9); b=.75+.25*math.sin(t*7+2); gx=1.0+1.3*math.sin(t*.8+.3); gy=50+Yr*.75; gz=3.4+.5*math.sin(t*1.3); GLOW.location=(gx-1,gy,gz+1.5); GLOW.data.energy=42000*a; GLO2.location=(gx+1.2,gy,gz-.4); GLO2.data.energy=30000*b
        ex['L']+=[(gx-.9,gy,gz+.9,1,1.15*a,'red',27),(gx+1.0,gy,gz-.2,1,1.15*b,'blue',23)]
    elif shot=='drop':
        T1,T2=4.0,7.9; dist=lambda t:1.95*min(t,T1)+(.55*(min(t,T2)-T1) if t>T1 else 0); st=min(t,T1)*7+(max(0,min(t,T2)-T1))*2.6
        for k,m in enumerate(M):
            t2=T2+.14*k; d=ss(t2,t2+.75,t); m.y=[1.7,2.7,1.2][k]+dist(t)+.35*ss(t2-.1,t2+.5,t); m.pose(st+k*2.1,(1.15 if t<T1 else .5)*(1-ss(T2-.2,T2+.2,t)),.16*(1-d),(m.x+wob(t,2.2,1.4,20+k),m.y+8,1.0+wob(t,1.2,1.4,30+k)-d*.6),d,.30*ss(T1,T1+.5,t)*(1-d))
        fl=(.10+.08*noise.noise(Vector((t*4,1,0))) if t<T1 else 1.15*math.exp(-(t-T1)*.8)+.55+.18*noise.noise(Vector((t*3,1,0)))+.7*math.exp(-((t-T2)/.35)**2)); s=.10*math.exp(-max(0,t-T1)*1.5)*(t>T1)+.10*math.exp(-abs(t-T2-.3)*3)
        look((.05+wob(t,.2+s,1.5),-2.0+.80*dist(t),1.75-.45*ss(T2,T2+.9,t)+wob(t,.05+s,3,2)),(.4+wob(t,.4+s*5,1.3,4),20,1.7-1.5*ss(T2,T2+1.,t)+wob(t,.3+s*4,1.6,5)),wob(t,.03+s*.4,2,3),32); gx=1.2+1.6*math.sin(t*.5); GLOW.location=(gx,36,3.2); GLOW.data.energy=30000*fl; ex['L'].append((gx,36,2.6,1,min(1.25,fl),'white',52))
    elif shot=='glow':
        go=ss(13.3,17.2,t); hv=.10*math.sin(t*1.5); g0=H(.4,17); x=.4+7.5*go**1.5*1.0; y=17+34*go**1.7; z=g0+1.05+hv+.9*go; UFO.location=(x,y,z); UFO.rotation_euler=(wob(t,.03,.8,1),wob(t,.05,.8,2)+.12*go,.10+.25*math.sin(t*.35)); f=1-ss(16.5,17.3,t)
        pr_=.18+.82*max(0,math.sin(t*3.4))**2; GLOW.location=(x,y-.4,z+.4); GLOW.data.energy=950*f; BLUE.location=(x,y-.9,z-.7); BLUE.data.energy=300*f; REDL.location=(x,y,z+2.4); REDL.data.energy=360*pr_*f; BACK.location=(x+.2,y+5,z+1.6); FRT.location=(x-2.4,y-3.6,z+2.2); FRT.data.energy=520*f; BACK.data.energy=5200*f*(.9+.1*math.sin(t*7))
        RL.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=(.15+1.2*pr_)*f; BL.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=f
        ex['L']+= [(x,y,z+2.02,1,pr_*f,'red',13)]+[(*(UFO.matrix_basis@Vector((-.98+k*.392,-1.05,-.11))),1,f*(.75+.25*math.sin(t*5+k)),'blue',5) for k in range(6)]+[(x,y+1.6,z+.7,0,f,'halo',50)]
        m=M[0]; m.y=3.7+.9*ss(1,6,t); m.pose(t*2.6 if 1<t<6 else 0,.45*(1-ss(5.4,6.2,t))*ss(1,1.5,t),.10,None,0,.22+.16*ss(5.5,7,t),.06*math.sin(t))
        look((.55+wob(t,.10,.5)-.25*ss(0,14,t),-.6+1.6*ss(0,13,t),1.42+wob(t,.06,.8,2)),(.4+(x-.4)*.5+wob(t,.2,.5,3),y,1.75+hv*.3+.4*go),wob(t,.012,.8,4),40+9*ss(0,13,t))
    elif shot=='descend':
        u=ss(-.8,5.2,t); x=9-7*u; z=62-52*u**1.05; y=110; pf=1 if z>14 else ss(6,14,z); GLOW.location=(x,y,max(3,z)); GLOW.data.energy=(90000+240000*u)*(.85+.15*math.sin(t*13)); 
        for k,(a,c,s_) in enumerate(((0,'white',22),(-3.6,'red',11),(3.2,'blue',11))): ex['L'].append((x+a*(1+.2*math.sin(t+k)),y,z+[0,2.2,1.6][k]+.8*math.sin(t*1.7+k*2),1,(.8+.2*math.sin(t*9+k*2)),c,s_))
        for k,m in enumerate(M): m.pose(0,0,-.05,None,0,0,-.18*ss(1.5,4,t)); 
        M[1].x=-2.75-.55*ss(4,5.4,t); M[1].pose(t*5 if 4<t<5.4 else 0,.8 if 4<t<5.4 else 0,0,None,0,0,-.2)
        look((.2+wob(t,.05,.5),.6,1.75),(.35+wob(t,.15,.4,2),30,5.4-.8*u+wob(t,.1,.5,3)),0,29+3*ss(0,8,t))
    elif shot=='beacon':
        ph=(t+1.1)%5.0; fl=math.exp(-((ph-2.5)/.16)**2); st=t*4.2
        for k,m in enumerate(M): m.y=[7.5,9.2,8.2][k]+1.2*t; m.pose(st+k*2.1,.9,.05)
        look((0+wob(t,.08,.6),1.4+.35*t,1.7),(3.5,120,6.0+wob(t,.6,.6,2)),wob(t,.008,1,3),42); L_=(62,1200,16); ex['L'].append((*L_,1,.25+1.3*fl,'white',7+17*fl)); ex['sweep']=ph; GLOW.location=(20,300,60); GLOW.data.energy=0
        ex['house']=1
    elif shot=='beam':
        st=t*4.4; mv=1-ss(3.6,4.4,t); d=min(t,4.0)*1.25; up_=ss(3.7,5.2,t); pn=ss(10.0,11.6,t); yaw=-.10-.42*up_+1.02*pn+wob(t,.012,.5)
        for k,m in enumerate(M): m.y=[5.2,7.4,6.2,8.8][k]+d; m.yaw=(-yaw)*.75*(1-mv); m.pose(st+k*1.9,.95*mv,.05*mv-.10*(1-mv),(m.x+wob(t,2.5,.7,20)+math.sin(yaw)*9*(1-mv),m.y+9,.8+wob(t,1.2,.7,21)),0,0,[.10,-.1,.12,-.05][k]*(1-mv))
        b=ss(16.7,17.5,t); cx,cy=.3+wob(t,.10,.5),-.2+.42*min(t,8); look((cx,cy,1.68),(cx+math.sin(yaw)*90,cy+math.cos(yaw)*90,3.5+15*up_-2*pn+wob(t,.5,.5,2)),wob(t,.008,.8,3),32)
        on=ss(4.4,5.4,t); A=[(-103+3.5*math.sin(t*1.3),150,42+2.4*math.sin(t*2.3),.95*on,'red'),(-70+3*math.sin(t*1.7+2),150,50+2.4*math.sin(t*1.9+1),1.*on,'blue')]; S_=(41+1.6*math.sin(t*.9),64,30+.8*math.sin(t*1.4))
        for x,y,z,a,c in A: ex['L'].append((x,y,z,1,a*(.70+.30*math.sin(t*6+x)),c,11))
        ex['L'].append((*S_,1,(.95+.15*math.sin(t*7))*on,'white',14+8*b)); gx,gy=S_[0]-3,58; ex['beam']=(b*(.9+.1*math.sin(t*19)),S_,(gx,gy,H(gx,gy))); GLOW.location=(gx,gy-1,2.0); GLOW.data.energy=5200*b
    elif shot=='holes':
        for k,m in enumerate(M): m.pose(0,0,.12,(DENT[int(t/2.2)%3][0]+wob(t,.4,.6,3),DENT[int(t/2.2)%3][1],0),0,.55 if k==1 else .15,.1*math.sin(t+k))
        look((.35+wob(t,.05,.5)-.3*ss(0,8,t),3.0+.8*ss(0,8,t),2.55-.15*ss(0,8,t)),(.05,9.9,.05+wob(t,.05,.5,2)),0,30+4*ss(0,8,t)); a=DENT[0]; q=ss(0,1,(t%3)/3); k=int(t/3)%3; A_,B_=DENT[k],DENT[(k+1)%3]; aimspot(ko,(.3,3.2,2.7),(A_[0]*(1-q)+B_[0]*q,A_[1]*(1-q)+B_[1]*q,0)); GLOW.data.energy=0
    for m in M:
        r=m.beam(t) if m.torch and m.aim else None
        if r: bm.append(r)
    if shot=='wink': bm.append((to.location.copy(),to.location+to.matrix_basis.to_3x3()@Vector((0,0,-12))))
    bpy.context.view_layer.update(); pr=lambda q:tuple(round(v,4) for v in wc(sc,co,Vector(q)))
    ex['L']=[(*pr(l[:3]),*l[3:]) for l in ex['L']]; ex['B']=[(*pr(a),*pr(b)) for a,b in bm]
    if 'beam' in ex: k,a,b=ex['beam']; ex['beam']=(k,pr(a),pr(b))
    if shot=='holes': ex['D']=[pr((a,b,H(a,b)+.05)) for a,b in DENT]
    ex['hor']=pr(co.location+Vector((*(co.matrix_world.to_3x3()@Vector((0,0,-1))).to_tuple()[:2],0))*3000)[1]; f0=co.matrix_world.to_3x3()@Vector((0,0,-1)); ex['yaw']=round(math.atan2(f0.x,f0.y),5); ex['lens']=round(cam.lens,3)
    return ex
sc.render.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'; cy.samples=SPP; cy.seed=1; cy.use_denoising=False; cy.max_bounces=0; cy.diffuse_bounces=0; cy.glossy_bounces=0; cy.use_adaptive_sampling=False; sc.render.threads_mode='FIXED'; sc.render.threads=int(os.environ.get('TH',2)); sc.render.use_persistent_data=True
try: cy.use_light_tree=False
except Exception: pass
sc.render.resolution_x=RX; sc.render.resolution_y=RY; sc.render.image_settings.media_type='MULTI_LAYER_IMAGE'; sc.render.image_settings.file_format='OPEN_EXR_MULTILAYER'; sc.render.image_settings.color_depth='16'; vl=bpy.context.view_layer; vl.use_pass_z=True; vl.use_pass_normal=True; sc.view_settings.view_transform='Standard'
os.makedirs(OUT+PX+shot,exist_ok=True); J={i:pose(i) for i in range(NF)}; json.dump(dict(n=NF,fps=FPS,info=J),open(OUT+PX+shot+'/info.json','w'))
for i in (FR if FR else range(NF)):
    q_=(dict(run=(0,5.8),drop=(.5,9.3),glow=(4.8,17),wink=(0,7.8),beacon=(0,4.8)) if VT else dict(drop=(0,9.8),descend=(0,5.6),beacon=(0,6.9),run=(0,5),holes=(0,6.9),walk=(0,5.8))).get(shot,(0,99))
    if not FR and not q_[0]<=i/FPS<=q_[1]: continue
    f=OUT+PX+shot+f'/{i:04d}.exr'
    if os.path.exists(f) and os.path.getsize(f)>1000 and not FR: continue
    t0=time.time(); sc.frame_set(i); pose(i); sc.render.filepath=f; bpy.ops.render.render(write_still=True); print(shot,i,round(time.time()-t0,2),flush=True)

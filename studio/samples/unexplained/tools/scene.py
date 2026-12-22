# re-creation shots: a plain grey desert, the egg, the shack. Rendered as light + depth + normal, then drawn as charcoal in ink.py
import bpy,math,sys,random,numpy as np,os,time
from mathutils import Vector,noise
RX,RY=int(os.environ.get('RX',960)),540; SPP=int(os.environ.get('SPP',6)); OUT='/root/vt/doc/re/'
shot=sys.argv[1]; FR=[int(a) for a in sys.argv[2].split(',')] if len(sys.argv)>2 else None; FPS=dict(far=7.5,near=7.5,away=10).get(shot,15)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; C=bpy.context.collection
def ss(a,b,x): u=min(1,max(0,(x-a)/(b-a))); return u*u*(3-2*u)
def nz(x,y,s,sd=0): return noise.noise(Vector((x/s+sd*17.3,y/s-sd*9.1,sd*3.7)))
CH=shot in('chase',); HL=shot in('hill',)
def H(x,y):
    if CH: r=abs(x-2.2); f=ss(5,16,r); return f*(.5+1.1*nz(x,y,26)+.5*nz(x,y,9,1))+.05*nz(x,y,3,2)*ss(4.6,8,r)+(ss(40,330,x)*26*(1+.35*nz(x,y,120,3)) if x>40 else ss(60,500,-x)*18*(1+.4*nz(x,y,140,4)))
    if HL: r=abs(x); f=ss(2.4,9,r); s=.30*max(0,y-6)-.0*y; s=min(s,.30*19+.05*(y-25)) if y>25 else s; return s+f*(.6+1.2*nz(x,y,14)+.4*nz(x,y,5,1))+.10*nz(x,y,2.2,2)+.05*nz(x,y,.8,5)
    g=5.2*ss(3,25,abs(x+2.5*nz(0,y,60,8)))                                  # the gully runs along y
    return g+.9*nz(x,y,34)+.35*nz(x,y,9,1)+.10*nz(x,y,2.6,2)-(.0)+ss(25,220,abs(x))*5*(.6+nz(x,y,90,5))+ss(70,190,y)*2.2+ss(-60,-170,y)*3.4*0+ss(60,200,-y)*4.6
def mat(n,c,rough=1.,emit=None,met=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=met
    if emit: b.inputs['Emission Color'].default_value=(*emit,1); b.inputs['Emission Strength'].default_value=1
    return m
def mesh(n,V,F,m,smooth=True):
    me=bpy.data.meshes.new(n); me.from_pydata(V,[],F); me.materials.append(m); me.update()
    if smooth: me.shade_smooth()
    o=bpy.data.objects.new(n,me); C.objects.link(o); return o
SAND=mat('sand',(.62,.60,.57)); BR=mat('brush',(.07,.07,.065)); RK=mat('rock',(.34,.33,.32)); WH=mat('white',(.92,.92,.92),.25); LEG=mat('leg',(.55,.55,.55),.5); DK=mat('dark',(.02,.02,.02),.25); GL=mat('glass',(.10,.10,.11),.1); RED=mat('red',(.75,.0,.0),1,(.55,0,0)); WD=mat('wood',(.20,.19,.18)); MT=mat('mt',(.30,.30,.32))
# ground: fine near the camera path, coarse far
def grid(xs,ys): 
    V=[(x,y,H(x,y)) for y in ys for x in xs]; n=len(xs); return V,[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(len(ys)-1) for i in range(n-1)]
def axis(c,near,far,d0,g):
    a=[0.]; d=d0
    while a[-1]<far: a.append(a[-1]+d); d=d if a[-1]<near else d*g
    return sorted(set([c-v for v in a]+[c+v for v in a]))
if CH: xs=axis(2.2,22,700,.45,1.12); ys=[-10+i*1.1 for i in range(900)]
elif HL: xs=axis(0,14,160,.22,1.12); ys=[-12+i*.22 for i in range(300)]+[54+i*3 for i in range(60)]
else: xs=axis(4,62,420,.55,1.10); ys=axis(-10,48,420,.55,1.05); 
V,F=grid(xs,ys); mesh('ground',V,F,SAND)
# far mountains
def ridge(dist,h,sd,m,a0=-3.15,a1=3.15):
    V=[];F=[];n=1100
    for i in range(n):
        a=a0+(a1-a0)*i/(n-1); r=h*(.45+.5*abs(nz(a*9,0,1,sd))+.35*nz(a*23,0,1,sd+1)+.12*nz(a*70,0,1,sd+2)); V+=[(math.sin(a)*dist,math.cos(a)*dist,-40),(math.sin(a)*dist*1.04,math.cos(a)*dist*1.04,max(4,r))]
    F=[(2*i,2*i+2,2*i+3,2*i+1) for i in range(n-1)]; return mesh('ridge',V,F,m)
ridge(3800,430,3,MT); ridge(2300,190,6,MT)
# creosote brush
R=random.Random(7); BM=[]
for k in range(5):
    V=[];F=[]
    for s in range(60):
        a=R.random()*6.283; t=R.uniform(.15,1.05); L=R.uniform(.55,1.15); w=.012; p=Vector((0,0,0)); d=Vector((math.cos(a)*math.sin(t),math.sin(a)*math.sin(t),math.cos(t))); q=[p]
        for j in range(3): d=(d+Vector((R.uniform(-.3,.3),R.uniform(-.3,.3),.12))).normalized(); q.append(q[-1]+d*L/3)
        for j in range(3):
            n=len(V); u=Vector((-d.y,d.x,0)).normalized() if abs(d.z)<.99 else Vector((1,0,0)); w0=w*(1-j/3.2); w1=w*(1-(j+1)/3.2); V+=[q[j]-u*w0,q[j]+u*w0,q[j+1]+u*w1,q[j+1]-u*w1]; F.append((n,n+1,n+2,n+3))
            if j>0:
                for _ in range(11): c=q[j]+(q[j+1]-q[j])*R.random()+Vector((R.uniform(-.09,.09),R.uniform(-.09,.09),R.uniform(-.05,.09))); e=R.uniform(.016,.034); n=len(V); V+=[c+Vector((-e,0,0)),c+Vector((0,-e*.5,e)),c+Vector((e,0,0)),c+Vector((0,e*.5,-e))]; F.append((n,n+1,n+2,n+3))
    me=bpy.data.meshes.new(f'b{k}'); me.from_pydata([tuple(v) for v in V],[],F); me.materials.append(BR); BM.append(me)
RM=[]
for k in range(4):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1); o=bpy.context.object; 
    for v in o.data.vertices: v.co*=1+.35*noise.noise(v.co*1.3+Vector((k*7,0,0))); 
    for v in o.data.vertices: v.co.z*=.6
    o.data.materials.append(RK); RM.append(o.data); bpy.data.objects.remove(o)
def put(me,x,y,s,z=None,sink=.0): o=bpy.data.objects.new('i',me); o.location=(x,y,(H(x,y) if z is None else z)-sink); o.rotation_euler=(0,0,R.random()*6.28); o.scale=(s,s,s*R.uniform(.8,1.15)); C.objects.link(o)
if CH:
    for _ in range(4200): 
        x=R.choice((-1,1))*(R.random()**1.7*120)+2.2; y=R.uniform(-5,900)
        if abs(x-2.2)>5.5: put(BM[R.randrange(5)],x,y,R.uniform(.7,1.6))
elif HL:
    for _ in range(1500):
        x=R.choice((-1,1))*R.random()**1.4*60; y=R.uniform(0,150)
        if abs(x)>3.4: put(BM[R.randrange(5)],x,y,R.uniform(.6,1.4))
    for _ in range(1600): x=R.gauss(0,3.2); y=R.uniform(1,48); put(RM[R.randrange(4)],x,y,R.random()**3*.22+.03,sink=.02)
else:
    for _ in range(5200):
        x=R.uniform(-150,150) if R.random()<.6 else R.uniform(-45,70); y=R.uniform(-170,230) if R.random()<.6 else R.uniform(-60,60)
        dx,dy=x-29,y+10; L=(29*29+100)**.5; u=-(dx*29-dy*10)/L; w_=abs(dx*10+dy*29)/L
        if (-9<u<L and w_<3.6+.03*max(u,0)) or math.hypot(x-47,y+26)<7 or (math.hypot(x-47,y+26)<30 and y>-26 and R.random()<.6 and x<54) or (abs(x-4*max(0,-y)/150)<4.2 and -165<y<3) or (abs(x)<11 and R.random()<.55): continue
        if math.hypot(x,y)<4.6 or (abs(y+15)<4 and x>22) or math.hypot(x-30,y+14)<5: continue
        if abs(x-4)<2.6+max(0,-y-20)*.02 and y<-25 and R.random()<.8: continue
        put(BM[R.randrange(5)],x,y,R.uniform(.55,1.5))
    for _ in range(1300): x=R.uniform(-30,45); y=R.uniform(-45,30); put(RM[R.randrange(4)],x,y,R.random()**3*.28+.04,sink=.03)
# the egg: long axis along x-ish so the end faces the first view and the side faces the parked car
egg=None
if not CH and not HL:
    E=bpy.data.objects.new('egg',None); C.objects.link(E)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=1); b=bpy.context.object; b.scale=(1.22,2.15,1.34); bpy.ops.object.shade_smooth(); b.data.materials.append(WH); b.parent=E; egg=E
    for sx,sy in((1,1),(1,-1),(-1,1),(-1,-1)):
        if sx<0 and shot in('near','roar','rise','away','run'): continue      # he drew two legs, so from his side we show two
        a=Vector((sx*.55,sy*1.0,-.85)); c=Vector((sx*1.15,sy*1.75,-2.25)); d=c-a; bpy.ops.mesh.primitive_cylinder_add(radius=.075,depth=d.length,vertices=10,location=(a+c)/2); l=bpy.context.object; l.rotation_euler=d.to_track_quat('Z','Y').to_euler(); l.data.materials.append(LEG); l.parent=E
        bpy.ops.mesh.primitive_cube_add(size=1,location=c); f=bpy.context.object; f.scale=(.22,.34,.07); f.data.materials.append(LEG); f.parent=E
    # red mark (arch, arrow, line) laid on the +x side
    def stroke(P,w=.045):
        V=[];F=[]
        for (y0,z0),(y1,z1) in zip(P,P[1:]):
            d=math.hypot(y1-y0,z1-z0); ny,nz_=-(z1-z0)/d*w,(y1-y0)/d*w
            for y,z in((y0-ny,z0-nz_),(y0+ny,z0+nz_),(y1+ny,z1+nz_),(y1-ny,z1-nz_)): V.append((1.22*math.sqrt(max(0,1-(y/2.15)**2-(z/1.34)**2))+.015,y,z))
            n=len(V); F.append((n-4,n-3,n-2,n-1))
        o=mesh('mark',V,F,RED,False); o.parent=E
    stroke([(.34*math.cos(t),.02+.36*math.sin(t)) for t in np.linspace(.0,math.pi,14)]); stroke([(0,-.12),(0,.22)]); stroke([(-.11,.09),(0,.23),(.11,.09)]); stroke([(-.2,-.26),(.2,-.26)])
    EZ=H(0,0)+2.25; E.location=(0,0,EZ); E.rotation_euler=(0,0,.12)
    # shack
    SX,SY=20,150; z=H(SX,SY); 
    bpy.ops.mesh.primitive_cube_add(size=1,location=(SX,SY,z+1.05)); s=bpy.context.object; s.scale=(3.4,2.6,2.1); s.data.materials.append(WD)
    mesh('roof',[(SX-1.95,SY-1.6,z+2.05),(SX+1.95,SY-1.6,z+2.05),(SX+1.95,SY+1.6,z+2.05),(SX-1.95,SY+1.6,z+2.05),(SX-1.95,SY,z+2.75),(SX+1.95,SY,z+2.75)],[(0,1,5,4),(2,3,4,5),(0,4,3),(1,2,5)],LEG,False)
    bpy.ops.mesh.primitive_cube_add(size=1,location=(SX,SY-1.32,z+.9)); s=bpy.context.object; s.scale=(.9,.06,1.7); s.data.materials.append(DK)
    # two people in coveralls (far away, simple)
    PP=[]
    PW=mat('cover',(.92,.92,.92),1,(.62,.62,.62))
    def person(x,y,h):
        P=bpy.data.objects.new('p',None); C.objects.link(P); P.location=(x,y,H(x,y)); P.scale=(h/1.6,)*3
        def cap(a,b,r,m=PW):
            a,b=Vector(a),Vector(b); bpy.ops.mesh.primitive_uv_sphere_add(segments=14,ring_count=9,radius=1,location=(a+b)/2); o=bpy.context.object; d=b-a; o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); o.scale=(r,r,d.length/2+r*.7); o.data.materials.append(m); bpy.ops.object.shade_smooth(); o.parent=P; return o
        cap((0,0,.80),(0,0,1.25),.20); cap((-.09,0,.05),(-.09,0,.75),.095); cap((.09,0,.05),(.09,0,.75),.095); cap((-.26,0,.72),(-.21,0,1.24),.065); cap((.26,0,.72),(.21,0,1.24),.065); cap((0,0,1.46),(0,0,1.54),.105,LEG); PP.append(P); return P
    person(-2.9,-1.2,1.35); person(3.0,-1.9,1.42)
# cars
def car(x,y,m,face=0):
    z=H(x,y); K=bpy.data.objects.new('car',None); C.objects.link(K); K.location=(x,y,z); K.rotation_euler=(0,0,face)
    def bx(c,s,mm,bev=.12):
        bpy.ops.mesh.primitive_cube_add(size=1,location=c); o=bpy.context.object; o.scale=s; bpy.ops.object.transform_apply(scale=True,location=False); q=o.modifiers.new('b','BEVEL'); q.width=bev; q.segments=3; o.data.materials.append(mm); o.parent=K; return o
    bx((0,0,.62),(1.95,5.2,.55),m,.16); bx((0,-.15,1.12),(1.55,2.3,.55),m,.22); bx((0,-1.32,1.10),(1.30,.10,.36),GL,.02); bx((0,1.02,1.10),(1.30,.10,.36),GL,.02)
    for s in(-1,1): bx((s*.79,-.15,1.12),(.04,1.7,.32),GL,.01); bx((s*.72,-2.6,.66),(.34,.08,.14),mat('tl',(.5,.5,.5)),.03)
    bx((0,-2.62,.42),(1.9,.12,.14),LEG,.04)
    for sx in(-1,1):
        for sy in(-1.6,1.6): bpy.ops.mesh.primitive_cylinder_add(radius=.34,depth=.22,location=(sx*.86,sy,.34),rotation=(0,math.pi/2,0)); w=bpy.context.object; w.data.materials.append(DK); w.parent=K
    return K
# light: low sun in the west-southwest, bright sky
su=bpy.data.lights.new('sun','SUN'); su.energy=4.2; su.angle=.02; so=bpy.data.objects.new('sun',su); so.rotation_euler=(math.radians(68),0,math.radians(118 if not CH else 60)); C.objects.link(so)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.78,.82,1); w.node_tree.nodes['Background'].inputs[1].default_value=.55
fl=bpy.data.lights.new('fl','POINT'); fl.energy=0; fl.shadow_soft_size=.6; flo=bpy.data.objects.new('fl',fl); C.objects.link(flo)
cam=bpy.data.cameras.new('c'); cam.clip_end=9000; cam.clip_start=.05; co=bpy.data.objects.new('c',cam); C.objects.link(co); sc.camera=co; cam.sensor_width=36
def look(p,t,roll=0,lens=35):
    p=Vector(p); d=Vector(t)-p; q=d.to_track_quat('-Z','Y'); co.location=p; e=q.to_euler(); co.rotation_euler=e; co.rotation_mode='XYZ'
    if roll: co.rotation_euler=(q.to_matrix()@__import__('mathutils').Matrix.Rotation(roll,3,'Z')).to_euler()
    cam.lens=lens
wob=lambda t,a,f=1.,s=0: a*(noise.noise(Vector((t*f+s*13.7,s*5.1,0)))+.5*noise.noise(Vector((t*f*2.3+s*3.1,9,s)))) 
DUR=dict(rise=8.6,chase=10.9,hill=8.4,far=12.5,near=6.8,roar=7.0,run=4.8,away=15.0)[shot]; NF=int(DUR*FPS)
CAR=car(1.2,60,DK) if CH else None
if CH:
    BED=mat('bed',(.40,.385,.37)); RUT=mat('rut',(.27,.26,.25))
    def strip(x0,x1,m,dz,j):
        ysr=[-10+i*1.1 for i in range(860)]; V=[];
        for y in ysr: a=x0+.18*nz(j,y,2.5,j); b=x1+.18*nz(j+5,y,2.5,j+1); V+=[(a,y,H(a,y)+dz),((a+b)/2,y,H((a+b)/2,y)+dz),(b,y,H(b,y)+dz)]
        mesh('strip',V,[(3*i+q,3*i+1+q,3*i+4+q,3*i+3+q) for i in range(len(ysr)-1) for q in(0,1)],m)
    strip(-2.2,6.4,BED,.02,1); strip(.15,.85,RUT,.035,2); strip(1.9,2.6,RUT,.035,3); strip(3.4,3.9,RUT,.035,4)
    for i in range(22):
        y=14+i*42; z=H(-8.5,y); bpy.ops.mesh.primitive_cylinder_add(radius=.13,depth=8.5,vertices=8,location=(-8.5,y,z+4.2)); bpy.context.object.data.materials.append(WD); bpy.ops.mesh.primitive_cube_add(size=1,location=(-8.5,y,z+7.8)); q=bpy.context.object; q.scale=(2.4,.1,.12); q.data.materials.append(WD)
        for sx in(-1.05,1.05):
            V=[(-8.5+sx,y+42*k/8,H(-8.5,y+42*(k>4))+7.9-1.1*4*(k/8)*(1-k/8)) for k in range(9)]; mesh('wire',[p for v in V for p in(v,(v[0],v[1],v[2]+.035))],[(2*k,2*k+2,2*k+3,2*k+1) for k in range(8)],DK,False)
if not CH and not HL and shot in('run','rise'): PC=car(33,-17,WH,math.radians(35))
EY=lambda x,y,h=1.65:(x,y,H(x,y)+h)
def pose(i):
    """set the scene for frame i; returns extra info for the 2D pass"""
    t=i/FPS; ex={}
    if shot=='chase':
        y0=26*t; b=.05*math.sin(t*17)+wob(t,.05,6); p=(1.6+wob(t,.12,.6),y0,1.32+H(1.6,y0)*0+b); look(p,(1.9+wob(t,.6,.5,2),y0+60,1.6+b*3+wob(t,.5,1.4,3)),wob(t,.02,2,5),30); d=27+2.2*t; cy=y0+d; CAR.location=(1.4+1.0*math.sin(t*.7),cy,H(1.4,cy)+.03*abs(math.sin(t*23))); CAR.rotation_euler=(0,0,-.03*math.cos(t*.7)); ex['car']=(CAR.location.x,cy-2.5,.3); ex['flame']=(310,y0*.0+880,150-7*max(0,t-6)); ex['on']=t
    elif shot=='hill':
        g=lambda t:(1.5+6.5*ss(0,2.0,t)-4.5*ss(2.1,3.2,t)+9*ss(3.4,5.0,t)*.62-3.5*ss(5.0,5.8,t)+30*ss(5.9,8.2,t)); y=g(t); v=(g(t+.05)-g(t-.05))/.1; z=H(0,y); s=(H(0,y+1.5)-H(0,y-1.5))/3; b=wob(t,.10,9)*min(1,abs(v)/4+.35); p=(wob(t,.25,1.2),y,z+1.35+b); look(p,(wob(t,.9,2,2),y+10,z+1.35+s*10*.92+wob(t,.5,5,3)+.35),wob(t,.05,3,5),28); ex['v']=v
    elif shot=='far':
        p=Vector((4,-150,H(4,-150)+2.0)); k=ss(0,13,t); look(p+Vector((0,6*k,0)),(0+wob(t,.35,.8),0,EZ-.4+wob(t,.25,.9,2)),wob(t,.006,.7,4),150+120*k)
        a=PP[1]; tt=t-7.4; a.rotation_euler=(0,0,math.pi*(1-ss(0,.35,tt))); a.location.z=H(3.0,-1.9)+.35*max(0,math.sin(max(0,min(1,(tt-2.45)/.42))*math.pi)); a.location.x=3.0-.5*ss(2.5,2.9,tt)
        PP[0].rotation_euler=(0,0,.4+.25*math.sin(t*1.1)); 
    elif shot in('near','roar'):
        p=EY(26.5,-9); k=t/DUR; 
        if shot=='near': look((p[0]-2.4*k,p[1]+.8*k,p[2]+wob(t,.05,1.5)),(0+wob(t,.12,1),0,EZ-.1+wob(t,.12,1,2)),wob(t,.01,1,3),46+16*k)
        else:
            z=ss(1.6,5.6,t)**1.4*3.6; s=.22*ss(0,.5,t); look((p[0]-2+3.5*ss(2.5,5.6,t),p[1]+.7,p[2]+wob(t,s*.5,11)),(0+wob(t,s*2.6,12,1),0,EZ-.2+z*.7+wob(t,s*2.2,13,2)),wob(t,.05*s*4,8,3),58-10*ss(0,4,t)); E.location.z=EZ+z; E.rotation_euler=(wob(t,.05,3,5),wob(t,.04,3,6),.12); f=ss(0,.35,t)*(.85+.3*math.sin(t*41)*math.sin(t*23)); fl.energy=2600*f; flo.location=(0,0,max(H(0,0)+.7,EZ+z-2.3)); ex['jet']=f
    elif shot=='run':
        k=t/DUR; a=(27+4*0,-12); x=27+24*ss(0,4.6,t)*1.0; y=-12-13*ss(0,4.6,t); st=t*3.1; look((x,y,H(x,y)+1.55+.10*abs(math.sin(st*math.pi))),(x+8,y-5+1.6*math.sin(st*math.pi),H(x+8,y-5)-1.0+.5*math.sin(st*2*math.pi)),.06*math.sin(st*math.pi),22); f=(.85+.3*math.sin(t*41)*math.sin(t*23)); z=3.6+3*k; E.location.z=EZ+z; fl.energy=16000*f; flo.location=(0,0,EZ+z-2)
    elif shot=='rise':      # cold open: from the ground by the car, the egg climbs past
        z=1.7+6.4*ss(-1.0,6.2,t)**1.1; s=.16*(1-ss(3.5,5.4,t)*.5); p=(33.5,-11.5,H(33.5,-11.5)+2.1); look((p[0],p[1],p[2]+wob(t,s*.6,10)),(0+wob(t,s*3,11,1),1.5,EZ+z*.80-.4+wob(t,s*2.6,12,2)),wob(t,.05,6,3),34); E.location.z=EZ+z; E.rotation_euler=(wob(t,.07,2,5),wob(t,.06,2,6),.12); f=.85+.3*math.sin(t*41)*math.sin(t*23); fl.energy=4500*f; flo.location=(0,0,max(H(0,0)+1,EZ+z-2.2)); ex['jet']=f
    elif shot=='away':
        u=max(0,t-1.2); d=7*u+4.6*u**2.05; k=min(1,d/150); ex_=(SX-2)*k if d<300 else (SX-2)+ (d-150)*.05; ex_=(SX-1)*min(1.6,k) ; z0=EZ+6.4; zt=H(SX,SY)+2.75+1.0+2.25; z=z0+(zt-z0)*ss(0,1,k) if d<=150 else zt+(d-150)*.05*0+ss(150,2600,d)*330; E.location=(ex_ if d<150 else (SX-1)+(d-150)*.03,d,z); E.rotation_euler=(-.10*ss(0,2,u),0,.12)
        p=EY(47,-26,1.1); tg=E.location.copy(); tg.z-=.2*0; far=Vector((SX,SY,z)); m=tg.lerp(Vector((SX+4,SY,H(SX,SY)+4)),.25*ss(1,4,t)); look((p[0],p[1],p[2]+.5*ss(0,1.2,t)+wob(t,.04,1.2)),(m.x+wob(t,.3,1),m.y,m.z+wob(t,.3,1,2)),wob(t,.015,1,3),40+95*ss(1.5,7,t))
    if shot!='far' and not CH and not HL:
        for q in PP: q.location.z=-50
    from bpy_extras.object_utils import world_to_camera_view as wc
    bpy.context.view_layer.update()
    pr=lambda q:tuple(round(v,4) for v in wc(sc,co,Vector(q)))
    if egg: ex['egg']=pr(E.location); ex['bot']=pr(E.matrix_world@Vector((0,0,-1.15))); ex['gnd']=pr((0,0,H(0,0))); ex['side']=pr(E.location+co.matrix_world.to_3x3()@Vector((2.15,0,0)))
    for k in('car','flame'): 
        if k in ex: ex[k]=pr(ex[k])
    ex['hor']=pr(co.location+Vector((co.matrix_world.to_3x3()@Vector((0,0,-1))*1).to_tuple()[:2]+(0,))*3000)[1]
    return ex
# render setup
sc.render.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'; cy.samples=SPP; cy.seed=1; cy.use_denoising=False; cy.max_bounces=1; cy.diffuse_bounces=1; cy.glossy_bounces=1; cy.use_adaptive_sampling=False; cy.sample_clamp_indirect=1; sc.render.threads_mode='FIXED'; sc.render.threads=int(os.environ.get('TH',2)); sc.render.use_persistent_data=True
sc.render.resolution_x=RX; sc.render.resolution_y=RY; sc.render.image_settings.media_type='MULTI_LAYER_IMAGE'; sc.render.image_settings.file_format='OPEN_EXR_MULTILAYER'; sc.render.image_settings.color_depth='16'; vl=bpy.context.view_layer; vl.use_pass_z=True; vl.use_pass_normal=True; sc.view_settings.view_transform='Raw' if 0 else 'Standard'
import json
os.makedirs(OUT+shot,exist_ok=True); J={}
for i in range(NF): J[i]=pose(i)
json.dump(dict(n=NF,fps=FPS,info=J),open(OUT+shot+'/info.json','w'))
for i in (FR if FR else range(NF)):
    f=OUT+shot+f'/{i:04d}.exr'
    if os.path.exists(f) and os.path.getsize(f)>1000 and not FR: continue
    t0=time.time(); pose(i); sc.frame_set(i); pose(i); sc.render.filepath=f; bpy.ops.render.render(write_still=True); print(shot,i,round(time.time()-t0,2),flush=True)

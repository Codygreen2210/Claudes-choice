# The knight, built in code so he can move: python3 knight3d.py SHOT F0 F1 STEP SIZE SPP   shots: run, leap, strike, flung
import bpy,sys,math,random,os
from mathutils import Vector as V,Matrix
shot,f0,f1,step,SZ,sp=sys.argv[1],*map(int,sys.argv[2:7]); O=os.path.expanduser('~/vt/manga/r3/')
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; C=bpy.context.collection
def mat(n,col,ro,me):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=ro; b.inputs['Metallic'].default_value=me; return m
ST=mat('steel',(.42,.42,.42),.3,.8); DK=mat('dark',(.02,.02,.02),.9,0); CL=mat('cloth',(.06,.06,.06),.9,0); RD=mat('red',(1,0,0),1,0); BL=mat('blade',(.8,.8,.8),.2,.9)
OB=[]
def mesh(v,f,m,sm=True):
    d=bpy.data.meshes.new('m'); d.from_pydata(v,[],f); d.materials.append(m); o=bpy.data.objects.new('m',d); C.objects.link(o); OB.append(o)
    if sm: d.polygons.foreach_set('use_smooth',[True]*len(d.polygons))
    return o
def frame(d,up=V((0,1,0))):
    z=d.normalized(); x=up.cross(z); x=x.normalized() if x.length>1e-3 else V((1,0,0)); return Matrix((x,z.cross(x),z)).transposed()
def lathe(p0,p1,prof,m,sx=1,sy=1,n=28,up=V((0,1,0))):   # prof: (t along p0->p1, radius)
    R=frame(p1-p0,up); v=[];f=[];k=len(prof)
    for t,r in prof:
        c=p0.lerp(p1,t)
        for j in range(n): a=j/n*2*math.pi; v.append(c+R@V((math.cos(a)*r*sx,math.sin(a)*r*sy,0)))
    for i in range(k-1):
        for j in range(n): f.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
    f.append(tuple(range(n))[::-1]); f.append(tuple(range((k-1)*n,k*n))); return mesh(v,f,m)
def ball(c,r,m,R=None,s=(1,1,1),cut=None,n=26):
    v=[];f=[];R=R or Matrix.Identity(3); top=cut if cut else math.pi
    for i in range(n+1):
        e=i/n*top
        for j in range(n): a=j/n*2*math.pi; v.append(c+R@V((math.sin(e)*math.cos(a)*r*s[0],math.sin(e)*math.sin(a)*r*s[1],math.cos(e)*r*s[2])))
    for i in range(n):
        for j in range(n): f.append((i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n))
    return mesh(v,f,m)
def helm(c,R,s):      # R columns: right, back, up (face looks along -col1)
    def prof(t): return -1.15+2.35*t,((.80+.10*math.sin(min(1,t/.35)*1.57)) if t<.62 else .90*math.sqrt(max(0,1-((t-.62)/.38)**2.25)))+(.07*max(0,1-t/.05))
    def pt(a,t,off=0):
        z,r=prof(t); fr=max(0,math.cos(a)); rr=r*(1+.20*fr**6*(1 if t<.62 else max(0,1-(t-.62)/.38)))+.03*math.exp(-(a/.05)**2)*(r>.05)+off; return c+R@(V((math.sin(a)*rr*.88,-math.cos(a)*rr,z))*s)
    N,K=64,44; v=[];f=[]
    for i in range(K+1):
        for j in range(N): a=j/N*2*math.pi; v.append(pt(a-2*math.pi if a>math.pi else a,i/K))
    for i in range(K):
        for j in range(N): f.append((i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j))
    mesh(v,f,ST)
    for a0,a1,t0,t1,off,m in((-1,1,.545,.582,.015,DK),(-1.12,1.12,.588,.63,.055,ST),(-1.12,1.12,.50,.54,.055,ST)):
        v=[];f=[];n=26
        for i in range(n+1):
            a=a0+(a1-a0)*i/n
            for t in(t0,t1): v+=[pt(a,t,off),pt(a,t,-.05)]
        for i in range(n): b=i*4; f+=[(b,b+4,b+6,b+2),(b,b+1,b+5,b+4),(b+2,b+6,b+7,b+3)]
        mesh(v,f,m,False)
def ribbon(pts,w0,w1,wave,m):   # scarf: list of centre points with widths, folded
    v=[];f=[];n=len(pts);k=9
    for i,p in enumerate(pts):
        d=(pts[min(n-1,i+1)]-pts[max(0,i-1)]).normalized(); s=d.cross(V((0,1,0))); s=(V((0,0,1)) if s.length<.1 else s.normalized()); w=w0+(w1-w0)*i/(n-1)
        if i==n-1: w*=.82
        for j in range(k):
            u=j/(k-1)-.5; q=p+s*u*w+V((0,1,0))*(.045*math.sin(u*9+i*.35+wave)*min(1,i/5)); 
            if i>=n-2: q+=d*(.05*((j%2)*2-1))
            v.append(q)
    for i in range(n-1):
        for j in range(k-1): f.append((i*k+j,(i+1)*k+j,(i+1)*k+j+1,i*k+j+1))
    o=mesh(v,f,m); mo=o.modifiers.new('s','SOLIDIFY'); mo.thickness=.012
def D(th,ab=0): th=math.radians(th); ab=math.radians(ab); return V((math.sin(th)*math.cos(ab),math.sin(ab),-math.cos(th)*math.cos(ab)))
def body(P,wave=0):
    """P: pelvis, lean(deg fwd), legs[(hip,flex,ab)R,L], arms[(sh,flex,ab)], head pitch, wind V, sword mode"""
    for o in OB: 
        d=o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(d)
    OB.clear(); pel=V(P['pel']); up=D(180-P['lean'])  # torso axis
    up=V((math.sin(math.radians(P['lean'])),0,math.cos(math.radians(P['lean'])))); fw=V((up.z,0,-up.x)); Y=V((0,1,0)); TR=Matrix((Y*-1,fw*-1,up)).transposed()   # right,back,up
    ch=pel+up*.30; nk=pel+up*.56
    lathe(pel-up*.04,nk,[(0,.135),(.12,.13),(.25,.135),(.45,.165),(.65,.19),(.85,.175),(.95,.12),(1,.07)],ST,sx=.95,sy=1.18,up=Y)
    for t,r in((.10,.142),(.20,.146)): lathe(pel+up*(t*.5-.02),pel+up*(t*.5+.03),[(0,r),(1,r)],CL,sx=.97,sy=1.18,up=Y)
    knees=[]
    for i,(h,fl,ab) in enumerate(P['legs']):
        y=(-1 if i==0 else 1); hp=pel+Y*(.095*y); d=D(h,ab*y); kn=hp+d*.42; sd=D(h-fl,ab*y*.5); an=kn+sd*.42; knees.append(kn)
        lathe(hp,kn,[(0,.085),(.3,.095),(.8,.07),(1,.06)],ST); lathe(kn+sd*.03,an,[(0,.055),(.2,.075),(.45,.078),(.85,.05),(.95,.06),(1,.06)],ST)
        ball(kn+D(h-fl/2+90,0)*.02,.078,ST,s=(1,.9,1)); ft=P.get('toe',[70,70])[i]; td=D(h-fl+ft,ab*y*.3)
        lathe(an-sd*.0-td*.06,an+td*.21,[(0,.045),(.15,.062),(.55,.055),(.9,.035),(1,.012)],ST,sx=.85)
    # tattered coat skirt around both legs
    kx=[k.x for k in knees]+[pel.x]; n=44;K=9;v=[];f=[]; wz=min(k.z for k in knees)-.10
    for i in range(K+1):
        t=i/K
        for j in range(n):
            a=j/n*2*math.pi; ca,sa=math.cos(a),math.sin(a); hw=.14+t*(max(kx)-min(kx))/2+t*.10; cx=pel.x*(1-t)+t*(max(kx)+min(kx))/2; z=pel.z+.02-(pel.z-wz)*t
            rag=(.07*math.sin(a*7+1)+.05*math.sin(a*13))*(t**3); bk=(1-ca)/2; q=V((cx+ca*hw,pel.y+sa*(.155+.10*t),z+rag)); q+=V(P['wind'])*(t**1.6)*(.25+.75*bk)*.34; q+=V((0,1,0))*(.02*math.sin(a*6+wave)*t); v.append(q)
    for i in range(K):
        for j in range(n):
            if i>2 and (j in(0,)) : continue
            f.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
    o=mesh(v,f,CL); o.modifiers.new('s','SOLIDIFY').thickness=.012
    hands=[]
    for i,(s,fl,ab) in enumerate(P['arms']):
        y=(-1 if i==0 else 1); sh=pel+up*.47+Y*(.225*y); d=D(s,ab*y); el=sh+d*.27; fd=D(s+fl,P.get('fab',[0,0])[i]*y); ha=el+fd*.25; hands.append((ha,fd))
        lathe(sh,el,[(0,.055),(.5,.058),(1,.045)],ST); lathe(el,ha,[(0,.045),(.3,.06),(.75,.045),(.8,.066),(1,.055)],ST); ball(el,.062,ST)
        ball(ha+fd*.045,.05,ST,s=(1,.8,1.1)); out=(Y*y*.9+up*.55).normalized(); R=frame(out)
        for k,(o1,r) in enumerate(((.0,.125),(-.035,.118),(-.07,.11))): ball(sh+Y*y*.02+D(s,ab*y)*(-o1)*1.1,r,ST,R,cut=1.35)
    hR=TR@Matrix.Rotation(math.radians(P.get('nod',0)),3,'X'); hc=nk+up*.17+fw*.02; helm(hc,hR,.128)
    # scarf wrap + tail
    for k in range(3):
        v=[];f=[];n=40;m=10;Rr=.105+.018*k; zc=.02-.028*k
        for i in range(n):
            a=i/n*2*math.pi; rr=.036+.008*math.sin(4*a+k*2)
            for j in range(m): b=j/m*2*math.pi; q=V((math.sin(a)*(Rr+rr*math.cos(b))*1.12,-math.cos(a)*(Rr+rr*math.cos(b)),zc+rr*math.sin(b)+.02*math.sin(a+k))); v.append(nk+TR@q)
        for i in range(n):
            for j in range(m): f.append((i*m+j,((i+1)%n)*m+j,((i+1)%n)*m+(j+1)%m,i*m+(j+1)%m))
        mesh(v,f,RD)
    w=V(P['wind']).normalized()
    for q,(L,ph,o0) in enumerate(((1.25,0,.02),(.85,1.7,-.05))):
        pts=[]; st=nk-fw*.11+Y*o0; perp=V((w.z*-1,0,w.x)); 
        for i in range(26): t=i/25; pts.append(st+w*L*t+perp*(.13*t**.8*math.sin(t*7.2-wave-ph))+Y*(.06*t*math.sin(t*5-wave+ph)+.12*o0*8*t))
        ribbon(pts,.16,.27 if q==0 else .20,-wave,RD)
    # sword
    m=P.get('sword','back')
    if m=='back': a=nk-fw*.17+Y*-.17+up*.10; d=(-up*.95+Y*.36).normalized(); Ls=.95
    elif m=='broken': a=(hands[0][0]+hands[1][0])/2+hands[0][1]*.05; d=V(P['sd']).normalized(); Ls=.55
    elif m=='full': a=(hands[0][0]+hands[1][0])/2+hands[0][1]*.05; d=V(P['sd']).normalized(); Ls=.92
    if m:
        fr=frame(d,fw); lathe(a-d*.20,a,[(0,.02),(.1,.03),(.18,.016),(1,.018)],CL); lathe(a-(fr@V((1,0,0)))*.13,a+(fr@V((1,0,0)))*.13,[(0,.02),(.1,.016),(.5,.02),(.9,.016),(1,.02)],ST)
        x,yv=fr@V((1,0,0)),fr@V((0,1,0)); w0=.034; tip=[(-w0,Ls*.8),(w0,Ls)] if m=='broken' else [(-w0*.6,Ls),(w0*.6,Ls)]
        v=[];
        for zoff in(0,1):
            for sx in(-1,1): v.append(a+x*sx*w0+d*(0 if zoff==0 else tip[0 if sx<0 else 1][1]))
        v+= [a+yv*.010,a+yv*.010+d*Ls*.88,a-yv*.010,a-yv*.010+d*Ls*.88]
        if m!='broken': v.append(a+d*(Ls+.1)); mesh(v,[(0,4,5,2),(4,1,3,5),(1,6,7,3),(6,0,2,7),(2,5,8),(5,3,8),(3,7,8),(7,2,8)],BL,False)
        else: mesh(v,[(0,4,5,2),(4,1,3,5),(1,6,7,3),(6,0,2,7),(2,5,3,7)],BL,False)
def area(loc,to,size,e):
    l=bpy.data.lights.new('a','AREA'); l.size=size; l.energy=e; o=bpy.data.objects.new('a',l); o.location=loc; o.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler(); C.objects.link(o)
def cam(loc,to,lens,roll=0):
    c=bpy.data.cameras.new('c'); c.lens=lens; o=bpy.data.objects.new('c',c); C.objects.link(o); S.camera=o; q=(V(to)-V(loc)).to_track_quat('-Z','Y'); o.location=loc; o.rotation_euler=(q.to_matrix()@Matrix.Rotation(math.radians(roll),3,'Z')).to_euler()
S.world=bpy.data.worlds.new('w'); S.world.use_nodes=True; b=S.world.node_tree.nodes['Background']; b.inputs[0].default_value=(1,1,1,1); b.inputs[1].default_value=.10
PI2=2*math.pi
if shot=='run':
    area((-2.5,2.6,3.2),(0,0,1),.8,420); area((2.6,-2.6,2.2),(0,0,1.2),.5,170); cam((2.6,-5.6,.75),(-.30,0,1.0),92)
    def pose(f):
        p=f/20; L=[]
        for q in(p,p+.5): h=42*math.sin(PI2*q)+8; fl=18+88*max(0,math.cos(PI2*q+.25))**1.4; L.append((h,fl,2))
        A=[(-38*math.sin(PI2*q)-6,82,14) for q in(p,p+.5)]
        return dict(pel=(0,0,.93+.045*math.cos(2*PI2*p+.6)),lean=20,legs=L,arms=A,nod=-14,wind=(-1,0,.10+.10*math.sin(PI2*p)),fab=[-10,-10]),PI2*p*1.0
elif shot=='leap':
    area((-2.5,2.6,3.2),(0,0,1),.8,420); area((2.6,-2.6,2.2),(0,0,1.2),.5,170); cam((3.2,-4.9,-.2),(-.18,0,1.08),88,-6)
    def pose(f): u=f/20; return dict(pel=(0,0,1.0),lean=26,legs=[(78,62,6),(-42-6*u,30,4)],arms=[(118,18,18),(-62,30,30)],nod=-18,wind=(-1,0,-.28+.06*math.sin(u*6.28)),toe=[70,40]),PI2*u*1.4
elif shot=='strike':
    area((-2.2,2.4,3.4),(0,0,1),.8,480); area((2.8,-2.2,1.0),(0,0,1.2),.5,160); cam((2.9,-5.0,-.4),(-.16,0,1.28),84,-10)
    def pose(f): u=min(1,f/20); return dict(pel=(0,0,1.0),lean=-6,legs=[(70,100,10),(-22,64,8)],arms=[(176,22,16),(176,22,16)],nod=4,wind=(-.8,0,.5),sword='broken',sd=(-.78,0,.62),toe=[50,40],fab=[-34,-34]),f/20*PI2*1.2
elif shot=='swing':
    area((-2.2,2.4,3.4),(0,0,1),.8,480); area((2.8,-2.2,1.0),(0,0,1.2),.5,160); cam((2.4,-5.4,.6),(.05,0,1.18),66,0)
    def pose(f): u=min(1,f/18); e=u*u*(3-2*u); g=e; return dict(pel=(0,0,.95),lean=-10+42*g,legs=[(40+18*g,34+10*g,10),(-34-8*g,28,10)],arms=[(190-120*g,24-10*g,10),(190-120*g,24-10*g,10)],nod=4-10*g,wind=(-1,0,.30),sword='full',sd=(math.sin(math.radians(-40+155*g)),0,math.cos(math.radians(-40+155*g))),toe=[78,40],fab=[-30,-30]),f/20*PI2*1.2
elif shot=='bsword':
    area((-1.2,1.6,1.3),(0,0,0),.3,120); area((1.4,-1.0,.7),(0,0,0),.3,26); cam((.22,-.95,.80),(-.02,.02,.03),66,-14)
    def body(P,w):
        a=V((-.22,0,.05)); d=V((1,.18,-.02)).normalized(); fr=frame(d,V((0,0,1))); X,Yv=fr@V((1,0,0)),fr@V((0,1,0)); w0=.036; L=.42
        lathe(a-d*.21,a,[(0,.026),(.08,.034),(.16,.018),(.4,.021),(.7,.019),(1,.02)],CL); lathe(a-X*.15,a+X*.15,[(0,.024),(.1,.018),(.5,.024),(.9,.018),(1,.024)],ST)
        e=[(-1,.70),(-.35,.92),(.2,.80),(1,1.0)]; v=[a-X*w0,a+X*w0,a+Yv*.011]; t=[a+X*k*w0+d*L*q for k,q in e]; m=[a+Yv*.011+d*L*.80]; v+=t+m; mesh(v,[(0,2,7,4,3),(2,1,6,5,7),(0,3,4,5,6,1)],BL,False)
        mesh([V((-3,-3,0)),V((3,-3,0)),V((3,3,0)),V((-3,3,0))],[(0,1,2,3)],DK); random.seed(5)
        for i in range(26):
            x,y=random.uniform(-.7,.8),random.uniform(-.4,.7)
            if abs(y-.1)<.13 and x<.35: continue
            r=random.uniform(.01,.04); ball(V((x,y,r*.4)),r,ST,s=(1,random.uniform(.6,1),.7),n=7)
    def pose(f): return {},0
elif shot=='flung':
    area((-2.5,2.6,3.2),(0,0,1),.8,420); area((2.6,-2.6,2.2),(0,0,1.2),.5,170); cam((1.4,-5.8,1.2),(.12,0,1.0),84)
    def pose(f): u=f/20; return dict(pel=(0,0,1.0),lean=-52,legs=[(74+4*u,34,14),(44,58,10)],arms=[(84,22,34),(128,20,30)],nod=26,wind=(1,0,.35),sword=None,toe=[60,60]),PI2*u*1.4
S.render.engine='CYCLES'; S.cycles.samples=sp; S.cycles.use_denoising=True; S.cycles.max_bounces=2; S.render.resolution_x=S.render.resolution_y=SZ; S.render.film_transparent=True; S.view_settings.view_transform='Standard'; S.render.image_settings.color_mode='RGBA'
for f in range(f0,f1,step):
    P,w=pose(f); body(P,w); S.render.filepath=f'{O}{shot}_{f:03d}.png'; bpy.ops.render.render(write_still=True); print('frame',f,flush=True)

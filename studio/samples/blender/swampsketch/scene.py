# swamp re-creations for the Honey Island case: light + depth + normal from Cycles, painted afterwards in paint.py
import os,sys; ROOT=os.environ.get('SWROOT','/root/vt/doc4'); TD=os.path.dirname(os.path.abspath(__file__))
import bpy,math,sys,random,numpy as np,os,time,json,cv2
from mathutils import Vector,noise,Matrix,Euler
sys.path.insert(0,TD); from foot import foot_h,foot_mesh
VT=bool(os.environ.get('VERT')); RX,RY=(540,960) if VT else (960,540); RS=float(os.environ.get('RS',1)); RX,RY=int(RX*RS),int(RY*RS); SPP=int(os.environ.get('SPP',10)); OUT=ROOT+'/art/'; PX='v_' if VT else ''
shot=sys.argv[1]; FARM=os.environ.get('FARMOUT'); FR=[int(a) for a in sys.argv[2].split(',')] if len(sys.argv)>2 and sys.argv[2]!='-' else None
FPS=12; DUR=dict(walk=9,rise=16,stare=6,flee=6,boat=9,boar=9,pour=10,blind=8,camp=16,film=10,shoe=9,stomp=8,lone=10)[shot]; NF=int(DUR*FPS)
NIGHT=shot in('blind','camp','lone'); MACRO=shot in('pour','stomp'); TABLE=shot=='shoe'
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; C=bpy.context.collection
clampf=lambda x:min(1,max(0,x)); ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(clampf((x-a)/(b-a))); lerp=lambda a,b,u:a+(b-a)*u
nz=lambda x,y,s,sd=0:noise.noise(Vector((x/s+sd*17.3,y/s-sd*9.1,sd*3.7)))
wob=lambda t,a,f=1.,s=0:a*(noise.noise(Vector((t*f+s*13.7,s*5.1,0)))+.5*noise.noise(Vector((t*f*2.3+s*3.1,9,s))))
R=random.Random(7); NP=np.random.default_rng(7)
# ---- the lay of the land: water is z=0
FOOT=[]            # prints pressed into the mud: x,y,heading,scale,mirror,depth
def land(x,y):
    n=.9*nz(x,y,9,1)+.4*nz(x,y,3.2,2)
    if shot in('walk','stare'): return 1.25-abs(x-.7*math.sin(y/7))*.42+n*.8
    if shot in('rise','flee'): return .55+n*.45-ss(7.3,8.6,y+.22*x+.9*n)*1.4+ss(15,22,y)*1.5-ss(5,10,abs(x))*.4
    if shot=='boat': return -.55+n*.25+ss(6,11,abs(x+1.2*math.sin(y/11)))*(.9+n)
    if shot=='boar': return .30+n*.12-ss(6.3,8.6,y+.5*n)*1.1+ss(20,26,y)*1.4
    if shot=='film': return .35+n*.9
    if shot=='blind': return .55+n*.5-ss(9,14,y+x*.3)*1.4+ss(24,32,y)*1.4
    if shot=='camp': return .75+n*.35-ss(9.5,12,y+1.5*n)*1.6+ss(17,23,y)*1.7
    if shot=='lone': return -.6+n*.25+ss(7,13,abs(x))*(.7+n)+ss(24,34,y)*1.1
    return .3
def H(x,y):
    if MACRO or TABLE: h=.012*nz(x,y,.33,3)+.006*nz(x,y,.09,4)+.0025*nz(x,y,.03,5)
    else:
        l=land(x,y); h=(.32*math.tanh(l*1.3) if l>0 else .5*math.tanh(l))+.045*nz(x,y,1.1,3)+.02*nz(x,y,.4,4)
    for fx,fy,a,s,mi,dp in FOOT:
        dx,dy=x-fx,y-fy
        if dx*dx+dy*dy<(.34*s)**2: c,sn=math.cos(-a),math.sin(-a); u,v=(dx*c-dy*sn)/s,(dx*sn+dy*c)/s; h+=dp*s*foot_h(-u if mi else u,v)
    return h
def mat(n,c,emit=None,rough=1.,spec=.2):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=spec
    if emit: b.inputs['Emission Color'].default_value=(*emit,1); b.inputs['Emission Strength'].default_value=1
    return m
def vary(m,c2,scale,lo=.35,hi=.65,bump=0.,bs=None,obj=False,bd=.05):          # two-colour mottling and a little bump
    t=m.node_tree; N=t.nodes; b=N['Principled BSDF']; x=N.new('ShaderNodeTexNoise'); x.inputs['Scale'].default_value=scale; x.inputs['Detail'].default_value=4; g=N.new('ShaderNodeTexCoord' if obj else 'ShaderNodeNewGeometry'); po=g.outputs['Object' if obj else 'Position']; t.links.new(po,x.inputs['Vector']); r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=lo; r.color_ramp.elements[1].position=hi; c=b.inputs['Base Color'].default_value; r.color_ramp.elements[0].color=c; r.color_ramp.elements[1].color=(*c2,1); t.links.new(x.outputs['Fac'] if 'Fac' in x.outputs else x.outputs[0],r.inputs['Fac'] if 'Fac' in r.inputs else r.inputs[0]); t.links.new(r.outputs['Color'],b.inputs['Base Color'])
    if bump:
        y=N.new('ShaderNodeTexNoise'); y.inputs['Scale'].default_value=bs or scale*4; y.inputs['Detail'].default_value=5; t.links.new(po,y.inputs['Vector']); q=N.new('ShaderNodeBump'); q.inputs['Strength'].default_value=bump; q.inputs['Distance'].default_value=bd; t.links.new(y.outputs[0],q.inputs['Height']); t.links.new(q.outputs[0],b.inputs['Normal'])
    return m
def mesh(n,V,F,m,smooth=True,link=True):
    me=bpy.data.meshes.new(n); me.from_pydata([tuple(v) for v in V],[],F); 
    for q in (m if isinstance(m,(list,tuple)) else [m]): me.materials.append(q)
    me.update()
    if smooth: me.shade_smooth()
    if not link: return me
    o=bpy.data.objects.new(n,me); C.objects.link(o); return o
MUD=vary(mat('mud',(.060,.048,.031),None,.42 if MACRO else .62,.5),(.024,.020,.014),1.6 if not MACRO else 9,.38,.62,.5 if not MACRO else .16,9 if not MACRO else 34)
BK=vary(mat('bark',(.36,.31,.24)),(.17,.15,.11),3.,.4,.6,.8,14); LEAF=mat('leaf',(.17,.24,.06)); LEAF2=mat('leaf2',(.26,.29,.07)); MOSS=mat('moss',(.33,.35,.25)); REED=vary(mat('reed',(.20,.30,.07)),(.34,.32,.11),1.2)
FUR=mat('fur',(.150,.142,.122),None,.62,.35); FUR2=mat('fur2',(.235,.222,.190),None,.62,.35); HIDE=vary(mat('hide',(.058,.048,.038),None,.50,.45),(.022,.019,.016),22,.38,.62,.85,70,True,.012); EYE=mat('eye',(1,.5,.03),(4.6,1.75,.10)); PUP=mat('pup',(.0,.0,.0),None,.2); TOOTH=mat('tooth',(.30,.25,.15),None,.4,.4); HORN=mat('horn',(.30,.25,.18),None,.5,.4)
CO=[vary(mat('coat1',(.30,.215,.115)),(.19,.135,.070),5,.4,.6,.7,13,True),vary(mat('coat2',(.150,.185,.105)),(.090,.115,.062),5,.4,.6,.7,13,True)]; PT=[vary(mat('p1',(.12,.13,.155)),(.075,.083,.10),6,.4,.6,.7,15,True),vary(mat('p2',(.19,.155,.105)),(.12,.10,.066),6,.4,.6,.7,15,True)]; SK=mat('skin',(.60,.40,.29),None,.6,.35); BT=mat('boot',(.055,.045,.035),None,.4,.5); CP=[mat('cap1',(.42,.09,.05)),mat('cap2',(.25,.22,.12))]; MET=mat('metal',(.05,.05,.055),None,.3,.8); WD=mat('wood',(.26,.15,.07),None,.5,.4); WDG=vary(mat('woodg',(.32,.28,.22)),(.20,.17,.13),5,.4,.6,.4,20); TIN=mat('tin',(.45,.45,.43),None,.3,.8); PLA=mat('plaster',(.86,.85,.80),None,.35,.5); CNV=mat('canvas',(.42,.38,.25))
def axis(c,near,far,d0,g):
    a=[0.]; d=d0
    while a[-1]<far: a.append(a[-1]+d); d=d if a[-1]<near else d*g
    return sorted(set([c-v for v in a]+[c+v for v in a]))
def ground():
    if MACRO: xs=axis(0,.42,40,.0075,1.12); ys=axis(.0,.42,60,.0075,1.12)
    elif shot=='boar': xs=axis(-.4,1.25,130,.026,1.11); ys=axis(4.4,2.0,160,.026,1.11)
    else: xs=axis(0,8,130,.17,1.09); ys=axis(7,9,170,.17,1.08)
    V=[(x,y,H(x,y)) for y in ys for x in xs]; n=len(xs); return mesh('ground',V,[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(len(ys)-1) for i in range(n-1)],MUD)
def litter(n=5200,x0=9,y1=24):
    for m,c in((LEAF2,0),(BK,1),(WDG,2),(mat('dead',(.16,.085,.035)),3),(mat('dead2',(.075,.050,.028)),4)):
        V=[];F=[]
        for _ in range(n//5):
            x,y=R.gauss(0,x0*.45),R.uniform(-.5,1)**1. *y1*R.random()+.2; h=H(x,y)
            if h<.015 or (shot=='boar' and abs(x+.4)<.75 and y<6.6 and R.random()<.93): continue
            a=R.random()*6.28; L=R.uniform(.03,.10); u=Vector((math.cos(a),math.sin(a),R.gauss(0,.25)))*L; v=Vector((-math.sin(a),math.cos(a),R.gauss(0,.25)))*L*R.uniform(.25,.5); c_=Vector((x,y,h+.018)); k=len(V); V+=[c_-u,c_+v,c_+u,c_-v]; F.append((k,k+1,k+2,k+3))
        mesh('litter',V,F,m,False)
    for _ in range(26 if shot!='boar' else 9):          # fallen sticks
        x,y=R.gauss(0,3.6),R.uniform(1,15); h=H(x,y)
        if h<.02: continue
        a=R.random()*6.28; L=R.uniform(.25,.9); V=[];F=[]; tube(V,F,[Vector((x+math.cos(a)*L*q,y+math.sin(a)*L*q,H(x+math.cos(a)*L*q,y+math.sin(a)*L*q)+.02+R.uniform(0,.02))) for q in(-1,-.3,.4,1)],.018,.007,5); mesh('stick',V,F,BK)
def water(z=0.,weed=.52):
    m=mat('water',(.020,.022,.010),None,.05,.6); t=m.node_tree; N=t.nodes; b=N['Principled BSDF']; g=N.new('ShaderNodeNewGeometry'); n=N.new('ShaderNodeTexNoise'); n.noise_dimensions='4D'; n.inputs['Scale'].default_value=2.2 if not MACRO else 14; n.inputs['Detail'].default_value=3; mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,.45,1); t.links.new(g.outputs['Position'],mp.inputs['Vector']); t.links.new(mp.outputs[0],n.inputs['Vector']); q=N.new('ShaderNodeBump'); q.inputs['Strength'].default_value=.16; q.inputs['Distance'].default_value=.05; t.links.new(n.outputs[0],q.inputs['Height']); t.links.new(q.outputs[0],b.inputs['Normal'])
    a=N.new('ShaderNodeTexNoise'); a.inputs['Scale'].default_value=.42; a.inputs['Detail'].default_value=7; t.links.new(g.outputs['Position'],a.inputs['Vector']); r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=weed; r.color_ramp.elements[1].position=weed+.03; r.color_ramp.elements[0].color=(.020,.022,.010,1); r.color_ramp.elements[1].color=(.155,.215,.035,1); t.links.new(a.outputs[0],r.inputs[0]); t.links.new(r.outputs[0],b.inputs['Base Color'])
    r2=N.new('ShaderNodeValToRGB'); r2.color_ramp.elements[0].position=weed; r2.color_ramp.elements[1].position=weed+.03; r2.color_ramp.elements[0].color=(.05,)*3+(1,); r2.color_ramp.elements[1].color=(.9,)*3+(1,); t.links.new(a.outputs[0],r2.inputs[0]); t.links.new(r2.outputs[0],b.inputs['Roughness'])
    S=400 if not MACRO else 30; mesh('water',[(-S,-20,z),(S,-20,z),(S,S,z),(-S,S,z)],[(0,1,2,3)],m,False); return n
def tube(V,F,P,r0,r1,k=7,rf=None):
    b=len(V)
    for i,p in enumerate(P):
        d=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized(); u=d.cross(Vector((.3,.9,.1))).normalized(); w=d.cross(u); r=r0+(r1-r0)*i/(len(P)-1)
        for j in range(k): a=6.2832*j/k; q=rf(i,a) if rf else r; V.append(p+u*(q*math.cos(a))+w*(q*math.sin(a)))
    for i in range(len(P)-1):
        for j in range(k): F.append((b+i*k+j,b+i*k+(j+1)%k,b+(i+1)*k+(j+1)%k,b+(i+1)*k+j))
# ---- bald cypress: swollen fluted base, bare trunk, thin feathery crown, hanging moss
TR=[]; KN=[]; RD=[]
def flora():
    for q in range(6):
        V=[];F=[]; Ht=R.uniform(13,18); r0=R.uniform(.20,.32); fl=R.choice((5,6,7)); bend=Vector((R.uniform(-.7,.7),R.uniform(-.7,.7),0)); zs=[-.6,-.1,.15,.45,.8,1.3,2.,3.,4.5,6.5,9,12,Ht]; P=[Vector((bend.x*(z/Ht)**2*(z>0),bend.y*(z/Ht)**2*(z>0),z)) for z in zs]; ph=R.random()*6
        tube(V,F,P,0,0,16,lambda i,a:(r0*(1-.72*max(0,zs[i])/Ht)*(1+1.55*math.exp(-max(0,zs[i]+.1)/.75)))*(1+.26*math.cos(fl*a+ph)*math.exp(-max(0,zs[i])/1.1)))
        at=lambda z:next(P[i].lerp(P[i+1],(z-zs[i])/(zs[i+1]-zs[i])) for i in range(len(zs)-1) if zs[i+1]>=z); LV=[];LF=[];MV=[];MF=[]
        for _ in range(24):
            z=R.uniform(3.6,Ht*.98); a=R.random()*6.28; L=(1.12-z/Ht)*R.uniform(2.6,5.0)+.5; d=Vector((math.cos(a),math.sin(a),R.uniform(-.05,.35))); p=at(z); B=[p+d*L*s+Vector((0,0,-.10*L*s*s)) for s in(0,.35,.7,1)]; tube(V,F,B,.050,.010,4)
            for _ in range(20):          # feathery sprays
                s=R.uniform(.25,1); c=B[0].lerp(B[-1],s)+Vector([R.uniform(-.45,.45) for _ in range(3)]); e=R.uniform(.12,.30); u=Vector([R.uniform(-1,1),R.uniform(-1,1),R.uniform(-.5,.3)]).normalized()*e; w=Vector([R.uniform(-1,1) for _ in range(3)]).normalized()*e*.28; k=len(LV); LV+=[c-u,c-w*1.2,c+u,c+w*1.2]; LF.append((k,k+1,k+2,k+3))
            for _ in range(R.choice((1,3,5,6))):   # moss
                c=B[0].lerp(B[-1],R.uniform(.15,.98))+Vector((R.uniform(-.05,.05),R.uniform(-.05,.05),-.03)); 
                for _ in range(5):
                    g=R.uniform(.5,1.9); x=c+Vector((R.gauss(0,.06),R.gauss(0,.06),0)); w0=R.uniform(.018,.05); a2=R.random()*3.14; u=Vector((math.cos(a2),math.sin(a2),0))*w0; k=len(MV)
                    for j in range(5): s=j/4; o=Vector((R.gauss(0,.03),R.gauss(0,.03),-g*s)); MV+=[x+o-u*(1-.8*s),x+o+u*(1-.8*s)]
                    MF+=[(k+2*j,k+2*j+1,k+2*j+3,k+2*j+2) for j in range(4)]
        TR.append((mesh('trunk',V,F,BK,True,False),mesh('lv',LV,LF,R.choice((LEAF,LEAF2)),False,False),mesh('ms',MV,MF,MOSS,False,False)))
    for q in range(4):
        V=[];F=[]; h=R.uniform(.3,.8); tube(V,F,[Vector((R.gauss(0,.02),R.gauss(0,.02),z*h)) for z in(-.4,.0,.35,.7,.93,1.)],.12,.045,9,lambda i,a:(.14,.115,.085,.066,.05,.012)[i]*(1+.15*math.cos(3*a+q))); KN.append(mesh('knee',V,F,BK,True,False))
    for q in range(5):
        V=[];F=[]
        for s in range(30):
            a=R.random()*6.28; L=R.uniform(.5,1.35); d=Vector((math.cos(a)*.42,math.sin(a)*.42,1)).normalized(); p=Vector((R.gauss(0,.10),R.gauss(0,.10),-.08)); wv=R.uniform(.011,.022); b0=len(V)
            for j in range(6): u=Vector((-math.sin(a),math.cos(a),0))*wv*(1-j/5.4); V+=[p-u,p+u]; p=p+d*L/5; d=(d+Vector((math.cos(a)*.13,math.sin(a)*.13,-.16*j/2.5))).normalized()
            F+=[(b0+2*j,b0+2*j+1,b0+2*j+3,b0+2*j+2) for j in range(5)]
        RD.append(mesh('reed',V,F,REED,False,False))
def inst(me,x,y,s=1,z=None,rz=None): o=bpy.data.objects.new('i',me); o.location=(x,y,H(x,y) if z is None else z); o.rotation_euler=(0,0,R.random()*6.28 if rz is None else rz); o.scale=(s,s,s); C.objects.link(o); return o
def tree(x,y,s=1.): r=R.random()*6.28; [inst(m,x,y,s,min(H(x,y),.05)-.05,r) for m in R.choice(TR)]
def forest(clear,x0=-34,x1=34,y0=2,y1=62,step=3.1,keep=.72,reeds=520,rclear=None):
    y=y0
    while y<y1:
        w=1+max(0,y-20)*.022; x=x0*w
        while x<x1*w:
            a,b=x+R.uniform(-1.2,1.2),y+R.uniform(-1.2,1.2)
            if not clear(a,b) and R.random()<keep:
                tree(a,b,R.uniform(.8,1.2))
                if y<34:
                    for _ in range(R.choice((0,2,4,6))): q=R.random()*6.28; d=R.uniform(.6,1.9); kx,ky=a+math.cos(q)*d,b+math.sin(q)*d; (None if clear(kx,ky) and shot!='boat' else inst(R.choice(KN),kx,ky,R.uniform(.7,1.4),min(H(kx,ky),.02)))
            x+=step*(1+max(0,y-26)*.02)
        y+=step*.9*(1+max(0,y-26)*.02)
    n=0
    while n<reeds:
        a,b=R.gauss(0,11),R.uniform(max(.8,y0-2),36); n+=1; h=H(a,b)
        if (rclear or clear)(a,b) or h<-.16: continue
        inst(R.choice(RD),a,b,R.uniform(.6,1.25))
# ---- soft solids
def shell(a,b,r,r2=None,n=12):
    a,b=Vector(a),Vector(b); d=(b-a).normalized(); u=d.cross(Vector((.31,.9,.12))).normalized(); w=d.cross(u); r2=r if r2 is None else r2; rows=[]
    for k in range(6): t=k/5*math.pi/2; rows.append((a-d*r*math.cos(t),r*math.sin(t)))
    for k in range(6): t=k/5*math.pi/2; rows.append((b+d*r2*math.sin(t),r2*math.cos(t)))
    V=[c+u*q*math.cos(6.2832*j/n)+w*q*math.sin(6.2832*j/n) for c,q in rows for j in range(n)]; F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(rows)-1) for j in range(n)]; return V,F
def cap(P,a,b,r,m,r2=None,sc_=None):
    V,F=shell(a,b,r,r2); 
    if sc_: c=(Vector(a)+Vector(b))/2; V=[Vector((c.x+(v.x-c.x)*sc_[0],c.y+(v.y-c.y)*sc_[1],c.z+(v.z-c.z)*sc_[2])) for v in V]
    o=mesh('cap',V,F,m); o.parent=P; return o
def ball(P,c,r,m,sc_=(1,1,1)): bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,radius=r,location=c); o=bpy.context.object; o.scale=sc_; o.data.materials.append(m); o.data.shade_smooth(); o.parent=P; return o
def box(P,c,s,m,rot=(0,0,0),bev=0): 
    bpy.ops.mesh.primitive_cube_add(size=1,location=c); o=bpy.context.object; o.scale=s; o.rotation_euler=rot; o.data.materials.append(m); o.parent=P
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=2
    return o
def emp(P=None,loc=(0,0,0)): e=bpy.data.objects.new('e',None); C.objects.link(e); e.parent=P; e.location=loc; return e
def fur(P,a,b,r,n,L,m=None,r2=None,down=None,lift=.35,sq=(1,1,1),skip=None,wid=.0029,curl=.22):
    """shaggy clumps of hair over a capsule, lying toward `down` (local)"""
    a,b=np.float64(a),np.float64(b); ax=b-a; ln=np.linalg.norm(ax); ax/=ln; r2=r if r2 is None else r2; g=np.float64(down) if down is not None else ax; g=g/np.linalg.norm(g); cen=(a+b)/2; sq=np.float64(sq)
    u=np.cross(ax,[.31,.9,.12]); u/=np.linalg.norm(u); w=np.cross(ax,u); PTS=[]; RADS=[]
    for _ in range(n):
        s=NP.uniform(-r*.93,ln+r2*.985); th=NP.uniform(0,6.2832); rr=r+(r2-r)*np.clip(s/ln,0,1); q=0
        if s<0: q=s/r
        elif s>ln: q=(s-ln)/r2
        k=math.sqrt(max(.05,1-q*q)); nn=u*math.cos(th)*k+w*math.sin(th)*k+ax*q; c0=a+ax*s+(u*math.cos(th)+w*math.sin(th))*rr*k
        c0=cen+(c0-cen)*sq; nn=nn/sq; nn/=np.linalg.norm(nn)
        if skip is not None and skip(c0,nn): continue
        l=L*NP.uniform(.6,1.35); d=nn*lift+g*.9+NP.normal(0,.16,3); d/=np.linalg.norm(d); tip=c0+d*l+NP.normal(0,curl*.12,3)*l
        for _ in range(12):
            o=NP.normal(0,.021,3)*(1+L*2); o-=nn*np.dot(o,nn); p0=c0+o-nn*.008; e=tip+NP.normal(0,.0095,3)*(1+L); m1=p0+(e-p0)*.33+nn*l*.10+NP.normal(0,.007,3); m2=p0+(e-p0)*.68+nn*l*.08+NP.normal(0,.010,3); PTS+=[p0,m1,m2,e]; RADS+=[wid,wid*.95,wid*.65,wid*.15]
    if not PTS: return
    N=len(PTS)//4; cu=bpy.data.hair_curves.new('fur'); cu.add_curves([4]*N); cu.attributes['position'].data.foreach_set('vector',np.float32(PTS).ravel())
    ra=cu.attributes.get('radius') or cu.attributes.new('radius','FLOAT','POINT'); ra.data.foreach_set('value',np.float32(RADS)); cu.materials.append(m or FUR); o=bpy.data.objects.new('fur',cu); C.objects.link(o); o.parent=P; return o
class Beast:           # faces +y, 7 feet tall on its hind legs
    def __init__(s,x,y,yaw=0,fd=1.):
        F=lambda P,a,b,r,n,L,**k:fur(P,a,b,r,int(n*fd),L,**k)
        s.x,s.y,s.yaw=x,y,yaw; s.root=emp(); s.hip=emp(s.root,(0,0,.98)); B=s.hip; cap(B,(-.11,0,0),(.11,0,0),.185,HIDE); F(B,(-.12,0,.02),(.12,0,.02),.185,300,.15,down=(0,-.1,-1))
        s.ch=emp(B,(0,0,.08)); c=s.ch; cap(c,(0,0,.05),(0,.02,.46),.215,HIDE,.30,(1.22,.84,1)); cap(c,(-.27,.01,.56),(.27,.01,.56),.150,HIDE); [cap(c,(k*.12,.17,.42),(k*.17,.15,.34),.125,HIDE) for k in(-1,1)]
        F(c,(0,0,.02),(0,.02,.50),.225,800,.15,r2=.31,sq=(1.22,.86,1),down=(0,-.05,-1)); F(c,(-.29,.0,.58),(.29,.0,.58),.160,560,.17,down=(0,-.25,-1)); F(c,(-.17,-.10,.64),(.17,-.10,.64),.12,300,.24,m=FUR2,down=(0,-.6,-1),lift=.55)
        s.hd=emp(c,(0,.21,.76)); h=s.hd; h.scale=(1.16,1.16,1.16); cap(c,(0,.03,.58),(0,.19,.72),.13,HIDE); F(c,(0,.03,.58),(0,.17,.70),.135,120,.15,down=(0,0,-1),skip=lambda p,n:n[1]>.3)
        cap(h,(0,-.03,.0),(0,-.01,.13),.142,HIDE,.128,(1,1.05,1)); face=lambda p,n:n[1]>.20 and -.20<p[2]<.150 and abs(p[0])<.135
        F(h,(0,-.03,-.02),(0,-.01,.15),.145,520,.13,m=FUR2,down=(0,-.75,-.75),skip=face,lift=.40); F(h,(-.115,.02,-.02),(-.115,.0,-.10),.045,60,.16,m=FUR2,down=(-.2,0,-1)); F(h,(.115,.02,-.02),(.115,.0,-.10),.045,60,.16,m=FUR2,down=(.2,0,-1)); F(h,(-.06,.09,-.165),(.06,.09,-.165),.035,60,.11,m=FUR2,down=(0,.2,-1))
        for k in(-1,1):          # heavy sloping brow, hooded eyes, folds
            cap(h,(k*.112,.088,.112),(k*.020,.150,.074),.033,HIDE,.030); cap(h,(k*.100,.108,.012),(k*.034,.146,.010),.017,HIDE,.014); cap(h,(k*.098,.080,.035),(k*.090,.100,-.055),.050,HIDE); cap(h,(k*.030,.176,-.002),(k*.078,.150,-.070),.012,HIDE,.009); cap(h,(k*.046,.166,.000),(k*.092,.128,-.052),.010,HIDE,.007); cap(h,(k*.026,.183,-.018),(k*.012,.192,-.026),.021,HIDE,.020); ball(h,(k*.021,.205,-.026),.0105,PUP,(1.2,.7,.8))
        F(h,(-.105,.104,.140),(.105,.104,.140),.022,80,.070,m=FUR2,down=(0,.55,-.55),lift=.35); cap(h,(0,.140,.070),(0,.176,.004),.024,HIDE,.032); cap(h,(-.020,.158,.082),(.020,.158,.082),.012,HIDE)
        cap(h,(-.046,.140,-.060),(.046,.140,-.060),.058,HIDE,None,(1.12,1.08,.80)); cap(h,(-.058,.176,-.090),(.058,.176,-.090),.0135,PUP,None,(1,1.,.62)); cap(h,(-.050,.138,-.126),(.050,.138,-.126),.044,HIDE,None,(1,1.05,.8))
        for x,l,d in((-.030,.013,-1),(.031,.012,-1),(-.047,.023,1),(-.016,.007,1),(.006,.006,1),(.046,.021,1)): y=.190-abs(x)*.16; z=-.082 if d<0 else -.100; cap(h,(x,y,z),(x*1.02,y+.004,z+d*l),.0055 if l<.015 else .0075,TOOTH,.0016)
        s.eye=[emp(h,(k*.064,.128,.046)) for k in(-1,1)]; [(ball(e,(0,0,0),.0250,EYE),ball(e,(0,.0205,.0),.0098,PUP,(.75,.7,1.15))) for e in s.eye]; [ball(h,(k*.066,.112,.046),.038,PUP,(1.15,.6,.85)) for k in(-1,1)]
        s.arm=[]; s.leg=[]
        for k in(-1,1):
            a=emp(c,(k*.40,.0,.54)); cap(a,(0,0,0),(k*.03,0,-.40),.112,HIDE,.082); F(a,(0,0,.02),(k*.03,0,-.38),.115,330,.14,r2=.086); e=emp(a,(k*.03,0,-.44)); cap(e,(0,0,0),(0,0,-.36),.086,HIDE,.054); F(e,(0,0,.03),(0,0,-.30),.090,270,.14,r2=.058,down=(0,-.35,-1)); ha=emp(e,(0,0,-.41)); ha.scale=(1.35,1.35,1.35); cap(ha,(0,0,0),(0,.01,-.09),.050,HIDE,.055,(1,.7,1))
            for f in range(4): q=(f-1.5)*.029; cap(ha,(q,.012,-.11),(q*1.25,.030,-.200),.0165,HIDE,.013); cap(ha,(q*1.25,.030,-.200),(q*1.3,.055,-.255),.013,HIDE,.010); cap(ha,(q*1.3,.056,-.258),(q*1.35,.082,-.300),.0085,HORN,.002)
            cap(ha,(-k*.052,.02,-.05),(-k*.082,.05,-.135),.018,HIDE,.013); cap(ha,(-k*.083,.052,-.138),(-k*.088,.068,-.165),.008,HORN,.002); s.arm.append((a,e,ha))
            l=emp(B,(k*.155,0,-.05)); cap(l,(0,0,0),(k*.02,0,-.40),.135,HIDE,.090); F(l,(0,0,0),(k*.02,0,-.38),.138,330,.14,r2=.094); n=emp(l,(k*.02,0,-.44)); cap(n,(0,0,0),(0,-.01,-.34),.088,HIDE,.052); F(n,(0,0,.02),(0,-.01,-.32),.092,270,.13,r2=.058); ft=emp(n,(0,-.01,-.42)); V_,F_=foot_mesh(); o=mesh('ft',[((-v[0] if k<0 else v[0])*1.12,v[1]*1.12+.05,v[2]*1.6-.055) for v in V_],F_,HIDE); o.parent=ft; cap(ft,(0,0,.02),(0,.10,-.015),.052,HIDE,.04); s.leg.append((l,n,ft))
    Q=dict(z=.70,hp=-.10,c=-1.30,arm=(1.55,1.10),el=(.12,.40),wr=-.35,lg=(1.15,.62),kn=(-1.50,-1.25),ft=.40,hd=.62); S=dict(z=.965,hp=.0,c=-.20,arm=(.14,.05),el=(.36,.46),wr=0.,lg=(.10,.02),kn=(-.22,-.20),ft=.12,hd=.12)
    def pose(s,u=1.,t=0.,ph=None,amp=0.,look=0.,tilt=0.,lean=0.,z0=None):
        q={k:(tuple(lerp(a,b,u) for a,b in zip(s.Q[k],s.S[k])) if isinstance(s.Q[k],tuple) else lerp(s.Q[k],s.S[k],u)) for k in s.Q}; br=math.sin(t*2.3)*.022; g=H(s.x,s.y) if z0 is None else z0; s.root.location=(s.x,s.y,g); w=math.sin(ph) if ph is not None else 0; cw=math.cos(ph) if ph is not None else 0
        s.root.rotation_euler=(0,0,s.yaw); s.hip.location=(0,0,q['z']-.05*amp+.03*abs(cw)*amp); s.hip.rotation_euler=(q['hp'],0,.10*w*amp); s.ch.rotation_euler=(q['c']+br-lean,.03*math.sin(t*1.1),-.16*w*amp); s.ch.scale=(1+br*.7,1+br,1)
        s.hd.rotation_euler=(q['hd']+tilt+lean*.7,0,look)
        for i,(a,e,h) in enumerate(s.arm): k=-1 if i==0 else 1; a.rotation_euler=(q['arm'][i]+br+(w*(-k))*.62*amp*-1,-k*.10*u,0); e.rotation_euler=(q['el'][i]+.35*amp,0,0); h.rotation_euler=(q['wr'],0,0)
        for i,(l,n,f) in enumerate(s.leg): k=1 if i==0 else -1; l.rotation_euler=(q['lg'][i]+.62*w*k*amp,0,0); n.rotation_euler=(q['kn'][i]-max(0,-cw*k)*1.0*amp,0,0); f.rotation_euler=(q['ft'],0,0)
class Man:             # faces +y: canvas coat, cap, boots, long gun
    def __init__(s,x,y,yaw=0,k=0,gun=True):
        s.x,s.y,s.yaw=x,y,yaw; s.root=emp(); s.hip=emp(s.root,(0,0,.95)); B=s.hip; ct,pt,cp=CO[k%2],PT[k%2],CP[k%2]
        s.ch=emp(B,(0,0,.08)); c=s.ch; cap(B,(-.065,0,0),(.065,0,0),.128,pt); cap(c,(0,0,-.10),(0,0,.40),.212,ct,.205,(1.12,.86,1)); cap(c,(-.17,0,.43),(.17,0,.43),.085,ct); cap(c,(0,0,.48),(0,.01,.57),.060,SK); cap(c,(-.06,-.03,.50),(.06,-.03,.50),.070,ct)
        s.hd=emp(c,(0,.02,.60)); h=s.hd; cap(h,(0,0,.045),(0,.015,.125),.090,SK,.098); cap(h,(-.0,.0,.165),(0,.0,.185),.105,cp,.092,(1,1.08,.9)); box(h,(0,.135,.158),(.155,.115,.012),cp,(-.12,0,0),.005); [ball(h,(e*.092,.0,.085),.022,SK,(.5,1,1.2)) for e in(-1,1)]; ball(h,(0,.112,.075),.018,SK,(1,1.1,1.3)); [ball(h,(e*.036,.098,.103),.0085,PUP) for e in(-1,1)]; cap(h,(-.02,.103,.040),(.02,.103,.040),.0045,HIDE); fur(h,(0,-.015,.075),(0,.0,.12),.094,70,.018,m=HIDE,skip=lambda p,n:n[1]>.15 or p[2]>.135,wid=.0028,lift=.08)
        s.leg=[]; s.arm=[]
        for e in(-1,1):
            l=emp(B,(e*.095,0,-.02)); cap(l,(0,0,0),(0,0,-.42),.090,pt,.070); n=emp(l,(0,0,-.44)); cap(n,(0,0,0),(0,0,-.20),.068,pt,.062); cap(n,(0,0,-.18),(0,0,-.40),.068,BT,.056); cap(n,(0,-.02,-.44),(0,.14,-.455),.054,BT,.046); s.leg.append((l,n))
            a=emp(c,(e*.235,0,.42)); cap(a,(0,0,0),(e*.02,0,-.25),.066,ct,.056); f=emp(a,(e*.02,0,-.27)); cap(f,(0,0,0),(0,0,-.21),.054,ct,.045); cap(f,(0,0,-.25),(0,.01,-.31),.036,SK); s.arm.append((a,f))
        s.gun=None
        if gun: g=s.gun=emp(c,(0,.27,.16)); cap(g,(0,.0,0),(0,.62,0),.013,MET); cap(g,(0,-.02,-.018),(0,.36,-.020),.019,WD); cap(g,(0,-.06,-.008),(0,-.36,-.055),.020,WD,.036,(.7,1,1)); cap(g,(0,-.05,.0),(0,.06,.0),.020,MET)
    def pose(s,ph=0.,amp=0.,lean=0.,look=0.,tilt=0.,aim=0.,crouch=0.,t=0.,z0=None,arms=None):
        z=H(s.x,s.y) if z0 is None else z0; s.root.location=(s.x,s.y,z); s.root.rotation_euler=(0,0,s.yaw); w=math.sin(ph); s.hip.location=(0,0,.95+.02*abs(math.cos(ph))*amp-crouch*.30); s.hip.rotation_euler=(-lean*.4,0,.07*w*amp); s.ch.rotation_euler=(-lean-.05*amp-crouch*.3+.010*math.sin(t*2),0,-.10*w*amp)
        for k,(h,n) in zip((1,-1),s.leg): q=k*w; h.rotation_euler=(.50*q*amp+crouch*1.05,0,0); n.rotation_euler=(-(max(0,-math.cos(ph)*k)*.85+.08)*amp-crouch*1.75,0,0)
        (al,fl),(ar,fr)=s.arm
        if s.gun:          # low ready -> shoulder
            s.gun.location=(lerp(.02,.13,aim),lerp(.24,.27,aim),lerp(.10,.46,aim)); s.gun.rotation_euler=(lerp(-.30,.0,aim)+.03*w*amp,0,lerp(.75,.0,aim)); ar.rotation_euler=(lerp(.35,.95,aim),lerp(0,-.25,aim),lerp(.0,.1,aim)); fr.rotation_euler=(lerp(1.15,1.75,aim),0,lerp(.75,.55,aim)); al.rotation_euler=(lerp(.80,1.45,aim),0,lerp(-.30,-.62,aim)); fl.rotation_euler=(lerp(.75,.30,aim),0,lerp(-.25,-.30,aim))
        else:
            for i,(a,f) in enumerate(s.arm): q=(-w if i==0 else w); a.rotation_euler=(.42*q*amp+.06,0,0); f.rotation_euler=(.25+.25*amp,0,0)
        if arms: [setattr(o,'rotation_euler',r) for o,r in zip((al,fl,ar,fr),arms)]
        s.hd.rotation_euler=(lean*.5+tilt,0,look)
exec(open(TD+'/people.py').read())
def lamp(kind,e,col,size=.3,ang=None): l=bpy.data.lights.new('p',kind); l.energy=e; l.color=col; o=bpy.data.objects.new('p',l); C.objects.link(o); l.shadow_soft_size=size if kind!='SUN' else 0; (setattr(l,'spot_size',ang),setattr(l,'spot_blend',.6)) if ang else None; return o
def aimat(o,p,t): o.location=p; o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']
def sky(c,s,sun,scol,rx,rz): bg.inputs[0].default_value=(*c,1); bg.inputs[1].default_value=s; o=lamp('SUN',sun,scol); o.data.angle=.12; o.rotation_euler=(math.radians(rx),0,math.radians(rz)); return o
if NIGHT: sky((.35,.60,.62),.030,.55,(.55,.80,.90),-52,24)
elif MACRO: sky((.70,.76,.62),.55,2.6,(1,.88,.62),-62,30)
elif TABLE: sky((.30,.40,.36),.10,0,(1,1,1),0,0)
else: sky((.60,.70,.48),.50,4.2,(1,.84,.50),-58,16)
cam=bpy.data.cameras.new('c'); cam.clip_end=900; cam.clip_start=.02; co=bpy.data.objects.new('c',cam); C.objects.link(co); sc.camera=co; cam.sensor_width=36
def look(p,t,roll=0,lens=35): p=Vector(p); q=(Vector(t)-p).to_track_quat('-Z','Y'); co.location=p; co.rotation_euler=(q.to_matrix()@Matrix.Rotation(roll,3,'Z')).to_euler(); cam.lens=lens
exec(open(TD+'/shots.py').read())
from bpy_extras.object_utils import world_to_camera_view as wc
sc.render.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'; cy.samples=SPP; cy.seed=1; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; cy.denoising_input_passes='RGB_ALBEDO_NORMAL'; cy.denoising_prefilter='FAST'; cy.max_bounces=2; cy.diffuse_bounces=1; cy.glossy_bounces=2; cy.transmission_bounces=0; cy.transparent_max_bounces=2; cy.use_adaptive_sampling=False; cy.sample_clamp_indirect=3; sc.render.threads_mode='FIXED'; sc.render.threads=int(os.environ.get('TH',2)); sc.render.use_persistent_data=True
sc.render.resolution_x=RX; sc.render.resolution_y=RY; sc.render.image_settings.media_type='MULTI_LAYER_IMAGE'; sc.render.image_settings.file_format='OPEN_EXR_MULTILAYER'; sc.render.image_settings.color_depth='16'; vl=bpy.context.view_layer; vl.use_pass_z=True; vl.use_pass_normal=True; vl.use_pass_object_index=True; sc.view_settings.view_transform='Standard'
from exr import rd
D=OUT+PX+shot; os.makedirs(D+'/r',exist_ok=True)
def full(i):
    ex=pose(i/FPS); bpy.context.view_layer.update(); pr=lambda q:tuple(round(v,4) for v in wc(sc,co,Vector(q))); ex['L']=[(*pr(l[:3]),*l[3:]) for l in ex.get('L',[])]; ex['P']={k:pr(v) for k,v in ex.get('P',{}).items()}
    if ex.get('E') and 'BE' in globals(): a=[e.matrix_world.translation.copy() for e in BE.eye]; ex['P'].update(eL=pr(a[0]),eR=pr(a[1])); f1=BE.hd.matrix_world.to_3x3()@Vector((0,1,0)); ex['face']=round(float((co.location-a[0]).normalized()@f1),3)
    f0=co.matrix_world.to_3x3()@Vector((0,0,-1)); ex['yaw']=round(math.atan2(f0.x,f0.y),4); ex['pit']=round(math.asin(f0.z),4); ex['lens']=round(cam.lens,3); return ex
if not FARM and (not FR or not os.path.exists(D+'/info.json')): json.dump(dict(n=NF,fps=FPS,info={i:full(i) for i in range(NF)}),open(D+'/info.json','w'))
TT=[]; FARMIDX=json.loads(os.environ['FARMIDX'],object_pairs_hook=lambda p:{int(k):v for k,v in p}) if FARM else {}
tmp=f'/dev/shm/{PX}{shot}_{os.getpid()}.exr'; RG=[float(a) for a in os.environ.get('RANGE','0,99').split(',')]; part=[int(a) for a in os.environ.get('PART','0/1').split('/')]
if FARM:          # FARMIDX {slot: [ms, pass]} : one drawing per slot
    import ink as IK
    WH=(1080,1920) if VT else (1920,1080)
    for g,(ms,k) in FARMIDX.items():
        t0=time.time(); ex=full(ms/1000*FPS); sc.render.filepath=tmp; sc.cycles.seed=1+k%3; bpy.ops.render.render(write_still=True); d=rd(tmp); c=np.clip(d['ViewLayer.Combined'][...,:3].astype(np.float32),0,None); z=d['ViewLayer.Depth.Z'].astype(np.float32); nn=np.dstack([d['ViewLayer.Normal.'+a] for a in 'XYZ']).astype(np.float32); ix=next(d[q] for q in d if 'Index' in q); IK.eyes(ex,z)
        cv2.imwrite(f'{FARM}/f_{g:05d}.png',IK.draw(shot,c,z,nn,ex,ms/1000,k,*WH,ix),[cv2.IMWRITE_PNG_COMPRESSION,1]); el=time.time()-t0; print('frame',g,PX+shot,ms,round(el,1),flush=True); TT.append(el)
        if len(TT)>=5 and np.mean(TT[1:])>float(os.environ.get('SLOW','90')): print('frame STOP slow machine',round(float(np.mean(TT[1:])),1),flush=True); os._exit(7)
    sys.exit(0)
for i in (FR if FR else range(NF)):
    if not FR and (not RG[0]<=i/FPS<=RG[1] or i%part[1]!=part[0]): continue
    f=D+f'/r/{i:04d}'
    if os.path.exists(f+'_c.png') and not FR: continue
    t0=time.time(); sc.frame_set(i); full(i); sc.render.filepath=tmp; bpy.ops.render.render(write_still=True); d=rd(tmp); c=np.clip(d['ViewLayer.Combined'][...,:3].astype(np.float32),0,None); z=d['ViewLayer.Depth.Z'].astype(np.float32); nn=np.dstack([d['ViewLayer.Normal.'+a] for a in 'XYZ'])
    ix=next((d[k] for k in d if 'Index' in k),None); cv2.imwrite(f+'_i.png',np.clip(ix,0,255).astype(np.uint8)) if ix is not None else print('noidx',list(d)); cv2.imwrite(f+'_z.png',np.clip(np.log(np.clip(z,.02,900))*6000+24000,0,65535).astype(np.uint16)); cv2.imwrite(f+'_n.png',np.clip(nn*127+128,0,255).astype(np.uint8)); cv2.imwrite(f+'_c.png',(np.sqrt(np.clip(c/8,0,1))*65535).astype(np.uint16)[...,::-1]); print(shot,i,round(time.time()-t0,2),flush=True)

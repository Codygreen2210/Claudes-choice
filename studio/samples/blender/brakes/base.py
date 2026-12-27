# exec'd first inside scene.py: small helpers shared by every set
clampf=lambda x:min(1,max(0,x)); ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(clampf((x-a)/(b-a))); lerp=lambda a,b,u:a+(b-a)*u
nz=lambda x,y,s,sd=0:noise.noise(Vector((x/s+sd*17.3,y/s-sd*9.1,sd*3.7)))
wob=lambda t,a,f=1.,s=0:a*(noise.noise(Vector((t*f+s*13.7,s*5.1,0)))+.5*noise.noise(Vector((t*f*2.3+s*3.1,9,s))))
R=random.Random(7); NP=np.random.default_rng(7); V3=lambda *a:Vector(a)
def mat(n,c,emit=None,rough=.8,spec=.2):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=spec
    if emit: b.inputs['Emission Color'].default_value=(*emit,1); b.inputs['Emission Strength'].default_value=1
    return m
def emi(m,v): m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=v
def vary(m,c2,scale,lo=.35,hi=.65,bump=0.,bs=None,obj=False,bd=.05):          # two-colour mottling and a little bump
    t=m.node_tree; N=t.nodes; b=N['Principled BSDF']; x=N.new('ShaderNodeTexNoise'); x.inputs['Scale'].default_value=scale; x.inputs['Detail'].default_value=4; g=N.new('ShaderNodeTexCoord' if obj else 'ShaderNodeNewGeometry'); po=g.outputs['Object' if obj else 'Position']; t.links.new(po,x.inputs['Vector']); r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=lo; r.color_ramp.elements[1].position=hi; c=b.inputs['Base Color'].default_value; r.color_ramp.elements[0].color=c; r.color_ramp.elements[1].color=(*c2,1); t.links.new(x.outputs[0],r.inputs[0]); t.links.new(r.outputs['Color'],b.inputs['Base Color'])
    if bump:
        y=N.new('ShaderNodeTexNoise'); y.inputs['Scale'].default_value=bs or scale*4; y.inputs['Detail'].default_value=5; t.links.new(po,y.inputs['Vector']); q=N.new('ShaderNodeBump'); q.inputs['Strength'].default_value=bump; q.inputs['Distance'].default_value=bd; t.links.new(y.outputs[0],q.inputs['Height']); t.links.new(q.outputs[0],b.inputs['Normal'])
    return m
def mesh(n,V,F,m,smooth=True,link=True,P=None,ix=None):
    me=bpy.data.meshes.new(n); me.from_pydata([tuple(v) for v in V],[],F)
    for q in (m if isinstance(m,(list,tuple)) else [m]): me.materials.append(q)
    me.update()
    if smooth: me.shade_smooth()
    if not link: return me
    o=bpy.data.objects.new(n,me); C.objects.link(o); o.parent=P
    if ix is not None: o.pass_index=ix
    return o
def inst(me,P=None,loc=(0,0,0),rot=(0,0,0),s=1,ix=0): o=bpy.data.objects.new('i',me); C.objects.link(o); o.parent=P; o.location=loc; o.rotation_euler=rot; o.scale=(s,s,s) if not isinstance(s,tuple) else s; o.pass_index=ix; return o
def emp(P=None,loc=(0,0,0),rot=(0,0,0)): e=bpy.data.objects.new('e',None); C.objects.link(e); e.parent=P; e.location=loc; e.rotation_euler=rot; return e
def tube(V,F,P,r0,r1,k=7,rf=None):
    b=len(V)
    for i,p in enumerate(P):
        d=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized(); u=d.cross(Vector((.3,.9,.1))).normalized(); w=d.cross(u); r=r0+(r1-r0)*i/(len(P)-1)
        for j in range(k): a=6.2832*j/k; q=rf(i,a) if rf else r; V.append(p+u*(q*math.cos(a))+w*(q*math.sin(a)))
    for i in range(len(P)-1):
        for j in range(k): F.append((b+i*k+j,b+i*k+(j+1)%k,b+(i+1)*k+(j+1)%k,b+(i+1)*k+j))
def shell(a,b,r,r2=None,n=14):
    a,b=Vector(a),Vector(b); d=(b-a).normalized(); u=d.cross(Vector((.31,.9,.12))).normalized(); w=d.cross(u); r2=r if r2 is None else r2; rows=[]
    for k in range(6): t=k/5*math.pi/2; rows.append((a-d*r*math.cos(t),r*math.sin(t)))
    for k in range(6): t=k/5*math.pi/2; rows.append((b+d*r2*math.sin(t),r2*math.cos(t)))
    V=[c+u*q*math.cos(6.2832*j/n)+w*q*math.sin(6.2832*j/n) for c,q in rows for j in range(n)]; return V,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(rows)-1) for j in range(n)]
def cap(P,a,b,r,m,r2=None,ix=None): V,F=shell(a,b,r,r2); return mesh('cap',V,F,m,P=P,ix=ix)
def ball(P,c,r,m,sc_=(1,1,1),ix=None):
    n,k=18,10; V=[(math.cos(6.2832*j/n)*math.sin(math.pi*i/k)*r,math.sin(6.2832*j/n)*math.sin(math.pi*i/k)*r,math.cos(math.pi*i/k)*r) for i in range(k+1) for j in range(n)]; o=mesh('ball',V,[(i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n) for i in range(k) for j in range(n)],m,P=P,ix=ix); o.location=c; o.scale=sc_; return o
def box(P,c,s,m,rot=(0,0,0),bev=0,ix=None,seg=2):
    V=[(x*.5*s[0],y*.5*s[1],z*.5*s[2]) for x in(-1,1) for y in(-1,1) for z in(-1,1)]; o=mesh('box',V,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,bev>0,P=P,ix=ix); o.location=c; o.rotation_euler=rot
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=seg; b.harden_normals=False
    return o
def cyl(P,c,r,h,m,ax='x',n=28,ix=None,r2=None):
    r2=r if r2 is None else r2; q=[(r*math.cos(6.2832*j/n),r*math.sin(6.2832*j/n),-h/2) for j in range(n)]+[(r2*math.cos(6.2832*j/n),r2*math.sin(6.2832*j/n),h/2) for j in range(n)]; o=mesh('cyl',q,[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)]+[tuple(range(n))[::-1],tuple(range(n,2*n))],m,False,P=P,ix=ix); o.location=c; o.rotation_euler={'x':(0,math.pi/2,0),'y':(math.pi/2,0,0),'z':(0,0,0)}[ax]; return o
def loft(S,closed=True,caps=True):
    """S: list of rings of equal length"""
    n=len(S[0]); V=[p for r in S for p in r]; F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(S)-1) for j in range(n if closed else n-1)]
    if caps: F+=[tuple(range(n))[::-1],tuple((len(S)-1)*n+j for j in range(n))]
    return V,F
def lamp(kind,e,col,size=.3,ang=None): l=bpy.data.lights.new('p',kind); l.energy=e; l.color=col; o=bpy.data.objects.new('p',l); C.objects.link(o); (setattr(l,'size',size) if kind=='AREA' else setattr(l,'shadow_soft_size',size) if kind!='SUN' else None); (setattr(l,'spot_size',ang),setattr(l,'spot_blend',.6)) if ang else None; return o
def aimat(o,p,t): o.location=p; o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
def tree_ix(P,k):
    for o in bpy.data.objects:
        q=o
        while q.parent: q=q.parent
        if q==P and o.type=='MESH': o.pass_index=k

# The block: a machined case with six dials, built like a watch movement.  Everything is made here; block edge = 1, a dial's own z points out of the face, face plane at z=.492
import bpy, bmesh, numpy as np, math
from mathutils import Matrix, Vector
D=bpy.data
def img(name,A,data=True):
    A=np.asarray(A,np.float32); 
    if A.ndim==2: A=np.dstack([A]*3)
    h,w=A.shape[:2]; im=D.images.new(name,w,h,float_buffer=True,is_data=data); im.pixels.foreach_set(np.dstack([A,np.ones((h,w),np.float32)]).ravel()); im.pack(); return im
_r=np.random.default_rng(3)
def _tile(n,k,ax=None):                                # tiling noise, optionally drawn out along one axis
    f=np.fft.fft2(_r.standard_normal((n,n))); fy=np.fft.fftfreq(n)[:,None]*n; fx=np.fft.fftfreq(n)[None]*n
    if ax is None: m=np.exp(-(fx**2+fy**2)/(2*k*k))
    else: m=np.exp(-(fx/ax[0])**2-(fy/ax[1])**2)
    z=np.fft.ifft2(f*m).real; return (z-z.mean())/z.std()
BR=img('brush',.5+.16*(lambda z:(z-z.mean())/z.std())(_tile(1024,0,(3,420))-1.*_tile(1024,0,(3,420))*0-np.zeros(1)))
SM=img('smudge',.5+.16*_tile(1024,5)+.09*_tile(1024,40))
def _perlage(n=1024,k=8):                              # overlapping swirls, laid row over row: every disc is a shallow cone, so each one catches the light as a little fan
    H=np.zeros((n,n),np.float32); s=n/k; R=s*.74; yy,xx=np.mgrid[0:n,0:n]
    for j in range(k):
        for i in range(k):
            cx=(i+.5*(j%2))*s; cy=j*s; dx=(xx-cx+n/2)%n-n/2; dy=(yy-cy+n/2)%n-n/2; r=np.hypot(dx,dy); m=r<R; H[m]=(.85-.62*r/R+.035*np.sin(r/R*2*np.pi*9))[m]
    return H
PL=img('perlage',_perlage())
def mat(name,col,rough,metal=1.,**k):
    m=D.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; N=nt.nodes.new; L=nt.links.new
    tc=N('ShaderNodeTexCoord'); mp=N('ShaderNodeMapping'); s=k.get('sm',1.7); mp.inputs['Scale'].default_value=(s,s,s); L(tc.outputs['Object'],mp.inputs[0])
    t=N('ShaderNodeTexImage'); t.image=SM; t.projection='BOX'; t.projection_blend=.2; L(mp.outputs[0],t.inputs[0]); mr=N('ShaderNodeMapRange'); mr.inputs[1].default_value=.2; mr.inputs[2].default_value=.8; mr.inputs[3].default_value=rough*(1-k.get('var',.25)); mr.inputs[4].default_value=rough*(1+k.get('var',.25)); L(t.outputs[0],mr.inputs[0]); L(mr.outputs[0],b.inputs['Roughness'])
    if 'brush' in k:                                   # fine straight grain
        g=N('ShaderNodeMapping'); q=k['brush']; g.inputs['Scale'].default_value=(q[0],q[0],q[0]); g.inputs['Rotation'].default_value=(0,0,k.get('rot',0)); L(tc.outputs['Object'],g.inputs[0]); t2=N('ShaderNodeTexImage'); t2.image=BR; t2.projection='BOX'; t2.projection_blend=.05; L(g.outputs[0],t2.inputs[0]); bu=N('ShaderNodeBump'); bu.inputs['Strength'].default_value=q[1]; bu.inputs['Distance'].default_value=.002; L(t2.outputs[0],bu.inputs['Height']); L(bu.outputs[0],b.inputs['Normal'])
    if 'perl' in k:
        g=N('ShaderNodeMapping'); g.inputs['Scale'].default_value=(k['perl'],)*3; L(tc.outputs['Object'],g.inputs[0]); t2=N('ShaderNodeTexImage'); t2.image=PL; L(g.outputs[0],t2.inputs[0]); bu=N('ShaderNodeBump'); bu.inputs['Strength'].default_value=.55; bu.inputs['Distance'].default_value=.010; L(t2.outputs[0],bu.inputs['Height']); L(bu.outputs[0],b.inputs['Normal'])
    if 'aniso' in k:                                   # turned on a lathe: the highlight runs in rays from the middle
        b.inputs['Anisotropic'].default_value=k['aniso']; tg=N('ShaderNodeTangent'); tg.direction_type='RADIAL'; tg.axis='Z'; L(tg.outputs[0],b.inputs['Tangent'])
    if 'geneva' in k:                                  # broad stripes across a bridge
        sx=N('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'],sx.inputs[0]); fr=N('ShaderNodeMath'); fr.operation='MULTIPLY_ADD'; fr.inputs[1].default_value=k['geneva']; fr.inputs[2].default_value=50.5; L(sx.outputs[0],fr.inputs[0]); fc=N('ShaderNodeMath'); fc.operation='FRACT'; L(fr.outputs[0],fc.inputs[0]); bu=N('ShaderNodeBump'); bu.inputs['Strength'].default_value=.8; bu.inputs['Distance'].default_value=.012; L(fc.outputs[0],bu.inputs['Height']); L(bu.outputs[0],b.inputs['Normal'])
    if 'coat' in k: b.inputs['Coat Weight'].default_value=k['coat']; b.inputs['Coat Roughness'].default_value=.04
    if 'trans' in k: b.inputs['Transmission Weight'].default_value=k['trans']; b.inputs['IOR'].default_value=1.76
    if 'emit' in k: b.inputs['Emission Color'].default_value=(*k['emit'],1); b.inputs['Emission Strength'].default_value=k.get('es',1.)
    return m
CASE=mat('case',(.058,.060,.066),.25,brush=(1.9,.13),var=.05,sm=.9); EDGE=mat('edge',(.70,.70,.72),.11); GOLD=mat('gold',(1.,.60,.27),.17,aniso=.45); GOLDP=mat('goldp',(1.,.63,.31),.09); STEEL=mat('steel',(.60,.61,.64),.17,aniso=.5); STEELP=mat('steelp',(.66,.67,.70),.08); DARK=mat('dark',(.035,.037,.043),.34,aniso=.4); BLUE=mat('blue',(.018,.075,.42),.13); FLOOR=mat('floor',(.46,.47,.50),.26,perl=2.1); BRIDGE=mat('bridge',(.33,.34,.37),.20,geneva=17.); SUNR=mat('sunray',(.050,.085,.150),.24,aniso=.82); TICK=mat('tick',(.95,.93,.88),.35,0.)
RUBY=mat('ruby',(.80,.004,.045),.03,0.,trans=.82,emit=(.9,.0,.04),es=.05,var=0.)
GLOW=mat('glow',(.55,.55,.57),.12); _n=GLOW.node_tree; _a=_n.nodes.new('ShaderNodeAttribute'); _a.attribute_type='OBJECT'; _a.attribute_name='glow'; _m=_n.nodes.new('ShaderNodeMath'); _m.operation='MULTIPLY'; _m.inputs[1].default_value=5.5; _b=_n.nodes['Principled BSDF']; _b.inputs['Emission Color'].default_value=(1.,.20,.018,1); _n.links.new(_a.outputs['Fac'],_m.inputs[0]); _n.links.new(_m.outputs[0],_b.inputs['Emission Strength'])
# ---------------------------------------------------------------- shapes
SC=bpy.context.scene
def link(o): SC.collection.objects.link(o); return o
def tomesh(o,name):                                    # settle modifiers and curves into one plain mesh
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); m=D.meshes.new_from_object(o.evaluated_get(dg)); m.name=name; D.objects.remove(o); return m
def smooth(m,ang=35):
    m.polygons.foreach_set('use_smooth',[True]*len(m.polygons)); m.set_sharp_from_angle(angle=math.radians(ang)); return m
def revolve(prof,mt,n=160,z=0.):
    V=[];F=[]; k=len(prof)
    for i in range(n):
        a=2*math.pi*i/n; V+=[(r*math.cos(a),r*math.sin(a),h+z) for r,h in prof]
    closed=prof[0]==prof[-1]
    for i in range(n):
        j=(i+1)%n
        for q in range(k-1): F.append((i*k+q,j*k+q,j*k+q+1,i*k+q+1))
    m=D.meshes.new('rev'); m.from_pydata(V,[],F); bm=bmesh.new(); bm.from_mesh(m); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(m); bm.free(); m.materials.append(mt); return smooth(m,30)
def plate(loops,z0,z1,mt,bev=.004,seg=2):              # flat part cut from sheet: outlines (holes allowed), polished edge break
    c=D.curves.new('pl','CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=max(1e-4,(z1-z0)/2-bev); c.bevel_depth=bev; c.bevel_resolution=seg; c.offset=-bev
    for L in loops: s=c.splines.new('POLY'); s.points.add(len(L)-1); s.points.foreach_set('co',np.c_[np.asarray(L,float),np.zeros(len(L)),np.ones(len(L))].ravel()); s.use_cyclic_u=True
    o=link(D.objects.new('pl',c)); m=tomesh(o,'plate'); m.transform(Matrix.Translation((0,0,(z0+z1)/2))); m.materials.clear(); m.materials.append(mt); return smooth(m,28)
def circ(r,n=96,x=0.,y=0.): a=np.arange(n)*2*np.pi/n; return np.c_[x+r*np.cos(a),y+r*np.sin(a)]
def gearline(N,mod,inner=False):                       # rounded teeth close to the real curve
    rp=N*mod/2; ro=rp+(.92 if not inner else -.92)*mod; rr=rp-(1.12 if not inner else -1.12)*mod; P=[]
    for k in range(N):
        a0=2*np.pi*k/N; p=2*np.pi/N
        for f,r in((-.36,rr),(-.27,rr*.75+rp*.25),(-.235,rp),(-.165,rp*.45+ro*.55),(-.105,ro),(0,ro+(ro-rp)*.05),(.105,ro),(.165,rp*.45+ro*.55),(.235,rp),(.27,rr*.75+rp*.25),(.36,rr)): P.append((r*np.cos(a0+f*p),r*np.sin(a0+f*p)))
    return np.array(P)
def spokes(ri,ro,n,w,curve=0.,m=14):                   # the holes between n spokes
    out=[]
    for k in range(n):
        a=2*np.pi*k/n; b=2*np.pi*(k+1)/n; R=np.linspace(ri,ro,m); L1=[(r*np.cos(a+w/2/r+curve*(r-ri)/(ro-ri)),r*np.sin(a+w/2/r+curve*(r-ri)/(ro-ri))) for r in R]; L2=[(r*np.cos(b-w/2/r+curve*(r-ri)/(ro-ri)),r*np.sin(b-w/2/r+curve*(r-ri)/(ro-ri))) for r in R[::-1]]
        ao=np.arctan2(L1[-1][1],L1[-1][0]); bo=np.arctan2(L2[0][1],L2[0][0]); bo+=2*np.pi*(bo<ao); ai=np.arctan2(L2[-1][1],L2[-1][0]); bi=np.arctan2(L1[0][1],L1[0][0]); ai+=2*np.pi*(ai<bi)
        out.append(np.array(L1+[(ro*np.cos(t),ro*np.sin(t)) for t in np.linspace(ao,bo,14)[1:-1]]+L2+[(ri*np.cos(t),ri*np.sin(t)) for t in np.linspace(ai,bi,8)[1:-1]]))
    return out
def join(ms,name):                                     # several meshes (with an optional move) into one
    bm=bmesh.new(); mats=[]
    out=D.meshes.new(name)
    for e in ms:
        m,T=e if isinstance(e,tuple) else (e,None); 
        if T is not None: m=m.copy(); m.transform(T)
        idx=[]
        for q in m.materials:
            if q not in mats: mats.append(q)
            idx.append(mats.index(q))
        n=len(bm.faces); bm.from_mesh(m); bm.faces.ensure_lookup_table()
        for f in bm.faces[n:]: f.material_index=idx[min(f.material_index,len(idx)-1)]
    bm.to_mesh(out); bm.free()
    for q in mats: out.materials.append(q)
    return out
T_=lambda x,y,z=0.,a=0.: Matrix.Translation((x,y,z))@Matrix.Rotation(a,4,'Z')
def jewel(r,z,col=RUBY):                               # ruby in a polished gold cup
    cup=revolve([(r*.98,z-.012),(r*.98,z+.001),(r*1.12,z+.0065),(r*1.34,z+.0065),(r*1.46,z+.001),(r*1.46,z-.014)],GOLDP,64); st=revolve([(0,z-.012),(r*.97,z-.012),(r*.97,z-.002),(r*.80,z+.0045),(r*.50,z+.0072),(r*.24,z+.0066),(r*.17,z+.002),(0,z+.0005)],col,64); return [cup,st]
def screw(r,z,mt=BLUE):                                # slotted head with a rounded rim
    w=r*.13; a=math.asin(w/r); n=40; H=[]
    for s in(0,1): t=np.linspace(a,math.pi-a,n)+s*math.pi; H.append(np.c_[r*np.cos(t),r*np.sin(t)])
    base=revolve([(0,z-.010),(r*.99,z-.010),(r*.99,z-.006),(0,z-.006)],mt,48); return [plate([h],z-.008,z+.003,mt,.0016,2) for h in H]+[base]
# ---------------------------------------------------------------- the case
RW=.334; ZB=.336; SX=.398; SR=.040; HB=.492
def case():
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=2*HB); m=D.meshes.new('c'); bm.to_mesh(m); bm.free(); o=link(D.objects.new('case',m)); cut=[]
    col=D.collections.new('cut')
    for ax in range(3):
        for sg in(-1,1):
            n=Vector([sg if a==ax else 0 for a in range(3)]); Q=n.to_track_quat('Z','Y').to_matrix().to_4x4()
            def cyl(r,z,x,y,seg):
                b=bmesh.new(); bmesh.ops.create_cone(b,cap_ends=True,segments=seg,radius1=r,radius2=r,depth=.6); b.transform(Q@Matrix.Translation((x,y,z+.3))); k=D.meshes.new('k'); b.to_mesh(k); b.free(); q=D.objects.new('k',k); col.objects.link(q)
            cyl(RW,ZB,0,0,160)
            for x in(-SX,SX):
                for y in(-SX,SX): cyl(SR,HB-.022,x,y,40)
    md=o.modifiers.new('b','BOOLEAN'); md.operand_type='COLLECTION'; md.collection=col; md.solver='EXACT'; md.operation='DIFFERENCE'
    m.materials.append(CASE); m.materials.append(EDGE)
    bv=o.modifiers.new('v','BEVEL'); bv.width=.0195; bv.segments=3; bv.limit_method='ANGLE'; bv.angle_limit=math.radians(60); bv.material=1; bv.harden_normals=False; bv.use_clamp_overlap=True; bv.profile=.55
    wn=o.modifiers.new('w','WEIGHTED_NORMAL'); wn.mode='FACE_AREA'; wn.weight=100; wn.keep_sharp=False; m.polygons.foreach_set('use_smooth',[True]*len(m.polygons)); k=tomesh(o,'case'); [D.objects.remove(q) for q in list(col.objects)]; D.collections.remove(col); P=[]; sc_=join(screw(.0315,HB-.0085,STEELP)+[revolve([(.0335,HB-.021),(.0335,HB-.0125),(.0365,HB-.0095),(.0397,HB-.0095),(.0397,HB-.021)],GOLDP,48)],'cs'); q_=np.random.default_rng(5)
    for ax in range(3):                                # a slotted screw in every corner of every face, each left at its own angle
        for sg in(-1,1):
            Q=Vector([sg if a==ax else 0 for a in range(3)]).to_track_quat('Z','Y').to_matrix().to_4x4()
            for x in(-SX,SX):
                for y in(-SX,SX): P.append((sc_,Q@T_(x,y,0,float(q_.uniform(0,3.14)))))
    return k,join(P,'screws')
# ---------------------------------------------------------------- dials.  each returns (fixed mesh, [(name,mesh,x,y,z,speed or swing)...])
def skirt():                                           # the drum that slides in and out of the case: coin edge, gold bezel, scale
    N=110; a=np.arange(N*2)*np.pi/N; r=np.where(np.arange(N*2)%2,RW-.004,RW-.0095); ed=np.c_[r*np.cos(a),r*np.sin(a)]
    coin=plate([ed,circ(.300,160)],ZB+.004,HB-.020,DARK,.001,1)
    bez=revolve([(.283,HB-.034),(.2895,HB-.020),(.300,HB-.007),(.306,HB-.0015),(.321,HB-.0015),(.3265,HB-.005),(.3285,HB-.0115),(.3285,HB-.021),(.283,HB-.034)],GOLDP,192)
    ring=revolve([(.262,HB-.052),(.2645,HB-.0455),(.2835,HB-.0345),(.2835,HB-.060),(.262,HB-.052)],DARK,192); tk=[]
    b=bmesh.new()
    for k in range(60):
        big=k%5==0; l=.0125 if big else .007; w=.0030 if big else .0014; c=bmesh.new(); bmesh.ops.create_cube(c,size=1.); c.transform(Matrix.Rotation(2*math.pi*k/60,4,'Z')@Matrix.Translation((.2735,0,HB-.0397))@Matrix.Rotation(-math.atan2(.011,.019),4,'Y')@Matrix.Diagonal((l,w,.0016,1))); q=D.meshes.new('q'); c.to_mesh(q); c.free(); b.from_mesh(q)
    tm=D.meshes.new('ticks'); b.to_mesh(tm); b.free(); tm.materials.append(TICK); return [coin,bez,ring,tm]
FZ=ZB+.012
def hairline(): return revolve([(.3530,HB-.002),(.3530,HB+.0005),(.3535,HB+.0009),(.3575,HB+.0009),(.3580,HB+.0005),(.3580,HB-.002)],GLOW,192)   # a fine ring let into the case: steel until it lights
def band(): return revolve([(RW-.0032,HB-.088),(RW-.0032,HB-.030)],GLOW,192)                                       # the lit band round the drum, hidden once it is pressed home
def dial_sun():                                        # sun, three planets and a fixed toothed ring: all teeth really mesh
    mod=.0098; S,P_,R=18,15,48; fl=revolve([(0,FZ),(.29,FZ),(.29,FZ-.008),(0,FZ-.008)],FLOOR,96)
    ring=plate([circ(.2635,192),gearline(R,mod,True)],FZ+.012,FZ+.052,STEEL,.0022); d=(S+P_)*mod/2; sun=join([plate([gearline(S,mod),circ(.030,48)],FZ+.014,FZ+.058,STEEL,.0022),revolve([(.012,FZ+.05),(.030,FZ+.05),(.034,FZ+.064),(.026,FZ+.068),(.012,FZ+.068),(.012,FZ+.05)],STEELP,48)],'sun')
    pl=join([plate([gearline(P_,mod)]+spokes(.026,.051,5,.0095,.35),FZ+.014,FZ+.050,GOLD,.0022),revolve([(0,FZ+.046),(.022,FZ+.046),(.022,FZ+.060),(.018,FZ+.064),(0,FZ+.064)],STEELP,40)],'planet')
    arm=[]; t=np.linspace(0,2*np.pi,240,endpoint=False); rad=.060+(d+.030-.060)*np.clip(np.cos(1.5*((t+np.pi/3)%(2*np.pi/3)-np.pi/3)),0,1)**5.0
    z=FZ+.071; car=join([plate([np.c_[rad*np.cos(t),rad*np.sin(t)]],z,z+.018,BRIDGE,.0045,3)]+[(q,T_(0,0)) for q in jewel(.0235,z+.018)]+[(q,T_(d*math.cos(a),d*math.sin(a))) for a in(0,2*math.pi/3,4*math.pi/3) for q in jewel(.0125,z+.018)]+[(q,T_(.047*math.cos(a),.047*math.sin(a),0,a)) for a in(math.pi/3,math.pi,5*math.pi/3) for q in screw(.0085,z+.019)],'carrier')
    return join([fl,ring],'sunfix'),dict(kind='sun',S=S,P=P_,R=R,d=d,sun=sun,planet=pl,carrier=car)
def dial_train():                                      # three wheels handing the turn on, under a striped bridge
    fl=revolve([(0,FZ),(.29,FZ),(.29,FZ-.008),(0,FZ-.008)],FLOOR,96); mod=.0088; A,B,C_=36,14,18; rA,rB,rC=[n*mod/2 for n in(A,B,C_)]
    pa=np.array([-.080,-.050]); pc=np.array([.137,.100]); v=pc-pa; q=np.linalg.norm(v); v/=q; l=((rA+rB)**2-(rB+rC)**2+q*q)/(2*q); pb=pa+v*l+np.array([v[1],-v[0]])*math.sqrt((rA+rB)**2-l*l); an=math.atan2(*(pb-pa)[::-1]); an2=math.atan2(*(pc-pb)[::-1])
    ga=join([plate([gearline(A,mod)]+spokes(.036,.125,5,.017,.45),FZ+.012,FZ+.034,GOLD,.0022),revolve([(0,FZ+.03),(.030,FZ+.03),(.030,FZ+.044),(.026,FZ+.048),(0,FZ+.048)],STEELP,48)]+jewel(.017,FZ+.056),'wheelA')
    gb=join([plate([gearline(B,mod)],FZ+.008,FZ+.040,STEEL,.0022),revolve([(0,FZ+.03),(.016,FZ+.03),(.016,FZ+.0505),(0,FZ+.0505)],STEELP,32)],'wheelB')
    gc=join([plate([gearline(C_,mod)]+spokes(.024,.057,4,.012,-.4),FZ+.012,FZ+.034,GOLD,.0022),revolve([(0,FZ+.03),(.020,FZ+.03),(.020,FZ+.044),(0,FZ+.044)],STEELP,40)]+jewel(.0125,FZ+.052),'wheelC')
    # the bridge: a soft-cornered cock over the small wheel, held by two blue screws
    def hull(cs,n=40):
        t=np.linspace(0,2*np.pi,n*6,endpoint=False); U=np.c_[np.cos(t),np.sin(t)]; S_=np.stack([(np.array(c[:2])@U.T)+c[2] for c in cs]); k=S_.argmax(0); return np.array([np.array(cs[a][:2])+cs[a][2]*u for a,u in zip(k,U)])
    e1=np.array([.188,-.128]); e2=np.array([.118,-.200]); z=FZ+.052; br=plate([hull([(pb[0],pb[1],.034),(e1[0],e1[1],.027),(e2[0],e2[1],.027)])],z,z+.026,BRIDGE,.0055,3); post=plate([hull([(e1[0],e1[1],.018),(e2[0],e2[1],.018)])],FZ-.002,z+.004,STEEL,.002)
    fix=[fl,br,post]+[(q,T_(*pb)) for q in jewel(.0165,z+.026)]+[(q,T_(*e1,0,.7)) for q in screw(.0145,z+.027)]+[(q,T_(*e2,0,1.9)) for q in screw(.0145,z+.027)]
    # phase so the teeth sit in the gaps
    return join(fix,'trainfix'),dict(kind='train',A=A,B=B,C=C_,pa=pa,pb=pb,pc=pc,an=an,an2=an2,ga=ga,gb=gb,gc=gc)
def dial_calm():                                       # the quiet one: a lathe-turned blue plate, one big ruby, three screws
    z=FZ+.060; pts=[(0,z),(.115,z),(.118,z-.0035),(.123,z-.0035),(.126,z),(.236,z),(.240,z-.004),(.2625,z-.004),(.2625,z-.05)]; dish=revolve(pts,SUNR,192); inl=revolve([(.1165,z-.0020),(.1245,z-.0020)],GOLDP,128)
    boss=revolve([(.050,z-.004),(.078,z-.004),(.078,z+.004),(.073,z+.0085),(.056,z+.0085),(.050,z+.004)],STEELP,96)
    return join([dish,inl,boss]+jewel(.040,z+.010)+[(q,T_(.180*math.cos(a),.180*math.sin(a),0,a*1.7+.4)) for a in(math.pi/2,math.pi/2+2.0944,math.pi/2-2.0944) for q in screw(.020,z+.004)]+[(revolve([(.0205,z-.001),(.0245,z+.0035),(.0275,z+.0035),(.030,z)],GOLDP,48),T_(.180*math.cos(a),.180*math.sin(a))) for a in(math.pi/2,math.pi/2+2.0944,math.pi/2-2.0944)],'calm'),dict(kind='calm')

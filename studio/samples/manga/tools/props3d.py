# 3D props for the manga panels: treasure chest (lid opens), knight's helmet, broken sword. Gives grey light + normal/depth + red mask for the ink filter.
import bpy,sys,math,random,os,numpy as np
from mathutils import Vector
what,f0,f1,step,W,H,sp=sys.argv[1],*map(int,sys.argv[2:8]); O=os.path.expanduser('~/vt/manga/r3/')
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; C=bpy.context.collection; random.seed(3)
def mat(n,col,rough=.5,met=0,em=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=met
    if em: b.inputs['Emission Color'].default_value=(*col,1); b.inputs['Emission Strength'].default_value=em
    return m
def mesh(n,v,f,m,smooth=True):
    d=bpy.data.meshes.new(n); d.from_pydata(v,[],f); o=bpy.data.objects.new(n,d); C.objects.link(o); d.materials.append(m)
    if smooth: d.polygons.foreach_set('use_smooth',[True]*len(d.polygons))
    return o
def area(loc,to,size,e):
    l=bpy.data.lights.new('a','AREA'); l.size=size; l.energy=e; o=bpy.data.objects.new('a',l); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); C.objects.link(o); return o
def cam(loc,to,lens,roll=0):
    c=bpy.data.cameras.new('c'); c.lens=lens; o=bpy.data.objects.new('c',c); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); C.objects.link(o); S.camera=o; return o
def coin(x,y,z,r,rx,ry,m):
    bpy.ops.mesh.primitive_cylinder_add(vertices=28,radius=r,depth=r*.16,location=(x,y,z),rotation=(rx,ry,random.random()*6)); o=bpy.context.object; o.data.materials.append(m); b=o.modifiers.new('b','BEVEL'); b.width=r*.05
    bpy.ops.mesh.primitive_torus_add(major_radius=r*.78,minor_radius=r*.04,major_segments=24,minor_segments=6,location=(0,0,r*.08)); t=bpy.context.object; t.parent=o; t.data.materials.append(m)
S.world=bpy.data.worlds.new('w'); S.world.use_nodes=True; S.world.node_tree.nodes['Background'].inputs[0].default_value=(.5,.5,.5,1); S.world.node_tree.nodes['Background'].inputs[1].default_value=.12
upd=lambda f:None
if what=='chest':
    bpy.ops.import_scene.gltf(filepath='/root/vt/assets/treasure_chest/treasure_chest_2k.gltf'); lid=bpy.data.objects['treasure_chest_lid']; lock=bpy.data.objects['treasure_chest_lock']; lid.rotation_mode='XYZ'
    lock.parent=lid; lock.matrix_parent_inverse=lid.matrix_world.inverted()
    gm=mat('coin',(.7,.7,.7),.35,.6); fl=mat('floor',(.16,.16,.16),.9)
    mesh('fl',[(-6,-6,0),(6,-6,0),(6,6,0),(-6,6,0)],[(0,1,2,3)],fl)
    for i in range(190):
        a=random.random()*6.28; r=.62+random.random()**1.5*1.6; x,y=math.cos(a)*r*1.1,math.sin(a)*r
        if abs(x)<.52 and abs(y)<.32: continue
        coin(x,y,.012+random.random()*.05,.055,random.uniform(-.35,.35),random.uniform(-.35,.35),gm)
    area((-2.2,-2.4,2.6),(0,0,.3),.6,150); area((2.5,1.5,1.5),(0,0,.3),.4,60)
    gl=bpy.data.lights.new('g','POINT'); gl.energy=0; gl.shadow_soft_size=.12; go=bpy.data.objects.new('g',gl); go.location=(0,0,.3); C.objects.link(go)
    cam((.55,-2.05,.92),(0,.04,.40),44)
    def upd(f):
        u=f/24; e=0 if u<=0 else 1 if u>=1 else u*u*(3-2*u); lid.rotation_euler[0]=math.radians(-112*e)+.0; gl.energy=22*min(1,u*3)
elif what=='helm':
    st=mat('steel',(.42,.42,.42),.32,.8); dk=mat('dark',(.0,.0,.0),1); red=mat('red',(1,0,0),1)
    N=96;K=70;v=[];f=[];
    def prof(t):   # t 0 bottom..1 top -> (z, r)
        z=-1.15+2.35*t; r=(.80+.10*math.sin(min(1,t/.35)*1.57)) if t<.62 else .90*math.sqrt(max(0,1-((t-.62)/.38)**2.25)); return z,r+(.07*max(0,1-t/.05))
    def pt(a,t):
        z,r=prof(t); front=max(0,math.cos(a))   # a=0 faces -y
        rr=r*(1+.20*front**6*(1 if t<.62 else max(0,1-(t-.62)/.38)))+.025*math.exp(-(a/.05)**2)*(r>.05)
        return Vector((math.sin(a)*rr*.88,-math.cos(a)*rr,z))
    for i in range(K+1):
        for j in range(N): a=(j/N)*2*math.pi; a=a-2*math.pi if a>math.pi else a; v.append(pt(a,i/K))
    for i in range(K):
        for j in range(N): f.append((i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j))
    HM=mesh('helm',v,f,st)
    P=bpy.data.objects.new('P',None); C.objects.link(P); HM.parent=P
    def band(a0,a1,t0,t1,off,m,n=40):
        vv=[];ff=[]
        for i in range(n+1):
            a=a0+(a1-a0)*i/n
            for t in(t0,t1):
                p=pt(a,t); q=Vector((p.x,p.y,0)).normalized(); vv+= [p+q*off,p-q*.05]
        for i in range(n): b=i*4; ff+=[(b,b+4,b+6,b+2),(b,b+1,b+5,b+4),(b+2,b+6,b+7,b+3)]
        ff+=[(0,2,3,1),(n*4,n*4+1,n*4+3,n*4+2)]; o=mesh('band',vv,ff,m,False); o.parent=P; return o
    band(-.98,.98,.545,.578,.012,dk)                  # eye slit
    band(-1.12,1.12,.585,.625,.05,st); band(-1.12,1.12,.50,.538,.05,st)   # brow and cheek bars
    band(-3.14,3.14,.0,.035,.035,st,80)
    for s in(-1,1):
        for r in range(4):
            for c in range(3):
                p=pt(s*(.28+.17*c),.40-.055*r); bpy.ops.mesh.primitive_uv_sphere_add(radius=.024,location=p,segments=12,ring_count=8); o=bpy.context.object; o.data.materials.append(dk); o.parent=P
        for a in(.25,.55,.85,1.05):
            for t in(.605,.519): p=pt(s*a,t); q=Vector((p.x,p.y,0)).normalized(); bpy.ops.mesh.primitive_uv_sphere_add(radius=.022,location=p+q*.05,segments=12,ring_count=8); o=bpy.context.object; o.data.materials.append(st); o.parent=P
    bpy.ops.mesh.primitive_cylinder_add(radius=1.0,depth=1.2,location=(0,0,-1.5)); bpy.context.object.data.materials.append(red)
    # scarf: fat wrapped folds
    for k in range(5):
        vv=[];ff=[];n=120;m2=14;R=.98+.13*k-.02*k*k;zc=-.98-.15*k; ph=random.random()*6
        for i in range(n):
            a=i/n*2*math.pi; w=.055*math.sin(3*a+ph)+.04*math.sin(7*a+ph*2); rr=.17+.03*math.sin(5*a+ph)
            for j in range(m2): b=j/m2*2*math.pi; cr=rr*(1+.10*math.sin(6*b+4*a)); vv.append(((R+w+cr*math.cos(b))*math.sin(a),-(R+w+cr*math.cos(b))*math.cos(a),zc+w*1.2+.10*math.cos(a-ph)+cr*.8*math.sin(b)))
        for i in range(n):
            for j in range(m2): ff.append((i*m2+j,((i+1)%n)*m2+j,((i+1)%n)*m2+(j+1)%m2,i*m2+(j+1)%m2))
        mesh('sc',vv,ff,red)
    area((-3,-3.2,3),(0,0,0),.5,230); area((3.2,.6,1.2),(0,0,0),.4,300); cam((.9,-5.0,.15),(0,0,-.12),50)
    def upd(f): P.rotation_euler=(math.radians(9)*f/12,0,0)   # nods down to look at the note
elif what=='sword':
    bpy.ops.import_scene.gltf(filepath='/root/vt/assets/antique_estoc/antique_estoc_2k.gltf'); o=bpy.data.objects['antique_estoc']; print('bbox',[tuple(round(c,2) for c in b) for b in o.bound_box])
    area((-1.5,-1,2),(0,0,0),.4,60); area((1.5,1,1.2),(0,0,0),.3,40); c=cam((0,0,3),(0,0,0),50); c.data.type='ORTHO'; c.data.ortho_scale=1.6; c.rotation_euler=(0,0,math.pi/2)
S.render.engine='CYCLES'; S.cycles.samples=sp; S.cycles.use_denoising=True; S.cycles.max_bounces=3; S.render.resolution_x=W; S.render.resolution_y=H; S.render.film_transparent=True; S.view_settings.view_transform='Standard'
S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGBA'
for f in range(f0,f1,step):
    upd(f); S.render.filepath=f'{O}{what}_{f:03d}.png'; bpy.ops.render.render(write_still=True); print('frame',f,flush=True)

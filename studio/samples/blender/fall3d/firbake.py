# snowy firs as cards: the Poly Haven fir with white laid on everything that faces up -> web/para3d/tex/firs.png (3 views, 512x1024 each)
import bpy,math,glob,numpy as np
from mathutils import Vector
bpy.ops.wm.read_homefile(use_empty=True); bpy.ops.import_scene.gltf(filepath=glob.glob('/root/vt/assets/fir_sapling_medium/*.gltf')[0]); sc=bpy.context.scene; ms=[o for o in sc.objects if o.type=='MESH']
for o in ms: print(o.name,len(o.data.polygons),[round(v,2) for v in o.dimensions])
o0=max(ms,key=lambda o:o.dimensions.z)
for m in {s.material for o in ms for s in o.material_slots}:
    nt=m.node_tree; b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'); s=b.inputs['Base Color']; old=s.links[0].from_socket if s.links else None
    g=nt.nodes.new('ShaderNodeNewGeometry'); x=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(g.outputs['Normal'],x.inputs[0]); ab=nt.nodes.new('ShaderNodeMath'); ab.operation='ABSOLUTE'; nt.links.new(x.outputs[2],ab.inputs[0]); ns=nt.nodes.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=7; ad=nt.nodes.new('ShaderNodeMath'); ad.operation='ADD'; nt.links.new(ab.outputs[0],ad.inputs[0]); nt.links.new(ns.outputs[0],ad.inputs[1]); r=nt.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value=.95; r.inputs[2].default_value=1.2; nt.links.new(ad.outputs[0],r.inputs[0]); mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; nt.links.new(r.outputs[0],mx.inputs[0]); 
    if old: nt.links.new(old,mx.inputs[6])
    mx.inputs[7].default_value=(.93,.95,1,1); nt.links.new(mx.outputs[2],s)
cd=bpy.data.cameras.new('c'); cd.type='ORTHO'; cam=bpy.data.objects.new('c',cd); sc.collection.objects.link(cam); sc.camera=cam
wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; wd.node_tree.nodes['Background'].inputs[0].default_value=(.72,.84,1,1); wd.node_tree.nodes['Background'].inputs[1].default_value=.9
l=bpy.data.lights.new('s','SUN'); l.energy=3.4; l.angle=.05; lo_=bpy.data.objects.new('s',l); lo_.rotation_euler=(math.radians(42),0,math.radians(25)); sc.collection.objects.link(lo_)
r=sc.render; r.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.use_denoising=True; r.film_transparent=True; r.resolution_x=512; r.resolution_y=1024; sc.view_settings.view_transform='Standard'; r.image_settings.color_mode='RGBA'
from PIL import Image
im=Image.new('RGBA',(1536,1024)); tr=sorted(ms,key=lambda o:-o.dimensions.z)[:3]
for i in range(3):
    t=tr[i%len(tr)]
    for o in ms: o.hide_render=o is not t
    V=np.array([t.matrix_world@Vector(c) for c in t.bound_box]); lo,hi=V.min(0),V.max(0); c=(lo+hi)/2; S=max(hi[2]-lo[2],2*max(hi[0]-lo[0],hi[1]-lo[1]))*1.02; cd.ortho_scale=S; a=i*2.1+.3; cam.location=(c[0]+math.sin(a)*60,c[1]-math.cos(a)*60,lo[2]+S/2); cam.rotation_euler=(math.pi/2,0,a); r.filepath=f'/root/vt/fall/w/fir{i}.png'; bpy.ops.render.render(write_still=True); im.paste(Image.open(r.filepath).convert('RGBA'),(i*512,0))
a=np.array(im); q=a[...,3]>0; a[~q]=(70,84,80,0); Image.fromarray(a).save('/home/claude/claudes-choice/studio/samples/web/para3d/tex/firs.png'); b=Image.new('RGB',im.size,(120,150,190)); b.paste(im,(0,0),im); b.save('/tmp/ck/firs.jpg')

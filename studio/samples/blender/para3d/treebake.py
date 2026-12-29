import bpy,math,numpy as np
from mathutils import Vector
bpy.ops.wm.read_homefile(use_empty=True); bpy.ops.import_scene.gltf(filepath='/root/vt/assets/tree_small_02/tree_small_02_1k.gltf'); sc=bpy.context.scene
V=np.array([o.matrix_world@Vector(c) for o in sc.objects if o.type=='MESH' for c in o.bound_box]); lo,hi=V.min(0),V.max(0); h=hi[2]-lo[2]; w=max(hi[0]-lo[0],hi[1]-lo[1]); c=(lo+hi)/2; print('size',hi-lo)
cd=bpy.data.cameras.new('c'); cd.type='ORTHO'; S=max(h,w)*1.02; cd.ortho_scale=S; cam=bpy.data.objects.new('c',cd); sc.collection.objects.link(cam); sc.camera=cam
wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; wd.node_tree.nodes['Background'].inputs[0].default_value=(.75,.85,1,1); wd.node_tree.nodes['Background'].inputs[1].default_value=.9
l=bpy.data.lights.new('s','SUN'); l.energy=3.2; l.angle=.05; lo_=bpy.data.objects.new('s',l); lo_.rotation_euler=(math.radians(42),0,math.radians(25)); sc.collection.objects.link(lo_)
r=sc.render; r.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.use_denoising=True; r.film_transparent=True; r.resolution_x=r.resolution_y=512; sc.view_settings.view_transform='Standard'; r.image_settings.color_mode='RGBA'
for i in range(3):
    a=i*2.1; cam.location=c+np.array([math.sin(a)*60,-math.cos(a)*60,0]); cam.rotation_euler=(math.pi/2,0,a); cam.location.z=lo[2]+S/2; r.filepath=f'/root/vt/para/w/tree{i}.png'; bpy.ops.render.render(write_still=True)
from PIL import Image
im=Image.new('RGBA',(1536,512))
for i in range(3): im.paste(Image.open(f'/root/vt/para/w/tree{i}.png').convert('RGBA'),(i*512,0))
a=np.array(im); q=a[...,3]>0; a[~q]=(52,70,30,0); Image.fromarray(a).save('/home/claude/claudes-choice/studio/samples/web/para3d/tex/trees.png'); print('S',S)

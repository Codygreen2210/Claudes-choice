# kit.blend: the car (CC BY 4.0, Khronos "Car Concept", from Unity Fan's CC0 model; logos taken off), the driver, two firs. textures packed
import bpy,math,sys
from mathutils import Vector,Matrix
bpy.ops.wm.open_mainfile(filepath='/root/vt/brk/man.blend')
man=[o for o in bpy.data.objects]; 
for o in man: o['kit']='man'
bpy.ops.import_scene.gltf(filepath='/root/vt/brk/get/CarConcept.glb'); car=[o for o in bpy.data.objects if 'kit' not in o]
for o in car: o['kit']='car'
D=bpy.data
for n in('InteriorSteeringEmblem','License Plate'): D.objects.remove(D.objects[n])
for n in('L','R'):
    for a in('Front','Rear'):
        e=D.objects[f'Wheel{a}{n}']; e.rotation_mode='XYZ'; e.rotation_euler=(0,0,0)
bpy.context.view_layer.update()
# plain rubber side walls: paint the logos out of the tire image
im=next(i for i in D.images if i.name.startswith('Image_10')); import numpy as np
px=np.empty(len(im.pixels),np.float32); im.pixels.foreach_get(px); q=px.reshape(-1,4); base=np.median(q[:,:3],0); q[:,:3]=base; im.pixels.foreach_set(q.ravel()); im.pack()
for m in list(D.materials):
    if m.name.endswith(('Graphite','Pearl')) or m.name=='License': 
        if m.users==0: D.materials.remove(m)
used={}
for m in D.materials:
    for nd in(m.node_tree.nodes if m.node_tree else []):
        if nd.type=='TEX_IMAGE' and nd.image and nd.image.name.startswith('Image_3'): used.setdefault(m.name,[]).append((nd.label,[l.to_socket.name for l in nd.outputs[0].links]))
print('logo image used by',used)
# dye the shirt the channel's green, paint the logo off (jeans untouched)
import cv2
for i in D.images:
    if 'casualsuit06_diffuse' in i.name or i.name.startswith('male_casualsuit06_diff'):
        w_,h_=i.size; p=np.empty(w_*h_*4,np.float32); i.pixels.foreach_get(p); p=p.reshape(h_,w_,4)[::-1].copy(); im8=(p[...,2::-1]*255).astype(np.uint8); hsv=cv2.cvtColor(im8,cv2.COLOR_BGR2HSV); H_=int(h_*.43); top=np.zeros((h_,w_),bool); top[:H_]=1
        m8=cv2.dilate((((hsv[...,1]>50)|(hsv[...,2]<175))&top).astype(np.uint8)*255,np.ones((9,9),np.uint8)); n_,lab,st,_=cv2.connectedComponentsWithStats(m8); keep=np.zeros_like(m8)
        for c in range(1,n_):
            if st[c][4]>400 and st[c][3]<h_*.12 and st[c][2]<w_*.3: keep[lab==c]=255
        f=cv2.inpaint(im8,keep,9,cv2.INPAINT_TELEA).astype(np.float32)/255; sh=np.clip(f.mean(2,keepdims=True)*np.array([.36,.62,.10])*1.2,0,1); t=np.zeros((h_,w_,1),np.float32); t[:H_]=1; f=f*(1-t)+sh*t; p[...,:3]=f[...,::-1]; i.pixels.foreach_set(p[::-1].ravel().astype(np.float32)); i.pack(); print('dye',i.name)
bpy.ops.import_scene.gltf(filepath='/root/vt/assets/fir_sapling_medium/fir_sapling_medium_1k.gltf')
for o in [o for o in D.objects if 'kit' not in o]:
    if o.type!='MESH' or '_a_' in o.name: D.objects.remove(o); continue
    o['kit']='tree'; md=o.modifiers.new('d','DECIMATE'); md.ratio=.30; bpy.context.view_layer.objects.active=o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.ops.object.modifier_apply(modifier='d'); print(o.name,len(o.data.polygons)); o.matrix_world=Matrix(); 
bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath='/root/vt/brk/kit.blend',compress=True)
# seat profile
from mathutils.bvhtree import BVHTree
dg=bpy.context.evaluated_depsgraph_get()
P=[];F=[]
for o in D.objects:
    if o.name.startswith(('InteriorSeats','InteriorFloor')):
        b=len(P); P+=[o.matrix_world@v.co for v in o.data.vertices]; F+=[tuple(b+i for i in p.vertices) for p in o.data.polygons]
t=BVHTree.FromPolygons(P,F)
for y in np.arange(-1.7,.8,.1): h=t.ray_cast(Vector((0.02,y,1.10)),Vector((0,0,-1))); print(round(y,2),h[0] and round(h[0].z,3),end=' | ')
for n in('InteriorPedalBrake','InteriorPedalAccel','InteriorSteeringWheel01','InteriorSteeringWheel02'):
    o=D.objects[n]; c=[o.matrix_world@v.co for v in o.data.vertices]; print(n,[round(min(p[i] for p in c),3) for i in range(3)],[round(max(p[i] for p in c),3) for i in range(3)])
r=D.objects['Human.rig']; print(r.matrix_world.translation,[ (b,[round(v,3) for v in r.data.bones[b].head_local]) for b in('spine05','upperleg01.L','lowerleg01.L','foot.L','toe1-1.L','clavicle.L','upperarm01.L','lowerarm01.L','wrist.L','finger3-1.L','neck01','head')])

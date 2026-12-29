import os,sys,time
os.environ['NORUN']='1'; D0='/home/claude/claudes-choice/studio/samples/blender/brakes/'; sys.path.insert(0,D0); T=float(sys.argv[1]); OUT=sys.argv[2]
sys.argv=['brakes.py','/tmp/ck/bn','0','1']; __file__=D0+'brakes.py'
exec(compile(open(D0+'brakes.py').read(),D0+'brakes.py','exec'),globals())
f=int(round(T*30)); bake(f,f); sc.frame_set(f); still(clock(f/30)); rset(8,.85); bpy.context.view_layer.update()
skip=('smoke','dust')
for m in D.materials:
    nt=m.node_tree
    if not nt: continue
    p=[n for n in nt.nodes if n.type=='BSDF_PRINCIPLED']; o=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL']
    if p and o: 
        src=o[0].inputs['Surface'].links[0].from_node if o[0].inputs['Surface'].links else None
        if src is not p[0]: print('RELINK',m.name,src.type if src else None); nt.links.new(p[0].outputs[0],o[0].inputs['Surface'])
        print('MAT',m.name,p[0].inputs['Base Color'].links[0].from_node.type if p[0].inputs['Base Color'].links else tuple(round(x,3) for x in p[0].inputs['Base Color'].default_value))
    else: print('NOPRIN',m.name)
c=sc.camera; M=c.matrix_world; print('CAM',[list(r) for r in M],c.data.lens,c.data.sensor_width,c.data.sensor_fit,c.data.clip_end)
n=sum(1 for o in sc.objects if o.visible_get() and not o.hide_render); print('objs',n, 'verts',sum(len(o.data.vertices) for o in sc.objects if o.type=='MESH' and not o.hide_render)); print([ (o.name,len(o.data.vertices)) for o in sorted([o for o in sc.objects if o.type=='MESH' and not o.hide_render],key=lambda o:-len(o.data.vertices))[:12]])
for o in sc.objects:
    if o.hide_render: o.hide_viewport=True
t=time.time(); bpy.ops.export_scene.gltf(filepath=OUT,export_format='GLB',use_visible=True,export_apply=True,export_animations=False,export_skins=False,export_morph=False,export_cameras=True,export_lights=False,export_yup=True,export_gpu_instances=True,export_image_format='JPEG',export_image_quality=88); print('exported',time.time()-t,os.path.getsize(OUT)/1e6)

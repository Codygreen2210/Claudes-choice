# times the brakes scene with different engines/settings on whatever machine runs it -> OUT/*.png + BENCH lines
import os,sys,time
os.environ['NORUN']='1'; OUTB=os.path.abspath(sys.argv[1]); MODE=sys.argv[2]; H=os.path.dirname(os.path.abspath(__file__)); D0=os.path.join(H,'..','brakes'); D0=os.path.abspath(D0)+'/'
import bpy
sys.path.insert(0,D0); sys.argv=['brakes.py',OUTB,'0','1']; __file__=D0+'brakes.py'
exec(compile(open(D0+'brakes.py').read(),D0+'brakes.py','exec'),globals())
os.makedirs(OUTB,exist_ok=True)
def go(tag,t,sp,scale,eng='CYCLES',dev='CPU',mb=True,**k):
    f=int(round(t*30)); bake(f,f); sc.frame_set(f); still(clock(f/30)); rset(sp,scale); r=sc.render; r.use_motion_blur=mb
    if eng=='E':
        r.engine='BLENDER_EEVEE'; e=sc.eevee; e.taa_render_samples=sp; e.use_raytracing=k.get('rt',False)
        for a,v in (('motion_blur_steps',1),('use_shadows',True),('shadow_ray_count',1),('shadow_step_count',4)):
            try: setattr(e,a,v)
            except Exception as x: print(a,x)
    else: sc.cycles.device=dev
    r.filepath=f'{OUTB}/{tag}_{f}.png'; t0=time.time()
    try: bpy.ops.render.render(write_still=True); print('BENCH',tag,t,round(time.time()-t0,1),flush=True)
    except Exception as x: print('BENCH',tag,t,'FAILED',x,flush=True)
TT=(1.,16.,26.)
def clean():
    # smoke, dust and glass: real blending instead of dots; then Intel's denoiser on the finished frame
    n=0
    for m in D.materials:
        try:
            nt=m.node_tree; tr=any(x.type in('BSDF_TRANSPARENT','BSDF_GLASS','BSDF_REFRACTION') for x in nt.nodes) or any(x.type=='BSDF_PRINCIPLED' and (x.inputs['Alpha'].is_linked or x.inputs['Alpha'].default_value<1 or x.inputs['Transmission Weight'].default_value>0) for x in nt.nodes)
            leaf=any(k in m.name.lower() for k in ('tree','leaf','twig','branch','fir','pine','needle','grass'))
            print('MAT',m.name,m.surface_render_method,tr,leaf)
            if tr and not leaf: m.surface_render_method='BLENDED'; n+=1
        except Exception as x: print('mat',m.name,x)
    print('BLENDED',n,flush=True)
def dn():
    vl=bpy.context.view_layer; vl.use_pass_normal=True; vl.use_pass_diffuse_color=True
    g=D.node_groups.new('dn','CompositorNodeTree'); g.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor'); r=g.nodes.new('CompositorNodeRLayers'); d=g.nodes.new('CompositorNodeDenoise'); o=g.nodes.new('NodeGroupOutput')
    print('OUTS',[x.name for x in r.outputs if x.enabled],[x.name for x in d.inputs],flush=True)
    g.links.new(r.outputs['Image'],d.inputs['Image']); g.links.new(r.outputs['Normal'],d.inputs['Normal'])
    al=[x for x in r.outputs if x.name in('Diffuse Color','DiffCol')]
    if al: g.links.new(al[0],d.inputs['Albedo'])
    g.links.new(d.outputs[0],o.inputs[0]); sc.compositing_node_group=g; sc.render.use_compositing=True
if 'E' in MODE:
    go('ewarm',1.,4,.2,'E',mb=False)
    try: dn()
    except Exception as x: print('DN FAILED',x,flush=True)
    for t in TT: go('d8',t,8,1.,'E')
    clean()
    for t in TT: go('b8',t,8,1.,'E')
    for t in TT: go('b5',t,5,1.,'E')
    for t in TT: go('b5b',t+1/30,5,1.,'E')
if 'S' in MODE:
    go('swarm',1.,1,.2,'E',mb=False)
    for t in TT: go('soft8s60',t,8,.60,'E')
if 'M' in MODE:
    try:
        p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='METAL'; p.get_devices(); [setattr(d,'use',True) for d in p.devices]; print('DEV',[(d.name,d.type) for d in p.devices],flush=True)
        for t in TT: go('metal14',t,14,.85,dev='GPU')
    except Exception as x: print('METAL FAILED',x,flush=True)
if 'C' in MODE:
    for t in TT: go('cpu14',t,14,.85)

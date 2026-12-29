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
    # only the see-through puffs and panes blend (blending the car's paint breaks it); tree twigs go the other way, which is faster
    for m in D.materials:
        if m.name in('smoke','dust','Glass','tubeglass','bubble'): m.surface_render_method='BLENDED'; m.use_transparency_overlap=True
        if 'twigs' in m.name: m.surface_render_method='DITHERED'
    for m in D.materials:
        if m.name.startswith('Paint 1') and m.node_tree:
            for x in m.node_tree.nodes:
                if x.type=='NORMAL_MAP': print('FLAKE',m.name,x.inputs['Strength'].default_value); x.inputs['Strength'].default_value*=.35
if 'E' in MODE:
    go('ewarm',1.,4,.2,'E',mb=False); clean(); go('ewarm',1.,4,.2,'E',mb=False)
    for t in TT: go('f8',t,8,1.,'E')
    for t in TT: go('f12',t,12,1.,'E')
    for t in TT: go('f8b',t+1/30,8,.85,'E')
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

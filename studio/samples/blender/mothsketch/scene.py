# The Mothman case, Point Pleasant 1966-67: light + depth + normal from Cycles, drawn as chalk or charcoal in ink.py
import os,sys; ROOT=os.environ.get('SWROOT','/root/vt/doc6'); TD=os.path.dirname(os.path.abspath(__file__))
import bpy,math,random,numpy as np,time,json,cv2
from mathutils import Vector,noise,Matrix,Euler
sys.path.insert(0,TD); import ink as IK
VT=bool(os.environ.get('VERT')); RX,RY=(540,960) if VT else (960,540); RS=float(os.environ.get('RS',1)); RX,RY=int(RX*RS),int(RY*RS); SPP=int(os.environ.get('SPP',10)); OUT=ROOT+'/art/'; PX='v_' if VT else ''
shot=sys.argv[1]; FARM=os.environ.get('FARMOUT')
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; C=bpy.context.collection
for f in('base','cast','beast','car','world','extra'): exec(open(f'{TD}/{f}.py').read())
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']
def sky(c,s,sun=0,scol=(1,1,1),rx=-52,rz=24):
    bg.inputs[0].default_value=(*c,1); bg.inputs[1].default_value=s
    if sun: o=lamp('SUN',sun,scol); o.data.angle=.12; o.rotation_euler=(math.radians(rx),0,math.radians(rz)); return o
cam=bpy.data.cameras.new('c'); cam.clip_end=900; cam.clip_start=.02; co=bpy.data.objects.new('c',cam); C.objects.link(co); sc.camera=co; cam.sensor_width=36
def look(p,t,roll=0,lens=35): p=Vector(p); q=(Vector(t)-p).to_track_quat('-Z','Y'); co.location=p; co.rotation_euler=(q.to_matrix()@Matrix.Rotation(roll,3,'Z')).to_euler(); cam.lens=lens
exec(open(TD+'/shots.py').read())
from bpy_extras.object_utils import world_to_camera_view as wc
sc.render.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'; cy.samples=SPP; cy.seed=1; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; cy.denoising_input_passes='RGB_ALBEDO_NORMAL'; cy.denoising_prefilter='FAST'; cy.max_bounces=2; cy.diffuse_bounces=1; cy.glossy_bounces=2; cy.transmission_bounces=0; cy.transparent_max_bounces=2; cy.use_adaptive_sampling=False; cy.sample_clamp_indirect=3; sc.render.threads_mode='FIXED'; sc.render.threads=int(os.environ.get('TH',2)); sc.render.use_persistent_data=True
sc.render.resolution_x=RX; sc.render.resolution_y=RY; sc.render.image_settings.media_type='MULTI_LAYER_IMAGE'; sc.render.image_settings.file_format='OPEN_EXR_MULTILAYER'; sc.render.image_settings.color_depth='16'; vl=bpy.context.view_layer; vl.use_pass_z=True; vl.use_pass_normal=True; vl.use_pass_object_index=True; sc.view_settings.view_transform='Standard'
from exr import rd
WH=(1080,1920) if VT else (1920,1080); tmp=f'/dev/shm/{PX}{shot}_{os.getpid()}.exr'
def drawing(t,k):
    ex=pose(t) or {}; bpy.context.view_layer.update(); pr=lambda q:tuple(wc(sc,co,Vector(q))); L=[]
    for l in ex.get('L',[]):
        p=pr(l[:3]); vis=1.
        if p[2]>0 and l[5]!='fire' and -.1<p[0]<1.1 and -.1<p[1]<1.1:
            d=Vector(l[:3])-co.location; q=d.length; hit,loc,_,_,o,_=sc.ray_cast(bpy.context.evaluated_depsgraph_get(),co.location,d.normalized(),distance=max(.01,q-l[7] if len(l)>7 else q-.6)); vis=0. if hit else 1.
        L.append((*p,l[3],l[4]*vis,l[5],l[6]))
    E=[]
    for x,y,z_,r,v in ex.get('E',[]):
        p=pr((x,y,z_)); q=(Vector((x,y,z_))-co.location)
        if p[2]<=0 or v<.02 or not(-.05<p[0]<1.05 and -.05<p[1]<1.05): continue
        hit=sc.ray_cast(bpy.context.evaluated_depsgraph_get(),co.location,q.normalized(),distance=max(.01,q.length-.12))[0]; E.append((p[0],1-p[1],r/p[2]*cam.lens/36*max(WH),0. if hit else v))
    ex['E']=E
    if ex.get('C'): ex['C']=[(p[0],1-p[1],max(2.6*max(WH)/1920,r/p[2]*cam.lens/36*max(WH)),v,k[0] if k else 'lamp') for p,r,v,k in((pr((x,y,z_)),r,v,k) for x,y,z_,r,v,*k in ex['C']) if p[2]>0]
    if ex.get('D'): D=[]; [D.append((lambda p:(p[0],1-p[1],p[2],r/max(p[2],.1)*cam.lens/36*max(WH),v,t))(pr((x,y,z_)))) for x,y,z_,r,v in ex['D']]; ex['D']=D
    if ex.get('K'): P_=[(lambda p:(p[0],1-p[1]))(pr(q)) for q in ex['K'][0]]; ex['K']=(P_,ex['K'][1]/(Vector(ex['K'][0][0])-co.location).length*cam.lens/36*max(WH))
    [print(q,ex[q],flush=True) for q in('near','seen','gap') if q in ex and not FARM]; ex['L']=L; sc.render.filepath=tmp; bpy.ops.render.render(write_still=True); d=rd(tmp); c=np.clip(d['ViewLayer.Combined'][...,:3].astype(np.float32),0,None); z=d['ViewLayer.Depth.Z'].astype(np.float32); nn=np.dstack([d['ViewLayer.Normal.'+a] for a in 'XYZ']).astype(np.float32); ix=next(d[q] for q in d if 'Index' in q); return IK.draw(shot,c,z,nn,ex,t,k,*WH,ix)
if FARM:          # FARMIDX {slot: [ms, pass]} : one drawing per slot
    TT=[]
    for g,(ms,k) in json.loads(os.environ['FARMIDX'],object_pairs_hook=lambda p:{int(k):v for k,v in p}).items():
        t0=time.time(); cv2.imwrite(f'{FARM}/f_{g:05d}.png',drawing(ms/1000,k),[cv2.IMWRITE_PNG_COMPRESSION,1]); el=time.time()-t0; print('frame',g,PX+shot,ms,round(el,1),flush=True); TT.append(el)
        if len(TT)>=5 and np.mean(TT[1:])>float(os.environ.get('SLOW','45')): print('frame STOP slow machine',round(float(np.mean(TT[1:])),1),flush=True); os._exit(7)
elif __name__=='__main__' and len(sys.argv)>2:     # scene.py SHOT t,t,t OUT.jpg [width]
    T=[]; tw=int(sys.argv[4]) if len(sys.argv)>4 else 960
    for t in sys.argv[2].split(','): t0=time.time(); im=drawing(float(t),int(float(t)*30)); T.append(cv2.resize(im,(tw,int(tw*im.shape[0]/im.shape[1])),interpolation=3)); print(PX+shot,t,round(time.time()-t0,1),flush=True)
    k=min(len(T),4 if VT else 2)
    while len(T)%k: T.append(T[0]*0)
    cv2.imwrite(sys.argv[3],np.vstack([np.hstack(T[i:i+k]) for i in range(0,len(T),k)]),[1,90])

# python3 cube.py OUT F0 F1 --samples N --scale S     (60 frames a second, 600 frames = one perfect loop)
import sys,os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
import numpy as np, math, json, time, argparse
from mathutils import Matrix, Vector, Quaternion
import chor as C
from parts import *
FPS=60; NF=600; sc=SC
# ------------------------------------------------ meshes shared by every block of every size
CASEM,SCRM=case(); SK=skirt(); HAIR=hairline(); BAND=band(); DIAL={}
for n,f in(('sun',dial_sun),('train',dial_train),('calm',dial_calm)): m,d=f(); d['mesh']=join([m]+SK,'dial_'+n); DIAL[n]=d
_rq=np.random.default_rng(21); QT={(i,a,s):int(_rq.integers(4)) for i in range(26) for a in range(3) for s in(-1,1)}
def E_(n,p=None): o=D.objects.new(n,None); link(o); o.parent=p; o.rotation_mode='QUATERNION'; return o
def O_(n,m,p): o=D.objects.new(n,m); link(o); o.parent=p; return o
def spin(o,rate,ph,g):                                 # a steady turn, set once for the whole film: angle = ph + rate*tau
    o.rotation_mode='XYZ'
    for f in(0,NF): o.rotation_euler[2]=ph+rate*(f/FPS-10*g); o.keyframe_insert('rotation_euler',index=2,frame=f)
    fc=curves(o)[0]; fc.extrapolation='LINEAR'
    for k in fc.keyframe_points: k.interpolation='LINEAR'
def curves(o):
    ad=o.animation_data; a=ad.action
    try: return list(a.fcurves)
    except AttributeError: return list(a.layers[0].strips[0].channelbag(ad.action_slot).fcurves)
def swing(o,p,rate,th0,ph,g):                          # carried round on the arm
    o.rotation_mode='XYZ'
class Gen: pass
GENS=[]
for g in range(3):
    G=Gen(); G.g=g; G.root=E_('gen%d'%g); G.b=[]; GENS.append(G)
    for i,cell in enumerate(C.CELLS):
        B=Gen(); kind={1:'sun',2:'train',3:'calm'}[sum(abs(v) for v in cell)]; d=DIAL[kind]; B.e=E_('b%d_%d'%(g,i),G.root); B.case=O_('case%d_%d'%(g,i),CASEM,B.e); B.scr=O_('scr%d_%d'%(g,i),SCRM,B.e); B.f=[]; B.on=None; G.b.append(B)
        for a in range(3):
            for s in(-1,1):
                n=Vector([s if k==a else 0 for k in range(3)]); Q=n.to_track_quat('Z','Y').to_matrix().to_4x4()@Matrix.Rotation(QT[i,a,s]*math.pi/2,4,'Z'); F=Gen(); F.a,F.s=a,s; F.Q=Q
                gl=O_('hair',HAIR,B.e); gl.matrix_local=Q; m=E_('dial',B.e); m.rotation_mode='QUATERNION'; m.matrix_local=Q; F.m=m; bd=O_('band',BAND,m); F.gl=[gl,bd]; gl['glow']=0.; bd['glow']=0.; F.o=[gl,bd,O_('fix',d['mesh'],m)]; w=.55*(1 if (i+a+s)%2 else -1)
                if kind=='sun':
                    S,P_,R=d['S'],d['P'],d['R']; w*=1.15; car=O_('carrier',d['carrier'],m); spin(car,w,0.,g); su=O_('sun',d['sun'],m); spin(su,w*(S+R)/S,math.pi*P_/S,g); F.o+=[car,su]
                    for k in range(3): pl=O_('planet',d['planet'],car); pl.location=(d['d']*math.cos(2*math.pi*k/3),d['d']*math.sin(2*math.pi*k/3),0); th=2*math.pi*k/3; spin(pl,-w*R/P_,th-th*R/P_-math.pi/P_,g); F.o.append(pl)
                if kind=='train':
                    A,B2,C2=d['A'],d['B'],d['C']; w*=.8; pA=0.; pB=d['an']+math.pi-math.pi/B2+(d['an']-pA)*A/B2; pC=d['an2']+math.pi-math.pi/C2+(d['an2']-pB)*B2/C2
                    for q,p,ph,r in((d['ga'],d['pa'],pA,w),(d['gb'],d['pb'],pB,-w*A/B2),(d['gc'],d['pc'],pC,w*A/C2)): o=O_('wheel',q,m); o.location=(p[0],p[1],0); spin(o,r,ph,g); F.o.append(o)
                B.f.append(F)
# ------------------------------------------------ dust that drifts to the middle for ever: every speck has twins 3x further out
_rd=np.random.default_rng(9); DUST=[]; dm=bpy.data.meshes.new('speck'); _b=bmesh.new(); bmesh.ops.create_icosphere(_b,subdivisions=2,radius=1.); _b.to_mesh(dm); _b.free(); DM=mat('speck',(0,0,0),1.,0.,emit=(1.,.72,.42),es=2.2); dm.materials.append(DM)
_c=C.CDIR; _r=np.cross([0,0,1],_c); _r/=np.linalg.norm(_r); _u=np.cross(_c,_r)
for k in range(54):                                    # always behind the machine and off to the side, so none ever crosses its face and the far twins are out of the picture
    q=_rd.uniform(0,2*math.pi); d=_rd.uniform(.08,.42); v=(_r*math.cos(q)+_u*math.sin(q))*math.sqrt(1-d*d)-_c*d; r=3.**_rd.uniform(1.1,2.1); z=.0024*_rd.uniform(.5,1.5)
    for lev in range(-1,3): o=O_('speck',dm,None); o.visible_shadow=False; o.visible_diffuse=False; o.visible_glossy=False; o.rotation_mode='QUATERNION'; DUST.append((o,v*r,z*r,lev))
# ------------------------------------------------ camera, light
cd=C.CDIR; cr=np.cross([0,0,1],cd); cr/=np.linalg.norm(cr); cu=np.cross(cd,cr); DIST=17.
cam=D.cameras.new('cam'); CAM=link(D.objects.new('cam',cam)); CAM.matrix_world=Matrix([[*r_] for r_ in np.c_[np.c_[cr,cu,cd],cd*DIST].tolist()]+[[0,0,0,1]]); cam.sensor_fit='HORIZONTAL'; cam.sensor_width=36; cam.lens=18*DIST/2.55; cam.shift_y=.035; cam.clip_end=500; sc.camera=CAM
cam.dof.use_dof=True; cam.dof.focus_distance=DIST-1.5; cam.dof.aperture_fstop=.60; cam.dof.aperture_blades=0
W_,H_=2048,1024
def env():                                             # a photo studio painted round the cube: big soft boxes with a gradient in each, black in between
    az=(np.arange(W_)+.5)/W_*2*np.pi-np.pi; el=np.pi/2-(np.arange(H_)+.5)/H_*np.pi; A,E=np.meshgrid(az,el); out=np.zeros((H_,W_,3))+np.array([.010,.013,.020])
    def box(a,e,w,h,soft,I,col,gx=0.,gy=0.):           # degrees; a = turn from the camera, to its right
        a0=C.CAM_AZ+math.radians(a); x=(np.cos(E)*np.cos(A),np.cos(E)*np.sin(A),np.sin(E)); e=math.radians(e); c=(math.cos(e)*math.cos(a0),math.cos(e)*math.sin(a0),math.sin(e)); r=(-math.sin(a0),math.cos(a0),0.); u=(-math.sin(e)*math.cos(a0),-math.sin(e)*math.sin(a0),math.cos(e)); d=sum(p*q for p,q in zip(x,c)); X=np.degrees(np.arctan2(sum(p*q for p,q in zip(x,r)),d)); Y=np.degrees(np.arctan2(sum(p*q for p,q in zip(x,u)),d))
        k=1/(1+np.exp(np.clip((np.abs(X)-w)/soft,-40,40)))/(1+np.exp(np.clip((np.abs(Y)-h)/soft,-40,40)))*(d>0); out[:]+= (k*I*np.clip(1+gx*X/w+gy*Y/h,0,3))[...,None]*np.array(col)
    WARM,COOL,WHITE=(1.,.80,.60),(.55,.75,1.),(1.,.97,.93)
    box(-62,40,24,18,4.,6.5,WHITE,.45,.4); box(180,36,44,13,3.5,2.5,COOL,.4,.55); box(100,34,8,22,3.,5.,COOL,0,.3); box(0,84,34,34,8.,2.4,WHITE)
    # the sides of the cube mirror a line 27 degrees below eye level, so that is where the panels hang: cool on the left, warm and lower on the right, thin tubes between them for glints that sweep across as it turns
    box(-64,-25,33,22,6.,3.3,COOL,-.35,.6); box(-6,-28,15,20,7.,1.9,(.80,.88,1.),.2,.6); box(24,-24,1.8,32,.8,9.,WHITE); box(60,-27,22,20,7.,1.35,WARM,.4,.6); box(85,-22,1.5,34,.7,8.,WHITE); box(112,-24,20,24,7.,1.5,WARM,-.3,.6); box(156,-26,15,18,7.,.30,COOL,0,.5); box(-126,-24,18,22,7.,1.6,WARM,.3,.5); box(-101,-22,1.5,32,.7,9.,WHITE)
    return img('studio',out)
w=D.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; N=nt.nodes.new; L=nt.links.new; bg=nt.nodes['Background']; tx=N('ShaderNodeTexEnvironment'); tx.image=env(); L(tx.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=1.
b2=N('ShaderNodeBackground'); tc=N('ShaderNodeTexCoord'); mp=N('ShaderNodeMapping'); mp.inputs['Location'].default_value=(-.5,-.54,0); L(tc.outputs['Window'],mp.inputs[0]); sx=N('ShaderNodeVectorMath'); sx.operation='MULTIPLY'; sx.inputs[1].default_value=(1.0,1.35,0); L(mp.outputs[0],sx.inputs[0]); ln=N('ShaderNodeVectorMath'); ln.operation='LENGTH'; L(sx.outputs[0],ln.inputs[0]); rp=N('ShaderNodeValToRGB'); e=rp.color_ramp.elements; e[0].color=(.030,.044,.062,1); e[1].position=.95; e[1].color=(.0016,.0024,.0042,1); q=e.new(.38); q.color=(.012,.0185,.028,1); rp.color_ramp.interpolation='EASE'; L(ln.outputs['Value'],rp.inputs[0]); L(rp.outputs[0],b2.inputs[0])
lp=N('ShaderNodeLightPath'); mx=N('ShaderNodeMixShader'); L(lp.outputs['Is Camera Ray'],mx.inputs[0]); L(bg.outputs[0],mx.inputs[1]); L(b2.outputs[0],mx.inputs[2]); L(mx.outputs[0],nt.nodes['World Output'].inputs[0])
w.cycles.sampling_method='MANUAL'; w.cycles.sample_map_resolution=2048
def area(a,e,dist,size,P_,col):
    a=C.CAM_AZ+math.radians(a); e=math.radians(e); v=Vector((math.cos(e)*math.cos(a),math.cos(e)*math.sin(a),math.sin(e))); l=D.lights.new('a','AREA'); l.shape='RECTANGLE'; l.size,l.size_y=size; l.energy=P_; l.color=col; o=link(D.objects.new('a',l)); o.location=v*dist; o.rotation_mode='QUATERNION'; o.rotation_quaternion=v.to_track_quat('Z','Y'); return o
KEY=area(-48,46,26,(5,5),5200,(1,.95,.88)); RIM=area(148,30,26,(3,9),4200,(.62,.80,1.)); KEY.visible_glossy=False; RIM.visible_glossy=False
# ------------------------------------------------ pose everything at time t (seconds); key=True writes it into the frame for motion blur
def M4(R,x,s=1.): m=Matrix(np.asarray(R).tolist()).to_4x4(); m.translation=Vector(np.asarray(x).tolist()); return m
def quat(R,o): q=Matrix(np.asarray(R).tolist()).to_quaternion(); q0=o.rotation_quaternion; return q if q.dot(q0)>=0 else -q
def knocked(t):
    v=np.zeros(3); w_=0.
    for G in GENS:
        tau=t-10*G.g
        if tau>-8.6: a,b=C.knock(tau); s=C.scale(tau); v+=C.Rz(C.SPIN*tau)@a*s; w_+=b
    return v,w_
def pose(t,fr=None):
    kv,kw=knocked(t); K=C.Rax(cd,kw)
    for G in GENS:
        tau=t-10*G.g; r=G.root; s=C.scale(tau); r.location=kv; r.rotation_quaternion=quat(K@C.Rz(C.SPIN*tau),r); r.scale=(s,s,s)
        if fr is not None: [r.keyframe_insert(p,frame=fr) for p in('location','rotation_quaternion','scale')]
        for i,B in enumerate(G.b):
            if not B.on: continue
            x,R=C.block(i,tau); B.e.location=x; B.e.rotation_quaternion=quat(R,B.e)
            if fr is not None: B.e.keyframe_insert('location',frame=fr); B.e.keyframe_insert('rotation_quaternion',frame=fr)
            for F in B.f:
                if not F.on: continue
                u=C.face_out(i,F.a,F.s,tau); m=F.Q@Matrix.Translation((0,0,.105*u))@Matrix.Rotation(-u*math.pi/2,4,'Z'); F.m.location=m.to_translation(); q=m.to_quaternion(); F.m.rotation_quaternion=q if q.dot(F.m.rotation_quaternion)>=0 else -q
                if fr is not None and .0<u<1.: F.m.keyframe_insert('location',frame=fr); F.m.keyframe_insert('rotation_quaternion',frame=fr)
    a=C.SPIN*t
    for o,p,z,lev in DUST:
        tau=t-10*lev; s=C.scale(tau); o.location=C.Rax(C.CDIR,.07*tau)@p*s; o.scale=(z*s,)*3
        if fr is not None: o.keyframe_insert('location',frame=fr)
def wipe():                                            # drop the last frame's keys (the steady wheels keep theirs)
    for G in GENS:
        G.root.animation_data_clear()
        for B in G.b:
            B.e.animation_data_clear(); [F.m.animation_data_clear() for F in B.f]
    for o,*_ in DUST: o.animation_data_clear()
DEP={i:C.born(i) for i in range(26)}
def cull(t):                                           # what can be left out: blocks not yet here, whole cubes sealed inside the next one, dials pressed against a neighbour
    for G in GENS:
        tau=t-10*G.g; sealed=tau-10>C.DOCK[-1]+.10
        for i,B in enumerate(G.b):
            on=(not sealed) and tau>DEP[i]-.02; still=on and tau>C.DT[i]+.02 and not C.twisting(tau)
            if on!=B.on: B.on=on; B.case.hide_render=B.scr.hide_render=not on
            if on: x,R=C.block(i,tau)
            for F in B.f:
                f=on
                if still:
                    n=np.zeros(3); n[F.a]=F.s; nb=np.round(x+R@n); 
                    if np.abs(nb).max()<=1.01: j=next((k for k in range(26) if np.abs(C.block(k,tau)[0]-nb).max()<.01),None) if np.abs(nb).sum()>0 else -1; f=not(j==-1 or (j is not None))
                F.on=f
                for o in F.o: o.hide_render=not f
                if f:
                    v=float(C.flash(i,tau))
                    for q,k_ in zip(F.gl,(.45,1.)): q['glow']=v*k_; q.update_tag()
        
def ready(f): t=f/FPS; cull(t); wipe(); [pose(t+d/FPS,f+d) for d in(-.5,0,.5)]; sc.frame_set(f)
def rset(spp,scale):
    r=sc.render; r.engine='CYCLES'; r.resolution_x,r.resolution_y=1080,1920; r.resolution_percentage=int(round(scale*100)); r.fps=FPS; c=sc.cycles; c.device='CPU'; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=float(os.environ.get("ATH",.014)); c.adaptive_min_samples=max(16,spp//4); c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.denoising_prefilter='ACCURATE'; c.max_bounces=7; c.glossy_bounces=5; c.diffuse_bounces=3; c.transmission_bounces=6; c.sample_clamp_indirect=6; c.sample_clamp_direct=0; c.blur_glossy=.4; c.caustics_refractive=False; c.caustics_reflective=False
    r.use_motion_blur=True; r.motion_blur_shutter=.5; r.use_persistent_data=True; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.15; r.image_settings.file_format='PNG'; r.image_settings.color_depth='16'; r.image_settings.color_mode='RGB'; r.image_settings.compression=30; c.seed=0; c.use_animated_seed=True
if __name__=='__main__' and not os.environ.get('NORUN'):
    ap=argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('f0',type=int); ap.add_argument('f1',type=int); ap.add_argument('--samples',type=int,default=64); ap.add_argument('--scale',type=float,default=1.); A=ap.parse_args(); rset(A.samples,A.scale); os.makedirs(A.out,exist_ok=True)
    LS=json.load(open(os.path.join(HERE,os.environ['LIST']))) if os.environ.get('LIST') else None
    for k in range(A.f0,A.f1):
        f=LS[k] if LS else k; t0=time.time(); ready(f); t1=time.time(); sc.render.filepath=os.path.join(A.out,'f_%05d.png'%k); bpy.ops.render.render(write_still=True); print('frame',f,round(time.time()-t0,1),'s  set-up',round(t1-t0,1),flush=True)

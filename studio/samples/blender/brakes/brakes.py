# "What Happens If Your Brakes Fail Going Downhill?" one continuous shot. OUT F0 F1 --samples N --scale S  (farm) or TEST=... for stills
import bpy,sys,os,math,random,json,time,numpy as np,bmesh
from mathutils import Vector,Matrix,Quaternion,Euler,noise
T00=time.time(); ARG=sys.argv[1:]; TD=os.path.dirname(os.path.abspath(__file__)); LOC=os.path.isdir('/root/vt/brk/ast'); AST='/root/vt/brk/ast' if LOC else TD+'/ast'; KIT='/root/vt/brk/kit.blend' if LOC else TD+'/kit.blend'; FONT=AST+'/Inter-Black.otf'; TMP='/tmp'
opt=lambda n,d:type(d)(ARG[ARG.index(n)+1]) if n in ARG else d
bpy.ops.wm.open_mainfile(filepath=KIT); D=bpy.data; sc=bpy.context.scene; C=sc.collection; sc.render.fps=30
exec(open(TD+'/base.py').read())
E_=json.load(open(TD+'/times.json')); TOTAL=E_['total']; NF=int(round(TOTAL*30))
def light():
    w=D.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; bg=nt.nodes['Background']; e=nt.nodes.new('ShaderNodeTexEnvironment'); import glob; e.image=D.images.load(glob.glob(AST+'/pizzo_pernice/*.hdr')[0]); m=nt.nodes.new('ShaderNodeMapping'); m.inputs['Rotation'].default_value=(0,0,math.radians(SKYROT)); t=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(t.outputs['Generated'],m.inputs[0]); nt.links.new(m.outputs[0],e.inputs[0]); nt.links.new(e.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=SKYS
SKYROT=float(os.environ.get('SKYROT',121)); SKYS=float(os.environ.get('SKYS',1.0)); light()
SUN=lamp('SUN',float(os.environ.get('SUN',4.5)),(1,.94,.84)); SUN.data.angle=.012; aimat(SUN,(0,0,0),(-.54,-.23,-.81))
exec(open(TD+'/world.py').read()); print('world',round(time.time()-T00,1),flush=True)
exec(open(TD+'/car.py').read()); exec(open(TD+'/man.py').read()); exec(open(TD+'/drive.py').read()); exec(open(TD+'/fx.py').read()); exec(open(TD+'/story.py').read())

# T=26.6 BOX=x0,x1,y0,y1 (0..1 from bottom left) S=.9 OUT=  one crop at higher res
import os,sys; os.environ['NORUN']='1'; os.chdir('/home/claude/claudes-choice/studio/samples/blender/brakes'); __file__=os.path.abspath('brakes.py'); sys.argv=['x']; exec(open('brakes.py').read())
rset(12,float(os.environ.get('S','.9'))); r=sc.render; r.use_border=True; r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=[float(x) for x in os.environ['BOX'].split(',')]
for i,t in enumerate(float(x) for x in os.environ['T'].split(',')):
    f=int(round(t*30)); bake(f,f); sc.frame_set(f); still(clock(f/30)); r.filepath=f'/root/vt/brk/w/{os.environ.get("OUT","c")}{i}.png'; bpy.ops.render.render(write_still=True)

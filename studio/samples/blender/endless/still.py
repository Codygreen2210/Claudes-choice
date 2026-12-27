# T=0,3 S=.5 SPP=24 [BOX=x0,x1,y0,y1] OUT=a   quick pictures -> /root/vt/cube/w/OUTn.png
import os,sys; os.environ['NORUN']='1'; exec(open('cube.py').read())
rset(int(os.environ.get('SPP',24)),float(os.environ.get('S',.4))); sc.cycles.adaptive_threshold=.03; r=sc.render; r.image_settings.color_depth='8'
if os.environ.get('BOX'): r.use_border=True; r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=[float(x) for x in os.environ['BOX'].split(',')]
for i,t in enumerate(float(x) for x in os.environ['T'].split(',')): t0=time.time(); ready(int(round(t*60))); t1=time.time(); r.filepath=f'/root/vt/cube/w/{os.environ.get("OUT","a")}{i}.png'; bpy.ops.render.render(write_still=True); print('t',t,'setup',round(t1-t0,1),'render',round(time.time()-t1,1),flush=True)

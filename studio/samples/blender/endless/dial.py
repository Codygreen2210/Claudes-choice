# each dial straight on, big: SPP=64 python3 dial.py -> w/dial0..2.png
import os; os.environ['NORUN']='1'; exec(open('cube.py').read())
rset(int(os.environ.get('SPP',64)),.38); r=sc.render; r.resolution_x=r.resolution_y=1800; r.image_settings.color_depth='8'; cam.shift_y=0; cam.dof.use_dof=False; cam.lens=18*17/.56
for q,i in enumerate(((1,1,1),(1,0,0))):
    k=C.CELLS.index(i); f=int(5.2*60); ready(f); B=GENS[0].b[k]; s=C.scale(5.2)
    ready(0); F=[F for F in B.f if (F.a,F.s)==(0,1)][0]; M=np.array(F.m.matrix_world); n=M[:3,2]/np.linalg.norm(M[:3,2]); u=M[:3,1]/np.linalg.norm(M[:3,1]); d=n+.28*u+.18*np.cross(u,n); d/=np.linalg.norm(d); z=d; x=np.cross(u,z); x/=np.linalg.norm(x); y=np.cross(z,x); p=M[:3,3]+n*.45+z*17
    CAM.matrix_world=Matrix([[*row] for row in np.c_[x,y,z,p].tolist()]+[[0,0,0,1]]); r.filepath=f'/root/vt/cube/w/dial{q}.png'; bpy.ops.render.render(write_still=True)

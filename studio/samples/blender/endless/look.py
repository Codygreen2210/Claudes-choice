import sys; sys.path.insert(0,'.'); import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
import time; t=time.time(); from parts import *
c=case(); print('case',len(c.polygons),[round(v,3) for v in np.ptp(np.array([v.co for v in c.vertices]),axis=0)])
for f in(dial_sun,dial_train,dial_calm): m,d=f(); z=np.array([v.co for v in m.vertices]); print(f.__name__,len(m.polygons),'z',z[:,2].min().round(3),z[:,2].max().round(3),'r',np.hypot(z[:,0],z[:,1]).max().round(3),{k:(len(v.polygons),round(max(q.co.z for q in v.vertices),3)) for k,v in d.items() if isinstance(v,bpy.types.Mesh)})
print(round(time.time()-t,1),'s')

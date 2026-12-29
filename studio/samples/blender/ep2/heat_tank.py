# does the tank ever pass through a floor, joist, ceiling or roof that is not open there?   python3 heat_tank.py      (must say: through something solid 0)
import sys; sys.argv=['x','--fit']; exec(open('/home/claude/claudes-choice/studio/samples/blender/ep2/heat.py').read().split('# ---------- the man')[0])
from mathutils import Euler
P=[(.268*math.cos(a),.268*math.sin(a),z) for a in np.arange(0,6.28,.2) for z in np.arange(0,1.41,.04)]+[(0,0,1.42)]
P+=[(-.36+dx,dy,z) for dx in(-.03,.03) for dy in(-.03,.03) for z in np.arange(.28,1.29,.04)]+[(-.45,dy,1.265) for dy in(-.05,.05)]+[(.262+dx,-.11+dy,z) for dx in(0,.055) for dy in(-.07,.07) for z in np.arange(.3,.96,.04)]
P=np.array(P); QX=HX-.06; an=math.atan2(4.75-2.55,3.75); bad=0; near=9
print('launch opens floor / ceiling / roof at',T_B2,T_C2,T_R2)
for i in range(int(48.95*30)):
    t=i/30; s=sec(t)
    if s not in(0,1,3): continue
    q=tank(t); Rm=np.array((Matrix.Rotation(q[4],3,'Y')@Matrix.Rotation(q[3],3,'X'))); W=P@Rm.T+np.array(q[:3]); xy=np.hypot(W[:,0]-QX,W[:,1]-HY); inh=(abs(W[:,0])<4.75)&(W[:,1]>-2.9)&(W[:,1]<3.9)
    oF=(s==0 and t>=T_A) or (s==1 and t>=T_B2) or (s==3 and t>=T_S); oC=(s==0 and t>=5.599) or (s==1 and t>=T_C2) or (s==3 and t>=T_S); oR=(s==0 and t>=T_ROOF-1e-6) or (s==1 and t>=T_R2) or (s==3 and t>=T_S-1e-6)
    zr=4.75-abs(W[:,1]-.25)*math.tan(an)
    for n,m,o,r in(('floor',(W[:,2]<FZ)&(W[:,2]>FZ-.29),oF,.465),('ceiling',(W[:,2]>2.62)&(W[:,2]<2.72),oC,.465),('roof',(W[:,2]>zr)&(W[:,2]<zr+.12),oR,.47)):
        m=m&inh; x=m&((xy>r) if o else True)
        if m.any() and o: near=min(near,r-xy[m].max())
        if x.any(): bad+=1; print('  ',round(t,3),n,'open' if o else 'SHUT',int(x.sum()),round(float(xy[x].max()),3))
print('through something solid',bad,'| closest gap to a hole edge',round(near*1000),'mm')

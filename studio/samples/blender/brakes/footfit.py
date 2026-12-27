# puts the left shoe flat on the brake pad: the sole's plane on the pad's plane, no triangle of one inside the other, ball of the foot in the middle of the pad
import os,sys; os.environ['NORUN']='1'; __file__=os.path.abspath('brakes.py'); sys.argv=['x']
src=open('brakes.py').read(); exec(src)
for o in(ROOT,CAR): o.location=(0,0,0)
ROOT.rotation_quaternion=(1,0,0,0); CAR.rotation_euler=(0,0,0); PED.rotation_euler=(0,0,0); bpy.context.view_layer.update()
o=CO['InteriorPedalBrake']; P=np.array([list(o.matrix_world@v.co) for v in o.data.vertices]); PF=[tuple(p.vertices) for p in o.data.polygons]; arm=CO['InteriorPedalBrakeArm']; PA=[arm.matrix_world@v.co for v in arm.data.vertices]; PAF=[tuple(p.vertices) for p in arm.data.polygons]
c=(P.max(0)+P.min(0))/2; mid=P[np.abs(P[:,0]-c[0])<.05]; U,S_,Vt=np.linalg.svd(mid-mid.mean(0)); print('pad size',np.ptp(P,axis=0).round(3),'axes',Vt.round(2).tolist(),S_.round(3)); n=Vt[2]; n=n if n[1]>0 else -n; n[0]=0; n/=np.linalg.norm(n); u=np.cross(n,[1,0,0]); u=u if u[2]>0 else -u; print('pad normal',n.round(2),'up the pad',u.round(2))
SH=D.objects['Human.shoes05']; V=np.array([v.co for v in SH.data.vertices]); left=V[:,0]>0; SF=[tuple(p.vertices) for p in SH.data.polygons if left[p.vertices[0]]]; an=np.array(REST_['foot.L'].translation); L=V[left]; print('shoe rest',L.min(0).round(3),L.max(0).round(3),'ankle',an.round(3))
yb=L[:,1].min()+.47*np.ptp(L[:,1]); band=L[np.abs(L[:,1]-yb)<.02]; ball=np.array([(band[:,0].max()+band[:,0].min())/2,yb,L[:,2].min()]); R=np.stack([-np.cross(u,n),-u,n],1); print('det',np.linalg.det(R).round(3))
# the shoe points a little outward at rest: turn it square to the pad
tip=L[L[:,1]<L[:,1].min()+.02].mean(0); heel=L[L[:,1]>L[:,1].max()-.02].mean(0); a_=math.atan2(tip[0]-heel[0],-(tip[1]-heel[1])); Z=np.array(Matrix.Rotation(-a_*1.0*0+a_*0-a_,3,'Z')); t2=Z@(tip-heel); Z=Z if abs(t2[0])<abs((Z.T@(tip-heel))[0]) else Z.T; R=R@Z; print('shoe turned',round(math.degrees(a_),1))
TB=BVHTree.FromPolygons([Vector(p) for p in P],PF); TA=BVHTree.FromPolygons(PA,PAF)
def put(h,up=0.): X=(R@(V-ball).T).T+c+n*h+u*up; return X
h=-.03
while h<.06:
    X=put(h); T=BVHTree.FromPolygons([Vector(p) for p in X],SF)
    if not T.overlap(TB) and not T.overlap(TA) and (X[left]-c)@n is not None:
        S=X[left]; rel=S-c; w=(np.abs(rel[:,0])<.075)&(np.abs(rel@u)<.045)
        if (rel[w]@n).min()>0: break
    h+=.0005
X=put(h+.0006); ds=sorted(TB.find_nearest(Vector(p))[3] for p in X[left]); print('height',round(h,4),'sole to pad mm: closest',round(ds[0]*1000,1),'within 5 mm',sum(d<.005 for d in ds),'within 8 mm',sum(d<.008 for d in ds))
A=(R@(an-ball))+c+n*(h+.0006); pv=np.array([.077,-1.58+PBK,.44]); json.dump(dict(R=R.tolist(),ankle=(A-pv).tolist()),open(TD+'/foot.json','w')); print('saved')

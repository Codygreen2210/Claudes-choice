# the rescue worker in the bucket, one still pose: baked from the skier's body -> /root/vt/fall/coaster/rescuer.npz
import sys; sys.argv=['x','--fit']; exec(open('/home/claude/claudes-choice/studio/samples/blender/fall3d/ski.py').read())
lin=lambda h:np.array([((int(h[i:i+2],16)/255)**2.2) for i in(0,2,4)],np.float32); reset()
for n in('spine04','spine03','spine02'): rx(n,(1,0,0),b(-4))
rx('head',(1,0,0),b(-26))
for s,k in((1,'L'),(-1,'R')): limb('upperleg01.'+k,'lowerleg01.'+k,'foot.'+k,Vector((.15*s,-.02-.08*s,.088)),Vector((.2*s,-1.3,.5))); aim(k,Vector((.23*s,-.36,1.60)),Vector((.75*s,.05,1.0)),Vector((0,-.45,1)),Vector((-.05*s,-1,.15)),mix('relaxed','brace',.6))
S=skinB(); S=np.concatenate([S[:,:3],np.tile([[[0,0,0,1.]]],(len(S),1,1))],1); V=[];N=[];C=[];T=[];o=0
for m,c in dict(suit=1,sleeves=1,gloves=lin('20242a'),gaiter=lin('15161a'),helmet=lin('d81e10'),visor=lin('07080b'),shellL=lin('17191d'),shellR=lin('17191d'),cuffL=lin('17191d'),cuffR=lin('17191d')).items():
    v_=sv(S,m); t_=SKZ['T_'+m]; r=SKZ['V_'+m].astype(float); n=np.zeros_like(v_); fn=np.cross(v_[t_[:,1]]-v_[t_[:,0]],v_[t_[:,2]]-v_[t_[:,0]]); [np.add.at(n,t_[:,i],fn) for i in range(3)]; n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12); cc=np.zeros((len(v_),4),np.float32)
    if isinstance(c,int): cc[:,:3]=lin('c79a3a'); band=((np.abs(r[:,2]-1.17)<.030)|(np.abs(r[:,2]-.30)<.03))&(np.abs(r[:,0])<.24); cc[band,:3]=lin('eaff5a')
    else: cc[:,:3]=c
    V.append(v_);N.append(n);C.append(cc);T.append(t_+o);o+=len(v_)
np.savez('/root/vt/fall/coaster/rescuer.npz',pos=np.vstack(V).astype(np.float32),nrm=np.vstack(N).astype(np.float32),col=np.vstack(C),idx=np.vstack(T).astype(np.uint32)); print('rescuer',o)

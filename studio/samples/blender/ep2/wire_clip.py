import sys; sys.argv=['x','--fit']; exec(open('/home/claude/claudes-choice/studio/samples/blender/ep2/wire.py').read())
from mathutils.bvhtree import BVHTree as BVT; from collections import defaultdict
bad=defaultdict(list); pv={}; gv=defaultdict(list)
for i in range(NF):
    t=i/30; HOV.clear(); POSE(t); s=sec(t); [gv[n].append((round(t,2),o)) for o,n in HOV if o>3]
    for k in 'LR':
        x,r=inspect(k,pv.get((s,k))); pv[(s,k)]=r
        for q in x: bad[k+' '+q.split()[0]].append((round(t,2),q))
print('hands checked',NF*2,'broken',sum(map(len,bad.values()))); [print('  ',k,len(v_),v_[:3],v_[-1]) for k,v_ in bad.items()]; print('grip give',{k:(len(v_),v_[0],v_[-1],max(x[1] for x in v_)) for k,v_ in gv.items()})
raw=np.load(OUT+'dat/raw.npz'); g_=lambda W,*k:W[:,[i for i,n in enumerate(BONES) if any(x in n for x in k)]].sum(1); W_=lambda n:SKZ['W_'+n].astype(float); sub=lambda n,m:SKZ['T_'+n][m[SKZ['T_'+n]].all(1)]; sg=lambda n,k:(SKZ['V_'+n][:,0]>0)==(k=='L')
P={'torso':('cloth',sub('cloth',g_(W_('cloth'),'spine','breast','clavicle')>.6)),'hips':('cloth',sub('cloth',g_(W_('cloth'),'pelvis','root')>.5)),'head':('skin',sub('skin',g_(W_('skin'),'head','jaw')>.7)),'hair':('hair',SKZ['T_hair'])}
for k in 'LR': P['hand'+k]=('skin',sub('skin',sg('skin',k)&(g_(W_('skin'),'finger','wrist','metacarpal','hand')>.5))); P['fore'+k]=('skin',sub('skin',sg('skin',k)&(g_(W_('skin'),'lowerarm')>.85))); P['thigh'+k]=('cloth',sub('cloth',sg('cloth',k)&(g_(W_('cloth'),'upperleg')>.85))); P['shin'+k]=('cloth',sub('cloth',sg('cloth',k)&(g_(W_('cloth'),'lowerleg')>.8))); P['shoe'+k]=('shoes',sub('shoes',sg('shoes',k)))
BQ=[[0,1,3],[0,3,2],[4,6,7],[4,7,5],[0,4,5],[0,5,1],[2,3,7],[2,7,6],[0,2,6],[0,6,4],[1,5,7],[1,7,3]]
def bx(a,b_,c,p,M=None): q=np.array([[x,y,z] for x in(-1,1) for y in(-1,1) for z in(-1,1)])*np.array([a,b_,c])/2+np.array(p); return BVT.FromPolygons((q if M is None else q@np.array(M)[:3,:3].T+np.array(M)[:3,3]).tolist(),BQ)
def torus():
    V_=[];T_=[]; n,m=48,8
    for i in range(n):
        for j in range(m): a=i/n*2*math.pi; c=j/m*2*math.pi; r=SWR+.0135*math.cos(c); u=V(r*math.cos(a),.0135*math.sin(c),r*math.sin(a)); u=Matrix.Rotation(-SWT,3,'X')@u; V_.append(tuple(SWC+u)); T_+=[[i*m+j,((i+1)%n)*m+j,((i+1)%n)*m+(j+1)%m],[i*m+j,((i+1)%n)*m+(j+1)%m,i*m+(j+1)%m]]
    return BVT.FromPolygons(V_,T_)
FX={'wheel':torus(),'roof':bx(1.62,1.24,.09,(0,.36,1.965)),'floor':bx(1.84,1.72,.06,(0,.20,FLZ-.03)),'sill':bx(.08,1.28,.12,(.95,-.02,.50)),'dash':bx(1.80,.34,.24,(0,-.50,1.05)),'seatback':bx(.50,.10,.60,(.42,.62,SEAT+.32)),'console':bx(.26,.80,.30,(0,.15,FLZ+.16)),'bpost':bx(.07,.07,.8,(.90,.66,1.5))}
UQ={k:np.unique(q) for k,(n,q) in P.items()}; RM={}
for k,(n,q) in P.items(): mp=np.full(len(SKZ['V_'+n]),-1); mp[UQ[k]]=np.arange(len(UQ[k])); RM[k]=mp[q].tolist()
RNG=eval(__import__('os').environ.get('RNG','((0,60),)')); hits=defaultdict(list)
for i in [i for i in range(0,NF,3) if any(a<i/30<c for a,c in RNG)]:
    t=i/30; W=raw['skin'][i].reshape(-1,3,4).astype(float); S=np.concatenate([W,np.tile([[[0,0,0,1.]]],(len(W),1,1))],1); mm={n:sv(S,n) for n in {q[0] for q in P.values()}}; X={k:mm[n][UQ[k]] for k,(n,_) in P.items()}; B={k:BVT.FromPolygons(X[k].tolist(),RM[k]) for k in P}
    for a,c in [(x+k,y) for x in('hand','fore') for k in 'LR' for y in('torso','head','thighL','thighR')]+[('handL','handR'),('foreL','foreR'),('handL','foreR'),('handR','foreL'),('shinL','shinR'),('shoeL','shoeR')]:
        n=len(B[a].overlap(B[c])); n and hits[f'{a} x {c}'].append((round(t,2),n))
    if sec(t)<=3:
        dM=Matrix.Translation(HG)@Matrix.Rotation(-door(t),4,'Z'); F=dict(FX,door=bx(.07,DL-.02,.55,(-.01,DL/2,.84),dM),doorframe=bx(.04,.04,.78,(-.08,DL-.03,1.5),dM))
        for f_,tr_ in F.items():
            for a in B:
                if f_=='seatback' and a in('torso','hips'): continue
                n=len(B[a].overlap(tr_)); n and hits[f'{f_} x {a}'].append((round(t,2),n))
    lo=min(X[a][:,2].min() for a in('shoeL','shoeR')); (lo<-.012) and hits['ground x shoes'].append((round(t,2),round(-lo*1000)))
for k,v_ in sorted(hits.items(),key=lambda q:-len(q[1])): print(k,len(v_),v_[:2],v_[-1],'max',max(x[1] for x in v_))

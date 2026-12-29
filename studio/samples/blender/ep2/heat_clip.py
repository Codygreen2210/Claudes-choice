import sys; sys.argv=['x','--fit']; exec(open('/home/claude/claudes-choice/studio/samples/blender/ep2/heat.py').read())
from mathutils.bvhtree import BVHTree as BVT; from collections import defaultdict
bad=defaultdict(list); pv={}; ON=[i for i in range(NF) if sec(i/30) in(4,5) or i/30<5.8]
for i in ON:
    t=i/30; POSE(t); s=sec(t)
    for k in 'LR':
        x,r=inspect(k,pv.get((s,k))); pv[(s,k)]=r
        for q in x: bad[k+' '+q.split()[0]].append((round(t,2),q))
print('hands checked',len(ON)*2,'broken',sum(map(len,bad.values()))); [print('  ',k,len(v_),v_[:3]) for k,v_ in bad.items()]
raw=np.load(OUT+'dat/raw.npz'); blk=raw['blk'].reshape(2,-1,3); nx,ny=56,64; TI=[]
for i in range(nx-1):
    for j in range(ny-1): a=i*ny+j; TI+=[[a,a+ny,a+1],[a+1,a+ny,a+ny+1]]
TI=np.array(TI); g_=lambda W,*k:W[:,[i for i,n in enumerate(BONES) if any(x in n for x in k)]].sum(1); W_=lambda n:SKZ['W_'+n].astype(float); sub=lambda n,m:SKZ['T_'+n][m[SKZ['T_'+n]].all(1)]; sg=lambda n,k:(SKZ['V_'+n][:,0]>0)==(k=='L')
P={'torso':('cloth',sub('cloth',g_(W_('cloth'),'spine','root','pelvis','breast','clavicle')>.6)),'legs':('cloth',sub('cloth',g_(W_('cloth'),'upperleg','lowerleg')>.8)),'head':('skin',sub('skin',g_(W_('skin'),'head','jaw','neck')>.7))}
for k in 'LR': P['hand'+k]=('skin',sub('skin',sg('skin',k)&(g_(W_('skin'),'finger','wrist','metacarpal','hand')>.5))); P['fore'+k]=('skin',sub('skin',sg('skin',k)&(g_(W_('skin'),'lowerarm')>.85)))
hits=defaultdict(list)
for i in ON[::4]:
    t=i/30; W=raw['skin'][i].reshape(-1,3,4).astype(float); S=np.concatenate([W,np.tile([[[0,0,0,1.]]],(len(W),1,1))],1); mm={n:sv(S,n) for n in {q[0] for q in P.values()}}; X={k:mm[n] for k,(n,_) in P.items()}; B={k:BVT.FromPolygons(X[k].tolist(),q.tolist()) for k,(n,q) in P.items()}
    for a,c in [(x+k,y) for x in('hand','fore') for k in 'LR' for y in('torso','head','legs')]+[('handL','handR'),('foreL','foreR')]:
        n=len(B[a].overlap(B[c])); n and hits[f'{a} x {c}'].append((round(t,2),n))
    if sec(t)<5:
        u=ss(2.64,3.05,t) if t<10 else 1.; Bk=blk[0]*(1-u)+blk[1]*u; bt=BVT.FromPolygons(Bk.tolist(),TI.tolist())
        for a in B:
            n=len(B[a].overlap(bt)); n and hits['blanket x '+a].append((round(t,2),n))
        for a in('handL','handR','foreL','foreR'):
            q=X[a][np.unique(P[a][1])]; m=(np.abs(q[:,0]-BX)<.76)&(q[:,1]<3.3); d=(MT-q[m,2]).max() if m.any() else 0; d>.004 and hits['mattress x '+a].append((round(t,2),round(d*1000)))
    else:
        for a in('handR','handL','foreR','torso','legs'):
            q=X[a][np.unique(P[a][1])]; d=.26-np.hypot(q[:,0]-HX,q[:,1]-HY).min(); d>0 and hits['tank x '+a].append((round(t,2),round(d*1000)))
            d=.031-np.where((q[:,2]<LV0.z-.015)&(q[:,2]>LV0.z-.12),np.hypot(q[:,0]-HX+.36,q[:,1]-HY),9).min(); d>0 and hits['valve x '+a].append((round(t,2),round(d*1000)))
for k,v_ in sorted(hits.items(),key=lambda q:-len(q[1])): print(k,len(v_),v_[:2],v_[-1],'max',max(x[1] for x in v_))

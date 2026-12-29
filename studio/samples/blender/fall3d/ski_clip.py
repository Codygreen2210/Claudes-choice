# every other frame: true triangle overlaps of him against his chair, bar, poles and himself, plus the hand rules on every frame.   python3 ski_clip.py [STEP]
import sys; STEP=int(sys.argv[1]) if len(sys.argv)>1 else 2; sys.argv=['x','--fit']
exec(open('/home/claude/claudes-choice/studio/samples/blender/fall3d/ski.py').read())
from mathutils.bvhtree import BVHTree as BT
from collections import defaultdict
bad=defaultdict(list); pv={}
for i in range(NF):
    t=i/30; pose(t)
    for k in 'LR':
        x,r=inspect(k,None if i in(int(43.3*30)+1,int(47.45*30),int(47.45*30)+1,int(43.3*30)) else pv.get(k)); pv[k]=r
        for q in x: bad[k+' '+q.split()[0]].append((round(t,2),q))
print('worst grip slip deg',max(v_[1] for v_ in HANDS.values()) if HANDS else 0); print('hands checked',NF*2,'broken',sum(map(len,bad.values()))); [print('  ',k,len(v_),v_[:3]) for k,v_ in bad.items()]
raw=np.load(OUT+'dat/raw.npz'); g_=lambda W,*k:W[:,[i for i,n in enumerate(BONES) if any(x in n for x in k)]].sum(1); W_=lambda n:SKZ['W_'+n].astype(float); sub=lambda n,m:SKZ['T_'+n][m[SKZ['T_'+n]].all(1)]; sg=lambda n,k:(SKZ['V_'+n][:,0]>0)==(k=='L')
P={'torso':[('suit',sub('suit',g_(W_('suit'),'spine','root','pelvis','breast','clavicle')>.6))],'helmet':[('helmet',SKZ['T_helmet']),('visor',SKZ['T_visor'])]}
for k in 'LR':
    P['hand'+k]=[('gloves',sub('gloves',sg('gloves',k)&(g_(W_('gloves'),'finger','wrist','metacarpal')>.5)))]; P['fore'+k]=[('sleeves',sub('sleeves',sg('sleeves',k)&(g_(W_('sleeves'),'lowerarm')>.85)))]; P['leg'+k]=[('suit',sub('suit',sg('suit',k)&(g_(W_('suit'),'lowerleg')>.8)))]; P['thigh'+k]=[('suit',sub('suit',sg('suit',k)&(g_(W_('suit'),'upperleg')>.85)))]; P['ski'+k]=[(n,SKZ['T_'+n]) for n in('ski'+k,'shell'+k,'sole'+k)]; P['cuff'+k]=[('cuff'+k,SKZ['T_cuff'+k])]
N_=[n for n in SKZ['names']]; RIG_={'M_bar':['bar','foam'],'M_chair':[n for n in N_ if n.startswith(('seat','xbar','side','lug','hanger'))],'M_pole0':['poleshaft','polegrip'],'M_pole1':['poleshaft','polegrip']}
def tree(vs,ts):
    o=0;V=[];T_=[]
    for v_,t_ in zip(vs,ts): V.append(v_);T_.append(t_+o);o+=len(v_)
    return BT.FromPolygons(np.vstack(V).tolist(),np.vstack(T_).tolist())
hits=defaultdict(list)
for i in [q for q in range(0,NF,STEP) if len(sys.argv)<9]+[]:
    t=i/30
    if 3.95<t<28.2 or 40.95<t<43.4 or t>54.5: continue
    O_=raw['skin'][i].reshape(-1,3,4)[BONES.index('spine02')]; O_=(O_[:,:3]@np.array([0,0,1.2])+O_[:,3]).astype(float); S=raw['skin'][i].reshape(-1,3,4).astype(float).copy(); S[:,:,3]-=O_; S=np.concatenate([S,np.tile([[[0,0,0,1.]]],(len(S),1,1))],1); B={k:tree([sv(S,n) for n,_ in p],[q for _,q in p]) for k,p in P.items()}
    for m,ns in RIG_.items(): M=raw[m][i].reshape(3,4).astype(float).copy(); M[:,3]-=O_; B[m]=tree([SKZ['V_'+n].astype(float)@M[:,:3].T+M[:,3] for n in ns],[SKZ['T_'+n] for n in ns])
    pr=[(a+k,c) for a in('hand','fore') for k in 'LR' for c in('torso','helmet','thighL','thighR','legL','legR')]+[('handL','handR'),('skiL','skiR'),('cuffL','cuffR'),('legL','legR'),('skiL','cuffR'),('skiR','cuffL'),('helmet','torso')]
    if 28<t<43 or t<4: pr+=[(m,a) for m in('M_bar','M_chair') for a in('handL','handR','foreL','foreR','torso','helmet','legL','legR','skiL','skiR','cuffL','cuffR')]+[(m,a) for m in('M_pole0','M_pole1') for a in('handL','handR','foreL','foreR','torso','thighL','thighR','legL','legR','skiL','skiR','cuffL','cuffR','M_bar','M_chair')]+[('M_bar','M_chair')]
    for a,c in pr:
        n=len(B[a].overlap(B[c])); n and hits[a+' x '+c].append((round(t,2),n))
for k,v_ in sorted(hits.items(),key=lambda q:-len(q[1])):
    seg_=[]
    for t,n in v_:
        if seg_ and t-seg_[-1][1]<.2: seg_[-1][1]=t; seg_[-1][2]=max(seg_[-1][2],n)
        else: seg_.append([t,t,n])
    print(k,len(v_),seg_[:7])
print('clip check done')

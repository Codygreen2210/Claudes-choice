# true triangle overlaps, every other frame: hands and forearms against body, harness, pack, helmet; chutes, risers and lines against him
exec(open('/home/claude/claudes-choice/studio/samples/blender/para3d/anim.py').read())
from mathutils.bvhtree import BVHTree as BT
raw=np.load(R_+'dat/raw.npz'); STEP=int(sys.argv[1]) if len(sys.argv)>1 else 2; sys.path.insert(0,'/home/claude/claudes-choice/studio/samples/blender/para3d'); from tmap import st as SC,Ti; F26=int(Ti(26.8)*30)
exec(open('/home/claude/claudes-choice/studio/samples/blender/para3d/out.py').read().split("lin=lambda h")[0].split("# ================= topology of the caches")[1])
N_=list(SKZ['names']); W_=lambda n:SKZ['W_'+n].astype(float); g_=lambda W,*k:W[:,[i for i,b in enumerate(BONES) if any(x in b for x in k)]].sum(1)
def sub(n,mask): T=SKZ['T_'+n]; return T[mask[T].all(1)]
P={}; sg=lambda n,k:(SKZ['V_'+n][:,0]>0)==(k=='L')
for k in 'LR':
    P['hand'+k]=('gloves',sub('gloves',sg('gloves',k)&(g_(W_('gloves'),'finger','wrist','metacarpal')>.5))); w=W_('sleeves'); P['fore'+k]=('sleeves',sub('sleeves',sg('sleeves',k)&(g_(w,'lowerarm')>.9)))
    P['leg'+k]=('suit',sub('suit',sg('suit',k)&(g_(W_('suit'),'lowerleg')>.8))); P['boot'+k]=('boots',sub('boots',sg('boots',k)))
P['torso']=('suit',sub('suit',g_(W_('suit'),'spine','root','pelvis','breast','upperleg')>.7)); P['helmet']=('helmet',SKZ['T_helmet']); 
har=[n for n in N_ if n[:3] in('mlw','leg','lat','che')]; pack_=['tray_full','main_open','backpad']; 
def tree(S,parts):
    V=[];T=[];o=0
    for n,t in parts: v=sv(S,n); V.append(v); T.append(t+o); o+=len(v)
    return BT.FromPolygons(np.vstack(V).tolist(),np.vstack(T).tolist())
def cache(n,i):
    f0={'s':F26,'p':F26,'b':F26}.get(n[0],0); a=raw['c_'+n]; j=i-f0
    return None if j<0 or j>=len(a) else BT.FromPolygons(a[j].reshape(-1,3).tolist(),TOP[n].tolist())
rep={}
from collections import defaultdict
hits=defaultdict(list)
OF=int(sys.argv[2]) if len(sys.argv)>2 else 0
for i in (list(range(OF,NF,STEP)) if len(sys.argv)<5 else list(range(int(sys.argv[3]),int(sys.argv[4]),STEP))):
    T0=i/30; t=SC(T0); S=raw['skin'][i].reshape(-1,3,4); S=np.concatenate([S,np.tile([[[0,0,0,1.]]],(len(S),1,1))],1); B={k:tree(S,[v]) for k,v in P.items()}; B['harness']=tree(S,[(n,SKZ['T_'+n]) for n in har]); B['pack']=tree(S,[(n,SKZ['T_'+n]) for n in pack_]); B['silver']=tree(S,[('silver',SKZ['T_silver'])])
    red=raw['M_red'][i].reshape(3,4); v=SKZ['V_red']@red[:,:3].T+red[:,3]; B['red']=BT.FromPolygons(v.tolist(),SKZ['T_red'].tolist())
    fl=[]
    for n in('mfT','mfB','mfL','mfR')+(('rfT','rfB','rfL','rfR') if t>=26.8 else ()): m=raw['M_'+n][i].reshape(3,4); B[n]=BT.FromPolygons((SKZ['V_'+n]@m[:,:3].T+m[:,3]).tolist(),SKZ['T_'+n].tolist()); fl.append(n)
    C={n:cache(n,i) for n in('mcanopy','mriser','mlines','mslider','scanopy','sriser','slines','sslider','bridle')}
    pr=[(a+k,b) for a in('hand','fore') for k in 'LR' for b in('torso','harness','pack','helmet','red','silver','legL','legR')]+[('handL','handR'),('legL','legR'),('bootL','bootR'),('bootL','legR'),('bootR','legL'),('helmet','pack'),('helmet','torso'),('helmet','harness')]+[(f,b) for f in fl for b in('handL','handR','foreL','foreR','torso','helmet','legL','legR')]
    for a,b in pr:
        n=len(B[a].overlap(B[b])); 
        if n: hits[a+' x '+b].append((round(T0,2),n))
    if t<16.5:
        for a in('mriser','mlines','mslider','mcanopy'):
            for b in('helmet','handL','handR','foreL','foreR'):
                if C[a]: n=len(C[a].overlap(B[b])); n and hits[a+' x '+b].append((round(T0,2),n))
    for a in(('sriser','slines','sslider','scanopy','bridle') if t>=27.42 else ()):
        for b in('helmet','handL','handR','foreL','foreR','torso','legL','legR'):
            if C[a]: n=len(C[a].overlap(B[b])); n and hits[a+' x '+b].append((round(T0,2),n))
for k,v in sorted(hits.items(),key=lambda q:-len(q[1])):
    seg=[];
    for t,n in v:
        if seg and t-seg[-1][1]<.15: seg[-1][1]=t; seg[-1][2]=max(seg[-1][2],n)
        else: seg.append([t,t,n])
    print(k,len(v),[(a,b,n) for a,b,n in seg][:9])
print('checked',len(range(0,NF,STEP)),'frames')

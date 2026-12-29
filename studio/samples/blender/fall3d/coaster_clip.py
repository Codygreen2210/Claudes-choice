# coaster: the hand rules on every frame, and true overlaps of him against himself, his bar, his seat, the bucket, the rescuer and his seat mates.   python3 coaster_clip.py [STEP]
import sys; ARG=list(sys.argv); STEP=int(sys.argv[1]) if len(sys.argv)>1 else 3; sys.argv=['x','--fit']
exec(open('/home/claude/claudes-choice/studio/samples/blender/fall3d/coaster.py').read())
from mathutils.bvhtree import BVHTree as BT
from collections import defaultdict
bad=defaultdict(list); pv={}; CUTS=(T_BACK,)
for i in (range(NF) if 'nohands' not in ARG else ()):
    t=i/30; pose(t)
    for k in 'LR':
        x,r=inspect(k,None if any(0<=t-c<.05 for c in CUTS) else pv.get(k)); pv[k]=r
        for q in x: bad[k+' '+q.split()[0]].append((round(t,2),q))
print('hands checked',NF*2,'broken',sum(map(len,bad.values()))); [print('  ',k,len(v_),v_[:3]) for k,v_ in bad.items()]
raw=np.load(OUT+'dat/raw.npz'); J=json.load(open(OUT+'dat/anim.json')); AB=open(OUT+'dat/anim.bin','rb').read(); g_=lambda W,*k:W[:,[i for i,n in enumerate(BONES) if any(x in n for x in k)]].sum(1); W_=lambda n:SKZ['W_'+n].astype(float); sub=lambda n,m:SKZ['T_'+n][m[SKZ['T_'+n]].all(1)]; sg=lambda n,k:(SKZ['V_'+n][:,0]>0)==(k=='L')
P={'torso':[('cloth',sub('cloth',g_(W_('cloth'),'spine','root','pelvis','breast','clavicle')>.6))],'head':[('skin',sub('skin',g_(W_('skin'),'head','jaw','neck')>.7)),('hair',SKZ['T_hair'])]}
for k in 'LR':
    P['hand'+k]=[('skin',sub('skin',sg('skin',k)&(g_(W_('skin'),'finger','wrist','metacarpal','hand')>.5)))]; P['fore'+k]=[('skin',sub('skin',sg('skin',k)&(g_(W_('skin'),'lowerarm')>.85)))]; P['upper'+k]=[('cloth',sub('cloth',sg('cloth',k)&(g_(W_('cloth'),'upperarm')>.8)))]; P['thigh'+k]=[('cloth',sub('cloth',sg('cloth',k)&(g_(W_('cloth'),'upperleg')>.85)))]; P['shin'+k]=[('cloth',sub('cloth',sg('cloth',k)&(g_(W_('cloth'),'lowerleg')>.8)))]; P['shoe'+k]=[('shoes',sub('shoes',sg('shoes',k)))]
BARN=[n for n in SKZ['names'] if n in('bar','pad-1','pad1','padlow','handle-1','handle1')]; print(BARN)
def tree(vs,ts):
    o=0;V=[];T_=[]
    for v_,t_ in zip(vs,ts): V.append(v_);T_.append(t_+o);o+=len(v_)
    return BT.FromPolygons(np.vstack(V).tolist(),np.vstack(T_).tolist())
def bx_(a,b_,c,p): 
    q=np.array([[x,y,z] for x in(-1,1) for y in(-1,1) for z in(-1,1)])*np.array([a,b_,c])/2+np.array(p); return q,np.array([[0,1,3],[0,3,2],[4,6,7],[4,7,5],[0,4,5],[0,5,1],[2,3,7],[2,7,6],[0,2,6],[0,6,4],[1,5,7],[1,7,3]])
SEAT_=[bx_(.42,.37,.08,(0,-.10,.664)),bx_(.40,.05,.86,(0,.205,1.12)),bx_(.24,.07,.20,(0,.215,1.62)),bx_(.045,.10,.12,(.205,.235,1.475)),bx_(.045,.10,.12,(-.205,.235,1.475))]
rd={k:[np.frombuffer(AB,np.float32,J['rider'][k]['pos'][1],J['rider'][k]['pos'][0]).reshape(-1,3).astype(float),np.frombuffer(AB,np.uint32,J['rider'][k]['idx'][1],J['rider'][k]['idx'][0]).reshape(-1,3).astype(int)] for k in J['rider']}
ap_=lambda M,v_:v_@np.array(M)[:3,:3].T+np.array(M)[:3,3]; h1=lambda x,y:(lambda s:s-math.floor(s))(math.sin(x*127.1+y*311.7)*43758.5453)
BB=J['bk']; tb=lambda t:np.array([BB[0],BB[1],float(np.frombuffer(AB,np.float32,1,J['tracks']['bz'][0]+4*int(t*30))[0])]) if 'tracks' in J else np.array([BB[0],BB[1],BZ])
hits=defaultdict(list); import time as tm_; t00=tm_.time()
import os; A0,A1=map(int,os.environ.get("SHARD","0,99999").split(","))
for i in range(A0,min(NF,A1),STEP):
    t=i/30; print(round(t,1),round(tm_.time()-t00,1),file=open('/tmp/ck/prog.txt','w')); W=raw['skin'][i].reshape(-1,3,4).astype(float); O_=W[BONES.index('spine02')]; O_=O_[:,:3]@np.array([0,0,1.2])+O_[:,3]; S=W.copy(); S[:,:,3]-=O_; S=np.concatenate([S,np.tile([[[0,0,0,1.]]],(len(S),1,1))],1); B={k:tree([sv(S,n) for n,_ in p],[q for _,q in p]) for k,p in P.items()}
    M=np.vstack([raw['M_bar'][i].reshape(3,4),[0,0,0,1]]).astype(float); M[:3,3]-=O_; B['bar']=tree([ap_(M,SKZ['V_'+n].astype(float)) for n in BARN],[SKZ['T_'+n] for n in BARN]); M=np.vstack([raw['M_seat'][i].reshape(3,4),[0,0,0,1]]).astype(float); M[:3,3]-=O_; B['seat']=tree([ap_(M,q[0]) for q in SEAT_],[q[1] for q in SEAT_])
    L_=np.array(Matrix.Translation((0,0,LIFT(t)))); near=[]
    for c in (range(1,4) if (i//STEP)%6==0 and STEP>2 or 49.7<t<51.7 and i%6==0 else ()):
        C_=raw['cars'][i].reshape(6,3,4)[c]; C_=np.vstack([C_,[0,0,0,1]]).astype(float); C_[:3,3]-=O_
        for r in(0,1):
            for s in(1,-1):
                j=c*4+r*2+(0 if s>0 else 1)
                if (c==1 and r==0) or (c==3 and r==1) or j==8 or (c==1 and ((3.4<t<9.2) or(30.1<t<45.4) or t>T_BACK)): continue
                if r==1 and c==2 and 23.4<t<30.2: continue
                q=C_@np.array(Matrix.Translation((s*SX,SY if r==0 else -SY,SEAT_Z)))@L_; dg=h1(j,7)<.45 and t>3.4; near.append(tree([ap_(q,rd['dangle' if dg else 'grip'][0])],[rd['dangle' if dg else 'grip'][1]]))
    body=[k for k in P]
    pr=[(a+k,c) for a in('hand','fore') for k in 'LR' for c in('torso','head','thighL','thighR','shinL','shinR')]+[('handL','handR'),('foreL','foreR'),('shinL','shinR'),('shoeL','shoeR'),('head','torso')]+[('bar',a) for a in body]+[('seat',a) for a in body]
    for a,c in pr:
        n=len(B[a].overlap(B[c])); n and hits[a+' x '+c].append((round(t,2),n))
    for j,N_ in enumerate(near):
        for a in body+['bar']:
            n=len(B[a].overlap(N_)); n and hits['rider x '+a].append((round(t,2),n))
    if 45<t<T_BACK:
        bk=np.array([BB[0],BB[1],raw_bz[i] if 'raw_bz' in globals() else BZ])-O_; R_=np.array(Matrix.Translation((.56,.20,0))@Matrix.Rotation(-.87,4,'Z')); q=ap_(R_,rd['rescuer'][0])+bk; r_=tree([q],[rd['rescuer'][1]]); fl=tree([bx_(1.75,1.15,.07,(0,0,-.035))[0]+bk]+[bx_(*z)[0]+bk for z in((1.75,.04,1.02,(0,.56,.51)),(1.75,.04,1.02,(0,-.56,.51)),(.04,1.15,1.02,(.86,0,.51)),(.04,1.15,1.02,(-.86,0,.51)))],[bx_(1,1,1,(0,0,0))[1]]*5)
        if t>48:
            for a in body:
                n=len(B[a].overlap(r_)); n and hits['rescuer x '+a].append((round(t,2),n)); n=len(B[a].overlap(fl)); n and hits['basket x '+a].append((round(t,2),n))
for k,v_ in sorted(hits.items(),key=lambda q:-len(q[1])):
    seg_=[]
    for t,n in v_:
        if seg_ and t-seg_[-1][1]<.35: seg_[-1][1]=t; seg_[-1][2]=max(seg_[-1][2],n)
        else: seg_.append([t,t,n])
    print(k,len(v_),seg_[:6])
# still riders against their own bar and each other
q=[ap_(np.array(Matrix.Translation((s*SX,0,0))),rd['dangle'][0]) for s in(1,-1)]; print('two dangling mates overlap',len(tree([q[0]],[rd['dangle'][1]]).overlap(tree([q[1]],[rd['dangle'][1]]))))
I=np.eye(4); bM=np.array(barM(10.)); bt=tree([ap_(bM@np.eye(4),SKZ['V_'+n].astype(float)) for n in BARN],[SKZ['T_'+n] for n in BARN]); print('rider x bar',{k:len(tree([rd[k][0]+np.array([0,0,LIFT(10.)])],[rd[k][1]]).overlap(bt)) for k in('grip','dangle')}); print('clip check done')

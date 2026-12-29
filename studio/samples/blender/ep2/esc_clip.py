# hands on every frame, and true overlaps: him against himself, the rails and glass, and the people round him; people against people.   python3 esc_clip.py [STEP]
import sys; STEP=int(sys.argv[1]) if len(sys.argv)>1 else 6; sys.argv=['x','--fit']; exec(open('/home/claude/claudes-choice/studio/samples/blender/ep2/esc.py').read())
from mathutils.bvhtree import BVHTree as BVT; from collections import defaultdict
bad=defaultdict(list); pv={}; ON=[i for i in range(NF) if sec(i/30) in(0,5,6,9)]
for i in ON:
    t=i/30; POSE(t); s=sec(t)
    for k in 'LR':
        x,r=inspect(k,pv.get((s,k)) if pv.get((s,k),(0,0))!=(0,0) else None); pv[(s,k)]=r
        for q in x: bad[k+' '+q.split()[0]].append((round(t,2),q))
print('hands checked',len(ON)*2,'broken',sum(map(len,bad.values()))); [print('  ',k,len(v_),v_[:3]) for k,v_ in bad.items()]
raw=np.load(OUT+'dat/raw.npz'); g_=lambda W,*k:W[:,[i for i,n in enumerate(BONES) if any(x in n for x in k)]].sum(1); W_=lambda n:SKZ['W_'+n].astype(float); sub=lambda n,m:SKZ['T_'+n][m[SKZ['T_'+n]].all(1)]; sg=lambda n,k:(SKZ['V_'+n][:,0]>0)==(k=='L')
P={'torso':[('cloth',sub('cloth',g_(W_('cloth'),'spine','root','pelvis','breast','clavicle')>.6))],'head':[('skin',sub('skin',g_(W_('skin'),'head','jaw','neck')>.7))]}
for k in 'LR':
    P['hand'+k]=[('skin',sub('skin',sg('skin',k)&(g_(W_('skin'),'finger','wrist','metacarpal','hand')>.5)))]; P['fore'+k]=[('skin',sub('skin',sg('skin',k)&(g_(W_('skin'),'lowerarm')>.85)))]; P['thigh'+k]=[('cloth',sub('cloth',sg('cloth',k)&(g_(W_('cloth'),'upperleg')>.85)))]; P['shin'+k]=[('cloth',sub('cloth',sg('cloth',k)&(g_(W_('cloth'),'lowerleg')>.8)))]; P['shoe'+k]=[('shoes',sub('shoes',sg('shoes',k)))]
def tree(vs,ts):
    o=0;V_=[];T_=[]
    for v_,t_ in zip(vs,ts): V_.append(v_);T_.append(t_+o);o+=len(v_)
    return BVT.FromPolygons(np.vstack(V_).tolist(),np.vstack(T_).tolist())
hits=defaultdict(list); cp=raw['cp'].reshape(NF,-1,7); cf=raw['cf'].reshape(NF,-1,3)
for i in range(0,NF,STEP):
    t=i/30; s=sec(t); o_=raw['hero'][i].astype(float); near=[]
    for j in range(NC):
        p=cp[i,j]
        if p[2]<-20: continue
        if s in(0,5,9) and np.hypot(p[1]-o_[1],0)<1.9 or s in(4,7) and i%30==0 and p[1]<3 or s==2 and i%60==0:
            R,T_=mtx(*p[:7]); near.append((j,tree([BD[WH[j]].at(*cf[i,j])@R.T+(T_-o_)],[BD[WH[j]].T]),T_))
    for a in range(len(near)):
        for b_ in range(a):
            if np.abs(near[a][2]-near[b_][2]).max()<1.5:
                n=len(near[a][1].overlap(near[b_][1])); sj=lambda j:s in(4,7) and cf[i,j][0]-BD[WH[j]].clips['fallF'][0]>=0 and (cf[i,j][0]-BD[WH[j]].clips['fallF'][0])%22>=12; n>6 and hits[f'people sec{s} '+('lying' if sj(near[a][0]) and sj(near[b_][0]) else 'moving')].append((round(t,1),n,WH[near[a][0]]+WH[near[b_][0]],[round(float(x),2) for x in near[a][2]-near[b_][2]]))
    if s not in(0,5,6,9): continue
    W=raw['skin'][i].reshape(-1,3,4).astype(float).copy(); W[:,:,3]-=o_; S=np.concatenate([W,np.tile([[[0,0,0,1.]]],(len(W),1,1))],1); PT_={k:np.concatenate([sv(S,n) for n,_ in p]) for k,p in P.items()}; B={k:tree([sv(S,n) for n,_ in p],[q for _,q in p]) for k,p in P.items()}
    for a,c in [(x+k,y) for x in('hand','fore') for k in 'LR' for y in('torso','head','thighL','thighR')]+[('handL','handR'),('shinL','shinR'),('shoeL','shoeR')]:
        n=len(B[a].overlap(B[c])); n and hits[f'{a} x {c}'].append((round(t,2),n))
    for j,tr,_ in near:
        for a in B:
            n=len(B[a].overlap(tr)); n and hits['person x '+a].append((round(t,2),n))
    if s in(0,5,9):
        for a in B:
            q=np.vstack([sv(S,n)[np.unique(tt)] for n,tt in P[a]]); X=q[:,0]+o_[0]; z=q[:,2]-q[:,1]*SLP
            for sd in(-1,1):
                d=np.hypot(X-sd*.62,(z-.955)*math.cos(TH))-.027; m=-min(0,d.min())*1000; m>2.5 and hits[f'rail{sd} x {a}'].append((round(t,2),round(m,1))); g=(z<.92)&(z>.14); (g.any() and (X[g]*sd).max()>.625) and hits[f'glass{sd} x {a}'].append((round(t,2),round(((X[g]*sd).max()-.62)*1000)))
for k,v_ in sorted(hits.items(),key=lambda q:-len(q[1])): print(k,len(v_),v_[:3],'max',max(x[1] for x in v_))

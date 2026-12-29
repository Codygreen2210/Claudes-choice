# every hand, every frame, against the rules in hands.py.  python3 handcheck.py
exec(open('/home/claude/claudes-choice/studio/samples/blender/para3d/anim.py').read())
from collections import defaultdict
sys.path.insert(0,'/home/claude/claudes-choice/studio/samples/blender/para3d'); from tmap import st
H=defaultdict(list); pv={}; A=defaultdict(list); n=0
for i in range(NF):
    t=st(i/30); pose(t)
    for k in 'LR':
        b,r=inspect(k,pv.get(k)); pv[k]=r; n+=1
        for x in b: H[k+' '+' '.join(x.split()[:2 if 'finger' in x else 1])].append((round(t,2),x))
        for q in('turn','bend','side'): A[k+q].append(r[q])
for k,v in H.items(): print(k,len(v),v[:4])
print({k:(round(min(v)),round(max(v))) for k,v in A.items()}); print('hands checked',n,'broken',sum(map(len,H.values())))

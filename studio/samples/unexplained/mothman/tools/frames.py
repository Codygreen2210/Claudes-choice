# frames.py FARMDIR : decode every clip to art/<shot>/NNNN.jpg via list.json; writes info.json
import sys,json,glob,os,subprocess,numpy as np,cv2,collections
F=sys.argv[1]; R='/root/vt/doc6'; OUT=sys.argv[2] if len(sys.argv)>2 else R+'/art'
L=json.load(open('/home/claude/claudes-choice/studio/samples/blender/swamp3d/list.json')); got=collections.defaultdict(list); bad=[]
for f in sorted(glob.glob(F+'/clip_*.mp4')):
    b=int(f[-9:-4]); v=cv2.VideoCapture(f); k=0
    while True:
        ok,im=v.read()
        if not ok: break
        e=L[b+k] if b+k<len(L) else None; k+=1
        if not e: continue
        if im.mean()<1: bad.append(b+k-1); continue
        n=('v_' if e[1] else '')+e[0]; d=f'{OUT}/{n}'; os.makedirs(d,exist_ok=True); cv2.imwrite(f'{d}/{e[2]:04d}.jpg',im,[1,95]); got[n].append(e[2])
want=collections.defaultdict(list)
for i,e in enumerate(L):
    if e: want[('v_' if e[1] else '')+e[0]].append(e[2])
for n in want: print(n,len(got[n]),'/',len(want[n]),'missing',sorted(set(want[n])-set(got[n]))[:20])
print('bad',bad)

# close-ups of both hands at chosen times, from the thumb side, palm side and the shot's own camera side.  python3 handshots.py OUT.jpg t1,t2,..
import numpy as np,json,subprocess,sys,os
from PIL import Image,ImageDraw
R='/root/vt/para/'; out=sys.argv[1]; TT=[float(x) for x in sys.argv[2].split(',')]; raw=np.load(R+'dat/raw.npz'); z=np.load(R+'dat/skin.npz'); V=z['V_gloves'].astype(float); W=z['W_gloves'].astype(float); cam=None
J=json.load(open(R+'dat/anim.json')); B=open(R+'dat/anim.bin','rb').read(); o,n,d,_,_=J['tracks']['cam']; cam=np.frombuffer(B,np.float32,n,o).reshape(-1,d); jobs=[];C=[]
for t in TT:
    i=int(round(t*30)); S=raw['skin'][i].reshape(-1,3,4)
    for k in 'LR':
        m=(V[:,0]>0)==(k=='L'); P=np.einsum('vb,bij,vj->vi',W[m],S,np.c_[V[m],np.ones(m.sum())]); c=(P.min(0)+P.max(0))/2; e=cam[i,:3]-c; e/=np.linalg.norm(e); C.append([*(c+e*.62).tolist(),*c.tolist(),26,0,0,0,1]); jobs.append(i)
js="(()=>{ const C="+json.dumps(C)+"; window.CAMO=C[$V]; })()"
subprocess.run(['node',os.path.join(os.path.dirname(os.path.abspath(__file__)),'stills.mjs'),'/root/vt/para/w/hs','300','300','4',','.join(f'{i}:{q}' for q,i in enumerate(jobs)),'',js],stdout=subprocess.DEVNULL)
ims=[Image.open(f'/root/vt/para/w/hs_{i}_{q}.png').convert('RGB') for q,i in enumerate(jobs)]; n=len(TT); S_=Image.new('RGB',(300*min(n,8),600*((n+7)//8)))
for a in range(n):
    for b in (0,1): im=ims[a*2+b]; ImageDraw.Draw(im).text((6,4),f'{TT[a]:.1f}s '+('his LEFT' if b==0 else 'his RIGHT'),fill=(255,255,0)); S_.paste(im,(300*(a%8),600*(a//8)+300*b))
S_.save(out,quality=88)

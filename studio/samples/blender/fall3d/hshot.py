# close-ups of the coaster rider in his own space.  python3 hshot.py OUT.jpg 't:ex,ey,ez:lx,ly,lz:fov' ...
import sys,json,subprocess,numpy as np; from PIL import Image,ImageDraw
raw=np.load('/root/vt/fall/coaster/dat/raw.npz')['M_seat']; C=[];J=[]
for a in sys.argv[2:]:
    t,e,l,f=a.split(':'); i=int(round(float(t)*30)); M=raw[i].reshape(3,4); w=lambda s:(M[:,:3]@np.array([float(x) for x in s.split(',')])+M[:,3]).tolist(); C.append([*w(e),*w(l),float(f),*(M[:,2]*(-1 if M[2,2]<0 else 1)).tolist(),1]); J.append(i)
js="(()=>{ const C="+json.dumps(C)+"; window.CAMO=C[$V]; })()"
print(subprocess.run(['node','/home/claude/claudes-choice/studio/samples/blender/para3d/stills.mjs','/tmp/ck/hs','420','420','4',','.join(f'{i}:{q}' for q,i in enumerate(J)),'s=coaster3d',js],capture_output=True,text=True,stdin=subprocess.DEVNULL).stderr[-300:]); n=len(J); S=Image.new('RGB',(420*min(n,6),420*((n+5)//6)))
for q,i in enumerate(J): im=Image.open(f'/tmp/ck/hs_{i}_{q}.png').convert('RGB'); ImageDraw.Draw(im).text((6,4),sys.argv[2+q],fill=(255,255,0)); S.paste(im,(420*(q%6),420*(q//6)))
S.save(sys.argv[1],quality=88)

# close-ups in a story's own frame:  python3 hshot.py STORY OUT.jpg 't:ex,ey,ez:lx,ly,lz:fov' ...   (frame = track "hero" position, or world if t starts with w)
import sys,json,subprocess,numpy as np; from PIL import Image,ImageDraw
st=sys.argv[1]; raw=np.load(f'/root/vt/ep3/{st[:-2]}/dat/raw.npz')['hero']; C=[];J=[]; S_=int(__import__('os').environ.get('SZ',460))
for a in sys.argv[3:]:
    t,e,l,f=a.split(':'); w0=t[0]=='w'; t=t.lstrip('w'); i=int(round(float(t)*30)); o=raw[i]*(0 if w0 else 1); w=lambda s:(np.array([float(x) for x in s.split(',')])+o).tolist(); C.append([*w(e),*w(l),float(f),0,0,0,1]); J.append(i)
js="(()=>{ const C="+json.dumps(C)+"; window.CAMO=C[$V]; })()"
r=subprocess.run(['node','/home/claude/claudes-choice/studio/samples/blender/para3d/stills.mjs','/tmp/ck/hs',str(S_),str(S_),'5',','.join(f'{i}:{q}' for q,i in enumerate(J)),'s='+st,js],capture_output=True,text=True,stdin=subprocess.DEVNULL); print('\n'.join(l for l in r.stdout.split('\n') if 'err' in l)[:600],r.stderr[-300:]); n=len(J); c=min(n,5); S=Image.new('RGB',(S_*c,S_*((n+c-1)//c)))
for q,i in enumerate(J): im=Image.open(f'/tmp/ck/hs_{i}_{q}.png').convert('RGB'); ImageDraw.Draw(im).text((6,4),sys.argv[3+q],fill=(255,255,0)); S.paste(im,(S_*(q%c),S_*(q//c)))
S.save(sys.argv[2],quality=88)

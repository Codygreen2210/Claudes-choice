# contact sheet at screen times.  python3 sheet.py OUT.jpg W H N t1,t2,..
import sys,subprocess,os; from PIL import Image,ImageDraw
out,W,H,N,T=sys.argv[1:6]; W,H=int(W),int(H); T=T.split(','); F=[int(round(float(t)*30)) for t in T]; p='/root/vt/para/w/sh'
r=subprocess.run(['node',os.path.join(os.path.dirname(os.path.abspath(__file__)),'stills.mjs'),p,str(W),str(H),N,','.join(map(str,F))],capture_output=True,text=True); print('\n'.join(l for l in r.stdout.split('\n') if '[' in l and 'sun' not in l)); c=min(8,len(T)); S=Image.new('RGB',(W*c,H*((len(T)+c-1)//c)))
for i,(t,f) in enumerate(zip(T,F)): im=Image.open(f'{p}_{f}.png').convert('RGB'); ImageDraw.Draw(im).text((8,8),t,fill=(255,255,0)); S.paste(im,(W*(i%c),H*(i//c)))
S.save(out,quality=88)

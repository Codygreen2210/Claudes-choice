# contact sheet of a story:  python3 sheet.py STORY OUT.jpg W H PASSES t1,t2,..
import sys,subprocess,os; from PIL import Image,ImageDraw
st,out,W,H,N,T=sys.argv[1:7]; W,H=int(W),int(H); T=T.split(','); F=[int(round(float(t)*30)) for t in T]; p=f'/root/vt/fall/w/{st}'
r=subprocess.run(['node','/home/claude/claudes-choice/studio/samples/blender/para3d/stills.mjs',p,str(W),str(H),N,','.join(map(str,F)),'s='+st],capture_output=True,text=True,stdin=subprocess.DEVNULL); print('\n'.join(l for l in r.stdout.split('\n') if '[' in l and 'sun' not in l)[:1500],r.stderr[-300:]); c=min(int(os.environ.get('COLS',8)),len(T)); S=Image.new('RGB',(W*c,H*((len(T)+c-1)//c)))
for i,(t,f) in enumerate(zip(T,F)): im=Image.open(f'{p}_{f}.png').convert('RGB'); ImageDraw.Draw(im).text((8,8),t,fill=(255,40,0)); S.paste(im,(W*(i%c),H*(i//c)))
S.save(out,quality=88)

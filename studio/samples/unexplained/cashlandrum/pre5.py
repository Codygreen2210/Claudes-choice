# build every shot that uses no drawing, two at a time
import sys,os,math; p=int(sys.argv[1]); short='short' in sys.argv; sys.argv=['x']
import film as F
if short: import short as X
else: X=F
O='/root/vt/doc5/'+('segS/' if short else 'seg/'); S=F.SH; NT=round(X.TOTAL*30); cut=[max(0,math.ceil(a*30-1e-6)) for a,_,_ in S]+[NT]
for j in range(p,len(S),2):
    if S[j][2].__qualname__.startswith('sketch') or os.path.exists(f'{O}{j:03d}.mp4'): continue
    F.render(cut[j],min(NT,cut[j+1]),f'{O}{j:03d}.mp4'); print(j,flush=True)
print('BUILT',flush=True)

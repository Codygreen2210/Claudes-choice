import sys,os,math
p=int(sys.argv[1]); short='short' in sys.argv; sys.argv=['x']
import film as F
if short: import short as X
else: X=F
O='/root/vt/doc6/'+('segS/' if short else 'seg/'); S=F.SH; NT=round(X.TOTAL*30); cut=[max(0,math.ceil(a*30-1e-6)) for a,_,_ in S]+[NT]
for j in range(p,len(S),2):
    o=f'{O}{j:03d}.mp4'
    if min(NT,cut[j+1])>cut[j] and not os.path.exists(o): F.render(cut[j],min(NT,cut[j+1]),o); print('sk',j,flush=True)
print('BUILT',flush=True)

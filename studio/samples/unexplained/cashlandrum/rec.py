import sys,json,os
short='short' in sys.argv; sys.argv=['x']
import eng,film as F
X=__import__('short') if short else F
out=[]; NT=round(X.TOTAL*30)
import math
cut=[max(0,math.ceil(a*30-1e-6)) for a,_,_ in F.SH]+[NT]
for j,(a,b,fn) in enumerate(F.SH):
    i0,i1=cut[j],min(NT,cut[j+1]); 
    if i1<=i0: continue
    use=False
    for q in(.1,.5,.9): eng.RECL=[]; F.frame(int(i0+(i1-i0-1)*q)); use|=bool(eng.RECL)
    if not use: continue
    for i in range(i0,i1):
        eng.RECL=[]; F.frame(i); out+=[(s,ms,i) for s,ms in eng.RECL]
    print(j,fn.__qualname__,i1-i0,out[-1],flush=True)
json.dump(out,open('/root/vt/doc5/rec_%s.json'%('s' if short else 'l'),'w')); print('REC',len(out),len({o[:2] for o in out}))

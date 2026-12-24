# one file per shot. usage: build.py doc|sk   or: VT_SIZE=1080x1920 build.py doc|sk short
import sys,os,math
short='short' in sys.argv
if short: import short as X; import film
else: import film; X=film
O='/root/vt/doc3/'+('segS/' if short else 'seg/'); os.makedirs(O,exist_ok=True); S=film.SH; NT=round(X.TOTAL*30); mode=sys.argv[1]
cut=[max(0,math.ceil(a*30-1e-6)) for a,_,_ in S]+[NT]
for j,(a,b,fn) in enumerate(S):
    i0,i1=cut[j],min(NT,cut[j+1]); o=f'{O}{j:03d}.mp4'
    if i1<=i0 or os.path.exists(o) or fn.__qualname__.startswith('sketch')!=(mode=='sk'): continue
    film.render(i0,i1,o); print(j,i0,i1,flush=True)
print('BUILT',mode,flush=True)

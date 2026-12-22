# render the film one shot per file; shots whose drawings aren't finished yet wait their turn
import sys,os,math,film,json
O='/root/vt/doc/seg/'; os.makedirs(O,exist_ok=True); NT=round(film.TOTAL*30); S=film.SH; mode=sys.argv[1]
SK={'sketch','close','zm','duck'}
src=open('film.py').read().split('\n')
def issk(fn): q=fn.__qualname__; return q.startswith('sketch') or q.startswith('zm') or q.startswith('duck')
cut=[max(0,math.ceil(a*30-1e-6)) for a,_,_ in S]+[NT]
for j,(a,b,fn) in enumerate(S):
    i0,i1=cut[j],min(NT,cut[j+1]); o=f'{O}{j:03d}.mp4'
    if i1<=i0 or os.path.exists(o) or issk(fn)!=(mode=='sk'): continue
    if len(sys.argv)>3 and j%2!=int(sys.argv[3]): continue
    film.render(i0,i1,o); print(j,i0,i1,flush=True)
print('BUILT',mode)

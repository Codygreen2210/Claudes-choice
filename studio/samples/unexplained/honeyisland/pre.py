# builds doc shots; keeps deps.json: which stills (p_*) and painted scenes each shot used
import sys,os,math,json,cv2
import film; X=film
short='short' in sys.argv
if short: import short as X
O='/root/vt/doc4/'+('segS/' if short else 'seg/'); os.makedirs(O,exist_ok=True); S=film.SH; NT=round(X.TOTAL*30); used=set(); _r=cv2.imread
def rd(p,*a): used.add(str(p)); return _r(p,*a)
cv2.imread=rd
cut=[max(0,math.ceil(a*30-1e-6)) for a,_,_ in S]+[NT]; part=int(os.environ.get('P','0')); dj=O+f'deps{part}.json'; D=json.load(open(dj)) if os.path.exists(dj) else {}
for j,(a,b,fn) in enumerate(S):
    i0,i1=cut[j],min(NT,cut[j+1]); o=f'{O}{j:03d}.mp4'
    if i1<=i0 or os.path.exists(o) or fn.__qualname__.startswith('sketch') or j%2!=part: continue
    for f in vars(film).values():
        if hasattr(f,'cache_clear'): f.cache_clear()
    import eng
    for f in vars(eng).values():
        if hasattr(f,'cache_clear'): f.cache_clear()
    used.clear()
    try: film.render(i0,i1,o)
    except Exception as e:
        print('FAIL',j,repr(e)[:80],flush=True)
        if os.path.exists(o): os.remove(o)
        continue
    D[j]=sorted(os.path.basename(u) if '/art/' not in u else u for u in used); json.dump(D,open(dj,'w')); print(j,i0,i1,[u for u in D[j] if 'p_' in u or 'art' in u][:4],flush=True)
print('PRE DONE',flush=True)

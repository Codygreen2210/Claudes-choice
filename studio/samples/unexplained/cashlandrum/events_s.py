# walk the whole shot list with the drawing stubbed out and write down when each on-screen action starts: that list is the sound cue sheet
import json,numpy as np,short,film,eng
W,H=film.W,film.H; Z=np.full((H,W,3),90,np.uint8); I=np.float32([[1,0,0],[0,1,0]]); EV={}; now=[0,0]
CT={}
def log(kind,key,dur,**k):
    if kind in('ring','arrow'): c=CT.setdefault((now[0],kind),[0]); c[0]+=1; key=(key[-1] if kind=='ring' and len(key)>2 else c[0],)
    key=(now[1],kind)+tuple(key)
    if key not in EV: EV[key]=dict(t=round(now[0],3),k=kind,d=round(float(dur),2),shot=now[1],**k)
def table(items,cam,u,t):
    M=[]
    for i,it in enumerate(items):
        t0=it.get('t0',-9)
        if t<=t0: M.append(None); continue
        M.append(I)
        if t0>-5: log('drop',(i,),.26,w=int(it['w']),x=int(it['x']))
    return Z.copy(),M
def hl(f,A,x0,y,x1,h,u,*a,**k):
    if A is not None and u>0: log('hl',(int(x0),int(y)),.3+abs(x1-x0)/2200)
def ring(f,A,cx,cy,rx,ry,u,*a,seed=1,**k):
    if A is not None and u>0: log('ring',(0,0,seed) if seed>1 else (int(cx),),.4)
def typed(f,txt,x,y,size,t,t0,cps=26,*a,**k):
    if (t-t0)*cps>=1: log('type',(txt,),len(txt)/cps,n=len(txt))
def stamp(f,s,x,y,sz,T,T0,*a,**k):
    if T>=T0: log('stamp',(s,),.2)
def arrow(f,p,q,u,*a,**k):
    if u>0: log('arrow',(tuple(map(int,p)),),.4)
for n,g in dict(table=table,hl=hl,ring=ring,typed=typed,arrow=arrow,stamp=stamp,photo=lambda n,u,*a,**k:Z.copy(),sk=lambda s,t:Z.copy(),stroke=lambda *a,**k:None,super8=lambda *a,**k:Z.copy(),tvset=lambda *a,**k:None,warp=None,grade=lambda f,i,vig=True:f).items():
    (setattr(film,n,g),setattr(eng,n,g),setattr(short,n,g)) if g else None
out=[]
for si,(a,b,fn) in enumerate(film.SH):
    now[1]=si; t=a
    while t<min(b,film.TOTAL):
        now[0]=t
        try: fn(min(1,(t-a)/(b-a)),t-a,t)
        except Exception as e:
            if t==a: print('shot',si,a,repr(e)[:120])
        t+=1/20
ev=sorted(EV.values(),key=lambda e:e['t']); json.dump(dict(ev=ev,shots=[[a,b,f.__qualname__.replace('sketch_','') if f.__qualname__.startswith('sketch') else ''] for a,b,f in film.SH]),open('/root/vt/doc5/events_s.json','w')); print(len(ev))
from collections import Counter; print(Counter(e['k'] for e in ev))

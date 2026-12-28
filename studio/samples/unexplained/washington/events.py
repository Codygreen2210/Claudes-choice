# walk the whole shot list with the drawing stubbed out and write down when each on-screen action starts: that list is the sound cue sheet
import sys; sys.path.insert(0,'/root/vt/doc7/tools'); import json,numpy as np,film,eng4,scenes as X,math
W,H=film.W,film.H; Z=np.zeros((9,16,3),np.uint8); I=np.float32([[1,0,0],[0,1,0]]); EV={}; now=[0,0]; CT={}; last={}
def log(kind,key,dur,**k):
    key=(now[1],kind)+tuple(key)
    if key not in EV: EV[key]=dict(t=round(now[0],3),k=kind,d=round(float(dur),2),shot=now[1],**k)
def table(items,cam,u,t):
    M=[]
    for i,it in enumerate(items):
        t0=it.get('t0',-9)
        if t<=t0: M.append(None); continue
        M.append(I); t0>-5 and log('drop',(i,),.26,w=int(it['w']))
    return Z,M
hl=lambda f,A,x0,y,x1,h,u,*a,**k: log('hl',(int(x0),str(y)),.3+abs(x1-x0)/2200) if A is not None and u>0 else None
ring=lambda f,A,cx,cy,rx,ry,u,*a,seed=1,**k: log('ring',(int(rx),seed),.4) if A is not None and u>0 else None
def typed(f,txt,x,y,size,t,t0,cps=26,*a,**k):
    t0,cps=film.fit(len(txt),t0,cps)
    if (t-t0)*cps>=1: log('type',(txt,),len(txt)/cps,n=len(txt))
stamp4=lambda f,s,x,y,sz,T,T0,*a,**k: log('stamp',(s,),.2) if T>=T0 else None
arrow=lambda f,p,q,u,*a,**k: log('arrow',(int(p[0]),),.4) if u>0 else None
def scope(t,k,blips,cx=.5,cy=.5,R=.44,spin=5.2,ph=0.,extra=(),gain=1.,ringm=True,clu=None,h0=0):
    s=ph+t/spin; p=last.get((now[1],cx),s); last[(now[1],cx)]=s
    for b in blips:
        if b[4]>.4 and p<s and math.floor(s-b[1])>math.floor(p-b[1]): log('ping',(round(s,2),round(b[1],2)),.5,r=round(float(b[0]),2),p=round(float(b[0]*math.sin(b[1]*6.283)),2),cx=cx)
    return Z
def dc(k,t,paths=(),**q):
    for i,(a,b,u,c) in enumerate(paths): u>0 and log('path',(i,),1.); 
    return Z,(lambda q:(0,0))
def warm(k,t,*a,**q):
    for i,u in enumerate(a): u and u>0 and log('draw',(i,),1.2,i=i)
    return Z
S=dict(table=table,hl=hl,ring=ring,typed=typed,arrow=arrow,stamp4=stamp4,photo=lambda *a,**k:Z,screen=lambda *a,**k:Z,vframe=lambda *a:Z,tint=lambda f,k:f,dark=lambda f,a=0:f,credit=lambda *a,**k:None,sklabel=lambda *a,**k:None,text=lambda *a,**k:0,page=lambda n,c=None:np.zeros((3700,2950,3),np.uint8))
for n,g in S.items(): setattr(film,n,g); setattr(eng4,n,g) if hasattr(eng4,n) else None
film.cv2=type('C',(),{**{k:getattr(film.cv2,k) for k in dir(film.cv2) if not k.startswith('__')},'rectangle':staticmethod(lambda *a,**k:None)})
for n in 'city jets patt nose airliner bomber room_two room_crowd tower'.split(): setattr(X,n,lambda *a,**k:Z)
X=film.X; film.bang=lambda *a,**k:None; film.caption=lambda *a,**k:None
for n in 'city jets patt nose airliner bomber room_two room_crowd tower'.split(): setattr(X,n,lambda *a,**k:Z)
X.roof=X.hill=lambda *a,**k:(Z,0); X.bigscope=scope; X.dcmap=dc; X.warm=warm
for si,(a,b,fn) in enumerate(film.SH):
    now[1]=si; t=a; film.CUR[:]=[a,b]
    while t<min(b,film.TOTAL):
        now[0]=t
        try: fn(min(1,(t-a)/(b-a)),t-a,t)
        except Exception as e:
            if t==a: print('shot',si,fn.nm,repr(e)[:160])
        t+=1/30
ev=sorted(EV.values(),key=lambda e:e['t']); json.dump(dict(ev=ev,shots=[[a,b,f.nm] for a,b,f in film.SH],cue=dict(j9=film.v9+film.l4,tm=film.te,roar=film.ROAR,run=film.i2-5.1,s=[film.l2+q for q in(film.s1,film.s2,film.s3)],mt=film.I4+film.MT,jump=[film.I2+film.TJ,film.I2+film.TK],eyes=film.w('next','already')-.1,R2=film.R2,out=film.C2)),open('/root/vt/doc7/events.json','w')); print(len(ev))
from collections import Counter; print(Counter(e['k'] for e in ev))

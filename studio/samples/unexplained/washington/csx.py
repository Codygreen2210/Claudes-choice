# the film's scene calls, answered with comic panels. Faces to camera never stay longer than about 2.3 seconds
import math,numpy as np,cv2; from cs import *; import cs as S; from scenes import Cam,CLU,CLU2,RDC,GRN,WHT,ORA,WRM,PT,blip
CUT=[]
def loc(k): j=max(q for q in range(len(CUT)) if CUT[q]<=k); return j,(k-CUT[j])/30.,(CUT[j+1]-CUT[j])/30.
def seq(t,parts):
    for i,(d,f) in enumerate(parts):
        if t<d-1e-6 or i==len(parts)-1: return f(t)
        t-=d
C1=((1024,585,2040),(1000,590,1880)); C2=((760,560,1500),(860,570,1640)); C3=((1240,520,1560),(1130,540,1700)); C4=((900,610,1640),(860,600,1500))
def room_two(t,k,*a,**q):
    j,t,D=loc(k)
    if j==1: return s48(t,t/D)
    if j==23: return seq(t,[(.9,lambda t:s48(t+2,t/.9,((840,520,1500),(820,540,1380)))),(9,lambda t:close('right',t,D-.9))])
    return seq(t,[(2.2,lambda t:close('boss',t,2.2)),(2.0,lambda t:crew(t,C3,t/2.)),(9,lambda t:close('hand',t,3.))])
def room_crowd(t,k,turn=99.):
    j,t,D=loc(k); cr=lambda c,d,o=0:(d,lambda t:crew(t+o,c,min(1,t/d))); cl=lambda n,d:(d,lambda t:close(n,t,min(d,2.6)))
    return seq(t,{5:[cr(C1,D)],12:[cl('right',1.5),cl('boss',9)],55:[cr(C1,2.0),cl('young',1.7),cl('hand',9)],67:[cr(C2,2.2,2),cl('back',2.2),cl('boss',1.8),cl('hand',9)],69:[cl('young',1.5),cl('right',1.4),cl('back',1.5),cr(C1,2.3,1)],96:[cr(C4,2.0,3),cl('boss',1.6),cl('right',9)],98:[cr(C1,2.3,1),cl('boss',1.7),cl('hand',1.7),cl('young',9)]}.get(j,[cr(C1,D)]))
Lt=lambda ls,k=2.35,c=None:[(x,y,r*k,v,*( [c(q)] if c else [])) for x,y,r,q,v,*_ in ls]
def city(t,k,lights,a=0,b=0,T=8.,st=60):
    j,q,D=loc(k); u=q/D
    if j==0: return seq(q,[(3.6,lambda t:skyline(t,[],((2200,1240,4300),(2200,1180,3900)),t/3.6)),(9,lambda t:capitol(t,Lt(lights,3.),((2048,1010,4000),(2140,960,3600)),t/3.1))])
    if j==13: return skyline(t,Lt(lights),((2200,1180,4100),(2200,1120,3700)),u)
    if j==15: return skyline(q,[],((1300,1150,2700),(1500,1130,3000)),u)
    if j==50: return capitol(q,Lt(lights,2.2),((2048,1000,4000),(2048,980,3650)),u)
    if j==92: return skyline(q,Lt(lights,2.2,lambda c:BLU if c==WHT else ORG),((2500,1240,3600),(2450,1220,3400)),u,tails=False)
    if j==104: return capitol(q,Lt(lights,4.),((1900,840,2700),(1860,820,2450)),u,tails=False)
    return skyline(q,Lt(lights),u=u)
def patt(t,k,mode='chase',T=8.,vis0=-9.):
    j,q,D=loc(k); v=lambda t,s:tuple(ss(s+.3*i,s+.3*i+.35,t) for i in range(4))
    if j==7: return seq(q,[(1.9,lambda t:jetlit(t+.4)),(9,lambda t:pilot(t,D-1.9))])
    if j==68: return pilot(q+.3,D)
    if j==64: return seq(q,[(1.9,lambda t:jetchase(t,(0,0,0,0))),(1.9,lambda t:pilot(t,1.9,v(t,.1))),(9,lambda t:jetchase(t+4))])
    if j==66: return seq(q,[(2.8,lambda t:jetchase(t+1)),(2.0,lambda t:pilot(t,2.)),(2.5,lambda t:canopy(t)),(9,lambda t:jetchase(t+6))])
    if mode=='out': return jetlit(q+2,tuple(1-ss(.8+.42*i,1.0+.42*i,q) for i in range(4)))
    return jetlit(q)
def canopy(t):
    "tight on the two men under the glass"
    o=air(t,speed=1.6,city=False); jetput(o,t,640+60*t,560,2.1,gv=.25); return zoom(o,1.01+.02*t)
_air_l=S.airliner
def airliner(t,k,streaks=()):
    j,q,D=loc(k)
    if j==34: return seq(q,[(2.7,lambda t:_air_l(t,k)),(9,lambda t:pov(t))])
    if j==36: return pov(t,streaks)
    return _air_l(t,k,streaks)
_tw=S.tower
def tower(t,k,lights=None,T=9.,man=True,mid=None):
    j,q,D=loc(k)
    if mid and mid[0]<q<mid[1]: return s48(q,(q-mid[0])/(mid[1]-mid[0]),((1000,640,1500),(1060,660,1300)),dots=4)
    c=((1940,1330,3840),(2080,1240,3580)) if j!=112 else ((2100,1240,3560),(2250,1180,3200)); return _tw(t,k,(lambda t:[]) if j==22 else lights,T,cam=c,u=q/D)

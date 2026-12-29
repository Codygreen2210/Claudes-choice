# the skier: seamless suit, gloves, helmet (from the parachute build), ski boots, skis, poles, and the chair he rides. -> /root/vt/fall/ski/dat
import os,sys; FOLD='/root/vt/fall/ski/'; os.makedirs(FOLD+'dat',exist_ok=True); _P='/home/claude/claudes-choice/studio/samples/blender/para3d/build.py'; _s=open(_P).read()
exec(_s[:_s.index('# solid used for wrapping straps')]); R=FOLD
exec(_s[_s.index('def cat(P,n):'):_s.index('def strap(name')]); exec(_s[_s.index('def blob(c,ax_'):_s.index('rest={}\n')]); rest={}
exec(_s[_s.index('# ---------- helmet on the head bone'):_s.index('# ---------- the pack: a soft box')])
OUT[:]=[m for m in OUT if m['name']!='boots']
hd=lambda n:np.array(RIG.data.bones[n].head_local); E3=np.eye(3)
def box(c,ax_,h,bev=.25): return blob(c,ax_,h,p=2/bev if bev else 30,nu=24,nv=12)
def rbox(c,ax_,h):                                             # plain box
    q=np.array([(x,y,z) for x in(-1,1) for y in(-1,1) for z in(-1,1)],float)*h; F=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]; V=[];T=[]
    for f in F: k=len(V); V+=[q[i] for i in f]; T+=[(k,k+1,k+2),(k,k+2,k+3)]
    T=np.array(T); V=np.array(c)+np.array(V)@np.array(ax_); return V,(T if np.linalg.det(np.array(ax_,float))>0 else T[:,::-1])
FT={}
for s,k in((1,'L'),(-1,'R')):
    A=hd('foot.'+k); K_=hd('lowerleg01.'+k); toe=np.array(RIG.data.bones['foot.'+k].tail_local); f=toe-A; f[2]=0; f/=np.linalg.norm(f); z=np.array([0,0,1.]); x=np.cross(f,z); AX=np.array([x,f,z]); o=np.array([A[0],A[1],0]); at_=lambda a,b,c:o+x*a+f*b+z*c; bn='foot.'+k; FT[k]=(o,AX)
    # shell: sole, toe box, instep
    V,T=blob(at_(0,.065,.050),AX,(.056,.155,.066),3.4,36,20); V[:,2]=np.maximum(V[:,2],-.012); c_=(V-o)@AX.T; tp=np.clip((c_[:,1]-.02)/.20,0,1); V[:,2]-=np.where(V[:,2]>.03,tp*.045*(V[:,2]-.03)/.08,0); add('shell'+k,'skiboot',V,T,bone=bn,group='skigear')
    V,T=blob(at_(0,.065,-.004),AX,(.050,.160,.014),6,30,10); add('sole'+k,'rubber',V,T,bone=bn,group='skigear')
    # cuff round the shin, leaning forward with the leg
    d=(K_-A)/np.linalg.norm(K_-A); u=np.cross(d,f); u/=np.linalg.norm(u); w_=np.cross(u,d); C=np.array([u,w_,d]); hs=np.linspace(0,1,14); an=np.linspace(0,2*np.pi,36,endpoint=False); V=[];T=[]
    for i,h in enumerate(hs):
        rr=.062+.012*h-.004*np.sin(h*np.pi); 
        for a in an: V.append(A+d*(-.01+.225*h+(.018*np.cos(a-np.pi/2) if i==13 else 0))+u*np.cos(a)*rr*.92+w_*(np.sin(a)*rr*1.06+.006))
    for i in range(13):
        for j in range(36): a,b=i*36+j,i*36+(j+1)%36; T+=[(a,b,b+36),(a,b+36,a+36)]
    T=np.array(T); V=np.array(V); T=T if normals(V,T)[36*6]@(V[36*6]-A-d*.1)>0 else T[:,::-1]; add('cuff'+k,'skiboot',V,T,bone='lowerleg02.'+k,group='skigear')
    q=[A+d*.212+u*np.cos(a)*.0665+w_*(np.sin(a)*.0765+.006)+d*.018*np.cos(a-np.pi/2) for a in an]; V,T=tube(np.array(q),.0075,10,closed=True); add('cufftop'+k,'rubber',V,T,bone='lowerleg02.'+k,group='skigear')
    for i,(b_,h_) in enumerate(((.05,0),(.15,1))): 
        q=[A+d*b_+u*np.cos(a)*(.0655+.004*h_)+w_*(np.sin(a)*(.0755+.004*h_)+.006) for a in np.linspace(.15,np.pi-.15,20)]; V,T=tube(np.array(q),.006,8); add(f'buckle{k}{i}','steel',V,T,bone='lowerleg02.'+k,group='skigear')
    for i,b_ in enumerate((.075,.135)): 
        q=[at_(np.cos(a)*.058,b_,.045+np.sin(a)*(.071-.10*max(0,b_-.05))) for a in np.linspace(.1,np.pi-.1,18)]; V,T=tube(np.array(q),.0055,8); add(f'strap{k}{i}','steel',V,T,bone=bn,group='skigear')
    # ski: 1.66 m, side cut, tip and tail turned up; plus the binding
    n=70; L0,L1=-.72,.94; V=[];uv=[];T=[]
    for i in range(n+1):
        t=i/n; y=L0+(L1-L0)*t; wd=.037+.018*abs((t-.47)/.53)**2.2; wd*=np.sqrt(max(0.,1-np.clip((t-.945)/.055,0,1)**2)) if t>.945 else (np.sqrt(max(0,1-np.clip((.02-t)/.02,0,1)**2)) if t<.02 else 1); wd=max(wd,.002); up=.14*np.clip((t-.83)/.17,0,1)**2.1+.018*np.clip((.05-t)/.05,0,1)**2; th=.0075*(1-.5*abs(2*t-1)**2)
        for (a,b) in((-1,1),(1,1),(1,-1),(-1,-1)): V.append(at_(a*wd,y,-.036+up+b*th)); uv.append((a*.5+.5,t))
    for i in range(n):
        for j in range(4): a,b=i*4+j,i*4+(j+1)%4; T+=[(a,b+4,b),(a,a+4,b+4)]
    V=np.array(V);T=np.array(T); V=V[T.ravel()]; uv=np.array(uv)[T.ravel()]; T=np.arange(len(V)).reshape(-1,3); m=add('ski'+k,'ski',V,T,bone=bn,uv=uv,group='skigear')
    if normals(V,T)[np.argmax((uv[:,1]>.45)&(uv[:,1]<.5)&(m['V'][:,2]>-.030))][2]<0: m['T']=T[:,::-1]; m['N']=normals(V,m['T'])
    for i,(y,l) in enumerate(((.225,.045),(-.105,.050))): V,T=rbox(at_(0,y,-.010),AX,(.036,l,.020)); add(f'bind{k}{i}','binding',V,T,bone=bn,group='skigear')
rest['ftL']=(FT['L'][0],FT['L'][1],None); rest['ftR']=(FT['R'][0],FT['R'][1],None)
# ---------- things with their own motion: weights on a dummy bone don't matter, they get a matrix per frame.  Pole: origin at the middle of the grip, +Z up the pole
def loose(name,mat,V,T,uv=None): add(name,mat,V,T,bone=BONES[0],uv=uv,group='loose')
V,T=tube(np.array([(0,0,-.062),(0,0,-.03),(0,0,.02),(0,0,.058),(0,0,.068)]),np.array([.0150,.0145,.0150,.0170,.0120]),16); loose('polegrip','rubber',V,T); V,T=tube(np.array([(0,0,-.06),(0,0,-1.08)]),.0082,12); loose('poleshaft','pole',V,T); V,T=tube(np.array([(0,0,-1.0),(0,0,-1.012)]),np.array([.012,.045]),24); loose('polebasket','rubber',V,T); V,T=tube(np.array([(0,0,-1.06),(0,0,-1.115)]),np.array([.006,.001]),8); loose('poletip','steel',V,T)
# ---------- the chair, in the man's own space while he sits in it: seat top z=.835, grip on the rope at (0,.06,3.60)
SZ=.712; HW=.56
V,T=blob((0,-.095,SZ-.030),E3,(HW-.02,.215,.030),7,48,14); loose('seat','cushion',V,T); V,T=blob((0,.208,SZ+.37),np.array([[1,0,0],[0,math.cos(.14),math.sin(.14)],[0,-math.sin(.14),math.cos(.14)]]),(HW-.02,.026,.20),7,48,14); loose('seatback','cushion',V,T)
for i,y in enumerate((-.22,.05)): V,T=tube(np.array([(-HW,y,SZ-.075),(HW,y,SZ-.075)]),.017,12); loose(f'xbar{i}','frame',V,T)
for s in(-1,1):
    P,_=cat([(s*HW,-.30,SZ-.075),(s*HW,-.10,SZ-.078),(s*HW,.10,SZ-.075),(s*HW,.215,SZ-.03),(s*HW,.255,SZ+.12),(s*HW,.262,SZ+.50),(s*HW,.250,SZ+.95),(s*HW*.90,.20,SZ+1.28),(s*HW*.55,.14,SZ+1.44),(0,.10,SZ+1.47)],70); V,T=tube(P,.0195,14); loose('side'+str(s),'frame',V,T)
    V,T=tube(np.array([(s*(HW-.03),.225,SZ+.38),(s*HW,.255,SZ+.38)]),.014,10); loose('lug'+str(s),'frame',V,T)
V,T=tube(np.array([(0,.10,SZ+1.45),(0,.085,SZ+1.9),(0,.065,3.42),(0,.06,3.56)]),.024,16); loose('hanger','frame',V,T); V,T=blob((0,.06,3.60),E3,(.045,.13,.055),4,24,14); loose('ropegrip','steel',V,T)
# restraint bar: swings on lugs at the side tubes (pivot height SZ+.42), comes round in front across the lap
PV=np.array([0,.262,SZ+.72]); rest['pivot']=(PV,E3,None); LB=np.array([0,-.345,SZ+.385]); rest['lapbar']=(LB,E3,None)
P,_=cat([(-(HW+.030),PV[1],PV[2]),(-(HW+.034),.06,SZ+.595),(-(HW+.032),-.17,SZ+.465),(-(HW-.01),-.315,SZ+.40),(-(HW-.09),LB[1]+.002,LB[2]+.001),(-.42,LB[1],LB[2]),(-.38,LB[1],LB[2]),(0,LB[1],LB[2]),(.38,LB[1],LB[2]),(.42,LB[1],LB[2]),(HW-.09,LB[1]+.002,LB[2]+.001),(HW-.01,-.315,SZ+.40),(HW+.032,-.17,SZ+.465),(HW+.034,.06,SZ+.595),(HW+.030,PV[1],PV[2])],130); V,T=tube(P,.0165,14); loose('bar','bar',V-PV,T)
for s in(-1,1): V,T=tube(np.array([(s*(HW-.03),PV[1],PV[2]),(s*(HW+.055),PV[1],PV[2])]),.021,14); loose('hinge'+str(s),'steel',V,T)
P=np.array([(x,LB[1],LB[2]) for x in np.linspace(-.40,.40,20)]); V,T=tube(P,.0235,16); loose('foam','foam',V-PV,T)
rest['seat']=(np.array([0,-.115,SZ]),E3,None)
_w=_s[_s.index('# ---------- write'):]; exec(_w)

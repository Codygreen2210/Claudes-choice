# exec'd inside scene.py: a 1980-ish two-door coupe, nose toward +y, wheels on z=0. The doors are real panels on hinges, no glass
PNT=mat('paint',(.17,.16,.155),None,.22,.7); CHR=mat('chrome',(.62,.63,.65),None,.16,.9); BLK=mat('blk',(.012,.012,.013),None,.6,.3); TIR=mat('tire',(.022,.022,.023),None,.8,.3); TRM=mat('trim',(.085,.070,.060),None,.6,.3); VIN=vary(mat('vinyl',(.085,.080,.076),None,.7,.3),(.055,.052,.05),14,.4,.6,.3,90,True,.004); HLM=mat('hl',(.9,.9,.85),(7,6.2,4.6),.2); TLM=mat('tl',(.5,.02,.02),(2.6,.10,.05),.3); HUB=mat('hub',(.45,.45,.46),None,.25,.8)
BELT=lambda y:.905+.012*math.cos(y*.6); BW=.905
def topz(y): return lerp(.905,.785,ss(1.05,2.52,y)**1.5) if y>1.05 else (lerp(.918,.845,ss(-1.35,-2.46,y)) if y<-1.35 else BELT(y))
def hw(y): return BW*(1-.055*ss(1.3,2.52,y)-.050*ss(-1.3,-2.5,y))
def prof(y,s):
    """side skin, s 0 (sill) .. 1 (belt): x,z"""
    zt=topz(y); zb=.235+.05*ss(1.9,2.52,y)+.07*ss(-1.8,-2.5,y); z=lerp(zb,zt,s); b=1-.060*ss(.62,1,s)**1.6-.045*(1-ss(0,.35,s))+.010*math.exp(-((s-.60)/.05)**2); return hw(y)*b,z
DY0,DY1=-.62,.80          # the door: from behind the seat to the hinge
class Car:
    def __init__(s,x=0,y=0,yaw=0,glassy=False):
        s.root=emp(None,(x,y,0),(0,0,yaw)); s.body=B=emp(s.root); ys=sorted(set([round(-2.5+i*.1,3) for i in range(51)]+[DY0,DY1,-1.35,1.05])); ns=15; s.door=[]
        for k in(-1,1):
            V=[(k*prof(y,j/ns)[0],y,prof(y,j/ns)[1]) for y in ys for j in range(ns+1)]; F=[];D=[]
            for i in range(len(ys)-1):
                for j in range(ns):
                    f=(i*(ns+1)+j,(i+1)*(ns+1)+j,(i+1)*(ns+1)+j+1,i*(ns+1)+j+1); f=f if k>0 else f[::-1]; ym=(ys[i]+ys[i+1])/2; zm=prof(ym,(j+.5)/ns)[1]
                    if any(math.hypot(ym-c,zm-.335)<.385 for c in(1.42,-1.36)): continue
                    (D if DY0<ym<DY1 and j>=2 else F).append(f)
            o=mesh('side',V,F,PNT,P=B); 
            for c in(1.42,-1.36):       # wheel lip and the dark well behind it
                P=[V3(k*(prof(c+.392*math.cos(a),.35)[0]+.006),c+.392*math.cos(a),.335+.392*math.sin(a)) for a in np.linspace(-.25,math.pi+.25,30)]; v,f=[],[]; tube(v,f,P,.012,.012,6); mesh('lip',v,f,CHR,P=B); cyl(B,(k*.62,c,.36),.44,.30,BLK)
            h=emp(B,(k*prof(DY1,.5)[0],DY1,0)); dv=[Vector(p)-h.location for p in V]; use=sorted({q for f in D for q in f}); mp={q:i for i,q in enumerate(use)}; d=mesh('door',[dv[q] for q in use],[tuple(mp[q] for q in f) for f in D],[PNT,TRM],P=h); so=d.modifiers.new('s','SOLIDIFY'); so.thickness=.07; so.offset=-1; so.material_offset=1
            xh=lambda y,z:k*next((prof(y,q/200)[0] for q in range(201) if prof(y,q/200)[1]>=z),prof(y,1)[0]); at=lambda y,z,o=0:V3(xh(y,z)+k*o,y,z)-h.location
            hz=.775; hy=DY0+.17; s.hx=(k,at(hy,hz)); 
            if k<0: s.hl=at(hy,hz)
            box(h,at(hy,hz,.004),(.006,.205,.055),BLK,(0,0,0),.003); [box(h,at(hy+q,hz,.016),(.034,.022,.034),CHR,(0,0,0),.006) for q in(-.082,.082)]; box(h,at(hy,hz+.004,.034),(.016,.190,.026),CHR,(0,0,0),.007,seg=3); cyl(h,at(hy-.015,hz-.062,.004),.012,.012,CHR,'x',18)
            for zz,tk in((.50,.030),): v=[at(y,zz+dz,.004+.010*(1-abs(q))) for y in np.linspace(DY0+.01,DY1-.01,12) for q,dz in((-1,-tk/2),(0,0),(1,tk/2))]; f=[(i*3+j,i*3+j+1,i*3+4+j,i*3+3+j) for i in range(11) for j in(0,1)]; mesh('mold',v,f,CHR,P=h)
            box(h,at(DY1-.18,.955,.06)+V3(0,0,.0),(.10,.055,.085),CHR,(0,0,0),.018); s.door.append((h,k))
            for a,b in((-2.42,DY0-.02),(DY1+.02,2.42)):
                P=[(k*(next(prof(y,q/200)[0] for q in range(201) if prof(y,q/200)[1]>=.50)+.008),y,.50) for y in np.linspace(a,b,30) if min(abs(y-1.42),abs(y+1.36))>.35 or False]; [box(B,V3(*(np.array(p)+q)/2 if False else [(p[i]+q[i])/2 for i in range(3)]),(.014,abs(q[1]-p[1])+.004,.030),CHR,(0,0,math.atan2(-(q[0]-p[0]),q[1]-p[1]))) for p,q in zip(P,P[1:]) if q[1]-p[1]<.2]
        def deck(a,b,n=14,cr=.022):
            V=[];m=13
            for i in range(n+1):
                y=lerp(a,b,i/n); w_=prof(y,1)[0]; [V.append((w_*(-1+2*j/(m-1)),y,topz(y)+cr*(1-(-1+2*j/(m-1))**2)-.012*(abs(abs(-1+2*j/(m-1))-.62)<.05))) for j in range(m)]
            mesh('deck',V,[(i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j) for i in range(n) for j in range(m-1)],PNT,P=B)
        deck(1.05,2.50); deck(-2.50,-1.35,10)
        for y,sg in((2.50,1),(-2.50,-1)):       # nose and tail
            n=12; V=[(q*prof(y,j/n)[0],y+sg*.03*math.sin(math.pi*j/n),prof(y,j/n)[1]) for j in range(n+1) for q in(-1,1)]; f=[(2*j,2*j+1,2*j+3,2*j+2) for j in range(n)]; mesh('fas',V,[q if sg<0 else q[::-1] for q in f],PNT,P=B)
            box(B,(0,y+sg*.075,.465),(1.80,.13,.125),CHR,(0,0,0),.03); box(B,(0,y+sg*.142,.465),(1.70,.012,.035),BLK); [box(B,(q*.45,y+sg*.14,.44),(.06,.05,.17),CHR,(0,0,0),.02) for q in(-1,1)]
        yf=2.525; [box(B,(q*.215,yf+.012,.655),(.36,.05,.185),CHR,(0,0,0),.012) for q in(-1,1)]; [box(B,(q*.215+d*.030,yf+.040,.655),(.012,.012,.165),BLK) for q in(-1,1) for d in range(-5,6)]; s.hlp=[]
        for q in(-1,1):
            box(B,(q*.625,yf+.008,.655),(.40,.045,.185),CHR,(0,0,0),.012)
            for e in(-.095,.095): box(B,(q*.625+e,yf+.034,.657),(.165,.014,.115),HLM,(0,0,0),.008); s.hlp.append((q*.625+e,yf+.05,.657))
            box(B,(q*.64,-2.535,.655),(.40,.045,.20),TLM,(0,0,0),.012); [box(B,(q*.64+e,-2.560,.655),(.012,.012,.20),CHR) for e in(-.2,-.067,.067,.2)]
        s.tlp=[(q*.64,-2.57,.655) for q in(-1,1)]; box(B,(0,-2.545,.62),(.34,.02,.165),mat('plate',(.6,.6,.56)),(0,0,0),.004); box(B,(0,-2.53,.735),(.80,.02,.02),CHR)
        # roof, pillars, frames
        RY0,RY1,RW,RZ=-.86,.30,.635,1.335; n=10;m=13; V=[(RW*(-1+2*j/(m-1)),lerp(RY0,RY1,i/n),RZ+.035*(1-(-1+2*j/(m-1))**2)*(1-.25*abs(2*i/n-1)**3)) for i in range(n+1) for j in range(m)]; ro=mesh('roof',V,[(i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j) for i in range(n) for j in range(m-1)],[VIN,TRM],P=B); so=ro.modifiers.new('s','SOLIDIFY'); so.thickness=.045; so.offset=-1; so.material_offset=1
        for k in(-1,1):
            v,f=[],[]; tube(v,f,[V3(k*.815,1.03,.895),V3(k*.735,.68,1.12),V3(k*(RW-.01),RY1-.01,RZ-.012)],.026,.024,8); mesh('ap',v,f,CHR,P=B)
            q=[(k*.815,-1.42,.905),(k*.830,-.80,.895),(k*(RW+.008),-.62,RZ-.006),(k*(RW+.008),RY0-.02,RZ-.002)]; o=mesh('cp',q,[(0,1,2,3) if k>0 else (3,2,1,0)],[VIN,TRM],False,P=B); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.05; so.offset=-1; so.material_offset=1
            v,f=[],[]; tube(v,f,[V3(k*(RW+.004),RY1,RZ-.016),V3(k*(RW+.010),RY0+.2,RZ-.016)],.012,.012,6); mesh('dr',v,f,CHR,P=B)
        [box(B,p,sz,CHR,r,.006) for p,sz,r in(((0,1.045,.908),(1.62,.04,.02),(0,0,0)),((0,RY0-.03,RZ+.008),(1.20,.03,.03),(0,0,0)),((0,-1.44,.915),(1.56,.03,.02),(0,0,0)),((0,RY1+.02,RZ+.006),(1.24,.03,.03),(0,0,0)))]
        # floor, dash, seats, wheel
        box(B,(0,-.2,.26),(1.62,3.1,.04),BLK); box(B,(0,-1.42,.60),(1.60,.05,.62),BLK); box(B,(0,1.05,.60),(1.62,.06,.60),BLK); box(B,(0,.90,.845),(1.60,.30,.10),TRM,(.12,0,0),.035); box(B,(0,.80,.72),(1.56,.16,.20),TRM,(0,0,0),.03)
        box(B,(0,.02,.355),(1.46,.56,.17),TRM,(.10,0,0),.05); s.back=box(B,(0,-.40,.70),(1.46,.15,.58),TRM,(.24,0,0),.06); box(B,(0,-1.0,.40),(1.40,.50,.20),TRM,(.1,0,0),.06)
        tr=[V3(.185*math.cos(a),0,.185*math.sin(a)) for a in np.linspace(0,6.2832,29)]; v,f=[],[]; tube(v,f,tr,.012,.012,7); s.sw=emp(B,(-.42,.50,.86),(.42,0,0)); mesh('sw',v,f,BLK,P=s.sw); box(s.sw,(0,.01,0),(.34,.02,.045),BLK,(0,0,0),.01); cap(s.sw,(0,.02,0),(0,.30,-.02),.025,BLK)
        s.wh=[]
        for k in(-1,1):
            for c in(1.42,-1.36):
                e=emp(s.root,(k*.785,c,.335)); prf=[(.20,-.10),(.29,-.105),(.325,-.090),(.335,-.05),(.335,.05),(.325,.090),(.29,.105),(.215,.100),(.205,.07),(.0,.07)]; n=36; V=[(k*xx,r_*math.cos(6.2832*j/n),r_*math.sin(6.2832*j/n)) for r_,xx in prf for j in range(n)]; F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(prf)-1) for j in range(n)]; mesh('tire',V,F,TIR,P=e); cyl(e,(k*.082,0,0),.195,.02,HUB); ball(e,(k*.095,0,0),.065,CHR,(.5,1,1)); [box(e,(k*.094,.13*math.cos(a),.13*math.sin(a)),(.012,.018,.085),BLK,(a-math.pi/2,0,0)) for a in np.linspace(0,6.2832,11)[:-1]]; s.wh.append(e)
        tree_ix(s.root,3); [setattr(o,'pass_index',0) for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('zz')]
    def set(s,x=None,y=None,yaw=None,roll=0.,pitch=0.,bob=0.,doors=(0,0),dist=None,steer=0.):
        if x is not None: s.root.location=(x,y,0); s.root.rotation_euler=(0,0,yaw or 0)
        s.body.rotation_euler=(pitch,roll,0); s.body.location=(0,0,bob)
        for (h,k),a in zip(s.door,doors): h.rotation_euler=(0,0,-k*a if False else k*-a)
        if dist is not None: [setattr(e,'rotation_euler',(-dist/.335,0,0)) for e in s.wh]
    def w(s,p): bpy.context.view_layer.update(); return s.body.matrix_world@Vector(p)

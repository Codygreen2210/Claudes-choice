# exec'd inside scene.py: sets for each shot and pose(t)
pth=lambda y:.7*math.sin(y/7)
def mk(sm=1): ground(); litter(); return water()
def wat(n,t): n.inputs['W'].default_value=t*.35
def spot(e,col,ang=30): return lamp('SPOT',e,col,.05,math.radians(ang))
if shot=='walk':
    flora(); W_=mk(); forest(lambda x,y:abs(x-pth(y))<2.1,reeds=620,rclear=lambda x,y:abs(x-pth(y))<1.15); M=[Man(0,3.6,0,0),Man(0,5.9,0,1)]
    def pose(t):
        wat(W_,t); st=t*4.3
        for k,m in enumerate(M): m.y=[3.4,5.5][k]+1.05*t; m.x=pth(m.y)+[-.35,.38][k]; m.yaw=-math.atan(.1*math.cos(m.y/7)); m.pose(st+k*2.1,.85,.07,wob(t,.55,.5,k),0,0,.0,t)
        y=.0+.92*t; look((pth(y)*.8+.1+wob(t,.05,.6),y,1.72+H(pth(y),y)*.6+wob(t,.03,1.1,4)),(pth(y+9)*.8+.1,y+10,1.75+wob(t,.08,.5,2)),wob(t,.008,.8,3),36 if not VT else 30); return dict(L=[(3.5,46,15,1,1,'sun',90)])
if shot in('rise','flee'):
    flora(); W_=mk(); forest(lambda x,y:abs(x-.15*y+.5)<3.4 and y<13 or abs(x)<1.7 and y<17 or (shot=='flee' and y<17 and x>0 and abs(y-7.4)<1.9),reeds=560,rclear=lambda x,y:abs(x)<2.2 and y<10.4); BE=Beast(.15,6.6,.25,1.1); KEY=lamp('AREA',95,(.80,.95,.70),1); KEY.data.size=2.2; aimat(KEY,(-3.0,3.2,3.0),(.2,6.6,1.3)); RIM=lamp('AREA',260,(1,.86,.52),1); RIM.data.size=2; aimat(RIM,(1.6,10.5,4.2),(.15,6.6,1.2)); M=[Man(-1.25,3.0,-.05,0),Man(1.35 if shot=='rise' else -2.05,2.6,.05,1)]
if shot=='rise':
    def pose(t):
        wat(W_,t); u=ss(3.6,6.6,t); u+=.05*math.sin(clampf((t-5.6)/1.6)*math.pi); tr=ss(8.0,10.2,t); hd=ss(7.3,8.6,t)
        BE.yaw=1.25+(math.pi-1.35)*tr; BE.x=.30; ph=(t-8)*4.5 if 8<t<10.2 else None; sn=.10*math.sin(t*3.1)*(1-ss(2.6,3.2,t))
        BE.pose(u,t,ph,.35*math.sin(clampf((t-8)/2.2)*math.pi),look=.95*hd*(1-tr)+.05*math.sin(t*.7)*tr,tilt=sn+.05*(1-u)-.10*ss(2.8,3.4,t)*(1-u)-.10*tr,lean=.10*tr)
        for k,m in enumerate(M): m.y=[2.7,2.2][k]; m.pose(0,0,.02-.06*u,0,0,0,.10*u,t)
        push=ss(0,16,t); look((.05+wob(t,.05,.6),.1+(1.5 if VT else 0)+(1.5-.6*VT)*push+(1.1-.6*VT)*ss(9.5,14,t),1.45+wob(t,.035,.8,4)+.10*u),(.22+wob(t,.04,.5,2),6.6,.86+.50*u+.16*ss(9.5,14,t)),wob(t,.012,.8,3),(38 if not VT else 30)+8*ss(9,15,t)); e=[b.matrix_world.translation.copy() for b in BE.eye]; return dict(L=[(1.5,46,13,1,1,'sun',90)],E=1,eyes=None)
if shot=='flee':
    def pose(t):
        wat(W_,t); g=ss(1.5,2.1,t); d=max(0,t-1.7); run=2.9*d+.5*d*d*(d<1.5)+(1.125+1.5*(d-1.5))*(d>=1.5); BE.yaw=math.pi-.1+(math.pi/2-.05)*ss(1.2,2.0,t); BE.x=.30+run*.98; BE.y=6.6+.12*run; BE.pose(1-.10*g,t,t*8.6 if d>0 else None,1.05*g,look=-.35*ss(.7,1.3,t)*(1-g),tilt=-.05,lean=.38*g)
        for k,m in enumerate(M): m.y=[2.7,2.2][k]-.25*ss(0,1.3,t); m.pose(0,0,-.08,-.35*ss(1.8,3.2,t),0,ss(.2,1.2,t)*(1-.6*ss(3.6,4.8,t)),.12,t)
        look((.05+wob(t,.07,1.1),.35,1.62+wob(t,.04,1.4,4)),(.3+min(2.8,run*.45)*(1 if not VT else 1.5),6.8,1.30+wob(t,.05,1,5)),wob(t,.02,1.2,3),34 if not VT else 28); return dict(L=[(1.5,46,13,1,1,'sun',90)],E=1)
if shot=='stare':       # past the creature's shoulder, back at the two men
    flora(); W_=mk(); forest(lambda x,y:abs(x-pth(y))<2.3 and y<17,y0=3,reeds=560,rclear=lambda x,y:abs(x-pth(y))<1.6 and y<14); BE=Beast(-.62,1.95,.0,1.6); M=[Man(-.1,8.6,math.pi,0),Man(1.55,9.3,math.pi+.1,1)]; KEY=lamp('AREA',150,(1,.90,.62),1); KEY.data.size=2; aimat(KEY,(2.8,3.8,3.2),(.8,9,1.3)); RIM=lamp('AREA',60,(.75,.95,.70),1); aimat(RIM,(1.6,3.6,2.9),(-.5,1.95,1.7))
    def pose(t):
        wat(W_,t); BE.pose(1,t,None,0,look=-.12+.05*math.sin(t*.8),tilt=-.05)
        for k,m in enumerate(M): b=ss(.8+k*.5,2.2+k*.5,t); m.y=[8.3,9.0][k]+.45*b; m.pose(t*4 if .8<t<2.7 else 0,.35 if .8<t<2.7 else 0,-.06,0,.04,0.,.10,t)
        look((.38+wob(t,.04,.7),.05+.30*ss(0,6,t),1.92+wob(t,.03,.8,4)),(.55,9,1.45+wob(t,.04,.6,5)),wob(t,.01,.9,3),40 if not VT else 30); return dict(L=[(-2,50,14,1,.8,'sun',90)])
if shot in('boat','lone'):
    flora(); W_=mk(); cv=lambda y:-1.2*math.sin(y/11)
    forest(lambda x,y:abs(x-cv(y)*(shot=='boat'))<(2.7 if y<30 else 1.8) and y<(60 if shot=='boat' else 24),y0=1,reeds=420,keep=.62)
    BO=emp(); V=[];F=[]; n=15
    for i in range(n+1):
        y=-2.0+4.0*i/n; q=abs(y)/2; wd=.62*(1-.55*ss(.35,1,max(0,y/2)))*(1-.10*ss(.6,1,max(0,-y/2))); up=.20*ss(.55,1,max(0,y/2))
        for a,zz in((-1,.42),(-.86,.02),(.86,.02),(1,.42),(.93,.42),(.80,.07),(-.80,.07),(-.93,.42)): V.append((a*wd,y,zz+up*(1 if zz>.1 else .7)))
    F=[(i*8+j,i*8+(j+1)%8,i*8+8+(j+1)%8,i*8+8+j) for i in range(n) for j in range(8)]+[tuple(range(8))[::-1],tuple(n*8+j for j in range(8))]; o=mesh('boat',V,F,WDG,False); o.parent=BO; [box(BO,(0,y,.30),(1.02,.26,.03),WDG) for y in(-1.1,.35)]
    for o in bpy.data.objects:
        if o.parent==BO: o.pass_index=3
    if shot=='boat':
        M=[Man(0,0,0,0,False),Man(0,0,0,1,False)]; PAD=emp(); cap(PAD,(0,0,-.75),(0,0,.75),.016,WD); box(PAD,(0,0,-.95),(.15,.02,.42),WD,(0,0,0),.01)
        def pose(t):
            wat(W_,t); y=6.0+.95*t; x=cv(y)*.9; BO.location=(x,y,-.10+.012*math.sin(t*1.7)); BO.rotation_euler=(.008*math.sin(t*1.3),.02*math.sin(t*1.1),-math.atan(-1.2/11*math.cos(y/11)*.9)); c=math.sin(t*2.1)
            for k,m in enumerate(M):
                yy=[-1.1,.35][k]; m.x,m.y=x-math.sin(BO.rotation_euler[2])*yy,y+yy; m.yaw=BO.rotation_euler[2]; m.pose(0,0,.10+(.08*c if k==0 else 0),wob(t,.6,.4,7+k),0,0,1.0,t,z0=-.33+.012*math.sin(t*1.7),arms=((1.0+.25*c,0,-.5),(.9,0,-.5),(1.25+.35*c,0,.15),(.65,0,-.3)) if k==0 else ((.75,0,-.25),(.9,0,-.7),(.75,0,.25),(.9,0,.7)))
            PAD.location=(x+.62,y-.75+.28*c,.42-.10*math.cos(t*2.1)); PAD.rotation_euler=(-.35-.5*c,-.38,0); yy=y-5.6; look((cv(yy)*.7+.35+wob(t,.05,.4),yy,1.75+wob(t,.04,.5,4)),(cv(yy+10)*.85,yy+10,.55+wob(t,.05,.4,2)),wob(t,.012,.5,3),36 if not VT else 28); return dict(L=[(2.5,58,16,1,1,'sun',90)])
    else:
        M=[Man(0,0,0,0,False)]; LAN=lamp('POINT',26,(1,.62,.25),.05); ln=emp(); cap(ln,(0,0,0),(0,0,.12),.045,mat('lan',(1,.6,.2),(9,4.6,1.2))); cap(ln,(0,0,-.03),(0,0,-.015),.06,MET); cap(ln,(0,0,.15),(0,0,.17),.05,MET); BE=Beast(-3.4,15.0,math.pi-.25,.8); FIL=lamp('AREA',26,(.45,.75,.80),1); FIL.data.size=4; aimat(FIL,(-5,3,5),(0,7,.6))
        def pose(t):
            wat(W_,t); y=7.2+.05*t; BO.location=(.55,y,-.10+.010*math.sin(t*1.4)); BO.rotation_euler=(0,.015*math.sin(t*.9),-.55); m=M[0]; m.x,m.y=.55+math.sin(.55)*-.1,y-.1; m.yaw=-.55; m.pose(0,0,.22,.35*math.sin(t*.45),.05,0,1.0,t,z0=-.33,arms=((.75,0,-.25),(.95,0,-.7),(.75,0,.25),(.95,0,.7)))
            q=(.55+math.sin(.55)*1.15,y+math.cos(.55)*1.15,.36); ln.location=q; f=1+.10*math.sin(t*11)+.08*math.sin(t*17+1); LAN.location=(q[0],q[1],q[2]+.35); LAN.data.energy=26*f; BE.z0=0; BE.pose(1,t,None,0,look=-.10,tilt=-.06,z0=-.25); o=ss(4.6,5.0,t)*(1-.95*(6.9<t<7.05)); 
            EYE.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=o
            look((-.25+wob(t,.03,.4),1.7+.55*t/10,1.12+wob(t,.03,.5,4)),(-.55,9,1.15),wob(t,.006,.5,3),34 if not VT else 30); return dict(L=[(*q[:2],q[2]+.06,1,1.1*f,'lamp',60)],E=o)
if shot=='boar':
    for k,(x,y,a) in enumerate(((-.62,3.1,-.35),(-.30,3.95,.10),(-.66,4.75,-.35),(-.28,5.6,.1),(-.70,6.4,-.3))): FOOT.append((x,y,a,1.45,k%2,-.085))
    flora(); W_=mk(); forest(lambda x,y:abs(x)<3.6 and y<15,y0=2,reeds=520,rclear=lambda x,y:abs(x-.3)<2.6 and y<7.2)
    BR=emp(); BR.location=(.95,5.25,H(.95,5.25)+.19); BR.rotation_euler=(0,1.42,1.20); PIG=mat('pig',(.075,.060,.050),None,.7); BRS=mat('brs',(.17,.135,.105),None,.7,.3)
    cap(BR,(0,-.36,0),(0,.34,.03),.26,PIG,.29,(.78,1,1.08)); fur(BR,(0,-.36,0),(0,.34,.03),.262,900,.085,m=BRS,r2=.292,down=(0,-1,-.25),sq=(.78,1,1.08),lift=.45,wid=.0035); cap(BR,(0,.50,.0),(0,.80,-.09),.185,PIG,.085,(.85,1,1)); fur(BR,(0,.50,.0),(0,.80,-.09),.187,330,.06,m=BRS,r2=.087,down=(0,-1,0),sq=(.85,1,1),lift=.4,wid=.0033); cap(BR,(0,.83,-.10),(0,.93,-.125),.062,PIG,.066); [ball(BR,(e*.022,.985,-.125),.012,PUP) for e in(-1,1)]; [cap(BR,(e*.055,.83,-.14),(e*.115,.88,-.055),.016,PLA,.004) for e in(-1,1)]
    for e in(-1,1):
        mesh('ear',[Vector(p) for p in((e*.08,.44,.16),(e*.20,.50,.13),(e*.21,.38,.30))],[(0,1,2)],PIG).parent=BR
        for y0,a in((-.38,-.35),(.26,.30)): cap(BR,(e*.12,y0,-.18),(e*.12,y0+a*.5,-.42),.075,PIG,.045); cap(BR,(e*.12,y0+a*.5,-.42),(e*.12,y0+a*.75,-.66),.040,PIG,.026); cap(BR,(e*.12,y0+a*.75,-.68),(e*.12,y0+a*.80,-.71),.028,PUP,.022)
    for o in bpy.data.objects:
        if o.parent==BR: o.pass_index=3
    M=[Man(-1.75,6.0,-1.1,0,False),Man(-.25,7.2,math.pi-.10,1)]; KEY=lamp('AREA',90,(1,.92,.70),1); KEY.data.size=2.4; aimat(KEY,(-3.0,3.6,2.3),(.3,4.9,.3)); KE2=lamp('AREA',26,(1,.90,.68),1); KE2.data.size=1.2; aimat(KE2,(-.7,3.0,2.4),(-.5,7.0,1.7)); WET=mat('wet',(.010,.013,.010),None,.06,.6)
    for x,y,a,sc_,mi,dp in FOOT:
        v_,f_=foot_mesh(); c_,s_=math.cos(a),math.sin(a); vv=[]
        for p in v_: u_=(-p[0] if mi else p[0])*sc_; w_=p[1]*sc_; X_,Y_=x+u_*c_-w_*s_,y+u_*s_+w_*c_; vv.append((X_,Y_,max(H(X_,Y_),H(x,y)-.02)+.030-abs(p[2])*.0))
        o=mesh('wt',vv,f_,WET,False); o.pass_index=4
    def pose(t):
        wat(W_,t); M[0].pose(0,0,.12,-.25+.1*math.sin(t*.7),-.30,0,1.05,t,arms=((.95,0,.05),(.95,0,-.35),(1.35+.05*math.sin(t*1.6),0,-.1),(.35,0,0))); M[1].pose(0,0,.04,.30+.12*math.sin(t*.8),-.20,0,.0,t); q=ss(0,9,t); look((-.45+.40*q+wob(t,.02,.6),.25+.62*q,1.85-.15*q+wob(t,.02,.7,4)),(.0,5.2,.62+.06*q),wob(t,.008,.7,3),31+2*q if not VT else 28); return dict(L=[(2,46,13,1,.7,'sun',90)])
def handset(P,e=1,sk=None):        # a real right hand and sleeve, wrist at the origin, fingers toward +y, palm down
    d=loadnpz('man0'); V=(d['V1']*.75+d['V2']*.25).astype(np.float64); W=d['W']; J={n:v for n,v in zip(d['JN'],d['J'])}; w=J['wrist.R'].astype(np.float64); sel=W[:,14]+W[:,13]>.5; ob=d['M']//100; Fc=[(tuple(int(q) for q in f if q>=0),int(o)) for f,o in zip(d['F'],ob) if sel[f[f>=0]].all() and o in(0,3)]; used=sorted({q for f,_ in Fc for q in f}); ix={q:i for i,q in enumerate(used)}
    U=V[used]-w; co_=np.stack([U[:,1],-U[:,2],U[:,0]],1); o=mesh('hand',co_,[tuple(ix[q] for q in f) for f,_ in Fc],[SK,CO[0]]); o.data.polygons.foreach_set('material_index',np.int32([0 if k==0 else 1 for _,k in Fc])); m=o.modifiers.new('s','SUBSURF'); m.levels=m.render_levels=2; o.parent=P; o.pass_index=3; return o
if MACRO:
    if shot=='pour': FOOT[:]=[(0,.02,.12,1.,0,-.040)]
    G_=ground(); GB=[v.co.z for v in G_.data.vertices]; W_=water(-.045 if shot=='pour' else -.026,.97); 
    for _ in range(90 if shot=='pour' else 70):
        a,b=R.uniform(-1.3,1.3),R.uniform(-.7,3.2)
        if math.hypot(a,b-.02)<.36 or b<-.22 or (abs(a)<.3 and b<.3): continue
        V=[];F=[]; k=len(V); L=R.uniform(.05,.12); u=Vector((R.gauss(0,1),R.gauss(0,1),0)).normalized(); v=Vector((-u.y,u.x,0)); V=[u*-L,v*L*.32+Vector((0,0,.012)),u*L,-v*L*.32+Vector((0,0,.010))]; o=mesh('lf',V,[(0,1,2,3)],R.choice((LEAF2,BK,WDG)),False); o.location=(a,b,H(a,b)+.006); o.rotation_euler=(R.gauss(0,.2),R.gauss(0,.2),R.random()*6)
    if shot=='pour':
        import numpy as _n
        U=_n.linspace(-.17,.17,150); Vv=_n.linspace(-.17,.21,166); from foot import prof as _pf
        pv=[(u,v,0) for v in Vv for u in U]; pf=[(j*150+i,j*150+i+1,j*150+151+i,j*150+150+i) for j in range(165) for i in range(149)]; PL=mesh('pl',pv,pf,PLA); HH=_n.array([[H(u,v) for u in U] for v in Vv]); _c,_s=math.cos(-.12),math.sin(-.12); _g=_n.meshgrid(U,Vv); _a,_b=_g[0],_g[1]-.02; OUTS=_pf(_a*_c-_b*_s,_a*_s+_b*_c)[1]>.010
        CUP=emp(); V=[];F=[]; tube(V,F,[Vector((0,0,z)) for z in(0,.005,.06,.115,.118)],.042,.042,24); me=mesh('cup',V,F,TIN); me.parent=CUP; [(tube(rv,rf,[Vector((0,0,zz)),Vector((0,0,zz+.004))],.0445,.0445,24),setattr(mesh('rib',rv,rf,TIN),'parent',CUP)) for zz in(.022,.040,.058,.076,.112) for rv,rf in[([],[])]]; cap(CUP,(0,0,.030),(0,0,.030001),.036,TIN); ball(CUP,(0,0,.092),.040,PLA,(1,1,.12)); V=[];F=[]; tube(V,F,[Vector((.040,0,.098)),Vector((.060,0,.100)),Vector((.070,0,.085)),Vector((.070,0,.045)),Vector((.060,0,.026)),Vector((.040,0,.026))],.0045,.0045,10); hd_=mesh('hdl',V,F,TIN); hd_.parent=CUP; hd_.pass_index=3; me.pass_index=3; HN=emp(CUP,(.139,-.026,.060)); HN.rotation_euler=Matrix(((0,-1,0),(0,0,-1),(1,0,0))).to_euler(); handset(HN,1); STR=emp(); cap(STR,(0,0,0),(0,0,-1),.0085,PLA,.0065); RUL=box(None,(-.205,.02,.012),(.034,.30,.006),WD)
        for i in range(11): box(None,(-.205+.008,-.125+i*.029,.0155),(.016,.0016,.001),PUP)
        def pose(t):
            wat(W_,t); f=ss(1.8,8.0,t); lv=-.058+.062*f; r=.03+.30*ss(1.8,7.2,t); px,py=.012*math.sin(t*1.7),.02+.055*math.sin(t*.9)*ss(2,3.5,t); gu=_n.meshgrid(U,Vv); wv=.0012*_n.sin(gu[0]*60+t*2)*_n.sin(gu[1]*50-t*1.6)
            z=_n.where(_n.hypot(gu[0]-px*.5,gu[1]-.02)<r+.012*_n.sin(_n.arctan2(gu[1],gu[0])*5+t*.3),lv+wv,-.2); z=_n.where((HH>z)|OUTS,-.12,z); PL.data.vertices.foreach_set('co',_n.dstack([gu[0],gu[1],z]).astype(_n.float32).ravel()); PL.data.update(); PL.hide_render=t<1.75
            tl=ss(.6,1.7,t)*(1-ss(7.6,8.4,t)); up=ss(7.8,9.2,t); CUP.location=(.105+px+.10*up+.12*(1-ss(0,1.2,t)),py-.035-.10*up,.165+.20*up+.10*(1-ss(0,1.2,t))); CUP.rotation_euler=(-.15*tl,-1.42*tl,.35); bpy.context.view_layer.update(); lip=CUP.matrix_world@Vector((-.041,0,.114)); on=1.55<t<7.7; STR.location=lip if on else (9,9,9); STR.scale=(1+.15*math.sin(t*13),1,max(.02,lip.z-lv)*ss(1.55,1.8,t))
            q=ss(0,10,t); look((.02+.05*q+wob(t,.004,.6),-.44+.06*q,.54-.08*q+wob(t,.003,.7,4)),(.0,.035,-.02),wob(t,.006,.6,3),40 if not VT else 34); return dict(L=[(3,40,16,1,.35,'sun',90)])
if shot in('shoe','stomp'):
    LEA=vary(mat('lea',(.115,.060,.030),None,.45,.5),(.055,.032,.018),14,.35,.65,.14,60); RES=vary(mat('resin',(.42,.33,.20),None,.30,.6),(.28,.21,.12),22,.35,.65,.10,50); LAC=mat('lace',(.36,.30,.20)); SOL=mat('sole',(.030,.026,.022),None,.6,.3)
    def shoe():       # an old lace-up work shoe, heel at -y, with the carved foot bolted under it. sole at z=0
        P=emp(); V=[];F=[]; n=26; k=20; L=[]
        for i in range(n+1):
            y=-.145+.30*i/n; s=i/n; hw=.036+.016*math.sin(min(1,s/.75)*math.pi/2)*(1-.0*s)-.004*math.exp(-((s-.42)/.14)**2); hw*=math.sqrt(max(.02,1-max(0,(s-.80)/.20)**2.2))*math.sqrt(max(.05,1-max(0,(.10-s)/.10)**2)); ht=.092 if s<.36 else lerp(.092,.050,ss(.36,.74,s)); ht*=(1-max(0,(s-.86)/.14)**2*.75); L.append((y,hw,ht))
            for j in range(k+1): a=math.pi*j/k; c,sn=math.cos(a),math.sin(a); V.append((hw*(abs(c)**.8)*(1 if c>0 else -1),y,.004+ht*sn**.72))
        F=[(i*(k+1)+j,i*(k+1)+j+1,(i+1)*(k+1)+j+1,(i+1)*(k+1)+j) for i in range(n) for j in range(k)]+[tuple(range(k+1)),tuple((n*(k+1)+j) for j in range(k+1))[::-1]]; mesh('up',V,F,LEA).parent=P
        V=[];F=[]; q=24
        for r_,z,o in((.043,.070,0),(.041,.098,0),(.042,.126,-.003),(.0445,.140,-.004),(.039,.139,-.004),(.036,.11,0),(.030,.075,0)):
            for j in range(q): a=6.2832*j/q; V.append((r_*math.cos(a),-.088+o+r_*1.28*math.sin(a),z+.006*math.sin(a)))
        F=[(i*q+j,i*q+(j+1)%q,(i+1)*q+(j+1)%q,(i+1)*q+j) for i in range(6) for j in range(q)]+[tuple(6*q+j for j in range(q))]; mesh('shaft',V,F,LEA).parent=P
        V=[];F=[]                                  # welt and sole
        for z in(-.014,.006):
            for y,hw,_ in L: V+=[(-hw-.005,y*1.02,z),(hw+.005,y*1.02,z)]
        m=n+1; F=[(2*i,2*i+1,2*i+3,2*i+2)[::-1] for i in range(n)]+[(2*m+2*i,2*m+2*i+1,2*m+2*i+3,2*m+2*i+2) for i in range(n)]+[(2*i,2*i+2,2*m+2*i+2,2*m+2*i) for i in range(n)]+[(2*i+1,2*m+2*i+1,2*m+2*i+3,2*i+3) for i in range(n)]+[(0,1,2*m+1,2*m),(2*n,2*m+2*n,2*m+2*n+1,2*n+1)]; mesh('welt',V,F,SOL,False).parent=P
        for i in range(5): y=.050-.026*i; z=.066+.0092*i+.002; cap(P,(-.020,y,z),(.020,y-.012,z+.003),.0024,LAC); cap(P,(.020,y,z),(-.020,y-.012,z+.003),.0024,LAC)
        [cap(P,(0,-.055,.118),(e*.034,-.03,.112),.0022,LAC) for e in(-1,1)]; [cap(P,(e*.034,-.03,.112),(e*.045,-.015,.082),.0022,LAC) for e in(-1,1)]
        v,f=foot_mesh(th=.034); K=1.28; o=mesh('res',[(-a*K,(b)*K+.022,-.015-c*1.25) for a,b,c in v],f,RES); o.parent=P; [cap(P,(x,y,-.052),(x,y,-.0585),.006,MET) for x,y in((0,-.06),(0,.045))]; return P
    SH_=shoe()
for o in bpy.data.objects:
    if shot in('shoe','stomp') and o.parent==SH_: o.pass_index=3
if shot=='shoe':
    TB=vary(mat('tb',(.20,.125,.065),None,.45,.4),(.13,.080,.042),3,.4,.6,.2,40); box(None,(0,.6,-.03),(3.2,2.4,.06),TB); [box(None,(0,y,.0005),(3.2,.004,.002),PUP) for y in(-.12,.18,.48,.78)]; box(None,(0,2.4,.9),(6,.1,2.4),mat('wall',(.055,.060,.045))); LK=spot(34,(1,.80,.52),58); aimat(LK,(-.55,-.35,1.05),(0,.05,.12)); RM=lamp('AREA',7,(.45,.80,.70),1); RM.data.size=.6; aimat(RM,(.8,.75,.55),(0,.05,.12)); PV=emp(); SH_.parent=PV
    def pose(t):
        a=ss(1.8,4.6,t); yaw=lerp(-1.05,.62,a)+.16*math.sin(t*.5)*(1-a)-.42*ss(5.2,9,t); PV.location=(0,.05,lerp(.074,.235,a)+.006*math.sin(t*1.3)*a); PV.rotation_euler=Euler((lerp(0,-1.40,a),math.pi*ss(2.0,4.8,t),yaw)); SH_.location=(0,0,-.02*a); q=ss(0,9,t); look((.0+wob(t,.004,.5),-.86-.10*a+.12*q,.40-.12*q+wob(t,.003,.6,3)),(.0,.05,lerp(.07,.235,a)),0,(46-12*a+3*q) if not VT else 32+3*q); return dict(L=[(-.55,-.35,1.05,1,.0,'lamp',60)])
if shot=='stomp':
    LG=emp(); cap(LG,(0,-.088,.12),(0,-.10,.75),.047,PT[1],.075); LG.parent=SH_; vz=G_.data.vertices; import numpy as _n; co_=_n.zeros(len(vz)*3,_n.float32); vz.foreach_get('co',co_); co_=co_.reshape(-1,3); near=_n.nonzero((abs(co_[:,0])<.34)&(abs(co_[:,1]-.02)<.36))[0]; from foot import prof as _pf; K=1.28
    YA=2.55; c_,s_=math.cos(-YA),math.sin(-YA); dx,dy=co_[near,0],co_[near,1]-.0; u_=(dx*c_-dy*s_)/K; v_=(dx*s_+dy*c_-.022)/K; p_,d_=_pf(-u_,v_); prf=p_-.22*_n.exp(-((d_-.016)/.011)**2)*(d_>0); SPL=[(emp(),R.uniform(0,6.28),R.uniform(.25,.85),R.uniform(.5,1.2),R.uniform(.004,.010)) for _ in range(34)]; [ball(e,(0,0,0),r,MUD) for e,_,_,_,r in SPL]; KEY=lamp('AREA',5,(1,.92,.72),1); KEY.data.size=.6; aimat(KEY,(-.9,-.5,.8),(0,.02,0))
    v_,f_=foot_mesh(); vv=[]
    from mathutils.kdtree import KDTree; kd=KDTree(len(near)); [kd.insert((co_[q,0],co_[q,1],0),i_) for i_,q in enumerate(near)]; kd.balance()
    for a_,b_,_c in v_: X_,Y_=-a_*K,b_*K+.022; X_,Y_=X_*math.cos(YA)-Y_*math.sin(YA),X_*math.sin(YA)+Y_*math.cos(YA); r_=kd.find((X_,Y_,0)); vv.append((X_,Y_,float(co_[near[r_[1]],2]-.045*prf[r_[1]]*1.1)+.004))
    PRN=mesh('prn',vv,f_,MUD,False); PRN.pass_index=5
    def pose(t):
        wat(W_,t); T0,T1=1.15,3.4; dn=ss(-.5,T0,t)**2; up=ss(T1,T1+1.5,t); z=.27*(1-dn)+.50*up; pr=clampf((t-T0+.10)/.16)*(1-.0)
        SH_.location=(.05*(1-dn)-.06*up,.12*(1-dn)+.30*up,.030+z-.040*pr*(1-up)); SH_.rotation_euler=(.25*(1-dn)-.40*math.sin(up*math.pi*.5),0,YA); PRN.hide_render=t<T0+.3; c=co_.copy(); c[near,2]-=.045*prf*pr*(1+.10*ss(T0,T0+1,t)); vz.foreach_set('co',c.ravel()); G_.data.update()
        for e,a,sp,vu,r in SPL: q=t-T0; on=0<q<1.; e.location=(math.cos(a)*(.12+sp*q),.02+math.sin(a)*(.15+sp*q),max(-.02,.01+vu*q-2.9*q*q)) if on else (9,-9,-9)
        k=.012*math.exp(-max(0,t-T0)*7)*(t>T0); look((-.16+.10*ss(0,8,t)+wob(t,.004,.6)+k*math.sin(t*60),-.74+.30*ss(3.6,6.5,t),(.36+.36*ss(3.6,6.0,t))+k*math.cos(t*50)),(.0,-.05*ss(3.6,6,t),.06-.06*ss(3.6,5.5,t)),wob(t,.008,.6,3),38-3*ss(4,6,t) if not VT else 32); return dict(L=[(3,40,16,1,.35,'sun',90)])
if shot=='blind':
    flora(); W_=mk(); forest(lambda x,y:abs(x+.3)<3.6 and y<14 or math.hypot(x-2.4,y-5.4)<1.7,y0=3,reeds=520,rclear=lambda x,y:abs(x+.3)<2.6 and y<9.6); tx,ty=2.45,5.4; r=0; [inst(m,tx,ty,1.15,-.05,.6) for m in TR[1]]
    PF=emp(); PF.location=(tx-.95,ty-.15,3.05); [box(PF,(0,-.42+.17*i,0),(1.25,.15,.035),WDG) for i in range(6)]; [box(PF,(x,0,-.05),(.07,1.05,.07),WDG) for x in(-.5,.5)]; [cap(PF,(x,-.40,-.05),(.72,-.15,-.85),.030,WDG) for x in(-.5,)]; [box(None,(tx-.42,ty-.52,.35+.36*i),(.44,.05,.05),WDG) for i in range(8)]; M=[Man(tx-.95,ty-.2,.75,0)]
    GT=emp(); gx,gy=-.75,5.9; GT.rotation_euler=(0,0,1.45); GT.location=(gx,gy,H(gx,gy)); GO=mat('goat',(.62,.60,.55)); GO2=mat('goat2',(.70,.68,.63),None,.8); BD=emp(GT,(0,0,.56)); cap(BD,(0,-.26,0),(0,.24,.02),.155,GO,.150,(.82,1,1.05)); fur(BD,(0,-.26,0),(0,.24,.02),.157,420,.07,m=GO2,down=(0,-.2,-1),sq=(.82,1,1.05),wid=.0035)
    for e in(-1,1):
        for y0 in(-.27,.24): cap(BD,(e*.075,y0,-.10),(e*.08,y0+(.02 if y0<0 else 0),-.32),.045,GO,.026); cap(BD,(e*.08,y0+(.02 if y0<0 else 0),-.32),(e*.08,y0,-.52),.024,GO,.020)
    cap(BD,(0,-.40,.10),(0,-.48,.16),.025,GO,.015); NK=emp(BD,(0,.28,.10)); cap(NK,(0,0,0),(0,.16,.22),.075,GO,.055); HG=emp(NK,(0,.18,.27)); cap(HG,(0,-.01,.02),(0,.17,-.05),.060,GO,.034); [cap(HG,(e*.05,-.02,.04),(e*.14,-.05,.0),.018,GO,.010) for e in(-1,1)]; [cap(HG,(e*.025,-.02,.07),(e*.05,-.13,.17),.014,HORN,.005) for e in(-1,1)]; fur(HG,(0,.12,-.06),(0,.13,-.10),.015,26,.10,m=GO2,down=(0,-.1,-1)); [ball(HG,(e*.050,.05,.025),.010,PUP) for e in(-1,1)]; cap(None,(gx-1.05,gy-.55,-.1),(gx-1.05,gy-.55,.62),.028,WD); ROPE=[Vector((gx-1.05,gy-.55,.40)).lerp(Vector((gx-.36,gy-.02,H(gx,gy)+.76)),s/8)-Vector((0,0,.30*math.sin(s/8*math.pi))) for s in range(9)]; V=[];F=[]; tube(V,F,ROPE,.009,.009,6); mesh('rope',V,F,LAC if 'LAC' in globals() else CNV)
    for o in bpy.data.objects:
        q=o
        while q.parent: q=q.parent
        if q in(GT,PF) and o.type!='EMPTY': o.pass_index=3
    K1=lamp('AREA',55,(.50,.80,.88),1); K1.data.size=3; aimat(K1,(-4.5,2.5,6.5),(.3,6,1.5)); K2=lamp('AREA',30,(.55,.85,.90),1); K2.data.size=1.5; aimat(K2,(-1.6,3.4,3.6),(1.4,5.3,3.6)); K3=lamp('AREA',16,(.70,.90,.90),1); K3.data.size=1.; aimat(K3,(-2.2,3.2,2.2),(gx,gy,.6))
    def pose(t):
        wat(W_,t); M[0].pose(0,0,.10,.35*math.sin(t*.6),-.30,.15,1.0,t,z0=3.07-.46); NK.rotation_euler=(-.5*ss(1,2,t)*(1-ss(4.2,4.8,t))+.05*math.sin(t*1.6),0,.7*ss(4.6,5.2,t)); HG.rotation_euler=(.10*math.sin(t*5)*(t<4.2),0,.6*ss(4.9,5.4,t)); q=ss(0,8,t); look((-2.6+.7*q+wob(t,.04,.4),-1.6+.3*q,1.25+.35*q),(.25,6.0,1.95+.05*q),wob(t,.008,.5,3),29 if not VT else 27); return dict(L=[(-5,46,17,1,.55,'moon',90)])
if shot=='camp':
    flora(); W_=mk(); forest(lambda x,y:abs(x)<4.4 and y<12.5 or abs(x-.4)<1.8 and y<20,y0=2,reeds=560,rclear=lambda x,y:abs(x)<4.0 and y<9.6); fx,fy=-.75,5.9; fz=H(fx,fy); LOG=[cap(None,(fx+math.cos(a)*.38,fy+math.sin(a)*.38,fz+.05),(fx-math.cos(a)*.05,fy-math.sin(a)*.05,fz+.13),.055,WD,.045) for a in(.2,1.5,2.7,4.0,5.2)]
    FL_=[mat(f'fl{k}',(1,.5,.1),((1.7,.48,.05),(2.3,.95,.12),(2.6,1.7,.45))[k]) for k in range(3)]; FLM=[(ball(None,(fx,fy,fz+.2),.1,FL_[i%3]),R.uniform(0,6.28),R.uniform(.02,.20),R.uniform(4,8)) for i in range(11)]; FIRE=lamp('POINT',150,(1,.52,.18),.18)
    tz=H(-3.0,7.6); mesh('tent',[(-4.1,6.6,tz),(-1.9,6.9,tz),(-4.3,9.4,tz),(-2.1,9.6,tz),(-3.0,6.55,tz+1.35),(-3.2,9.6,tz+1.35)],[(0,2,5,4),(1,4,5,3),(2,3,5)],CNV,False); cap(None,(-3.0,6.5,tz),(-3.0,6.5,tz+1.42),.022,WD)
    M=[Man(1.25,5.0,.1,0),Man(-2.0,4.9,-1.0,1,False)]; TOR=spot(700,(1,.95,.82),26); MZ=lamp('POINT',0,(1,.80,.45),.1); BE=Beast(1.0,13.9,math.pi+.05,.55); FI2=lamp('AREA',22,(.40,.70,.78),1); FI2.data.size=4; aimat(FI2,(4,2,5),(.4,8,.8))
    def pose(t):
        wat(W_,t); f=1+.16*math.sin(t*11)+.12*math.sin(t*17.3+1)+.10*math.sin(t*7.1); FIRE.location=(fx+.03*math.sin(t*9),fy-.05,fz+.55); FIRE.data.energy=150*f
        for o,a,r,s in FLM: q=(t*1.9+a)%1.; o.location=(fx+math.cos(a)*r*(1-q)+.03*math.sin(t*s+a),fy+math.sin(a)*r*(1-q),fz+.10+.62*q); k=(1-q)**.8; o.scale=(.75*k+.05,.75*k+.05,1.7*k+.1)
        go=max(0,t-6.0); st=ss(4.2,5.0,t); m=M[0]; m.y=5.0+min(8.5,1.15*go+.10*go*go); m.x=1.25-.12*min(6,go); m.yaw=.1; vis=m.y<13.2; m.pose(go*5.6 if go>0 else 0,.85*clampf(go*2),.12 if go>0 else 0,wob(t,.3,.5)*(1-st),0,.15+.80*st,(1-ss(3.4,4.2,t))*.95,t)
        n=M[1]; n.pose(0,0,.15,-1.1*ss(2.2,3.0,t)*.6,0,0,1.0,t,arms=((.95,0,-.2),(.9,0,-.6),(.95,0,.2),(.9,0,.6))); TOR.data.energy=0
        o=ss(1.6,1.9,t)*(1-(3.5<t<3.62))*(1-ss(9.0,9.3,t)); EYE.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=1.6*o; BE.y=13.9 if t<9.35 else 60; BE.pose(1,t,None,0,look=.08*math.sin(t*.6),tilt=-.06)
        sh=[11.6,12.35,13.5]; mz=max([math.exp(-max(0,t-s)*14)*(t>=s-1e-6) for s in sh]); MZ.location=(.55,12.6,1.5); MZ.data.energy=800*mz
        q=ss(0,16,t); look((.35+wob(t,.05,.5),-.5+1.7*q,1.45+wob(t,.03,.6,4)),(.25+.25*ss(6,10,t),9,1.12+.10*q),wob(t,.008,.5,3)+.01*mz,33+7*ss(6,13,t) if not VT else 29); return dict(L=[(fx,fy,fz+.35,1,1.0*f,'fire',70),(.55,12.6,1.5,1,1.6*mz,'fire',60)],E=o*1.2,mz=mz)
if shot=='film': EYE.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=0
if shot=='film':        # looking down from a tree, a dark shape far off behind the trunks
    flora(); W_=mk(); forest(lambda x,y:math.hypot(x,y)<11.5 or (abs(y-24.5)<1.9) or (y<21 and abs(x+.0)<4.5 and R.random()<.7),x0=-26,x1=26,y0=3,y1=58,step=3.6,keep=.55,reeds=420,rclear=lambda x,y:y<4); BE=Beast(-9,24.5,-math.pi/2,.55); 
    for x in(-5.9,-3.3,.6,3.9): tree(x+R.uniform(-.3,.3),21.6+R.uniform(-.6,.6),1.)
    def pose(t):
        wat(W_,t); d=max(0,t-1.4); BE.x=-7.6+1.62*d; BE.pose(.94,t,t*4.0,.62,look=0,tilt=.02,lean=.16); p=min(1,d/8); look((0+wob(t,.05,1.2),.2,5.2+wob(t,.05,1.1,4)),(-2.6+4.6*ss(.8,9,t)+wob(t,.9,1.0,5),24.5,1.7+wob(t,.6,1.1,6)),wob(t,.03,1.,3),56 if not VT else 46); return dict(L=[(4,60,17,1,.6,'sun',90)])

if os.environ.get('CU'):
    _p=pose
    def pose(t): r=_p(t); h=BE.hd.matrix_world.translation; bpy.context.view_layer.update(); h=BE.hd.matrix_world.translation.copy(); f=BE.hd.matrix_world.to_3x3()@Vector((0,1,0)); look(h+f.normalized()*1.5+Vector((.35,0,.10)),h+Vector((0,0,-.10)),0,50); return r

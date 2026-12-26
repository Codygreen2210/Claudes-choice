CLR=lambda px,py,r=26:(lambda x,y:any(math.hypot(x-a,y-b)<q+2 for a,b,q,_ in DOM) or math.hypot(x-px,y-py)<r)
FLAP=lambda t,f=2.0,a=34:(lambda s,c:dict(flap=8+a*s,bend=.16*c,cup=.25+.2*c,lift=10-8*s))(math.sin(6.2832*f*t),math.cos(6.2832*f*t))
def key(o,e,p,t): o.data.energy=e; aimat(o,p,t)
if shot=='cruise':          # the Chevy, riding around the old plant
    for a in((-17,34),(17,58),(-17,82),(17,118)): dome(*a)
    night(.07,1.7,50,-28); ground(-40,300); tufts(7000,-10,150); bares(); PL=plant(-27,205,.30); forest(-30,240,9.,30,5.0,clear=CLR(-27,203,28)); [domefront(a,b) for a,b,_,_ in DOM]; hills(); car=Car(1.25,0); HD=heads(car,3200,3.2); P=riders(car); KW=lamp('AREA',0,(.92,.95,1),5)
    def pose(t):
        y=7.2*t; car.set(1.25,y,0,.008*math.sin(t*2.3),.006*math.sin(t*3.1),.010*math.sin(t*5.3),y); q=ss(0,12,t); key(KW,520,(-6,y-3,5),(1.2,y,1)); P['linda'].pose(0,0,0,.35*math.sin(t*.45),0,0,SEAT['linda'][2]-P['linda'].hz,t,sit=1); P['linda'].put()
        cp=(lerp(-4.4,-3.0,q)+wob(t,.05,.5),y-6.4-.10*t,1.95+wob(t,.04,.7,4)) if not VT else (-1.7+wob(t,.04,.5),y-8.2,2.0+wob(t,.04,.7,4)); look(cp,(2.6-1.6*q if not VT else 2.9-.8*q,y+9,1.75 if not VT else 1.5),wob(t,.006,.6,3),27 if not VT else 30); return dict(L=carL(car,0,.85),stars=1)
if shot in('stand','sweep','gone','rise'):
    [dome(*a) for a in((19,30),(19,62))]; night(.05,1.0,50,-28); ground(-40,220); tufts(8000,-8,60); bares(); PL=plant(-17,33,.24); forest(-24,170,9.,34,4.8,clear=CLR(-17,31,27)); [domefront(a,b) for a,b,_,_ in DOM]; hills(); car=Car(1.2,0); HD=heads(car,420,3.0)
if shot in('stand','gone'):
    P=riders(car); M=Moth(.65,10.6,math.pi-.10); GL=lamp('AREA',0,(1,.95,.86),1.2); IN=lamp('POINT',0,(.8,.9,1),.3)
    if shot=='gone': [setattr(o,'hide_render',True) for o in(M.o,M.wing[0].o,M.wing[1].o,*[c for c in M.hd.children])]
    def pose(t):          # seen from the back seat, between the two in front
        jk=.022*math.exp(-t*1.6)*math.cos(t*7); car.set(1.2,-1.6*(1-ss(-.4,.8,t)),0,0,jk,0,0); a=ss(5.2,7.6,t); M.move((.65,10.6),0,0,.10*ss(2,4,t),.16*math.sin(t*.7)-.05,.05,fold=lerp(1.,.42,a)+.02*math.sin(t*2.1),flap=-6,t=t); key(GL,26,(1.0,3.2,.8),(.65,10.6,1.3)); IN.location=(1.2,.9,1.02); IN.data.energy=1.0
        P['roger'].pose(0,0,.06,.05*math.sin(t*.6),0,0,SEAT['roger'][2]-P['roger'].hz,t,sit=1); drive_(P['roger'],car); P['roger'].put(); P['linda'].pose(0,0,.05*ss(1,2,t),-.12,0,0,SEAT['linda'][2]-P['linda'].hz,t,sit=1); P['linda'].put()
        q=ss(0,9,t); y0=car.root.location.y; look((1.2+.02+wob(t,.008,.6),y0-1.18+.50*q,1.235+.02*q+wob(t,.006,.7,4)),(.80,10,1.42 if not VT else 1.05),wob(t,.006,.6,3),lerp(30,37,q) if not VT else lerp(46,58,q)); return dict(E=M.glow(ss(.1,.7,t)) if shot=='stand' else [],stars=1)
if shot=='sweep':          # lights off, lights on: the eyes only shine back
    M=Moth(.2,8.2,math.pi+.05); GL=lamp('AREA',0,(1,.95,.86),1.2); ONS=[(3.1,5.3),(6.9,30)]
    def pose(t):
        v=max(ss(a,a+.12,t)*(1-ss(b,b+.12,t)) for a,b in ONS); [setattr(l.data,'energy',420*v) for l in HD]; M.move((.2,8.2),0,0,0,.10*math.sin(t*.6),.03,fold=1-.03*math.sin(t*1.7)**2,t=t); key(GL,24*v,(1.0,2.9,.8),(.2,8.2,1.3)); q=ss(0,12,t); look((-1.7+.3*q+wob(t,.02,.5),-.6+1.2*q,1.55+wob(t,.015,.6,4)),(.35,8.2,1.25 if not VT else 1.1),wob(t,.006,.5,3),lerp(31,36,q) if not VT else 32); return dict(L=carL(car,v),E=M.glow(v),stars=1)
if shot=='rise':          # it was waiting for them
    P=riders(car); M=Moth(-1.3,12.5,math.pi); GL=lamp('AREA',0,(1,.95,.86),2.5); KW=lamp('AREA',0,(.92,.95,1),5)
    def path(t):
        if t<2.6: return V3(-1.3,12.5,M.hz),0.
        u=clampf((t-2.6)/1.75); a=V3(-1.3,12.5,1.2).lerp(V3(1.2,-1.0,4.3),u**1.25); a.z=lerp(1.2,3.9,ss(0,.55,u))+.35*math.sin(u*3.14); w=max(0,t-4.15); a+=V3(0,-1.6*ss(0,.8,w),0)+V3(0,0,2.2*w+3.2*w*w); return a,ss(0,.45,u)*(1-ss(4.0,4.9,t))
    def pose(t):
        p,f=path(t); op=ss(.9,1.9,t); cr=.55*ss(1.9,2.4,t)*(1-ss(2.45,2.7,t)); fl=FLAP(t-2.55,1.9 if t<4.2 else 2.3,40) if t>2.55 else dict(flap=-4,lift=12*op)
        if t<2.6: M.move((-1.3,12.5),fold=1-op,crouch=cr,yaw=math.pi,t=t,**fl)
        else: M.move(p,air=1,fold=0,pitch=1.15*f,yaw=math.pi,trail=ss(2.6,3.1,t),t=t,**fl)
        key(GL,40,(.6,3.0,.9),(-1.3,12.5,1.4)); key(KW,320+420*ss(3,4.5,t),(-3.5,p.y-8,p.z+1),(p.x,p.y,p.z)); g=ss(3.2,5.6,t); tz=lerp(1.55,p.z*.86,ss(3.3,4.6,t)); q=ss(0,8,t)
        look((2.9-.4*q+wob(t,.03,.5),-9.6+.6*q,2.05+wob(t,.025,.5,4)),(lerp(-.2,1.0,ss(3,4.6,t)),lerp(9,lerp(9,p.y,.86),ss(3.3,4.6,t)),tz),wob(t,.008,.6,3),(29 if not VT else 25)); return dict(L=carL(car,0,.8),E=M.glow(),stars=1)
if shot in('spread','face'):
    night(.035,.5,50,-28); PL=plant(-1.2,-17.2,math.pi); ground(-30,40); tufts(5200,-9,9,.5,3.6,.10,.30); M=Moth(); L1=lamp('SPOT',0,(1,.95,.86),.05,SPH(48)); L2=lamp('SPOT',0,(1,.95,.86),.05,SPH(48)); KW=lamp('AREA',0,(.9,.94,1),2.2)
if shot=='spread':
    def pose(t):
        a=ss(3.2,5.2,t); s_=math.sin(max(0,t-5.2)*2.4)*math.exp(-max(0,t-5.2)*.5); M.move((0,0),0,0,.02,.10*math.sin(t*.7)*(1-a),.04,fold=1-a,flap=-4+7*s_,lift=8*a+3*s_,bend=.05*s_,t=t); [flash(l,(x,8.6,.82),(-x*.7,-8.6,.36)) for l,x in((L1,-.74),(L2,.74))]; L1.data.energy=1250; L2.data.energy=900; key(KW,46,(-3.6,3.4,3.0),(0,0,1.2)); q=ss(0,14,t)
        look((.10*q+wob(t,.012,.5),6.6-.25*q,1.30+wob(t,.010,.6,4)),(0,0,1.16),wob(t,.004,.5,3),35 if not VT else 30); return dict(E=M.glow())
if shot=='face':
    def pose(t):
        M.move((0,0),0,0,.05,.14*math.sin(t*.55),.02,fold=.97+.03*math.sin(t*1.3),t=t); [flash(l,(x,8.6,.82),(-x*.7,-8.6,.95)) for l,x in((L1,-.74),(L2,.74))]; L1.data.energy=420; L2.data.energy=160; key(KW,7,(-1.8,1.3,2.5),(0,0,1.75)); q=ss(0,9,t); look((.30-.16*q+wob(t,.006,.5),lerp(1.95,1.50,q),1.83+wob(t,.005,.6,4)),(0,0,1.775 if not VT else 1.70),wob(t,.006,.5,3),44 if not VT else 46); return dict(E=M.glow())
if shot=='chase':
    night(.06,1.3,50,-28); ground(-70,460,2.); tufts(26000,-60,440,None,2.2); bares(); forest(-70,440,7.6,16,6.2,.72); car=Car(1.25,0); HD=heads(car,1200 if not VT else 260); P=riders(car); M=Moth(); KW=lamp('AREA',0,(.92,.95,1),4); K2=lamp('AREA',0,(1,.94,.85),3)
    def pose(t):
        y=41.*t; car.set(1.25+.10*math.sin(t*1.1),y,-.004*math.cos(t*1.1),.014*math.sin(t*2.1),.008*math.sin(t*4.3),.012*math.sin(t*9.7),y); fl=FLAP(t,1.75,36); sw=math.sin(t*.9); h=(3.95 if not VT else 4.35)+.45*math.sin(t*.8+1)-.16*math.sin(6.2832*1.75*t+.6)
        M.move((1.05+.60*sw,y-2.9+.6*math.sin(t*.6),h-.35),air=1,fold=.0,pitch=.98,roll=.16*math.cos(t*.9),yaw=-.05*math.cos(t*.9),trail=1,look=-.05*sw,tilt=.30,t=t,**fl); q=ss(0,8,t)
        for n,a in(('linda',.5),('mary',-.4)): p=P[n]; p.pose(0,0,.06,a+.15*math.sin(t*1.3),.15,0,SEAT[n][2]-p.hz,t,sit=1); p.put()
        key(KW,950,(-5.5,y+4.5,6.5),(1.1,y-2,2.8)); key(K2,170,(4.8,y+7,2.2),(1.2,y,1.4))
        cp=(-1.9+.9*q+wob(t,.05,.8),y+8.2-.5*q,1.25+wob(t,.05,1.1,4)) if not VT else (-.5+.5*q+wob(t,.05,.8),y+8.4-.3*q,1.35+wob(t,.05,1.1,4)); look(cp,(1.05 if not VT else 1.42,y-2,2.25 if not VT else 2.05),wob(t,.018,.9,3),31 if not VT else 35); return dict(L=carL(car,.8),E=M.glow(),stars=1)
if shot=='inside':
    night(.06,1.1,50,-28); ground(-70,460,2.); bares(); forest(-70,420,7.6,14,6.2,.72); car=Car(1.25,0); P=riders(car); M=Moth(); KW=lamp('AREA',0,(.92,.95,1),1.6); K2=lamp('AREA',0,(1,.93,.82),1.); K3=lamp('AREA',0,(.92,.95,1),2)
    def pose(t):
        y=41.*t; car.set(1.25,y,0,.012*math.sin(t*2.1),.006*math.sin(t*4.3),.010*math.sin(t*9.7),y); fl=FLAP(t,1.75,30); M.move((1.25+.05+.16*math.sin(t*.9),y-5.9+.4*math.sin(t*.7),.98+.05*math.sin(t*1.3)),air=1,fold=0,pitch=.95,roll=.10*math.cos(t*.9),trail=1,tilt=.38,yaw=0,t=t,**fl)
        r=P['roger']; g=ss(3.0,3.3,t)*(1-ss(4.0,4.3,t)); r.pose(0,0,.10,.55*g+.04*math.sin(t*2),.05,0,SEAT['roger'][2]-r.hz,t,sit=1); drive_(r,car,.06*math.sin(t*1.9)); r.put()
        a=ss(.5,1.2,t)*(1-.5*ss(6.2,7,t)); l=P['linda']; l.pose(0,0,-.02,.95*a,-.02,0,SEAT['linda'][2]-l.hz,t,sit=1,twist=.42*a); l.put()
        s=P['steve']; b=ss(.0,.8,t); s.pose(0,0,.02,-1.15*b,.0,0,SEAT['steve'][2]-s.hz,t,sit=1,twist=-.55*b); s.put(); m=P['mary']; m.pose(0,0,.18,.10*math.sin(t*3),.28,.05,SEAT['mary'][2]-m.hz,t,sit=1); m.put()
        key(KW,52,(-.6,y+3.6,2.4),(1.25,y-.2,1.1)); key(K2,14,(1.25,y+1.7,1.12),(1.25,y-.6,1.1)); key(K3,95,(1.25+2.6,y-3.4,2.8),(1.25,y-5.6,1.45)); q=ss(0,9,t); look((1.25+.12-.10*q+wob(t,.010,.9),y+2.05-.10*q,1.27+wob(t,.010,1.2,4)),(1.25+.0,y-1.2,1.15),wob(t,.008,.9,3),lerp(33,36,q) if not VT else 35); return dict(E=M.glow())
if shot=='run':          # not much good on its feet: off into the dark door
    night(.05,1.0,50,-28); PL=plant(-3.2,24,.0); ground(-30,60); tufts(8000,-9,18,.3,6.5,.12,.34); M=Moth(); L1=lamp('SPOT',0,(1,.95,.86),.05,SPH(60)); L2=lamp('SPOT',0,(1,.95,.86),.05,SPH(60)); KW=lamp('AREA',0,(.92,.95,1),3)
    def pose(t):
        u=max(0,t-.5); a=V3(1.5,.6,0); d=V3(-4.7,14.3,0).normalized(); ph=u*7.6; st=math.exp(-((t-2.1)/.24)**2); p=a+d*(2.75*u-.25*st)+V3(d.y,-d.x,0)*.24*math.sin(ph*.5); go=ss(.3,.9,t); yw=lerp(math.pi*.86,math.atan2(-d.x,d.y),ss(-.1,.75,t))+.12*math.sin(ph*.5)*go
        M.move((p.x,p.y),ph,1.12*go,(.20+.32*st)*go,.9*ss(3.0,3.3,t)*(1-ss(3.7,4.0,t)),.10,fold=lerp(.9,.40,go)-.20*math.sin(ph*.5+1)*go-.22*st,flap=-6+16*math.sin(ph*.5),lift=8,roll=(.15*math.sin(ph*.5)+.20*st)*go,yaw=yw,t=t)
        [flash(l,(1.6+q,-7.5,.85),(-.16-.0*q,1.9,.05)) for l,q in((L1,-.7),(L2,.7))]; L1.data.energy=900; L2.data.energy=700; key(KW,130,(p.x+4,p.y-3.,3.8),(p.x,p.y,1.1)); q=ss(0,5,t); look((.1+wob(t,.03,.6),-4.6+.8*q,1.45+wob(t,.03,.7,4)),(lerp(1.0,-1.6,q),6,1.35),wob(t,.012,.7,3),lerp(32,40,q) if not VT else 34); return dict(E=M.glow(),stars=1)
exec(open(TD+'/shots2.py').read())

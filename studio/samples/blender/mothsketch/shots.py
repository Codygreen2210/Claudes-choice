# exec'd inside scene.py: the set for each shot and pose(t)
SPH=math.radians
def night(a=.020,moon=.10,rx=-48,rz=30): return sky((.45,.60,.80),a,moon,(.65,.80,1.),rx,rz)
def heads(car,e=900,tilt=5,ang=50):          # headlights that light the road
    o=[]
    for k in(-1,1): l=lamp('SPOT',e,(1,.93,.80),.06,SPH(ang)); l.parent=car.body; l.location=(k*.735,2.70,.815); l.rotation_euler=(SPH(90-tilt),0,0); o.append(l)
    return o
def carL(car,h=1.,tl=0.):
    bpy.context.view_layer.update(); M=car.body.matrix_world; f=(M.to_3x3()@V3(0,1,0)); o=[]
    for p in car.hlp: q=M@Vector(p); d=(co.location-q).normalized().dot(f); (o.append((*q,1,h*clampf((d+.05)*1.6),'white',26,.25)) if h*d>-.03 else None)
    for p in car.tlp: q=M@Vector(p); d=(co.location-q).normalized().dot(-f); (o.append((*q,1,tl*clampf(d*1.5),'red',20,.25)) if tl*d>.05 else None)
    return o
SEAT=dict(roger=(-.40,.03,.50),linda=(.40,.05,.52),steve=(-.36,-1.02,.52),mary=(.36,-1.0,.54)); FLR=.33
def riders(car,who=('roger','linda','steve','mary')):
    P={}
    for n in who:
        x,y,h_=SEAT[n]; p=Person(n,hand=2 if n=='roger' else 0); p.floor=FLR; p.x,p.y=x,y; p.h_=h_; p.pose(sit=1,z0=h_-p.hz)
        if n=='roger': drive_(p,car)
        p.put(); p.o.parent=car.body; P[n]=p
    return P
GPT=(.030,.004,-.082)
def drive_(p,car,turn=0.):          # both hands closed on the wheel rim, at ten and two
    pl,yw=car.root.matrix_world.copy(),0; car.root.matrix_world=Matrix(); bl,br=car.body.location.copy(),car.body.rotation_euler.copy(); car.body.location=(0,0,0); car.body.rotation_euler=(0,0,0); bpy.context.view_layer.update(); M=car.sw.matrix_world
    for i,a in((0,2.45),(1,.69)):          # rest hand: fingers -z, thumb side +y, palm toward the body (+x on the left hand). on the rim: thumb side up along it, fingers forward and round
        a+=turn; c=M@V3(.205*math.cos(a),0,.205*math.sin(a)); yv=(M.to_3x3()@V3(-math.sin(a),0,math.cos(a))).normalized(); yv=yv if yv.z>0 else -yv; zv=(M.to_3x3()@V3(0,-1,0)).normalized(); tl=.35; xv=yv.cross(zv).normalized(); R3=Matrix((xv,yv,zv)).transposed(); k=1 if i==0 else -1; R3=R3@Matrix.Rotation(k*tl,3,'Y'); GP=V3(*GPT)*1.; GP.x*=k; w_=c-R3@GP; p.limb(i,w_,(-.9 if i==0 else .9,-.3,-.9)); p.handto(i,R3)
    car.root.matrix_world=pl; car.body.location=bl; car.body.rotation_euler=br
exec(open(TD+"/shots1.py").read())

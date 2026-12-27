# exec'd last: who does what when, the camera, and the renderer
VW={(i,re_):w for i,l in enumerate(E_['words']) for re_,w in enumerate(l)}; W0=lambda l,k:E_['words'][l][k][0]
cam=D.cameras.new('c'); cam.sensor_fit='VERTICAL'; cam.sensor_height=36; cam.clip_start=.02; cam.clip_end=9000; co=D.objects.new('cam',cam); C.objects.link(co); sc.camera=co; co.rotation_mode='QUATERNION'; ROOT.rotation_mode='QUATERNION'; GHO.rotation_mode='QUATERNION'; CAR.rotation_mode='XYZ'
T_LOOP=TOTAL-.55                                   # from here on we are back before frame one, inside the steam
clock=lambda t:t if t<T_LOOP else t-TOTAL
key=lambda t,K:(lambda i:K[0][1] if t<=K[0][0] else K[-1][1] if t>=K[-1][0] else lerp(K[i][1],K[i+1][1],ss(K[i][0],K[i+1][0],t)))(max(0,min(len(K)-2,next((j for j in range(len(K)-1) if K[j+1][0]>t),0))))
PUMPS=[11.24,11.62,11.98,12.40,12.80,13.20,13.62]
def pedal(t):
    if t<3.1: return .25
    if t<5.9: return key(t,[(3.08,.12),(3.30,.55),(3.95,.50),(4.55,1.),(5.9,1.)])
    if t<9.5: return .95
    if t<11.1: return key(t,[(9.5,.10),(9.80,.95),(10.12,.10),(10.42,.95),(10.8,.95),(11.05,.1)])
    for i,a in enumerate(PUMPS):
        if a<=t<a+.36: q=(t-a)/.36; return lerp(.06,.98-.085*i,math.sin(math.pi*min(1,q))**.8)
    return key(t,[(13.9,.06),(14.2,.40),(22.,.40),(26.6,.40)])
def push(t): return key(t,[(9.5,0),(9.80,1),(10.12,.0),(10.42,1.),(10.85,1.),(11.1,0)]) if t>9.4 else 0.
GEAR=[(-9,5),(14.95,4),(15.30,3),(15.66,2)]
def gear(t): return [g for a,g in GEAR if t>=a][-1]
def leverk(t): return key(t,[(17.0,0.),(18.35,1.)])
def hand_r(t): return clampf((t-16.05)/.80)-clampf((t-21.1)/.85)            # 0 on the wheel, 1 on the lever
FO=json.load(open(TD+'/foot.json')) if os.path.exists(TD+'/foot.json') else None
def foot_on(k):                                     # the shoe is fixed to the pad's own frame: sole flat on it, whatever the pedal does; the leg follows
    Rp=Matrix.Rotation(-PTR*k,3,'X'); pv=Vector((.077,-1.58+PBK,.44)); R=Rp@Matrix([list(r) for r in FO['R']]); an=pv+Rp@Vector(FO['ankle']); limb('upperleg01.L','lowerleg01.L','foot.L',A_(an),A_((.36,-1.05,1.3))); F_=REST_['foot.L'].to_3x3(); M=(R@F_).to_4x4(); M.translation=hd('foot.L'); setm('foot.L',M)
def driver(t):
    j=wob(t,.010,2.2,1); hit=math.exp(-max(0,t-T_G)*2.2)*(t>T_G); rest=ss(T_STOP+.1,T_STOP+1.1,t) if t>T_STOP else 0
    seat(t,brace=ss(T_G-1.2,T_G-.2,t)*(1-rest)); rx('spine03',(1,0,0),.13*hit-.05*rest+.02*math.sin(t*2.4)*rest)
    look=key(t,[(-1,0),(2.4,.0),(3.05,.34),(3.9,.30),(4.6,.05),(10.9,.05),(11.3,.22),(13.5,.18),(14.1,.0),(16.3,.05),(16.8,.16),(17.6,.0),(26.9,0),(27.7,-.16)]); yaw=key(t,[(14.0,0),(14.3,.0),(16.3,0),(16.75,-.38),(17.7,-.30),(18.3,0),(27.0,0),(28.0,.28),(29.6,.30)])
    head(yaw+j*2,look+.30*hit+j,j)
    for s in 'L': P,a,n=grip_wheel(s); DSH[s]=DSHK[s+'wheel']; place_hand(s,P,a,n,OFFS[s+'wheel'],POLE[s]); fingers(s,s+'wheel')
    h=hand_r(t)
    def wheelR(off,cl): P,a,n=grip_wheel('R'); DSH['R']=DSHK['Rwheel']; place_hand('R',P,a,n,OFFS['Rwheel']+off,POLE['R']); fingers('R','Rwheel',cl)
    def levR(off,cl): P,a,n=grip_lever(leverk(t)); DSH['R']=DSHK['Rlever']; place_hand('R',P,a,n,OFFS['Rlever']+off,LPOLE); fingers('R','Rlever',cl)
    U1,U2=.30,.72                                                   # let go and back straight off, travel, come straight in and close
    if h<=0: wheelR(0,1)
    elif h<U1: u=h/U1; wheelR(.085*ss(.35,1,u),1-.85*ss(0,.55,u))
    elif h>=1: levR(0,1)
    elif h>U2: u=(1-h)/(1-U2); levR(.075*ss(.35,1,u),1-.85*ss(0,.55,u))
    else:
        wheelR(.085,.15); A0=dict(BAS); levR(.075,.15); A1=dict(BAS); u=(h-U1)/(U2-U1)
        for n_ in set(A0)|set(A1): BAS[n_]=A0.get(n_,Matrix()).to_quaternion().slerp(A1.get(n_,Matrix()).to_quaternion(),u).to_matrix().to_4x4()
        for n_ in('root',): BAS[n_]=A0[n_]
        MC.clear()
    for a_,_g in GEAR[1:]:                                           # a finger flicks the shifter
        q=(t-a_+.07)/.22
        if 0<q<1: F_=handframe('L'); rx('finger2-1.L',Vector(F_.col[0]),(1 if (Quaternion(Vector(F_.col[0]),.3)@Vector(F_.col[1])).dot(Vector(F_.col[2]))<0 else -1)*.34*math.sin(math.pi*q)) 
    k=pedal(t); foot_on(k); leg('R',(-.205,-1.265+.002*math.sin(t*8),.188),(-.1,-.97,.12),(-.38,-1.0,1.2))
    jaw=key(t,[(-1,.17),(2.6,.17),(3.3,.24),(5.,.15),(11,.10),(13.8,.12),(16.5,.06),(18.6,.18),(22.6,.26),(24.5,.24),(26.8,.10),(27.6,.04),(28.2,.10),(29.,.03)])+.02*math.sin(t*7); rx('jaw',(1,0,0),jaw); apply()
def shell_xr(t): return ss(1.75,2.35,t)*(1-ss(18.55,19.15,t))
def tub_xr(t): return ss(1.9,2.4,t)*(1-ss(13.85,14.25,t))
def hot(t): return key(t,[(-1,.78),(6,.80),(7.4,1.),(10.6,1.),(18,.80),(22.7,.75),(27,.42),(29.8,.36)])
# camera keys: time, place, aim (both in the car's own space; x + is his left, y - is ahead), lens, lag (0 bolted to the car, 1 loose), hold
CK=[(-1.2,(-.7,-8.8,2.7),(0,-.6,.10),38,1,0),(0,(-.45,-7.3,2.25),(0,-.7,.16),38,1,0),(1.25,(.70,-6.2,1.90),(.05,-.8,.20),37,1,0),(2.10,(1.30,-4.1,1.45),(.1,-1.2,.40),32,.6,0),(2.95,(.56,-1.86,.37),(.05,-1.38,.250),33,0,1),(5.45,(.51,-1.82,.34),(.05,-1.39,.240),34,0,1),
 (5.80,(1.02,-2.12,1.10),(.38,-1.66,.42),28,0,0),(6.12,(1.85,-2.22,.95),(.6,-1.78,.44),29,0,0),(6.75,(2.78,-1.90,.82),(.93,-1.83,.47),29,0,1),(9.05,(2.66,-1.90,.80),(.93,-1.84,.48),29.5,0,1),(9.75,(2.05,-2.08,.80),(.90,-2.02,.56),31,0,1),(10.75,(1.98,-2.08,.79),(.90,-2.02,.565),31,0,1),
 (11.08,(1.05,-2.15,1.16),(.40,-1.70,.42),28,0,0),(11.40,(.50,-1.83,.33),(.05,-1.39,.245),33,0,1),(13.75,(.46,-1.80,.36),(.05,-1.39,.25),34,0,1),(14.20,(.75,-1.25,.98),(.05,-1.1,.60),24,0,0),(14.65,(.42,-.33,.985),(-.02,-1.20,.66),21,0,1),(16.10,(.40,-.36,.98),(-.02,-1.20,.66),21,0,1),(16.47,(-.02,-.96,1.07),(-.70,-1.04,.42),25,0,0),(16.85,(-.50,-1.27,.83),(-.33,-.74,.37),34,0,1),(18.35,(-.46,-1.25,.86),(-.33,-.74,.40),34,0,1),
 (18.62,(-.52,-.72,1.16),(-.16,-1.9,.62),27,.2,0),(18.95,(-.3,2.6,2.0),(0,-2.5,.7),26,.5,0),(19.45,(-.5,8.2,3.4),(-1.2,-9,-.6),29,1,1),(21.0,(-.2,8.0,3.3),(-.9,-10,-.4),29,1,0),(21.9,(.3,7.6,3.1),(0,-11,-.1),31,1,0),(22.70,(1.9,6.6,2.5),(-.1,-2.6,.3),28,.8,0),(23.2,(4.5,1.7,1.95),(0,-.25,.35),24,.5,0),(23.75,(3.75,-3.9,1.45),(.45,-1.1,.42),29,.35,0),(24.6,(3.55,-4.25,1.25),(.55,-1.2,.38),31,.2,1),(26.7,(3.35,-3.9,1.15),(.5,-1.15,.42),33,0,1),(28.0,(1.05,-3.35,1.42),(0,-.65,.76),38,0,1),(29.9,(.95,-3.2,1.42),(0,-.65,.76),39,0,1)]
def hermite(K,t,f):
    if t<=K[0][0]: return f(K[0])
    if t>=K[-1][0]: return f(K[-1])
    i=next(j for j in range(len(K)-1) if K[j+1][0]>t); a,b=K[i],K[i+1]; h=b[0]-a[0]; u=(t-a[0])/h; fa,fb=np.array(f(a),float),np.array(f(b),float)
    def tan(j):
        if j<=0 or j>=len(K)-1 or K[j][5]: return fa*0
        l,r=K[j-1],K[j+1]; vl=(np.array(f(K[j]),float)-np.array(f(l),float))/(K[j][0]-l[0]); vr=(np.array(f(r),float)-np.array(f(K[j]),float))/(r[0]-K[j][0]); return np.where(vl*vr>0,2*vl*vr/(vl+vr+1e-12),0)          # never overshoots
    ma,mb=tan(i)*h,tan(i+1)*h
    if i==0: ma=(fb-fa)*1.
    return (2*u**3-3*u*u+1)*fa+(u**3-2*u*u+u)*ma+(3*u*u-2*u**3)*fb+(u**3-u*u)*mb
def smooth_car(t):
    P=np.zeros(3);F=np.zeros(3);R_=np.zeros(3); w=0
    for d in np.linspace(-.3,.3,9): p,f,r=car_at(t+d); g=math.exp(-(d/.16)**2); q=dist(t+d)-dist(t); P+=g*(np.array(p)-np.array(f)*q); F+=g*np.array(f); R_+=g*np.array(r); w+=g
    F/=np.linalg.norm(F); R_-=F*R_.dot(F); R_/=np.linalg.norm(R_); return P/w,F,R_
def body(t):                                       # the body riding on its springs
    v=mph(t)/75; h=math.exp(-max(0,t-T_G)*3.)*(t>T_G); s=t-T_G; pit=.0040*wob(t,1.,3.1,2)*v+(.050*math.exp(-2.4*s)*math.cos(9*s) if s>0 else 0); rol=.0050*wob(t,1.,2.3,7)*v+(.018*wob(t,1.,6,9)*min(1,mph(t)/25) if s>0 else 0); z=.010*wob(t,1.,5.,4)*v+(.045*math.exp(-3*s)*math.sin(14*s) if s>0 else 0); return z,pit,rol
TGH=19.18
def place(t,tc=None):
    """car, wheels, camera, ghost: everything that is keyed"""
    p,f,r=car_at(t); M=car_mat(p,f,r); s=dist(t); dz=0.
    if s>S_B: dz=.03*min(1,(s-S_B)/3)+(-sink(t)+.055*ss(T_G-.1,T_G+.1,t))
    M=Matrix.Translation((0,0,dz))@M; ROOT.location=M.translation; ROOT.rotation_quaternion=M.to_quaternion(); z,pi_,ro=body(t); CAR.location=(0,0,z); CAR.rotation_euler=(pi_,ro,0); B=M@Matrix.Translation((0,0,z))@Euler((pi_,ro,0)).to_matrix().to_4x4()
    for n,(k,h) in WH.items(): h.rotation_euler=(s/.384,0,0); 
    P,T_,ln,lg=(hermite(CK,t,lambda K,i=i:K[i] if i<3 else [K[i]]) for i in(1,2,3,4)); lg=float(lg[0]); sp,sf,sr=smooth_car(t); SM_=Matrix.Translation((0,0,dz))@car_mat(sp,sf,sr); mix=lambda v:(B@Vector(v)).lerp(SM_@Vector(v),lg); cp,ct=mix(P),mix(T_); am=(.35+.65*lg)*mph(t)/75+(1.6*math.exp(-(t-T_G)*2.) if t>T_G else 0); d=(ct-cp).length; ct=ct+Vector((wob(t,.0045,6,11),wob(t,.0045,6,12),wob(t,.0060,7,13)))*d*am; up=(B.to_3x3()@Vector((0,0,1))).lerp(Vector((0,0,1)),.35+.65*lg); z_=(cp-ct).normalized(); x_=up.cross(z_).normalized(); co.location=cp; co.rotation_quaternion=Matrix((x_,z_.cross(x_),z_)).transposed().to_quaternion(); cam.lens=float(ln[0])
    if 18.6<t<22.3:                                 # the red car: same place, then the back steps out, it spins, clears the rail and drops
        g=t-TGH; gp,gf,gr=car_at(t if g<0 else TGH); GM=car_mat(gp,gf,gr)
        if g>0:
            v=mph(TGH)*.447; s1=dist(TGH)+v*g*(1.13-.03*g); q,qf,qr=road(min(s1,S_B+20)); lat=LANE+.2*g+2.3*g**2.3; sl=np.interp(lat,np.r_[0,orr],np.r_[0,zr]); fall=max(0,lat-6.2); pt=Vector(q+qr*lat); zc=pt.z+(0 if lat<6.0 else -.22*(lat-6.)**1.35+.5*math.exp(-((lat-6.6)/1.)**2)); up=ss(2.0,3.3,lat); zc+=1.35*up*(1-ss(8.2,12.,lat)); yaw=-(2.0*g+3.2*g*g); GM=car_mat(q,qf,qr); GM.translation=(pt.x,pt.y,zc); GM=GM@Matrix.Rotation(yaw,4,'Z')@Matrix.Rotation(-.10*fall,4,'Y')
        GHO.location=GM.translation; GHO.rotation_quaternion=GM.to_quaternion()
KEYED=[(ROOT,('location','rotation_quaternion')),(CAR,('location','rotation_euler')),(co,('location','rotation_quaternion')),(cam,('lens',)),(GHO,('location','rotation_quaternion'))]+[(h,('rotation_euler',)) for k,h in WH.values()]
def bake(f0,f1):
    last={}
    for f in range(f0-1,f1+2):
        place(clock(f/30))
        for o in(ROOT,co,GHO):
            q=o.rotation_quaternion.copy()
            if o.name in last and q.dot(last[o.name])<0: q.negate(); o.rotation_quaternion=q
            last[o.name]=q
        for o,ps in KEYED: [o.keyframe_insert(p,frame=f) for p in ps]
def still(t):
    """everything that isn't keyed"""
    driver(t); k=pedal(t); PED.rotation_euler=(-PTR*k,0,0); LEV.rotation_euler=(math.radians(90)-lerp(.42,1.02,leverk(t)),0,0)
    s=shell_xr(t); u=tub_xr(t); xr(SHELL,s); xr(TUB,u); xr(COLM,ss(2.4,2.9,t)*(1-ss(5.5,6.0,t))+ss(10.9,11.3,t)*(1-ss(13.85,14.2,t))); xr(TIRE['FrontL'],ss(5.6,6.2,t)*(1-ss(11.,11.4,t)))
    foot=2.75<t<5.75 or 11.15<t<13.95
    for o in TUB+SHELL: o.hide_render=o.hide_render or (foot and not o.name.startswith(('InteriorPillar',)))
    h=hot(t); vis=u; FILL.data.energy=15*u; FIL2.data.energy=7*(ss(14,14.5,t)-ss(18.4,18.8,t))
    for n in WH: CO[f'Wheel{n}BrakeDisc']['hot']=h; CO[f'Wheel{n}BrakeDisc'].update_tag(); HOTL[n].data.energy=7*h*h*(.05 if 5.3<t<11.5 else 1)
    hydraulics(t,push(t),ss(6.6,8.9,t))
    for o in HYD.children_recursive: 
        if o.type=='MESH' and o not in BUO: o.hide_render=not(5.4<t<11.6)
    if not 5.4<t<11.6: [setattr(o,'hide_render',True) for o in BUO]
    smoke(t,1.*(1-ss(2.3,2.9,t)) if t<4 else .55*ss(5.7,6.4,t)*(1-ss(9.1,9.7,t)) if t<12 else .55*ss(18.7,19.1,t)*(1-ss(22.2,22.8,t))); dust(t); stones(t); ruts(t); dash(mph(t),gear(t)); g=(t>TGH and t<21.75); GHO.hide_render=not g; GHA.inputs[1].default_value=.30*(1-ss(20.9,21.7,t)); GHA.inputs[2].default_value=.52*(1-ss(20.9,21.7,t))
def rset(sp,scale):
    r=sc.render; r.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.samples=sp; c.use_adaptive_sampling=True; c.adaptive_threshold=.06; c.adaptive_min_samples=8; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.max_bounces=4; c.diffuse_bounces=2; c.glossy_bounces=3; c.transmission_bounces=2; c.transparent_max_bounces=28; c.sample_clamp_indirect=4; c.caustics_reflective=False; c.caustics_refractive=False; r.resolution_x=int(1080*scale)//2*2; r.resolution_y=int(1920*scale)//2*2; r.resolution_percentage=100; r.use_persistent_data=True; r.use_motion_blur=True; r.motion_blur_shutter=.35; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Punchy'; sc.view_settings.exposure=float(os.environ.get('EXP',.5)); r.image_settings.file_format='PNG'; r.image_settings.compression=15
FILL=lamp('AREA',0,(.92,.96,1),.5); FILL.parent=CAR; FILL.location=(.55,-1.75,1.05); FILL.rotation_euler=(Vector((.05,-1.42,.25))-Vector((.55,-1.75,1.05))).to_track_quat('-Z','Y').to_euler()
FIL2=lamp('AREA',0,(1,.97,.92),.6); FIL2.parent=CAR; FIL2.location=(-.45,-1.0,1.06); FIL2.rotation_euler=(Vector((-.1,-.95,.4))-Vector((-.45,-1.0,1.06))).to_track_quat('-Z','Y').to_euler()
for o in D.objects:
    if o.type=='MESH': o.cycles.use_deform_motion=False
D.objects['Human'].modifiers.new('ss','SUBSURF').render_levels=1; squash(); prefit(); print('ready',round(time.time()-T00,1),flush=True)
if __name__=='__main__' and not os.environ.get('NORUN'):
    if os.environ.get('TS'):
        rset(int(os.environ.get('SPP',10)),float(os.environ.get('RS',.35)))
        for i,t in enumerate(float(x) for x in os.environ['TS'].split(',')):
            f=int(round(t*30)); bake(f,f); sc.frame_set(f); still(clock(f/30)); t0=time.time(); sc.render.filepath=f'/root/vt/brk/w/{os.environ.get("TAG","s")}{i}.png'; bpy.ops.render.render(write_still=True); print('t',t,round(time.time()-t0,1),flush=True)
    else:
        out,F0,F1=ARG[0],int(ARG[1]),int(ARG[2]); rset(opt('--samples',24),opt('--scale',1.0)); LS=os.environ.get('LIST'); LS=json.load(open(TD+'/'+LS)) if LS else None; os.makedirs(out,exist_ok=True)
        if not LS: bake(F0,F1)
        for i in range(F0,F1):
            f=LS[i] if LS else i
            if LS: bake(f,f)
            sc.frame_set(f); still(clock(f/30)); t0=time.time(); sc.render.filepath=f'{out}/f_{i:05d}.png'; bpy.ops.render.render(write_still=True); print('frame',f,round(time.time()-t0,1),flush=True)

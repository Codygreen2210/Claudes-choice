# exec'd: brake smoke, gravel dust, flying stones, ruts, and hot haze. every bit is placed from the clock, so any frame can be drawn alone
def puff_mat(n,col,em,al):
    m=D.materials.new(n); m.use_nodes=True; nt=m.node_tree; o=nt.nodes['Material Output']; b=nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=1; b.inputs['Specular IOR Level'].default_value=0; b.inputs['Emission Color'].default_value=(*col,1); b.inputs['Emission Strength'].default_value=em; t=nt.nodes.new('ShaderNodeBsdfTransparent'); lw=nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; iv=nt.nodes.new('ShaderNodeMath'); iv.operation='SUBTRACT'; iv.inputs[0].default_value=1; nt.links.new(lw.outputs['Facing'],iv.inputs[1]); p=nt.nodes.new('ShaderNodeMath'); p.operation='POWER'; p.inputs[1].default_value=1.7; nt.links.new(iv.outputs[0],p.inputs[0]); a=nt.nodes.new('ShaderNodeAttribute'); a.attribute_type='OBJECT'; a.attribute_name='al'; g=nt.nodes.new('ShaderNodeTexCoord'); no=nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=2.4; no.inputs['Detail'].default_value=4; nt.links.new(g.outputs['Object'],no.inputs['Vector']); mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=.36; mr.inputs['From Max'].default_value=.66; nt.links.new(no.outputs[0],mr.inputs[0]); q=nt.nodes.new('ShaderNodeMath'); q.operation='MULTIPLY'; nt.links.new(p.outputs[0],q.inputs[0]); nt.links.new(mr.outputs[0],q.inputs[1]); r=nt.nodes.new('ShaderNodeMath'); r.operation='MULTIPLY'; r.use_clamp=True; nt.links.new(q.outputs[0],r.inputs[0]); nt.links.new(a.outputs['Fac'],r.inputs[1]); x=nt.nodes.new('ShaderNodeMixShader'); nt.links.new(r.outputs[0],x.inputs[0]); nt.links.new(t.outputs[0],x.inputs[1]); nt.links.new(b.outputs[0],x.inputs[2]); nt.links.new(x.outputs[0],o.inputs['Surface']); return m
SMK=puff_mat('smoke',(.78,.78,.80),.16,1); DST=puff_mat('dust',(.62,.50,.36),.14,1)
def pool(n,m,k=4):
    L=[]; ms=[]
    for i in range(k):
        o=ball(None,(0,0,0),1.,m); V=np.array([v.co for v in o.data.vertices]); f=1+.22*fbm(V[:,0]*1.2+i*7,V[:,1]*1.2+V[:,2]*2.1,1.,2,i); o.data.vertices.foreach_set('co',(V*f[:,None]).astype(np.float32).ravel()); ms.append(o.data); D.objects.remove(o)
    for i in range(n): o=inst(ms[i%k]); o.visible_shadow=False; o.hide_render=True; o['al']=0.; L.append(o)
    return L
SP=pool(150,SMK); DP=pool(110,DST); hsh=lambda i,k=0:(math.sin(i*127.1+k*311.7+.5)*43758.5453)%1
def setp(o,p,r,al,rot): o.location=p; o.scale=(r,r,r*.9); o.rotation_euler=(rot,rot*1.7,rot*.6); o['al']=float(al); o.hide_render=al<.01; o.update_tag()
def wheel_w(n,t): p,f,r=car_at(t); M=car_mat(p,f,r); return M@WH[n][0].location
def smoke(t,amt):
    k=0
    if amt>0:
        rate=26
        for wi,(n,q) in enumerate((('FrontL',1.),('FrontR',1.),('RearL',.8),('RearR',.8))):
            for j in range(int((t-.95)*rate),int(t*rate)+1):
                tb=j/rate; age=t-tb
                if age<0 or age>.95 or k>=len(SP): continue
                i=j*4+wi; p=wheel_w(n,tb); f=Vector(car_at(tb)[1]); v=f*mph(tb)*.447*.16; pp=p+v*age+Vector((hsh(i,1)-.5,hsh(i,2)-.5,0))*(.25+1.0*age)+Vector((0,0,.10+1.25*age+.2*hsh(i,3))); u=age/.95; setp(SP[k],pp,.13+1.0*u**.8*(.7+.6*hsh(i,4)),amt*q*.75*(1-u)**1.4*ss(0,.10,u+.02),i); k+=1
    if t>T_STOP+.1:                                              # parked: steam curling off the front wheels
        for j in range(int((t-1.6)*11),int(t*11)+1):
            tb=j/11; age=t-tb
            if tb<T_STOP or age<0 or age>1.6 or k>=len(SP): continue
            n=('FrontL','FrontR')[j%2]; p=wheel_w(n,t); pp=p+Vector((hsh(j,1)-.5,hsh(j,2)-.5,0))*(.4+.5*age)+Vector((.10*age,0,.22+.75*age)); u=age/1.6; setp(SP[k],pp,.10+.36*u,.24*(1-u)**1.2*ss(0,.15,u),j); k+=1
    for o in SP[k:]: o.hide_render=True
def bedz(p):                                                     # height of the gravel under a point
    a,e=ramp_co(np.array([p[0]]),np.array([p[1]])); return float(RP[2]+rampz(a[0])+.07)
def dust(t):
    k=0
    if T_G<t<T_STOP+2.2:
        for wi,n in enumerate(('FrontL','FrontR','RearL','RearR')):
            for j in range(int((t-1.5)*20),int(t*20)+1):
                tb=j/20; age=t-tb; v0=mph(tb)*.447
                if tb<T_G+(0 if wi<2 else .14) or age<0 or age>1.5 or v0<.8 or k>=len(DP): continue
                i=j*4+wi+9000; p=wheel_w(n,tb); f=Vector(car_at(tb)[1]); s=1 if n.endswith('L') else -1; r=Vector(car_at(tb)[2]); u=age/1.5; q=min(1,v0/16); d=(1-math.exp(-3*age))/3; pp=p+f*v0*.34*d-r*s*(1.6+1.8*hsh(i,1))*q*d+Vector((0,0,-.05+(1.5+2.*hsh(i,2))*q*d)); setp(DP[k],pp,.16+1.0*u**.7*(.6+.6*hsh(i,3))*(.45+.55*q),.80*q**.6*(1-u)**1.3*ss(0,.06,u+.01),i); k+=1
    for o in DP[k:]: o.hide_render=True
# stones: one mesh, moved every frame
NS=2600; rs=np.random.default_rng(8); STT=np.sort(T_G+(T_STOP-T_G-.25)*rs.uniform(0,1,NS)**1.25); _oc=np.array([(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)],float); _of=[(0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)]
SSZ=rs.gamma(3.,.0080,NS)[:,None,None]*(_oc[None]*rs.uniform(.6,1.3,(NS,6,1))+rs.normal(0,.18,(NS,6,3))); SM=mat('stone',(.52,.42,.32),None,.95,.2); vary(SM,(.36,.28,.21),9.,.4,.6); STN=mesh('stones',np.zeros((NS*6,3)),[tuple(i*6+q for q in f) for i in range(NS) for f in _of],SM,False)
SSD=np.ones(NS); SRD=np.linalg.norm(SSZ,axis=2).max(1); SB0=np.empty((NS,3)); SV0=np.empty((NS,3)); _wn=('FrontL','FrontR','RearL','RearR')
for i,tb in enumerate(STT):
    n=_wn[int(rs.choice(4,p=[.34,.34,.16,.16]))]; p=np.array(wheel_w(n,tb)); _,f,r=car_at(tb); v0=mph(tb)*.447; s=1 if n.endswith('L') else -1; q=min(1,v0/18); SSD[i]=s; SB0[i]=p+f*(.30 if n[0]=='F' else -.2)-r*s*rs.uniform(-.08,.14)+np.array([0,0,-.26]); SV0[i]=f*v0*rs.uniform(.25,.95)-r*s*(rs.gamma(2.,1.1))*q+np.array([0,0,1.])*rs.gamma(3.2,1.15)*q
SPR=np.random.default_rng(4).normal(0,9,(NS,3))
def stones(t):
    a=t-STT; on=(a>0)&(t>T_G); STN.hide_render=not on.any()
    if not on.any(): return
    P=SB0+SV0*a[:,None]; P[:,2]-=4.9*a*a; al,e=ramp_co(P[:,0],P[:,1]); zf=RP[2]+rampz(al)+.075+.45*np.clip((np.abs(e)-3.6)/.7,0,1); dn=(P[:,2]<zf)&(a>.05); vz=SV0[:,2]; 
    # landed stones stay where they came down
    if dn.any():
        ta=(vz[dn]+np.sqrt(np.maximum(0,vz[dn]**2+2*9.8*np.maximum(.0,.32))))/9.8; Q_=SB0[dn]+SV0[dn]*ta[:,None]; al,e=ramp_co(Q_[:,0],Q_[:,1]); Q_[:,2]=RP[2]+rampz(al)+.075+.45*np.clip((np.abs(e)-3.6)/.7,0,1); cp_,cf_,cr_=car_at(t); dl=Q_-np.array(cp_); inn=(np.abs(dl@np.array(cr_))<1.18+SRD[dn])&(np.abs(dl@np.array(cf_))<2.7); Q_[inn,2]-=900; P[dn]=Q_          # none left lying inside the wheels or body
    # stones in the air slide along the outside of the car: never through a wheel or the body
    cp_,cf_,cr_=[np.array(q) for q in car_at(t)]; dl=P-cp_; out=-(dl@cr_)*SSD; fw=dl@cf_; ht=dl[:,2]; S_=lambda q:(lambda u:u*u*(3-2*u))(np.clip(q,0,1)); lim=(1.19+SRD)*(1-S_((-fw-2.05)/.5))*(1-S_((ht-1.25)/.4))*(1-S_((fw-2.5)/.3)); push_=np.where(on&~dn&(lim>.05),np.maximum(0,lim-out),0); P=P-(cr_[None]*SSD[:,None])*push_[:,None]
    th=np.where(dn,3.,np.maximum(a,0))[:,None]*SPR*(~dn[:,None]*1.+dn[:,None]*.2); c,s=np.cos(th),np.sin(th); X=SSZ.copy(); x,y=X[...,0]*c[:,:1]-X[...,1]*s[:,:1],X[...,0]*s[:,:1]+X[...,1]*c[:,:1]; X[...,0],X[...,1]=x,y; y,z=X[...,1]*c[:,1:2]-X[...,2]*s[:,1:2],X[...,1]*s[:,1:2]+X[...,2]*c[:,1:2]; X[...,1],X[...,2]=y,z; X=np.where(on[:,None,None],X+P[:,None],np.array([0,0,-900.])); STN.data.vertices.foreach_set('co',X.astype(np.float32).ravel()); STN.data.update()
# the ones that end up right beside the wheels are kept small (a big one there reads as a block stuck in the tyre)
_ta=(SV0[:,2]+np.sqrt(SV0[:,2]**2+2*9.8*.32))/9.8; _q=SB0+SV0*_ta[:,None]; _c0,_f0,_r0=[np.array(q) for q in car_at(27.)]; _in=(np.abs((_q-_c0)@_r0)<1.35)&(np.abs((_q-_c0)@_f0)<2.8); SSZ=np.where(_in[:,None,None],SSZ*np.minimum(1,.026/SRD)[:,None,None],SSZ); SRD=np.where(_in,np.minimum(SRD,.026),SRD)
SINK=.23
def sink(t): return SINK*ss(0,1,(t-T_G)/.9) if t>T_G else 0.
BPT=ramp_pts(BA,BE,.07+BB_)
def ruts(t):
    if t<T_G: d=BB_*0
    else:
        d=np.zeros_like(BE); p,f,r=car_at(t); a0=(np.array(p)-RP)@np.array([*RF[:2],0]); af=a0+1.49; ar=a0-1.31
        for x in(-.975,.975):
            w=np.abs(BE-x); e_=1/(1+np.exp((BA-af-.12)/.07)); dep=SINK*ss_(0,1,(BA-16.0)/7.); d+=e_*(-dep*1/(1+np.exp((w-.155)/.018))+dep*.62*np.exp(-((w-.245)/.070)**2)); hw_=np.exp(-((BA-af-.42)/.16)**2)*np.exp(-(w/.26)**2); d+=hw_*dep*.95*ss(0,1,(t-T_G)/.5)
        d+=.018*fbm_r*(np.abs(np.abs(BE)-.975)<.34)*(BA<af)
    P=BPT.copy(); P[...,2]+=d; BED.data.vertices.foreach_set('co',P.astype(np.float32).ravel()); BED.data.update()
ss_=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1)); fbm_r=np.random.default_rng(2).normal(0,1,BE.shape)

# exec'd: the mountain. a road cut into the side of it (rock wall on the left, a long drop on the right), the ramp, trees, signs
exec(open(TD+'/path.py').read().split("if __name__")[0]); AS=lambda n:AST+'/'+n
def tex(nt,f,nc,uv,sc): n=nt.nodes.new('ShaderNodeTexImage'); n.image=D.images.load(f,check_existing=True); n.image.colorspace_settings.name='Non-Color' if nc else 'sRGB'; m=nt.nodes.new('ShaderNodeMapping'); m.inputs['Scale'].default_value=(sc,sc,sc); nt.links.new(uv,m.inputs['Vector']); nt.links.new(m.outputs[0],n.inputs['Vector']); return n
import glob
def photo_mat(name,ids,sc,rough=None,bump=1.,tint=(1,1,1),haze=True):
    """one or two photo textures; with two, steep faces get the first (rock) and gentle ground the second"""
    m=D.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; uv=nt.nodes.new('ShaderNodeTexCoord').outputs['UV']; L=nt.links; cs=[];ns=[]
    for i,(d,k) in enumerate(zip(ids,sc)):
        g=lambda p:(sorted(glob.glob(f'{AST}/{d}/**/{p}',recursive=True)) or [None])[0]; c=tex(nt,g('*diff_1k*') or g('*diff*'),False,uv,k); n=tex(nt,g('*nor_gl*'),True,uv,k); cs.append(c.outputs['Color']); ns.append(n.outputs['Color'])
    if len(ids)==2:
        ge=nt.nodes.new('ShaderNodeNewGeometry'); sx=nt.nodes.new('ShaderNodeSeparateXYZ'); L.new(ge.outputs['Normal'],sx.inputs[0]); no=nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=.35; L.new(ge.outputs['Position'],no.inputs['Vector']); ad=nt.nodes.new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; L.new(no.outputs[0],ad.inputs[0]); ad.inputs[1].default_value=.35; L.new(sx.outputs['Z'],ad.inputs[2]); mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=.80; mr.inputs['From Max'].default_value=1.0; L.new(ad.outputs[0],mr.inputs[0])
        out=[]
        for q in(cs,ns): mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; L.new(mr.outputs[0],mx.inputs[0]); L.new(q[0],mx.inputs[6]); L.new(q[1],mx.inputs[7]); out.append(mx.outputs[2])
        cs,ns=[out[0]],[out[1]]
    ti=nt.nodes.new('ShaderNodeMix'); ti.data_type='RGBA'; ti.blend_type='MULTIPLY'; ti.inputs[0].default_value=1; ti.inputs[7].default_value=(*tint,1); L.new(cs[0],ti.inputs[6]); L.new(ti.outputs[2],b.inputs['Base Color']); nm=nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value=bump; L.new(ns[0],nm.inputs['Color']); L.new(nm.outputs[0],b.inputs['Normal']); b.inputs['Roughness'].default_value=rough or .9; b.inputs['Specular IOR Level'].default_value=.25
    if haze: hazy(m)
    return m
HZ=(.50,.62,.78)
def hazy(m,far=2600.):                          # air between you and the far slopes
    nt=m.node_tree; o=nt.nodes['Material Output']; sh=o.inputs['Surface'].links[0].from_socket; cd=nt.nodes.new('ShaderNodeCameraData'); a=nt.nodes.new('ShaderNodeMath'); a.operation='DIVIDE'; nt.links.new(cd.outputs['View Distance'],a.inputs[0]); a.inputs[1].default_value=-far; e=nt.nodes.new('ShaderNodeMath'); e.operation='EXPONENT'; nt.links.new(a.outputs[0],e.inputs[0]); i=nt.nodes.new('ShaderNodeMath'); i.operation='SUBTRACT'; i.inputs[0].default_value=1; nt.links.new(e.outputs[0],i.inputs[1]); em=nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value=(*HZ,1); em.inputs[1].default_value=.75; mx=nt.nodes.new('ShaderNodeMixShader'); nt.links.new(i.outputs[0],mx.inputs[0]); nt.links.new(sh,mx.inputs[1]); nt.links.new(em.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],o.inputs['Surface'])
def grid(n,P,UV,m,smooth=True):                 # P (a,b,3) points, UV (a,b,2)
    a,b=P.shape[:2]; ix=np.arange(a*b).reshape(a,b); F=np.stack([ix[:-1,:-1],ix[:-1,1:],ix[1:,1:],ix[1:,:-1]],-1).reshape(-1,4); me=D.meshes.new(n); me.vertices.add(a*b); me.vertices.foreach_set('co',P.astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel().astype(np.int32)); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,4,dtype=np.int32)); me.update(); me.validate(); u=me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',UV.reshape(-1,2)[F.ravel()].astype(np.float32).ravel()); me.polygons.foreach_set('use_smooth',np.full(len(F),smooth)); me.materials.append(m); o=D.objects.new(n,me); C.objects.link(o); return o
def fbm(x,y,s,o=4,sd=0): return np.array([sum(noise.noise(Vector((a/s*2**k+sd,b/s*2**k-sd,sd*1.7+k*9.)))/1.9**k for k in range(o)) for a,b in zip(np.ravel(x),np.ravel(y))]).reshape(np.shape(x))
RXY=X_[:,:2]; RH=_h
def near_road(x,y):                              # nearest metre of road: s, signed side offset, height
    q=np.stack([np.ravel(x),np.ravel(y)],1); S=np.empty(len(q),int)
    for i in range(0,len(q),4000): S[i:i+4000]=((q[i:i+4000,None]-RXY[None])**2).sum(-1).argmin(1)
    d=q-RXY[S]; o=d[:,0]*np.cos(RH[S])+d[:,1]*np.sin(RH[S]); return Sx[S].reshape(np.shape(x)),o.reshape(np.shape(x)),X_[S,2].reshape(np.shape(x))
def ramp_co(x,y): d=np.stack([x-RP[0],y-RP[1]],-1); return d@RF[:2],d@RR[:2]      # along, to the right
ROAD_M=photo_mat('asphalt',['asphalt_02'],[.42],.82,.8,(.86,.88,.92)); ROCK_M=photo_mat('rock',['rock_face_03','aerial_grass_rock'],[.11,.09],.95,1.3,(1.0,1.0,.90)); GRAV_M=photo_mat('gravel',['gravel_floor'],[.55],.95,1.5,(.92,.86,.78)); GRND_M=photo_mat('ground',['forrest_ground_01','aerial_grass_rock'],[.12,.09],.95,1.,(.78,.98,.70))
def lines(m):                                    # painted lines from the road's own coordinates (u = metres across, v = metres along)
    nt=m.node_tree; b=nt.nodes['Principled BSDF']; uv=nt.nodes.new('ShaderNodeTexCoord').outputs['UV']; sx=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(uv,sx.inputs[0]); src=b.inputs['Base Color'].links[0].from_socket; no=nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=5; no.inputs['Detail'].default_value=5; nt.links.new(uv,no.inputs['Vector'])
    for c,w_,col in((-.17,.055,(.80,.50,.03)),(.17,.055,(.80,.50,.03)),(-3.75,.06,(.78,.78,.76)),(3.85,.06,(.78,.78,.76))):
        k=nt.nodes.new('ShaderNodeMath'); k.operation='COMPARE'; nt.links.new(sx.outputs['X'],k.inputs[0]); k.inputs[1].default_value=c; k.inputs[2].default_value=w_; r=nt.nodes.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value=.36; r.inputs['From Max'].default_value=.50; nt.links.new(no.outputs[0],r.inputs[0]); z=nt.nodes.new('ShaderNodeMath'); z.operation='MULTIPLY'; nt.links.new(k.outputs[0],z.inputs[0]); nt.links.new(r.outputs[0],z.inputs[1]); mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; nt.links.new(z.outputs[0],mx.inputs[0]); nt.links.new(src,mx.inputs[6]); mx.inputs[7].default_value=(*col,1); src=mx.outputs[2]
    nt.links.new(src,b.inputs['Base Color'])
lines(ROAD_M)
def rowuv(P,v):                                 # texture follows the real surface, so steep bits don't smear
    d=np.linalg.norm(np.diff(P,axis=1),axis=-1); m=P.shape[1]//2 if False else 0; u=np.concatenate([np.zeros((len(P),1)),np.cumsum(d,1)],1); return np.stack([u,np.broadcast_to(v,u.shape)],-1)
def ribbon(Q,off,zf): # along rows Q (index into Sx), across offsets
    P=np.empty((len(Q),len(off),3)); ch,sh_=np.cos(RH[Q]),np.sin(RH[Q]); P[...,0]=X_[Q,0][:,None]+ch[:,None]*off; P[...,1]=X_[Q,1][:,None]+sh_[:,None]*off; P[...,2]=X_[Q,2][:,None]+zf; return P
Q=np.arange(0,len(Sx)); so=Sx[Q]
off=np.array([-4.5,-3.9,-2,0,2,3.95,5.0]); grid('road',ribbon(Q,off,np.array([-.05,0,.03,.045,.03,0,-.05])),np.stack(np.broadcast_arrays(off[None],so[:,None]),-1),ROAD_M)
def clip_ramp(P,gap=.5):                         # nothing of the old slope pokes up through the ramp
    a,e=ramp_co(P[...,0],P[...,1]); k=(a>1)&(a<RAMP_L+18)&(np.abs(e)<5.2); P[...,2]=np.where(k,np.minimum(P[...,2],RP[2]+rampz(a)-gap),P[...,2]); return P
# left: a shoulder, then a blasted rock wall with ledges, then forest above
ql=Q[::1]; ol=-np.array([4.4,5.2,6.0,6.6,7.0,7.4,7.8,8.2,8.7,9.2,9.8,10.5,11.4,12.5,14,16,18.5,21.5,25,29,34,40,47]); zl=np.array([-.05,-.12,-.05,.25,1.1,2.2,3.4,4.6,5.7,6.6,7.5,8.4,9.2,10.,11.,12.4,14.2,16.4,19,22,25.6,30,35.])
def wall(Q,ol,zl):
    P=ribbon(Q,ol,np.zeros(len(ol))); s=Sx[Q][:,None]; w=np.clip((-ol-6.2)/2.,0,1)*np.clip(1.15-(-ol-11)/40,.4,1); n1=fbm(np.broadcast_to(s,P.shape[:2]),np.broadcast_to(zl*1.6-ol*.4,P.shape[:2]),9.,4,3); n2=fbm(np.broadcast_to(s,P.shape[:2]),np.broadcast_to(zl*2.2-ol,P.shape[:2]),2.4,3,8); tall=.75+.5*fbm(s[:,0],s[:,0]*0,60.,2,5)[:,None]+.12; push=(n1*2.0+n2*.55)*w; ch,sh_=np.cos(RH[Q])[:,None],np.sin(RH[Q])[:,None]; P[...,0]+=ch*push; P[...,1]+=sh_*push; P[...,2]+=zl*np.clip(tall,.55,1.35)+(n2*.5+n1*.6)*w; return P
PL=wall(ql,ol,zl); lu=np.concatenate([[0],np.cumsum(np.hypot(np.diff(ol),np.diff(zl)))]); 
keep=Sx[ql]<S_B+240; grid('wall',PL[keep],rowuv(PL[keep],Sx[ql][keep][:,None]),ROCK_M)
# right: guard rail, then a long way down
qr=Q[::3]; orr=np.array([4.9,5.6,6.3,7.2,8.4,10,12,15,19,24,30,38,48,60,76,96,122,155,200,260,340]); zr=-np.array([.05,.10,.18,.7,1.8,3.4,5.4,8.2,11.8,16.2,21.4,28,36,45,56,68,82,97,112,126,138.])
PR=ribbon(qr,orr,zr); w=np.clip((orr-6.5)/14,0,1); PR[...,2]+=(fbm(PR[...,0],PR[...,1],55.,4,12)*13+fbm(PR[...,0],PR[...,1],13.,2,2)*1.6)*w; PR=clip_ramp(PR); kp=Sx[qr]<S_B+70; ru=np.concatenate([[0],np.cumsum(np.hypot(np.diff(orr),np.diff(zr)))]); grid('drop',PR[kp],rowuv(PR[kp],Sx[qr][kp][:,None]),GRND_M)
# the ramp: a bed of deep loose gravel climbing a spur of the mountain
ra=np.concatenate([np.arange(0,16,1.),np.arange(16,54,.16),np.arange(54,RAMP_L,.5)]); re=np.unique(np.round(np.concatenate([np.linspace(-3.6,3.6,31),np.arange(.62,1.36,.05),-np.arange(.62,1.36,.05)]),3)); A,E=np.meshgrid(ra,re,indexing='ij'); BUMP=lambda a,e:.05*fbm(a,e*1.,.55,2,4)*(a>15.5)+.03*np.sin(e*7.0)*(a>16)
def ramp_pts(a,e,dz): return RP+a[...,None]*RF+e[...,None]*RR+np.stack([a*0,a*0,rampz(a)+dz],-1)
g0=A[:,0]<=16; grid('apron',ramp_pts(A[g0],E[g0],-.01+0*A[g0]+.035*(A[g0]>1)*(A[g0]/6).clip(0,1)),np.stack([E[g0]*0+1.2,A[g0]],-1),photo_mat('apron',['asphalt_02'],[.28],.85,.8,(.80,.80,.80)))
g1=~g0; BA,BE=A[g1],E[g1]; BB_=BUMP(BA,BE); BED=grid('bed',ramp_pts(A[g1],E[g1],.07+BB_),np.stack([E[g1],A[g1]],-1),GRAV_M)
ea=np.arange(-2,RAMP_L+34,2.); es=np.array([3.5,3.7,4.3,5.0,5.8,7,9,12,16,21,27,34,42,52,64,80]); ez=np.array([.02,.42,.62,.50,.10,-.6,-2.,-4.2,-7.2,-11,-15.6,-21,-27,-34.5,-43,-54.])
for sg in(-1,1):
    A2,E2=np.meshgrid(ea,es*sg,indexing='ij'); k_=np.clip((ea[:,None]+2)/18,0,1); k_=k_*k_*(3-2*k_); z0_=np.interp(es+LANE,np.r_[0,orr],np.r_[0,zr])-.25 if sg>0 else es*0-.3; P=ramp_pts(A2,E2,np.broadcast_to(ez*k_+z0_*(1-k_),A2.shape)+fbm(A2,E2,14.,3,20+sg)*2.6*np.clip((np.abs(E2)-6)/10,0,1)); s_,o_,z_=near_road(P[...,0],P[...,1]); P[...,2]=np.where((np.abs(o_)<6.2)&(A2>-1),np.minimum(P[...,2],z_-.35),P[...,2]); P=P if sg>0 else P[:,::-1]; UV_=rowuv(P if sg>0 else P[:,::-1],ea[:,None]); grid('spur%d'%sg,P,UV_ if sg>0 else UV_[:,::-1],GRND_M)
eb=np.arange(RAMP_L-1,RAMP_L+34,1.5); A3,E3=np.meshgrid(eb,np.linspace(-6,6,17),indexing='ij'); grid('endberm',ramp_pts(A3,E3,1.9*np.exp(-((A3-RAMP_L-6)/4.)**2)+fbm(A3,E3,5.,3,31)*.5-.05),np.stack([E3,A3],-1),GRND_M)
# guard rail
STL=mat('rail',(.55,.57,.60),None,.38,.6); STL.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.85; hazy(STL); PST=mat('post',(.30,.20,.12),None,.9,.2)
pr=[(0,.44),(.05,.475),(.05,.53),(0,.575),(0,.615),(.05,.66),(.05,.715),(0,.75)]
def rail(Q,o0):
    P=np.empty((len(Q),len(pr),3)); ch,sh_=np.cos(RH[Q]),np.sin(RH[Q])
    for j,(x,z) in enumerate(pr): P[:,j,0]=X_[Q,0]+ch*(o0-x); P[:,j,1]=X_[Q,1]+sh_*(o0-x); P[:,j,2]=X_[Q,2]+z-.05
    o=grid('rail',P,np.stack(np.broadcast_arrays(np.arange(len(pr))[None]*.1,Sx[Q][:,None]),-1),STL); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.005; return o
QR=Q[Sx[Q]<S_B-9]; rail(QR,5.35); pm=box(None,(0,0,0),(.15,.20,.95),PST).data; [inst(pm,None,(X_[q,0]+math.cos(RH[q])*5.50,X_[q,1]+math.sin(RH[q])*5.50,X_[q,2]+.22),(0,0,RH[q])) for q in QR[::2]]
QC=Q[(Sx[Q]>S_B+26)&(Sx[Q]<S_B+170)]; rail(QC,5.35); [inst(pm,None,(X_[q,0]+math.cos(RH[q])*5.50,X_[q,1]+math.sin(RH[q])*5.50,X_[q,2]+.22),(0,0,RH[q])) for q in QC[::2]]
# trees
TR=[D.objects[n] for n in('fir_sapling_medium_b_LOD0','fir_sapling_medium_c_LOD0')]; [hazy(m) for m in {m for o in TR for m in o.data.materials}]; TB=[min(v.co.z for v in o.data.vertices) for o in TR]
for o in TR: o.hide_render=True
rg=np.random.default_rng(5); from mathutils.bvhtree import BVHTree as _B
def ground(objs): V=[];F=[]; [(F.extend(tuple(len(V)+i for i in p.vertices) for p in o.data.polygons),V.extend(v.co[:] for v in o.data.vertices)) for o in objs]; return _B.FromPolygons(V,F)
GT=ground([o for o in D.objects if o.name.startswith(('wall','drop','spur','endberm'))]); NT=0
def tree_at(x,y,s):
    global NT
    h=GT.ray_cast(Vector((x,y,400)),Vector((0,0,-1)))
    if h[0] is None: return
    sr,oo,_=near_road(np.array([x]),np.array([y])); a,e=ramp_co(np.array([x]),np.array([y]))
    if abs(oo[0])<8.6 and True or (-12<a[0]<RAMP_L+14 and abs(e[0])<6.6): return
    k=int(rg.integers(2)); o=D.objects.new('tree',TR[k].data); C.objects.link(o); o.location=(x,y,h[0].z-TB[k]*s-.12); o.scale=(s,s,s*rg.uniform(.95,1.25)); o.rotation_euler=(0,0,rg.uniform(0,6.28)); NT+=1
def at(s,o): p,f,r=road(s); return p+r*o
for s in np.arange(-230,S_B+230,2.6): q=at(s+rg.uniform(-1,1),-(11.5+rg.gamma(1.6,7.))); tree_at(q[0],q[1],rg.uniform(.8,1.5))
for s in np.arange(-230,S_B+60,1.15): q=at(s+rg.uniform(-1,1),9.5+rg.gamma(1.5,24.)); tree_at(q[0],q[1],rg.uniform(.75,1.6))
for a in np.arange(-4,RAMP_L+30,1.1):
    for sg in(-1,1): e=sg*(7.6+rg.gamma(1.4,9.)); q=RP+RF*(a+rg.uniform(-1,1))+RR*e; tree_at(q[0],q[1],rg.uniform(.75,1.5))
for i in range(34): q=RP+RF*(RAMP_L+rg.uniform(13,33))+RR*rg.uniform(-26,26); tree_at(q[0],q[1],rg.uniform(1.,1.7))
print('trees',NT,flush=True)
# far ridges past the valley
for k,(d0,h0,am,cc) in enumerate(((620,-95,80,(.07,.10,.07)),(1100,-60,150,(.08,.11,.09)),(1900,20,240,(.10,.12,.12)))):
    c0=X_[len(X_)//2]; th=np.linspace(-1.9,1.9,700); hs=np.linspace(0,1,30); TH,HS=np.meshgrid(th,hs,indexing='ij'); sp=1-np.abs(fbm(TH*d0+HS*am*.5*np.sin(TH*9),HS*am*.8,am*.75,5,70+k)); rr=d0*(1+.02*k)+am*(1.1*HS-1.25*sp*(1-.55*HS)); x=c0[0]+np.cos(TH)*rr; y=c0[1]+np.sin(TH)*rr; top=h0+am*(.55+1.1*fbm(np.cos(th)*d0,np.sin(th)*d0,d0*.33,8,40+k)); z=c0[2]-260+HS**.8*(top[:,None]+260); grid('ridge%d'%k,np.stack([x,y,z],-1),np.stack([TH*20,HS*4],-1),hazy(mm:=mat('ridge%d'%k,cc,None,1.,0.)) or mm)
# signs
from PIL import Image,ImageDraw,ImageFont
def sign(n,w_,h_,draw,p,yaw,z0=1.6,post=True):
    f_=f'{TMP}/{n}.png'; k=300; im=Image.new('RGB',(int(w_*k),int(h_*k))); draw(im,ImageDraw.Draw(im)); im.save(f_); m=D.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=D.images.load(f_); t.image.pack(); m.node_tree.links.new(t.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.45; e=emp(None,p,(0,0,yaw)); V=[(-w_/2,0,z0),(w_/2,0,z0),(w_/2,0,z0+h_),(-w_/2,0,z0+h_)]; o=mesh(n,V,[(0,1,2,3)],m,False,P=e); u=o.data.uv_layers.new(); [setattr(u.data[i],'uv',q) for i,q in enumerate(((0,0),(1,0),(1,1),(0,1)))]; box(e,(0,.03,z0+h_/2),(w_*.98,.02,h_*.98),STL)
    for x in((-w_*.3,w_*.3) if w_>1.4 else (0,)): box(e,(x,.06,z0/2),(.08,.06,z0+h_*1.6),STL)
FT=lambda s:ImageFont.truetype(FONT,s)
def ctext(d,s,x,y,sz,c): f=FT(sz); d.text((x-d.textlength(s,font=f)/2,y),s,font=f,fill=c)
YL,BK=(250,190,20),(12,12,12)
def d_ramp(im,d): W_,H_=im.size; d.rounded_rectangle((0,0,W_,H_),40,fill=BK); d.rounded_rectangle((12,12,W_-12,H_-12),34,fill=YL); ctext(d,'RUNAWAY',W_/2,50,118,BK); ctext(d,'TRUCK RAMP',W_/2,185,96,BK); d.polygon([(W_/2,H_-250),(W_/2+90,H_-140),(W_/2+34,H_-140),(W_/2+34,H_-45),(W_/2-34,H_-45),(W_/2-34,H_-140),(W_/2-90,H_-140)],fill=BK)
def yaw_at(s): return float(np.interp(s,Sx,_h))
for s in(S_B-9,): p=at(s,6.7); sign('sramp',2.4,2.1,d_ramp,(p[0],p[1],p[2]-.4),yaw_at(s),1.7)
# barrels at the head of the ramp
YB=mat('barrel',(.85,.55,.03),None,.45,.4); BB=mat('bband',(.02,.02,.02),None,.6,.3)
for i,e in enumerate((-2.4,-1.2,0,1.2,2.4)): q=RP+RF*(RAMP_L-1.5)+RR*e; z=q[2]+float(rampz(RAMP_L-1.5)); cyl(None,(q[0],q[1],z+.5),.42,1.0,YB,'z',24); cyl(None,(q[0],q[1],z+.98),.44,.06,BB,'z',24)

# exec'd: the car, see-through body, hot brakes, the brake line and its bubbles, the red "what if you yank it" car
ROOT=emp(None); CAR=emp(ROOT); CARO=[o for o in D.objects if o.get('kit') in('car','man')]
for o in CARO:
    if o.parent is None: o.parent=CAR
def car_mat(p,f,r): f=Vector(f); r=Vector(r); u=r.cross(f); return Matrix.Translation(Vector(p))@Matrix((-r,-f,u)).transposed().to_4x4()       # local x = the driver's left
CO={o.name:o for o in CARO if o.type=='MESH' and o.get('kit')=='car'}; bpy.context.view_layer.update()
WH={}                                                              # each wheel: a steering knuckle that keeps the caliper, and a hub that spins
for n in('FrontL','FrontR','RearL','RearR'):
    e=D.objects['Wheel'+n]; k=emp(CAR,e.matrix_world.translation); h=emp(k)
    for c in list(e.children): w=c.matrix_world.copy(); l=e.matrix_world.inverted()@w; c.parent=k if 'Pad' in c.name else h; c.matrix_parent_inverse=Matrix(); c.matrix_basis=l
    WH[n]=(k,h); pad=CO[f'Wheel{n}BrakePad']; v=np.mean([pad.matrix_basis@x.co for x in pad.data.vertices],0); a=math.atan2(v[2],v[1]); want=math.radians(158 if n.startswith('Front') else 25); pad.matrix_basis=Matrix.Rotation(want-a,4,'X')@pad.matrix_basis
# one switch per object: xr 0 solid .. 1 glass
for m in D.materials:
    if not any(m.name in[x.name for x in o.data.materials if x] for o in CO.values()): continue
    nt=m.node_tree; L=nt.links; o=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'); sh=o.inputs['Surface'].links[0].from_socket; at=nt.nodes.new('ShaderNodeAttribute'); at.attribute_type='OBJECT'; at.attribute_name='xr'; lw=nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.30; p=nt.nodes.new('ShaderNodeMath'); p.operation='POWER'; p.inputs[1].default_value=2.2; L.new(lw.outputs['Facing'],p.inputs[0]); q=nt.nodes.new('ShaderNodeMath'); q.operation='MULTIPLY_ADD'; q.inputs[1].default_value=.34; q.inputs[2].default_value=.012; L.new(p.outputs[0],q.inputs[0]); em=nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value=(.45,.80,1,1); em.inputs[1].default_value=.9; tr=nt.nodes.new('ShaderNodeBsdfTransparent'); g=nt.nodes.new('ShaderNodeMixShader'); L.new(q.outputs[0],g.inputs[0]); L.new(tr.outputs[0],g.inputs[1]); L.new(em.outputs[0],g.inputs[2]); mx=nt.nodes.new('ShaderNodeMixShader'); L.new(at.outputs['Fac'],mx.inputs[0]); L.new(sh,mx.inputs[1]); L.new(g.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],o.inputs['Surface'])
def glass_mat(m,tint,fr=.5,ro=.03):                                # thin clear glass that lets light and shadows straight through
    nt=m.node_tree; o=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'); t=nt.nodes.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value=(*tint,1); g=nt.nodes.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=ro; f=nt.nodes.new('ShaderNodeFresnel'); f.inputs[0].default_value=1.45; k=nt.nodes.new('ShaderNodeMath'); k.operation='MULTIPLY'; k.inputs[1].default_value=fr*2; nt.links.new(f.outputs[0],k.inputs[0]); x=nt.nodes.new('ShaderNodeMixShader'); nt.links.new(k.outputs[0],x.inputs[0]); nt.links.new(t.outputs[0],x.inputs[1]); nt.links.new(g.outputs[0],x.inputs[2]); return x.outputs[0]
gm_=D.materials['Glass']; mxn=[n for n in gm_.node_tree.nodes if n.type=='MIX_SHADER' and n.outputs[0].links and n.outputs[0].links[0].to_node.type=='OUTPUT_MATERIAL'][0]; s_=glass_mat(gm_,(.80,.86,.86),.45); gm_.node_tree.links.new(s_,mxn.inputs[1])
hm=D.materials['Disc']; nt=hm.node_tree; b=nt.nodes['Principled BSDF']; a=nt.nodes.new('ShaderNodeAttribute'); a.attribute_type='OBJECT'; a.attribute_name='hot'; cr=nt.nodes.new('ShaderNodeValToRGB'); e=cr.color_ramp.elements; e[0].color=(0,0,0,1); e[1].color=(1,.20,.010,1); q=e.new(.5); q.color=(.70,.035,.002,1); nt.links.new(a.outputs['Fac'],cr.inputs[0]); nt.links.new(cr.outputs[0],b.inputs['Emission Color']); k=nt.nodes.new('ShaderNodeMath'); k.operation='MULTIPLY'; k.inputs[1].default_value=1.0; nt.links.new(a.outputs['Fac'],k.inputs[0]); nt.links.new(k.outputs[0],b.inputs['Emission Strength'])
# hot iron: the metal goes dark so the glow carries the colour; brightest where the pads rub, drilled holes and grooves stay dark
hd_do=CO['WheelFrontLBrakeDisc']; hd_v=np.array([v.co for v in hd_do.data.vertices]); hd_ax=int(np.argmin(np.ptp(hd_v,axis=0))); hd_oth=[i for i in range(3) if i!=hd_ax]; hd_c=(hd_v.max(0)+hd_v.min(0))/2; hd_R=np.ptp(hd_v[:,hd_oth],axis=0).max()/2; hd_ri=np.linalg.norm(hd_v[:,hd_oth]-hd_c[hd_oth],axis=1).min(); print('disc axis',hd_ax,'centre',hd_c.round(3),'outer',round(float(hd_R),3),'inner',round(float(hd_ri),3))
hd_N=1024; hd_yy,hd_xx=np.mgrid[0:hd_N,0:hd_N]; hd_px=(hd_xx+.5)/hd_N*2-1; hd_py=(hd_yy+.5)/hd_N*2-1; hd_r=np.hypot(hd_px,hd_py)*1.05; hd_an=np.arctan2(hd_py,hd_px); hd_q=np.clip((hd_r-hd_ri/hd_R)/(1-hd_ri/hd_R),0,1); hd_h=.30+.70*np.sin(np.pi*np.clip(hd_q*1.05,0,1))**.8; hd_h*=.86+.14*np.sin(hd_r*190)
for hd_k,hd_rr in enumerate((.24,.42,.60,.78)):
    hd_ra=hd_ri/hd_R+(1-hd_ri/hd_R)*hd_rr; hd_st=2*np.pi/16; hd_da=(hd_an-hd_k*hd_st*.27+hd_st/2)%hd_st-hd_st/2; hd_h*=1-.97*(np.hypot(hd_da*hd_ra,hd_r-hd_ra)<.030)
hd_im=D.images.new('heatmap',hd_N,hd_N,float_buffer=True,is_data=True); hd_im.pixels.foreach_set(np.dstack([hd_h,hd_h,hd_h,np.ones_like(hd_h)]).astype('f').ravel()); hd_im.pack()
tc=nt.nodes.new('ShaderNodeTexCoord'); sx=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'],sx.inputs[0]); cb=nt.nodes.new('ShaderNodeCombineXYZ')
for hd_j,hd_i in enumerate(hd_oth): hd_m=nt.nodes.new('ShaderNodeMath'); hd_m.operation='MULTIPLY_ADD'; hd_m.inputs[1].default_value=.5/(hd_R*1.05); hd_m.inputs[2].default_value=.5-hd_c[hd_i]*.5/(hd_R*1.05); nt.links.new(sx.outputs[hd_i],hd_m.inputs[0]); nt.links.new(hd_m.outputs[0],cb.inputs[hd_j])
hi=nt.nodes.new('ShaderNodeTexImage'); hi.image=hd_im; hi.extension='EXTEND'; nt.links.new(cb.outputs[0],hi.inputs[0])
fm=nt.nodes.new('ShaderNodeMath'); fm.operation='MULTIPLY'; nt.links.new(a.outputs['Fac'],fm.inputs[0]); nt.links.new(hi.outputs[0],fm.inputs[1]); nt.links.new(fm.outputs[0],cr.inputs[0]); nt.links.new(fm.outputs[0],k.inputs[0]); k.inputs[1].default_value=3.2
bc=b.inputs['Base Color']; src=bc.links[0].from_socket; dk=nt.nodes.new('ShaderNodeMapRange'); dk.inputs[1].default_value=.2; dk.inputs[2].default_value=.9; dk.inputs[3].default_value=1.; dk.inputs[4].default_value=.035; nt.links.new(a.outputs['Fac'],dk.inputs[0]); mu=nt.nodes.new('ShaderNodeMix'); mu.data_type='RGBA'; mu.blend_type='MULTIPLY'; mu.inputs[0].default_value=1; nt.links.new(src,mu.inputs[6]); nt.links.new(dk.outputs[0],mu.inputs[7]); nt.links.new(mu.outputs[2],bc)
HOTL={n:(lambda l:(setattr(l,'location',(.06 if n.endswith('L') else -.06,0,0)),l)[1])(lamp('POINT',0,(1,.32,.07),.12)) for n in WH}
for n,l in HOTL.items(): l.parent=WH[n][0]
WHO=[f'WheelFrontL{x}' for x in('Rim','')]; TIRE={n:[o for o in CO.values() if o.parent==WH[n][1] and 'Disc' not in o.name] for n in WH}
SHELL=[o for n,o in CO.items() if n.startswith(('Body','InteriorCage','InteriorPillar','InteriorRear','InteriorDoor'))and n not in('BodyUnderside',)]; TUB=[CO[n] for n in('BodyUnderside','Engine','InteriorDashMid','InteriorDashSides','InteriorFloor','InteriorMid','Axles') if n in CO]
COLM=[CO[n] for n in('InteriorSteeringBase','InteriorSteeringDashColumn') if n in CO]
def xr(L,v):
    for o in L: o['xr']=float(v); o.visible_shadow=v<.5; o.hide_render=False; o.update_tag()
for o in CO.values(): o['xr']=0.; o['hot']=0.
# brake pedal on a pivot
PED=emp(CAR,(.077,-1.58,.44)); [(lambda w:(setattr(CO[n],'parent',PED),setattr(CO[n],'matrix_parent_inverse',Matrix()),setattr(CO[n],'matrix_basis',Matrix.Translation(Vector((-.077,1.58,-.44)))@w)))(CO[n].matrix_world.copy()) for n in('InteriorPedalBrake','InteriorPedalBrakeArm')]
PED.location.y+=.105
for n in('InteriorPedalAccel','InteriorPedalAccelArm'): CO[n].matrix_world=Matrix.Translation((0,.105,0))@CO[n].matrix_world
# the brake line: cylinder by the pedal, pipe across the nose, and a big clear piece you can look into, feeding the front left caliper
BRS=mat('steel',(.60,.62,.66),None,.22,.8); BRS.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=1.; PIPE=mat('pipe',(.75,.28,.04),(1,.36,.04),.35,.6); emi(PIPE,.55)
YA,YB_,XH,ZH,RHY=-2.40,-1.78,.90,.62,.047; HYD=emp(CAR); v,f=[],[]
PPT=[V3(*p) for p in((.077,-1.56,.45),(.077,-1.92,.45),(.12,-2.12,.47),(.40,-2.34,.55),(.70,-2.50,.61),(XH-.02,-2.52,ZH),(XH,-2.47,ZH),(XH,YA-.01,ZH))]
def smoothp(P,n=8):
    P=[P[0]]+P+[P[-1]]; o=[]
    for a,b,c,d in zip(P,P[1:],P[2:],P[3:]): o+=[.5*((2*b)+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3) for u in np.linspace(0,1,n,False)]
    return o+[P[-1]]
tube(v,f,smoothp(PPT),.012,.012,10); mesh('pipe',v,f,PIPE,P=HYD); cyl(HYD,(.077,-1.78,.45),.030,.20,BRS,'y',24); v,f=[],[]; tube(v,f,smoothp([V3(XH,YB_+.01,ZH),V3(XH+.01,-1.735,ZH-.01),V3(.93,-1.715,.56),V3(.95,-1.70,.50)]),.012,.012,10); mesh('pipe2',v,f,PIPE,P=HYD)
GLS=mat('tubeglass',(1,1,1)); GLS.node_tree.links.new(glass_mat(GLS,(.97,.99,1),.8,.02),next(n for n in GLS.node_tree.nodes if n.type=='OUTPUT_MATERIAL').inputs['Surface']); 
def solid_glow(n,col,em,al):
    m=D.materials.new(n); m.use_nodes=True; nt=m.node_tree; o=nt.nodes['Material Output']; t=nt.nodes.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value=(*col,1); e=nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=em; x=nt.nodes.new('ShaderNodeMixShader'); x.inputs[0].default_value=al; nt.links.new(t.outputs[0],x.inputs[1]); nt.links.new(e.outputs[0],x.inputs[2]); nt.links.new(x.outputs[0],o.inputs['Surface']); return m
FLU=solid_glow('fluid',(.95,.33,.02),.62,.55); GT_=cyl(HYD,(XH,(YA+YB_)/2,ZH),RHY,YB_-YA,GLS,'y',40); GT_.data.polygons.foreach_set('use_smooth',[len(p.vertices)==4 for p in GT_.data.polygons]); [cyl(HYD,(XH,y,ZH),RHY+.012,.045,BRS,'y',32) for y in(YA-.005,YB_+.005)]
FLO=cyl(HYD,(XH,0,ZH),RHY*.93,1.,FLU,'y',36); FLO.data.polygons.foreach_set('use_smooth',[len(p.vertices)==4 for p in FLO.data.polygons]); PIS=emp(HYD,(XH,YA,ZH)); cyl(PIS,(0,.018,0),RHY*.92,.036,BRS,'y',32); cyl(PIS,(0,.030,0),RHY*.94,.007,mat('seal',(.02,.02,.02)),'y',32); cap(PIS,(0,-.16,0),(0,.0,0),.013,BRS)
BUB=D.materials.new('bubble'); BUB.use_nodes=True; nt=BUB.node_tree; o=nt.nodes['Material Output']; t=nt.nodes.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value=(1,.97,.9,1); e=nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(1,.95,.82,1); e.inputs[1].default_value=2.6; lw=nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.45; pw=nt.nodes.new('ShaderNodeMath'); pw.operation='MULTIPLY_ADD'; pw.inputs[1].default_value=.95; pw.inputs[2].default_value=.16; nt.links.new(lw.outputs['Facing'],pw.inputs[0]); x=nt.nodes.new('ShaderNodeMixShader'); nt.links.new(pw.outputs[0],x.inputs[0]); nt.links.new(t.outputs[0],x.inputs[1]); nt.links.new(e.outputs[0],x.inputs[2]); nt.links.new(x.outputs[0],o.inputs['Surface'])
rb=np.random.default_rng(3); NB=70; BU=[]                          # bubbles packed in the pipe without touching
while len(BU)<NB:
    r=rb.choice([.018,.013,.009,.006],p=[.22,.28,.28,.22]); u=rb.uniform(.03,.97); a=rb.uniform(0,6.28); q=(RHY*.92-r-.001)*math.sqrt(rb.uniform(0,1)); p=(u,q*math.cos(a),q*math.sin(a),r)
    if len(BU)<4000 and all(((p[0]-c[0])*(YB_-YA))**2+(p[1]-c[1])**2+(p[2]-c[2])**2>(p[3]+c[3]+.0008)**2 for c in BU): BU.append(p)
    rb.random()
bm_=ball(HYD,(0,0,0),1.,BUB).data; D.objects.remove(D.objects[bm_.name] if bm_.name in D.objects else [o for o in D.objects if o.data==bm_][0]); BUO=[inst(bm_,HYD) for _ in BU]
def hydraulics(t,push,boil):
    """push 0..1 how far the piston is in, boil 0..1 how much of the fluid has turned to bubbles"""
    y0=YA+.036+push*.25; L=YB_-y0; PIS.location=(XH,YA+push*.25,ZH); FLO.location=(XH,(y0+YB_)/2,ZH); FLO.scale=(1,1,L)
    sq=L/(YB_-YA-.036)
    for i,((u,x,z,r),o) in enumerate(zip(BU,BUO)):
        g=ss(0,.35,boil*1.35-(1-u)*.8-.12*((i*37)%10)/10); w=.0016*math.sin(t*9+i*2.1); k=1-.55*(1-sq)/.45 if sq<1 else 1; o.location=(XH+x*(1+.0*k)+w,y0+.01+u*(L-.02),ZH+z+w); o.scale=(max(1e-4,r*g),max(1e-4,r*g*max(.30,1-1.45*(1-sq))),max(1e-4,r*g)); o.hide_render=g<.02
# the parking brake lever
LEV=emp(CAR,LV0_:=(-.350,-.50,.17)); LBK=mat('grip',(.02,.02,.022),None,.5,.4); cap(LEV,(0,0,0),(0,0,.25),.010,BRS); cap(LEV,(0,0,.245),(0,0,.36),.0185,LBK); cap(LEV,(0,0,.36),(0,0,.374),.007,BRS); box(CAR,(-.350,-.50,.125),(.075,.18,.09),LBK,(0,0,0),.02)
# red ghost of the car for the skid that must not happen
GHM=D.materials.new('ghost'); GHM.use_nodes=True; nt=GHM.node_tree; o=nt.nodes['Material Output']; t=nt.nodes.new('ShaderNodeBsdfTransparent'); e=nt.nodes['Principled BSDF']; e.inputs['Base Color'].default_value=(.95,.02,.015,1); e.inputs['Emission Color'].default_value=(1,.03,.02,1); e.inputs['Emission Strength'].default_value=.45; e.inputs['Roughness'].default_value=.35; lw=nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.4; pw=nt.nodes.new('ShaderNodeMath'); pw.operation='MULTIPLY_ADD'; pw.inputs[1].default_value=.3; pw.inputs[2].default_value=.4; nt.links.new(lw.outputs['Facing'],pw.inputs[0]); x=nt.nodes.new('ShaderNodeMixShader'); nt.links.new(pw.outputs[0],x.inputs[0]); nt.links.new(t.outputs[0],x.inputs[1]); nt.links.new(e.outputs[0],x.inputs[2]); nt.links.new(x.outputs[0],o.inputs['Surface']); GHA=pw
V=[];F=[]; ci=CAR.matrix_world.inverted()
for n,o_ in CO.items():
    if n.startswith('Body') and not any(k in n for k in('Wiper','Gasket','Under','Interior','Mirror')) or any(o_ in L for L in TIRE.values()): b=len(V); m=ci@o_.matrix_world; V+=[m@v.co for v in o_.data.vertices]; F+=[tuple(b+i for i in p.vertices) for p in o_.data.polygons]
GHO=mesh('ghost',V,F,GHM); GHO.hide_render=True; GHO.visible_shadow=False
# the dash screen: speed in mph and the gear
from PIL import Image as PI_,ImageDraw as PD_,ImageFont as PF_
DASHN=[n for n in D.materials['Dashboard'].node_tree.nodes if n.type=='TEX_IMAGE' and n.image and tuple(n.image.size)==(1024,256)]; DASHI=DASHN[0].image; DASHN=[n for n in DASHN if n.image==DASHI]; DASHC={}          # a fresh image per reading: Cycles' persistent data keeps showing the first pixels of an image that is only repainted
def dash(v,g):
    q=(round(v),g)
    if q in DASHC: [setattr(n,'image',DASHC[q]) for n in DASHN if n.image!=DASHC[q]]; return
    im=PI_.new('L',(1024,256),0); d=PD_.Draw(im); f=lambda s:PF_.truetype(FONT,s); w=d.textlength(f'{v:.0f}',font=f(190)); d.text((430-w/2,8),f'{v:.0f}',font=f(190),fill=255); d.text((575,150),'MPH',font=f(58),fill=230); d.text((735,14),'GEAR',font=f(42),fill=230); d.text((760,58),str(g),font=f(170),fill=255); [d.rectangle((90+i*22,215-i*14,104+i*22,225),fill=255 if i<v/9 else 60) for i in range(9)]; a=np.asarray(im,np.float32)[::-1]/255; px=np.ones((256,1024,4),np.float32); px[...,:3]=a[...,None]; j=D.images.new('dash%d_%d'%q,1024,256); j.colorspace_settings.name=DASHI.colorspace_settings.name; j.pixels.foreach_set(px.ravel()); j.pack(); DASHC[q]=j; [setattr(n,'image',j) for n in DASHN]

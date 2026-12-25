# makes man0.npz (field jacket, fedora), man1.npz (work clothes, bare head for a cap) and beast.npz (bare, very heavy build): arms hanging, facing +y, weights folded onto a few segments
import bpy,sys,os,math,numpy as np
from mathutils import Vector,Matrix,Quaternion
D='/root/.config/blender/5.2/extensions/.user/user_default/mpfb/data'
import addon_utils; addon_utils.enable('bl_ext.user_default.mpfb',default_set=True)
from bl_ext.user_default.mpfb.services.humanservice import HumanService as HS
from bl_ext.user_default.mpfb.services.targetservice import TargetService as TS
SEG=['pel','ch','hd','thL','shL','ftL','thR','shR','ftR','uaL','faL','haL','uaR','faR','haR']; IX={n:i for i,n in enumerate(SEG)}
def seg(b):
    s=b[-1] if b[-2:] in('.L','.R') else ''; n=b[:-2] if s else b
    if n.startswith('upperleg'): return {'th'+s:1}
    if n.startswith('lowerleg'): return {'sh'+s:1}
    if n.startswith('foot') or n.startswith('toe'): return {'ft'+s:1}
    if n.startswith('upperarm'): return {'ua'+s:1}
    if n.startswith('lowerarm'): return {'fa'+s:1}
    if n.startswith('wrist') or n.startswith('finger') or n.startswith('metacarpal'): return {'ha'+s:1}
    if n.startswith('clavicle'): return {'ch':1}
    if n.startswith('shoulder'): return {'ch':.8,'ua'+s:.2}
    if n in('root','spine05') or n.startswith('pelvis'): return {'pel':1}
    if n=='spine04': return {'pel':.65,'ch':.35}
    if n=='spine03': return {'pel':.25,'ch':.75}
    if n.startswith('spine') or n.startswith('breast'): return {'ch':1}
    if n=='neck01': return {'ch':.7,'hd':.3}
    if n=='neck02': return {'ch':.35,'hd':.65}
    return {'hd':1}
def make(out,macro,assets,curls):
    bpy.ops.wm.read_homefile(use_empty=True); [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
    m=TS.get_default_macro_info_dict(); m.update(macro); b=HS.create_human(macro_detail_dict=m); HS.add_builtin_rig(b,'default')
    for f in assets: HS.add_mhclo_asset(f'{D}/{f}',b,asset_type='Clothes',subdiv_levels=0,material_type='MAKESKIN')
    r=b.parent; bpy.context.view_layer.update(); res={}
    for ci,curl in enumerate(curls):
        for p in r.pose.bones: p.matrix_basis=Matrix()
        bpy.context.view_layer.update()
        def turn(n,q):
            p=r.pose.bones[n]; h=p.head.copy(); p.matrix=Matrix.Translation(h)@q.to_matrix().to_4x4()@Matrix.Translation(-h)@p.matrix; bpy.context.view_layer.update()
        def point(n,end,d): h=r.pose.bones[n].head; e=r.pose.bones[end].head; turn(n,(e-h).rotation_difference(Vector(d)))
        for s in('.L','.R'): REST[s]=r.pose.bones['toe2-1'+s].head.z-r.pose.bones['foot'+s].head.z
        for s,k in(('.L',1),('.R',-1)):
            point('upperleg01'+s,'lowerleg01'+s,(k*.02,0,-1)); point('lowerleg01'+s,'foot'+s,(0,.03,-1)); f=r.pose.bones['foot'+s]; tp=r.pose.bones['toe2-1'+s].head; d=(tp-f.head); d.z=0; dd=(tp-f.head); q=dd.copy(); want=Vector((k*.18,-1,0)).normalized()*d.length; want.z=REST[s]; turn('foot'+s,dd.rotation_difference(want))
            point('clavicle'+s,'upperarm01'+s,((r.pose.bones['upperarm01'+s].head-r.pose.bones['clavicle'+s].head)+Vector((0,0,-.012)))); point('upperarm01'+s,'lowerarm01'+s,(k*.10,.02,-1)); point('lowerarm01'+s,'wrist'+s,(k*.05,-.10,-1)); point('wrist'+s,'finger3-1'+s,(k*.0,-.08,-1))
            pal=(r.pose.bones['finger2-1'+s].head-r.pose.bones['finger5-1'+s].head).normalized()        # across the knuckles
            for fi in range(2,6):
                for j,c in enumerate(curl): turn(f'finger{fi}-{j+1}'+s,Quaternion(pal,k*c))
            turn('finger1-2'+s,Quaternion(pal,k*curl[0]*.35)); turn('finger1-3'+s,Quaternion(pal,k*curl[1]*.45))
        dg=bpy.context.evaluated_depsgraph_get(); V=[];F=[];M=[];WT=[];n0=0
        for oi,o in enumerate([b]+[c for c in r.children if c.type=='MESH' and c!=b]+[c for c in b.children if c.type=='MESH']):
            e=o.evaluated_get(dg); me=e.to_mesh(preserve_all_data_layers=True,depsgraph=dg); W=o.matrix_world; g={i:seg(vg.name) if vg.name in r.data.bones else None for i,vg in enumerate(o.vertex_groups)}
            v=np.array([W@x.co for x in me.vertices]); w=np.zeros((len(v),len(SEG)))
            for i,x in enumerate(me.vertices):
                for q in x.groups:
                    s=g.get(q.group)
                    if s: 
                        for a,c in s.items(): w[i,IX[a]]+=c*q.weight
            bad=w.sum(1)<1e-4; w[bad,IX['hd']]=1; w/=w.sum(1,keepdims=True); f=[tuple(p.vertices) for p in me.polygons]
            # split into connected pieces so trousers, jacket and shirt can have their own cloth
            pa=list(range(len(v)))
            def fd(a):
                while pa[a]!=a: pa[a]=pa[pa[a]]; a=pa[a]
                return a
            for p in f:
                for q in p[1:]: pa[fd(p[0])]=fd(q)
            root=np.array([fd(i) for i in range(len(v))]); u,c=np.unique(root,return_counts=True); order={int(a):k for k,a in enumerate(u[np.argsort(-c)])}
            if ci==0: print(o.name,len(v),len(f),'bad',bad.sum(),[(int(np.sum(root==a)),v[root==a][:,2].min().round(2),v[root==a][:,2].max().round(2)) for a in u[np.argsort(-c)][:7]])
            for p in f: F.append(tuple(a+n0 for a in p)); M.append(oi*100+min(99,order[int(root[p[0]])]))
            V.append(v); WT.append(w); n0+=len(v); e.to_mesh_clear()
        V=np.vstack(V); V[:,:2]*=-1; J={n:r.pose.bones[n].head.copy() for n in('spine05','spine03','neck02','upperleg01.L','lowerleg01.L','foot.L','upperleg01.R','lowerleg01.R','foot.R','upperarm01.L','lowerarm01.L','wrist.L','upperarm01.R','lowerarm01.R','wrist.R')}; J={k:np.array([-v.x,-v.y,v.z]) for k,v in J.items()}; res[f'V{ci}']=V
    z0=res['V0'][:,2].min(); mxn=max(len(f) for f in F); FA=np.full((len(F),4),-1,np.int32)
    for i,f in enumerate(F): FA[i,:len(f)]=f[:4]
    out_={k:(v-np.array([0,0,z0])).astype(np.float32) for k,v in res.items()}; np.savez_compressed(out,F=FA,M=np.array(M,np.int32),W=np.vstack(WT).astype(np.float32),J=np.array([J[k]-np.array([0,0,z0]) for k in J],np.float32),JN=np.array(list(J)),**out_); print(out,V.shape,len(F),{k:(v-np.array([0,0,z0])).round(3).tolist() for k,v in J.items()})
REST={}
rel=(.30,.35,.22); fist=(.95,1.15,.7); hold=(.62,.80,.50)
A=dict(gender=1.,age=.62,muscle=.60,weight=.56,height=.56,proportions=.5)
if 'men' in sys.argv:
    make('man0.npz',A,['clothes/male_casualsuit05/male_casualsuit05.mhclo','clothes/shoes04/shoes04.mhclo','hair/short01/short01.mhclo','clothes/fedora01/fedora.mhclo','eyes/low-poly/low-poly.mhclo'],[rel,fist,hold])
    make('man1.npz',dict(A,age=.55,weight=.66,height=.50),['clothes/male_casualsuit01/male_casualsuit01.mhclo','clothes/shoes01/shoes01.mhclo','hair/short04/short04.mhclo','eyes/low-poly/low-poly.mhclo'],[rel,fist,hold])
if 'beast' in sys.argv: make('beast.npz',dict(gender=1.,age=.6,muscle=1.,weight=.80,height=.7,proportions=.35),[],[(.45,.5,.3)])

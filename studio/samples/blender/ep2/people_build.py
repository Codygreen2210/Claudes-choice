# the crowd's bodies (MakeHuman, CC0 parts): python3 people_build.py  -> /root/vt/ep2/crowd/{A..E}.blend
import bpy,os,sys; D='/root/.config/blender/5.2/extensions/.user/user_default/mpfb/data'
import addon_utils; addon_utils.enable('bl_ext.user_default.mpfb',default_set=True)
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService
g=lambda **k:k
WHO=dict(A=(g(gender=1.,age=.62,muscle=.5,weight=.62,height=.60,proportions=.5),'short04','male_casualsuit05','shoes02','middleage_caucasian_male'),B=(g(gender=0.,age=.45,muscle=.45,weight=.48,height=.52,proportions=.7),'ponytail01','female_casualsuit01','shoes04','young_caucasian_female'),C=(g(gender=1.,age=.45,muscle=.62,weight=.5,height=.62,proportions=.7,african=1.,asian=0.,caucasian=0.),'short01','male_casualsuit02','shoes01','young_african_male'),D=(g(gender=0.,age=.62,muscle=.45,weight=.58,height=.50,proportions=.6),'bob01','female_casualsuit01','shoes03','middleage_caucasian_female'),E=(g(gender=1.,age=.5,muscle=.5,weight=.62,height=.55,proportions=.6),'short03','male_casualsuit04','shoes06','young_caucasian_male'))
for w in (sys.argv[1:] or WHO):
    mc_,hair,suit,shoe,sk=WHO[w]; bpy.ops.wm.read_homefile(use_empty=True); [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; m=TargetService.get_default_macro_info_dict(); r=m.get('race'); [r.__setitem__(k,mc_.pop(k)) for k in list(mc_) if r and k in r]; m.update(mc_); b=HumanService.create_human(macro_detail_dict=m); HumanService.add_builtin_rig(b,'default'); HumanService.set_character_skin(f'{D}/skins/{sk}/{sk}.mhmat',b,skin_type='MAKESKIN')
    for f,t in(('eyes/high-poly/high-poly','Eyes'),('eyebrows/eyebrow001/eyebrow001','Eyebrows'),(f'hair/{hair}/{hair}','Hair'),(f'clothes/{suit}/{suit}','Clothes'),(f'clothes/{shoe}/{shoe}','Clothes')):
        try: o=HumanService.add_mhclo_asset(f'{D}/{f}.mhclo',b,asset_type=t,subdiv_levels=0,material_type='MAKESKIN'); 
        except Exception as e: print('FAIL',w,f,e); continue
        o['part']=dict(Eyes='eyes',Eyebrows='brow',Hair='hair',Clothes='cloth' if 'suit' in f else 'shoes')[t]
    b['part']='skin'; bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=f'/root/vt/ep2/crowd/{w}.blend'); print(w,[(o.name,len(o.data.vertices)) for o in bpy.data.objects if o.type=='MESH'],flush=True)

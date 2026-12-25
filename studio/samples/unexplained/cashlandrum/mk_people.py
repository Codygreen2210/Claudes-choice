import sys; A_=sys.argv; src_=open('/root/vt/man/mk.py').read().split("rel=(")[0]
k_="            turn('finger1-2'+s,Quaternion(pal,k*curl[0]*.35)); turn('finger1-3'+s,Quaternion(pal,k*curl[1]*.45))"
assert k_ in src_
src_=src_.replace(k_,k_+"""
            if ci==1:          # a hand laid flat: every joint turned into the plane of the palm, the thumb out to the side
                W_=r.pose.bones['wrist'+s].head.copy(); n_=(r.pose.bones['finger2-1'+s].head-W_).cross(r.pose.bones['finger5-1'+s].head-W_).normalized()
                for fi in range(1,6):
                    for j in(1,2,3):
                        b_=r.pose.bones[f'finger{fi}-{j}'+s]; d_=b_.tail-b_.head; p_=d_-n_*d_.dot(n_)*(1. if fi>1 else .85); turn(b_.name,d_.rotation_difference(p_))""")
exec(src_)
rel=(-.30,-.38,-.26); flat=(0,0,0); OUTD='/home/claude/claudes-choice/studio/samples/blender/roadsketch/'
c=lambda n:f'clothes/{n}/{n}.mhclo'; h=lambda n:f'hair/{n}/{n}.mhclo'; ey='eyes/low-poly/low-poly.mhclo'
make(OUTD+'betty.npz',dict(gender=0.,age=.78,muscle=.45,weight=.62,height=.50,proportions=.45),[c('male_casualsuit03'),c('shoes01'),h('bob02'),ey],[rel,flat])
make(OUTD+'vickie.npz',dict(gender=0.,age=.88,muscle=.42,weight=.72,height=.44,proportions=.4),[c('male_casualsuit02'),c('shoes01'),h('short02'),ey],[rel,flat])
make(OUTD+'colby.npz',dict(gender=1.,age=.150,muscle=.45,weight=.50,height=.50,proportions=.5),[c('male_casualsuit04'),c('shoes01'),h('short04'),ey],[rel,flat])

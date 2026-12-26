src_=open('/root/vt/man/mk4.py').read().split("rel=(-.30")[0]; exec(src_)
rel=(-.30,-.38,-.26); OUTD='/home/claude/claudes-choice/studio/samples/blender/mothsketch/'
c=lambda n:f'clothes/{n}/{n}.mhclo'; h=lambda n:f'hair/{n}/{n}.mhclo'; ey='eyes/low-poly/low-poly.mhclo'; grip=(-.95,-1.15,-.70)
make(OUTD+'guy.npz',dict(gender=1.,age=.50,muscle=.55,weight=.48,height=.55,proportions=.55),[c('male_casualsuit02'),c('shoes01'),h('short02'),ey],[rel,rel,grip])
make(OUTD+'gal.npz',dict(gender=0.,age=.50,muscle=.42,weight=.45,height=.48,proportions=.6),[c('male_casualsuit03'),c('shoes01'),h('bob02'),ey],[rel])
make(OUTD+'gal2.npz',dict(gender=0.,age=.50,muscle=.42,weight=.50,height=.44,proportions=.55),[c('male_casualsuit02'),c('shoes01'),h('ponytail01'),ey],[rel])
make(OUTD+'man.npz',dict(gender=1.,age=.68,muscle=.60,weight=.62,height=.54,proportions=.5),[c('male_casualsuit05'),c('shoes01'),h('short04'),ey],[rel,rel,grip])
make(OUTD+'moth.npz',dict(gender=1.,age=.5,muscle=.86,weight=.36,height=.80,proportions=.62),[],[(-.40,-.45,-.30)])
make(OUTD+'tot.npz',dict(gender=0.,age=.085,muscle=.45,weight=.55,height=.50,proportions=.5),[c('male_casualsuit04'),c('shoes01'),h('bob02'),ey],[rel])

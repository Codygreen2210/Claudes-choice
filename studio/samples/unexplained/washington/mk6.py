src_=open('/root/vt/man/mk4.py').read().split("rel=(-.30")[0]; exec(src_)
rel=(-.30,-.38,-.26); OUTD='/root/vt/doc7/ppl/'
c=lambda n:f'clothes/{n}/{n}.mhclo'; h=lambda n:f'hair/{n}/{n}.mhclo'; ey='eyes/low-poly/low-poly.mhclo'; grip=(-.95,-1.15,-.70)
make(OUTD+'s1.npz',dict(gender=1.,age=.50,muscle=.52,weight=.46,height=.55,proportions=.55),[c('male_casualsuit01'),c('shoes01'),h('short02'),ey],[rel,rel,grip])
make(OUTD+'s2.npz',dict(gender=1.,age=.68,muscle=.55,weight=.64,height=.53,proportions=.5),[c('male_casualsuit01'),c('shoes01'),h('short04'),ey],[rel,rel,grip])
make(OUTD+'s3.npz',dict(gender=1.,age=.58,muscle=.50,weight=.54,height=.57,proportions=.5),[c('male_casualsuit01'),c('shoes01'),h('short01'),ey],[rel,rel,grip])

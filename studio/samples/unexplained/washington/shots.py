import sys; sys.path.insert(0,'/root/vt/doc7/tools'); import film as F
w=F.VO['words']
for i,(a,b,f) in enumerate(F.SH): print(i,F.ORIG[i],f.nm.replace('sketch_','s_'),f'{a:.1f} {b-a:.1f}','<<<' if b-a<2.7 else '',' '.join(x[0] for x in w if a-.05<=x[1]<b-.05)[:150])

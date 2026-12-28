exec(open('/root/vt/doc7/tools/sndlib_s.py').read()); Q=CS['cue']; A=[s[0] for s in SH]+[T]
def loop(q,t0,t1,db,pan=0,fin=.1,fout=.25,start=0.,**k): rec(q,t0,db,t1-t0,pan,at='start',fin=fin,fout=fout,start=start,**k)
J1,J2='Jet,Fighter,CT-114,Tutor','Jet,Fighter,F-16,Fighting Falcon,Medium Distant'
for i,(a,b,n) in enumerate(SH):
    d=b-a
    if n=='chase': loop(J2,a-.05,b+.1,-14,-.05,.04 if i==0 else .12,.3,1.); loop('Jet,Fighter,F-16C',a,b,-21,.1,.05,.3,2.,lp=2600); hum(a,b,-28,74,[(0,.5),(d*.5,1),(d,.6)])
    if n=='jets': loop(J1,a-.2,b+.15,-11,.1,.15,.35,.8)
    if n=='scope': hum(a,b,-32,60); [ping(a+.12+.16*k,81-k%4,-20+(-3 if i>1 else 0),.8,.3-.08*k) for k in range(8 if i==1 else 0)]; [ping(a+.45+1.3*k,76,-22,1.0,.2) for k in range(int(d/1.3))]
    if n=='room': loop('Room Tone Medium Computer Room Fans',a,b,-25,0,.08,.15,1.2*(i%3)); rec('MECHClik_USALightSwitch_On05',a+.04,-27,.2)
    if n=='pilot': loop('Jet,Fighter,F-16C',a,b,-20,0,.08,.2,1.5,lp=1500); hum(a,b,-26,74,[(0,.3),(d*.5,1),(d,1)])
    if n in('doc','reel'): clunk(a+.02); projector(a,b,-23) if n=='reel' else None
    if n=='warm': rec('colorpencil_6',a+.1,-15,1.2,.1,at='start',fin=.02); hum(a,b,-31,60)
    if i and n!='doc': swish(a,-22,.22,500,4200,(-.3,.3)[i%2])
# the first frame starts loud, already moving
boom(.02,-17); bed(0,A[1],'drive',(Dm,Eb),1.9,0); bed(A[1],A[2],'pulse',(Dm,Eb,A7),1.9,1); bed(A[2],A[4],'drive',(Dm,Eb,Gm,A7),1.7,-1); swell(A[4],.8,-19); boom(A[4]-.1,-21); bed(A[4],A[5],'mystery',P4,1.5,1); bed(A[5],A[6],'drive',(Dm,Eb,Gm,A7),1.55,0)
bed(A[6],Q['ar']-.1,'pulse',(Dm,Eb),2.1,1); swell(Q['ar'],.9,-18); boom(Q['ar']-.12,-21); pad(Q['ar'],Q['nb'],(38,45,51),-17,520,.1,.3); bed(Q['nb'],A[10],'mystery',(Dm,Eb),1.6,1); bed(A[10],A[11]-.2,'mystery',(Dm,),1.5,0); rec('colorpencil_6',Q['lo']+.05,-13,.6,.1,at='start',fin=.02)
o=A[11]; loop('Jet,Fighter,F-16C',o-.05,A[12],-12,0,.05,.5,2.,lp=3200)
for k in range(4): t=o+.20+.30*k; swish(t,-17,.24,200,1900,(-.4,-.15,.1,.35)[k]); ping(t-.03,(79,76,74,69)[k],-14,1.1,(-.4,-.15,.1,.35)[k]); thud(t,-17,62,.3)
bed(A[12],Q['bu'],'light',P2,1.9,1); boom(Q['bu'],-17); bed(Q['bu'],A[15],'pulse',(Dm,Eb),1.5,1); bed(A[15],Q['so'],'pulse',P1,1.6,1); rec('heavy hit',Q['full']-.45,-17,.4)
swell(Q['so'],.8,-19); boom(Q['so']-.12,-21); bed(Q['so'],T,'drive',(Dm,Eb),1.9,0)
finish(None); print('ok')

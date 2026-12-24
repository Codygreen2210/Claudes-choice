exec(open('/root/vt/doc3/tools/sndlib.py').read())
ed=lambda i:SH[i][1]; stu=w('s1','stands'); ts=ed(13) if 0 else WJ['starts']['s8'][1]+.12
bed(0,A_(1),'pulse',(Dm,Eb),1.6,1.5); bed(A_(1),stu-.05,'mystery',(Dm,),2.2,1.5); swell(stu-.02,1.1,-16); boom(stu,-16); bed(stu,ed(2),'drive',(Dm,Eb,A7),2.0,1)
bed(A_(3),ed(4),'pulse',P1,2.1,1.5); bed(A_(5),ed(6),'pulse',(Dm,Eb,Bb,A7),2.1,1.5); bed(A_(7),ed(7),'mystery',(Dm,A7),2.0,1.5); bed(A_(8),ed(8),'drive',(Dm,Eb),1.6,0); bed(A_(9),ed(10),'pulse',P2,2.0,1.5)
bt=w('s7','And'); bed(A_(11),bt-.1,'mystery',(Dm,),1.6,1.5); swell(bt+.3,1.,-16); boom(bt+.35,-10); bed(bt+.35,ed(12),'drive',(Dm,Eb,A7),1.7,1); bed(A_(13),ts-.4,'sad',(Dm,Bb,A7),2.0,2); swell(ts,1.2,-17); boom(ts,-8); [piano(ts,m,-15,1.2) for m in(50,57,62,65)]
steps(0,A_(1),1.37,-9,2); rec('Gentle Tree Creaks',.05,-17,2.2,.4,at='start',start=1.); swish(.08,-14,.5)
a=A_(1); yeti('sniff 04',a+.05,-11,2.2,-.2); squelch(a+.9,-14); yeti('groan 21',stu+.05,-13,2.6,0,-4); [rec(STP[3],stu+.15+.3*k,-15-k,.5,.2*(-1)**k) for k in range(4)]; mudstep(stu+.6,-13); mudstep(stu+1.3,-12)
e=w('s2','yellow'); [mudstep(w('s2','gray')+x,-10) for x in(0,.45,.9)]; yeti('breathe 05',e,-9,2.3,0,-4); thud(e,-12,44,1.)
for k in range(6):
    x=A_(2)+.12+.21*k
    if x<ed(2)-.03: mudstep(x,-12-k*.6,.1+.12*k); rec(STP[3],x+.05,-14-k,.4,.2+.1*k)
yeti('grumble 02',A_(2),-13,.9,.3,-3); clunk(A_(3)); rec('goat_call_03',A_(4)+.7,-12,.6,-.4); rec('Wood_Creak_Basket',A_(4)+1.5,-13,1.3,.4,at='start',lp=5000)
rec('Water_Pouring_02',A_(5)+1.,-12,ed(5)-A_(5)-1.1,.05,at='start',fin=.1,fout=.4,lp=5200,pitch=-2); squelch(A_(5)+.2,-12); clunk(A_(6)); clunk(A_(7)); projector(A_(7)+.1,ed(7),-17); projector(*SH[8],-15)
d_=(ed(8)-A_(8))/7.2
for k in range(7): thud(A_(8)+d_*k,-12,62,.3); rec('CLOCKTick_Crooked Antique Clock',A_(8)+d_*k,-13,.2)
yeti('grumble 02',A_(9)+.1,-9,.9,0,-4); clunk(A_(10)); thud(A_(11)+.05,-13,90,.25); swish(bt+.6,-11,1.1,250,2600,.2); rec('heavy hit',bt+1.4,-12,.4)
t=w('s7','mud')+.05; mudstep(t,-5); squelch(t+.05,-8,.8); thud(t,-7,46,.7); squelch(w('s7','leave')+.1,-9,1.1); rec('heavy hit',w('s8','proved')-.05,-13,.4)
rec('ayak,paddle,calm',A_(14)+.1,-15,3.,.2,at='start',fin=.2,fout=.8,start=1.); x=w('s8','Or')+.75; ping(x,50,-12,2.4,-.3); yeti('breathe 05',x+.3,-12,2.3,-.3,-5,lp=2600)
rec('heavy hit',ts+.02,-11,.4); rec('OBJPack_Big Cardboard Box Impact_ 02',ts+.02,-7,.5,pitch=-3); thud(ts+.02,-7,60,.5)
finish(None)

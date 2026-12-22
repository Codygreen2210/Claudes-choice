exec(open('/root/vt/doc2/tools/sndlib.py').read())
ed=lambda i:SH[i][1]
for i,(a,b) in enumerate(SH): print(i,round(a,2),round(b,2),end=' | ')
A2,A3,A4=A_(1),A_(2),A_(3); wl=w('a2','light',1); wh=w('a2','hit')
bed(0,A2,'drive',(Dm,Eb,A7),1.86,1); bed(A2,wl,'pulse',(Dm,Eb),1.8,1.5); bed(wl,A3,'drive',(Dm,A7),1.35,2); bed(A3,A4,'mystery',(Dm,Eb,Gm,A7),2.3,1.5); bed(A4,A_(6),'pulse',P1,2.2,1.5)
bed(A_(6),A_(9),'pulse',(Dm,Bb,Gm,A7),2.0,1); bed(A_(9),A_(12),'drive',P4,2.1,0); ts=WJ['starts']['a8'][1]+.12; bed(A_(12),ts-.4,'sad',(Dm,A7),2.1,2); swell(ts,1.2,-17); boom(ts,-8); [piano(ts,m,-15,1.2) for m in(50,57,62,65)]
steps(0,A2,2.93,-8,3); thud(.02,-11,44,1.); swish(.1,-12,.5); hum(0,A2,-17,74,[(t,.55+.45*math.sin(t*9)) for t in np.arange(0,A2,.05)],.1)
for t in np.arange(.35,A2,1.9): rec('Bluezone_BC0279_forest_tree_branch_leaf_foliage_impact_short_012',t,-13,.5,.4*(-1)**int(t))
steps(A2,wl,2.23,-10,3); thud(wl,-10,40,1.4); boom(wl,-16); rec('ELECMisc_Impact Electric Tonal Deep',wl,-13,1.6); hum(wl,A3,-13,55,[(0,1),(1,.7),(2.4,.5)],.12); steps(wl+.1,wh,3.,-13,3)
rec('Lamps.wav',wl+.25,-20,1.8,.5,at='start'); rec('Dog_small_far_barking_echo',wl+.3,-21,2.,-.5,at='start')
for k in range(3): rec('Hand-to-Hand Combat - Body Hits - Body Slam Floor',wh+.12+.07*k,-8-k,.4,.25*(k-1),-4); rec('leaves_pile_pick_up_04',wh+.2+.07*k,-14,.6,.25*(k-1))
gm=lambda T_:float(np.interp(T_,(A3,w('a3','slipped'),A4),(5.4,13.4,16.9)))
q=np.arange(0,A4-A3,.04); hum(A3,A4,-14,52,[(t,(.45+.55*max(0,math.sin(gm(A3+t)*3.4))**2)*(1-max(0,min(1,(gm(A3+t)-16.3)/.6)))) for t in q],.08)
for k in range(12):
    p=(math.pi/2+2*math.pi*k)/3.4
    if 5.5<p<16: ping(float(np.interp(p,(5.4,13.4,16.9),(A3,w('a3','slipped'),A4))),57,-20,1.1)
swish(w('a3','slipped')+.4,-11,1.3,250,2600,.4)
def wk(t0,t1,off):
    steps(t0,t1,1.08,-11,2); hum(t0,t1,-19,58,[(t,.10+max(0,math.sin((t+off)*2.6+.6))**.7) for t in np.arange(0,t1-t0,.05)],.06)
    for k in range(6):
        p=t0-off+(math.pi/2-.6+2*math.pi*k)/2.6
        if t0<p<t1: ping(p,62,-18,1.2)
wk(*SH[3],0); wk(*SH[5],3.); rclick(A_(4)+.9,-10); tapeh(A_(4)+.95,1.0,-29)
clunk(A_(6)); f1=A_(7); steps(*SH[7],1.34,-13,2); x=f1+1.4-.2; swish(x,-11,.7,250,2400); ping(x,69,-17,1.6)
clunk(A_(8)); rclick(A_(8)+.3,-11); t0=w('a6','there',0)-.05; ping(t0,69,-15,1.4)
for i in range(5): rec('CLOCKTick_Crooked Antique Clock',t0+.25+i*.24,-10,.2); thud(t0+.25+i*.24,-14,80,.2)
ping(w('a6','there',1)+.2,69,-14,1.6)
clunk(A_(9)); rec('heavy hit',w('a7','case')-.05,-10,.4); thud(w('a7','case')-.05,-8,60,.5); steps(*SH[10],1.34,-12,2); x=A_(10)+.4; swish(x,-12,.7,250,2400); ping(x,69,-17,1.6)
clunk(A_(12)); rec('Medium Waves at Pebble Beach',A_(13),-17,ed(13)-A_(13),at='start',fin=.15); clunk(A_(13)); x=w('a8','tore'); rec('building_collapse_debris_falling_rock_rubble_008',x,-11,1.8,fout=.8); thud(x,-10,42,1.); rec('Medium Waves at Pebble Beach',A_(14),-17,T-A_(14)-.05,at='start',fin=.1,start=5.)
rec('heavy hit',ts+.02,-11,.4); rec('OBJPack_Big Cardboard Box Impact_ 02',ts+.02,-7,.5,pitch=-3); thud(ts+.02,-7,60,.5)
finish(None)

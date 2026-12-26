# effects that follow the drawings: every cue is found from the scene clock of the frame on screen (rec_*.json), so cause and sound stay together
RF=json.load(open(D+('rec_s.json' if SHT else 'rec_l.json'))); RUN=[]
for s,ms,i in RF:
    s=s[2:] if s[:2]=='v_' else s
    if RUN and RUN[-1][0]==s and i==RUN[-1][1][-1]+1 and -200<ms-RUN[-1][2][-1]<200: RUN[-1][1].append(i); RUN[-1][2].append(ms)
    else: RUN.append([s,[i],[ms]])
RUN=[(s,np.array(i)/30,np.array(m)/1000) for s,i,m in RUN]
def cross(r,q):          # film time at which the scene clock passes q, or None
    s,t,m=r; k=np.nonzero(m>=q)[0]
    return float(t[k[0]]) if len(k) and k[0]>0 else None
ss_=lambda a,b,x:(lambda u:u*u*(3-2*u))(min(1,max(0,(x-a)/(b-a))))
def envrec(q,r,f,db,pan=0,start=0.,lp=None,hp=None,pitch=0,k=0):
    s,t,m=r; e=np.array([f(x) for x in m]); 
    if e.max()<=.01: return
    d=t[-1]-t[0]+1/30; rec(q,t[0],db,d,pan,pitch,at='start',fin=.02,fout=min(.08,d*.2),lp=lp,hp=hp,start=start,k=k,env=[(float(a-t[0]),float(b)) for a,b in zip(t,e)])

VET='1967 Corvette OnBoard-Group B'; TIRE='VEHTire_Car'; BGO='METLImpt_METAL SWING HIT'
def wing(t,db,pan=0,big=1.):          # one down-beat of a big soft wing: air pushed, then the feathers
    n=int(.42*SR); q=np.linspace(0,1,n); x=sg.sosfilt(sg.butter(2,[70,520],'bp',fs=SR,output='sos'),rng.standard_normal(n)); x*=np.interp(q,[0,.22,.42,1],[0,1,.45,0]); put(fx,x/np.abs(x).max(),t-.10,db,pan); swish(t+.05,db-7,.26,500,2600,pan); rec('FOLYClth_ClothMovement24',t-.02,db-6,.30,pan,-6,at='start',fin=.03,fout=.15,lp=2600)
def flaps(r,f,off,db,lo=-9,hi=99,lp=0):
    s,t,m=r; k=0
    while True:
        q=(k+.5)/f+off; k+=1
        if q>m[-1] or q>hi: break
        if q<max(m[0],lo): continue
        x=cross(r,q); (wing(x,db+rng.uniform(-1,1),.15*(-1)**k) if x else None)
def eyeson(t,db): ping(t,50,db,1.6); ping(t+.02,56.4,db-3,1.4)          # the eyes light up: one low, sour tone
def scenes(g0=0.):
    for r in RUN:
        g=g0
        s,t,m=r; t0,t1=float(t[0]),float(t[-1])+1/30; d=t1-t0; one=lambda x:1.
        if s=='cruise': envrec(VET,r,one,-15+g,.15,1.,lp=1500); envrec(TIRE,r,one,-20+g,.1,8.,lp=3600)
        if s in('stand','gone'):
            envrec(VET,r,one,-25+g,-.1,3.,lp=420)
            if s=='stand':
                x=cross(r,.12) or t0; eyeson(x+.05,-15+g); (rec('Skids_Tarmac_t3',t0,-17+g,.6,.2,at='start',fin=.03,fout=.3,start=6.,lp=4200) if m[0]<.3 else None)
        if s=='face':
            eyeson(t0+.05,-15+g); hum(t0,t1,-29+g,52); q=t0+.9
            while q<t1-.5: rec('HMNBrth_Respirator',q,-21+g,1.1,0,-7,at='start',fin=.25,fout=.45,lp=900,start=.5); q+=2.4
        if s=='spread':
            x=cross(r,3.5); (wing(x,-10+g),rec('FOLYClth_ClothMovement29',x+.05,-13+g,1.2,0,-5,at='start',fin=.06,fout=.5,lp=3000)) if x else None
        if s=='chase': envrec(VET,r,one,-13+g,.1,4.,lp=3400); envrec(TIRE,r,one,-16+g,.1,20.,lp=5000); flaps(r,1.75,0.,-9+g)
        if s=='inside': envrec(VET,r,one,-17+g,.1,5.,lp=900); envrec(TIRE,r,one,-19+g,.1,24.,lp=1800); flaps(r,1.75,0.,-11+g)
        if s=='rise': envrec(VET,r,one,-24+g,-.1,3.,lp=500); x=cross(r,1.35); (wing(x,-10+g) if x else None); flaps(r,2.1,2.55,-8+g,2.55); x=cross(r,3.9); (swish(x,-9+g,.8,200,2200) if x else None)
        if s=='run':
            k=0
            while True:
                q=.5+(math.pi*(k+.5))/7.6; k+=1
                if q>m[-1]: break
                x=cross(r,q)
                if x: rec(STP[1+k%2],x,-12+g,.3,.2*(-1)**k,-4,lp=4200); rec(STP[3],x+.03,-17+g,.35,-.1); thud(x,-20+g,70,.2)
            x=cross(r,2.1); (rec('FOLYClth_ClothMovement29',x,-13+g,.7,0,-5,at='start',lp=3000),wing(x,-13+g)) if x else None
        if s=='deputy':
            envrec(VET,r,one,-26+g,.3,3.,lp=400); x=cross(r,.12); (rec('VEHDoor_1967 Corvette',x,-14+g,.9,.3,at='start') if x else None); envrec('03 Wind_grass_',r,lambda x:ss_(2.2,4.2,x),-15+g,-.2,3.,lp=3000); k=0
            while k*math.pi*2/4.2<m[-1]: x=cross(r,k*math.pi*2/4.2+.3); (rec('MECHLtch_Click Deep',x,-27+g,.2,.4,lp=2400) if x else None); k+=1
        if s=='grave':
            swish(cross(r,3.4) or t0+1,-11+g,1.6,150,1500); swish(cross(r,4.7) or t1,-14+g,1.0,150,1300)
            for q in(.8,1.2,1.65): x=cross(r,q); (rec('FOLYClth_ClothMovement24',x,-17+g,.6,.2,at='start') if x else None)
        if s=='dog':
            x=cross(r,1.05); (rec('MECHClik_USALightSwitch_On05',x,-12+g,.2,-.3) if x else None); x=cross(r,2.75); (eyeson(x,-14+g) if x else None)
            if m[0]<.2: x=t0+.2; rec('SBsfi2_Old Cable TV',x-.1,-17+g,1.25,-.3,at='start',fin=.02,lp=6000); rec('Dog_big_close_barking_growling',x+1.5,-13+g,1.3,.2,at='start',fout=.3,lp=5000)
            x=cross(r,5.02)
            if x:
                rec('Dogs_big_close_barking',x-.15,-10+g,1.0,.1,at='start',fout=.25); rec('Dog_small_far_barking_echo',x+1.55,-15+g,1.4,.1,-4,at='start',fout=.5)
                for k in range(14): q=x+.32+k*.232; (rec(STP[3],q,-16-k*1.1+g,.25,.1,lp=5000) if q<t1 else None)
        if s=='mom':
            x=cross(r,1.75); (rec('32  Red Deer_walking_grass',x,-12+g,1.6,.3,at='start',fin=.2,fout=.5,lp=4200),swish(x+.9,-13+g,1.5,120,900)) if x else None; x=cross(r,2.7); (eyeson(x,-13+g),rec('HMNBrth_Police Officer Gasp',x+.25,-17+g,.6,-.2,3,at='start')) if x else None
            for q in(3.15,3.68,4.2): x=cross(r,q); (rec(STP[1],x,-15+g,.3,-.2,lp=4200) if x else None)
        if s=='crowd': envrec(VET,r,one,-20+g,-.2,2.,lp=800); envrec(TIRE,r,one,-21+g,.3,12.,lp=2600)
        if s=='span': envrec(TIRE,r,one,-20+g,.1,16.,lp=1600); envrec('Waves Splashing Boat D',r,one,-25+g,-.2,1.,lp=1800)
        if s=='bar':
            for q in(2.5,3.4,4.2,4.9): x=cross(r,q); (rec('ice, crack, ice block',x,-15+g,.22,0,-5,lp=5000),put(fx,nz(.05,1500,6000,[1,.2,0]),x,-16+g)) if x else None
            if m[0]<4.6: envrec('DSGNRise_Tense Metallic Creaky',r,lambda x:.5+.5*ss_(2,5.6,x),-21+g,0,1.,lp=1800)
            x=cross(r,5.62)
            if x: rec('WEAPWhip_WHIP Snap Crack',x,-7+g,.5); rec('Bluezone_BC0251_heavy_metal_impact_metal_plate_medium',x,-9+g,1.8,fout=1.2); thud(x,-9+g,48,.9); put(fx,nz(.10,900,9000,[1,.35,.1,0]),x-.002,-9+g)
        if s=='fall':
            g=g-4.5; T0=[.5,.9,1.5,1.9,2.3,2.7,3.1,3.6]; envrec('DSGNRise_Tense Metallic Creaky',r,lambda x:ss_(.5,1.2,x),-15+g,0,1.4,lp=2600); envrec('Bluezone_BC0275_building_collapse_debris_falling_rock_rubble',r,lambda x:ss_(1.8,3.,x),-14+g,0,.3,lp=2000)
            for k,q in enumerate(T0):
                x=cross(r,q+.05); (rec('Bluezone_BC0251_heavy_metal_impact_large_tank',x,-14+g,1.,-.3+.08*k,-3,lp=2600) if x and k%2==0 else None); x=cross(r,q+1.75); (thud(x,-12+g,42,1.1),rec('Bluezone_BC0298_designed_water_impact',x,-14+g,1.4,-.3+.08*k,-3,lp=2600)) if x else None
        if s=='river': envrec('Waves Splashing Boat D',r,one,-19+g,-.1,2.,lp=1600)
        if s=='field':
            envrec('MACHInd_Crane Onboard',r,one,-21+g,.1,2.,lp=2200); 
            for q in(1.6,4.3,7.1): x=cross(r,q); (rec('METLImpt_Metal Impact-03',x,-17+g,.9,.2,-3,lp=3600) if x else None)
        if s=='sweep':
            for q,dn in((3.1,0),(5.3,1),(6.9,0)): x=cross(r,q+.03); (rec('Bluezone_BC0302_industrial_lever_switch_small',x,-12+g,.3),(eyeson(x+.06,-13+g) if not dn else swish(x+.05,-18+g,.3,200,900))) if x else None
            envrec(VET,r,one,-27+g,.3,3.,lp=380)
        if s=='owl':
            x=cross(r,1.04); (rec('MECHClik_USALightSwitch_On05',x,-13+g,.2),eyeson(x+.08,-14+g)) if x else None; rec('BIRDPrey_Spring Night Deciduous Forest Many Tawny Owls',t0+.5,-14+g,d-.6,.2,at='start',fin=.1,fout=.4)
        if s=='lineup': rec('FOLYClth_ClothMovement29',t0+.3,-17+g,1.1,.3,-4,at='start',fin=.05,lp=3000)

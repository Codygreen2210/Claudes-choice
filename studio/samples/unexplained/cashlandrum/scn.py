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
ss_=lambda a,b,x:(lambda u:u*u*(3-2*u))(min(1,max(0,(x-a)/(b-a)))); BST=[(.9,2.7),(5.1,6.9),(9.3,11.1),(13.5,15.3),(17.7,19.5)]
burst=lambda t,B:max([ss_(a,a+.28,t)*(1-ss_(b-.35,b,t)) for a,b in B] or [0])
def envrec(q,r,f,db,pan=0,start=0.,lp=None,hp=None,pitch=0,k=0):
    s,t,m=r; e=np.array([f(x) for x in m]); 
    if e.max()<=.01: return
    d=t[-1]-t[0]+1/30; rec(q,t[0],db,d,pan,pitch,at='start',fin=.02,fout=min(.08,d*.2),lp=lp,hp=hp,start=start,k=k,env=[(float(a-t[0]),float(b)) for a,b in zip(t,e)])
FB=dict(hang=(BST,0,-9),close=(BST,0,-7),betty=(BST,.5,-11),inside=(BST,.4,-13),brake=([(5.7,7.5)],0,-9),leave=([(.1,1.9),(3.6,5.0)],0,-15),swarm=([(-.3,1.8),(5.2,6.6)],0,-17))
CHK='AEROHeli_InsJ_Helicopter_Flyby_Close_03_Chinook'; MIL='black_hawk_t3_ext'
def scenes(g=0.):
    for r in RUN:
        s,t,m=r
        if s in FB:          # the fire: a roar that is there only while it burns, with an air-brake hiss as it lights
            B,o,db=FB[s]; f=lambda x:burst(x+o,B); envrec('FIREBurn_Loop',r,f,db+g,0,1.,lp=6500 if s in('hang','close','brake') else 2600); envrec('Firestorm Flamer',r,f,db-5+g,0,.7,lp=3800 if s in('hang','close','brake') else 1600,pitch=-5)
            for a,b in B:
                x=cross(r,a-o+.02)
                if x is None and m[0]-(a-o)>0 and m[0]<a-o+.3: x=float(t[0])
                if x is not None: rec('air_release_brakes',x+.03,db-4+g,.9,0,at='peak',fout=.6,lp=7000 if db>-9 else 3000); thud(x+.02,db-5+g,40,1.1)
        if s in('hang','close','brake'):   # the thing itself hums, lower when the fire is off
            hum(t[0],t[-1]+.03,-25+g,58)
        if s in('drive','twelve'): v=-15 if s=='drive' else -20; envrec('VEHTire_Car',r,lambda x:1.,v+g,.15,4.,lp=5200); envrec('TownDrivingAmbience06',r,lambda x:1.,v-3+g,.1,6.,lp=1500)
        if s=='brake':
            envrec('VEHTire_Car',r,lambda x:(ss_(2.4,4.3,x)*(1-ss_(5.6,6.6,x))),-11+g,.2,20.,lp=5200); x=cross(r,4.55); (rec('Skids_Tarmac_t3',x,-16+g,1.9,.2,at='start',fin=.12,fout=.35,start=6.,lp=6500) if x else None); x=cross(r,6.62); (thud(x,-11+g,60,.4),rec('Wood_Creak_Basket',x+.03,-20,.6,.2,at='start',lp=3000)) if x else None
            for q,p in((7.55,-.15),(7.85,.3)): x=cross(r,q); (rec('Car Door Open and Close Exterior 04',x,-11+g,.75,p,at='start',fin=.01,fout=.2) if x else None)
        if s=='empty':
            envrec('VEHTire_Car',r,lambda x:ss_(.4,1.6,x)*max(0,1-(max(0,x-1.6)/8.5))**1.6,-10+g,.1,40.,lp=4500); envrec('TownDrivingAmbience13',r,lambda x:(.4 if x<.4 else 1.)*max(0,1-(max(0,x-1.2)/8.))**1.8,-12+g,.1,9.,lp=1300)
        if s=='swarm': envrec(CHK,r,lambda x:ss_(.2,4.2,x)**1.4,-7+g,0,9.,lp=6000); envrec(MIL,r,lambda x:ss_(.8,4.6,x),-10+g,-.3,8.,lp=5200)
        if s=='leave': envrec(CHK,r,lambda x:1-.9*ss_(2.5,9.6,x),-8+g,0,17.,lp=5000); envrec(MIL,r,lambda x:1-.95*ss_(2.,8.5,x),-11+g,.3,14.,lp=4200)
        if s=='chin': envrec(CHK,r,lambda x:.45+.55*ss_(2.,6.8,x),-9+g,-.1,0.,lp=8000)
        if s=='twelve': envrec(CHK,r,lambda x:.6+.4*math.sin(min(3.14,x*.6)),-10+g,.1,20.,lp=4200); envrec(MIL,r,lambda x:.7,-13+g,-.35,16.,lp=3800)
        if s=='betty':
            for q in(.25,3.1,4.55,7.4): x=cross(r,q); (rec('FOLYClth_ClothMovement24',x,-16+g,.8,.1,at='start') if x else None)
        if s=='inside':
            for q in(1.0,4.6,7.8): x=cross(r,q); (rec('FOLYClth_ClothMovement29',x,-17+g,.9,-.1,at='start') if x else None)
        if s=='handle':
            x=cross(r,.12); (rec('Leather_Scrunch',x,-15+g,1.0,-.2,at='start',start=1.) if x else None); x=cross(r,1.55)
            if x: thud(x,-15+g,180,.12); rec('SIZZLE Water',x,-9+g,.75,.1,at='start',fin=.005,fout=.5,hp=700,start=1.2); swish(x+.28,-12+g,.3,300,3200)
            x=cross(r,2.6); (rec('Leather_Scrunch',x,-10+g,1.1,-.1,at='start',start=4.) if x else None); x=cross(r,4.95); (thud(x,-13+g,110,.22),rec('MECHLtch_Click Deep Mechanism Latch',x+.05,-10+g,.3,.1),rec('Leather_Scrunch',x-.05,-11+g,.8,0,at='start',start=7.)) if x else None
        if s=='dash':
            x=cross(r,.9); (thud(x,-10+g,75,.4),rec('Sponge 05',x,-14+g,.6,0,at='start',lp=3500)) if x else None; x=cross(r,4.25); (rec('Sponge 26',x,-14+g,.7,0,at='start',lp=3500),swish(x+.5,-20+g,.6,200,1600)) if x else None
        if s=='bed':
            q=math.ceil(m[0]/.9)*.9
            while q<m[-1]: x=cross(r,q+.54) ; (put(fx,np.sin(2*np.pi*np.cumsum(np.linspace(900,1500,1400))/SR)*np.exp(-np.arange(1400)/330),x,-22+g,-.3) if x else None); q+=.9
            rec('FOLYClth_ClothMovement29',float(t[0])+.25,-19+g,1.1,.1,at='start')
        if s=='brush':
            for q in(.5,1.7,3.0,4.3): 
                x=cross(r,q+.05); (swish(x+.35,-15+g,.8,900,5200,.2) if x else None); x=cross(r,q+1.1); (rec('ClothMovement24',x,-14+g,.35,.1,at='start',hp=500),thud(x,-23+g,120,.15)) if x else None

from draw2d import *; import sys; A='/root/vt/doc7/art/'
def grit(o,k=1.,seed=3):
    "ink-on-newsprint feel: soft uneven color, fine tooth, tiny misses in the blacks"
    r=np.random.default_rng(seed); lo=cv2.resize(cv2.GaussianBlur(r.normal(0,1,(135,240)).astype(np.float32),(0,0),1.6),(W,H),interpolation=2); md=cv2.resize(r.normal(0,1,(H//5,W//5)).astype(np.float32),(W,H),interpolation=2); f=1+k*(.075*lo/lo.std()*.17+.022*md); g=o.astype(np.float32)*f[...,None]+k*2.2*md[...,None]; return np.clip(g,0,255).astype(np.uint8)
def tr(P,sc,rot,src,dst): a=math.radians(rot); M=sc*np.array([[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]]); return (np.asarray(P,float)-src)@M.T+dst
def soft(P,k=9):
    "round a hand-traced contour"
    P=np.asarray(P,float); q=np.vstack([P,P[:1]]); d=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; u=np.arange(0,d[-1],6.); X=np.c_[np.interp(u,d,q[:,0]),np.interp(u,d,q[:,1])]; g=np.exp(-.5*(np.arange(-20,21)/k*2.4)**2); g/=g.sum(); return np.c_[[np.convolve(np.r_[X[-20:,i],X[:,i],X[:20,i]],g,'valid') for i in(0,1)]].T
def burst():
    p=Pad(); c=p.c; c.set_source_rgb(.96,.60,.10); c.paint(); r=np.random.default_rng(4); cx,cy=1560,980; n=26
    for i in range(n): a=2*math.pi*(i+.5*r.random())/n; w=math.pi/n*r.uniform(.75,1.1); R=4200; fill(c,[(cx,cy),(cx+R*math.cos(a-w),cy+R*math.sin(a-w)),(cx+R*math.cos(a+w),cy+R*math.sin(a+w))],(.82,.13,.09,1))
    for i in range(130): a=r.uniform(0,2*math.pi); R0=r.uniform(1350,2050); d=np.array([math.cos(a),math.sin(a)]); q=np.array([cx,cy]); brush(c,[q+d*2900,q+d*(2900+R0)/2,q+d*R0],r.uniform(26,70),None,0)
    return p
def cut(im,poly,sc,rot,src,dst):
    m=np.zeros(im.shape[:2],np.uint8); cv2.fillPoly(m,[np.int32(poly)],255,16); a=math.radians(rot); M=np.float32([[sc*math.cos(a),-sc*math.sin(a),0],[sc*math.sin(a),sc*math.cos(a),0]]); M[:,2]=np.float32(dst)-M[:,:2]@np.float32(src); g=cv2.warpAffine(im,M,(W,H),flags=2); m=cv2.warpAffine(m,M,(W,H),flags=1); return g,cv2.GaussianBlur(m,(0,0),1.2)
def lay(o,g,m): k=cv2.merge([m]*3); return cv2.add(cv2.multiply(g,k,scale=1/255),cv2.multiply(o,cv2.bitwise_not(k),scale=1/255))
def face(full=0):
    im=cv2.imread(A+'young4.png'); q=1.6; P=np.float32([(-60,765),(100,695),(262,612),(235,560),(227,480),(240,440),(222,372),(200,300),(216,215),(255,190),(285,130),(350,95),(440,97),(520,66),(600,78),(660,100),(692,150),(690,205),(715,208),(733,290),(715,345),(720,400),(698,432),(706,520),(690,600),(668,672),(760,700),(820,745),(862,835),(884,930),(900,1125),(-60,1125)])*q
    cv2.fillPoly(im,[np.int32(np.float32([(864,832),(846,846),(745,905),(640,1125),(1000,1125),(1000,850)])*q)],(250,250,250))
    b_,g_,r_=[cv2.GaussianBlur(im,(0,0),1.2)[...,i].astype(int) for i in range(3)]; pur=((b_-g_>22)&(b_-r_>8)&(b_<165)).astype(np.uint8); pm=np.zeros(im.shape[:2],np.uint8); cv2.fillPoly(pm,[np.int32(P)],1); pm=cv2.dilate(pm,np.ones((13,13))); bg=((pm==0)|(pur>0)).astype(np.uint8); n,lab=cv2.connectedComponents(bg); bg=np.isin(lab,np.unique(lab[pm==0])[np.unique(lab[pm==0])>0]); fg=((~bg)*255).astype(np.uint8); fg=cv2.morphologyEx(fg,cv2.MORPH_OPEN,cv2.getStructuringElement(2,(9,9))); n,lab,st,_=cv2.connectedComponentsWithStats(fg); fg=(lab==1+np.argmax(st[1:,4])).astype(np.uint8)*255; fg=((cv2.GaussianBlur(fg,(0,0),4)>138)*255).astype(np.uint8); fg[:,:6]=0
    g,m=cut(im,P,1.62,-3,(480*q,430*q),(1130,1000)); a=math.radians(-3); M=np.float32([[1.62*math.cos(a),-1.62*math.sin(a),0],[1.62*math.sin(a),1.62*math.cos(a),0]]); M[:,2]=np.float32((1130,1000))-M[:,:2]@np.float32((480*q,430*q)); m=cv2.GaussianBlur(cv2.warpAffine(fg,M,(W,H)),(0,0),1.2); o=grit(burst().arr()[...,:3]); key=cv2.dilate(m,cv2.getStructuringElement(2,(41,41))); w=np.empty_like(o); w[:]=(240,250,252); o=lay(o,w,cv2.GaussianBlur(key,(0,0),1.5)); k2=cv2.dilate(m,cv2.getStructuringElement(2,(17,17))); w[:]=(14,9,13); o=lay(o,w,cv2.GaussianBlur(k2,(0,0),1.2)); o=lay(o,g,m); return (o,(M,)) if full else o
def scope(full=0,dots=1):
    p=Pad(); c=p.c; c.set_source_rgb(.23,.15,.42); c.paint(); cx,cy,R=2050,1330,1420
    disc=lambda r,col:(c.new_path(),c.arc(cx,cy,r,0,7),c.set_source_rgba(*col),c.fill()); disc(R+190,(*INK,1)); disc(R+168,(.62,.66,.74,1)); 
    c.save(); c.arc(cx,cy,R+168,0,7); c.clip(); fill(c,curve([(cx-400,cy+R+400),(cx+R+300,cy+R+300),(cx+R+400,cy-500),(cx+R*.93,cy-300),(cx+R*.55,cy+R*.95)]),(.33,.34,.50,1)); c.restore()
    disc(R+52,(*INK,1)); disc(R+34,(.52,.90,.60,1)); disc(R+12,(*INK,1)); disc(R,(.16,.62,.31,1)); disc(R*.74,(.21,.70,.36,1)); disc(R*.45,(.30,.79,.45,1)); disc(R*.2,(.48,.90,.58,1))
    for i in range(72): a=i*math.pi/36; l=60 if i%6 else 100; c.set_line_width(9 if i%6 else 15); c.set_source_rgba(*INK,1); c.move_to(cx+(R+160)*math.cos(a),cy+(R+160)*math.sin(a)); c.line_to(cx+(R+160-l)*math.cos(a),cy+(R+160-l)*math.sin(a)); c.stroke()
    for k in(.25,.5,.75): c.new_path(); c.arc(cx,cy,R*k,0,7); c.set_line_width(9); c.set_source_rgba(.80,1,.84,.9); c.stroke()
    for i in range(8): a=i*math.pi/4+.12; brush(c,[(cx,cy),(cx+R*.5*math.cos(a),cy+R*.5*math.sin(a)),(cx+R*.985*math.cos(a),cy+R*.985*math.sin(a))],10,9,8,(.80,1,.84,.85))
    c.save(); c.arc(cx,cy,R+168,0,7); c.new_sub_path(); c.arc(cx,cy,R+54,0,7); c.set_fill_rule(C.FILL_RULE_EVEN_ODD); c.clip()
    for i in range(150): a=-.55+i*.0125+.004*math.sin(i*9.); l=70+55*math.sin(i*2.3)**2; q=lambda r_:(cx+r_*math.cos(a),cy+r_*math.sin(a)); brush(c,[q(R+172),q(R+172-l/2),q(R+172-l)],15,11,0)
    c.restore(); c.set_fill_rule(C.FILL_RULE_WINDING)
    r=np.random.default_rng(2)
    if dots:
     for x,y in((2210,1240),(2330,1130),(2420,1290),(2560,1180),(2500,1420),(2690,1330),(2320,1430)): 
        c.save(); c.translate(x,y); c.rotate(.5); c.scale(1,.62)
        for rr,col in((80,(1,.95,.45,.45)),(52,(*INK,1)),(42,(1,.72,.12,1)),(24,(1,.97,.62,1))): c.new_path(); c.arc(0,0,rr,0,7); c.set_source_rgba(*col); c.fill()
        c.restore()
    c.save(); c.arc(cx,cy,R,0,7); c.clip(); 
    for x0,w in((-700,120),(-520,46)): fill(c,[(cx+x0+500,cy-R),(cx+x0+500+w,cy-R),(cx+x0-900+w,cy+R),(cx+x0-900,cy+R)],(1,1,1,.13))
    c.restore(); o=grit(p.arr()[...,:3]); s=1/.6
    P=np.float32([(306,-4),(250,85),(185,285),(93,385),(92,530),(80,620),(85,682),(150,728),(228,754),(278,794),(382,776),(432,738),(560,688),(657,668),(692,745),(770,818),(800,824),(838,808),(866,818),(912,793),(960,806),(985,772),(1012,764),(1045,884),(1070,910),(1106,904),(1124,870),(1097,762),(1115,763),(1132,740),(1107,700),(1111,652),(1077,618),(1042,562),(1015,542),(900,487),(790,460),(520,466),(518,432),(565,395),(562,320),(640,255),(655,205),(640,-4)])*s
    im=cv2.imread(A+'arm4.png'); mm=np.zeros(im.shape[:2],np.uint8); cv2.circle(mm,(1547,925),24,255,-1); im=cv2.inpaint(im,mm,7,cv2.INPAINT_TELEA); P=soft(P); g,m=cut(im,P,1.28,27,(1090*s,895*s),(2120,1120)); PT=tr(P,1.28,27,(1090*s,895*s),(2120,1120)); g=cv2.addWeighted(g,1.0,g,0,0); sh=np.roll(np.roll(m,62,0),-38,1); d=np.empty_like(o); d[:]=(38,74,18); d2=np.empty_like(o); d2[:]=(60,30,40); YX=np.mgrid[0:H,0:W]; ins=(np.hypot(YX[1]-cx,YX[0]-cy)<R).astype(np.uint8)*255; o=lay(o,d,cv2.min(sh,ins)); pre=o; o=lay(o,g,m); p=Pad(); outline(p.c,PT,17,(-.4,.9),.8); o=p.on(o); return (o,pre,ins,(cx,cy,R),cv2.max(m,cv2.dilate(p.arr()[...,3],np.ones((3,3))))) if full else o
def cloud(o,al=1.,flip=False,tint=(66,30,16),x=0,y=0,sc=1.):
    q=cv2.imread(A+'cloud4.png'); m=((q.max(2)<78)*255).astype(np.uint8); m=cv2.GaussianBlur(m,(0,0),2); m=m[:,::-1].copy() if flip else m; M=np.float32([[sc,0,x],[0,sc,y]]); m=cv2.warpAffine(m,M,(W,H)); t=np.empty_like(o); t[:]=tint; return lay(o,t,cv2.convertScaleAbs(m,alpha=al))
def jet(tr=(330,1010,-.13,2.05)):
    """F-94 Starfire, traced by hand from the 1950s side-view photo (gear up, canopy shut, Air Force star)"""
    p=Pad(3840,2160); c=p.c; c.translate(tr[0],tr[1]); c.rotate(tr[2]); c.scale(tr[3],tr[3]); c.translate(0,-250)
    ME,HI,SH,DK=(.70,.76,.84,1),(.95,.98,1,1),(.36,.45,.62,1),(.10,.11,.20,1)
    # far wing + tank, behind the body
    fw=curve([(700,330,1),(880,318),(1000,262,1),(1040,262,1),(960,345,1)]); 
    fl=curve([(1246,300,1),(1380,292),(1560,318),(1690,352,1),(1560,362),(1400,392),(1246,384,1)]); fill(c,fl,(.98,.36,.06,1)); fill(c,curve([(1246,314,1),(1360,312),(1520,344,1),(1360,372),(1246,372,1)]),(1,.80,.14,1)); fill(c,curve([(1246,326,1),(1330,328),(1420,343,1),(1330,358),(1246,360,1)]),(1,1,.86,1))
    fin=curve([(1085,262,1),(1122,214),(1160,112),(1178,78),(1200,72),(1218,92),(1228,150),(1240,272,1)]); fill(c,fin,ME); clip(c,fin); fill(c,[(1196,60),(1240,60),(1260,290),(1206,290)],SH); fill(c,[(1100,250),(1168,85),(1178,85),(1124,262)],HI); c.restore(); outline(c,fin,5.5,(1,.2)); brush(c,curve([(1204,84),(1210,160),(1214,262)],False),2.4,2.6,1.4)
    body=curve([(50,252),(62,222),(92,206),(150,200),(300,199),(402,203),(560,222),(740,236),(860,243),(1000,254),(1120,262),(1225,280),(1252,300,1),(1254,386,1),(1160,400),(900,408),(700,403),(460,381),(300,357),(200,337),(110,306),(66,280)])
    fill(c,body,ME); clip(c,body)
    fill(c,curve([(110,218),(300,212),(560,234),(900,256),(1240,288),(1240,304),(900,278),(560,258),(300,238),(130,238)]),HI)
    sh=curve([(40,276),(130,290),(300,318),(480,340),(700,352),(980,356),(1260,344),(1270,430),(40,430)]); fill(c,sh,SH)
    bk=curve([(130,322),(300,343),(480,366),(700,384),(950,388),(1260,370),(1270,440),(130,440)]); fill(c,bk,(*INK,1)); feather(c,(170,330),(700,384),44,24,3.4,-1.05,1); feather(c,(700,386),(1240,372),42,26,3.6,-1.15,2)
    fill(c,curve([(30,190),(108,196),(126,212),(132,250),(118,292),(90,320),(20,300)]),(.07,.07,.12,1)); fill(c,curve([(66,232),(88,216),(108,214),(106,224),(84,234),(70,250)]),(.42,.52,.72,1))
    c.set_source_rgba(*INK,.85); c.set_line_width(1.7)
    for L in(((214,200),(222,270),(214,340)),((330,200),(340,250),(338,300)),((830,240),(836,310),(828,400)),((1010,252),(1016,320),(1008,402)),((1130,262),(1138,320),(1130,400))): q=curve(L,False); c.new_path(); c.move_to(*q[0]); [c.line_to(*k) for k in q[1:]]; c.stroke()
    for i in range(46): x=230+i*21; y=206+.045*x+4; c.new_path(); c.arc(x,y+34,1.3,0,7); c.fill()
    c.restore(); outline(c,body,6.4,(0,1),1.1)
    # broken black reflections, like polished metal at night
    clip(c,body)
    for q in ([(150,262),(236,254),(330,262),(420,272),(372,281),(300,276),(230,280),(170,274)],[(560,276),(660,268),(780,280),(900,284),(840,296),(760,292),(690,300),(610,290)],[(1000,300),(1080,292),(1180,302),(1110,314),(1040,312)]): fill(c,curve(q),SH)
    for q in ([(236,300),(300,306),(352,322),(300,320),(256,312)],[(560,322),(660,330),(740,346),(660,344),(590,336)],[(420,226),(520,236),(600,248),(520,245),(440,234)]): fill(c,curve(q),(*INK,1))
    feather(c,(420,262),(560,276),16,20,2.6,1.2,11); feather(c,(770,262),(990,276),24,20,2.6,1.2,12); feather(c,(1040,268),(1230,292),20,22,2.6,1.25,13)
    c.restore()
    clip(c,fin); feather(c,(1200,110),(1204,250),16,-26,2.8,.25,14); c.restore()
    # intake
    it=curve([(372,342),(410,300),(462,284),(505,290),(520,320),(515,352),(492,366),(430,362)]); fill(c,it,ME); clip(c,it); fill(c,[(360,340),(530,338),(530,380),(360,380)],SH); fill(c,curve([(400,312),(452,292),(480,290),(440,306),(402,328)]),HI); c.restore(); outline(c,it,4.4,(0,1)); fill(c,curve([(486,292),(508,292),(520,322),(513,352),(494,362),(478,330)]),(*INK,1)); brush(c,curve([(497,300),(503,325),(498,350)],False),2,3,0,(.36,.45,.62,1))
    # canopy, two men looking up
    can=curve([(404,206,1),(440,172),(490,150),(560,146),(640,162),(712,200),(764,240,1),(600,232),(480,216)]); fill(c,can,(.09,.16,.34,1)); clip(c,can)
    for x,y in((508,203),(622,212)):
        fill(c,curve([(x-40,y+60),(x-32,y+26),(x-8,y+16),(x+22,y+20),(x+38,y+60)]),(.42,.44,.24,1)); fill(c,curve([(x-20,y-4),(x-22,y+8),(x-16,y+21),(x-2,y+22),(x+8,y+10),(x+4,y-8)]),(.93,.66,.48,1)); fill(c,curve([(x-20,y+12),(x-22,y+22),(x-10,y+27),(x,y+22),(x,y+12)]),(.36,.43,.40,1)); brush(c,curve([(x-20,y+13),(x-10,y+11),(x,y+12)],False,6),1.8,2.2,1.2); brush(c,curve([(x-16,y+26),(x-20,y+38),(x-12,y+50)],False,6),4,4.6,4,(.20,.24,.22)); hel=curve([(x-20,y-2),(x-16,y-20),(x+2,y-30),(x+22,y-20),(x+27,y+2),(x+18,y+18),(x+7,y+17),(x+3,y-3)]); fill(c,hel,(.97,.97,.94,1)); clip(c,hel); fill(c,[(x+12,y-34),(x+40,y-34),(x+40,y+30),(x+10,y+30)],(.62,.70,.84,1)); c.restore(); outline(c,hel,2.6,(1,.4)); brush(c,[(x-17,y+2),(x-14,y+2.4),(x-10,y+1)],2.6,3,1); brush(c,curve([(x-19,y-4),(x-14,y-6.5),(x-8,y-5)],False,6),1.6,2.4,.6)
    fill(c,curve([(430,188),(480,160),(545,152),(552,160),(490,170),(446,198)]),(.80,.94,1,.75)); fill(c,curve([(600,160),(650,172),(700,202),(690,206),(645,184),(598,170)]),(.80,.94,1,.6)); c.restore(); outline(c,can,4.6,(0,-1),.5)
    for L in(((452,166),(458,190),(454,212)),((570,147),(580,190),(576,230))): brush(c,curve(L,False),5,5,5,(.70,.76,.84,1)); brush(c,curve([(x+3.4,y) for x,y in L],False),2,2,2)
    # tailplane, wing, tip tank
    tp=curve([(1118,270,1),(1230,262),(1352,262),(1372,272),(1350,280),(1240,290),(1140,284,1)]); fill(c,tp,HI); clip(c,tp); fill(c,[(1100,277),(1390,274),(1390,300),(1100,300)],SH); c.restore(); outline(c,tp,4,(0,1))
    wg=curve([(690,352,1),(800,338),(1000,330,1),(1040,362,1),(860,376),(730,376)]); fill(c,wg,HI); clip(c,wg); fill(c,curve([(680,362),(860,356),(1050,348),(1050,390),(680,390)]),SH); c.restore(); outline(c,wg,5,(0,1)); feather(c,(740,374),(1000,364),22,12,2.4,-1.2,5)
    tk=curve([(960,312,1),(1010,288),(1090,276),(1200,284),(1310,308),(1440,352,1),(1330,376),(1210,390),(1090,384),(1005,356)]); fill(c,tk,ME); clip(c,tk); fill(c,curve([(985,308),(1090,286),(1210,293),(1330,322),(1210,306),(1090,300)]),HI); fill(c,curve([(960,326),(1090,342),(1240,346),(1440,350),(1440,420),(960,420)]),SH); fill(c,curve([(1010,352),(1100,368),(1230,372),(1400,360),(1400,420),(1000,420)]),(*INK,1)); feather(c,(1030,360),(1380,364),30,17,2.8,-1.1,7); c.restore(); outline(c,tk,6,(0,1),1.1); brush(c,curve([(1090,277),(1100,330),(1090,384)],False),2,2.2,1.6); brush(c,curve([(1240,291),(1250,335),(1240,388)],False),2,2.2,1.6)
    # star and bars
    c.save(); c.translate(905,316); c.rotate(.02); c.scale(1,.9); NB=(.07,.14,.40,1); 
    for q,col in(([(-62,-15),(62,-15),(62,15),(-62,15)],NB),([(-57,-10),(57,-10),(57,10),(-57,10)],(.97,.97,.95,1)),([(-57,-3.2),(57,-3.2),(57,3.2),(-57,3.2)],(.80,.12,.10,1))): fill(c,q,col)
    c.new_path(); c.arc(0,0,30,0,7); c.set_source_rgba(*NB); c.fill(); fill(c,[((26 if i%2==0 else 10)*math.sin(i*math.pi/5),-(26 if i%2==0 else 10)*math.cos(i*math.pi/5)) for i in range(10)],(.97,.97,.95,1)); c.restore()
    return p
def ball(c,x,y,r,cols):
    for k,col in cols: c.new_path(); c.arc(x,y,r*k,0,7); c.set_source_rgba(*col); c.fill()
BL=((2.2,(.12,.42,.92,.20)),(1.75,(.14,.48,.95,.34)),(1.32,(.20,.60,.97,1)),(.95,(.66,.90,1,1)),(.62,(1,1,1,1)))
def jetlay():
    "the plane alone, swung toward us so the nose looms, with paper grit; returns color and mask"
    q=jet().arr(); a=np.float32([[330,500],[3700,500],[3700,1500],[330,1500]]); b=np.float32([[120,560],[3560,330],[3560,1010],[120,1960]]); M=cv2.getPerspectiveTransform(a,b); q=cv2.warpPerspective(q,M,(W,H),flags=2); m=q[...,3]; g=grit(q[...,:3],1.1); return g,m,M
def jetbg():
    p=Pad(); c=p.c; c.set_source_rgb(.03,.035,.075); c.paint(); fill(c,curve([(-100,1640),(900,1600),(2000,1660),(3000,1590),(3940,1650),(3940,2300),(-100,2300)]),(.05,.08,.21,1)); o=p.arr()[...,:3]; return grit(o)
def jetp():
    o=cloud(jetbg(),1.,False,(100,44,18),-300,-40,1.35); o=cloud(o,1.,True,(84,38,16),1700,-10,1.1); p=Pad(); ball(p.c,2360,300,150,BL); ball(p.c,3330,1560,118,BL); o=p.on(o); g,m,_=jetlay(); o=cv2.add(g,cv2.multiply(o,cv2.merge([255-m]*3),scale=1/255)); return o
if __name__=='__main__':
    for n in sys.argv[1:]: cv2.imwrite(A+'new_'+n+'.png',globals()[n]()); cv2.imwrite('/tmp/'+n+'.jpg',cv2.resize(cv2.imread(A+'new_'+n+'.png'),(1600,900),interpolation=3))

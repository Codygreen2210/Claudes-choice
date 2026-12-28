# a kit of inked 1950s instruments: speakers, dials, meters, jewels, knobs, switches, plates. Each is drawn on a skewed plane so it sits on its panel
from draw2d import *; import random
hx=lambda s,a=1.:(int(s[0:2],16)/255,int(s[2:4],16)/255,int(s[4:6],16)/255,a)
K=(*INK,1)
class G:
    def __init__(s,w,h): s.p=Pad(w,h); s.c=s.p.c; s.lamps=[]; s.needles=[]; s.r=random.Random(7)
    def at(s,x,y,ax=(1,0),ay=(0,1)): s.c.save(); s.c.transform(C.Matrix(ax[0],ax[1],ay[0],ay[1],x,y)); s.M=(x,y,ax,ay)
    def end(s): s.c.restore()
    def disc(s,x,y,r,col): s.c.new_path(); s.c.arc(x,y,r,0,7); s.c.set_source_rgba(*col); s.c.fill()
    def arc(s,x,y,r,a,b,w,col): s.c.new_path(); s.c.arc(x,y,r,a,b); s.c.set_line_width(w); s.c.set_source_rgba(*col); s.c.stroke()
    def box(s,x,y,w,h,col,ink=3,rad=3):
        c=s.c; c.new_path(); c.arc(x+w-rad,y+rad,rad,-1.57,0); c.arc(x+w-rad,y+h-rad,rad,0,1.57); c.arc(x+rad,y+h-rad,rad,1.57,3.14); c.arc(x+rad,y+rad,rad,3.14,4.71); c.close_path(); c.set_source_rgba(*col); c.fill_preserve() if ink else c.fill()
        if ink: c.set_line_width(ink); c.set_source_rgba(*K); c.stroke()
    def screw(s,x,y,r=4): s.disc(x,y,r*1.35,K); s.disc(x,y,r,hx('c9d2e6')); s.c.set_line_width(max(1,r*.4)); s.c.set_source_rgba(*K); s.c.move_to(x-r*.7,y-r*.5); s.c.line_to(x+r*.7,y+r*.5); s.c.stroke()
    def speaker(s,r,rim='b9c4da',mesh='d08a34',dark='2a1408'):
        s.disc(r*.10,r*.14,r*1.17,(*INK,.55)); s.disc(0,0,r*1.15,K); s.disc(0,0,r*1.08,hx(rim)); s.arc(0,0,r*1.0,.3,2.6,r*.16,hx('5b6788')); s.arc(0,0,r*1.02,3.5,5.2,r*.09,hx('ffffff')); s.disc(0,0,r*.93,K); s.disc(0,0,r*.87,hx(dark)); c=s.c; c.save(); c.arc(0,0,r*.86,0,7); c.clip(); c.set_line_width(r*.055); c.set_source_rgba(*hx(mesh)); g=r*.19
        for i in range(-12,13): c.move_to(i*g-r,-r); c.line_to(i*g+r,r); c.move_to(i*g+r,-r); c.line_to(i*g-r,r)
        c.stroke(); s.c.new_path(); fill(c,curve([(-r,-r*.95),(r*.2,-r*1.1),(-r*.35,-r*.25),(-r*1.1,r*.35)]),hx('ffd98a',.33)); fill(c,curve([(r,-r*.2),(r*1.1,r),(-r*.6,r*1.1),(r*.35,r*.55)]),(*INK,.55)); c.restore()
        for a in(.78,2.36,3.93,5.5): s.screw(r*1.38*math.cos(a),r*1.30*math.sin(a),r*.065)
    def plate(s,x,y,w,h,col='ffe9b0',bars=1):
        s.box(x-w/2,y-h/2,w,h,hx(col),max(2,h*.14),h*.15); c=s.c; c.set_source_rgba(*K); c.set_line_width(h*.17); x0=x-w*.36
        while x0<x+w*.34: l=w*s.r.uniform(.07,.17); c.move_to(x0,y); c.line_to(min(x0+l,x+w*.38),y); x0+=l+w*.07
        c.stroke()
    def jewel(s,x,y,r,col='ff3a2a',ph=None,rate=0):
        s.disc(x,y,r*1.42,K); s.disc(x,y,r*1.22,hx('aab4cc')); s.arc(x,y,r*1.12,.2,2.6,r*.2,hx('56607e')); s.disc(x,y,r*.98,K); s.disc(x,y,r*.88,hx(col)); q=[int(col[i:i+2],16) for i in(0,2,4)]; s.disc(x-r*.12,y-r*.14,r*.52,tuple(min(1,(v+110)/255) for v in q)+(1,)); s.disc(x-r*.30,y-r*.34,r*.17,(1,1,1,1))
        (X,Y,a,b)=s.M; s.lamps.append((X+x*a[0]+y*b[0],Y+x*a[1]+y*b[1],r*.92,q,s.r.random()*6.28 if ph is None else ph,rate or s.r.choice((0,0,2.2,3.4,5.1))))
    def knob(s,x,y,r,ang=None,col='23202e',cap='4a4560'):
        ang=s.r.uniform(-2.6,-.5) if ang is None else ang; s.disc(x+r*.2,y+r*.28,r*1.15,(*INK,.6)); s.disc(x,y,r*1.12,K); s.disc(x,y,r,hx(col)); [s.arc(x,y,r*.93,a,a+.16,r*.14,hx(cap)) for a in np.arange(0,6.28,.42)]; s.disc(x,y,r*.68,K); s.disc(x,y,r*.60,hx(cap)); s.arc(x,y,r*.47,3.4,5.1,r*.13,hx('d8dcf0')); s.c.set_line_width(r*.20); s.c.set_source_rgba(*hx('ffffff')); s.c.move_to(x,y); s.c.line_to(x+r*.92*math.cos(ang),y+r*.92*math.sin(ang)); s.c.stroke()
    def toggle(s,x,y,r,up=1): s.disc(x,y,r*1.15,K); s.disc(x,y,r*.95,hx('c3cde2')); s.disc(x,y,r*.55,K); q=[(x-r*.28,y),(x+r*.28,y),(x+r*.50,y-up*r*2.0),(x-r*.50,y-up*r*2.0)]; fill(s.c,q,K); fill(s.c,[(x-r*.16,y),(x+r*.16,y),(x+r*.33,y-up*r*1.85),(x-r*.33,y-up*r*1.85)],hx('e8eefc')); fill(s.c,[(x+r*.05,y),(x+r*.16,y),(x+r*.33,y-up*r*1.85),(x+r*.08,y-up*r*1.85)],hx('7884a4'))
    def dial(s,x,y,r,face='fff0b8',val=.4,red=1,tick=9,live=0):
        s.disc(x+r*.1,y+r*.14,r*1.18,(*INK,.55)); s.disc(x,y,r*1.17,K); s.disc(x,y,r*1.08,hx('8e9ab8')); s.arc(x,y,r*1.02,3.4,5.3,r*.1,hx('ffffff')); s.disc(x,y,r*.95,K); s.disc(x,y,r*.88,hx(face)); A=lambda v:math.radians(150+240*v); c=s.c
        if red: s.arc(x,y,r*.66,A(.74),A(1),r*.15,hx('e6321f')); s.arc(x,y,r*.66,A(.48),A(.73),r*.15,hx('ffb21e')); s.arc(x,y,r*.66,A(0),A(.47),r*.15,hx('34b25a'))
        c.set_source_rgba(*K); c.set_line_width(r*.075)
        for i in range(tick+1): a=A(i/tick); c.move_to(x+r*.62*math.cos(a),y+r*.62*math.sin(a)); c.line_to(x+r*.80*math.cos(a),y+r*.80*math.sin(a))
        c.stroke(); (X,Y,a_,b_)=s.M
        if live: s.needles.append((X+x*a_[0]+y*b_[0],Y+x*a_[1]+y*b_[1],r,val,a_,b_,s.r.random()*6))
        else: a=A(val); brush(c,[(x-r*.2*math.cos(a),y-r*.2*math.sin(a)),(x+r*.3*math.cos(a),y+r*.3*math.sin(a)),(x+r*.72*math.cos(a),y+r*.72*math.sin(a))],r*.15,r*.11,r*.02,INK)
        s.disc(x,y,r*.14,K); fill(c,curve([(x-r*.75,y-r*.1),(x-r*.4,y-r*.68),(x+r*.2,y-r*.78),(x-r*.3,y-r*.42)]),(1,1,1,.45))
    def meter(s,x,y,w,h,face='ffd45a',val=.5):
        s.box(x-w/2-h*.1,y-h/2-h*.1,w+h*.2,h*1.2,hx('20222e'),h*.06,h*.1); s.box(x-w/2,y-h/2,w,h,hx(face),h*.05,h*.05); c=s.c; c.set_source_rgba(*K); c.set_line_width(h*.045)
        for i in range(11): u=-.42+.84*i/10; c.move_to(x+u*w,y-h*.34); c.line_to(x+u*w,y-h*(.12 if i%5==0 else .22))
        c.stroke(); brush(c,[(x,y+h*.45),(x+(val-.5)*w*.4,y),(x+(val-.5)*w*.84,y-h*.36)],h*.09,h*.07,h*.03,hx('d2241a')); fill(c,[(x-w*.48,y-h*.46),(x-w*.12,y-h*.46),(x-w*.34,y+h*.46),(x-w*.48,y+h*.46)],(1,1,1,.38))
    def seam(s,P,w=3): c=s.c; c.set_line_width(w); c.set_source_rgba(*K); c.move_to(*P[0]); [c.line_to(*q) for q in P[1:]]; c.stroke(); c.set_line_width(w*.6); c.set_source_rgba(1,1,1,.28); c.move_to(P[0][0]+w,P[0][1]+w); [c.line_to(q[0]+w,q[1]+w) for q in P[1:]]; c.stroke()
    def arr(s): return s.p.arr()
def tower_gear(w=3880,h=2576):
    g=G(w,h); c=g.c; LX,LY=(1,-.150),(.10,1); RX,RY=(1,.055),(-.06,1); JW=['ff3a2a','ffb21e','3fe07a','ff3a2a','4ac8ff','ffb21e']; PL=['ffe9b0','ff8a5a','ffe9b0','8fd8e8','ffd24a','ffe9b0']
    # module tints so the console is not one color
    for i,(q,col) in enumerate(((((760,1900),(1090,1852),(1168,2316),(868,2362)),'1f7f88'),(((1090,1852),(1340,1816),(1400,2280),(1168,2316)),'2b5f9c'),(((1340,1816),(1640,1772),(1640,2212),(1400,2280)),'1f7f88'),(((1640,1772),(1890,1788),(1850,2236),(1640,2212)),'3a4f9a'),(((1890,1788),(2110,1804),(2070,2262),(1850,2236)),'1f7f88'),(((2110,1804),(2570,1834),(2570,2330),(2070,2262)),'2b5f9c'))):
        fill(c,q,hx(col)); fill(c,[q[0],q[1],(q[1][0]+6,q[1][1]+26),(q[0][0]+6,q[0][1]+26)],(1,1,1,.30)); fill(c,[(q[3][0]-22,q[3][1]-90),(q[2][0]-14,q[2][1]-90),q[2],q[3]],(*INK,.42)); g.seam([q[1],q[2]],7); [ (g.at(*z),g.screw(0,0,8),g.end()) for z in((q[0][0]+30,q[0][1]+34),(q[1][0]-22,q[1][1]+36),(q[2][0]-30,q[2][1]-30),(q[3][0]+26,q[3][1]-34))]
    g.seam([(760,1900),(1640,1772),(2570,1834)],8); g.seam([(868,2362),(1640,2212),(2570,2332)],9)
    for j in range(5): g.at(2392,1900+j*30,(1,.055),(-.06,1)); g.jewel(0,0,10,JW[j]); g.plate(-36,0,34,13,PL[j]); g.end()
    # warm lower radios
    fill(c,[(868,2366),(1640,2216),(1640,2576),(884,2576)],hx('8a3b2a')); fill(c,[(1640,2216),(2570,2334),(2570,2576),(1640,2576)],hx('6a2c34')); g.seam([(1385,2268),(1400,2576)],7)
    S=[(980,1948,71,0),(1200,1915,71,0),(1413,1888,69,0),(1033,2163,73,0),(1266,2130,71,0),(1484,2097,70,0),(1828,1868,68,1),(2032,1884,68,1),(2245,1902,68,1),(1763,2077,69,1),(1975,2098,69,1),(2197,2115,69,1)]
    P_=[(998,2040),(1224,2002),(1438,1965),(1055,2258),(1293,2215),(1508,2174),(1760,1950),(1965,1968),(2180,1988),(1690,2160),(1902,2184),(2128,2206)]
    for i,(x,y,r,k) in enumerate(S): g.at(x,y,*((LX,LY) if not k else (RX,RY))); g.speaker(r,mesh='e09a3a' if i%3 else 'd8d0b0',dark='2a1408' if i%3 else '1a1a24'); g.end()
    for i,(x,y) in enumerate(P_):
        k=i>5; g.at(x,y,*((LX,LY) if not k else (RX,RY))); g.plate(0,0,50,22,PL[i%6]); g.jewel(56 if not k else 54,0,11,JW[i%6]); g.knob(98,0,17) if k else (g.toggle(-52,6,8,1 if i%2 else -1),g.toggle(-78,6,8,1)); k and g.toggle(-44,4,8,1 if i%2 else -1); g.end()
    g.at(1110,2452,(1,-.17),(.02,1)); g.meter(0,0,120,84,'ffd45a',.35); g.jewel(-6,70,13,'ff3a2a'); g.end(); g.at(1296,2443,(1,-.12),(.02,1)); g.dial(0,0,82,'ffc93e',.62,0,24); g.knob(0,0,34,-1.1); g.end(); g.at(1455,2384,(1,-.15),(.02,1)); g.box(-46,-36,92,72,hx('ffe9b0'),5); [g.plate(0,-20+q*20,76,12,'fff6d8') for q in range(3)]; g.end()
    for x,y,r in((1552,2420,30),(1552,2330,20),(958,2420,24),(1760,2400,38),(1880,2430,26)): g.at(x,y,(1,-.1),(0,1)); g.knob(0,0,r); g.end()
    for x,y,q in((1000,2388,'3fe07a'),(1210,2350,'ffb21e'),(1500,2300,'3fe07a'),(1580,2282,'ff3a2a'),(1700,2290,'ffb21e'),(1760,2300,'3fe07a'),(1820,2310,'ff3a2a'),(1930,2330,'4ac8ff')): g.at(x,y); g.jewel(0,0,13,q); g.end()
    g.at(1700,2340,(1,.1),(0,1)); g.meter(275,40,120,60,'bff0c8',.6); g.end()
    # printer on the left: paper with typed lines, trim, name plate, keys
    fill(c,[(0,1800),(478,1728),(488,1786),(0,1862)],hx('fff2cc'))
    for j in range(3): y0=1818+j*15; c.set_line_width(5); c.set_source_rgba(*K); u=8+j*14
    for j in range(3):
        u=14+j*9
        while u<440: l=g.r.uniform(10,34); y=1818+j*16-.152*u; c.move_to(u,y); c.line_to(u+l,y-.152*l); u+=l+g.r.uniform(7,14)
    c.stroke(); brush(c,[(0,1888),(350,1838),(700,1788)],12,13,12,hx('ffcf5a')); brush(c,[(0,1899),(350,1849),(702,1799)],5,5,5); g.at(560,1908,(1,-.12),(0,1)); g.plate(0,0,150,44,'e6321f'); g.end()
    for j in range(4):
        for i in range(11): g.at(30+i*43+j*12,2262+j*38-i*6,(1,-.13),(0,.72)); g.disc(2,5,19,K); g.disc(0,0,15,hx('fff0c8' if (i+j)%5 else 'ff8a5a')); g.disc(-3,-4,6,(1,1,1,.8)); g.end()
    for i,q in enumerate(('3fe07a','ffb21e','ff3a2a')): g.at(596+i*50,2010-i*2); g.jewel(0,0,14,q); g.end()
    for i in range(6): brush(c,[(560+i*4,2080+i*24),(640+i*4,2070+i*24),(735+i*6,2058+i*24)],10,11,8)
    # runway light board on the right
    for Pn,col in(([(3498,2202),(3610,2208),(3700,2222),(3880,2250)],'ffd24a'),([(3560,2140),(3660,2175),(3800,2212),(3880,2235)],'3fe07a'),([(3495,2222),(3600,2255),(3720,2283),(3880,2322)],'4ac8ff'),([(3565,2148),(3640,2215),(3715,2272)],'ff6a4a')): c.set_line_width(15); c.set_source_rgba(*K); c.move_to(*Pn[0]); [c.line_to(*q) for q in Pn[1:]]; c.stroke(); c.set_line_width(9); c.set_source_rgba(*hx(col)); c.move_to(*Pn[0]); [c.line_to(*q) for q in Pn[1:]]; c.stroke()
    for x,y,q in((3615,2160,'3fe07a'),(3760,2203,'3fe07a'),(3650,2214,'ffb21e'),(3790,2238,'ffb21e'),(3560,2243,'4ac8ff'),(3660,2270,'4ac8ff'),(3800,2303,'ff3a2a')): g.at(x,y,(1,.2),(0,.8)); g.jewel(0,0,11,q); g.end()
    for x,y in((3562,2185),(3668,2202),(3612,2240),(3722,2262),(3722,2352),(3770,2338),(3796,2392),(3842,2340),(3530,2290),(3590,2320),(3650,2338)): g.at(x,y,(1,.2),(0,.9)); g.toggle(0,0,12,1); g.disc(0,-25,9.5,K); g.disc(0,-25,7,hx(g.r.choice(['ff3a2a','ffb21e','fff0c8']))); g.end()
    g.at(3798,2146,(1,.05),(0,.40)); g.disc(0,0,104,K); g.disc(0,0,96,hx('fff4d0')); 
    for i in range(8): a=i*math.pi/4; fill(c,[(math.cos(a-.2)*18,math.sin(a-.2)*18),(math.cos(a)*(82 if i%2==0 else 56),math.sin(a)*(82 if i%2==0 else 56)),(math.cos(a+.2)*18,math.sin(a+.2)*18)],hx('e6321f') if i%2==0 else hx('2b5f9c'))
    g.disc(0,0,14,K); g.end()
    # the little counter box by his chin
    g.at(3118,1637,(1,.06),(0,1)); g.box(-46,-13,92,26,hx('ffb21e'),4); c.set_line_width(5); c.set_source_rgba(*K); [ (c.move_to(-34+i*17,-7),c.line_to(-34+i*17,7)) for i in range(5)]; c.stroke(); g.jewel(-36,42,8,'ff3a2a'); g.jewel(26,46,8,'3fe07a'); g.end()
    return g
def scope_gear(w=1852,h=1396):
    g=G(w,h); c=g.c; BX,BY=(.985,.17),(-.36,.93); JW=['ff3a2a','ffb21e','3fe07a','4ac8ff']
    # bezel ring with bearing marks
    a=math.radians(-24); E=lambda k,t:(1188+k*(258*math.cos(t)*math.cos(a)-186*math.sin(t)*math.sin(a)),694+k*(258*math.cos(t)*math.sin(a)+186*math.sin(t)*math.cos(a)))
    ring_=lambda k0,k1,col:(c.new_path(),[c.line_to(*E(k1,t)) for t in np.linspace(0,6.283,90)],c.close_path(),c.new_sub_path(),[c.line_to(*E(k0,t)) for t in np.linspace(0,6.283,90)],c.close_path(),c.set_fill_rule(C.FILL_RULE_EVEN_ODD),c.set_source_rgba(*col),c.fill(),c.set_fill_rule(C.FILL_RULE_WINDING))
    ring_(1.0,1.19,K); ring_(1.03,1.16,hx('8fa2c8')); 
    for t0,t1,col in((3.2,4.9,'ffffff'),(.2,2.0,'3a4870')): c.new_path(); [c.line_to(*E(1.125 if col=='ffffff' else 1.07,t)) for t in np.linspace(t0,t1,40)]; c.set_line_width(6 if col=='ffffff' else 11); c.set_source_rgba(*hx(col)); c.stroke()
    for i in range(72): t=i*math.pi/36; p0,p1=E(1.035,t),E(1.10 if i%6 else 1.15,t); c.set_line_width(2.6 if i%6 else 5); c.set_source_rgba(*(K if i%6 else hx('d2241a'))); c.move_to(*p0); c.line_to(*p1); c.stroke()
    # control tray
    for i,(x,y,r) in enumerate(((748,965,27),(812,975,27),(872,987,26),(1178,1040,30))): g.at(x,y,BX,(-.12,.95)); g.knob(0,0,r,col=['5a1f22','23202e','1f3f6b','23202e'][i],cap=['e2523f','6a6488','4a90d0','6a6488'][i]); g.end()
    for i,(x,y) in enumerate(((668,1030),(700,1036),(738,1042),(778,1050),(820,1057),(860,1066),(900,1074),(938,1082),(976,1087),(1016,1092),(1052,1097))): g.at(x,y,BX,(-.1,.95)); g.jewel(0,0,10.5,JW[(i*3)%4]) if i%2==0 else g.toggle(0,2,7,1); g.end()
    for x,y,q in((716,1008,'ffe9b0'),(776,1019,'8fd8e8'),(838,1029,'ffe9b0'),(900,1032,'ff8a5a'),(985,1050,'ffe9b0')): g.at(x,y,BX,(-.1,.95)); g.plate(0,0,38,13,q); g.end()
    g.at(944,1010,BX,(-.1,.95)); g.jewel(0,0,17,'3fe07a',rate=2.4); g.end(); g.at(1068,1032,BX,(-.2,.95)); g.meter(0,0,66,40,'ffd45a',.4); g.end()
    g.at(1034,968,BX,(-.1,.95)); g.plate(0,0,58,20,'ffd24a'); g.end()
    # plates and lamps round the scope
    for x,y,q in((735,760,'ffe9b0'),(960,470,'8fd8e8'),(1520,500,'ffe9b0'),(1425,868,'ff8a5a')): g.at(x,y,BX,(-.3,.9)); g.plate(0,0,58,20,q); g.end()
    for x,y,q in((838,650,'ff3a2a'),(800,740,'ffb21e'),(1486,740,'3fe07a'),(1462,805,'ffb21e'),(1080,420,'3fe07a'),(1250,425,'ff3a2a')): g.at(x,y,BX,(-.3,.9)); g.jewel(0,0,12,q); g.end()
    # long slides either side: scale marks
    for x0,y0,x1,y1 in((720,740,860,460),(1455,900,1600,560)):
        for i in range(13): u=i/12; x,y=x0+(x1-x0)*u,y0+(y1-y0)*u; c.set_line_width(4); c.set_source_rgba(*hx('ffd24a' if i%4==0 else 'cfe0f4')); c.move_to(x,y); c.line_to(x+(34 if i%4==0 else 20),y+6); c.stroke()
    # jack field up top, with colored cords
    for i,(x,y) in enumerate(((1370,120),(1418,124),(1468,128),(1520,132),(1570,136),(1622,140),(1492,176),(1542,180),(1592,184))): g.at(x,y,(1,.06),(0,1)); g.disc(0,0,16,K); g.disc(0,0,13,hx('ffcf5a')); g.disc(0,0,7,K); g.end()
    for (x0,y0),(x1,y1),q in(((1418,124),(1300,215),'e6321f'),((1520,132),(1660,232),'ffd24a'),((1592,184),(1470,250),'3fe07a')): P=curve([(x0,y0),((x0+x1)/2+18,max(y0,y1)+34),(x1,y1)],False); brush(c,P,13,13,13); brush(c,P,8,8,8,hx(q)); g.at(x0,y0); g.disc(0,0,9,K); g.disc(0,0,6,hx(q)); g.end()
    for x,y,q in((1130,120,'8fd8e8'),(1220,150,'ffe9b0'),(1740,150,'ff8a5a')): g.at(x,y,(1,.05),(0,1)); g.plate(0,0,74,26,q); g.end()
    for i in range(4): g.at(1090+i*46,170+i*2.5); g.jewel(0,0,11,JW[i]); g.end()
    # right hand cabinet
    for x,y,q in((1800,1018,'ff3a2a'),(1632,1183,'ffb21e')): g.at(x,y); g.jewel(0,0,30 if x>1700 else 18,q,rate=2.6); g.end()
    g.at(1835,845); g.knob(0,0,40,col='23202e',cap='6a6488'); g.end(); g.at(1826,935); g.knob(0,0,38,col='5a1f22',cap='e2523f'); g.end()
    for i,(x,y,q) in enumerate(((1742,905,'3fe07a'),(1722,960,'ffb21e'),(1702,1015,'ff3a2a'),(1682,1070,'4ac8ff'))): g.at(x,y); g.jewel(0,0,15,q); g.plate(-46,0,36,14,'ffe9b0'); g.end()
    for x,y,q in((1735,1110,'ffe9b0'),(1735,1150,'ffd24a')): g.at(x,y,(1,.2),(0,1)); g.plate(0,0,110,22,q); g.end()
    g.at(1632,1330,(1,.17),(0,1)); g.meter(0,0,92,74,'ffd45a',.6); g.end(); g.at(1762,1350,(1,.17),(0,1)); g.meter(0,0,92,74,'bff0c8',.3); g.end()
    # side shelf by the phone
    for i,(x,y,q) in enumerate(((560,820,'3fe07a'),(585,770,'ffb21e'),(608,722,'ff3a2a'))): g.at(x,y); g.jewel(0,0,12,q); g.end()
    g.at(520,890,(.9,-.2),(0,1)); g.plate(0,0,60,20,'ffd24a'); g.end()
    for i in range(10): t=i*.55+.5; x,y=492+44*math.cos(t),682+32*math.sin(t); g.at(x,y,(1,0),(0,.8)); g.disc(0,0,9,hx('fff0c8')); g.disc(0,0,4,K); g.end()
    # flight strips, each with typed marks and a colored tab
    for i in range(5):
        y=300+i*42; q=['ffd24a','ff8a5a','8fd8e8','ffe9b0','9be0a0'][i]; fill(c,[(0,y),(176-i*2,y+9),(176-i*2,y+33),(0,y+26)],hx('f4e6c0')); fill(c,[(0,y),(34,y+2),(34,y+27),(0,y+26)],hx(q)); c.set_line_width(4); c.set_source_rgba(*K); u=44
        while u<164: l=g.r.uniform(8,22); c.move_to(u,y+14+u*.04); c.line_to(u+l,y+14+(u+l)*.04); u+=l+7
        c.stroke(); g.seam([(0,y),(176,y+9)],3); g.seam([(0,y+26),(176,y+33)],4)
    return g
def rack_gear(w=2048,h=1152):
    "a wall of 1950s radio racks for behind the radar crew"
    g=G(w,h); g.at(0,0); g.end(); c=g.c; cols=['2f3f8a','1f6f80','4a3a8c','2a5a94','5a3a7a','1f6f80','2f3f8a','4a3a8c','2a5a94']; JW=['ff3a2a','ffb21e','3fe07a','4ac8ff']; r=g.r
    for i in range(9):
        x=190+i*212; W_=206; top=78+.00006*(x+100-1024)**2; g.at(0,0); g.box(x,top,W_,640,hx(cols[i]),6,5); fill(c,[(x+5,top+5),(x+W_-5,top+5),(x+W_-5,top+14),(x+5,top+14)],(1,1,1,.35)); fill(c,[(x+W_-26,top+6),(x+W_-4,top+6),(x+W_-4,top+636),(x+W_-26,top+636)],(*INK,.35)); y=top+22
        for j in range(7):
            H_=[78,92,70,96,84,78,92][(i+j)%7]; g.box(x+10,y,W_-20,H_-8,(1,1,1,.10),3); [g.screw(a,b,3.4) for a in(x+18,x+W_-18) for b in(y+8,y+H_-16)]; k=(i*3+j*2)%6; cy=y+H_/2-4
            if k==0: [g.dial(x+50+q*53,cy,24,['fff0b8','bff0c8','ffd45a'][q],r.uniform(.2,.8),1,8,1) for q in range(3)]
            elif k==1: g.meter(x+72,cy,86,44,r.choice(['ffd45a','bff0c8']),r.uniform(.2,.8)); g.knob(x+148,cy,22)
            elif k==2: [g.jewel(x+36+q*27,cy-12,8.5,JW[(q+i)%4]) for q in range(6)]; [g.toggle(x+36+q*27,cy+20,6,1 if (q+j)%2 else -1) for q in range(6)]
            elif k==3: g.speaker_at=0; g.at(x+66,cy); g.speaker(30); g.end(); g.knob(x+134,cy-14,14); g.knob(x+168,cy-14,14); g.jewel(x+134,cy+20,8,JW[(i+1)%4]); g.plate(x+166,cy+20,34,12)
            elif k==4: [g.knob(x+42+q*41,cy+4,16,col=['23202e','5a1f22'][q%2],cap=['6a6488','e2523f'][q%2]) for q in range(4)]; g.plate(x+W_/2,y+10,70,11,'ffd24a')
            else: g.dial(x+56,cy,28,'ffd45a',.6,1,10,1); [g.plate(x+140,cy-18+q*17,70,12,['ffe9b0','8fd8e8','ff8a5a'][q]) for q in range(3)]
            y+=H_
        g.end()
    # the gray rack at far left, brought to life
    for i,y in enumerate((195,249,304,358,406)): g.dial(138,y,20,['fff0b8','ffd45a','bff0c8','fff0b8','ffd45a'][i],r.uniform(.2,.8),1,8,1)
    for j,y in enumerate((142,192,247,301,355,405,455)):
        for i,x in enumerate((10,38,66)): (g.jewel(x,y,8,JW[(i+j)%4]) if (i+j)%2==0 else g.knob(x,y,10,col='23202e',cap='6a6488'))
    return g
def lampset(o,g,t,mask=None,k=1.):
    "blinking: a lamp that is off goes dull; one that is on throws a small flat glow"
    for x,y,r,q,ph,rate in g.lamps:
        X,Y,R=int(x*k*8),int(y*k*8),max(1,r*k)
        if mask is not None and (not(0<=int(y*k)<mask.shape[0] and 0<=int(x*k)<mask.shape[1]) or mask[int(y*k),int(x*k)]<200): continue
        if rate and math.sin(t*rate+ph)<-.15: cv2.circle(o,(X,Y),int(R*7.4),(int(q[2]*.26),int(q[1]*.26),int(q[0]*.26)),-1,16,3); cv2.circle(o,(int((x*k-R*.3)*8),int((y*k-R*.34)*8)),int(R*1.3),(150,150,160),-1,16,3)
def needleset(o,g,t,mask=None,k=1.):
    for x,y,r,v,ax,ay,ph in g.needles:
        if mask is not None and mask[int(np.clip(y*k,0,mask.shape[0]-1)),int(np.clip(x*k,0,mask.shape[1]-1))]<200: continue
        a=math.radians(150+240*(v+.07*math.sin(t*2.1+ph)+.03*math.sin(t*7.3+ph*2))); p=lambda s_:(int((x+r*s_*(math.cos(a)*ax[0]+math.sin(a)*ay[0]))*k*8),int((y+r*s_*(math.cos(a)*ax[1]+math.sin(a)*ay[1]))*k*8)); cv2.line(o,p(-.2),p(.72),(14,9,13),max(1,int(r*k*.12)),16,3); cv2.circle(o,(int(x*k*8),int(y*k*8)),int(r*k*.15*8),(14,9,13),-1,16,3)
if __name__=='__main__':
    for n,g in(('tower',tower_gear()),('scope',scope_gear()),('rack',rack_gear())): a=g.arr(); cv2.imwrite('/tmp/g_'+n+'.png',g.p.on(np.full((g.p.h,g.p.w,3),70,np.uint8)))
    a,b,c_=[cv2.imread(f'/tmp/g_{n}.png') for n in('tower','scope','rack')]; f=lambda i:cv2.resize(i,(1400,int(i.shape[0]*1400/i.shape[1])),interpolation=3); cv2.imwrite('/tmp/z.jpg',np.vstack([f(a[1700:2576,0:2450]),f(b),f(c_[:760])]))

# episode 3 cut lists: (story, source second, length).  tire / gas / train run past their voice on purpose: those extra seconds are the links
import json
TT=lambda p:2.4 if p=='title' else json.load(open(f'/root/vt/ep3/{p}/times.json'))['total']
TG,TR_=52.99,46.54                       # where the gas and train stories' extra shots start
CUT=dict(open=[('tire',.10,2.38),('gas',6.30,1.42),('gas',3.62,1.62),('train',1.05,1.28),('train',7.28,1.46),('tire',8.05,1.10),('gas',26.35,1.05),('train',18.58,1.20),('gas',35.40,.85),('tire',19.45,.85)],
 title=[('gas',26.65,2.4)], link1=[('tire',54.27,2.60),('gas',TG,2.3)], link2=[('gas',51.00,1.96),('train',TR_,4.0)],
 end=[('tire',6.0,1.02),('gas',48.0,1.10),('train',43.7,1.36),('train',18.62,1.0),('gas',22.2,1.0),('tire',22.75,2.32),('split',0.,5.5)], tease=[('gas',22.10,1.28),('gas',26.18,1.56),('train',18.46,2.36),('train',TR_+.32,3.4)])
SPLIT=dict(tire=(27.0,.50),gas=(2.95,.40),train=(41.25,.50))      # what each of the three panels shows: second, and where its middle sits in the wide picture
def cuts(p):
    if p in('tire','gas','train'): return [(p,0.,TT(p))]
    c=[list(x) for x in CUT[p]]; c[-1][2]+=TT(p)-sum(x[2] for x in c); assert c[-1][2]>.3,(p,c); return [tuple(x) for x in c]

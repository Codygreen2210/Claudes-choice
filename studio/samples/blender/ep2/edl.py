# episode 2 cut lists: (story, source second, length).  esc / heat / wire run past their voice on purpose: those extra seconds are the links
import json
TT=lambda p:2.4 if p=='title' else json.load(open(f'/root/vt/ep2/{p}/times.json'))['total']
CUT=dict(open=[('esc',.95,2.42),('heat',2.42,1.42),('heat',5.72,.97),('wire',.32,2.58),('esc',28.6,1.05),('heat',27.75,.98),('wire',29.0,1.30),('esc',31.35,.95),('heat',52.1,.75),('wire',45.6,.8)],
 title=[('wire',25.3,2.4)], link1=[('esc',54.28,2.62),('heat',59.41,4.4)], link2=[('heat',57.66,1.56),('wire',51.84,4.12)],
 end=[('esc',47.0,1.38),('heat',38.35,1.33),('wire',36.95,2.12),('esc',21.6,2.47),('heat',31.6,1.95),('split',0.,4.25)], tease=[('heat',2.32,1.50),('heat',5.72,.94),('wire',.30,2.54)])
SPLIT=dict(esc=(26.35,.48),heat=(24.95,.47),wire=(45.2,.52))      # what each of the three panels shows: second, and where its middle sits in the wide picture
def cuts(p):
    if p in('esc','heat','wire'): return [(p,0.,TT(p))]
    c=[list(x) for x in CUT[p]]; c[-1][2]+=TT(p)-sum(x[2] for x in c); assert c[-1][2]>.3,(p,c); return [tuple(x) for x in c]

# the show's cut lists: (story, source second, length).  Stories: ski, coaster, para (para uses its on-screen time)
import json
TT=lambda p:json.load(open(('/root/vt/para/' if p=='para' else f'/root/vt/fall/{p}/')+'times.json'))['total']
CUT=dict(
 open=[('para',.05,1.60),('ski',2.45,2.03),('coaster',2.11,2.40),('para',3.0,.95),('ski',31.72,.85),('ski',6.72,.67),('coaster',19.55,.72),('ski',18.95,1.0),('coaster',25.25,.95),('para',19.3,.86)],
 title=[('coaster',.0,2.40)],
 link1=[('ski',48.9,2.95),('coaster',52.95,3.98)],
 link2=[('coasterep',1826/30,2.32),('para',2.45,3.55)],
 end=[('split',.6,1.50),('coaster',52.6,4.42),('para',40.45,3.86),('para',44.4,1.50),('ski',6.72,1.80),('coaster',25.2,1.68),('split',2.2,4.02)],
 tease_ski=[('coaster',1.24,3.06),('para',.0,2.09)], tease_coaster=[('ski',1.95,2.46),('para',.0,2.17)], tease_para=[('ski',1.95,2.40),('coaster',2.11,2.54)])
SPLIT={.6:dict(ski=2.2,coaster=3.6,para=.6),2.2:dict(ski=28.7,coaster=41.15,para=2.9)}     # what each of the three panels shows
def cuts(p):
    if p=='coaster': return [(p,0.,56.6),('coasterep',56.6,TT(p)-56.6)]     # one unbroken shot from the wide view to the bucket, held into link2
    if p in('ski','coaster','para'): return [(p,0.,TT(p))]
    tot=2.4 if p=='title' else TT(p); c=[list(x) for x in CUT[p]]; c[-1][2]+=tot-sum(x[2] for x in c); assert c[-1][2]>.3,(p,c); return [tuple(x) for x in c]

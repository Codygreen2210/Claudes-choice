# episode 4 cut lists: (story, source second, length), hung on each story's own event times.  The seconds past a story's voice are the links
import json
def _e(p): J=json.load(open(f'/root/vt/ep4/{p}/dat/anim.json')); return J['E'],J['secs']
TT=lambda p:2.4 if p=='title' else json.load(open(f'/root/vt/ep4/{p}/times.json'))['total']
I,SI=_e('ice'); H,SH=_e('hitch'); B,SB=_e('battery')
CUT=dict(open=[('ice',I['P']-.15,1.35),('ice',I['IN']+.30,1.12),('hitch',H['BG']-.45,1.55),('hitch',SH[2]-1.62,1.58),('battery',B['C2']+.15,1.05),('battery',B['B']-.75,1.95),('ice',I['HIT']-.75,1.20),('hitch',H['WN']-.80,1.35),('battery',B['B2']-.35,1.25),('ice',I['LAND']-.45,1.25),('hitch',H['H2']+1.15,1.)],
 title=[('battery',B['B']+.35,2.4)], link1=[('ice',TT('ice'),1.85),('hitch',SH[2]+.32,3.)], link2=[('hitch',TT('hitch'),2.3),('battery',B['MA']+.05,3.)],
 end=[('ice',SI[7]+.75,1.75),('hitch',SH[5]+.25,1.25),('battery',B['ON4']-.95,2.40),('hitch',H['PU']+.35,2.30),('battery',SB[7]+1.0,2.45),('split',0.,5.)],
 tease=[('hitch',H['BG']-.45,3.05),('battery',B['B']-.95,2.35),('battery',B['B2']-2.2,3.30),('hitch',SH[2]-2.05,1.)])
SPLIT=dict(ice=(SI[8]+.1,.52),hitch=(H['YK']+.05,.50),battery=(SB[5]+.35,.50))      # what each of the three panels shows: second, and where its middle sits in the wide picture
def cuts(p):
    if p in('ice','hitch','battery'): return [(p,0.,TT(p))]
    c=[list(x) for x in CUT[p]]; c[-1][2]+=TT(p)-sum(x[2] for x in c); assert c[-1][2]>.3,(p,c); return [tuple(x) for x in c]
if __name__=='__main__':
    for p in CUT:
        t=0
        for s,a,d in cuts(p): print(p,round(t,2),s,round(a,2),round(d,2)); t+=d

"""Writes finish.json (labels, readouts) and cap_lines.json for the speed POV Short from times.json, events.json and levels.json.
    python3 make_finish.py"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
TM = json.load(open(os.path.join(HERE, 'times.json'))); B, DUR = TM['starts'], TM['durs']
EV = json.load(open(os.path.join(HERE, 'events.json'))); LV = json.load(open(os.path.join(HERE, 'levels.json')))
def fr(line, t): return round(min(1.0, max(0.0, (t - B[line]) / DUR[line])), 4)
labels = []
def lab(line, t0, t1, txt, red=False): labels.append([line, fr(line, t0), fr(line, t1), txt] + (['red'] if red else []))
names = ['CAR', 'FASTBALL', 'BULLET TRAIN', 'AIRLINER', 'FIGHTER JET', 'RIFLE BULLET', 'METEOR']
facts = [[(EV['HALF'] - 0.1, 'HALF THE GAP...'), (EV['TWICE'] - 0.05, 'TWICE AS BIG')],
         [(EV['QUART'] - 0.1, '1/4 SECOND TO DECIDE')],
         [(EV['BIG'] - 0.1, 'BIG LOOKS SLOWER', True)],
         [(EV['FIELD'] - 0.1, 'FOOTBALL FIELD: 0.4 SEC')],
         [(EV['SOUND'] - 0.1, 'FASTER THAN SOUND', True)],
         [(EV['FILLS'] - 0.1, 'YOUR BRAIN GUESSES', True)],
         [(LV[6]['slow1'] + 0.05, 'COAST TO COAST: 4 MIN'), (EV['MILES'] - 0.15, '50 MILES UP')]]
for k, L in enumerate(LV):
    il, bl = 2 * k, 2 * k + 1
    if k > 0:
        lab(il, B[il], L['stop'], ('FINAL LEVEL: ' if k == 6 else f'LEVEL {k + 1}: ') + names[k], k == 6)
        lab(il, L['stop'], B[il] + DUR[il], '1 INCH AWAY', True)
    lab(bl, B[bl], L['rew1'], 'REWIND')
    fs = facts[k]; first = fs[0][0]
    lab(bl, L['rew1'], first, f"SLOW MOTION {L['K']:,}X")
    for j, (t0, txt, *red) in enumerate(fs):
        t1 = fs[j + 1][0] if j + 1 < len(fs) else B[bl] + DUR[bl]
        lab(bl, t0, t1, txt, bool(red))
lab(14, B[14], B[14] + DUR[14], 'FOLLOW FOR MORE', True)
# readouts: the real speed in MPH while each thing comes (real run and slow run), and how far off it is
reads = []
for k, L in enumerate(LV):
    reads.append({'keys': [[0, L['mph']]], 'fmt': '{:,.0f} MPH', 'show': [[max(L['go'] - 0.2, B[2 * k] + 0.1), L['stop']], [L['rew1'], L['slow1']]],
                  'y': 300, 'size': 104})
FT = 1 / 0.3048; keys = []
for L in LV:
    keys += [[L['go'] - 0.01, L['Dreal'] * FT], [L['stop'], 0.083], [L['rew0'], 0.083], [L['rew1'], L['Dslow'] * FT], [L['slow1'], 0.083]]
reads.append({'keys': keys, 'fmt': '{:,.0f} FT AWAY', 'show': [[max(L['go'], B[2 * k] + 0.1), L['stop'] - 0.03] for k, L in enumerate(LV)] +
              [[L['rew1'], L['slow1'] - 0.03] for L in LV], 'y': 420, 'size': 74})
cfg = {'hook': 'LEVEL 1: CAR', 'hookEnd': False, 'labels': labels, 'readouts': reads, 'cap': {'size': 74, 'y': 1390, 'stroke': 9, 'case': 'asis'}}
json.dump(cfg, open(os.path.join(HERE, 'finish.json'), 'w'), indent=1)
LN = json.load(open(os.path.join(HERE, 'lines.json')))
rep = [('seventy', '70'), ('A hundred mile an hour', 'A 100 mph'), ('two hundred', '200'), ('five hundred and fifty', '550'),
       ('over eighteen hundred', 'over 1,800'), ('twenty seven hundred', '2,700'), ('forty thousand', '40,000'), ('fifty', '50'),
       ('four minutes', '4 minutes'), ('a quarter of a second', '1/4 of a second'), ('Level two', 'Level 2'), ('Level three', 'Level 3'),
       ('Level four', 'Level 4'), ('Level five', 'Level 5'), ('Level six', 'Level 6')]
caps = []
for s in LN:
    for a, b in rep: s = s.replace(a, b)
    caps.append({'text': s})
json.dump(caps, open(os.path.join(HERE, 'cap_lines.json'), 'w'), indent=1)
print(len(labels), 'labels', len(reads), 'readouts'); [print(c['text']) for c in caps]

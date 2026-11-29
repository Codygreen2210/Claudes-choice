"""Event times for the Brazen Bull Short, pinned to the words of the narration (word times estimated the way the captions are:
spread across each line's voice span by word length). Writes events.json, read by the scene (parts/40_actors.py) and the sound (body_sound.py).
    python3 events.py"""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
TM = json.load(open(os.path.join(HERE, 'times.json'))); LN = json.load(open(os.path.join(HERE, 'lines.json')))
B, VOICE, TOTAL = TM['starts'], TM['voice'], TM['total']


def at(i, word, n=1, frac=0.0):
    """start time of the n-th word in line i that starts with `word` (case-insensitive, letters only); frac moves into the word"""
    ws = LN[i].split(); wt = [len(w.strip('.,?!:;')) + 2.0 for w in ws]; tot = sum(wt); v0, v1 = VOICE[i]; c = 0.0; seen = 0
    for w, x in zip(ws, wt):
        if re.sub(r'[^a-z]', '', w.lower()).startswith(word.lower()):
            seen += 1
            if seen == n: return round(v0 + (v1 - v0) * (c + frac * x) / tot, 3)
        c += x
    raise KeyError((i, word, n))




# the level lines (each thing comes at real speed) and the brain lines (it rewinds and comes again in slow motion)
INTRO = [0, 2, 4, 6, 8, 10, 12]; BRAIN = [1, 3, 5, 7, 9, 11, 13]
E = {}
# real-speed arrival: right as the speed is said
E['STOP'] = [at(0, 'hour', 1, 1.0), at(2, 'fastball', 1, 1.0), at(4, 'hundred', 1, 1.0), at(6, 'fifty', 1, 1.0), at(8, 'hundred', 1, 1.0),
             at(10, 'hundred', 1, 1.0), at(12, 'hour', 1, 1.0)]
# real-speed start (when it leaves the horizon) - the car is already on its way at frame one
E['GO'] = [0.0] + [B[i] + 0.25 for i in INTRO[1:]]
# rewind, then the slow-motion run, which stops an inch away near the end of the brain line
E['REW0'] = [B[i] + 0.08 for i in BRAIN]; E['REW1'] = [x + 0.55 for x in E['REW0']]
E['SLOW1'] = [VOICE[i][1] - 0.3 for i in BRAIN]
E['SLOW1'][6] = at(13, 'minutes', 1, 1.0)          # the meteor stops on "minutes"; then we look up at a shooting star
E['HALF'] = at(1, 'half'); E['TWICE'] = at(1, 'twice')
E['QUART'] = at(3, 'quarter')
E['BIG'] = at(5, 'big'); E['CROSS'] = at(5, 'crossings')
E['FIELD'] = at(7, 'football')
E['SOUND'] = at(9, 'sound'); E['HEAR'] = at(9, 'hear')
E['BOOM'] = [E['STOP'][4] + 0.3, at(9, 'hear', 1, 0.6)]   # the fighter: silent, then the boom lands late - and again in slow motion
E['LATE'] = at(11, 'late'); E['FILLS'] = at(11, 'fills'); E['GUESS'] = at(11, 'guess')
E['LOOKUP'] = at(13, 'only'); E['STAR'] = at(13, 'night'); E['MILES'] = at(13, 'fifty')
E['REVEAL'] = B[14] - 0.15
for k, v in E.items(): E[k] = [round(x, 3) for x in v] if isinstance(v, list) else round(v, 3)
json.dump(E, open(os.path.join(HERE, 'events.json'), 'w'), indent=1)
if __name__ == '__main__':
    for k, v in E.items(): print(f'{k:8s} {v}')

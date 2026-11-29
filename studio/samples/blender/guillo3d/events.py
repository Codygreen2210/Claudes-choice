"""Event times for the guillotine Short, pinned to the words of the narration (word times estimated the way the captions are:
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


E = {}
# 0: the blade is already falling at frame one; it lands on 'down'; the name
E['CRASH'] = at(0, 'down'); E['NAME0'] = at(0, 'guillotine')
# 1: Dr. Guillotin on his pedestal; the card 'INVENTED IT?'; MYTH stamp on 'never'
E['DOC'] = at(1, 'doctor'); E['MYTH1'] = at(1, 'myth'); E['NEVER1'] = at(1, 'never')
# 2: against the death penalty (card); 1789 (sign); the scale levels out on 'same'; rich and poor
E['AGAINST'] = at(2, 'against'); E['Y1789'] = at(2, 'seventeen'); E['QUICK'] = at(2, 'quick'); E['SAME'] = at(2, 'same'); E['RICH'] = at(2, 'rich'); E['POOR'] = at(2, 'poor')
# 3: the surgeon's drawing draws itself; the harpsichord; the model goes up piece by piece
E['SURGEON'] = at(3, 'surgeon'); E['DREW'] = at(3, 'drew'); E['HARP'] = at(3, 'harpsichord'); E['BUILT'] = at(3, 'built')
# 4: the brass plate LOUISETTE
E['LOUISETTE'] = at(4, 'louisette')
# 5: the map: pins on Halifax (England) and Edinburgh (Scotland); the two old machines
E['ENG'] = at(5, 'england'); E['SCOT'] = at(5, 'scotland'); E['MACH'] = at(5, 'machines'); E['EARLIER'] = at(5, 'two')
# 6: the rumour sheet; MYTH on 'never'; the headstone rises on 'died'; 1814
E['MYTH2'] = at(6, 'myth'); E['NEVER2'] = at(6, 'never'); E['DIED'] = at(6, 'died'); E['Y1814'] = at(6, 'eighteen')
# 7: the family; the letter flies to the official; NO; the name sign flips to NEW NAME
E['FAMILY'] = at(7, 'family'); E['ASK7'] = at(7, 'asked'); E['NO7'] = at(7, 'no'); E['CHANGED'] = at(7, 'changed')
# 8-9: the timeline bar 1792 -> 1977; 1977; the film reel, the ticket and the popcorn on 'star'
E['TWIST'] = at(8, 'twist'); E['KEPT'] = at(8, 'kept'); E['YEARS'] = at(8, 'years'); E['Y1977'] = at(9, 'nineteen'); E['STAR'] = at(9, 'star')
# 10: ENDED stamp; 1981
E['ENDED'] = at(10, 'ended'); E['Y1981'] = at(10, 'nineteen')
E['FOLLOW'] = at(11, 'follow')
for k, v in E.items(): E[k] = round(v, 3)
json.dump(E, open(os.path.join(HERE, 'events.json'), 'w'), indent=1)
if __name__ == '__main__':
    for k, v in E.items(): print(f'{k:9s} {v}')

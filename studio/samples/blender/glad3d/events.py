"""Event times for the gladiator Short, pinned to the words of the narration (word times estimated the way the captions are:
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
E['SMASH'] = at(0, 'smash'); E['OPENING'] = at(0, 'opening'); E['COLOSSEUM'] = at(0, 'colosseum'); E['CROWD0'] = at(0, 'crowd'); E['JUMPS'] = at(0, 'jumps')
E['NAMES'] = at(1, 'names'); E['PRISCUS'] = at(1, 'priscus'); E['VERUS'] = at(1, 'verus'); E['RULE'] = at(1, 'rule'); E['LIFTS'] = at(1, 'lifts'); E['FINGER1'] = at(1, 'finger'); E['QUITS'] = at(1, 'quits')
E['NEITHER'] = at(2, 'neither'); E['LONG'] = at(2, 'long'); E['BEGGING'] = at(2, 'begging'); E['FREE2'] = at(2, 'free')
E['EMPEROR'] = at(3, 'emperor'); E['TITUS'] = at(3, 'titus'); E['CHOOSE'] = at(3, 'choose'); E['MOVIE'] = at(3, 'movie')
E['TURNS'] = at(4, 'turns'); E['DOWN4'] = at(4, 'down'); E['LOSER'] = at(4, 'loser'); E['DIES'] = at(4, 'dies')
E['NOTWHAT'] = at(5, 'not'); E['BOTH5'] = at(5, 'both'); E['LIFTED'] = at(5, 'lifted'); E['SAME'] = at(5, 'same')
E['TIE'] = at(6, 'tie'); E['WIN'] = at(6, 'win'); E['FREEDOM'] = at(6, 'freedom')
E['ONLY'] = at(7, 'only'); E['WRITTEN'] = at(7, 'written'); E['DETAIL'] = at(7, 'detail')
E['MYTH8'] = at(8, 'myth'); E['ROMAN'] = at(8, 'roman'); E['TURNED8'] = at(8, 'turned'); E['NOBODY'] = at(8, 'nobody'); E['WAY'] = at(8, 'way')
E['FAMOUS'] = at(9, 'famous'); E['PAINTING'] = at(9, 'painting'); E['Y1872'] = at(9, 'eighteen')
E['FOLLOW'] = at(10, 'follow')
for k, v in E.items(): E[k] = round(v, 3)
json.dump(E, open(os.path.join(HERE, 'events.json'), 'w'), indent=1)
if __name__ == '__main__':
    for k, v in E.items(): print(f'{k:9s} {v}')

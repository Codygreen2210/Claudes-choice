"""Event times for the Columbus globe Short, pinned to the words of the narration (word times estimated the way the captions are:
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
E['SPIN'] = at(0, 'spins'); E['Y1492'] = at(0, 'fourteen'); E['SAILED'] = at(0, 'sailed')
E['BOOK'] = at(1, 'school'); E['FLAT'] = at(1, 'flat'); E['PROVE'] = at(1, 'prove'); E['ROUND1'] = at(1, 'round'); E['NONE'] = at(1, 'none')
E['SMART'] = at(2, 'smart'); E['ROUND2'] = at(2, 'round'); E['BEFORE'] = at(2, 'before')
E['GREEK'] = at(3, 'greek'); E['MEASURED'] = at(3, 'measured'); E['WELL3'] = at(3, 'well'); E['SHADOW3'] = at(3, 'shadow')
E['NOON'] = at(4, 'noon'); E['STRAIGHT'] = at(4, 'straight'); E['ANOTHER'] = at(4, 'another'); E['STICK'] = at(4, 'stick'); E['SHADOW4'] = at(4, 'shadow')
E['ANGLE'] = at(5, 'angle'); E['BIG'] = at(5, 'big'); E['CLOSE'] = at(5, 'close')
E['SHAPE'] = at(6, 'shape'); E['SIZE'] = at(6, 'size')
E['SMALLER'] = at(7, 'smaller'); E['JAPAN'] = at(7, 'japan'); E['THREE'] = at(7, 'three'); E['TWELVE'] = at(7, 'twelve')
E['CRITICS'] = at(8, 'critics'); E['RIGHT'] = at(8, 'right'); E['FOOD'] = at(8, 'food'); E['WATER'] = at(8, 'water'); E['THERE8'] = at(8, 'there')
E['LOOK'] = at(9, 'look'); E['OCEAN'] = at(9, 'ocean'); E['SAVED'] = at(9, 'saved'); E['LAND'] = at(9, 'land')
E['TWIST'] = at(10, 'twist'); E['STORY'] = at(10, 'story'); E['BOOK10'] = at(10, 'book'); E['Y1828'] = at(10, 'eighteen')
E['IRVING'] = at(11, 'washington'); E['INVENTED'] = at(11, 'invented'); E['SAME'] = at(11, 'same'); E['HEADLESS'] = at(11, 'headless'); E['HORSEMAN'] = at(11, 'horseman')
E['FOLLOW'] = at(12, 'follow')
for k, v in E.items(): E[k] = round(v, 3)
json.dump(E, open(os.path.join(HERE, 'events.json'), 'w'), indent=1)
if __name__ == '__main__':
    for k, v in E.items(): print(f'{k:9s} {v}')

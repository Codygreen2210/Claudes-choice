"""Event times for the lemmings Short, pinned to the words of the narration (word times estimated the way the captions are:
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
E['FAMOUS'] = at(0, 'famous'); E['MYTH0'] = at(0, 'myth'); E['MILLIONS'] = at(0, 'millions')
E['SUPPOSEDLY'] = at(1, 'supposedly'); E['THROW'] = at(1, 'throw'); E['CLIFFS'] = at(1, 'cliffs'); E['MASSIVE'] = at(1, 'massive'); E['FOLLOWING'] = at(1, 'following'); E['DEATHS'] = at(1, 'deaths')
E['NOT2'] = at(2, 'not'); E['HAPPENS'] = at(2, 'happens')
E['POPS'] = at(3, 'populations'); E['EXPLODE'] = at(3, 'explode'); E['SPREAD'] = at(3, 'spread'); E['FOOD'] = at(3, 'food')
E['ACCIDENT'] = at(4, 'accidentally'); E['DROWN'] = at(4, 'drown'); E['CROSS'] = at(4, 'cross'); E['WATER4'] = at(4, 'water'); E['DELIB'] = at(4, 'deliberately'); E['KILL'] = at(4, 'kill')
E['WHERE'] = at(5, 'where'); E['MYTH5'] = at(5, 'myth'); E['COME'] = at(5, 'come')
E['Y1958'] = at(6, 'nineteen'); E['DISNEY'] = at(6, 'disney'); E['DOC'] = at(6, 'documentary'); E['WHITE'] = at(6, 'white')
E['CREW'] = at(7, 'crew'); E['ALBERTA'] = at(7, 'alberta'); E['NATURALLY'] = at(7, 'naturally'); E['WILD'] = at(7, 'wild')
E['BOUGHT'] = at(8, 'bought'); E['SPINNING'] = at(8, 'spinning'); E['PLATFORM'] = at(8, 'platform'); E['DROVE'] = at(8, 'drove'); E['RIVERBANK'] = at(8, 'riverbank'); E['FOOTAGE'] = at(8, 'footage')
E['EXPOSED'] = at(9, 'exposed'); E['CANADIAN'] = at(9, 'canadian'); E['REPORTER'] = at(9, 'reporter'); E['INVEST'] = at(9, 'investigated'); E['Y1982'] = at(9, 'nineteen')
E['NEXT'] = at(10, 'next'); E['CALLS'] = at(10, 'calls'); E['LEMMING10'] = at(10, 'lemming')
E['REMEMBER'] = at(11, 'remember'); E['EVEN'] = at(11, 'even'); E['FRAMED'] = at(11, 'framed')
for k, v in E.items(): E[k] = round(v, 3)
json.dump(E, open(os.path.join(HERE, 'events.json'), 'w'), indent=1)
if __name__ == '__main__':
    for k, v in E.items(): print(f'{k:9s} {v}')

"""Event times for the Washington teeth Short, pinned to the words of the narration (word times estimated the way the captions are:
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
# 0: the teeth snap shut in the case; the name
E['SNAP'] = at(0, 'snaps'); E['GLASS'] = at(0, 'glass'); E['NAME0'] = at(0, 'george')
# 1: the school book; the wooden teeth; MYTH on the second 'wood'
E['BOOK'] = at(1, 'school'); E['WOOD1'] = at(1, 'wood'); E['NOT1'] = at(1, 'not'); E['MYTH'] = at(1, 'wood', 2)
# 2-3: the jaw model loses its teeth year by year, down to one
E['FIRST'] = at(2, 'first'); E['PULL2'] = at(2, 'pulled'); E['AGE'] = at(2, 'twenty'); E['LOST'] = at(2, 'lost'); E['EVERY'] = at(2, 'every')
E['PRES'] = at(3, 'president'); E['ONE3'] = at(3, 'one'); E['LEFT'] = at(3, 'left')
# 4: the dentist's bench: hippo, ivory, a jar of human teeth
E['DENT4'] = at(4, 'dentist'); E['HIPPO'] = at(4, 'hippo'); E['IVORY'] = at(4, 'ivory'); E['HUMAN'] = at(4, 'human')
# 5: the big model: gold springs push it open; the gums glow raw
E['GOLD'] = at(5, 'gold'); E['OPEN'] = at(5, 'open'); E['WIRES'] = at(5, 'wires'); E['RAW'] = at(5, 'raw')
# 6: 1796; the last tooth pulled; into the gift box
E['Y1796'] = at(6, 'seventeen'); E['LAST6'] = at(6, 'last'); E['PULL6'] = at(6, 'pulled'); E['GAVE'] = at(6, 'gave'); E['GIFT'] = at(6, 'gift')
# 7-8: where did the wood come from - Madeira pours; the ivory stains; the cracks go dark like wood grain
E['WOOD7'] = at(7, 'wood'); E['WASH7'] = at(7, 'washington'); E['WINE'] = at(7, 'wine'); E['MADEIRA'] = at(7, 'madeira')
E['STAIN'] = at(8, 'stained'); E['CRACKS'] = at(8, 'cracks'); E['GRAIN'] = at(8, 'grain')
# 9: the twist: the bust's lips push out
E['TWIST'] = at(9, 'twist'); E['PUSH9'] = at(9, 'pushed'); E['LIPS'] = at(9, 'lips'); E['TODAY'] = at(9, 'today')
# 10: 1796 again; Stuart paints; the stiff mouth
E['YEAR10'] = at(10, 'year'); E['STUART'] = at(10, 'gilbert'); E['PAINT'] = at(10, 'painted'); E['STIFF'] = at(10, 'stiff'); E['MOUTH'] = at(10, 'mouth')
# 11: the dollar bill
E['PNT11'] = at(11, 'painting'); E['FACE'] = at(11, 'face'); E['DOLLAR'] = at(11, 'dollar')
# 12: the wallet opens; the bill slides out
E['CHECK'] = at(12, 'check'); E['WALLET'] = at(12, 'wallet'); E['CARRY'] = at(12, 'carrying'); E['TEETH12'] = at(12, 'teeth')
E['FOLLOW'] = at(13, 'follow')
for k, v in E.items(): E[k] = round(v, 3)
json.dump(E, open(os.path.join(HERE, 'events.json'), 'w'), indent=1)
if __name__ == '__main__':
    for k, v in E.items(): print(f'{k:9s} {v}')

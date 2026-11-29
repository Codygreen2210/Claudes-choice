"""Event times for the scold's bridle Short, pinned to the words of the narration (word times estimated the way the captions are:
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
# 0: the two halves swing shut round the head ('snaps'), the padlock pops on the chin hasp
E['SNAP'] = at(0, 'shut'); E['LOCK'] = at(0, 'head'); E['NAME0'] = at(0, 'scolds')
# 1: side view; the head goes see-through; the plate presses the tongue; the spike; 'not say a word'
E['GHOST'] = at(1, 'iron'); E['PRESS'] = at(1, 'pressed'); E['SPIKE'] = at(1, 'spike'); E['WORD'] = at(1, 'word'); E['UNGHOST'] = B[2] - 0.45
# 2: the three ladies; bubbles on gossip / argue / talk back; SCOLD stamp
E['SCOLDS'] = at(2, 'scolds'); E['G1'] = at(2, 'gossip'); E['G2'] = at(2, 'argue'); E['G3'] = at(2, 'talk')
# 3: the map pin on Edinburgh; 1567
E['PIN2'] = at(3, 'scotland'); E['YEAR2'] = at(3, 'fifteen')
# 4: the stall: her bubble; the scale tips; the bridle pops on; she goes to the cross; the chain; the hourglass turns
E['SAID'] = at(4, 'said'); E['CHEAT'] = at(4, 'cheating'); E['LOCKED'] = at(4, 'locked'); E['FIXED'] = at(4, 'fixed'); E['HOUR'] = at(4, 'hour')
# 5: led down the street; the crowd jeers; things thrown
E['LED'] = at(5, 'led'); E['JEER'] = at(5, 'jeered'); E['THREW'] = at(5, 'threw')
# 6: the husband's note goes to the official; YES; the bridle pops on the wife
E['ASK'] = at(6, 'ask'); E['PUT'] = at(6, 'put'); E['WIFE'] = at(6, 'wife')
# 7: the law book opens; NOT LEGAL; the town hall and church pop up; the bridle between them
E['BOOK'] = at(7, 'twist'); E['NEVER'] = at(7, 'never'); E['COUNCIL'] = at(7, 'town'); E['CHURCH'] = at(7, 'church'); E['USED'] = at(7, 'used')
# 8-9: the timeline: 1567 -> 1856; then the red bar to 1967; ENDED
E['TL0'] = at(8, 'still'); E['TL1'] = at(8, 'fifty'); E['TL2'] = at(9, 'until'); E['TL3'] = at(9, 'seven'); E['ENDED'] = at(9, 'seven') + 0.2
# 10: New Jersey: pin; 1970 CHARGED; the gavel; 1972 THROWN OUT
E['PIN8'] = at(10, 'jersey'); E['CHARGED'] = at(10, 'charged'); E['JUDGE'] = at(10, 'judge'); E['THREW8'] = at(10, 'threw'); E['LATER'] = at(10, 'later')
E['FOLLOW'] = at(11, 'follow')
for k, v in E.items(): E[k] = round(v, 3)
json.dump(E, open(os.path.join(HERE, 'events.json'), 'w'), indent=1)
if __name__ == '__main__':
    for k, v in E.items(): print(f'{k:8s} {v}')

"""Event times for the mortsafe Short, pinned to the words of the narration (word times estimated the way the captions are:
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
# 0: the cage is already dropping at frame one; it lands on 'down'; the name
E['DROP'] = at(0, 'down'); E['NAME0'] = at(0, 'mortsafe')
# 1: the phone post 'KEPT VAMPIRES IN'; the vampire in the little cage; MYTH on 'myth'; WRONG
E['ONLINE'] = at(1, 'online'); E['VAMP'] = at(1, 'vampires'); E['MYTH'] = at(1, 'myth'); E['WRONG'] = at(1, 'wrong')
# 2: keep the living out; EARLY 1800s; the doctors and students crowd in
E['LIVING'] = at(2, 'living'); E['Y1800'] = at(2, 'eighteen'); E['DOCS'] = at(2, 'doctors'); E['STUDY'] = at(2, 'study')
# 3: the law book; one lone coffin; HANGED CRIMINALS
E['LAW'] = at(3, 'law'); E['FEW'] = at(3, 'few'); E['HANGED'] = at(3, 'hanged')
# 4: night: the robbers dig; the cart rolls off
E['ROBBERS'] = at(4, 'robbers'); E['DUG4'] = at(4, 'dug'); E['NIGHT'] = at(4, 'night'); E['SOLD4'] = at(4, 'sold')
# 5: the family; the cage comes down and the padlock snaps shut
E['FAMS'] = at(5, 'families'); E['LOCKED'] = at(5, 'locked'); E['CAGE5'] = at(5, 'cage'); E['COFFIN'] = at(5, 'coffin')
# 6: the calendar runs to WEEK 6; the cage lifts out and moves to the next grave; FOR RENT
E['WEEKS'] = at(6, 'six'); E['NOUSE'] = at(6, 'no'); E['DUG6'] = at(6, 'dug'); E['RENTED'] = at(6, 'rented'); E['NEXT'] = at(6, 'next')
# 7: the twist: Burke and Hare; the clean shovel; red X on 'never'
E['TWIST'] = at(7, 'twist'); E['FAMOUS'] = at(7, 'famous'); E['NEVER'] = at(7, 'never'); E['SINGLE'] = at(7, 'single')
# 8: 1828; the tally runs to 16; coins on 'sold'
E['Y1828'] = at(8, 'eighteen'); E['BH'] = at(8, 'burke'); E['SIXTEEN'] = at(8, 'sixteen'); E['SOLD8'] = at(8, 'sold')
# 9: the newspaper BURKE HANGED; the coffin slides to the medical school
E['HANG9'] = at(9, 'hanged'); E['GIVEN'] = at(9, 'given'); E['SCHOOL'] = at(9, 'school')
# 10: the 1832 law PASSED; the cage model lifts away - NOT NEEDED
E['Y1832'] = at(10, 'eighteen'); E['LEGAL'] = at(10, 'legal'); E['NOTNEED'] = at(10, 'not')
# 11: the case lights up: Burke's skeleton
E['SKEL'] = at(11, 'skeleton'); E['DISPLAY'] = at(11, 'display'); E['EDIN'] = at(11, 'edinburgh')
E['FOLLOW'] = at(12, 'follow')
for k, v in E.items(): E[k] = round(v, 3)
json.dump(E, open(os.path.join(HERE, 'events.json'), 'w'), indent=1)
if __name__ == '__main__':
    for k, v in E.items(): print(f'{k:9s} {v}')

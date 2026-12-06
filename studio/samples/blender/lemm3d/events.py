"""Event times for the Salem Short, pinned to the words of the narration (word times estimated the way the captions are:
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
E['FLAMES'] = at(0, 'flames'); E['VILLAGE'] = at(0, 'village'); E['EVERYONE'] = at(0, 'everyone'); E['SALEM0'] = at(0, 'salem'); E['WITCHES0'] = at(0, 'witches')
E['GIRLS'] = at(1, 'girls'); E['SCREAMED'] = at(1, 'screamed'); E['TWISTED'] = at(1, 'twisted'); E['HURTING'] = at(1, 'hurting')
E['NAMING'] = at(2, 'naming'); E['SOON'] = at(2, 'soon'); E['HUNDRED'] = at(2, 'two'); E['ACCUSED'] = at(2, 'accused')
E['COURT'] = at(3, 'court'); E['GHOSTS'] = at(3, 'ghosts'); E['ATTACK'] = at(3, 'attacking'); E['JUDGES'] = at(3, 'judges'); E['BELIEVED'] = at(3, 'believed')
E['THIRTY'] = at(4, 'thirty'); E['GUILTY'] = at(4, 'guilty')
E['NOTONE'] = at(5, 'not'); E['BURNED'] = at(5, 'burned'); E['ENGLISH'] = at(5, 'english'); E['HANGED'] = at(5, 'hanged'); E['NINETEEN'] = at(5, 'nineteen'); E['GALLOWS'] = at(5, 'gallows')
E['FARMER'] = at(6, 'farmer'); E['WORSE'] = at(6, 'worse')
E['GILES'] = at(7, 'giles'); E['NOTSAY'] = at(7, 'not'); E['LAID'] = at(7, 'laid'); E['PILED'] = at(7, 'piled'); E['STONES'] = at(7, 'stones'); E['TOP'] = at(7, 'top')
E['TWODAYS'] = at(8, 'two'); E['AGAIN'] = at(8, 'again'); E['LEGEND'] = at(8, 'legend'); E['MORE'] = at(8, 'more')
E['THREE'] = at(9, 'three'); E['HANGED9'] = at(9, 'hanged'); E['WIFE'] = at(9, 'wife')
E['FOLLOW'] = at(10, 'follow')
for k, v in E.items(): E[k] = round(v, 3)
json.dump(E, open(os.path.join(HERE, 'events.json'), 'w'), indent=1)
if __name__ == '__main__':
    for k, v in E.items(): print(f'{k:9s} {v}')

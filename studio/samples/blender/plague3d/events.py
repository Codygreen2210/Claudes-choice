"""Event times for the plague doctor Short, pinned to the words of the narration (word times estimated the way the captions are:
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
# 0: the beak snaps open, flowers spill; the name
E['SNAP'] = at(0, 'snaps'); E['DRIED'] = at(0, 'dried'); E['SPILL'] = at(0, 'spill'); E['NAME0'] = at(0, 'plague')
# 1: movies and games; MYTH on 'no doctor'
E['MOVIES'] = at(1, 'movies'); E['GAMES'] = at(1, 'games'); E['BLACK1'] = at(1, 'black'); E['NODOC'] = at(1, 'no')
# 2: 1347 ... 1619: almost three hundred years
E['Y1300'] = at(2, 'thirteen'); E['BEAK2'] = at(2, 'beak'); E['NOTSHOW'] = at(2, 'show'); E['Y300'] = at(2, 'three')
# 3: 1619 Charles de Lorme; the king of France
E['Y1619'] = at(3, 'sixteen'); E['LORME'] = at(3, 'charles'); E['MADE3'] = at(3, 'made'); E['KING'] = at(3, 'king')
# 4: bad air; the beak stuffed with flowers and spices
E['BADAIR'] = at(4, 'bad'); E['BEAK4'] = at(4, 'beak'); E['FLOWERS'] = at(4, 'flowers'); E['SPICES'] = at(4, 'spices')
# 5: 55+ things; powdered snake
E['MIX'] = at(5, 'mix'); E['FIFTY'] = at(5, 'fifty'); E['SNAKE'] = at(5, 'snake')
# 6: waxed coat, gloves, boots; the stick
E['COAT'] = at(6, 'waxed'); E['GLOVES'] = at(6, 'gloves'); E['BOOTS'] = at(6, 'boots'); E['STICK'] = at(6, 'stick'); E['TOUCH'] = at(6, 'touch')
# 7: fleas and germs; not bad smells; the coat kept fleas off
E['FLEAS'] = at(7, 'fleas'); E['GERMS'] = at(7, 'germs'); E['SMELLS'] = at(7, 'smells'); E['WAXC'] = at(7, 'waxed'); E['OFF'] = at(7, 'off')
# 8: the twist: the famous picture was a joke
E['TWIST'] = at(8, 'twist'); E['FAMOUS'] = at(8, 'famous'); E['JOKE'] = at(8, 'joke')
# 9: 1656 Paul Furst; make fun; the poem; money from the dead
E['Y1656'] = at(9, 'sixteen'); E['FURST'] = at(9, 'paul'); E['FUN'] = at(9, 'fun'); E['POEM'] = at(9, 'poem'); E['SCARED'] = at(9, 'scared'); E['MONEY'] = at(9, 'money')
# 10: cartoons
E['PICS'] = at(10, 'pictures'); E['CARTOONS'] = at(10, 'cartoons')
# 11: only two real masks
E['ONLY'] = at(11, 'only'); E['TWO'] = at(11, 'two'); E['EXIST'] = at(11, 'exist')
E['FOLLOW'] = at(12, 'follow')
for k, v in E.items(): E[k] = round(v, 3)
json.dump(E, open(os.path.join(HERE, 'events.json'), 'w'), indent=1)
if __name__ == '__main__':
    for k, v in E.items(): print(f'{k:9s} {v}')

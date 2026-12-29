"""Finishing pass for the quicksand Short: raw RGBA frames on stdin -> grade -> captions, hook word, labels,
subscribe tap -> one encode.
    node web/render2.mjs quick.html FRAMES | python3 qs_finish.py out.mp4 times.json lines.json
Captions: up to 3 words at a time, timed inside each line's voice span by word length (same as the house Shorts)."""
import sys, json, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from finish import grade

W, H, FPS = 1080, 1920, 30
FONT = '/usr/share/fonts/opentype/inter/Inter-Black.otf'
dst, times_p, lines_p = sys.argv[1], sys.argv[2], sys.argv[3]
START = int(sys.argv[sys.argv.index('--start') + 1]) if '--start' in sys.argv else 0     # first frame number (chunked renders)
TM = json.load(open(times_p)); LN = json.load(open(lines_p))
B, DUR, VOICE, TOTAL = TM['starts'], TM['durs'], TM['voice'], TM['total']

# ---- caption chunks: (t0, t1, text)
CHUNKS = []
for _li, ((v0, v1), ln) in enumerate(zip(VOICE, LN)):
    words = ln['text'].split()
    wts = np.array([len(w.strip('.,?!:')) + 2.0 for w in words]); cum = np.concatenate([[0], np.cumsum(wts)]) / wts.sum()
    if TM.get('words'):                                       # real word times ([[start, end], ...] per line): captions land on the words themselves
        ww = TM['words'][_li]; assert len(ww) == len(words), (_li, len(ww), len(words))
        v0, v1 = ww[0][0], ww[-1][1]; cum = np.array([(q_[0] - v0) / (v1 - v0) for q_ in ww] + [1.0])
    i = 0
    JOIN = {'a', 'an', 'the', 'to', 'of', 'in', 'on', 'at', 'by', 'for', 'with', 'under', 'over', 'into', 'from', 'and', 'but', 'or', 'so',
            'your', 'my', 'his', 'her', 'their', 'our', 'its', 'than', 'that', 'is', 'are', 'was', 'can', 'will', 'just'}
    while i < len(words):
        n = 3 if len(' '.join(words[i:i + 3])) <= 18 else 2
        if len(words[i]) > 11: n = 1
        for q in range(i, min(len(words), i + n) - 1):           # a comma or period ends the group (read like speech)
            if words[q][-1] in ',.?!:;': n = q - i + 1; break
        j = min(len(words), i + n)
        # never end a group on a joining word ("the ground under | you spins east"): pull the next word in, or leave the joiner for the next group
        jn = lambda k: words[k - 1].lower().strip(',.?!') in JOIN and words[k - 1][-1] not in ',.?!'
        while j < len(words) and jn(j) and len(' '.join(words[i:j + 1])) <= 24: j += 1
        if j < len(words) and jn(j) and j - i > 1: j -= 1
        if j < len(words) and len(words[j].strip(',.?!')) <= 6 and (words[j][-1] in ',.?!' or j + 1 == len(words)) and len(' '.join(words[i:j + 1])) <= 24: j += 1   # no one-word leftovers
        if j == len(words) - 1 and j - i > 1:                    # one word would be left alone at the end: hand it a partner from this group
            j -= 1
            while j - i > 1 and jn(j): j -= 1
        CHUNKS.append((v0 + (v1 - v0) * cum[i] - 0.04, v0 + (v1 - v0) * cum[j], ' '.join(words[i:j])))
        i = j
for k in range(len(CHUNKS) - 1):                       # each chunk stays up until the next one (no blank flicker)
    a = CHUNKS[k]; CHUNKS[k] = (a[0], max(a[1], CHUNKS[k + 1][0]) if CHUNKS[k + 1][0] - a[1] < 0.35 else a[1], a[2])


def font(sz): return ImageFont.truetype(FONT, sz)


def text_layer(items):
    """items: [(text, y, size, fill, stroke)] -> list of (y0, y1, premultiplied rgb, inverse alpha) bands."""
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for txt, y, size, fill, stroke in items:
        if isinstance(txt, str) and txt.startswith('[CLOCK]'):                # the countdown: a dark rounded box with the time in it
            cx, txt = txt[7:].split('|'); cx = float(cx); f = font(size); tw = max(d.textlength('0:00', font=f), d.textlength(txt.split('|')[-1] if '|' in txt else txt, font=f))
            d.rounded_rectangle([cx - tw / 2 - 34, y - size * 0.62 - 10, cx + tw / 2 + 34, y + size * 0.62 + 14], radius=28, fill=(18, 12, 10, 210))
            tx = d.textlength(txt, font=f); d.text((cx - tx / 2, y - size * 0.62), txt, font=f, fill=fill); continue
        f = font(size)
        cx_ = W / 2
        if isinstance(txt, tuple):                   # (runs, centre x, max width): a caption with hot words in their own colour
            runs, cx_, mw = txt; plain = ' '.join(w for w, _ in runs)
            while d.textlength(plain, font=f) > mw and size > 50:
                size -= 4; f = font(size)
            x_ = cx_ - d.textlength(plain, font=f) / 2; sp = d.textlength(' ', font=f)
            for w, c_ in runs:
                d.text((x_, y - size * 0.62), w, font=f, fill=c_ or fill, stroke_width=stroke, stroke_fill=(18, 12, 10, 255)); x_ += d.textlength(w, font=f) + sp
            continue
        while d.textlength(txt, font=f) > W - 110 and size > 50:
            size -= 6; f = font(size)
        tw = d.textlength(txt, font=f)
        d.text(((W - tw) / 2, y - size * 0.62), txt, font=f, fill=fill, stroke_width=stroke, stroke_fill=(18, 12, 10, 255))
    return lay


def bands(lay):
    a = np.asarray(lay).astype(np.float32)
    rows = np.where(a[..., 3].max(1) > 0)[0]
    out = []
    if len(rows):
        cuts = np.where(np.diff(rows) > 1)[0]
        st = np.concatenate([[rows[0]], rows[cuts + 1]]); en = np.concatenate([rows[cuts], [rows[-1]]]) + 1
        for y0, y1 in zip(st, en):
            al = a[y0:y1, :, 3:4] / 255.0
            out.append((y0, y1, a[y0:y1, :, :3] * al, 1 - al))
    return out


YEL = (255, 222, 60, 255)
RED = (255, 70, 60, 255)
HOOK = 'QUICKSAND'
LABELS = [  # (beat, from-fraction, to-fraction, text)
    (4, 0.18, 1.0, 'SAND: 2X HEAVIER THAN YOU'),
    (5, 0.5, 1.0, '= LIFTING A CAR'),
    (6, 0.25, 1.0, 'THE TIDE IS COMING'),
    (7, 0.2, 1.0, 'WIGGLE. SLOWLY.'),
    (8, 0.15, 1.0, 'LEAN BACK + FLOAT'),
]
HOOKEND = True
LAY = {}
if '--cfg' in sys.argv:                 # another Short: {"hook": "...", "labels": [[beat, f0, f1, text, "red"?], ...]}
    _cfg = json.load(open(sys.argv[sys.argv.index('--cfg') + 1]))
    HOOK = _cfg.get('hook', HOOK); LABELS = [tuple(l) for l in _cfg.get('labels', [])]
    LAY = _cfg.get('layout', {})                # {"hookY", "hookSize", "labelY", "labelScale", "subY"}: Shorts safe zone (top 288 px, bottom ~670 px are covered)
    HOOKEND = _cfg.get('hookEnd', True)   # false: no hook word at the end (a Short that ends on a memorial, not a loop)
CLOCK = _cfg.get('clock') if '--cfg' in sys.argv else None
# photosensitivity warning (optional): {"lines": [[text, size, "red"|"white"], ...], "until": s, "y": row of the first line}. Shown from frame one
# and again in the last 0.45 s (so the loop matches), like the hook.
WARN = _cfg.get('warning') if '--cfg' in sys.argv else None
# countdown clock (optional): {"keys": [[t, seconds left], ...] linear between keys, "freeze": t it stops (turns white),
#  "hide": [[t0, t1], ...], "x"/"y": its centre (default: centred, row 330)}. In the last 0.45 s it shows its frame-one value again so the loop matches.
def clock_at(t):
    if not CLOCK: return None
    if t > TOTAL - 0.45: t = 0.0
    if any(a <= t < b for a, b in CLOCK.get('hide', [])): return None
    ks = CLOCK['keys']; v = ks[-1][1]
    for (t0, v0), (t1, v1) in zip(ks, ks[1:]):
        if t0 <= t < t1: v = v0 + (v1 - v0) * (t - t0) / (t1 - t0); break
    if t < ks[0][0]: v = ks[0][1]
    sec = int(np.ceil(v - 1e-6)); txt = f'{sec // 60}:{sec % 60:02d}'
    run = ks[0][1] != v and t < CLOCK.get('freeze', 1e9)
    return txt, run
# readout (optional): a number in a box, e.g. the G meter: {"keys": [[t, value], ...] linear between keys, "fmt": "{:.1f} G",
#  "red": value at/above which it turns red, "x"/"y": its centre (default: centred, row 330)}. The last 0.45 s shows its frame-one value (loop).
READ = _cfg.get('readout') if '--cfg' in sys.argv else None
READS = (_cfg.get('readouts') or []) if '--cfg' in sys.argv else []        # several readouts, each like 'readout' (own keys/fmt/show/red)
def readout_at(t, READ=READ):
    if not READ: return None
    if t > TOTAL - 0.45: t = 0.0
    if 'show' in READ and not any(a <= t < b for a, b in READ['show']): return None     # only inside these windows (s)
    ks = READ['keys']; v = ks[-1][1]
    if t < ks[0][0]: v = ks[0][1]
    for (t0, v0), (t1, v1) in zip(ks, ks[1:]):
        if t0 <= t < t1: v = v0 + (v1 - v0) * (t - t0) / (t1 - t0); break
    return READ.get('fmt', '{:.1f}').format(v), v >= READ.get('red', 1e9) or v <= READ.get('redbelow', -1e9)
# vision (optional): the picture greys out, closes in like a tunnel and goes black: {"keys": [[t, grey, tunnel, black], ...]}
VIS = _cfg.get('vision') if '--cfg' in sys.argv else None
_RAD = None
def vision(fr, t):
    global _RAD
    if not VIS: return fr
    ks = VIS['keys']; v = None
    for (t0, *a0), (t1, *a1) in zip(ks, ks[1:]):
        if t0 <= t < t1: k = (t - t0) / (t1 - t0); v = [x + (y - x) * k for x, y in zip(a0, a1)]; break
    if v is None or max(v) <= 0.001: return fr
    gr, tu, bl = v
    if _RAD is None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); _RAD = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 * 0.55 + ((yy - H / 2) / (H / 2)) ** 2)
    f = fr.astype(np.float32)
    if gr > 0:
        lum = f[..., 0:1] * 0.3 + f[..., 1:2] * 0.59 + f[..., 2:3] * 0.11; f = f + (lum - f) * gr; f *= 1 - 0.3 * gr
    if tu > 0:
        rad = 1.25 - 1.05 * tu; soft = 0.35 - 0.2 * tu
        m = np.clip((_RAD - (rad - soft)) / soft, 0, 1); f *= (1 - m * m * (3 - 2 * m))[..., None]
    if bl > 0: f *= 1 - bl
    return np.clip(f + 0.5, 0, 255).astype(np.uint8)
_C = {}


def overlay(fr, t):
    items = []
    if HOOK and (t < B[1] or (HOOKEND and t > TOTAL - 0.45)):                        # hook word, full size from frame one (and into the loop); '' = none (Zack D look)
        items.append((HOOK, LAY.get('hookY', 165), LAY.get('hookSize', 165), YEL, 14))
    if WARN and (t < WARN.get('until', 2.5) or t > TOTAL - 0.45):
        y = WARN.get('y', 300)
        for txt, sz, *col in WARN['lines']:
            items.append((txt, y, sz, RED if col and col[0] == 'red' else (255, 255, 255, 255), 10)); y += int(sz * 0.95)
    for b, f0, f1, txt, *col in LABELS:
        if HOOKEND and t > TOTAL - 0.45: break                                       # the hook word owns the top for the loop (a last label ran under it)
        if B[b] + DUR[b] * f0 <= t < B[b] + DUR[b] * f1:
            items.append((txt, next((y_ for a_, b_, y_ in LAY.get('labelYAt', []) if a_ <= t < b_), LAY.get('labelY', 150)), int((88 if len(txt) > 14 else 124) * LAY.get('labelScale', 1.0)), RED if col and col[0] == 'red' else YEL, 12))
    ck = clock_at(t)
    if ck:
        items.append(('[CLOCK]' + str(CLOCK.get('x', W // 2)) + '|' + ck[0], CLOCK.get('y', 330), 112, RED if ck[1] else (255, 255, 255, 255), 12))
    for RD in ([READ] if READ else []) + READS:
        rd = readout_at(t, RD)
        if rd:
            items.append(('[CLOCK]' + str(RD.get('x', W // 2)) + '|' + rd[0], RD.get('y', 330), RD.get('size', 104), RED if rd[1] else (255, 255, 255, 255), 12))
    cap = next((c for c in CHUNKS if c[0] <= t < c[1]), None)
    if cap:                                            # caption style: cfg 'cap' {size, y, stroke, case: upper|asis} (Zack D look: asis, smaller)
        cs = (_cfg.get('cap') if '--cfg' in sys.argv else None) or {}
        txt_ = cap[2].upper() if cs.get('case', 'upper') == 'upper' else cap[2].rstrip('.,')
        cy = next((y_ for a_, b_, y_ in cs.get('yAt', []) if a_ <= t < b_), cs.get('y', 960 + 390))   # yAt [[t0, t1, y]]: lift captions off a prop
        hot = [h.lower() for h in cs.get('hot', [])]
        if hot or 'x' in cs:                          # hot words (numbers, names, the payoff) in yellow; x / maxW keep it off the right-side buttons
            runs = tuple((w, YEL if w.lower().strip('.,!?:;\'"') in hot or any(ch.isdigit() for ch in w) else None) for w in txt_.split())
            txt_ = (runs, cs.get('x', W / 2), cs.get('maxW', W - 110))
        items.append((txt_, cy, cs.get('size', 92), (255, 255, 255, 255), cs.get('stroke', 12)))
    key = tuple(items)
    if key not in _C:
        _C.clear() if len(_C) > 64 else None
        _C[key] = bands(text_layer(items))
    out = np.array(fr, copy=True)
    for y0, y1, pre, inv in _C[key]:
        out[y0:y1] = (out[y0:y1] * inv + pre + 0.5).astype(np.uint8)
    # subscribe button with a finger tap, 2.8 s before the loop
    ts = TOTAL - 2.8
    subon = _cfg.get('subButton', True) if '--cfg' in sys.argv else True   # false: the scene has its own subscribe sign
    if subon and ts <= t < ts + 1.3:
        u = (t - ts) / 1.3
        pop = min(1, u / 0.12) * (1 - max(0, (u - 0.85) / 0.15))
        press = 1 - 0.08 * np.exp(-((u - 0.45) / 0.06) ** 2)
        im = Image.fromarray(out); d = ImageDraw.Draw(im)
        bw, bh = 430 * pop * press, 112 * pop * press; cx, cy = W / 2, LAY.get('subY', 1640)
        if bw > 4:
            col = (200, 20, 20) if abs(u - 0.45) > 0.08 else (150, 150, 150)
            d.rounded_rectangle([cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2], radius=bh / 2, fill=col)
            f = font(max(8, int(58 * pop * press))); txt = 'SUBSCRIBE' if abs(u - 0.45) > 0.08 or u < 0.45 else 'SUBSCRIBED'
            tw = d.textlength(txt, font=f); d.text((cx - tw / 2, cy - 36 * pop * press), txt, font=f, fill=(255, 255, 255))
            # the finger: comes in from lower right, taps at u=0.45
            fx = cx + 120 + 160 * max(0, 0.45 - u) / 0.45 * (u < 0.45) + 40 * max(0, u - 0.6)
            fy = cy + 40 + 200 * max(0, 0.45 - u) / 0.45 * (u < 0.45) + 60 * max(0, u - 0.6)
            if pop > 0.5:
                d.rounded_rectangle([fx - 26, fy - 10, fx + 26, fy + 120], radius=26, fill=(250, 214, 186), outline=(60, 40, 30), width=5)
                d.ellipse([fx - 20, fy - 8, fx + 20, fy + 16], fill=(255, 236, 222))
        out = np.asarray(im)
    return out


if __name__ == '__main__':
    enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p', dst], stdin=subprocess.PIPE)
    src = sys.stdin.buffer; n = W * H * 4; i = 0
    while True:
        b = src.read(n)
        if len(b) < n:
            break
        fr = np.frombuffer(b, np.uint8).reshape(H, W, 4)[::-1, :, :3]
        enc.stdin.write(overlay(vision(grade(fr), (START + i) / FPS), (START + i) / FPS).tobytes()); i += 1
    enc.stdin.close(); enc.wait()
    print('finished', i, 'frames', file=sys.stderr)

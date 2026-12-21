"""Sound for the body Shorts (hiccup, yawn, diarrhea, gum, dream).

    STUDIO_ROOT=... python3 body_sound.py <name> times.json narration.wav out.wav

Same house sounds as the others: light bed seamless around the loop, paper fold on each scene change,
a soft whoosh on each camera punch-in, the two-note chime on the reveal. Effects land on the on-screen action.
"""
import sys, os, json, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Mix

name = sys.argv[1]
M = Mix(sys.argv[2]); S = M.S; B, DUR, D = M.B, M.DUR, M.D; SR = M.SR
rng = np.random.default_rng(11)


def env(n, a, r):
    return M.env(n, a, r)


def squelch(t, db=-13, seed=0, dur=0.35):
    n = int(dur * SR); tt = np.arange(n) / SR
    x = S.bp(np.random.default_rng(seed).standard_normal(n), 150, 1200)
    f = 300 + 500 * np.exp(-tt / 0.06)
    x = x * (0.6 + 0.4 * np.sin(2 * np.pi * np.cumsum(f) / SR))
    M.fx_(S.norm(x) * np.exp(-tt / (dur * 0.26)) * np.minimum(tt / 0.008, 1), t, db)


def gurgle(t, dur=1.0, db=-14, seed=0):
    g = np.random.default_rng(seed); t0 = t
    while t0 < t + dur:
        n = int(0.12 * SR); tt = np.arange(n) / SR
        f = g.uniform(120, 320) * (1 + 1.5 * tt / 0.12)
        M.fx_(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / 0.12) ** 2, t0, db + g.uniform(-4, 2))
        t0 += g.uniform(0.06, 0.16)


def crunch(t, db=-12, seed=0):
    n = int(0.3 * SR); tt = np.arange(n) / SR
    g = np.random.default_rng(seed)
    x = S.bp(g.standard_normal(n), 1500, 8000) * (g.random(n) < 0.08)
    M.fx_(S.norm(np.convolve(x, np.exp(-np.arange(60) / 10.0))[:n]) * np.exp(-tt / 0.1), t, db)


def stretch(t, dur=0.7, db=-15, f0=180, f1=440):
    n = int(dur * SR); tt = np.arange(n) / SR
    f = f0 + (f1 - f0) * tt / dur
    M.fx_(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / dur) * (0.7 + 0.3 * np.sin(2 * np.pi * 23 * tt)), t, db)


def hic(t, db=-6):
    """A hiccup: a sharp throaty click with a short voiced chirp."""
    n = int(0.22 * SR); tt = np.arange(n) / SR
    click = S.bp(np.random.default_rng(int(t * 10)).standard_normal(n), 600, 4000) * np.exp(-tt / 0.012)
    f = 260 + 180 * np.exp(-tt / 0.04)
    voice = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.05) * 0.6
    M.fx_(S.norm(click + voice), t, db)


def air(t, dur, db=-16, lo=300, hi=3000):
    M.fx_(M.noise(dur, lo, hi, int(t * 7) + 3, dur * 0.3, dur * 0.4), t, db)


def splash(t, db=-10, i=3):
    M.fx_(M.k('water/splash', i), t, db)


def pop(t, n=80, db=-12):
    M.fx_(S.pop_note(n, 0.2), t, db)


def boing(t, db=-12):
    n = int(0.5 * SR); tt = np.arange(n) / SR
    f = 200 + 400 * np.exp(-tt / 0.08) + 40 * np.sin(2 * np.pi * 12 * tt)
    M.fx_(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.2), t, db)


def sparkle(t, db=-14):
    for j, m in enumerate((84, 88, 91, 96)):
        M.fx_(S.bell(m, 0.8, dec=0.3), t + j * 0.06, db)


def ring(t, dur, db=-13):
    n = int(dur * SR); tt = np.arange(n) / SR
    x = np.sign(np.sin(2 * np.pi * 22 * tt)) * np.sin(2 * np.pi * 2400 * tt) * 0.5
    M.fx_(S.bp(x, 1200, 6000) * env(n, 0.01, 0.05), t, db)


HYPE = ('ele', 'g9', 'foot', 'cramp', 'robot', 'stone', 'torn', 'cabin', 'crush', 'penny', 'hole', 'sunz', 'boat', 'glass', 'fork', 'egg', 'grape', 'fryer3d', 'pyr3d', 'rome3d', 'emu3d', 'peig3d', 'halifax3d', 'whale3d', 'maiden3d', 'viking3d', 'pilgrim3d', 'sword3d', 'hope3d', 'bull3d', 'speed3d', 'bridle3d', 'guillo3d', 'mort3d', 'teeth3d', 'plague3d', 'globe3d', 'salem3d', 'glad3d', 'lemm3d', 'flan3d', 'celeste3d', 'tacoma3d', 'citicorp3d', 'vasa3d', 'kraken3d', 'atlas3d', 'mo3d', 'dam3d', 'tama3d', 'gem3d')                 # fun science Shorts: the upbeat bed (kit.hype_score) instead of the light one
(M.swishes if name not in ('flan3d', 'celeste3d', 'tacoma3d', 'citicorp3d', 'vasa3d', 'kraken3d', 'atlas3d', 'mo3d', 'dam3d', 'tama3d', 'gem3d') else (lambda *a: None))(-18)
(M.light_score if name not in HYPE else (lambda **k: None))(key={'hiccup': 62, 'yawn': 57, 'diarrhea': 59, 'gum': 64, 'dream': 55, 'twitch': 61, 'greenpoop': 58, 'fart': 63, 'regum': 64, 'candy': 57, 'flu': 59, 'clocks': 62, 'turkey': 60, 'octopus': 55, 'tattoo': 58, 'digest': 62, 'bored': 57, 'ocean': 60, 'scared': 55, 'spider': 58, 'sneeze': 57, 'ice': 56, 'nosleep': 55, 'lightning': 54, 'knuckles': 59, 'pepper': 57, 'bat': 53, 'water': 60, 'contacts': 56, 'lava': 52, 'blackhole': 50, 'quicksand': 57, 'avalanche': 52, 'mold': 60, 'elevator': 55, 'sink': 57, 'bleach': 56, 'gum3d': 62, 'diesel': 55, 'plane': 53, 'estop': 55, 'yellowstone': 52, 'heartstop': 50, 'afterdeath': 48, 'dogchoc': 57, 'choke': 53, 'grease': 55, 'fryer': 54, 'energy': 56, 'cola': 57, 'monoxide': 53, 'starve': 52, 'brokenheart': 50, 'bruise': 58, 'screens': 57, 'moon': 52, 'sled': 55, 'jet': 50, 'af447': 48, 'tackle': 50, 'coaster': 52, 'heli': 50, 'grizzly': 50, 'campbell': 50, 'campbellx': 50, 'acid': 52, 'clock': 48, 'ele': 57, 'g9': 57, 'foot': 55, 'cramp': 53, 'robot': 57, 'stone': 50, 'torn': 45, 'cabin': 50, 'crush': 45, 'penny': 55, 'hole': 50, 'sunz': 45, 'boat': 50, 'glass': 52, 'fork': 54, 'egg': 55, 'grape': 53, 'fryer3d': 52, 'pyr3d': 57, 'rome3d': 50, 'emu3d': 55, 'peig3d': 52, 'halifax3d': 50, 'whale3d': 45, 'maiden3d': 50, 'viking3d': 50, 'pilgrim3d': 53, 'sword3d': 50, 'hope3d': 50, 'bull3d': 50, 'speed3d': 50, 'bridle3d': 50, 'guillo3d': 50, 'mort3d': 48, 'teeth3d': 50, 'plague3d': 45, 'globe3d': 50, 'salem3d': 45, 'glad3d': 50, 'lemm3d': 45, 'flan3d': 45, 'celeste3d': 45, 'tacoma3d': 50, 'citicorp3d': 52, 'vasa3d': 50, 'kraken3d': 50, 'atlas3d': 50, 'mo3d': 50, 'dam3d': 50, 'tama3d': 60, 'gem3d': 60}[name], db=-21)
reveal = {'hiccup': 4, 'yawn': 4, 'diarrhea': 6, 'gum': 5, 'dream': 3, 'twitch': 3, 'greenpoop': 6, 'fart': 3, 'regum': 5, 'candy': 5, 'flu': 5, 'clocks': 5, 'turkey': 5, 'octopus': 4, 'tattoo': 5, 'digest': 7, 'bored': 5, 'ocean': 7, 'scared': 8, 'spider': 7, 'sneeze': 6, 'ice': 5, 'nosleep': 7, 'lightning': 6, 'knuckles': 7, 'pepper': 7, 'bat': 6, 'water': 6, 'contacts': 6, 'lava': 5, 'blackhole': 6, 'quicksand': 5, 'avalanche': 8, 'mold': 8, 'elevator': 7, 'sink': 3, 'bleach': 7, 'gum3d': 7, 'diesel': 7, 'plane': 8, 'estop': 8, 'yellowstone': 8, 'heartstop': 5, 'afterdeath': 8, 'dogchoc': 6, 'choke': 5, 'grease': 4, 'fryer': 4, 'energy': 5, 'cola': 4, 'monoxide': 5, 'starve': 5, 'brokenheart': 4, 'bruise': 4, 'screens': 6, 'moon': 7, 'sled': 6, 'jet': 7, 'af447': 9, 'tackle': 5, 'coaster': 7, 'heli': 7, 'grizzly': 8, 'campbell': 12, 'campbellx': 11, 'acid': 8, 'clock': 9, 'ele': 11, 'g9': 10, 'foot': 4, 'cramp': 4, 'robot': 6, 'stone': 7, 'torn': 7, 'cabin': 7, 'crush': 8, 'penny': 11, 'hole': 9, 'sunz': 7, 'boat': 12, 'glass': 9, 'fork': 7, 'egg': 6, 'grape': 5, 'fryer3d': 6, 'pyr3d': 7, 'rome3d': 7, 'emu3d': 7, 'peig3d': 7, 'halifax3d': 6, 'whale3d': 8, 'maiden3d': 7, 'viking3d': 7, 'pilgrim3d': 7, 'sword3d': 7, 'hope3d': 7, 'bull3d': 7, 'speed3d': 12, 'bridle3d': 7, 'guillo3d': 7, 'mort3d': 7, 'teeth3d': 9, 'plague3d': 8, 'globe3d': 10, 'salem3d': 5, 'glad3d': 6, 'lemm3d': 6, 'flan3d': 8, 'celeste3d': 8, 'tacoma3d': 9, 'citicorp3d': 9, 'vasa3d': 9, 'kraken3d': 9, 'atlas3d': 9, 'mo3d': 6, 'dam3d': 6, 'tama3d': 6, 'gem3d': 6}[name]

if name == 'hiccup':
    hic(0.0); hic(2.0, -8)
    air(B[1] + 0.3, DUR[1] * 0.8, -20)
    M.fx_(M.noise(DUR[2] * 0.7, 2000, 9000, 5, 0.1, 0.3), B[2] + 0.2, -17)   # soda fizz
    for j in range(4):
        M.fx_(S.pop_note(90 + j, 0.05), B[2] + DUR[2] * (0.5 + 0.06 * j), -16)
    M.fx_(S.impact(0.6), B[3] + 0.2, -9); air(B[3] + 0.2, 0.9, -12, 400, 5000)
    hic(B[4] + DUR[4] * 0.55, -5); M.fx_(S.impact(0.5), B[4] + DUR[4] * 0.55, -12)
    for j in range(int(DUR[5] / 0.42)):
        M.fx_(M.k('rooms/knock', j % 4), B[5] + 0.1 + j * 0.42, -13)
    for j in range(int(DUR[6] / 1.4) + 1):
        hic(B[6] + 0.2 + j * 1.4, -16)
    t, gap = B[7] + 0.05, 0.6
    while t < B[7] + DUR[7]:
        hic(t, -9 - 8 * (t - B[7]) / DUR[7]); gap += 0.5 * 0.6; t += gap
    for j in range(int(DUR[8] / 0.9) + 1):
        hic(B[8] + 0.05 + j * 0.9, -10)
    for j in range(int(DUR[8] * 8)):
        M.fx_(M.tick(), B[8] + j / 8, -20)
elif name == 'yawn':
    air(-0.35, 1.8, -10, 200, 1600)                                      # the big inhale of the yawn
    stretch(-0.2, 1.4, -20, 120, 90)
    air(B[1] + 0.1, 2.2, -12, 200, 1800)
    M.fx_(S.pop_note(76, 0.1), B[2] + 0.3, -15)
    for j in range(5):
        M.fx_(S.pop_note(84 + j, 0.08), B[2] + 0.5 + j * 0.5, -17)
    M.fx_(M.noise(DUR[3] * 0.7, 3000, 9000, 9, 0.2, 0.3), B[3] + 0.1, -22)   # oxygen hiss
    air(B[3] + DUR[3] * 0.35, 1.6, -13, 200, 1600)
    sparkle(B[4] + DUR[4] * 0.45, -13)
    air(B[5] + 0.1, DUR[5] - 0.4, -15, 200, 1800)
    M.fx_(M.noise(DUR[6], 80, 600, 12, 0.5, 0.5), B[6], -22)             # heat shimmer drone
    for j in range(3):
        air(B[7] + 0.2 + j * 0.9, 1.3, -14 - 2 * j, 200, 1600)
    air(B[8] + 0.1, 1.5, -14, 200, 1600)
    stretch(B[8] + 1.3, 1.2, -16, 500, 260)                                # the dog's squeaky yawn
elif name == 'diarrhea':
    for j in range(int((B[1]) / 0.14)):                                   # running feet
        M.fx_(M.k('people/step_stone', j), j * 0.14, -15, (-0.3 if j % 2 else 0.3))
    gurgle(0.1, 1.2, -9, 1)
    for j in range(int((DUR[-1]) / 0.14)):
        M.fx_(M.k('people/step_stone', j), B[-1] + j * 0.14, -17)
    gurgle(B[1] + 0.4, 1.0, -18, 2)
    for j in range(6):
        M.fx_(S.pop_note(92 + (j % 3), 0.05), B[2] + 0.4 + j * DUR[2] / 7, -18)
    M.fx_(S.impact(0.4), B[3] + 0.5, -14)
    for j in range(4):
        M.fx_(S.bell(60, 0.4, dec=0.15), B[3] + 0.5 + j * 0.3, -19)        # alarm blips
    M.fx_(M.noise(DUR[4], 300, 3000, 15, 0.3, 0.3), B[4], -14)           # water dumping in
    gurgle(B[4] + 0.5, DUR[4] - 0.8, -15, 4)
    for j in range(int(DUR[5] / 0.28)):
        squelch(B[5] + 0.1 + j * 0.28, -16, j)
    M.fx_(M.noise(DUR[6] - 0.4, 200, 2000, 21, 0.1, 0.3), B[6] + 0.3, -9)  # out it comes
    for j in range(5):
        squelch(B[6] + 0.4 + j * 0.3, -11, 30 + j, 0.45)
    splash(B[6] + 0.6, -13, 2)
    for j in range(5):
        M.fx_(S.pop_note(55 + (j % 2) * 3, 0.15), B[7] + 0.8 + j * 0.45, -15)   # gulps
    M.fx_(M.k('rooms/metal_hit', 0), B[8] + 0.6, -14)
    M.fx_(M.noise(2.4, 200, 3000, 33, 0.1, 1.0), B[8] + 0.65, -9)          # the flush
elif name == 'gum':
    squelch(0.0, -8, 1, 0.5); M.fx_(S.whoosh(1.4, 1200, 300), -0.2, -14)
    squelch(B[-1] + DUR[-1] - 0.3, -16, 2)
    for j in range(int(DUR[1] / 0.9)):
        stretch(B[1] + 0.2 + j * 0.9, 0.7, -14, 160, 420)
    gurgle(B[2] + 0.2, DUR[2] - 0.4, -18, 5)
    M.fx_(M.tick(), B[2] + DUR[2] * 0.5, -12)
    sparkle(B[3] + 0.3, -15); sparkle(B[3] + DUR[3] * 0.5, -17)
    for j in range(int(DUR[4] / 0.6)):
        squelch(B[4] + 0.2 + j * 0.6, -18, 40 + j)
    M.fx_(M.k('rooms/slam', 3), B[5] + DUR[5] * 0.45, -8)
    for j in range(3):
        M.fx_(M.tick(), B[6] + 0.3 + j * DUR[6] * 0.25, -15)
    M.fx_(S.whoosh(0.4, 2000, 400), B[6] + DUR[6] * 0.7, -14); splash(B[6] + DUR[6] * 0.7 + 0.4, -11, 4)
    for j in range(10):
        M.fx_(S.pop_note(78 + (j % 5) * 2, 0.08), B[7] + 0.2 + j * DUR[7] / 12, -15)
    stretch(B[8] + DUR[8] * 0.4, DUR[8] * 0.5, -12, 140, 300)
    squelch(B[8] + DUR[8] * 0.9, -10, 50, 0.5)
elif name == 'dream':
    sparkle(0.0, -11); M.fx_(S.riser(0.6, 300, 2500), -0.6, -16)
    for j in range(5):
        M.fx_(S.bell(88 + (j % 3) * 3, 1.2, dec=0.6), B[1] + 0.3 + j * 0.5, -21)
    for j in range(10):
        M.fx_(S.pop_note(int(rng.integers(84, 98)), 0.06), B[2] + 0.4 + j * DUR[2] / 11, -16)
    M.fx_(M.k('rooms/lock', 0), B[3] + 0.6, -8)                           # the lock clicks shut
    for j in range(4):
        M.fx_(S.whoosh(0.4, 600, 2000), B[4] + j * 0.4, -18)
    M.fx_(S.impact(0.6), B[5] + DUR[5] * 0.5, -10); boing(B[5] + DUR[5] * 0.55, -13)
    for j in range(int(DUR[6] / 0.5)):
        boing(B[6] + 0.2 + j * 0.5, -20)
    for j in range(5):
        sparkle(B[7] + 0.2 + j * DUR[7] * 0.16, -19)
    ring(B[8] + 0.5, 1.4, -12)
    for j in range(4):
        pop(B[8] + 0.8 + j * 0.45, 84 + j, -12)

def flutter(t, dur, db=-14, rate=7.0):
    """The twitch: tiny dry ticks in uneven bursts, matching the lid jumps."""
    k = 0
    while k / rate < dur:
        g = np.random.default_rng(k)
        if g.random() > 0.3:
            M.fx_(S.pop_note(int(g.integers(90, 98)), 0.03), t + k / rate, db + g.uniform(-4, 0))
            M.fx_(M.tick(), t + k / rate + 0.02, db - 4)
        k += 1


def zap(t, db=-14):
    n = int(0.18 * SR); tt = np.arange(n) / SR
    x = np.sign(np.sin(2 * np.pi * (900 + 600 * np.random.default_rng(int(t * 50)).random()) * tt)) * np.exp(-tt / 0.05)
    M.fx_(S.bp(x, 800, 6000) * 0.5, t, db)


def toot(t, dur=0.6, db=-8, f0=95, seed=0):
    """A cartoon fart: a low buzzy reed that wobbles and drops."""
    n = int(dur * SR); tt = np.arange(n) / SR
    g = np.random.default_rng(seed)
    f = f0 * (1 + 0.25 * np.sin(2 * np.pi * g.uniform(5, 9) * tt) + 0.15 * g.standard_normal(n).cumsum() / np.sqrt(n)) * (1 - 0.3 * tt / dur)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sign(np.sin(ph)) * 0.4 + np.sin(ph * 2) * 0.3
    x = S.bp(x + 0.3 * g.standard_normal(n), 60, 1400)
    M.fx_(S.norm(x) * np.minimum(tt / 0.02, 1) * np.minimum((dur - tt) / 0.08, 1), t, db)


if name == 'twitch':
    flutter(0.0, B[1] - 0.2, -11)
    flutter(B[-1] + DUR[-1] - 0.45, 0.45, -14)
    for j in range(2):
        stretch(B[1] + DUR[1] * (0.45 + 0.15 * j), 0.3, -17, 300, 200)        # the blink squeeze
    for j in range(int(DUR[2] / 0.5)):
        M.fx_(S.pop_note(84 + (j % 3) * 2, 0.06), B[2] + 0.3 + j * 0.5, -18)
    for j in range(6):
        zap(B[3] + 0.4 + j * DUR[3] / 7, -13)
    flutter(B[3] + 0.6, DUR[3] - 0.8, -15, 6)
    flutter(B[4] + 0.05, DUR[4] - 0.2, -9, 9)
    for j in range(int(DUR[4] / 0.6)):
        zap(B[4] + j * 0.6, -17)
    M.fx_(S.pop_note(60, 0.2), B[5] + 0.2, -13); M.fx_(M.noise(0.6, 2000, 7000, 3, 0.1, 0.3), B[5] + 0.3, -20)   # coffee pour
    M.fx_(S.bell(88, 0.6, dec=0.2), B[5] + DUR[5] * 0.25 + 0.1, -16)              # phone ding
    M.fx_(S.pop_note(96, 0.08), B[5] + DUR[5] * 0.5 + 0.1, -15)                    # dry eye drop
    flutter(B[6] + 0.2, DUR[6] - 0.4, -18, 8)
    flutter(B[7] + 0.05, DUR[7] * 0.7, -14, 7)
    sparkle(B[7] + DUR[7] * 0.8, -14)
    for j in range(3):
        air(B[8] + 0.6 + j * 1.2, 1.0, -22, 150, 800)                            # slow sleepy breaths
elif name == 'greenpoop':
    M.fx_(S.impact(0.4), 0.0, -12); boing(0.05, -11)
    M.fx_(M.noise(1.2, 100, 900, 2, 0.4, 0.4), B[-1], -24)
    for j in range(8):
        M.fx_(S.pop_note(86 + (j % 4), 0.05), B[1] + 0.3 + j * DUR[1] / 9, -18)    # bile drips
    for j in range(5):
        squelch(B[2] + 0.2 + j * DUR[2] / 6, -15, j, 0.25)                        # the squirt
    gurgle(B[3] + 0.3, DUR[3] - 0.6, -18, 3)
    for j in range(4):
        M.fx_(S.pop_note(70 - j * 2, 0.15), B[4] + 0.3 + j * DUR[4] / 5, -16)
    for j in range(int(DUR[5] / 0.28)):
        squelch(B[5] + 0.1 + j * 0.28, -17, 20 + j)
    M.fx_(S.whoosh(0.5, 2000, 300), B[6] + 0.3, -14); splash(B[6] + 0.85, -9, 2)
    M.fx_(S.pop_note(52, 0.3), B[7] + 0.4, -14); sparkle(B[7] + DUR[7] * 0.45, -15)
    M.fx_(S.impact(0.5), B[8] + DUR[8] * 0.5, -12); boing(B[8] + DUR[8] * 0.52, -12)
elif name == 'fart':
    toot(-0.05, 0.9, -6, 90, 1)
    M.fx_(S.whoosh(0.6, 300, 1200), 0.0, -16)
    for j in range(int(DUR[1] / 0.4)):
        M.fx_(S.pop_note(int(rng.integers(80, 92)), 0.05), B[1] + 0.2 + j * 0.4, -18)
    for j in range(5):
        air(B[2] + 0.2 + j * 0.5, 0.35, -18, 300, 2500)                           # gulps of air
    M.fx_(S.pop_note(96, 0.2), B[3] + 0.5, -10)
    crunch(B[4] + 0.1, -10, 3)                                                    # the egg cracks
    stretch(B[4] + 0.5, 1.2, -18, 160, 120)
    gurgle(B[5] + 0.2, DUR[5] - 0.4, -14, 8)
    for j in range(4):
        M.fx_(S.pop_note(76 + j * 3, 0.1), B[6] + 0.2 + j * 0.45, -15)
        toot(B[6] + 0.35 + j * 0.45, 0.18, -20, 140 + j * 20, 10 + j)
    t = B[7] + 0.05
    j = 0
    while t < B[7] + DUR[7] - 0.3:
        toot(t, 0.25, -13, 100 + 25 * (j % 4), 20 + j); t += 0.8; j += 1
    stretch(B[8] + 0.3, DUR[8] * 0.5, -16, 200, 260)                              # holding it in, straining
    toot(B[8] + DUR[8] * 0.6, 1.1, -7, 75, 33)

elif name == 'regum':
    M.fx_(S.whoosh(0.6, 400, 2400), -0.45, -12)
    for j in range(int(B[1] / 0.35)):
        squelch(0.3 + j * 0.35, -18, j, 0.2)                                     # chewing
    for j in range(5):
        M.fx_(S.pop_note(92 + j % 3, 0.05), B[1] + 0.3 + j * DUR[1] / 6, -17)
    M.fx_(M.noise(DUR[1] - 0.4, 3000, 9000, 4, 0.2, 0.3), B[1] + 0.2, -24)    # acid fizz
    for j in range(8):
        M.fx_(S.pop_note(84 - j, 0.06), B[2] + 0.2 + j * DUR[2] / 9, -18)
    for j in range(int(DUR[3] / 0.35)):
        squelch(B[3] + 0.1 + j * 0.35, -16, 10 + j, 0.2)
    M.fx_(M.noise(DUR[4] - 0.3, 300, 2500, 6, 0.4, 0.4), B[4] + 0.1, -18)    # spit wash
    for j in range(6):
        M.fx_(S.bell(88 + (j % 3) * 2, 0.5, dec=0.15), B[5] + 0.2 + j * DUR[5] * 0.1, -18)
    sparkle(B[6] + 0.3, -15)
    M.fx_(S.impact(0.4), B[7] + DUR[7] * 0.4, -10)
    for j in range(int(DUR[8] / 0.18)):
        M.fx_(M.noise(0.12, 3000, 9000, 50 + j, 0.01, 0.05), B[8] + 0.6 + j * 0.18, -22)   # brushing
elif name == 'candy':
    for j in range(24):
        M.fx_(S.pop_note(int(rng.integers(72, 96)), 0.05), -0.1 + j * 0.06, -16, rng.uniform(-0.7, 0.7))   # candy tumbling out
    M.fx_(M.noise(0.6, 1500, 6000, 1, 0.05, 0.4), -0.2, -16)                   # wrapper crinkle
    M.fx_(M.noise(0.5, 1500, 6000, 2, 0.05, 0.3), B[-1] + DUR[-1] - 0.6, -18)
    gurgle(B[1] + 0.2, DUR[1] - 0.4, -20, 2)
    for j in range(10):
        M.fx_(S.pop_note(84 + (j % 4), 0.05), B[2] + 0.5 + j * 0.25, -17)
    for j in range(4):
        M.fx_(S.whoosh(0.3, 500, 2500), B[3] + 0.2 + j * 0.3, -18)
    stretch(B[4] + 0.3, 1.0, -17, 160, 120)
    M.fx_(M.k('rooms/slam', 3), B[5] + DUR[5] * 0.5, -9)
    for j in range(6):
        boing(B[6] + 0.3 + j * 0.35, -20)
    for j in range(8):
        M.fx_(S.pop_note(int(rng.integers(76, 92)), 0.05), B[7] + 0.2 + j * 0.3, -16)
    for j in range(7):
        M.fx_(M.tick(), B[8] + 0.2 + j * DUR[8] * 0.1, -13)
elif name == 'flu':
    M.fx_(M.noise(0.25, 300, 4000, 1, 0.01, 0.2), 0.0, -6); M.fx_(S.impact(0.4), 0.0, -12)   # ACHOO
    air(B[-1] + DUR[-1] - 0.8, 0.75, -14, 300, 2000)                           # the wind-up breath
    for j in range(4):
        M.fx_(S.pop_note(60 + j * 2, 0.15), B[1] + 0.5 + j * 0.4, -14)
    for j in range(int(DUR[2] / 0.4)):
        M.fx_(M.k('rooms/metal_hit', j), B[2] + 0.2 + j * 0.4, -21)          # factory clanks
    stretch(B[3] + 0.3, DUR[3] * 0.55, -16, 120, 300)
    M.fx_(S.impact(0.8), B[3] + DUR[3] * 0.6, -6)
    for j in range(8):
        ring(B[4] + 0.2 + j * 0.25, 0.15, -18)                                 # alarm
    M.fx_(M.noise(DUR[5], 60, 400, 9, 0.5, 0.5), B[5], -20)
    M.fx_(M.noise(DUR[6], 80, 700, 12, 0.5, 0.5), B[6], -22)                  # heat shimmer
    for j in range(4):
        M.fx_(S.whoosh(0.3, 800, 2000), B[7] + 0.4 + j * 0.6, -20)
    sparkle(B[8] + DUR[8] * 0.6, -14)
elif name == 'clocks':
    t = -0.1
    while t < B[1] - 0.2:
        M.fx_(M.tick(), t, -10); t += 0.09                                     # hands whirring backward
    for j in range(int(DUR[-1] / 0.5)):
        M.fx_(M.tick(), B[-1] + j * 0.5, -16)
    sparkle(B[1] + DUR[1] * 0.5, -16)
    for j in range(int(DUR[2] / 0.8)):
        M.fx_(S.bell(76 if j % 2 == 0 else 69, 0.8, dec=0.4), B[2] + 0.2 + j * 0.8, -20)
    for j in range(6):
        M.fx_(S.bell(91, 0.4, dec=0.15), B[3] + 0.3 + j * 0.3, -21)
    ring(B[4] + 0.3, 1.0, -13)                                                 # too-early alarm
    for j in range(int(DUR[5] / 0.5)):
        M.fx_(M.tick(), B[5] + j * 0.5, -17)
    M.heartbeat(B[7], B[7] + DUR[7], 80, 110, -12)
    M.fx_(M.noise(DUR[8], 80, 500, 14, 0.6, 0.6), B[8], -24)
elif name == 'turkey':
    M.fx_(M.k('rooms/soft_hit', 0), 0.05, -8); boing(0.08, -14)                # flop onto the couch
    for j in range(int(DUR[-1] / 0.45)):
        M.fx_(M.k('people/step_stone', j), B[-1] + j * 0.45, -18)
    M.fx_(M.noise(DUR[1] - 0.3, 2000, 8000, 3, 0.3, 0.3), B[1] + 0.1, -22)    # sizzle
    M.fx_(M.k('rooms/slam', 2), B[2] + 0.4, -14)
    for j in range(4):
        M.fx_(S.pop_note(72 + j * 2, 0.1), B[3] + 0.2 + j * 0.35, -15)
    for j in range(6):
        M.fx_(M.k('rooms/knock', j), B[4] + 0.3 + j * 0.4, -18)
    for j in range(5):
        M.fx_(M.k('rooms/soft_hit', j), B[5] + 0.2 + j * 0.25, -14)            # plates stacking
    gurgle(B[6] + 0.3, DUR[6] - 0.6, -16, 5)
    for j in range(3):
        M.fx_(S.pop_note(76 + j * 4, 0.15), B[7] + 0.3 + j * DUR[7] * 0.25, -14)
    for j in range(int(DUR[8] * 6)):
        M.fx_(M.tick(), B[8] + j / 6, -20)
elif name == 'octopus':
    M.fx_(S.whoosh(0.9, 200, 1500), -0.2, -9)
    for j in range(10):
        M.fx_(S.pop_note(int(rng.integers(84, 96)), 0.05), 0.1 + j * 0.08, -18)   # bubbles
    for j in range(9):
        M.fx_(S.bell(72 + j, 0.4, dec=0.15), B[1] + 0.3 + j * DUR[1] / 10, -19)  # brains lighting up one by one
    for j in range(3):
        squelch(B[2] + 0.3 + j * DUR[2] * 0.25, -16, j, 0.3)
    M.heartbeat(B[3], B[3] + DUR[3], 70, 70, -13)
    M.heartbeat(B[4], B[4] + DUR[4] * 0.45, 70, 70, -13)
    M.fx_(S.whoosh(0.8, 300, 1500), B[4] + DUR[4] * 0.45, -12)
    for j in range(8):
        M.fx_(S.pop_note(80 + (j % 3), 0.05), B[5] + 0.2 + j * DUR[5] / 9, -18)
    for j in range(int(DUR[6] * 3)):
        M.fx_(S.whoosh(0.15, 1200, 3000), B[6] + j / 3, -21)
    for j in range(6):
        M.fx_(S.bell(80 + (j * 5) % 12, 0.5, dec=0.2), B[7] + 0.3 + j * 0.35, -19)
    for j in range(3):
        M.fx_(M.k('rooms/creak', j), B[8] + 0.3 + j * 0.5, -16)
    M.fx_(M.k('rooms/metal_hit', 1), B[8] + DUR[8] * 0.6, -13)

elif name == 'tattoo':
    def buzz(t, dur, db=-14):
        n = int(dur * SR); tt = np.arange(n) / SR
        x = np.sign(np.sin(2 * np.pi * 120 * tt)) * 0.5 + 0.3 * np.sin(2 * np.pi * 240 * tt)
        M.fx_(S.bp(x, 100, 3000) * np.minimum(tt / 0.03, 1) * np.minimum((dur - tt) / 0.05, 1), t, db)
    buzz(0.0, B[1] - 0.1, -12)
    buzz(B[1], DUR[1] - 0.2, -14); buzz(B[2], DUR[2] * 0.75, -16)
    for j in range(10):
        M.fx_(S.pop_note(60 + (j % 3), 0.05), B[2] + 0.3 + j * DUR[2] * 0.07, -18)
    for j in range(8):
        ring(B[3] + 0.3 + j * 0.3, 0.12, -20)
    for j in range(8):
        squelch(B[4] + 0.3 + j * DUR[4] * 0.06, -16, j, 0.2)
    M.fx_(S.whoosh(1.2, 2000, 300), B[5] + 0.1, -14)
    M.fx_(S.impact(0.4), B[6] + 0.9, -14); squelch(B[6] + 1.4, -14, 22, 0.4)
    for j in range(4):
        M.fx_(M.tick(), B[7] + 0.4 + j * DUR[7] * 0.2, -14)
    M.fx_(M.noise(DUR[8], 100, 800, 31, 0.6, 0.6), B[8], -24)
    for j in range(int(DUR[8] * 3)):
        M.fx_(M.tick(), B[8] + j / 3, -21)
elif name == 'digest':
    M.fx_(S.whoosh(0.7, 300, 1600), -0.75, -14)
    crunch(0.0, -6, 1); squelch(0.08, -12, 2, 0.3)                              # the big bite
    M.fx_(S.whoosh(0.8, 1600, 300), B[1] + 0.3, -13); M.fx_(S.pop_note(48, 0.3), B[1] + 1.0, -12)   # gulp
    gurgle(B[2] + 0.2, DUR[2] - 0.4, -13, 3)
    for j in range(int(DUR[3] / 0.5)):
        squelch(B[3] + 0.2 + j * 0.5, -18, 10 + j, 0.25)
    for j in range(10):
        M.fx_(S.pop_note(84 + j % 4, 0.05), B[4] + 0.2 + j * DUR[4] / 11, -17)
    for j in range(3):
        stretch(B[5] + 0.4 + j * 0.6, 0.5, -20, 120, 90)                            # snores of a lazy lump
    for j in range(int(DUR[6] / 0.5)):
        M.fx_(M.tick(), B[6] + j * 0.5, -15)
    for j in range(int(DUR[7] * 4)):
        M.fx_(M.tick(), B[7] + j / 4, -20)
    sparkle(B[8] + DUR[8] * 0.7, -15)

elif name == 'bored':
    for j in range(int(DUR[0] / 0.9)):
        M.fx_(S.bell(96, 0.4, dec=0.3), B[0] + j * 0.9, -19)                    # radar pings, first one on frame one
    for j in range(int(DUR[1] * 0.6 / 0.3)):
        M.fx_(S.pop_note(81, 0.12), B[1] + DUR[1] * 0.4 + j * 0.3, -15)         # warning beeps
    M.fx_(S.whoosh(0.5, 400, 1800), B[2] + 0.2, -15)
    for j in range(int(DUR[3] / 0.17)):
        M.fx_(M.tick(), B[3] + j * 0.17, -21)                                    # fidget tapping
    stretch(B[3] + 0.2, DUR[3] * 0.6, -18, 520, 140)                             # dopamine drains away
    for j in range(int(DUR[4])):
        M.fx_(M.tick(), B[4] + j, -15)                                           # the clock in the empty room
    for j in range(int(DUR[5] / 1.1) + 1):
        zap(B[5] + j * 1.1, -15)
    for j in range(4):
        M.fx_(S.pop_note(76 + 3 * j, 0.08), B[6] + j * 0.5 + 0.2, -17)          # thought bubbles
    sparkle(B[6] + DUR[6] * 0.55, -16)
    for j in range(7):
        M.fx_(S.pop_note(79 + j, 0.07), B[7] + 0.1 + j * DUR[7] * 0.7 / 6, -16)  # ideas pop in

elif name == 'ocean':
    def slurp(t, dur, db=-20, rate=6.0, seed=3):
        n = int(dur * SR); tt = np.arange(n) / SR
        x = S.bp(np.random.default_rng(seed).standard_normal(n), 500, 2600)
        am = (0.5 + 0.5 * np.sin(2 * np.pi * rate * tt + np.sin(2 * np.pi * 1.3 * tt))) ** 2
        M.fx_(S.norm(x * am) * env(n, 0.05, 0.15), t, db)

    def gulp(t, db=-18):
        M.fx_(S.pop_note(45, 0.22), t, db); M.fx_(S.pop_note(52, 0.12), t + 0.06, db - 4)

    slurp(0.0, DUR[0] - 0.1, -21)                                               # straw sucking from frame one
    gulp(1.1); gulp(2.2)
    gulp(B[1] + 0.1, -16)
    for q in range(14):
        M.fx_(S.pop_note(96 + q % 4, 0.03), B[1] + 0.3 + q * 0.12, -23)        # salt grains landing
    stretch(B[2] + 0.5, DUR[2] * 0.65, -21, 420, 160)                            # cells squeezing down
    for q in range(10):
        M.fx_(S.pop_note(84 + (q % 3) * 3, 0.05), B[2] + 0.5 + q * 0.4, -21)    # water drips leaving
    stretch(B[3] + 0.1, DUR[3] * 0.55, -21, 200, 520)                            # meters rising
    zap(B[3] + DUR[3] * 0.6, -19)                                                # can't keep up
    air(B[4] + 0.2, DUR[4] * 0.7, -24, 300, 1500)                                # pouring out
    for q in range(6):
        M.fx_(S.pop_note(80 + q, 0.05), B[4] + 0.4 + q * 0.4, -22)
    slurp(B[5], DUR[5] * 0.5, -24, rate=4.0, seed=5)
    M.heartbeat(B[5] + 0.3, B[5] + DUR[5] - 0.2, 70, 125, -23)                  # body struggling
    M.fx_(S.whoosh(0.9, 2400, 300), B[6] - 0.1, -17)                             # zoom out to the planet
    for q in range(12):
        M.fx_(M.tick(), B[6] + 0.2 + q * DUR[6] * 0.5 / 12, -22)
    for q in range(int(DUR[7] / 0.12)):
        M.fx_(M.tick(), B[7] + q * 0.12, -29)                                    # time-lapse clock
    splash(B[8] + 0.15, -16, 4)                                                  # flush
    for q in range(6):
        M.fx_(S.pop_note(88 + (q % 2) * 2, 0.04), B[8] + 0.6 + q * 0.45, -22)  # rain drops

elif name == 'scared':
    M.fx_(S.whoosh(0.35, 3200, 300), -0.25, -18)                                # ghost lunging out
    M.fx_(S.bell(84, 0.9, dec=0.4), 0.0, -18, -0.2); M.fx_(S.bell(85, 0.9, dec=0.4), 0.0, -18, 0.2)   # the jump-scare stab
    M.fx_(S.pop_note(38, 0.25), 0.02, -15)
    M.heartbeat(0.3, B[1] - 0.1, 120, 130, -21)
    for q in range(int((DUR[1] - 0.6) / 0.32)):
        M.fx_(S.pop_note(88 if q % 2 else 84, 0.12), B[1] + 0.6 + q * 0.32, -24)   # the alarm
    zap(B[2] + 0.1, -21)
    air(B[2] + 0.8, DUR[2] * 0.7, -26, 1500, 6000)                              # adrenaline pouring
    for q in range(10):
        M.fx_(S.pop_note(86 + q % 3, 0.04), B[2] + 0.9 + q * 0.32, -23)
    M.heartbeat(B[3], B[3] + DUR[3], 105, 125, -20)
    stretch(B[3] + 1.4, 0.6, -23, 200, 420)                                      # pupils opening
    stretch(B[3] + 2.6, 0.7, -23, 150, 300)                                      # muscle pumping up
    gurgle(B[4] + 0.1, DUR[4] * 0.5, -21, 7)
    M.fx_(S.pop_note(40, 0.2), B[4] + 0.45, -17)                                 # STOP
    splash(B[4] + DUR[4] * 0.62, -19, 3)                                         # the toilet, later
    M.heartbeat(B[5], B[5] + DUR[5], 120, 175, -19)                              # adrenaline climbing
    for q in range(int(DUR[6] / 0.45)):
        M.fx_(S.pop_note(96, 0.06), B[6] + q * 0.45 + (0.12 * np.sin(q * 3) if q > 3 else 0), -22)   # monitor beeps going wild
    air(B[6] + 0.2, DUR[6] * 0.6, -27, 3000, 9000)                               # calcium fizz
    for q in range(int(DUR[7] / 0.35)):
        M.fx_(S.pop_note(90 if q % 2 else 86, 0.14), B[7] + q * 0.35, -25)      # police siren
        M.fx_(M.tick(), B[7] + q * 0.35 + 0.17, -24)                             # running feet
    crunch(B[8] + 1.2, -17, 5); M.fx_(S.pop_note(36, 0.3), B[8] + 1.2, -16)      # prison bars slam
    M.fx_(S.bell(60, 1.0, dec=0.5), B[8] + 1.22, -20)

elif name == 'spider':
    def skitter(t, dur, db=-25, rate=14.0, seed=7):
        """Tiny leg taps: a spider walking."""
        g = np.random.default_rng(seed); k = 0
        while k / rate < dur:
            M.fx_(S.pop_note(int(g.integers(97, 101)), 0.02), t + k / rate + g.uniform(0, 0.02), db + g.uniform(-3, 0))
            k += 1

    def snore(t, dur=1.2, db=-22):
        n = int(dur * SR); tt = np.arange(n) / SR
        x = S.bp(np.random.default_rng(int(t * 10)).standard_normal(n), 80, 700) * (0.6 + 0.4 * np.sin(2 * np.pi * 38 * tt))
        M.fx_(S.norm(x) * np.sin(np.pi * tt / dur) ** 2, t, db)

    skitter(0.0, DUR[0] - 0.1, -25)                                              # spider walking on frame one
    skitter(B[9] + 0.1, DUR[9] - 0.1, -25, seed=8)                               # and in the run-up to the loop
    snore(0.6, 1.3, -24); snore(B[9] + 0.3, 1.2, -25)
    for q in range(8):
        M.fx_(S.pop_note(70 + (q % 3) * 3, 0.06), B[1] + q * DUR[1] * 0.75 / 8 + 0.2, -22)   # spiders plopping in
    M.fx_(M.rumble(DUR[2] - 0.2), B[2] + 0.1, -22)                               # the mountain shaking
    M.heartbeat(B[3] + 0.1, B[3] + DUR[3] - 0.1, 72, 72, -23)
    snore(B[3] + DUR[3] * 0.5, DUR[3] * 0.45, -22)
    for q in range(5):
        M.fx_(S.whoosh(0.5, 200, 700), B[4] + q * DUR[4] / 5, -25)               # waves rolling in
    zap(B[4] + DUR[4] * 0.5, -21)                                                # danger
    M.fx_(S.whoosh(0.9, 600, 3200), B[5] + DUR[5] * 0.2, -19)                    # the breath blast
    for q in range(12):
        M.fx_(M.tick(), B[6] + 0.1 + q * DUR[6] * 0.92 / 12, -24)                # months flipping
    skitter(B[6] + DUR[6] * 0.12 * 0.92, DUR[6] * 0.28, -26, seed=9)
    skitter(B[6] + DUR[6] * 0.55 * 0.92, DUR[6] * 0.3, -26, seed=10)
    for q in range(5):
        M.fx_(S.pop_note(86 + q, 0.04), B[7] + DUR[7] * (0.15 + 0.07 * q), -23)  # question marks
    M.fx_(S.impact(0.4), B[7] + DUR[7] * 0.6, -19)                               # the stamp
    skitter(B[8] + DUR[8] * 0.3, DUR[8] * 0.65, -25, seed=11)                    # walking off

elif name == 'sneeze':
    END = B[-1] + DUR[-1]
    stretch(B[9] + 0.3, DUR[9] - 0.9, -23, 300, 700)                             # the "ahh" building before the loop
    M.fx_(S.impact(0.3), END - 0.12, -21)                                        # hand slaps onto his nose
    M.fx_(M.noise(DUR[0] - 0.2, 150, 900, 3, 0.2, 0.3), 0.05, -27)              # muffled strain on frame one
    for q in range(10):
        M.fx_(S.pop_note(95 + q % 4, 0.03), B[1] + 0.3 + q * 0.25, -25)         # dust tickle
    sparkle(B[1] + DUR[1] * 0.45, -23)
    zap(B[2] + 0.1, -21); zap(B[2] + DUR[2] * 0.3, -22)                          # nerve signal
    M.fx_(S.impact(0.4), B[2] + DUR[2] * 0.5, -20)                               # chest clamps
    M.fx_(M.noise(0.8, 1500, 9000, 4, 0.01, 0.6), B[3] + 0.05, -17)             # ACHOO spray
    for q in range(8):
        M.fx_(S.pop_note(90 + q % 3, 0.03), B[3] + 0.6 + q * 0.18, -26)
    stretch(B[4] + 0.2, DUR[4] * 0.8, -23, 160, 320)                             # pressure building
    for q in range(5):
        M.fx_(S.whoosh(0.35, 400, 1800), B[4] + 0.3 + q * 0.6, -26)
    for q in range(4):
        M.fx_(S.whoosh(0.4, 300, 2200), B[5] + 0.1 + q * DUR[5] / 4, -24)        # air ramming up
    stretch(B[6] + DUR[6] * 0.15, DUR[6] * 0.5, -22, 200, 800)                   # needle swinging
    crunch(B[7] + 0.2, -20)                                                      # the tear
    for q in range(7):
        M.fx_(M.tick(), B[7] + DUR[7] * 0.55 + q * DUR[7] * 0.45 * 0.8 / 7, -24)  # days ticking by
    stretch(B[8] + 0.1, DUR[8] * 0.35, -23, 300, 900)
    pop(B[8] + DUR[8] * 0.45, 76, -19)                                           # eardrum pop

elif name == 'ice':
    END = B[-1] + DUR[-1]
    for q in range(5):
        M.fx_(S.pop_note(60 + q % 2, 0.05), B[9] + 0.1 + q * 0.32, -26)          # footsteps on the ice
    crunch(B[9] + DUR[9] - 0.95, -27); crunch(END - 0.35, -24)                   # creak, then CRACK
    splash(0.05, -21, 4)                                                         # the plunge on frame one
    M.fx_(M.noise(1.2, 120, 900, 5, 0.05, 0.6), 0.1, -28)                       # water churning
    M.fx_(M.noise(0.5, 600, 5000, 6, 0.02, 0.3), B[1] + DUR[1] * 0.4, -23)      # the gasp
    for q in range(4):
        M.fx_(S.pop_note(78 + q, 0.05), B[2] + DUR[2] * 0.3 + q * 0.45, -23)    # water gurgling in
    for q in range(int(DUR[3] / 0.25)):
        M.fx_(M.tick(), B[3] + q * 0.25, -26)                                    # stopwatch
    for q in range(10):
        M.fx_(M.tick(), B[4] + q * DUR[4] * 0.85 / 10, -24)                      # minutes counting up
    stretch(B[5] + 0.1, DUR[5] * 0.55, -26, 220, 660)                            # clock spinning to an hour
    for q in range(6):
        splash(B[6] + 0.3 + q * 0.4, -27, 2)                                     # kicking
    M.fx_(S.whoosh(0.8, 300, 1400), B[6] + DUR[6] * 0.5, -22)                    # sliding out
    for q in range(3):
        M.fx_(S.whoosh(0.4, 500, 1500), B[7] + 0.2 + q * 0.8, -25)               # rolling
    for q in range(3):
        pop(B[8] + DUR[8] * (0.35 + 0.2 * q), 80 + q * 3, -20)                  # the three cards

elif name == 'nosleep':
    END = B[-1] + DUR[-1]
    stretch(B[9] + 0.2, DUR[9] - 0.7, -26, 300, 160)                             # nodding off
    M.fx_(S.impact(0.3), END - 0.25, -22); boing(END - 0.22, -24)                # the jolt awake
    for q in range(int(DUR[0] / 0.12)):
        M.fx_(M.tick(), q * 0.12, -29)                                           # fast clock ticking
    stretch(B[1] + 0.4, DUR[1] * 0.7, -24, 500, 160)                             # brain winding down
    for q in range(4):
        sparkle(B[2] + 0.4 + q * DUR[2] / 4, -25)                                # things that aren't there
    for q in range(3):
        t0 = B[3] + 0.455 + q * 1.3
        M.fx_(S.whoosh(0.3, 1200, 200), t0, -24); M.fx_(S.impact(0.2), t0 + 0.39, -25)   # blink out, snap back
    for q in range(29):
        M.fx_(M.tick(), B[4] + q * DUR[4] * 0.8 / 29, -26)                       # 30-second timer
    stretch(B[5] + 0.3, DUR[5] * 0.8, -25, 260, 200)                             # the wobble
    for q in range(11):
        M.fx_(S.pop_note(84 + q % 4, 0.04), B[7] + q * DUR[7] * 0.55 / 11, -23) # calendar flipping
    M.fx_(M.noise(DUR[8] * 0.6, 100, 600, 7, 0.4, 0.6), B[8] + 0.3, -29)        # snoring breath

elif name == 'lightning':
    END = B[-1] + DUR[-1]
    M.fx_(M.noise(DUR[9], 2000, 9000, 9, 0.3, 0.1), B[9], -30)                  # rain before the loop
    M.fx_(M.noise(DUR[0], 2000, 9000, 10, 0.05, 0.4), 0.0, -30)                 # rain on frame one
    M.fx_(M.rumble(1.6, f=38), B[9] + 0.6, -25)                                  # far-off thunder
    M.fx_(S.impact(0.5), END - 0.32, -21)                                        # the strike (just before frame one)
    M.fx_(M.rumble(2.0, f=32, seed=5), 0.05, -21)                                # the thunder crack rolling on
    for q in range(8):
        zap(0.2 + q * 0.22, -26)                                                 # crackles around him
    M.fx_(M.noise(DUR[1] - 0.2, 600, 6000, 11, 0.2, 0.3), B[1] + 0.1, -26)      # the bolt sizzling
    stretch(B[1] + 0.2, DUR[1] * 0.7, -24, 200, 900)                             # the counter climbing
    stretch(B[2] + 0.2, DUR[2] * 0.6, -25, 300, 700)
    for q in range(6):
        zap(B[3] + 0.2 + q * 0.3, -24)                                           # current racing through
    boing(B[4] + 0.1, -22)
    for q in range(2):
        M.fx_(S.whoosh(0.5, 800, 2400), B[4] + 0.4 + q * 0.2, -24)              # shoes flying
    M.heartbeat(B[5] + 0.1, B[5] + DUR[5] * 0.45, 72, 72, -23)
    zap(B[5] + DUR[5] * 0.45, -20)
    for q in range(9):
        pop(B[6] + DUR[6] * (0.35 + 0.05 * q), 84 + q % 3, -24)                  # thumbs popping up
    stretch(B[7] + 0.2, DUR[7] * 0.6, -25, 250, 600)                             # the fern spreading
    for q in range(3):
        M.fx_(M.tick(), B[8] + DUR[8] * (0.4 + 0.18 * q), -24)                   # days going by

elif name == 'knuckles':
    END = B[-1] + DUR[-1]

    def crack_(t, db=-21):
        M.fx_(S.pop_note(88, 0.03), t, db); M.fx_(M.tick(), t + 0.01, db - 2)
    t = END - 0.15
    while t < END:
        crack_(t); t += 0.32
    t = 0.17
    while t < DUR[0]:
        crack_(t); t += 0.32                                                     # the hand popping from frame one
    zap(B[1] + 0.3, -26)
    for q in range(4):
        M.fx_(S.pop_note(80 + q, 0.05), B[2] + 0.4 + q * 0.6, -26)              # fluid sloshing
    stretch(B[3] + 0.1, DUR[3] * 0.55, -24, 200, 500)                            # pulling apart
    pop(B[3] + DUR[3] * 0.6, 82, -19)                                            # the bubble pop
    for q in range(10):
        M.fx_(M.tick(), B[4] + q * DUR[4] * 0.85 / 10, -26)                      # timer
    sparkle(B[5] + 0.4, -24)                                                     # the doctor's idea
    for q in range(int(DUR[6] / 1.28) + 1):
        for j in range(4):
            if q * 1.28 + j * 0.32 < DUR[6]:
                crack_(B[6] + q * 1.28 + j * 0.32, -24)
    for q in range(16):
        M.fx_(M.tick(), B[7] + q * DUR[7] * 0.5 / 16, -25)                       # counter running
    for q in range(5):
        sparkle(B[8] + 0.3 + q * 0.5, -24)                                       # confetti

elif name == 'pepper':
    END = B[-1] + DUR[-1]
    stretch(B[9] + 0.3, DUR[9] - 0.9, -27, 300, 420)                             # lifting the pepper
    crunch(END - 0.3, -22)                                                       # the bite
    M.fx_(M.noise(DUR[0] - 0.1, 400, 3000, 12, 0.1, 0.4), 0.05, -26)            # flames whooshing
    for q in range(3):
        M.fx_(S.whoosh(0.5, 600, 2400), 0.2 + q * 0.8, -25)
    stretch(B[1] + 0.3, DUR[1] * 0.6, -24, 200, 900)                             # the heat bar climbing
    for q in range(8):
        M.fx_(S.pop_note(86 + q % 4, 0.04), B[2] + 0.2 + q * 0.4, -26)          # capsaicin drops
    for q in range(2):
        M.fx_(M.tick(), B[3] + DUR[3] * 0.4 + q * 0.05, -22)                     # sensors clicking on
    zap(B[3] + DUR[3] * 0.45, -23)
    for q in range(5):
        M.fx_(S.pop_note(78 + q, 0.05), B[4] + 0.3 + q * 0.7, -26)               # sweat drips
    M.fx_(M.noise(0.6, 300, 2000, 13, 0.05, 0.3), B[5] + 0.2, -27)               # water pour
    zap(B[5] + DUR[5] * 0.4, -23)                                                # NOPE
    M.fx_(M.noise(0.6, 200, 1500, 14, 0.05, 0.3), B[6] + 0.2, -27)               # milk glug
    sparkle(B[6] + DUR[6] * 0.35, -23)
    stretch(B[7] + 0.2, DUR[7] * 0.55, -23, 500, 180)                            # arteries squeezing
    for q in range(4):
        zap(B[7] + DUR[7] * 0.45 + q * 0.4, -25)
    stretch(B[8] + 0.2, DUR[8] * 0.6, -25, 200, 500)                             # opening back up

elif name == 'bat':
    END = B[-1] + DUR[-1]

    def flaps(t0, dur, db=-25, rate=8.0):
        k = 0
        while k / rate < dur:
            M.fx_(S.whoosh(0.09, 300, 1400), t0 + k / rate, db); k += 1
    flaps(B[9] + 0.2, DUR[9] - 0.55, -26)                                         # wings beating in
    M.fx_(S.pop_note(62, 0.06), END - 0.35, -23)                                 # soft landing
    flaps(0.0, 0.5, -27, 10.0)
    M.fx_(M.noise(DUR[0], 100, 500, 15, 0.3, 0.3), 0.0, -31)                    # him snoring
    stretch(B[1] + 0.2, DUR[1] * 0.7, -26, 600, 1400)                            # heat-vision hum
    flaps(B[1] + 0.3, DUR[1] * 0.7, -28)
    for q in range(6):
        M.fx_(M.tick(), B[2] + 0.3 + q * 0.12, -27)                              # hairs snipped
    sparkle(B[2] + DUR[2] * 0.6, -24)                                            # teeth glint
    for q in range(6):
        M.fx_(S.pop_note(88 + q % 3, 0.04), B[3] + DUR[3] * 0.3 + q * 0.35, -26)  # draculin drops
    for q in range(int(DUR[4] / 0.2)):
        M.fx_(S.pop_note(92, 0.025), B[4] + 0.1 + q * 0.2, -28)                  # lap lap lap
    stretch(B[5] + 0.2, DUR[5] * 0.7, -24, 180, 420)                             # swelling up
    for q in range(2):
        M.fx_(S.whoosh(1.2, 400, 200), B[6] + q * DUR[6] * 0.45, -27)            # nights passing
    for q in range(3):
        M.fx_(S.pop_note(70, 0.06), B[7] + 0.5 + q * 0.6, -25)                   # sharing
    sparkle(B[7] + DUR[7] * 0.7, -26)
    for q in range(3):
        M.fx_(S.pop_note(74, 0.06), B[8] + 0.5 + q * 0.6, -25)
    sparkle(B[8] + DUR[8] * 0.7, -26)

elif name == 'water':
    END = B[-1] + DUR[-1]

    def glug(t, db=-22):
        M.fx_(S.pop_note(48, 0.12), t, db); M.fx_(S.pop_note(55, 0.08), t + 0.05, db - 4)
    M.fx_(S.whoosh(0.4, 300, 1200), B[9] + DUR[9] - 0.9, -25)                   # swinging the jug up
    t = END - 0.3
    while t < END:
        glug(t); t += 0.28
    t = 0.0
    while t < DUR[0] - 0.1:
        glug(t + 0.02); t += 0.28                                                # glug glug glug from frame one
    for q in range(10):
        M.fx_(S.pop_note(80 + q % 3, 0.04), B[1] + 0.2 + q * 0.3, -27)          # water pouring in
    M.fx_(S.pop_note(86, 0.05), B[1] + DUR[1] * 0.6, -24)                       # the trickle out
    M.fx_(M.noise(DUR[2] - 0.2, 300, 2500, 16, 0.3, 0.3), B[2] + 0.1, -28)      # flood rush
    for q in range(8):
        M.fx_(M.tick(), B[3] + 0.3 + q * 0.3, -27)                               # salt spreading
    stretch(B[4] + 0.2, DUR[4] * 0.75, -24, 180, 380)                            # cells ballooning
    for q in range(4):
        M.fx_(S.pop_note(70 + q * 3, 0.06), B[5] + DUR[5] * (0.1 + 0.18 * q), -24)  # symptoms popping up
    stretch(B[6] + 0.2, DUR[6] * 0.6, -23, 160, 300)                             # brain pressing out
    M.heartbeat(B[7] + 0.1, B[7] + DUR[7] - 0.1, 90, 120, -25)                   # alarm pulse
    for q in range(int(DUR[8] / 0.25)):
        M.fx_(S.pop_note(60, 0.03), B[8] + q * 0.25, -29)                        # footsteps

elif name == 'contacts':
    END = B[-1] + DUR[-1]
    for q in range(4):
        M.fx_(M.tick(), B[9] + 0.2 + q * 0.5, -28)                               # phone scroll taps
    stretch(END - 0.6, 0.5, -27, 400, 200)                                       # eyes getting heavy
    M.fx_(M.noise(DUR[0], 100, 500, 17, 0.4, 0.3), 0.1, -31)                    # breathing asleep
    sparkle(0.15, -26)                                                           # lens glint
    for q in range(6):
        M.fx_(S.pop_note(86 + q % 3, 0.04), B[1] + 0.3 + q * 0.5, -27)          # oxygen bubbles
    M.fx_(S.whoosh(0.6, 900, 300), B[2] + 0.1, -25)                              # the lid closing
    for q in range(4):
        M.fx_(S.pop_note(78, 0.04), B[2] + DUR[2] * 0.4 + q * 0.5, -27)         # bubbles bouncing off
    for q in range(6):
        squelch(B[3] + 0.3 + q * 0.5, -27, seed=q, dur=0.2)                      # germs creeping
    for q in range(8):
        M.fx_(S.pop_note(70 + q, 0.04), B[4] + q * DUR[4] * 0.7 / 8, -25)       # germs piling up
    stretch(B[5] + 0.1, DUR[5] * 0.9, -25, 120, 90)                              # creepy low drone
    squelch(B[6] + 0.3, -23, seed=7, dur=0.4)
    for q in range(3):
        pop(B[6] + DUR[6] * (0.45 + 0.13 * q), 80 + q * 4, -25)
    for q in range(4):
        zap(B[7] + DUR[7] * 0.2 + q * 0.5, -25)                                  # pain bolts
    M.fx_(S.pop_note(84, 0.05), B[8] + DUR[8] * 0.4, -25); sparkle(B[8] + DUR[8] * 0.7, -25)

elif name == 'lava':
    END = B[-1] + DUR[-1]
    M.fx_(M.rumble(DUR[9], f=34, seed=9), B[9], -29)                             # the volcano rumbling at the rim
    crunch(END - 1.05, -24)                                                      # his foot slips
    M.fx_(S.whoosh(0.5, 300, 2600), END - 0.55, -22)                             # the camera whips down
    for b, db in ((0, -26), (1, -25), (2, -24), (3, -23), (4, -23)):            # wind roar building all the way down
        M.fx_(M.noise(DUR[b], 300, 4000, 21 + b, 0.05, 0.05), B[b], db - 3)
    M.fx_(M.noise(0.6, 300, 4000, 40, 0.3, 0.05), END - 0.6, -29)
    for b in (1, 2, 3, 4):
        stretch(B[b] + 0.1, DUR[b] * 0.8, -28 + b, 200 + 60 * b, 260 + 80 * b)  # heat rising in pitch
    M.heartbeat(B[3], B[4] + DUR[4], 90, 150, -26)
    for q in range(6):
        M.fx_(M.tick(), B[5] + 0.2 + q * 0.5, -25)                               # slow-mo stopwatch
    stretch(B[5] + 0.1, DUR[5] * 0.9, -27, 300, 120)
    M.fx_(S.impact(0.6), B[6] + 0.3, -18); splash(B[6] + 0.33, -24, 3)          # SMACK
    for q in range(5):
        crunch(B[6] + 1.4 + q * 0.24, -24)                                       # bones cracking on the x-ray
    M.fx_(M.noise(DUR[7] - 0.2, 400, 5000, 30, 0.4, 0.3), B[7] + 0.1, -25)      # fire roar
    M.fx_(S.whoosh(0.5, 2600, 300), B[8] + DUR[8] * 0.30, -24)                   # whip down after the bag
    M.fx_(S.whoosh(1.4, 1600, 300), B[8] + DUR[8] * 0.35, -27)
    M.fx_(S.impact(0.4), B[8] + DUR[8] * 0.63, -21); splash(B[8] + DUR[8] * 0.65, -24, 3)

elif name == 'quicksand':
    from studio.sfx import foley as F
    def fol(nm, **kw):
        y = np.asarray(F.Track.make(nm, **kw), float)
        return y
    def bed(nm, dur, **kw):
        y = np.asarray(F.REG[nm]['fn'](dur, **kw), float); r = np.sqrt(np.mean(y ** 2))
        return y * (0.05 / r) if r > 0 else y
    def suck(t, db=-20, seed=0, dur=0.5):                     # wet mud letting go / taking hold
        squelch(t, db, seed, dur); gurgle(t + 0.05, dur * 0.8, db - 6, seed + 1)
    END = B[-1] + DUR[-1]
    M.fx_(bed('waves', END + 1.0), 0.0, -27)                   # the sea all the way through (the mix wraps, so it loops)
    M.fx_(bed('wind', END + 1.0), 0.0, -33)
    for j, tt in enumerate((0.15, 1.1, 2.2)):                  # 0: sinking, the sand sucking at him
        suck(tt, -21 + j, seed=j, dur=0.55)
    for j in range(9):                                         # 1: kicking and thrashing
        suck(B[1] + 0.3 + j * 0.38, -19 - (j % 3), seed=10 + j, dur=0.4)
    gurgle(B[1] + 0.4, DUR[1] - 0.6, -24, 3)
    stretch(B[2] + 0.4, DUR[2] * 0.7, -27, 160, 90)            # 2: the sand packing in, a low tightening groan
    crunch(B[2] + DUR[2] * 0.5, -26, 4)
    M.fx_(S.pop_note(76, 0.25), B[3] + 1.0, -24)               # 3: good news, a light pop
    for j in range(3):                                         # 4: arrows push up
        stretch(B[4] + 0.4 + j * 0.15, 0.6, -27, 220 + 60 * j, 520 + 80 * j)
    for j in range(3):                                         # 5: heave, heave, heave
        suck(B[5] + 0.5 + j * 0.45, -20, seed=30 + j, dur=0.45)
    M.fx_(fol('creak'), B[5] + DUR[5] * 0.62, -22)            # 5: the car's springs creak as the rear comes up
    M.fx_(fol('thud'), B[5] + DUR[5] * 0.95, -24)
    M.fx_(bed('waves', DUR[6] + 0.6), B[6], -21)               # 6: the tide rolling in, louder
    M.fx_(fol('splash'), B[6] + DUR[6] * 0.7, -27)
    gurgle(B[7] + 0.5, DUR[7] - 0.8, -26, 7)                   # 7: water seeping in
    for j in range(int(DUR[7] / 0.3)):
        M.fx_(S.pop_note(84 + (j * 5) % 9, 0.06), B[7] + 0.4 + j * 0.3, -29)
    suck(B[8] + 0.3, -20, seed=50, dur=0.9)                    # 8: leaning back, then sculling out
    for j in range(4):
        suck(B[8] + 1.5 + j * 0.5, -25, seed=60 + j, dur=0.35)
    walk_t = B[9] + 0.1
    for j in range(4):                                         # 9: wet footsteps, then the plunge
        M.fx_(fol('step', surface='dirt'), walk_t + j * 0.5, -26)
    suck(END - 0.6, -17, seed=70, dur=0.7)
    M.fx_(S.whoosh(0.4, 600, 2400), END - 0.75, -24)

elif name == 'avalanche':
    from studio.sfx import foley as F
    def fol(nm, **kw):
        return np.asarray(F.Track.make(nm, **kw), float)
    def bed(nm, dur, **kw):
        y = np.asarray(F.REG[nm]['fn'](dur, **kw), float); r = np.sqrt(np.mean(y ** 2))
        return y * (0.05 / r) if r > 0 else y
    def carve(t, dur, db):                                     # board edge hissing through snow
        M.fx_(M.noise(dur, 1500, 7000, int(t * 10) + 3, 0.15, 0.2), t, db)
    def roar(t, dur, db, seed=0, lo=60, hi=900):               # the slide: low churning roar
        M.fx_(M.noise(dur, lo, hi, 40 + seed, 0.6, 0.6), t, db)
    END = B[-1] + DUR[-1]
    T_CRACK, T_REL = 0.95, 1.9
    M.fx_(bed('wind', END + 1.0), 0.0, -32)                    # mountain wind all the way (the mix wraps, so it loops)
    carve(0.0, 1.3, -27); carve(B[9], DUR[9] + 0.05, -27)      # 0 / 9: cruising across the slope (seamless through the loop)
    M.fx_(fol('boom'), T_CRACK, -19); M.fx_(fol('thud'), T_CRACK, -20)          # WHUMPF: the slab settles and cracks
    for j in range(7):                                         # the crack zips across the slope
        M.fx_(fol('ice_crack'), T_CRACK + 0.04 + j * 0.09, -24 - j * 0.8)
    M.fx_(M.rumble(B[1] - T_REL + 0.2, f=38, seed=5), T_REL, -27)               # it starts to move
    roar(B[1], DUR[1], -24, 1)                                 # 1: the slab breaking up and running
    M.fx_(M.rumble(DUR[1], f=32, seed=6), B[1], -22)
    for j in range(8):
        crunch(B[1] + 0.3 + j * 0.62, -27 - (j % 3), seed=20 + j)
    M.fx_(fol('thunder'), B[1] + DUR[1] * 0.45, -26)
    carve(B[2], DUR[2], -20)                                   # 2: riding hard for the edge, the roar right behind
    roar(B[2], DUR[2], -22, 2)
    M.heartbeat(B[2], B[3] + 0.6, 110, 150, -25)
    M.fx_(fol('thud'), B[3] + 0.5, -16); M.fx_(S.impact(0.6), B[3] + 0.5, -18)  # 3: it hits him
    M.fx_(bed('blizzard', DUR[3] + 0.3), B[3] + 0.3, -21)
    roar(B[3], DUR[3], -21, 3, 40, 600)
    for j in range(int(DUR[3] / 0.42)):                        #    swim strokes through the churn
        M.fx_(S.whoosh(0.3, 400, 1500), B[3] + 0.9 + j * 0.42, -26)
    roar(B[4], DUR[4] * 0.6, -25, 4, 40, 400)                  # 4: slowing, settling
    for j in range(5):
        crunch(B[4] + 0.2 + j * 0.25 * (1 + j * 0.3), -24 - j, seed=40 + j)
    crunch(B[4] + 1.1, -19, seed=48); crunch(B[4] + 1.18, -22, seed=49)      #    the hand punches through
    M.fx_(M.noise(DUR[5] - 0.2, 200, 1400, 50, 0.4, 0.3), B[5] + 0.1, -30)  # 5: muffled breathing in the pocket
    M.fx_(fol('thud'), B[6] + 0.05, -17); crunch(B[6] + 0.08, -18, seed=60)  # 6: it sets: one hard thud, then nothing
    stretch(B[6] + 0.3, DUR[6] * 0.8, -29, 90, 70)
    M.shape(B[6] + 0.1, B[6] + DUR[6], -5, 0.3)                # the world goes quiet
    M.fx_(S.pop_note(86, 0.07), B[7] + 0.55, -24)              # 7: the spit drop
    M.fx_(S.pop_note(42, 0.35), B[7] + 2.35, -20); M.fx_(S.pop_note(37, 0.4), B[7] + 2.5, -21)   # "myth": a flat buzzer
    stretch(B[7] + DUR[7] - 1.8, 1.4, -28, 120, 95)            #    he strains; nothing moves
    for j in range(4):                                         # 8: the friend runs in, then digs
        M.fx_(fol('step', surface='snow'), B[8] + 0.05 + j * 0.3, -22)
    dig0 = B[8] + 1.45
    for j in range(int((DUR[8] - 2.6) * 2.3)):
        crunch(dig0 + j / 2.3, -19 - (j % 2) * 2, seed=80 + j); M.fx_(S.whoosh(0.2, 900, 2800), dig0 + j / 2.3 + 0.18, -27)
    M.fx_(M.noise(0.6, 300, 2500, 90, 0.05, 0.3), B[8] + DUR[8] - 0.85, -19)   #    his first breath of air
    M.fx_(S.whoosh(0.4, 600, 2400), END - 0.5, -26)

elif name == 'mold':
    from studio.sfx import foley as F
    def fol(nm, **kw):
        return np.asarray(F.Track.make(nm, **kw), float)
    END = B[-1] + DUR[-1]
    crunch(0.95, -16, seed=1); crunch(1.05, -20, seed=2)                    # 0: the bite
    for j in range(5):
        crunch(1.35 + j * 0.22, -25 - j, seed=3 + j)                         #    chewing
    for j in range(4):                                                      # 1: the threads creeping out
        stretch(B[1] + 1.3 + j * 0.55, 0.7, -27, 300 + 60 * j, 520 + 70 * j)
    M.fx_(S.whoosh(0.5, 800, 3000), B[1] + 1.0, -25)
    for j in range(3):                                                      # 2: the knife sawing, the piece sliding off
        M.fx_(M.noise(0.22, 2500, 8000, 10 + j, 0.02, 0.12), B[2] + 0.6 + j * 0.25, -24)
    M.fx_(fol('thud'), B[2] + 0.6, -27); M.fx_(S.whoosh(0.4, 500, 1800), B[2] + 1.45, -26)
    M.fx_(S.pop_note(42, 0.35), B[2] + 2.4, -22)                           #    "nope" buzz
    M.fx_(S.whoosh(0.4, 300, 2600), B[3] + 0.05, -22)                       # 3: x-ray on; acid fizz and bubbles
    M.fx_(M.noise(DUR[3] - 0.3, 2000, 9000, 20, 0.3, 0.3), B[3] + 0.2, -26)
    gurgle(B[3] + 0.6, DUR[3] - 0.8, -24, 21)
    M.fx_(S.pop_note(79, 0.2), B[4] + 2.6, -22)                             # 4: relief
    gurgle(B[4] + 0.3, 1.6, -26, 23)
    M.fx_(S.whoosh(0.4, 300, 2600), B[5] + 0.05, -22)                       # 5: toxins: an uneasy low drone, rising
    stretch(B[5] + 0.6, DUR[5] - 0.8, -25, 70, 110)
    M.heartbeat(B[5] + 1.5, B[6], 80, 110, -27)
    for j in range(4):                                                      # 6: itch scratches, then the sneeze
        M.fx_(M.noise(0.12, 3000, 9000, 30 + j, 0.01, 0.06), B[6] + 0.8 + j * 0.3, -27)
    M.fx_(M.noise(0.7, 400, 3000, 35, 0.6, 0.05), B[6] + 2.2, -27)          #    the big inhale
    M.fx_(M.noise(0.35, 300, 7000, 36, 0.005, 0.25), B[6] + 2.9, -15)       #    ACHOO
    M.fx_(S.impact(0.3), B[6] + 2.9, -22)
    M.fx_(M.noise(0.8, 300, 2500, 40, 0.3, 0.2), B[7] + 0.6, -25)          # 7: the long sniff
    for j in range(3):
        M.fx_(M.noise(0.18, 200, 3000, 41 + j, 0.01, 0.12), B[7] + 2.3 + j * 0.35, -21)   # coughs
    M.fx_(S.whoosh(0.5, 400, 2000), B[8] + 0.8, -22)                        # 8: the throw
    M.fx_(fol('thud'), B[8] + 1.65, -20); M.fx_(M.tick(), B[8] + 1.15, -22); M.fx_(M.tick(), B[8] + 2.15, -22)   # into the bin, the lid
    M.fx_(S.whoosh(0.4, 600, 2400), END - 0.5, -26)

elif name == 'elevator':
    from studio.sfx import foley as F
    def fol(nm, **kw):
        return np.asarray(F.Track.make(nm, **kw), float)
    END = B[-1] + DUR[-1]
    T_SNAP = END - 0.62                                        # same as elev.js: the cable snaps 0.62 s before the loop
    G_, VMAX, V0 = 9.81, 11.0, 9.81 * 0.62
    def speed(tt):                                            # car speed (m/s), tt = seconds since the snap
        return np.minimum(G_ * tt, VMAX)
    # the rush of air in the shaft: one sound from the snap, folding through the loop to the end of beat 4
    dur = (END - T_SNAP) + B[5] + 0.3; n = int(dur * SR); tt = np.arange(n) / SR
    v = speed(tt); lvl = (v / VMAX) ** 1.3
    x = S.bp(np.random.default_rng(3).standard_normal(n), 250, 2600) * 0.7 + S.lp(np.random.default_rng(4).standard_normal(n), 180) * 2.2
    flutter = 1 + 0.25 * np.sin(2 * np.pi * (3.3 + 0.4 * np.sin(tt * 0.7)) * tt)
    tail = np.clip((dur - tt) / 0.3, 0, 1)
    M.fx_(S.norm(x) * lvl * flutter * tail, T_SNAP, -23)
    # rattling car: steel panels buzzing against the frame while it falls
    rat = (np.random.default_rng(5).random(n) < 0.002 + 0.004 * lvl).astype(float)
    rat = np.convolve(rat, np.exp(-np.arange(300) / 40.0))[:n] * np.sin(2 * np.pi * 1900 * tt)
    M.fx_(S.norm(S.bp(rat, 900, 5000)) * lvl * tail, T_SNAP, -30)
    # each floor whipping past (a soft tick per landing, faster as it falls)
    pos, k = 0.0, 0
    for i in range(1, n, int(SR / 200)):
        pos += speed(tt[i]) / 200
        if pos >= 3.05 * (k + 1) and tt[i] < dur - 0.3:
            M.fx_(S.whoosh(0.09, 1400, 3200), T_SNAP + tt[i], -31 + (2 if B[3] <= (T_SNAP + tt[i]) % END < B[4] else 0)); k += 1
    # the snap (beat 9 -> loop): a cable cracks like a whip, a metal bang, the lights buzz
    M.fx_(fol('whip'), T_SNAP - 0.02, -15); M.fx_(fol('clack'), T_SNAP, -18); M.fx_(S.impact(0.5), T_SNAP + 0.01, -20)
    M.fx_(S.bell(64, 0.7, dec=0.25), T_SNAP + 0.03, -27)          #    the ping of a steel cable letting go
    M.fx_(fol('creak'), T_SNAP - 0.5, -28)
    def buzz(t, dur, db):                                       # fluorescent light buzzing and cutting out
        n2 = int(dur * SR); t2 = np.arange(n2) / SR
        z = np.sign(np.sin(2 * np.pi * 120 * t2)) * 0.4 + np.sin(2 * np.pi * 240 * t2) * 0.3
        gate = (np.sin(t2 * 37 + 3 * np.sin(t2 * 11)) > -0.2).astype(float)
        M.fx_(S.bp(z, 100, 4000) * gate * M.env(n2, 0.02, 0.2), t, db)
    buzz(T_SNAP + 0.02, END - T_SNAP - 0.02 + 1.6, -30)           #    through the loop into the hook
    M.fx_(fol('whip'), 0.55, -24)                                 # 0: the loose cable ends lashing above the car
    M.fx_(fol('chain'), 1.6, -27)
    M.fx_(S.whoosh(0.6, 200, 900), B[1] + 0.3, -26)               # 1: floating: a slow airy swell
    M.fx_(fol('clack'), B[2] + 0.25, -20)                         # 2: a movie clapper
    M.heartbeat(B[2] + 0.6, B[3] + DUR[3], 120, 150, -26)         # 3: heart racing, the floors flying by
    M.fx_(M.rumble(DUR[3], f=40, seed=7), B[3], -24)
    M.fx_(S.whoosh(0.35, 400, 2200), B[4] + 0.3, -21)             # 4: the jump
    M.fx_(S.pop_note(33, 0.4), B[4] + 1.6, -19); M.fx_(fol('thud'), B[4] + 1.6, -24)   #    lights out: a dead clunk
    M.heartbeat(B[4] + 1.9, B[5], 140, 150, -24)
    M.shape(B[4] + 1.6, B[5], -4, 0.1)                            #    the bed drops in the dark
    hum_n = int((DUR[5] + 0.2) * SR); th = np.arange(hum_n) / SR  # 5: calm: the machine room hum, cables counted
    M.fx_(S.lp(np.sin(2 * np.pi * 60 * th) + 0.4 * np.sin(2 * np.pi * 120 * th), 400) * M.env(hum_n, 0.2, 0.3), B[5], -31)
    for i in range(6):
        M.fx_(S.pop_note(72 + [0, 2, 4, 7, 9, 12][i], 0.12), B[5] + DUR[5] * (0.08 + i * 0.05), -24)
    for i in range(5):
        M.fx_(S.pop_note(60 - i * 2, 0.14), B[5] + DUR[5] * (0.52 + i * 0.015), -29)
    M.fx_(S.bell(84, 0.9, dec=0.4), B[5] + DUR[5] * 0.6, -25)     #    the one that holds
    t6 = B[6] + 0.42                                             # 6: the safety brakes bite: a scream of steel, sparks, a hard stop
    sq_n = int(0.55 * SR); tq = np.arange(sq_n) / SR
    sq = np.sin(2 * np.pi * (2600 - 900 * tq / 0.55) * tq + 3 * np.sin(2 * np.pi * 37 * tq)) * 0.6 + S.bp(np.random.default_rng(8).standard_normal(sq_n), 2500, 9000) * 0.8
    M.fx_(S.norm(sq) * M.env(sq_n, 0.01, 0.15), t6 - 0.02, -19)
    for j in range(10):
        M.fx_(M.noise(0.05, 4000, 11000, 60 + j, 0.002, 0.04), t6 + 0.03 * j + 0.02 * (j % 3), -27)   #    sparks crackling
    M.fx_(fol('thud'), t6 + 0.38, -15); M.fx_(S.impact(0.6), t6 + 0.38, -19)
    M.fx_(fol('creak'), t6 + 0.7, -28)
    M.fx_(M.noise(0.7, 300, 2200, 66, 0.15, 0.4), B[6] + DUR[6] - 0.9, -27)   #    a long breath out
    M.fx_(fol('wind', dur=DUR[7] + 0.3), B[7], -31)                 # 7: 1945: wind round the tower, and a long falling whistle
    wn = int((DUR[7] - 0.6) * SR); tw = np.arange(wn) / SR
    fwh = 1800 * np.exp(-tw * 0.32) + 220
    M.fx_(np.sin(2 * np.pi * np.cumsum(fwh) / SR) * M.env(wn, 0.3, 0.6) * 0.6, B[7] + 0.4, -30)
    M.fx_(S.whoosh(0.5, 300, 1800), B[8] + 0.05, -24)              # 8: air squeezed under the car: a rising hiss
    M.fx_(M.noise(DUR[8] * 0.8, 1500, 7000, 70, 0.6, 0.2), B[8] + 0.1, -25)
    for j in range(6):
        M.fx_(fol('chain'), B[8] + 0.3 + j * 0.25, -28 - (j % 2) * 2)   #    cable piling up in coils
    M.fx_(fol('thud'), B[8] + DUR[8] * 0.82, -22)
    M.fx_(S.bell(88, 1.0, dec=0.5), B[9] + 0.1, -24); M.fx_(S.bell(84, 1.2, dec=0.6), B[9] + 0.32, -25)   # 9: the elevator ding

elif name == 'sink':
    from studio.sfx import foley as F
    def fol(nm, **kw):
        return np.asarray(F.Track.make(nm, **kw), float)
    END = B[-1] + DUR[-1]
    def glug(t, db=-24, seed=0):                               # a big bubble breaking the surface / gurgling up
        M.fx_(S.pop_note(40 + seed % 9, 0.12), t, db); M.fx_(M.noise(0.12, 200, 1200, 300 + seed, 0.005, 0.08), t, db - 4)
    def under(t, dur, db):                                    # muffled underwater rumble
        n = int(dur * SR); x = S.lp(np.random.default_rng(int(t * 10) + 7).standard_normal(n), 300) * 3
        M.fx_(S.norm(x) * M.env(n, 0.3, 0.4), t, db)
    # 9: rolling down the ramp: tires on rough concrete, a low engine, then the nose hits the water (folds into frame one)
    n9 = int(DUR[9] * SR); t9 = np.arange(n9) / SR
    eng = S.lp(np.sin(2 * np.pi * 42 * t9) + 0.5 * np.sin(2 * np.pi * 84 * t9) + 0.3 * np.random.default_rng(2).standard_normal(n9), 500)
    M.fx_(S.norm(eng) * M.env(n9, 0.3, 0.1), B[9], -30)
    M.fx_(M.noise(DUR[9], 80, 900, 91, 0.4, 0.1), B[9], -29)
    T_HIT = END - 0.12
    M.fx_(fol('splash'), T_HIT, -14); M.fx_(fol('boom'), T_HIT, -22); M.fx_(S.impact(0.7), T_HIT, -18)
    M.fx_(M.noise(1.8, 300, 6000, 92, 0.01, 1.2), T_HIT, -19)          # spray coming down (runs into beat 0)
    for j in range(6):
        glug(0.6 + j * 0.42, -23 - j, j)                          # 0: water rushing over the hood, the car rocking
    M.fx_(fol('creak'), 1.4, -26)
    M.fx_(fol('waves', dur=DUR[1] + 0.3), B[1], -27)              # 1: floating: lapping water, a slow creak, bubbles
    for j in range(4):
        glug(B[1] + 0.4 + j * 0.55, -26, 10 + j)
    M.fx_(M.tick(), B[2] + 1.0, -21); M.fx_(M.tick(), B[2] + 1.12, -24)   # 2: hand on the door handle: click, click
    M.heartbeat(B[2] + 0.4, B[4], 90, 130, -27)
    M.fx_(fol('creak'), B[3] + 0.6, -23)                          # 3: the door groaning under the water's weight
    stretch(B[3] + 0.4, DUR[3] - 0.6, -26, 70, 55)
    M.fx_(M.rumble(DUR[3], f=36, seed=13), B[3], -26)
    under(B[4], DUR[4] + 0.05, -21)                               # 4: underwater, dark, holding his breath, the door creaking open
    for j in range(7):
        M.fx_(S.pop_note(70 + (j * 5) % 12, 0.05), B[4] + 0.4 + j * 0.6, -28)
    M.fx_(fol('creak'), B[4] + 2.0, -24)
    M.heartbeat(B[4] + 0.2, B[5], 120, 140, -24)
    M.shape(B[4], B[5], -4, 0.1)
    M.fx_(fol('clack'), B[5] + DUR[5] * 0.45, -18)                # 5: the buckle clicks open, the belt zips back
    M.fx_(S.whoosh(0.35, 1500, 4000), B[5] + DUR[5] * 0.55, -24)
    nw = int(1.6 * SR); tw = np.arange(nw) / SR                   # 6: the window motor, then water pouring over the sill
    motor = np.sign(np.sin(2 * np.pi * (140 + 30 * tw) * tw)) * 0.3 + np.sin(2 * np.pi * (280 + 60 * tw) * tw) * 0.5
    M.fx_(S.bp(motor, 120, 2500) * M.env(nw, 0.05, 0.1), B[6] + 0.6, -25)
    M.fx_(M.noise(DUR[6] - 0.8, 400, 5000, 60, 0.4, 0.2), B[6] + 0.9, -22)
    M.fx_(fol('waves', dur=DUR[6] - 0.8), B[6] + 0.9, -27)
    t7 = B[7] + DUR[7] * 0.5                                     # 7: the spring punch snaps, the glass bursts, the lake comes in
    M.fx_(fol('clack'), t7 - 0.03, -17)
    for j in range(12):
        M.fx_(M.noise(0.06, 3000, 12000, 70 + j, 0.002, 0.05), t7 + 0.02 + j * 0.035 + 0.01 * (j % 3), -22 - (j % 4))
        if j % 3 == 0:
            M.fx_(S.bell(96 + j % 5, 0.3, dec=0.15), t7 + 0.03 + j * 0.03, -31)
    M.fx_(M.noise(DUR[7] - DUR[7] * 0.5, 200, 4000, 77, 0.05, 0.2), t7 + 0.05, -20)
    under(B[8], DUR[8], -24)                                      # 8: swimming up and out: strokes, bubbles, then air
    for j in range(int(DUR[8] / 0.9)):
        M.fx_(S.whoosh(0.4, 200, 700), B[8] + 0.2 + j * 0.9, -26)
    for j in range(6):
        M.fx_(S.pop_note(74 + (j * 7) % 12, 0.05), B[8] + 0.3 + j * 0.4, -28)
    M.fx_(M.noise(0.5, 400, 3000, 88, 0.02, 0.3), B[9] - 0.15, -23)          # breaking the surface, a big breath

elif name == 'bleach':
    from studio.sfx import foley as F
    def fol(nm, **kw):
        return np.asarray(F.Track.make(nm, **kw), float)
    END = B[-1] + DUR[-1]
    def spritz(t, db=-21, seed=0):                             # one trigger pull: a click and a hiss of mist
        M.fx_(M.tick(), t, db + 2); M.fx_(M.noise(0.22, 3000, 11000, 400 + seed, 0.005, 0.12), t + 0.01, db)
    def fizzle(t, dur, db, seed=0):                            # fizzing, tiny bubbles popping
        n = int(dur * SR); x = (np.random.default_rng(seed).random(n) < 0.012).astype(float)
        x = np.convolve(x, np.exp(-np.arange(80) / 9.0))[:n] * np.random.default_rng(seed + 1).standard_normal(n)
        M.fx_(S.norm(S.bp(x, 2500, 12000)) * M.env(n, 0.2, 0.3), t, db)
    def cough(t, db=-17, seed=0):
        M.fx_(M.noise(0.16, 250, 3000, 500 + seed, 0.004, 0.12), t, db); M.fx_(S.pop_note(40 + seed % 5, 0.08), t, db - 6)
    # 9 -> 0: lifts the bottle, sprays three times (the first spritz lands right at the loop)
    for j, tt in enumerate([END - 0.3, 0.35, 0.95, 1.55]):
        spritz(tt, -20, j)
    fizzle(0.6, 3.6, -27, 1)                                     # 0: the water starts to fizz, the haze rising
    M.fx_(M.noise(1.2, 300, 2000, 31, 0.3, 0.4), 2.2, -28)        #    he pulls back, a sharp sniff
    cough(3.3, -21, 1)
    fizzle(B[1], DUR[1], -22, 2)                                  # 1: macro: loud fizz and swirl
    M.fx_(S.whoosh(0.6, 300, 1500), B[1] + 0.2, -26)
    for j in range(4):                                            # 2: molecules: soft clicks as they meet, a snap as the Cl jumps
        M.fx_(S.pop_note(76 + j * 3, 0.1), B[2] + 0.3 + j * 0.3, -27)
    M.fx_(S.pop_note(88, 0.15), B[2] + 1.55, -21); M.fx_(S.bell(91, 0.6, dec=0.3), B[2] + 1.6, -27)
    M.fx_(S.whoosh(0.8, 200, 900), B[3] + 0.3, -24)              # 3: a long inhale, gas going down
    M.fx_(M.noise(1.4, 300, 2500, 33, 0.5, 0.4), B[3] + 0.4, -27)
    t = B[4] + 0.15                                               # 4: coughing fits
    for j in range(int(DUR[4] * 1.6)):
        cough(B[4] + 0.15 + j / 1.6, -18 - (j % 2) * 2, 10 + j); cough(B[4] + 0.15 + j / 1.6 + 0.2, -22, 30 + j)
    M.fx_(M.noise(0.9, 300, 2600, 41, 0.15, 0.3), B[5] + 0.4, -24)   # 5: a big sniff ... a shrug
    M.fx_(S.pop_note(79, 0.18), B[5] + 2.0, -25)
    for j in range(5):                                            # 6: the smell signal: soft pings that fade away
        M.fx_(S.pop_note(84, 0.08), B[6] + 0.4 + j * 0.7, -22 - j * 3)
    M.fx_(M.noise(DUR[6] - 0.3, 300, 2200, 45, 0.6, 0.4), B[6] + 0.2, -30)   #    he keeps breathing it in
    M.fx_(M.rumble(DUR[7], f=34, seed=7), B[7], -27)              # 7: lungs filling: a low swell and wet gurgles
    for j in range(6):
        M.fx_(S.pop_note(38 + j % 4, 0.14), B[7] + 0.6 + j * 0.5, -27)
    M.heartbeat(B[7] + 0.4, B[8], 90, 115, -26)
    for j in range(5):                                            # 8: footsteps out, a cough, the phone ringing through
        M.fx_(fol('step'), B[8] + 0.3 + j * 0.53, -25)
    cough(B[8] + 1.2, -21, 60)
    for j in range(3):
        M.fx_(S.bell(83, 0.35, dec=0.2), B[8] + 2.1 + j * 0.5, -28); M.fx_(S.bell(79, 0.35, dec=0.2), B[8] + 2.3 + j * 0.5, -29)

elif name == 'gum3d':
    from studio.sfx import foley as F
    def fol(nm, **kw):
        return np.asarray(F.Track.make(nm, **kw), float)
    END = B[-1] + DUR[-1]
    def chew(t, db=-26, seed=0):                                # a wet chew
        M.fx_(M.noise(0.09, 300, 2500, 600 + seed, 0.005, 0.07), t, db); M.fx_(S.pop_note(50 + seed % 4, 0.05), t, db - 5)
    def gulp(t, db=-17):                                        # the swallow: a low gulp with a little click
        M.fx_(S.pop_note(36, 0.22), t, db); M.fx_(M.noise(0.18, 200, 1200, 77, 0.01, 0.12), t + 0.02, db - 4); M.fx_(M.tick(), t - 0.03, db - 6)
    gulp(END - 0.12)                                             # 9 -> 0: the gulp lands at the loop, then the slide down
    M.fx_(S.whoosh(1.2, 900, 200), 0.1, -24)
    M.fx_(S.pop_note(45, 0.2), B[1] - 0.25, -24)                 #    plop into the stomach
    M.fx_(S.pop_note(55, 0.25), B[1] + 0.3, -26); M.fx_(S.pop_note(52, 0.3), B[1] + 0.6, -27)   # 1: worried belly gurgle
    gurgle(B[1] + 0.9, 1.4, -27, 5)
    M.fx_(M.noise(DUR[2] - 0.3, 2000, 9000, 20, 0.3, 0.3), B[2] + 0.2, -27)    # 2: acid fizz, the color fading
    gurgle(B[2] + 0.4, DUR[2] - 0.6, -25, 21)
    for j in range(8):                                           # 3: acid drops bouncing off rubber: boing
        M.fx_(S.pop_note(70 + (j * 5) % 12, 0.08), B[3] + 0.3 + j * 0.4, -26)
    boing(B[3] + 1.4, -25)
    M.fx_(S.whoosh(DUR[4], 300, 1600), B[4], -24)               # 4: whizzing through the coil
    for j in range(6):
        M.fx_(S.whoosh(0.18, 1200, 2600), B[4] + 0.2 + j * 0.35, -27)
    for j in range(3):                                           # 5: calendar pages flipping, then the flush
        M.fx_(M.noise(0.15, 1500, 6000, 80 + j, 0.005, 0.1), B[5] + DUR[5] * 0.2 * (j + 1), -22)
    M.fx_(M.noise(1.3, 150, 2500, 85, 0.1, 0.6), B[5] + DUR[5] * 0.62, -19); M.fx_(fol('splash'), B[5] + DUR[5] * 0.65, -27)
    M.fx_(M.rumble(DUR[6], f=40, seed=11), B[6], -29)            # 6: inside: a low hum and a slow heartbeat, the scope light
    M.heartbeat(B[6] + 0.2, B[7], 64, 66, -28)
    M.fx_(fol('thud'), B[7] + 0.3, -21); stretch(B[7] + 0.6, DUR[7] - 1.0, -27, 90, 70)   # 7: stuck: a heavy thud, a straining groan
    M.fx_(S.pop_note(42, 0.35), B[8] + DUR[8] * 0.55, -22)      # 8: the "no" buzz on the pack
    M.fx_(S.pop_note(84, 0.12), B[8] + 0.3, -23)
    M.fx_(M.noise(0.12, 2000, 7000, 90, 0.005, 0.08), B[9] + 0.15, -24)   # 9: wrapper crinkle, then chewing
    for j in range(int((DUR[9] - 1.5) * 1.9)):
        chew(B[9] + 0.95 + j / 1.9, -25, j)

elif name == 'diesel':
    from studio.sfx import foley as F
    def fol(nm, **kw):
        return np.asarray(F.Track.make(nm, **kw), float)
    END = B[-1] + DUR[-1]
    def flow(t, dur, db=-27):                                  # fuel running through the nozzle: a steady low rush with a little gurgle
        n = int(dur * SR); x = S.bp(np.random.default_rng(int(t * 10) + 3).standard_normal(n), 250, 1800)
        M.fx_(S.norm(x) * M.env(n, 0.15, 0.15), t, db)
    def counter(t0, t1, db=-31):                               # the pump's counter ticking over
        k = 0
        while t0 + k * 0.23 < t1:
            M.fx_(M.tick(), t0 + k * 0.23, db - (k % 2) * 2); k += 1
    # 9 -> 0: the nozzle goes in, the lever clicks, fuel runs and the counter ticks (it keeps going across the loop)
    t_sq = END - 0.6
    M.fx_(fol('clink'), B[9] + DUR[9] * 0.55, -26)
    M.fx_(fol('clack'), t_sq, -22)
    flow(t_sq, END - t_sq + 0.02, -27); flow(0.0, DUR[0] + 0.1, -27)
    counter(t_sq + 0.1, END); counter(0.05, B[1] - 0.05)
    # 1: x-ray: keys jingle, the key turns (click), the fuel pump whines up and pushes diesel down the line
    tk = B[1] + DUR[1] * 0.27
    M.fx_(fol('keys'), tk - 0.5, -27); M.fx_(M.tick(), tk, -18); M.fx_(M.tick(), tk + 0.08, -22)
    nw = int((B[2] - tk - 0.3) * SR); tw = np.arange(nw) / SR
    fw = 620 + 260 * (1 - np.exp(-tw * 3))
    whine = np.sin(2 * np.pi * np.cumsum(fw) / SR) * 0.5 + 0.3 * np.sin(2 * np.pi * np.cumsum(fw * 2) / SR)
    M.fx_(whine * M.env(nw, 0.25, 0.2), tk + 0.15, -30)
    flow(tk + 0.5, B[2] - tk - 0.8, -30)
    # 2: the cylinder on gas: squeeze, spark snap, BOOM, every 1.25 s
    k = 0
    while B[2] + k * 1.25 + 0.6 < B[3] - 0.1:
        c = B[2] + k * 1.25
        M.fx_(S.whoosh(0.5, 300, 1200), c + 0.1, -29)
        M.fx_(M.noise(0.03, 4000, 12000, 50 + k, 0.001, 0.02), c + 0.6, -21)
        M.fx_(S.impact(0.5), c + 0.625, -17); M.fx_(S.pop_note(34, 0.3), c + 0.625, -20)
        k += 1
    # 3: diesel: the piston squeezes, the spark ticks... nothing lights, only a dull fizz
    M.fx_(S.whoosh(DUR[3] * 0.5, 250, 700), B[3] + 0.1, -28)
    k = 0
    while B[3] + k * 0.625 < B[4] - 0.1:
        M.fx_(M.noise(0.03, 4000, 12000, 70 + k, 0.001, 0.02), B[3] + k * 0.625, -26)
        M.fx_(M.noise(0.25, 600, 2500, 80 + k, 0.01, 0.2), B[3] + k * 0.625 + 0.03, -32); k += 1
    # 4: the road: the engine running on leftover gas, then knocking, shaking, sputtering, and dying
    stop = B[4] + DUR[4] - 0.9
    n4 = int((stop - B[4] + 0.4) * SR); t4 = np.arange(n4) / SR
    rpm = 34 * (1 - 0.55 * np.clip((t4 - (stop - B[4] - 0.8)) / 1.0, 0, 1))
    eng = np.sin(2 * np.pi * np.cumsum(rpm) / SR) + 0.5 * np.sin(2 * np.pi * np.cumsum(rpm * 2) / SR) + 0.25 * np.random.default_rng(4).standard_normal(n4)
    gate = np.ones(n4)
    for j in range(14):                                       # sputter: the engine cutting out in gaps once the diesel arrives
        g0 = int((1.6 + j * 0.24 + 0.05 * (j % 3)) * SR)
        if g0 < n4: gate[g0:g0 + int(0.07 * SR)] *= 0.15
    M.fx_(S.lp(eng, 600) * gate * M.env(n4, 0.2, 0.35), B[4], -24)
    M.fx_(M.noise(stop - B[4], 80, 900, 91, 0.3, 0.2), B[4], -31)      # tires on the road
    for j in range(10):                                       # knocks
        M.fx_(S.pop_note(40 + (j % 3), 0.07), B[4] + 1.3 + j * 0.31, -21 - (j % 2) * 2)
    M.fx_(fol('thud'), stop + 0.05, -25)
    # 5: roadside: the phone call, and a tow truck backing in (reverse beeps)
    for j in range(int((DUR[5] - 0.6) / 0.5)):
        M.fx_(fol('beep', dur=0.22, f=1050), B[5] + 0.4 + j * 0.5, -31)
    M.fx_(fol('engines', dur=DUR[5] - 0.3), B[5] + 0.2, -33)
    # 6: the macro: the fat spout knocks the small filler ring twice (clink), then fuel pours in anyway
    for f in (0.33, 0.5):
        M.fx_(fol('clink'), B[6] + DUR[6] * f, -21)
    flow(B[6] + DUR[6] * 0.75, DUR[6] * 0.25, -28)
    # 7: the tow: chains, the truck pulling off, a cash register
    M.fx_(fol('chain'), B[7] + 0.15, -26); M.fx_(fol('engines', dur=DUR[7] - 0.6), B[7] + 0.5, -31)
    M.fx_(fol('ching'), B[7] + DUR[7] * 0.45, -22)
    # 8: the parts bill: each part drops in with a clank, then coins pouring
    for i in range(7):
        M.fx_(fol('clink'), B[8] + 0.15 * i + 0.55, -24 - (i % 2) * 2)
    for i in range(5):
        M.fx_(fol('coin_drop'), B[8] + 1.5 + i * 0.13, -27 - (i % 2) * 2)
    M.fx_(fol('ching'), B[8] + DUR[8] * 0.5, -21)

elif name == 'plane':
    from studio.sfx import foley as F
    def fol(nm, **kw):
        return np.asarray(F.Track.make(nm, **kw), float)
    END = B[-1] + DUR[-1]
    def wrap(t):                                               # sounds that start before the loop point land at the end and carry on at the start
        return t % END
    def cough(t, db=-19, seed=0):
        M.fx_(M.noise(0.16, 250, 3000, 500 + seed, 0.004, 0.12), t, db); M.fx_(S.pop_note(40 + seed % 5, 0.08), t, db - 6)
    T_BANG = END - 0.5                                          # the bang (the window flash), 0.5 s before the loop point
    # cabin: a steady jet roar under the seat beats (calm in 9, louder and shaking in the dive)
    M.fx_(fol('jet_cruise', dur=DUR[9] + 0.2), B[9], -30)
    M.fx_(fol('jet_cruise', dur=B[4] - 0.0), 0.0, -27)
    # 9 -> 0: seatbelt chime early in 9; the bang lands 0.5 s before the loop and rings into frame one; then the dive: wind, rattle
    M.fx_(fol('caution_chime'), B[9] + 0.3, -26)
    M.fx_(fol('explosion'), T_BANG, -14); M.fx_(S.impact(0.6), T_BANG, -18)
    nb = int((END - T_BANG) * SR)
    M.fx_(S.norm(S.lp(np.random.default_rng(3).standard_normal(int(2.0 * SR)), 400)) * M.env(int(2.0 * SR), 0.01, 1.2), 0.0, -18)   # the blast tail, after the loop point
    M.fx_(fol('wind', dur=B[1] + 0.2), 0.0, -24); M.fx_(fol('wind', dur=END - T_BANG + 0.1), T_BANG, -26)
    for j in range(7):                                         # bins popping, things rattling
        M.fx_(fol('clack', f=300 + 60 * j), 0.15 + j * 0.37, -24 - (j % 3) * 2)
    M.fx_(fol('clack'), T_BANG + 0.25, -24)
    # 1: the masks drop (a plastic clatter), oxygen hiss
    for j in range(14):
        M.fx_(M.tick(), B[1] + 0.06 + j * 0.022 + 0.01 * (j % 3), -24 - (j % 4) * 2)
    M.fx_(M.noise(1.6, 3000, 9000, 41, 0.2, 0.6), B[1] + 1.6, -31)
    M.fx_(fol('wind', dur=DUR[1] + DUR[2] + DUR[3]), B[1], -28)
    # 2: the buckle and the strap pulled tight
    M.fx_(fol('clack', f=900), B[2] + 0.2, -21); M.fx_(S.whoosh(0.35, 1500, 4000), B[2] + 0.35, -25)
    M.fx_(S.whoosh(0.3, 1800, 4500), B[2] + 1.0, -27)
    # 3: brace: the roar climbs, heartbeat
    M.fx_(fol('riser', dur=DUR[3] + 0.4), B[3] - 0.1, -23)
    M.heartbeat(B[3] + 0.3, B[4], 110, 140, -24)
    # 4: outside: the jet screams in, the belly hits (BOOM), metal scraping; inside: shaking, clatter
    te = DUR[4] * 0.55; t_hit = B[4] + te * 0.38
    M.fx_(fol('jet_cruise', dur=t_hit - B[4] + 0.2), B[4], -19)
    M.fx_(S.whoosh(t_hit - B[4], 200, 2400), B[4], -22)
    M.fx_(fol('explosion'), t_hit, -12); M.fx_(fol('boom'), t_hit, -16); M.fx_(S.impact(0.8), t_hit, -15)
    nsc = int((B[5] - t_hit) * SR); tsc = np.arange(nsc) / SR
    scrape = S.bp(np.random.default_rng(9).standard_normal(nsc), 900, 6000) * (0.6 + 0.4 * np.sin(2 * np.pi * 13 * tsc))
    M.fx_(S.norm(scrape) * M.env(nsc, 0.01, 0.6), t_hit, -21)
    M.fx_(M.rumble(B[5] - t_hit, f=32, seed=5), t_hit, -19)
    for j in range(6):
        M.fx_(fol('clack', f=250 + 80 * j), B[4] + te + 0.1 + j * 0.18, -22 - (j % 2) * 3)
    # 5: smoke: fire crackling, the floor-light alarm chime, coughing
    M.fx_(fol('fire', dur=B[7] - B[5]), B[5], -27)
    for j in range(3):
        M.fx_(fol('caution_chime'), B[5] + 0.4 + j * 1.6, -30)
    for j in range(4):
        cough(B[5] + 0.3 + j * 0.62, -20 - (j % 2) * 2, j)
    # 6: crouch-walking: soft steps, a tap on each armrest he counts
    TAPS = [23.772, 24.772, 25.726, 26.692]          # the left hand reaching each armrest (from plane.js countHand)
    for tt in TAPS:
        M.fx_(fol('clack', f=520), tt, -20)
    for j in range(int(DUR[6] / 0.45)):
        M.fx_(fol('step', surface='wood'), B[6] + 0.2 + j * 0.45, -29)
    # 7: the door: a thunk, daylight wind, the bag drops; the slide (a long rubbery whoosh); running on grass, the fire roaring
    M.fx_(fol('thud'), B[7] + 0.05, -20); M.fx_(fol('wind', dur=DUR[7] * 0.3), B[7], -25)
    M.fx_(fol('thud'), B[7] + DUR[7] * 0.3 * 0.55 + 0.25, -21)
    M.fx_(S.whoosh(DUR[7] * 0.3, 300, 1400), B[7] + DUR[7] * 0.32, -20)
    M.fx_(fol('fire', dur=DUR[7] * 0.7 + 0.3), B[7] + DUR[7] * 0.3, -22)
    for j in range(int(DUR[7] * 0.38 / 0.34)):
        M.fx_(fol('step', surface='dirt'), B[7] + DUR[7] * 0.62 + j * 0.34, -24)
    # 8: the 100 people pop in (soft ticks), then the green wave: a rising chime
    for j in range(10):
        M.fx_(S.pop_note(76 + j % 5, 0.05), B[8] + 0.05 + j * DUR[8] * 0.35 / 10, -27)
    for j in range(8):
        M.fx_(S.bell(84 + [0, 2, 4, 7, 9, 12, 14, 16][j], 0.4, dec=0.25), B[8] + DUR[8] * 0.45 + j * 0.14, -28)

elif name == 'estop':
    from studio.sfx import foley as F
    def fol(nm, **kw):
        return np.asarray(F.Track.make(nm, **kw), float)
    END = B[-1] + DUR[-1]
    def glass(t, db=-26, seed=0):                              # a pane breaking: bright crackle
        n = int(0.25 * SR); g = np.random.default_rng(seed).standard_normal(n) * (np.random.default_rng(seed + 1).random(n) < 0.08) * np.exp(-np.arange(n) / SR * 18)
        M.fx_(S.bp(g, 3500, 12000), t, db)
    def stop(t, db=-10):                                        # the ground stops: a huge low hit and the air tearing loose
        M.fx_(fol('explosion'), t, db); M.fx_(S.impact(0.8), t, db - 4); M.fx_(fol('boom'), t, db - 4)
    T9 = B[9] + DUR[9] - 0.25                                   # the stop at the end of beat 9 (it rings on past the loop into beat 0)
    # calm street (2, 9): people talking, a slurp of coffee
    M.fx_(fol('murmur', dur=DUR[2]), B[2], -29); M.fx_(fol('murmur', dur=T9 - B[9]), B[9], -29)
    M.fx_(S.whoosh(0.3, 1500, 4000), B[2] + 1.55, -30); M.fx_(S.whoosh(0.3, 1500, 4000), B[9] + 0.3, -30)
    stop(T9); M.fx_(fol('wind', dur=DUR[0] + 0.3), 0.0, -18); M.fx_(fol('wind', dur=END - T9), T9, -20)
    for j in range(8):
        glass(0.2 + j * 0.42, -26 - (j % 3), j); M.fx_(fol('clack', f=300 + 60 * j), 0.35 + j * 0.4, -25)
    M.fx_(fol('thud'), 1.4, -22); M.fx_(fol('thud'), 2.6, -24)
    # 1: space: a deep hum, the camera swoops in, a ping when the pin shows
    M.fx_(M.rumble(DUR[1], f=40, seed=21), B[1], -27); M.fx_(S.whoosh(DUR[1] * 0.8, 200, 1200), B[1] + 0.2, -27)
    M.fx_(S.bell(91, 0.6, dec=0.3), B[1] + DUR[1] * 0.6, -26)
    # 3: the stop (side view)
    t3 = B[3] + 0.95; stop(t3, -11); M.fx_(fol('wind', dur=B[4] - t3 + 0.2), t3, -19)
    # 4: the sonic boom: a double crack, then the roar of air and a high whistle
    M.fx_(S.impact(0.5), B[4] + 0.05, -14); M.fx_(S.impact(0.5), B[4] + 0.17, -16); M.fx_(fol('explosion'), B[4] + 0.05, -18)
    M.fx_(fol('wind', dur=DUR[4]), B[4], -19); M.fx_(fol('whistle', dur=DUR[4] - 0.4), B[4] + 0.3, -32)
    # 5: the street tears loose: wind, wood groaning (the houses), thuds, glass
    M.fx_(fol('wind', dur=DUR[5]), B[5], -19)
    for j in range(4):
        M.fx_(fol('creak'), B[5] + 0.4 + j * 0.9, -22 - (j % 2) * 2)
    for j in range(6):
        M.fx_(fol('thud'), B[5] + 0.3 + j * 0.65, -22 - (j % 2) * 3); glass(B[5] + 0.5 + j * 0.6, -27, 40 + j)
    # 6: the wall of wind: a deep rolling roar that grows, debris clattering
    M.fx_(fol('wind', dur=DUR[6]), B[6], -17); M.fx_(M.rumble(DUR[6], f=30, seed=31), B[6], -20)
    M.fx_(fol('riser', dur=DUR[6] * 0.8), B[6] + 0.2, -26)
    for j in range(8):
        M.fx_(fol('clack', f=250 + 50 * j), B[6] + 1.0 + j * 0.5, -25)
    # 7: the tsunami: surf building to a roar, then the crash
    M.fx_(fol('waves', dur=DUR[7]), B[7], -20); M.fx_(M.rumble(DUR[7], f=34, seed=41), B[7], -21)
    M.fx_(fol('splash'), B[7] + DUR[7] - 0.45, -15); M.fx_(fol('boom'), B[7] + DUR[7] - 0.45, -18)
    # 8: the North Pole: a soft breeze, all calm
    M.fx_(fol('wind', dur=DUR[8]), B[8], -31)

elif name == 'yellowstone':
    from studio.sfx import foley as F
    def fol(nm, **kw):
        return np.asarray(F.Track.make(nm, **kw), float)
    END = B[-1] + DUR[-1]
    def glass(t, db=-26, seed=0):                              # bright glassy crackle
        n = int(0.25 * SR); g = np.random.default_rng(seed).standard_normal(n) * (np.random.default_rng(seed + 1).random(n) < 0.08) * np.exp(-np.arange(n) / SR * 18)
        M.fx_(S.bp(g, 3500, 12000), t, db)
    def cough(t, db=-17, seed=0):                              # a dry cough: a hard noise burst through the throat
        n = int(0.32 * SR); tt = np.arange(n) / SR; r = np.random.default_rng(seed)
        env_ = (1 - np.exp(-tt / 0.006)) * np.exp(-tt / 0.07) + 0.35 * np.exp(-((tt - 0.12) / 0.05) ** 2)
        M.fx_(S.norm(S.bp(r.standard_normal(n), 250, 2600) * env_), t, db)
    def blast(t, db=-9):                                        # the eruption: a huge low hit, a boom, thunder rolling after
        M.fx_(fol('explosion'), t, db); M.fx_(S.impact(0.9), t, db - 3); M.fx_(fol('boom'), t + 0.05, db - 3); M.fx_(fol('thunder'), t + 0.4, db - 6)
    T9 = B[9] + DUR[9] - 0.3                                   # the blast at the end of beat 9 (loops into beat 0)
    TH = max(T9, M.TM['voice'][-1][1] + 0.02)                  # its sound lands after the last word (it's miles away: sound comes late)
    # 9: calm at the overlook: a breeze, a shutter click; then the blast
    M.fx_(fol('wind', dur=DUR[9]), B[9], -31); M.fx_(fol('click') if 'click' in F.REG else S.impact(0.05), B[9] + 0.9, -30); blast(TH)
    # 0: the blast is 0.3 s old: the roar, the rumble, lightning cracks in the cloud, rocks whistling down
    M.fx_(M.rumble(DUR[0] + 0.2, f=32, seed=7), 0.0, -16); M.fx_(fol('explosion'), 0.0, -16); M.fx_(fol('wind', dur=DUR[0]), 0.0, -22)
    M.fx_(fol('thunder'), 1.3, -20); M.fx_(fol('whistle', dur=1.0), 1.8, -32)
    # 1: the wall of hot ash: a rolling roar that grows, his running steps, trees cracking
    M.fx_(M.rumble(DUR[1], f=28, seed=11), B[1], -15); M.fx_(fol('wind', dur=DUR[1]), B[1], -19); M.fx_(fol('riser', dur=DUR[1] * 0.9), B[1] + 0.3, -25)
    k = 0; tt_ = B[1] + 0.12
    while tt_ < B[2] - 0.15:
        M.fx_(fol('step'), tt_, -21 - (k % 2)); tt_ += 1 / 2.8; k += 1
    for j in range(5):
        M.fx_(fol('creak'), B[1] + 1.0 + j * 0.9, -25); M.fx_(fol('thud'), B[1] + 1.2 + j * 0.9, -25)
    # 2: the map: a soft whoosh as the cloud spreads, a tick when the upwind bracket draws
    M.fx_(S.whoosh(DUR[2] * 0.9, 200, 1400), B[2] + 0.2, -25); M.fx_(fol('wind', dur=DUR[2]), B[2], -29)
    M.fx_(S.bell(88, 0.5, dec=0.3), B[2] + DUR[2] * 0.47, -27); M.fx_(S.bell(95, 0.5, dec=0.3), B[2] + DUR[2] * 0.8, -27)
    # 3: ash falling: quiet, a hush of grains, a muffled wind
    M.fx_(fol('wind', dur=DUR[3]), B[3], -27); M.fx_(fol('rain', dur=DUR[3]), B[3], -36)
    # 4: rain on the ash; the roof creaks, sags, then caves in
    M.fx_(fol('rain', dur=DUR[4] + DUR[5] * 0.5), B[4], -22)
    for j in range(3):
        M.fx_(fol('creak'), B[4] + DUR[4] * (0.5 + 0.06 * j), -19 - j)
    tc = B[4] + DUR[4] * 0.68; M.fx_(fol('thud'), tc, -13); M.fx_(fol('explosion'), tc + 0.05, -20); M.fx_(S.impact(0.5), tc, -15)
    for j in range(6):
        M.fx_(fol('clack', f=220 + 40 * j), tc + 0.15 + j * 0.12, -24)
    # 5: he coughs; then the ash up close: glassy tinkles over a low hum
    for j, c0 in enumerate([0.17, 0.83, 1.49]):
        if c0 < DUR[5] * 0.5 - 0.1: cough(B[5] + c0, -15 - j, 60 + j)
    t5 = B[5] + DUR[5] * 0.5; M.fx_(S.whoosh(0.5, 600, 3000), t5 - 0.15, -24); M.fx_(M.rumble(DUR[5] * 0.5, f=55, seed=51), t5, -32)
    for j in range(6):
        glass(t5 + 0.1 + j * 0.3, -27 - (j % 2), 70 + j); M.fx_(S.bell(100 + (j * 5) % 9, 0.4, dec=0.2), t5 + 0.2 + j * 0.3, -31)
    # 6: the jet in the ash: engines, the burner sizzling, then the engine spools down
    M.fx_(fol('jet_cruise', dur=DUR[6]), B[6], -18); M.fx_(fol('wind', dur=DUR[6]), B[6], -24); M.fx_(fol('fire', dur=DUR[6] * 0.6), B[6] + DUR[6] * 0.2, -24)
    M.fx_(fol('jet_spooldown'), B[6] + DUR[6] * 0.7, -17)
    # 7: summer snow on the corn: a cold wind, him blowing into his hands
    M.fx_(fol('blizzard', dur=DUR[7]), B[7], -25); M.fx_(S.whoosh(0.6, 400, 2500), B[7] + DUR[7] * 0.5, -25)
    # 8: Old Faithful on a sunny day: the geyser rushing, people chatting, a happy note
    M.fx_(fol('murmur', dur=DUR[8]), B[8], -27); M.fx_(fol('waves', dur=DUR[8]), B[8], -27); M.fx_(S.whoosh(DUR[8] * 0.9, 900, 5000), B[8] + 0.1, -27)

elif name == 'heartstop':
    from studio.sfx import foley as F
    def fol(nm, **kw):
        return np.asarray(F.Track.make(nm, **kw), float)
    def tone(f, dur, a=0.005, r=0.02):                          # a plain sine (monitor beeps, the flatline)
        n = int(dur * SR); tt = np.arange(n) / SR; return np.sin(2 * np.pi * f * tt) * M.env(n, a, r)
    def thump(t, db=-14):                                        # one heartbeat (lub-dub)
        M.fx_(S.impact(0.35), t, db); M.fx_(S.impact(0.25), t + 0.18, db - 5)
    def glass(t, db=-24, seed=0):
        n = int(0.3 * SR); g = np.random.default_rng(seed).standard_normal(n) * (np.random.default_rng(seed + 1).random(n) < 0.1) * np.exp(-np.arange(n) / SR * 14)
        M.fx_(S.bp(g, 2500, 11000), t, db)
    def gasp(t, db=-17, seed=0):                                 # a sharp breath in through an open mouth
        n = int(0.55 * SR); tt = np.arange(n) / SR; e = np.sin(np.pi * np.clip(tt / 0.5, 0, 1)) ** 1.5
        M.fx_(S.norm(S.bp(np.random.default_rng(seed).standard_normal(n), 500, 3200) * e), t, db)
    END = B[-1] + DUR[-1]
    beats = lambda t0, t1: [k / 1.25 + 0.1 / 1.25 for k in range(int(t0 * 1.25) - 1, int(t1 * 1.25) + 2) if t0 <= k / 1.25 + 0.1 / 1.25 < t1]
    # 9: home, calm; a sip; the push into his chest: his heartbeat and a monitor beep come up
    M.fx_(fol('murmur', dur=DUR[9]), B[9], -38); M.fx_(S.whoosh(0.3, 1200, 3500), B[9] + 1.4, -32)
    for tb in beats(END - 1.2, END):
        thump(tb, -16); M.fx_(tone(1000, 0.09), tb, -30)
    # 0: one last beat, then the flatline; the mug slips and smashes; his knees go
    for tb in beats(0.0, 0.4):
        thump(tb, -14); M.fx_(tone(1000, 0.09), tb, -28)
    M.fx_(tone(1000, 2.4, a=0.01, r=0.6), 0.45, -27)
    M.fx_(S.whoosh(0.35, 800, 3000), 1.42, -28); tm = 1.4 + 0.42
    M.fx_(fol('thud'), tm, -20); glass(tm, -18, 3); glass(tm + 0.05, -22, 5); M.fx_(fol('clink'), tm + 0.02, -22) if 'clink' in F.REG else None
    M.fx_(M.rumble(DUR[0] + DUR[1], f=40, seed=9), 0.8, -28)
    # 1: he falls: a knee hits, then his body; a falling hum as his brain dims
    M.fx_(fol('thud'), B[1] + 0.45, -21); M.fx_(fol('thud'), B[1] + 1.2, -14); M.fx_(S.impact(0.5), B[1] + 1.2, -18)
    M.fx_(S.whoosh(1.0, 300, 1500), B[1] + 0.2, -28)
    # 2: two gasps (not real breathing)
    gasp(B[2] + 0.62, -17, 21); gasp(B[2] + 1.72, -19, 22)
    # 3: brain cells: a fizzle as each goes dark, over a low hum
    M.fx_(M.rumble(DUR[3], f=60, seed=31), B[3], -30)
    for j in range(9):
        glass(B[3] + DUR[3] * (0.12 + 0.09 * j), -30 - (j % 3), 40 + j)
    # 4: the clock races; the room is silent
    t_ = B[4] + 0.1; step = 0.32
    while t_ < B[5] - 0.1:
        M.fx_(M.tick(), t_, -24); t_ += step; step = max(0.09, step * 0.9)
    # 5: someone kneels (knees on the floor), shakes his shoulder, puts their hands on his chest
    M.fx_(fol('thud'), B[5] + 0.05, -24); M.fx_(S.whoosh(0.4, 500, 2500), B[5] + 0.3, -30); M.fx_(S.whoosh(0.5, 400, 2000), B[5] + DUR[5] * 0.6, -29)
    # 6-7: the pushes, 110 a minute (soft thumps on the beat)
    hz = 110 / 60
    for k in range(200):
        tp = B[6] + (k + 0.5) / hz
        if tp >= B[7] + DUR[7] * 0.5: break
        M.fx_(fol('thud'), tp, -25 - (k % 2))
    # 7: the AED: beeps, charging, the shock; the heart starts again (beat and monitor)
    tc = B[7] + DUR[7] * 0.5
    M.fx_(tone(880, 0.12), tc + 0.05, -26); M.fx_(tone(880, 0.12), tc + 0.3, -26)
    ts = B[7] + DUR[7] * 0.72; n = int((ts - tc - 0.45) * SR); tt = np.arange(n) / SR
    M.fx_(np.sin(2 * np.pi * np.cumsum(np.linspace(600, 2600, n)) / SR) * M.env(n, 0.05, 0.01), tc + 0.45, -31)
    M.fx_(S.impact(0.6), ts, -12); M.fx_(S.bp(np.random.default_rng(77).standard_normal(int(0.12 * SR)) * np.exp(-np.arange(int(0.12 * SR)) / SR * 30), 1500, 9000), ts, -16)
    for tb in beats(ts + 0.3, B[8]):
        thump(tb, -18); M.fx_(tone(1000, 0.09), tb, -30)
    # 8: alive: a steady heartbeat, the monitor, a deep breath
    for tb in beats(B[8], B[9]):
        thump(tb, -19); M.fx_(tone(1000, 0.08), tb, -32)
    gasp(B[8] + 0.6, -24, 81)

elif name == 'afterdeath':
    from studio.sfx import foley as F
    def fol(nm, **kw):
        return np.asarray(F.Track.make(nm, **kw), float)
    def sweep(f0, f1, dur, a=0.05, r=0.3):                      # a gliding sine
        n = int(dur * SR); return np.sin(2 * np.pi * np.cumsum(np.linspace(f0, f1, n)) / SR) * M.env(n, a, r)
    def thump(t, db=-15):
        M.fx_(S.impact(0.35), t, db); M.fx_(S.impact(0.25), t + 0.18, db - 5)
    def crackle(t, dur, db=-30, seed=0):
        n = int(dur * SR); g = np.random.default_rng(seed).standard_normal(n) * (np.random.default_rng(seed + 1).random(n) < 0.02)
        M.fx_(S.bp(g, 1500, 6000) * M.env(n, 0.1, 0.2), t, db)
    END = B[-1] + DUR[-1]
    beats = lambda t0, t1: [k / 1.15 + 0.1 / 1.15 for k in range(int(t0 * 1.15) - 1, int(t1 * 1.15) + 2) if t0 <= k / 1.15 + 0.1 / 1.15 < t1]
    # night room under everything (crickets outside), louder while he's alive
    M.fx_(fol('crickets', dur=END), 0.0, -36)
    # 9 / 0: his heartbeat as we push into his chest; the last beat, then a low tone falls away
    for tb in beats(END - 1.3, END): thump(tb, -23 if tb < M.TM['voice'][-1][1] else -16)
    for tb in beats(0.0, 0.5): thump(tb, -19)
    M.fx_(sweep(220, 70, 3.0, a=0.2, r=1.2), 0.6, -27)
    # 1: blood stops: a low rush that slows to nothing
    M.fx_(S.whoosh(DUR[1] * 0.6, 120, 900), B[1] + 0.1, -27); M.fx_(M.rumble(DUR[1] * 0.7, f=38, seed=5), B[1], -30)
    # 2: hearing: soft chimes arrive like far-off sound, muffled
    for j in range(5): M.fx_(S.bell(84 + (j * 3) % 7, 0.8, dec=0.5), B[2] + 0.6 + j * 1.05, -31 - (j % 2))
    # 3: every muscle goes loose: a soft settling rustle
    M.fx_(S.whoosh(1.2, 300, 1800), B[3] + 0.4, -28); M.fx_(fol('creak'), B[3] + 0.9, -32)
    # 4: cooling: a slow falling tone
    M.fx_(sweep(520, 180, DUR[4], a=0.3, r=0.6), B[4], -31)
    # 5: blood settling: a low slow drain
    M.fx_(M.noise(DUR[5], 80, 400, seed=55, a=0.5, r=0.8), B[5], -31)
    # 6: stiffening: the clock ticks, slow creaks as each part locks
    M.clock(B[6], B[7], db=-27, step=0.5)
    for j in range(6): M.fx_(fol('creak'), B[6] + 0.3 + j * 0.75, -29 - (j % 2))
    # 7: a day later: the clock races, then a soft release
    t_ = B[7]; st = 0.4
    while t_ < B[8] - 0.2:
        M.fx_(M.tick(), t_, -27); t_ += st; st = max(0.1, st * 0.85)
    M.fx_(S.whoosh(0.9, 400, 2200), B[7] + DUR[7] * 0.55, -28)
    # 8: the skin dries and pulls back: a faint dry crackle
    crackle(B[8] + 0.6, DUR[8] - 1.0, -32, 80)
    M.shape(B[9] - 0.05, B[9] + 0.6, -5, 0.1)                  # the cut swish into the short last line sat on top of the voice

elif name == 'dogchoc':
    from studio.sfx import foley as F
    def fol(nm, **kw):
        return np.asarray(F.Track.make(nm, **kw), float)
    def sweep(f0, f1, dur, a=0.05, r=0.3):
        n = int(dur * SR); return np.sin(2 * np.pi * np.cumsum(np.linspace(f0, f1, n)) / SR) * M.env(n, a, r)
    def crinkle(t, dur, db=-30, seed=0):                         # foil wrapper: sparse bright crackle
        n = int(dur * SR); g = np.random.default_rng(seed).standard_normal(n) * (np.random.default_rng(seed + 1).random(n) < 0.03)
        M.fx_(S.bp(g, 2500, 9000) * M.env(n, 0.05, 0.15), t, db)
    def crunch(t, db=-28, seed=0):                               # one chomp
        n = int(0.09 * SR); g = np.random.default_rng(seed).standard_normal(n) * np.exp(-np.arange(n) / (0.025 * SR))
        M.fx_(S.bp(g, 600, 4000), t, db)
    def thump(t, db=-18):
        M.fx_(S.impact(0.3), t, db); M.fx_(S.impact(0.22), t + 0.14, db - 5)
    def pant(t0, t1, db=-31, rate=3.2):                          # dog panting: short breathy bursts
        k = 0
        while t0 + k / rate < t1:
            M.fx_(M.noise(0.13, 700, 3000, seed=300 + k, a=0.02, r=0.08), t0 + k / rate, db - (k % 2) * 2); k += 1
    END = B[-1] + DUR[-1]
    w13 = 2 * np.pi * round(13 * END / (2 * np.pi)) / END        # the chew speed in the scene (repeats over the loop)
    # 0 / 9: chewing the bar on the floor, foil crinkling
    for k in range(int(B[1] * w13 / (2 * np.pi)) + 1):
        tc = (np.pi / 2 + 2 * np.pi * k) / w13
        if tc < B[1] - 0.1: crunch(tc, -27 - (k % 3), k)
    crinkle(0.0, B[1] - 0.2, -31, 7)
    for k in range(int(END * w13 / (2 * np.pi)) + 1):
        tc = (np.pi / 2 + 2 * np.pi * k) / w13
        if END - 0.85 < tc < END - 0.05: crunch(tc, -27, 50 + k)
    # 1: inside him: x-ray whoosh, the poison seeping through his blood
    M.fx_(S.whoosh(0.7, 300, 2500), B[1] - 0.15, -26)
    M.fx_(M.noise(DUR[1], 120, 700, seed=21, a=0.6, r=0.8), B[1], -32)
    for j in range(int(DUR[1] / 0.62)): thump(B[1] + 0.3 + j * 0.62, -25)
    # 2: his heart races, then the shaking on the floor
    cut2 = B[2] + DUR[2] * 0.45
    tb = B[2]
    while tb < cut2: thump(tb, -21); tb += 0.31
    M.fx_(fol('thud'), cut2, -24)
    M.fx_(M.noise(B[3] - cut2, 150, 1200, seed=33, a=0.05, r=0.3) * (0.6 + 0.4 * np.sin(2 * np.pi * 17 * np.arange(int((B[3] - cut2) * SR)) / SR)), cut2, -31)
    tb = cut2 + 0.15
    while tb < B[3] - 0.1: thump(tb, -25); tb += 0.29
    # 3: hours go by: the clock ticks fast, he pants on his bed
    t_ = B[3] + 0.2
    while t_ < B[4] - 0.2: M.fx_(M.tick(), t_, -29); t_ += 0.25
    pant(B[3] + 0.3, B[4] - 0.3, -32)
    # 4: the lineup: each danger bar rises with a falling tone (worst first)
    for i in range(4):
        tt = B[4] + DUR[4] * (0.08 + 0.12 * i)
        M.fx_(sweep(330 - 50 * i, 520 - 90 * i, 0.5, a=0.05, r=0.25), tt, -29 - 2 * i)
    # 5: sitting by the bar: soft tail thumps on the floor
    for j in range(3): M.fx_(fol('thud'), B[5] + 0.6 + j * 0.55, -33)
    # 6: on the phone with the wrapper: ringback tone, foil crinkle
    for j in range(2): M.fx_(sweep(440, 440, 0.9, a=0.02, r=0.05) + 0.6 * sweep(480, 480, 0.9, a=0.02, r=0.05), B[6] + 0.1 + j * 1.6, -36)
    crinkle(B[6] + 0.3, 0.6, -31, 61)
    # 7: kneeling by him: a soft rustle, slow panting
    M.fx_(S.whoosh(0.6, 300, 1500), B[7] + 0.1, -30)
    pant(B[7] + 0.5, B[8] - 0.2, -34, rate=2.4)
    # 8: Halloween: candy rattling in the bowl
    for j in range(7): M.fx_(fol('clink'), B[8] + 0.4 + j * 0.42 + 0.07 * (j % 3), -33 - (j % 2) * 2)
    crinkle(B[8] + 0.3, DUR[8] - 0.6, -33, 81)
    M.shape(B[9] - 0.05, B[9] + 0.6, -4, 0.1)

elif name == 'choke':
    from studio.sfx import foley as F
    def fol(nm, **kw):
        return np.asarray(F.Track.make(nm, **kw), float)
    def tone(f, dur, a=0.005, r=0.02):
        n = int(dur * SR); tt = np.arange(n) / SR; return np.sin(2 * np.pi * f * tt) * M.env(n, a, r)
    def dtmf(d, dur=0.16):                                       # a phone key tone
        lo, hi = {'9': (852, 1477), '1': (697, 1209)}[d]; return 0.5 * (tone(lo, dur) + tone(hi, dur))
    def thump(t, db=-20):                                        # one heartbeat
        M.fx_(S.impact(0.32), t, db); M.fx_(S.impact(0.24), t + 0.15, db - 5)
    def gag(t, db=-26, seed=0):                                  # a muffled try to cough with the airway shut: a tight throat click and a strangled push
        n = int(0.32 * SR); tt = np.arange(n) / SR; g = np.random.default_rng(seed)
        x = S.bp(g.standard_normal(n), 250, 1100) * np.sin(np.pi * np.clip(tt / 0.3, 0, 1)) ** 2 * (0.6 + 0.4 * np.sin(2 * np.pi * 31 * tt))
        M.fx_(S.norm(x), t, db); M.fx_(S.bp(g.standard_normal(int(0.03 * SR)), 800, 4000), t, db - 4)
    def gasp(t, dur=0.6, db=-19, seed=0):                        # a big breath in
        n = int(dur * SR); tt = np.arange(n) / SR; e = np.sin(np.pi * np.clip(tt / dur, 0, 1)) ** 1.3
        M.fx_(S.norm(S.bp(np.random.default_rng(seed).standard_normal(n), 400, 3500) * e), t, db)
    def scrape(t, dur, db=-24, seed=0):                          # chair legs dragged on the wood floor
        n = int(dur * SR); tt = np.arange(n) / SR; g = np.random.default_rng(seed)
        x = S.bp(g.standard_normal(n), 300, 2500) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * (38 + 20 * tt / dur) * tt)))
        M.fx_(S.norm(x) * M.env(n, 0.03, 0.08), t, db)
    END = B[-1] + DUR[-1]
    T_CH, T_POPA = B[0] + 0.95, B[5] + 0.45                      # he starts choking / the bite pops out (the clock runs between)
    # 0: fork off the plate, the bite, a hard gulp; the fork drops; the chair scrapes back as he jumps up
    M.fx_(fol('clink'), 0.03, -27); M.fx_(fol('clink'), T_CH + 0.12, -22); M.fx_(fol('clink'), T_CH + 0.2, -28)
    M.fx_(S.bp(np.random.default_rng(3).standard_normal(int(0.06 * SR)), 400, 2500), 0.42, -30)      # the bite
    gag(T_CH, -22, 1)
    scrape(1.55, 0.5, -23, 4)
    # the clock: no ticking (owner: annoying). His heartbeat speeds up and a low tone rises under it; both cut dead at the pop
    t_ = T_CH + 0.3
    while t_ < T_POPA - 0.1:
        k = (t_ - T_CH) / (T_POPA - T_CH); thump(t_, -20 - 2 * (B[3] <= t_ < B[5]) + 2 * k); t_ += 0.66 - 0.3 * k
    n = int((T_POPA - T_CH) * SR); tt = np.arange(n) / SR; kk = tt / tt[-1]
    f = 55 * 2 ** (kk * 1.0)                                    # one octave up over the whole choke
    ph = 2 * np.pi * np.cumsum(f) / SR
    rise = (np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.15 * np.sin(3.01 * ph)) * (0.35 + 0.65 * kk ** 1.5)
    rise *= np.minimum(tt / 0.8, 1) * np.minimum((n - np.arange(n)) / (0.01 * SR), 1)     # fades in, stops dead
    M.fx_(S.bp(rise, 40, 900), T_CH, -27)
    # 1-2: x-ray in; muffled tries to cough (no air gets through)
    M.fx_(S.whoosh(0.6, 300, 2500), B[1] - 0.12, -26)
    for j, tg in enumerate(np.arange(B[1] + 0.25, B[3] - 0.3, 0.7)):
        gag(tg, -29 - (j % 2) * 2, 10 + j)
    M.fx_(S.whoosh(0.5, 2500, 300), B[2] + 1.55 - 0.1, -27)     # into the brain x-ray: it dims
    M.fx_(M.rumble(DUR[2] - 1.5, f=50, seed=8), B[2] + 1.55, -31)
    # 3: 9-1-1 on the phone, then it rings
    for j, d in enumerate('911'):
        M.fx_(dtmf(d), B[3] + 0.62 + 0.5 * j, -28)
    M.fx_(0.5 * (tone(440, 0.5) + tone(480, 0.5)), B[3] + 0.62 + 1.2, -35)
    # 4: the fist pushes in and up; cut to the chair: wood creaks as he leans on it; first thrust
    T_CHAIR, T_PUSH = 2.2, 1.55
    M.fx_(fol('thud'), B[4] + T_PUSH + 0.15, -27)
    M.fx_(fol('creak'), B[4] + T_CHAIR + 0.1, -27)
    M.fx_(fol('thud'), B[4] + T_CHAIR + 1.2, -18); M.fx_(fol('creak'), B[4] + T_CHAIR + 1.22, -28); gag(B[4] + T_CHAIR + 1.25, -28, 31)
    # 5: second thrust: it pops out, hits the table; a big gasp, breathing comes back
    M.fx_(fol('thud'), T_POPA, -17); M.fx_(fol('creak'), T_POPA + 0.02, -28)
    M.fx_(S.pop_note(60, 0.12), T_POPA + 0.02, -18)
    M.fx_(fol('clink'), T_POPA + 0.5, -26); M.fx_(fol('thud'), T_POPA + 0.5, -31)
    gasp(T_POPA + 0.12, 0.75, -17, 41); gasp(T_POPA + 1.05, 0.5, -24, 42)
    for j in range(2): thump(T_POPA + 0.6 + j * 0.55, -25)
    # 6: what not to do: x-ray, the bite slips deeper, a low buzz on the red X
    T_X6 = 1.75
    M.fx_(S.whoosh(0.5, 300, 2500), B[6] + T_X6 - 0.12, -26)
    M.fx_(S.whoosh(0.5, 900, 200), B[6] + T_X6 + 0.2, -29)
    n = int(0.35 * SR); tt = np.arange(n) / SR; M.fx_(np.sign(np.sin(2 * np.pi * 110 * tt)) * M.env(n, 0.01, 0.08) * 0.4, B[6] + T_X6 + 0.4, -33)
    # 7: sits back down (chair), slides the plate away, shaky breaths
    M.fx_(fol('thud'), B[7] + 0.03, -28); scrape(B[7] + 0.15, 0.6, -32, 71)
    gasp(B[7] + 0.5, 0.5, -31, 72)
    M.shape(B[7] - 0.05, B[7] + 0.6, -4, 0.1)

elif name == 'grease':
    from studio.sfx import foley as F
    def fol(nm, **kw):
        return np.asarray(F.Track.make(nm, **kw), float)
    def hiss(t, dur, db=-24, lo=2500, hi=9000, seed=0, a=0.01, r=0.3):   # steam / sizzle
        M.fx_(M.noise(dur, lo, hi, seed, a, r), t, db)
    def sizzle(t0, t1, db=-30, seed=0):                         # hot oil: dense tiny crackles
        n = int((t1 - t0) * SR); g = np.random.default_rng(seed)
        x = S.bp(g.standard_normal(n) * (g.random(n) < 0.05), 2500, 10000) * M.env(n, 0.3, 0.3)
        M.fx_(x, t0, db)
    END = B[-1] + DUR[-1]
    # the fire bed follows how big the fire is (same levels as the picture)
    def level(t):
        b = max(i for i in range(len(B)) if B[i] <= t); lt = t - B[b]
        if b == 7: return 0.35 * min(1, max(0, (lt - (DUR[7] - 0.4)) / 0.35))
        if b == 0: return 0.35 + 0.35 * lt / DUR[0]
        if b in (1, 2): return 0.7 if (b == 1 and lt < 0.82) else 0.25          # the cutaway is quieter (inside the pan)
        if b == 3: return 1.3
        if b == 4: return 0.7 * (1 - max(0, min(1, (lt - 2.0) / 0.35)) * 0.85)
        if b == 5: return 0.12 * max(0, 1 - (lt - 0.35))
        if b == 6: return 1.6
        return 0
    n = int(END * SR); bed = np.asarray(F.REG['fire']['fn'](END), float)[:, :n]
    lv = np.array([level(i / SR) for i in range(0, n, 441)]); env = np.interp(np.arange(n), np.arange(0, n, 441), lv)
    bed = bed * (0.25 + 0.75 * np.minimum(env, 1.6) / 1.6) * (env > 0.01)
    M.fx_(bed / (np.abs(bed).max() + 1e-9), 0.0, -22)
    # 7: the oil heats on the burner (sizzle grows), he scrolls; it catches with a soft whoomp
    sizzle(B[7], END, -34, 3); M.fx_(S.whoosh(0.5, 200, 1800), END - 0.4, -24)
    # 0: he grabs the glass off the counter
    M.fx_(fol('clink'), B[0] + 0.95, -28)
    # 1: the throw (swish), the water hits the oil: a violent hiss and spit; cut into the pan (low muffled bubbling)
    M.fx_(fol('swish'), B[1] + 0.12, -24)
    hiss(B[1] + 0.5, 0.6, -20, 1800, 9000, 11, 0.005, 0.3); M.fx_(S.impact(0.4), B[1] + 0.5, -24)
    for j in range(6): M.fx_(S.pop_note(40 + j % 3, 0.12), B[1] + 1.2 + j * 0.42, -32)
    # 2: it boils, then flashes to steam: a sharp burst and a rising roar
    for j in range(8): M.fx_(S.pop_note(48 + j, 0.08), B[2] + 0.15 + j * 0.13, -32)
    tf = B[2] + 1.55
    M.fx_(fol('boom'), tf, -18); hiss(tf, 1.4, -21, 1500, 8000, 21, 0.003, 0.9); M.fx_(S.whoosh(1.2, 300, 3000), tf + 0.1, -25)
    # 3: the fireball: a deep whoomp and a roar up the cabinets
    M.fx_(fol('explosion'), B[3] + 0.05, -16); M.fx_(M.rumble(1.6, f=40, seed=31), B[3], -22)
    # 4: the right way: the knob clicks off, the lid slides and lands
    M.fx_(S.whoosh(0.3, 600, 2500), B[4] - 0.1, -27)
    for j in range(3): M.fx_(fol('clink'), B[4] + 0.85 + j * 0.09, -32 - 2 * j)
    M.fx_(S.whoosh(0.6, 400, 1800), B[4] + 1.3, -30); M.fx_(fol('clink'), B[4] + 2.15, -21); M.fx_(fol('thud'), B[4] + 2.15, -29)
    # 5: under the lid the flames choke out: a falling hiss
    hiss(B[5] + 0.2, 1.4, -27, 1200, 6000, 51, 0.05, 1.0)
    # 6: too big: the smoke alarm (three beeps, pause)
    k = 0
    for rep in range(2):
        for j in range(3):
            nn = int(0.45 * SR); tt = np.arange(nn) / SR
            M.fx_(np.sin(2 * np.pi * 3100 * tt) * M.env(nn, 0.005, 0.02) * 0.5, B[6] + 0.25 + rep * 2.0 + j * 0.5, -32)
    M.shape(B[7] - 0.05, B[7] + 0.6, -4, 0.1)

elif name == 'fryer':
    from studio.sfx import foley as F
    def fol(nm, **kw):
        return np.asarray(F.Track.make(nm, **kw), float)
    def hiss(t, dur, db=-24, lo=2500, hi=9000, seed=0, a=0.01, r=0.3):   # steam / sizzle
        M.fx_(M.noise(dur, lo, hi, seed, a, r), t, db)
    def sizzle(t0, t1, db=-30, seed=0, dens=0.05):              # hot oil: dense tiny crackles
        n = int((t1 - t0) * SR); g = np.random.default_rng(seed)
        x = S.bp(g.standard_normal(n) * (g.random(n) < dens), 2500, 10000) * M.env(n, 0.3, 0.3)
        M.fx_(x, t0, db)
    END = B[-1] + DUR[-1]
    # the propane burner: a low steady roar while it's lit (beats 7, 0-2, 3 until the fire takes over, 5 until the knob, 6)
    for (t0, t1, db) in [(B[7], END, -33), (0, B[1], -33), (B[1], B[3], -40), (B[3], B[3] + 0.4, -33), (B[5], B[5] + 0.8, -33), (B[6], B[7], -36)]:
        M.fx_(M.noise(t1 - t0, 150, 1100, int(t0 * 10) + 3, 0.05, 0.1), t0, db)
    sizzle(B[7], END, -36, 3, 0.02); sizzle(0, 0.9, -36, 4, 0.02)      # hot oil ticking
    # 0: the frozen bird goes in: a violent hiss, popping and a boiling roar
    tt = B[0] + 0.87
    M.fx_(fol('clink'), B[0] + 0.1, -32)
    hiss(tt, 2.1, -19, 1500, 9000, 11, 0.004, 0.6); sizzle(tt, B[1] + 0.1, -24, 5, 0.12); M.fx_(S.impact(0.4), tt, -26)
    M.fx_(M.rumble(2.0, f=55, seed=7), tt + 0.1, -27)
    # 1: inside the pot (muffled): a low boil, bubbles popping off the ice
    M.fx_(M.rumble(DUR[1], f=45, seed=9), B[1], -28)
    for j in range(9): M.fx_(S.pop_note(42 + j % 4, 0.1), B[1] + 0.3 + j * 0.33, -32)
    # 2: the ice flashes to steam: a sharp burst, a rising roar; the oil spills over
    tf = B[2] + 0.45
    M.fx_(fol('boom'), tf, -19); hiss(tf, 2.6, -20, 1500, 8000, 21, 0.003, 0.9); M.fx_(S.whoosh(1.4, 300, 3000), tf + 0.1, -25)
    for j in range(10): M.fx_(S.pop_note(47 + j % 5, 0.08), B[2] + 0.6 + j * 0.2, -31)
    M.fx_(fol('splash'), B[2] + 1.9, -27)
    # 3: oil on the flame: the fireball, then the fire roars up the siding
    ti = B[3] + 0.3
    hiss(B[3], 0.35, -22, 1500, 8000, 31, 0.01, 0.2)
    M.fx_(fol('explosion'), ti, -15); M.fx_(M.rumble(2.4, f=40, seed=31), ti, -21)
    n3 = int((B[4] - ti) * SR); bed = np.asarray(F.REG['fire']['fn'](B[4] - ti), float)[:, :n3]
    M.fx_(bed / (np.abs(bed).max() + 1e-9) * M.env(n3, 0.15, 0.25), ti, -18)
    # 4: the fridge: its hum, the door's soft seal, a page flip for each day
    nn = int(DUR[4] * SR); tq = np.arange(nn) / SR
    M.fx_((np.sin(2 * np.pi * 60 * tq) + 0.4 * np.sin(2 * np.pi * 120 * tq)) * M.env(nn, 0.2, 0.3) * 0.5, B[4], -33)
    M.fx_(S.whoosh(0.35, 500, 2000), B[4] + 0.02, -29)
    for k in (1, 2, 3): M.fx_(fol('page'), B[4] + 0.55 + 0.85 * k, -24)
    # 5: the knob clicks off, the burner dies; the bird goes in slowly: a gentle sizzle
    M.fx_(fol('clink'), B[5] + 0.5, -30); M.fx_(fol('clink'), B[5] + 0.72, -32)
    M.fx_(S.whoosh(0.4, 1100, 200), B[5] + 0.62, -31)
    sizzle(B[5] + 2.1, B[6] + 0.3, -30, 51, 0.04)
    # 6: frying calmly out in the yard
    sizzle(B[6], B[7], -33, 61, 0.04)
    M.shape(B[7] - 0.05, B[7] + 0.6, -4, 0.1)

elif name == 'energy':
    from studio.sfx import foley as F
    def fol(nm, **kw):
        return np.asarray(F.Track.make(nm, **kw), float)
    def hiss(t, dur, db=-24, lo=2500, hi=9000, seed=0, a=0.01, r=0.3):
        M.fx_(M.noise(dur, lo, hi, seed, a, r), t, db)
    def thump(t, db=-20):                                        # one heartbeat (lub-dub, lined up with the picture's pulse)
        M.fx_(S.impact(0.32), t, db); M.fx_(S.impact(0.24), t + 0.23 * 60 / bpm_, db - 5)
    def beats(t0, t1, bpm, db):                                   # the picture beats at (n + 0.05) * 60 / bpm (whole-video time)
        global bpm_; bpm_ = bpm; p = 60 / bpm; n = int(np.ceil(t0 / p - 0.05))
        while (n + 0.05) * p < t1: thump((n + 0.05) * p, db); n += 1
    def gulp(t, db=-24, seed=0):                                  # a swallow: a low wet thump
        n = int(0.16 * SR); tt = np.arange(n) / SR; g = np.random.default_rng(seed)
        x = S.bp(g.standard_normal(n), 120, 700) * np.exp(-tt / 0.05) + 0.6 * np.sin(2 * np.pi * (180 - 400 * tt) * tt) * np.exp(-tt / 0.06)
        M.fx_(S.norm(x), t, db)
    def zap(t, db=-24, seed=0):                                   # an electric crackle
        n = int(0.22 * SR); g = np.random.default_rng(seed)
        x = S.bp(g.standard_normal(n) * (g.random(n) < 0.25), 1500, 11000) * M.env(n, 0.002, 0.08)
        M.fx_(S.norm(x), t, db)
    END = B[-1] + DUR[-1]
    # 7: he grabs the next can and starts to drink
    M.fx_(fol('clink'), B[7] + 0.72, -28)
    for j in range(2): gulp(B[7] + 2.5 + j * 0.3, -24, j)
    # 0: gulping; the can goes down on the counter; the heartbeat comes up hard with the x-ray
    for j in range(4): gulp(B[0] + 0.1 + j * 0.3, -23, 10 + j)
    M.fx_(fol('clink'), B[0] + 2.2, -24); M.fx_(fol('thud'), B[0] + 2.2, -32)
    beats(0, B[0] + 1.85, 150, -29); beats(B[0] + 1.85, B[1], 150, -19); M.fx_(S.whoosh(0.4, 300, 2500), B[0] + 1.8, -27)
    beats(B[7], END, 150, -31)
    # 1: the can up close: fizz
    hiss(B[1], DUR[1], -34, 3000, 11000, 41, 0.2, 0.4)
    # 2: four pours into the tube; a warning beep as it passes the 400 mg line
    for k in range(4): M.fx_(fol('splash'), B[2] + 0.35 + 0.7 * k, -31 - k * 0.5)
    for j in range(3):
        nn = int(0.12 * SR); tq = np.arange(nn) / SR
        M.fx_(np.sin(2 * np.pi * 1760 * tq) * M.env(nn, 0.004, 0.03) * 0.5, B[2] + 1.25 + j * 0.18, -30)
    # 3: inside the brain: a soft low drone; caffeine clicks into each receptor, the "tired" signal bounces off
    nn = int(DUR[3] * SR); tq = np.arange(nn) / SR
    M.fx_(S.bp(np.sin(2 * np.pi * 65 * tq) + 0.5 * np.sin(2 * np.pi * 97.5 * tq), 40, 600) * M.env(nn, 0.3, 0.4), B[3], -31)
    for i in range(3): M.fx_(S.pop_note(55 + 2 * i, 0.12), B[3] + 0.75 + 0.18 * i, -27)
    for i in range(3): M.fx_(S.pop_note(76 + i, 0.09), B[3] + 1.3 + 0.25 * i + 0.45, -28)
    # 4: the heart races; then his hand shakes the can (a fine rattle)
    beats(B[4], B[5], 175, -20)
    g4 = np.random.default_rng(4); n4 = int((DUR[4] - 1.75) * SR)
    M.fx_(S.bp(g4.standard_normal(n4) * (0.5 + 0.5 * np.sin(2 * np.pi * 9 * np.arange(n4) / SR)) ** 4, 2000, 7000) * M.env(n4, 0.05, 0.1), B[4] + 1.75, -32)
    # 5: an electric storm in his brain; the heartbeat pounding under it
    beats(B[5], B[6], 180, -21)
    for j in range(14): zap(B[5] + 0.3 + j * 0.21 + 0.05 * np.sin(j * 3.1), -24 - 3 * (j % 3), 50 + j)
    # 6: five hours go by: a long falling whoosh, the heartbeat slowing
    M.fx_(S.whoosh(2.6, 2400, 300), B[6] + 0.2, -27)
    for j, tt_ in enumerate([0.3, 0.75, 1.25, 1.85, 2.5]): thump(B[6] + tt_, -26 - j)
    M.shape(B[7] - 0.05, B[7] + 0.6, -4, 0.1)

elif name == 'cola':
    from studio.sfx import foley as F
    def fol(nm, **kw):
        return np.asarray(F.Track.make(nm, **kw), float)
    def hiss(t, dur, db=-24, lo=2500, hi=9000, seed=0, a=0.01, r=0.3):
        M.fx_(M.noise(dur, lo, hi, seed, a, r), t, db)
    def fizzle(t, dur, db=-30, seed=0):                           # carbonation: tiny dense pops
        n = int(dur * SR); g = np.random.default_rng(seed)
        M.fx_(S.bp(g.standard_normal(n) * (g.random(n) < 0.03), 3000, 12000) * M.env(n, 0.02, 0.4), t, db)
    def gulp(t, db=-24, seed=0):
        n = int(0.16 * SR); tt = np.arange(n) / SR; g = np.random.default_rng(seed)
        x = S.bp(g.standard_normal(n), 120, 700) * np.exp(-tt / 0.05) + 0.6 * np.sin(2 * np.pi * (180 - 400 * tt) * tt) * np.exp(-tt / 0.06)
        M.fx_(S.norm(x), t, db)
    END = B[-1] + DUR[-1]
    # 7: he grabs the next can
    M.fx_(fol('clink'), B[7] + 0.75, -28)
    # 0: the can's just been cracked: a sharp pssht and fizz (frame one), then gulps
    hiss(B[0], 0.5, -19, 2500, 11000, 3, 0.002, 0.35); fizzle(B[0], 1.6, -26, 4)
    for j in range(5): gulp(B[0] + 1.55 + j * 0.42, -23, 10 + j)
    # 1: ten sugar cubes clack onto the tower
    for i in range(10): M.fx_(S.pop_note(72 + (i % 3), 0.05), B[1] + 0.15 + 0.19 * (i + 1) - 0.02, -30)
    # 2: the daily max line: a warning buzz
    nn = int(0.5 * SR); tq = np.arange(nn) / SR
    M.fx_(S.bp(np.sign(np.sin(2 * np.pi * 110 * tq)), 100, 2500) * M.env(nn, 0.01, 0.1) * 0.4, B[2] + 0.12, -29)
    # 3: x-ray: the sugar rush (rising whoosh), insulin (soft pops)
    M.fx_(S.whoosh(1.3, 300, 2600), B[3] + 0.1, -26)
    for j in range(6): M.fx_(S.pop_note(64 + 2 * (j % 3), 0.08), B[3] + 1.6 + j * 0.16, -31)
    M.fx_(S.whoosh(1.2, 2200, 400), B[3] + 2.4, -29)
    # 4: the tooth: three sips slosh over it; the acid fizzes on the enamel
    for s_ in (0.15, 1.35, 2.55): M.fx_(fol('splash'), B[4] + s_, -27); fizzle(B[4] + s_ + 0.2, 0.9, -28, int(s_ * 10))
    # 5: the extra sugar is stored as fat: low soft blobs
    for j in range(7): M.fx_(S.pop_note(40 + j % 3, 0.14), B[5] + 0.7 + j * 0.42, -30)
    # 6: weak muscles: a slow heavy heartbeat; the can slips and clatters on the floor, rolls, spills
    for j in range(5): M.fx_(S.impact(0.32), B[6] + 0.3 + j * 0.85, -27); M.fx_(S.impact(0.24), B[6] + 0.45 + j * 0.85, -32)
    td = B[6] + 2.5 + 0.47
    M.fx_(fol('clink'), td, -21); M.fx_(fol('thud'), td, -27); M.fx_(fol('clink'), td + 0.18, -28); fizzle(td + 0.1, 1.0, -29, 61)
    M.shape(B[7] - 0.05, B[7] + 0.6, -4, 0.1)

elif name == 'monoxide':
    from studio.sfx import foley as F
    def fol(nm, **kw):
        return np.asarray(F.Track.make(nm, **kw), float)
    def hiss(t, dur, db=-24, lo=2500, hi=9000, seed=0, a=0.01, r=0.3):
        M.fx_(M.noise(dur, lo, hi, seed, a, r), t, db)
    def tone(f, dur, a=0.005, r=0.02):
        n = int(dur * SR); tt = np.arange(n) / SR; return np.sin(2 * np.pi * f * tt) * M.env(n, a, r)
    def thump(t, db=-20):
        M.fx_(S.impact(0.32), t, db); M.fx_(S.impact(0.24), t + 0.15, db - 5)
    def idle(t0, t1, db, seed=1):                                 # the truck's engine idling: a low throb at ~30 firings a second
        n = int((t1 - t0) * SR); tt = np.arange(n) / SR; g = np.random.default_rng(seed)
        x = S.bp(g.standard_normal(n), 40, 260) * (0.6 + 0.4 * np.sin(2 * np.pi * 29 * tt)) + 0.5 * np.sin(2 * np.pi * 58 * tt) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.7 * tt))
        M.fx_(S.norm(x) * M.env(n, 0.05, 0.05), t0, db)
    END = B[-1] + DUR[-1]
    # 7: the starter cranks, it catches, then idles
    n7 = int(0.75 * SR); tt = np.arange(n7) / SR
    M.fx_(S.bp(np.sign(np.sin(2 * np.pi * (11 + 2 * tt) * tt * 6)) * np.random.default_rng(3).standard_normal(n7) * 0.5 + np.sin(2 * np.pi * 95 * tt) * (0.5 + 0.5 * np.sin(2 * np.pi * 9 * tt)), 60, 1800) * M.env(n7, 0.02, 0.05), B[7] + 0.05, -26)
    M.fx_(fol('thud'), B[7] + 0.8, -26); M.fx_(S.whoosh(0.5, 120, 600), B[7] + 0.8, -26)
    idle(B[7] + 0.8, END, -24, 1); idle(0, B[2], -24, 2)
    hiss(B[1], DUR[1], -31, 600, 3000, 11, 0.3, 0.4)                  # 1: exhaust at the pipe
    M.fx_(S.whoosh(1.0, 1800, 300), B[1] + 1.9, -29)                   # the molecules fade out
    # 2: inside the blood: the rush of flow, a heartbeat, the oxygen knocked off (pops), CO locking on (clicks)
    M.fx_(M.rumble(DUR[2], f=38, seed=21), B[2], -27); hiss(B[2], DUR[2], -34, 200, 1200, 22, 0.3, 0.4)
    for j in range(5): thump(B[2] + 0.2 + j * 0.85, -27)
    for j in range(8): M.fx_(S.pop_note(70 + (j % 4), 0.07), B[2] + 1.3 + j * 0.16, -29); M.fx_(fol('clink'), B[2] + 1.35 + j * 0.16, -38)
    # 3: x-ray: the heartbeat slows, a low tone sinks
    idle(B[3], B[4], -32, 3)
    for j, tt_ in enumerate([0.2, 0.95, 1.8, 2.75]): thump(B[3] + tt_, -22 - j)
    n3 = int(DUR[3] * SR); tq = np.arange(n3) / SR; f = 110 * 2 ** (-tq / DUR[3]); M.fx_(np.sin(2 * np.pi * np.cumsum(f) / SR) * M.env(n3, 0.3, 0.3) * 0.5, B[3], -30)
    # 4-5: headache and dizziness: the engine goes muffled, a ringing grows; then everything fades out as he passes out
    idle(B[4], B[6] - 0.3, -30, 4)
    n45 = int((B[6] - B[4]) * SR); tq = np.arange(n45) / SR; k = tq / tq[-1]
    ring = np.sin(2 * np.pi * 3900 * tq) * (0.15 + 0.85 * k) * (1 - np.clip((tq - (tq[-1] - 0.5)) / 0.5, 0, 1)); M.fx_(ring * 0.4, B[4], -33)
    for j in range(5): thump(B[4] + 0.3 + j * 1.0, -25 - j)
    M.fx_(S.whoosh(1.6, 900, 120), B[5] + 1.6, -27)
    # 6: open door, still idling (outside air); then the CO alarm: four beeps, a pause
    idle(B[6], B[6] + 2.2, -27, 6)
    for rep in range(2):
        for j in range(4):
            nn = int(0.12 * SR); tq = np.arange(nn) / SR
            M.fx_(np.sin(2 * np.pi * 3200 * tq) * M.env(nn, 0.004, 0.02) * 0.5, B[6] + 2.25 + rep * 1.25 + j * 0.25, -27)
    M.shape(B[7] - 0.05, B[7] + 0.6, -4, 0.1)

elif name == 'starve':
    from studio.sfx import foley as F
    def fol(nm, **kw):
        return np.asarray(F.Track.make(nm, **kw), float)
    def hiss(t, dur, db=-24, lo=2500, hi=9000, seed=0, a=0.01, r=0.3):
        M.fx_(M.noise(dur, lo, hi, seed, a, r), t, db)
    def thump(t, db=-20):
        M.fx_(S.impact(0.32), t, db); M.fx_(S.impact(0.24), t + 0.15, db - 5)
    def gulp(t, db=-24, seed=0):
        n = int(0.16 * SR); tt = np.arange(n) / SR; g = np.random.default_rng(seed)
        x = S.bp(g.standard_normal(n), 120, 700) * np.exp(-tt / 0.05) + 0.6 * np.sin(2 * np.pi * (180 - 400 * tt) * tt) * np.exp(-tt / 0.06)
        M.fx_(S.norm(x), t, db)
    def bed(nm, t0, t1, db):
        n = int((t1 - t0) * SR); x = np.asarray(F.REG[nm]['fn'](t1 - t0), float)[:, :n]
        M.fx_(x / (np.abs(x).max() + 1e-9) * M.env(n, 0.3, 0.3), t0, db)
    END = B[-1] + DUR[-1]
    # the woods all through: wind in the pines; crickets when it's dark
    bed('wind', 0, END, -30); bed('crickets', 0, B[1], -33); bed('crickets', B[7], END, -33); bed('crickets', B[1], B[2], -31)
    # 0: the empty bottle shaken out: plastic rattles, one drop
    for j in range(9):
        n = int(0.05 * SR); M.fx_(S.bp(np.random.default_rng(j).standard_normal(n), 1500, 7000) * M.env(n, 0.002, 0.03), B[0] + 1.05 + j * 0.14, -29)
    M.fx_(S.pop_note(88, 0.06), B[0] + 1.5 + 0.38, -28)
    # 1: three days and nights race by: three whooshes; his heartbeat
    for j in range(3): M.fx_(S.whoosh(0.9, 400 + 200 * j, 2400), B[1] + 0.3 + j * DUR[1] / 3, -28)
    for j in range(5): thump(B[1] + 0.4 + j * 0.75, -29)
    # 2: x-ray: the kidneys fail: a sinking tone; a fast, faint heartbeat
    n2 = int(DUR[2] * SR); tq = np.arange(n2) / SR; f = 140 * 2 ** (-tq / DUR[2]); M.fx_(np.sin(2 * np.pi * np.cumsum(f) / SR) * M.env(n2, 0.3, 0.3) * 0.5, B[2], -28)
    for j in range(int(DUR[2] / 0.5)): thump(B[2] + 0.2 + j * 0.5, -30)
    # 3: the stream babbling; he drinks
    hiss(B[3] - 0.05, DUR[3] + 0.1, -28, 300, 3000, 31, 0.15, 0.2)
    for j in range(3): gulp(B[3] + 1.3 + j * 0.35, -23, 30 + j)
    # 4: the fuel switches: a whoosh; the fat burns (soft sizzle)
    M.fx_(S.whoosh(0.8, 300, 2200), B[4] + 1.3, -27); hiss(B[4] + 1.4, DUR[4] - 1.4, -33, 2500, 9000, 41, 0.2, 0.3)
    # 5: the muscle wastes: a low groan of a tone, the heartbeat slowing
    n5 = int(DUR[5] * SR); tq = np.arange(n5) / SR; M.fx_(S.bp(np.sin(2 * np.pi * 73 * tq) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.8 * tq)), 40, 400) * M.env(n5, 0.3, 0.4), B[5], -29)
    for j in range(4): thump(B[5] + 0.3 + j * 0.95, -27 - j)
    # 6: a knife scratching tally marks on the bark, faster and faster
    k = 0.0; tt_ = B[6] + 0.25
    while tt_ < B[7] - 0.3:
        n = int(0.06 * SR); M.fx_(S.bp(np.random.default_rng(int(tt_ * 100)).standard_normal(n), 1200, 5000) * M.env(n, 0.003, 0.04), tt_, -28); tt_ += max(0.05, 0.22 - 0.05 * (tt_ - B[6]))
    M.shape(B[7] - 0.05, B[7] + 0.6, -4, 0.1)


elif name == 'brokenheart':
    from studio.sfx import foley as F
    def fol(nm, **kw):
        return np.asarray(F.Track.make(nm, **kw), float)
    def hiss(t, dur, db=-24, lo=2500, hi=9000, seed=0, a=0.01, r=0.3):
        M.fx_(M.noise(dur, lo, hi, seed, a, r), t, db)
    def tone(f, dur, a=0.005, r=0.02):
        n = int(dur * SR); tt = np.arange(n) / SR; return np.sin(2 * np.pi * f * tt) * M.env(n, a, r)
    def thump(t, db=-20, k=1.0):
        M.fx_(S.impact(0.32 * k), t, db); M.fx_(S.impact(0.24 * k), t + 0.15, db - 5)
    def beats(t0, t1, bpm, db, fade=0.0):
        j, t = 0, t0
        while t < t1 - 0.1:
            thump(t, db - fade * (t - t0) / max(1e-3, t1 - t0)); j += 1; t = t0 + j * 60.0 / bpm
    def buzz(t, db=-24):
        n = int(0.32 * SR); tt = np.arange(n) / SR
        M.fx_(S.bp(np.sign(np.sin(2 * np.pi * 170 * tt)) * 0.5, 90, 900) * M.env(n, 0.01, 0.04), t, db)
    END = B[-1] + DUR[-1]
    # 7: the text comes in: two buzzes and a soft chime
    buzz(B[7] + 0.1); buzz(B[7] + 0.5)
    for j, m in enumerate((79, 84)): M.fx_(S.bell(m, 0.5, dec=0.25), B[7] + 0.15 + j * 0.1, -30)
    # 0: the shock: a deep hit, the phone thuds onto the rug, his heart starts to pound
    M.fx_(S.impact(0.9), B[0] + 0.2, -16); M.fx_(S.whoosh(0.9, 900, 120), B[0] + 0.15, -24)
    M.fx_(fol('thud'), B[0] + 0.72, -22); M.fx_(fol('clink'), B[0] + 0.75, -34)
    beats(B[0] + 0.9, B[1], 120, -24)
    # 1-2: x-ray: a hard fast heartbeat; then adrenaline floods in: a rising rush and an electric fizz
    M.fx_(S.whoosh(0.6, 300, 2400), B[1] - 0.15, -26)
    beats(B[1] + 0.1, B[3], 130, -22)
    n2 = int(DUR[2] * SR); tq = np.arange(n2) / SR; f = 90 * 2 ** (1.5 * tq / DUR[2]); M.fx_(np.sin(2 * np.pi * np.cumsum(f) / SR) * M.env(n2, 0.3, 0.2) * 0.5, B[2], -29)
    hiss(B[2] + 0.2, DUR[2] - 0.2, -31, 3000, 10000, 23, 0.6, 0.2)
    # 3: the big heart: a low stretching groan as its bottom balloons; a clay knock when the pot shows up
    n3 = int(2.0 * SR); tq = np.arange(n3) / SR; f = 70 * 2 ** (-0.6 * tq / 2.0)
    M.fx_(S.bp(np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.6 + 0.4 * np.sin(2 * np.pi * 7 * tq)), 40, 600) * M.env(n3, 0.2, 0.3), B[3] + 0.3, -25)
    beats(B[3] + 0.2, B[4], 90, -27)
    M.fx_(fol('thud'), B[3] + 2.05, -27); M.fx_(S.pop_note(62, 0.08), B[3] + 2.05, -27)
    # 4: it can't pump right: weak, muffled beats over a low drone
    M.fx_(M.rumble(DUR[4], f=36, seed=41), B[4], -30); beats(B[4] + 0.2, B[5], 70, -29, 4)
    # 5: dialing 911 (three tones), then it rings
    for j, fq in enumerate((1209, 941, 941)): M.fx_((tone(fq, 0.12) + tone(fq * 0.75, 0.12)) * 0.4, B[5] + 0.3 + j * 0.22, -27)
    for j in range(2):
        nn = int(0.9 * SR); tq = np.arange(nn) / SR; M.fx_((np.sin(2 * np.pi * 440 * tq) + np.sin(2 * np.pi * 480 * tq)) * 0.25 * M.env(nn, 0.01, 0.05), B[5] + 1.2 + j * 1.4, -30)
    beats(B[5] + 0.1, B[6], 110, -29)
    # 6: weeks pass: the heart finds its shape, the beat comes back strong and steady
    M.fx_(S.whoosh(1.0, 300, 1800), B[6] + 0.1, -28); beats(B[6] + 0.3, B[7] - 0.2, 72, -25)
    for j, m in enumerate((67, 71, 74)): M.fx_(S.bell(m, 1.2, dec=0.8), B[6] + 2.2 + j * 0.12, -33)
    M.shape(B[7] - 0.05, B[7] + 0.6, -4, 0.1)


elif name == 'bruise':
    from studio.sfx import foley as F
    def fol(nm, **kw):
        return np.asarray(F.Track.make(nm, **kw), float)
    def hiss(t, dur, db=-24, lo=2500, hi=9000, seed=0, a=0.01, r=0.3):
        M.fx_(M.noise(dur, lo, hi, seed, a, r), t, db)
    def crack(t, db=-22, seed=0):                                   # a tiny vessel popping
        n = int(0.05 * SR); M.fx_(S.bp(np.random.default_rng(seed).standard_normal(n), 900, 5000) * M.env(n, 0.001, 0.03), t, db); M.fx_(S.pop_note(76 + seed % 5, 0.05), t, db - 4)
    def ooze(t, dur, db=-30, seed=0):                               # blood seeping out: a low wet gurgle
        n = int(dur * SR); tt = np.arange(n) / SR; g = np.random.default_rng(seed)
        x = S.bp(g.standard_normal(n), 80, 500) * (0.5 + 0.5 * np.sin(2 * np.pi * 5 * tt + 3 * np.sin(2 * np.pi * 0.7 * tt)))
        M.fx_(S.norm(x) * M.env(n, 0.2, 0.4), t, db)
    def step(t, db=-28):
        M.fx_(fol('thud'), t, db)
    END = B[-1] + DUR[-1]
    # 7: the room: a soft thumb tap on the phone now and then
    for j in range(3): M.fx_(S.pop_note(96, 0.02), B[7] + 0.6 + j * 0.9, -36)
    # 0: a step, then the shin cracks into the table: a hard wooden knock and a thump; then a time-skip whoosh (next day)
    step(B[0] + 0.05, -30)
    M.fx_(S.impact(0.7), B[0] + 0.42, -12); M.fx_(fol('thud'), B[0] + 0.42, -16); M.fx_(fol('clink'), B[0] + 0.44, -30)
    M.fx_(S.whoosh(0.9, 300, 2600), B[0] + 2.0, -26); M.fx_(S.bell(77, 0.8, dec=0.5), B[0] + 2.35, -32)
    # 1: in the skin: the edge comes down hard; vessels pop; blood oozes out
    M.fx_(S.whoosh(0.35, 1200, 200), B[1] + 0.0, -26); M.fx_(S.impact(0.6), B[1] + 0.35, -13)
    for j in range(4): crack(B[1] + 0.37 + j * 0.05, -22 - 2 * j, j)
    ooze(B[1] + 0.5, DUR[1] - 0.5, -27, 11)
    # 2: the bruise darkens: a low tone sinks as it goes from red to purple
    n2 = int(DUR[2] * SR); tq = np.arange(n2) / SR; f = 220 * 2 ** (-0.8 * tq / DUR[2]); M.fx_(np.sin(2 * np.pi * np.cumsum(f) / SR) * M.env(n2, 0.3, 0.3) * 0.5, B[2], -30)
    ooze(B[2], DUR[2] * 0.6, -33, 12)
    # 3: days pass: a ticking clock, a brightening chime as it heals and fades
    for j in range(int(DUR[3] * 4)): M.fx_(M.tick(), B[3] + j * 0.25, -29)
    for j, m in enumerate((72, 76, 79, 84)): M.fx_(S.bell(m, 1.0, dec=0.6), B[3] + 0.6 + j * 0.9, -33)
    # 4: the question: a curious two-note sting
    for j, m in enumerate((67, 70)): M.fx_(S.bell(m, 0.6, dec=0.4), B[4] + 0.15 + j * 0.18, -30)
    # 5: older, thinner skin: a slow shrinking whoosh; a light tap still pops a vessel
    M.fx_(S.whoosh(1.6, 1800, 300), B[5] + 0.2, -28)
    M.fx_(S.impact(0.25), B[5] + 2.1, -22); crack(B[5] + 2.12, -22, 3); ooze(B[5] + 2.2, DUR[5] - 2.2, -29, 13)
    # 6: pills rattle in the bottle; then a warning tone
    for j in range(7):
        n = int(0.04 * SR); M.fx_(S.bp(np.random.default_rng(60 + j).standard_normal(n), 2000, 8000) * M.env(n, 0.002, 0.02), B[6] + 0.3 + j * 0.07, -28)
    for j in range(2):
        nn = int(0.25 * SR); tq = np.arange(nn) / SR; M.fx_(np.sin(2 * np.pi * 880 * tq) * M.env(nn, 0.01, 0.08) * 0.4, B[6] + 2.3 + j * 0.35, -30)
    M.shape(B[7] - 0.05, B[7] + 0.6, -4, 0.1)


elif name == 'screens':
    from studio.sfx import foley as F
    def fol(nm, **kw):
        return np.asarray(F.Track.make(nm, **kw), float)
    def hiss(t, dur, db=-24, lo=2500, hi=9000, seed=0, a=0.01, r=0.3):
        M.fx_(M.noise(dur, lo, hi, seed, a, r), t, db)
    END = B[-1] + DUR[-1]
    def warble(t0, t1, db, k0=1.0, k1=1.0):
        # the rainbow waves: two close tones beating against each other (the sound of two grids out of step), a slow wobble on top
        n = int((t1 - t0) * SR); tt = np.arange(n) / SR; kk = k0 + (k1 - k0) * tt / max(1e-3, t1 - t0)
        y = (np.sin(2 * np.pi * 330 * tt + 0.8 * np.sin(2 * np.pi * 0.7 * (tt + t0))) + np.sin(2 * np.pi * 333.2 * tt)) * 0.3 + 0.15 * np.sin(2 * np.pi * 660.5 * tt)
        M.fx_(S.bp(y, 150, 2400) * kk * M.env(n, 0.05, 0.05), t0, db)
    # 9 -> 0 (one sound across the loop): the TV's beach show (soft waves) and the waves' warble on his phone
    M.fx_(fol('waves', dur=B[1] + 0.1), 0.0, -33)
    warble(0.0, B[1] - 0.05, -31)
    for j, fq in enumerate((1320, 1760)): M.fx_(fol('beep', dur=0.06, f=fq), 0.12 + j * 0.09, -34)      # the phone starts recording
    # 1: the dive into the TV: a rising whoosh, then the hum and whine of millions of tiny lights
    M.fx_(S.whoosh(1.4, 300, 3200), B[1] - 0.1, -24)
    n1 = int((DUR[1] - 0.8) * SR); tq = np.arange(n1) / SR
    M.fx_((S.bp(np.sign(np.sin(2 * np.pi * 120 * tq)) * 0.3, 100, 1200) + 0.2 * np.sin(2 * np.pi * 7800 * tq)) * M.env(n1, 0.4, 0.2), B[1] + 0.8, -32)
    # 2: the sensor: light lands on the squares (tiny pings), a low chip hum
    M.fx_(M.rumble(DUR[2], f=55, seed=7), B[2], -33)
    rng = np.random.default_rng(5)
    for j in range(14): M.fx_(S.bell(int(rng.integers(86, 98)), 0.25, dec=0.12), B[2] + 0.3 + j * (DUR[2] - 0.5) / 14, -36 - 3 * rng.random())
    # 3: the top grid slides in (a soft slide), then the two grids go out of step: the beating tones slow-wobble in
    M.fx_(S.whoosh(0.9, 600, 1800), B[3] + 0.05, -27)
    n3 = int((DUR[3] - 0.9) * SR); tq = np.arange(n3) / SR; df = 0.2 + 5.0 * (tq / (DUR[3] - 0.9)) ** 1.5
    M.fx_(S.bp((np.sin(2 * np.pi * 220 * tq) + np.sin(2 * np.pi * np.cumsum(220 + df) / SR)) * 0.35, 120, 1500) * M.env(n3, 0.3, 0.1), B[3] + 0.9, -28)
    # 4: the two rings: bright (a high ding), dark (a low knock)
    M.fx_(S.bell(91, 0.6, dec=0.3), B[4] + 0.2, -28); M.fx_(fol('thud'), B[4] + 0.75, -27); M.fx_(S.bell(67, 0.4, dec=0.2), B[4] + 0.75, -31)
    n4 = int(DUR[4] * SR); tq = np.arange(n4) / SR
    M.fx_(S.bp((np.sin(2 * np.pi * 220 * tq) + np.sin(2 * np.pi * 225 * tq)) * 0.35, 120, 1500) * M.env(n4, 0.05, 0.2), B[4], -31)
    # 5: the color filters drop in: a rising rainbow arpeggio and a sparkle
    for j, m in enumerate((72, 76, 79, 84, 88, 91)): M.fx_(S.bell(m, 0.5, dec=0.3), B[5] + 0.25 + j * 0.12, -30)
    hiss(B[5] + 0.3, DUR[5] - 0.5, -36, 5000, 12000, 31, 0.4, 0.4)
    warble(B[5] + 1.2, B[6] - 0.05, -34, 0.3, 1.0)
    # 6: the dark bars roll (a low electric buzz), then slow motion: a soft thump each time the screen comes back on
    n6 = int(1.6 * SR); tq = np.arange(n6) / SR
    M.fx_(S.bp(np.sign(np.sin(2 * np.pi * 60 * tq)) * 0.3, 60, 700) * M.env(n6, 0.2, 0.15), B[6] + 0.1, -31)
    M.fx_(S.whoosh(0.5, 2000, 200), B[6] + 1.45, -27)
    tt6 = 0.0
    while tt6 < DUR[6] - 1.6 - 0.1:
        M.fx_(fol('thud'), B[6] + 1.6 + tt6, -29); M.fx_(S.bell(96, 0.08, dec=0.04), B[6] + 1.6 + tt6, -38); tt6 += 1 / 2.4
    # 7: the rows are read top to bottom: a scanner sweep per pass, a click as the screen flips on or off
    for j in range(3):
        if B[7] + j * 1.6 < B[8] - 0.2:
            M.fx_(S.whoosh(min(1.5, B[8] - (B[7] + j * 1.6)), 400, 4000), B[7] + j * 1.6, -30)
    tc = 0.0
    while tc < DUR[7] - 0.05:
        M.fx_(fol('tick'), B[7] + tc, -33); tc += 0.5 / 1.9
    # 8: he tilts the phone (a soft swish), steps back twice; the warble fades away
    M.fx_(S.whoosh(0.5, 900, 2500), B[8] + 0.1, -30)
    for j, t in enumerate((0.95, 1.35)): M.fx_(fol('step'), B[8] + t, -27)
    warble(B[8], B[8] + 2.0, -32, 1.0, 0.0)
    M.fx_(fol('waves', dur=DUR[8]), B[8], -35)
    # 9: the title (a sting), he steps back in, the waves come back on his phone (into beat 0)
    M.fx_(fol('waves', dur=DUR[9]), B[9], -34)
    for j, t in enumerate((1.75, 2.15)): M.fx_(fol('step'), B[9] + t, -27)
    warble(B[9] + 2.4, END, -31, 0.0, 1.0)


elif name == 'moon':
    from studio.sfx import foley as F
    def fol(nm, **kw):
        return np.asarray(F.Track.make(nm, **kw), float)
    def chirps(t0, t1, db=-36, seed=0):                                # a cricket or two (night)
        rng = np.random.default_rng(seed); t = t0
        while t < t1 - 0.3:
            n = int(0.09 * SR); tt = np.arange(n) / SR
            M.fx_(np.sin(2 * np.pi * 4300 * tt) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 45 * tt))) * M.env(n, 0.005, 0.02), t, db); t += 0.35 + 0.5 * rng.random()
    def drone(t, dur, f=46, db=-30, seed=0):
        M.fx_(M.rumble(dur, f=f, seed=seed), t, db)
    END = B[-1] + DUR[-1]
    # the dock: water lapping on the pilings under every dock beat
    for b_ in (0, 2, 4, 9): M.fx_(fol('hull', dur=DUR[b_]), B[b_], -31)
    # 0: the moon flickers out: a glassy shimmer, a deep soft "whump" as the light drops; the bobber ducks under
    for j, m in enumerate((88, 84, 79)): M.fx_(S.bell(m, 0.4, dec=0.2), B[0] + 0.12 + j * 0.13, -31)
    M.fx_(S.impact(0.7), B[0] + 0.62, -19); M.fx_(S.whoosh(1.0, 1400, 90), B[0] + 0.3, -26)
    M.fx_(S.pop_note(58, 0.06), B[0] + 0.3, -29)
    # 1: space: a low hum; the moon pops; its last light streams down to Earth (a rising shimmer that cuts off when it lands)
    drone(B[1], DUR[1], 40, -31, 3)
    M.fx_(S.pop_note(70, 0.1), B[1] + 0.35, -24); M.fx_(S.whoosh(0.5, 3000, 600), B[1] + 0.3, -28)
    n1 = int(1.6 * SR); tq = np.arange(n1) / SR; f = 600 * 2 ** (1.2 * tq / 1.6)
    M.fx_(np.sin(2 * np.pi * np.cumsum(f) / SR) * M.env(n1, 0.3, 0.03) * 0.4, B[1] + 0.35, -32)
    # 2: the tide drains away: a sucking, falling wash and a creak of the dock
    M.fx_(S.whoosh(DUR[2] - 0.3, 900, 120), B[2] + 0.2, -27)
    # 3: space: a slow swell as the bulge shrinks
    drone(B[3], DUR[3], 44, -31, 5); M.fx_(S.whoosh(2.0, 200, 1200), B[3] + 0.5, -29)
    # 4: the dark: the sea, a cricket, very little else
    chirps(B[4] + 0.3, B[5], -37, 4)
    # 5: the beach: little sand scratches, the far waves
    M.fx_(fol('waves', dur=DUR[5]), B[5], -35)
    rng = np.random.default_rng(9)
    for j in range(26): M.fx_(M.noise(0.04, 2500, 8000, 50 + j, 0.003, 0.03), B[5] + 0.2 + rng.random() * (DUR[5] - 0.4), -36)
    # 6: the reef: muffled underwater hum and small bubbles
    drone(B[6], DUR[6], 55, -30, 7)
    for j in range(9): M.fx_(S.pop_note(76 + (j * 5) % 12, 0.04), B[6] + 0.3 + j * DUR[6] / 10, -34)
    # 7: the tilt swings over: a long rising groan under the number (the house chime marks the reveal)
    n7 = int(2.6 * SR); tq = np.arange(n7) / SR; f = 50 * 2 ** (1.0 * tq / 2.6)
    M.fx_(S.bp(np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.7 + 0.3 * np.sin(2 * np.pi * 5 * tq)), 30, 700) * M.env(n7, 0.3, 0.4), B[7] + 0.45, -26)
    # 8: cold wind on the side that hardly sees the Sun
    M.fx_(fol('wind', dur=DUR[8]), B[8], -32)
    # 9: the dark dock again; at the end the moon comes back with the same shimmer (into beat 0)
    chirps(B[9] + 0.2, END - 1.2, -37, 11)
    for j, m in enumerate((79, 84, 88)): M.fx_(S.bell(m, 0.4, dec=0.2), END - 0.85 + j * 0.13, -32)


elif name == 'sled':
    from studio.sfx import foley as F
    def fol(nm, **kw):
        return np.asarray(F.Track.make(nm, **kw), float)
    def roar(t, dur, db, a=0.05, r=0.3, seed=0):                       # rocket roar: wide noise with a low rumble under it
        M.fx_(M.noise(dur, 60, 3000, seed, a, r), t, db); M.fx_(M.rumble(dur, f=38, seed=seed + 1), t, db - 3)
    def beep(t, f, dur=0.12, db=-28):
        n = int(dur * SR); tt = np.arange(n) / SR; M.fx_(np.sin(2 * np.pi * f * tt) * M.env(n, 0.004, 0.03), t, db)
    END = B[-1] + DUR[-1]
    # 0-2: ignition (a hit and a roar that keeps building), wind rising with the speed
    M.fx_(S.impact(0.9), B[0] + 0.0, -18); roar(B[0], B[3] - B[0] + 0.6, -25, 0.02, 0.6, 3)
    n = int((B[3] - B[0]) * SR); tq = np.arange(n) / SR
    M.fx_(M.noise(B[3] - B[0], 400, 6000, 7, 0.5, 0.2) * (tq / tq[-1]) ** 1.5, B[0], -27)
    M.fx_(S.whoosh(0.8, 200, 3000), B[1] - 0.2, -27); M.fx_(S.whoosh(0.8, 300, 4000), B[2] - 0.2, -27)
    # 3: the rockets burn out; just the wind tearing past
    M.fx_(M.noise(DUR[3], 300, 7000, 9, 0.05, 0.5), B[3], -27); M.fx_(S.whoosh(0.5, 4000, 300), B[3] + 0.6, -30)
    # 4: SLOW MOTION: the scoop hits the water: a deep, stretched boom and a low hiss
    M.fx_(S.impact(1.0), B[4] + 0.05, -19); drone_n = int(DUR[4] * SR); tq = np.arange(drone_n) / SR
    M.fx_(np.sin(2 * np.pi * np.cumsum(55 * 2 ** (-0.5 * tq / DUR[4])) / SR) * M.env(drone_n, 0.05, 0.4) * 0.6, B[4], -26)
    M.fx_(M.noise(DUR[4], 150, 1200, 11, 0.2, 0.4), B[4] + 0.1, -30)
    # 5: the stop: a roar of spray and a slam, then silence
    M.fx_(M.noise(1.6, 300, 8000, 13, 0.02, 0.5), B[5], -24); M.fx_(S.impact(0.8), B[5] + 0.3, -20); M.fx_(fol('thud'), B[5] + 0.35, -24)
    # 6: REPLAY at 46 g: slowed, a heavy heartbeat under a low swell
    for j in range(3): M.fx_(S.impact(0.32), B[6] + 0.3 + j * 1.1, -25); M.fx_(S.impact(0.24), B[6] + 0.45 + j * 1.1, -29)
    M.fx_(S.whoosh(DUR[6] - 0.4, 120, 600), B[6] + 0.2, -30)
    # 7: the eye: a high ringing that fades as it goes dark
    n7 = int(DUR[7] * SR); tq = np.arange(n7) / SR
    M.fx_(np.sin(2 * np.pi * 3800 * tq) * M.env(n7, 0.3, 0.8) * 0.25, B[7], -32); M.fx_(S.impact(0.4), B[7] + 0.2, -26)
    # 8: the 1954 newsreel: a projector's chatter, then today's seat belt clicks in
    t8 = B[8] + 0.1
    while t8 < B[8] + DUR[8] * 0.55: M.fx_(fol('tick'), t8, -36); t8 += 1 / 12
    M.fx_(M.noise(DUR[8] * 0.55, 80, 500, 17, 0.05, 0.1), B[8], -36)
    tc = B[8] + DUR[8] * (0.55 + 0.45 * 0.72); M.fx_(S.pop_note(76, 0.03), tc, -24); M.fx_(fol('clink'), tc + 0.01, -26)
    M.fx_(S.whoosh(0.6, 2000, 800), B[8] + DUR[8] * 0.6, -32)
    # 9: the countdown: three beeps and a high one, then the rockets catch (into beat 0)
    for j in range(3): beep(END - 2.35 + j * 0.6, 880)
    beep(END - 0.55, 1320, 0.25, -27)
    M.fx_(fol('wind', dur=DUR[9]), B[9], -36)

elif name == 'jet':
    from studio.sfx import foley as F
    def fol(nm, **kw):
        return np.asarray(F.Track.make(nm, **kw), float)
    END = B[-1] + DUR[-1]
    def wind(t, dur, db, seed=0, lo=150, hi=5000, rise=0.0):     # air tearing past; rise > 0 swells toward the end
        n = int(dur * SR); x = M.noise(dur, lo, hi, seed, 0.15, 0.3)[:n]
        if rise: x = x * (0.4 + 0.6 * (np.arange(len(x)) / max(1, len(x) - 1)) ** rise)
        M.fx_(x, t, db)
    def whine(t, dur, db, f=3600):                                 # jet engine whine
        n = int(dur * SR); tt = np.arange(n) / SR; M.fx_(np.sin(2 * np.pi * f * tt + 0.3 * np.sin(2 * np.pi * 0.7 * tt)) * M.env(n, 0.3, 0.3) * 0.3, t, db)
    def clacker(t, dur, db=-31):                                   # the overspeed warning: a fast mechanical clacking
        k = 0.0
        while k < dur: M.fx_(fol('tick'), t + k, db); k += 1 / 11
    def thump(t, db=-27): M.fx_(S.impact(0.35), t, db)
    def static(t, dur, db=-30): M.fx_(M.noise(dur, 900, 3500, int(t * 10), 0.01, 0.05), t, db)
    def dive(t, dur, o=0.0):
        wind(t, dur, -24 + o, 3, 120, 6000, 1.2); M.fx_(M.rumble(dur, f=34, seed=5), t, -30 + o); whine(t, dur, -34 + o, 4200); clacker(t + 0.2, dur - 0.3, -33 + o)
    # 0 the dive / 5 the dive / the loop's last second
    dive(B[0], DUR[0]); dive(B[5], DUR[5]); dive(END - 1.0, 1.0, -5)   # the loop's last second sat 2 dB hot over the music's end (ears, 2026-11-02)
    # 1 cruise: smooth engine hum   2 the storm ahead: far thunder
    whine(B[1], DUR[1], -36, 3400); M.fx_(M.rumble(DUR[1], f=40, seed=7), B[1], -38); M.fx_(fol('wind', dur=DUR[1] + DUR[2]), B[1], -38)
    M.fx_(M.rumble(2.6, f=30, seed=9), B[2] + 1.2, -27); M.fx_(M.rumble(2.0, f=26, seed=10), B[2] + 3.0, -30)
    # 3 ice and turbulence: rain/ice hiss, bumps   4 the climb request, then mayday (radio static), the nose drops
    M.fx_(M.noise(DUR[3] + DUR[4], 1500, 9000, 21, 0.3, 0.3), B[3], -31); wind(B[3], DUR[3] + DUR[4], -32, 22, 200, 3000)
    for j in range(7): thump(B[3] + 0.4 + j * 0.92 + 0.2 * np.sin(j * 2.1), -28 - (j % 3))
    static(B[4] + 0.05, 0.35); static(B[4] + DUR[4] * 0.55, 0.45, -29); wind(B[4] + DUR[4] * 0.55, DUR[4] * 0.45, -27, 23, 150, 6000, 1.5)
    # 6 Greenacres: wind, then a deep far boom and a long low rumble (kept low: nine people died)
    tI = B[6] + DUR[6] * 0.32
    wind(B[6], tI - B[6], -32, 25, 600, 6000, 2.0); M.fx_(S.impact(1.0), tI, -23); M.fx_(M.rumble(DUR[6] - (tI - B[6]), f=28, seed=27), tI, -27)
    # 7 the dark stage: a low drone
    n7 = int(DUR[7] * SR); tq = np.arange(n7) / SR; M.fx_(np.sin(2 * np.pi * 55 * tq) * M.env(n7, 0.6, 0.8) * 0.4, B[7], -33)
    # 8 storm gust: a heavy whoosh down, buffeting   9 overspeed: wind rising, the clacker
    M.fx_(S.whoosh(1.0, 1400, 200), B[8] + DUR[8] * 0.12, -25); wind(B[8], DUR[8], -31, 31, 150, 4000); thump(B[8] + DUR[8] * 0.3); thump(B[8] + DUR[8] * 0.45, -29)
    wind(B[9], DUR[9], -26, 33, 150, 7000, 1.3); clacker(B[9] + DUR[9] * 0.5, DUR[9] * 0.5)
    # 10 ice crystals ticking into the probe, the sensor icing over   11 wind building again
    for j in range(40): M.fx_(fol('tick'), B[10] + 0.2 + j * DUR[10] / 44 + 0.03 * np.sin(j * 7.3), -37 + 3 * (j % 2))
    M.fx_(M.noise(DUR[10], 3000, 11000, 35, 0.3, 0.4), B[10], -36)
    wind(B[11], DUR[11], -29, 37, 150, 5000, 1.4)
    # 12 near the speed of sound: a deep shuddering buffet   13 flutter, then a sharp tear (slow motion: low and stretched)
    M.fx_(M.rumble(DUR[12], f=22, seed=41), B[12], -26); wind(B[12], DUR[12], -30, 42, 200, 6000)
    n13 = int(DUR[13] * 0.58 * SR); tq = np.arange(n13) / SR; M.fx_(M.noise(DUR[13] * 0.58, 50, 500, 43, 0.2, 0.05)[:n13] * (0.5 + 0.5 * np.sin(2 * np.pi * 9 * 0.35 * tq)) * (0.3 + 0.7 * tq / tq[-1]), B[13], -25)   # the tail buzzing (slowed)
    M.fx_(S.impact(0.7), B[13] + DUR[13] * 0.58, -24); M.fx_(S.whoosh(1.4, 2000, 150), B[13] + DUR[13] * 0.6, -29)
    # 14 the radar chart: soft data ticks   15 cruise hum, then the dive (into beat 0)
    for j in range(int(DUR[14] * 2.5)): M.fx_(fol('tick'), B[14] + 0.3 + j * 0.4, -38)
    whine(B[15], DUR[15] - 1.0, -37, 3400)
    M.shape(END - 4.2, END, -4.5, 0.4)          # the bed swelled ~4 dB over the last line (ears): hold it level with the rest
    M.shape(B[12], B[13], -1.5, 0.3)


elif name == 'af447':
    from studio.sfx import foley as F
    def fol(nm, **kw):
        return np.asarray(F.Track.make(nm, **kw), float)
    END = B[-1] + DUR[-1]
    def wind(t, dur, db, seed=0, lo=150, hi=5000, rise=0.0):
        n = int(dur * SR); x = M.noise(dur, lo, hi, seed, 0.15, 0.3)[:n]
        if rise: x = x * (0.4 + 0.6 * (np.arange(len(x)) / max(1, len(x) - 1)) ** rise)
        M.fx_(x, t, db)
    def hum(t, dur, db, f=110):                                     # airliner cabin-ish engine hum from outside: low drone + faint whine
        n = int(dur * SR); tt = np.arange(n) / SR; M.fx_((np.sin(2 * np.pi * f * tt) * 0.5 + 0.2 * np.sin(2 * np.pi * 2900 * tt)) * M.env(n, 0.4, 0.4), t, db)
    def tone(t, dur, f, db, rate=0.0):                              # warning tones (kept under the voice)
        n = int(dur * SR); tt = np.arange(n) / SR; x = np.sin(2 * np.pi * f * tt) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * rate * tt)) if rate else 1) * M.env(n, 0.01, 0.05); M.fx_(x, t, db)
    def cavalry(t, db=-30):                                          # the Airbus autopilot-disconnect "cavalry charge": a short rising/falling trill
        for j, f in enumerate([1180, 1500, 1180, 1500, 1180, 1500, 1180, 1500]): tone(t + j * 0.11, 0.1, f, db)
    def stall_tone(t, dur, db=-31): tone(t, dur, 1000, db, rate=3.5)
    def fall(t, dur, o=0.0):
        wind(t, dur, -25 + o, 3, 100, 4000, 0.8); M.fx_(M.rumble(dur, f=30, seed=5), t, -29 + o); stall_tone(t + 0.2, dur - 0.3, -33 + o)
    fall(B[0], DUR[0]); fall(B[8], DUR[8]); fall(END - 1.0, 1.0, -5)
    hum(B[1], DUR[1] + DUR[2], -35); M.fx_(fol('wind', dur=DUR[1] + DUR[2]), B[1], -38)
    M.fx_(M.rumble(2.4, f=28, seed=9), B[2] + 1.5, -29); M.fx_(M.rumble(2.0, f=24, seed=10), B[2] + 3.4, -31)
    for j in range(34): M.fx_(fol('tick'), B[3] + 0.2 + j * DUR[3] / 36 + 0.03 * np.sin(j * 7.3), -37 + 3 * (j % 2))
    M.fx_(M.noise(DUR[3], 3000, 11000, 35, 0.3, 0.4), B[3], -36)
    wind(B[4], DUR[4], -31, 41, 200, 4000); cavalry(B[4] + DUR[4] * 0.35)
    wind(B[5], DUR[5], -31, 43, 150, 3000); hum(B[5], DUR[5], -37, 100)
    n6 = int(DUR[6] * SR); tq = np.arange(n6) / SR; M.fx_(M.noise(DUR[6], 40, 300, 47, 0.2, 0.2)[:n6] * (0.5 + 0.5 * np.sin(2 * np.pi * 11 * tq)), B[6], -27)   # buffet: the wing shuddering
    stall_tone(B[6] + DUR[6] * 0.2, DUR[6] * 0.8); stall_tone(B[7], DUR[7] * 0.9, -33); wind(B[7], DUR[7], -30, 49, 120, 3500)
    n9 = int(DUR[9] * SR); tq = np.arange(n9) / SR; M.fx_(np.sin(2 * np.pi * 55 * tq) * M.env(n9, 0.6, 0.8) * 0.4, B[9], -33)
    wind(B[10], DUR[10] * 0.6, -31, 51, 100, 2500); M.fx_(M.rumble(DUR[10] * 0.6, f=26, seed=53), B[10], -32)     # no impact sound: it fades out
    n11 = int(DUR[11] * SR); tq = np.arange(n11) / SR; M.fx_(np.sin(2 * np.pi * 42 * tq) * M.env(n11, 0.8, 0.8) * 0.5 + M.noise(DUR[11], 60, 400, 55, 0.5, 0.5)[:n11] * 0.3, B[11], -32)
    for j in range(3): tone(B[11] + 0.8 + j * 1.6, 0.05, 37500 / 9, -40)            # a faint ping (the recorders' underwater locator beacons)
    wind(B[12], DUR[12], -37, 57, 200, 3000); hum(B[13], DUR[13], -36)
    wind(B[14], DUR[14] - 1.0, -27, 59, 120, 6000, 1.2)
    M.shape(END - 4.2, END, -4.0, 0.4)

elif name == 'tackle':
    from studio.sfx import foley as F
    def fol(nm, **kw):
        return np.asarray(F.Track.make(nm, **kw), float)
    END = B[-1] + DUR[-1]
    def crowd(t, dur, db):                                          # a stadium crowd: broadband murmur with slow swells
        n = int(dur * SR); tt = np.arange(n) / SR; x = M.noise(dur, 250, 2500, int(t * 7) + 3, 0.6, 0.6)[:n] * (0.75 + 0.25 * np.sin(2 * np.pi * 0.23 * tt)); M.fx_(x, t, db)
    def whistle(t, dur=0.5, db=-29):
        n = int(dur * SR); tt = np.arange(n) / SR; M.fx_(np.sin(2 * np.pi * (3150 + 60 * np.sin(2 * np.pi * 28 * tt)) * tt) * M.env(n, 0.01, 0.06), t, db)
    def beat(t, db=-31): M.fx_(S.impact(0.22), t, db); M.fx_(S.impact(0.16), t + 0.16, db - 4)
    hit = B[3] + DUR[3] * 0.25                                      # the moment of contact in line 3 (then the x-ray)
    crowd(B[0], hit - B[0], -31); crowd(hit, B[4] - hit, -40); crowd(B[9], DUR[9], -39)
    M.fx_(S.impact(0.45), B[0] + 0.05, -27); M.fx_(S.impact(0.55), hit, -25); M.fx_(S.whoosh(0.9, 2400, 200), hit + 0.05, -31)
    M.fx_(S.whoosh(0.5, 300, 1500), B[2] + 0.4, -32)
    for k in range(int(DUR[5] * 0.55 / 0.84)): beat(B[5] + 0.3 + k * 0.84)
    n7 = int((DUR[5] * 0.45 + DUR[6]) * SR); tq = np.arange(n7) / SR; t7 = B[5] + DUR[5] * 0.55
    M.fx_(np.sin(2 * np.pi * 180 * tq + 3 * np.sin(2 * np.pi * 6 * tq)) * 0.3 * M.env(n7, 0.2, 0.5), t7, -35)   # the quivering heart: a thin buzz
    M.fx_(S.impact(0.4), B[7] + 0.2, -28); M.fx_(S.impact(0.25), B[7] + 0.55, -32)
    n10 = int(DUR[8] * SR); tq = np.arange(n10) / SR; M.fx_(np.sin(2 * np.pi * 48 * tq) * (tq / tq[-1]) * 0.5, B[8], -31)   # pressure building: a rising low hum
    whistle(B[9] + DUR[9] * 0.45, 0.35); whistle(B[9] + DUR[9] * 0.62, 0.35); whistle(B[9] + DUR[9] * 0.78, 0.9)
    M.fx_(M.rumble(DUR[10], f=40, seed=61), B[10], -34); M.fx_(fol('wind', dur=DUR[10]), B[10], -38)
    crowd(B[13], DUR[13], -44)
    M.shape(B[12], END, -3.0, 0.5)

elif name == 'coaster':
    from studio.sfx import foley as F
    def fol(nm, **kw):
        return np.asarray(F.Track.make(nm, **kw), float)
    END = B[-1] + DUR[-1]
    def rush(t, dur, db, lo=300, hi=4000):                          # wind past a fast train
        n = int(dur * SR); x = M.noise(dur, lo, hi, int(t * 11) + 5, 0.5, 0.5)[:n]; M.fx_(x * M.env(n, 0.3, 0.4), t, db)
    def clicks(t, dur, every, db):                                   # the lift chain's anti-rollback clicks
        for k in range(int(dur / every)): M.fx_(S.impact(0.05), t + k * every, db)
    def ratchet_(t, n=5, db=-30):                                    # a lap bar ratcheting down
        for k in range(n): M.fx_(S.impact(0.04), t + k * 0.07, db - k * 0.5)
    rush(B[0], DUR[0], -30); M.fx_(S.whoosh(0.9, 300, 3000), B[0] + 0.05, -29)
    clicks(B[1] + 0.2, DUR[1] - 0.4, 0.33, -33)
    rush(B[2] + 1.0, DUR[2] - 1.0, -31); M.fx_(S.whoosh(1.2, 200, 3200), B[2] + 0.9, -30)
    M.fx_(M.rumble(DUR[3], f=40, seed=71), B[3], -36); M.fx_(fol('wind', dur=DUR[3]), B[3], -40)
    rush(B[5], DUR[5] + DUR[6], -36)
    ratchet_(B[7] + DUR[7] * 0.2); M.fx_(S.impact(0.3), B[7] + DUR[7] * 0.5, -29)
    n8 = int(0.18 * SR); tq = np.arange(n8) / SR; M.fx_(np.sin(2 * np.pi * 1320 * tq) * M.env(n8, 0.01, 0.05), B[8] + DUR[8] * 0.15, -32)
    ratchet_(B[8] + DUR[8] * 0.5, 3, -33)
    ratchet_(B[9] + 0.4, 4, -32)
    M.fx_(fol('wind', dur=DUR[10]), B[10], -39)
    ratchet_(B[12] + 0.5, 2, -34)
    M.fx_(fol('wind', dur=DUR[13]), B[13], -42)
    M.shape(B[12], END, -3.0, 0.5)

elif name == 'heli':
    from studio.sfx import foley as F
    def fol(nm, **kw):
        return np.asarray(F.Track.make(nm, **kw), float)
    END = B[-1] + DUR[-1]
    def chop(t, dur, db, rate=11.0, seed=3):                         # rotor thump: low noise pulsed at the blade rate
        n = int(dur * SR); x = M.noise(dur, 60, 420, seed, 0.5, 0.5)[:n]; tt = np.arange(n) / SR
        am = 0.35 + 0.65 * np.clip(np.sin(2 * np.pi * rate * tt), 0, 1) ** 3
        M.fx_(x * am * M.env(n, 0.25, 0.3), t, db)
    def crunch(t, db):                                               # the strike: a hard hit, scraping metal, bits raining down
        M.fx_(S.impact(1.2), t, db); M.fx_(S.impact(0.6), t + 0.05, db - 3)
        for k in range(14): M.fx_(S.impact(0.06), t + 0.15 + 0.09 * k + 0.03 * np.sin(k * 7), db - 10 - k * 0.4)
        M.fx_(M.rumble(1.4, f=45, seed=17), t, db - 4)
    chop(B[0], 1.0, -27); crunch(B[0] + 1.0, -22)
    M.fx_(fol('wind', dur=DUR[1]), B[1], -36)
    chop(B[2], DUR[2], -30, 11.5, 5); M.fx_(fol('wind', dur=DUR[2]), B[2], -40)
    chop(B[3], DUR[3], -33, 9.0, 7)
    chop(B[4], 1.2, -30, 7.0, 9); crunch(B[4] + 1.21, -23)
    M.fx_(fol('wind', dur=DUR[5]), B[5], -38)
    chop(B[6], DUR[6] + DUR[7], -31, 11.0, 11)
    chop(B[8], 0.45, -32, 6.0, 13); M.fx_(S.impact(0.4), B[8] + 0.45, -26)
    M.fx_(fol('wind', dur=DUR[9] + DUR[10]), B[9], -40)
    M.fx_(fol('wind', dur=DUR[11]), B[11], -40)
    chop(B[12], DUR[12], -31, 11.0, 15)
    M.fx_(fol('wind', dur=DUR[13]), B[13], -42)
    M.shape(B[12], END, -3.0, 0.5)

elif name == 'grizzly':
    from studio.sfx import foley as F
    def fol(nm, **kw):
        return np.asarray(F.Track.make(nm, **kw), float)
    END = B[-1] + DUR[-1]
    def gallop(t, dur, rate, db):                                   # heavy paws on dirt: two thumps per stride
        k = 0
        while k / rate < dur - 0.1:
            M.fx_(S.impact(0.12), t + k / rate, db - 2 * (k % 2)); k += 1
    def growl(t, dur, db, seed=3):                                   # a low huffing growl
        n = int(dur * SR); x = M.noise(dur, 70, 380, seed, 0.5, 0.5)[:n]; tt = np.arange(n) / SR
        M.fx_(x * (0.55 + 0.45 * np.sin(2 * np.pi * 7 * tt)) * M.env(n, 0.15, 0.4), t, db)
    def hiss(t, dur, db):                                            # bear spray firing
        n = int(dur * SR); x = M.noise(dur, 2500, 9000, 11, 0.5, 0.5)[:n]; M.fx_(x * M.env(n, 0.02, 0.4), t, db)
    for i in range(14): M.fx_(fol('wind', dur=DUR[i]), B[i], -42)
    gallop(B[0], DUR[0], 4.6, -26); growl(B[0] + 0.3, 1.4, -31)
    growl(B[4] + 0.2, 1.2, -36, 5)
    gallop(B[5], DUR[5], 5.2, -31)
    gallop(B[6], DUR[6] * 0.6, 4.6, -28); growl(B[6] + DUR[6] * 0.55, 0.9, -32, 7)
    gallop(B[7], DUR[7] * 0.5, 3.0, -32); hiss(B[7] + DUR[7] * 0.35, 1.6, -27)
    gallop(B[8] + 0.5, DUR[8] - 0.6, 4.6, -33)
    growl(B[9] + 0.4, 1.6, -38, 9)
    growl(B[11] + 0.2, 1.8, -30, 13)
    M.shape(B[12], END, -3.0, 0.5)

elif name == 'campbell':
    from studio.sfx import foley as F
    def fol(nm, **kw):
        return np.asarray(F.Track.make(nm, **kw), float)
    END = B[-1] + DUR[-1]
    TC_, TD_, T0 = 0.75, 1.6, -1.5                                  # the play's times (scene: contact, all down)
    def crowd(t, dur, db, swell=0.23):                              # a domed-stadium crowd: broadband murmur with slow swells
        n = int(dur * SR); tt = np.arange(n) / SR; x = M.noise(dur, 250, 2600, int(t * 7) + 3, 0.6, 0.6)[:n] * (0.75 + 0.25 * np.sin(2 * np.pi * swell * tt)); M.fx_(x, t, db)
    def pads(t, db):                                                 # helmets and pads meeting: two dull knocks and a scuff
        M.fx_(S.impact(0.5), t, db); M.fx_(S.impact(0.3), t + 0.07, db - 3); M.fx_(S.whoosh(0.35, 900, 250), t + 0.02, db - 6)
    def clap(t, dur, db):                                            # applause: dense little noise bursts
        n = int(dur * SR); x = np.zeros(n); rng = np.random.default_rng(int(t * 13) + 7)
        for k in rng.integers(0, max(1, n - 600), int(dur * 140)): x[k:k + 400] += rng.normal(0, 1, 400) * np.exp(-np.arange(400) / 60)
        M.fx_(x / (np.max(np.abs(x)) + 1e-9) * M.env(n, 0.6, 0.8), t, db)
    hit0 = B[0] + 0.05
    crowd(B[0], B[4] - B[0], -31); pads(hit0, -26); M.fx_(M.rumble(1.4, f=38, seed=11), hit0, -33)
    u3 = (0 - T0) / 2.0; M.fx_(S.whoosh(0.7, 500, 2400), B[3] + DUR[3] * u3 - 0.5, -31)             # the throw arriving at the catch
    M.fx_(S.impact(0.12), B[3] + DUR[3] * u3, -33)
    # slow motion: everything drops low and heavy, the hit and the landing
    M.fx_(M.rumble(DUR[4], f=34, seed=21), B[4], -34); crowd(B[4], DUR[4], -40, 0.08)
    pads(B[4] + DUR[4] * 0.25, -25); M.fx_(S.whoosh(1.0, 2000, 150), B[4] + DUR[4] * 0.27, -31)
    M.fx_(S.impact(0.6), B[4] + DUR[4] * 0.9, -26); M.fx_(S.impact(0.3), B[4] + DUR[4] * 0.93, -30)
    crowd(B[5], DUR[5], -46, 0.05)                                   # the stadium goes quiet
    for i in (6, 7, 8): M.fx_(fol('wind', dur=DUR[i]), B[i], -43)
    n7 = int(DUR[7] * SR); tq = np.arange(n7) / SR; M.fx_(np.sin(2 * np.pi * 660 * tq) * (0.5 + 0.5 * np.sin(2 * np.pi * 6 * tq)) * 0.25 * M.env(n7, 0.3, 0.4), B[7], -37)   # signals running: a soft pulse
    p8 = B[8] + DUR[8] * 0.42; M.fx_(S.impact(0.35), p8, -29)
    n8 = int((B[9] - p8) * SR); tq = np.arange(n8) / SR; M.fx_(np.sin(2 * np.pi * (440 - 260 * tq / tq[-1]) * tq) * 0.25 * M.env(n8, 0.05, 0.5), p8 + 0.05, -36)   # the pulse falling away
    crowd(B[9], DUR[9], -45, 0.05)
    crowd(B[10], DUR[10] + DUR[11], -38, 0.1); clap(B[10] + DUR[10] * 0.5, DUR[10] * 0.5 + DUR[11], -35)   # the crowd applauds as the cart takes him off
    n11 = int(DUR[11] * SR); tq = np.arange(n11) / SR; M.fx_(np.sin(2 * np.pi * 90 * tq) * 0.35 * M.env(n11, 0.3, 0.6), B[11], -38)   # the cart's motor
    crowd(B[13], DUR[13], -33, 0.4)
    M.shape(B[12], END, -3.0, 0.5)

elif name == 'campbellx':
    from studio.sfx import foley as F
    def fol(nm, **kw):
        return np.asarray(F.Track.make(nm, **kw), float)
    END = B[-1] + DUR[-1]; L = len(B) - 1
    def crowd(t, dur, db, swell=0.2):
        n = int(dur * SR); tt = np.arange(n) / SR; x = M.noise(dur, 250, 2600, int(t * 7) + 3, 0.6, 0.6)[:n] * (0.75 + 0.25 * np.sin(2 * np.pi * swell * tt)); M.fx_(x, t, db)
    def hum(t, dur, db, f=110):                                      # the x-ray room tone: a soft low hum
        n = int(dur * SR); tq = np.arange(n) / SR; M.fx_((np.sin(2 * np.pi * f * tq) + 0.4 * np.sin(2 * np.pi * 2 * f * tq)) * 0.3 * M.env(n, 0.3, 0.3), t, db)
    def snap(t, db=-27):                                             # the neck snapping forward: a dull knock and a short whoosh
        M.fx_(S.impact(0.45), t, db); M.fx_(S.whoosh(0.4, 1500, 200), t - 0.15, db - 5)
    snap(B[0] + 0.95); snap(B[L] + DUR[L] - 0.95, -29)                  # the hook's forward snap (the bend peaks 0.95 s either side of frame one)
    hum(B[0], DUR[0], -38); crowd(B[1], DUR[1], -41, 0.05)
    snap(B[2] + DUR[2] * 0.55, -29)
    for i in (2, 3, 4, 5, 6, 8, 9, 10, 11): hum(B[i], DUR[i], -39)
    n4 = int(DUR[4] * SR); tq = np.arange(n4) / SR; M.fx_(np.sin(2 * np.pi * 660 * tq) * (0.5 + 0.5 * np.sin(2 * np.pi * 6 * tq)) * 0.22 * M.env(n4, 0.3, 0.4), B[4], -38)   # signals running
    snap(B[5] + DUR[5] * 0.3, -28)
    n6 = int(DUR[6] * SR); tq = np.arange(n6) / SR; M.fx_(np.sin(2 * np.pi * (440 - 260 * tq / tq[-1]) * tq) * 0.25 * M.env(n6, 0.05, 0.5), B[6], -36)   # signals falling away
    M.fx_(fol('wind', dur=DUR[7]), B[7], -42); crowd(B[7], DUR[7], -46, 0.05)
    n8 = int(DUR[8] * SR); tq = np.arange(n8) / SR; M.fx_(np.sin(2 * np.pi * (300 + 360 * tq / tq[-1]) * tq) * 0.22 * M.env(n8, 0.3, 0.4), B[8], -37)   # waking back up: a rising tone
    M.shape(B[11], END, -3.0, 0.5)

elif name == 'acid':
    from studio.sfx import foley as F
    def fol(nm, **kw):
        return np.asarray(F.Track.make(nm, **kw), float)
    def sweep(f0, f1, dur, a=0.05, r=0.3):                      # a gliding sine
        n = int(dur * SR); return np.sin(2 * np.pi * np.cumsum(np.linspace(f0, f1, n)) / SR) * M.env(n, a, r)
    def gasp(t, db=-20, seed=0):                                 # a sharp breath in through a tight throat
        n = int(0.45 * SR); tt = np.arange(n) / SR; x = S.bp(np.random.default_rng(seed).standard_normal(n), 900, 4200) * np.sin(np.pi * np.minimum(tt / 0.45, 1)) ** 0.6
        M.fx_(S.norm(x) * (1 + 0.6 * np.sin(2 * np.pi * 22 * tt)), t, db)
    def cough(t, db=-21, seed=0):
        n = int(0.22 * SR); tt = np.arange(n) / SR; x = S.bp(np.random.default_rng(seed).standard_normal(n), 250, 2200) * np.exp(-tt / 0.06) * np.minimum(tt / 0.01, 1)
        M.fx_(S.norm(x), t, db)
    END = B[-1] + DUR[-1]
    M.fx_(fol('crickets', dur=END), 0.0, -37)                    # the night room under everything
    J = 1.15                                                     # the scene's jolt (beat 0)
    gurgle(0.0, J, -30, seed=3); M.fx_(sweep(180, 520, J, a=0.1, r=0.1), 0.0, -34)   # the acid climbing
    gasp(J + 0.05, -19, seed=1); cough(J + 0.6, -22, seed=2); cough(J + 0.95, -24, seed=4)
    gurgle(B[12] + DUR[12] - 1.5, 1.45, -31, seed=5); M.fx_(sweep(120, 180, 1.4, a=0.6, r=0.05), END - 1.45, -35)   # climbing again into the loop
    M.fx_(M.rumble(DUR[1], f=40, seed=7), B[1], -33)
    gurgle(B[3] + DUR[3] * 0.3, DUR[3] * 0.65, -30, seed=6)
    gasp(B[4] + DUR[4] * 0.3, -18, seed=8); cough(B[4] + DUR[4] * 0.62, -21, seed=9); gasp(B[4] + DUR[4] * 0.8, -21, seed=10)
    M.fx_(S.whoosh(1.2, 900, 300), B[5] + 0.3, -31)               # breath coming back
    for j in range(7): M.fx_(S.pop_note(96 + j % 3, 0.03), B[6] + 0.3 + j * 0.38, -31)   # drips into the lungs
    M.fx_(sweep(300, 140, DUR[7], a=0.3, r=0.6), B[7], -33)
    M.fx_(S.impact(0.3), B[9] + DUR[9] * 0.28, -24); M.fx_(S.impact(0.25), B[9] + DUR[9] * 0.35, -26)   # the risers going in
    M.fx_(fol('creak'), B[9] + DUR[9] * 0.42, -30)
    M.fx_(S.whoosh(0.8, 300, 1500), B[10] + 0.05, -29)            # rolling over (sheets)
    M.clock(B[11], B[12], db=-27, step=0.25)
    M.shape(B[12], END, -3.0, 0.5)

elif name == 'clock':
    from studio.sfx import foley as F
    def fol(nm, **kw):
        return np.asarray(F.Track.make(nm, **kw), float)
    END = B[-1] + DUR[-1]
    rng_ = np.random.default_rng(7)
    def hum(t, dur, db):                                             # the stir plate: a soft motor hum
        n = int(dur * SR); tt = np.arange(n) / SR; x = 0.6 * np.sin(2 * np.pi * 100 * tt) + 0.25 * np.sin(2 * np.pi * 200 * tt) + 0.3 * M.noise(dur, 80, 300, 3, 0.5, 0.5)[:n]
        M.fx_(x * M.env(n, 0.3, 0.3), t, db)
    def trickle(t, dur, db):                                         # a thin stream into water: hiss plus little bubble chirps
        n = int(dur * SR); x = M.noise(dur, 700, 5000, 11, 0.5, 0.5)[:n] * 0.6; tt = np.arange(n) / SR
        for k in range(int(dur * 22)):
            c = rng_.uniform(0, dur - 0.05); f0 = rng_.uniform(500, 1400); m = (tt >= c) & (tt < c + 0.04); u = tt[m] - c
            x[m] += 0.5 * np.sin(2 * np.pi * (f0 + 9000 * u) * u) * np.exp(-u / 0.012)
        M.fx_(x * M.env(n, 0.05, 0.2), t, db)
    def pop(t, db): M.fx_(fol('clink', m=98), t, db)                 # a molecule split: a tiny glassy ping
    # hook: pour, hum, then the snap
    hum(B[0], DUR[0], -38); trickle(B[0], 1.6, -30); M.fx_(fol('riser', dur=1.6), B[0] + 0.4, -34); M.fx_(S.impact(0.5), B[0] + 2.0, -27)
    hum(B[1], DUR[1], -38); hum(B[2], DUR[2], -38)
    trickle(B[2] + 0.3 * DUR[2], 0.7 * DUR[2], -30)
    for k in range(7):                                               # beat 3: each iodine pair gets split (k = pair)
        tk = B[3] + 0.35 * k + 0.9
        if tk < B[4]: pop(tk, -32)
    hum(B[4], DUR[4], -38)
    for tk in np.arange(B[4], B[5], 1.0): M.fx_(fol('tick', hi=True), tk, -34)
    for k in range(7):
        tk = B[5] - 1.2 + 0.35 * k + 0.9
        if B[5] <= tk < B[6]: pop(tk, -32)
    for k in range(3):
        tk = B[6] - 2.0 + 0.35 * k + 0.9
        if B[6] <= tk < B[7]: pop(tk, -32)
    M.fx_(fol('swish', dur=0.4), B[8] + 0.2, -34)
    hum(B[10], DUR[10], -38)
    for tk in np.arange(B[10], B[10] + 0.6 * DUR[10], 0.5): M.fx_(fol('tick', hi=True), tk, -34)
    M.fx_(fol('riser', dur=1.2), B[10] + 0.15 * DUR[10], -34); M.fx_(S.impact(0.6), B[10] + 0.62 * DUR[10], -26)
    def suction(t0, t1, db):                                         # air pulled through a tight gap, climbing until the seal lets go at t1
        dur = t1 - t0; n = int(dur * SR); tt = np.arange(n) / SR; u = tt / dur
        fc = np.minimum(220 * 14.0 ** (u ** 1.4), SR / 6)            # the hiss climbs from 220 Hz to about 3 kHz
        f_ = 2 * np.sin(np.pi * fc / SR); w = np.random.default_rng(11).standard_normal(n); y = np.zeros(n); lo = bp = 0.0
        for i in range(n):                                           # a sweeping band-pass (state-variable filter)
            hp = w[i] - lo - 0.35 * bp; bp += f_[i] * hp; lo += f_[i] * bp; y[i] = bp
        ph = 2 * np.pi * np.cumsum(330 * 4.2 ** u * (1 + 0.012 * np.sin(2 * np.pi * 7 * tt))) / SR
        y = y / (np.abs(y).max() + 1e-9) + 0.22 * np.sin(ph) * u     # a thin whistle rising with it
        g = u ** 1.6 * (1 + 0.25 * np.sin(2 * np.pi * (6 + 10 * u) * tt) * u); k = int(0.012 * SR); g[-k:] *= np.linspace(1, 0, k)
        y = y * g; M.fx_(y / (np.abs(y).max() + 1e-9), t0, db)
        m = int(0.12 * SR); tm = np.arange(m) / SR                   # the seal lets go: a low thup
        M.fx_(np.sin(2 * np.pi * np.cumsum(140 * np.exp(-tm / 0.04) + 45) / SR) * np.exp(-tm / 0.035), t1, db + 2)
    T2 = B[11] + 0.858 * DUR[11]                                     # the right beaker turns (frames 32.03-32.13 s)
    hum(B[11], DUR[11], -38); suction(T2 - 1.7, T2, -9); M.fx_(S.impact(0.4), T2, -29)
    M.shape(B[11], END, -3.0, 0.5)

elif name == 'ele':
    # Elephant toothpaste. Rule for these: something new to hear every half second or so, no dead air. Upbeat bed with a drop
    # on the eruption, a tape-stop on "super slow", builds into the pour and the bubbles, foley on every on-screen action.
    from studio.sfx import foley as F
    def fol(nm, **kw): return np.asarray(F.Track.make(nm, **kw), float)
    g_ = np.random.default_rng(21)
    def fizz(t, dur, db, d0=40, d1=200, lo=1800, hi=9000):          # bubbles popping: a crackle that thickens
        n = int(dur * SR); tt = np.arange(n) / SR; dens = d0 + (d1 - d0) * tt / dur
        x = (g_.random(n) < dens / SR).astype(float) * g_.uniform(0.3, 1.0, n)
        x = np.convolve(x, np.exp(-np.arange(90) / 12.0))[:n]; x = S.bp(x * g_.standard_normal(n), lo, hi)
        M.fx_(S.norm(x) * M.env(n, 0.05, 0.15), t, db, 0.15)
    def roar(t, dur, db):                                            # the eruption: a bubbly rushing swell
        n = int(dur * SR); tt = np.arange(n) / SR
        x = S.bp(g_.standard_normal(n), 120, 2500) * (0.5 + 0.5 * np.exp(-tt / 0.6))
        for _ in range(int(dur * 30)):                               # big wet bubbles
            c = g_.uniform(0, dur - 0.08); f0 = g_.uniform(140, 520); m = (tt >= c) & (tt < c + 0.07); u = tt[m] - c
            x[m] += 0.9 * np.sin(2 * np.pi * (f0 + 2600 * u) * u) * np.exp(-u / 0.02)
        M.fx_(S.norm(x) * np.minimum(tt / 0.03, 1) * np.clip((dur - tt) / 0.4, 0, 1), t, db)
    def blorp(t, db, f0=420):                                        # a squirt of thick soap
        n = int(0.32 * SR); tt = np.arange(n) / SR; f = f0 * np.exp(-tt * 5) + 90
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * (1 + 0.4 * np.sin(2 * np.pi * 28 * tt)) + 0.3 * S.bp(g_.standard_normal(n), 200, 1500)
        M.fx_(S.norm(x) * np.exp(-tt / 0.12) * np.minimum(tt / 0.006, 1), t, db)
    def plink(t, db, f=900, pan=0.0):                                # a drop
        n = int(0.16 * SR); tt = np.arange(n) / SR; ff = f * (1 + 0.9 * (1 - np.exp(-tt / 0.012)))
        M.fx_(np.sin(2 * np.pi * np.cumsum(ff) / SR) * np.exp(-tt / 0.05) * np.minimum(tt / 0.002, 1), t, db, pan)
    def trickle(t, dur, db):
        n = int(dur * SR); x = M.noise(dur, 700, 5000, 11, 0.05, 0.15)[:n] * 0.6; tt = np.arange(n) / SR
        for k in range(int(dur * 22)):
            c = g_.uniform(0, dur - 0.05); f0 = g_.uniform(500, 1400); m = (tt >= c) & (tt < c + 0.04); u = tt[m] - c
            x[m] += 0.5 * np.sin(2 * np.pi * (f0 + 9000 * u) * u) * np.exp(-u / 0.012)
        M.fx_(x * M.env(n, 0.05, 0.2), t, db)
    def hiss(t, dur, db):                                            # steam
        n = int(dur * SR); tt = np.arange(n) / SR
        x = S.bp(g_.standard_normal(n), 2500, 11000) * (0.7 + 0.3 * np.sin(2 * np.pi * 3.1 * tt) * np.sin(2 * np.pi * 0.7 * tt))
        M.fx_(S.norm(x) * M.env(n, 0.3, 0.4), t, db, -0.2)
    def zip_(t, db, up=True, pan=0.0):                               # the helper zipping over
        n = int(0.11 * SR); tt = np.arange(n) / SR; f = (700 + 2400 * tt / 0.11) if up else (3000 - 2200 * tt / 0.11)
        M.fx_(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / 0.11) ** 2, t, db, pan)
    def snap(t, db, pan=0.0):                                        # a bond ripped apart
        n = int(0.09 * SR); tt = np.arange(n) / SR
        x = S.bp(g_.standard_normal(n), 900, 5000) * np.exp(-tt / 0.015) + np.sin(2 * np.pi * 180 * tt) * np.exp(-tt / 0.03)
        M.fx_(S.norm(x), t, db, pan)
    def bloop(t, db, f0=300, pan=0.0):                               # a bubble blowing up
        n = int(0.2 * SR); tt = np.arange(n) / SR; f = f0 * (1 + 1.2 * tt / 0.2) * (1 + 0.03 * np.sin(2 * np.pi * 30 * tt))
        M.fx_(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / 0.2) ** 1.5, t, db, pan)
    def splat(t, db):                                                # foam landing on the tray
        n = int(0.45 * SR); tt = np.arange(n) / SR
        x = S.lp(g_.standard_normal(n), 900) * np.exp(-tt / 0.12) + 0.8 * np.sin(2 * np.pi * np.cumsum(110 * np.exp(-tt * 6) + 50) / SR) * np.exp(-tt / 0.1)
        M.fx_(S.norm(x) * np.minimum(tt / 0.004, 1), t, db)
    def glove_snap(t, db):
        n = int(0.12 * SR); tt = np.arange(n) / SR
        M.fx_(S.norm(S.bp(g_.standard_normal(n), 600, 6000) * np.exp(-tt / 0.012) + 0.6 * np.sin(2 * np.pi * 140 * tt) * np.exp(-tt / 0.025)), t, db)
    E4 = B[4] + 0.72 * DUR[4]                                        # first fizz
    M.music_drop = 1.5                                              # this bed carries energy; it sits close under the voice
    M.hype_score(bpm=120, key=57, db=-18, anchor=B[8], plan=[
        (B[1], B[2], 'light'), (B[3] + 0.0, B[3] + DUR[3] - 0.62, 'light'), (B[3] + DUR[3] - 0.62, B[4], 'stop'), (B[4], B[5], 'build'),
        (B[7] + 0.6, B[8], 'build')])
    # 0 hook: hit, the roar, crackle, the head slaps down on the tray
    M.fx_(S.impact(1.0), 0.0, -14); M.fx_(fol('boom'), 0.0, -22); roar(0.0, DUR[0] + 0.2, -15); fizz(0.0, DUR[0], -24, 200, 260); splat(1.08, -13)
    M.fx_(S.whoosh(0.45, 2400, 400), 0.55, -19); splat(1.9, -19); M.fx_(S.whoosh(0.3, 500, 2000), 2.3, -21)
    # 1 the set-up: glass clink as the camera settles, sparkle on "pure chemistry"
    M.fx_(fol('clink', m=96), B[1] + 0.35, -24); M.fx_(fol('clink', m=101), B[1] + 0.5, -27)
    for j, m in enumerate((84, 88, 91, 96)): M.fx_(S.bell(m, 0.8, dec=0.3), B[1] + 0.82 * DUR[1] + j * 0.06, -22)
    M.fx_(S.whoosh(0.5, 300, 1500), B[1] + 0.3 * DUR[1], -24, -0.3); M.fx_(fol('clink', m=105), B[1] + 0.52 * DUR[1], -25, 0.4)   # the camera drifting past the glass
    # 2 soap squirt, then the dye drips (one plink per colour) and a glug
    blorp(B[2] + 0.05 * DUR[2] + 0.15, -14); trickle(B[2] + 0.12 * DUR[2], 0.4 * DUR[2], -27)
    for k, uu in enumerate((0.16, 0.3, 0.4, 0.49)): plink(B[2] + uu * DUR[2], -18, 820 + 120 * k, (-0.4, -0.15, 0.15, 0.4)[k])
    blorp(B[2] + 0.62 * DUR[2], -22, 300)
    # 3 molecules, slow: soft wobble while they tumble, a creak as two pull apart, pop + ding when the oxygen forms
    for j in range(6): M.fx_(S.pop_note(76 + (j % 3) * 3, 0.12), B[3] + 0.25 + 0.55 * j, -26, 0.3 * np.sin(j))
    n = int(1.1 * SR); tt = np.arange(n) / SR; M.fx_(np.sin(2 * np.pi * np.cumsum(140 + 60 * tt + 8 * np.sin(2 * np.pi * 9 * tt)) / SR) * M.env(n, 0.1, 0.2), B[3] + 0.45 * DUR[3], -24)
    snap(B[3] + 0.65 * DUR[3], -18); M.fx_(S.bell(88, 0.9, dec=0.35), B[3] + 0.66 * DUR[3], -21)
    for j in range(3): M.fx_(fol('tick', hi=j % 2 == 0), B[3] + DUR[3] - 0.6 + 0.25 * j, -24)   # tick... tock... (slow)
    # 4 the pour: beaker clink, trickle, the fizz starts and climbs into the molecules
    M.fx_(fol('clink', m=93), B[4] + 0.12, -20); trickle(B[4] + 0.18 * DUR[4], 0.64 * DUR[4], -19)
    for j in range(5): plink(B[4] + (0.3 + 0.1 * j) * DUR[4], -21, 600 + 90 * j, 0.2 * np.sin(j))           # splashing into the cylinder
    M.fx_(fol('clink', m=98), B[4] + 0.84 * DUR[4], -21)                                                       # the beaker set down
    fizz(E4, B[5] - E4 + 0.1, -21, 30, 220)
    # 5 the helper: zip in, rip (water leaves), zip over, the O2 forms (ding) and flies off, zip on to the next
    u5 = lambda uu: B[5] + uu * DUR[5]
    zip_(u5(0.1), -19, True, -0.3); snap(u5(0.25), -14, -0.2); M.fx_(S.pop_note(70, 0.15), u5(0.37), -20, -0.4)
    zip_(u5(0.45), -19, True, 0.2); snap(u5(0.6), -16, 0.2); M.fx_(S.bell(91, 0.9, dec=0.35), u5(0.66), -16, 0.3)
    M.fx_(S.whoosh(0.5, 400, 3500), u5(0.68), -22, 0.3); zip_(u5(0.8), -20, False, -0.2)
    # 6 it keeps going: the same pair of sounds, fast, from three helpers, the dings climbing
    for ci, (t0, per) in enumerate(((B[6] - 0.2, 0.62), (B[6] - 0.45, 0.58), (B[6] - 0.1, 0.66))):
        for c in range(4):
            tc = t0 + c * per
            if B[6] - 0.05 <= tc + 0.2 * per < B[7]: snap(tc + 0.2 * per, -19, (-0.5, 0.5, 0.0)[ci])
            if B[6] - 0.05 <= tc + 0.7 * per < B[7]: M.fx_(S.bell(86 + 2 * c + 3 * ci, 0.6, dec=0.25), tc + 0.7 * per, -19, (-0.5, 0.5, 0.0)[ci])
    # 7 bubbles blowing up, one after another (pitch by size), little fizz
    for i in range(80):                                              # the same timing as ele.py's bubbles
        if i % 3: continue
        tb = 0.05 + 0.6 * ((np.sin(i * 13 * 127.1 + 311.7) * 43758.5453) % 1.0)
        bloop(B[7] + (tb + 0.06) * DUR[7], -21, 260 + 220 * ((i * 7) % 5) / 4, 0.6 * np.sin(i))
    fizz(B[7], DUR[7], -28, 60, 160, 3000, 10000)
    # 8 THE DROP: hit, boom, the roar out of the mouth, the slap on the tray
    M.fx_(S.impact(1.4), B[8], -11); M.fx_(fol('boom'), B[8], -17); roar(B[8], DUR[8] + 0.6, -12)
    M.fx_(S.whoosh(0.6, 300, 2600), B[8] + 0.41 * DUR[8] - 0.2, -17); M.fx_(S.impact(0.5), B[8] + 0.41 * DUR[8], -18); splat(B[8] + 0.86 * DUR[8], -12)
    fizz(B[8], B[11] + DUR[11] - B[8], -24, 220, 120)                 # the pile keeps crackling to the end
    # 9 steam
    hiss(B[9] - 0.1, DUR[9] + 0.6, -21); splat(B[9] + 0.45 * DUR[9], -19)
    for j in range(4): M.fx_(S.whoosh(0.35, 3000, 6000), B[9] + 0.15 + 0.4 * j, -26, 0.3 * (-1) ** j)      # puffs of steam
    # 10 gloves and goggles: a glove snap, the goggles' plastic clack
    glove_snap(B[10] + 0.25 * DUR[10], -15); M.fx_(fol('clack', f=900), B[10] + 0.55 * DUR[10], -18); M.fx_(fol('clack', f=1200), B[10] + 0.6 * DUR[10], -22)
    # 11 the pile, one more slump, then it loops into the hook's hit
    splat(B[11] + 0.3, -18); roar(B[11] + 0.1, 1.2, -22)

elif name == 'g9':
    # 9 G's in a fighter. Same rule as the fun science Shorts: something new to hear every half second. Driving bed with a drop when the
    # jet pulls itself up; it winds down and stops as he passes out. Jet roar outside, muffled roar + canopy wind inside, his strained
    # breathing in the mask, heartbeat and blood in the x-ray, the G-suit's air, warning beeps in the dive, a fly-past on the pull-up.
    from studio.sfx import foley as F
    def fol(nm, **kw): return np.asarray(F.Track.make(nm, **kw), float)
    g_ = np.random.default_rng(9)
    END = B[-1] + DUR[-1]
    def roar(t, dur, db, inside=False, seed=0, swell=0.0):          # the engine at full power: wide noise, low rumble, fan whine
        n = int(dur * SR); tt = np.arange(n) / SR; sh = 1.0 + swell * (tt / max(dur, 1e-3)) ** 1.5
        x = S.bp(np.random.default_rng(seed).standard_normal(n), 50, 900 if inside else 5000) * 1.0 + M.rumble(dur, f=36, seed=seed + 1)[:n] * 0.8
        x = x + 0.12 * np.sin(2 * np.pi * (3300 if not inside else 2400) * tt + 0.4 * np.sin(2 * np.pi * 0.6 * tt))
        M.fx_(S.norm(x) * sh * M.env(n, 0.15, 0.3), t, db)
        if inside:                                                   # air hammering the canopy
            M.fx_(M.noise(dur, 900, 6500, seed + 5, 0.15, 0.3)[:n] * (0.75 + 0.25 * np.sin(2 * np.pi * 5.3 * tt)), t, db - 7, 0.2)
    def rip(t, dur, db, pan=0.0):                                    # vapor tearing off the wings: a crackling rush
        n = int(dur * SR); tt = np.arange(n) / SR
        x = S.bp(g_.standard_normal(n), 300, 6000) * (0.4 + 0.6 * (g_.random(n) < 0.02).astype(float).cumsum() % 2)
        x = S.bp(g_.standard_normal(n), 250, 7000) * (0.55 + 0.45 * np.abs(np.sin(2 * np.pi * 13 * tt + 3 * np.sin(2 * np.pi * 2.1 * tt))))
        M.fx_(S.norm(x) * M.env(n, 0.08, 0.35), t, db, pan)
    def grunt(t, db=-17, f0=105, dur=0.22):                          # the straining breath: a hard 'huk' through the mask
        n = int(dur * SR); tt = np.arange(n) / SR; f = f0 * (1 + 0.25 * np.exp(-tt / 0.05))
        pulses = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)); v = S.bp(pulses + 0.4 * g_.standard_normal(n), 250, 1700)
        e = np.minimum(tt / 0.012, 1) * np.exp(-tt / (dur * 0.45))
        M.fx_(S.norm(v) * e, t, db); M.fx_(M.noise(0.12, 1500, 6000, int(t * 37), 0.005, 0.08), t + dur * 0.6, db - 6)
    def breath(t, db=-24, inhale=True):                              # oxygen regulator: a click and a hiss in, a softer flutter out
        d = 0.38 if inhale else 0.45; n = int(d * SR); tt = np.arange(n) / SR
        x = S.bp(g_.standard_normal(n), 1400 if inhale else 600, 7000 if inhale else 3500) * (1.0 if inhale else (0.7 + 0.3 * np.sin(2 * np.pi * 31 * tt)))
        M.fx_(S.norm(x) * np.sin(np.pi * tt / d) ** 0.7, t, db)
        if inhale: M.fx_(S.pop_note(96, 0.02), t, db - 4)
    def creak(t, dur=0.35, db=-26, f0=70):                           # leather/strap creak, helmet on the neck
        n = int(dur * SR); tt = np.arange(n) / SR; f = f0 * (1 + 0.3 * g_.standard_normal(n).cumsum() / np.sqrt(n))
        x = S.bp(np.sign(np.sin(2 * np.pi * np.cumsum(np.abs(f)) / SR)) + 0.3 * g_.standard_normal(n), 300, 2500)
        M.fx_(S.norm(x) * np.sin(np.pi * tt / dur), t, db)
    def whoosh_blood(t, dur, db, f0, f1):                            # blood rushing (a low swept noise)
        n = int(dur * SR); tt = np.arange(n) / SR; fc = f0 + (f1 - f0) * tt / dur
        x = g_.standard_normal(n); y = np.zeros(n); k_ = 0
        for c in range(0, n, 2048):
            seg = x[c:c + 2048]; y[c:c + len(seg)] = S.bp(seg, max(40, fc[c] * 0.5), fc[c] * 1.8)
        M.fx_(S.norm(y) * np.sin(np.pi * tt / dur) ** 0.8, t, db)
    def ring(t, dur, db, f=5200):                                    # ears ringing as the blood leaves
        n = int(dur * SR); tt = np.arange(n) / SR; M.fx_(np.sin(2 * np.pi * f * tt) * (0.8 + 0.2 * np.sin(2 * np.pi * 3 * tt)) * M.env(n, 0.6, 0.3) * 0.5, t, db)
    def beeps(t0, t1, db, r0, r1, f=1300):                           # warning tones, speeding up
        t = t0
        while t < t1:
            u = (t - t0) / max(t1 - t0, 1e-3); n = int(0.07 * SR); tt = np.arange(n) / SR
            M.fx_(np.sin(2 * np.pi * f * tt) * M.env(n, 0.004, 0.02), t, db); t += 1 / (r0 + (r1 - r0) * u)
    def hiss_air(t, dur, db):                                        # the G-suit valve: a click, then air rushing in
        n = int(dur * SR); tt = np.arange(n) / SR; M.fx_(fol('tick'), t, db + 2)
        x = S.bp(g_.standard_normal(n), 1800, 9000) * (0.4 + 0.6 * np.minimum(tt / 0.2, 1)) * np.clip((dur - tt) / 0.3, 0, 1)
        M.fx_(S.norm(x), t + 0.02, db)
    def rub(t, db=-25, dur=0.25):                                    # glove on the grip
        n = int(dur * SR); tt = np.arange(n) / SR; M.fx_(S.norm(S.bp(g_.standard_normal(n), 1200, 5000)) * np.sin(np.pi * tt / dur) ** 2, t, db)
    def gasp(t, db=-19):
        n = int(0.42 * SR); tt = np.arange(n) / SR; x = S.bp(g_.standard_normal(n), 900, 6500) * (tt / 0.42) ** 0.6
        M.fx_(S.norm(x) * np.clip((0.42 - tt) / 0.05, 0, 1), t, db)
    def flyby(t, dur, db):                                           # the jet tearing past the camera: rising in, a pitch drop, gone
        n = int(dur * SR); tt = np.arange(n) / SR; c = dur * 0.45
        amp = 1 / (1 + ((tt - c) / (dur * 0.12)) ** 2)
        x = g_.standard_normal(n); y = np.zeros(n)
        for k in range(0, n, 2048):
            fc = 2600 if tt[k] < c else 900; seg = x[k:k + 2048]; y[k:k + len(seg)] = S.bp(seg, fc * 0.25, fc * 2.2)
        wh = np.sin(2 * np.pi * np.cumsum(np.where(tt < c, 4200, 2900)) / SR) * 0.15
        M.fx_(S.norm(y + wh) * amp * M.env(n, 0.05, 0.3), t, db); M.fx_(M.rumble(dur, f=30, seed=77)[:n] * amp, t, db - 2)
    def ui_ticks(t0, t1, db, n):                                     # the G readout counting up
        for k in range(n): M.fx_(S.pop_note(84 + k, 0.03), t0 + (t1 - t0) * k / max(n - 1, 1), db)
    M.music_drop = 14.0          # owner (Nov 8): music way down under the voice and effects; the effects carry it
    PULL = B[9] + 0.95
    M.hype_score(bpm=120, key=57, db=-18, anchor=PULL, plan=[
        (B[2], B[5], 'light'), (B[5], B[6], 'build'), (B[6], B[7] + 0.4 * DUR[7], 'light'), (B[7] + 0.4 * DUR[7], B[8] + 1.15, 'stop'),
        (B[8] + 1.15, PULL, 'build'), (B[10], B[11], 'light')])
    # ---- 11 -> 0: the roll-in and the yank (one shot across the loop): roar swelling, vapor ripping, a grunt as the G hits
    roar(B[11], DUR[11] + 2.45, -22, seed=1, swell=0.6); rip(END - 0.9, 3.2, -24, -0.2); rip(END - 0.4, 2.6, -27, 0.3)
    M.fx_(S.whoosh(0.8, 300, 2600), END - 1.3, -25); M.fx_(M.rumble(1.4, f=28, seed=3), END - 0.8, -24)
    ui_ticks(END - 0.25, 0.95, -30, 8)
    grunt(0.35, -20); M.fx_(S.impact(0.5), 0.05, -26)
    # 0 at 2.4: inside, the roar muffled, canopy wind, his breathing
    M.fx_(S.whoosh(0.2, 2400, 500), 2.25, -22); roar(2.4, DUR[0] - 2.4 + DUR[1], -26, inside=True, seed=5)
    breath(2.55, -25); grunt(3.35, -21); creak(3.0, 0.4, -27)
    # 1 the neck: helmet creak, strain tremble, a grunt, breathing
    creak(B[1] + 0.1, 0.6, -24, 60); grunt(B[1] + 0.9, -21, 98); breath(B[1] + 1.35, -26, False); M.fx_(M.rumble(DUR[1], f=24, seed=8), B[1], -30); creak(B[1] + 1.6, 0.4, -27, 85)
    # 2 x-ray: a riser in, the heart racing, blood rushing DOWN into the legs
    M.fx_(S.whoosh(0.5, 400, 4000), B[2] - 0.3, -24); M.heartbeat(B[2] + 0.1, B[4], 150, 160, -24)
    whoosh_blood(B[2] + 0.3, 1.2, -24, 600, 120); whoosh_blood(B[2] + 1.3, 1.3, -25, 500, 90)
    for j in range(5): M.fx_(S.pop_note(60 - 2 * j, 0.06), B[2] + 0.4 + 0.42 * j, -30)          # drips of blood 'falling'
    # 3 the heart pounds, the push up the neck falls back
    for j in range(4): whoosh_blood(B[3] + 0.25 + 0.62 * j, 0.5, -26, 180, 520); whoosh_blood(B[3] + 0.55 + 0.62 * j, 0.35, -29, 500, 150)
    M.fx_(M.noise(DUR[3], 60, 300, 41, 0.3, 0.3), B[3], -31)
    # 4 the G-suit: valve click, air rushing in, fabric squeezing; then the blood pushed back UP
    hiss_air(B[4] + 0.1, 1.2, -23); creak(B[4] + 0.6, 0.5, -26, 55); creak(B[4] + 1.0, 0.4, -27, 65)
    M.fx_(S.whoosh(0.4, 500, 3500), B[4] + 0.45 * DUR[4] - 0.25, -25)
    whoosh_blood(B[4] + 0.5 * DUR[4], 1.4, -24, 120, 700); M.heartbeat(B[4] + 0.5 * DUR[4], B[5], 150, 150, -27)
    # 5 the straining move: two hard 'huk' breaths with the regulator, muscles creaking, a tremble
    def formant(x, fs_):                                             # breath noise through a mouth shape: a sum of resonances
        return sum(gn * S.bp(x, max(60, f - bw / 2), f + bw / 2) for f, bw, gn in fs_)
    def sharp_breath(tb, db=-3):
        """the straining breath (owner: hush everything but the narration and let it be heard): a hard 'HUH' out, then a fast pull in
        through the mask regulator (click, rushing hiss) cut off short when his chest is full; centred on the moment his head lifts"""
        ex_n = int(0.17 * SR); te = np.arange(ex_n) / SR
        pul = np.sign(np.sin(2 * np.pi * np.cumsum(115 * (1 + 0.2 * np.exp(-te / 0.04))) / SR))
        ex = formant(g_.standard_normal(ex_n) + 0.25 * pul, [(700, 180, 1.0), (1200, 220, 0.7), (2600, 360, 0.35)])
        ex = S.norm(ex) * np.minimum(te / 0.008, 1) * np.exp(-te / 0.06)
        in_n = int(0.34 * SR); ti = np.arange(in_n) / SR
        inh = formant(g_.standard_normal(in_n), [(450, 220, 0.5), (1900, 320, 1.0), (2800, 420, 0.6)]) + 0.8 * S.bp(g_.standard_normal(in_n), 3000, 8000)
        inh = S.norm(inh) * (ti / 0.3) ** 0.7 * np.clip((0.34 - ti) / 0.02, 0, 1)
        x = np.zeros(int(0.62 * SR)); x[:ex_n] += ex * 0.9; o_ = int(0.2 * SR); x[o_:o_ + in_n] += inh
        click = np.zeros(int(0.004 * SR)); click[0] = 1.0; x[o_:o_ + len(click)] += S.bp(click, 2000, 9000) * 6
        x = S.bp(x, 180, 7000) + 0.35 * S.bp(x, 900, 1400)          # the mask: a small hard cup round his mouth
        M.solo_(S.norm(x), tb - 0.2, db)
    for tb in (B[5] + 0.45, B[5] + 2.75):
        M.shape(tb - 0.42, tb + 0.42, -20, 0.08); sharp_breath(tb)
    creak(B[5] + 1.2, 0.6, -26, 50); creak(B[5] + 1.9, 0.4, -28, 75); roar(B[5], DUR[5], -27, inside=True, seed=11)
    M.fx_(M.rumble(DUR[5], f=22, seed=12), B[5], -29)
    # 6 his view fades: the world goes dull (muffled roar), his ears ring, the heart thumps louder
    roar(B[6], DUR[6], -27, inside=True, seed=13); ring(B[6] + 0.6, DUR[6] + 0.8, -31, 5600); M.heartbeat(B[6] + 0.2, B[7] + 0.4 * DUR[7], 140, 110, -24)
    M.fx_(S.whoosh(1.2, 2000, 200), B[6] + 1.2, -28)
    # 7 black, then out: a low drone, the helmet drops (a dull knock), the ringing cut off
    n7 = int(DUR[7] * SR); tq = np.arange(n7) / SR; M.fx_(np.sin(2 * np.pi * 48 * tq) * M.env(n7, 0.3, 0.3) * 0.5, B[7], -28)
    M.fx_(S.impact(0.4), B[7] + 0.6 * DUR[7], -24); M.fx_(fol('thud'), B[7] + 0.62 * DUR[7], -27); M.fx_(M.noise(DUR[7] * 0.5, 150, 1500, 19, 0.4, 0.3), B[7] + 0.5 * DUR[7], -32)
    # 8 the hand slides off; the stick springs back; the dive: wind rising, warning beeps speeding up
    rub(B[8] + 0.2, -24, 0.35); M.fx_(fol('tick'), B[8] + 0.62, -22); M.fx_(S.impact(0.3), B[8] + 0.7, -27)
    roar(B[8] + 1.1, DUR[8] - 1.1 + 1.0, -22, seed=17, swell=0.8); M.fx_(S.whoosh(0.5, 300, 3000), B[8] + 0.95, -24)
    beeps(B[8] + 1.3, B[9] + 0.9, -27, 3.0, 9.0, 1300)
    # 9 it pulls up by itself: chevrons beeping fast, then the G hits (a deep thump), vapor rips, the jet tears past the camera
    beeps(B[9] + 0.0, B[9] + 0.9, -27, 9.0, 12.0, 1500); M.fx_(S.impact(0.9), PULL, -20); rip(PULL, 1.6, -23)
    flyby(B[9] + 1.05, 2.2, -19); roar(B[9] + 2.6, DUR[9] - 2.6 + 0.4, -25, seed=21)
    # 10 he comes to: a gasp, fast breaths, his glove grabs the stick; then the jet climbing away
    gasp(B[10] + 0.1, -20); breath(B[10] + 0.6, -24); breath(B[10] + 1.05, -25, False); rub(B[10] + 0.65 * 1.8, -24); M.fx_(fol('tick'), B[10] + 0.8, -26)
    M.fx_(S.whoosh(0.3, 800, 2800), B[10] + 1.65, -24); roar(B[10] + 1.8, DUR[10] - 1.8, -24, seed=23)
    M.fx_(fol('jet_spooldown'), B[10] + 2.4, -31)
    for j in range(3): M.fx_(S.pop_note(79 + 4 * j, 0.05), B[10] + 2.0 + 0.12 * j, -29)                 # the '13 pilots' count

elif name == 'foot':
    # Why your foot falls asleep. Living room: couch creaks, a game on the TV, bare feet on wood, the stumble into the coffee table.
    # Inside: electric nerve signals (zips), the knee squeezing (a creaking press), the tiny vessels' trickle stopping, the nerve
    # powering down, blood rushing back, pins and needles (crackling static), an alarm buzz. Something new every half second.
    from studio.sfx import foley as F
    def fol(nm, **kw): return np.asarray(F.Track.make(nm, **kw), float)
    g_ = np.random.default_rng(41)
    END = B[-1] + DUR[-1]
    def couch(t, db=-24, dur=0.5):                                   # cushion squish + frame creak
        n = int(dur * SR); tt = np.arange(n) / SR
        M.fx_(S.norm(S.bp(g_.standard_normal(n), 120, 900)) * np.sin(np.pi * tt / dur) ** 1.5, t, db)
        f = 90 * (1 + 0.25 * g_.standard_normal(n).cumsum() / np.sqrt(n))
        cr = S.bp(np.sign(np.sin(2 * np.pi * np.cumsum(np.abs(f)) / SR)) + 0.3 * g_.standard_normal(n), 400, 2600)
        M.fx_(S.norm(cr) * np.sin(np.pi * tt / dur) ** 3, t + 0.05, db - 6)
    def step(t, db=-20, slap=True):                                  # bare foot on wood: low thump + skin slap
        M.fx_(fol('thud'), t, db)
        if slap: n = int(0.06 * SR); tt = np.arange(n) / SR; M.fx_(S.norm(S.bp(g_.standard_normal(n), 1200, 4500)) * np.exp(-tt / 0.012), t, db - 2)
    def scuff(t, dur=0.35, db=-22):                                  # toes dragging on the floor
        n = int(dur * SR); tt = np.arange(n) / SR
        M.fx_(S.norm(S.bp(g_.standard_normal(n), 700, 3800)) * np.sin(np.pi * tt / dur) * (0.6 + 0.4 * np.sin(2 * np.pi * 23 * tt)), t, db)
    def game(t0, t1, db=-31):                                        # a little platform game on the TV: jumps, coins, bloops
        t = t0; k = 0
        while t < t1:
            m = [72, 76, 79, 84, 79, 76, 88, 74][k % 8]
            M.fx_(S.pop_note(m, 0.06), t, db, -0.3); k += 1; t += [0.18, 0.12, 0.3, 0.22][k % 4]
            if k % 5 == 0: M.fx_(fol('tick'), t - 0.05, db - 2, 0.1)      # his thumb on a button
    def zap(t, dur=0.25, db=-22, f0=900, f1=2600, pan=0.0):           # an electric signal zipping down the nerve
        n = int(dur * SR); tt = np.arange(n) / SR; f = f0 + (f1 - f0) * (tt / dur)
        buzz = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.5 + S.bp(g_.standard_normal(n), 1500, 5000) * 0.5
        M.fx_(S.norm(S.bp(buzz, 300, 4500)) * M.env(n, 0.005, dur * 0.5) * np.exp(-tt / (dur * 0.6)), t, db, pan)
    def crackle(t, dur, db, rate=60, seed=3):                        # pins and needles: random static clicks
        n = int(dur * SR); x = np.zeros(n); r_ = np.random.default_rng(seed)
        for _ in range(int(rate * dur)):
            i = r_.integers(0, n - 400); L_ = r_.integers(40, 300); x[i:i + L_] += r_.standard_normal(L_) * r_.uniform(0.3, 1.0) * np.exp(-np.arange(L_) / (L_ * 0.3))
        M.fx_(S.norm(S.bp(x, 1200, 5500)) * M.env(n, 0.1, 0.3), t, db)
    def press(t, dur=1.2, db=-22):                                   # the knee bearing down: a slow creaking squeeze
        n = int(dur * SR); tt = np.arange(n) / SR; f = 55 * (1 + 0.4 * np.minimum(tt / dur, 1)) * (1 + 0.15 * g_.standard_normal(n).cumsum() / np.sqrt(n))
        x = S.bp(np.sign(np.sin(2 * np.pi * np.cumsum(np.abs(f)) / SR)) + 0.4 * g_.standard_normal(n), 120, 1800)
        M.fx_(S.norm(x) * np.minimum(tt / 0.3, 1) * np.clip((dur - tt) / 0.2, 0, 1), t, db); M.fx_(M.rumble(dur, f=30, seed=5)[:n], t, db - 4)
    def trickle(t, dur, db, stop=None):                              # blood in the tiny vessels: soft bubbly ticks (cut off at 'stop')
        n = int(dur * SR); tt = np.arange(n) / SR; x = np.zeros(n); r_ = np.random.default_rng(7)
        for i in r_.integers(0, n - 2000, int(dur * 28)):
            L_ = 1500; f = r_.uniform(500, 1400) * (1 + np.arange(L_) / L_); x[i:i + L_] += np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-np.arange(L_) / 250)
        if stop is not None: x *= np.clip((t + stop - (t + tt)) / 0.25 + 1, 0, 1)
        M.fx_(S.norm(x) * M.env(n, 0.1, 0.2), t, db)
    def power_down(t, dur=1.4, db=-21):                              # the nerve shutting off: a buzz falling away
        n = int(dur * SR); tt = np.arange(n) / SR; f = 420 * np.exp(-tt / (dur * 0.35)) + 40
        x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.6 + np.sin(2 * np.pi * np.cumsum(f * 0.5) / SR)
        M.fx_(S.norm(S.bp(x, 40, 3000)) * np.clip((dur - tt) / (dur * 0.6), 0, 1), t, db)
    def rush(t, dur, db, f0, f1):                                    # blood rushing (swept noise)
        n = int(dur * SR); tt = np.arange(n) / SR; fc = f0 + (f1 - f0) * tt / dur; x = g_.standard_normal(n); y = np.zeros(n)
        for c in range(0, n, 2048):
            seg = x[c:c + 2048]; y[c:c + len(seg)] = S.bp(seg, max(40, fc[c] * 0.5), fc[c] * 1.8)
        M.fx_(S.norm(y) * np.sin(np.pi * tt / dur) ** 0.7, t, db)
    def alarm(t, db=-24):                                            # two-tone buzz
        for k in range(3):
            n = int(0.13 * SR); tt = np.arange(n) / SR
            M.fx_(S.lp(np.sign(np.sin(2 * np.pi * (880 if k % 2 == 0 else 660) * tt)), 2500) * 0.4 * M.env(n, 0.01, 0.04), t + 0.16 * k, db)
    M.music_drop = 14.0          # owner (Nov 8): music way down under the voice and effects
    # owner (Nov 9): 'the Narration and overall sound of the video is loud ... the balance needs to be better'. The old house mix
    # (-14 LUFS, effects 7 dB under a nonstop voice, +2 dB air, buzzy 9 kHz zaps) was a wall of sound. Calmer: -16 LUFS, effects
    # 11 dB under the voice, no air lift, every buzz and crackle low-passed so nothing hisses or stings.
    M.lufs = -16.0; M.fx_under = 11.0; M.air = 0.0
    M.hype_score(bpm=118, key=55, db=-18, anchor=B[8], plan=[
        (0.0, B[1], 'light'), (B[1], B[2], 'light'), (B[2], B[5], 'build'), (B[5], B[7], 'light'), (B[7], B[7] + 0.8 * DUR[7], 'stop'),
        (B[7] + 0.8 * DUR[7], B[8], 'build'), (B[10], END, 'light')])
    # 11 -> 0: he gets up off the couch (one move across the loop): cushion, a step, the dead foot slaps and folds, he crashes into the table
    couch(B[11] + 0.95, -23, 0.7); step(B[11] + 1.8, -24, False)
    step(0.35, -22); M.fx_(S.whoosh(0.35, 400, 2400), 1.15, -26); step(1.62, -18); scuff(1.72, 0.3, -21)
    M.fx_(fol('creak'), 1.85, -27); M.fx_(S.whoosh(0.4, 2000, 300), 2.0, -24)
    M.fx_(fol('thud'), 2.48, -16); M.fx_(S.impact(0.5), 2.48, -21); M.fx_(fol('clink', m=88), 2.55, -25); M.fx_(fol('clink', m=93), 2.62, -27)
    # 1 an hour earlier: the game, his thumbs on the buttons, the couch
    M.fx_(S.whoosh(0.3, 3000, 600), B[1] - 0.15, -26); game(B[1] + 0.05, B[2] - 0.05); couch(B[1] + 0.6, -27, 0.5)
    # 2 x-ray in: a riser, the nerve lighting up with a hum
    M.fx_(S.whoosh(0.5, 400, 4500), B[2] - 0.3, -22); zap(B[2] + 0.35, 0.5, -24, 300, 1200)
    n2 = int(DUR[2] * SR); M.fx_(np.sin(2 * np.pi * 110 * np.arange(n2) / SR) * M.env(n2, 0.2, 0.3) * 0.4, B[2], -29)
    # 3 the muscles it works (a flex) and the skin it feels (a soft shimmer)
    M.fx_(fol('creak'), B[3] + 0.4, -25); zap(B[3] + 0.3, 0.35, -25, 600, 1500); zap(B[3] + 1.4, 0.3, -26, 1500, 3500, 0.2)
    for j in range(5): M.fx_(S.pop_note(86 + 2 * j, 0.04), B[3] + 1.6 + 0.09 * j, -31)
    # 4 signals racing down at ~100 mph: zips one after another
    for j in range(8): zap(B[4] + 0.1 + 0.3 * j, 0.22, -21 - (j % 2) * 2, 700 + 60 * j, 2600 + 80 * j, 0.3 * ((j % 3) - 1))
    # 5 the squeeze: the knee bearing down, the tiny vessels' trickle stopping
    press(B[5] + 0.2, 1.6, -21); trickle(B[5] + 0.05, DUR[5] - 0.1, -27, stop=0.8 * DUR[5]); M.fx_(fol('thud'), B[5] + 0.3, -26)
    # 6 starved: the signals fizzle out past the pinch, the nerve powers down
    zap(B[6] + 0.1, 0.25, -24); zap(B[6] + 0.55, 0.2, -27); power_down(B[6] + 0.8, 1.6, -21); M.fx_(M.rumble(DUR[6], f=26, seed=9), B[6], -30)
    # 7 slow motion: a deep slowed thump, toes scraping, the ankle rolling over
    n7 = int(DUR[7] * SR); M.fx_(np.sin(2 * np.pi * 44 * np.arange(n7) / SR) * M.env(n7, 0.3, 0.4) * 0.5, B[7], -27)
    M.fx_(fol('thud'), B[7] + 0.9, -19); scuff(B[7] + 1.2, 0.9, -21); M.fx_(fol('creak'), B[7] + 1.7, -24); M.fx_(S.whoosh(0.6, 1500, 250), B[7] + 2.2, -25)
    # 8 pressure off: blood rushes back down the leg, the heart thumping it along
    rush(B[8] - 0.1, DUR[8] + 0.3, -20, 150, 900); M.heartbeat(B[8], B[9], 90, 100, -25); M.fx_(S.impact(0.6), B[8], -24)
    # 9 pins and needles: crackling static, then he shakes it out (foot slaps)
    crackle(B[9] + 0.05, 0.62 * DUR[9], -19, 90); crackle(B[9] + 0.3, 0.5 * DUR[9], -25, 40, 5)
    for j in range(4): step(B[9] + 0.64 * DUR[9] + 0.3 * j, -24, True)
    # 10 the tingle is an alarm: a buzz, the static fading, the couch as he sits, toes wiggling
    alarm(B[10] + 0.3, -25); crackle(B[10], 0.5 * DUR[10], -27, 30, 9); couch(B[10] + 0.1, -24, 0.6)
    for j in range(4): M.fx_(fol('tick'), B[10] + 1.7 + 0.22 * j, -30)

elif name == 'cramp':
    # Charley horse. Bedroom at night: slow sleeping breaths, the duvet, the bed frame; the calf locking (a tight creaking strain), the
    # jolt up. Inside: nerve signals (zips), each squeeze of the fibres (a soft wet thump) and letting go; the end plates misfiring
    # (crackles that speed up until they fuse into a 150 Hz buzz, the real firing rate); pulling the toes back (the buzz winds down).
    from studio.sfx import foley as F
    def fol(nm, **kw): return np.asarray(F.Track.make(nm, **kw), float)
    g_ = np.random.default_rng(43)
    END = B[-1] + DUR[-1]
    def rustle(t, dur=0.6, db=-26, rate=30):                           # duvet / sheets: grains of soft cloth noise
        n = int(dur * SR); tt = np.arange(n) / SR; x = np.zeros(n); r_ = np.random.default_rng(int(t * 100) % 9973)
        for i in r_.integers(0, max(1, n - 3000), int(rate * dur)):
            L_ = r_.integers(800, 3000); x[i:i + L_] += r_.standard_normal(L_) * np.sin(np.pi * np.arange(L_) / L_) * r_.uniform(0.3, 1.0)
        M.fx_(S.norm(S.bp(x, 500, 4200)) * np.sin(np.pi * tt / dur) ** 0.6, t, db)
    def bed(t, db=-26, dur=0.45):                                      # mattress springs and the frame taking his weight
        n = int(dur * SR); tt = np.arange(n) / SR; f = 70 * (1 + 0.3 * g_.standard_normal(n).cumsum() / np.sqrt(n))
        cr = S.bp(np.sign(np.sin(2 * np.pi * np.cumsum(np.abs(f)) / SR)) + 0.3 * g_.standard_normal(n), 300, 2200)
        M.fx_(S.norm(cr) * np.sin(np.pi * tt / dur) ** 3, t, db); M.fx_(S.norm(S.bp(g_.standard_normal(n), 80, 500)) * np.sin(np.pi * tt / dur) ** 1.5, t, db - 3)
    def breath(t, dur=1.6, db=-30):                                    # slow sleeping breath (in and out)
        n = int(dur * SR); tt = np.arange(n) / SR
        M.fx_(S.norm(S.bp(g_.standard_normal(n), 250, 1600)) * np.sin(np.pi * tt / dur) ** 2 * (0.5 + 0.5 * np.sin(np.pi * tt / dur)), t, db)
    def strain(t, dur=1.2, db=-22, f0=48, f1=75):                      # the muscle locking: a slow, tight creaking squeeze
        n = int(dur * SR); tt = np.arange(n) / SR; f = (f0 + (f1 - f0) * np.minimum(tt / dur, 1)) * (1 + 0.15 * g_.standard_normal(n).cumsum() / np.sqrt(n))
        x = S.bp(np.sign(np.sin(2 * np.pi * np.cumsum(np.abs(f)) / SR)) + 0.4 * g_.standard_normal(n), 110, 1700)
        M.fx_(S.norm(x) * np.minimum(tt / 0.25, 1) * np.clip((dur - tt) / 0.2, 0, 1), t, db); M.fx_(M.rumble(dur, f=32, seed=6)[:n], t, db - 4)
    def twang(t, db=-24, f=98):                                        # the heel tendon, plucked
        n = int(0.8 * SR); tt = np.arange(n) / SR
        x = sum(np.sin(2 * np.pi * f * k * tt) / k for k in (1, 2, 3, 4)) * np.exp(-tt / 0.22)
        M.fx_(S.norm(S.lp(x, 2400)), t, db)
    def zap(t, dur=0.25, db=-22, f0=900, f1=2600, pan=0.0):           # an electric signal zipping down the nerve
        n = int(dur * SR); tt = np.arange(n) / SR; f = f0 + (f1 - f0) * (tt / dur)
        buzz = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.5 + S.bp(g_.standard_normal(n), 1500, 5000) * 0.5
        M.fx_(S.norm(S.bp(buzz, 300, 4500)) * M.env(n, 0.005, dur * 0.5) * np.exp(-tt / (dur * 0.6)), t, db, pan)
    def squeeze(t, db=-21):                                            # the fibres pulling together: a soft wet thump, then letting go
        n = int(0.35 * SR); tt = np.arange(n) / SR; f = 140 * np.exp(-tt / 0.08) + 55
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.09) + 0.35 * S.bp(g_.standard_normal(n), 200, 900) * np.exp(-tt / 0.05)
        M.fx_(S.norm(x), t, db); M.fx_(S.norm(S.bp(g_.standard_normal(int(0.25 * SR)), 300, 1200)) * np.linspace(0, 1, int(0.25 * SR)) ** 2 * np.linspace(1, 0, int(0.25 * SR)), t + 0.18, db - 9)
    def clicks(t, dur, db, r0, r1, seed=3):                            # misfires: sharp clicks, r0 -> r1 per second
        n = int(dur * SR); x = np.zeros(n); r_ = np.random.default_rng(seed); tc = 0.0
        while tc < dur:
            i = int(tc * SR); L_ = 220
            if i + L_ < n: x[i:i + L_] += r_.standard_normal(L_) * np.exp(-np.arange(L_) / 40) * r_.uniform(0.5, 1.0)
            tc += 1.0 / (r0 + (r1 - r0) * (tc / dur) ** 2) * r_.uniform(0.7, 1.3)
        M.fx_(S.norm(S.bp(x, 900, 5000)), t, db)
    def buzz150(t, dur, db, fade_in=0.4, fade_out=0.3):                # 150 shots a second blur into one buzz: 150 Hz
        n = int(dur * SR); tt = np.arange(n) / SR
        x = np.sign(np.sin(2 * np.pi * 150 * tt)) * 0.5 + np.sin(2 * np.pi * 150 * tt) + 0.3 * np.sin(2 * np.pi * 300 * tt)
        x = S.lp(x, 2000) * (1 + 0.15 * np.sin(2 * np.pi * 9 * tt)) * np.minimum(tt / fade_in, 1) * np.clip((dur - tt) / fade_out, 0, 1)
        M.fx_(S.norm(x), t, db)
    def wind_down(t, dur=1.6, db=-21):                                 # the buzz slowing to nothing as the cramp lets go
        n = int(dur * SR); tt = np.arange(n) / SR; f = 150 * np.exp(-tt / (dur * 0.33)) + 4
        x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.5 + np.sin(2 * np.pi * np.cumsum(f) / SR)
        M.fx_(S.norm(S.lp(x, 1800)) * np.clip((dur - tt) / (dur * 0.6), 0, 1), t, db)
    def rub(t, dur, db=-26):                                           # a palm rubbing skin, back and forth
        n = int(dur * SR); tt = np.arange(n) / SR
        M.fx_(S.norm(S.bp(g_.standard_normal(n), 700, 3800)) * (0.35 + 0.65 * np.abs(np.sin(2 * np.pi * 1.03 * tt))) * M.env(n, 0.1, 0.2), t, db)
    M.music_drop = 14.0
    M.lufs = -16.0; M.fx_under = 11.0; M.air = 0.0                    # the calmer house mix (owner, Nov 9)
    M.hype_score(bpm=112, key=53, db=-18, anchor=B[7], plan=[
        (0.0, B[1], 'light'), (B[1], B[2], 'light'), (B[2], B[4], 'build'), (B[4], B[5], 'light'), (B[5], B[7], 'build'),
        (B[7], B[7] + 0.5 * DUR[7], 'stop'), (B[7] + 0.5 * DUR[7], B[9], 'build'), (B[9], END, 'light')])
    # 11 -> 0 across the loop: he lies back down (duvet, bed), sleeps; then the calf locks and he jolts up
    rustle(B[11] + 0.2, 1.2, -25); bed(B[11] + 0.9, -25, 0.6); M.fx_(S.whoosh(0.5, 900, 250), B[11] + 0.7, -28); breath(B[11] + 1.9, 1.3, -31)
    strain(0.02, 1.0, -21); M.fx_(S.impact(0.4), 0.22, -24); M.fx_(S.whoosh(0.4, 300, 1800), 0.25, -24); rustle(0.3, 0.8, -23, 45); bed(0.45, -23, 0.5)
    M.fx_(fol('thud'), 0.85, -27); rustle(1.2, 0.6, -27)
    # 1 earlier: asleep, toes pointed (breaths, a little rustle as his feet point); his heart slow and steady; x-ray riser at the cut
    M.heartbeat(B[1] + 0.1, B[2] - 0.1, 58, 58, -27); bed(B[1] + 1.1, -28, 0.4)
    breath(B[1] + 0.05, 1.5, -29); rustle(B[1] + 0.6, 0.4, -30, 15); breath(B[1] + 1.6, 1.5, -30)
    M.fx_(S.whoosh(0.5, 400, 4200), B[1] + 0.5 * DUR[1] - 0.3, -24); strain(B[1] + 0.55 * DUR[1], 1.0, -27, 40, 52)
    # 2 the two calf muscles (a flex) and the tendon they pull on (a twang)
    M.fx_(fol('creak'), B[2] + 0.3, -25); M.fx_(M.rumble(1.0, f=36, seed=3), B[2] + 0.2, -29); twang(B[2] + 0.56 * DUR[2], -23)
    # 3 the tibial nerve: signals zip down into the muscles; the dive into the muscle
    for j in range(5): zap(B[3] + 0.1 + 0.32 * j, 0.24, -22 - (j % 2) * 2, 600 + 80 * j, 2400 + 100 * j, 0.25 * ((j % 3) - 1))
    M.fx_(S.whoosh(0.6, 300, 3200), B[3] + 0.72 * DUR[3], -21)
    # 4 inside: three signals, each a zip, a squeeze and a let-go (VOLLEYS in cramp.py: 0.25, 1.3, 2.35 s; arrive ~0.35 s later)
    n4 = int(DUR[4] * SR); M.fx_(M.rumble(DUR[4], f=24, seed=4)[:n4], B[4], -31)
    for v in (0.25, 1.3, 2.35): zap(B[4] + v, 0.3, -23, 500, 1600); squeeze(B[4] + v + 0.36, -21)
    # 5 misfire: clicks on their own, faster and faster, the muscle straining
    clicks(B[5] + 0.05, DUR[5] - 0.05, -22, 2.0, 30.0); strain(B[5] + 0.4, DUR[5] - 0.3, -25, 45, 70)
    for j in range(3): squeeze(B[5] + 0.5 + 0.8 * j, -25)
    # 6 a hundred and fifty a second: the clicks fuse into a 150 Hz buzz (it carries through the locked knot in 7)
    buzz150(B[6] - 0.3, DUR[6] + 0.3 + 0.4, -23, 0.35, 0.25); clicks(B[6], DUR[6], -27, 30.0, 60.0, 5)
    # 7 locked: pull back out (whoosh), the knot creaking tight; he grips it (sheets)
    M.fx_(S.whoosh(0.4, 3000, 300), B[7], -22); strain(B[7] + 0.3, DUR[7] - 0.4, -21, 52, 80); buzz150(B[7] + 0.3, 0.55 * DUR[7], -28, 0.1, 0.4)
    rustle(B[7] + 0.56 * DUR[7], 0.7, -25, 40); M.fx_(fol('thud'), B[7] + 0.58 * DUR[7], -28)
    # 8 straighten the leg, pull the toes: sheets, the bed, a long pull
    rustle(B[8] + 0.05, 1.0, -23, 40); bed(B[8] + 0.3, -26); M.fx_(S.whoosh(0.8, 250, 1200), B[8] + 0.9, -26); rustle(B[8] + 1.5, 0.5, -28)
    # 9 the stretch shuts it off: the buzz winds down to nothing, then calm
    wind_down(B[9] + 0.15, 1.7, -21); M.fx_(M.rumble(1.5, f=30, seed=8), B[9] + 0.1, -30)
    for j in range(4): M.fx_(S.pop_note(76 + 3 * j, 0.06), B[9] + 1.9 + 0.12 * j, -31)
    # 10 sore for hours: rubbing the calf, the bed, a sigh-like whoosh
    rub(B[10] + 0.1, DUR[10] - 0.3, -24); bed(B[10] + 0.2, -27); M.fx_(S.whoosh(0.9, 700, 250), B[10] + 0.4 * DUR[10], -28)
    M.fx_(fol('tick'), B[10] + 0.5 * DUR[10], -29)

elif name == 'robot':
    # The machine that builds itself. A brass clockwork robot: its balance ticks 5 times a second (tick, tock), its gear-driven arms whirr
    # (a fast run of tiny teeth clicks), parts land with small bright tinks, the tape reader's pins drop into holes (soft ticks, in time
    # with the rows in the picture), the copier's punches clack through paper; DNA and the cell get air and shimmer; the copy winds up
    # (its ratchet clicking), its heart starts ticking, its eye powers on.
    from studio.sfx import foley as F
    def fol(nm, **kw): return np.asarray(F.Track.make(nm, **kw), float)
    g_ = np.random.default_rng(57)
    END = B[-1] + DUR[-1]
    def tick(t, hi=True, db=-30, pan=0.0): M.fx_(fol('tick', hi=hi), t, db, pan)
    def ticking(t0, t1, db=-31, rate=5.0, ramp=0.0, pan=0.0):           # the balance: 5 ticks a second (2.5 swings), tick-tock
        k = 0; tt = t0
        while tt < t1:
            a = min(1.0, (tt - t0) / ramp) if ramp > 0 else 1.0
            tick(tt, k % 2 == 0, db + 20 * np.log10(max(a, 0.05)), pan); k += 1; tt += 1.0 / rate
    def tink(t, m=96, db=-22, pan=0.0):                                  # a brass part set down on its arbor
        M.fx_(fol('clink', m=m), t, db, pan); M.fx_(S.bell(m + 12, 0.5, dec=0.12), t + 0.004, db - 8, pan)
    def whirr(t, dur, db=-27, f0=70, f1=110, pan=0.0):                  # gear-driven joint: a run of tiny teeth clicks under a soft hum
        n = int(dur * SR); tt = np.arange(n) / SR; f = f0 + (f1 - f0) * np.sin(np.pi * tt / dur)
        ph = np.cumsum(f) / SR; teeth = np.exp(-((ph % 1.0) * 30.0)) * (0.6 + 0.4 * g_.random(n))
        x = S.bp(teeth + 0.2 * np.sin(2 * np.pi * 3 * ph), 900, 7000) + 0.25 * S.lp(np.sin(2 * np.pi * 2.0 * np.cumsum(f) / SR), 600)
        M.fx_(S.norm(x) * np.sin(np.pi * tt / dur) ** 0.7, t, db, pan)
    def paper(t, dur, db=-33):                                           # paper tape sliding over brass
        n = int(dur * SR); tt = np.arange(n) / SR
        M.fx_(S.norm(S.bp(g_.standard_normal(n), 1800, 7500)) * (0.7 + 0.3 * np.sin(2 * np.pi * 3.2 * tt)) * M.env(n, 0.1, 0.15), t, db)
    def pin(t, db=-27, pan=0.0):                                         # a reading pin dropping into a hole
        M.fx_(fol('telegraph'), t, db, pan)
    def punch_(t, db=-23, pan=0.0):                                      # a punch through paper: a dry clack and a tiny tear
        M.fx_(fol('typekey'), t, db, pan); n = int(0.03 * SR); M.fx_(S.norm(S.bp(g_.standard_normal(n), 2500, 9000)) * np.exp(-np.arange(n) / (0.006 * SR)), t + 0.006, db - 6, pan)
    def ratchet(t0, t1, n_teeth, db=-24, pan=0.0):                      # winding: one click for every ratchet tooth that passes
        for k in range(n_teeth): M.fx_(fol('tick', hi=True), t0 + (t1 - t0) * (k + 0.5) / n_teeth, db - 3 * (k % 2), pan)
    def shimmer(t, dur, db=-30, base=84):                                # soft glassy air for DNA and the cell
        for j, m in enumerate((base, base + 7, base + 12, base + 16, base + 19)): M.fx_(S.bell(m, dur * 0.6, dec=dur * 0.25), t + j * dur * 0.12, db - j)
        n = int(dur * SR); M.fx_(S.norm(S.bp(g_.standard_normal(n), 3000, 9000)) * np.sin(np.pi * np.arange(n) / n) ** 2, t, db - 4)
    def squelch(t, dur, db=-27):                                         # the cell pinching in two: a soft wet stretch
        n = int(dur * SR); tt = np.arange(n) / SR; f = 90 + 160 * (tt / dur) ** 2
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.5 + 0.5 * np.sin(2 * np.pi * 7 * tt)) + 0.3 * S.bp(g_.standard_normal(n), 200, 1200)
        M.fx_(S.norm(S.lp(x, 1500)) * np.sin(np.pi * tt / dur) ** 1.5, t, db)
    def power_up(t, db=-24):                                             # the eye lighting: a rising hum and a soft glassy ping
        n = int(0.9 * SR); tt = np.arange(n) / SR; f = 110 * 2 ** (tt / 0.9 * 1.5)
        M.fx_(S.norm(S.lp(np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * np.sin(4 * np.pi * np.cumsum(f) / SR), 1800)) * (tt / 0.9) ** 1.5 * np.clip((0.9 - tt) / 0.1, 0, 1), t, db)
        M.fx_(S.bell(93, 1.2, dec=0.5), t + 0.85, db - 2)
    def power_down(t, db=-25):                                           # 'no plans': a hollow falling hum
        n = int(1.0 * SR); tt = np.arange(n) / SR; f = 220 * 2 ** (-tt * 1.6)
        M.fx_(S.norm(S.lp(np.sin(2 * np.pi * np.cumsum(f) / SR), 1200)) * np.exp(-tt / 0.45), t, db)
    # the tape bits, the same hash the picture uses (robot.py tape_bit / hole_depth) so pin and punch sounds land on real holes
    def tbit(row, col):
        if col == 2: return True
        v = np.float32(np.sin(np.float32(row) * np.float32(12.9898) + np.float32(col) * np.float32(78.233))) * np.float32(43758.55)
        return float(v - np.floor(v)) > 0.45
    def tape_path_top():
        P = [np.array((-0.011 + 0.0069 * np.cos(a), 0.012 + 0.0069 * np.sin(a))) for a in np.linspace(np.pi * 0.95, np.pi * 0.5, 7)]
        a0 = P[-1]; a1 = np.array((0.0033 * np.cos(np.pi * 0.75), 0.024 + 0.0033 * np.sin(np.pi * 0.75)))
        P += [a0 + (a1 - a0) * k / 6 for k in range(1, 7)]
        P += [np.array((0.0033 * np.cos(a), 0.024 + 0.0033 * np.sin(a))) for a in np.linspace(np.pi * 0.75, np.pi * 0.25, 13)[1:]]
        return sum(np.linalg.norm(P[i] - P[i - 1]) for i in range(1, 19))
    TU_TOP, ROW = tape_path_top(), 0.0025
    def row_events(t0, t1, coord_at, cols=(1, 3, 4)):                    # (time, number of holes) each time a row centre passes the pins
        out = []; ts = np.arange(t0, t1, 1.0 / 600); c = np.array([coord_at(x) for x in ts]); r = np.floor(c / ROW - 0.5)
        for i in range(1, len(ts)):
            if r[i] != r[i - 1]:
                rr = int(max(r[i], r[i - 1])); nb_ = sum(tbit(rr, cc) for cc in cols)
                if nb_: out.append((ts[i], nb_))
        return out
    M.music_drop = 14.0
    M.lufs = -16.0; M.fx_under = 11.0; M.air = 0.0                    # the calmer house mix (owner, Nov 9)
    st5 = B[5] + 0.55 * DUR[5]; wake = B[10] + 0.4 * DUR[10]
    M.hype_score(bpm=100, key=57, db=-18, anchor=wake, plan=[
        (0.0, B[2], 'light'), (B[2], B[4], 'full'), (B[4], B[5], 'light'), (B[5], st5, 'build'), (st5, B[6], 'stop'),
        (B[6], B[10], 'light'), (B[10], wake, 'build'), (wake, END, 'full')])
    # all through the workshop beats the builder ticks quietly (louder in its close-ups)
    ticking(0.0, B[4], -33); ticking(B[5], B[8], -34); ticking(B[10] + 0.4 * DUR[10], END, -32, ramp=0.4)
    # 0 picks a wheel out of the tray (whirr down, grip click), carries it (whirr), sets it on the copy (tink)
    whirr(0.0, 0.8, -26, 80, 120, 0.2); M.fx_(fol('clack'), 0.27 * 0.92 * DUR[0], -30, 0.2)
    whirr(0.34 * 0.92 * DUR[0], 0.52 * 0.92 * DUR[0], -25, 60, 130, -0.1); tink(0.9 * 0.92 * DUR[0], 96, -22, -0.2)
    # 1 the reader: paper sliding, a pin dropping into each hole as the rows pass
    paper(B[1], DUR[1], -31)
    for te, nh in row_events(B[1], B[2], lambda x: TU_TOP - x * 0.008):
        for j in range(nh): pin(te + 0.012 * j, -27 + 2 * (j == 0), 0.15 * (j - 1))
    # 2 one row, one part: whirr to the tray, grip, carry, set the third wheel in
    u2 = lambda v: B[2] + DUR[2] * (0.05 + 0.9 * v)
    whirr(u2(0.0), u2(0.25) - u2(0.0), -26, 70, 120); M.fx_(fol('clack'), u2(0.3), -30); whirr(u2(0.34), u2(0.86) - u2(0.34), -25, 60, 125); tink(u2(0.9), 99, -22)
    # 3 two wheels drop onto their arbors and mesh; then the builder's own train turning fast (teeth chattering)
    tink(B[3] + 0.22 * DUR[3], 101, -22, 0.2); tink(B[3] + 0.4 * DUR[3], 94, -22, -0.2)
    ticking(B[3] + 0.45 * DUR[3], B[4], -26, rate=30.0); whirr(B[3] + 0.45 * DUR[3], 0.55 * DUR[3], -27, 140, 160)
    # 4 its heart: the balance close up, tick and tock loud and clear, a little spring shimmer
    ticking(B[4], B[5], -22); M.fx_(S.bell(100, 2.0, dec=0.9), B[4] + 0.3, -36)
    # 5 time-lapse: every part lands (a flurry of tinks, the arms a blur), then the empty copy: power down, tape-stop in the score
    nl = 19
    for i in range(nl): tink(B[5] + DUR[5] * (0.04 + 0.5 * (i + 1.4) / nl), (89, 94, 96, 99, 101, 103)[i % 6], -27 - (i % 3), 0.3 * ((i % 3) - 1))
    whirr(B[5], 0.58 * DUR[5], -27, 160, 200); power_down(st5 - 0.05, -25)
    # 6 the copier: tape sliding, a punch clack on every row that has a hole, chips pattering down the chute
    paper(B[6], DUR[6], -29)
    for te, nh in row_events(B[6], B[7], lambda x: 0.07 - 0.06 + (x - B[6]) * 0.02):
        punch_(te, -23 - (3 - nh)); pin(te - 0.01, -31, 0.3)
        for j in range(nh): M.fx_(S.pop_note(108 + 2 * j, 0.02), te + 0.05 + 0.03 * j, -38, -0.3)
    # 7 the copied tape goes into the copy: arm whirr, slide, a solid latch click
    whirr(B[7] + 0.05, 0.6 * DUR[7], -26, 70, 115, 0.2); paper(B[7] + 0.3 * DUR[7], 0.4 * DUR[7], -32); M.fx_(fol('clack'), B[7] + 0.72 * DUR[7], -23)
    tink(B[7] + 0.73 * DUR[7], 91, -27); whirr(B[7] + 0.76 * DUR[7], 0.22 * DUR[7], -29, 90, 120, 0.2)
    # 8 DNA, 9 the cell: air and glassy shimmer; the cell pinching in two
    shimmer(B[8] + 0.05, DUR[8], -29, 84); M.fx_(S.whoosh(1.2, 300, 2200), B[8] + 0.4, -32)
    shimmer(B[9] + 0.05, DUR[9], -30, 81); squelch(B[9] + 0.45 * DUR[9], 0.55 * DUR[9], -26)
    # 10 the copy winds up (ratchet clicking, one per tooth), its heart starts ticking, its eye powers on, it stands
    ratchet(B[10], B[10] + 0.4 * DUR[10], 19, -24); ticking(B[10] + 0.4 * DUR[10], B[11], -24, ramp=0.5)
    power_up(B[10] + 0.66 * DUR[10], -24); whirr(B[10] + 0.74 * DUR[10], 0.26 * DUR[10], -25, 60, 110)
    for k in range(6): M.fx_(fol('clink', m=103), B[10] + 0.95 * DUR[10] + 0.01 * k, -34)
    # 11 it walks to the tray (tripod gait: three feet land together, twice a step), then reaches for the next wheel (the loop)
    nst = 8; t11 = np.linspace(0, 1, 2000); kw = np.clip(t11 / 0.6, 0, 1); kw = kw * kw * (3 - 2 * kw)
    for g in (0, 1):
        for i in range(nst):
            land = (i + 1 + 0.5 * g) / nst
            if land <= 1.0:
                tl = B[11] + DUR[11] * float(t11[np.searchsorted(kw, land - 1e-6)])
                for j in range(3): M.fx_(fol('clink', m=(98, 101, 103)[j]), tl + 0.006 * j, -31 - j, 0.3 * (j - 1))
    whirr(B[11], 0.6 * DUR[11], -29, 90, 130); whirr(B[11] + 0.6 * DUR[11], 0.4 * DUR[11] + 0.05, -26, 80, 120, 0.2)

elif name == 'stone':
    # Kidney stone. He drops to his knees at the counter (gasp, knees on the floor); inside: a heartbeat and blood rushing in, pee
    # trickling down; in the kidney the waste crowds (fizzing gets thicker), crystals click together (glassy ticks), the stone
    # stacks up (stony clacks, lower each time); it drops into the ureter (a clunk, a slide); it scrapes (gritty rasp) and jams
    # (thud); the pain comes in waves (low swells with a held tone); a small one rattles through; water runs into a glass.
    from studio.sfx import foley as F
    def fol(nm, **kw): return np.asarray(F.Track.make(nm, **kw), float)
    g_ = np.random.default_rng(50)
    END = B[-1] + DUR[-1]
    def breath(t, dur=0.5, db=-27, sharp=True):                         # a sharp breath in through the teeth / a strained breath out
        n = int(dur * SR); tt = np.arange(n) / SR; x = S.bp(g_.standard_normal(n), 1400 if sharp else 500, 5200 if sharp else 2200)
        M.fx_(S.norm(x) * (np.minimum(tt / 0.05, 1) * np.exp(-tt / (dur * 0.45)) if sharp else np.sin(np.pi * tt / dur) ** 1.5), t, db)
    def tink(t, m=100, db=-25, pan=0.0):                                # two specks or crystals touching: a small glassy tick
        M.fx_(fol('clink', m=m), t, db, pan)
    def clack(t, db=-23, pan=0.0, lo=900):                              # a crystal landing on the stone: dry and stony
        n = int(0.07 * SR); x = S.bp(g_.standard_normal(n), lo, lo * 4) * np.exp(-np.arange(n) / (0.012 * SR)); M.fx_(S.norm(x), t, db, pan); M.fx_(S.pop_note(52, 0.05), t, db - 6, pan)
    def fizz(t, dur, db=-31, f0=2500, f1=6000, swell=True):             # waste in the water: a fine fizz that thickens
        n = int(dur * SR); tt = np.arange(n) / SR; x = S.bp(g_.standard_normal(n), f0, f1) * (0.6 + 0.4 * g_.random(n))
        M.fx_(S.norm(x) * ((tt / dur) ** 1.2 if swell else np.sin(np.pi * tt / dur)) * M.env(n, 0.05, 0.1), t, db)
    def rasp(t, dur, db=-24):                                           # stone on the lining: a gritty scrape, low-passed (no harsh top)
        n = int(dur * SR); tt = np.arange(n) / SR; x = S.bp(g_.standard_normal(n), 300, 2600) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 23 * tt + 3 * np.sin(2 * np.pi * 5 * tt))))
        M.fx_(S.norm(S.lp(x, 3000)) * np.sin(np.pi * tt / dur) ** 0.6, t, db)
    def trickle(t, dur, db=-30):                                        # pee / water running: soft bubbling
        n = int(dur * SR); tt = np.arange(n) / SR; x = np.zeros(n)
        for k in range(int(dur * 26)):
            i = int(g_.random() * (n - 2000)); f = 500 + 1400 * g_.random(); m = 1500; ee = np.exp(-np.arange(m) / (0.008 * SR)); x[i:i + m] += np.sin(2 * np.pi * f * (1 + 0.4 * np.arange(m) / m) * np.arange(m) / SR) * ee
        M.fx_(S.norm(S.lp(x, 2600)) * M.env(n, 0.08, 0.12), t, db)
    def swell(t, dur, db=-22, base=38):                                 # a wave of pain: a low swell with a tight held tone on top
        n = int(dur * SR); tt = np.arange(n) / SR; f = 440 * 2 ** ((base - 69) / 12)
        x = np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 1.5 * tt) + 0.12 * np.sin(2 * np.pi * f * 6 * tt)
        M.fx_(S.norm(S.lp(x, 900)) * np.sin(np.pi * tt / dur) ** 2, t, db)
    def pour(t, dur, db=-26):                                           # tap water filling a glass: the pitch of the glass rises as it fills
        n = int(dur * SR); tt = np.arange(n) / SR; x = S.bp(g_.standard_normal(n), 700, 3200) * 0.6; f = 300 + 500 * (tt / dur)
        x = x + 0.5 * np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.5 + 0.5 * g_.random(n))
        M.fx_(S.norm(S.lp(x, 3500)) * M.env(n, 0.06, 0.15), t, db)
    M.music_drop = 14.0
    M.lufs = -16.0; M.fx_under = 11.0; M.air = 0.0                    # the calmer house mix (owner, Nov 9)
    jam = B[7] + 0.64 * DUR[7]
    M.hype_score(bpm=104, key=50, db=-18, anchor=B[8], plan=[
        (0.0, B[1], 'light'), (B[1], B[3], 'light'), (B[3], B[6], 'build'), (B[6], jam, 'full'), (jam, B[8], 'stop'), (B[8], B[10], 'full'), (B[10], END, 'light')])
    # 0 the pain hits: sharp breath, he goes down (cloth, two knees on the floor), a groan-breath, the counter creaks under his hand
    breath(0.02, 0.45, -24); M.fx_(S.whoosh(0.5, 300, 1500), 0.25, -27)
    kn = 0.4 * DUR[0]; M.fx_(fol('thud'), kn, -19, -0.15); M.fx_(fol('thud'), kn + 0.05, -21, 0.15); M.fx_(M.rumble(0.4), kn, -27)
    breath(kn + 0.25, 0.7, -27, sharp=False); M.fx_(fol('creak'), kn + 0.1, -31, 0.4); breath(B[0] + 0.8 * DUR[0], 0.4, -28)
    M.heartbeat(0.1, B[3] - 0.1, 96, 84, -26)
    # 1 into him: the x-ray comes on (airy sweep), the kidney is found (soft low ping)
    M.fx_(S.whoosh(0.9, 400, 3000), B[1], -27); M.fx_(S.bell(62, 1.6, dec=0.7), B[1] + 0.55 * DUR[1], -30)
    # 2 blood rushes in (pulsing whoosh with each beat), then the pee trickles down to the bladder, small drips landing
    for k in range(4): M.fx_(S.whoosh(0.3, 200, 900), B[2] + 0.05 + k * 0.3, -28, -0.2)
    trickle(B[2] + 0.3 * DUR[2], 0.7 * DUR[2], -28)
    for k in range(5): M.fx_(S.pop_note(74 + 3 * (k % 3), 0.05), B[2] + 0.45 * DUR[2] + k * 0.24, -32, 0.2)
    # 3 not enough water: the fizz of waste gets thicker and lower as it packs in; specks start bumping (ticks, faster)
    fizz(B[3], DUR[3], -29, 2200, 6000); M.fx_(M.rumble(0.7 * DUR[3]), B[3] + 0.3 * DUR[3], -30)
    tt_ = B[3] + 0.15
    k = 0
    while tt_ < B[4]: tink(tt_, 96 + (k * 5) % 12, -31 + min(k, 5), 0.5 * ((k % 3) - 1)); tt_ += max(0.09, 0.34 - 0.03 * k); k += 1
    # 4 calcium and oxalate lock together: quick glassy ticks in bursts as each crystal forms (16 crystals), a bright ring as they finish
    for i in range(16):
        tc = B[4] + DUR[4] * (0.12 + 0.72 * i / 15)
        for j in range(3): tink(tc + 0.035 * j, 98 + (i * 3 + j * 4) % 14, -27 - j, 0.6 * ((i % 3) - 1))
    M.fx_(S.bell(98, 0.9, dec=0.35), B[4] + 0.88 * DUR[4], -30)
    # 5 the stone stacks up: a crystal lands every tenth of a second, the sound getting lower and stonier as it grows; a last heavy clack
    n5 = int(DUR[5] * 0.9 / 0.105)
    for i in range(n5): clack(B[5] + 0.05 + i * 0.105, -26 + 3 * i / n5, 0.4 * ((i % 3) - 1), 1400 - 800 * i / n5)
    M.fx_(fol('thud'), B[5] + 0.93 * DUR[5], -23); M.fx_(M.rumble(0.5 * DUR[5]), B[5] + 0.5 * DUR[5], -29)
    # 6 it breaks loose (a crack), rolls out of the funnel (rattle) and drops into the ureter (clunk)
    clack(B[6] + 0.15 * DUR[6], -20, 0, 700); M.fx_(S.impact(), B[6] + 0.15 * DUR[6], -27)
    for k in range(7): clack(B[6] + DUR[6] * (0.24 + 0.07 * k), -27, 0.3 * ((k % 3) - 1), 1000)
    M.fx_(fol('thud'), B[6] + 0.78 * DUR[6], -21); M.fx_(S.whoosh(0.5, 200, 1200), B[6] + 0.55 * DUR[6], -28); breath(B[6] + 0.85 * DUR[6], 0.35, -27)
    # 7 scraping down the lining (rasp, in jerks), then jammed: a hard thud, the score cuts out, pee starts to fill behind it
    for k in range(4): rasp(B[7] + DUR[7] * (0.02 + 0.15 * k), 0.14 * DUR[7] + 0.1, -23 - k * 0.5)
    M.fx_(fol('thud'), jam, -17); M.fx_(S.impact(), jam, -22); M.fx_(M.rumble(0.6), jam, -24); trickle(jam + 0.15, B[8] - jam - 0.15, -29)
    # 8 backed up: pressure building (rising low hum, bubbling), the pain in waves: three swells with a strained breath on each
    trickle(B[8], DUR[8], -30)
    for k in range(3):
        tw = B[8] + 0.05 + k * 0.8; swell(tw, 0.75, -21 + k); breath(tw + 0.3, 0.35, -28); M.fx_(S.pop_note(40, 0.12), tw + 0.36, -24)
    # 9 a small stone: carried down by the squeeze waves (soft gulps, a light rattle, a plink as it drops out); a big one: thuds, no go
    for k in range(4): M.fx_(S.whoosh(0.28, 150, 700), B[9] + 0.04 + k * 0.3, -28); tink(B[9] + 0.12 + k * 0.3, 92 + 2 * k, -29)
    M.fx_(S.pop_note(86, 0.08), B[9] + 0.46 * DUR[9], -25); M.fx_(S.bell(86, 0.6, dec=0.2), B[9] + 0.47 * DUR[9], -31)
    for k in range(3): M.fx_(fol('thud'), B[9] + DUR[9] * (0.56 + 0.15 * k), -21 + k); rasp(B[9] + DUR[9] * (0.6 + 0.15 * k), 0.2, -27)
    # 10 water: the tap runs into the glass (the note of the glass rising as it fills), a bright ping for one in ten
    M.fx_(fol('tick', hi=False), B[10] + 0.02, -27); pour(B[10] + 0.05, DUR[10] - 0.1, -24); M.fx_(S.bell(86, 1.0, dec=0.4), B[10] + 0.1, -30)
    # 11 back at the counter: fridge-quiet room, his breath catches, the heartbeat picks up into the loop
    M.heartbeat(B[11] + 0.2, END, 70, 96, -27); breath(B[11] + 0.62 * DUR[11], 0.4, -26); M.fx_(fol('creak'), B[11] + 0.75 * DUR[11], -31, 0.4)
    M.fx_(S.whoosh(0.6, 300, 1600), END - 0.6, -29)

elif name == 'torn':
    # Sucked into a tornado. The roar (a deep rumbling wind that swells with how close the funnel is, low-passed so it never hisses),
    # gusts whooshing past, debris (wood knocks, glass tinkles, rocks clacking) all around him; slow motion = the roar drops in pitch and
    # the hits stretch; a board zips past the camera; the trailer door rips, thunder; the map dings as the path draws; a soft landing in
    # grass; the closet: the house groaning, the bulb rattling, his breathing; then the wind builds back up into the loop.
    from studio.sfx import foley as F
    def fol(nm, **kw): return np.asarray(F.Track.make(nm, **kw), float)
    g_ = np.random.default_rng(45)
    END = B[-1] + DUR[-1]
    def roar(t0, t1, db=-24, lo=60, hi=900, swell=None, pitch=1.0):  # the tornado's roar: rumbling, gusting wind (no hiss)
        n = int((t1 - t0) * SR); tt = np.arange(n) / SR
        x = S.lp(g_.standard_normal(n), hi * pitch) * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 0.7 * tt + 2 * np.sin(2 * np.pi * 0.23 * tt))))
        x = x + 0.6 * S.lp(g_.standard_normal(n), lo * 2 * pitch)
        env = np.ones(n) if swell is None else np.interp(tt, np.linspace(0, tt[-1] if n else 1, len(swell)), swell)
        M.fx_(S.norm(S.bp(x, lo * pitch, hi * pitch)) * env * M.env(n, 0.15, 0.2), t0, db)
    def gust(t, dur=0.6, db=-26, pan=0.0): M.fx_(S.whoosh(dur, 200, 1600), t, db, pan)
    def wood(t, db=-25, pan=0.0):                                    # a board knocking / tumbling
        n = int(0.09 * SR); x = S.bp(g_.standard_normal(n), 250, 1400) * np.exp(-np.arange(n) / (0.015 * SR)); M.fx_(S.norm(x), t, db, pan); M.fx_(S.pop_note(48 + int(g_.integers(0, 6)), 0.06), t, db - 5, pan)
    def glass(t, db=-29, pan=0.0):
        for j in range(3): M.fx_(fol('clink', m=100 + int(g_.integers(0, 12))), t + 0.025 * j, db - 2 * j, pan)
    def rock(t, db=-27, pan=0.0):
        n = int(0.05 * SR); x = S.bp(g_.standard_normal(n), 800, 3200) * np.exp(-np.arange(n) / (0.008 * SR)); M.fx_(S.norm(x), t, db, pan)
    def debris(t0, t1, rate, db=-26, slow=1.0):                     # a mix of hits scattered left and right
        tt_ = t0
        while tt_ < t1:
            r = g_.random(); pn = float(g_.uniform(-0.8, 0.8))
            if r < 0.45: wood(tt_, db, pn)
            elif r < 0.75: rock(tt_, db - 1, pn)
            else: glass(tt_, db - 3, pn)
            tt_ += float(g_.exponential(1.0 / rate)) * slow + 0.04
    def thunder(t, db=-20):
        n = int(2.2 * SR); tt = np.arange(n) / SR; x = S.lp(g_.standard_normal(n), 300) * (np.exp(-tt / 0.9) + 0.6 * np.exp(-((tt - 0.25) / 0.1) ** 2))
        M.fx_(S.norm(x), t, db); M.fx_(S.impact(), t, db - 4)
    M.music_drop = 14.0
    M.lufs = -16.0; M.fx_under = 11.0; M.air = 0.0                    # the calmer house mix (owner, Nov 9)
    M.hype_score(bpm=96, key=45, db=-18, anchor=B[1], plan=[
        (0.0, B[1], 'build'), (B[1], B[4], 'full'), (B[4], B[7], 'light'), (B[7], B[8], 'full'), (B[8], B[10], 'light'), (B[10], B[11], 'stop'), (B[11], END, 'build')])
    # 0 ripped up: the roar right on top of him, gusts, junk hitting all around, his shout-breath
    roar(0.0, B[1], -21, swell=[0.8, 1.0, 1.0]); gust(0.05, 0.7, -24); gust(1.2, 0.8, -25, 0.4); debris(0.1, B[1], 7, -26)
    n = int(0.5 * SR); M.fx_(S.norm(S.bp(g_.standard_normal(n), 600, 2500)) * np.exp(-np.arange(n) / (0.15 * SR)), 0.3, -28)
    # 1 the inflow: wide, the roar further off; the streams whoosh in, faster (rising whooshes)
    roar(B[1], B[2], -25, 50, 700)
    for k in range(5): M.fx_(S.whoosh(0.6 - 0.07 * k, 200 + 80 * k, 1200 + 300 * k), B[1] + 0.3 + k * 0.6, -27, 0.6 * ((k % 3) - 1))
    # 2 straight up the middle: a rising roar, a big upward whoosh
    roar(B[2], B[3], -22, 70, 1000, swell=[0.6, 1.0]); M.fx_(S.whoosh(1.4, 150, 2800), B[2], -23); debris(B[2], B[3], 6, -27)
    # 3 200+ mph: the full roar, a lightning crack
    roar(B[3], B[4], -21, 50, 900); thunder(B[3] + 0.35 * DUR[3], -22); debris(B[3], B[4], 4, -29)
    # 4-6 slow motion: everything drops in pitch and stretches; hits are slow and heavy; a board zips past the camera (B6)
    roar(B[4], B[7], -24, 40, 500, pitch=0.6); M.fx_(S.whoosh(1.0, 600, 120), B[4] - 0.05, -24)
    debris(B[4], B[6], 2.6, -24, slow=1.0)
    for k in range(4): M.fx_(S.pop_note(40 + 2 * k, 0.4), B[5] + 0.4 + k * 1.0, -30)
    zip_t = B[6] + 0.55 * DUR[6]; M.fx_(S.whoosh(0.45, 300, 3200), zip_t - 0.2, -21, 0.7); wood(zip_t + 0.1, -24, 0.8); debris(B[6], B[7], 2.5, -27)
    # 7 the trailer: lightning and thunder, the door ripped off its hinges, glass breaking, the roar back up full speed
    roar(B[7], B[8], -21, 60, 900, swell=[0.7, 1.0]); thunder(B[7] + 0.3 * DUR[7], -19); M.fx_(fol('creak'), B[7] + 0.15 * DUR[7], -25)
    wood(B[7] + 0.27 * DUR[7], -21); glass(B[7] + 0.3 * DUR[7], -25); debris(B[7] + 0.3 * DUR[7], B[8], 6, -26)
    # 8 the map: the roar far off, a ticking as the path draws, a ding when it lands
    roar(B[8], B[9], -30, 40, 500)
    for k in range(10): M.fx_(fol('tick', hi=k % 2 == 0), B[8] + 0.1 + k * 0.22, -30)
    M.fx_(S.bell(84, 1.0, dec=0.4), B[8] + 0.9 * DUR[8], -26)
    # 9 he lands in a field: a thump in the grass, quiet wind, a groan-breath, crickets far off
    M.fx_(fol('thud'), B[9] + 0.03, -21); n = int(DUR[9] * SR); M.fx_(S.norm(S.bp(g_.standard_normal(n), 300, 1500)) * 0.5 * M.env(n, 0.3, 0.3), B[9], -31)
    for k in range(6): M.fx_(S.pop_note(96 + (k % 2), 0.03), B[9] + 0.5 + k * 0.25, -34, 0.6)
    n = int(0.6 * SR); M.fx_(S.norm(S.bp(g_.standard_normal(n), 300, 1400)) * np.sin(np.pi * np.arange(n) / n) ** 1.5, B[9] + 0.6 * DUR[9], -28)
    # 10 the closet: the house groaning and shaking, the bulb chain rattling, muffled roar through the walls, his fast breathing
    roar(B[10], B[11], -25, 40, 300); M.fx_(fol('creak'), B[10] + 0.2, -24, -0.3); M.fx_(fol('creak'), B[10] + 1.6, -25, 0.3)
    for k in range(int(DUR[10] / 0.18)): M.fx_(fol('clink', m=104 + (k % 3)), B[10] + 0.1 + k * 0.18, -33, 0.2)
    for k in range(4):
        n = int(0.3 * SR); M.fx_(S.norm(S.bp(g_.standard_normal(n), 700, 2400)) * np.sin(np.pi * np.arange(n) / n), B[10] + 0.3 + k * 0.7, -30)
    M.rumble and M.fx_(M.rumble(DUR[10]), B[10], -27)
    # 11 back outside: the roar builds from far to right on top of him (into frame one), grass and junk start moving
    roar(B[11], END, -23, 50, 900, swell=[0.2, 0.5, 1.0]); gust(B[11] + 0.6, 0.8, -27, -0.4); gust(B[11] + 1.9, 0.8, -25, 0.4)
    debris(B[11] + 0.55 * DUR[11], END, 5, -27); M.fx_(S.whoosh(0.7, 200, 1800), END - 0.7, -25)

elif name == 'cabin':
    # A plane loses cabin pressure. A window bangs out (a sharp pop + glass), the air roars out of the hole (a big low-passed rush that
    # fades over a few seconds), paper flutter; his ears: a muffled ring; the x-ray: a slowing heartbeat, everything woozy and pitched
    # down; the masks clatter down with a ding; the dive: engines and rushing air, altitude ticks; slow breathing in the mask; 2024: a
    # jet passing, the plug bangs out in slow motion, cabin wind, a shirt flapping, phones whooshing out; the roadside: birds, a car;
    # then the calm cabin hum, a creak in the window, and the bang again (the loop).
    from studio.sfx import foley as F
    def fol(nm, **kw): return np.asarray(F.Track.make(nm, **kw), float)
    g_ = np.random.default_rng(51)
    END = B[-1] + DUR[-1]
    def rush(t0, t1, db=-22, lo=60, hi=1400, swell=None, pitch=1.0):     # air roaring out of a hole (no hiss)
        n = int((t1 - t0) * SR); tt = np.arange(n) / SR
        x = S.lp(g_.standard_normal(n), hi * pitch) * (0.75 + 0.25 * np.abs(np.sin(2 * np.pi * 1.3 * tt + 2 * np.sin(2 * np.pi * 0.4 * tt))))
        x = x + 0.5 * S.lp(g_.standard_normal(n), lo * 2 * pitch)
        env = np.ones(n) if swell is None else np.interp(tt, np.linspace(0, tt[-1] if n else 1, len(swell)), swell)
        M.fx_(S.norm(S.bp(x, lo * pitch, hi * pitch)) * env * M.env(n, 0.03, 0.2), t0, db)
    def bang(t, db=-17):                                              # the window / plug going: a pop, a thump, glass
        M.fx_(S.impact(0.5), t, db); M.fx_(fol('thud'), t, db - 3)
        for j in range(4): M.fx_(fol('clink', m=100 + int(g_.integers(0, 12))), t + 0.02 + 0.03 * j, db - 9 - 2 * j, float(g_.uniform(-0.5, 0.5)))
    def flutter(t0, t1, db=-30):                                      # paper flapping
        tt_ = t0
        while tt_ < t1:
            n = int(0.03 * SR); x = S.bp(g_.standard_normal(n), 1200, 4500) * np.exp(-np.arange(n) / (0.006 * SR))
            M.fx_(S.norm(x), tt_, db, float(g_.uniform(-0.6, 0.6))); tt_ += float(g_.uniform(0.03, 0.09))
    def hum(t0, t1, db=-33, f=95):                                    # airliner cabin hum
        n = int((t1 - t0) * SR); tt = np.arange(n) / SR
        x = 0.5 * np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(2 * np.pi * 2 * f * tt) + 0.4 * S.norm(S.lp(g_.standard_normal(n), 400))
        M.fx_(x * M.env(n, 0.2, 0.2), t0, db)
    def beat_(t, db=-27): M.fx_(S.impact(0.2), t, db); M.fx_(S.impact(0.14), t + 0.17, db - 4)
    def breath(t, dur=1.0, db=-30, out=False):                        # a breath through the mask (a soft, plasticky rush)
        n = int(dur * SR); x = S.bp(g_.standard_normal(n), 500 if out else 900, 2400 if out else 3600) * np.sin(np.pi * np.arange(n) / n) ** 1.5
        M.fx_(S.norm(x), t, db)
    def ding(t, db=-24): M.fx_(S.bell(81, 1.0, dec=0.5), t, db); M.fx_(S.bell(76, 1.0, dec=0.6), t + 0.35, db - 1)
    M.music_drop = 14.0
    M.lufs = -16.0; M.fx_under = 11.0; M.air = 0.0
    M.hype_score(bpm=100, key=50, db=-18, anchor=B[1], plan=[
        (0.0, B[1], 'build'), (B[1], B[3], 'full'), (B[3], B[4], 'light'), (B[4], B[7], 'full'), (B[7], B[8], 'light'), (B[8], B[11], 'full'), (B[11], B[13], 'light'), (B[13], END, 'build')])
    # 0-1 the window goes: bang, the roar out of the hole, paper flutter, a big whoosh past the camera
    bang(0.0); rush(0.0, B[2] + 1.0, -20, swell=[1.0, 1.0, 0.75, 0.5]); flutter(0.05, B[2], -30); M.fx_(S.whoosh(0.6, 2600, 300), 0.08, -23, 0.5)
    for k in range(4): M.fx_(S.whoosh(0.5, 300 + 120 * k, 2200), B[1] + 0.25 + 0.55 * k, -27, 0.5 * ((k % 3) - 1))
    # 2 fifteen seconds: the roar fades, his ears ring, a clock-like tick
    M.fx_(np.sin(2 * np.pi * 3100 * np.arange(int(DUR[2] * SR)) / SR) * M.env(int(DUR[2] * SR), 0.3, 0.6) * 0.3, B[2], -38)
    for k in range(int(DUR[2] / 0.5)): M.fx_(fol('tick', hi=k % 2 == 0), B[2] + 0.1 + k * 0.5, -28)
    # 3 the x-ray: a slow heartbeat, the wind far off and pitched down, a woozy whoosh
    for k in range(int(DUR[3] / 0.85)): beat_(B[3] + 0.15 + k * (0.75 + 0.06 * k), -26)
    rush(B[3], B[4], -32, 40, 400, pitch=0.6); M.fx_(S.whoosh(1.4, 900, 150), B[3], -28)
    # 4 masks: the doors pop, masks clatter down, the chime, his grab
    t4 = B[4] + 0.15; M.fx_(fol('clack'), t4, -23); M.fx_(fol('clack'), t4 + 0.04, -26, -0.4); M.fx_(fol('clack'), t4 + 0.07, -27, 0.4)
    for k in range(10): M.fx_(fol('clink', m=88 + (k % 5)), t4 + 0.3 + 0.07 * k, -33, float(g_.uniform(-0.7, 0.7)))
    ding(t4 + 0.6); rush(B[4], B[5], -30, 60, 900); M.fx_(S.whoosh(0.35, 400, 1800), B[4] + DUR[4] * 0.55, -28)
    # 5 the dive: engines, rushing air rising, fast altitude ticks
    rush(B[5], B[6], -23, 50, 1600, swell=[0.5, 1.0]); hum(B[5], B[6], -30, 70)
    for k in range(int(DUR[5] / 0.12)): M.fx_(fol('tick', hi=True), B[5] + 0.1 + k * 0.12, -33)
    M.fx_(S.whoosh(1.2, 200, 2500), B[5], -25)
    # 6 the mask: slow breaths, the cabin hum back
    hum(B[6], B[7], -32)
    for k in range(int(DUR[6] / 1.3)): breath(B[6] + 0.1 + k * 1.3, 0.6, -29); breath(B[6] + 0.75 + k * 1.3, 0.55, -31, out=True)
    # 7 2024: a jet flying past (rising then falling roar)
    rush(B[7], B[8], -24, 70, 1800, swell=[0.3, 1.0, 0.6]); hum(B[7], B[8], -30, 60)
    # 8 the plug goes (slow motion): a deep slowed bang and a long low whoosh
    tb8 = B[8] + 0.12 / 0.35; M.fx_(S.impact(0.9), tb8, -18); M.fx_(fol('thud'), tb8, -21); M.fx_(S.whoosh(1.4, 800, 120), tb8, -23); rush(tb8, B[9], -26, 40, 500, pitch=0.6)
    # 9-10 cabin wind through the hole, papers, a shirt flapping, phones whooshing out
    rush(B[9], B[11], -21, 60, 1300); flutter(B[9], B[11], -29)
    for k in range(int(DUR[10] / 0.07)):
        n = int(0.05 * SR); M.fx_(S.norm(S.bp(g_.standard_normal(n), 250, 1200)) * np.exp(-np.arange(n) / (0.015 * SR)), B[10] + k * 0.07, -29, -0.3)
    M.fx_(S.whoosh(0.4, 500, 2600), B[10] + 0.45 * DUR[10], -24, -0.5); M.fx_(S.whoosh(0.4, 600, 3000), B[10] + 0.75 * DUR[10], -25, -0.6)
    # 11-12 the roadside: birds, a car passing, a soft phone buzz; "no one died": a warm swell
    for k in range(7): M.fx_(S.pop_note(93 + (k % 3) * 2, 0.04), B[11] + 0.2 + k * 0.27, -31, 0.5)
    M.fx_(S.whoosh(1.6, 150, 900), B[11] + 0.3, -28, -0.6)
    for k in range(3):
        n = int(0.18 * SR); M.fx_(np.sin(2 * np.pi * 180 * np.arange(n) / SR) * (np.arange(n) % int(SR / 30) < SR / 60) * 0.5, B[11] + 0.9 + k * 0.32, -30)
    M.fx_(S.bell(76, 1.6, dec=0.8), B[12], -26)
    # 13 calm cabin: the hum, a seatbelt ding, the window creaks, the air starts to hiss, then (the loop) the bang at frame one
    hum(B[13], END, -30); M.fx_(S.bell(84, 0.8, dec=0.4), B[13] + 0.3, -29)
    M.fx_(fol('creak'), END - 1.3, -24); rush(END - 0.9, END, -27, 200, 1600, swell=[0.0, 1.0]); M.fx_(S.whoosh(0.6, 300, 2400), END - 0.6, -25)

elif name == 'crush':
    # Trapped under a building (Brooklyn, Nov 11 2026). The ceiling gives: a crack, a deep rumble, bricks and tiles crashing down, the
    # lights buzzing and failing; the pile settling and grit trickling, his strained breath; rescuers pulling bricks off (scrape, clack),
    # flashlights clicking on; outside at night: a drone's whine, a fire truck idling, a siren far off, radio beeps; the warning: a low
    # rising tone, a creak in the beam, a heartbeat; the x-ray: fizzing pops as the specks build up; the beam lifted (a big creak and
    # a rush up the veins); the heart stutters (monitor beeps out of step, then a held tone); the IV drips; the building falls into the
    # pit (rumble, cascading bricks, crashes, dust); the night dig (generators, a siren, shovels); the store hum, then the crack again.
    from studio.sfx import foley as F
    def fol(nm, **kw): return np.asarray(F.Track.make(nm, **kw), float)
    g_ = np.random.default_rng(61)
    END = B[-1] + DUR[-1]
    def rumbl(t0, t1, db=-22, hi=180, swell=None):                  # deep building rumble (no hiss)
        n = int((t1 - t0) * SR); tt = np.arange(n) / SR
        x = S.lp(g_.standard_normal(n), hi) * (0.7 + 0.3 * np.abs(np.sin(2 * np.pi * 2.3 * tt + 3 * np.sin(2 * np.pi * 0.7 * tt))))
        env = np.ones(n) if swell is None else np.interp(tt, np.linspace(0, tt[-1] if n else 1, len(swell)), swell)
        M.fx_(S.norm(S.bp(x, 25, hi)) * env * M.env(n, 0.05, 0.25), t0, db)
    def crack(t, db=-19, pan=0.0):                                   # wood/plaster snapping
        n = int(0.25 * SR); x = S.lp(S.bp(g_.standard_normal(n), 400, 5000) * (g_.random(n) < 0.06), 5000)
        M.fx_(S.norm(np.convolve(x, np.exp(-np.arange(80) / 12.0))[:n]) * np.exp(-np.arange(n) / (0.06 * SR)), t, db, pan); M.fx_(fol('thud'), t, db - 2, pan)
    def brick(t, db=-25, pan=0.0):                                   # a brick landing: a dull knock and grit
        n = int(0.08 * SR); x = S.bp(g_.standard_normal(n), 300, 2200) * np.exp(-np.arange(n) / (0.012 * SR))
        M.fx_(S.norm(x), t, db, pan); M.fx_(S.pop_note(43 + int(g_.integers(0, 6)), 0.07), t, db - 4, pan)
    def bricks(t0, t1, rate, db=-25):
        tt_ = t0
        while tt_ < t1: brick(tt_, db + float(g_.uniform(-3, 2)), float(g_.uniform(-0.8, 0.8))); tt_ += float(g_.exponential(1.0 / rate)) + 0.03
    def grit_(t0, t1, db=-33):                                       # dust and grit trickling
        tt_ = t0
        while tt_ < t1:
            n = int(0.02 * SR); M.fx_(S.norm(S.lp(S.bp(g_.standard_normal(n), 1500, 5000), 5000)) * np.exp(-np.arange(n) / (0.004 * SR)), tt_, db + float(g_.uniform(-4, 2)), float(g_.uniform(-0.6, 0.6)))
            tt_ += float(g_.uniform(0.015, 0.06))
    def buzz(t0, t1, db=-31):                                        # the failing lights (low-passed hum, not a 9 kHz zap)
        n = int((t1 - t0) * SR); tt = np.arange(n) / SR; x = np.sign(np.sin(2 * np.pi * 120 * tt)) * (np.sin(2 * np.pi * 7 * tt) > -0.2)
        M.fx_(S.lp(x, 2500) * M.env(n, 0.02, 0.1), t0, db)
    def breath(t, dur=0.7, db=-30):
        n = int(dur * SR); M.fx_(S.norm(S.bp(g_.standard_normal(n), 400, 1800)) * np.sin(np.pi * np.arange(n) / n) ** 1.6, t, db)
    def beat_(t, db=-25): M.fx_(S.impact(0.2), t, db); M.fx_(S.impact(0.14), t + 0.16, db - 4)
    def siren(t0, t1, db=-34, pan=-0.5):                             # a far NYC siren (wail)
        n = int((t1 - t0) * SR); tt = np.arange(n) / SR; f = 900 + 350 * np.sin(2 * np.pi * 0.35 * tt)
        M.fx_(S.lp(np.sin(2 * np.pi * np.cumsum(f) / SR), 3000) * M.env(n, 0.4, 0.5), t0, db, pan)
    def whine(t0, t1, db=-33):                                       # drone rotors
        n = int((t1 - t0) * SR); tt = np.arange(n) / SR; f = 210 + 8 * np.sin(2 * np.pi * 0.5 * tt)
        x = sum(np.sin(2 * np.pi * np.cumsum(f * k) / SR) / k for k in (1, 2, 3, 5)) + 0.4 * S.norm(S.bp(g_.standard_normal(n), 600, 3000))
        M.fx_(S.lp(x, 4500) * M.env(n, 0.2, 0.3), t0, db, 0.2)
    def idle(t0, t1, db=-31):                                        # a fire truck's diesel idling
        n = int((t1 - t0) * SR); tt = np.arange(n) / SR
        x = S.lp(g_.standard_normal(n), 220) * (0.6 + 0.4 * (np.sin(2 * np.pi * 11 * tt) > 0)) + 0.3 * np.sin(2 * np.pi * 44 * tt)
        M.fx_(S.norm(x) * M.env(n, 0.2, 0.3), t0, db, -0.3)
    def radio(t, db=-30):
        M.fx_(fol('beep', f=1150, dur=0.08), t, db, 0.4); M.fx_(fol('beep', f=1150, dur=0.08), t + 0.13, db - 2, 0.4)
    def scrape(t, db=-26, pan=0.0):                                  # a brick dragged off the pile
        n = int(0.22 * SR); x = S.bp(g_.standard_normal(n), 500, 3500) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 37 * np.arange(n) / SR)))
        M.fx_(S.norm(S.lp(x, 4500)) * np.sin(np.pi * np.arange(n) / n), t, db, pan); brick(t + 0.2, db - 2, pan)
    def fizz(t, db=-31, pan=0.0): M.fx_(S.pop_note(86 + int(g_.integers(0, 8)), 0.05), t, db, pan)
    def mbeep(t, db=-26): M.fx_(fol('beep', f=980, dur=0.09), t, db)
    def drip(t, db=-26): M.fx_(S.pop_note(88, 0.06), t, db); M.fx_(S.pop_note(95, 0.04), t + 0.03, db - 6)
    M.music_drop = 14.0
    M.lufs = -16.0; M.fx_under = 11.0; M.air = 0.0                    # the calmer house mix (owner, Nov 9)
    M.hype_score(bpm=88, key=45, db=-18, anchor=B[1], plan=[
        (0.0, B[1], 'build'), (B[1], B[4], 'full'), (B[4], B[7], 'light'), (B[7], B[9], 'full'), (B[9], B[10], 'light'), (B[10], B[11], 'full'), (B[11], B[12], 'light'), (B[12], END, 'build')])
    # 0 the ceiling comes down: snaps, the rumble, tiles and bricks crashing round him, the lights buzzing out
    crack(0.0, -18); crack(0.55, -21, 0.4); crack(1.2, -20, -0.4); rumbl(0.0, B[1] + 0.6, -19, swell=[0.8, 1.0, 1.0, 0.6])
    bricks(0.15, B[1], 11, -24); buzz(0.0, 1.3, -31); M.fx_(fol('clack', f=300), 0.4, -24, 0.3)
    M.fx_(S.whoosh(0.5, 2400, 300), B[1] - 0.45, -22); M.fx_(S.impact(0.7), B[1] - 0.02, -19)
    # 1 pinned: the pile settles (knocks, grit), the floor above groans, his strained breath
    grit_(B[1], B[2], -32); bricks(B[1] + 0.1, B[1] + 1.2, 6, -27); M.fx_(fol('creak'), B[1] + 0.6, -25, -0.3); breath(B[1] + 1.1, 0.8, -28)
    rumbl(B[1], B[2], -30, 120)
    # 2 the rescuers dig: bricks scraped off and tossed, flashlight clicks, light pouring in (a soft rising air)
    for k in range(7): scrape(B[2] + 0.2 + k * 0.38, -26, float(g_.uniform(-0.6, 0.6)))
    for k in range(3): M.fx_(fol('tick', hi=True), B[2] + 0.5 + 0.45 * k, -27, 0.3)
    M.fx_(S.whoosh(1.6, 300, 2500), B[2] + 0.6, -29); grit_(B[2], B[3], -34)
    # 3 outside at night: the drone whining overhead, a fire truck idling, a siren far off, radio beeps, sniffing-dog pants
    whine(B[3], B[4], -30); idle(B[3], B[4], -31); siren(B[3], B[4] + 0.3, -35); radio(B[3] + 0.5); radio(B[3] + 1.5, -31)
    M.fx_(S.whoosh(0.7, 300, 1600), B[3] + 0.05, -26)
    for k in range(5): n = int(0.09 * SR); M.fx_(S.norm(S.bp(g_.standard_normal(n), 800, 3000)) * np.sin(np.pi * np.arange(n) / n), B[3] + 0.9 + 0.17 * k, -32, -0.4)
    # 4 the warning: a low rising tone, the beam creaks, his heartbeat
    n = int(DUR[4] * SR); tt = np.arange(n) / SR; M.fx_(np.sin(2 * np.pi * np.cumsum(55 + 25 * tt / DUR[4]) / SR) * M.env(n, 0.3, 0.2), B[4], -27)
    M.fx_(fol('creak'), B[4] + 0.3, -24, 0.3); M.fx_(fol('creak'), B[4] + 1.9, -26, -0.2)
    for k in range(int(DUR[4] / 0.75)): beat_(B[4] + 0.2 + k * 0.75, -26)
    grit_(B[4], B[5], -35)
    # 5-6 the x-ray: a slow heavy heartbeat; a fizzing pop for the specks as they build up (faster in 6); the legs throb
    M.fx_(S.whoosh(0.8, 1800, 200), B[5] - 0.1, -24)
    for k in range(int((B[7] - B[5]) / 0.8)): beat_(B[5] + 0.15 + k * 0.8, -27)
    tt_ = B[5] + 0.4
    while tt_ < B[7] - 0.1:
        fizz(tt_, -30, float(g_.uniform(-0.6, 0.6))); tt_ += 0.16 if tt_ < B[6] else 0.07
    rumbl(B[5], B[7], -32, 90)
    M.fx_(S.whoosh(0.7, 200, 1400), B[7] - 0.6, -17); M.fx_(fol('creak'), B[7] - 0.55, -19); rumbl(B[7] - 0.7, B[7] + 0.2, -20, 160)          # no gap before the lift
    # 7 the weight comes off: a big wood creak and scrape, a rush up the veins (rising whoosh), the heartbeat jumps
    M.fx_(fol('creak'), B[7] + 0.02, -21); scrape(B[7] + 0.15, -22); M.fx_(S.impact(0.6), B[7] + 0.05, -22)
    M.fx_(S.whoosh(1.6, 150, 3200), B[7] + 0.35, -21)
    for k in range(6): beat_(B[7] + 0.4 + k * 0.32, -25)
    # 8 the heart stutters: monitor beeps out of step with it, then a held flat tone that fades
    for s_ in [0.0, 0.18, 0.31, 0.62, 0.7, 0.78, 1.05, 1.5, 1.58, 2.2, 2.32, 2.4]:
        beat_(B[8] + s_, -24); mbeep(B[8] + s_ + 0.02, -27)
    n = int(0.9 * SR); M.fx_(np.sin(2 * np.pi * 980 * np.arange(n) / SR) * M.env(n, 0.01, 0.4) * 0.5, B[8] + 2.65, -30)
    # 9 the IV: drips in the chamber, a soft hiss in the line, a calmer beat
    for k in range(int(DUR[9] * 2.2)): drip(B[9] + 0.1 + k / 2.2, -27)
    n = int(DUR[9] * SR); M.fx_(S.norm(S.lp(S.bp(g_.standard_normal(n), 900, 3000), 4000)) * M.env(n, 0.3, 0.3), B[9], -36)
    for k in range(3): beat_(B[9] + 0.3 + k * 0.85, -28)
    M.fx_(fol('creak'), B[9] + DUR[9] - 0.5, -26)
    # 10 the building falls into the pit: street sounds, the deep groan, then crumbling bricks, crashes, the dust rolling out
    n = int(DUR[10] * SR); M.fx_(S.norm(S.lp(g_.standard_normal(n), 900)) * 0.4 * M.env(n, 0.2, 0.2), B[10], -33)
    M.fx_(fol('creak'), B[10] + 0.2, -22); rumbl(B[10] + 0.4, B[11] + 0.4, -18, swell=[0.4, 1.0, 1.0, 0.7])
    crack(B[10] + 0.7, -19, 0.2); crack(B[10] + 1.1, -20, 0.5)
    for k in range(5): M.fx_(S.impact(0.8), B[10] + 1.3 + k * 0.42, -21, float(g_.uniform(-0.3, 0.6)))
    bricks(B[10] + 1.1, B[11], 16, -24); M.fx_(S.whoosh(1.8, 200, 1500), B[10] + 2.0, -24)
    # 11 the night dig: light-tower generators, a siren passing, radio, shovels and bricks being moved
    idle(B[11], B[12], -32); siren(B[11] + 0.2, B[12], -33, 0.5); radio(B[11] + 0.9, -31)
    for k in range(6): scrape(B[11] + 0.3 + k * 0.42, -29, float(g_.uniform(-0.7, 0.7)))
    whine(B[11], B[12], -34)
    # 12 back in the store before: the cooler hum, a door chime, then the ceiling creaks, grit falls, a rumble swells into frame one
    n = int(DUR[12] * SR); tt = np.arange(n) / SR; M.fx_((0.5 * np.sin(2 * np.pi * 60 * tt) + 0.3 * S.norm(S.lp(g_.standard_normal(n), 300))) * M.env(n, 0.2, 0.1), B[12], -32)
    M.fx_(S.bell(84, 0.6, dec=0.3), B[12] + 0.15, -30); M.fx_(S.bell(80, 0.6, dec=0.3), B[12] + 0.3, -31)
    M.fx_(fol('creak'), B[12] + 0.9, -24); crack(B[12] + 1.6, -24, 0.3); grit_(B[12] + 1.4, END, -32)
    rumbl(B[12] + 1.2, END, -22, swell=[0.0, 0.5, 1.0]); bricks(END - 0.8, END, 6, -27)

elif name == 'penny':
    # A penny off the Empire State Building, then a bowling ball. High wind at the roof; the penny scrapes and tips off; city noise far
    # below; the no-air drop: a rising whistle; slow motion: a soft wub-wub flutter; the updraft: a big gust; the landing: a ting, two
    # tinks, the spinning-coin rattle that speeds up; the ball: a rolling rumble, a deep falling roar, the bomb whistle, a boom, a crack,
    # chunks clattering; the camera flies back up the tower; the scrape again at the end (the loop).
    from studio.sfx import foley as F
    def fol(nm, **kw): return np.asarray(F.Track.make(nm, **kw), float)
    g_ = np.random.default_rng(77)
    END = B[-1] + DUR[-1]; T_LAND = B[6] + 1.55; T_HIT = B[11] + 0.12
    def noise(t0, t1, lo, hi, db, swell=None, pan=0.0, wob=0.0):
        n = int((t1 - t0) * SR); tt = np.arange(n) / SR; x = S.norm(S.bp(g_.standard_normal(n), lo, hi))
        if wob: x = x * (0.7 + 0.3 * np.sin(2 * np.pi * wob * tt))
        env = np.ones(n) if swell is None else np.interp(tt, np.linspace(0, tt[-1] if n else 1, len(swell)), swell)
        M.fx_(x * env * M.env(n, 0.04, 0.12), t0, db, pan)
    def wind(t0, t1, db=-26, swell=None): noise(t0, t1, 80, 900, db, swell, 0.0, 0.7); noise(t0, t1, 600, 2600, db - 8, swell, 0.3, 1.3)
    def scrape(t, dur=0.28, db=-25):
        n = int(dur * SR); x = S.bp(g_.standard_normal(n), 2500, 7000) * (0.6 + 0.4 * (g_.random(n) < 0.08)); M.fx_(S.norm(x) * M.env(n, 0.01, 0.06), t, db)
    def ting(t, db=-20, note=96): M.fx_(S.bell(note, 0.9, dec=0.35), t, db); M.fx_(S.bell(note + 7, 0.6, dec=0.25), t + 0.003, db - 6)
    def city(t0, t1, db=-31):
        noise(t0, t1, 60, 500, db, None, 0.0, 0.2)
        for k in range(int((t1 - t0) / 0.9)):
            n = int(0.35 * SR); f = float(g_.choice([392, 440, 466])); x = np.sign(np.sin(2 * np.pi * f * np.arange(n) / SR)) * 0.3
            M.fx_(S.lp(x, 2000) * M.env(n, 0.02, 0.1), t0 + 0.2 + k * 0.9 + float(g_.uniform(0, 0.3)), db - 2, float(g_.uniform(-0.7, 0.7)))
    def whistle(t0, t1, f0, f1, db):
        n = int((t1 - t0) * SR); tt = np.arange(n) / SR; f = f0 * (f1 / f0) ** (tt / tt[-1]); ph = 2 * np.pi * np.cumsum(f) / SR
        x = np.sin(ph) + 0.25 * S.norm(S.bp(g_.standard_normal(n), 800, 3000)); M.fx_(x * np.linspace(0.3, 1.0, n) * M.env(n, 0.05, 0.02), t0, db)
    M.music_drop = 14.0
    M.lufs = -16.0; M.fx_under = 11.0; M.air = 0.0
    M.hype_score(bpm=104, key=55, db=-18, anchor=B[1], plan=[
        (0.0, B[1], 'build'), (B[1], B[3], 'full'), (B[3], B[4], 'light'), (B[4], B[6], 'full'), (B[6], B[8], 'light'), (B[8], B[11], 'full'), (B[11], B[12], 'light'), (B[12], END, 'build')])
    # 0 the roof: high wind, the scrape and tip, a whoosh as the camera follows it over
    wind(0.0, B[2], -25, [0.8, 1.0, 0.9]); scrape(0.0); M.fx_(fol('tick', hi=True), 0.24, -27); M.fx_(S.whoosh(0.7, 2400, 300), 0.35, -23, 0.4)
    for k in range(5): M.fx_(S.whoosh(0.22, 1800, 900), 0.9 + 0.33 * k, -30, 0.3 * ((k % 3) - 1))
    # 1 the wide shot: the city far below (traffic, horns), a gust
    city(B[1], B[2], -30); M.fx_(S.whoosh(1.2, 300, 1200), B[1] + 0.2, -27)
    # 2 no air: a whistle rising with the speed, the facade roaring past
    whistle(B[2] + 0.05, B[3] - 0.05, 400, 2400, -27); noise(B[2], B[3], 100, 1800, -24, [0.2, 1.0])
    # 3 slow motion: the flips as a slow wub-wub, the air low and soft
    for k in range(int(DUR[3] / 0.36)): M.fx_(S.whoosh(0.3, 260, 140), B[3] + 0.1 + k * 0.36, -24, 0.3 * (-1) ** k)
    noise(B[3], B[4], 50, 400, -27, None, 0.0, 0.5)
    # 4 riding down: the air rising, then steady at the top speed (a ding when it stops speeding up), fast flips
    wind(B[4], B[5], -23, [0.3, 1.0, 1.0]); M.fx_(S.bell(88, 0.8, dec=0.4), B[4] + 2.6, -25)
    for k in range(int(DUR[4] / 0.13)): M.fx_(S.whoosh(0.1, 1600, 900), B[4] + 0.05 + k * 0.13, -32, 0.4 * (-1) ** k)
    # 5 the updraft: a big gust rising
    M.fx_(S.whoosh(1.8, 150, 1600), B[5], -21); wind(B[5], B[6], -24, [0.4, 1.0, 0.6])
    # 6-7 the landing: air, a ting, two tinks, the spinning rattle speeding up
    wind(B[6], T_LAND, -27, [1.0, 0.5]); city(B[6], B[8], -32)
    ting(T_LAND, -18); ting(T_LAND + 0.13, -24, 98); ting(T_LAND + 0.2, -28, 99)
    tw = T_LAND + 0.2; tau = 0.0; ph = 0.0
    while tw + tau < B[8] - 0.05:
        tilt = 0.42 * np.exp(-tau / 0.85)
        if tilt <= 0.006: break
        rate = 2.0 / np.sqrt(tilt) / (2 * np.pi) * 2.0; M.fx_(fol('tick', hi=True), tw + tau, -29 + 6 * (1 - tilt / 0.42), 0.0); tau += 1.0 / rate
    # 8 the ball rolls on the roof (a low rumble), the wind
    noise(B[8], B[9], 40, 220, -22, [0.6, 1.0, 0.2], 0.0, 9.0); wind(B[8], B[9], -27)
    # 9 the ball falling: a deep roar rising
    noise(B[9], B[10], 40, 900, -21, [0.4, 1.0]); M.fx_(S.whoosh(1.5, 120, 900), B[9], -23)
    # 10 the bomb whistle, falling in pitch, getting louder
    whistle(B[10], B[11], 1900, 500, -23); noise(B[10], B[11], 60, 1200, -25, [0.2, 1.0])
    # 11 the hit: a boom, a crack, chunks clattering, dust hiss (slow motion: everything pitched down and long)
    M.fx_(S.impact(1.4), T_HIT, -13); M.fx_(fol('thud'), T_HIT, -16); M.fx_(S.impact(0.6), T_HIT + 0.04, -18)
    for k in range(14): M.fx_(fol('clink', m=60 + int(g_.integers(0, 14))), T_HIT + 0.15 + 0.06 * k + float(g_.uniform(0, 0.04)), -24 - k * 0.4, float(g_.uniform(-0.8, 0.8)))
    noise(T_HIT, B[12] + 1.0, 400, 3000, -28, [1.0, 0.3])
    # 12 back up the tower: a long rising whoosh, the wind at the top, the scrape again (the loop)
    M.fx_(S.whoosh(2.4, 200, 3000), B[12] + 0.3, -21); wind(B[12] + 1.4, END, -26, [0.3, 1.0]); scrape(END - 0.3, 0.3, -26)

elif name == 'hole':
    # A ball down a hole through the Earth. Day field: wind, birds, the ball's whoosh into the shaft, the lamp rings ticking past;
    # the cutaway: a deep space hum and a sweep; the tunnel: a roar that climbs with the speed, a whistle, rings flicking past, then
    # crackling heat and a low rumble in the mantle and core; the center: a big swell and a ding; the night side: crickets, the ball
    # whooshing up out of the hole, a soft chime at the top (slow motion), the drop back in; the melt: sizzle and lava bubbles;
    # home again: the whoosh up out of the first hole and the day field (the loop).
    from studio.sfx import foley as F
    def fol(nm, **kw): return np.asarray(F.Track.make(nm, **kw), float)
    g_ = np.random.default_rng(91)
    END = B[-1] + DUR[-1]
    def noise(t0, t1, lo, hi, db, swell=None, pan=0.0, wob=0.0):
        n = int((t1 - t0) * SR); tt = np.arange(n) / SR; x = S.norm(S.bp(g_.standard_normal(n), lo, hi))
        if wob: x = x * (0.7 + 0.3 * np.sin(2 * np.pi * wob * tt))
        env = np.ones(n) if swell is None else np.interp(tt, np.linspace(0, tt[-1] if n else 1, len(swell)), swell)
        M.fx_(x * env * M.env(n, 0.04, 0.12), t0, db, pan)
    def wind(t0, t1, db=-28, swell=None): noise(t0, t1, 80, 900, db, swell, 0.0, 0.5); noise(t0, t1, 700, 2600, db - 9, swell, 0.3, 1.1)
    def bird(t, db=-30, pan=0.0):
        n = int(0.16 * SR); tt = np.arange(n) / SR; f = 3200 + 1400 * np.sin(2 * np.pi * 9 * tt) + 900 * tt / tt[-1]
        M.fx_(np.sin(2 * np.pi * np.cumsum(f) / SR) * M.env(n, 0.01, 0.05), t, db, pan)
    def cricket(t0, t1, db=-30, pan=0.0, f=4300):
        k = 0
        while t0 + k * 0.33 < t1:
            for j in range(3):
                n = int(0.03 * SR); tt = np.arange(n) / SR; M.fx_(np.sin(2 * np.pi * f * tt) * np.sin(np.pi * tt / tt[-1]), t0 + k * 0.33 + j * 0.045, db, pan)
            k += 1
    def whistle(t0, t1, f0, f1, db):
        n = int((t1 - t0) * SR); tt = np.arange(n) / SR; f = f0 * (f1 / f0) ** (tt / tt[-1]); ph = 2 * np.pi * np.cumsum(f) / SR
        x = np.sin(ph) + 0.25 * S.norm(S.bp(g_.standard_normal(n), 800, 3000)); M.fx_(x * M.env(n, 0.08, 0.05), t0, db)
    def crackle(t0, t1, db=-27, rate=14):
        for k in range(int((t1 - t0) * rate)): M.fx_(fol('tick', hi=bool(k % 2)), t0 + k / rate + float(g_.uniform(0, 0.5 / rate)), db - float(g_.uniform(0, 6)), float(g_.uniform(-0.8, 0.8)))
    def bubble(t, db=-24):
        n = int(0.22 * SR); tt = np.arange(n) / SR; f = 90 + 260 * tt / tt[-1]; M.fx_(np.sin(2 * np.pi * np.cumsum(f) / SR) * M.env(n, 0.005, 0.12), t, db)
    M.music_drop = 14.0
    M.lufs = -16.0; M.fx_under = 11.0; M.air = 0.0
    M.hype_score(bpm=100, key=50, db=-18, anchor=B[1], plan=[
        (0.0, B[1], 'build'), (B[1], B[2], 'light'), (B[2], B[5], 'full'), (B[5], B[6], 'light'), (B[6], B[7], 'full'), (B[7], B[8], 'light'),
        (B[8], B[9], 'full'), (B[9], B[10], 'light'), (B[10], END, 'build')])
    # 0 the field: wind, birds; the ball drops in with a whoosh, a clang off the steel lip, the rings ticking past
    wind(0.0, B[1], -27); [bird(0.15 + 0.7 * k, -31, 0.6 * (-1) ** k) for k in range(4)]
    M.fx_(S.whoosh(0.9, 2200, 250), 0.05, -21); M.fx_(fol('clink', m=70), 0.3, -27)
    for k in range(9): M.fx_(S.whoosh(0.12, 2600, 1200), 0.9 + 0.26 * k * (1 - 0.04 * k), -29 - k * 0.2, 0.5 * (-1) ** k)
    noise(0.7, B[1], 60, 700, -24, [0.2, 1.0])
    # 1 the cutaway: deep hum, a sweep down the tunnel line
    noise(B[1], B[2], 30, 160, -24, [0.6, 1.0, 0.8], 0.0, 0.25); M.fx_(S.whoosh(1.8, 400, 120), B[1] + 0.3, -24)
    # 2-4 the tunnel: the roar and a whistle climbing with the speed, ring flicks while the rings last, then heat crackle and rumble
    noise(B[2], B[5], 40, 1400, -21, [0.2, 0.6, 0.9, 1.0, 1.0]); whistle(B[2] + 0.1, B[4], 300, 2600, -28)
    for k in range(int(DUR[2] / 0.18)): M.fx_(S.whoosh(0.1, 2400, 1400), B[2] + 0.1 + k * 0.18, -30, 0.6 * (-1) ** k)
    noise(B[3] + DUR[3] * 0.3, B[5], 25, 120, -20, [0.3, 1.0], 0.0, 3.0); crackle(B[3] + DUR[3] * 0.3, B[5], -28)
    M.fx_(S.impact(0.9), B[3] + DUR[3] * 0.33, -21); M.fx_(S.impact(1.1), B[3] + DUR[3] * 0.62, -19)
    M.fx_(S.whoosh(1.6, 150, 2400), B[4] - 0.6, -20); M.fx_(S.bell(86, 1.2, dec=0.5), B[4] + 0.05, -22)
    # 5 the cutaway: falling sweep, hum
    noise(B[5], B[6], 30, 160, -25, [1.0, 0.7], 0.0, 0.25); M.fx_(S.whoosh(2.0, 900, 200), B[5] + 0.2, -24); whistle(B[5] + 0.3, B[6] - 0.1, 2200, 400, -30)
    # 6-8 the night: crickets; the whoosh up and out, a chime at the top, the drop back in
    cricket(B[6], B[9], -31, -0.4); cricket(B[6] + 0.11, B[9], -33, 0.5, 3900); noise(B[6], B[9], 80, 600, -32)
    noise(B[6], B[7], 60, 900, -23, [0.4, 1.0, 0.3]); M.fx_(S.whoosh(1.0, 300, 2600), B[7] - 1.0, -20)
    M.fx_(S.bell(91, 1.6, dec=0.8), B[7] + 0.45, -22); M.fx_(S.bell(98, 1.4, dec=0.7), B[7] + 0.5, -27)
    M.fx_(S.whoosh(1.0, 2600, 250), B[8] + 0.05, -21); noise(B[8] + 0.2, B[9], 60, 700, -25, [0.3, 1.0])
    # 9 the melt: sizzle, lava bubbles, a deep groan
    noise(B[9], B[10], 2500, 9000, -29, [0.2, 1.0, 0.8]); noise(B[9], B[10], 25, 100, -21, [0.4, 1.0], 0.0, 1.5)
    for k in range(int(DUR[9] / 0.3)): bubble(B[9] + 0.15 + k * 0.3 + float(g_.uniform(0, 0.12)), -26)
    crackle(B[9] + 0.5, B[10], -29, 10)
    # 10 home: the roar rising up the shaft, the whoosh out, wind and birds (into frame one)
    noise(B[10], END - 0.9, 60, 1200, -22, [0.5, 1.0, 0.3]); for_ = [M.fx_(S.whoosh(0.12, 1200, 2600), B[10] + 0.2 + 0.24 * k, -30, 0.5 * (-1) ** k) for k in range(int((DUR[10] - 1.2) / 0.24))]
    M.fx_(S.whoosh(1.0, 300, 2400), END - 1.35, -21); wind(END - 1.2, END, -27, [0.3, 1.0]); bird(END - 0.6, -31, 0.5)
    # gaps between lines (the punchier script leaves air): a hit and a swell in every gap over 0.3 s so nothing goes quiet
    V_ = M.TM['voice']
    for (a_, b_), (c_, d_) in zip(V_[:-1], V_[1:]):
        if c_ - b_ > 0.12:
            M.fx_(S.impact(1.0), b_ + 0.03, -20); M.fx_(S.whoosh(c_ - b_ + 0.2, 300, 2000), b_, -21)
            noise(b_, c_ + 0.1, 60, 1500, -18, [0.8, 1.0, 1.0, 0.7])
            if c_ - b_ > 0.7: M.fx_(S.impact(0.8), (b_ + c_) / 2, -19); M.fx_(S.whoosh(0.5, 2400, 400), (b_ + c_) / 2 - 0.1, -20)
elif name == 'glass':
    # The glass floor cracks (Skydeck Chicago's Ledge). REAL recordings from the Sonniss library (studio/senses/sfxlib.py), each
    # on the moment it happens on screen: wind and the city far below under everything, ice/glass cracking as the coating
    # webs (frame one, the hit, the 2019 splinter), glass layers sliding and pressing, the furnace and the cold-air blast, a
    # time-lapse crowd's footsteps, the ball's drop and thud, gasps, footsteps walking off, the cars landing on the shelf, a
    # whoosh on every camera move, a soft bed under the voice.
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'senses'))
    from sfxlib import Lib as _Lib
    from scipy.signal import resample_poly as _rs
    LB = _Lib(); g_ = np.random.default_rng(61); END = B[-1] + DUR[-1]
    def rec(words, seed=0, dur=None, **kw):
        e = LB.pick(words, seed=seed, **kw); x = LB.load(e, dur=dur)
        return _rs(x, 147, 160, axis=0).T                                # (2, n) at 44.1 kHz
    def put(words, t, db, seed=0, dur=None, pan=0.0, **kw):
        try: M.fx_(rec(words, seed, dur, **kw), t, db, pan)
        except LookupError as e_: print('no sound:', e_)
    def wt(i, k):
        w = json.load(open(os.path.join(os.path.dirname(sys.argv[2]), 'lines.json')))[i].split(); ww = [len(x.strip('.,?!')) + 2.0 for x in w]
        a_, b_ = json.load(open(sys.argv[2]))['voice'][i]; return a_ + (b_ - a_) * sum(ww[:k]) / sum(ww)
    T_LAYERS = wt(2, 4); T_HEAT = wt(3, 1); T_BLAST = wt(3, 4); T_COAT = wt(4, 5); T_SHOES = wt(4, 9); T_HIT = wt(5, 4) + 0.05
    T_SPLINTER = wt(6, 5); T_NEVER = wt(7, 11); T_CARS = wt(9, 3); T_AIR = wt(9, 13)
    M.music_drop = 13.0; M.lufs = -14.0; M.fx_under = 11.0; M.air = 0.0
    M.hype_score(bpm=92, key=52, db=-20, anchor=T_HIT, plan=[(0.0, T_HIT - 2.0, 'light'), (T_HIT - 2.0, T_HIT, 'build'), (T_HIT, T_SPLINTER - 1.5, 'light'),
                                                         (T_SPLINTER - 1.5, T_SPLINTER, 'build'), (T_SPLINTER, T_CARS - 1.0, 'light'), (T_CARS - 1.0, T_CARS + 0.3, 'build'), (T_CARS + 0.3, END, 'full')])
    # beds: high-altitude wind and the city a quarter mile down (the same at both ends for the loop)
    for k_ in range(int(END // 7.5) + 1):
        put('distant city traffic', 7.5 * k_, -31, seed=k_ % 2, dur=8.0)
        put('wind gust airy', 7.5 * k_ + 2.0, -30, seed=k_, dur=4.0)
    # frame one: the coating cracking under his feet (already going), and again as it spreads while he looks down
    put('ice crack break', 0.0, -12, seed=1, dur=3.0); put('ice surface cracking fissure', 0.25, -16, dur=2.2, pan=0.2)
    put('glass impact break small', 0.05, -18, pan=-0.2)
    put('ice crack break', 6.6, -15, seed=3, dur=2.5); put('ice surface cracking fissure', 7.2, -18, dur=1.6, pan=-0.3)
    # every camera move gets a whoosh (soft for the slow ones)
    for t0, t1 in ((1.9, 3.7), (5.7, 6.7), (8.8, 9.9), (18.4, 19.7), (23.3, 24.3), (26.3, 27.4), (28.9, 30.4), (34.4, 35.6), (38.4, 39.4), (41.8, 43.2), (44.9, 46.6), (47.6, END - 0.3)):
        d = t1 - t0; put('whoosh airy', t0 + 0.05, -17 if d < 1.6 else -20, seed=int(t0), maxlen=max(0.6, d + 0.3), minlen=min(0.4, d * 0.5), pan=float(g_.uniform(-0.4, 0.4)))
    # the layers part (glass sliding), press back together (a solid clunk)
    put('glass slide', T_LAYERS - 0.5, -18); put('glass clink', T_LAYERS - 0.2, -20, seed=2); put('glass clink', T_LAYERS + 0.15, -21, seed=4, pan=0.3)
    put('heavy impact', 12.55, -18, seed=1); put('glass impact break small', 12.6, -28)
    # tempering: the furnace roar, then the cold-air blast and a hiss of steam as it cools
    put('designed fire', T_HEAT - 0.2, -17, dur=T_BLAST - T_HEAT + 0.6); put('torch whoosh', T_HEAT - 0.3, -18)
    put('steam blast', T_BLAST - 0.05, -13, dur=2.6); put('air blast whoosh', T_BLAST - 0.1, -15, seed=1)
    # the coating slides on; the crowd hurries over it (footsteps on a hard floor, a little walla)
    put('whoosh organic fabric', T_COAT - 0.45, -18)
    for k_ in range(int((23.6 - T_COAT - 0.3) * 7)):
        put('footsteps concrete', T_COAT + 0.35 + k_ / 7 + float(g_.uniform(0, 0.05)), -22 - float(g_.uniform(0, 4)), seed=k_ % 3, pan=float(g_.uniform(-0.5, 0.5)))
    put('crowd walla', T_COAT + 0.3, -30, dur=23.6 - T_COAT - 0.3)
    # the ball: a whistle of air, the hit (thud + glass + ice crack), a small hop, the roll
    put('whoosh airy', T_HIT - 0.5, -19, seed=7, maxlen=0.7); put('bowling strike', T_HIT, -16, dur=0.5)
    put('heavy impact', T_HIT, -12, seed=2); put('glass impact break', T_HIT + 0.01, -14); put('ice crack break', T_HIT + 0.02, -13, seed=5, dur=2.0)
    put('heavy impact', T_HIT + 0.2, -24, seed=3); put('bowling roll', T_HIT + 0.35, -24, dur=1.6)
    # 2019: the whole coating splinters under the group: a long crackle, gasps, a kid, then their footsteps backing off
    put('riser', T_SPLINTER - 1.6, -24, dur=1.6); put('ice crack break', T_SPLINTER, -11, seed=7, dur=3.5)
    put('ice surface cracking fissure', T_SPLINTER + 0.15, -14, dur=2.3, pan=0.3); put('ice cracking', T_SPLINTER + 0.6, -16, seed=2, dur=2.5, pan=-0.3)
    put('gasp surprise', T_SPLINTER + 0.25, -15, pan=-0.2); put('gasp shocked', T_SPLINTER + 0.4, -17, pan=0.3)
    for k_ in range(int(4.2 * 4)): put('footsteps concrete', T_NEVER - 1.8 + k_ / 4 + float(g_.uniform(0, 0.05)), -20, seed=k_ % 3, pan=float(g_.uniform(-0.3, 0.3)))
    # the payoff: the floor stretches (a glass creak), the cars land one, two, and a half (heavy thuds, suspension, a deep boom)
    put('creak', T_CARS - 0.9, -22, seed=2, dur=1.2)
    for k_ in range(3):
        tl = T_CARS + 0.35 * k_
        put('heavy impact', tl, -13 + k_, seed=10 + k_); put('car door', tl + 0.03, -20, dur=0.6); put('suspension', tl + 0.05, -24, dur=0.7)
    M.fx_(S.impact(1.1), T_CARS, -16)
    put('wind gust airy', T_AIR - 1.2, -18, seed=9, dur=3.5)
    # fill the long holds (the checker wants something new every 1.5 s): the box creaking in the wind outside, cooling glass ticking
    put('wind gust airy', 3.0, -19, seed=4, dur=3.0); put('creak', 3.9, -24, seed=1, dur=1.0); put('glass clink', 4.8, -25, seed=6, pan=0.4)
    for k_, tt in enumerate((17.1, 17.7, 18.25)): put('glass clink', tt, -22 - 2 * k_, seed=8 + k_, pan=float(g_.uniform(-0.5, 0.5)))
elif name == 'fork':
    # A fork in the microwave (one continuous shot). REAL recordings (studio/senses/sfxlib.py) on what happens on screen: the
    # microwave's power drone under every inside shot (a kitchen room tone outside), keypad beeps on "pressing start", a crackling
    # zap on every spark the picture draws (sliced from real high-voltage arc recordings), a buzz that swells as the charges pile
    # into the tips, a small thunder crack on "lightning", the paper catching (fire whoosh, crackle), a whoosh on every camera
    # move, and the done-beeps as we pull out to the kitchen. The upbeat bed underneath.
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'senses'))
    from sfxlib import Lib as _Lib
    from scipy.signal import resample_poly as _rs
    LB = _Lib(); g_ = np.random.default_rng(67); END = B[-1] + DUR[-1]
    def rec(words, seed=0, dur=None, off=0.0, **kw):
        c = LB.find(words, **kw)
        if not c: raise LookupError(words)
        e = c[seed % min(len(c), 3)] if words != 'whoosh airy' else LB.pick(words, seed=seed, **kw); x = LB.load(e)   # the best match (whooshes vary)
        a0 = int(off * 48000); x = x[a0:] if a0 < len(x) - 4800 else x
        if dur: n = min(len(x), int(dur * 48000)); x = x[:n] * np.r_[np.ones(max(0, n - 1440)), np.linspace(1, 0, min(n, 1440))][:, None]
        return _rs(x, 147, 160, axis=0).T                                # (2, n) at 44.1 kHz
    def put(words, t, db, seed=0, dur=None, pan=0.0, off=0.0, **kw):
        try: M.fx_(rec(words, seed, dur, off, **kw), t, db, pan)
        except LookupError as e_: print('no sound:', e_)
    def wt(i, k):
        w = json.load(open(os.path.join(os.path.dirname(sys.argv[2]), 'lines.json')))[i].split(); ww = [len(x.strip('.,?!')) + 2.0 for x in w]
        a_, b_ = json.load(open(sys.argv[2]))['voice'][i]; return a_ + (b_ - a_) * sum(ww[:k]) / sum(ww)
    T_START = wt(0, 9); T_EXPLODE = wt(1, 7); T_METAL = wt(2, 10); T_BOUNCE = wt(3, 2); T_FOOD = wt(3, 15); T_SHAPE = wt(4, 7)
    T_SHOVE = wt(5, 2); T_PILE = wt(5, 13); T_AIR = wt(6, 6); T_SPARK = wt(6, 19); T_BOLT = wt(7, 3); T_PAPER = wt(8, 4); T_FIRE = wt(8, 14)
    T_SPOON = wt(9, 3); T_POINTS = wt(10, 9)
    # the spark schedule, the same as the picture's (fork/parts/80_frame.py SPARKS)
    SP = [(0.05, 'tt'), (0.80, 'tt'), (1.62, 'tt'), (2.40, 'tt'), (T_EXPLODE - 0.15, 'tt'), (T_EXPLODE, 'big'), (T_EXPLODE + 0.2, 'tt'),
          (T_SPARK, 'big'), (T_SPARK + 0.32, 'tt'), (T_BOLT - 0.1, 'tt'), (T_BOLT + 0.35, 'tt'), (T_BOLT + 0.8, 'tt'), (T_BOLT + 1.25, 'tt'), (T_BOLT + 1.7, 'tt')]
    SP += [(T_PAPER + 0.45 + 0.33 * i_, 'wire') for i_ in range(int((T_FIRE - T_PAPER) / 0.33))]
    SP += [(31.6, 'far'), (32.9, 'far'), (T_POINTS - 0.1, 'tt'), (T_POINTS + 0.1, 'tt'), (T_POINTS + 0.35, 'tt'), (38.1, 'far'), (39.3, 'far'), (40.25, 'tt')]
    IN = [(0.0, 3.3), (T_METAL - 1.8, 12.9), (13.4, 38.3), (39.9, END)]          # stretches where the camera is inside the oven (or looking in close)
    M.music_drop = 13.0; M.lufs = -14.0; M.fx_under = 11.0; M.air = 0.0
    M.hype_score(bpm=100, key=54, db=-20, anchor=T_SPARK, plan=[(0.0, T_SHOVE, 'light'), (T_SHOVE, T_SPARK, 'build'), (T_SPARK, T_PAPER, 'full'),
                                                          (T_PAPER, T_FIRE, 'build'), (T_FIRE, T_SPOON, 'full'), (T_SPOON, T_POINTS - 0.6, 'light'), (T_POINTS - 0.6, END, 'full')])
    # beds: the magnetron drone inside (louder in close), a quiet kitchen outside; both run under everything so there is no dead air
    for k_ in range(int(END // 7.5) + 1):
        put('priezor microwave', 7.5 * k_, -27, seed=0, dur=8.0, off=(k_ % 2) * 4.0)
        put('quiet room kitchen', 7.5 * k_, -33, seed=0, dur=8.0)
    for a_, b_ in IN: put('priezor microwave', a_, -31, dur=b_ - a_ if b_ - a_ < 8 else 8.0, off=2.0)
    # frame one is mid-run: keypad beeps on "pressing start", then the turntable hum kicks in
    put('panasonic microwave', T_START - 0.35, -20, dur=0.9, off=1.0)
    # every spark: a short slice of a real arc recording (bigger ones longer and louder, the far ones quiet)
    for j, (ts, kind) in enumerate(SP):
        d, db = {'tt': (0.22, -15), 'big': (0.6, -10), 'wire': (0.18, -17), 'far': (0.18, -24)}[kind]
        put('high voltage electric arcs', ts, db - float(g_.uniform(0, 2)), dur=d, off=float(g_.uniform(0.2, 6.5)), pan=float(g_.uniform(-0.3, 0.3)))
        if kind == 'big': put('arcdesign', ts, -14, dur=1.0); M.fx_(S.impact(0.6), ts, -20)
    # the waves bouncing: a soft electromagnetic pulse on each wall hit; the food warming: a little sizzle
    for k_ in range(6): put('electric-magnetic accent', T_BOUNCE - 0.2 + 0.55 * k_, -25 - (k_ % 2) * 2, seed=k_, maxlen=1.6, pan=0.5 * (-1) ** k_)
    put('sizzle water sorcery', T_FOOD - 0.3, -24, dur=2.2)
    # "the walls are metal": a knuckle tap on the steel; the shape: a clink of the fork on the plate
    put('metal tap tire iron', T_METAL - 0.1, -21); put('metal tap tire iron', T_METAL + 0.25, -24)
    put('kitchen cutlery fumble light', T_SHAPE - 0.15, -21)
    # the charges sloshing then crowding the tips: a fizzing buzz that swells into the spark
    put('electricity texture sizzling crackling', T_SHOVE - 0.2, -24, dur=2.6); put('arc power up', T_PILE - 1.0, -22, dur=T_SPARK - T_PILE + 1.0)
    put('electric arc buzz resonant fizzle', T_AIR - 0.4, -21, dur=T_SPARK - T_AIR + 0.3)
    # "lightning": a sharp thunder crack, tiny and far
    put('thunder mountainous big crack', T_BOLT - 0.05, -19, dur=2.2)
    # the paper: a fire whoosh as it catches, then crackle that dies down with the flame
    put('fire whoosh deep growl', T_FIRE - 0.35, -17, dur=1.6); put('witch cauldron fire crackling', T_FIRE - 0.1, -19, dur=3.2)
    put('campfire crackling sizzling', T_FIRE + 1.2, -24, dur=3.0); put('paper tear', T_PAPER + 0.4, -23)
    # the spoon: a gentle ceramic clink as we land on it
    put('ceramic glazed cookiejar', T_SPOON - 0.3, -24, dur=0.8)
    # a whoosh on every camera move (soft on the slow ones)
    for t0, t1 in ((2.55, 4.05), (5.45, 6.45), (8.2, 9.2), (12.45, 13.75), (14.75, 17.3), (24.35, 25.55), (26.65, 27.85), (31.0, 32.0), (34.05, 35.25), (36.9, 38.6), (39.6, END - 0.1)):
        dd = t1 - t0; put('whoosh airy', t0 + 0.05, -17 if dd < 1.6 else -21, seed=int(t0 * 10), maxlen=max(0.6, dd + 0.3), minlen=min(0.4, dd * 0.5), pan=float(g_.uniform(-0.4, 0.4)))
    put('electric arc buzz resonant fizzle', 36.35, -23, dur=1.0)     # the tips still humming as we hold on fork and spoon
    # the door: a click as we fly out through it; the done-beeps as we sit back in the kitchen
    put('microwave door open', 3.15, -24); put('microwave beeps uberduo', 38.8, -22, dur=1.6, off=0.3)
elif name == 'egg':
    # A reheated hard boiled egg (one continuous shot). REAL recordings (studio/senses/sfxlib.py) on what happens on screen: the
    # microwave drone while it runs, the done-beeps and the door, the fork's clink and touch, a hiss that builds, then the egg's bang
    # (small explosion + a low boom + a wet squish) with bits pattering; a gasp for the man; down on the floor the thermometer's stab,
    # a clock ticking until the loudest bang and a jet going over; bubbling and hissing in the x-ray yolk, a chain of pops, the boil-
    # apart bang; a pop for every egg that goes off in egg roulette over popcorn; whooshes on camera moves. The upbeat bed underneath.
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'senses'))
    from sfxlib import Lib as _Lib
    from scipy.signal import resample_poly as _rs
    import random as _random
    LB = _Lib(); g_ = np.random.default_rng(71); END = B[-1] + DUR[-1]
    def rec(words, seed=0, dur=None, off=0.0, **kw):
        c = LB.find(words, **kw)
        if not c: raise LookupError(words)
        e = c[seed % min(len(c), 3)] if words != 'whoosh airy' else LB.pick(words, seed=seed, **kw); x = LB.load(e)
        a0 = int(off * 48000); x = x[a0:] if a0 < len(x) - 4800 else x
        if dur: n = min(len(x), int(dur * 48000)); x = x[:n] * np.r_[np.ones(max(0, n - 1440)), np.linspace(1, 0, min(n, 1440))][:, None]
        return _rs(x, 147, 160, axis=0).T
    def put(words, t, db, seed=0, dur=None, pan=0.0, off=0.0, **kw):
        try: M.fx_(rec(words, seed, dur, off, **kw), t, db, pan)
        except LookupError as e_: print('no sound:', e_)
    def wt(i, k):
        w = json.load(open(os.path.join(os.path.dirname(sys.argv[2]), 'lines.json')))[i].split(); ww = [len(x.strip('.,?!')) + 2.0 for x in w]
        a_, b_ = json.load(open(sys.argv[2]))['voice'][i]; return a_ + (b_ - a_) * sum(ww[:k]) / sum(ww)
    # the same marks as the picture (egg/parts/20_set.py)
    T_STOP = B[1] - 0.25; T_DOOR = wt(1, 1); T_TOUCH = wt(2, 5); T_BANG1 = wt(2, 9); T_BURST = wt(3, 13); T_GRID = wt(4, 6); T_MIC = wt(5, 8)
    T_STAB = wt(5, 11); T_BANG2 = wt(6, 1); T_JET = wt(6, 8); T_XRAY = wt(7, 5); T_DROPS = wt(8, 0); T_HOT = wt(8, 12); T_POKE = wt(9, 2)
    T_FLASH = wt(9, 6); T_CHAIN = wt(9, 10); T_BOIL = wt(10, 6); T_ROUL = wt(11, 6); T_ROUL_W = wt(12, 7)
    # egg roulette: the same eggs and times as the picture (egg/parts/80_frame.py)
    _rr = _random.Random(33); _rr.sample(range(98), 33); _tr0, _tr1 = T_ROUL - 0.15, B[13] + 0.6
    ROUL_T = [_tr0 + (_tr1 - _tr0) * (k_ + _rr.uniform(-0.3, 0.3)) / 33 for k_ in range(33)]
    M.music_drop = 13.0; M.lufs = -14.0; M.fx_under = 11.0; M.air = 0.0
    M.hype_score(bpm=100, key=55, db=-20, anchor=T_BANG2, plan=[(0.0, T_TOUCH, 'light'), (T_TOUCH, T_BANG1, 'build'), (T_BANG1, B[4], 'full'),
                                                           (B[4], T_STAB, 'light'), (T_STAB, T_BANG2, 'build'), (T_BANG2, T_XRAY, 'full'),
                                                           (T_XRAY, T_CHAIN, 'light'), (T_CHAIN, T_BOIL, 'build'), (T_BOIL, END, 'full')])
    def bang(t, db, seed=0):
        put('explosion small', t - 0.02, db, seed=seed, dur=1.4); put('pressure wave boom', t - 0.03, db - 4, dur=1.6)
        put('squish', t + 0.01, db - 6, seed=seed); M.fx_(S.impact(0.7), t, db - 8)
        for k_ in range(7): put('balloon pop', t + 0.12 + 0.11 * k_ + float(g_.uniform(0, 0.06)), db - 15 - k_, seed=k_, pan=float(g_.uniform(-0.5, 0.5)))
        put('steam hiss', t + 0.15, db - 13, dur=1.2)
    # beds: a quiet kitchen under everything; the microwave drone while it runs (start, and again at the end so the loop joins)
    for k_ in range(int(END // 7.5) + 1): put('quiet room kitchen', 7.5 * k_, -32, dur=8.0)
    put('priezor microwave', 0.0, -26, dur=T_STOP + 0.05); put('priezor microwave', 43.2, -27, dur=END - 43.2, off=1.0)
    put('microwave beeps uberduo', T_STOP - 0.05, -13, dur=1.4, off=0.1); put('microwave door open', T_DOOR - 0.3, -20)
    put('thud', T_STOP, -16); put('priezor microwave', T_STOP, -24, dur=0.6, off=5.0)        # the turntable clunks to a stop as the drone winds down
    put('panasonic microwave', 43.0, -22, dur=0.9, off=1.0)                       # punched in again for the loop
    # the fork: a rattle as it comes in, a tiny tap on the egg, a hiss that swells, then the bang
    put('cutlery', T_DOOR + 0.45, -24); put('glass tap', T_TOUCH, -21); put('steam hiss', T_TOUCH + 0.05, -25, dur=T_BANG1 - T_TOUCH)
    bang(T_BANG1, -10, 0)
    put('gasp', T_BURST - 0.05, -23); put('squish', T_BURST + 0.1, -23, seed=2)
    # the floor: the rows of eggs, the microphone, the stab, a clock ticking, the loudest bang, a jet overhead
    put('glass tap', T_GRID, -24, seed=1); put('glass tap', T_GRID + 0.35, -26, seed=2); put('tick', T_MIC, -22)
    put('whoosh airy', T_MIC - 1.1, -23, seed=5, maxlen=1.0, minlen=0.4); put('stab knife', T_STAB, -17); put('squish', T_STAB + 0.03, -23, seed=1)
    tk = T_STAB + 0.3
    while tk < T_BANG2 - 0.1: put('tick', tk, -23, seed=int(tk * 10) % 3); tk += 0.32
    bang(T_BANG2, -8, 1); put('jet flyby', T_JET - 0.5, -18, dur=2.4)
    # the x-ray: a shimmer, the drops bubbling, the yolk heating with a sizzle; the poke, one hiss-pop, then the chain and the boil-apart bang
    put('glass tap', T_XRAY - 0.1, -22, seed=2); put('boiling bubbles', T_DROPS, -23, dur=2.8); put('sizzle', T_HOT, -24, dur=2.4)
    put('boiling bubbles', T_HOT + 2.0, -24, seed=1, dur=T_POKE - T_HOT - 1.9)
    put('stab knife', T_POKE, -19, seed=1); put('steam hiss', T_FLASH - 0.05, -18, dur=0.6); put('balloon pop', T_FLASH, -18, seed=1)
    for k_ in range(9): put('balloon pop', T_CHAIN + 0.07 * k_, -21 - (k_ % 3), seed=k_ + 3, pan=float(g_.uniform(-0.4, 0.4)))
    put('boiling bubbles', T_CHAIN, -20, seed=2, dur=T_BOIL - T_CHAIN + 0.1); put('steam hiss', T_CHAIN + 0.5, -21, dur=T_BOIL - T_CHAIN - 0.4)
    bang(T_BOIL, -10, 2)
    # egg roulette: a pop for each egg that goes off, over popcorn; a ratchet tick on "roulette"
    put('popcorn', T_ROUL - 0.2, -25, dur=_tr1 - T_ROUL + 1.0, off=20.0)
    for k_, tr in enumerate(ROUL_T): put('balloon pop', tr, -19 - float(g_.uniform(0, 4)), seed=k_, pan=float(g_.uniform(-0.6, 0.6)))
    put('spinning wheel ball', T_ROUL_W - 0.2, -22, dur=1.6)
    # a whoosh on every camera move (soft on the slow ones)
    for t0, t1 in ((2.9, 4.6), (5.3, T_TOUCH - 0.25), (T_BANG1 + 0.9, 9.6), (9.6, 11.0), (11.0, 13.2), (15.2, 16.6), (21.0, 23.6), (25.4, 27.4),
                   (30.2, 31.0), (T_BOIL + 0.9, 38.6), (42.3, 44.4), (45.0, END - 0.05)):
        dd = t1 - t0; put('whoosh airy', t0 + 0.05, -17 if dd < 1.6 else -21, seed=int(t0 * 10), maxlen=max(0.6, dd + 0.3), minlen=min(0.4, dd * 0.5), pan=float(g_.uniform(-0.4, 0.4)))
elif name == 'grape':
    # Grapes in the microwave make plasma (one continuous shot). REAL recordings (studio/senses/sfxlib.py) on what happens on screen: the
    # microwave drone, crackles that build into the plasma's arc, whoosh and roar; the beep; a buzz and static for current in the skin;
    # zaps as the rack's windows flash, then short circuits, pops and a smoke alarm for the twelve wrecked ovens; arcs for the whole
    # grapes and the water balls, a hum for the waves, a buzz that swells into the hot spot, the big arc, the roof sizzling through.
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'senses'))
    from sfxlib import Lib as _Lib
    from scipy.signal import resample_poly as _rs
    import random as _random
    LB = _Lib(); g_ = np.random.default_rng(83); END = B[-1] + DUR[-1]
    def rec(words, seed=0, dur=None, off=0.0, **kw):
        c = LB.find(words, **kw)
        if not c: raise LookupError(words)
        e = c[seed % min(len(c), 3)] if words != 'whoosh airy' else LB.pick(words, seed=seed, **kw); x = LB.load(e)
        a0 = int(off * 48000); x = x[a0:] if a0 < len(x) - 4800 else x
        if dur: n = min(len(x), int(dur * 48000)); x = x[:n] * np.r_[np.ones(max(0, n - 1440)), np.linspace(1, 0, min(n, 1440))][:, None]
        return _rs(x, 147, 160, axis=0).T
    def put(words, t, db, seed=0, dur=None, pan=0.0, off=0.0, **kw):
        try: M.fx_(rec(words, seed, dur, off, **kw), t, db, pan)
        except LookupError as e_: print('no sound:', e_)
    def loop(words, t0, t1, db, seed=0, step=3.0, **kw):
        t = t0; k = 0
        while t < t1 - 0.05: put(words, t, db, seed=seed + k, dur=min(step + 0.15, t1 - t), **kw); t += step; k += 1
    def wt(i, k):
        w = json.load(open(os.path.join(os.path.dirname(sys.argv[2]), 'lines.json')))[i].split(); ww = [len(x.strip('.,?!')) + 2.0 for x in w]
        a_, b_ = json.load(open(sys.argv[2]))['voice'][i]; return a_ + (b_ - a_) * sum(ww[:k]) / sum(ww)
    # the same marks as the picture (grape/parts/20_set.py, 80_frame.py)
    T_SPARK = wt(1, 3); T_STOP = B[3] - 0.15; T_SKIN = wt(3, 8); T_OUT = B[4] + 0.35; T_ZAP = wt(4, 6); T_WRECK = wt(5, 1); T_WHOLE = wt(6, 5)
    T_BEAD = wt(7, 3); T_WAVE = B[8] + 0.15; T_SHRINK = wt(8, 3); T_TRAP = wt(8, 14); T_CRAM = wt(9, 8); T_RIP = wt(10, 5); T_ALL = wt(11, 9)
    T_MELT = wt(12, 8); T_RESET = B[13] + 1.2; T_IN1 = 15.86
    _order = _random.Random(4).sample(range(11), 11)
    ZAPS = [T_ZAP - 0.55 + 0.11 * o for o in _order] + [T_ZAP - 0.55 + 0.11 * 5.5]
    WRECKS = [T_WRECK - 0.15 + 0.07 * o for o in _order] + [T_WRECK - 0.15 + 0.07 * 5.5]
    M.music_drop = 13.0; M.lufs = -14.0; M.fx_under = 11.0; M.air = 0.0
    M.hype_score(bpm=104, key=53, db=-20, anchor=T_WRECK, plan=[(0.0, T_SPARK, 'light'), (T_SPARK, B[3], 'full'), (B[3], B[4], 'light'),
                                                            (B[4], T_WRECK, 'build'), (T_WRECK, B[6], 'full'), (B[6], T_CRAM - 0.8, 'light'),
                                                            (T_CRAM - 0.8, T_RIP, 'build'), (T_RIP, END, 'full')])
    def arc(t, db, seed=0, roar=0.0):
        put('electric arc', t - 0.03, db, seed=seed, dur=1.2); put('electric spark', t, db - 4, seed=seed + 1); put('fire whoosh', t - 0.05, db - 3, seed=seed, dur=1.4)
        M.fx_(S.impact(0.5), t, db - 9)
        if roar > 0: put('gas burner', t + 0.2, db - 9, seed=seed, dur=roar)
    # beds: a quiet lab under everything; the microwave drone while it runs (and again at the end so the loop joins)
    for k_ in range(int(END // 7.5) + 1): put('quiet room kitchen', 7.5 * k_, -32, dur=8.0)
    put('priezor microwave', 0.0, -26, dur=T_STOP + 0.05); put('priezor microwave', T_IN1 - 0.3, -28, dur=T_RESET - T_IN1 + 0.3, off=2.0)
    put('panasonic microwave', END - 1.6, -22, dur=0.9, off=1.0); put('priezor microwave', END - 1.0, -27, dur=1.0, off=1.0)
    # the cut grape: little crackles, then the arc and the plasma's roar up to the roof; the beep kills it
    for k_ in range(8): put('electric spark', 1.6 + 0.2 * k_ + float(g_.uniform(0, 0.08)), -27 + k_ * 0.8, seed=k_ + 4, pan=float(g_.uniform(-0.3, 0.3)))
    arc(T_SPARK, -11, 0, roar=T_STOP - T_SPARK - 0.2); put('electric buzz', T_SPARK + 0.3, -22, dur=T_STOP - T_SPARK - 0.3)
    for k_ in range(10): put('crackle', T_SPARK + 0.4 + 0.42 * k_, -22, seed=k_, pan=float(g_.uniform(-0.4, 0.4)))
    put('microwave beeps uberduo', T_STOP - 0.05, -13, dur=1.4, off=0.1); put('thud', T_STOP, -17)
    # the antenna idea: a buzz and static racing through the skin
    put('electric buzz', T_SKIN - 0.6, -20, seed=2, dur=B[4] - T_SKIN + 0.4); put('static', T_SKIN - 0.4, -23, dur=B[4] - T_SKIN + 0.2)
    for k_ in range(6): put('zap', T_SKIN - 0.3 + 0.45 * k_, -22, seed=k_)
    # the rack: a zap in each window, then short circuits, pops and a smoke alarm as they get wrecked
    for k_, tz in enumerate(ZAPS): put('zap', tz, -19 - float(g_.uniform(0, 4)), seed=k_, pan=float(g_.uniform(-0.6, 0.6)))
    put('electric arc', T_ZAP - 0.5, -21, seed=3, dur=1.5)
    for k_, tw in enumerate(WRECKS):
        put('short circuit', tw, -17 - float(g_.uniform(0, 4)), seed=k_, pan=float(g_.uniform(-0.6, 0.6)), dur=0.8)
        put('pop', tw + 0.03, -20, seed=k_)
    put('explosion small', T_WRECK - 0.05, -13, dur=1.2); put('smoke alarm', T_WRECK + 0.35, -21, dur=T_IN1 - T_WRECK)
    # the whole grapes and the water balls: an arc each
    arc(T_WHOLE - 0.2, -13, 2, roar=0.6); put('electric spark', T_WHOLE + 0.3, -21, seed=7)
    arc(T_BEAD - 0.2, -13, 4, roar=0.6); put('electric spark', T_BEAD + 0.3, -21, seed=8)
    # the waves in, trapped and ringing; the buzz swells as it all crams into one spot
    put('hum', T_WAVE - 0.1, -20, dur=T_TRAP - T_WAVE + 0.6); put('static', T_WAVE, -25, seed=1, dur=T_TRAP - T_WAVE)
    put('whoosh airy', T_WAVE, -19, seed=3, maxlen=1.0, minlen=0.5); put('glass tap', T_SHRINK, -21); put('glass tap', T_SHRINK + 0.12, -24, seed=1)
    put('bubbles', T_TRAP - 0.2, -24, dur=B[9] - T_TRAP + 0.4)
    put('electric buzz', B[9] - 0.1, -24, seed=4, dur=T_RIP - B[9]); put('electric buzz', T_CRAM - 0.3, -20, seed=5, dur=T_RIP - T_CRAM + 0.3)
    for k_ in range(8): put('electric spark', T_CRAM + 0.25 * k_, -24 + 0.6 * k_, seed=k_ + 9)
    # rip: the big arc, a pop and the roar; the whole grapes go too; the plasma roars on at the roof
    arc(T_RIP, -9, 5, roar=T_ALL - T_RIP); put('explosion small', T_RIP + 0.02, -17, seed=2, dur=1.0)
    arc(T_ALL - 0.15, -12, 6, roar=T_RESET - T_ALL)
    for k_ in range(14): put('crackle', T_RIP + 0.5 + 0.45 * k_, -22, seed=k_ + 3, pan=float(g_.uniform(-0.4, 0.4)))
    # the roof: sizzling, metal ticking, melting through; the smoke alarm again out front
    put('sizzle', B[12] - 0.3, -18, dur=T_RESET - B[12] + 0.3); put('melt', T_MELT - 0.1, -16, dur=1.6); put('metal', T_MELT + 0.05, -20, seed=1)
    for k_ in range(5): put('water drop', T_MELT + 0.3 + 0.3 * k_, -24, seed=k_)
    put('smoke alarm', T_MELT + 0.4, -22, seed=1, dur=T_RESET - T_MELT - 0.2)
    # a whoosh on every camera move (soft on the slow ones)
    for t0, t1 in ((2.75, 3.7), (7.2, 8.3), (10.75, 11.8), (11.8, 12.8), (15.0, 16.05), (17.2, 17.75), (19.05, 19.7), (22.7, 23.4), (26.3, 27.4),
                   (27.4, 28.4), (29.9, 30.8), (32.5, 33.3), (33.85, END - 0.05)):
        dd = t1 - t0; put('whoosh airy', t0 + 0.05, -17 if dd < 1.6 else -21, seed=int(t0 * 10), maxlen=max(0.6, dd + 0.3), minlen=min(0.4, dd * 0.5), pan=float(g_.uniform(-0.4, 0.4)))
elif name == 'fryer3d':
    # Frozen turkey into a deep fryer on a porch (one continuous shot). Dusk crickets and the propane burner's roar; the oil's hiss,
    # then the violent sizzle and steam as the frozen skin hits; a muffled x-ray world (drips, drops sinking, a rising tension, the one
    # drop that blows up into a bubble with a deep boom); the boil-over roar, oil gushing and hissing onto the burner; the catch, the
    # flames racing up, the fireball, the roof burning with a smoke alarm and a siren coming; then the calm lawn fryer, and back.
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'senses'))
    from sfxlib import Lib as _Lib
    from scipy.signal import resample_poly as _rs
    LB = _Lib(); g_ = np.random.default_rng(97); END = B[-1] + DUR[-1]
    def rec(words, seed=0, dur=None, off=0.0, **kw):
        c = LB.find(words, **kw)
        if not c: raise LookupError(words)
        e = c[seed % min(len(c), 3)] if words != 'whoosh airy' else LB.pick(words, seed=seed, **kw); x = LB.load(e)
        a0 = int(off * 48000); x = x[a0:] if a0 < len(x) - 4800 else x
        if dur: n = min(len(x), int(dur * 48000)); x = x[:n] * np.r_[np.ones(max(0, n - 1440)), np.linspace(1, 0, min(n, 1440))][:, None]
        return _rs(x, 147, 160, axis=0).T
    def put(words, t, db, seed=0, dur=None, pan=0.0, off=0.0, **kw):
        try: M.fx_(rec(words, seed, dur, off, **kw), t, db, pan)
        except LookupError as e_: print('no sound:', e_)
    def loop(words, t0, t1, db, seed=0, step=3.0, **kw):
        t = t0; k = 0
        while t < t1 - 0.05: put(words, t, db, seed=seed + k, dur=min(step + 0.15, t1 - t), **kw); t += step; k += 1
    def wt(i, k):
        w = json.load(open(os.path.join(os.path.dirname(sys.argv[2]), 'lines.json')))[i].split(); ww = [len(x.strip('.,?!')) + 2.0 for x in w]
        a_, b_ = json.load(open(sys.argv[2]))['voice'][i]; return a_ + (b_ - a_) * sum(ww[:k]) / sum(ww)
    def noise(t0, t1, lo, hi, db, swell=None, pan=0.0, wob=0.0):
        n = int((t1 - t0) * SR)
        if n <= 0: return
        tt = np.arange(n) / SR; x = S.norm(S.bp(g_.standard_normal(n), lo, hi))
        if wob: x = x * (0.75 + 0.25 * np.sin(2 * np.pi * wob * tt))
        env = np.ones(n) if swell is None else np.interp(tt, np.linspace(0, tt[-1], len(swell)), swell)
        M.fx_(x * env * M.env(n, 0.05, 0.15), t0, db, pan)
    def sizzle(t0, t1, db, dens=900, swell=None):
        """frying: dense tiny crackles over a bright hiss"""
        n = int((t1 - t0) * SR)
        if n <= 0: return
        tt = np.arange(n) / SR; x = 0.35 * S.bp(g_.standard_normal(n), 2500, 9000)
        k = int(dens * (t1 - t0)); pos = g_.integers(0, max(1, n - 400), k); amp = g_.uniform(0.2, 1.0, k) ** 2
        clk = np.zeros(n); clk[pos] = amp; ker = np.exp(-np.arange(200) / 18.0) * g_.standard_normal(200)
        x = x + np.convolve(clk, ker, 'same') * 1.6
        env = np.ones(n) if swell is None else np.interp(tt, np.linspace(0, tt[-1], len(swell)), swell)
        M.fx_(S.norm(S.hp(x, 1200)) * env * M.env(n, 0.05, 0.2), t0, db)
    def blub(t, db, f0=420, f1=160, d=0.18, pan=0.0):
        n = int(d * SR); tt = np.arange(n) / SR; f = f0 * (f1 / f0) ** (tt / d); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / (d * 0.5))
        M.fx_(x, t, db, pan)
    def roar(t0, t1, db, lo=60, hi=900, swell=None):
        noise(t0, t1, lo, hi, db, swell, 0.0, 0.0)
    T_TOUCH = wt(0, 10); T_FLASH = wt(1, 5); T_XR0 = B[2] + 0.3; T_MELT = wt(3, 8); T_DRIP = wt(3, 10); T_SINK = wt(4, 7); T_BOT = wt(5, 4)
    T_212 = wt(5, 15); T_POP = wt(6, 5) - 0.1; T_1700 = wt(6, 9); T_SURGE = wt(7, 3); T_XR1 = B[7] + 0.8; T_OVER = wt(7, 11); T_POUR = B[8] + 0.2
    T_HIT = wt(8, 10); T_CATCH = wt(9, 3); T_RACE = wt(9, 7); T_BALL = wt(10, 4); T_ROOF = wt(10, 9); T_SAFE = B[12] + 0.3; T_RESET = B[13] + 0.6
    M.music_drop = 13.0; M.lufs = -14.0; M.fx_under = 11.0; M.air = 0.0
    M.hype_score(bpm=100, key=52, db=-20, anchor=T_SURGE, plan=[(0.0, T_TOUCH, 'light'), (T_TOUCH, B[2], 'full'), (B[2], T_212, 'light'),
                                                            (T_212, T_SURGE, 'build'), (T_SURGE, B[11], 'full'), (B[11], T_RESET, 'light'), (T_RESET, END, 'build')])
    # beds: crickets at dusk all the way; the burner's roar on the porch (and the lawn fryer's, softer)
    loop('crickets', 0.0, END, -31, step=6.0)
    roar(0.0, T_RESET, -25, 120, 1400, [1.0, 1.0, 1.0, 0.8, 0.8, 1.0]); roar(T_RESET - 0.2, END, -25, 120, 1400)
    put('dog bark', 9.0, -34, pan=-0.7); put('dog bark', 36.5, -30, seed=1, pan=0.6)
    # frame one: oil already hissing, the hook's metal, the frozen bird ticking
    sizzle(0.0, T_TOUCH, -27, 120); put('metal hit', 0.3, -26, seed=2); put('ice crack', 1.2, -27, seed=1)
    for k_ in range(4): put('ice crack', 0.6 + 0.6 * k_, -30 - k_, seed=k_ + 3, pan=float(g_.uniform(-0.3, 0.3)))
    # the touch: a violent sizzle, steam blasting off the skin, oil popping
    sizzle(T_TOUCH - 0.05, T_TOUCH + 2.6, -10, 2600, [1.0, 0.9, 0.6, 0.45]); put('steam', T_FLASH - 0.15, -14, dur=2.2)
    put('fire whoosh', T_TOUCH - 0.08, -19, seed=3, dur=1.0)
    for k_ in range(10): put('pop', T_TOUCH + 0.1 + 0.18 * k_ + float(g_.uniform(0, 0.08)), -23, seed=k_, pan=float(g_.uniform(-0.5, 0.5)))
    sizzle(T_TOUCH + 2.4, T_XR0, -18, 900)
    # x-ray: a dive whoosh, then a muffled inside world (low bubbling, a low hum), drips and the drops sinking
    put('whoosh airy', T_XR0 - 0.35, -16, seed=4, maxlen=1.2, minlen=0.6)
    noise(T_XR0, T_XR1, 80, 500, -24, [0.6, 1.0, 1.0, 1.2], 0.0, 0.4); put('bubbling', T_XR0, -26, dur=T_XR1 - T_XR0)
    sizzle(T_XR0, T_XR1, -26, 500)
    put('ice crack', T_MELT - 0.1, -17, seed=2); put('ice crack', T_MELT + 0.35, -21, seed=5)
    for k_ in range(14):
        td = T_DRIP + 0.25 * k_; put('water drop', td, -20 - (k_ % 3), seed=k_, pan=float(g_.uniform(-0.4, 0.4)))
        blub(td + 0.35 + float(g_.uniform(0, 0.2)), -22, 520 + 60 * (k_ % 4), 180, 0.22, float(g_.uniform(-0.4, 0.4)))
    for k_ in range(6): blub(T_SINK + 0.25 * k_, -18, 300, 90, 0.35)                         # drops landing on the floor
    # hottest spot: a riser and a shivering hiss; the drop blows up (a rising inflate, then a deep boom)
    M.fx_(S.riser(T_POP - T_212 + 0.4), T_212 - 0.2, -18); sizzle(T_212, T_POP, -20, 1600, [0.4, 1.0])
    n_ = int(1.0 * SR); tt_ = np.arange(n_) / SR; f_ = 90 * (300 / 90) ** tt_; M.fx_(np.sin(2 * np.pi * np.cumsum(f_) / SR) * M.env(n_, 0.05, 0.2), T_POP, -16)
    put('bubble', T_POP + 0.1, -16, seed=2); M.fx_(S.impact(1.3), T_1700, -11); blub(T_1700, -12, 160, 40, 0.8)
    # the surge: roaring boil, steam, a gasp as he jumps back; oil gushes over and hisses down onto the burner
    roar(T_SURGE - 0.2, T_CATCH + 0.5, -15, 40, 700, [0.4, 1.0, 1.0, 1.0]); loop('bubbling', T_SURGE - 0.2, T_CATCH + 0.5, -17, step=2.5)
    sizzle(T_SURGE - 0.2, T_CATCH + 0.6, -13, 3000, [0.6, 1.0, 1.0, 1.0]); put('steam', T_SURGE, -15, seed=1, dur=2.5)
    put('gasp', T_SURGE + 0.15, -16, seed=1); put('metal hit', T_SURGE + 0.3, -20, seed=5)
    put('liquid pour', T_OVER - 0.1, -15, dur=T_CATCH - T_OVER + 0.6); put('splash', T_HIT, -18, seed=1)
    for k_ in range(10): put('sizzle', T_HIT + 0.2 * k_, -20, seed=k_ % 3, dur=0.5, pan=float(g_.uniform(-0.3, 0.3)))
    # the catch and the race up: a whoosh as it lights, the roar climbing; the fireball; the roof going up
    put('fire whoosh', T_CATCH - 0.12, -10, seed=1, dur=1.6); M.fx_(S.impact(0.7), T_CATCH, -16)
    put('fire whoosh', T_RACE - 0.1, -12, seed=2, dur=1.8); roar(T_CATCH, T_BALL + 0.5, -14, 80, 2500, [0.3, 0.7, 1.0])
    for k_ in range(10): put('wood fire', T_CATCH + 0.3 + 0.4 * k_, -22, seed=k_ % 4, dur=1.0, pan=float(g_.uniform(-0.4, 0.4)))
    put('fire whoosh', T_BALL - 0.15, -7, seed=3, dur=2.4); put('explosion', T_BALL - 0.05, -12, seed=1, dur=1.6); M.fx_(S.impact(1.8), T_BALL, -9)
    loop('fire burning', T_BALL + 0.3, T_RESET, -14, step=4.0); loop('wood fire', T_ROOF, T_RESET, -19, seed=3, step=3.5)
    put('fire whoosh', T_ROOF - 0.1, -12, seed=4, dur=1.8)
    put('smoke alarm', T_ROOF + 0.8, -22, dur=T_RESET - T_ROOF - 0.8)
    n_ = int((T_RESET - (B[11] + 1.0)) * SR); tt_ = np.arange(n_) / SR; f_ = 700 + 380 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.42 * tt_))
    M.fx_(S.lp(np.sin(2 * np.pi * np.cumsum(f_) / SR), 3500) * np.linspace(0.2, 1.0, n_) * M.env(n_, 0.4, 0.4), B[11] + 1.0, -27, 0.6)     # a siren on its way
    # the lawn fryer: a calm, steady fry
    sizzle(T_SAFE + 0.6, T_RESET + 0.6, -19, 700); roar(T_SAFE + 0.6, T_RESET + 0.4, -27, 120, 1400)
    # back to frame one: the porch fryer's hiss under the fly-in so the loop joins
    sizzle(T_RESET + 0.6, END, -24, 300); put('metal hit', END - 0.5, -27, seed=2)
    # a whoosh on every camera move
    for t0, t1 in ((T_TOUCH + 0.3, B[2] - 0.2), (B[2] - 0.2, B[2] + 1.2), (B[3] - 0.4, B[3] + 1.0), (B[4] - 0.3, B[4] + 1.0), (B[5] - 0.3, B[5] + 1.0),
                   (B[6] - 0.3, T_POP + 0.2), (B[7] - 0.2, T_OVER - 0.2), (B[8] + 0.2, T_HIT + 0.3), (T_CATCH + 0.2, T_RACE + 1.0), (T_RACE + 1.0, T_BALL + 1.6),
                   (B[12] - 0.3, T_SAFE + 1.6), (B[13] + 0.9, END - 0.05)):
        dd = t1 - t0; put('whoosh airy', t0 + 0.05, -16 if dd < 1.6 else -20, seed=int(t0 * 10), maxlen=max(0.6, dd + 0.3), minlen=min(0.4, dd * 0.5), pan=float(g_.uniform(-0.4, 0.4)))
elif name == 'pyr3d':
    # Hauling a pyramid stone on a sled (one continuous shot). Desert wind and the crew's bare feet in the sand all the way; ropes
    # creaking under load, the runners grinding and shoving dry sand, grunts on each heave; the dead stop; the jar, the climb onto the
    # deck, the pour hissing into the sand; a dive into the grains (soft crackle, glassy ticks as the water bridges grow); back out to the
    # sled sliding free on the wet strip; a drop and a chime on "half"; ropes thrown down; the soak sloshing; the quiet tomb wall; and back.
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'senses'))
    from sfxlib import Lib as _Lib
    from scipy.signal import resample_poly as _rs
    LB = _Lib(); g_ = np.random.default_rng(41); END = B[-1] + DUR[-1]
    def rec(words, seed=0, dur=None, off=0.0, **kw):
        c = LB.find(words, **kw)
        if not c: raise LookupError(words)
        e = c[seed % min(len(c), 4)] if words != 'whoosh airy' else LB.pick(words, seed=seed, **kw); x = LB.load(e)
        a0 = int(off * 48000); x = x[a0:] if a0 < len(x) - 4800 else x
        if dur: n = min(len(x), int(dur * 48000)); x = x[:n] * np.r_[np.ones(max(0, n - 1440)), np.linspace(1, 0, min(n, 1440))][:, None]
        return _rs(x, 147, 160, axis=0).T
    def put(words, t, db, seed=0, dur=None, pan=0.0, off=0.0, **kw):
        try: M.fx_(rec(words, seed, dur, off, **kw), t, db, pan)
        except LookupError as e_: print('no sound:', e_)
    def loop(words, t0, t1, db, seed=0, step=3.0, **kw):
        t = t0; k = 0
        while t < t1 - 0.05: put(words, t, db, seed=seed + k, dur=min(step + 0.15, t1 - t), **kw); t += step; k += 1
    LJ = json.load(open(os.path.join(os.path.dirname(sys.argv[2]), 'lines.json')))
    def wt(i, k):
        w = LJ[i].split(); ww = [len(x.strip('.,?!')) + 2.0 for x in w]
        a_, b_ = json.load(open(sys.argv[2]))['voice'][i]; return a_ + (b_ - a_) * sum(ww[:k]) / sum(ww)
    def noise(t0, t1, lo, hi, db, swell=None, pan=0.0, wob=0.0):
        n = int((t1 - t0) * SR)
        if n <= 0: return
        tt = np.arange(n) / SR; x = S.norm(S.bp(g_.standard_normal(n), lo, hi))
        if wob: x = x * (0.75 + 0.25 * np.sin(2 * np.pi * wob * tt))
        env = np.ones(n) if swell is None else np.interp(tt, np.linspace(0, tt[-1], len(swell)), swell)
        M.fx_(x * env * M.env(n, 0.05, 0.15), t0, db, pan)
    def grind(t0, t1, db, rough=1.0, swell=None):
        """wooden runners on sand: a low gritty scrape with grains crackling"""
        n = int((t1 - t0) * SR)
        if n <= 0: return
        tt = np.arange(n) / SR; x = S.bp(g_.standard_normal(n), 150, 1800) * (0.7 + 0.3 * np.sin(2 * np.pi * 1.3 * tt) ** 2)
        k = int(500 * rough * (t1 - t0)); pos = g_.integers(0, max(1, n - 300), k); clk = np.zeros(n); clk[pos] = g_.uniform(0.1, 1.0, k) ** 2
        x = S.norm(x) + np.convolve(clk, np.exp(-np.arange(160) / 14.0) * g_.standard_normal(160), 'same') * 0.9 * rough
        env = np.ones(n) if swell is None else np.interp(tt, np.linspace(0, tt[-1], len(swell)), swell)
        M.fx_(S.norm(x) * env * M.env(n, 0.08, 0.2), t0, db)
    def ticks(t0, t1, rate, db, f0=2400, f1=5200):
        t = t0
        while t < t1:
            n = int(0.04 * SR); tt = np.arange(n) / SR; f = float(g_.uniform(f0, f1))
            M.fx_(np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.008), t, db - float(g_.uniform(0, 6)), float(g_.uniform(-0.5, 0.5))); t += float(g_.exponential(1.0 / rate))
    T_PYR = B[1] + 0.1; T_STUCK = wt(2, 15); T_CLIMB = wt(3, 3); T_UP = T_CLIMB + 0.9; T_POUR = wt(4, 1); T_DIVE = B[5] + 0.15; T_IN = T_DIVE + 0.9
    T_OUT = B[6] - 0.05; T_GO = T_POUR + 1.2; T_HALF = wt(7, 17); T_LETGO = wt(8, 4); T_SOAK = B[9] + 0.1; T_RIGHT = wt(9, 10); T_WALL = B[10] + 0.2
    T_RESET = B[10] + 2.6; T_BACK = B[12] + 0.2
    M.music_drop = 13.0; M.lufs = -14.0; M.fx_under = 11.0; M.air = 0.0
    M.hype_score(bpm=96, key=57, db=-20, anchor=T_GO, plan=[(0.0, B[2], 'light'), (B[2], T_STUCK, 'build'), (T_STUCK, T_POUR, 'light'),
                                                         (T_POUR, T_GO, 'build'), (T_GO, T_SOAK, 'full'), (T_SOAK, T_WALL, 'light'), (T_WALL, B[11], 'build'), (B[11], END, 'full')])
    # beds: desert wind all the way; the crew's feet in the sand while they walk
    loop('desert wind', 0.0, END, -29, step=6.0)
    loop('footsteps sand', 0.0, T_STUCK - 0.3, -24, step=2.0); loop('footsteps sand', T_GO + 0.2, T_SOAK + 0.6, -23, seed=3, step=2.0)
    loop('footsteps sand', T_RIGHT, T_WALL + 0.5, -25, seed=6, step=2.0); loop('footsteps sand', T_RESET + 3.0, END, -26, seed=9, step=2.0)
    put('birds', 6.0, -34, pan=-0.6); put('birds', 27.0, -34, seed=2, pan=0.6)
    # frame one: the sled grinding through dry sand, ropes groaning, a heave
    grind(0.0, T_STUCK, -19, 1.0, [0.8, 1.0, 0.7, 1.0, 0.8, 1.0, 0.4])
    for k_ in range(int(T_STUCK / 1.7) + 1):
        th = 0.6 + 1.7 * k_
        if th < T_STUCK: put('rope creak', th, -22, seed=k_, dur=0.9, pan=float(g_.uniform(-0.4, 0.4))); put('grunt', th + 0.05, -26 - (k_ % 3), seed=k_, pan=float(g_.uniform(-0.6, 0.6)))
    put('sand pour', B[2] + 0.9, -20, dur=2.2)                              # the pile building at the runner
    # stuck: a creaking strain and the ropes humming tight, then the dead stop
    put('wood creak', T_STUCK - 0.6, -18, seed=1, dur=1.5); put('rope creak', T_STUCK - 0.2, -18, seed=5, dur=1.6); put('grunt', T_STUCK, -20, seed=4)
    put('hit wood', T_STUCK + 0.05, -20, seed=2); noise(T_STUCK, T_CLIMB, 300, 2400, -30, [1.0, 0.6, 0.4])
    for k_ in range(3): put('rope creak', T_STUCK + 0.9 + 0.6 * k_, -24, seed=8 + k_, dur=0.6)
    # the jar and the climb onto the deck: a wood thump, deck creak, water sloshing in the jar
    put('footstep gravel', T_CLIMB + 0.1, -22, seed=1); put('hit wood', T_UP - 0.15, -19, seed=4); put('wood creak', T_UP, -21, seed=3, dur=0.8)
    put('water pour', T_CLIMB + 0.3, -30, seed=6, dur=1.0)
    # the pour: water hissing into the sand, drips
    loop('water pour', T_POUR - 0.2, T_SOAK, -18, step=2.5); noise(T_POUR, T_DIVE, 2500, 8000, -28)
    for k_ in range(6): put('water drop', T_POUR + 0.3 + 0.32 * k_, -24, seed=k_, pan=float(g_.uniform(-0.3, 0.3)))
    # the dive into the grains: a rush, then the grain world (soft crackle, glassy ticks while the bridges grow), back out
    put('whoosh airy', T_DIVE - 0.2, -14, seed=3, maxlen=1.2, minlen=0.6); M.fx_(S.impact(0.4), T_DIVE + 0.7, -22)
    grind(T_DIVE + 0.7, T_OUT, -27, 0.6); ticks(T_IN - 0.2, T_OUT - 0.2, 7.0, -21); noise(T_IN, T_OUT, 100, 600, -26, [0.5, 1.0, 1.0, 0.6])
    for k_ in range(5): put('water drop', T_IN + 0.5 * k_, -22, seed=10 + k_, pan=float(g_.uniform(-0.5, 0.5)))
    put('whoosh airy', T_OUT - 0.35, -15, seed=7, maxlen=1.2, minlen=0.6)
    # it breaks loose: a release creak and a lighter, smoother slide; the crew finds its stride
    put('wood creak', T_GO - 0.1, -17, seed=6, dur=1.0); M.fx_(S.impact(0.5), T_GO, -20)
    grind(T_GO, T_SOAK + 0.6, -22, 0.35, [0.3, 1.0, 1.0, 1.0]); grind(T_RIGHT + 0.4, T_WALL + 0.6, -23, 0.35)
    for k_ in range(10): put('rope creak', T_GO + 0.5 + 1.4 * k_, -27, seed=12 + k_, dur=0.5, pan=float(g_.uniform(-0.4, 0.4)))
    # "half": a low drop on the number; the back rows throw down their ropes
    M.fx_(S.impact(1.0), T_HALF, -15)
    for k_ in range(4): put('rope', T_LETGO + 0.1 + 0.15 * k_, -20, seed=k_, dur=0.8, pan=float(g_.uniform(-0.6, 0.6)))
    put('footsteps sand', T_LETGO + 0.4, -21, seed=14, dur=1.5)
    # the soak: a big slosh, a splash, mud sucking at the runners and a strain again
    put('splash', T_SOAK + 0.15, -16, seed=2); put('water pour', T_SOAK, -15, seed=3, dur=T_RIGHT - T_SOAK + 0.2); put('grunt', T_SOAK + 1.0, -24, seed=6)
    put('bubble', T_SOAK + 0.8, -23, seed=1); grind(T_SOAK + 0.6, T_RIGHT + 0.4, -24, 0.8, [1.0, 0.6])
    # the wall: quiet wind, a soft stone resonance, then the payoff hit on the water man in the painting
    noise(T_WALL, B[12], 80, 400, -27, [0.4, 1.0, 1.0, 0.7]); put('stone scrape', T_WALL + 0.2, -26, seed=2, dur=1.4)
    M.fx_(S.impact(0.9), B[11] + 0.9, -16); put('water pour', B[11] + 0.6, -24, seed=8, dur=2.0)
    # back to frame one: the grind and the ropes under the fly-in so the loop joins
    grind(T_BACK, END, -22, 1.0, [0.2, 0.7, 1.0]); put('rope creak', END - 0.8, -24, seed=2, dur=0.8); put('grunt', END - 0.5, -27, seed=1)
    # fill the gaps between lines (check.py quiet spots) and keep something new under the wall
    for i_ in range(1, len(B)):
        put('rope creak', B[i_] - 0.35, -25, seed=20 + i_, dur=0.7, pan=float(g_.uniform(-0.5, 0.5))); put('footsteps sand', B[i_] - 0.3, -24, seed=30 + i_, dur=0.8)
    for tq in (6.85, 36.95, 45.55): M.fx_(S.whoosh(0.5, 500, 2600), tq, -17); grind(tq, tq + 0.6, -24, 0.6)
    put('wind', T_WALL + 2.0, -24, seed=3, dur=2.5); put('birds', T_WALL + 3.0, -27, seed=5, pan=0.5); put('sand pour', T_WALL + 3.6, -25, seed=2, dur=1.6)
    put('stone scrape', T_WALL + 4.4, -25, seed=4, dur=1.0); put('whoosh airy', T_WALL + 3.3, -22, seed=33, maxlen=1.0, minlen=0.5)
    # a whoosh on every camera move
    for t0, t1 in ((T_PYR - 0.3, T_PYR + 1.6), (B[2] - 0.6, B[2] + 0.9), (B[3] - 0.25, B[3] + 0.9), (B[4] - 0.2, B[4] + 0.6), (T_OUT, B[6] + 1.6),
                   (B[7] - 0.3, B[7] + 1.0), (B[8] - 0.2, B[8] + 0.6), (B[9] - 0.2, B[9] + 0.8), (T_WALL, T_WALL + 1.5), (B[11] - 0.3, B[11] + 1.0), (B[12] - 0.1, END - 0.05)):
        dd = t1 - t0; put('whoosh airy', t0 + 0.05, -16 if dd < 1.6 else -20, seed=int(t0 * 10), maxlen=max(0.6, dd + 0.3), minlen=min(0.4, dd * 0.5), pan=float(g_.uniform(-0.4, 0.4)))
elif name == 'rome3d':
    # Roman self-healing concrete (one continuous shot). Rain all the way on the square; the crack snapping across the wall; a deep rumble
    # into the concrete; the quicklime hissing and steaming; water trickling into the crack, glassy ticks as calcite grows; drips under the
    # test blocks (the left one stops); thunder on the Pantheon; back to the wall.
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'senses'))
    from sfxlib import Lib as _Lib
    from scipy.signal import resample_poly as _rs
    LB = _Lib(); g_ = np.random.default_rng(43); END = B[-1] + DUR[-1]
    def rec(words, seed=0, dur=None, off=0.0, **kw):
        c = LB.find(words, **kw)
        if not c: raise LookupError(words)
        e = c[seed % min(len(c), 4)] if words != 'whoosh airy' else LB.pick(words, seed=seed, **kw); x = LB.load(e)
        a0 = int(off * 48000); x = x[a0:] if a0 < len(x) - 4800 else x
        if dur: n = min(len(x), int(dur * 48000)); x = x[:n] * np.r_[np.ones(max(0, n - 1440)), np.linspace(1, 0, min(n, 1440))][:, None]
        return _rs(x, 147, 160, axis=0).T
    def put(words, t, db, seed=0, dur=None, pan=0.0, off=0.0, **kw):
        try: M.fx_(rec(words, seed, dur, off, **kw), t, db, pan)
        except LookupError as e_: print('no sound:', e_)
    def loop(words, t0, t1, db, seed=0, step=3.0, **kw):
        t = t0; k = 0
        while t < t1 - 0.05: put(words, t, db, seed=seed + k, dur=min(step + 0.15, t1 - t), **kw); t += step; k += 1
    LJ = json.load(open(os.path.join(os.path.dirname(sys.argv[2]), 'lines.json')))
    def wt(i, k):
        w = LJ[i].split(); ww = [len(x.strip('.,?!')) + 2.0 for x in w]
        a_, b_ = json.load(open(sys.argv[2]))['voice'][i]; return a_ + (b_ - a_) * sum(ww[:k]) / sum(ww)
    def noise(t0, t1, lo, hi, db, swell=None, pan=0.0, wob=0.0):
        n = int((t1 - t0) * SR)
        if n <= 0: return
        tt = np.arange(n) / SR; x = S.norm(S.bp(g_.standard_normal(n), lo, hi))
        if wob: x = x * (0.75 + 0.25 * np.sin(2 * np.pi * wob * tt))
        env = np.ones(n) if swell is None else np.interp(tt, np.linspace(0, tt[-1], len(swell)), swell)
        M.fx_(x * env * M.env(n, 0.05, 0.15), t0, db, pan)
    def grind(t0, t1, db, rough=1.0, swell=None):
        """wooden runners on sand: a low gritty scrape with grains crackling"""
        n = int((t1 - t0) * SR)
        if n <= 0: return
        tt = np.arange(n) / SR; x = S.bp(g_.standard_normal(n), 150, 1800) * (0.7 + 0.3 * np.sin(2 * np.pi * 1.3 * tt) ** 2)
        k = int(500 * rough * (t1 - t0)); pos = g_.integers(0, max(1, n - 300), k); clk = np.zeros(n); clk[pos] = g_.uniform(0.1, 1.0, k) ** 2
        x = S.norm(x) + np.convolve(clk, np.exp(-np.arange(160) / 14.0) * g_.standard_normal(160), 'same') * 0.9 * rough
        env = np.ones(n) if swell is None else np.interp(tt, np.linspace(0, tt[-1], len(swell)), swell)
        M.fx_(S.norm(x) * env * M.env(n, 0.08, 0.2), t0, db)
    def ticks(t0, t1, rate, db, f0=2400, f1=5200):
        t = t0
        while t < t1:
            n = int(0.04 * SR); tt = np.arange(n) / SR; f = float(g_.uniform(f0, f1))
            M.fx_(np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.008), t, db - float(g_.uniform(0, 6)), float(g_.uniform(-0.5, 0.5))); t += float(g_.exponential(1.0 / rate))
    T_CRACK = 0.05; T_DIVE1 = B[2] + 0.15; T_IN1 = T_DIVE1 + 0.75; T_OUT1 = B[4] - 0.25; T_PIT = T_OUT1 + 0.35; T_POUR = wt(4, 4); T_STEAM = T_POUR + 0.35
    T_DIVE2 = B[5] + 0.05; T_IN2 = T_DIVE2 + 0.8; T_WATER = B[6] - 0.1; T_CRYS = B[7]; T_SEAL = B[8] - 0.35; T_OUT2 = B[8] + 0.05; T_BENCH = T_OUT2 + 0.7
    T_HEAL0 = B[8] + 1.6; T_HEAL1 = wt(8, 18); T_REV = B[10] + 0.1; T_RESET = B[11] + 1.0; T_BACK = B[12] + 0.2
    M.music_drop = 13.0; M.lufs = -14.0; M.fx_under = 11.0; M.air = 0.0
    M.hype_score(bpm=92, key=50, db=-20, anchor=T_CRYS, plan=[(0.0, B[2], 'light'), (B[2], B[4], 'build'), (B[4], B[5], 'light'), (B[5], T_CRYS, 'build'),
                                                           (T_CRYS, B[8], 'full'), (B[8], T_REV, 'light'), (T_REV, B[12], 'full'), (B[12], END, 'build')])
    # rain on the square (not inside the concrete)
    def rain(t0, t1, db):
        if t1 > t0 + 0.2: loop('rain', t0, t1, db, step=5.0)
    rain(0.0, T_DIVE1 + 0.4, -22); rain(T_OUT1 + 0.2, T_DIVE2 + 0.4, -23); rain(T_OUT2 + 0.2, T_REV + 1.0, -23); rain(T_BACK - 1.5, END, -22)
    put('thunder', 1.2, -24, seed=1, pan=-0.4); put('thunder', T_REV + 0.4, -18, seed=3); put('thunder', T_RESET + 0.5, -24, seed=5, pan=0.5)
    # the crack: a sharp snap that runs across, grit falling
    put('stone crack', T_CRACK, -13, seed=0); put('crack', T_CRACK + 0.18, -18, seed=2, pan=0.3); put('rock break', T_CRACK + 0.35, -22, seed=1, dur=0.8, pan=0.5)
    for k_ in range(6): put('gravel', T_CRACK + 0.25 + 0.12 * k_, -26, seed=k_, dur=0.4, pan=float(g_.uniform(-0.4, 0.4)))
    for k_ in range(5): put('water drop', B[1] + 0.4 + 0.6 * k_, -22, seed=k_, pan=float(g_.uniform(-0.3, 0.3)))
    # into the concrete (twice): a rush and a deep thud; inside, a low room tone and grit
    for td in (T_DIVE1, T_DIVE2):
        put('whoosh airy', td - 0.1, -13, seed=int(td * 10), maxlen=1.2, minlen=0.6); M.fx_(S.impact(0.5), td + 0.6, -19)
    noise(T_IN1 - 0.2, T_OUT1, 60, 380, -25, [0.6, 1.0, 1.0, 0.8]); noise(T_IN2 - 0.2, T_OUT2, 60, 380, -25, [0.6, 1.0, 1.0, 0.8])
    grind(T_IN1, T_OUT1 - 0.2, -29, 0.4); ticks(T_IN1 + 1.0, T_OUT1 - 0.5, 1.5, -27, 900, 2400)
    M.fx_(S.impact(0.7), B[2] + 1.6, -18)                                                           # "little white lumps": a beat
    put('whoosh airy', T_OUT1 - 0.15, -14, seed=77, maxlen=1.0, minlen=0.5)
    # the quicklime: the bucket sloshing, the pour, a violent hiss and bubbling, steam roaring
    put('water pour', T_PIT - 0.2, -24, seed=2, dur=1.0); put('water pour', T_POUR, -16, seed=4, dur=2.6)
    put('sizzle', T_STEAM - 0.1, -13, seed=0, dur=3.0); put('hiss', T_STEAM + 0.2, -16, seed=1, dur=2.5); put('steam', T_STEAM + 0.4, -17, seed=2, dur=3.0)
    for k_ in range(4): put('bubble', T_STEAM + 0.6 + 0.6 * k_, -21, seed=k_, pan=float(g_.uniform(-0.4, 0.4)))
    noise(T_STEAM, T_DIVE2, 2500, 9000, -24, [0.3, 1.0, 1.0, 0.7, 0.3])
    # in the crack: water trickling in, then glassy ticks speeding up as the crystals grow, a settle when it seals
    put('water pour', T_WATER, -18, seed=6, dur=2.4); put('water drop', T_WATER + 0.2, -19, seed=7); put('bubble', T_WATER + 1.2, -22, seed=6)
    ticks(T_CRYS, T_SEAL - 0.4, 4.0, -21, 2500, 6200); ticks(T_CRYS + 1.5, T_SEAL - 0.2, 9.0, -20, 3000, 7000)
    put('ice crack', T_CRYS + 0.2, -21, seed=1, dur=1.2); put('ice crack', T_CRYS + 1.6, -20, seed=3, dur=1.2)
    M.fx_(S.impact(1.0), T_SEAL, -14); put('glass', T_SEAL + 0.05, -24, seed=2, dur=0.8)
    # the test blocks: funnels trickling, drips plinking into both bowls; the left stops
    loop('water pour', T_OUT2 + 0.3, T_REV, -27, seed=11, step=3.0)
    t_ = T_BENCH
    while t_ < T_REV:
        if t_ < T_HEAL1 - 0.3 * (1 - (t_ - T_HEAL0) / max(T_HEAL1 - T_HEAL0, 0.1)) if t_ > T_HEAL0 else True: put('water drop', t_, -21, seed=int(t_ * 7), pan=-0.35)
        put('water drop', t_ + 0.21, -21, seed=int(t_ * 7) + 1, pan=0.35); t_ += 0.42
    M.fx_(S.impact(0.8), T_HEAL1, -16)                                                             # "the water stopped"
    # the Pantheon: thunder roll, a wide whoosh up, rain easing; back down at the end
    put('whoosh airy', T_REV, -13, seed=91, maxlen=2.4, minlen=1.2); M.fx_(S.impact(1.0), B[11] + 0.3, -15)
    noise(T_REV, B[12], 60, 300, -26, [0.5, 1.0, 1.0, 0.6]); put('bell', B[11] + 1.6, -27, seed=2)
    put('whoosh airy', B[12] - 0.2, -14, seed=95, maxlen=3.0, minlen=1.5)
    # whooshes on the other camera moves; fill the gaps between lines
    for t0, t1 in ((B[1] - 0.2, B[1] + 1.4), (T_IN1, T_IN1 + 0.9), (T_PIT, T_PIT + 0.9), (T_DIVE2 - 0.9, T_DIVE2 - 0.1), (T_IN2, T_IN2 + 0.7), (T_OUT2, T_BENCH + 0.8), (B[9] - 0.3, B[9] + 0.7)):
        dd = t1 - t0; put('whoosh airy', t0 + 0.05, -16 if dd < 1.6 else -20, seed=int(t0 * 10), maxlen=max(0.6, dd + 0.3), minlen=min(0.4, dd * 0.5), pan=float(g_.uniform(-0.4, 0.4)))
    for i_ in range(1, len(B)): put('water drop', B[i_] - 0.3, -23, seed=40 + i_, pan=float(g_.uniform(-0.5, 0.5)))
    for tq in (5.0, 47.6): M.fx_(S.whoosh(0.6, 500, 2600), tq, -17); put('thunder', tq, -23, seed=int(tq), dur=1.2)
    M.fx_(S.whoosh(0.7, 400, 2400), B[4] - 0.75, -15); put('sizzle', B[4] - 0.6, -22, seed=3, dur=0.8)
elif name == 'emu3d':
    # The Great Emu War as a cardboard cut-out play on a Broadway stage: a theatre crowd and pit orchestra, curtains, cut-outs knocking
    # into place on their tracks, emus squawking and pattering, machine-gun bursts, the jam (a cough and a boing), the bucking truck,
    # a tank rumble for the quote, the bow and applause; curtains close back to the start.
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'senses'))
    from sfxlib import Lib as _Lib
    from scipy.signal import resample_poly as _rs
    LB = _Lib(); g_ = np.random.default_rng(47); END = B[-1] + DUR[-1]
    def rec(words, seed=0, dur=None, off=0.0, **kw):
        c = LB.find(words, **kw)
        if not c: raise LookupError(words)
        e = c[seed % min(len(c), 4)] if words != 'whoosh airy' else LB.pick(words, seed=seed, **kw); x = LB.load(e)
        a0 = int(off * 48000); x = x[a0:] if a0 < len(x) - 4800 else x
        if dur: n = min(len(x), int(dur * 48000)); x = x[:n] * np.r_[np.ones(max(0, n - 1440)), np.linspace(1, 0, min(n, 1440))][:, None]
        return _rs(x, 147, 160, axis=0).T
    def put(words, t, db, seed=0, dur=None, pan=0.0, off=0.0, **kw):
        try: M.fx_(rec(words, seed, dur, off, **kw), t, db, pan)
        except LookupError as e_: print('no sound:', e_)
    def loop(words, t0, t1, db, seed=0, step=3.0, **kw):
        t = t0; k = 0
        while t < t1 - 0.05: put(words, t, db, seed=seed + k, dur=min(step + 0.15, t1 - t), **kw); t += step; k += 1
    LJ = json.load(open(os.path.join(os.path.dirname(sys.argv[2]), 'lines.json')))
    def wt(i, k):
        w = LJ[i].split(); ww = [len(x.strip('.,?!')) + 2.0 for x in w]
        a_, b_ = json.load(open(sys.argv[2]))['voice'][i]; return a_ + (b_ - a_) * sum(ww[:k]) / sum(ww)
    def noise(t0, t1, lo, hi, db, swell=None, pan=0.0, wob=0.0):
        n = int((t1 - t0) * SR)
        if n <= 0: return
        tt = np.arange(n) / SR; x = S.norm(S.bp(g_.standard_normal(n), lo, hi))
        if wob: x = x * (0.75 + 0.25 * np.sin(2 * np.pi * wob * tt))
        env = np.ones(n) if swell is None else np.interp(tt, np.linspace(0, tt[-1], len(swell)), swell)
        M.fx_(x * env * M.env(n, 0.05, 0.15), t0, db, pan)
    def grind(t0, t1, db, rough=1.0, swell=None):
        """wooden runners on sand: a low gritty scrape with grains crackling"""
        n = int((t1 - t0) * SR)
        if n <= 0: return
        tt = np.arange(n) / SR; x = S.bp(g_.standard_normal(n), 150, 1800) * (0.7 + 0.3 * np.sin(2 * np.pi * 1.3 * tt) ** 2)
        k = int(500 * rough * (t1 - t0)); pos = g_.integers(0, max(1, n - 300), k); clk = np.zeros(n); clk[pos] = g_.uniform(0.1, 1.0, k) ** 2
        x = S.norm(x) + np.convolve(clk, np.exp(-np.arange(160) / 14.0) * g_.standard_normal(160), 'same') * 0.9 * rough
        env = np.ones(n) if swell is None else np.interp(tt, np.linspace(0, tt[-1], len(swell)), swell)
        M.fx_(S.norm(x) * env * M.env(n, 0.08, 0.2), t0, db)
    def ticks(t0, t1, rate, db, f0=2400, f1=5200):
        t = t0
        while t < t1:
            n = int(0.04 * SR); tt = np.arange(n) / SR; f = float(g_.uniform(f0, f1))
            M.fx_(np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.008), t, db - float(g_.uniform(0, 6)), float(g_.uniform(-0.5, 0.5))); t += float(g_.exponential(1.0 / rate))
    FIRE1 = B[3] + 0.6; JAM = B[5] + 0.85; BOW = B[10] + 0.75
    M.music_drop = 13.0; M.lufs = -14.0; M.fx_under = 11.0; M.air = 0.0
    M.hype_score(bpm=112, key=55, db=-21, anchor=FIRE1, plan=[(0.0, B[2], 'light'), (B[2], B[3], 'build'), (B[3], B[4], 'full'), (B[4], B[5], 'light'),
                                                            (B[5], B[7], 'full'), (B[7], B[8], 'light'), (B[8], B[10], 'build'), (B[10], END, 'full')])
    loop('audience', 0.0, END, -31, step=6.0)
    put('applause', 0.0, -18, dur=2.6); put('curtain', 0.0, -17, dur=2.6)
    put('whoosh airy', 0.45, -18, seed=3, maxlen=1.2, minlen=0.6); put('wood knock', 1.68, -18, seed=2)
    # emus hop in and tramp the wheat: pattering feet, squawks, the wheat flats slapping down
    for k in range(8): put('footsteps', 0.3 + 0.42 * k, -24, seed=k, dur=1.6, pan=0.5)
    for t_ in (1.4, 3.0, 4.6, B[1] + 0.5, B[1] + 2.6): put('squawk', t_, -19, seed=int(t_ * 3), pan=float(g_.uniform(0.0, 0.7)))
    for k in range(3): put('wood knock', B[1] + 1.3 + 0.75 * k, -15, seed=k + 3, pan=-0.2 + 0.4 * k); put('cardboard', B[1] + 1.35 + 0.75 * k, -19, seed=k, dur=0.4)
    # the army slides in on its tracks
    for k in range(7):
        t0 = B[2] + 0.15 + 0.1 * k; put('wood slide', t0, -22, seed=k, dur=1.0, pan=-0.6); put('wood knock', t0 + 1.0, -19, seed=k + 6, pan=-0.6)
    put('drum roll', B[3] - 1.3, -19, seed=0, dur=1.9)
    # first shots; they split and run
    put('machine gun', FIRE1, -13, seed=0, dur=0.9, pan=-0.4); put('machine gun', FIRE1 + 0.15, -16, seed=1, dur=0.75, pan=-0.2)
    for k in range(8): put('paper', FIRE1 + 0.35 + 0.07 * k, -21, seed=k, dur=0.3, pan=0.4)
    put('footsteps', FIRE1 + 0.4, -18, seed=3, dur=1.4, pan=0.6); put('boing', FIRE1 + 0.6, -19, seed=0, pan=0.6); put('squawk', FIRE1 + 0.5, -17, seed=2, pan=0.7)
    # the dam: water, the bush sliding in, a thousand emus walking up and drinking
    put('wood slide', B[4] + 0.05, -21, seed=2, dur=1.0, pan=0.6); put('wood slide', B[4] + 0.2, -21, seed=3, dur=1.0, pan=-0.6)
    put('water drop', B[4] + 1.0, -22, seed=1); loop('footsteps', B[4] + 0.4, B[5] - 0.2, -24, seed=11, step=1.6)
    for k in range(4): put('water drop', B[4] + 2.6 + 0.45 * k, -24, seed=k + 3, pan=0.3)
    put('squawk', B[4] + 2.2, -21, seed=4, pan=0.4)
    # the jam: a short burst, a choke, a puff of smoke and a spring boinging out; they scatter
    put('machine gun', B[5] + 0.25, -13, seed=2, dur=0.55, pan=-0.5); put('gun click', JAM, -14, seed=0); put('wood knock', JAM + 0.05, -17, seed=9)
    put('pop', JAM + 0.08, -15, seed=2); put('boing', JAM + 0.15, -12, seed=1); put('steam', JAM + 0.1, -21, seed=0, dur=1.0)
    for k in range(12): put('paper', JAM + 0.35 + 0.05 * k, -22, seed=k, dur=0.25, pan=0.4)
    put('footsteps', JAM + 0.4, -17, seed=5, dur=1.2, pan=0.6)
    # the truck: an old engine, rattling and bucking, the gunner bouncing; the emus pull away
    put('engine', B[6] + 0.6, -17, seed=0, dur=5.0, pan=-0.3); put('rattle', B[6] + 0.8, -19, seed=0, dur=4.6)
    for k in range(9): put('wood knock', B[6] + 1.0 + 0.45 * k, -19, seed=k + 2, pan=-0.2 + 0.05 * k)
    for k in range(5): put('footsteps', B[6] + 0.35 + 0.3 * k, -21, seed=k + 7, dur=3.0, pan=0.3)
    put('squawk', B[6] + 2.0, -18, seed=6, pan=0.6); put('boing', B[6] + 3.1, -19, seed=2, pan=0.2)
    # they pull out: everyone slides off
    put('engine', B[7] + 0.1, -21, seed=1, dur=1.4, pan=-0.5)
    for k in range(7): put('wood slide', B[7] + 0.1 + 0.1 * k, -23, seed=k + 2, dur=0.9, pan=-0.7)
    # the quote: the emu tank rumbles in on its treads
    put('wood slide', B[8] + 0.05, -20, seed=5, dur=0.9, pan=-0.3); put('tank', B[8] + 0.25, -15, seed=0, dur=1.6, pan=0.3)
    put('rumble', B[8] + 0.3, -18, seed=0, dur=1.4); M.fx_(S.impact(0.9), B[8] + 1.5, -16); put('cardboard', B[8] + 1.4, -19, seed=7, dur=0.4)
    # another month: back in, firing, dodging; the farmer and his bounty money
    for k in range(4): put('wood slide', B[9] + 0.25 + 0.15 * k, -22, seed=k + 8, dur=0.9, pan=-0.6)
    put('machine gun', B[9] + 1.6, -15, seed=3, dur=0.8, pan=-0.5)
    for k in range(6): put('boing', B[9] + 1.9 + 0.1 * k, -21, seed=k % 3, pan=0.3)
    put('wood slide', B[9] + 3.3, -20, seed=12, dur=1.0, pan=0.6); put('coins', B[9] + 4.3, -16, seed=0, dur=1.0, pan=0.6)
    put('squawk', B[9] + 2.3, -16, seed=4, pan=0.4); put('footsteps', B[9] + 2.4, -18, seed=5, dur=0.9, pan=0.5); put('wood knock', B[9] + 2.85, -18, seed=6, pan=0.2)   # fill the breath between the two sentences
    # the bow
    M.fx_(S.impact(1.0), B[10] + 0.05, -14); put('cymbal', B[10] + 0.05, -16, seed=2, dur=1.4)
    put('applause', BOW - 0.2, -15, seed=3, dur=END - BOW + 0.2); put('crowd cheer', BOW, -20, seed=6, dur=2.5)
    put('curtain', B[11] + 0.9, -18, seed=1, dur=END - B[11] - 0.9)
    # fill the quiet spots: after the scatter, after the quote, a drum roll into the payoff, the crowd after it, the last of the curtain
    put('squawk', JAM + 1.3, -18, seed=8, pan=0.7); M.fx_(S.whoosh(0.5, 500, 2600), JAM + 1.4, -18)
    put('wood knock', B[9] - 0.45, -18, seed=11); put('rumble', B[9] - 0.5, -22, seed=2, dur=0.7)
    put('drum roll', B[10] - 0.75, -10, seed=1, dur=0.75); noise(B[10] - 0.8, B[10], 1200, 6000, -12, [0.5, 0.8, 1.0], wob=22.0)
    noise(B[10] + 1.0, B[11] + 0.2, 300, 3500, -13, [0.7, 1.0, 1.0, 0.8], wob=7.0); noise(END - 0.9, END, 200, 3000, -14, [1.0, 0.9, 0.6], wob=7.0)
    put('crowd cheer', B[10] + 1.0, -12, seed=7, dur=1.6); put('applause', END - 1.2, -12, seed=5, dur=1.2)
    # whooshes on the camera moves
    for t0, t1 in ((0.0, 3.4), (3.4, B[1]), (B[2] - 0.3, B[2] + 1.4), (B[3] - 0.2, B[3] + 0.5), (B[4] - 0.1, B[4] + 0.8), (B[5] - 0.2, B[5] + 0.6),
                   (B[6] - 0.1, B[6] + 1.0), (B[8] - 0.1, B[8] + 1.0), (B[9] - 0.2, B[9] + 0.9), (B[10] - 0.3, B[10] + 0.6), (B[11] + 0.8, END)):
        dd = t1 - t0; put('whoosh airy', t0 + 0.05, -18 if dd < 1.6 else -22, seed=int(t0 * 10), maxlen=max(0.6, dd + 0.3), minlen=min(0.4, dd * 0.5), pan=float(g_.uniform(-0.4, 0.4)))
elif name == 'peig3d':
    # Lake Peigneur as a cardboard cut-out play: the theatre, the salt mine (picks, hum of work lights), the rig drilling up top, the bit
    # punching through the ceiling, the rig creaking over and splashing down, water pouring in, the mine bell, the cage on its chain, the
    # whirlpool roar swallowing barges, the lake bed caving in, the canal's waterfall, barges popping up like corks, the cheer, the bow.
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'senses'))
    from sfxlib import Lib as _Lib
    from scipy.signal import resample_poly as _rs
    LB = _Lib(); g_ = np.random.default_rng(47); END = B[-1] + DUR[-1]
    def rec(words, seed=0, dur=None, off=0.0, **kw):
        c = LB.find(words, **kw)
        if not c: raise LookupError(words)
        e = c[seed % min(len(c), 4)] if words != 'whoosh airy' else LB.pick(words, seed=seed, **kw); x = LB.load(e)
        a0 = int(off * 48000); x = x[a0:] if a0 < len(x) - 4800 else x
        if dur: n = min(len(x), int(dur * 48000)); x = x[:n] * np.r_[np.ones(max(0, n - 1440)), np.linspace(1, 0, min(n, 1440))][:, None]
        return _rs(x, 147, 160, axis=0).T
    def put(words, t, db, seed=0, dur=None, pan=0.0, off=0.0, **kw):
        try: M.fx_(rec(words, seed, dur, off, **kw), t, db, pan)
        except LookupError as e_: print('no sound:', e_)
    def loop(words, t0, t1, db, seed=0, step=3.0, **kw):
        t = t0; k = 0
        while t < t1 - 0.05: put(words, t, db, seed=seed + k, dur=min(step + 0.15, t1 - t), **kw); t += step; k += 1
    LJ = json.load(open(os.path.join(os.path.dirname(sys.argv[2]), 'lines.json')))
    def wt(i, k):
        w = LJ[i].split(); ww = [len(x.strip('.,?!')) + 2.0 for x in w]
        a_, b_ = json.load(open(sys.argv[2]))['voice'][i]; return a_ + (b_ - a_) * sum(ww[:k]) / sum(ww)
    def noise(t0, t1, lo, hi, db, swell=None, pan=0.0, wob=0.0):
        n = int((t1 - t0) * SR)
        if n <= 0: return
        tt = np.arange(n) / SR; x = S.norm(S.bp(g_.standard_normal(n), lo, hi))
        if wob: x = x * (0.75 + 0.25 * np.sin(2 * np.pi * wob * tt))
        env = np.ones(n) if swell is None else np.interp(tt, np.linspace(0, tt[-1], len(swell)), swell)
        M.fx_(x * env * M.env(n, 0.05, 0.15), t0, db, pan)
    def grind(t0, t1, db, rough=1.0, swell=None):
        """wooden runners on sand: a low gritty scrape with grains crackling"""
        n = int((t1 - t0) * SR)
        if n <= 0: return
        tt = np.arange(n) / SR; x = S.bp(g_.standard_normal(n), 150, 1800) * (0.7 + 0.3 * np.sin(2 * np.pi * 1.3 * tt) ** 2)
        k = int(500 * rough * (t1 - t0)); pos = g_.integers(0, max(1, n - 300), k); clk = np.zeros(n); clk[pos] = g_.uniform(0.1, 1.0, k) ** 2
        x = S.norm(x) + np.convolve(clk, np.exp(-np.arange(160) / 14.0) * g_.standard_normal(160), 'same') * 0.9 * rough
        env = np.ones(n) if swell is None else np.interp(tt, np.linspace(0, tt[-1], len(swell)), swell)
        M.fx_(S.norm(x) * env * M.env(n, 0.08, 0.2), t0, db)
    def ticks(t0, t1, rate, db, f0=2400, f1=5200):
        t = t0
        while t < t1:
            n = int(0.04 * SR); tt = np.arange(n) / SR; f = float(g_.uniform(f0, f1))
            M.fx_(np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.008), t, db - float(g_.uniform(0, 6)), float(g_.uniform(-0.5, 0.5))); t += float(g_.exponential(1.0 / rate))
    PUNCH = B[3] + 1.0; TIP = B[3] + 2.6; JUMP = B[4] + 0.5; ROLL = B[4] + 1.6; POUR = B[5] + 0.15; RUN = B[5] + 0.9; LIFT0, LIFT1 = B[5] + 2.9, B[6] + 1.0
    SWIRL = B[6] + 0.3; GONE = B[7] + 0.8; DROP = B[7] + 0.95; CANAL_IN = B[8] + 0.5; FALLS = B[8] + 1.5; REFILL0 = B[9] + 0.05
    POP = [B[9] + 1.5, B[9] + 1.8, B[9] + 2.1, B[9] + 2.45]; CHEER = B[10] + 0.1; FLIP = B[10] + 2.75; BOWT = B[11] + 0.7
    SW = [B[6] + 3.0, B[6] + 3.6, B[6] + 4.1, B[6] + 4.4, B[6] + 4.7, B[6] + 5.0, B[6] + 5.5]
    M.music_drop = 13.0; M.lufs = -14.0; M.fx_under = 11.0; M.air = 0.0
    M.hype_score(bpm=104, key=52, db=-21, anchor=PUNCH, plan=[(0.0, B[2], 'light'), (B[2], B[3], 'build'), (B[3], B[5], 'full'), (B[5], B[6], 'build'),
                                                            (B[6], B[7], 'full'), (B[7], B[8], 'light'), (B[8], B[10], 'full'), (B[10], END, 'full')])
    loop('audience', 0.0, END, -31, step=6.0)
    put('applause', 0.0, -18, dur=2.6); put('curtain', 0.0, -17, dur=2.6)
    # the mine: picks on salt, the hum of the work lights
    for k in range(9): put('rock', 0.9 + 0.5 * k, -21, seed=k, dur=0.4, pan=-0.3 + 0.08 * k)
    noise(0.0, B[2], 60, 220, -24, [0.6, 1.0, 1.0, 0.8], wob=1.5)
    # up top: the rig's engine, the drill turning, the lake lapping, the tug
    put('engine', B[1] - 0.2, -20, seed=2, dur=PUNCH - B[1] + 0.4, pan=0.2); put('machine', B[1] + 0.2, -22, seed=3, dur=PUNCH - B[1], pan=0.1)
    loop('river', B[1] - 0.3, B[6], -27, seed=4, step=4.0); put('horn', B[1] + 2.4, -22, seed=5, dur=0.9, pan=0.6)
    # the math card pops up with a boing
    put('pop', B[2] + 0.9, -17, seed=1); put('boing', B[2] + 0.95, -16, seed=0); put('wood knock', B[3] + 0.3, -20, seed=2)
    put('drum roll', PUNCH - 1.3, -17, seed=0, dur=1.3)
    # the drill punches through: a crack, rock falling, the engine stops; the rig leans with a groan
    M.fx_(S.impact(1.0), PUNCH, -13); put('crack', PUNCH, -14, seed=2); put('rock', PUNCH + 0.1, -16, seed=11, dur=1.2); put('rumble', PUNCH, -18, seed=1, dur=1.5)
    put('metal groan', TIP, -15, seed=1, dur=1.6, pan=0.3); put('creak', TIP + 0.5, -18, seed=2, dur=1.2)
    # the crew jumps to the skiff, it roars off; the rig rolls over and splashes down
    for k in range(2): put('boing', JUMP + 0.25 * k + 0.45, -19, seed=k + 1, pan=0.4); put('wood knock', JUMP + 0.25 * k + 0.55, -18, seed=k + 4, pan=0.4)
    put('motor', JUMP + 1.0, -17, seed=1, dur=1.8, pan=0.6)
    put('metal groan', ROLL, -13, seed=3, dur=1.4); M.fx_(S.whoosh(1.0, 300, 2400), ROLL + 0.2, -16); put('splash', ROLL + 1.05, -12, seed=1, dur=1.2)
    put('water pour', ROLL + 1.1, -18, seed=2, dur=1.4); put('bubbles', ROLL + 1.6, -19, seed=0, dur=1.0)
    # down in the mine: water pours in, the bell rings, boots splash, the cage clanks up on its chain
    put('water pour', POUR, -14, seed=4, dur=B[6] + 1.0 - POUR); put('waterfall', POUR + 0.5, -20, seed=0, dur=B[6] + 1.5 - POUR)
    put('bell', POUR + 0.4, -16, seed=3, dur=1.6); put('alarm', POUR + 0.6, -22, seed=1, dur=2.4, pan=-0.3)
    for k in range(4): put('footsteps', RUN + 0.25 * k, -19, seed=k + 2, dur=1.4, pan=-0.4)
    for k in range(5): put('splash', RUN + 0.3 + 0.3 * k, -22, seed=k + 3, dur=0.35, pan=-0.3)
    put('chain', LIFT0 - 0.1, -16, seed=0, dur=1.0, pan=-0.6); put('motor', LIFT0, -18, seed=2, dur=LIFT1 - LIFT0, pan=-0.5); put('chain', LIFT1 - 0.2, -18, seed=1, dur=0.8, pan=-0.5)
    # the whirlpool: a rising roar and swirl; each thing it takes goes round with a whoosh and down with a gulp
    noise(SWIRL, GONE, 80, 900, -14, [0.2, 0.7, 1.0, 1.0, 1.0, 0.6], wob=0.9); put('wind', SWIRL + 0.4, -18, seed=1, dur=GONE - SWIRL - 0.4)
    put('waterfall', SWIRL + 0.6, -17, seed=1, dur=GONE - SWIRL - 0.6)
    for k, t0 in enumerate(SW):
        M.fx_(S.whoosh(1.2, 400, 3000), t0 + 0.2, -19, (k % 3 - 1) * 0.4); put('bubbles', t0 + 1.4, -18, seed=k + 2, dur=0.5)
    put('metal groan', SW[0] + 0.4, -18, seed=5, dur=1.2); put('horn', SW[1] + 0.3, -18, seed=7, dur=0.8, pan=0.4)
    # the lake is gone; the bed caves in
    M.fx_(S.impact(1.2), DROP + 0.45, -11); put('collapse', DROP + 0.4, -14, seed=0, dur=1.6); put('earthquake', DROP + 0.3, -16, seed=0, dur=1.8); put('wood knock', DROP + 0.5, -15, seed=7)
    # the canal runs backward: the waterfall roars
    put('river', CANAL_IN, -18, seed=8, dur=2.0, pan=0.6); put('waterfall', FALLS - 0.1, -12, seed=0, dur=REFILL0 + 1.0 - FALLS); put('water pour', FALLS, -16, seed=6, dur=REFILL0 + 0.8 - FALLS)
    noise(FALLS, REFILL0 + 1.0, 100, 2400, -15, [0.4, 1.0, 1.0, 1.0, 0.7], wob=3.0)
    # it refills; barges pop up like corks
    put('bubbles', REFILL0 + 0.2, -15, seed=3, dur=1.2); put('water pour', REFILL0, -18, seed=8, dur=1.4)
    for k, t0 in enumerate(POP): put('cork', t0 + 0.05, -12, seed=k); put('boing', t0 + 0.12, -17, seed=k % 3); put('splash', t0 + 0.35, -20, seed=k + 5, dur=0.6)
    # everyone got out: a cheer on the bank; the sign flips 10 to 200
    M.fx_(S.impact(0.9), B[10] + 0.05, -15); put('cymbal', B[10] + 0.05, -17, seed=2, dur=1.4); put('crowd cheer', CHEER + 0.1, -15, seed=6, dur=2.6)
    put('wood knock', CHEER + 0.5, -16, seed=8); put('pop', CHEER + 0.55, -18, seed=3); put('paper', FLIP, -14, seed=2, dur=0.5); put('boing', FLIP + 0.1, -16, seed=1)
    # the bow
    put('applause', BOWT - 0.2, -15, seed=3, dur=END - BOWT + 0.2); put('crowd cheer', BOWT, -20, seed=6, dur=2.5)
    put('curtain', B[11] + 0.9, -18, seed=1, dur=END - B[11] - 0.9)
    # fill the breaths between lines (quiet-spot check) and the long stretch while the drill heads down
    put('drill', B[2] + 1.1, -16, seed=1, dur=PUNCH - B[2] - 1.2, pan=0.2); ticks(B[2] + 1.0, PUNCH - 0.2, 6.0, -24)
    put('rock', B[1] - 0.35, -13, seed=3, dur=0.5); noise(B[1] - 0.45, B[1] + 0.1, 300, 3000, -14, [0.5, 1.0, 0.6], wob=6.0)
    put('wood knock', B[2] - 0.35, -14, seed=5); noise(B[2] - 0.45, B[2] + 0.1, 400, 4000, -14, [0.5, 1.0, 0.6], wob=8.0)
    put('drum roll', B[3] - 0.5, -12, seed=1, dur=0.6); noise(B[3] - 0.5, B[3] + 0.1, 1200, 6000, -13, [0.5, 0.9, 1.0], wob=22.0)
    put('chain', B[6] - 0.4, -13, seed=2, dur=0.6, pan=-0.5); noise(B[6] - 0.45, B[6] + 0.1, 200, 2400, -13, [0.6, 1.0, 0.7], wob=5.0)
    put('bubbles', B[7] - 0.45, -12, seed=4, dur=0.6); noise(B[7] - 0.45, B[7] + 0.1, 150, 1800, -12, [0.8, 1.0, 0.8], wob=3.0)
    put('pop', B[11] - 0.5, -13, seed=4); noise(B[11] - 0.6, B[11] + 0.2, 300, 3500, -12, [0.6, 1.0, 0.8], wob=7.0); put('crowd cheer', B[11] - 0.5, -14, seed=8, dur=1.2)
    # camera moves
    for t0, t1 in ((0.0, 3.0), (B[1] - 0.3, B[1] + 1.2), (B[2] - 0.2, B[2] + 0.8), (PUNCH - 0.5, PUNCH + 0.2), (TIP - 0.6, TIP + 0.4), (B[5] - 0.3, B[5] + 0.8),
                   (B[5] + 2.4, B[5] + 3.4), (B[6] + 0.9, B[6] + 2.0), (B[7] - 0.2, B[7] + 0.7), (B[8] + 0.7, B[8] + 1.6), (B[9] - 0.1, B[9] + 1.0),
                   (B[10] - 0.3, B[10] + 0.8), (B[11] + 0.2, B[11] + 1.6), (B[11] + 1.6, END)):
        dd = t1 - t0; put('whoosh airy', t0 + 0.05, -18 if dd < 1.6 else -22, seed=int(t0 * 10), maxlen=max(0.6, dd + 0.3), minlen=min(0.4, dd * 0.5), pan=float(g_.uniform(-0.4, 0.4)))
elif name == 'halifax3d':
    # The Halifax Explosion as a cardboard cut-out play: the theatre, gulls and the harbour, the dispatcher's telegraph, the clock, two ship
    # horns and the bump, fire, oars and shouting, the sailor's boots, No. 10 rolling in and braking, the warning down the wire, the blast
    # (boom, glass, debris, the wave), fire and a tolling bell for the loss, the blizzard and the relief train, the tree, the marquee.
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'senses'))
    from sfxlib import Lib as _Lib
    from scipy.signal import resample_poly as _rs
    LB = _Lib(); g_ = np.random.default_rng(53); END = B[-1] + DUR[-1]
    def rec(words, seed=0, dur=None, off=0.0, **kw):
        c = LB.find(words, **kw)
        if not c: raise LookupError(words)
        e = c[seed % min(len(c), 4)] if words != 'whoosh airy' else LB.pick(words, seed=seed, **kw); x = LB.load(e)
        a0 = int(off * 48000); x = x[a0:] if a0 < len(x) - 4800 else x
        if dur: n = min(len(x), int(dur * 48000)); x = x[:n] * np.r_[np.ones(max(0, n - 1440)), np.linspace(1, 0, min(n, 1440))][:, None]
        return _rs(x, 147, 160, axis=0).T
    def put(words, t, db, seed=0, dur=None, pan=0.0, off=0.0, **kw):
        try: M.fx_(rec(words, seed, dur, off, **kw), t, db, pan)
        except LookupError as e_: print('no sound:', e_)
    def loop(words, t0, t1, db, seed=0, step=3.0, **kw):
        t = t0; k = 0
        while t < t1 - 0.05: put(words, t, db, seed=seed + k, dur=min(step + 0.15, t1 - t), **kw); t += step; k += 1
    def noise(t0, t1, lo, hi, db, swell=None, pan=0.0, wob=0.0):
        n = int((t1 - t0) * SR)
        if n <= 0: return
        tt = np.arange(n) / SR; x = S.norm(S.bp(g_.standard_normal(n), lo, hi))
        if wob: x = x * (0.75 + 0.25 * np.sin(2 * np.pi * wob * tt))
        env_ = np.ones(n) if swell is None else np.interp(tt, np.linspace(0, tt[-1], len(swell)), swell)
        M.fx_(x * env_ * M.env(n, 0.05, 0.15), t0, db, pan)
    def ticks(t0, t1, rate, db, f0=2400, f1=5200):
        t = t0
        while t < t1:
            n = int(0.04 * SR); tt = np.arange(n) / SR; f = float(g_.uniform(f0, f1))
            M.fx_(np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.008), t, db - float(g_.uniform(0, 6)), float(g_.uniform(-0.5, 0.5))); t += float(g_.exponential(1.0 / rate))
    def morse(t0, t1, db, pan=0.0, f=780):
        """a sounder's beeps: dots and dashes with letter gaps"""
        t = t0
        while t < t1:
            d = 0.06 if g_.random() < 0.6 else 0.18; n = int(d * SR); tt = np.arange(n) / SR
            M.fx_(np.sin(2 * np.pi * f * tt) * M.env(n, 0.004, 0.01), t, db, pan); t += d + (0.06 if g_.random() < 0.75 else 0.2)
    BUMP = B[1] + 1.55; PANEL = B[1] + 3.15; FIRE = B[2] + 0.3; BOAT0 = B[2] + 0.85; BLOW = B[2] + 1.85; FOLK0 = B[2] + 1.6; HUH = B[3] + 0.25
    DRIFT0, DRIFT1 = B[3] + 1.3, B[3] + 3.2; PFIRE = B[3] + 3.05; SAIL0, SAIL1 = B[4] - 0.25, B[4] + 0.9; CGO, CBACK, CHOME = B[4] + 1.3, B[4] + 3.4, B[5] + 0.45
    TRAIN0 = B[4] + 1.2; TAP0, TAP1 = B[5] + 0.85, B[5] + 3.6; DOTS0 = B[5] + 1.3; SEMA = DOTS0 + (1.6 + 2.3) / 4.0; BRAKE = SEMA + 0.08; STOPT = BRAKE + 0.8
    C904 = B[6] + 0.45; BLAST = B[6] + 1.75; ROCKT = B[8] + 0.5; DOTS1 = B[8] + 1.6; SNOW0, SNOW1 = B[9] + 0.6, B[10] + 0.5; HUD0 = B[9] + 1.9; REL0 = B[9] + 3.5
    REBUILD = B[10] + 0.45; FOLK2 = B[10] + 1.9; TREE0, TREE1 = B[10] + 1.55, B[10] + 2.6; LIGHTS = B[10] + 3.7; TAGT = B[10] + 4.35
    SIGN0, SIGN1 = B[11] + 0.3, B[11] + 1.25; LIT0 = B[11] + 2.62
    M.music_drop = 13.0; M.lufs = -14.0; M.fx_under = 11.0; M.air = 0.0
    M.hype_score(bpm=96, key=50, db=-22, anchor=BLAST, plan=[(0.0, B[2], 'light'), (B[2], B[4], 'full'), (B[4], B[5], 'light'), (B[5], BLAST - 0.02, 'build'),
                                                            (BLAST - 0.02, B[8], 'stop'), (B[8], REL0, 'light'), (REL0, B[10], 'build'), (B[10], END, 'full')])
    loop('audience', 0.0, END, -31, step=6.0)
    put('applause', 0.0, -18, dur=2.6); put('curtain', 0.0, -17, dur=2.6)
    # the harbour: gulls, water, two steam whistles; the telegraph sounder clicking in the station; the calendar page
    loop('water', 0.0, BLAST, -27, seed=3, step=4.0); put('seagull', 0.4, -21, seed=0, dur=2.5, pan=0.5); put('seagull', 6.0, -23, seed=1, dur=2.0, pan=-0.4)
    morse(0.3, CGO, -25, -0.3); put('paper', B[0] + 2.9, -15, seed=1, dur=0.6)
    put('ship horn', B[1] + 0.2, -19, seed=0, dur=1.2, pan=0.5); put('ship horn', B[1] + 0.9, -20, seed=1, dur=1.0, pan=-0.5)
    # the bump; the hull door falls open on the TNT
    M.fx_(S.impact(0.9), BUMP, -14); put('metal', BUMP, -14, seed=1, dur=1.2); put('creak', BUMP + 0.3, -18, seed=2, dur=1.0)
    put('metal', PANEL + 0.3, -15, seed=3, dur=0.6); M.fx_(S.impact(0.7), PANEL + 0.35, -16); put('cymbal', PANEL + 0.35, -21, seed=1, dur=1.2)
    # fire on board; the crew rows off shouting; people watch
    put('fire', FIRE, -19, seed=0, dur=BLAST - FIRE); put('crackle', FIRE + 0.4, -21, seed=1, dur=BLAST - FIRE - 0.4); M.fx_(S.whoosh(0.8, 200, 2000), FIRE, -15)
    loop('oars', BOAT0 + 0.2, B[3] + 2.8, -19, seed=0, step=1.6, pan=-0.4); put('splash', BOAT0, -17, seed=2, dur=0.6, pan=-0.3)
    put('yell', BLOW - 0.1, -16, seed=0, dur=1.6, pan=-0.4); put('pop', BLOW, -18, seed=1)
    put('pop', HUH, -16, seed=2); put('boing', HUH + 0.05, -18, seed=1); put('crowd gasp', B[3] - 0.1, -22, seed=1, dur=2.0)
    put('creak', DRIFT0 + 0.3, -18, seed=4, dur=1.5); put('wood', DRIFT1 - 0.1, -14, seed=2, dur=0.6); M.fx_(S.whoosh(0.7, 200, 1800), PFIRE, -16)
    # the sailor runs up: RUN!; Coleman starts out and comes back
    for k in range(4): put('footsteps', SAIL0 + 0.28 * k, -19, seed=k + 2, dur=0.4, pan=-0.1 * k)
    put('pop', SAIL1, -15, seed=3); put('footsteps', CGO, -20, seed=7, dur=0.9, pan=-0.3); put('footsteps', CBACK, -21, seed=8, dur=0.9, pan=-0.3)
    # No. 10 rolls in: chuffing, a whistle; the warning goes out on the key and down the wire; the signal drops; the brakes squeal
    put('train', TRAIN0, -20, seed=0, dur=STOPT - TRAIN0, pan=0.5); put('train whistle', TRAIN0 + 0.7, -19, seed=0, dur=1.4, pan=0.6)
    put('bell', B[4] + 2.3, -17, seed=7, dur=0.9, pan=0.6); put('steam', B[4] + 2.9, -18, seed=5, dur=0.8, pan=0.6); M.fx_(S.whoosh(0.7, 300, 2500), B[4] + 1.85, -17)
    morse(TAP0, TAP1, -15, -0.2, 820); morse(DOTS0, SEMA, -21, 0.4, 990)
    put('metal', SEMA, -15, seed=5, dur=0.4, pan=0.3); put('bell', SEMA + 0.05, -19, seed=2, dur=0.8, pan=0.3)
    put('brake', BRAKE, -14, seed=0, dur=STOPT - BRAKE + 0.3, pan=0.4); put('steam', STOPT, -17, seed=1, dur=1.4, pan=0.4)
    # 'Goodbye, boys.' then the clock: ticking to 9:04
    put('clock', B[5] + 3.9, -16, seed=0, dur=BLAST - B[5] - 3.9); ticks(B[5] + 4.0, BLAST - 0.1, 2.0, -18, 1800, 2600); put('bell', C904, -15, seed=4, dur=1.0)
    noise(B[6] + 0.5, BLAST, 60, 600, -19, [0.2, 0.5, 1.0], wob=2.0)
    # the blast: boom, the glass, the wood coming down, debris raining, the wave, the long rumble
    M.fx_(S.impact(1.6), BLAST, -5); put('explosion', BLAST, -7, seed=0, dur=3.0); put('boom', BLAST + 0.02, -10, seed=1, dur=2.4)
    put('glass shatter', BLAST + 0.12, -13, seed=0, dur=1.2); put('glass', BLAST + 0.3, -16, seed=2, dur=1.0, pan=0.4)
    put('collapse', BLAST + 0.25, -13, seed=0, dur=1.8); put('debris', BLAST + 0.5, -15, seed=1, dur=2.2); put('wave', BLAST + 0.4, -15, seed=0, dur=2.4)
    put('rumble', BLAST + 0.1, -13, seed=0, dur=B[7] + 2.2 - BLAST); put('thunder', BLAST + 0.8, -18, seed=1, dur=2.5)
    # the loss: fire burning low, wind, a bell tolling
    put('fire', B[7] - 0.2, -21, seed=2, dur=B[9] - B[7] + 0.4); put('wind', B[7], -23, seed=1, dur=B[8] - B[7] + 0.4)
    for k in range(4): put('bell', B[7] + 0.3 + 1.15 * k, -21, seed=6, dur=1.3)
    # down the line: the train at Rockingham hissing, the warning carrying on
    put('steam', B[8] + 0.1, -19, seed=3, dur=1.6, pan=0.5); put('pop', ROCKT, -17, seed=4); put('wood', ROCKT + 0.05, -18, seed=5, dur=0.4); morse(DOTS1, DOTS1 + 1.4, -20, 0.5, 990)
    # the blizzard and the relief train from Boston
    put('blizzard', SNOW0, -16, seed=0, dur=SNOW1 - SNOW0 + 0.8); put('wind', SNOW0 + 0.2, -19, seed=3, dur=SNOW1 - SNOW0 + 0.6)
    # no homes: the townsfolk come up shivering in the snow, a cold howl over the wreck
    for k in range(3): put('pop', HUD0 + 0.18 * k, -17, seed=6 + k, pan=(-0.5, 0.1, 0.5)[k])
    put('wind', HUD0 - 0.2, -14, seed=6, dur=REL0 - HUD0 + 0.4); noise(HUD0, REL0 + 0.3, 400, 5000, -18, [0.5, 1.0, 0.8, 1.0, 0.6], wob=2.5); put('crowd', HUD0 + 0.4, -22, seed=2, dur=1.8)
    put('train', REL0 + 0.6, -16, seed=1, dur=B[10] + 1.0 - REL0); put('train whistle', REL0 + 1.4, -16, seed=1, dur=1.6); noise(REL0 + 1.0, B[10] + 0.8, 1500, 9000, -21, [0.4, 1.0, 1.0, 0.6], wob=4.0)
    # the tree: bells, a twinkle as the lights come on, the town cheering, the tag
    put('sleigh bells', TREE0, -18, seed=0, dur=3.0); M.fx_(S.whoosh(1.0, 150, 1500), TREE0, -16); put('magic', LIGHTS - 0.05, -15, seed=1, dur=1.4)
    for j, m in enumerate((84, 88, 91, 96)): M.fx_(S.bell(m, 0.8, dec=0.3), LIGHTS + j * 0.06, -15)
    put('crowd cheer', FOLK2, -18, seed=6, dur=2.4); put('pop', TAGT, -16, seed=5); put('paper', TAGT + 0.1, -18, seed=2, dur=0.4)
    # the marquee: drops on its chains, lands with a thump, the bulbs click on letter by letter, the crowd applauds
    put('chain', SIGN0, -15, seed=0, dur=SIGN1 - SIGN0 + 0.4); M.fx_(S.whoosh(0.9, 200, 2200), SIGN0, -16); M.fx_(S.impact(0.9), SIGN1 - 0.3, -13)
    for k in range(9): put('light switch', LIT0 + 0.105 * k, -16, seed=k)
    put('electric', LIT0 + 0.2, -24, seed=1, dur=END - LIT0 - 0.2); put('cymbal', LIT0 + 1.0, -17, seed=2, dur=1.6); put('applause', LIT0 + 0.9, -16, seed=3, dur=END - LIT0 - 0.9)
    # fill the breaths between lines
    put('seagull', B[1] - 0.5, -16, seed=2, dur=0.8, pan=0.4); noise(B[1] - 0.45, B[1] + 0.1, 300, 3000, -15, [0.5, 1.0, 0.6], wob=6.0)
    put('wood', B[3] - 0.45, -15, seed=6, dur=0.5); noise(B[3] - 0.5, B[3] + 0.1, 400, 4000, -14, [0.5, 1.0, 0.6], wob=8.0)
    put('crackle', B[4] - 0.5, -14, seed=3, dur=0.7); put('click', B[5] - 0.4, -13, seed=1); noise(B[5] - 0.45, B[5] + 0.1, 600, 5000, -14, [0.5, 1.0, 0.6], wob=10.0)
    put('steam', B[9] - 0.5, -14, seed=4, dur=0.7); put('pop', B[11] - 0.45, -13, seed=4); noise(B[11] - 0.55, B[11] + 0.2, 300, 3500, -12, [0.6, 1.0, 0.8], wob=7.0)
    # more fill for the quiet spots the check found (pauses between lines, the stop in the music after the blast, the tail)
    put('train whistle', B[5] - 0.65, -13, seed=2, dur=0.8, pan=0.5); morse(B[5] - 0.6, B[5] + 0.1, -14, -0.2, 820)
    put('clock', B[5] + 3.9, -11, seed=1, dur=B[6] + 0.3 - B[5] - 3.9); noise(B[6] - 0.9, B[6] + 0.2, 80, 900, -12, [0.3, 0.8, 1.0, 0.6], wob=1.2)
    put('crackle', B[7] - 0.6, -11, seed=4, dur=1.0); put('debris', B[7] - 0.5, -13, seed=3, dur=0.9)
    put('bell', B[8] - 0.7, -12, seed=6, dur=1.0); noise(B[8] - 0.7, B[8] + 0.2, 200, 1600, -13, [0.4, 1.0, 0.6], wob=0.8)
    put('wind', B[9] - 0.6, -11, seed=5, dur=1.0); noise(B[9] - 0.6, B[9] + 0.2, 800, 7000, -13, [0.3, 1.0, 0.8], wob=3.0)
    put('train whistle', B[10] - 0.6, -12, seed=3, dur=0.9, pan=0.6); noise(B[10] - 0.6, B[10] + 0.2, 1000, 8000, -13, [0.5, 1.0, 0.7], wob=4.0)
    put('sleigh bells', B[10] + 0.95, -12, seed=2, dur=1.0); M.fx_(S.whoosh(0.8, 300, 3000), B[10] + 1.05, -13)
    put('crowd cheer', B[11] - 0.75, -12, seed=7, dur=1.0); put('sleigh bells', B[11] - 0.7, -14, seed=3, dur=0.9)
    put('crowd cheer', LIT0 + 1.2, -12, seed=8, dur=END - LIT0 - 1.2); put('applause', LIT0 + 1.6, -11, seed=5, dur=END - LIT0 - 1.6)
    ticks(B[6] - 0.9, B[6] + 0.1, 4.0, -10, 1800, 2600); noise(B[6] - 0.85, B[6] + 0.15, 60, 500, -9, [0.5, 1.0, 1.0, 0.6], wob=1.0)
    noise(B[7] - 0.5, B[7] + 0.25, 50, 700, -9, [0.8, 1.0, 1.0, 0.7], wob=0.7)
    noise(B[11] - 0.8, B[11] + 0.1, 400, 5000, -10, [0.4, 1.0, 1.0, 0.6], wob=9.0); put('cymbal', B[11] - 0.75, -13, seed=4, dur=0.9)
    noise(END - 1.6, END, 500, 7000, -10, [0.6, 1.0, 1.0, 0.9], wob=11.0)
    # camera moves
    for t0, t1 in ((0.0, 2.5), (B[1] - 0.3, B[1] + 0.6), (PANEL - 0.9, PANEL - 0.35), (B[2] + 0.75, B[2] + 1.6), (B[3] + 0.05, B[3] + 0.75), (B[4] - 0.25, B[4] + 0.4),
                   (B[4] + 1.75, B[4] + 2.6), (B[4] + 4.0, B[5] + 0.35), (DOTS0 + 0.25, DOTS0 + 1.0), (STOPT + 0.25, B[5] + 4.15), (B[8] - 0.2, B[8] + 0.7),
                   (B[9] + 0.1, B[9] + 0.9), (B[9] + 3.3, REL0 + 0.5), (B[10] + 0.6, B[10] + 1.2), (B[10] + 3.6, TAGT + 0.2), (B[11] + 0.1, SIGN0 + 0.6)):
        dd = t1 - t0; put('whoosh airy', t0 + 0.05, -18 if dd < 1.6 else -22, seed=int(t0 * 10), maxlen=max(0.6, dd + 0.3), minlen=min(0.4, dd * 0.5), pan=float(g_.uniform(-0.4, 0.4)))
elif name == 'whale3d':
    # A humpback scoops up a lobster diver (Cape Cod, 2021). Under water: the sea's hum, his regulator breaths and bubbles, a school of fish;
    # the whale's call and the rush of the lunge, the gulp; inside: a muffled heartbeat, groans of the whale, ticking seconds; the surge to the
    # surface, the splash, gulls and a boat idling; the x-ray scan; the deep: echolocation clicks, a sperm whale's jaw and the gulp of a squid.
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'senses'))
    from sfxlib import Lib as _Lib
    from scipy.signal import resample_poly as _rs
    LB = _Lib(); g_ = np.random.default_rng(53); END = B[-1] + DUR[-1]
    def rec(words, seed=0, dur=None, off=0.0, **kw):
        c = LB.find(words, **kw)
        if not c: raise LookupError(words)
        e = c[seed % min(len(c), 4)] if words != 'whoosh airy' else LB.pick(words, seed=seed, **kw); x = LB.load(e)
        a0 = int(off * 48000); x = x[a0:] if a0 < len(x) - 4800 else x
        if dur: n = min(len(x), int(dur * 48000)); x = x[:n] * np.r_[np.ones(max(0, n - 1440)), np.linspace(1, 0, min(n, 1440))][:, None]
        return _rs(x, 147, 160, axis=0).T
    def put(words, t, db, seed=0, dur=None, pan=0.0, off=0.0, **kw):
        try: M.fx_(rec(words, seed, dur, off, **kw), t, db, pan)
        except LookupError as e_: print('no sound:', e_)
    def loop(words, t0, t1, db, seed=0, step=3.0, **kw):
        t = t0; k = 0
        while t < t1 - 0.05: put(words, t, db, seed=seed + k, dur=min(step + 0.15, t1 - t), **kw); t += step; k += 1
    def noise(t0, t1, lo, hi, db, swell=None, pan=0.0, wob=0.0):
        n = int((t1 - t0) * SR)
        if n <= 0: return
        tt = np.arange(n) / SR; x = S.norm(S.bp(g_.standard_normal(n), lo, hi))
        if wob: x = x * (0.75 + 0.25 * np.sin(2 * np.pi * wob * tt))
        env_ = np.ones(n) if swell is None else np.interp(tt, np.linspace(0, tt[-1], len(swell)), swell)
        M.fx_(x * env_ * M.env(n, 0.05, 0.15), t0, db, pan)
    def ticks(t0, t1, rate, db, f0=2400, f1=5200):
        t = t0
        while t < t1:
            n = int(0.04 * SR); tt = np.arange(n) / SR; f = float(g_.uniform(f0, f1))
            M.fx_(np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.008), t, db - float(g_.uniform(0, 6)), float(g_.uniform(-0.5, 0.5))); t += float(g_.exponential(1.0 / rate))
    def morse(t0, t1, db, pan=0.0, f=780):
        """a sounder's beeps: dots and dashes with letter gaps"""
        t = t0
        while t < t1:
            d = 0.06 if g_.random() < 0.6 else 0.18; n = int(d * SR); tt = np.arange(n) / SR
            M.fx_(np.sin(2 * np.pi * f * tt) * M.env(n, 0.004, 0.01), t, db, pan); t += d + (0.06 if g_.random() < 0.75 else 0.2)
    TE = 2.5; T_SURF = B[6] + 0.95; T_SPIT = B[6] + 1.95; T_LAND = T_SPIT + 1.45; DEEP = B[8] - 0.4; JAW = B[8] + 1.2; GULP = B[8] + 1.9
    M.music_drop = 13.0; M.lufs = -14.0; M.fx_under = 11.0; M.air = 0.0
    M.hype_score(bpm=88, key=45, db=-22, anchor=TE, plan=[(0.0, TE - 0.02, 'build'), (TE - 0.02, B[1] + 0.4, 'stop'), (B[1] + 0.4, B[3], 'light'), (B[3], B[5], 'full'),
                                                          (B[5], B[6] - 0.02, 'build'), (B[6] - 0.02, T_SURF + 0.1, 'stop'), (T_SURF + 0.1, B[8], 'full'), (B[8], B[9], 'build'), (B[9], END, 'full')])
    UW1 = T_SURF                                                            # under water until the head breaks the surface
    # ---- under water: the sea, the regulator, bubbles, the school
    loop('underwater', 0.0, UW1, -20, step=2.5)
    noise(0.0, UW1, 60, 700, -24, swell=[0.8, 1.0, 0.9, 1.0, 0.8], wob=0.15)
    for k in range(2): put('scuba', 0.0 + 4.0 * k, -19, seed=k, dur=4.0)
    t = 0.3
    while t < TE:
        put('bubbles', t, -18, seed=int(t * 10), pan=float(g_.uniform(-0.3, 0.3))); t += 1.1
    put('water movement', 0.4, -20, seed=1, dur=2.0, pan=0.4); put('underwater', 1.2, -18, seed=7, dur=1.6, pan=-0.3)
    # ---- the whale: its call, the rush of the lunge, the gulp
    put('whale call', 0.15, -15, seed=0, dur=2.6); put('rumble', 0.2, -17, seed=2, dur=2.4); put('riser', TE - 2.2, -18, seed=1, dur=2.2)
    put('water gulp', TE - 0.05, -10, seed=3); put('dive splash', TE, -12, seed=1); put('impact', TE + 0.02, -12, seed=9); put('rumble', TE, -12, seed=5, dur=1.8)
    put('whoosh airy', TE - 0.4, -14, seed=4)
    # ---- inside: muffled heartbeat, the whale's groans, the seconds ticking, his trapped bubbles
    put('heartbeat', TE + 0.6, -15, seed=0, dur=B[6] - TE - 0.4)
    for k, tt in enumerate((B[1] + 0.3, B[2] + 0.8, B[4] + 0.2, B[5] + 1.0)): put('groan', tt, -19, seed=k, dur=1.8)
    put('whale call', B[2] + 0.2, -18, seed=3, dur=2.4)
    noise(TE + 0.2, B[6], 40, 300, -22, swell=[0.6, 1.0, 0.7, 1.0, 0.8, 1.0], wob=0.5)
    # ---- the old story: a warm sparkle and a little fire
    put('magic', B[2] + 0.25, -17, seed=2); put('fire crackle', B[2] + 0.5, -20, seed=1, dur=2.6)
    # ---- the mouth's gape (ghost jaw + bar) and the throat ring
    put('creak', B[3] + 0.2, -17, seed=3, dur=1.2); put('ding', B[3] + 1.0, -15, seed=2); put('whoosh airy', B[3] - 0.1, -17, seed=31)
    put('pulse', B[4] + 0.45, -17, seed=4); put('creak', B[4] + 1.6, -18, seed=6, dur=1.0); put('punch', B[4] + 2.9, -16, seed=2)
    # ---- 30-40 seconds: ticks, struggle
    ticks(B[5] + 0.3, B[6] - 0.1, 3.0, -16)
    for k in range(4): put('clock', B[5] + 0.3 + k * 0.8, -15, seed=k)
    for k in range(3): put('water movement', B[5] + 0.4 + k * 1.0, -19, seed=10 + k, dur=0.9, pan=float(g_.uniform(-0.4, 0.4)))
    put('bubbles', B[5] + 1.2, -18, seed=8)
    # ---- the surge to the surface, the splash, the head shake, he's spat out
    put('riser', B[6] - 0.3, -15, seed=3, dur=T_SURF - B[6] + 0.3); put('rumble', B[6], -14, seed=8, dur=1.2)
    put('water splash big', T_SURF, -9, seed=0); put('waves crash', T_SURF + 0.1, -12, seed=2, dur=2.0); put('splash', T_SURF + 0.3, -14, seed=4)
    for k in range(3): put('whoosh airy', T_SURF + 0.3 + 0.3 * k, -16, seed=40 + k)
    put('splash', T_SPIT, -12, seed=6); put('whoosh airy', T_SPIT + 0.05, -13, seed=51); put('body fall water', T_LAND, -11, seed=0); put('dive splash', T_LAND + 0.05, -14, seed=3)
    # ---- above water: waves, gulls, a boat idling; the x-ray scan of his bones
    loop('waves crash', T_SURF + 2.0, DEEP + 0.4, -22, step=2.8); put('gulls', T_SURF + 0.5, -21, seed=0, dur=DEEP - T_SURF); put('engine idle', T_SPIT, -24, seed=1, dur=DEEP - T_SPIT + 0.3)
    put('scan', B[7] + 0.4, -16, seed=1, dur=1.6); put('heartbeat', B[7] + 0.2, -19, seed=0, dur=3.6)
    for k in range(4): put('pop', B[7] + 1.0 + 0.25 * k, -18, seed=k)
    put('ding', B[7] + 2.4, -15, seed=5)
    # ---- the deep: a dive, the dark, clicks, the sperm whale's jaw, the squid gulped whole
    put('dive splash', DEEP + 0.05, -12, seed=5); put('whoosh airy', DEEP + 0.1, -14, seed=61); put('underwater', DEEP + 0.3, -16, seed=12, dur=2.5)
    loop('underwater', DEEP + 0.5, END, -21, step=2.5)
    noise(DEEP, END, 30, 260, -21, swell=[0.7, 1.0, 0.9, 1.0], wob=0.2)
    t = B[8] + 0.3
    while t < END - 0.3:                                                    # echolocation clicks in trains
        for c in range(int(g_.integers(5, 11))):
            n = int(0.006 * SR); tt = np.arange(n) / SR
            M.fx_(np.sin(2 * np.pi * float(g_.uniform(2500, 4200)) * tt) * np.exp(-tt / 0.0015), t, -17, 0.2); t += 0.045
        t += float(g_.uniform(0.25, 0.6))
    put('creak', JAW - 0.1, -16, seed=8, dur=1.2); put('rumble', JAW, -15, seed=9, dur=1.5)
    put('water gulp', GULP, -12, seed=7); put('swallow', GULP + 0.3, -16, seed=0, dur=1.4); put('punch', GULP + 0.05, -15, seed=5)
    put('whale call', B[9] + 0.3, -17, seed=5, dur=2.4); put('whoosh airy', B[9] + 0.8, -16, seed=71); put('ding', B[9] + 0.15, -14, seed=7)
    # fills in the breaths between lines, and a tail to the end
    noise(B[3] - 0.6, B[3] + 0.1, 200, 3000, -17, swell=[0.6, 1.0, 0.7]); noise(B[8] - 0.5, B[8] + 0.1, 200, 3000, -17, swell=[0.6, 1.0, 0.7]); noise(B[9] - 0.5, B[9] + 0.1, 200, 3000, -17, swell=[0.6, 1.0, 0.7])
    put('splash', B[8] - 0.45, -14, seed=12); put('whoosh airy', B[3] - 0.55, -14, seed=91); put('whoosh airy', B[9] - 0.5, -14, seed=93)
    for k, tt in enumerate((B[3] - 0.5, B[4] - 0.45, B[5] - 0.7, B[6] - 0.6, B[9] - 0.45)):
        put('bubbles', tt, -14, seed=20 + k); put('underwater', tt + 0.05, -15, seed=30 + k, dur=0.9); put('pulse', tt + 0.2, -18, seed=10 + k)
    put('whale call', END - 1.9, -13, seed=6, dur=1.9); put('bubbles', END - 1.4, -15, seed=33); noise(END - 1.6, END, 40, 400, -17, swell=[1.0, 1.0, 0.8])
    # camera moves
    for t0, t1 in ((T_SURF - 0.2, T_SURF + 0.3), (B[1] + 0.2, B[1] + 1.6), (B[2] - 0.2, B[2] + 1.1), (B[3] - 0.3, B[3] + 0.8), (B[4] - 0.2, B[4] + 0.9), (B[5] - 0.25, B[5] + 0.6), (B[7] - 0.2, B[7] + 0.3)):
        dd = t1 - t0; put('whoosh airy', t0 + 0.05, -18 if dd < 1.6 else -22, seed=int(t0 * 10), maxlen=max(0.6, dd + 0.3), minlen=min(0.4, dd * 0.5), pan=float(g_.uniform(-0.4, 0.4)))
elif name == 'maiden3d':
    # The iron maiden myth (one continuous shot). A torchlit dungeon: creak, the slam (clang, dust), fire, drips, chains; the museum lights
    # bank on, a hushed hall; the quill scratching, a coin spinning; the timeline ticking up to a ding; the shop: clangs as each part lands;
    # the fair: crowd and a steam whistle; the empty inside; out the window into wind, leaves, birds and a far-off city; the tape measure.
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'senses'))
    from sfxlib import Lib as _Lib
    from scipy.signal import resample_poly as _rs
    LB = _Lib(); g_ = np.random.default_rng(61); END = B[-1] + DUR[-1]
    def rec(words, seed=0, dur=None, off=0.0, **kw):
        c = LB.find(words, **kw)
        if not c: raise LookupError(words)
        e = c[seed % min(len(c), 4)] if words != 'whoosh airy' else LB.pick(words, seed=seed, **kw); x = LB.load(e)
        a0 = int(off * 48000); x = x[a0:] if a0 < len(x) - 4800 else x
        if dur: n = min(len(x), int(dur * 48000)); x = x[:n] * np.r_[np.ones(max(0, n - 1440)), np.linspace(1, 0, min(n, 1440))][:, None]
        return _rs(x, 147, 160, axis=0).T
    def put(words, t, db, seed=0, dur=None, pan=0.0, off=0.0, **kw):
        try: M.fx_(rec(words, seed, dur, off, **kw), t, db, pan)
        except LookupError as e_: print('no sound:', e_)
    def loop(words, t0, t1, db, seed=0, step=3.0, **kw):
        t = t0; k = 0
        while t < t1 - 0.05: put(words, t, db, seed=seed + k, dur=min(step + 0.15, t1 - t), **kw); t += step; k += 1
    def noise(t0, t1, lo, hi, db, swell=None, pan=0.0, wob=0.0):
        n = int((t1 - t0) * SR)
        if n <= 0: return
        tt = np.arange(n) / SR; x = S.norm(S.bp(g_.standard_normal(n), lo, hi))
        if wob: x = x * (0.75 + 0.25 * np.sin(2 * np.pi * wob * tt))
        env_ = np.ones(n) if swell is None else np.interp(tt, np.linspace(0, tt[-1], len(swell)), swell)
        M.fx_(x * env_ * M.env(n, 0.05, 0.15), t0, db, pan)
    def ticks(t0, t1, rate, db, f0=2400, f1=5200):
        t = t0
        while t < t1:
            n = int(0.04 * SR); tt = np.arange(n) / SR; f = float(g_.uniform(f0, f1))
            M.fx_(np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.008), t, db - float(g_.uniform(0, 6)), float(g_.uniform(-0.5, 0.5))); t += float(g_.exponential(1.0 / rate))
    SLAM = 0.45; OUT = B[7] + 1.1                                           # the door shuts; the camera goes out the window
    M.music_drop = 13.0; M.lufs = -14.0; M.fx_under = 11.0; M.air = 0.0
    M.hype_score(bpm=92, key=50, db=-22, anchor=SLAM, plan=[(0.0, SLAM - 0.02, 'build'), (SLAM - 0.02, B[1] + 0.3, 'stop'), (B[1] + 0.3, B[3], 'light'), (B[3], B[6], 'full'),
                                                            (B[6], B[7] - 0.02, 'build'), (B[7] - 0.02, B[7] + 0.5, 'stop'), (B[7] + 0.5, END, 'full')])
    # ---- the dungeon: the swing, the slam, dust; torches, brazier, drips, chains
    put('creak', 0.0, -13, seed=2, dur=0.5); put('whoosh airy', 0.05, -14, seed=3); put('metal door', 0.02, -16, seed=1, dur=0.5)
    put('door slam', SLAM, -7, seed=0); put('metal clang', SLAM + 0.01, -9, seed=1); put('impact', SLAM, -11, seed=2); put('rumble', SLAM, -13, seed=3, dur=1.8)
    put('dust', SLAM + 0.15, -16, seed=1, dur=1.4); put('chain', SLAM + 0.2, -16, seed=0, dur=1.2, pan=-0.4)
    loop('fire crackle', 0.0, B[2] - 0.3, -19, seed=0, step=2.8, pan=0.3); loop('fire crackle', 0.4, B[2] - 0.6, -21, seed=5, step=3.1, pan=-0.4)
    noise(0.0, B[2], 40, 260, -24, swell=[0.8, 1.0, 0.9, 0.7, 0.5], wob=0.12)
    for k, tt in enumerate((1.3, 2.4, 3.6, 4.5, 5.4)): put('water drop', tt, -19, seed=k, pan=float(g_.uniform(-0.5, 0.5)))
    put('chain', 2.9, -18, seed=3, dur=1.4, pan=0.4); put('creak', 4.0, -20, seed=5, dur=1.0, pan=-0.3)
    # ---- the reveal: light banks clunk on, the hall's hush
    put('riser', B[1] - 0.9, -16, seed=1, dur=0.9)
    for k in range(3): put('impact', B[1] + 0.15 + 0.25 * k, -15 - 2 * k, seed=10 + k); put('pop', B[1] + 0.16 + 0.25 * k, -17, seed=k)
    put('crowd', B[1] + 0.3, -27, seed=1, dur=B[7] - B[1]); noise(B[1], B[7] + 0.5, 150, 1500, -30)
    for k in range(5): put('footsteps', B[1] + 0.8 + 1.6 * k, -24, seed=k, dur=1.2, pan=float(g_.uniform(-0.6, 0.6)))
    # ---- the desk: a page, the quill scratching, a coin spinning, the candle
    put('page', B[2] + 0.15, -16, seed=0); w0 = B[2] + 0.5
    for k in range(7): put('writing', w0 + 0.62 * k, -15, seed=k, dur=0.6, pan=0.15)
    put('coin', B[2] + 0.3, -14, seed=0); put('coins', B[2] + 1.6, -16, seed=1); put('coin', B[2] + 3.2, -16, seed=2); put('coin', B[3] + 1.2, -17, seed=3)
    put('fire crackle', B[2] + 0.4, -23, seed=9, dur=B[3] - B[2])
    # ---- the timeline: ticking up 278 years, a ding at the end, a low hit on 'no record'
    put('riser', B[3] + 0.4, -16, seed=2, dur=1.9); ticks(B[3] + 0.4, B[3] + 2.3, 10.0, -16)
    for k in range(6): put('clock', B[3] + 0.4 + 0.32 * k, -17, seed=k)
    put('ding', B[3] + 2.3, -13, seed=1); put('punch', B[3] + 2.35, -15, seed=3); put('boom', B[3] + 0.1, -18, seed=2)
    # ---- the shop: each old part lands with a clang; the doors shut together
    S4 = min(1.0, (B[5] - B[4] - 0.35) / 3.95)                            # same squeeze as the picture (40_actors.py)
    for k, (ts, du) in enumerate(((0.25, 0.7), (0.55, 0.9), (1.25, 0.75), (1.75, 0.75), (2.3, 0.85), (2.75, 0.85))):
        ts, du = ts * S4, du * S4
        put('whoosh airy', B[4] + ts + 0.05, -17, seed=20 + k); put('metal clang', B[4] + ts + du - 0.03, -12 - (k % 2), seed=k + 2); put('hammer', B[4] + ts + du + 0.08, -16, seed=k)
    put('metal door', B[4] + 3.65 * S4, -14, seed=3, dur=0.4); put('door slam', B[4] + 3.95 * S4, -10, seed=4); put('metal clang', B[4] + 3.96 * S4, -12, seed=6)
    # ---- the fair: crowd, a steam whistle (the tour), the crate's wood
    put('crowd cheer', B[5] + 0.2, -19, seed=1, dur=B[6] - B[5]); put('fair', B[5] + 0.3, -21, seed=0, dur=B[6] - B[5] - 0.2)
    put('train', B[5] + 2.6, -18, seed=2, dur=2.0, pan=0.4); put('wood', B[5] + 0.5, -17, seed=3); put('creak', B[5] + 1.4, -19, seed=7, dur=0.8)
    # ---- good news: the empty inside
    put('creak', B[6] + 0.3, -16, seed=8, dur=1.2); put('magic', B[6] + 0.1, -17, seed=4); put('ding', B[6] + 0.9, -15, seed=3)
    # ---- bad news: out the window into Baghdad
    put('boom', B[7] + 0.02, -12, seed=4); put('impact', B[7] + 0.03, -13, seed=5)
    put('whoosh airy', OUT - 0.4, -12, seed=31); put('wind', OUT - 0.2, -16, seed=1, dur=END - OUT + 0.2)
    loop('leaves', OUT, END, -18, seed=0, step=2.5); put('birds', OUT + 0.2, -21, seed=1, dur=END - OUT - 0.2); put('city', OUT + 0.3, -26, seed=0, dur=END - OUT - 0.3)
    noise(OUT, END, 300, 3000, -26, swell=[0.6, 1.0, 0.8, 1.0, 0.7], wob=0.3)
    put('scan', B[7] + 3.0, -16, seed=1, dur=1.2); put('pop', B[7] + 4.2, -15, seed=4); put('ding', B[7] + 4.25, -15, seed=6)
    put('ding', B[8] + 0.1, -13, seed=7); put('whoosh airy', B[8] + 0.2, -16, seed=71)
    # the two breaths before a turn (the museum reveal, "bad news"): a swell and a quick roll so they don't go quiet
    for tt in (B[1], B[7]):
        noise(tt - 0.75, tt + 0.05, 250, 4500, -16, swell=[0.2, 0.5, 1.0]); ticks(tt - 0.6, tt - 0.02, 14.0, -18, f0=900, f1=2600)
    # fills in the breaths between lines, and the camera moves
    for k, tt in enumerate((B[2] - 0.4, B[3] - 0.35, B[4] - 0.4, B[5] - 0.4, B[6] - 0.35, B[8] - 0.35)):
        put('whoosh airy', tt, -15, seed=40 + k); noise(tt - 0.1, tt + 0.5, 200, 3000, -19, swell=[0.5, 1.0, 0.6])
    for t0, t1 in ((B[1], B[1] + 1.7), (B[2], B[2] + 1.35), (B[3], B[3] + 1.0), (B[4], B[4] + 1.0), (B[5], B[5] + 1.0), (B[6], B[6] + 0.85), (B[7], B[7] + 2.6)):
        dd = t1 - t0; put('whoosh airy', t0 + 0.05, -18 if dd < 1.6 else -21, seed=int(t0 * 10), maxlen=max(0.6, dd + 0.3), minlen=min(0.4, dd * 0.5), pan=float(g_.uniform(-0.4, 0.4)))
elif name == 'viking3d':
    # The Viking horns myth (one continuous shot). A storm at sea: a wave smashes over the rail (crash, spray, the hull groans), rain, wind,
    # thunder on the flashes, rope and sail; the museum lights clunk on; the shovel digs; nine iron pieces clink home and a ding; a sword
    # whoosh, the clang on the horn, the helmet clatters down; curtains swish open to an orchestra, the spotlights thunk on, applause; pencil
    # on paper; the shelf pops full while the year ticks up; out the window to the bog: wind, birds, frogs, the peat slab sucks loose, drips.
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'senses'))
    from sfxlib import Lib as _Lib
    from scipy.signal import resample_poly as _rs
    LB = _Lib(); g_ = np.random.default_rng(67); END = B[-1] + DUR[-1]
    def rec(words, seed=0, dur=None, off=0.0, **kw):
        c = LB.find(words, **kw)
        if not c: raise LookupError(words)
        e = c[seed % min(len(c), 4)] if words != 'whoosh airy' else LB.pick(words, seed=seed, **kw); x = LB.load(e)
        a0 = int(off * 48000); x = x[a0:] if a0 < len(x) - 4800 else x
        if dur: n = min(len(x), int(dur * 48000)); x = x[:n] * np.r_[np.ones(max(0, n - 1440)), np.linspace(1, 0, min(n, 1440))][:, None]
        return _rs(x, 147, 160, axis=0).T
    def put(words, t, db, seed=0, dur=None, pan=0.0, off=0.0, **kw):
        try: M.fx_(rec(words, seed, dur, off, **kw), t, db, pan)
        except LookupError as e_: print('no sound:', e_)
    def loop(words, t0, t1, db, seed=0, step=3.0, **kw):
        t = t0; k = 0
        while t < t1 - 0.05: put(words, t, db, seed=seed + k, dur=min(step + 0.15, t1 - t), **kw); t += step; k += 1
    def noise(t0, t1, lo, hi, db, swell=None, pan=0.0, wob=0.0):
        n = int((t1 - t0) * SR)
        if n <= 0: return
        tt = np.arange(n) / SR; x = S.norm(S.bp(g_.standard_normal(n), lo, hi))
        if wob: x = x * (0.75 + 0.25 * np.sin(2 * np.pi * wob * tt))
        env_ = np.ones(n) if swell is None else np.interp(tt, np.linspace(0, tt[-1], len(swell)), swell)
        M.fx_(x * env_ * M.env(n, 0.05, 0.15), t0, db, pan)
    def ticks(t0, t1, rate, db, f0=2400, f1=5200):
        t = t0
        while t < t1:
            n = int(0.04 * SR); tt = np.arange(n) / SR; f = float(g_.uniform(f0, f1))
            M.fx_(np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.008), t, db - float(g_.uniform(0, 6)), float(g_.uniform(-0.5, 0.5))); t += float(g_.exponential(1.0 / rate))
    STORM_END = B[1] + 0.9; TI = B[4] + 0.55; OUT = B[8] + 1.2
    M.music_drop = 13.0; M.lufs = -14.0; M.fx_under = 11.0; M.air = 0.0
    M.hype_score(bpm=96, key=50, db=-22, anchor=0.05, plan=[(0.0, B[1] + 0.3, 'build'), (B[1] + 0.3, B[3], 'light'), (B[3], B[7], 'full'),
                                                            (B[7], B[8] - 0.02, 'build'), (B[8] - 0.02, B[8] + 0.5, 'stop'), (B[8] + 0.5, END, 'full')])
    # ---- the storm: the wave hits, the hull groans, rain and wind, thunder on the flashes, rope and sail
    put('wave crash', 0.0, -6, seed=0); put('splash', 0.12, -9, seed=1); put('impact', 0.16, -12, seed=3); put('wood creak', 0.25, -13, seed=1, dur=1.4)
    put('metal hit', 0.1, -18, seed=5, dur=0.4); put('splash', 0.55, -15, seed=4)
    put('thunder', 0.42, -10, seed=0, dur=3.0); put('thunder', 2.85, -11, seed=2, dur=2.4)
    loop('rain', 0.0, STORM_END, -17, seed=0, step=2.6); loop('storm', 0.0, STORM_END, -18, seed=1, step=3.0, pan=-0.3)
    loop('waves', 0.6, B[2], -16, seed=2, step=2.4, pan=0.3); put('wave crash', 2.2, -14, seed=2, pan=-0.3)
    put('rope', 1.2, -19, seed=0, dur=1.6, pan=0.4); put('cloth', 1.6, -20, seed=1, dur=1.5, pan=0.3); put('wood creak', 3.3, -17, seed=4, dur=1.2, pan=-0.3)
    noise(0.0, STORM_END, 40, 300, -22, swell=[1.0, 0.9, 1.0, 0.8, 0.6], wob=0.2)
    # ---- the reveal: light banks clunk on, the hall's hush
    put('riser', B[1] - 0.9, -16, seed=1, dur=0.9)
    for k in range(3): put('light switch', B[1] + 0.15 + 0.25 * k, -14 - 2 * k, seed=k); put('impact', B[1] + 0.16 + 0.25 * k, -17, seed=10 + k)
    put('crowd', B[1] + 0.3, -27, seed=1, dur=B[8] - B[1]); noise(B[1], B[8] + 0.5, 150, 1500, -30)
    for k in range(6): put('footsteps', B[1] + 0.8 + 1.7 * k, -24, seed=k, dur=1.2, pan=float(g_.uniform(-0.6, 0.6)))
    # ---- the dig: three shovel strokes, dirt thrown
    for c in range(3):
        s0 = B[2] + 0.25 + 1.25 * c; put('dig', s0 + 0.08, -13, seed=c); put('dirt', s0 + 0.72, -15, seed=c); put('gravel', s0 + 0.95, -20, seed=c, dur=0.6)
    # ---- the nine pieces fly home: a whoosh and a clink each, a ding when the eye guard lands
    for k in range(9):
        ts = 0.15 + 0.3 * k; put('whoosh airy', B[3] + ts + 0.05, -19, seed=20 + k); put('metal hit', B[3] + ts + 0.72, -13 - (k % 3), seed=k + 6, dur=0.6)
    put('ding', B[3] + 3.32, -12, seed=2); put('magic', B[3] + 3.25, -17, seed=3)
    # ---- the sword: swing, clang on the horn, the helmet tumbles and clatters down
    put('sword', TI - 0.35, -12, seed=0); put('swing', TI - 0.3, -15, seed=1); put('metal hit', TI, -7, seed=1); put('impact', TI + 0.01, -10, seed=4)
    put('whoosh airy', TI + 0.05, -16, seed=33); put('metal hit', TI + 0.65, -9, seed=2); put('metal hit', TI + 0.78, -15, seed=3, dur=0.5); put('metal hit', TI + 0.9, -20, seed=4, dur=0.4)
    # ---- the opera: curtains swish open to the orchestra, spotlights thunk on, applause
    put('curtain', B[5] + 0.22, -13, seed=0); put('orchestra', B[5] + 0.35, -17, seed=0, dur=B[7] - B[5] - 0.2); put('crowd', B[5] + 0.2, -22, seed=4, dur=1.4)
    put('pencil', B[6] + 0.55, -14, seed=0, dur=1.3, pan=0.3); put('page', B[6] + 0.4, -17, seed=1)
    for k in range(3): put('light switch', B[6] + 1.7 + 0.18 * k, -11, seed=5 + k); put('impact', B[6] + 1.71 + 0.18 * k, -16, seed=20 + k)
    put('applause', B[6] + 1.9, -16, seed=1, dur=B[7] - B[6] - 1.6)
    # ---- the shelf pops full, the year ticks up to 1901
    for k in range(12): put('pop', B[7] + 0.32 + 0.16 * k, -13 - (k % 3), seed=k)
    ticks(B[7] + 0.3, B[7] + 1.9, 12.0, -17); put('riser', B[7] + 0.3, -18, seed=2, dur=1.6); put('ding', B[7] + 1.92, -12, seed=4)
    # ---- out the window: the bog at sundown; the peat slab sucks loose, drips, a shimmer on the bronze
    put('whoosh airy', OUT - 0.5, -12, seed=31); put('wind', OUT - 0.3, -17, seed=2, dur=END - OUT + 0.3)
    put('birds', OUT + 0.2, -22, seed=2, dur=END - OUT - 0.2); put('crow', OUT + 0.9, -21, seed=1, pan=0.5); put('frog', OUT + 1.6, -21, seed=0, dur=2.5, pan=-0.4)
    put('crickets', OUT + 0.4, -27, seed=1, dur=END - OUT - 0.4); noise(OUT, END, 250, 2500, -26, swell=[0.6, 1.0, 0.8, 1.0, 0.7], wob=0.25)
    put('mud', B[8] + 2.5, -11, seed=0); put('dirt', B[8] + 2.9, -15, seed=4); put('mud', B[8] + 3.55, -15, seed=2)
    for k in range(6): put('drip', B[8] + 2.7 + 0.22 * k, -17, seed=k, pan=float(g_.uniform(-0.3, 0.3)))
    put('magic', B[8] + 3.4, -15, seed=6); put('boom', B[8] + 3.45, -16, seed=5); put('ding', B[8] + 4.6, -14, seed=6)
    put('ding', B[9] + 0.1, -13, seed=7); put('whoosh airy', B[9] + 0.2, -16, seed=71)
    # the breaths before a turn: a swell and a quick roll so they don't go quiet
    for tt in (B[1], B[8]):
        noise(tt - 0.75, tt + 0.05, 250, 4500, -16, swell=[0.2, 0.5, 1.0]); ticks(tt - 0.6, tt - 0.02, 14.0, -18, f0=900, f1=2600)
    for k, tt in enumerate((B[2] - 0.4, B[3] - 0.35, B[4] - 0.45, B[5] - 0.4, B[6] - 0.35, B[7] - 0.35, B[9] - 0.35)):
        put('whoosh airy', tt, -15, seed=40 + k); noise(tt - 0.1, tt + 0.5, 200, 3000, -19, swell=[0.5, 1.0, 0.6])
    for t0, t1 in ((B[1], B[1] + 1.7), (B[2], B[2] + 1.3), (B[3], B[3] + 0.9), (B[4] - 0.55, B[4] + 0.25), (B[5], B[5] + 1.0), (B[6], B[6] + 0.9), (B[6] + 1.45, B[6] + 2.25), (B[7], B[7] + 0.8)):
        dd = t1 - t0; put('whoosh airy', t0 + 0.05, -18 if dd < 1.6 else -21, seed=int(t0 * 10), maxlen=max(0.6, dd + 0.3), minlen=min(0.4, dd * 0.5), pan=float(g_.uniform(-0.4, 0.4)))
elif name == 'pilgrim3d':
    # The Pilgrim buckles myth (one continuous shot). The hat whooshes down and thuds onto the head, leaves and an autumn wind, birds, a crackling
    # fire; the museum lights clunk on; a quill scratches the list; each garment whooshes off the page and flaps onto its stand; the buckles ping off
    # and clatter; coins clink up beside the black dye; a brush dabs the painting, a ding on each buckle; sleigh bells and a sparkle for Santa.
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'senses'))
    from sfxlib import Lib as _Lib
    from scipy.signal import resample_poly as _rs
    LB = _Lib(); g_ = np.random.default_rng(67); END = B[-1] + DUR[-1]
    def rec(words, seed=0, dur=None, off=0.0, **kw):
        c = LB.find(words, **kw)
        if not c: raise LookupError(words)
        e = c[seed % min(len(c), 4)] if words != 'whoosh airy' else LB.pick(words, seed=seed, **kw); x = LB.load(e)
        a0 = int(off * 48000); x = x[a0:] if a0 < len(x) - 4800 else x
        if dur: n = min(len(x), int(dur * 48000)); x = x[:n] * np.r_[np.ones(max(0, n - 1440)), np.linspace(1, 0, min(n, 1440))][:, None]
        return _rs(x, 147, 160, axis=0).T
    def put(words, t, db, seed=0, dur=None, pan=0.0, off=0.0, **kw):
        try: M.fx_(rec(words, seed, dur, off, **kw), t, db, pan)
        except LookupError as e_: print('no sound:', e_)
    def loop(words, t0, t1, db, seed=0, step=3.0, **kw):
        t = t0; k = 0
        while t < t1 - 0.05: put(words, t, db, seed=seed + k, dur=min(step + 0.15, t1 - t), **kw); t += step; k += 1
    def noise(t0, t1, lo, hi, db, swell=None, pan=0.0, wob=0.0):
        n = int((t1 - t0) * SR)
        if n <= 0: return
        tt = np.arange(n) / SR; x = S.norm(S.bp(g_.standard_normal(n), lo, hi))
        if wob: x = x * (0.75 + 0.25 * np.sin(2 * np.pi * wob * tt))
        env_ = np.ones(n) if swell is None else np.interp(tt, np.linspace(0, tt[-1], len(swell)), swell)
        M.fx_(x * env_ * M.env(n, 0.05, 0.15), t0, db, pan)
    def ticks(t0, t1, rate, db, f0=2400, f1=5200):
        t = t0
        while t < t1:
            n = int(0.04 * SR); tt = np.arange(n) / SR; f = float(g_.uniform(f0, f1))
            M.fx_(np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.008), t, db - float(g_.uniform(0, 6)), float(g_.uniform(-0.5, 0.5))); t += float(g_.exponential(1.0 / rate))
    M.music_drop = 13.0; M.lufs = -14.0; M.fx_under = 11.0; M.air = 0.0
    M.hype_score(bpm=100, key=53, db=-22, anchor=0.32, plan=[(0.0, B[1] + 0.3, 'build'), (B[1] + 0.3, B[3], 'light'), (B[3], B[6], 'full'),
                                                            (B[6], B[7] - 0.02, 'build'), (B[7] - 0.02, B[7] + 0.4, 'stop'), (B[7] + 0.4, END, 'full')])
    # ---- the hat drops and lands; an autumn yard
    put('whoosh airy', 0.0, -12, seed=3); put('thud', 0.32, -9, seed=0); put('hat', 0.33, -13, seed=1); put('impact', 0.33, -15, seed=2)
    put('wind', 0.0, -18, seed=1, dur=B[1] + 1.2); put('leaves', 0.2, -17, seed=0, dur=B[1] + 0.8); put('birds', 0.4, -21, seed=3, dur=B[1] + 0.5)
    put('fire crackle', 0.6, -22, seed=2, dur=B[1] + 0.4, pan=-0.3); put('rooster', 2.4, -24, seed=1, pan=0.5)
    noise(0.0, B[1] + 0.9, 200, 2500, -24, swell=[0.6, 1.0, 0.8, 1.0, 0.6], wob=0.3)
    # ---- the reveal: light banks clunk on, the hall's hush
    put('riser', B[1] - 0.9, -16, seed=1, dur=0.9)
    for k in range(3): put('light switch', B[1] + 0.15 + 0.25 * k, -14 - 2 * k, seed=k); put('impact', B[1] + 0.16 + 0.25 * k, -17, seed=10 + k)
    put('crowd', B[1] + 0.3, -27, seed=1, dur=END - B[1] - 0.3); noise(B[1], END, 150, 1500, -30)
    for k in range(6): put('footsteps', B[1] + 0.8 + 1.8 * k, -24, seed=k, dur=1.2, pan=float(g_.uniform(-0.6, 0.6)))
    # ---- the list writes itself; the clothes fly off it onto the stands
    for k in range(6): put('writing', B[2] + 0.25 + 0.5 * k, -14, seed=k, dur=0.45)
    for k in range(4):
        t0 = (B[3] + 1.55, B[3] + 2.4, B[3] + 3.05, B[3] + 3.65)[k]
        put('writing', t0 - 0.2, -17, seed=10 + k, dur=0.4); put('whoosh airy', t0, -13, seed=50 + k); put('cloth', t0 + 0.5, -12, seed=k, dur=0.6); put('pop', t0 + 0.58, -16, seed=k)
    # ---- the buckles ping off and clatter down
    for k, t0 in enumerate((B[4] + 0.18, B[4] + 0.36, B[4] + 0.5)):
        put('coin', t0, -11, seed=k); put('whoosh airy', t0 + 0.02, -19, seed=60 + k); put('coin', t0 + 0.5, -13, seed=k + 5, dur=0.6)
    # ---- the coins stack up by the black dye; up to the portrait
    for k in range(10): put('coins', B[5] + 0.5 + 0.11 * k, -14 - (k % 3), seed=k, dur=0.35)
    put('cash register', B[5] + 1.65, -15, seed=0); put('chime', B[5] + 2.6, -17, seed=1)
    # ---- the painting: a dab per stroke, a ding on each buckle
    for k in range(12):
        t0 = B[6] + 0.3 + 0.3 * k; put('brush', t0, -15, seed=k, dur=0.3)
        if k >= 8: put('ding', t0 + 0.1, -14 - (k % 2) * 3, seed=k)
    put('paint', B[6] + 0.25, -18, seed=1, dur=1.5)
    # ---- Santa: sleigh bells; a buckle copy pings off the Pilgrim hat and slams onto his belt, two more clink onto his boots;
    #      then his hat pops off, the Pilgrim hat whooshes over and thuds onto his head (the opening again), leaves and wind come back
    TS_FLY, TS_BELT = B[7] + 0.75, B[7] + 1.75; TS_BOOT = [B[7] + 2.55, B[7] + 2.75]; TH_POP = B[8] + 0.05; TH_LAND = B[8] + 0.65
    put('sleigh', B[7] + 0.1, -15, seed=0, dur=END - B[7] - 0.1); put('bells', B[7] + 0.3, -19, seed=2, dur=2.5)
    put('coin', TS_FLY, -12, seed=7); put('whoosh airy', TS_FLY + 0.03, -13, seed=80); put('riser', TS_BELT - 0.7, -18, seed=2, dur=0.7)
    put('impact', TS_BELT, -10, seed=4); put('metal', TS_BELT + 0.01, -13, seed=1, dur=0.6); put('ding', TS_BELT + 0.03, -12, seed=3)
    for k, t0 in enumerate(TS_BOOT):
        put('coin', t0, -15, seed=11 + k); put('whoosh airy', t0 + 0.02, -18, seed=82 + k)
        put('coin', t0 + 0.6, -12, seed=20 + k, dur=0.5); put('ding', t0 + 0.62, -15 - 2 * k, seed=5 + k)
    put('pop', TH_POP, -10, seed=2); put('boing', TH_POP + 0.02, -15, seed=1); put('whoosh airy', TH_POP + 0.05, -12, seed=85)
    put('thud', TH_LAND, -9, seed=0); put('hat', TH_LAND + 0.01, -13, seed=1); put('impact', TH_LAND + 0.01, -15, seed=2)
    put('magic', TH_LAND + 0.05, -15, seed=4); put('leaves', TH_POP + 0.1, -17, seed=0, dur=END - TH_POP - 0.1); put('wind', TH_POP, -20, seed=1, dur=END - TH_POP)
    for t0 in (TS_BELT, TS_BOOT[0] + 0.6, TS_BOOT[1] + 0.6, TH_LAND + 0.05, B[8] + 1.4, B[8] + 2.1): put('shimmer', t0, -15, seed=int(t0 * 7))
    put('ding', B[8] + 1.42, -14, seed=9); put('ding', B[8] + 2.12, -13, seed=8)
    # the breaths before a turn: a swell and a quick roll so they don't go quiet
    for tt in (B[1], B[7]):
        noise(tt - 0.75, tt + 0.05, 250, 4500, -16, swell=[0.2, 0.5, 1.0]); ticks(tt - 0.6, tt - 0.02, 14.0, -18, f0=900, f1=2600)
    for k, tt in enumerate((B[2] - 0.4, B[3] - 0.35, B[4] - 0.45, B[5] - 0.4, B[6] - 0.35, B[8] - 0.35)):
        put('whoosh airy', tt, -15, seed=40 + k); noise(tt - 0.1, tt + 0.5, 200, 3000, -19, swell=[0.5, 1.0, 0.6])
    for t0, t1 in ((B[1], B[1] + 1.7), (B[2], B[2] + 1.2), (B[3], B[3] + 1.2), (B[4] - 0.45, B[4] + 0.3), (B[5], B[5] + 0.7), (B[5] + 1.9, B[5] + 3.0), (B[6], B[6] + 0.9), (B[7], B[7] + 0.9)):
        dd = t1 - t0; put('whoosh airy', t0 + 0.05, -18 if dd < 1.6 else -21, seed=int(t0 * 10), maxlen=max(0.6, dd + 0.3), minlen=min(0.4, dd * 0.5), pan=float(g_.uniform(-0.4, 0.4)))
elif name == 'sword3d':
    # The heavy sword myth (one continuous shot). The giant sword whooshes down and clangs onto the scale, the needle ratchets up to forty;
    # it's yanked away (whoosh up, boing); a real sword clinks on, the two-hander clangs; the balance teeters and the spin swishes; a quill
    # scratches the 1746 page, a stamp thumps the new book; a riser into the twist, the tape measure zips up, the giant clangs onto the long
    # scale; a drum and a cheer for the parade with confetti pops, a stamp; swords clink onto the wall pins, the plaque flips; the myth
    # sword crashes the last scale and its needle springs off.
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'senses'))
    from sfxlib import Lib as _Lib
    from scipy.signal import resample_poly as _rs
    LB = _Lib(); g_ = np.random.default_rng(71); END = B[-1] + DUR[-1]
    def rec(words, seed=0, dur=None, off=0.0, **kw):
        c = LB.find(words, **kw)
        if not c: raise LookupError(words)
        e = c[seed % min(len(c), 4)] if words != 'whoosh airy' else LB.pick(words, seed=seed, **kw); x = LB.load(e)
        a0 = int(off * 48000); x = x[a0:] if a0 < len(x) - 4800 else x
        if dur: n = min(len(x), int(dur * 48000)); x = x[:n] * np.r_[np.ones(max(0, n - 1440)), np.linspace(1, 0, min(n, 1440))][:, None]
        return _rs(x, 147, 160, axis=0).T
    def put(words, t, db, seed=0, dur=None, pan=0.0, off=0.0, **kw):
        try: M.fx_(rec(words, seed, dur, off, **kw), t, db, pan)
        except LookupError as e_: print('no sound:', e_)
    def noise(t0, t1, lo, hi, db, swell=None, pan=0.0, wob=0.0):
        n = int((t1 - t0) * SR)
        if n <= 0: return
        tt = np.arange(n) / SR; x = S.norm(S.bp(g_.standard_normal(n), lo, hi))
        if wob: x = x * (0.75 + 0.25 * np.sin(2 * np.pi * wob * tt))
        env_ = np.ones(n) if swell is None else np.interp(tt, np.linspace(0, tt[-1], len(swell)), swell)
        M.fx_(x * env_ * M.env(n, 0.05, 0.15), t0, db, pan)
    def ticks(t0, t1, rate, db, f0=2400, f1=5200):
        t = t0
        while t < t1:
            n = int(0.04 * SR); tt = np.arange(n) / SR; f = float(g_.uniform(f0, f1))
            M.fx_(np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.008), t, db - float(g_.uniform(0, 6)), float(g_.uniform(-0.5, 0.5))); t += float(g_.exponential(1.0 / rate))
    def needle(t0, dur, db): ticks(t0, t0 + dur, 26.0, db, f0=1800, f1=3600); put('spring', t0 + 0.02, db - 4, seed=int(t0 * 3), dur=0.5)
    T_HIT = 0.55; T_YANK = B[1] + 0.3; T_ARM = B[2] + 0.75; T_TWO = B[2] + 2.55; T_BAL = B[3] + 0.6; T_SPIN = B[3] + 2.3
    T_YEAR = B[4] + 0.6; T_QUOTE = B[4] + 2.1; T_STAMP = B[4] + 4.95; T_TAPE0 = B[5] + 2.05; T_TIP0, T_TIPL = B[5] + 3.0, B[5] + 3.45
    T_CARRY0, T_CARRY1 = B[6] + 0.2, B[6] + 1.0; T_CONF = B[6] + 1.45; T_PSTAMP = B[6] + 2.5
    T_HANG = [B[7] + 0.75 + 0.16 * k for k in range(4)] + [B[7] + 1.45]; T_WAR = B[7] + 2.0; T_STRIKE = B[7] + 3.0; T_FLIP = B[7] + 3.25
    T_END = B[8] + 0.05; T_ENDL = B[8] + 0.33; T_POP = B[8] + 0.95
    M.music_drop = 13.0; M.lufs = -14.0; M.fx_under = 11.0; M.air = 0.0
    M.hype_score(bpm=104, key=50, db=-22, anchor=T_HIT, plan=[(0.0, B[1] + 0.3, 'build'), (B[1] + 0.3, B[3], 'light'), (B[3], B[5] - 0.02, 'full'),
                                                              (B[5] - 0.02, B[5] + 0.45, 'stop'), (B[5] + 0.45, B[7], 'full'), (B[7], B[8], 'build'), (B[8], END, 'full')])
    # ---- the myth sword drops and clangs; the needle ratchets up to forty
    put('whoosh', 0.0, -11, seed=2); put('sword swish', 0.05, -14, seed=1)
    put('metal', T_HIT, -8, seed=3, dur=1.2); put('impact', T_HIT, -11, seed=1); put('thud', T_HIT + 0.01, -12, seed=0); put('clang', T_HIT + 0.02, -13)
    needle(T_HIT + 0.05, 1.6, -15); put('ding', T_HIT + 2.1, -14, seed=2)
    put('crowd', 0.3, -28, seed=2, dur=END - 0.3); noise(0.0, END, 150, 1500, -31)
    for k in range(7): put('footsteps', 0.8 + 4.4 * k, -25, seed=k, dur=1.4, pan=float(g_.uniform(-0.6, 0.6)))
    # ---- "no knight ever": it's yanked away
    put('whoosh', T_YANK, -11, seed=5); put('boing', T_YANK + 0.05, -15, seed=0); needle(T_YANK + 0.1, 0.9, -17)
    # ---- a real sword clinks on (three pounds); the two-hander clangs on the red scale
    put('sword unsheathe', T_ARM - 0.45, -15, seed=0, dur=0.5); put('metal', T_ARM, -11, seed=7, dur=0.7); put('coin', T_ARM, -14, seed=2); needle(T_ARM + 0.05, 0.7, -16)
    put('ding', T_ARM + 0.85, -15, seed=4)
    put('whoosh', B[2] + 1.85, -13, seed=8); put('sword swish', B[2] + 1.95, -16, seed=3)   # the camera slides over to the red scale (filled a quiet spot)
    put('sword unsheathe', T_TWO - 0.45, -14, seed=2, dur=0.5); put('metal', T_TWO, -9, seed=9, dur=0.9); put('impact', T_TWO, -15, seed=4); needle(T_TWO + 0.05, 1.1, -15)
    put('ding', T_TWO + 1.2, -14, seed=6)
    # ---- the balance: a tink onto the knife edge, the teeter creaks, a fast spin swishes
    put('metal', T_BAL, -12, seed=12, dur=0.5); put('coin', T_BAL + 0.01, -15, seed=5)
    for k in range(4): put('creak', T_BAL + 0.15 + 0.42 * k, -18 - 2 * k, seed=k, dur=0.35)
    put('sword swish', T_SPIN, -10, seed=3); put('sword swish', T_SPIN + 0.25, -12, seed=4); put('sword', T_SPIN + 0.55, -13, seed=1, dur=0.8); put('shimmer', B[3] + 1.2, -16, seed=1)
    # ---- the 1746 page writes itself; the new book gets a stamp
    put('page', B[4] + 0.2, -16, seed=1, dur=0.8); put('pop', T_YEAR, -14, seed=3)
    for k in range(4): put('writing', B[4] + 1.0 + 0.28 * k, -14, seed=k, dur=0.3)
    for k in range(2): put('writing', T_QUOTE + 0.45 * k, -13, seed=5 + k, dur=0.42)
    put('paper', B[4] + 3.4, -17, seed=2, dur=0.6); put('whoosh airy', T_STAMP - 0.15, -16, seed=31)
    put('thud', T_STAMP + 0.1, -9, seed=2); put('impact', T_STAMP + 0.1, -13, seed=6); put('paper', T_STAMP + 0.12, -15, seed=4, dur=0.4)
    # ---- the twist: a riser, the giant shines; the tape zips up its length, the tag pops; it tips and clangs onto the long scale
    put('riser', B[5] - 1.0, -14, seed=3, dur=1.0); put('impact', B[5] + 0.02, -12, seed=8); put('magic', B[5] + 0.9, -15, seed=2)
    put('shimmer', B[5] + 0.95, -14, seed=2); put('shimmer', B[5] + 1.3, -15, seed=0)
    put('tape measure', T_TAPE0, -11, seed=1, dur=0.9); put('pop', T_TAPE0 + 0.82, -12, seed=5); put('ding', T_TAPE0 + 0.85, -14, seed=8)
    put('creak', T_TIP0 - 0.05, -14, seed=6, dur=0.4); put('whoosh', T_TIP0 + 0.1, -12, seed=9)
    put('metal', T_TIPL, -8, seed=15, dur=1.2); put('impact', T_TIPL, -10, seed=3); put('thud', T_TIPL + 0.01, -13, seed=1); needle(T_TIPL + 0.05, 1.2, -15)
    # ---- the parade: it flies to the guard; a drum and a cheer, confetti pops; the stamp
    put('whoosh', T_CARRY0, -12, seed=12); put('sword swish', T_CARRY0 + 0.3, -15, seed=6); put('metal', T_CARRY1, -14, seed=18, dur=0.5)
    put('drum', T_CARRY1 - 0.1, -12, seed=0, dur=END - T_CARRY1); put('drum', T_CARRY1 + 0.9, -14, seed=1, dur=B[7] - T_CARRY1)
    put('cheer', T_CONF - 0.1, -14, seed=2, dur=2.0); put('party popper', T_CONF - 0.05, -11, seed=0); put('party popper', T_CONF + 0.2, -13, seed=1)
    put('bell', T_CARRY1 + 0.3, -18, seed=3, dur=1.5)
    put('whoosh airy', T_PSTAMP - 0.15, -15, seed=33); put('thud', T_PSTAMP + 0.1, -9, seed=3); put('impact', T_PSTAMP + 0.1, -13, seed=9)
    # ---- the wall: swords clink onto their pins, the big one last; a shine for "war"; the plaque is struck out and flips
    for k, t0 in enumerate(T_HANG):
        put('sword', t0 + 0.18, -13 if k < 4 else -10, seed=k, dur=0.6); put('metal', t0 + 0.2, -16 if k < 4 else -12, seed=20 + k, dur=0.4)
    put('shimmer', T_WAR, -14, seed=1); put('ding', T_WAR + 0.35, -15, seed=10)
    put('writing', T_STRIKE, -12, seed=9, dur=0.3); put('whoosh airy', T_FLIP, -13, seed=35); put('pop', T_FLIP + 0.33, -13, seed=7); put('ding', T_FLIP + 0.36, -14, seed=11)
    # ---- the end: the myth sword crashes the last scale, the needle whirs and springs off
    put('whoosh', T_END - 0.15, -11, seed=14); put('metal', T_ENDL, -8, seed=25, dur=1.0); put('crash', T_ENDL, -12, seed=1, dur=0.9); put('impact', T_ENDL, -10, seed=5)
    ticks(T_ENDL + 0.05, T_POP, 40.0, -14, f0=1500, f1=3200); put('spring', T_POP, -10, seed=4, dur=0.8); put('boing', T_POP + 0.02, -11, seed=1)
    put('glass', T_POP + 0.05, -17, seed=3, dur=0.5); put('cheer', T_POP + 0.1, -20, seed=5, dur=END - T_POP)
    # the camera moves get a whoosh each; the turns get a swell so nothing goes quiet
    for k, tt in enumerate((B[2] + 1.85, B[3] - 0.1, B[4] - 0.1, B[4] + 3.3, B[5] - 0.1, B[5] + 2.95, B[6] - 0.1, B[7] - 0.1, B[7] + 2.6, B[8] - 0.05)):
        put('whoosh airy', tt + 0.02, -16, seed=60 + k, pan=float(g_.uniform(-0.4, 0.4)))
    for tt in (B[1], B[3], B[5], B[7]):
        noise(tt - 0.7, tt + 0.05, 250, 4500, -17, swell=[0.2, 0.5, 1.0]); ticks(tt - 0.55, tt - 0.02, 12.0, -19, f0=900, f1=2600)
elif name == 'hope3d':
    # The Hope Diamond's real story (one continuous museum shot). The necklace hums up out of its pedestal; the lights buzz and flicker,
    # glass cracks, the plaque clanks crooked; a stone thuds on velvet, a banner unrolls, a crown clinks, the cutting wheel whines and
    # sparks crackle, a shine for the French Blue; 1792 - the lid and jewels are snatched away (whooshes), a STOLEN thump, the gem vanishes
    # in a sparkle; a pop in London, the scan beeps down, a success chime; a book opens, letters clink onto the plate; newspapers slap,
    # a MADE UP stamp, a cash register and coins; the package thuds, stamps thump on, a head-shake and the CURSE sign clatters; it flies,
    # bursts open, the lamp switches on with a hum, a glow swell; the lights come back.
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'senses'))
    from sfxlib import Lib as _Lib
    from scipy.signal import resample_poly as _rs
    LB = _Lib(); g_ = np.random.default_rng(83); END = B[-1] + DUR[-1]
    def rec(words, seed=0, dur=None, off=0.0, **kw):
        c = LB.find(words, **kw)
        if not c: raise LookupError(words)
        e = c[seed % min(len(c), 4)] if words != 'whoosh airy' else LB.pick(words, seed=seed, **kw); x = LB.load(e)
        a0 = int(off * 48000); x = x[a0:] if a0 < len(x) - 4800 else x
        if dur: n = min(len(x), int(dur * 48000)); x = x[:n] * np.r_[np.ones(max(0, n - 1440)), np.linspace(1, 0, min(n, 1440))][:, None]
        return _rs(x, 147, 160, axis=0).T
    def put(words, t, db, seed=0, dur=None, pan=0.0, off=0.0, **kw):
        try: M.fx_(rec(words, seed, dur, off, **kw), t, db, pan)
        except LookupError as e_: print('no sound:', e_)
    def noise(t0, t1, lo, hi, db, swell=None, pan=0.0, wob=0.0):
        n = int((t1 - t0) * SR)
        if n <= 0: return
        tt = np.arange(n) / SR; x = S.norm(S.bp(g_.standard_normal(n), lo, hi))
        if wob: x = x * (0.75 + 0.25 * np.sin(2 * np.pi * wob * tt))
        env_ = np.ones(n) if swell is None else np.interp(tt, np.linspace(0, tt[-1], len(swell)), swell)
        M.fx_(x * env_ * M.env(n, 0.05, 0.15), t0, db, pan)
    def ticks(t0, t1, rate, db, f0=2400, f1=5200):
        t = t0
        while t < t1:
            n = int(0.04 * SR); tt = np.arange(n) / SR; f = float(g_.uniform(f0, f1))
            M.fx_(np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.008), t, db - float(g_.uniform(0, 6)), float(g_.uniform(-0.5, 0.5))); t += float(g_.exponential(1.0 / rate))
    def tone(t0, dur, f, db, f1=None, pan=0.0):
        n = int(dur * SR); tt = np.arange(n) / SR; ff = np.linspace(f, f1 or f, n); ph = 2 * np.pi * np.cumsum(ff) / SR
        M.fx_(np.sin(ph) * M.env(n, 0.01, 0.08), t0, db, pan)
    EV = json.load(open(os.path.join(os.environ.get('STUDIO_ROOT', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')), 'studio', 'samples', 'blender', 'hope3d', 'events.json')))
    T_RISE1 = EV['RISE1']; T_FLICK0 = EV['FLICK0']; T_CRACK = EV['CRACK']; T_PLQ = EV['PLQ']
    T_ROUGH = EV['ROUGH']; T_BAN = EV['BAN']; T_CROWN = EV['CROWN']; T_WHEEL = EV['WHEEL']; T_CUT = EV['CUT']
    T_YEAR2 = EV['YEAR2']; T_LID = EV['LID']; T_STAMP2 = EV['STAMP2']; T_YANK = EV['YANK']; T_VANISH = EV['VANISH']
    T_YEARK = EV['YEAR3K']; T_KCROWN = EV['KCROWN']; T_QCROWN = EV['QCROWN']
    T_HOPE3 = EV['HOPE3']; T_SCAN0, T_FIT = EV['SCAN0'], EV['FIT']; T_CHECK = EV['CHECK']
    T_BOOK0 = EV['BOOK0']; T_LET = EV['LET']; T_SUB4 = EV['SUB4']
    T_SOLD = EV['SOLD']; T_COIN = EV['COIN']; T_SCARY = EV['SCARY']
    T_GLOOM = EV['GLOOM']; T_SON = EV['SON']; T_APART = EV['APART']; T_PAPER7 = EV['PAPER7']
    T_NEWS = EV['NEWS']; T_STAMP5 = EV['STAMP8']; T_WOLF = EV['WOLF']; T_LIVED = EV['LIVED']
    T_PKG = EV['PKG']; T_YEAR6 = EV['YEAR6']; T_LABEL = EV['LABEL']; T_FRAG = EV['FRAG']
    T_STAMPS = EV['STAMPS']; T_TAG6 = EV['TAG6']; T_CRUTCH = EV['CRUTCH']; T_WIFE = EV['WIFE']; T_FIRE = EV['FIRE']
    T_SHAKE0 = EV['SHAKE0']; T_CURSE6 = EV['CURSE6']
    T_FLY0, T_FLY1 = EV['FLY0'], EV['FLY1']; T_BURST = EV['BURST']; T_RISE8 = EV['RISE8']; T_DIM0 = EV['DIM0']; T_UV = EV['UV']; T_COAL = EV['COAL']
    T_UVOFF = EV['UVOFF']; T_LUP = EV['LUP']
    M.music_drop = 13.0; M.lufs = -14.0; M.fx_under = 11.0; M.air = 0.0
    M.hype_score(bpm=96, key=50, db=-22, anchor=T_RISE1, plan=[(0.0, B[1], 'build'), (B[1], B[2], 'light'), (B[2], B[4], 'full'), (B[4], B[6], 'light'),
                                                            (B[6], B[7], 'full'), (B[7], B[8], 'light'), (B[8], B[9] - 0.02, 'full'), (B[9] - 0.02, B[9] + 0.4, 'stop'),
                                                            (B[9] + 0.4, B[12] + 1.2, 'full'), (B[12] + 1.2, B[13], 'build'), (B[13], END, 'full')])
    put('crowd', 0.3, -29, seed=2, dur=END - 0.3); noise(0.0, END, 150, 1500, -32)
    for k in range(12): put('footsteps', 0.8 + 5.0 * k, -26, seed=k, dur=1.4, pan=float(g_.uniform(-0.6, 0.6)))
    # ---- the case: the necklace rises with a hum and a shine; flicker, crack, the plaque drops
    put('whoosh', 0.0, -13, seed=3); tone(0.0, 0.55, 110, -20, 220); put('click', T_RISE1, -14, seed=2); put('shimmer', T_RISE1 + 0.02, -13, seed=0)
    put('magic', 1.5, -18, seed=4)
    for k in range(6): put('electric', T_FLICK0 + 0.13 * k, -19 - (k % 2) * 3, seed=k, dur=0.12)
    put('switch', T_FLICK0 + 0.75, -15, seed=1)
    put('crack', T_CRACK, -11, seed=2, dur=0.6); put('glass', T_CRACK + 0.05, -15, seed=6, dur=0.4)
    put('metal', T_PLQ, -13, seed=4, dur=0.5); put('creak', T_PLQ + 0.05, -17, seed=2, dur=0.4); put('sting', T_PLQ + 0.1, -17, seed=2, dur=1.1)
    # ---- India to France: the stone lands, the banner unrolls, a crown; the wheel whines, sparks; the French Blue shines
    put('whoosh', B[1] - 0.1, -14, seed=6); put('thud', T_ROUGH, -14, seed=0, dur=0.5); put('cardboard', T_ROUGH + 0.01, -16, seed=1)
    put('rip', T_BAN, -16, seed=2, dur=0.4); put('page', T_BAN + 0.05, -14, seed=2); put('bell', T_BAN + 0.3, -21, seed=4, dur=1.0)
    put('coin', T_CROWN, -14, seed=4); put('metal', T_CROWN + 0.01, -15, seed=9, dur=0.5); put('chime', T_CROWN + 0.05, -20, seed=1, dur=1.2)
    put('grind', T_WHEEL, -14, seed=0, dur=T_CUT - T_WHEEL + 0.4); tone(T_WHEEL, T_CUT - T_WHEEL, 700, -27, 1600)
    put('crackle', T_WHEEL + 0.35, -14, seed=1, dur=T_CUT - T_WHEEL - 0.35); ticks(T_WHEEL + 0.35, T_CUT, 30.0, -21)
    put('shimmer', T_CUT - 0.05, -11, seed=2); put('ding', T_CUT + 0.05, -13, seed=3); put('magic', T_CUT, -17, seed=2)
    # ---- 1792: the year pops; the lid and jewels are snatched (whooshes), STOLEN thumps; the French Blue vanishes in a sparkle
    put('whoosh', B[2] - 0.12, -14, seed=8); put('pop', T_YEAR2, -14, seed=3); put('sting', B[2] + 0.5, -18, seed=4, dur=1.0)
    put('glass', T_LID, -14, seed=11, dur=0.4); put('whoosh', T_LID + 0.02, -12, seed=10)
    put('whoosh airy', T_STAMP2 - 0.15, -16, seed=31); put('thud', T_STAMP2 + 0.1, -9, seed=2); put('impact', T_STAMP2 + 0.1, -13, seed=6)
    for k, ty in enumerate(T_YANK): put('whoosh', ty + 0.02, -12 - k % 2, seed=12 + k); put('coin', ty, -17, seed=6 + k)
    put('creak', T_VANISH - 0.9, -18, seed=7, dur=0.5); put('magic', T_VANISH - 0.05, -12, seed=6); put('shimmer', T_VANISH, -13, seed=1)
    put('switch', T_VANISH + 0.25, -17, seed=3)
    # ---- 1793: the year pops with a low sting; each crown tips (creak), falls (whoosh), clatters on the console; the portraits swing
    put('whoosh', B[3] - 0.12, -14, seed=27); put('pop', T_YEARK, -14, seed=4); put('sting', T_YEARK + 0.1, -16, seed=5, dur=1.2)
    for k, tc in enumerate((T_KCROWN, T_QCROWN)):
        put('creak', tc, -15, seed=3 + k, dur=0.3); put('whoosh airy', tc + 0.1, -15, seed=70 + k)
        put('metal', tc + 0.57, -11, seed=12 + k, dur=0.6); put('coin', tc + 0.58, -14, seed=2 + k); put('thud', tc + 0.57, -15, seed=1 + k, dur=0.4)
        put('creak', tc + 0.12, -19, seed=9 + k, dur=0.4)
    # ---- London: a pop and a shine; the scan beeps down; it fits - a success chime
    put('whoosh', B[4] - 0.12, -14, seed=15); put('pop', T_HOPE3, -12, seed=5); put('ding', T_HOPE3 + 0.04, -14, seed=8)
    put('scan', T_SCAN0, -14, seed=1, dur=T_FIT - T_SCAN0 + 0.2)
    for k in range(6): put('beep', T_SCAN0 + 0.2 + 0.16 * k, -17, seed=k)
    put('click', T_FIT, -13, seed=4); put('success', T_CHECK, -12, seed=0, dur=1.5); put('ding', T_CHECK + 0.02, -15, seed=12)
    # ---- the Hope family: the book opens; H-O-P-E clink onto the plate
    put('whoosh', B[5] - 0.12, -14, seed=17); put('book', T_BOOK0, -13, seed=2); put('page', T_BOOK0 + 0.2, -13, seed=5)
    put('whoosh airy', T_LET - 0.4, -16, seed=37)
    for k in range(4): put('metal', T_LET + 0.1 * k, -13, seed=30 + k, dur=0.35); put('coin', T_LET + 0.1 * k + 0.01, -17, seed=k)
    put('shimmer', T_SUB4, -15, seed=0)
    # ---- Cartier: a register rings, coins pour; CURSED! pops with a spooky swell
    put('whoosh', B[6] - 0.12, -14, seed=19); put('typewriter', B[6] + 0.6, -18, seed=2)
    put('pop', T_SOLD, -13, seed=7); put('cash register', T_SOLD + 0.05, -12, seed=0, dur=1.0, off=0.5)
    for k in range(5): put('coin', T_COIN + 0.12 * k, -14, seed=8 + k)
    put('coins', T_COIN + 0.3, -13, seed=1); put('typewriter', T_COIN + 1.0, -18, seed=4)
    put('pop', T_SCARY, -12, seed=13); put('magic', T_SCARY + 0.05, -15, seed=8); put('sting', T_SCARY + 0.1, -16, seed=6, dur=1.1)
    # ---- the McLeans: the light sinks with a low tone; the photo slaps down; the photo rips apart; SOLD thumps on the paper
    put('whoosh', B[7] - 0.12, -14, seed=29); put('switch', T_GLOOM, -15, seed=7); tone(T_GLOOM, 1.2, 160, -21, 110)
    put('creak', T_SON - 0.05, -17, seed=5, dur=0.3); put('thud', T_SON + 0.3, -11, seed=3, dur=0.5); put('glass', T_SON + 0.31, -17, seed=3, dur=0.3)
    put('rip', T_APART, -10, seed=1, dur=0.6); put('paper', T_APART + 0.05, -14, seed=4, dur=0.4)
    put('whoosh airy', T_PAPER7 - 0.15, -16, seed=34); put('thud', T_PAPER7 + 0.1, -9, seed=1); put('impact', T_PAPER7 + 0.1, -13, seed=4)
    # ---- the scare board: papers slap on, MADE UP thumps; the wolves paper; a far howl swell; LIVED TO 84 thumps, a success ding
    put('whoosh', B[8] - 0.12, -14, seed=21)
    for k, tn in enumerate(T_NEWS): put('whoosh airy', tn - 0.25, -15, seed=40 + k); put('paper', tn, -11, seed=k, dur=0.4); put('newspaper', tn + 0.02, -18, seed=0, dur=0.5)
    put('whoosh airy', T_STAMP5 - 0.15, -15, seed=33); put('thud', T_STAMP5 + 0.1, -8, seed=3); put('impact', T_STAMP5 + 0.1, -12, seed=9)
    put('whoosh airy', T_WOLF - 0.28, -15, seed=43); put('paper', T_WOLF, -11, seed=3, dur=0.4); put('newspaper', T_WOLF + 0.02, -17, seed=1, dur=0.5)
    put('whoosh', T_WOLF + 0.15, -15, seed=22); noise(T_WOLF + 0.4, T_LIVED - 0.1, 300, 900, -24, swell=[0.1, 0.6, 1.0, 0.4], wob=3.0); put('sting', T_WOLF + 0.9, -17, seed=7, dur=1.2)
    put('whoosh airy', T_LIVED - 0.15, -15, seed=36); put('thud', T_LIVED + 0.1, -9, seed=2); put('success', T_LIVED + 0.12, -14, seed=0, dur=1.2)
    # ---- 1958: the package thuds down; the label, FRAGILE, the stamps thump on; $2.44
    put('whoosh airy', T_PKG - 0.35, -14, seed=45); put('box', T_PKG, -10, seed=2); put('thud', T_PKG + 0.01, -12, seed=1, dur=0.6); put('impact', T_PKG, -14, seed=2)
    put('pop', T_YEAR6, -14, seed=9); put('ding', T_YEAR6 + 0.03, -16, seed=14); put('typewriter', T_YEAR6 + 0.8, -18, seed=6); put('typewriter', T_YEAR6 + 1.3, -18, seed=7)
    put('paper', T_LABEL + 0.08, -12, seed=6, dur=0.4); put('thud', T_LABEL + 0.1, -15, seed=4); put('paper', T_FRAG + 0.08, -13, seed=8, dur=0.4); put('thud', T_FRAG + 0.1, -14, seed=0)
    for k, ts in enumerate(T_STAMPS): put('thud', ts + 0.1, -13 - k % 2, seed=k % 4, dur=0.4); put('paper', ts + 0.1, -18, seed=k, dur=0.25)
    put('pop', T_TAG6, -12, seed=11); put('coin', T_TAG6 + 0.05, -15, seed=3); put('cash register', T_TAG6 + 0.2, -17, seed=0, dur=0.8, off=0.5)
    # ---- the mailman's bad year: the crutch clatters, the photo slaps down, the house catches fire (crackle); the head-shake; CURSE clatters flat
    put('whoosh', B[11] - 0.12, -14, seed=24); put('whoosh airy', T_CRUTCH - 0.35, -16, seed=56)
    put('thud', T_CRUTCH, -11, seed=0, dur=0.5); put('creak', T_CRUTCH + 0.02, -15, seed=6, dur=0.4); put('metal', T_CRUTCH + 0.05, -18, seed=41, dur=0.3)
    put('creak', T_WIFE - 0.05, -17, seed=4, dur=0.3); put('thud', T_WIFE + 0.3, -11, seed=2, dur=0.5); put('glass', T_WIFE + 0.31, -17, seed=7, dur=0.3)
    put('whoosh', T_FIRE - 0.05, -12, seed=30); put('crackle', T_FIRE, -10, seed=2, dur=T_FLY0 - T_FIRE + 0.5); noise(T_FIRE, T_FLY0 + 0.4, 200, 2400, -23, swell=[0.3, 1.0, 1.0, 0.8])
    put('sting', T_FIRE + 0.15, -16, seed=3, dur=1.0)
    for k in range(3): put('whoosh airy', T_SHAKE0 + 0.2 * k, -18, seed=50 + k)
    put('creak', T_CURSE6, -15, seed=8, dur=0.3); put('metal', T_CURSE6 + 0.22, -12, seed=40, dur=0.5); put('thud', T_CURSE6 + 0.23, -15, seed=2)
    # ---- it flies to the last case, bursts; the lamp switches on and hums; the glow swells, pulses on "hot coal"; lights back up
    put('whoosh', T_FLY0, -11, seed=26); put('whoosh airy', T_FLY0 + 0.3, -14, seed=55); put('box', T_FLY1, -12, seed=5); put('thud', T_FLY1, -14, seed=3)
    put('rip', T_BURST, -10, seed=4, dur=0.5); put('package', T_BURST + 0.05, -14, seed=0, dur=0.8); put('paper', T_BURST + 0.1, -13, seed=9, dur=0.5)
    tone(T_BURST + 0.05, T_RISE8 - T_BURST, 110, -20, 220); put('shimmer', T_RISE8, -12, seed=1); put('click', T_RISE8, -15, seed=6)
    put('switch', T_DIM0, -12, seed=4); put('switch', T_UV, -12, seed=2)
    put('hum', T_UV + 0.05, -16, seed=3, dur=T_UVOFF - T_UV); noise(T_UV, T_UVOFF, 90, 300, -24, wob=7.0)
    put('magic', T_UV + 0.3, -13, seed=10); put('riser', T_UV + 0.1, -15, seed=2, dur=1.1); put('crackle', T_COAL - 0.2, -14, seed=3, dur=1.2)
    put('impact', T_COAL, -14, seed=11); put('sting', T_COAL + 0.05, -16, seed=8, dur=1.2)
    put('switch', T_UVOFF, -13, seed=5); put('switch', T_LUP - 0.05, -14, seed=6); put('shimmer', T_LUP + 0.2, -14, seed=2); put('crowd', T_LUP, -22, seed=4, dur=END - T_LUP)
    put('ding', END - 0.9, -14, seed=15)
    # every move between exhibits gets a whoosh, and the turns a swell, so nothing goes quiet
    for k, tt in enumerate([B[i] - 0.15 for i in range(1, 13)] + [T_WOLF - 0.05, B[10] + 0.1, T_SHAKE0 + 0.1]):
        put('whoosh airy', tt + 0.02, -16, seed=60 + k, pan=float(g_.uniform(-0.4, 0.4)))
    for tt in (B[3], B[7], B[8], B[9], B[12]):
        noise(tt - 0.7, tt + 0.05, 250, 4500, -18, swell=[0.2, 0.5, 1.0]); ticks(tt - 0.55, tt - 0.02, 12.0, -20, f0=900, f1=2600)
elif name == 'bull3d':
    # The Brazen Bull (one continuous museum shot). The turntable hums and the bull snorts steam; the lights buzz; LEGEND clanks; a pop for
    # 570 BC, a stone scrape as the bust rises, a pin taps the map; the workshop - plans unroll, the model clangs onto its stand, the door
    # creaks open, SLAMS, a padlock clicks, the fire whooshes up and crackles, the pipes pop and a brassy bellow rolls out; the board -
    # chess pieces clack, a door slams, the people clack up; the record - ?, a book, a rising line, MADE UP thumps; the map - REAL, the
    # token clatters to Carthage and back, a helmet clangs; the writer's spot comes up, a scroll unrolls; a splash, the river runs; lost -
    # the light stutters, a ghostly swell, ? and a sting.
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'senses'))
    from sfxlib import Lib as _Lib
    from scipy.signal import resample_poly as _rs
    LB = _Lib(); g_ = np.random.default_rng(97); END = B[-1] + DUR[-1]
    def rec(words, seed=0, dur=None, off=0.0, **kw):
        c = LB.find(words, **kw)
        if not c: raise LookupError(words)
        e = c[seed % min(len(c), 4)] if words != 'whoosh airy' else LB.pick(words, seed=seed, **kw); x = LB.load(e)
        a0 = int(off * 48000); x = x[a0:] if a0 < len(x) - 4800 else x
        if dur: n = min(len(x), int(dur * 48000)); x = x[:n] * np.r_[np.ones(max(0, n - 1440)), np.linspace(1, 0, min(n, 1440))][:, None]
        return _rs(x, 147, 160, axis=0).T
    def put(words, t, db, seed=0, dur=None, pan=0.0, off=0.0, **kw):
        try: M.fx_(rec(words, seed, dur, off, **kw), t, db, pan)
        except LookupError as e_: print('no sound:', e_)
    def noise(t0, t1, lo, hi, db, swell=None, pan=0.0, wob=0.0):
        n = int((t1 - t0) * SR)
        if n <= 0: return
        tt = np.arange(n) / SR; x = S.norm(S.bp(g_.standard_normal(n), lo, hi))
        if wob: x = x * (0.75 + 0.25 * np.sin(2 * np.pi * wob * tt))
        env_ = np.ones(n) if swell is None else np.interp(tt, np.linspace(0, tt[-1], len(swell)), swell)
        M.fx_(x * env_ * M.env(n, 0.05, 0.15), t0, db, pan)
    def ticks(t0, t1, rate, db, f0=2400, f1=5200):
        t = t0
        while t < t1:
            n = int(0.04 * SR); tt = np.arange(n) / SR; f = float(g_.uniform(f0, f1))
            M.fx_(np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.008), t, db - float(g_.uniform(0, 6)), float(g_.uniform(-0.5, 0.5))); t += float(g_.exponential(1.0 / rate))
    def tone(t0, dur, f, db, f1=None, pan=0.0):
        n = int(dur * SR); tt = np.arange(n) / SR; ff = np.linspace(f, f1 or f, n); ph = 2 * np.pi * np.cumsum(ff) / SR
        M.fx_(np.sin(ph) * M.env(n, 0.01, 0.08), t0, db, pan)
    def bellow(t0, dur, db, f0=118, f1=92):
        """a brassy bull bellow through pipes: a buzzy low tone gliding down, with vibrato, through a horn-ish band"""
        n = int(dur * SR); tt = np.arange(n) / SR; u = tt / tt[-1]
        f = (f0 + (f1 - f0) * u ** 0.7) * (1 + 0.012 * np.sin(2 * np.pi * 5.5 * tt)); ph = np.cumsum(f) / SR
        x = sum(np.sin(2 * np.pi * k * ph) / k ** 0.9 for k in range(1, 18))
        x = S.lp(x, 1600) + 0.5 * S.bp(x, 400, 900) + 0.08 * S.bp(g_.standard_normal(n), 200, 1200)
        M.fx_(S.norm(x) * np.interp(u, [0, 0.12, 0.7, 1], [0, 1, 0.85, 0]), t0, db)
    EV = json.load(open(os.path.join(os.environ.get('STUDIO_ROOT', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')), 'studio', 'samples', 'blender', 'bull3d', 'events.json')))
    globals().update({'T_' + k: v for k, v in EV.items()})
    M.music_drop = 13.0; M.lufs = -14.0; M.fx_under = 11.0; M.air = 0.0
    M.hype_score(bpm=92, key=50, db=-22, anchor=0.3, plan=[(0.0, B[1], 'build'), (B[1], B[2], 'light'), (B[2], B[5], 'full'), (B[5], B[7], 'light'),
                                                         (B[7], B[9] - 0.02, 'full'), (B[9] - 0.02, B[9] + 0.4, 'stop'), (B[9] + 0.4, B[13], 'full'),
                                                         (B[13], B[14], 'build'), (B[14], END, 'full')])
    put('crowd', 0.3, -29, seed=2, dur=END - 0.3); noise(0.0, END, 150, 1500, -32)
    for k in range(10): put('footsteps', 0.8 + 5.0 * k, -26, seed=k, dur=1.4, pan=float(g_.uniform(-0.6, 0.6)))
    # ---- the bull turns; steam snorts; the lights buzz; LEGEND clanks
    put('whoosh', 0.0, -12, seed=3); noise(0.0, B[1], 50, 160, -24, wob=1.5); tone(0.0, B[1], 62, -26)
    put('steam', 0.15, -19, seed=1, dur=0.6); put('steam', T_STEAM0, -12, seed=0, dur=0.9); put('hiss', T_STEAM0 + 0.05, -17, seed=1, dur=0.6)
    put('steam', T_STEAM0 + 1.4, -19, seed=2, dur=0.6)
    for k in range(6): put('electric', T_FLICK0 + 0.12 * k, -19 - (k % 2) * 3, seed=k, dur=0.12)
    put('metal', T_PLQ, -13, seed=4, dur=0.5); put('creak', T_PLQ + 0.05, -17, seed=2, dur=0.4); put('sting', T_PLQ + 0.1, -16, seed=2, dur=1.1)
    # ---- Sicily: 570 BC pops; the bust grinds up; the pin taps in
    put('whoosh', B[1] - 0.12, -14, seed=6); put('pop', T_YEAR1, -13, seed=3); put('ding', T_YEAR1 + 0.03, -17, seed=4)
    put('grind', T_BUST - 0.25, -16, seed=1, dur=0.5); put('thud', T_BUST + 0.2, -13, seed=1, dur=0.5); put('magic', T_BUST + 0.1, -18, seed=3)
    put('whoosh airy', T_PIN - 0.3, -16, seed=31); put('click', T_PIN, -11, seed=3); put('pin', T_PIN + 0.01, -15, seed=1); put('ding', T_PIN + 0.05, -16, seed=6)
    # ---- the workshop: plans unroll; the model clangs down; the door creaks, opens; SLAM; padlock; fire; pipes pop; the bellow
    put('whoosh', B[2] - 0.12, -14, seed=8); put('paper', T_SCROLL, -12, seed=2, dur=0.6); put('page', T_SCROLL + 0.2, -14, seed=3)
    put('hammer', T_SCROLL + 0.9, -19, seed=1); put('hammer', T_SCROLL + 1.35, -20, seed=2)
    put('whoosh airy', T_MODEL - 0.36, -15, seed=40); put('metal', T_MODEL, -9, seed=12, dur=0.8); put('thud', T_MODEL, -11, seed=0, dur=0.6); put('gong', T_MODEL + 0.02, -21, seed=1, dur=1.2)
    put('creak', T_HOLLOW, -14, seed=6, dur=0.8); put('metal door', T_DOOR - 0.05, -12, seed=0, dur=1.0); put('creak', T_DOOR + 0.05, -15, seed=3, dur=0.5)
    put('slam', T_SHUT, -8, seed=1, dur=0.8); put('impact', T_SHUT + 0.01, -12, seed=6); put('lock', T_LOCK, -11, seed=0, dur=0.6); put('sting', T_LOCK + 0.1, -16, seed=4, dur=1.0)
    put('whoosh', T_FIRE - 0.05, -11, seed=30); put('fire', T_FIRE, -12, seed=1, dur=B[5] - T_FIRE + 0.4); put('crackle', T_FIRE + 0.1, -13, seed=2, dur=B[5] - T_FIRE + 0.3)
    noise(T_FIRE, B[5] + 0.3, 200, 2400, -24, swell=[0.3, 1.0, 1.0, 0.7])
    for k in range(2): put('pop', T_PIPES + 0.08 * k, -14, seed=5 + k); put('metal', T_PIPES + 0.08 * k + 0.01, -18, seed=20 + k, dur=0.3)
    bellow(T_RINGS - 0.05, 1.7, -11); put('steam', T_RINGS + 0.2, -19, seed=3, dur=0.8)
    # ---- the game board: the king rattles; the inventor pawn slides in, the little door clanks; the people clack up; the king goes in
    put('whoosh', B[5] - 0.12, -14, seed=19); put('chess', B[5] + 0.6, -15, seed=1)
    for k in range(5): put('chess', T_DISG + 0.1 * k, -16 - (k % 2) * 2, seed=k + 2, dur=0.25)
    put('creak', T_INV - 0.15, -18, seed=8, dur=0.3); put('chess', T_INV, -12, seed=0); put('whoosh airy', T_INV + 0.05, -17, seed=44)
    put('whoosh airy', T_TEST, -16, seed=45); put('metal', T_TEST + 0.3, -11, seed=30, dur=0.4); put('slam', T_TEST + 0.3, -14, seed=2, dur=0.5)
    for k in range(9): put('chess', T_ROSE + 0.05 * k, -13 - (k % 3), seed=k, dur=0.3, pan=float(g_.uniform(-0.4, 0.4)))
    put('crowd', T_ROSE, -18, seed=6, dur=2.2); put('riser', T_ROSE + 0.3, -17, seed=1, dur=1.4)
    put('creak', T_KINGIN - 0.2, -17, seed=9, dur=0.3); put('chess', T_KINGIN, -12, seed=4); put('whoosh airy', T_KINGIN + 0.25, -16, seed=46)
    put('metal', T_SHUT6 + 0.12, -10, seed=31, dur=0.5); put('slam', T_SHUT6 + 0.12, -12, seed=0, dur=0.6); put('sting', T_SHUT6 + 0.2, -16, seed=5, dur=1.0)
    # ---- the record: ?, the book opens, the 500-year line rises, MADE UP thumps
    put('whoosh', B[7] - 0.12, -14, seed=21); put('pop', T_QMARK, -12, seed=6); put('magic', T_QMARK + 0.05, -18, seed=2)
    put('book', T_BOOK, -12, seed=2); put('page', T_BOOK + 0.2, -13, seed=5)
    tone(T_TL0, T_TL1 - T_TL0 + 0.2, 300, -20, 900); ticks(T_TL0, T_TL1 + 0.2, 16.0, -20); put('ding', T_TL1 + 0.15, -13, seed=8)
    put('whoosh airy', T_MADEUP - 0.15, -15, seed=33); put('thud', T_MADEUP + 0.1, -8, seed=3); put('impact', T_MADEUP + 0.1, -12, seed=9)
    # ---- the map: REAL; Carthage; the token clatters across and back; 146 BC; the helmet clangs
    put('whoosh', B[9] - 0.12, -14, seed=23); put('riser', B[9] - 0.9, -18, seed=2, dur=0.85)
    put('whoosh airy', T_REAL - 0.15, -15, seed=36); put('thud', T_REAL + 0.1, -8, seed=2); put('success', T_REAL + 0.12, -14, seed=0, dur=1.2)
    put('pop', T_CARTH, -13, seed=8); put('pop', T_CARTH + 0.12, -15, seed=9)
    for t0, d0 in ((T_CARRY, 1.1), (T_BACK, 1.0)):
        put('whoosh', t0, -14, seed=int(t0) % 9); ticks(t0, t0 + d0, 7.0, -14, f0=700, f1=1400); put('chess', t0 + d0, -12, seed=3)
    put('pop', T_YEAR10, -13, seed=10); put('ding', T_YEAR10 + 0.03, -17, seed=11)
    # ---- fills for the gaps the final check found: a clock ticking back the years, a page turn between the lines, a riser into the twist
    ticks(T_YEAR1 + 0.25, T_BUST - 0.15, 5.0, -19, 1500, 2600); put('whoosh airy', T_BUST - 0.6, -17, seed=41)
    put('page', B[7] + 1.38, -11, seed=9); put('whoosh airy', B[7] + 1.5, -13, seed=42); noise(B[7] + 1.35, B[7] + 1.95, 180, 1400, -11, swell=[0.3, 1.0, 0.4]); put('thud', B[7] + 1.6, -12, seed=5, dur=0.4)
    put('pop', B[7] + 1.8, -15, seed=7)
    put('riser', B[9] + 0.42, -14, seed=3, dur=0.7); put('impact', B[9] + 0.45, -16, seed=4)
    put('whoosh airy', T_HELM - 0.32, -15, seed=48); put('metal', T_HELM, -9, seed=14, dur=0.6); put('thud', T_HELM + 0.01, -14, seed=1, dur=0.4)
    # ---- the writer: the spot comes up; the scroll unrolls
    put('whoosh', B[11] - 0.12, -14, seed=25); put('switch', T_WRITER - 0.1, -13, seed=2); put('magic', T_WRITER + 0.1, -18, seed=5)
    put('paper', T_REMIND - 0.1, -12, seed=7, dur=0.7); put('whoosh airy', T_REMIND, -17, seed=51); put('thud', T_REMIND + 0.45, -16, seed=2, dur=0.3)
    # ---- the river: the statue splashes down; the water runs
    put('whoosh', B[12] - 0.12, -14, seed=27); put('whoosh airy', T_STATUE - 0.36, -15, seed=53)
    put('splash', T_STATUE, -10, seed=2); put('thud', T_STATUE + 0.01, -13, seed=3, dur=0.5); put('metal', T_STATUE + 0.02, -18, seed=15, dur=0.4)
    put('stream', B[12] + 0.3, -22, seed=1, dur=B[13] - B[12] + 0.3); put('river', T_RIVER, -14, seed=0, dur=B[13] - T_RIVER + 0.5); put('water', T_RIVER + 0.1, -17, seed=4, dur=1.0)
    # ---- lost: the light stutters; a ghostly swell; ? pops with a sting
    put('whoosh', B[13] - 0.12, -14, seed=29)
    for k in range(5): put('electric', T_LOST + 0.1 * k, -19 - (k % 2) * 3, seed=k + 3, dur=0.1)
    put('magic', T_LOST, -14, seed=9); put('shimmer', T_LOST + 0.1, -15, seed=2); noise(T_LOST, T_LOST + 1.5, 300, 2500, -22, swell=[0.2, 1.0, 0.3])
    put('pop', T_QM13, -12, seed=12); put('sting', T_QM13 + 0.05, -14, seed=8, dur=1.3); put('ding', END - 0.9, -14, seed=15)
    # every move between exhibits gets a whoosh, and the turns a swell, so nothing goes quiet
    for k, tt in enumerate([B[i] - 0.15 for i in (1, 2, 5, 7, 9, 11, 12, 13)] + [T_DOOR - 0.5, T_FIRE - 0.4, B[4] + 0.2, T_ROSE - 0.2]):
        put('whoosh airy', tt + 0.02, -16, seed=60 + k, pan=float(g_.uniform(-0.4, 0.4)))
    for tt in (B[3], B[6], B[8], B[9], B[13]):
        noise(tt - 0.7, tt + 0.05, 250, 4500, -18, swell=[0.2, 0.5, 1.0]); ticks(tt - 0.55, tt - 0.02, 12.0, -20, f0=900, f1=2600)
elif name == 'speed3d':
    # First-person speed (one continuous shot, seven levels). Each level: a rising build as it comes, its own sound (a car's engine and tyres,
    # a fastball's hiss, a bullet train's roar and horn, an airliner's jet whine, a fighter you can't hear coming, a bullet's crack, a meteor's
    # fire-roar) - then a hard freeze hit as it stops an inch away; a tape rewind; the slow-motion run with its sound slowed and low, a heartbeat
    # sub under it. Wind on the salt pan by day, crickets by night; the fighter's boom lands late, twice.
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'senses'))
    from sfxlib import Lib as _Lib
    from scipy.signal import resample_poly as _rs
    LB = _Lib(); g_ = np.random.default_rng(71); END = B[-1] + DUR[-1]
    def rec(words, seed=0, dur=None, off=0.0, slow=1, **kw):
        c = LB.find(words, **kw)
        if not c: raise LookupError(words)
        e = c[seed % min(len(c), 4)] if words != 'whoosh airy' else LB.pick(words, seed=seed, **kw); x = LB.load(e)
        a0 = int(off * 48000); x = x[a0:] if a0 < len(x) - 4800 else x
        if slow != 1: x = _rs(x, int(round(slow * 4)), 4, axis=0)        # slowed: longer and lower
        if dur: n = min(len(x), int(dur * 48000)); x = x[:n] * np.r_[np.ones(max(0, n - 1440)), np.linspace(1, 0, min(n, 1440))][:, None]
        return _rs(x, 147, 160, axis=0).T
    def put(words, t, db, seed=0, dur=None, pan=0.0, off=0.0, slow=1, **kw):
        try: M.fx_(rec(words, seed, dur, off, slow, **kw), t, db, pan)
        except LookupError as e_: print('no sound:', e_)
    def noise(t0, t1, lo, hi, db, swell=None, pan=0.0, wob=0.0):
        n = int((t1 - t0) * SR)
        if n <= 0: return
        tt = np.arange(n) / SR; x = S.norm(S.bp(g_.standard_normal(n), lo, hi))
        if wob: x = x * (0.75 + 0.25 * np.sin(2 * np.pi * wob * tt))
        env_ = np.ones(n) if swell is None else np.interp(tt, np.linspace(0, tt[-1], len(swell)), swell)
        M.fx_(x * env_ * M.env(n, 0.05, 0.15), t0, db, pan)
    def tone(t0, dur, f, db, f1=None, pan=0.0, harm=1):
        n = int(dur * SR); tt = np.arange(n) / SR; ff = np.linspace(f, f1 or f, n); ph = 2 * np.pi * np.cumsum(ff) / SR
        x = sum(np.sin(k * ph) / k for k in range(1, harm + 1)); M.fx_(S.norm(x) * M.env(n, 0.02, 0.1), t0, db, pan)
    def thump(t, db, f=55):
        n = int(0.5 * SR); tt = np.arange(n) / SR; M.fx_(np.sin(2 * np.pi * f * tt * (1 + 0.6 * np.exp(-tt / 0.04))) * np.exp(-tt / 0.16), t, db)
    def heart(t0, t1, db, bpm=70):
        t = t0
        while t < t1 - 0.3: thump(t, db, 50); thump(t + 0.24, db - 4, 46); t += 60.0 / bpm
    HERE_ = os.path.join(os.environ.get('STUDIO_ROOT', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')), 'studio', 'samples', 'blender', 'speed3d')
    EV = json.load(open(os.path.join(HERE_, 'events.json'))); LVS = json.load(open(os.path.join(HERE_, 'levels.json')))
    M.music_drop = 13.0; M.lufs = -14.0; M.fx_under = 11.0; M.air = 0.0
    plan = []
    for k, L in enumerate(LVS):
        i0 = B[2 * k]; plan.append((i0 if k else 0.0, L['stop'], 'build' if k < 6 else 'build'))
        plan.append((L['stop'], L['stop'] + 0.4, 'stop')); plan.append((L['stop'] + 0.4, B[2 * k + 1] + DUR[2 * k + 1] if k < 6 else EV['REVEAL'], 'full' if k >= 3 else 'light'))
    plan.append((EV['REVEAL'], END, 'full'))
    plan = [(a, b, m) for a, b, m in plan if b > a + 0.05]
    M.hype_score(bpm=118, key=50, db=-22, anchor=0.3, plan=plan)
    # ---- the air: wind over the salt pan by day, fading to crickets at night
    put('wind', 0.0, -27, seed=1, dur=36.0); noise(0.0, END, 120, 900, -33, wob=0.3)
    put('crickets', 35.0, -28, seed=1, dur=END - 35.0); put('night', 40.0, -30, seed=2, dur=END - 40.0)
    snd = {'car': [('car engine', -12, 0), ('car pass', -10, 1)], 'ball': [('whoosh', -11, 2), ('swoosh', -12, 1)], 'train': [('train pass', -10, 0), ('train horn', -12, 1)],
           'liner': [('jet engine', -11, 0), ('airplane', -12, 1)], 'jet': [], 'bullet': [('bullet whiz', -9, 0), ('crack', -12, 1)],
           'meteor': [('fire whoosh', -10, 0), ('rumble', -9, 1), ('meteor', -10, 0)]}
    for k, L in enumerate(LVS):
        nm, go, stop, r0, r1, s1 = L['nm'], L['go'], L['stop'], L['rew0'], L['rew1'], L['slow1']
        i0 = B[2 * k]
        # level up: a rising build that grows a notch each level, and a ding when the level is named
        if k:
            put('riser', i0 - 0.1, -17 + k * 0.8, seed=k, dur=max(0.8, stop - i0 + 0.1)); put('ding', i0 + 0.05, -15, seed=k)
            tone(i0, stop - i0, 70 + 8 * k, -24 + k, 140 + 30 * k, harm=3)
        # the real run
        run = max(0.35, stop - go)
        for w, db, sd in snd[nm]: put(w, max(0.0, stop - run - 0.15), db, seed=sd, dur=run + 0.3)
        if nm == 'ball': put('glove', stop - 0.02, -14, seed=0, dur=0.4)
        if nm == 'bullet': put('gunshot', go - 0.05, -24, seed=0, dur=0.6, pan=0.0)   # a far-off crack, then the snap as it arrives
        if nm == 'jet': noise(go, stop, 40, 200, -26, swell=[0.2, 0.6, 1.0])           # you can't hear it coming - just a low pressure swell
        # the freeze: a hard hit and a sub drop, a whoosh into it
        put('whoosh', stop - 0.22, -12, seed=k); put('impact', stop, -8 - (k >= 5) * 1.5, seed=k % 4); thump(stop, -9, 45)
        put('freeze', stop + 0.02, -15, seed=k % 4, dur=0.8)
        if nm == 'meteor': put('braam', stop, -10, seed=0, dur=2.0); put('explosion', stop + 0.02, -15, seed=1, dur=1.2)
        # the frozen hold till the rewind: a low pressure drone, a heartbeat, a short riser into the rewind (no dead air)
        noise(stop + 0.1, r0 + 0.15, 50, 380, -17, swell=[1.0, 0.75, 1.0]); heart(stop + 0.3, r0, -15, 72 + 4 * k); put('riser', r0 - 0.45, -16, seed=k + 2, dur=0.5)
        if r0 - stop > 1.2:      # a long hold (the car): a ticking clock and a brain-whir under the line
            for j in range(int((r0 - stop - 0.4) / 0.25)): put('tick', stop + 0.35 + 0.25 * j, -16 - (j % 2) * 3, seed=j % 4, dur=0.12)
            tone(stop + 0.4, r0 - stop - 0.3, 220, -20, 330, harm=4); put('glitch', r0 - 0.7, -17, seed=3, dur=0.35)
        # rewind
        put('tape rewind', r0, -12, seed=k % 3, dur=r1 - r0 + 0.1); put('reverse', r0, -15, seed=k, dur=r1 - r0 + 0.15)
        # the slow-motion run: its own sound slowed down and low, a heartbeat under it, then the freeze again
        sw = max(0.6, s1 - r1)
        for w, db, sd in snd[nm][:1] or [('whoosh', -12, 3)]: put(w, r1, db - 2, seed=sd, dur=sw, slow=3)
        put('swell', r1, -18, seed=k, dur=sw); heart(r1 + 0.1, s1, -17, 66 + 6 * k)
        put('whoosh', s1 - 0.3, -13, seed=k + 5, slow=2); put('impact', s1, -10, seed=(k + 1) % 4); thump(s1, -11, 42)
    # the fighter's boom lands late - and again in slow motion on "hear it"
    put('sonic boom', EV['BOOM'][0], -7, seed=0, dur=2.0); put('boom', EV['BOOM'][0] + 0.02, -12, seed=1, dur=1.5)
    put('sonic boom', EV['BOOM'][1], -9, seed=1, dur=1.8, slow=2)
    put('rumble', EV['BOOM'][1] + 0.1, -11, seed=2, dur=1.4); noise(EV['BOOM'][1], EV['BOOM'][1] + 1.1, 40, 300, -15, swell=[1.0, 0.6])
    # facts get a small hit each
    for tk in ('HALF', 'TWICE', 'QUART', 'BIG', 'FIELD', 'SOUND', 'FILLS', 'GUESS', 'MILES'):
        put('pop', EV[tk] - 0.05, -17, seed=hash(tk) % 5)
    # moves between lanes: a whoosh each
    for k in range(6): put('whoosh airy', LVS[k]['slow1'] + 0.4, -15, seed=40 + k)
    # the shooting star, the look up, and the big pull-back
    put('whoosh airy', EV['LOOKUP'], -15, seed=50); put('magic', EV['STAR'] - 0.2, -15, seed=2); put('shimmer', EV['STAR'], -18, seed=1, dur=1.6)
    put('riser', EV['REVEAL'] - 0.6, -14, seed=3, dur=0.9); put('impact', EV['REVEAL'] + 0.3, -11, seed=2); put('sting', EV['REVEAL'] + 0.35, -15, seed=3, dur=1.4)
    put('pop', END - 2.4, -15, seed=1); put('ding', END - 2.35, -16, seed=2)
elif name == 'bridle3d':
    # The scold's bridle (one museum shot). Every sound is the real sound of the thing on screen: the iron halves creak on their hinge
    # and clank shut, the padlock clicks; a scrape as the plate presses, a ping for the spike; pub walla on gossip / argue / talk back;
    # a map pin; a market for the stall, a coin clink as the scale tips, the bridle clanks on, footsteps, a chain rattles, the hourglass
    # thunks over and sand runs; a booing crowd, footsteps on the street, squishy hits for the things thrown; paper for the husband's note,
    # a stamp thump; a book opens, NOT LEGAL thumps, a church bell for the church court; a clock ticks the years on the timeline, ENDED
    # thumps; a pin; a gavel bangs twice. A quiet museum hall under it all, the music low.
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'senses'))
    from sfxlib import Lib as _Lib
    from scipy.signal import resample_poly as _rs
    LB = _Lib(); g_ = np.random.default_rng(53); END = B[-1] + DUR[-1]
    def src(sub):
        c = [e for e in LB.items if sub.lower() in e['src'].lower()]
        if not c: raise LookupError(sub)
        return sorted(c, key=lambda e: e['src'])[0]
    def clip(sub, dur=None, off=0.0, peak=False):
        x = LB.load(src(sub))
        if peak:                                        # start a little before the loudest hit, so the hit lands on the cue
            env_ = np.abs(x).max(1); pk = int(np.argmax(env_)); off = max(0.0, pk / 48000 - 0.012)
        a0 = int(off * 48000); x = x[a0:] if a0 < len(x) - 2400 else x
        if dur: n = min(len(x), int(dur * 48000)); x = x[:n] * np.r_[np.ones(max(0, n - 1440)), np.linspace(1, 0, min(n, 1440))][:, None]
        return _rs(x, 147, 160, axis=0).T
    def at(sub, t, db, dur=None, off=0.0, peak=False, pan=0.0):
        if dur is not None and dur < 0.08: return
        try: M.fx_(clip(sub, dur, off, peak), t - (0.012 if peak else 0.0), db, pan)
        except LookupError as e_: print('no sound:', e_)
    def put(words, t, db, seed=0, dur=None, pan=0.0):
        c = LB.find(words)
        if not c: print('no sound:', words); return
        x = LB.load(c[seed % min(len(c), 4)])
        if dur: n = min(len(x), int(dur * 48000)); x = x[:n] * np.r_[np.ones(max(0, n - 1440)), np.linspace(1, 0, min(n, 1440))][:, None]
        M.fx_(_rs(x, 147, 160, axis=0).T, t, db, pan)
    EV = json.load(open(os.path.join(os.environ.get('STUDIO_ROOT', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')), 'studio', 'samples', 'blender', 'bridle3d', 'events.json')))
    globals().update({'T_' + k: v for k, v in EV.items()})
    M.music_drop = 13.0; M.lufs = -14.0; M.fx_under = 11.0; M.air = 0.0
    M.hype_score(bpm=92, key=50, db=-25, anchor=T_NEVER, plan=[(0.0, B[2], 'light'), (B[2], B[7] - 0.4, 'full'), (B[7] - 0.4, B[7] + 0.3, 'stop'),
                                                             (B[7] + 0.3, B[11], 'full'), (B[11], END, 'light')])
    IRON_CLOSE = 'Woodstove, Door, Iron, Close'; TAP = 'Metal Old File Impact Tap Against Tire Iron'; HINGE = 'DOORGate_Wooden Metal Hinge Creaks'
    LOCK = 'Cabin,frontdoor,deadbolt,lock'; LATCH = 'MECHLtch_Click Deep Mechanism Latch'; RING = 'Metal_Ringout_MKH8060_14'
    SMALLMET = 'Antique Measuring Tape'; CHAIN = 'METAL CHAIN Old Barn'; WOOD = 'WOODImpt_Drops20_InMotionAudio'; SAND = 'Stone Sand Trickle Reverberant'
    BOO = 'Crowd,Bar  Pub,Male,Boo'; PUB = 'Pub Walla, Crowd, Bar'; MARKET = 'Outdoor Market, People, Sellers'; MUSEUM = 'Crowd Interior Hall Museum Footsteps'
    SQ = 'Squishes_Orange_3'; MUD = 'mud_splat_heavy_03'; PAGE = 'Encyclopedia Glossy Page Turn'; BOOKOPEN = 'Book, Open, Paper'; SHUT = 'shut_small_book_002'
    BELL = 'Church Bells, Near Distance, In Church Tower'; TICKS = 'CLOCKTick_InsJ_Clock-12_Ticking_Multi_LOOP'; HEAVYWOOD = "Wooden Hit, Dark, Heavy Hit"
    POP = 'Interface Pop High Short'; STEP = 'PM_SDNG_Single_Step_Footstep_46'; PAPER = 'A4-PAPER-BALL_Drop_1'
    # ---- the room: a quiet museum hall all the way through
    for k in range(int(END // 7.5) + 1): at(MUSEUM, 7.5 * k, -33, dur=7.9, off=0.0)
    # ---- exhibit 0: the halves creak round on the hinge and CLANK shut; the padlock; the head goes see-through; scrape; spike; 'not a word'
    at(HINGE, 0.0, -13, dur=T_SNAP + 0.05, off=1.2); put('whoosh airy', 0.05, -20, seed=2)
    at(IRON_CLOSE, T_SNAP, -7, dur=1.6, peak=True); at(TAP, T_SNAP + 0.01, -14, peak=True)
    at(LATCH, T_LOCK - 0.05, -12); at(LOCK, T_LOCK + 0.08, -10, peak=True); at(SMALLMET, T_LOCK + 0.25, -18, dur=0.4)
    put('sting', T_NAME0 + 0.1, -18, seed=2, dur=1.2)
    put('whoosh', B[1] - 0.12, -15, seed=3); put('whoosh airy', T_GHOST - 0.05, -17, seed=5)
    at(SMALLMET, T_PRESS - 0.05, -11, dur=0.45); at(TAP, T_PRESS + 0.25, -15, peak=True)
    at(RING, T_SPIKE, -12, peak=True); at(LATCH, T_SPIKE + 0.02, -16)
    noise_t0 = T_SPIKE + 0.5
    # ---- exhibit 1: the ladies; gossip / argue / talk back each get a pop and a burst of talk
    put('whoosh', B[2] - 0.12, -14, seed=6); at(WOOD, B[2] + 0.55, -17)
    at(PUB, B[2] + 0.4, -24, dur=T_G1 - B[2] - 0.3, off=2.0)
    for k, (tk, off_) in enumerate(((T_G1, 0.5), (T_G2, 3.1), (T_G3, 5.4))):
        at(POP, tk - 0.05, -12); at(PUB, tk, -15, dur=0.55, off=off_)
    at(BOO, T_G3 + 0.35, -19, dur=0.7, off=0.6)
    # ---- exhibit 2: the pin taps into Edinburgh; 1567 pops
    put('whoosh', B[3] - 0.12, -14, seed=8); put('whoosh airy', T_PIN2 - 0.3, -17, seed=31)
    at(LATCH, T_PIN2, -12); at(TAP, T_PIN2 + 0.02, -20, peak=True); at(POP, T_YEAR2, -12); put('ding', T_YEAR2 + 0.03, -17, seed=4)
    at(PAGE, B[3] + 0.6, -20)
    # ---- exhibit 3: a market; her complaint; the scale tips with a coin clink; the bridle clanks on; steps; the chain; the hourglass
    put('whoosh', B[4] - 0.12, -14, seed=10)
    at(MARKET, B[4] + 0.2, -22, dur=B[5] - B[4] + 0.1, off=1.0)
    at(POP, T_SAID - 0.05, -12); at(PUB, T_SAID + 0.05, -19, dur=0.6, off=7.0)
    at(SMALLMET, T_CHEAT - 0.05, -12, dur=0.4); put('coin', T_CHEAT + 0.25, -14, seed=1, dur=0.5)
    at(TAP, T_LOCKED, -10, peak=True); at(LATCH, T_LOCKED + 0.08, -14)
    for k in range(4): at(STEP, T_LOCKED + 0.4 + 0.22 * k, -17 - (k % 2) * 2, peak=True)
    at(CHAIN, T_FIXED - 0.05, -10, dur=1.2)
    at(WOOD, T_HOUR + 0.35, -11); at(SAND, T_HOUR + 0.45, -19, dur=B[5] - T_HOUR + 0.2, off=1.0)
    # ---- exhibit 4: footsteps down the street; the crowd boos; squishy hits
    put('whoosh', B[5] - 0.12, -14, seed=12)
    at(PUB, B[5] + 0.3, -21, dur=T_JEER - B[5], off=9.0)
    for k in range(9): at(STEP, B[5] + 0.45 + 0.3 * k, -15 - (k % 2) * 2, peak=True, pan=-0.3 + 0.07 * k)
    at(BOO, T_JEER - 0.1, -10, dur=B[6] - T_JEER + 0.3, off=0.0)
    for k in range(8):
        tl = T_THREW + 0.17 * k + 0.42
        put('whoosh airy', tl - 0.32, -22, seed=60 + k); at(SQ if k % 2 else MUD, tl, -13 - (k % 3), dur=0.45, peak=True, pan=float(g_.uniform(-0.3, 0.3)))
    # ---- exhibit 5: the husband's note slides over; YES thumps; the bridle clanks onto his wife
    put('whoosh', B[6] - 0.12, -14, seed=14)
    at(PAGE, T_ASK - 0.15, -12); put('whoosh airy', T_ASK, -18, seed=70)
    at(SHUT, T_PUT - 0.1, -9, peak=True); at(TAP, T_WIFE, -10, peak=True); at(LATCH, T_WIFE + 0.06, -14)
    at(PUB, B[6] + 0.3, -26, dur=T_ASK - B[6], off=12.0)
    # ---- exhibit 6: the book opens; NOT LEGAL thumps; the town hall and the church pop up (the church with its bell); the bridle
    put('whoosh', B[7] - 0.12, -14, seed=16)
    at(BOOKOPEN, T_BOOK - 0.05, -11, dur=1.3); at(PAGE, T_BOOK + 0.45, -16)
    at(SHUT, T_NEVER, -6, peak=True); put('impact', T_NEVER + 0.01, -15, seed=6)
    put('whoosh', T_COUNCIL - 0.55, -15, seed=17)
    at(WOOD, T_COUNCIL + 0.15, -12); at(POP, T_COUNCIL, -15)
    at(WOOD, T_CHURCH + 0.15, -13); at(BELL, T_CHURCH + 0.1, -13, dur=1.8, off=0.0)
    at(TAP, T_USED + 0.1, -12, peak=True); at(POP, T_USED, -15)
    # ---- exhibit 7: a clock ticks the years along; 1856 dings; on to 1967; ENDED thumps
    put('whoosh', B[8] - 0.12, -14, seed=18)
    at(TICKS, T_TL0, -13, dur=T_TL1 - T_TL0 + 0.3); put('ding', T_TL1 + 0.15, -14, seed=8)
    at(PAGE, T_TL1 + 0.8, -20)
    at(TICKS, T_TL2 - 0.3, -12, dur=T_TL3 - T_TL2 + 0.3, off=0.5); put('ding', T_TL3, -15, seed=9)
    at(SHUT, T_ENDED, -6, peak=True); put('impact', T_ENDED + 0.01, -14, seed=4)
    at(TICKS, B[8] + 0.6, -22, dur=T_TL0 - B[8] - 0.5, off=1.5); at(TICKS, T_TL1 + 0.5, -21, dur=T_TL2 - T_TL1 - 0.8, off=2.0)
    # ---- exhibit 8: the pin; 1970 CHARGED; the gavel bangs twice; 1972 THROWN OUT; follow
    put('whoosh', B[10] + 0.2, -14, seed=20)
    at(LATCH, T_PIN8, -12); at(TAP, T_PIN8 + 0.02, -20, peak=True)
    at(POP, T_CHARGED, -12); at(PAPER, T_CHARGED + 0.05, -16)
    for tb in (T_JUDGE + 0.25, T_THREW8): at(HEAVYWOOD, tb, -7, dur=0.9, peak=True)
    at(POP, T_THREW8 + 0.1, -13); put('sting', T_THREW8 + 0.15, -17, seed=5, dur=1.2)
    put('whoosh', T_FOLLOW - 0.15, -14, seed=22); put('success', T_FOLLOW + 0.1, -16, seed=0, dur=1.4)
elif name == 'guillo3d':
    # The guillotine (one museum shot). Every sound is the real sound of the thing on screen: the blade's iron sliding down the grooves
    # and its heavy thud into the lunette, a puff of dust; MYTH stamps thump; an assembly murmur for 1789, the brass balance swings and
    # settles; a pencil on the drawing, a harpsichord flourish (plucked strings, synthesised), little taps as the model goes up; map pins;
    # the headstone grinds up out of the table; a letter, NO thumps, the name sign creaks round; a clock ticks the years on the timeline,
    # a projector runs for 1977 and popcorn rustles; ENDED thumps. A quiet museum hall under it all, the music low.
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'senses'))
    from sfxlib import Lib as _Lib
    from scipy.signal import resample_poly as _rs
    LB = _Lib(); g_ = np.random.default_rng(57); END = B[-1] + DUR[-1]
    def src(sub):
        c = [e for e in LB.items if sub.lower() in e['src'].lower()]
        if not c: raise LookupError(sub)
        return sorted(c, key=lambda e: e['src'])[0]
    def clip(sub, dur=None, off=0.0, peak=False):
        x = LB.load(src(sub))
        if peak:
            env_ = np.abs(x).max(1); pk = int(np.argmax(env_)); off = max(0.0, pk / 48000 - 0.012)
        a0 = int(off * 48000); x = x[a0:] if a0 < len(x) - 2400 else x
        if dur: n = min(len(x), int(dur * 48000)); x = x[:n] * np.r_[np.ones(max(0, n - 1440)), np.linspace(1, 0, min(n, 1440))][:, None]
        return _rs(x, 147, 160, axis=0).T
    def at(sub, t, db, dur=None, off=0.0, peak=False, pan=0.0):
        if dur is not None and dur < 0.08: return
        try: M.fx_(clip(sub, dur, off, peak), t - (0.012 if peak else 0.0), db, pan)
        except LookupError as e_: print('no sound:', e_)
    def put(words, t, db, seed=0, dur=None, pan=0.0):
        c = LB.find(words)
        if not c: print('no sound:', words); return
        x = LB.load(c[seed % min(len(c), 4)])
        if dur: n = min(len(x), int(dur * 48000)); x = x[:n] * np.r_[np.ones(max(0, n - 1440)), np.linspace(1, 0, min(n, 1440))][:, None]
        M.fx_(_rs(x, 147, 160, axis=0).T, t, db, pan)
    def harpsi(t, notes, db, step=0.085):
        n_ = int((step * len(notes) + 1.4) * SR); y = np.zeros(n_)
        for k, m_ in enumerate(notes):
            v = S.karplus(m_, 1.3, 0.95, 0.9955); v2 = S.karplus(m_ + 12, 0.8, 1.0, 0.993); v[:len(v2)] += 0.35 * v2
            a0 = int(k * step * SR); y[a0:a0 + len(v)] += v[:n_ - a0]
        y = y / (np.abs(y).max() + 1e-9); M.fx_(np.stack([y, y]), t, db)
    EV = json.load(open(os.path.join(os.environ.get('STUDIO_ROOT', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')), 'studio', 'samples', 'blender', 'guillo3d', 'events.json')))
    globals().update({'T_' + k: v for k, v in EV.items()})
    M.music_drop = 13.0; M.lufs = -14.0; M.fx_under = 11.0; M.air = 0.0
    M.hype_score(bpm=92, key=50, db=-25, anchor=T_TWIST, plan=[(0.0, B[1], 'light'), (B[1], B[8] - 0.4, 'full'), (B[8] - 0.4, B[8] + 0.35, 'stop'),
                                                             (B[8] + 0.35, B[11], 'full'), (B[11], END, 'light')])
    SCRAPE = 'METLFric_SWING SCRAPE Swift Melee Weapon Swing With A Long Blade 14'; HEAVYWOOD = "Wooden Hit, Dark, Heavy Hit"; IRON_CLOSE = 'Woodstove, Door, Iron, Close'
    TAP = 'Metal Old File Impact Tap Against Tire Iron'; LATCH = 'MECHLtch_Click Deep Mechanism Latch'; SMALLMET = 'Antique Measuring Tape'
    WOOD = 'WOODImpt_Drops20_InMotionAudio'; PUB = 'Pub Walla, Crowd, Bar'; MUSEUM = 'Crowd Interior Hall Museum Footsteps'
    PAGE = 'Encyclopedia Glossy Page Turn'; BOOKOPEN = 'Book, Open, Paper'; SHUT = 'shut_small_book_002'; TICKS = 'CLOCKTick_InsJ_Clock-12_Ticking_Multi_LOOP'
    POP = 'Interface Pop High Short'; PENCIL = 'Writing With Pencil 04'; ROCK = 'Rock_Impact_Slide_Wood_Cave_MONO_04'; DUST = 'dirt_collapse_05'
    PROJ = 'Projector_Antique_A_Run_01'; POPCORN = 'take_many_popcorn_from_bag_001'; CREAK = 'DOORGate_Wooden Metal Hinge Creaks'
    # ---- the room: a quiet museum hall all the way through
    for k in range(int(END // 7.5) + 1): at(MUSEUM, 7.5 * k, -33, dur=7.9, off=0.0)
    # ---- exhibit 0: the blade is already coming down: iron hissing down the grooves, a whoosh, then the THUD; dust; the name
    at(SCRAPE, 0.0, -12, dur=T_CRASH + 0.05, off=0.0); put('whoosh', 0.0, -16, seed=1, dur=T_CRASH + 0.1)
    at(HEAVYWOOD, T_CRASH, -4, dur=1.2, peak=True); at(IRON_CLOSE, T_CRASH + 0.01, -9, dur=1.4, peak=True); put('impact', T_CRASH, -13, seed=6)
    at(DUST, T_CRASH + 0.05, -20, dur=1.0)
    at(CREAK, T_CRASH + 0.75, -11, dur=1.0, off=0.0); put('whoosh', T_NAME0 - 0.75, -12, seed=2); put('whoosh airy', T_NAME0 - 0.8, -11, seed=31, dur=0.9)   # the rope settles as the camera pulls back
    put('sting', T_NAME0 + 0.1, -18, seed=2, dur=1.2)
    # ---- exhibit 1: Dr. Guillotin; MYTH #1 pops; the MYTH stamp thumps
    put('whoosh', B[1] - 0.12, -14, seed=3); at(WOOD, B[1] + 0.6, -18)
    at(POP, T_DOC, -14); at(PAGE, (T_DOC + T_MYTH1) / 2, -14); put('riser', T_MYTH1 - 1.1, -19, seed=0, dur=1.1)   # the name plate, then a lift into MYTH #1
    at(POP, T_MYTH1, -12); put('ding', T_MYTH1 + 0.03, -18, seed=4)
    at(SHUT, T_NEVER1, -6, peak=True); put('impact', T_NEVER1 + 0.01, -15, seed=6)
    # ---- exhibit 2: an assembly murmur; the card; 1789; the balance swings level with brass clinks
    put('whoosh', B[2] - 0.12, -14, seed=6)
    at(PUB, B[2] + 0.3, -25, dur=B[3] - B[2] - 0.2, off=2.0)
    at(POP, T_AGAINST, -12); at(PAPER_ := 'A4-PAPER-BALL_Drop_1', T_AGAINST + 0.05, -18)
    at(POP, T_Y1789, -12); put('ding', T_Y1789 + 0.03, -17, seed=4)
    put('crowd murmur', T_Y1789 + 0.3, -20, seed=0, dur=2.0)                                   # the 1789 assembly stirs, then a gavel-like knock
    for k in range(2): at(HEAVYWOOD, T_Y1789 + 1.25 + 0.22 * k, -17 - k, dur=0.4, peak=True)
    at(PAGE, (T_Y1789 + T_QUICK) / 2 + 0.3, -17); at(SMALLMET, T_QUICK - 0.1, -14, dur=0.4); at(TAP, T_QUICK + 0.05, -15, peak=True)   # the balance wobbles
    at(SMALLMET, T_SAME - 0.2, -12, dur=0.5); put('coin', T_SAME + 0.15, -14, seed=1, dur=0.5); at(TAP, T_SAME + 0.35, -18, peak=True)
    at(POP, T_RICH, -13)
    # ---- exhibit 3: a pencil on the drawing; a harpsichord flourish; taps as the model goes up; LOUISETTE
    put('whoosh', B[3] - 0.12, -14, seed=8); at(POP, T_SURGEON, -13)
    at(PENCIL, T_DREW, -11, dur=1.6)
    put('whoosh', T_HARP - 0.45, -16, seed=9)
    harpsi(T_HARP, [62, 65, 69, 74, 77, 74, 69, 81], -12)
    for k in range(6): at(WOOD if k % 2 else TAP, T_BUILT + 0.15 * k, -13 - (k % 2) * 2, peak=(k % 2 == 0))
    at(POP, T_LOUISETTE, -11); put('ding', T_LOUISETTE + 0.03, -15, seed=5); harpsi(T_LOUISETTE + 0.15, [74, 77, 81], -17, 0.07)
    # ---- exhibit 4: two pins tap into the map; the old machines thump down; 200+ YEARS
    put('whoosh', B[5] - 0.12, -14, seed=10)
    for tp in (T_ENG, T_SCOT): put('whoosh airy', tp - 0.3, -18, seed=31); at(LATCH, tp, -12); at(TAP, tp + 0.02, -20, peak=True)
    for k in range(2): at(WOOD, T_MACH + 0.2 * k + 0.12, -11 - k)
    at(POP, T_EARLIER, -12); put('ding', T_EARLIER + 0.03, -16, seed=6)
    # ---- exhibit 5: MYTH #2; the stamp; the headstone grinds up out of the table; NATURAL CAUSES
    put('whoosh', B[6] - 0.12, -14, seed=12)
    at(POP, T_MYTH2, -12); at(PAGE, T_MYTH2 + 0.3, -19)
    at(SHUT, T_NEVER2, -6, peak=True); put('impact', T_NEVER2 + 0.01, -15, seed=5)
    at(ROCK, T_DIED - 0.1, -10, dur=0.9); at(HEAVYWOOD, T_DIED + 0.45, -13, dur=0.6, peak=True)
    at(POP, T_Y1814 + 0.2, -13)
    # ---- exhibit 6: the family hops; the letter flies; NO thumps; the name sign creaks round
    put('whoosh', B[7] - 0.12, -14, seed=14)
    for k in range(3): at(WOOD, T_FAMILY + 0.12 + 0.1 * k, -19 - k)
    at(PAGE, T_ASK7 - 0.15, -12); put('whoosh airy', T_ASK7, -17, seed=70)
    at(SHUT, T_NO7, -6, peak=True); put('impact', T_NO7 + 0.01, -15, seed=7)
    at(CREAK, T_CHANGED - 0.05, -13, dur=0.6, off=1.2); put('whoosh', T_CHANGED, -18, seed=15); at(WOOD, T_CHANGED + 0.5, -13)
    # ---- exhibit 7: the clock ticks the years along the bar; NEARLY 200 YEARS; 1977; the projector runs, popcorn rustles
    put('whoosh', B[8] - 0.12, -14, seed=18)
    put('impact', T_TWIST, -13, seed=3); put('boom', T_TWIST + 0.02, -19, seed=1, dur=1.0)    # the twist lands
    at(TICKS, B[8] + 0.5, -16, dur=T_KEPT - B[8] - 0.4, off=1.5); at(TICKS, T_KEPT, -12, dur=T_YEARS - T_KEPT + 0.3, off=0.5)
    at(POP, T_YEARS, -11); put('ding', T_YEARS + 0.03, -15, seed=8)
    at(TICKS, T_YEARS + 0.5, -20, dur=T_Y1977 - T_YEARS - 0.5, off=3.0)
    at(SHUT, T_Y1977, -9, peak=True); put('ding', T_Y1977 + 0.05, -15, seed=9)
    put('whoosh', T_STAR - 0.8, -15, seed=19)
    at(PROJ, T_STAR + 0.05, -12, dur=B[10] - T_STAR + 0.2, off=0.5); at(POP, T_STAR + 0.05, -14); at(POPCORN, T_STAR + 0.35, -13, dur=1.0)
    # ---- exhibit 8: ENDED thumps; 1981; follow
    put('whoosh', B[10] - 0.2, -14, seed=20)
    at(BOOKOPEN, B[10] + 0.2, -16, dur=0.8)
    at(SHUT, T_ENDED, -5, peak=True); put('impact', T_ENDED + 0.01, -14, seed=4)
    at(POP, T_Y1981, -12); put('sting', T_Y1981 + 0.1, -17, seed=5, dur=1.2)
    put('whoosh', T_FOLLOW - 0.15, -14, seed=22); put('success', T_FOLLOW + 0.1, -16, seed=0, dur=1.4)
elif name == 'mort3d':
    # The mortsafe (one museum shot). Every sound is the real sound of the thing on screen: the iron cage rattles as it drops, clangs and
    # thumps into the turf; a phone ping for the post, the little vampire cage rattles, MYTH thumps; the spade clangs off the bars, a
    # murmur of students; a book and a page for the law; night: crickets, an owl, a spade biting dirt, the cart's wheel creaks away;
    # the cage clangs down and the padlock clicks; calendar pages flip, the cage is lifted and set down; the twist hits, a red X thumps,
    # chalk squeaks the tally, coins; a newspaper, the coffin slides, a door creaks; PASSED thumps; a light switch and the case lights.
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'senses'))
    from sfxlib import Lib as _Lib
    from scipy.signal import resample_poly as _rs
    LB = _Lib(); g_ = np.random.default_rng(57); END = B[-1] + DUR[-1]
    def src(sub):
        c = [e for e in LB.items if sub.lower() in e['src'].lower()]
        if not c: raise LookupError(sub)
        return sorted(c, key=lambda e: e['src'])[0]
    def clip(sub, dur=None, off=0.0, peak=False):
        x = LB.load(src(sub))
        if peak:
            env_ = np.abs(x).max(1); pk = int(np.argmax(env_)); off = max(0.0, pk / 48000 - 0.012)
        a0 = int(off * 48000); x = x[a0:] if a0 < len(x) - 2400 else x
        if dur: n = min(len(x), int(dur * 48000)); x = x[:n] * np.r_[np.ones(max(0, n - 1440)), np.linspace(1, 0, min(n, 1440))][:, None]
        return _rs(x, 147, 160, axis=0).T
    def at(sub, t, db, dur=None, off=0.0, peak=False, pan=0.0):
        if dur is not None and dur < 0.08: return
        try: M.fx_(clip(sub, dur, off, peak), t - (0.012 if peak else 0.0), db, pan)
        except LookupError as e_: print('no sound:', e_)
    def put(words, t, db, seed=0, dur=None, pan=0.0):
        c = LB.find(words)
        if not c: print('no sound:', words); return
        x = LB.load(c[seed % min(len(c), 4)])
        if dur: n = min(len(x), int(dur * 48000)); x = x[:n] * np.r_[np.ones(max(0, n - 1440)), np.linspace(1, 0, min(n, 1440))][:, None]
        M.fx_(_rs(x, 147, 160, axis=0).T, t, db, pan)
    def harpsi(t, notes, db, step=0.085):
        n_ = int((step * len(notes) + 1.4) * SR); y = np.zeros(n_)
        for k, m_ in enumerate(notes):
            v = S.karplus(m_, 1.3, 0.95, 0.9955); v2 = S.karplus(m_ + 12, 0.8, 1.0, 0.993); v[:len(v2)] += 0.35 * v2
            a0 = int(k * step * SR); y[a0:a0 + len(v)] += v[:n_ - a0]
        y = y / (np.abs(y).max() + 1e-9); M.fx_(np.stack([y, y]), t, db)
    EV = json.load(open(os.path.join(os.environ.get('STUDIO_ROOT', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')), 'studio', 'samples', 'blender', 'mort3d', 'events.json')))
    globals().update({'T_' + k: v for k, v in EV.items()})
    M.music_drop = 13.0; M.lufs = -13.6; M.fx_under = 11.0; M.air = 0.0
    M.hype_score(bpm=90, key=48, db=-25, anchor=T_TWIST, plan=[(0.0, B[1], 'light'), (B[1], B[7] - 0.4, 'full'), (B[7] - 0.4, B[7] + 0.35, 'stop'),
                                                             (B[7] + 0.35, B[11], 'full'), (B[11], END, 'light')])
    SCRAPE = 'METLFric_SWING SCRAPE Swift Melee Weapon Swing With A Long Blade 14'; HEAVYWOOD = "Wooden Hit, Dark, Heavy Hit"; IRON_CLOSE = 'Woodstove, Door, Iron, Close'
    TAP = 'Metal Old File Impact Tap Against Tire Iron'; LATCH = 'MECHLtch_Click Deep Mechanism Latch'; SMALLMET = 'Antique Measuring Tape'
    WOOD = 'WOODImpt_Drops20_InMotionAudio'; PUB = 'Pub Walla, Crowd, Bar'; MUSEUM = 'Crowd Interior Hall Museum Footsteps'
    PAGE = 'Encyclopedia Glossy Page Turn'; BOOKOPEN = 'Book, Open, Paper'; SHUT = 'shut_small_book_002'; TICKS = 'CLOCKTick_InsJ_Clock-12_Ticking_Multi_LOOP'
    POP = 'Interface Pop High Short'; PENCIL = 'Writing With Pencil 04'; ROCK = 'Rock_Impact_Slide_Wood_Cave_MONO_04'; DUST = 'dirt_collapse_05'
    PROJ = 'Projector_Antique_A_Run_01'; POPCORN = 'take_many_popcorn_from_bag_001'; CREAK = 'DOORGate_Wooden Metal Hinge Creaks'
    GATE = 'DOORMetl_Big Metal Gate Open Close 03'; RATTLE = 'METLCrsh_Drop Fall Metal Rattle Scrap Debris_06'; DIRT = 'impact_gritty_grit_sandy_dirt_dig_shovel'
    PING = 'Analog Synthesized UI - Confirm Notification 21'; CRICKETS = '20 meadow night ambience, crickets'; OWL = 'Owls 2016 Owl Chirp + Flyby'
    CHALK = 'applying_rubbing_squeaking_chalk_to_Cue_Stick_18'; COINS = 'handling_coins_7'; NEWS = 'Newspaper Static Foley Rummage'; SWITCH = 'MECHClik_USALightSwitch_On05'
    # ---- the room: a quiet museum hall (the night case gets crickets instead)
    for k in range(int(END // 7.5) + 1):
        if not (B[4] - 1.0 < 7.5 * k < B[5]): at(MUSEUM, 7.5 * k, -33, dur=7.9, off=0.0)
    # ---- exhibit 0: the cage is already dropping: iron rattles and a rush of air, then the CLANG into the turf; the name
    at(RATTLE, 0.0, -15, dur=T_DROP + 0.05, off=0.0); put('whoosh', 0.0, -15, seed=1, dur=T_DROP + 0.1)
    at(GATE, T_DROP, -5, dur=1.4, peak=True); at(IRON_CLOSE, T_DROP + 0.01, -8, dur=1.2, peak=True); at(HEAVYWOOD, T_DROP, -8, dur=0.8, peak=True)
    at(DIRT, T_DROP + 0.02, -12, peak=True); put('impact', T_DROP, -13, seed=6)
    at(RATTLE, T_DROP + 0.3, -18, dur=1.2, off=0.6)
    put('whoosh', T_NAME0 - 0.75, -13, seed=2); put('whoosh airy', T_NAME0 - 0.8, -12, seed=31, dur=0.9)
    put('sting', T_NAME0 + 0.1, -17, seed=2, dur=1.2)
    # ---- exhibit 1: the post pings; hearts pop; the vampire rattles his little cage; MYTH thumps; he's gone
    put('whoosh', B[1] - 0.12, -14, seed=3)
    at(PING, T_ONLINE, -12); at(PAGE, T_ONLINE + 0.5, -18, dur=0.3)
    for k in range(3): at(POP, T_ONLINE + 1.1 + 0.09 * k, -14 - k)
    at(PING, T_ONLINE + 1.6, -16); put('whoosh airy', T_VAMP - 0.5, -18, seed=31)
    at(POP, T_VAMP - 0.1, -13); put('creepy', T_VAMP - 0.05, -18, seed=0, dur=1.2)
    for k in range(4): at(TAP, T_VAMP + 0.1 + 0.13 * k, -15 - k, peak=True)
    at(SHUT, T_MYTH, -6, peak=True); put('impact', T_MYTH + 0.01, -15, seed=6)
    at(POP, T_WRONG + 0.05, -14); put('whoosh airy', T_WRONG + 0.05, -18, seed=70)
    # ---- exhibit 2: the spade clangs off the bars twice; EARLY 1800s; the students pop round the doctor, a murmur
    put('whoosh', B[2] - 0.12, -14, seed=6)
    for k in range(2): at(TAP, T_LIVING - 0.25 + 0.45 * k, -9 - 2 * k, peak=True); at(GATE, T_LIVING - 0.24 + 0.45 * k, -17 - 2 * k, dur=0.5, peak=True)
    put('whoosh', T_Y1800 - 0.3, -15, seed=8); at(POP, T_Y1800, -12); put('ding', T_Y1800 + 0.03, -16, seed=4)
    for k in range(4): at(WOOD, T_DOCS - 0.1 + 0.12 * k, -16 - k)
    put('crowd murmur', T_DOCS + 0.2, -21, seed=0, dur=1.6); at(PAGE, T_STUDY, -16)
    # ---- exhibit 3: the law book; the doctors line up; ONE coffin thumps down; HANGED CRIMINALS
    put('whoosh', B[3] - 0.12, -14, seed=9); at(BOOKOPEN, B[3] + 0.3, -15, dur=0.8)
    for k in range(5): at(WOOD, T_LAW + 0.1 * k + 0.05, -16 - (k % 2))
    at(HEAVYWOOD, T_FEW, -10, dur=0.6, peak=True); put('ding', T_FEW + 0.05, -19, seed=6)
    at(POP, T_HANGED, -12); put('boom', T_HANGED + 0.02, -21, seed=1, dur=0.8)
    # ---- exhibit 4: night: crickets, an owl; the spade bites the dirt over and over; the cart wheel creaks off
    put('whoosh', B[4] - 0.12, -14, seed=10)
    at(CRICKETS, B[4] - 0.4, -20, dur=B[5] - B[4] + 0.6, off=3.0); at(OWL, B[4] + 0.6, -19, dur=1.6)
    tk = B[4] + 0.15
    while tk < T_NIGHT + 0.4: at(DIRT, tk, -13 - 2 * (int(tk * 3) % 2), peak=True); tk += 2 * np.pi / 7.5
    at(CREAK, T_SOLD4, -14, dur=1.1, off=0.4); at(WOOD, T_SOLD4 + 0.05, -18)
    # ---- exhibit 5: the family; the cage drops on with a clang; the padlock clicks shut
    put('whoosh', B[5] - 0.12, -14, seed=12)
    for k in range(3): at(WOOD, T_FAMS + 0.12 * k + 0.05, -17 - k)
    put('whoosh', T_LOCKED - 0.4, -15, seed=13, dur=0.5)
    at(GATE, T_LOCKED + 0.02, -6, dur=1.2, peak=True); at(IRON_CLOSE, T_LOCKED + 0.03, -10, dur=1.0, peak=True); at(RATTLE, T_LOCKED + 0.2, -19, dur=0.8, off=0.6)
    at(LATCH, T_CAGE5, -7); at(TAP, T_CAGE5 + 0.02, -14, peak=True)
    # ---- exhibit 6: the calendar pages flip to WEEK 6; the cage is pulled out of the dirt and set down; FOR RENT; the next family
    put('whoosh', B[6] - 0.12, -14, seed=14)
    for k in range(6): at(PAGE, T_WEEKS - 0.25 + 0.17 * k, -14 - (k % 2), dur=0.22)
    at(WOOD, T_NOUSE + 0.05, -14); put('whoosh airy', T_NOUSE + 0.25, -17, seed=70)
    for k in range(3): at(WOOD, T_NOUSE + 0.4 + 0.18 * k, -20 - k)
    at(POP, T_NOUSE + 0.85, -16); at(DIRT, T_DUG6 - 0.55, -14, peak=True)
    at(DIRT, T_DUG6 - 0.1, -12, peak=True); at(RATTLE, T_DUG6, -15, dur=0.7, off=0.5); put('whoosh airy', T_DUG6 + 0.1, -17, seed=31)
    at(GATE, T_RENTED, -10, dur=0.8, peak=True); at(POP, T_RENTED + 0.05, -13); at(WOOD, T_NEXT, -16); at(POP, T_NEXT + 0.02, -17)
    # ---- exhibit 7: the twist lands; the pair hop; a red X thumps over the clean spade; 1828; chalk squeaks out the tally; coins
    put('whoosh', B[7] - 0.12, -14, seed=18)
    put('impact', T_TWIST, -12, seed=3); put('boom', T_TWIST + 0.02, -18, seed=1, dur=1.0)
    for k in range(2): at(WOOD, T_FAMOUS + 0.1 * k + 0.05, -16 - k)
    at(SHUT, T_NEVER, -6, peak=True); put('impact', T_NEVER + 0.01, -15, seed=7)
    put('whoosh', T_Y1828 - 0.4, -15, seed=19); at(POP, T_Y1828, -12); put('ding', T_Y1828 + 0.03, -16, seed=9)
    for k in range(16): at(CHALK, T_BH + (T_SIXTEEN + 0.3 - T_BH) * k / 16, -15 - (k % 3), dur=0.09, off=0.1 * (k % 4))
    at(COINS, T_SOLD8, -11, dur=0.9)
    # ---- exhibit 8: the newspaper; the coffin slides to the medical school; its door creaks
    put('whoosh', B[9] - 0.12, -14, seed=20)
    at(NEWS, T_HANG9 - 0.1, -13, dur=0.8); at(POP, T_HANG9, -12); put('boom', T_HANG9 + 0.02, -21, seed=2, dur=0.8)
    at(POP, T_GIVEN - 0.3, -15); at(ROCK, T_GIVEN, -14, dur=T_SCHOOL - T_GIVEN + 0.2)
    at(CREAK, T_SCHOOL + 0.1, -14, dur=0.6, off=1.2)
    # ---- exhibit 9: 1832; the book; PASSED thumps; the cage lifts away
    put('whoosh', B[10] - 0.12, -14, seed=21); at(POP, T_Y1832, -12); put('ding', T_Y1832 + 0.03, -16, seed=6)
    at(BOOKOPEN, T_Y1832 + 0.6, -16, dur=0.8); at(PAGE, (T_Y1832 + T_LEGAL) / 2 + 0.3, -16)
    at(SHUT, T_LEGAL, -6, peak=True); put('impact', T_LEGAL + 0.01, -15, seed=4)
    at(RATTLE, T_NOTNEED - 0.1, -15, dur=0.8, off=0.5); put('whoosh airy', T_NOTNEED, -15, seed=70); put('riser', T_NOTNEED + 0.2, -19, seed=0, dur=0.7)
    # ---- exhibit 10: the light switch clunks, the case lights up on Burke's skeleton; follow
    put('whoosh', B[11] - 0.12, -14, seed=22)
    at(SWITCH, T_SKEL - 0.12, -8); put('sting', T_SKEL, -14, seed=5, dur=1.4); at(RATTLE, T_DISPLAY, -22, dur=0.5, off=0.8)
    put('whoosh', T_FOLLOW - 0.15, -14, seed=22); put('success', T_FOLLOW + 0.1, -16, seed=0, dur=1.4)
elif name == 'teeth3d':
    # George Washington's false teeth (one museum shot). Every sound is the thing on screen: the teeth click and clack shut in the case;
    # a book thumps open, the wooden set knocks down, a red X and MYTH thump; teeth pop out one by one with ticks as the years roll by;
    # the dentist's bench: a hippo plops, ivory knocks, the jar of teeth rattles; gold springs boing it open, the teeth chomp, the raw gums
    # sizzle; the last tooth wobbles and pops out, drops in the box, the lid claps shut; a cork pops, wine pours; cracks creep in;
    # the twist hits; brush strokes on the canvas; the bill drops on the wall, a ring thumps round the mouth; the wallet's leather, a bill slides.
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'senses'))
    from sfxlib import Lib as _Lib
    from scipy.signal import resample_poly as _rs
    LB = _Lib(); g_ = np.random.default_rng(57); END = B[-1] + DUR[-1]
    def src(sub):
        c = [e for e in LB.items if sub.lower() in e['src'].lower()]
        if not c: raise LookupError(sub)
        return sorted(c, key=lambda e: e['src'])[0]
    def clip(sub, dur=None, off=0.0, peak=False):
        x = LB.load(src(sub))
        if peak:
            env_ = np.abs(x).max(1); pk = int(np.argmax(env_)); off = max(0.0, pk / 48000 - 0.012)
        a0 = int(off * 48000); x = x[a0:] if a0 < len(x) - 2400 else x
        if dur: n = min(len(x), int(dur * 48000)); x = x[:n] * np.r_[np.ones(max(0, n - 1440)), np.linspace(1, 0, min(n, 1440))][:, None]
        return _rs(x, 147, 160, axis=0).T
    def at(sub, t, db, dur=None, off=0.0, peak=False, pan=0.0):
        if dur is not None and dur < 0.08: return
        try: M.fx_(clip(sub, dur, off, peak), t - (0.012 if peak else 0.0), db, pan)
        except LookupError as e_: print('no sound:', e_)
    def put(words, t, db, seed=0, dur=None, pan=0.0):
        c = LB.find(words)
        if not c: print('no sound:', words); return
        x = LB.load(c[seed % min(len(c), 4)])
        if dur: n = min(len(x), int(dur * 48000)); x = x[:n] * np.r_[np.ones(max(0, n - 1440)), np.linspace(1, 0, min(n, 1440))][:, None]
        M.fx_(_rs(x, 147, 160, axis=0).T, t, db, pan)
    def harpsi(t, notes, db, step=0.085):
        n_ = int((step * len(notes) + 1.4) * SR); y = np.zeros(n_)
        for k, m_ in enumerate(notes):
            v = S.karplus(m_, 1.3, 0.95, 0.9955); v2 = S.karplus(m_ + 12, 0.8, 1.0, 0.993); v[:len(v2)] += 0.35 * v2
            a0 = int(k * step * SR); y[a0:a0 + len(v)] += v[:n_ - a0]
        y = y / (np.abs(y).max() + 1e-9); M.fx_(np.stack([y, y]), t, db)
    EV = json.load(open(os.path.join(os.environ.get('STUDIO_ROOT', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')), 'studio', 'samples', 'blender', 'teeth3d', 'events.json')))
    globals().update({'T_' + k: v for k, v in EV.items()})
    M.music_drop = 13.0; M.lufs = -13.6; M.fx_under = 11.0; M.air = 0.0
    M.hype_score(bpm=96, key=50, db=-25, anchor=T_TWIST, plan=[(0.0, B[1], 'light'), (B[1], B[9] - 0.4, 'full'), (B[9] - 0.4, B[9] + 0.35, 'stop'),
                                                             (B[9] + 0.35, B[12], 'full'), (B[12], END, 'light')])
    HEAVYWOOD = "Wooden Hit, Dark, Heavy Hit"; TAP = 'Metal Old File Impact Tap Against Tire Iron'; LATCH = 'MECHLtch_Click Deep Mechanism Latch'
    WOOD = 'WOODImpt_Drops20_InMotionAudio'; MUSEUM = 'Crowd Interior Hall Museum Footsteps'; PAGE = 'Encyclopedia Glossy Page Turn'
    BOOKOPEN = 'Book, Open, Paper'; SHUT = 'shut_small_book_002'; POP = 'Interface Pop High Short'; TICK = 'CLOCKTick_InsJ_Clock-07_Ticking_Single-01'
    MARBLE = '247405 - Small Marble Throw-In 05'; DICE = 'Plastic_Dice_on_wooden_board_2_Dice_16'; SPRING = 'METLTonl_Item Spring Wire Impact Flick'
    BOING = 'TOONClang_InsJ_Flexatone_Boing-Light_02'; CORK = 'Cork,Pop,Strong,Classic'; POUR = 'Wine bottle open pour 2'; SIZZLE = 'SORCERY - CK - SIZZLE Water On Pan Medium 02'
    MOUTHPOP = '10 FX3352 Mouth Pop 2'; PULLSW = 'Cartoon Pull Swoosh Readout'; WALLET = 'Bag Foley_Wallet_Leather_Grab'; SLIDE = 'Woosh Sweep Slide Infographics Basic'
    BRUSH = 'RUSTLE Studio performed synthetic brush hairs shuffle'; PENCIL = 'Writing With Pencil 04'; CRACK = 'wood_breaking_cracking_snapping_breaking_peeling'
    GLASSY = 'Interface Accept Glassy Snap'; COINS = 'handling_coins_7'; CREAK = 'DOORGate_Wooden Metal Hinge Creaks'
    NG = 27; T_GONE = [T_PULL2 + 0.05] + [T_LOST - 0.1 + (T_PRES - T_LOST) * k / (NG - 2) for k in range(NG - 1)]       # as the scene (80_frame.py)
    def clack(t, db): at(MARBLE, t, db, dur=0.25, peak=True); at(DICE, t + 0.005, db - 6, dur=0.2, peak=True)
    # ---- the room
    for k in range(int(END // 7.5) + 1): at(MUSEUM, 7.5 * k, -33, dur=7.9, off=0.0)
    # ---- exhibit 0: the teeth are already closing: a creak of the springs, then CLACK shut; a chatter on the name
    put('whoosh', 0.0, -16, seed=1, dur=1.0); at(SPRING, 0.05, -18, dur=0.6, peak=True); at(CREAK, 0.1, -22, dur=0.9, off=0.4)
    clack(T_SNAP, -4); at(GLASSY, T_SNAP + 0.01, -14); put('impact', T_SNAP, -14, seed=6)
    for k in range(3): clack(T_SNAP + 0.1 + 0.07 * k, -15 - 3 * k)
    put('whoosh airy', T_GLASS - 0.5, -14, seed=31, dur=0.9); at(TAP, T_GLASS, -20, peak=True)
    for k in range(4): clack(T_NAME0 + 0.09 * k, -12 - 2 * k)
    put('sting', T_NAME0 + 0.2, -18, seed=2, dur=1.2)
    # ---- exhibit 1: the school book thumps open; the wooden set knocks down and chatters; the red X; MYTH
    put('whoosh', B[1] - 0.12, -14, seed=3); at(BOOKOPEN, T_BOOK - 0.1, -12, dur=0.8); at(PAGE, T_BOOK + 0.5, -17, dur=0.4)
    at(HEAVYWOOD, T_WOOD1 - 0.05, -11, dur=0.5, peak=True); at(POP, T_WOOD1 - 0.08, -15)
    for k in range(4): at(WOOD, T_WOOD1 + 0.12 + 0.11 * k, -15 - 2 * k)
    at(SHUT, T_NOT1, -8, peak=True); put('impact', T_NOT1 + 0.01, -16, seed=7)
    at(SHUT, T_MYTH, -6, peak=True); put('impact', T_MYTH + 0.01, -15, seed=6)
    # ---- exhibit 2: 1756 ticks up; the first tooth pops out; AGE 24; then pop-pop-pop with the years ticking; the president; the last tooth rings
    put('whoosh', B[2] - 0.12, -14, seed=6); at(POP, T_PULL2 - 0.02, -12); put('ding', T_PULL2 + 0.03, -17, seed=4)
    at(MOUTHPOP, T_PULL2 + 0.05, -8); at(MARBLE, T_PULL2 + 0.35, -15, dur=0.3, peak=True)
    at(POP, T_AGE, -13); at(PAGE, T_AGE + 0.25, -18, dur=0.3)
    for k, t0 in enumerate(T_GONE):
        at(MOUTHPOP, t0, -12 - 2 * (k % 3), dur=0.25); at(TICK, t0 + 0.04, -16 - (k % 2), dur=0.2)
        if k % 4 == 0: at(MARBLE, t0 + 0.3, -18, dur=0.25, peak=True)
    for k in range(3): at(WOOD, T_PRES - 0.05 + 0.1 * k, -15 - 2 * k)
    put('whoosh airy', T_ONE3 - 0.5, -15, seed=70, dur=0.6); put('ding', T_ONE3, -11, seed=6); at(GLASSY, T_ONE3 + 0.02, -14)
    at(MARBLE, T_LEFT + 0.05, -14, dur=0.3, peak=True)
    # ---- exhibit 3: the new set pops onto the bench; the hippo plops; ivory knocks; the jar of human teeth rattles
    put('whoosh', B[4] - 0.12, -14, seed=9); at(POP, T_DENT4, -13); clack(T_DENT4 + 0.05, -10)
    for k in range(2): at(WOOD, T_DENT4 + 0.25 + 0.12 * k, -17 - k)
    at(HEAVYWOOD, T_HIPPO, -11, dur=0.5, peak=True); put('boing', T_HIPPO + 0.02, -17, seed=0, dur=0.5)
    at(WOOD, T_IVORY + 0.02, -10); at(POP, T_IVORY, -15)
    at(POP, T_HUMAN, -13); at(COINS, T_HUMAN + 0.05, -15, dur=0.6)
    for k in range(3): clack(T_HUMAN + 0.15 + 0.08 * k, -15 - 2 * k)
    # ---- exhibit 4: the gold springs boing it open; glints; the teeth chomp; the raw gums sizzle
    put('whoosh', B[5] - 0.12, -14, seed=12); put('ding', T_GOLD + 0.25, -17, seed=9); put('ding', T_GOLD + 0.45, -19, seed=9)
    at(SPRING, T_OPEN - 0.06, -10, dur=0.6, peak=True); at(BOING, T_OPEN - 0.04, -10, dur=0.9, peak=True); put('impact', T_OPEN - 0.04, -18, seed=3)
    tk = T_WIRES + 0.0
    while tk < B[6] - 0.1: clack(tk + 0.2, -11); at(SPRING, tk + 0.05, -20, dur=0.3, peak=True); tk += 2 * np.pi / 7.0
    at(SIZZLE, T_RAW - 0.3, -16, dur=1.0)
    # ---- exhibit 5: 1796; the last tooth wobbles, POPS out, drops into the box; the lid claps shut; the tag
    put('whoosh', B[6] - 0.12, -14, seed=14); at(POP, T_Y1796, -12); put('ding', T_Y1796 + 0.03, -16, seed=6)
    at(POP, T_LAST6 - 0.1, -14)
    for k in range(5): at(MARBLE, T_LAST6 + 0.05 + 0.1 * k, -19 - (k % 2), dur=0.15, peak=True)
    at(PULLSW, T_PULL6 - 0.1, -13, dur=0.5); at(MOUTHPOP, T_PULL6, -6)
    put('whoosh airy', T_GAVE, -16, seed=31, dur=0.5); at(MARBLE, T_GAVE + 0.45, -11, dur=0.3, peak=True)
    at(HEAVYWOOD, T_GIFT - 0.15, -10, dur=0.5, peak=True); at(LATCH, T_GIFT - 0.12, -14); at(POP, T_GIFT, -13); put('success', T_GIFT + 0.1, -18, seed=0, dur=0.9)
    # ---- exhibit 6: the cork pops; wine glugs into the glass; MADEIRA WINE; the ivory stains; cracks creep in like grain
    put('whoosh', B[7] - 0.12, -14, seed=18); at(POP, T_WOOD7, -17)
    at(CORK, T_WASH7, -10, peak=True); at(POUR, T_WINE - 0.15, -10, dur=T_MADEIRA + 0.6 - T_WINE)
    at(POP, T_MADEIRA, -13); put('ding', T_MADEIRA + 0.03, -17, seed=9)
    put('whoosh', B[8] - 0.12, -15, seed=19); put('riser', T_STAIN - 0.2, -20, seed=0, dur=1.2)
    at(POUR, T_STAIN - 0.1, -16, dur=1.0, off=1.2); at(MARBLE, T_STAIN + 0.45, -17, dur=0.2, peak=True); at(GLASSY, T_STAIN + 0.6, -18)
    at(CRACK, T_CRACKS, -14, dur=1.2); at(CRACK, T_CRACKS + 0.9, -17, dur=0.8, off=0.6); at(CREAK, T_GRAIN - 0.3, -17, dur=0.9, off=0.3)
    at(GLASSY, T_GRAIN, -15)
    # ---- exhibit 7: the twist lands; the lips push out
    put('whoosh', B[9] - 0.12, -14, seed=20); put('impact', T_TWIST, -11, seed=3); put('boom', T_TWIST + 0.02, -18, seed=1, dur=1.0)
    put('whoosh airy', T_PUSH9, -14, seed=70, dur=0.7); at(BOING, T_LIPS, -14, dur=0.7, peak=True); clack(T_LIPS + 0.05, -14)
    at(POP, T_TODAY, -15)
    # ---- exhibit 8: 1796 again; brush strokes on the canvas; the red ring thumps round the stiff mouth
    put('whoosh', B[10] - 0.12, -14, seed=21); at(POP, T_YEAR10 - 0.1, -12); put('ding', T_YEAR10 - 0.07, -16, seed=6)
    for k in range(6): at(PENCIL, T_STUART + 0.32 * k, -16 - (k % 2), dur=0.25, off=0.3 * (k % 3))
    at(SHUT, T_STIFF, -8, peak=True); put('impact', T_STIFF + 0.01, -16, seed=4)
    put('whoosh airy', T_MOUTH - 0.3, -15, seed=31, dur=0.6); at(GLASSY, T_MOUTH + 0.05, -16)
    # ---- exhibit 9: the giant bill drops on the wall; the face; ONE DOLLAR; the ring round the mouth
    put('whoosh', B[11] - 0.12, -14, seed=22); at(SLIDE, T_PNT11 - 0.3, -14, dur=0.6); at(HEAVYWOOD, T_PNT11 + 0.05, -10, dur=0.5, peak=True)
    at(POP, T_FACE - 0.05, -12); at(COINS, T_DOLLAR, -13, dur=0.7); put('ding', T_DOLLAR + 0.03, -15, seed=9)
    at(SHUT, T_DOLLAR + 0.45, -9, peak=True)
    # ---- exhibit 10: the wallet's leather; the bill slides out; the little teeth hop and chatter; follow
    put('whoosh', B[12] - 0.12, -14, seed=23); at(WALLET, T_WALLET - 0.2, -8, dur=0.8)
    at(SLIDE, T_CARRY - 0.25, -13, dur=0.6); at(PAGE, T_CARRY, -16, dur=0.3)
    for k in range(5): clack(T_TEETH12 + 0.07 + 2 * np.pi / 9 * k, -10 - 2 * k)
    at(POP, T_TEETH12 - 0.05, -13)
    put('whoosh', T_FOLLOW - 0.15, -14, seed=22); put('success', T_FOLLOW + 0.1, -16, seed=0, dur=1.4)
    for k in range(3): clack(T_FOLLOW + 0.05 + 0.09 * k, -15 - 2 * k)
elif name == 'plague3d':
    # the plague doctor mask (one museum shot). Every sound is the thing on screen: the leather beak creaks and snaps open, dried flowers
    # rustle out; popcorn and game buttons, MYTH thumps; the timeline arrow ticks across the years; the king's banner flaps, a crown chimes;
    # a stink hiss of bad air, the beak opens and flowers and spices pour in, it clacks shut; a jar lid clinks, a snake hisses, a mortar grinds;
    # the waxed coat rustles, glove and boot glints, the stick taps the sick man; the flea hops, germs squish, the stink gets an X, fleas
    # ping off the coat; the twist hits and JOKE thumps with a laugh; a quill scratches, coins drop; the cartoons pop up; the two masks clack.
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'senses'))
    from sfxlib import Lib as _Lib
    from scipy.signal import resample_poly as _rs
    LB = _Lib(); g_ = np.random.default_rng(57); END = B[-1] + DUR[-1]
    def src(sub):
        c = [e for e in LB.items if sub.lower() in e['src'].lower()]
        if not c: raise LookupError(sub)
        return sorted(c, key=lambda e: e['src'])[0]
    def clip(sub, dur=None, off=0.0, peak=False):
        x = LB.load(src(sub))
        if peak:
            env_ = np.abs(x).max(1); pk = int(np.argmax(env_)); off = max(0.0, pk / 48000 - 0.012)
        a0 = int(off * 48000); x = x[a0:] if a0 < len(x) - 2400 else x
        if dur: n = min(len(x), int(dur * 48000)); x = x[:n] * np.r_[np.ones(max(0, n - 1440)), np.linspace(1, 0, min(n, 1440))][:, None]
        return _rs(x, 147, 160, axis=0).T
    def at(sub, t, db, dur=None, off=0.0, peak=False, pan=0.0):
        if dur is not None and dur < 0.08: return
        try: M.fx_(clip(sub, dur, off, peak), t - (0.012 if peak else 0.0), db, pan)
        except LookupError as e_: print('no sound:', e_)
    def put(words, t, db, seed=0, dur=None, pan=0.0):
        c = LB.find(words)
        if not c: print('no sound:', words); return
        x = LB.load(c[seed % min(len(c), 4)])
        if dur: n = min(len(x), int(dur * 48000)); x = x[:n] * np.r_[np.ones(max(0, n - 1440)), np.linspace(1, 0, min(n, 1440))][:, None]
        M.fx_(_rs(x, 147, 160, axis=0).T, t, db, pan)
    def harpsi(t, notes, db, step=0.085):
        n_ = int((step * len(notes) + 1.4) * SR); y = np.zeros(n_)
        for k, m_ in enumerate(notes):
            v = S.karplus(m_, 1.3, 0.95, 0.9955); v2 = S.karplus(m_ + 12, 0.8, 1.0, 0.993); v[:len(v2)] += 0.35 * v2
            a0 = int(k * step * SR); y[a0:a0 + len(v)] += v[:n_ - a0]
        y = y / (np.abs(y).max() + 1e-9); M.fx_(np.stack([y, y]), t, db)
    EV = json.load(open(os.path.join(os.environ.get('STUDIO_ROOT', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')), 'studio', 'samples', 'blender', 'plague3d', 'events.json')))
    globals().update({'T_' + k: v for k, v in EV.items()})
    M.music_drop = 13.0; M.lufs = -14.0; M.fx_under = 11.0; M.air = 0.0
    M.hype_score(bpm=92, key=45, db=-25, anchor=T_TWIST, plan=[(0.0, B[1], 'light'), (B[1], B[8] - 0.4, 'full'), (B[8] - 0.4, B[8] + 0.35, 'stop'),
                                                             (B[8] + 0.35, B[11], 'full'), (B[11], END, 'light')])
    HEAVYWOOD = "Wooden Hit, Dark, Heavy Hit"; TAP = 'Metal Old File Impact Tap Against Tire Iron'; LATCH = 'MECHLtch_Click Deep Mechanism Latch'
    WOOD = 'WOODImpt_Drops20_InMotionAudio'; MUSEUM = 'Crowd Interior Hall Museum Footsteps'; PAGE = 'Encyclopedia Glossy Page Turn'
    SHUT = 'shut_small_book_002'; POP = 'Interface Pop High Short'; TICK = 'CLOCKTick_InsJ_Clock-07_Ticking_Single-01'
    GLASSY = 'Interface Accept Glassy Snap'; COINS = 'handling_coins_7'; CREAK = 'DOORGate_Wooden Metal Hinge Creaks'; PENCIL = 'Writing With Pencil 04'
    LEAVES = 'leaves_pile_pick_up_04'; LEAF = 'FX3309 Falling Leaf onto ground 1'; RUSTLE = 'RUSTLE Studio performed green leaves twigs brush'
    HISS = 'snake_hiss_03'; BUTTON = 'User Interface Click Button 25'; POPCORN = 'take_many_popcorn_from_bag_001'; LAUGH = 'BB_Laugh_22'
    CLOTH = 'CLOTHFlp_Action Inventory Open Flip Cloth Canvas'; FABRIC = 'Whoosh,Organic,Fabric,Glove,Airy,Breathy,Punchy'
    SQUISH = 'Squishes_Orange_3'; BUBBLE = 'water_bubble_19'; LID = 'CookieJar,ceramic,glazed,irregularshape,hollowbase'; GRIND = 'Coffee, Grinder, Knob, Turn, Click X3'
    BELL = 'BELLHand_Metallic Bell_ 22_MWSFX_SEC'; INSECT = 'Bluezone_BC0249_086_organic_texture_insect'; FLICK = 'METLTonl_Item Spring Wire Impact Flick'
    MARBLE = '247405 - Small Marble Throw-In 05'; SNIFF = 'HMNBrth_Human, Adult, Female, Sniff, Nose 7'
    def clack(t, db): at(HEAVYWOOD, t, db, dur=0.3, peak=True); at(WOOD, t + 0.01, db - 4)
    # ---- the room
    for k in range(int(END // 7.5) + 1): at(MUSEUM, 7.5 * k, -33, dur=7.9, off=0.0)
    # ---- exhibit 0: the leather creaks, the beak snaps open, dried flowers rustle out and patter on the velvet; a clack on the name
    put('whoosh', 0.0, -16, seed=1, dur=0.9); at(CREAK, 0.05, -18, dur=0.8, off=0.3)
    clack(T_SNAP, -6); put('impact', T_SNAP, -14, seed=6); at(GLASSY, T_SNAP + 0.02, -15)
    at(LEAVES, T_SNAP + 0.08, -10, dur=1.4); at(RUSTLE, T_DRIED - 0.2, -14, dur=1.2)
    for k in range(6): at(LEAF, T_SNAP + 0.4 + 0.35 * k, -17 - (k % 3), dur=0.4)
    put('whoosh airy', T_SPILL + 0.4, -14, seed=31, dur=0.9); clack(T_NAME0 + 0.05, -10); put('sting', T_NAME0 + 0.2, -18, seed=2, dur=1.2)
    # ---- exhibit 1: popcorn; game buttons; MYTH thumps on the poster
    put('whoosh', B[1] - 0.12, -14, seed=3); at(POP, T_MOVIES - 0.05, -13); at(POPCORN, T_MOVIES, -13, dur=0.9)
    at(POP, T_GAMES - 0.05, -14); [at(BUTTON, T_GAMES + 0.15 + 0.11 * k, -14 - (k % 2), dur=0.15) for k in range(4)]
    put('boom', T_BLACK1, -20, seed=1, dur=0.8)
    at(SHUT, T_NODOC, -6, peak=True); put('impact', T_NODOC + 0.01, -15, seed=6)
    # ---- exhibit 2: the arrow ticks across the years; the mask pops; ALMOST 300 YEARS; 1619
    put('whoosh', B[2] - 0.12, -14, seed=6); at(POP, T_Y1300, -15)
    tk = T_Y1300 + 0.2; k = 0
    while tk < T_Y300 + 0.4: at(TICK, tk, -15 - (k % 2), dur=0.2); tk += 0.22; k += 1
    at(POP, T_BEAK2 - 0.05, -13); clack(T_BEAK2 + 0.1, -14)
    at(POP, T_Y300 - 0.1, -12); put('ding', T_Y300 + 0.3, -15, seed=6)
    # ---- exhibit 3: PARIS 1619; the doctor nods; the king's banner flaps; the crown chimes
    put('whoosh', B[3] - 0.12, -14, seed=9); at(POP, T_Y1619, -12); put('ding', T_Y1619 + 0.03, -17, seed=4)
    at(FABRIC, T_LORME - 0.05, -14, dur=0.6); at(WOOD, T_MADE3 + 0.05, -15)
    at(CLOTH, T_KING - 0.15, -12, dur=0.6); at(BELL, T_KING + 0.05, -12, dur=1.4); put('success', T_KING + 0.1, -20, seed=0, dur=0.9)
    # ---- exhibit 4: a stink hiss of bad air; the beak opens; flowers and spices pour in; it clacks shut
    put('whoosh', B[4] - 0.12, -14, seed=12); at(HISS, T_BADAIR - 0.1, -17, dur=1.2); at(BUBBLE, T_BADAIR + 0.3, -18, dur=0.5)
    at(CREAK, T_BEAK4 - 0.15, -15, dur=0.5, off=0.2); at(POP, T_BEAK4, -15)
    at(LEAVES, T_FLOWERS - 0.15, -10, dur=1.3); at(RUSTLE, T_SPICES - 0.1, -13, dur=0.9)
    for k in range(5): at(MARBLE, T_SPICES + 0.05 + 0.11 * k, -19 - (k % 2), dur=0.15, peak=True)
    clack(T_SPICES + 0.8, -9); at(SNIFF, T_SPICES + 1.0, -16, dur=0.6)
    # ---- exhibit 5: the jar lid clinks up; 55+; the snake hisses; the mortar grinds; little jars hop
    put('whoosh', B[5] - 0.12, -14, seed=14); at(LID, T_MIX - 0.1, -11, dur=0.6)
    for k in range(3): at(GLASSY, T_MIX + 0.1 * k, -19 - k)
    at(POP, T_FIFTY - 0.05, -12); put('ding', T_FIFTY + 0.02, -16, seed=6)
    at(POP, T_SNAKE - 0.1, -13); at(HISS, T_SNAKE - 0.05, -9, dur=1.0); at(GRIND, T_SNAKE + 0.3, -14, dur=0.8)
    # ---- exhibit 6: the waxed coat rustles; glints on gloves and boots; the stick swings out and taps the sick man
    put('whoosh', B[6] - 0.12, -14, seed=18); at(CLOTH, T_COAT - 0.05, -11, dur=0.6); put('ding', T_COAT + 0.05, -18, seed=9)
    at(FABRIC, T_GLOVES - 0.05, -13, dur=0.5); put('ding', T_GLOVES + 0.03, -17, seed=9)
    at(WOOD, T_BOOTS, -12); at(WOOD, T_BOOTS + 0.15, -14); put('ding', T_BOOTS + 0.05, -18, seed=9)
    put('whoosh', T_STICK - 0.3, -12, seed=19, dur=0.6); at(TAP, T_TOUCH, -10, peak=True); at(WOOD, T_TOUCH + 0.02, -13)
    # ---- exhibit 7: the flea hops; germs squish in; a stink hiss, then a red X; tiny fleas ping off the waxed coat
    put('whoosh', B[7] - 0.12, -14, seed=20); at(INSECT, T_FLEAS - 0.2, -15, dur=1.0); put('boing', T_FLEAS + 0.02, -12, seed=0, dur=0.5); at(WOOD, T_FLEAS + 0.33, -12)
    for k in range(3): at(SQUISH, T_GERMS + 0.1 * k, -13 - k, dur=0.4); at(POP, T_GERMS + 0.1 * k, -17)
    at(HISS, T_SMELLS - 0.3, -18, dur=0.6); at(SHUT, T_SMELLS + 0.15, -7, peak=True); put('impact', T_SMELLS + 0.16, -16, seed=4)
    at(CLOTH, T_WAXC - 0.2, -14, dur=0.5)
    for k in range(6): at(FLICK, T_WAXC + 0.15 * k + 0.4, -15 - (k % 2), dur=0.3, peak=True)
    # ---- exhibit 8: the twist; JOKE thumps; a laugh
    put('whoosh', B[8] - 0.12, -14, seed=21); put('impact', T_TWIST, -11, seed=3); put('boom', T_TWIST + 0.02, -18, seed=1, dur=1.0)
    at(PAGE, T_FAMOUS, -15, dur=0.5); at(SHUT, T_JOKE, -6, peak=True); put('impact', T_JOKE + 0.01, -15, seed=6); at(LAUGH, T_JOKE + 0.2, -15, dur=1.4)
    # ---- exhibit 9: 1656; Furst hops; the quill scratches; the poem lines; coins drop
    at(PAGE, T_Y1656, -16, dur=0.4); put('whoosh', T_FURST + 0.05, -14, seed=22); at(POP, T_FURST + 0.6, -12); put('ding', T_FURST + 0.63, -16, seed=6); at(WOOD, T_FURST + 0.85, -14)
    for k in range(5): at(PENCIL, T_FURST + 0.9 + 0.36 * k, -15 - (k % 2), dur=0.3, off=0.3 * (k % 3))
    at(POP, T_SCARED - 0.1, -12); put('boom', T_SCARED, -20, seed=1, dur=0.6)
    at(POP, T_MONEY - 0.1, -12); at(COINS, T_MONEY + 0.05, -11, dur=1.0)
    # ---- exhibit 10: the cartoons pop up one by one; CARTOONS
    put('whoosh', B[10] - 0.12, -14, seed=23)
    for k in range(3): at(POP, T_PICS - 0.3 + 0.3 * k, -12 - k); at(WOOD, T_PICS - 0.25 + 0.3 * k, -16)
    at(POP, T_CARTOONS, -12); put('ding', T_CARTOONS + 0.03, -15, seed=9); at(LAUGH, T_CARTOONS + 0.3, -20, dur=1.0)
    # ---- exhibit 11: ONLY 2 KNOWN; the beaks clack; follow
    put('whoosh', B[11] - 0.12, -14, seed=24); put('whoosh airy', T_ONLY - 0.2, -16, seed=31, dur=0.6)
    at(POP, T_TWO, -11); put('ding', T_TWO + 0.03, -15, seed=6); at(GLASSY, T_EXIST, -16)
    for k in range(6): clack(T_FOLLOW + 0.12 + 2 * np.pi / 9 * k, -11 - 2 * (k % 2))
    put('success', T_FOLLOW + 0.1, -16, seed=0, dur=1.4)
elif name == 'globe3d':
    # Columbus and the flat Earth myth (one museum shot). Every sound is the thing on screen: the old globe whirs and ticks to a stop;
    # a book thumps, waves pour off the flat Earth, MYTH and a red X; the brass armillary rings; the sun swells, rays shimmer down, the
    # well glows with a drip, the stick's shadow creeps, a tape-measure zip for the angle and a sweep round the Earth; two globes, one
    # swells; the map arrows zip; waves and gulls round the ship, barrels thunk away, NOT ENOUGH; a big globe turns, land rises with a
    # splash; the twist hits, a book creaks open; a quill scratches, MADE UP thumps; thunder, a horse snorts, an evil laugh, fire crackles.
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'senses'))
    from sfxlib import Lib as _Lib
    from scipy.signal import resample_poly as _rs
    LB = _Lib(); g_ = np.random.default_rng(57); END = B[-1] + DUR[-1]
    def src(sub):
        c = [e for e in LB.items if sub.lower() in e['src'].lower()]
        if not c: raise LookupError(sub)
        return sorted(c, key=lambda e: e['src'])[0]
    def clip(sub, dur=None, off=0.0, peak=False):
        x = LB.load(src(sub))
        if peak:
            env_ = np.abs(x).max(1); pk = int(np.argmax(env_)); off = max(0.0, pk / 48000 - 0.012)
        a0 = int(off * 48000); x = x[a0:] if a0 < len(x) - 2400 else x
        if dur: n = min(len(x), int(dur * 48000)); x = x[:n] * np.r_[np.ones(max(0, n - 1440)), np.linspace(1, 0, min(n, 1440))][:, None]
        return _rs(x, 147, 160, axis=0).T
    def at(sub, t, db, dur=None, off=0.0, peak=False, pan=0.0):
        if dur is not None and dur < 0.08: return
        try: M.fx_(clip(sub, dur, off, peak), t - (0.012 if peak else 0.0), db, pan)
        except LookupError as e_: print('no sound:', e_)
    def put(words, t, db, seed=0, dur=None, pan=0.0):
        c = LB.find(words)
        if not c: print('no sound:', words); return
        x = LB.load(c[seed % min(len(c), 4)])
        if dur: n = min(len(x), int(dur * 48000)); x = x[:n] * np.r_[np.ones(max(0, n - 1440)), np.linspace(1, 0, min(n, 1440))][:, None]
        M.fx_(_rs(x, 147, 160, axis=0).T, t, db, pan)
    def harpsi(t, notes, db, step=0.085):
        n_ = int((step * len(notes) + 1.4) * SR); y = np.zeros(n_)
        for k, m_ in enumerate(notes):
            v = S.karplus(m_, 1.3, 0.95, 0.9955); v2 = S.karplus(m_ + 12, 0.8, 1.0, 0.993); v[:len(v2)] += 0.35 * v2
            a0 = int(k * step * SR); y[a0:a0 + len(v)] += v[:n_ - a0]
        y = y / (np.abs(y).max() + 1e-9); M.fx_(np.stack([y, y]), t, db)
    EV = json.load(open(os.path.join(os.environ.get('STUDIO_ROOT', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')), 'studio', 'samples', 'blender', 'globe3d', 'events.json')))
    globals().update({'T_' + k: v for k, v in EV.items()})
    M.music_drop = 13.0; M.lufs = -13.6; M.fx_under = 11.0; M.air = 0.0
    M.hype_score(bpm=96, key=50, db=-25, anchor=T_TWIST, plan=[(0.0, B[1], 'light'), (B[1], B[10] - 0.4, 'full'), (B[10] - 0.4, B[10] + 0.35, 'stop'),
                                                             (B[10] + 0.35, B[12], 'full'), (B[12], END, 'light')])
    HEAVYWOOD = "Wooden Hit, Dark, Heavy Hit"; TAP = 'Metal Old File Impact Tap Against Tire Iron'; LATCH = 'MECHLtch_Click Deep Mechanism Latch'
    WOOD = 'WOODImpt_Drops20_InMotionAudio'; MUSEUM = 'Crowd Interior Hall Museum Footsteps'; PAGE = 'Encyclopedia Glossy Page Turn'; BOOKOPEN = 'Book, Open, Paper'
    SHUT = 'shut_small_book_002'; POP = 'Interface Pop High Short'; TICK = 'CLOCKTick_InsJ_Clock-07_Ticking_Single-01'
    GLASSY = 'Interface Accept Glassy Snap'; CREAK = 'DOORGate_Wooden Metal Hinge Creaks'; PENCIL = 'Writing With Pencil 04'; LAUGH = 'BB_Laugh_22'
    WHIRR = 'Vibrato Impact Snap Spin Transition'; COINSPIN = 'Coin_Wood_Table_Singles_Drop_Spin_Takes_5'; OCEAN = 'Ocean Waves 2017 Kauai Night Waves'
    GULLS = '205300 - Crazy Harbor Seagulls - Loop'; WIND = 'WINDDsgn_Wind, Rush, Whoosh, Long x5 01'; GLOW = 'glow_med_C_002'; SWELL = 'swell_water_010'
    HORSE = 'ANMLHors_Horse, Quarter Horse, Mare, Snort'; EVIL = 'magic, action gesture, evil presence, onslaught'; THUNDER = 'thunder_mountainous_big_crack_02'
    FIRE = 'FIRECrkl_Fire Crackling, Popping, Witch'; STONE = 'Bluezone_BC0297_stone_impact_hammer_015'; MEASURE = 'MECHMisc_Tool Tape Measure Pull Retract'
    SPLASH = 'GS projectile splash 004'; RING = 'Metal_Ringout_MKH8060_14'; STREAM = 'Streams quietstream'
    # ---- the room
    for k in range(int(END // 7.5) + 1):
        if not (B[8] - 0.2 < 7.5 * k < B[9]): at(MUSEUM, 7.5 * k, -33, dur=7.9, off=0.0)
    # ---- exhibit 0: the globe whirs, ticks and slows; 1492; a nudge on 'sailed'
    at(WHIRR, 0.0, -12, dur=1.2); put('whoosh', 0.0, -16, seed=1, dur=1.0); at(COINSPIN, 0.15, -15, dur=1.8)
    tk = 0.05; k = 0
    while tk < 3.6: at(TICK, tk, -16 - (k % 2), dur=0.15); tk += 0.09 + 0.05 * tk * tk; k += 1
    at(POP, T_Y1492, -11); put('ding', T_Y1492 + 0.03, -15, seed=6); put('sting', T_Y1492 + 0.15, -19, seed=2, dur=1.2)
    at(WOOD, T_SAILED - 0.05, -13); put('whoosh airy', T_SAILED + 0.1, -15, seed=31, dur=0.6)
    # ---- exhibit 1: the school book; the flat Earth pops up, water pours off its edge; MYTH; a red X
    put('whoosh', B[1] - 0.12, -14, seed=3); at(BOOKOPEN, T_BOOK - 0.1, -12, dur=0.8)
    at(POP, T_FLAT - 0.1, -12); at(STREAM, T_FLAT, -15, dur=T_NONE - T_FLAT + 0.6); at(SPLASH, T_FLAT + 0.2, -18)
    at(PAGE, T_PROVE, -17, dur=0.4)
    at(SHUT, T_NONE, -6, peak=True); put('impact', T_NONE + 0.01, -15, seed=6); at(SHUT, T_NONE + 0.35, -9, peak=True)
    # ---- exhibit 2: the armillary rings; the old page; ROUND!
    put('whoosh', B[2] - 0.12, -14, seed=6); at(RING, T_SMART - 0.1, -16, dur=1.4); at(PAGE, T_SMART, -15, dur=0.5)
    at(POP, T_ROUND2, -11); put('ding', T_ROUND2 + 0.03, -15, seed=9); at(GLASSY, T_BEFORE, -17)
    # ---- exhibit 3: Eratosthenes; the sun swells, rays shimmer down; the well glows; the shadow; the angle; the sweep round x 50
    put('whoosh', B[3] - 0.12, -14, seed=9); at(WOOD, T_GREEK, -14); at(MEASURE, T_MEASURED - 0.1, -13, dur=0.7)
    at(STONE, T_WELL3, -14); put('whoosh airy', T_SHADOW3 - 0.1, -17, seed=31, dur=0.5)
    put('riser', T_NOON - 0.5, -18, seed=0, dur=1.0); at(GLOW, T_NOON - 0.15, -11, dur=1.4)
    for k in range(4): put('ding', T_NOON + 0.1 + 0.08 * k, -20 - k, seed=6 + k)
    at(SWELL, T_STRAIGHT + 0.2, -12, dur=0.9); at(GLASSY, T_STRAIGHT + 0.3, -14)
    put('whoosh', T_ANOTHER - 0.4, -15, seed=12, dur=0.5); at(WOOD, T_STICK, -12); put('whoosh airy', T_SHADOW4 - 0.3, -16, seed=70, dur=0.6)
    at(MEASURE, T_ANGLE - 0.1, -11, dur=0.6); at(POP, T_ANGLE, -13)
    put('whoosh', T_BIG - 0.4, -15, seed=19, dur=0.5); at(POP, T_BIG - 0.1, -14); at(WIND, T_BIG + 0.25, -13, dur=T_CLOSE - T_BIG)
    tk = T_BIG + 0.3; k = 0
    while tk < T_CLOSE - 0.1: at(TICK, tk, -16 - (k % 2), dur=0.15); tk += 0.14; k += 1
    at(POP, T_CLOSE - 0.5, -11); put('success', T_CLOSE - 0.4, -17, seed=0, dur=0.9)
    # ---- exhibit 4: two globes turn; SAME SHAPE; the real Earth swells; NOT THE SAME SIZE
    put('whoosh', B[6] - 0.12, -14, seed=14); at(COINSPIN, B[6] + 0.5, -18, dur=1.4)
    at(POP, T_SHAPE - 0.1, -12); put('ding', T_SHAPE - 0.07, -16, seed=6)
    put('boing', T_SIZE - 0.05, -12, seed=0, dur=0.6); put('riser', T_SIZE - 0.3, -18, seed=0, dur=0.6); at(POP, T_SIZE - 0.1, -13)
    # ---- exhibit 5: Columbus hops; JAPAN?; the 3,000 mile arrow zips; the real Japan; the 12,000 mile arrow zips out
    put('whoosh', B[7] - 0.12, -14, seed=18); at(PAGE, B[7] + 0.4, -16, dur=0.5); at(WOOD, T_JAPAN - 0.08, -13)
    at(POP, T_JAPAN - 0.05, -12); at(MEASURE, T_THREE - 0.2, -11, dur=0.7); put('ding', T_THREE + 0.4, -16, seed=9)
    at(POP, T_TWELVE - 0.5, -12); at(MEASURE, T_TWELVE - 0.4, -10, dur=1.0); put('whoosh', T_TWELVE - 0.4, -15, seed=19, dur=0.9)
    at(POP, T_TWELVE + 0.2, -12); put('impact', T_TWELVE + 0.5, -17, seed=4)
    # ---- exhibit 6: waves and gulls round the ship; FOOD + WATER; the barrels thunk away one by one; NOT ENOUGH
    put('whoosh', B[8] - 0.12, -14, seed=20); at(OCEAN, B[8] - 0.2, -15, dur=B[9] - B[8] + 0.5); at(GULLS, B[8] + 0.2, -22, dur=B[9] - B[8])
    at(CREAK, T_CRITICS, -16, dur=0.8, off=0.3); at(POP, T_FOOD - 0.15, -12)
    for k in range(6): at(HEAVYWOOD, T_FOOD + (T_THERE8 - T_FOOD) * k / 5 - 0.25, -13 - (k % 2), dur=0.3, peak=True); at(POP, T_FOOD + (T_THERE8 - T_FOOD) * k / 5, -17)
    at(SHUT, T_THERE8 + 0.1, -6, peak=True); put('impact', T_THERE8 + 0.11, -15, seed=6)
    # ---- exhibit 7: the big globe turns to its empty side; NOTHING BUT OCEAN; a land rises with a splash - AMERICA
    put('whoosh', B[9] - 0.12, -14, seed=21); at(WHIRR, T_LOOK - 0.2, -14, dur=1.0); at(OCEAN, T_OCEAN - 0.3, -19, dur=1.6)
    at(POP, T_OCEAN - 0.1, -12); put('whoosh airy', T_SAVED - 0.3, -15, seed=31, dur=0.6)
    at(SPLASH, T_LAND - 0.1, -10); at(POP, T_LAND + 0.05, -12); put('success', T_LAND + 0.1, -15, seed=0, dur=1.0)
    # ---- exhibit 8: the twist; the book appears and its cover creaks open; 1828
    put('whoosh', B[10] - 0.12, -14, seed=22); put('impact', T_TWIST, -11, seed=3); put('boom', T_TWIST + 0.02, -18, seed=1, dur=1.0)
    at(POP, T_STORY - 0.3, -13); at(BOOKOPEN, T_BOOK10 - 0.15, -10, dur=0.8); at(CREAK, T_BOOK10 - 0.1, -18, dur=0.6, off=0.2)
    at(POP, T_Y1828 - 0.05, -11); put('ding', T_Y1828 - 0.02, -15, seed=6)
    # ---- exhibit 9: Irving hops; the quill scratches; MADE UP; thunder, the Headless Horseman, a snort, an evil laugh, fire crackles
    put('whoosh', B[11] - 0.12, -14, seed=23); at(WOOD, T_IRVING + 0.05, -14)
    for k in range(4): at(PENCIL, T_IRVING + 0.25 + 0.3 * k, -15 - (k % 2), dur=0.25, off=0.3 * (k % 3))
    at(SHUT, T_INVENTED + 0.25, -6, peak=True); put('impact', T_INVENTED + 0.26, -15, seed=4); at(LAUGH, T_SAME - 0.3, -19, dur=0.9)
    at(THUNDER, T_HEADLESS - 0.3, -11, dur=1.8); at(HORSE, T_HEADLESS + 0.1, -12, dur=1.0)
    at(EVIL, T_HORSEMAN + 0.1, -15, dur=1.3); at(FIRE, T_HEADLESS, -17, dur=END - T_HEADLESS)
    put('whoosh', T_FOLLOW - 0.15, -14, seed=22); at(WOOD, T_FOLLOW + 0.12, -12); at(WOOD, T_FOLLOW + 0.45, -14)
    put('success', T_FOLLOW + 0.1, -16, seed=0, dur=1.4)
elif name == 'salem3d':
    # Salem 1692 (one museum shot round a round room). Every sound is the thing on screen: the fire roars up and crackles, the village jeers;
    # the girls cry out, thrash and thump on the floor; a quill scratches and name tags pop; 200+ slams; a ghost whispers and swoops; the
    # judges nod, the gavel bangs, a gasp; MYTH slams; the law book thumps open; a church bell and nineteen tiny flames; the room goes dark
    # with a low boom; stones thud onto the board one by one, wood creaks; the sun and moon tick past; MORE WEIGHT lands heaviest;
    # a bell tolls and the candle hisses out; then the fire roars back up for the loop.
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'senses'))
    from sfxlib import Lib as _Lib
    from scipy.signal import resample_poly as _rs
    LB = _Lib(); END = B[-1] + DUR[-1]
    def src(sub):
        c = [e for e in LB.items if sub.lower() in e['src'].lower()]
        if not c: raise LookupError(sub)
        return sorted(c, key=lambda e: e['src'])[0]
    def clip(sub, dur=None, off=0.0, peak=False):
        x = LB.load(src(sub))
        if peak:
            env_ = np.abs(x).max(1); pk = int(np.argmax(env_)); off = max(0.0, pk / 48000 - 0.012)
        a0 = int(off * 48000); x = x[a0:] if a0 < len(x) - 2400 else x
        if dur: n = min(len(x), int(dur * 48000)); x = x[:n] * np.r_[np.ones(max(0, n - 1440)), np.linspace(1, 0, min(n, 1440))][:, None]
        return _rs(x, 147, 160, axis=0).T
    def at(sub, t, db, dur=None, off=0.0, peak=False, pan=0.0):
        if dur is not None and dur < 0.08: return
        try: M.fx_(clip(sub, dur, off, peak), t - (0.012 if peak else 0.0), db, pan)
        except LookupError as e_: print('no sound:', e_)
    def put(words, t, db, seed=0, dur=None, pan=0.0):
        c = LB.find(words)
        if not c: print('no sound:', words); return
        x = LB.load(c[seed % min(len(c), 4)])
        if dur: n = min(len(x), int(dur * 48000)); x = x[:n] * np.r_[np.ones(max(0, n - 1440)), np.linspace(1, 0, min(n, 1440))][:, None]
        M.fx_(_rs(x, 147, 160, axis=0).T, t, db, pan)
    def ev(nm):
        return json.load(open(os.path.join(os.environ.get('STUDIO_ROOT', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')), 'studio', 'samples', 'blender', nm, 'events.json')))
    MUSEUM = 'Crowd Interior Hall Museum Footsteps'; POP = 'Interface Pop High Short'; SHUT = 'shut_small_book_002'; WOOD = 'WOODImpt_Drops20_InMotionAudio'
    HEAVYWOOD = "Wooden Hit, Dark, Heavy Hit"; PAGE = 'Encyclopedia Glossy Page Turn'; BOOKOPEN = 'Book, Open, Paper'; PENCIL = 'Writing With Pencil 04'
    GLASSY = 'Interface Accept Glassy Snap'; CREAK = 'DOORGate_Wooden Metal Hinge Creaks'; GLOW = 'glow_med_C_002'; TICK = 'CLOCKTick_InsJ_Clock-07_Ticking_Single-01'
    STONE = 'Bluezone_BC0297_stone_impact_hammer_015'; BOULDER = 'boulder_impact_on_stones_14'; RING = 'Metal_Ringout_MKH8060_14'; WIND = 'WINDDsgn_Wind, Rush, Whoosh, Long x5 01'
    for k in range(int(END // 7.5) + 1): at(MUSEUM, 7.5 * k, -34, dur=7.9)
    globals().update({'T_' + k: v for k, v in ev('salem3d').items()})
    M.music_drop = 14.0; M.lufs = -13.6; M.fx_under = 11.0; M.air = 0.0
    M.hype_score(bpm=92, key=45, db=-26, anchor=T_NOTONE, plan=[(0.0, B[1], 'light'), (B[1], B[4], 'full'), (B[4], T_NOTONE - 0.05, 'build'),
                                                             (T_NOTONE - 0.05, T_NOTONE + 0.6, 'stop'), (T_NOTONE + 0.6, B[6], 'full'), (B[6], B[7], 'light'),
                                                             (B[7], T_MORE - 0.5, 'full'), (T_MORE - 0.5, T_MORE + 0.4, 'stop'), (T_MORE + 0.4, END, 'light')])
    FIRE = '24 Campfire, Dropping Fresh Pine Branches'; FIRE2 = 'FIREBurn_Loop Elements Fire Crackling Crunchy'; BOO = 'Crowd,Bar  Pub,Male,Boo'
    SCREAM = 'VO_001_Female_Scream_High_03'; CLOTH = 'Scrape_Cloth_10'; GHOSTW = 'CREATURE GHOST Male, Whisper'; GHOSTB = 'Breaths,Male,Exhale,Ghost,Evil'
    GASP = 'HMNBrth_Human, Adult, Male, Breath, Surprise, Gasp'; BELL = 'Bell_10_b'; CHURCH = '04 Church Bells, Near Distance'; SIZZ = 'SORCERY - CK - SIZZLE Water On Pan'
    ROCKS = 'SBvfe2_Medium Rock Dropping 011'
    # ---- exhibit 0 (and the loop): the fire roars up and crackles; the crowd jeers
    put('fire whoosh', 0.0, -13, seed=0, dur=1.4); at(FIRE, 0.0, -14, dur=B[1] + 0.3); at(FIRE2, 0.05, -20, dur=B[1])
    at(BOO, T_VILLAGE - 0.2, -21, dur=2.4); put('whoosh', T_EVERYONE - 0.1, -17, seed=1, dur=0.7); at(POP, T_SALEM0, -14); at(WOOD, T_WITCHES0, -15)
    at(FIRE, B[10] - 0.6, -18, dur=END - B[10] + 0.6, off=2.0); put('fire whoosh', END - 1.3, -15, seed=0, dur=1.3)
    # ---- exhibit 1: a cry, the girls drop and thrash on the floor
    put('whoosh', B[1] - 0.12, -14, seed=3); at(SCREAM, T_SCREAMED - 0.05, -22, dur=0.9)
    at(WOOD, T_SCREAMED + 0.12, -12); at(WOOD, T_SCREAMED + 0.2, -13)
    for k in range(5): at(CLOTH, T_TWISTED + 0.3 * k, -16 - (k % 2), dur=0.4)
    for k in range(4): at(POP, T_SCREAMED + 0.2 + 0.31 * k, -19, pan=0.3 * (1 if k % 2 else -1))
    at(GASP, T_HURTING, -19, dur=0.5)
    # ---- exhibit 2: the quill scratches; name tags pop on; 200+ slams
    put('whoosh', B[2] - 0.12, -14, seed=6); at(PENCIL, B[2] + 0.1, -15, dur=0.6)
    for k in range(12): at(POP, T_NAMING - 0.25 + k * (T_HUNDRED - T_NAMING + 0.1) / 12, -15 - (k % 3), pan=0.25 * ((k % 3) - 1))
    at(SHUT, T_HUNDRED + 0.05, -6, peak=True); put('impact', T_HUNDRED + 0.06, -14, seed=6); at(PAGE, T_ACCUSED, -17, dur=0.4)
    # ---- exhibit 3: the court; a ghost whispers and swoops at the girl; the judges nod; the gavel; guilty; a gasp
    put('whoosh', B[3] - 0.12, -14, seed=9); at(HEAVYWOOD, T_COURT, -18, dur=0.4, peak=True)
    at(GHOSTW, T_GHOSTS - 0.2, -14, dur=1.5); put('whoosh airy', T_ATTACK - 0.1, -13, seed=31, dur=0.7); at(GHOSTB, T_ATTACK + 0.2, -20, dur=1.0)
    for k in range(3): at(WOOD, T_BELIEVED + 0.08 * k, -18)
    put('riser', T_THIRTY - 0.4, -19, seed=0, dur=0.9); at(HEAVYWOOD, T_GUILTY, -7, dur=0.6, peak=True); put('impact', T_GUILTY + 0.01, -13, seed=4)
    at(GASP, T_GUILTY + 0.15, -17, dur=0.5)
    # ---- exhibit 4: MYTH slams on the burning picture; the law book thumps open
    put('whoosh', B[5] - 0.12, -14, seed=12); at(SHUT, T_NOTONE + 0.08, -5, peak=True); put('impact', T_NOTONE + 0.09, -12, seed=6); put('boom', T_NOTONE + 0.1, -17, seed=1, dur=1.2)
    at(BOOKOPEN, T_ENGLISH - 0.35, -11, dur=0.8); at(PAGE, T_HANGED - 0.1, -16, dur=0.4)
    # ---- exhibit 5: Gallows Hill - a church bell; nineteen little flames pop alight
    put('whoosh', T_NINETEEN - 0.35, -14, seed=14); at(CHURCH, T_NINETEEN - 0.25, -18, dur=2.2)
    for k in range(19): at(POP, T_NINETEEN - 0.15 + 0.045 * k, -20 - (k % 3), pan=0.4 * math.sin(k * 2.4))
    at(GLOW, T_GALLOWS - 0.1, -15, dur=1.0)
    # ---- exhibit 6: the lights drop; something worse
    put('whoosh', B[6] - 0.12, -14, seed=15); put('boom', T_WORSE - 0.05, -13, seed=1, dur=1.4); at(WIND, T_FARMER, -20, dur=1.6)
    # ---- exhibit 7: stones thud onto the board one by one; the board creaks; the sheriff's men
    put('whoosh', B[7] - 0.12, -14, seed=16); at(TICK, T_GILES, -18, dur=0.2); at(GASP, T_LAID - 0.1, -21, dur=0.4)
    at('WOODFric_Scrapes09_InMotionAudio', B[7] + 0.5, -15, dur=0.6); at(POP, T_GILES + 0.1, -15); at(HEAVYWOOD, T_NOTSAY, -15, dur=0.4, peak=True)
    put('whoosh airy', T_NOTSAY + 0.6, -19, seed=70, dur=0.6); at(CREAK, T_LAID - 0.6, -17, dur=0.6, off=0.3); at(WOOD, T_LAID + 0.2, -13); at(WOOD, T_LAID + 0.32, -15)
    STONE_T = [T_PILED - 0.1 + (T_TOP + 0.5 - (T_PILED - 0.1)) * j / 5 for j in range(6)] + [B[8] + 0.1 + (T_MORE - 0.35 - B[8] - 0.1) * j / 4 for j in range(5)] + [T_MORE + 0.08]
    for j, td in enumerate(STONE_T[:-1]):
        at(STONE, td + 0.32, -10 - (j % 3), peak=True, pan=0.15 * ((j % 3) - 1)); at(ROCKS, td + 0.3, -17)
        if j % 2 == 1: at(CREAK, td + 0.4, -19, dur=0.5, off=0.2 + 0.1 * j)
    # ---- exhibit 8 (same table): the sun and moon tick past twice; MORE WEIGHT lands heaviest
    for k in range(8): at(TICK, B[8] + 0.1 + (T_MORE - 0.3 - B[8]) * k / 7, -17 - (k % 2), dur=0.15)
    put('whoosh airy', B[8] + 0.2, -19, seed=31, dur=1.0); put('whoosh airy', B[8] + 1.4, -19, seed=70, dur=1.0)
    at(BOULDER, STONE_T[-1] + 0.32, -6, peak=True); put('impact', STONE_T[-1] + 0.33, -11, seed=3); put('boom', STONE_T[-1] + 0.35, -15, seed=1, dur=1.2)
    at(CREAK, STONE_T[-1] + 0.5, -15, dur=0.8, off=0.1)
    # ---- exhibit 9: a bell tolls; the candle hisses out
    put('whoosh', B[9] - 0.12, -14, seed=18); at(BELL, T_THREE, -14, dur=1.2); at(SIZZ, T_WIFE + 0.2, -19, dur=0.5); put('whoosh airy', T_WIFE + 0.25, -20, seed=31, dur=0.5)
    # ---- follow: the camera swings back round to the fire
    put('whoosh', T_FOLLOW - 0.2, -13, seed=22, dur=0.9); at(WOOD, T_FOLLOW + 0.15, -14); at(POP, T_FOLLOW + 0.5, -15)
elif name == 'glad3d':
    # Priscus and Verus (one museum shot round a round room). Swords clang on shields with sparks and the crowd roars; names thump on;
    # the big finger pops up; an hourglass flips, the crowd chants; the emperor; a clapperboard snaps; five big thumbs swing down with a
    # red hit; NOPE slams; both fingers pop up together; wooden swords clack and palms rustle, the crowd cheers; a scroll unrolls; the
    # thumb swings round with question boings; 1872 slams on the painting; then back to the clang for the loop.
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'senses'))
    from sfxlib import Lib as _Lib
    from scipy.signal import resample_poly as _rs
    LB = _Lib(); END = B[-1] + DUR[-1]
    def src(sub):
        c = [e for e in LB.items if sub.lower() in e['src'].lower()]
        if not c: raise LookupError(sub)
        return sorted(c, key=lambda e: e['src'])[0]
    def clip(sub, dur=None, off=0.0, peak=False):
        x = LB.load(src(sub))
        if peak:
            env_ = np.abs(x).max(1); pk = int(np.argmax(env_)); off = max(0.0, pk / 48000 - 0.012)
        a0 = int(off * 48000); x = x[a0:] if a0 < len(x) - 2400 else x
        if dur: n = min(len(x), int(dur * 48000)); x = x[:n] * np.r_[np.ones(max(0, n - 1440)), np.linspace(1, 0, min(n, 1440))][:, None]
        return _rs(x, 147, 160, axis=0).T
    def at(sub, t, db, dur=None, off=0.0, peak=False, pan=0.0):
        if dur is not None and dur < 0.08: return
        try: M.fx_(clip(sub, dur, off, peak), t - (0.012 if peak else 0.0), db, pan)
        except LookupError as e_: print('no sound:', e_)
    def put(words, t, db, seed=0, dur=None, pan=0.0):
        c = LB.find(words)
        if not c: print('no sound:', words); return
        x = LB.load(c[seed % min(len(c), 4)])
        if dur: n = min(len(x), int(dur * 48000)); x = x[:n] * np.r_[np.ones(max(0, n - 1440)), np.linspace(1, 0, min(n, 1440))][:, None]
        M.fx_(_rs(x, 147, 160, axis=0).T, t, db, pan)
    def ev(nm):
        return json.load(open(os.path.join(os.environ.get('STUDIO_ROOT', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')), 'studio', 'samples', 'blender', nm, 'events.json')))
    MUSEUM = 'Crowd Interior Hall Museum Footsteps'; POP = 'Interface Pop High Short'; SHUT = 'shut_small_book_002'; WOOD = 'WOODImpt_Drops20_InMotionAudio'
    HEAVYWOOD = "Wooden Hit, Dark, Heavy Hit"; PAGE = 'Encyclopedia Glossy Page Turn'; BOOKOPEN = 'Book, Open, Paper'; PENCIL = 'Writing With Pencil 04'
    GLASSY = 'Interface Accept Glassy Snap'; CREAK = 'DOORGate_Wooden Metal Hinge Creaks'; GLOW = 'glow_med_C_002'; TICK = 'CLOCKTick_InsJ_Clock-07_Ticking_Single-01'
    STONE = 'Bluezone_BC0297_stone_impact_hammer_015'; BOULDER = 'boulder_impact_on_stones_14'; RING = 'Metal_Ringout_MKH8060_14'; WIND = 'WINDDsgn_Wind, Rush, Whoosh, Long x5 01'
    for k in range(int(END // 7.5) + 1): at(MUSEUM, 7.5 * k, -34, dur=7.9)
    globals().update({'T_' + k: v for k, v in ev('glad3d').items()})
    M.music_drop = 14.0; M.lufs = -13.6; M.fx_under = 11.0; M.air = 0.0
    M.hype_score(bpm=100, key=50, db=-26, anchor=T_NOTWHAT, plan=[(0.0, B[1], 'light'), (B[1], B[3], 'full'), (B[3], T_NOTWHAT - 0.05, 'build'),
                                                              (T_NOTWHAT - 0.05, T_NOTWHAT + 0.5, 'stop'), (T_NOTWHAT + 0.5, B[8], 'full'), (B[8], T_Y1872 - 0.1, 'build'),
                                                              (T_Y1872 - 0.1, T_Y1872 + 0.4, 'stop'), (T_Y1872 + 0.4, END, 'light')])
    SLASH = 'SWSH_Sword Slash Impact V2 Assorted 18'; CLANG = 'METLImpt'; SWING = 'SWSH_Swing 3 Large 03'; SHIELD = 'WOODImpt_Impact Wood 23_DDUMAIS'
    ROAR = 'Crowd Cheering Exterior, Big Surge, Rose Bowl'; CHEER = 'Crowd Cheering Interior Short Swell 2, The Forum'; BOO = 'Crowd,Bar  Pub,Male,Boo'
    SAND = 'DESTRCrsh_san'; CLOTHF = 'CLOTHFlp_Action Inventory Open Flip Cloth'; BOING = 'boing'
    P0 = 0.9
    def clash(t0, t1, period, off, db=-9, pan=0.0, seed=0):
        n = math.floor((t0 + off) / period)
        while True:
            ts = n * period - off
            if ts > t1: break
            if ts >= t0 - 0.05:
                at(SLASH, ts - 0.02, db - 3, dur=0.4, peak=True, pan=pan); put('metal impact', ts, db, seed=(n + seed) % 4, dur=0.35, pan=pan)
                at(SWING, ts - 0.2, db - 8, dur=0.3, pan=-pan)
            n += 1
    # ---- exhibit 0 (and the loop): swords clang on shields, the crowd roars and jumps up
    clash(-0.2, B[1] - 0.4, P0, 0.08); clash(END - (B[10] + 0.6 - B[10]) - 1.4, END + 0.2, P0, 0.08 - END % P0, db=-11)
    at(CHEER, 0.0, -19, dur=B[1]); at(ROAR, T_JUMPS - 0.25, -14, dur=2.2)
    at(POP, T_COLOSSEUM, -14); put('whoosh', T_CROWD0 - 0.3, -17, seed=1, dur=0.6)
    at(CHEER, B[10] + 0.2, -19, dur=END - B[10] - 0.2, off=1.0)
    # ---- exhibit 1: the names thump on; the big finger pops up; the rule
    put('whoosh', B[1] - 0.12, -14, seed=3); at(HEAVYWOOD, T_PRISCUS, -14, dur=0.4, peak=True); at(HEAVYWOOD, T_VERUS, -15, dur=0.4, peak=True)
    at(PAGE, T_RULE, -18, dur=0.4); put('boing', T_LIFTS - 0.02, -14, seed=0, dur=0.5); at(POP, T_LIFTS, -11); put('ding', T_FINGER1 + 0.1, -16, seed=6)
    at(WOOD, T_QUITS, -15)
    # ---- exhibit 2: the long fight; the hourglass flips; the crowd begs
    put('whoosh', B[2] - 0.12, -14, seed=6); clash(B[2] + 0.3, B[3] - 0.3, 1.25, 0.3, db=-15, pan=0.2, seed=1)
    at(WOOD, T_LONG - 0.3, -14); at(SAND, T_LONG - 0.1, -19, dur=1.2); at(TICK, T_LONG + 0.4, -18, dur=0.2); at(TICK, T_LONG + 0.8, -18, dur=0.2)
    at(CHEER, T_BEGGING - 0.3, -15, dur=1.8, off=2.0); for_ = [at(CLOTHF, T_BEGGING + 0.2 * k, -20, dur=0.4) for k in range(5)]
    # ---- exhibit 3: the emperor; the thumb rocks side to side; the clapperboard snaps
    put('whoosh', B[3] - 0.12, -14, seed=9); at(GLOW, T_EMPEROR, -17, dur=0.9); at(POP, T_TITUS, -14)
    for k in range(3): at(TICK, T_CHOOSE + 0.25 * k, -17, dur=0.15)
    at(POP, T_MOVIE - 0.15, -13); at(WOOD, T_MOVIE + 0.3, -7, peak=True); put('impact', T_MOVIE + 0.31, -18, seed=2)
    # ---- exhibit 4: five thumbs swing down, one by one; red; the loser
    put('whoosh', B[4] - 0.12, -14, seed=12)
    for j in range(5): put('whoosh', T_TURNS + 0.09 * j, -17 - (j % 2), seed=12 + j, dur=0.35); at(WOOD, T_TURNS + 0.09 * j + 0.3, -16 - (j % 2))
    put('impact', T_DOWN4, -12, seed=6); put('boom', T_DOWN4 + 0.02, -17, seed=1, dur=1.1); at(BOO, T_DOWN4 + 0.1, -20, dur=1.5)
    at(SWING, T_LOSER - 0.4, -14, dur=0.3); at(SLASH, T_DIES - 0.05, -14, dur=0.4, peak=True); put('boom', T_DIES + 0.05, -14, seed=0, dur=1.3)
    at(BOO, T_DIES + 0.2, -18, dur=1.0, off=1.5); at(HEAVYWOOD, T_DIES + 0.35, -15, dur=0.5, peak=True)
    # ---- exhibit 5: NOPE; the fighting stops; both fingers pop up at the same moment
    put('whoosh', B[5] - 0.12, -14, seed=14); at(SHUT, T_NOTWHAT + 0.05, -5, peak=True); put('impact', T_NOTWHAT + 0.06, -12, seed=6)
    clash(B[5] + 0.4, T_BOTH5 - 0.2, 1.1, 0.2, db=-15, seed=2)
    put('boing', T_LIFTED - 0.02, -13, seed=0, dur=0.5); put('boing', T_LIFTED + 0.01, -15, seed=1, dur=0.5, pan=0.3); at(POP, T_LIFTED, -10)
    put('ding', T_SAME, -15, seed=6); put('ding', T_SAME + 0.05, -17, seed=7)
    # ---- exhibit 6: palms rustle, wooden swords clack onto the cushion; FREE; the crowd cheers
    put('whoosh', B[6] - 0.12, -14, seed=15); at(CLOTHF, T_TIE + 0.1, -16, dur=0.4); at(CLOTHF, T_TIE + 0.25, -17, dur=0.4)
    at(WOOD, T_WIN - 0.2, -10); at(WOOD, T_WIN, -11); at(POP, T_FREEDOM, -11); put('success', T_FREEDOM + 0.05, -16, seed=0, dur=1.0)
    at(CHEER, T_WIN - 0.1, -15, dur=1.9)
    # ---- exhibit 7: the scroll unrolls; the quill
    put('whoosh', B[7] - 0.12, -14, seed=16); at(PAGE, B[7] + 0.25, -14, dur=0.5); at(PAGE, B[7] + 0.7, -16, dur=0.5)
    at(PENCIL, T_WRITTEN, -16, dur=0.5); at(POP, T_ONLY, -14); at(GLASSY, T_DETAIL, -15)
    # ---- exhibit 8: myth number two; the thumb swings round and round; question boings
    put('whoosh', B[8] - 0.12, -14, seed=18); at(SHUT, T_MYTH8, -10, peak=True)
    for k in range(4): put('whoosh', B[8] + 0.3 + 1.2 * k, -18, seed=20 + k, dur=0.5)
    at(PAGE, T_ROMAN, -16, dur=0.4); at(POP, T_TURNED8, -13)
    for k in range(3): put('boing', T_NOBODY - 0.1 + 0.15 * k, -15 - k, seed=k, dur=0.4)
    put('whoosh', T_WAY + 0.15, -15, seed=27, dur=0.5); at(POP, T_WAY + 0.35, -15); put('boing', T_WAY + 0.45, -17, seed=2, dur=0.4)
    # ---- exhibit 9: the painting; 1872 slams on
    put('whoosh', B[9] - 0.12, -14, seed=19); at(GLOW, T_PAINTING - 0.2, -16, dur=0.9)
    at(SHUT, T_Y1872 + 0.05, -5, peak=True); put('impact', T_Y1872 + 0.06, -12, seed=6); put('boom', T_Y1872 + 0.08, -17, seed=1, dur=1.0)
    # ---- follow: back round to the arena
    put('whoosh', T_FOLLOW - 0.2, -13, seed=22, dur=0.9); at(POP, T_FOLLOW + 0.4, -15)
elif name == 'lemm3d':
    # The lemming myth: a nature film that turns into an expose (one shot). Cold open with no voice: Arctic wind, surf on the rocks, gulls, a lone
    # lemming squeaking, then the pitter-patter of the horde, squeaks, the drop and little splashes far below; a record scratch and a tape REWIND
    # (everything winding backwards); the documentary (strings over a light bed); the freeze on "not what actually happens" (a heartbeat, a long
    # whoosh round the frozen fall); burrows and a river (a brook, a swimmer); out through the screen: a projector rattles, the expose bed with a
    # low drone; typewriter, file flap, red string twangs, pins, the crate sliding; a cash register-ish clunk for "bought", the turntable whirr,
    # the broom and plops; EXPOSED slams; TV static then a news sting; back through the screen with a big whoosh to the wind on the cliff (the loop).
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'senses'))
    from sfxlib import Lib as _Lib
    from scipy.signal import resample_poly as _rs
    LB = _Lib(); END = B[-1] + DUR[-1]
    def src(sub):
        c = [e for e in LB.items if sub.lower() in e['src'].lower()]
        if not c: raise LookupError(sub)
        return sorted(c, key=lambda e: e['src'])[0]
    def clip(sub, dur=None, off=0.0, peak=False, rev=False):
        x = LB.load(src(sub))
        if peak:
            env_ = np.abs(x).max(1); pk = int(np.argmax(env_)); off = max(0.0, pk / 48000 - 0.012)
        a0 = int(off * 48000); x = x[a0:] if a0 < len(x) - 2400 else x
        if dur: n = min(len(x), int(dur * 48000)); x = x[:n] * np.r_[np.ones(max(0, n - 1440)), np.linspace(1, 0, min(n, 1440))][:, None]
        if rev: x = x[::-1]
        return _rs(x, 147, 160, axis=0).T
    def at(sub, t, db, dur=None, off=0.0, peak=False, pan=0.0, rev=False):
        if dur is not None and dur < 0.08: return
        try: M.fx_(clip(sub, dur, off, peak, rev), t - (0.012 if peak else 0.0), db, pan)
        except LookupError as e_: print('no sound:', e_)
    def put(words, t, db, seed=0, dur=None, pan=0.0, rev=False):
        c = LB.find(words)
        if not c: print('no sound:', words); return
        x = LB.load(c[seed % min(len(c), 4)])
        if dur: n = min(len(x), int(dur * 48000)); x = x[:n] * np.r_[np.ones(max(0, n - 1440)), np.linspace(1, 0, min(n, 1440))][:, None]
        if rev: x = x[::-1]
        M.fx_(_rs(x, 147, 160, axis=0).T, t, db, pan)
    def ev(nm):
        return json.load(open(os.path.join(os.environ.get('STUDIO_ROOT', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')), 'studio', 'samples', 'blender', nm, 'events.json')))
    globals().update({'T_' + k: v for k, v in ev('lemm3d').items()})
    WIND = 'WINDDsgn_Wind, Rush, Whoosh, Long x5 01'; SURF = 'Ocean Waves Surf On Rocks Close'; SURF2 = 'Ocean Waves Surf Close 2'; GULL = 'countryside quiet forest bird gull call'
    SQK = 'CREASmall_ Small Species A Voices Skitter Squeak Phrase 02'; SQK2 = 'ICEFric_Dry Ice Squeak Metal Animal Mouse Imitation Short 07'; FEET = 'ANF045'
    SPLASH = 'GS projectile splash 004'; PLOP = 'water_bubble_19'; SCRATCH = 'Record Player,Needle,Vinyl,Scratch,Abrupt,Hasty'; TAPE = 'tape_fx_001'
    GLITCH = 'Quick Glitch 26'; HEART = 'Heartbeat,Sound Design,Pulse,Throb'; BROOK = 'WATRFlow_Babbling Brook, Snow Melt'; PROJ = 'Projector_Antique_A_Run_01'
    TYPE = 'Typewriter_t5_Halda_classroom_small_close_dist'; TKEY = 'COMType_Typewriter Space Key'; PAGE = 'Encyclopedia Glossy Page Turn'; SHUT = 'shut_small_book_002'
    POP = 'Interface Pop High Short'; WOOD = 'WOODImpt_Drops20_InMotionAudio'; STATIC = 'Radio Static 9'; SHUTTER = 'Camera Shutter Click Design Rise And Quick Stereo'
    DRONE = 'DSGNDron_Tense Metallic Tone, Cinematic, Eerie, Wail'; PAPER = 'A4 Printing Paper Rattle Page Turn Tail'; TICK = 'CLOCKTick_InsJ_Clock-07_Ticking_Single-01'
    GRASS = 'grass 3 single step 3'
    M.music_drop = 13.0; M.lufs = -14.0; M.fx_under = 10.0; M.air = 0.0
    M.hype_score(bpm=96, key=45, db=-25, anchor=T_EXPOSED, plan=[(0.0, 2.5, 'build'), (2.5, 3.4, 'stop'), (3.4, 6.8, 'light'), (6.8, 11.45, 'full'), (11.45, 13.1, 'stop'),
                                                               (13.1, 20.1, 'light'), (20.1, 21.9, 'build'), (21.9, T_EXPOSED - 0.05, 'full'), (T_EXPOSED - 0.05, T_EXPOSED + 0.5, 'stop'),
                                                               (T_EXPOSED + 0.5, 37.8, 'full'), (37.8, 40.0, 'build'), (40.0, END, 'light')])
    am = [45, 52, 57, 60]; fm = [41, 48, 53, 57]; cm = [48, 55, 60, 64]; gm = [43, 50, 55, 59]
    for t0_, t1_, ch in ((3.4, 6.8, am), (6.8, 9.2, fm), (9.2, 11.45, cm), (13.1, 16.0, am), (16.0, 20.1, fm)): M.strings(ch, t0_, t1_ + 0.4, -27)     # the nature-film strings
    M.drone(20.1, 38.9, root=33, db=-27); M.drone(0.0, 2.5, root=33, db=-28)
    # ---- the cliff, the cold open: wind, surf, gulls, a squeak; the horde patters past and over; splashes far below
    at(WIND, 0.0, -18, dur=3.0); at(SURF, 0.0, -19, dur=2.6); at(SURF2, 0.9, -18, dur=1.6); at(GULL, 0.3, -27, dur=1.6); at(SQK, 0.15, -19, dur=0.7)
    for k in range(14): at(FEET, 0.35 + 0.15 * k, -20 - (k % 3), dur=0.25, pan=0.3 * math.sin(k * 1.7))
    for k in range(5): at(SQK2, 0.6 + 0.37 * k, -21 - (k % 2), dur=0.3, pan=0.4 * math.sin(k * 2.3))
    put('whoosh', 1.0, -15, seed=3, dur=0.9); put('whoosh airy', 1.9, -16, seed=31, dur=0.8)
    for k in range(9): at(SPLASH if k % 3 == 0 else PLOP, 1.55 + 0.11 * k, -22 - (k % 3), dur=0.35, pan=0.2 * math.sin(k))
    # ---- REWIND: a needle scratch, the tape winds back (everything played backwards), a glitch as it catches
    at(SCRATCH, 2.47, -11, dur=0.5); at(TAPE, 2.55, -13, dur=0.8); at(SURF, 2.55, -21, dur=0.75, rev=True); put('whoosh', 2.6, -16, seed=5, dur=0.7, rev=True)
    for k in range(6): at(SQK2, 2.6 + 0.1 * k, -22, dur=0.15, rev=True)
    at(GLITCH, 3.28, -14, dur=0.3); put('whoosh', 3.32, -14, seed=9, dur=0.9); at(SURF, 3.4, -18, dur=1.6); at(GULL, 3.5, -24, dur=1.2); at(WIND, 3.3, -22, dur=3.6, off=2.0); at(SURF2, 3.3, -21, dur=7.0)
    # ---- the documentary: the wide over the sea, the horde running, the plunge
    put('whoosh', 4.0, -16, seed=8, dur=1.2); at(GULL, 5.2, -26, dur=1.5)
    put('whoosh', 7.0, -16, seed=12, dur=0.9)
    for k in range(26): at(FEET, 7.2 + 0.16 * k, -21 - (k % 3), dur=0.22, pan=0.35 * math.sin(k * 1.3))
    for k in range(7): at(SQK2, 7.4 + 0.55 * k, -22, dur=0.3, pan=0.3 * math.sin(k * 2.1))
    for k in range(10): at(SPLASH if k % 3 == 0 else PLOP, 10.3 + 0.12 * k, -21 - (k % 3), dur=0.35)
    put('whoosh', 10.4, -15, seed=14, dur=0.8)
    # ---- the freeze: a heartbeat and a long slow whoosh round the frozen fall (no dead air)
    at(GLITCH, 11.5, -15, dur=0.25); at(HEART, 11.5 + 0.05, -16, dur=1.7); put('whoosh airy', 11.5 + 0.2, -15, seed=70, dur=1.6); at(WIND, 11.5, -24, dur=1.8, off=4.0)
    # ---- the truth: burrows (pops and squeaks, little feet in grass), the brook and the swimmer
    put('whoosh', 13.1, -14, seed=16, dur=1.1)
    for k in range(10): at(POP, T_EXPLODE - 0.25 + 0.12 * k, -21 - (k % 3), pan=0.3 * math.sin(k * 1.9))
    for k in range(6): at(SQK, T_EXPLODE + 0.1 + 0.4 * k, -23, dur=0.4, pan=0.3 * math.sin(k * 2.7))
    for k in range(14): at(GRASS, T_SPREAD + 0.14 * k, -22 - (k % 3), dur=0.3, pan=0.3 * math.sin(k))
    put('whoosh', 16.4, -15, seed=18, dur=1.0); at(BROOK, 16.5, -19, dur=4.2); at(PLOP, 16.95, -16, dur=0.5)
    for k in range(10): at(PLOP, 17.2 + 0.22 * k, -25, dur=0.25)
    at(SPLASH, 19.4, -21, dur=0.4); at(SQK, 19.6, -21, dur=0.5)
    # ---- out of the screen: the projector starts, the expose bed and drone
    put('whoosh', 20.2, -13, seed=20, dur=1.4); at(PROJ, 20.4, -20, dur=18.4); at(SHUTTER, 20.5, -18)
    # ---- the desk: file flips open, typing
    put('whoosh', 22.0, -16, seed=21, dur=0.7); at(PAGE, T_DISNEY - 0.35, -14, dur=0.6)
    for k in range(18): at(TKEY if k % 6 == 5 else TYPE, 22.25 + 0.12 * k, -18 - (k % 2), dur=0.12)
    at(TICK, T_WHITE, -16, dur=0.2)
    # ---- the board: string twangs and pins, Alberta pops, the crate slides, the note
    put('whoosh', 25.0, -15, seed=22, dur=0.8)
    for k in range(3): at(WOOD, T_CREW - 0.3 + 0.15 * k, -17); put('boing', T_CREW - 0.25 + 0.15 * k, -24, seed=k)
    at(POP, T_ALBERTA - 0.1, -13); at(WOOD, T_ALBERTA - 0.05, -14)
    for k in range(10): at(POP, T_ALBERTA + 0.1 + 0.06 * k, -22)
    at(PAPER, T_ALBERTA + 0.2, -19, dur=1.0); at(POP, T_WILD - 0.35, -14); at(PAGE, T_WILD - 0.3, -18, dur=0.4)
    # ---- the reconstruction: bought; the turntable whirrs up; the broom and the plops
    put('whoosh', 27.9, -15, seed=23, dur=0.8); at(SHUT, T_BOUGHT - 0.1, -12, peak=True); put('coin', T_BOUGHT, -16, seed=0)
    at('MECHMisc_Tool Tape Measure Pull Retract Spring Slide Spin Long 07', T_SPINNING - 0.3, -17, dur=1.6)
    for k in range(6): at(SQK2, T_SPINNING + 0.1 + 0.2 * k, -23, dur=0.2)
    put('whoosh', 30.3, -16, seed=24, dur=0.6)
    for k in range(5): at('Scrape_Cloth_10', T_DROVE + 0.25 * k, -19, dur=0.3)
    for k in range(6): at(PLOP, T_DROVE + 0.5 + 0.17 * k, -17 - (k % 2), dur=0.3)
    # ---- EXPOSED; the TV: static, then a news sting; 1982
    put('whoosh', 32.4, -15, seed=25, dur=0.6); at(SHUT, T_EXPOSED - 0.05, -5, peak=True); put('impact', T_EXPOSED - 0.04, -12, seed=6); put('boom', T_EXPOSED, -17, seed=1, dur=1.2)
    put('whoosh', 33.6, -16, seed=26, dur=0.7); at(STATIC, 33.7, -21, dur=T_REPORTER - 0.3 - 33.7); at(GLITCH, T_REPORTER - 0.35, -15, dur=0.25)
    put('riser', T_REPORTER - 0.2, -22, seed=0, dur=1.0); at(TICK, T_INVEST, -18, dur=0.2); at(POP, T_Y1982 - 0.1, -12); put('impact', T_Y1982 - 0.08, -16, seed=4)
    # ---- back through the screen, a swoop to the cliff, the wind and the lone lemming again (the loop)
    put('whoosh', 37.9, -14, seed=27, dur=0.8); put('whoosh', 38.55, -11, seed=28, dur=1.3); at(SHUTTER, 38.7, -17)
    at(WIND, 39.0, -20, dur=END - 39.0, off=1.0); at(SURF, 39.2, -21, dur=END - 39.2); at(GULL, 40.4, -27, dur=1.4)
    at(SQK, 41.0, -21, dur=0.6); at(SHUT, T_FRAMED + 0.05, -11, peak=True); put('impact', T_FRAMED + 0.06, -17, seed=3)
elif name == 'flan3d':
    # The Flannan Isles, 1900, first person, eleven shots, played like a horror game cutscene (owner, 2026-12-07: "almost horror... much more
    # eerie"). A low horror bed under everything (a dark pad, sub rumbles, bowed metal), thunder on every lightning flash the picture has, a
    # metal groan rising into each reveal and a gong sting on it, the stopped clock as one reversed tick into silence, a slow heartbeat on the
    # log and on the coat. Real sounds stay: the boat, the quay, the latch and the long door creak, boots, the storm muffled by thick walls,
    # the railing banging at the west landing, the wave. Nothing at all after the last word.
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'senses'))
    from sfxlib import Lib as _Lib
    from scipy.signal import resample_poly as _rs
    LB = _Lib(); END = D
    def src(sub):
        c = [e for e in LB.items if sub.lower() in e['src'].lower()]
        if not c: raise LookupError(sub)
        return sorted(c, key=lambda e: e['src'])[0]
    def clip(sub, dur=None, off=0.0, rev=False, lp=None, hp=None):
        x = LB.load(src(sub)); a0 = int(off * 48000); x = x[a0:] if a0 < len(x) - 2400 else x
        if dur:
            n = min(len(x), int(dur * 48000)); fo = min(n, 4800); x = x[:n] * np.r_[np.ones(max(0, n - fo)), np.linspace(1, 0, fo)][:, None]
            fi = min(n, 960); x[:fi] *= np.linspace(0, 1, fi)[:, None]
        if rev: x = x[::-1]
        y = _rs(x, 147, 160, axis=0).T
        if lp: y = S.lp(y, lp)
        if hp: y = S.hp(y, hp)
        return y
    def at(sub, t, db, dur=None, off=0.0, pan=0.0, rev=False, lp=None, hp=None, mus=False):
        try: (M.mu if mus else M.fx_)(clip(sub, dur, off, rev, lp, hp), t, db, pan)
        except LookupError as e_: print('no sound:', e_)
    def bed(sub, t0, t1, db, lp=None, off=0.0, pan=0.0, swell=None, fade=0.03, mus=False):
        """a long ambience from t0 to t1 (looped if the file is short), with soft ends and an optional level curve"""
        try: x = LB.load(src(sub))
        except LookupError as e_: print('no sound:', e_); return
        x = _rs(x, 147, 160, axis=0).T; n = int((t1 - t0) * SR); a0 = int(off * SR) % max(1, x.shape[1] - 1)
        x = np.concatenate([x[:, a0:]] + [x] * (n // max(1, x.shape[1]) + 2), axis=1)[:, :n]
        if lp: x = S.lp(x, lp)
        e_ = M.env(n, fade, fade)                                      # hard edges: the sound cuts with the picture
        if swell is not None: e_ = e_ * np.interp(np.arange(n) / SR, np.linspace(0, n / SR, len(swell)), swell)
        (M.mu if mus else M.fx_)(x * e_, t0, db, pan)
    TMJ = json.load(open(sys.argv[2])); VO_ = TMJ['voice']; VEND = VO_[-1][1]
    LN = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'samples', 'blender', 'flan3d', 'lines.json')))
    def wt(i, k):
        """when line i's word k starts (same spread as the picture's word_t)"""
        w = LN[i].split(); ww = [len(x.strip('.,?!')) + 2.0 for x in w]; a_, b_ = VO_[i]
        return a_ + (b_ - a_) * sum(ww[:k]) / sum(ww)
    LINES_ = [0, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12]
    SH = [0.0] + [B[l] - 0.05 for l in LINES_[1:]] + [D]; SH[1] = B[2] - 0.12
    STRIKES = [(SH[0] + 3.2, 1.0), (SH[1] + 6.5, 0.8), (wt(5, 29), 0.9), (wt(7, 29), 0.8), (SH[6] + 2.0, 0.8), (wt(8, 25), 0.7),
               (SH[7] + 1.2, 1.0), (SH[7] + 4.0, 0.7), (SH[8] + 0.8, 1.0), (SH[8] + 4.6, 0.9), (SH[8] + 8.0, 1.0), (SH[9] + 2.5, 0.6)]   # = the picture's flashes
    WIND = 'WINDDsgn_Wind, Rush, Whoosh, Long x5 01'; STORM = 'WINDDsgn_EXT, Eye Of The Storm'; SURF = 'Ocean Waves Surf On Rocks Close'; SURF2 = 'Ocean Waves Surf Close 2'
    LAP = 'water lapping against harbour wall and ship hull 02'; LAP2 = 'WATRWave_Water Lapping against port'; CREAK = 'Creepy Door, Slow Creak_03'
    DOOR = 'DOORCreak_Wooden Door, Opening and Closing 09'; LATCH = 'Cabin,frontdoor,deadbolt,lock,latch,thick,open,hyper'; STEP = 'PM_SDNG_Single_Step_Footstep_46'
    STEP2 = 'PM_SDNG_Single_Step_Footstep_19'; WSTEP = 'wooden floor 1 loop'; RATTLE = 'METLMvmt_Metal Rattle 11'
    RUMBLE = 'THUN_Interior Thunder Rumble_JF_INT Storm_01'; WHIT = 'Bluezone_BC0298_designed_water_impact_006'; CLOTH = 'Scrape_Cloth_10'; ROPE = 'AMBNaut_Atmos, EXT Marina'
    SPLASH = 'GS projectile splash 004'; WOOD = 'WOODImpt_Drops20_InMotionAudio'
    CRACK = 'STORM_Texas Rain Thunder Initial Crash Boom Storm 01'; DIST = 'THUN_InsJ_Thunder_Distant_01'
    PAD = 'ambience very heavy-hearted aggressive suspenceful drone type pad'; LOWR = 'Super Low Rumbles, Apocalypse, Underwater, Groans'
    BOWED = 'Note Howl Metallic Bowed Reverb Eerie Single 06'; GROAN = 'DSGNRise_Cinematic Metallic Riser, Trailer, Designed Groan_JF_Haunted Metal Vol 2_08'
    STING = 'DSGNDron_Gong, Drone, Stinger 28'; HEART = 'Heart_Beat_02'; RCLOCK = 'CLOCKTick_ClockMultiReverseReverb58'; HORN = 'Cinematic Horn Braam, Epic, Cinematic, Dark, Instrument, Huge-32'
    FLARE = 'steampunk_weapon_flare_shot_explosion_003'
    M.music_drop = 3.0; M.lufs = -14.0; M.fx_under = 8.0; M.air = 0.0; M._cta_done = True       # no subscribe ding (end on silence)
    # ---- the horror bed: a dark pad under the whole film, sub rumble that rises outside, a low drone; thinning to almost nothing at the end
    bed(PAD, 0.0, SH[10], -24, mus=True, swell=[0.5, 0.8, 0.7, 0.9, 0.8, 1.0, 1.0, 1.1, 0.9, 0.7]); bed(PAD, SH[10], VEND + 0.1, -30, mus=True, off=40.0)
    bed(LOWR, 0.0, SH[3], -26, mus=True); bed(LOWR, SH[6], SH[9], -22, mus=True, off=20.0, swell=[0.7, 1.0, 1.2, 1.1])
    M.drone(1.0, SH[6], root=29, db=-31); M.drone(SH[6], SH[9], root=28, db=-28); M.drone(SH[9], VEND, root=29, db=-33)
    M.strings([40, 41, 47], SH[3] + 0.5, SH[5], -40, c0=150, c1=500); M.strings([39, 40, 46, 47], SH[7], SH[9], -36, c0=200, c1=900)   # a dissonant cluster
    for t_ in (SH[0] + 6.0, SH[3] + 3.0, SH[6] + 5.0, SH[9] + 1.5): at(BOWED, t_, -27, mus=True)        # a bowed-metal howl now and then
    # ---- thunder with every flash (the crack close outside, a dull boom inside)
    for t0, s_ in STRIKES:
        inside = SH[3] <= t0 < SH[6] or t0 >= SH[10]
        if inside: at(RUMBLE, t0 + 0.15, -16 + 6 * (s_ - 1), dur=4.0, lp=500)
        else: at(CRACK, t0 + 0.05, -12 + 6 * (s_ - 1), dur=5.0); at(DIST, t0 + 1.2, -20, dur=4.0, lp=900)
    # ---- the reveals: a metal groan rises in, a gong sting lands on the word
    for t_, db in ((wt(1, 14), -15), (wt(5, 29), -13), (wt(7, 29), -15), (wt(8, 38), -16), (wt(11, 10), -17), (wt(12, 4), -18)):
        at(GROAN, t_ - 2.6, -22, dur=2.6)
        try: M.solo_(clip(STING, 5.5), t_ - 0.02, db)                  # the sting rides over the hush
        except LookupError as e_: print('no sound:', e_)
        M.shape(t_ - 1.7, t_ - 0.05, -8, 0.35)                         # the room drops away just before it (horror needs the contrast)
    # ---- 1: the boat (wind, water on the hull, oars, creaks)
    bed(STORM, 0.0, SH[1] + 0.05, -18, swell=[0.8, 1.0, 0.9, 1.0]); bed(WIND, 0.0, SH[1], -22, off=3.0); bed(LAP, 0.0, SH[1], -16); bed(SURF, 0.0, SH[1], -24)
    k = 0
    while 0.35 + k / 0.55 < SH[1] - 0.5:
        t_ = 0.35 + k / 0.55; at(WOOD, t_, -24, pan=-0.4); at(WOOD, t_ + 0.04, -26, pan=0.4); at(SPLASH, t_ + 0.25, -27, dur=0.5); k += 1   # the oars bite
    for t_ in (0.9, 4.2, 8.5, 12.0): at(CREAK, t_, -27, dur=1.1, off=1.5 if t_ > 1 else 0.0)
    at(LAP2, 2.4, -20, dur=1.5)
    # ---- 2: the quay: the horn, the rocket, nothing answers but the wind
    at(WOOD, SH[1] + 0.06, -17); at(LAP2, SH[1], -19, dur=4.5); bed(STORM, SH[1], SH[2], -19, off=8.0); bed(SURF2, SH[1], SH[2], -22); bed(WIND, SH[1], SH[2], -22, off=9.0)
    at(STEP, SH[1] + 0.85, -14); at(STEP2, SH[1] + 1.6, -15); at(STEP, SH[1] + 2.5, -19); at(STEP2, SH[1] + 3.0, -20)
    at(HORN, wt(2, 16) - 0.1, -22, dur=3.0, lp=700)                    # the ship's horn, far behind you
    at(FLARE, wt(2, 20), -24, dur=2.5, lp=2500)                         # the rocket
    at(WIND, wt(2, 32) - 0.3, -18, dur=3.0, off=14.0)                        # "...the only thing that answers is the wind"
    # ---- 3: the yard, the latch, the long door creak, inside (the storm falls away behind the walls)
    bed(STORM, SH[2], SH[2] + 3.0, -20, off=14.0); bed(STORM, SH[2] + 2.8, SH[3], -25, lp=600, off=17.0); bed(SURF, SH[2], SH[3], -27, lp=1500)
    for k in range(3): at(STEP if k % 2 else STEP2, SH[2] + 0.15 + 0.45 * k, -17)
    at(LATCH, SH[2] + 1.42, -15, dur=0.8); at(CREAK, SH[2] + 1.6, -15, dur=2.6); at(DOOR, SH[2] + 1.65, -21, dur=1.6)
    at(WSTEP, SH[2] + 2.45, -20, dur=1.2)
    # ---- 4-6: inside: the storm through thick walls, creaks; the clock: one reversed tick into silence; heartbeat on the log
    bed(STORM, SH[3], SH[6], -27, lp=350, off=21.0); bed(SURF, SH[3], SH[6], -31, lp=450, off=5.0)
    at(CREAK, SH[3] + 2.0, -29, dur=0.8, off=2.0); at(CREAK, SH[4] + 3.0, -30, dur=0.9, off=0.5); at(CREAK, SH[5] + 1.0, -31, dur=0.8, off=1.2)
    at(RCLOCK, wt(5, 18) - 1.6, -22, dur=1.8)                            # time running backwards into the stopped clock
    at(CLOTH, SH[4] + 1.5, -30, dur=0.8); at(CLOTH, SH[4] + 5.0, -31, dur=0.7)
    at(HEART, SH[5] + 0.5, -21, dur=SH[6] - SH[5] - 0.6)
    for t_ in (SH[3] + 1.0, SH[5] + 0.3): at(WSTEP, t_, -24, dur=0.9)
    # ---- 7: the west landing: wind rises, the railing bangs, the sea roars below
    bed(STORM, SH[6], SH[7], -15, off=26.0, swell=[0.5, 0.9, 1.0, 1.0]); bed(WIND, SH[6], SH[7], -20, off=15.0); bed(SURF, SH[6], SH[7], -16, off=7.0); bed(SURF2, SH[6], SH[7], -19, off=2.0)
    for k in range(5): at(STEP if k % 2 else STEP2, SH[6] + 0.15 + 0.45 * k, -17)
    for k, t_ in enumerate((1.3, 2.9, 3.6, 5.1, 6.6, 8.2, 9.9)): at(RATTLE, SH[6] + t_, -21 - (k % 2) * 2, dur=0.8, pan=-0.3)
    for t_ in (0.6, 3.0, 5.4, 8.0, 10.2): at(WHIT, SH[6] + t_ + 0.5, -24, dur=1.2, lp=2500)
    # ---- 8: the reconstruction: a deep ocean rumble, rising wind, one big crash, cut
    bed(STORM, SH[7], SH[8] + 0.02, -13, off=33.0, swell=[0.6, 0.8, 1.0, 1.2]); bed(SURF, SH[7], SH[8], -17, off=12.0)
    at(RUMBLE, SH[7], -15, dur=SH[8] - SH[7] + 0.02, lp=400)
    at(WHIT, SH[8] - 0.55, -9, dur=0.6); at(SURF, SH[8] - 0.6, -10, dur=0.6, off=1.0); at(RUMBLE, SH[8] - 0.5, -10, dur=0.55, lp=250)
    # ---- 9: the island from the sea in the storm (the theories): the storm all round, low and heavy
    bed(STORM, SH[8], SH[9], -15, off=50.0); bed(SURF2, SH[8], SH[9], -18, off=4.0); bed(WIND, SH[8], SH[9], -20, off=30.0)
    # ---- 10: after: soft wind, the sea far down
    bed(WIND, SH[9] + 0.03, SH[10], -24, off=20.0); bed(SURF2, SH[9] + 0.03, SH[10], -27, off=9.0)
    # ---- 11: the coat: near silence, a slow heartbeat; nothing after the question
    bed(STORM, SH[10], VEND + 0.25, -36, lp=300, off=40.0); at(CLOTH, SH[10] + 1.0, -34, dur=0.6); at(HEART, SH[10] + 0.4, -24, dur=VEND - SH[10] - 0.6)
    M.shape(VEND + 0.05, END + 0.5, -60, 0.15)
elif name == 'celeste3d':
    # The Mary Celeste, 4 December 1872, first person (one of the Dei Gratia's men), twelve shots, played like a horror game cutscene.
    # A dark bed under everything (pad, sub rumble, bowed metal, a dissonant string cluster), the ship always alive around you (sails
    # flogging, rigging whistling, the hull and the timbers creaking, water slapping the hull), a groan rising into each reveal and a
    # gong sting on it; the child's cabin gets a music box, far away and slowed; the night reconstruction gets the gale, rain and thunder
    # on every flash. Nothing at all after the last word.
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'senses'))
    from sfxlib import Lib as _Lib
    from scipy.signal import resample_poly as _rs
    LB = _Lib(); END = D
    def src(sub):
        c = [e for e in LB.items if sub.lower() in e['src'].lower()]
        if not c: raise LookupError(sub)
        return sorted(c, key=lambda e: e['src'])[0]
    def clip(sub, dur=None, off=0.0, rev=False, lp=None, hp=None, rate=1.0):
        x = LB.load(src(sub)); a0 = int(off * 48000); x = x[a0:] if a0 < len(x) - 2400 else x
        if dur:
            n = min(len(x), int(dur * 48000 * rate)); fo = min(n, 4800); x = x[:n] * np.r_[np.ones(max(0, n - fo)), np.linspace(1, 0, fo)][:, None]
            fi = min(n, 960); x[:fi] *= np.linspace(0, 1, fi)[:, None]
        if rev: x = x[::-1]
        y = _rs(x, int(147 * 100 / rate), 16000, axis=0).T if rate != 1.0 else _rs(x, 147, 160, axis=0).T
        if lp: y = S.lp(y, lp)
        if hp: y = S.hp(y, hp)
        return y
    def at(sub, t, db, dur=None, off=0.0, pan=0.0, rev=False, lp=None, hp=None, mus=False, rate=1.0):
        try: (M.mu if mus else M.fx_)(clip(sub, dur, off, rev, lp, hp, rate), t, db, pan)
        except LookupError as e_: print('no sound:', e_)
    def bed(sub, t0, t1, db, lp=None, off=0.0, pan=0.0, swell=None, fade=0.03, mus=False, hp=None):
        try: x = LB.load(src(sub))
        except LookupError as e_: print('no sound:', e_); return
        x = _rs(x, 147, 160, axis=0).T; n = int((t1 - t0) * SR); a0 = int(off * SR) % max(1, x.shape[1] - 1)
        x = np.concatenate([x[:, a0:]] + [x] * (n // max(1, x.shape[1]) + 2), axis=1)[:, :n]
        if lp: x = S.lp(x, lp)
        if hp: x = S.hp(x, hp)
        e_ = M.env(n, fade, fade)
        if swell is not None: e_ = e_ * np.interp(np.arange(n) / SR, np.linspace(0, n / SR, len(swell)), swell)
        (M.mu if mus else M.fx_)(x * e_, t0, db, pan)
    TMJ = json.load(open(sys.argv[2])); VO_ = TMJ['voice']; VEND = VO_[-1][1]
    LN = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'samples', 'blender', 'celeste3d', 'lines.json')))
    def wt(i, k):
        w = LN[i].split(); ww = [len(x.strip('.,?!')) + 2.0 for x in w]; a_, b_ = VO_[i]
        return a_ + (b_ - a_) * sum(ww[:k]) / sum(ww)
    SH = [0.0, B[2] - 0.12, B[3] - 0.05, B[4] - 0.05, B[5] - 0.05, B[6] - 0.05, VO_[6][1] + 0.55, wt(7, 4) - 0.12, B[9] - 0.05, B[10] - 0.05, B[11] - 0.05, B[12] - 0.05, D]
    STRIKES = [(SH[9] + 0.9, 1.0), (SH[9] + 3.9, 0.8), (SH[9] + 7.2, 1.0), (SH[9] + 9.4, 0.7), (SH[10] + 1.4, 0.9), (SH[10] + 3.9, 0.6)]   # = the picture's flashes
    DECK = 'PM_COSTAL_SPAIN_11 Marina'; WIRES = '38 Wind_hurricane_wires_whistle'; OCEAN = 'Ocean Waves 2017 Kauai Night Waves'; FAR = 'Distant Ocean Waves - Loop'
    LAP = 'water lapping against harbour wall and ship hull 02'; LAP2 = 'WATRWave_Water Lapping against port'; BOW = 'Boat,Bow Wash,Ferry,Midship'
    TIMBER = 'Old wood floor_creak_creaking_slow_back and forth_04'; CREAK = 'Creepy Door, Slow Creak_03'; WIND = 'WINDDsgn_Wind, Rush, Whoosh, Long x5 01'
    STORM = 'WINDDsgn_EXT, Eye Of The Storm'; RAIN = 'PM_ECR_6 Rain, City, Medium'; RAINW = 'RAINInt_Heavy Rain on Window'
    STEP = 'PM_SDNG_Single_Step_Footstep_46'; STEP2 = 'PM_SDNG_Single_Step_Footstep_19'; WSTEP = 'wooden floor 1 loop'
    WOOD = 'WOODImpt_Drops20_InMotionAudio'; SPLASH = 'GS projectile splash 004'; SLOSH = 'WATRLap_Small Waves sloshing onto Rock Slabs'; CASK = 'OBJCont_Flask,wood,canteen'
    GLASS = 'GLASMvmt_Whoosh Glass Crystal Fragments Sharp Shards Dry 05'; SWORD = 'Sword Ring Scrape Gleam 02'; CHAIN = 'METAL CHAIN Old Barn, Manipulation, Clinking 04'
    MBOX = 'SBmb_Music Box B 028'; HEART = 'Heart_Beat_02'; CLOTH = 'Scrape_Cloth_10'; FLAG = 'Wind, School, Choppy, Strong, Wet, Flagpole'
    CRACK = 'STORM_Texas Rain Thunder Initial Crash Boom Storm 01'; DIST = 'THUN_InsJ_Thunder_Distant_01'; RUMBLE = 'THUN_Interior Thunder Rumble_JF_INT Storm_01'
    PAD = 'ambience very heavy-hearted aggressive suspenceful drone type pad'; LOWR = 'Super Low Rumbles, Apocalypse, Underwater, Groans'
    BOWED = 'Note Howl Metallic Bowed Reverb Eerie Single 06'; GROAN = 'DSGNRise_Cinematic Metallic Riser, Trailer, Designed Groan_JF_Haunted Metal Vol 2_08'
    STING = 'DSGNDron_Gong, Drone, Stinger 28'; WAIL = 'DSGNRise_Cinematic Metallic Riser, Trailer, Designed Eerie Wail'
    M.music_drop = 3.0; M.lufs = -14.0; M.fx_under = 8.0; M.air = 0.0; M._cta_done = True
    # ---- the horror bed
    bed(PAD, 0.0, SH[11], -24, mus=True, swell=[0.5, 0.8, 0.7, 0.9, 0.8, 1.0, 1.0, 1.1, 0.9, 0.7]); bed(PAD, SH[11], VEND + 0.1, -29, mus=True, off=40.0)
    bed(LOWR, 0.0, SH[2], -27, mus=True); bed(LOWR, SH[9], SH[11], -21, mus=True, off=20.0, swell=[0.7, 1.0, 1.2, 1.1])
    M.drone(1.0, SH[9], root=29, db=-31); M.drone(SH[9], SH[11], root=28, db=-27); M.drone(SH[11], VEND, root=29, db=-32)
    M.strings([40, 41, 47], SH[2] + 0.5, SH[5], -40, c0=150, c1=500); M.strings([39, 40, 46, 47], SH[5], SH[9], -37, c0=200, c1=900)
    for t_ in (SH[0] + 7.0, SH[2] + 3.0, SH[5] + 2.0, SH[7] + 5.0, SH[11] + 2.0): at(BOWED, t_, -27, mus=True)
    # ---- thunder on every flash
    for t0, s_ in STRIKES: at(CRACK, t0 + 0.05, -11 + 6 * (s_ - 1), dur=5.0); at(DIST, t0 + 1.2, -19, dur=4.0, lp=900)
    # ---- the reveals: a groan rises in, the room drops away, a gong sting lands on the word
    for t_, db in ((wt(1, 13), -15), (wt(4, 33), -17), (wt(6, 30), -13), (wt(8, 27), -14), (wt(11, 11), -17), (wt(12, 25), -16)):
        at(GROAN, t_ - 2.6, -22, dur=2.6)
        try: M.solo_(clip(STING, 5.5), t_ - 0.02, db)
        except LookupError as e_: print('no sound:', e_)
        M.shape(t_ - 1.7, t_ - 0.05, -8, 0.35)
    # ---- 1: on the Dei Gratia's bow: the sea, her bow wash, wind in her rigging, the far ship's sails flogging (faint); the telescope draws out
    bed(OCEAN, 0.0, SH[1], -17, swell=[0.9, 1.0, 1.0, 0.8]); bed(BOW, 0.0, SH[1], -24, lp=1800); bed(WIRES, 0.0, SH[1], -28); bed(WIND, 0.0, SH[1], -23, off=3.0)
    for t_ in (0.4, 5.2, 9.0): at(TIMBER, t_, -27, dur=2.5, off=t_)
    at(CLOTH, wt(1, 7), -22, dur=0.8)                                    # the telescope out of its case
    bed(FLAG, wt(1, 0), SH[1], -32, lp=2500)                             # her sails flogging, far off
    # ---- 2: the boat: oars, water on the planks; her hull looming; the stern creaking over us
    bed(LAP, SH[1], SH[2], -17); bed(OCEAN, SH[1], SH[2], -21, off=20.0); bed(WIRES, SH[1], SH[2], -29, off=10.0)
    k = 0
    while SH[1] + 0.35 + k / 0.55 < SH[2] - 1.5:
        t_ = SH[1] + 0.35 + k / 0.55; at(WOOD, t_, -23, pan=-0.4); at(WOOD, t_ + 0.04, -25, pan=0.4); at(SPLASH, t_ + 0.25, -26, dur=0.5); k += 1
    bed(DECK, SH[1] + 4.0, SH[2], -24, swell=[0.2, 0.7, 1.0]); at(CREAK, SH[1] + 5.5, -24, dur=1.6, off=0.5); at(TIMBER, SH[1] + 7.5, -22, dur=2.4)
    # ---- 3-8, 12: aboard (daylight): the ship alive round you, the deck ambience, timbers, rigging; inside, the same muffled
    for a_, b_, inside in ((SH[2], SH[3], False), (SH[3], SH[4], False), (SH[4], SH[5], True), (SH[5], SH[6], True), (SH[6], SH[7], False), (SH[7], SH[9], True), (SH[11], VEND + 0.2, False)):
        if inside:
            bed(DECK, a_, b_, -30, lp=600, off=a_); bed(OCEAN, a_, b_, -30, lp=500, off=a_); bed(TIMBER, a_, b_, -24, off=a_ * 0.7)
        else:
            bed(DECK, a_, b_, -18, off=a_); bed(WIRES, a_, b_, -27, off=a_); bed(LAP2, a_, b_, -24, off=a_); bed(FLAG, a_, b_, -29, lp=3000, off=a_)
    # 3: steps on the deck, the creak, the glass under your boot at the binnacle
    for k in range(3): at(STEP if k % 2 else STEP2, SH[2] + 0.2 + 0.5 * k, -19)
    at(TIMBER, wt(3, 5) - 0.2, -17, dur=2.4); at(CREAK, wt(3, 16), -23, dur=1.2); at(GLASS, wt(3, 28) - 0.15, -20, dur=1.2)
    # 4: the hold below: water slopping round the barrels, a cask knocking; the rod
    bed(SLOSH, SH[3], wt(4, 18), -18, lp=1800); at(CASK, SH[3] + 1.5, -22, dur=2.5); at(WOOD, SH[3] + 3.6, -24, lp=900); at(WOOD, SH[3] + 5.2, -26, lp=900)
    at(LOWR, SH[3], -25, dur=wt(4, 18) - SH[3], mus=True)
    # 5: the galley: water over the floor, the lantern swinging (its chain), a pot ticking against its hook
    bed(SLOSH, SH[4], SH[5], -24, lp=1200, off=6.0); at(CHAIN, SH[4] + 0.8, -27, dur=2.0); at(CHAIN, SH[4] + 3.4, -28, dur=1.5)
    for k in range(3): at(STEP if k % 2 else STEP2, SH[4] + 0.15 + 0.45 * k, -21)
    # 6: the cabin: a heartbeat; a music box far off, slowed down (the child's); the lamp chain; the sword's ring on the reveal
    at(HEART, SH[5] + 0.4, -22, dur=SH[6] - SH[5] - 0.4); at(MBOX, SH[5] + 1.0, -27, dur=5.5, lp=2500, mus=True, rate=0.8)
    at(CHAIN, SH[5] + 2.5, -30, dur=1.5); at(SWORD, wt(6, 30) - 0.05, -23, dur=1.5)
    # 7: the empty chocks: a gust, the slack lashing knocking
    at(WIND, SH[6], -22, dur=1.8, off=6.0); at(WOOD, SH[6] + 0.4, -24); at(WOOD, SH[6] + 1.1, -27)
    # 8-9: the desk, the slate, nothing; the sword on the table: the heartbeat again, the lamp, a long low breath of the hull
    at(CHAIN, SH[7] + 1.0, -29, dur=1.8); at(HEART, wt(8, 0), -23, dur=SH[9] - wt(8, 0) - 0.4); at(TIMBER, wt(8, 20), -20, dur=2.6)
    at(SWORD, SH[8] + 0.6, -26, dur=1.4, lp=4000)
    # ---- 10-11: the night: the gale, rain, the hull labouring, the sails thrashing; oars; the line creaking taut; then the yawl alone, quieter, darker
    bed(STORM, SH[9], SH[11] + 0.03, -14, off=33.0, swell=[0.6, 0.9, 1.0, 1.0, 0.8]); bed(RAIN, SH[9], SH[11] + 0.03, -19); bed(OCEAN, SH[9], SH[11], -16, off=40.0)
    bed(FLAG, SH[9], SH[10], -22, lp=4000); at(CREAK, SH[9] + 2.0, -22, dur=1.5); at(TIMBER, SH[9] + 4.5, -20, dur=2.5)
    k = 0
    while SH[9] + 3.0 + k / 0.5 < SH[11] - 0.8:
        t_ = SH[9] + 3.0 + k / 0.5; at(WOOD, t_, -27, pan=-0.3); at(SPLASH, t_ + 0.25, -28, dur=0.5); k += 1
    at(WAIL, SH[10] - 1.0, -25, dur=4.0, mus=True)
    # ---- 12: the stern, daylight again, quiet: the rope creaking on the taffrail, the sea; then nothing after the question
    at(CREAK, SH[11] + 1.0, -25, dur=1.4, off=1.0); at(TIMBER, SH[11] + 3.5, -24, dur=2.4); at(HEART, SH[11] + 0.4, -25, dur=VEND - SH[11] - 0.6)
    M.shape(VEND + 0.05, END + 0.5, -60, 0.15)
elif name == 'tacoma3d':
    # Galloping Gertie, one continuous shot. Summer: a light bouncy bed, a breeze, gulls, cars humming over the rolling road, the steel
    # creaking with each wave. A tape-stop into November 7: the gale, the cables whistling, the road groaning on every twist (every 5 s),
    # a low drone and strings climbing; the car, the dog's bark, the skid, the door, the fall, cloth scraping as he crawls, his heartbeat.
    # 11:02: a whip crack for every rope that snaps, the steel tearing, the drop, a deep water hit and the spray coming back down.
    # The diagram: the light bed again under a steady wind that grows with the flutter. Under the water: muffled, bubbles, a calm pad.
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'senses'))
    from sfxlib import Lib as _Lib
    from scipy.signal import resample_poly as _rs
    LB = _Lib(); END = D
    def src(sub):
        c = [e for e in LB.items if sub.lower() in e['src'].lower()]
        if not c: raise LookupError(sub)
        return sorted(c, key=lambda e: e['src'])[0]
    def clip(sub, dur=None, off=0.0, rev=False, lp=None, hp=None, rate=1.0):
        x = LB.load(src(sub)); a0 = int(off * 48000); x = x[a0:] if a0 < len(x) - 2400 else x
        if dur:
            n = min(len(x), int(dur * 48000 * rate)); fo = min(n, 4800); x = x[:n] * np.r_[np.ones(max(0, n - fo)), np.linspace(1, 0, fo)][:, None]
            fi = min(n, 960); x[:fi] *= np.linspace(0, 1, fi)[:, None]
        if rev: x = x[::-1]
        y = _rs(x, int(147 * 100 / rate), 16000, axis=0).T if rate != 1.0 else _rs(x, 147, 160, axis=0).T
        if lp: y = S.lp(y, lp)
        if hp: y = S.hp(y, hp)
        return y
    def at(sub, t, db, dur=None, off=0.0, pan=0.0, rev=False, lp=None, hp=None, mus=False, rate=1.0):
        try: (M.mu if mus else M.fx_)(clip(sub, dur, off, rev, lp, hp, rate), t, db, pan)
        except LookupError as e_: print('no sound:', e_)
    def bed(sub, t0, t1, db, lp=None, off=0.0, pan=0.0, swell=None, fade=0.6, mus=False, hp=None):
        try: x = LB.load(src(sub))
        except LookupError as e_: print('no sound:', e_); return
        x = _rs(x, 147, 160, axis=0).T; n = int((t1 - t0) * SR); a0 = int(off * SR) % max(1, x.shape[1] - 1)
        x = np.concatenate([x[:, a0:]] + [x] * (n // max(1, x.shape[1]) + 2), axis=1)[:, :n]
        if lp: x = S.lp(x, lp)
        if hp: x = S.hp(x, hp)
        e_ = M.env(n, fade, fade)
        if swell is not None: e_ = e_ * np.interp(np.arange(n) / SR, np.linspace(0, n / SR, len(swell)), swell)
        (M.mu if mus else M.fx_)(x * e_, t0, db, pan)
    TMJ = json.load(open(sys.argv[2])); VO_ = TMJ['voice']; VEND = VO_[-1][1]
    _TD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'samples', 'blender', 'tacoma3d')
    LN = json.load(open(os.path.join(_TD, 'lines.json')))
    # The picture is laid out on the first read (tacoma3d/times.json) and warped line by line onto the current read (the scene's
    # read.json). The sound is placed on the same layout clock, then every time goes through W() onto the film, like the picture.
    _DS = json.load(open(os.path.join(_TD, 'times.json'))); _dv = _DS['voice']
    _ws = np.array([0.0] + [v for ab in _dv for v in ab] + [_dv[-1][1] + 1.6]); _wf = np.array([0.0] + [v for ab in VO_ for v in ab] + [VO_[-1][1] + 1.6])
    W = lambda t_: float(np.interp(t_, _ws, _wf))
    VO_ = _dv; B = _DS['starts']; END = float(_ws[-1])
    _at0, _bed0 = at, bed
    def at(sub, t, *aa, **kw): _at0(sub, W(t), *aa, **kw)
    def bed(sub, t0, t1, *aa, **kw): _bed0(sub, W(t0), W(t1), *aa, **kw)
    class _MW:                                                       # the mix calls the section makes, with their times warped
        def __getattr__(s_, k): return getattr(M_, k)
        def __setattr__(s_, k, v): setattr(M_, k, v)
        def hype_score(s_, anchor=0.0, plan=(), **kw): M_.hype_score(anchor=W(anchor), plan=[(W(a_), W(b_), m_) for a_, b_, m_ in plan], **kw)
        def drone(s_, t0, t1, **kw): M_.drone(W(t0), W(t1), **kw)
        def strings(s_, notes, t0, t1, *aa, **kw): M_.strings(notes, W(t0), W(t1), *aa, **kw)
        def pad(s_, notes, t0, t1, *aa, **kw): M_.pad(notes, W(t0), W(t1), *aa, **kw)
        def shape(s_, t0, t1, *aa): M_.shape(W(t0), W(t1), *aa)
    M_ = M; M = _MW()
    def wd(i, word, end=False):
        w = [x.strip('.,?!').lower() for x in LN[i].split()]; ww = [len(x) + 2.0 for x in LN[i].split()]; k = w.index(word); a_, b_ = VO_[i]
        return a_ + (b_ - a_) * sum(ww[:k + (1 if end else 0)]) / sum(ww)
    # the film's story clock (as in the scene)
    T_NOV = B[3] - 0.9; T_CAR = VO_[4][0] - 1.0; T_TWIST0 = wd(5, 'whole') - 0.6; T_TWIST1 = VO_[6][0] + 0.6; T_SLIDE = VO_[7][0]; T_OUT = wd(7, 'got')
    T_THROWN = wd(7, 'threw'); T_CRAWL = VO_[8][0] - 0.3; T_SNAP = wd(9, 'snapped') - 1.2; T_FALL = wd(9, 'fell') - 0.5; T_SPLASH = T_FALL + math.sqrt(2 * 59.4 / 9.81)
    T_DIAG = VO_[10][0] - 1.6; T_FLUT = VO_[11][0]; T_DIVE = VO_[12][0] - 0.4; T_APART = wd(11, 'apart')
    def cam_z(t):                                                    # the dive path (as the scene's rig 10) to find where we go under
        k = min(1.0, max(0.0, (t - 70.3) / 3.5)); k = k * k * (3 - 2 * k)
        P_ = [58.8, 38, 6, -16, -46]; seg = min(3, int(k * 4)); u = k * 4 - seg; p0 = P_[max(seg - 1, 0)]; p1 = P_[seg]; p2 = P_[seg + 1]; p3 = P_[min(seg + 2, 4)]
        return 0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3)
    T_UNDER = next(t / 100 for t in range(7030, 7400) if cam_z(t / 100) < 0)
    print('tacoma times', dict(nov=round(T_NOV, 2), twist=round(T_TWIST0, 2), snap=round(T_SNAP, 2), splash=round(T_SPLASH, 2), under=round(T_UNDER, 2)))
    BREEZE = '28 lake, high wind in tree tops, birds, daytime - QUAD XY LR'; GULLS = '205300 - Crazy Harbor Seagulls'; LAP = 'lake_waves_lapping_gentle_02'
    CARR = 'VEHCar_Various Driving at Slow Speed 15 06'; CREAKH = 'DSGNRise_Tense Metallic Creaky Hits, Groan'; STRESS = 'MINE SHAFT Wood Metal Stress Very Long 06'
    STORM = 'WINDDsgn_EXT, Eye Of The Storm'; GUSTS = 'Wind Gusts 2016 Lookout Snow - Biggest Gusts Long'; WIRES = '38 Wind_hurricane_wires_whistle'
    SURF = 'Ocean Waves Surf Close 2'; TURB = 'WINDInt_Loop Weather Wind Whipping Constricted Flow Turbulent 01'
    GROAN = 'DSGNRise_Cinematic Metallic Riser, Trailer, Designed Groan_JF_Haunted Metal Vol 2_08'; RISE = 'DSGNRise_Cinematic Metallic Riser, Trailer, Designed,_JF_Haunted Metal Vol 2_39'
    DEEPHIT = 'DSGNTonl_Deep Metallic Hits, Epic, Sub, Bass'; RATTLE = 'DSGNRise_Deep Metallic Rattle, Tense, Epic'
    BARK = 'ANMLDog_Dog Barks, Multiple, Indoors'; SKID = 'Skids_Tarmac_t3_exterior_skidding_wet_tires'; DOOR = 'VEHDoor_Car Foley Car Door Open and Close Exterior 04'
    THUD = 'WOODImpt_Drops20_InMotionAudio'; CLOTH = 'Scrape_Cloth_10'; HEART = 'Heart_Beat_02'
    WHIP = 'WEAPWhip_WHIP Snap Crack 05'; DEBRIS = 'METLCrsh_Drop Fall Metal Rattle Scrap Debris_06'; MDEB = 'Bluezone_BC0236_metal_debris_055'
    CRACK = 'ice, surface cracking, fissure, fast, hard-003'; BLASTW = 'Whoosh,Sound Design,Blast,Watery,Crash'; WHIT = 'WATRImpt_Impact Water Deep Submerge Bubble Drown Ship Hit 05'
    USPL = 'underwater_splash_large_06'; BOOM = 'STORM_Texas Rain Thunder Initial Crash Boom Storm 01'; LOWR = 'Super Low Rumbles, Apocalypse, Underwater, Groans'
    RAIN = 'RAINInt_Heavy Rain on Window'; UNDERA = 'Ivo Vicic - Underwater textures/91'; BUBL = 'STFX Underwater Liquid very slow and low bubbles'
    M.music_drop = 3.0; M.lufs = -14.0; M.fx_under = 7.0; M.air = 0.0; M._cta_done = True
    # ---- music: a light bouncy bed for the summer (tape-stop into November), tension under the gale, the light bed again for the diagram, a calm pad below
    M.hype_score(bpm=104, key=50, db=-22, anchor=0.0, plan=((0.0, T_NOV, 'light'), (T_NOV, T_DIAG + 1.5, 'stop'), (T_DIAG + 1.5, T_DIVE - 0.6, 'light'), (T_DIVE - 0.6, END + 1, 'stop')))
    M.drone(T_NOV, T_SPLASH + 1.0, root=38, db=-27); M.strings([50, 53, 57], T_CAR, T_TWIST0, -36, c0=250, c1=700); M.strings([49, 50, 53, 56], T_TWIST0, T_SNAP + 0.5, -32, c0=300, c1=2200)
    at(RISE, T_SNAP - 3.2, -21, dur=3.3, mus=True)
    M.pad([38, 45, 50, 53, 57], T_SPLASH + 0.5, T_DIAG + 2.5, -31, bright=900)
    M.pad([41, 48, 53, 57], T_DIVE - 0.4, END + 0.3, -24, bright=1300, a=1.5, r=1.0)
    # ---- summer: breeze and gulls, water, the joyriders' cars, the steel creaking as each wave runs through
    bed(BREEZE, 0.0, T_NOV + 1.0, -22); bed(GULLS, 0.0, T_NOV + 0.5, -31, lp=5000); bed(LAP, 0.0, T_NOV + 1.0, -28)
    bed(CARR, 0.0, 15.0, -24, swell=[0.8, 1.0, 0.7, 0.9, 1.0, 0.8]); at(CARR, 9.5, -27, dur=5.0, off=12.0, pan=0.4)
    for k in range(5): at(CREAKH, 0.8 + 3.0 * k, -28 - (k % 2) * 2, dur=2.2, lp=3500)
    # ---- November 7: the gale, the cables whistling, rougher water
    bed(STORM, T_NOV - 0.5, T_DIAG + 2.8, -17, off=20.0, swell=[0.6, 0.9, 1.0, 1.1, 1.1, 1.0, 1.0, 0.9]); bed(GUSTS, T_NOV, T_DIAG + 2.5, -20)
    bed(WIRES, T_NOV + 0.5, T_DIAG + 0.5, -25); bed(SURF, T_NOV, T_DIAG, -25, lp=2500)
    # Coatsworth's car: the engine from the tower to the stop, louder while we ride beside it; Tubby barks at the window
    bed(CARR, T_CAR - 1.5, T_TWIST0 + 4.0, -20, off=30.0, swell=[0.4, 0.7, 1.3, 1.3, 1.0, 0.6, 0.3])
    at(BARK, wd(4, 'tubby') + 0.15, -23, dur=1.1, lp=2600)
    # the twist: the road groans at every swing (every 5 s), deep hits at the ends of the swing, concrete cracking
    t_ = T_TWIST0 + 0.4; k = 0
    while t_ < T_SNAP:
        at(GROAN if k % 2 else STRESS, t_, -18 + min(4, k), dur=2.4, off=(k * 1.7) % 6)
        at(DEEPHIT, t_ + 1.25, -24 + min(5, k), dur=1.6); t_ += 2.5; k += 1
    for t2 in (T_TWIST1 + 0.7, T_TWIST1 + 3.1, T_SLIDE + 1.2, T_CRAWL + 1.5): at(CRACK, t2, -24, dur=1.0)
    at(RATTLE, T_TWIST0 - 0.3, -24, dur=3.0)
    # the slide, the door, the fall, the crawl (cloth on concrete), his heart
    at(SKID, T_SLIDE + 0.2, -19, dur=2.4); at(SKID, T_SLIDE + 2.7, -23, dur=1.6, off=1.0)
    at(DOOR, T_OUT - 0.55, -18, dur=1.0); at(BARK, T_OUT + 0.9, -26, dur=0.9, lp=1800, off=0.5)
    at(THUD, T_THROWN + 0.45, -17); at(CLOTH, T_THROWN + 0.3, -22, dur=0.7)
    for j in range(5): at(CLOTH, T_CRAWL + 0.6 + 0.85 * j, -24 - (j % 2) * 2, dur=0.6, off=0.2 * j)
    at(HEART, T_THROWN - 0.5, -21, dur=T_SNAP - T_THROWN - 1.0)
    # 11:02: a whip crack for each rope, east to west, then the steel tearing loose, the drop, the hit, the spray coming down
    for j in range(12): at(WHIP, T_SNAP + 0.11 * j + 0.03, -17 - (j % 3) * 2, dur=0.6, pan=0.5 - 0.08 * j)
    at(DEBRIS, T_FALL - 0.15, -14, dur=3.0); at(MDEB, T_FALL + 0.4, -18, dur=2.0); at(LOWR, T_FALL, -16, dur=4.0, mus=True)
    at(BLASTW, T_SPLASH - 0.55, -13, dur=2.0); at(WHIT, T_SPLASH - 0.05, -6, dur=3.5); at(BOOM, T_SPLASH, -10, dur=4.5, lp=1500); at(LOWR, T_SPLASH + 0.2, -14, dur=5.0, mus=True, off=6.0)
    at(USPL, T_SPLASH + 0.5, -17, dur=2.5); bed(RAIN, T_SPLASH + 0.9, T_SPLASH + 6.5, -16, swell=[1.0, 0.9, 0.6, 0.3])
    M.shape(T_SNAP - 0.8, T_SNAP + 0.05, -6, 0.3)                                   # a held breath before the first rope goes
    M.shape(T_SPLASH - 1.0, T_SPLASH - 0.1, -5, 0.3)                                # and a dip so the hit lands
    M.shape(T_SPLASH - 0.05, T_SPLASH + 2.6, 5.5, 0.2)                              # the hit and its spray, loud
    M.shape(0.0, T_NOV, -5.5, 0.8)                                                  # summer sits under the gale
    M.shape(T_TWIST0, T_SNAP - 0.8, 3.0, 1.5)                                       # the twist builds louder than the calm parts
    M.shape(T_DIAG + 1.5, T_DIVE - 0.5, -4.0, 0.8)                                  # the diagram is calmer than the collapse
    # ---- the diagram: steady wind (it rises with the flutter), the road groaning bigger each swing, the tearing apart
    bed(TURB, T_DIAG, T_DIVE + 0.5, -21, swell=[0.6, 0.7, 0.7, 0.8, 1.0, 1.3, 1.4, 0.8])
    t_ = T_FLUT + 0.6; k = 0
    while t_ < T_APART:
        at(GROAN if k % 2 else STRESS, t_, -24 + 1.5 * k, dur=2.2, off=(k * 2.3) % 6); t_ += 2.5; k += 1
    at(DEBRIS, T_APART - 0.1, -17, dur=2.5); at(DEEPHIT, T_APART, -16, dur=2.0)
    # ---- under the water: the plunge, the muffled deep, slow bubbles, sea life quiet
    at(USPL, T_UNDER - 0.1, -15, dur=2.5); bed(UNDERA, T_UNDER, END + 0.5, -17); bed(BUBL, T_UNDER + 0.5, END + 0.5, -22)
    M.shape(T_UNDER, END + 0.5, -4.5, 0.8)
    M = M_; B = M.B; END = M.D
elif name == 'citicorp3d':
    # Citicorp Center, one continuous shot. A Lexington Avenue street (traffic, a cab whooshing past, horns), a light bed under the
    # tower and its braces; the damper's low hum in the crown. White-outs: a soft whoosh into the engineer's office (room tone, his
    # phone line, pencil on paper) and back out at the joint. The bolts: metal creaks, a riser, the wind at the corner, pings as they
    # snap, a deep groan as the tower could tip. The storm: thunder at the power cut, the damper powering down, rain. Night: city hum,
    # the welding arc crackling behind the plywood, hits as plates go on. The climb to the coast: wind rushing, a drone and strings as
    # Ella comes north; a resolve when she turns; street again, papers, a calm close.
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'senses'))
    from sfxlib import Lib as _Lib
    from scipy.signal import resample_poly as _rs
    LB = _Lib(); END = D
    def src(sub):
        c = [e for e in LB.items if sub.lower() in e['src'].lower()]
        if not c: raise LookupError(sub)
        return sorted(c, key=lambda e: e['src'])[0]
    def clip(sub, dur=None, off=0.0, rev=False, lp=None, hp=None, rate=1.0):
        x = LB.load(src(sub)); a0 = int(off * 48000); x = x[a0:] if a0 < len(x) - 2400 else x
        if dur:
            n = min(len(x), int(dur * 48000 * rate)); fo = min(n, 4800); x = x[:n] * np.r_[np.ones(max(0, n - fo)), np.linspace(1, 0, fo)][:, None]
            fi = min(n, 960); x[:fi] *= np.linspace(0, 1, fi)[:, None]
        if rev: x = x[::-1]
        y = _rs(x, int(147 * 100 / rate), 16000, axis=0).T if rate != 1.0 else _rs(x, 147, 160, axis=0).T
        if lp: y = S.lp(y, lp)
        if hp: y = S.hp(y, hp)
        return y
    def at(sub, t, db, dur=None, off=0.0, pan=0.0, rev=False, lp=None, hp=None, mus=False, rate=1.0):
        try: (M.mu if mus else M.fx_)(clip(sub, dur, off, rev, lp, hp, rate), t, db, pan)
        except LookupError as e_: print('no sound:', e_)
    def bed(sub, t0, t1, db, lp=None, off=0.0, pan=0.0, swell=None, fade=0.6, mus=False, hp=None):
        try: x = LB.load(src(sub))
        except LookupError as e_: print('no sound:', e_); return
        x = _rs(x, 147, 160, axis=0).T; n = int((t1 - t0) * SR); a0 = int(off * SR) % max(1, x.shape[1] - 1)
        x = np.concatenate([x[:, a0:]] + [x] * (n // max(1, x.shape[1]) + 2), axis=1)[:, :n]
        if lp: x = S.lp(x, lp)
        if hp: x = S.hp(x, hp)
        e_ = M.env(n, fade, fade)
        if swell is not None: e_ = e_ * np.interp(np.arange(n) / SR, np.linspace(0, n / SR, len(swell)), swell)
        (M.mu if mus else M.fx_)(x * e_, t0, db, pan)
    TMJ = json.load(open(sys.argv[2])); VO_ = TMJ['voice']; B = TMJ['starts']
    _TD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'samples', 'blender', 'citicorp3d')
    LN = json.load(open(os.path.join(_TD, 'lines.json'))); END = VO_[-1][1] + 1.6
    def wd(i, word, nth=0, end=False):
        w = [x.strip('.,?!').lower() for x in LN[i].split()]; ww = [len(x.strip('.,?!')) + 2.0 for x in LN[i].split()]; k = [j for j, x in enumerate(w) if x == word][nth]; a_, b_ = VO_[i]
        return a_ + (b_ - a_) * sum(ww[:k + (1 if end else 0)]) / sum(ww)
    # the scene's story clock (as in citicorp3d/parts/20_world.py)
    T_W1 = 0.5 * (VO_[3][1] + VO_[4][0]); T_W2 = 0.5 * (VO_[5][1] + VO_[6][0]); T_GUST = VO_[7][0]; T_SNAP = wd(7, 'snap'); T_TOPPLE = wd(7, 'topple')
    T_DARK = wd(8, 'power'); T_ODDS = wd(8, 'odds'); T_WELD = VO_[10][0]; T_PLATES = wd(10, 'plates'); T_RISE = VO_[10][1] + 0.1; T_ELLA = wd(11, 'ella')
    T_EVAC = wd(11, 'secret'); T_TURN = VO_[12][0]; T_DIVE = wd(12, 'welding') - 0.4; T_STRIKE = VO_[13][0] - 0.4
    print('citicorp times', dict(w1=round(T_W1, 2), w2=round(T_W2, 2), snap=round(T_SNAP, 2), dark=round(T_DARK, 2), rise=round(T_RISE, 2), turn=round(T_TURN, 2)))
    STREET = 'AMBUrbn_Ambience, City, Madrid'; TRAFFIC = 'AMBTraf_Downtown Construction Traffic Light Walla 03'; HORNS = 'car protests ambient 08'
    PASS = 'Dodge_Pass By_Movement-22'; WHOOSH = 'WINDDsgn_Wind, Rush, Whoosh, Long x5 01'; HUM = 'MACHAppl_Deep Fridge Hum, Buzz, Electric Tone, Deep'
    ROOM = 'Room tone_Empty School_Dining hall, faint traffic'; RING = 'Antique Wooden Phone (1930) - USA Standard Ringing 01'; PICK = 'COMTelph_Antique Telephone Pick Up & Drop Ear Piece'
    PENCIL = 'Writing With Pencil 04'; PAPER = 'A4 Printing Paper Rattle Page Turn Tail'; TYPE = 'Typewriter_t9_Halda_classroom_med_med_dist'
    CREAKM = 'DSGNRise_Tense Metallic Creaky Hits, Groan'; STRESS = 'MINE SHAFT Wood Metal Stress Very Long 06'; RISER = 'DSGNRise_Cinematic Metallic Riser, Trailer, Designed,_JF_Haunted Metal Vol 2_39'
    GROAN = 'DSGNRise_Cinematic Metallic Riser, Trailer, Designed Groan_JF_Haunted Metal Vol 2_08'; PING = 'MECHClik_Tools Metal Snapping'; METHIT = 'Bluezone_BC0251_heavy_metal_impact_metal_plate_medium'
    DEEPHIT = 'DSGNTonl_Deep Metallic Hits, Epic, Sub, Bass'; GUSTS = 'Wind Gusts 2016 Lookout Snow - Biggest Gusts Long'; WIRES = '38 Wind_hurricane_wires_whistle'
    STORM = 'WINDDsgn_EXT, Eye Of The Storm'; THUNDER = 'STORM_Texas Rain Thunder Initial Crash Boom Storm 01'; RAIN = 'RAINInt_Heavy Rain on Window'
    PDOWN = 'Whoosh,Sound Design,Power Down,Groan,Choppy,Very High'; NIGHTC = 'AMBUrbn_City Nightlife Ext Street'; WELD = 'Arc Weld Electrical Sparks 3'; WELD2 = '70-Welding-Electric-Micro1'
    SAW = 'METLFric_Steel Welding & Grinding, Machine, Industrial'; HURW = 'WINDTonl_Wind Strong Gusts Hurricane Vents Rattle 06'; LOWR = 'Super Low Rumbles, Apocalypse, Underwater, Groans'
    BRAAM = 'DSGNBram_Braam Dystopian C'; NEWS = 'Newspaper Static Foley Rummage'; SIRENF = 'AMB_ValleySirensCoyotes'
    M.music_drop = 3.0; M.lufs = -14.0; M.fx_under = 7.0; M.air = 0.0; M._cta_done = True
    # ---- music: a light bed for the city and the tower; stop for the office; tension from the bolts through the storm; light again for
    # the night welding; a drone and strings for Ella; a warm pad as she turns away; the light bed to close
    M.hype_score(bpm=100, key=52, db=-22, anchor=0.0, plan=((0.0, T_W1 - 0.3, 'light'), (T_W1 - 0.3, T_W2 + 0.5, 'stop'), (T_W2 + 0.5, T_DARK + 0.4, 'build'),
                                                          (T_DARK + 0.4, T_WELD - 0.5, 'stop'), (T_WELD - 0.5, T_RISE, 'light'), (T_RISE, T_TURN + 0.5, 'stop'),
                                                          (T_TURN + 0.5, T_STRIKE, 'stop'), (T_STRIKE, END + 1, 'light')))
    M.pad([40, 47, 52, 56], T_W1 - 0.2, T_W2 + 0.3, -30, bright=1100)                       # the office: a soft thinking pad
    M.drone(T_W2, T_DARK + 2.0, root=40, db=-28); M.strings([52, 55, 59], T_GUST - 1.0, T_TOPPLE + 1.0, -32, c0=300, c1=1800)
    M.strings([50, 53, 57, 60], T_DARK - 0.5, VO_[9][1], -33, c0=250, c1=1200)
    M.drone(T_RISE, T_TURN + 1.0, root=38, db=-26); M.strings([50, 53, 57], T_RISE + 0.5, T_TURN + 0.2, -30, c0=300, c1=2400)
    M.pad([45, 52, 57, 61, 64], T_TURN + 0.3, T_STRIKE + 0.5, -27, bright=1500, a=0.8, r=1.0)
    at(BRAAM, T_ELLA - 0.2, -24, dur=2.5, mus=True)
    # ---- the street: Lexington traffic, a cab sweeping past the camera, horns; the hum of the damper in the crown
    bed(STREET, 0.0, T_W1, -24); bed(TRAFFIC, 0.0, T_W1, -26, off=5.0); at(HORNS, 2.0, -30, dur=4.0, lp=5000)
    at(PASS, -0.15, -15, dur=2.2, pan=-0.3)
    at(WHOOSH, VO_[2][0] - 0.3, -24, dur=2.0); at(CREAKM, VO_[2][0] + 1.0, -30, dur=2.0, lp=3000)
    bed(HUM, VO_[3][0] - 0.5, T_W1, -24, lp=900)
    at(WHOOSH, T_W1 - 0.5, -18, dur=1.2, off=3.0); at(WHOOSH, T_W2 - 0.5, -18, dur=1.2, off=6.0)
    # ---- the office: room tone, a typewriter down the hall, the phone line, pencil and paper
    bed(ROOM, T_W1 - 0.1, T_W2 + 0.2, -26); bed(TYPE, T_W1 + 0.5, T_W2, -36, lp=3500)
    at(PICK, T_W1 + 0.15, -24, dur=1.2); at(PAPER, wd(5, 'wind') - 0.4, -24, dur=1.0); at(PENCIL, wd(5, 'checked') - 0.2, -20, dur=2.4)
    # ---- the bolts: the tower's steel creaking, wind building at the corner, pings as the bolts snap, a deep groan as it could tip
    bed(STREET, T_W2, T_GUST + 0.5, -30, lp=2000); bed(STRESS, T_W2 + 0.2, T_TOPPLE + 1.0, -26)
    bed(GUSTS, T_GUST - 0.4, VO_[8][1], -19, swell=[0.3, 0.8, 1.0, 1.0, 0.9, 1.0, 1.0]); bed(WIRES, T_GUST, T_TOPPLE + 1.5, -27)
    at(RISER, T_SNAP - 1.6, -22, dur=1.8, mus=True)
    for j in range(8): at(PING, T_SNAP - 0.35 + 0.05 * (j % 7) + 0.02 * j, -17 - (j % 3) * 2, dur=0.5, pan=-0.4 + 0.1 * j)
    at(METHIT, T_SNAP, -16, dur=1.4); at(GROAN, T_TOPPLE - 0.3, -16, dur=2.8); at(DEEPHIT, T_TOPPLE + 0.4, -16, dur=1.8)
    # ---- the storm at the crown: wind, thunder at the power cut, the damper powering down, rain
    bed(STORM, VO_[7][1] - 0.5, VO_[9][1] + 0.5, -18, off=12.0, swell=[0.5, 0.9, 1.0, 1.0, 0.8, 0.4]); bed(RAIN, VO_[8][0] - 0.2, VO_[9][1], -22, swell=[0.4, 1.0, 1.0, 0.6])
    bed(HUM, VO_[8][0] - 0.5, T_DARK + 0.1, -22, lp=900)
    at(THUNDER, T_DARK - 0.3, -10, dur=4.0); at(PDOWN, T_DARK - 0.05, -18, dur=1.6, lp=4000)
    at(DEEPHIT, T_ODDS + 0.2, -20, dur=1.5)
    # ---- night: the city hum, the welding behind the plywood, hits as the plates go on
    bed(NIGHTC, VO_[9][0] - 0.2, T_RISE + 0.5, -28, lp=3000)
    at(WHOOSH, VO_[10][0] - 0.6, -22, dur=1.4, off=9.0)
    bed(WELD, T_WELD + 0.3, T_PLATES + 1.0, -19); bed(WELD2, T_WELD + 0.8, T_PLATES + 0.6, -24)
    bed(SAW, T_PLATES - 0.2, T_RISE, -26, swell=[0.6, 1.0, 1.0, 0.5])
    for j in range(9): at(METHIT, T_PLATES + 0.25 + 0.3 * j, -24 - (j % 3) * 2, dur=0.6, pan=-0.5 + 0.12 * j, lp=4000)
    # ---- up to the coast: a rush of air on the climb, high wind, Ella coming north, sirens far off for the evacuation plans
    at(WHOOSH, T_RISE - 0.1, -16, dur=2.5, off=1.0); bed(HURW, T_RISE + 0.5, T_TURN + 2.5, -20, swell=[0.4, 0.8, 1.0, 1.0, 0.6])
    at(LOWR, T_ELLA - 0.5, -20, dur=4.0, mus=True); at(SIRENF, T_EVAC, -28, dur=3.5, lp=4000)
    at(WHOOSH, T_DIVE - 0.2, -17, dur=2.4, off=4.0)
    # ---- back on the street: traffic in daylight, the newsstand (papers rustle), a calm close
    bed(STREET, T_DIVE + 1.0, END + 0.5, -24, off=20.0); bed(TRAFFIC, T_DIVE + 1.0, END + 0.5, -28, off=15.0)
    at(NEWS, T_STRIKE + 0.6, -22, dur=2.0); at(PASS, VO_[14][0] - 0.5, -20, dur=2.0, pan=0.3)
    M.shape(T_W1 - 0.2, T_W2 + 0.2, -3.0, 0.5)                                    # the office is quieter
    M.shape(T_GUST, T_TOPPLE + 1.0, 3.0, 0.6)                                      # the bolts and the lean, louder
    M.shape(T_DARK - 0.6, T_DARK - 0.15, -5.0, 0.2)                                # a held breath before the thunder
    M.shape(VO_[9][0], VO_[9][1], -3.5, 0.5)                                       # he reports his own mistake: a quiet moment
elif name == 'vasa3d':
    # Vasa, Stockholm 1628, one continuous shot. The hook: the harbour (gulls, water on the hull), the salute guns, a cheering crowd far off,
    # church bells. White-out to the quay a month before: the x-ray (a deep hit), the dip under the bow (muffled water), 30 men pounding
    # across the deck while her timbers creak harder each roll. The admiral: quiet. Launch day: crowd and bells, sails dropping and
    # flapping, a rush of air on the time-lapse; the gusts (wind swells, rigging, a groan as she leans), the sea gushing in at the ports,
    # the plunge and the deep underwater world; the letter; 333 years (a time riser); the divers (bubbles, the water jet, cables clanking);
    # the lift and the surfacing; the museum hall, a warm close.
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'senses'))
    from sfxlib import Lib as _Lib
    from scipy.signal import resample_poly as _rs
    LB = _Lib(); END = D
    def src(sub):
        c = [e for e in LB.items if sub.lower() in e['src'].lower()]
        if not c: raise LookupError(sub)
        return sorted(c, key=lambda e: e['src'])[0]
    def clip(sub, dur=None, off=0.0, rev=False, lp=None, hp=None, rate=1.0):
        x = LB.load(src(sub)); a0 = int(off * 48000); x = x[a0:] if a0 < len(x) - 2400 else x
        if dur:
            n = min(len(x), int(dur * 48000 * rate)); fo = min(n, 4800); x = x[:n] * np.r_[np.ones(max(0, n - fo)), np.linspace(1, 0, fo)][:, None]
            fi = min(n, 960); x[:fi] *= np.linspace(0, 1, fi)[:, None]
        if rev: x = x[::-1]
        y = _rs(x, int(147 * 100 / rate), 16000, axis=0).T if rate != 1.0 else _rs(x, 147, 160, axis=0).T
        if lp: y = S.lp(y, lp)
        if hp: y = S.hp(y, hp)
        return y
    def at(sub, t, db, dur=None, off=0.0, pan=0.0, rev=False, lp=None, hp=None, mus=False, rate=1.0):
        try: (M.mu if mus else M.fx_)(clip(sub, dur, off, rev, lp, hp, rate), t, db, pan)
        except LookupError as e_: print('no sound:', e_)
    def bed(sub, t0, t1, db, lp=None, off=0.0, pan=0.0, swell=None, fade=0.6, mus=False, hp=None):
        try: x = LB.load(src(sub))
        except LookupError as e_: print('no sound:', e_); return
        x = _rs(x, 147, 160, axis=0).T; n = int((t1 - t0) * SR); a0 = int(off * SR) % max(1, x.shape[1] - 1)
        x = np.concatenate([x[:, a0:]] + [x] * (n // max(1, x.shape[1]) + 2), axis=1)[:, :n]
        if lp: x = S.lp(x, lp)
        if hp: x = S.hp(x, hp)
        e_ = M.env(n, fade, fade)
        if swell is not None: e_ = e_ * np.interp(np.arange(n) / SR, np.linspace(0, n / SR, len(swell)), swell)
        (M.mu if mus else M.fx_)(x * e_, t0, db, pan)
    TMJ = json.load(open(sys.argv[2])); VO_ = TMJ['voice']; B = TMJ['starts']
    END = VO_[-1][1] + 1.6
    # the scene's story clock (vasa3d/parts/80_frame.py)
    W1, W2, W3 = 6.64, 28.76, 65.5; T_CAST, T_G1, T_G2, T_DOWN, T_BOT = 29.6, 34.0, 37.4, 40.6, 45.0; T_LIFT0, T_SURF = 61.0, 63.9
    SALUTE = (0.0, 1.9, 3.6); T_RUN0, T_RUN1 = 16.6, 23.5; T_YEARS0, T_YEARS1 = 51.4, 55.0; T_DIVE = 55.7
    GULLS = '205300 - Crazy Harbor Seagulls'; LAP = '157 Urban_island_small town_harbour_water lapping'; ROPEC = 'AMBNaut_Atmos, EXT Marina, boats, rope creaking'
    CANNON = 'Bluezone_BC0296_steampunk_weapon_cannon_shot_013_02'; BOOMH = 'DSGNBoom_Cinematic Hit 2'; DEEPHIT = 'DSGNTonl_Deep Metallic Hits, Epic, Sub, Bass'
    CROWD = 'AMBPubl_Crowd, Town Center, Seaside, Blackpool'; CHEER = 'audience_cheers_13'; BELLS = '25 Church Bells, Far Distance'
    WHOOSH = 'WINDDsgn_Wind, Rush, Whoosh, Long x5 01'; CREAK = 'Bluezone_BC0279_forest_tree_wood_texture_creaking_016'; STRESS = 'MINE SHAFT Wood Metal Stress Very Long 06'
    WOODHIT = "WOODImpt_Wooden Hit, Dark, Heavy Hit, Vampire's Prison"; FEET = 'Bare_Feet_Grass_RUN'; FLOOR = 'wooden floor 1 loop'; JOG = 'S23_SFX_Footsteps_Metal_Boots_Loop_Jogging'
    SAILF = 'PM_COSTAL_SPAIN_11 Marina, Docks, Floating Pier'; GUSTS = 'Strong Wind Gusts, Arctic, Polar'; GUSTW = 'WHSH_Airy-Whoosh Wind Gust 11'
    GROAN = 'DSGNRise_Tense Metallic Creaky Hits, Groan'; GUSH = 'Stream - STRONG - Medium Speed - Flow - Gush'; RAPIDS = 'WATRTurb_River Rapids Rushing between Rocks'
    SPLASH = 'Waves Splashing Boat D, Medium, Hitting'; SPLASH2 = 'Waves Splashing Boat B8'; SUBMERGE = 'WATRImpt_Impact Water Deep Submerge Bubble Drown Ship Hit 05'
    UNDER = 'WATRUndwtr_Evolving Underwater Bubbles'; UBOOM = 'AMBDsgn_Underwater Echoes & Booms'; LOWR = 'Super Low Rumbles, Apocalypse, Underwater, Groans'
    PAPER = 'A4 Printing Paper Rattle Page Turn Tail'; TIMER = 'Time Bending Risers 21'; DIVEAMB = '60 Dive_mediterranean sea 1_stereo'
    CHAIN = 'CHAINMvmt_InsJ_Chains_Metal_Movement_Distant_Moderate_02-01'; CHAINI = 'CHAINImpt_InsJ_Chains_Metal_Dropping_Close_01-03'
    RISER = 'DSGNRise_Cinematic Metallic Riser, Trailer, Designed,_JF_Haunted Metal Vol 2_39'; BRAAM = 'DSGNBram____Cinematic Horn Braam, Epic, Cinematic, Dark, Instrument, Huge-32'
    MUSEUM = 'Crowd Interior Hall Museum Footsteps, Children, Reverberant'
    M.music_drop = 3.0; M.lufs = -14.0; M.fx_under = 7.0; M.air = 0.0; M._cta_done = True
    # ---- music: light and proud for the hook; out at the quay; a build under the run; quiet for the admiral; light for launch day;
    # a build through the gusts; out under the water (a drone, strings); a slow build for the divers and the lift; warm for the museum
    M.hype_score(bpm=96, key=50, db=-22, anchor=0.0, plan=((0.0, W1 - 0.2, 'light'), (W1 - 0.2, T_RUN0 - 0.3, 'stop'), (T_RUN0 - 0.3, T_RUN1 + 0.2, 'build'),
                                                         (T_RUN1 + 0.2, W2 + 0.3, 'stop'), (W2 + 0.3, T_G1 - 0.3, 'light'), (T_G1 - 0.3, T_DOWN + 0.4, 'build'),
                                                         (T_DOWN + 0.4, T_LIFT0, 'stop'), (T_LIFT0, W3, 'build'), (W3, END + 1, 'light')))
    M.drone(W1, T_RUN0, root=38, db=-29); M.strings([50, 53, 57], VO_[2][0], T_RUN0 + 0.3, -32, c0=300, c1=1500)
    M.strings([50, 53, 57, 62], T_RUN0 + 2.0, T_RUN1 + 0.6, -31, c0=300, c1=2200)
    M.pad([38, 45, 50, 53], T_RUN1 + 0.3, W2 + 0.2, -30, bright=900)
    M.drone(T_DOWN, T_LIFT0 + 1.0, root=36, db=-25); M.strings([48, 51, 55], T_DOWN + 0.5, VO_[10][1] + 0.3, -31, c0=250, c1=1100)
    M.pad([41, 48, 53, 57], VO_[11][0] - 0.3, T_DIVE + 0.5, -30, bright=800, a=0.8, r=1.0)
    M.strings([50, 55, 59, 62], T_LIFT0 - 0.2, T_SURF + 0.8, -29, c0=300, c1=3000)
    M.pad([50, 57, 62, 66], W3 + 0.1, END + 0.5, -28, bright=1500, a=0.8, r=1.2)
    at(BRAAM, T_G2 + 2.0, -24, dur=3.0, mus=True); at(RISER, T_SURF - 2.0, -24, dur=2.2, mus=True)
    # ---- the hook: harbour, the salute, a crowd far off, bells
    bed(LAP, 0.0, W1 + 0.2, -24); bed(GULLS, 0.0, W1 + 0.2, -28, lp=6000); bed(CROWD, 0.0, W1, -32, lp=3500)
    for j, ts in enumerate(SALUTE):
        at(CANNON, max(0.0, ts - 0.02), -10 + (j == 0) * 2, dur=2.8, pan=-0.2 + 0.2 * j); at(BOOMH, ts + 0.02, -20, dur=2.0)
    at(CHEER, 1.2, -30, dur=4.5, lp=3500); at(BELLS, 2.6, -30, dur=4.0)
    bed(SAILF, 0.0, W1, -28)
    at(WHOOSH, W1 - 0.55, -18, dur=1.2, off=3.0)
    # ---- a month before, at the quay: water on the hull, gulls, ropes; the x-ray hit; the dip under the bow
    bed(LAP, W1, W2 + 0.2, -25, off=8.0); bed(GULLS, W1, W2, -31, off=11.0, lp=6000); bed(ROPEC, W1, W2, -27)
    at(DEEPHIT, 7.2, -20, dur=1.8); at(WOODHIT, 8.0, -24, dur=1.2, lp=2500); at(WOODHIT, 9.0, -26, dur=1.2, lp=2500)
    at(CREAK, VO_[2][0] + 0.2, -24, dur=2.5)
    at(SPLASH2, 13.2, -24, dur=1.0, lp=3000); bed(UNDER, 13.4, 15.8, -22, lp=1800); at(SPLASH, 15.75, -24, dur=1.0)
    # the 30 men: bare feet pounding the deck (a few layers), the planks, the timbers creaking harder each roll
    for j in range(4):
        bed(FEET, T_RUN0, T_RUN1, -21 - j * 2, off=j * 1.7, lp=2200 - j * 300, pan=-0.3 + 0.2 * j, swell=[0.4, 0.8, 1.0, 1.0, 1.0, 0.6])
    bed(FLOOR, T_RUN0, T_RUN1 + 0.4, -26); bed(JOG, T_RUN0 + 0.4, T_RUN1, -32, lp=1500)
    bed(STRESS, T_RUN0 + 0.5, 27.0, -26, swell=[0.3, 0.5, 0.8, 1.0, 0.7, 0.3])
    for j, tc in enumerate(np.arange(T_RUN0 + 1.6, T_RUN1 + 1.0, 1.8)):
        at(CREAK, tc, -26 + min(8, j * 1.2), dur=1.6, off=j * 0.9, pan=0.4 if j % 2 else -0.4)
    at(GROAN, 21.9, -18, dur=2.6); at(DEEPHIT, 22.6, -19, dur=1.6)
    at(WHOOSH, W2 - 0.55, -18, dur=1.2, off=6.0)
    # ---- launch day: crowd and bells, sails dropping, the time-lapse rush
    bed(CROWD, W2, T_G2, -27, swell=[0.6, 1.0, 1.0, 0.8, 0.5]); at(CHEER, W2 + 0.4, -24, dur=5.0, lp=4500); at(BELLS, W2 + 0.2, -26, dur=6.0, off=3.0)
    bed(LAP, W2, T_DOWN, -26, off=17.0); bed(SAILF, T_CAST, T_DOWN, -24, off=5.0, swell=[0.3, 1.0, 1.0, 1.0, 1.0])
    at(WHOOSH, 31.0, -17, dur=3.2, off=1.0)
    # the gusts: wind swells, rigging, a groan as she leans; the second worse; the sea gushing in at the ports
    bed(GUSTS, T_G1 - 1.0, 36.8, -21, swell=[0.2, 0.7, 1.0, 0.6, 0.3]); at(GUSTW, T_G1 - 0.4, -18, dur=2.0)
    at(CREAK, T_G1 + 0.6, -20, dur=2.2); at(GROAN, T_G1 + 0.8, -22, dur=2.2)
    bed(GUSTS, T_G2 - 1.0, T_DOWN + 0.6, -17, off=9.0, swell=[0.3, 0.8, 1.0, 1.0, 1.0, 0.6]); at(GUSTW, T_G2 - 0.4, -15, dur=2.0, off=0.5)
    at(GROAN, T_G2 + 0.4, -16, dur=2.8); bed(STRESS, T_G2, T_DOWN + 0.5, -21, off=6.0)
    for j in range(5): at(CREAK, T_G2 + 0.3 + 0.55 * j, -21 - (j % 2) * 3, dur=1.2, off=2.0 + j, pan=-0.5 + 0.25 * j)
    bed(GUSH, 38.1, 41.4, -15, swell=[0.3, 1.0, 1.0, 1.0, 0.7]); bed(RAPIDS, 38.4, 41.2, -22)
    at(SPLASH, 38.3, -18, dur=1.2); at(SPLASH, 39.2, -20, dur=1.2, off=0.5); at(SPLASH2, 40.2, -18, dur=1.4)
    at(WOODHIT, T_DOWN - 0.6, -18, dur=1.4)
    # ---- under: the plunge, the deep, bubbles, the ship settling on the mud
    at(SUBMERGE, T_DOWN + 0.2, -12, dur=3.5); at(LOWR, T_DOWN + 0.6, -20, dur=4.5, mus=True)
    bed(UNDER, T_DOWN + 0.6, T_DIVE, -21, lp=2200, swell=[1.0, 1.0, 0.8, 0.6, 0.6, 0.6])
    bed(UBOOM, T_DOWN + 1.5, T_LIFT0, -28)
    at(DEEPHIT, T_BOT - 0.1, -16, dur=2.0, lp=600); at(WOODHIT, T_BOT, -22, dur=1.5, lp=1200)
    at(PAPER, 46.2, -24, dur=1.6, lp=4000); at(PAPER, 48.6, -27, dur=1.4, lp=3500, off=0.4)
    # 333 years: a time riser and a long whoosh, the light flickering
    at(TIMER, T_YEARS0 - 0.2, -21, dur=3.8, mus=True); at(WHOOSH, T_YEARS0, -22, dur=3.5, off=2.0)
    # the divers: their air, the water jet hissing into the mud, cables clanking into place
    bed(DIVEAMB, T_DIVE - 0.2, T_LIFT0 + 0.3, -21); bed(GUSH, T_DIVE + 0.3, 59.8, -28, lp=1500)
    for j in range(6): at(CHAIN, 56.8 + 0.55 * j, -24 - (j % 2) * 2, dur=1.0, off=j * 0.7, lp=3000, pan=-0.4 + 0.16 * j)
    at(CHAINI, 58.4, -24, dur=1.2)
    # the lift: deep rumble rising, the hull breaking the surface, water pouring off
    at(LOWR, T_LIFT0, -21, dur=3.5, mus=True); bed(STRESS, T_LIFT0, T_SURF, -27, off=12.0)
    at(SPLASH2, T_SURF - 0.1, -14, dur=1.8); at(SPLASH, T_SURF + 0.2, -16, dur=1.6); bed(GUSH, T_SURF, W3 + 0.1, -20, off=4.0, swell=[1.0, 0.8, 0.5])
    bed(GULLS, T_SURF, W3 + 0.2, -30, off=3.0, lp=6000)
    at(WHOOSH, W3 - 0.55, -18, dur=1.2, off=8.0)
    # ---- the museum: a big hall, people walking and talking low
    bed(MUSEUM, W3, END + 0.5, -27, lp=6000)
    M.shape(VO_[5][0] - 0.2, VO_[5][1], -3.0, 0.5)                                   # the admiral: a quiet moment
    M.shape(T_G2, T_DOWN + 0.5, 3.0, 0.6)                                            # the capsize, louder
    M.shape(VO_[10][0], VO_[10][1], -2.5, 0.5)                                       # nobody punished: quieter
elif name == 'kraken3d':
    # How big would the Kraken need to be? One pastel shot. The hook: open sea, the cruise ship's crowd far off, giant tentacles bursting
    # up (splashes, a wet wobble, deep hits). White-out to 1752: sea, gulls, an old ship creaking; the island's eye (a boing); arms
    # rising (splashes), the whirlpool (a vortex, rushing water), the ship pulled under. The deep: bubbles, the diver's air, a shimmer
    # at the eye. The cruise ship: its horn, crowd, engine hum; 28 squid popping up one by one; the rest vanish; the stretch, the
    # widening, the growing (three swells), the weight (a deep hit), 120 whales popping in, the wrap (ship groaning, crowd screams),
    # and the twist in the deep: sperm whale clicks, the jaw, the squid's ink squirt and jet.
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'senses'))
    from sfxlib import Lib as _Lib
    from scipy.signal import resample_poly as _rs
    LB = _Lib(); END = D
    def src(sub):
        c = [e for e in LB.items if sub.lower() in e['src'].lower()]
        if not c: raise LookupError(sub)
        return sorted(c, key=lambda e: e['src'])[0]
    def clip(sub, dur=None, off=0.0, rev=False, lp=None, hp=None, rate=1.0):
        x = LB.load(src(sub)); a0 = int(off * 48000); x = x[a0:] if a0 < len(x) - 2400 else x
        if dur:
            n = min(len(x), int(dur * 48000 * rate)); fo = min(n, 4800); x = x[:n] * np.r_[np.ones(max(0, n - fo)), np.linspace(1, 0, fo)][:, None]
            fi = min(n, 960); x[:fi] *= np.linspace(0, 1, fi)[:, None]
        if rev: x = x[::-1]
        y = _rs(x, int(147 * 100 / rate), 16000, axis=0).T if rate != 1.0 else _rs(x, 147, 160, axis=0).T
        if lp: y = S.lp(y, lp)
        if hp: y = S.hp(y, hp)
        return y
    def at(sub, t, db, dur=None, off=0.0, pan=0.0, rev=False, lp=None, hp=None, mus=False, rate=1.0):
        try: (M.mu if mus else M.fx_)(clip(sub, dur, off, rev, lp, hp, rate), t, db, pan)
        except LookupError as e_: print('no sound:', e_)
    def bed(sub, t0, t1, db, lp=None, off=0.0, pan=0.0, swell=None, fade=0.6, mus=False, hp=None):
        try: x = LB.load(src(sub))
        except LookupError as e_: print('no sound:', e_); return
        x = _rs(x, 147, 160, axis=0).T; n = int((t1 - t0) * SR); a0 = int(off * SR) % max(1, x.shape[1] - 1)
        x = np.concatenate([x[:, a0:]] + [x] * (n // max(1, x.shape[1]) + 2), axis=1)[:, :n]
        if lp: x = S.lp(x, lp)
        if hp: x = S.hp(x, hp)
        e_ = M.env(n, fade, fade)
        if swell is not None: e_ = e_ * np.interp(np.arange(n) / SR, np.linspace(0, n / SR, len(swell)), swell)
        (M.mu if mus else M.fx_)(x * e_, t0, db, pan)
    TMJ = json.load(open(sys.argv[2])); VO_ = TMJ['voice']; B = TMJ['starts']
    END = VO_[-1][1] + 1.6
    # the scene's story clock (kraken/kraken.py)
    W1, W2, W3, W4 = 7.05, 17.78, 28.1, 60.3
    WAVES = 'Ocean Waves Surf Close 2'; DWAVES = '209300 - Distant Ocean Waves'; SEA = 'SNW_45_Sea Waves_Middle Distance'
    GULLS = '205300 - Crazy Harbor Seagulls'; WALLA = 'AMBPubl_Cruise Ship Walla Distant'; HUM = 'tugboat_t24_onbrd_idle'
    TENT = 'DSGNMisc_Misc Monster Tentacle Modulated'; GROWL = 'Monster Growls 4'; DEEPHIT = 'DSGNTonl_Deep Metallic Hits, Epic, Sub, Bass'
    BOOMH = 'DSGNBoom_Cinematic Hit 2'; SPLASH = 'Waves Splashing Boat D, Medium, Hitting'; SPLASH2 = 'Waves Splashing Boat B8'; USPL = 'underwater_splash_large_06'
    CREAK = 'Bluezone_BC0279_forest_tree_wood_texture_creaking_016'; WOODHIT = "WOODImpt_Wooden Hit, Dark, Heavy Hit, Vampire's Prison"
    SAILF = 'PM_COSTAL_SPAIN_11 Marina, Docks, Floating Pier'; BOING = 'TOONClang_InsJ_Flexatone_Boing-Light_02'; VORTEX = 'DSGN VORTEX IN'
    RAPIDS = 'WATRTurb_River Rapids Rushing between Rocks'; GUSH = 'Stream - STRONG - Medium Speed - Flow - Gush'
    SUBMERGE = 'WATRImpt_Impact Water Deep Submerge Bubble Drown Ship Hit 05'; UNDER = 'WATRUndwtr_Evolving Underwater Bubbles'
    UBOOM = 'AMBDsgn_Underwater Echoes & Booms'; REG = '24 Bubbles_regulator_submerged 4'; SHIM = 'UIMisc_Kalimba 3 Up'
    WHOOSH = 'WINDDsgn_Wind, Rush, Whoosh, Long x5 01'; POP = 'Interface Pop High Short'; POPS = 'Cartoon Pops Random Sequence Reverb'
    CBUB = 'Cartoon Bubbles Short'; CREAKY = 'Cartoon Airy Impact Creaks'; GROWS = 'casting_charge_matter_grow_04'
    STRESS = 'MINE SHAFT Wood Metal Stress Very Long 06'; GROAN = 'DSGNRise_Tense Metallic Creaky Hits, Groan'
    WCALL = 'INSTRU STRING Double Bass, Bowed, Harmonic, Low, Slide, Whale Call 01'; CLICK = 'Counter_Medium_13'
    SQUIRT = 'Aerosol Can,Shaving Cream,Squirt'; JETW = 'WHSH_Airy-Whoosh Wind Gust 11'
    BRAAM = 'DSGNBram____Cinematic Horn Braam, Epic, Cinematic, Dark, Instrument, Huge-32'; RISER = 'DSGNRise_Cinematic Metallic Riser, Trailer, Designed,_JF_Haunted Metal Vol 2_39'
    M.music_drop = 3.0; M.lufs = -14.0; M.fx_under = 7.0; M.air = 0.0; M._cta_done = True
    def horn(t, dur, db):
        n = int(dur * SR); tt = np.arange(n) / SR
        sig = np.zeros(n)
        for f0, g in ((73.42, 1.0), (110.0, 0.7), (146.8, 0.35)):
            ph = 2 * np.pi * f0 * tt + 0.004 * np.sin(2 * np.pi * 5.2 * tt)
            sig += g * sum(np.sin(k * ph) / k for k in range(1, 14))
        e_ = np.minimum(1, tt / 0.18) * np.minimum(1, (dur - tt) / 0.7)
        y = np.vstack([sig * e_, sig * e_]) * 0.25
        M.fx_(S.lp(y, 900), t, db, 0.0)
    # ---- music: playful and big; a hush for the legend's eye; a build for the arms; curious in the deep; light for the ship;
    # a build through the 28 and the growing; light for the whales; a build for the wrap; light and quick for the chase
    M.hype_score(bpm=100, key=50, db=-22, anchor=0.0, plan=((0.0, W1 - 0.2, 'build'), (W1 - 0.2, 13.2, 'light'), (13.2, W2 + 0.2, 'build'),
                                                          (W2 + 0.2, W3, 'stop'), (W3, 36.4, 'light'), (36.4, 48.5, 'build'),
                                                          (48.5, 56.4, 'light'), (56.4, W4, 'build'), (W4, END + 1, 'light')))
    M.drone(W2 + 0.1, W3, root=38, db=-27); M.strings([50, 53, 57], W2 + 0.5, W3 - 0.1, -31, c0=300, c1=1600)
    M.pad([50, 57, 62, 66], VO_[5][0] - 0.3, W3, -29, bright=1500, a=0.6, r=0.6)
    M.strings([50, 55, 59, 62], 43.0, 48.6, -30, c0=300, c1=3000)
    at(BRAAM, 48.6, -23, dur=3.0, mus=True); at(BRAAM, 56.7, -22, dur=3.0, mus=True); at(RISER, W4 - 2.3, -25, dur=2.4, mus=True)
    # ---- the hook: open sea, the ship's crowd far off, tentacles bursting up
    bed(WAVES, 0.0, W1 + 0.2, -24); bed(WALLA, 0.0, W1, -31, lp=4000); bed(GULLS, 0.0, W1, -33, lp=6000)
    for j, ts in enumerate((0.0, 0.45, 0.9, 2.3, 3.6, 5.0)):
        at(SPLASH if j % 2 else SPLASH2, ts, -15 - (j > 2) * 4, dur=1.4, off=0.2 * j, pan=-0.4 + 0.25 * (j % 4))
    at(TENT, 0.0, -18, dur=3.5); at(TENT, 3.4, -20, dur=3.5, off=1.0); at(GROWL, 1.0, -24, dur=2.5, lp=1500)
    at(DEEPHIT, 0.02, -15, dur=2.0); at(BOOMH, 2.4, -21, dur=2.0); at(DEEPHIT, 4.8, -19, dur=1.8)
    at(WHOOSH, W1 - 0.55, -18, dur=1.2, off=3.0)
    # ---- 1752: sea, gulls, an old ship creaking, sails; the island's eye opens; arms rise; the whirlpool; the ship goes under
    bed(SEA, W1, W2 + 0.2, -25); bed(GULLS, W1, 13.5, -29, off=9.0, lp=6000); bed(SAILF, W1, 15.8, -27, off=4.0)
    for j, tc in enumerate(np.arange(W1 + 0.6, 15.6, 1.6)):
        at(CREAK, tc, -27 + (tc > 13) * 4, dur=1.4, off=j * 0.8, pan=0.3 if j % 2 else -0.3)
    at(BOING, 11.6, -20, dur=1.2); at(CBUB, 12.0, -24, dur=1.0)
    for j in range(6):
        at(SPLASH if j % 2 else SPLASH2, 13.35 + 0.2 * j, -16 - (j % 3), dur=1.3, off=0.3 * j, pan=-0.5 + 0.2 * j)
    at(TENT, 13.4, -18, dur=3.0, off=0.5); at(GROWL, 14.2, -22, dur=2.4, lp=1400)
    at(VORTEX, 13.5, -17, dur=3.5); bed(RAPIDS, 13.6, W2, -20, swell=[0.2, 0.7, 1.0, 1.0, 1.0]); bed(GUSH, 14.4, W2, -23, lp=3000)
    at(WOODHIT, 15.4, -18, dur=1.4); at(GROAN, 15.0, -20, dur=2.2); at(SUBMERGE, 16.3, -13, dur=2.0)
    at(WHOOSH, W2 - 0.55, -18, dur=1.2, off=6.0)
    # ---- the deep: bubbles, the diver breathing, a shimmer at the eye
    bed(UNDER, W2, W3 + 0.1, -21, lp=2400); bed(UBOOM, W2, W3, -29); bed(REG, W2 + 0.3, 25.4, -24, lp=3500)
    at(USPL, W2 + 0.02, -17, dur=1.5); at(CBUB, 21.0, -27, dur=1.0); at(CBUB, 23.4, -28, dur=1.0)
    at(SHIM, 25.6, -21, dur=1.6); at(DEEPHIT, 25.7, -24, dur=1.4, lp=800)
    at(WHOOSH, W3 - 0.55, -18, dur=1.2, off=8.0)
    # ---- the ship: horn, crowd, engine hum, sea
    horn(W3 + 0.25, 2.4, -14); horn(31.0, 1.3, -18)
    bed(DWAVES, W3, W4, -25); bed(WALLA, W3, 56.5, -26, lp=5000, swell=[1.0, 1.0, 0.7, 0.6, 0.6, 0.8]); bed(HUM, W3, W4, -30, lp=700)
    bed(GULLS, W3, 36.4, -31, off=4.0, lp=6000)
    # 28 squid pop up, bow to stern, rising in pitch; the rest vanish with bubbles
    for i in range(28):
        at(POP, 36.6 + 0.075 * i, -21, dur=0.3, rate=0.8 + 0.02 * i, pan=0.5 - i / 27)
    at(SPLASH2, 36.7, -24, dur=1.2); at(WHOOSH, 37.0, -21, dur=1.8, off=1.0)
    at(CBUB, 40.4, -20, dur=1.0); at(CBUB, 40.9, -23, dur=1.0)
    # the growing: stretch (a long creaky rise), widen, grow tall; each a swell; the weight lands
    at(CREAKY, 43.3, -18, dur=1.8); at(GROWS, 43.2, -18, dur=1.8)
    at(CREAKY, 45.0, -18, dur=1.6, rate=0.85); at(GROWS, 44.9, -18, dur=1.8, rate=0.85)
    at(CREAKY, 46.7, -17, dur=1.6, rate=0.7); at(GROWS, 46.6, -17, dur=1.8, rate=0.7); at(GROWL, 47.6, -21, dur=2.0, lp=1200)
    at(DEEPHIT, 48.7, -13, dur=2.2); at(BOOMH, 48.72, -18, dur=2.0); at(SPLASH, 48.4, -17, dur=1.6)
    # 120 whales pop in, a whale call
    bed(POPS, 51.9, 54.6, -21); at(WCALL, 52.5, -21, dur=3.0); at(CBUB, 56.5, -22, dur=1.0)
    # the wrap: tentacles slapping on, the hull groaning, the crowd screaming
    for j in range(8):
        at(SPLASH if j % 2 else SPLASH2, 56.8 + 0.18 * j, -18, dur=1.0, off=0.25 * j, pan=-0.6 + 0.17 * j)
    at(TENT, 56.7, -16, dur=3.4); at(GROWL, 57.2, -20, dur=2.6, lp=1500)
    bed(STRESS, 57.0, W4, -19, swell=[0.4, 0.8, 1.0, 1.0]); at(GROAN, 57.6, -17, dur=2.4); at(DEEPHIT, 59.0, -17, dur=1.6)
    bed(WALLA, 56.8, W4, -22, off=9.0, lp=6000, swell=[0.3, 1.0, 1.0])
    at(WHOOSH, W4 - 0.55, -17, dur=1.2, off=2.0)
    # ---- the twist: the deep, sperm whale clicks closing in, the jaw, ink and jet
    bed(UNDER, W4, END + 0.5, -22, lp=2400, off=12.0); bed(UBOOM, W4, END, -28, off=6.0)
    at(USPL, W4 + 0.02, -17, dur=1.5)
    tcs = []; tc = 60.6
    while tc < 63.3: tcs.append(tc); tc += max(0.07, 0.42 - 0.12 * (tc - 60.6))
    for tc in tcs: at(CLICK, tc, -23, dur=0.12, lp=2500, pan=-0.4)
    at(WCALL, 61.4, -24, dur=2.5); at(GROWL, 62.4, -24, dur=1.6, lp=900)
    at(SQUIRT, 63.32, -16, dur=1.4); at(JETW, 63.3, -15, dur=1.6); at(CBUB, 63.5, -21, dur=1.0)
    for tc in np.arange(64.6, 67.4, 0.32): at(CLICK, tc, -27, dur=0.12, lp=2500, pan=-0.5)
    M.shape(0.0, W1, 4.5, 0.4)                                                        # the hook, big
    M.shape(VO_[1][0], 12.9, -6.0, 0.7)                                               # the legend told calm, before the arms
    M.shape(W2 + 0.4, VO_[4][1], -6.0, 0.7)                                           # the deep: hushed
    M.shape(VO_[5][0] - 0.2, VO_[5][1], -7.0, 0.5)                                    # the eye: a hush
    M.shape(VO_[9][0], 43.2, -2.5, 0.5)                                               # 'so let's grow one': a beat of quiet
    M.shape(48.5, 50.8, 6.0, 0.4)                                                     # the weight lands
    M.shape(56.6, W4, 8.0, 0.6)                                                       # the wrap, louder
elif name == 'atlas3d':
    # How strong would Atlas need to be? One pastel shot. The meadow: Atlas straining (grunts, a deep rumble, the Earth's hum, sweat),
    # the Earth set on a bathroom scale (a thud, a spring, the needle spinning, a ding); a strongman's deadlift (plates clank, a power
    # grunt, the drop); a field of strongmen (clanks everywhere); eight billion people under a giant Earth (crowd effort, a rumble, a
    # sinking groan and a disappointed 'aww'); Atlas growing (stomps, swells, a flex sparkle). Space: a hum, the dotted line popping
    # out, the crush (squish, groan). The temple: birds and wind, the Earth turning into the sky ball (magic), Zeus's lightning (thunder),
    # 'the sky is just air' (a hush, a harp), Atlas easing up (a light boing, chimes). Space again: the line to the Moon, a ding halfway.
    # Dec 15: Cody heard too much background noise under the opening line, so the hook's bed is thin (no bench-shake hiss, low meadow).
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'senses'))
    from sfxlib import Lib as _Lib
    from scipy.signal import resample_poly as _rs
    LB = _Lib(); END = D
    def src(sub):
        c = [e for e in LB.items if sub.lower() in e['src'].lower()]
        if not c: raise LookupError(sub)
        return sorted(c, key=lambda e: e['src'])[0]
    def clip(sub, dur=None, off=0.0, rev=False, lp=None, hp=None, rate=1.0):
        x = LB.load(src(sub)); a0 = int(off * 48000); x = x[a0:] if a0 < len(x) - 2400 else x
        if dur:
            n = min(len(x), int(dur * 48000 * rate)); fo = min(n, 4800); x = x[:n] * np.r_[np.ones(max(0, n - fo)), np.linspace(1, 0, fo)][:, None]
            fi = min(n, 960); x[:fi] *= np.linspace(0, 1, fi)[:, None]
        if rev: x = x[::-1]
        y = _rs(x, int(147 * 100 / rate), 16000, axis=0).T if rate != 1.0 else _rs(x, 147, 160, axis=0).T
        if lp: y = S.lp(y, lp)
        if hp: y = S.hp(y, hp)
        return y
    def at(sub, t, db, dur=None, off=0.0, pan=0.0, rev=False, lp=None, hp=None, mus=False, rate=1.0):
        try: (M.mu if mus else M.fx_)(clip(sub, dur, off, rev, lp, hp, rate), t, db, pan)
        except LookupError as e_: print('no sound:', e_)
    def bed(sub, t0, t1, db, lp=None, off=0.0, pan=0.0, swell=None, fade=0.6, mus=False, hp=None):
        try: x = LB.load(src(sub))
        except LookupError as e_: print('no sound:', e_); return
        x = _rs(x, 147, 160, axis=0).T; n = int((t1 - t0) * SR); a0 = int(off * SR) % max(1, x.shape[1] - 1)
        x = np.concatenate([x[:, a0:]] + [x] * (n // max(1, x.shape[1]) + 2), axis=1)[:, :n]
        if lp: x = S.lp(x, lp)
        if hp: x = S.hp(x, hp)
        e_ = M.env(n, fade, fade)
        if swell is not None: e_ = e_ * np.interp(np.arange(n) / SR, np.linspace(0, n / SR, len(swell)), swell)
        (M.mu if mus else M.fx_)(x * e_, t0, db, pan)
    TMJ = json.load(open(sys.argv[2])); VO_ = TMJ['voice']; B = TMJ['starts']
    END = VO_[-1][1] + 1.6
    W1, W2 = 31.61, 42.33; W3 = VO_[15][0] - 0.15
    MEAD = 'AMBSwmp_Meadow Pipits calling many Insects humming'; BIRDS = 'Hood Spring 2016 Hood Spring Lookout Birds 6'
    GRUNT = 'EMOTE Joshua, Man, Pain Hurt Grunt Big 03'; POWER = 'EMOTE David, Man, Anger Fight Grunt Special Power 03'
    RUMBLE = 'Earthquake 3 - Big'; DEEPHIT = 'DSGNTonl_Deep Metallic Hits, Epic, Sub, Bass'; BOOMH = 'DSGNBoom_Cinematic Hit 2'
    SHAKE = 'TG_Bench Press_Shaking_01'; PLATE = 'TG_Weight Metal Plate 10kg_Dropped_01'; RATCH = 'Ratchet Clicking, Spin Once To Slow'
    BOING = 'TOONClang_InsJ_Flexatone_Boing-Light_02'; DING = 'UIMisc_Kalimba 3 Up'; CBUB = 'Cartoon Bubbles Short'
    CHEER = 'Crowd Cheering Exterior, Big Surge, Rose Bowl Stadium'; AWW = 'Crowd,Bar  Pub,Male,Boo,Aww,Friendly Disappointment'
    WALLA = 'CRWDChld_Walla Children Kids Daytime School Playing Laughing'; STOMP = 'Snow Impact Stomp Hard'
    GROWS = 'casting_charge_matter_grow_04'; CREAKY = 'Cartoon Airy Impact Creaks'; TWINK = 'Button Arp Twinkle'
    SPACE = 'Roomtone Space Ship Interior Muted'; POP = 'Interface Pop High Short'; SQUISH = 'Squishes_Orange_3'
    GROWL = 'Monster Growls 4'; MAGIC = 'GAMEMisc_Magic Creation 23_CB Sounddesign'; THUNDER = 'thunder_strike_03'; CLAP = 'thunder_clap_04'
    HARP = '33 FX3184 Ascending Harp Glissando'; CHIMES = 'Helinä,windchimes,aluminum,pipes'; WIND = 'WINDDsgn_Wind, Rush, Whoosh, Long x5 01'
    BRAAM = 'DSGNBram____Cinematic Horn Braam, Epic, Cinematic, Dark, Instrument, Huge-32'; RISER = 'DSGNRise_Cinematic Metallic Riser, Trailer, Designed,_JF_Haunted Metal Vol 2_39'
    M.music_drop = 3.0; M.lufs = -14.0; M.fx_under = 7.0; M.air = 0.0; M._cta_done = True
    M.hype_score(bpm=104, key=50, db=-22, anchor=0.0, plan=((0.0, 5.6, 'build'), (5.6, 13.9, 'light'), (13.9, 24.3, 'build'), (24.3, 26.9, 'stop'),
                                                          (26.9, W1, 'build'), (W1, W2, 'light'), (W2, 46.4, 'stop'), (46.4, W3, 'light'), (W3, END + 1, 'build')))
    M.drone(W1, W2, root=38, db=-28); M.pad([50, 57, 62, 66], W1 + 0.2, W2, -30, bright=1400, a=0.6, r=0.6)
    M.strings([50, 54, 57, 62], W2 + 0.1, 46.4, -30, c0=300, c1=2200); M.pad([50, 55, 59, 62], 50.0, 54.8, -29, bright=1500, a=0.5, r=0.6)
    M.drone(W3, END, root=38, db=-29)
    at(BRAAM, 31.9, -23, dur=3.0, mus=True); at(BRAAM, 40.0, -24, dur=2.6, mus=True); at(RISER, W3 - 2.3, -26, dur=2.4, mus=True)
    # ---- the meadow: Atlas straining under the Earth
    bed(MEAD, 5.4, W1, -27, lp=7000, off=6.0); bed(BIRDS, 5.4, W1, -31, lp=8000, off=3.0)
    at(GRUNT, 0.05, -17, dur=1.6); at(GRUNT, 2.9, -20, dur=1.5, rate=0.94); 
    at(DEEPHIT, 0.02, -16, dur=2.0)
    for tc in np.arange(0.5, 5.4, 1.24): at(CBUB, tc, -34, dur=0.4, rate=1.4)
    # set on the scale: thud, spring, needle spin, ding
    at(BOOMH, 6.62, -16, dur=1.6); at(BOING, 6.7, -19, dur=1.2); at(RATCH, 6.75, -19, dur=2.8); at(DING, 9.4, -18, dur=1.4)
    at(CREAKY, 6.7, -25, dur=1.2)
    # the strongman's deadlift
    at(PLATE, 10.0, -22, dur=1.2); at(POWER, 10.55, -16, dur=1.6); at(SHAKE, 10.8, -21, dur=2.2)
    at(CHEER, 11.6, -24, dur=2.4, lp=6000); at(PLATE, 13.28, -14, dur=1.5); at(PLATE, 13.45, -19, dur=1.2, rate=1.1)
    # a field of strongmen: clanks rippling out
    for j, tc in enumerate(np.arange(13.7, 17.7, 0.23)):
        at(PLATE, tc, -22 - (j % 3) * 2, dur=0.9, rate=0.9 + 0.05 * (j % 5), pan=-0.6 + 0.15 * (j % 9))
    at(CHEER, 14.6, -22, dur=3.0, lp=5000); at(POWER, 15.2, -22, dur=1.4, rate=0.9)
    # eight billion people under a giant Earth
    bed(WALLA, 17.9, 24.3, -24, lp=4500); at(RUMBLE, 18.0, -21, dur=4.0, lp=700); at(DEEPHIT, 18.0, -18, dur=2.0)
    for tc in np.arange(17.95, 18.6, 0.06): at(POP, tc, -26, dur=0.25, rate=0.9 + 2.0 * (tc - 17.95), pan=-0.5 + 1.5 * (tc - 17.95))
    at(GROWL, 21.6, -21, dur=1.6, lp=900); at(BOOMH, 21.7, -19, dur=1.6); at(AWW, 22.4, -17, dur=1.8)
    # Atlas grows: stomps and swells, then a flex sparkle
    at(STOMP, 27.4, -20, dur=1.0); at(STOMP, 28.2, -18, dur=1.0, rate=0.85); at(STOMP, 29.0, -16, dur=1.2, rate=0.7)
    at(GROWS, 27.2, -18, dur=2.6, rate=0.85); at(CREAKY, 27.6, -21, dur=2.0, rate=0.8); at(TWINK, 29.4, -19, dur=1.2)
    at(WIND, W1 - 0.55, -18, dur=1.2, off=3.0)
    # ---- space: hum, the line to the Sun pops out, the crush
    bed(SPACE, W1, W2, -27, lp=3000)
    for i, tc in enumerate(np.linspace(34.2, 36.4, 20)): at(POP, tc, -25, dur=0.25, rate=0.8 + 0.03 * i)
    at(DING, 36.5, -20, dur=1.4)
    at(SQUISH, 40.05, -15, dur=1.4); at(CREAKY, 40.1, -18, dur=1.6, rate=0.6); at(GRUNT, 40.3, -18, dur=1.4, rate=0.75); at(DEEPHIT, 40.1, -17, dur=1.8)
    at(WIND, W2 - 0.55, -18, dur=1.2, off=6.0)
    # ---- the temple: birds, wind; the Earth turns into stars; Zeus's lightning; the statue
    bed(BIRDS, W2, W3, -29, off=12.0, lp=8000); bed(MEAD, W2, W3, -30, off=20.0, lp=6000)
    at(GRUNT, W2 + 0.1, -21, dur=1.4)
    at(MAGIC, 44.4, -17, dur=2.0); at(CHIMES, 44.6, -24, dur=2.6)
    at(CLAP, 46.5, -12, dur=2.2); at(THUNDER, 46.6, -15, dur=3.0); at(RUMBLE, 46.9, -22, dur=2.6, lp=600)
    at(HARP, VO_[13][0] - 0.1, -20, dur=2.6); at(WIND, VO_[13][0] + 0.6, -27, dur=2.0, off=12.0)
    at(DEEPHIT, VO_[14][0] + 0.05, -19, dur=1.6); at(POP, VO_[14][0] + 1.0, -24, dur=0.3)
    at(BOING, VO_[14][0] + 1.65, -20, dur=1.0); at(CHIMES, VO_[14][0] + 1.8, -24, dur=2.4); at(TWINK, VO_[14][0] + 2.4, -22, dur=1.2)
    at(WIND, W3 - 0.55, -18, dur=1.2, off=9.0)
    # ---- space again: the line to the Moon, a ding halfway
    bed(SPACE, W3, END + 0.5, -27, lp=3000, off=6.0)
    for i, tc in enumerate(np.linspace(VO_[15][0] + 0.62, VO_[15][0] + 2.62, 20)): at(POP, tc, -25, dur=0.25, rate=0.8 + 0.03 * i)
    at(DING, VO_[15][0] + 1.67, -16, dur=1.6); at(TWINK, VO_[16][0] + 0.1, -21, dur=1.2)
    M.shape(0.0, 5.6, 1.5, 0.4)                                               # the hook (kept clean: just grunts, the hit and the score)
    M.shape(VO_[2][0], VO_[2][1] - 1.2, -7.0, 0.6)                            # the record, told calm
    M.shape(24.4, 26.9, -8.0, 0.5)                                            # the catch: a beat of quiet
    M.shape(39.9, 41.9, 8.0, 0.4)                                             # the crush
    M.shape(W2 + 0.3, 46.3, -8.0, 0.6)                                        # the twist, told quiet
    M.shape(46.4, 47.8, 9.0, 0.3)                                             # the lightning
    M.shape(VO_[13][0] - 0.1, VO_[13][1] + 0.2, -7.0, 0.6)                    # 'the sky is just air': a hush
    M.shape(18.0, 21.4, 4.0, 0.5)                                             # the crowd under the Earth
elif name == 'mo3d':
    # The Great Molasses Flood, Boston 1919. One pastel shot. The wave: a huge syrupy roar and surge, steel posts bending, a shed going
    # flat, the tank clanging, spray spattering down, runners gasping as it catches them (thick wet hits). The burst tank (the gush keeps
    # pouring), the el (girders groaning, the train's brakes squealing), the firehouse shoved (rubble). The cold: a winter gust, wet sucking
    # as the stuck people strain, their grunts. A white flash to 1918: a calm street, kids laughing, drips plopping into their cups, the
    # painter's roller, ropes creaking, a low hit on 'to hide the leaks', then the tank groaning again under the call to action.
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'senses'))
    from sfxlib import Lib as _Lib
    from scipy.signal import resample_poly as _rs
    LB = _Lib(); END = D
    def src(sub):
        c = [e for e in LB.items if sub.lower() in e['src'].lower()]
        if not c: raise LookupError(sub)
        return sorted(c, key=lambda e: e['src'])[0]
    def clip(sub, dur=None, off=0.0, rev=False, lp=None, hp=None, rate=1.0):
        x = LB.load(src(sub)); a0 = int(off * 48000); x = x[a0:] if a0 < len(x) - 2400 else x
        if dur:
            n = min(len(x), int(dur * 48000 * rate)); fo = min(n, 4800); x = x[:n] * np.r_[np.ones(max(0, n - fo)), np.linspace(1, 0, fo)][:, None]
            fi = min(n, 960); x[:fi] *= np.linspace(0, 1, fi)[:, None]
        if rev: x = x[::-1]
        y = _rs(x, int(147 * 100 / rate), 16000, axis=0).T if rate != 1.0 else _rs(x, 147, 160, axis=0).T
        if lp: y = S.lp(y, lp)
        if hp: y = S.hp(y, hp)
        return y
    def at(sub, t, db, dur=None, off=0.0, pan=0.0, rev=False, lp=None, hp=None, mus=False, rate=1.0):
        try: (M.mu if mus else M.fx_)(clip(sub, dur, off, rev, lp, hp, rate), t, db, pan)
        except LookupError as e_: print('no sound:', e_)
    def bed(sub, t0, t1, db, lp=None, off=0.0, pan=0.0, swell=None, fade=0.6, mus=False, hp=None):
        try: x = LB.load(src(sub))
        except LookupError as e_: print('no sound:', e_); return
        x = _rs(x, 147, 160, axis=0).T; n = int((t1 - t0) * SR); a0 = int(off * SR) % max(1, x.shape[1] - 1)
        x = np.concatenate([x[:, a0:]] + [x] * (n // max(1, x.shape[1]) + 2), axis=1)[:, :n]
        if lp: x = S.lp(x, lp)
        if hp: x = S.hp(x, hp)
        e_ = M.env(n, fade, fade)
        if swell is not None: e_ = e_ * np.interp(np.arange(n) / SR, np.linspace(0, n / SR, len(swell)), swell)
        (M.mu if mus else M.fx_)(x * e_, t0, db, pan)
    TMJ = json.load(open(sys.argv[2])); VO_ = TMJ['voice']; B = TMJ['starts']
    END = VO_[-1][1] + 1.2
    W1 = (VO_[4][1] + VO_[5][0]) / 2
    ROAR = 'WATRFall_Waterfall Roaring Rumble_03'; GUSH = 'Stream - STRONG - Medium Speed - Flow - Gush - Thick Surge'
    RAPIDS = 'WATRTurb_River Rapids Rushing between Rocks Distant'; MUD = 'mud_splat_heavy_03'
    STRESS = 'MINE SHAFT Wood Metal Stress Very Long 06'; TANKHIT = 'heavy_metal_impact_large_tank_01_03'
    WOODBRK = 'BROKEN - DESIGNED - WOOD Break Small'; COLLAPSE = 'building_collapse_debris_falling_rock_rubble_008'
    SQUEAL = 'Subway,Toronto,By,Stop,Squeal'; SCREAM = 'Scream,Male,Mid Thirties,Mouth Covered,Gasps,Fast,Shriek,Panic'
    GASP = 'Adult, Male, Breath, Surprise, Gasp_UberDuo'; PANT = 'HMNBrth_Panting Male 02 04'
    GRUNT = 'EMOTE Joshua, Man, Pain Hurt Grunt Big 03'; SQUISH = 'Vegetable Carnage, Tomato, Squish, Slow, Soft Strength, Wet'
    PLOP = 'LIQMvmt_Liquid Movement Plop Slosh Single 07'; SCATTER = 'Scatter Plops 04'
    GUST = 'Wind Gusts 2016 Lookout Snow - Biggest Gusts Long'; KIDS = 'CRWDChld_Walla Children Kids Daytime School Playing Laughing'
    CITY = 'AMBTown_City Courtyard Calm Street Distant Traffic Children Playing 03'; CART = 'VEHWagn_Wood Cart Roll On Stone Pavement'
    BRUSH = 'OBJMisc_Hair Brush, Plastic Bristles'; CREAK = 'Creepy Door, Fast Metal Creak_02'; ROPE = 'Wood_Creak_Basket_File_3_Takes_9'
    DEEPHIT = 'DSGNTonl_Deep Metallic Hits, Epic, Sub, Bass'; BOOMH = 'DSGNBoom_Cinematic Hit 2'; WIND = 'WINDDsgn_Wind, Rush, Whoosh, Long x5 01'
    BRAAM = 'DSGNBram____Cinematic Horn Braam, Epic, Cinematic, Dark, Instrument, Huge-32'; RISER = 'DSGNRise_Cinematic Metallic Riser, Trailer, Designed,_JF_Haunted Metal Vol 2_39'
    DING = 'UIMisc_Kalimba 3 Up'; POP = 'Interface Pop High Short'; TWINK = 'Button Arp Twinkle'
    M.music_drop = 3.0; M.lufs = -14.0; M.fx_under = 7.0; M.air = 0.0; M._cta_done = True
    M.hype_score(bpm=108, key=50, db=-22, anchor=0.0, plan=((0.0, 13.8, 'build'), (13.8, 20.2, 'light'), (20.2, W1 + 0.2, 'stop'),
                                                          (W1 + 0.2, VO_[6][0], 'light'), (VO_[6][0], VO_[6][1] - 0.4, 'build'), (VO_[6][1] - 0.4, VO_[7][0], 'stop'), (VO_[7][0], END + 1, 'build')))
    M.drone(13.8, W1, root=38, db=-28)
    at(BRAAM, 6.1, -23, dur=3.0, mus=True); at(RISER, VO_[6][0] + 0.6, -26, dur=2.6, mus=True)
    # ---- the wave: roar, surge, spray, steel and wood giving way, people caught
    bed(ROAR, 0.0, 13.6, -16, swell=[1.0, 1.0, 0.85, 0.6, 0.45, 0.4], fade=0.05)
    bed(GUSH, 0.0, 13.6, -19, off=2.0, swell=[1.0, 1.0, 0.9, 0.7, 0.6], fade=0.05)
    bed(RAPIDS, 0.0, 6.0, -24, off=4.0, fade=0.05)
    at(DEEPHIT, 0.0, -15, dur=2.2); at(BOOMH, 0.02, -17, dur=1.6)
    at(SCREAM, 0.35, -26, dur=1.2, pan=-0.3); at(PANT, 0.6, -25, dur=2.2, pan=0.2)
    at(STRESS, 0.1, -19, dur=2.2, off=3.0); at(TANKHIT, 0.7, -19, dur=1.4); at(STRESS, 1.0, -21, dur=2.0, off=9.0, rate=0.9)
    at(WOODBRK, 0.45, -16, dur=1.2, pan=0.4); at(COLLAPSE, 0.5, -20, dur=1.8, pan=0.4)
    for k, tc in enumerate(np.arange(0.4, 4.4, 0.55)): at(SCATTER, tc, -23 - (k % 3), dur=0.6, rate=0.9 + 0.05 * (k % 4), pan=-0.5 + 0.25 * (k % 5))
    for k, tc in enumerate((2.34, 2.56, 2.94, 3.14)):
        at(MUD, tc, -15 - 2 * (k % 2), dur=1.0, pan=(-0.5, 0.4, -0.2, 0.6)[k]); at(GASP, tc + 0.05, -20, dur=0.8, pan=(-0.5, 0.4, -0.2, 0.6)[k])
    at(WIND, 3.6, -21, dur=1.6, off=3.0)
    # ---- the burst tank: a big clang, the gush keeps pouring
    at(TANKHIT, VO_[1][0] + 0.1, -16, dur=1.6); at(STRESS, VO_[1][0] + 0.5, -21, dur=3.0, off=15.0, rate=0.85)
    at(GUSH, VO_[1][0], -17, dur=3.8, off=8.0)
    for tc in np.arange(VO_[1][0] + 0.4, VO_[1][1], 0.8): at(PLOP, tc, -25, dur=0.5, rate=0.7)
    # ---- the el and the firehouse
    at(STRESS, 10.25, -15, dur=3.2, off=20.0); at(SQUEAL, 10.6, -20, dur=2.4, lp=6000); at(DEEPHIT, 10.3, -18, dur=1.8)
    at(COLLAPSE, 10.5, -18, dur=2.2, pan=0.5); at(WOODBRK, 11.0, -19, dur=1.0, pan=0.5); at(TANKHIT, 12.3, -21, dur=1.2, pan=-0.3)
    at(WIND, VO_[3][0] - 0.7, -21, dur=1.3, off=6.0)
    # ---- the cold: a winter gust, wet sucking, grunts
    bed(GUST, 13.4, W1, -23, lp=6000, off=10.0)
    for k, tc in enumerate(np.arange(13.9, W1 - 0.3, 0.62)):
        at(SQUISH, tc, -20 - (k % 3) * 2, dur=0.7, rate=0.8 + 0.06 * (k % 4), pan=-0.5 + 0.3 * (k % 4))
    at(GRUNT, 14.4, -21, dur=1.3, rate=0.95, pan=-0.3); at(GRUNT, 15.9, -22, dur=1.3, rate=1.05, pan=0.4); at(GRUNT, 17.9, -23, dur=1.2, rate=0.9)
    at(PANT, 16.6, -26, dur=2.0, pan=0.2)
    at(DEEPHIT, VO_[4][0] + 1.85, -17, dur=2.4)
    # ---- the flash to 1918
    at(WIND, W1 - 0.55, -17, dur=1.2, off=9.0); at(POP, W1, -22, dur=0.3)
    bed(CITY, W1, END + 0.5, -26, off=5.0); bed(KIDS, W1 + 0.1, END + 0.5, -27, lp=6000, off=3.0)
    at(CART, W1 + 0.3, -27, dur=3.0, pan=-0.5)
    for n_ in range(40):
        for i in range(2):
            tc = (n_ - 0.5 * (i % 2)) / 1.4
            if W1 + 0.1 < tc < VO_[6][0] + 0.8: at(PLOP, tc, -22 - 2 * i, dur=0.4, rate=1.2 + 0.1 * i, pan=-0.2 + 0.4 * i)
    at(DING, VO_[5][0] + 0.3, -22, dur=1.2)
    # ---- the painter hides the leaks
    for tc in np.arange(VO_[6][0], VO_[6][1] + 0.3, 0.9): at(BRUSH, tc, -24, dur=0.7, lp=2500)
    at(ROPE, VO_[6][0] + 0.5, -25, dur=1.4); at(ROPE, VO_[6][0] + 1.9, -26, dur=1.4, rate=0.9)
    at(BOOMH, VO_[6][1] - 0.35, -16, dur=1.8); at(TWINK, VO_[6][1] - 0.2, -22, dur=1.2)
    # ---- the call to action: the tank groans again (the loop back to the wave)
    at(STRESS, VO_[7][0] + 0.1, -19, dur=3.0, off=3.0, rate=0.8); at(CREAK, VO_[7][0] + 0.4, -23, dur=1.6, rate=0.7)
    at(DEEPHIT, END - 0.6, -18, dur=1.4)
    M.shape(VO_[2][1] - 0.2, 13.8, -3.0, 0.5)                                 # the roar settles before the cold
    M.shape(VO_[4][0] + 1.5, W1 - 0.1, -13.0, 0.4)                             # 'twenty one people died': a hush
    M.shape(W1 + 0.2, VO_[6][0], -9.0, 0.5)                                    # 1918 is calm
    M.shape(0.0, 5.0, 3.5, 0.3)                                                # the wave hits hard
    M.shape(VO_[3][0], VO_[4][0] + 1.5, -6.0, 0.5)                             # the cold: thinner, slower
elif name == 'dam3d':
    # The St. Francis Dam, 1928. Kept clean on purpose (Cody, Dec 17: no random background noise): narration, a light score, and only
    # sounds with a cause on screen. Cracks snap as they grow, the jets hiss, one big burst, the wave's roar only while the wave is in
    # shot, block hits, the powerhouse and the homes when the water reaches them. That morning: the leak's trickle, the builder's
    # footsteps, a clock for 'two hours', a soft ding on 'safe'. A whoosh for the time-lapse, a low hit on 'gone', the cracks again.
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'senses'))
    from sfxlib import Lib as _Lib
    from scipy.signal import resample_poly as _rs
    LB = _Lib(); END = D
    def src(sub):
        c = [e for e in LB.items if sub.lower() in e['src'].lower()]
        if not c: raise LookupError(sub)
        return sorted(c, key=lambda e: e['src'])[0]
    def clip(sub, dur=None, off=0.0, rev=False, lp=None, hp=None, rate=1.0):
        x = LB.load(src(sub)); a0 = int(off * 48000); x = x[a0:] if a0 < len(x) - 2400 else x
        if dur:
            n = min(len(x), int(dur * 48000 * rate)); fo = min(n, 4800); x = x[:n] * np.r_[np.ones(max(0, n - fo)), np.linspace(1, 0, fo)][:, None]
            fi = min(n, 960); x[:fi] *= np.linspace(0, 1, fi)[:, None]
        if rev: x = x[::-1]
        y = _rs(x, int(147 * 100 / rate), 16000, axis=0).T if rate != 1.0 else _rs(x, 147, 160, axis=0).T
        if lp: y = S.lp(y, lp)
        if hp: y = S.hp(y, hp)
        return y
    def at(sub, t, db, dur=None, off=0.0, pan=0.0, rev=False, lp=None, hp=None, mus=False, rate=1.0):
        try: (M.mu if mus else M.fx_)(clip(sub, dur, off, rev, lp, hp, rate), t, db, pan)
        except LookupError as e_: print('no sound:', e_)
    def bed(sub, t0, t1, db, lp=None, off=0.0, pan=0.0, swell=None, fade=0.6, mus=False, hp=None):
        try: x = LB.load(src(sub))
        except LookupError as e_: print('no sound:', e_); return
        x = _rs(x, 147, 160, axis=0).T; n = int((t1 - t0) * SR); a0 = int(off * SR) % max(1, x.shape[1] - 1)
        x = np.concatenate([x[:, a0:]] + [x] * (n // max(1, x.shape[1]) + 2), axis=1)[:, :n]
        if lp: x = S.lp(x, lp)
        if hp: x = S.hp(x, hp)
        e_ = M.env(n, fade, fade)
        if swell is not None: e_ = e_ * np.interp(np.arange(n) / SR, np.linspace(0, n / SR, len(swell)), swell)
        (M.mu if mus else M.fx_)(x * e_, t0, db, pan)
    TMJ = json.load(open(sys.argv[2])); VO_ = TMJ['voice']; B = TMJ['starts']
    END = VO_[-1][1] + 1.2
    W1 = (VO_[3][1] + VO_[4][0]) / 2; TBK = (VO_[0][1] + VO_[1][0]) / 2
    def _ss(a, b, x):
        u = min(1, max(0, (x - a) / (b - a))); return u * u * u * (u * (6 * u - 15) + 10)
    _t = TBK + 0.7; _D = 6.0; HIT = {}
    while _t < 20:
        _D += (30 + (200 - 30) * _ss(9.7, 10.5, _t) - (200 - 45) * _ss(13.6, 14.8, _t)) * 0.01; _t += 0.01
        for key, dd in (('cot', 106), ('ph', 520), ('h0', 1000), ('h1', 1018), ('h2', 1036), ('h3', 1052)):
            if key not in HIT and _D >= dd: HIT[key] = _t
    CRACK = 'Bluezone_BC0278_ice_crack_break_078'; CRACK2 = 'ice, crack, ice block snapping-001'; HISS = 'props water spray mono 8040'
    STRESS = 'MINE SHAFT Wood Metal Stress Very Long 06'; ROAR = 'WATRFall_Waterfall Roaring Rumble_03'
    ROCK = 'boulder_impact_on_stones_14'; COLLAPSE = 'building_collapse_debris_falling_rock_rubble_008'; WOODBRK = 'BROKEN - DESIGNED - WOOD Break Small'
    TRICKLE = 'Stream - LIGHT - Medium Speed - Flow - Left-Heavy Trickles'; STEP = 'PM_SDNG_Single_Step_Footstep_46'
    TICK = 'CLOCKTick_Crooked Antique Clock_344 Audio_Antique Clocks'
    DEEPHIT = 'DSGNTonl_Deep Metallic Hits, Epic, Sub, Bass'; BOOMH = 'DSGNBoom_Cinematic Hit 2'; WIND = 'WINDDsgn_Wind, Rush, Whoosh, Long x5 01'
    DING = 'UIMisc_Kalimba 3 Up'; POP = 'Interface Pop High Short'
    M.music_drop = float(os.environ.get('DAM_MD', '20')); M.lufs = -16.0; M.fx_under = float(os.environ.get('DAM_FU', '20')); M.air = 0.0; M._cta_done = True   # voice on top (Cody, Dec 17)
    FXD = float(os.environ.get('DAM_FXD', '-7'))                       # every effect sits this much lower than first written
    _at0, _bed0 = at, bed
    def at(n, t, db, **k): return _at0(n, t, db + FXD, **k)
    def bed(n, t0, t1, db, **k): return _bed0(n, t0, t1, db + FXD, **k)
    M.hype_score(bpm=100, key=50, db=-30, anchor=0.0, plan=((0.0, TBK, 'light'), (TBK, VO_[3][0], 'build'), (VO_[3][0], W1 + 0.2, 'stop'),
                                                          (W1 + 0.2, VO_[6][0], 'light'), (VO_[6][0], VO_[7][0], 'light'), (VO_[7][0], END + 1, 'build')))
    # ---- cracks and jets (frame one), then the burst
    for k, tc in enumerate((0.15, 0.9, 1.6, 2.2, 2.75, 3.2, 3.6, 3.95)):
        at(CRACK if k % 2 == 0 else CRACK2, tc, -20 + min(3, k * 0.4), dur=0.7, rate=0.85 + 0.03 * k, pan=(-0.4 if k % 2 else 0.4))
    bed(HISS, 0.6, TBK, -25, lp=7000, fade=0.3)
    at(STRESS, 1.0, -22, dur=3.2, off=5.0, rate=0.8)
    at(BOOMH, TBK, -17, dur=1.8); at(DEEPHIT, TBK, -19, dur=2.5); at(CRACK, TBK - 0.05, -18, dur=0.8, rate=0.7)
    # ---- the wave: roar only while it's on screen
    bed(ROAR, TBK + 0.1, W1 - 0.2, -17, swell=[1.0, 1.0, 0.9, 0.8, 0.7], fade=0.3)
    for k, tc in enumerate((TBK + 0.5, TBK + 0.75, TBK + 1.1)): at(ROCK, tc, -18 - k, dur=1.0, rate=0.7, pan=(-0.3, 0.4, -0.1)[k])
    at(WOODBRK, HIT.get('cot', 8.6), -16, dur=1.2, pan=-0.2)
    at(COLLAPSE, HIT['ph'], -17, dur=2.0); at(DEEPHIT, HIT['ph'] + 0.05, -20, dur=1.6)
    for k, key in enumerate(('h0', 'h1', 'h2', 'h3')): at(WOODBRK, HIT[key], -17 - k, dur=1.0, rate=0.9 + 0.05 * k, pan=(-0.3, 0.2, -0.1, 0.4)[k])
    at(DEEPHIT, VO_[3][0] + 0.9, -18, dur=2.2)
    # ---- that morning
    at(WIND, W1 - 0.55, -18, dur=1.2, off=9.0); at(POP, W1, -22, dur=0.3)
    bed(TRICKLE, W1 + 0.1, VO_[6][0] + 0.4, -24, fade=0.3)
    for k in range(6): at(STEP, VO_[5][0] + 0.12 + 0.23 * k, -22, dur=0.3, rate=0.95 + 0.04 * (k % 2), pan=-0.2)
    for k in range(5): at(TICK, VO_[5][0] + 1.7 + 0.32 * k, -23, dur=0.3)
    at(DING, VO_[5][1] - 0.45, -21, dur=1.2)
    # ---- twelve hours later: time-lapse whoosh, a low hit on 'gone', the cracks start again
    at(WIND, VO_[6][0] - 0.2, -20, dur=1.6, off=3.0); at(DEEPHIT, VO_[6][1] + 0.05, -18, dur=2.0)
    for k, tc in enumerate(np.arange(VO_[7][0] + 1.4, END, 0.55)): at(CRACK2 if k % 2 else CRACK, tc, -24 + 0.5 * k, dur=0.6, rate=0.9, pan=(-0.3 if k % 2 else 0.3))
    # the voice stays on top; the big moments open up only in the pauses between lines
    for g0, g1 in ((VO_[0][1], VO_[1][0]), (VO_[3][1], VO_[4][0]), (VO_[6][1], VO_[7][0]), (VO_[7][1], END)):
        M.shape(g0 + 0.03, g1 - 0.03, 11.0, 0.12)
    M.shape(VO_[3][0] + 0.6, W1 - 0.1, -12.0, 0.4)                           # 'many of them asleep in their beds'
    M.shape(W1 + 0.2, VO_[6][0], -8.0, 0.5)                                 # the quiet morning
elif name == 'tama3d':
    # Tama the stationmaster cat. Light and cute; the voice on top; every sound has something on screen causing it:
    # the train rolling in (and the empty one rattling past), its door chime, footsteps, Tama's hop (a soft boing), the hat (pop +
    # twinkle), the cans popping onto the crate (pops + a tin clink), the paw wave (twinkle), phone shutters with the flashes,
    # coin pings as the yen pop up, the station turning into a cat's face (boing + chime), the flash back in time (whoosh).
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'senses'))
    from sfxlib import Lib as _Lib
    from scipy.signal import resample_poly as _rs
    LB = _Lib(); END = D
    def src(sub):
        c = [e for e in LB.items if sub.lower() in e['src'].lower()]
        if not c: raise LookupError(sub)
        return sorted(c, key=lambda e: e['src'])[0]
    def clip(sub, dur=None, off=0.0, rev=False, lp=None, hp=None, rate=1.0):
        x = LB.load(src(sub)); a0 = int(off * 48000); x = x[a0:] if a0 < len(x) - 2400 else x
        if dur:
            n = min(len(x), int(dur * 48000 * rate)); fo = min(n, 4800); x = x[:n] * np.r_[np.ones(max(0, n - fo)), np.linspace(1, 0, fo)][:, None]
            fi = min(n, 960); x[:fi] *= np.linspace(0, 1, fi)[:, None]
        if rev: x = x[::-1]
        y = _rs(x, int(147 * 100 / rate), 16000, axis=0).T if rate != 1.0 else _rs(x, 147, 160, axis=0).T
        if lp: y = S.lp(y, lp)
        if hp: y = S.hp(y, hp)
        return y
    def at(sub, t, db, dur=None, off=0.0, pan=0.0, rev=False, lp=None, hp=None, mus=False, rate=1.0):
        try: (M.mu if mus else M.fx_)(clip(sub, dur, off, rev, lp, hp, rate), t, db, pan)
        except LookupError as e_: print('no sound:', e_)
    def bed(sub, t0, t1, db, lp=None, off=0.0, pan=0.0, swell=None, fade=0.6, mus=False, hp=None):
        try: x = LB.load(src(sub))
        except LookupError as e_: print('no sound:', e_); return
        x = _rs(x, 147, 160, axis=0).T; n = int((t1 - t0) * SR); a0 = int(off * SR) % max(1, x.shape[1] - 1)
        x = np.concatenate([x[:, a0:]] + [x] * (n // max(1, x.shape[1]) + 2), axis=1)[:, :n]
        if lp: x = S.lp(x, lp)
        if hp: x = S.hp(x, hp)
        e_ = M.env(n, fade, fade)
        if swell is not None: e_ = e_ * np.interp(np.arange(n) / SR, np.linspace(0, n / SR, len(swell)), swell)
        (M.mu if mus else M.fx_)(x * e_, t0, db, pan)
    TMJ = json.load(open(sys.argv[2])); VO_ = TMJ['voice']; B = TMJ['starts']
    END = VO_[-1][1] + 1.2
    W1 = (VO_[0][1] + VO_[1][0]) / 2
    TRAIN = 'TRNElec_Electric Train Passby 02 Long Subway Slow_ESM_CPS'; DOOR = 'Subway,New York,6 Line,Up,Stop,Chime,Door Open'
    STEP = 'PM_SDNG_Single_Step_Footstep_46'; BOING = 'TOONClang_InsJ_Flexatone_Boing-Light_02'; POPS = 'Cartoon Pops Random Sequence Reverb'
    POP = 'Interface Pop High Short'; TWINK = 'Button Arp Twinkle'; SHUT = 'Camera Shutter Click Design Rise And Quick Stereo'
    COIN = 'Ting Coins'; FLIP = 'Foley Coin Flip Single Fast'; WIND = 'WINDDsgn_Wind, Rush, Whoosh, Long x5 01'; DING = 'UIMisc_Kalimba 3 Up'
    CAN = 'KITCHEN soda can opening pouring'
    M.music_drop = float(os.environ.get('TAMA_MD', '20')); M.lufs = -16.0; M.fx_under = float(os.environ.get('TAMA_FU', '19')); M.air = 0.0; M._cta_done = True
    M.hype_score(bpm=104, key=60, db=-28, anchor=0.0, plan=((0.0, W1, 'light'), (W1, VO_[3][0], 'stop'), (VO_[3][0], VO_[7][0], 'light'),
                                                          (VO_[7][0], END + 1, 'build')))
    # today: the train rolls in, doors chime, two riders step off
    at(TRAIN, 0.0, -30, dur=2.6, off=6.0, lp=5000); at(DOOR, 2.3, -26, dur=1.2)
    for k in range(4): at(STEP, 0.7 + 0.42 * k, -27, dur=0.3, pan=0.3)
    at(WIND, W1 - 0.5, -20, dur=1.1, off=9.0); at(POP, W1, -24, dur=0.3)
    # the old days: an empty train rattles past; Tama pads out and hops up
    at(TRAIN, W1 + 0.1, -22, dur=VO_[2][0] + 0.6 - W1, off=2.0, lp=5000)
    at(BOING, VO_[2][0] + 1.95, -20, dur=0.7, rate=1.2); at(POP, VO_[2][0] + 2.5, -24, dur=0.3)
    # the hat: the president walks in, sets it on her head
    for k in range(4): at(STEP, VO_[3][0] - 0.2 + 0.36 * k, -25, dur=0.3, pan=-0.4)
    at(POP, VO_[3][0] + 2.35, -19, dur=0.3); at(TWINK, VO_[3][0] + 2.45, -21, dur=1.0)
    # pay: the cans pop up one by one
    for i in range(6): at(POP, VO_[4][0] + 0.55 + 0.11 * i, -21, dur=0.25, rate=0.9 + 0.08 * i)
    at(DING, VO_[4][1] - 0.1, -22, dur=1.0)
    # greeting: the train pulls in again, riders walk up, she waves
    at(TRAIN, VO_[5][0] - 0.2, -25, dur=2.0, off=8.0, lp=6000); at(DOOR, VO_[5][0] + 1.5, -28, dur=1.0)
    for k in range(8): at(STEP, VO_[5][0] + 1.6 + 0.3 * k, -27, dur=0.3, pan=-0.3 + 0.1 * k)
    at(TWINK, VO_[5][0] + 1.7, -25, dur=1.0)
    # the crowd: phone shutters with the flashes, coin pings as the yen pop up
    for i in (1, 3, 4, 5, 6, 7):
        for n in range(80):
            tt = n / 2.5 - 0.37 * i
            if VO_[6][0] + 0.3 < tt < VO_[7][0] + 1.0 and n % 3 == 0: at(SHUT, tt, -25, dur=0.4, pan=(-0.5 + 0.2 * i) % 1.0 - 0.5)
    for i in range(16):
        if i % 2 == 0: at(COIN, VO_[6][0] + 1.6 + 0.12 * i, -23, dur=0.5, rate=1.0 + 0.04 * (i % 5))
    # the station becomes a cat
    at(BOING, VO_[7][0] + 0.45, -19, dur=0.8, rate=0.85); at(DING, VO_[7][0] + 1.0, -20, dur=1.2); at(TWINK, VO_[7][0] + 1.3, -22, dur=1.0)
    # the call to action: a little wave and a twinkle
    at(WIND, VO_[7][1] - 0.15, -22, dur=0.9, off=3.0); at(POP, VO_[7][1] + 0.3, -22, dur=0.3)
    at(TWINK, VO_[8][0] + 0.4, -22, dur=1.0); at(POP, END - 0.6, -24, dur=0.3)
elif name == 'gem3d':
    # The Santa prank in space (Gemini 6). The whole back half is one 16-bar chorus of Jingle Bells (James Pierpont, 1857, public domain) at
    # 180 bpm: a tiny reed harmonica and sleigh bells, first squeezed through the Houston loudspeaker, then clear inside the capsule; it ducks
    # under the voice, turns into a bells-and-bass bed when the sleigh shows up, and lands its last note on the call to action.
    # Every effect has something on screen: the light flying by, thruster puffs, NASA's Quindar beeps, the map blip, chairs, the sleigh.
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'senses'))
    from sfxlib import Lib as _Lib
    from scipy.signal import resample_poly as _rs
    LB = _Lib()
    def src(sub):
        c = [e for e in LB.items if sub.lower() in e['src'].lower()]
        if not c: raise LookupError(sub)
        return sorted(c, key=lambda e: e['src'])[0]
    def clip(sub, dur=None, off=0.0, lp=None, hp=None, rate=1.0, fi=0.02, fo=0.12):
        x = LB.load(src(sub)); a0 = int(off * 48000); x = x[a0:] if a0 < len(x) - 2400 else x
        if dur: x = x[:int(dur * 48000 * rate)].copy()
        n = len(x); a, b = min(n // 2, int(fi * 48000)), min(n // 2, int(fo * 48000)); x = x.copy(); x[:a] *= np.linspace(0, 1, a)[:, None]; x[n - b:] *= np.linspace(1, 0, b)[:, None]
        y = _rs(x, int(147 * 100 / rate), 16000, axis=0).T if rate != 1.0 else _rs(x, 147, 160, axis=0).T
        y = y / (np.max(np.abs(y)) + 1e-9)
        if lp: y = S.lp(y, lp)
        if hp: y = S.hp(y, hp)
        return y
    def at(sub, t, db, pan=0.0, **k):
        try: M.fx_(clip(sub, **k), t, db, pan)
        except LookupError as e_: print('no sound:', e_)
    TMJ = json.load(open(sys.argv[2])); V_ = TMJ['voice']; END = TMJ['total']
    BT = 60 / 180.0; MUS = V_[4][1] + 0.13; KB = MUS + 4 * BT; WA = V_[2][0] + 2.05; WB = V_[7][0] - 0.12; WC = V_[8][0] - 0.12; T6 = V_[6][0]; POPT = T6 + 1.45; T7 = V_[7][0]; T8 = V_[8][0]
    M.music_drop = float(os.environ.get('GEM_MD', '4')); M.lufs = -16.0; M.fx_under = float(os.environ.get('GEM_FU', '20')); M.air = 0.0; M._cta_done = True
    # ---- the tune
    E_, F_, G_, C_, D_, G4 = 76, 77, 79, 72, 74, 67
    TUNE = [(0, E_, 1), (1, E_, 1), (2, E_, 2), (4, E_, 1), (5, E_, 1), (6, E_, 2), (8, E_, 1), (9, G_, 1), (10, C_, 1.5), (11.5, D_, .5), (12, E_, 4),
            (16, F_, 1), (17, F_, 1), (18, F_, 1.5), (19.5, F_, .5), (20, F_, 1), (21, E_, 1), (22, E_, 1), (23, E_, 1), (24, E_, 1), (25, D_, 1), (26, D_, 1), (27, E_, 1), (28, D_, 2), (30, G_, 2),
            (32, E_, 1), (33, E_, 1), (34, E_, 2), (36, E_, 1), (37, E_, 1), (38, E_, 2), (40, E_, 1), (41, G_, 1), (42, C_, 1.5), (43.5, D_, .5), (44, E_, 4),
            (48, F_, 1), (49, F_, 1), (50, F_, 1.5), (51.5, F_, .5), (52, F_, 1), (53, E_, 1), (54, E_, 1), (55, E_, 1), (56, G_, 1), (57, G_, 1), (58, F_, 1), (59, D_, 1), (60, C_, 4)]
    CH = ['C', 'C', 'C', 'C', 'F', 'C', 'D', 'G', 'C', 'C', 'C', 'C', 'F', 'C', 'G', 'C']; ROOT = {'C': 48, 'F': 41, 'D': 50, 'G': 43}; TRI = {'C': (60, 64, 67), 'F': (60, 65, 69), 'D': (60, 66, 69), 'G': (59, 62, 67)}
    def reed(m, dur, seed=0):
        """A tiny harmonica note: two reeds a hair apart, bright and nasal, a breathy start, a little hand tremolo."""
        n = int(dur * SR); tt = np.arange(n) / SR; f = 440 * 2 ** ((m - 69) / 12); vib = 1 + 0.0035 * np.sin(2 * np.pi * 5.6 * tt) * np.clip((tt - 0.12) / 0.2, 0, 1)
        bend = 1 - 0.012 * np.exp(-tt / 0.03); x = np.zeros(n)
        for det, g in ((1.0, 1.0), (1.0035, 0.7)):
            ph = 2 * np.pi * np.cumsum(f * det * vib * bend) / SR
            for h, a in ((1, .55), (2, 1.0), (3, .8), (4, .5), (5, .42), (6, .24), (7, .18), (8, .1), (9, .07)): x += g * a * np.sin(h * ph + 0.3 * h)
        x *= 1 + 0.10 * np.sin(2 * np.pi * 5.6 * tt + 1)
        br = S.bp(np.random.default_rng(seed).standard_normal(n), 1800, 6000); x = S.norm(x) + 0.05 * S.norm(br) * (0.4 + np.exp(-tt / 0.05))
        e = np.clip(tt / 0.012, 0, 1) * np.clip((dur - tt) / 0.045, 0, 1) * (0.62 + 0.38 * np.exp(-tt / 0.10)); return S.norm(S.lp(x, 6500)) * e
    def shake(seed, dur=0.16, n_=5):
        """One shake of a strap of small sleigh bells: a spray of tiny inharmonic pings."""
        g = np.random.default_rng(seed); n = int((dur + 0.25) * SR); tt = np.arange(n) / SR; x = np.zeros((2, n))
        for k in range(16):
            t0 = abs(g.normal(0, 0.03)) + (0 if k < 9 else g.uniform(0, dur)); f = (3150, 3720, 4210, 4890, 5530)[k % n_] * g.uniform(0.985, 1.015); u = tt - t0; w = (u > 0) * np.exp(-np.maximum(u, 0) / g.uniform(0.03, 0.075)) * g.uniform(0.4, 1)
            y = w * (np.sin(2 * np.pi * f * u) + 0.5 * np.sin(2 * np.pi * f * 1.52 * u) + 0.22 * np.sin(2 * np.pi * f * 2.1 * u)); p = g.uniform(0.25, 0.75); x += np.vstack([y * (1 - p), y * p])
        return x / (np.max(np.abs(x)) + 1e-9)
    radio = lambda x: S.norm(np.tanh(2.2 * S.bp(x, 420, 3300, 3)))
    SOLO = float(os.environ.get('GEM_SOLO', '-6.5'))
    for b, m, d in TUNE:
        t = MUS + b * BT; dur = d * BT * (0.80 if d <= 1 else 0.9)
        if t >= T6 + 0.3: break
        x = reed(m, dur, int(b * 2)); th = V_[5][0] - 0.12
        if t < KB: M.solo_(radio(x), t, SOLO - 2.5)                                    # out of the loudspeaker
        elif t < th - 0.5 and b < 12: M.solo_(x, t, SOLO)                                 # right there in the cabin
        elif b == 12:
            e = np.interp(np.arange(len(x)) / SR, [0, max(0.01, th - t), th - t + 0.25, dur + 1], [1, 1, 0.14, 0.14]); M.solo_(x * e, t, SOLO)
        else: M.solo_(x, t, SOLO - 15)                                                     # keeps playing, well under the voice
    k = 0
    while MUS + k * BT < T6 + 0.2:                                                        # the strap of bells, on the beat, on his shakes
        t = MUS + k * BT; x = shake(k); q = SOLO - (9 if t < V_[5][0] - 0.15 else 19)
        M.solo_(radio(x) if t < KB else x, t, q - (2 if k % 2 else 0), -0.25 if t >= KB else 0.0); k += 1
    # ---- the front half: a light, curious bed; the back half: the same chorus carried by bells, bass and brushes
    for i in range(int(np.ceil((MUS - 0.9) / 0.5))):
        t = i * 0.5
        if t > MUS - 0.7: break
        bar = (i // 8) % 4; r = (45, 41, 48, 43)[bar]; arp = ((57, 60, 64, 69), (57, 60, 65, 69), (55, 60, 64, 67), (55, 59, 62, 67))[bar]
        if i % 4 in (0, 3): M.mu(S.bass_note(r, 0.32), t, -27)
        M.mu(S.pluck(arp[(i * 3) % 4] + 12, 0.25, bright=5000), t, -29, 0.3 * np.sin(i)); M.mu(S.pluck(arp[(i * 3 + 2) % 4] + 12, 0.2, bright=4200), t + 0.25, -33, -0.3 * np.sin(i))
        if i % 2: M.mu(S.hat(), t, -36, 0.2)
    for b, m, d in TUNE:
        t = MUS + b * BT
        if t < T6 + 0.3: continue
        big = 3.0 if t > T8 - 0.2 else 0.0
        M.mu(S.bell(m + 12, 0.9, dec=0.3), t, -27 + big, 0.1); M.mu(S.pluck(m, 0.3, bright=5200), t, -27 + big, -0.1)
    for bar in range(4, 16):
        t = MUS + bar * 4 * BT; c = CH[bar]; soft = -5 if t < T6 else 0
        if bar == 15: M.mu(S.bass_note(48, 1.0), t, -24); [M.mu(S.pluck(m, 0.8), t + 0.02 * j, -28) for j, m in enumerate((60, 64, 67, 72))]; continue
        for j in (0, 2):
            M.mu(S.bass_note(ROOT[c] - (0 if j == 0 else 5), 0.28), t + j * BT, -24 + soft); [M.mu(S.pluck(m, 0.14, bright=3800), t + (j + 1) * BT, -33 + soft, 0.25 * (-1) ** j) for m in TRI[c]]
    # ---- on screen, in order
    WH = 'WINDDsgn_Wind, Rush, Whoosh, Long x5 01'; POPS = 'Interface Pop High Short'; TW = 'Button Arp Twinkle'; SLEI = 'MAGMisc_Sleigh Movement, Pulling'; MAGB = 'MAGMisc_Magic Christmas Bells 2'; CREAK = 'FOLYProp_Sitting Down, Creaky Seat'
    def quindar(t, hi=True, db=-21): n = int(0.22 * SR); tt = np.arange(n) / SR; M.fx_(np.sin(2 * np.pi * (2525 if hi else 2475) * tt) * M.env(n, 0.006, 0.01), t, db)        # NASA's push-to-talk beeps
    def crackle(t, dur, db, seed=1): n = int(dur * SR); M.fx_(S.norm(S.bp(np.random.default_rng(seed).standard_normal(n), 900, 3200)) * M.env(n, 0.02, 0.04), t, db)
    def glow(t, dur, db, up=True, pan=0.0):                                               # the light: a glassy shimmer with a pitch that passes by
        n = int(dur * SR); tt = np.arange(n) / SR; u = tt / dur; f = 900 * (1.5 ** (u if up else (1 - u))); x = sum(np.sin(2 * np.pi * np.cumsum(f * r) / SR + r) / (i + 1) for i, r in enumerate((1, 1.5, 2.01, 3.02))) * (0.75 + 0.25 * np.sin(2 * np.pi * 13 * tt)); M.fx_(S.norm(x) * np.sin(np.pi * np.clip(u, 0, 1)) ** 1.2, t, db, pan)
    at(WH, -0.0 + 0.02, -15, dur=1.0, off=9.0, fi=0.01); glow(0.0, 1.5, -21, up=False, pan=0.3); at(TW, 0.5, -24, pan=0.4); glow(1.3, 1.5, -25, pan=-0.3); at(WH, 2.35, -19, dur=1.0, off=9.0, pan=0.1); glow(2.6, 1.6, -22, up=False, pan=0.4)                    # frame one: the light tears past the windows
    at(WH, V_[1][0] + 0.35, -22, dur=1.2, off=3.0)
    for j in range(5): x = S.norm(S.bp(np.random.default_rng(j).standard_normal(int(0.2 * SR)), 1200, 7000)); M.fx_(x * M.env(len(x), 0.01, 0.15), V_[1][0] + 1.25 + 0.36 * j, -23, -0.4)     # thruster puffs
    at(WH, V_[1][1] - 0.75, -18, dur=0.8, off=6.0); at(POPS, V_[2][0] - 0.1, -21)
    quindar(V_[2][0] - 0.27); crackle(V_[2][0] - 0.05, 0.22, -30)
    at(WH, WA - 0.55, -13, dur=1.0, off=9.0)
    for j in range(4):                                                                        # the blip on the big map
        t = WA + 0.35 + 0.909 * j
        if t < V_[4][0] + 0.3: M.fx_(S.bell(86, 0.6, dec=0.16), t, -23 - j, -0.2)
    at(CREAK, V_[3][0] - 0.25, -20, dur=0.7, rate=1.15); at(POPS, V_[3][0] + 0.6, -20, rate=0.8); at(CREAK, V_[3][0] + 1.4, -23, dur=0.7, off=0.5, rate=1.1)
    at(WH, V_[4][0] + 0.2, -24, dur=0.9, off=3.0); crackle(V_[4][0] + 1.0, 0.18, -27, 2); crackle(V_[4][0] + 2.0, 0.12, -28, 3); quindar(MUS - 0.10, db=-22)
    at(WH, KB - 0.35, -20, dur=0.7, off=9.0); at(POPS, KB + 0.1, -20)
    at(WH, V_[5][0] + 0.1, -25, dur=0.8, off=3.0); at(WH, V_[5][0] + 2.2, -25, dur=0.8, off=6.0)
    at(WH, V_[5][1] + 0.02, -21, dur=1.1, off=9.0); glow(T6 + 0.3, POPT - T6 - 0.2, -23)
    at(POPS, POPT, -17, rate=0.75); at(MAGB, POPT, -21, dur=2.2, fo=0.6)
    at(SLEI, POPT + 0.15, -22, dur=WB - POPT + 0.1, fi=0.3, fo=0.2)
    for j in range(7): M.fx_(shake(40 + j), POPT + 0.2 + j * BT * 1.0, -25 + 0.4 * j, 0.5 - 0.12 * j)
    at(WH, WB - 0.28, -18, dur=0.8, off=6.0)
    at(POPS, T7 + 0.1, -22, rate=0.7); at('VOXLaff_Police Officer', T7 + 1.05, -21, dur=1.3, hp=150, fo=0.3); at(CREAK, T7 + 1.2, -25, dur=0.6, rate=1.2)
    quindar(T7 + 1.72, db=-24); at(POPS, T7 + 2.05, -14, rate=0.9)
    at(WH, WC - 0.45, -14, dur=1.0, off=9.0); at(SLEI, WC + 0.2, -23, dur=3.4, off=2.0, fi=0.6, fo=0.8, hp=500)
    for j in range(5): at(POPS, WC + 0.5 + 0.55 * j, -26, rate=1.0 + 0.12 * (j % 3), pan=0.3 * (-1) ** j)                                              # notes popping off the ship
    at(WH, V_[8][1] + 0.05, -19, dur=1.1, off=3.0); at(TW, V_[9][0] + 0.7, -24)
    at(WH, END - 0.95, -17, dur=0.95, off=9.0, fi=0.5, fo=0.02); glow(END - 1.25, 1.25, -21); [M.fx_(shake(90 + j), V_[9][1] + 0.04 + j * BT / 2, -23 + j) for j in range(4)]                                   # the light swings back in for the loop
elif name == 'boat':
    # Tanker hits the docked riverboat in New Orleans (one continuous shot). Tanker drone and its horn, bow wave rush, the dock crowd and
    # suitcase wheels, a riser into the hit (steel crunch, glass, splash), the dining room (dishes rattle, water pouring in, groans as she
    # leans), panic and running police, sirens, the roll (huge groan and wash), rescuers' splashes, boats, ambulances, the tanker's
    # steering alarm, then back down to the bow wave so the loop runs on.
    from studio.sfx import foley as F
    def fol(nm, **kw): return np.asarray(F.Track.make(nm, **kw), float)
    g_ = np.random.default_rng(53)
    END = B[-1] + DUR[-1]
    def wt(i, k):
        w = json.load(open(os.path.join(os.path.dirname(sys.argv[2]), 'lines.json')))[i].split(); ww = [len(x.strip('.,?!')) + 2.0 for x in w]
        a_, b_ = M.T['voice'][i] if hasattr(M, 'T') else json.load(open(sys.argv[2]))['voice'][i]
        return a_ + (b_ - a_) * sum(ww[:k]) / sum(ww)
    T_HIT = wt(3, 2) + 0.05; T_SHAKE = wt(4, 4); T_POUR = wt(5, 5); T_LEAN = wt(6, 4); T_ROLL = wt(9, 2); T_JUMP = wt(10, 1); T_POL = wt(8, 7)
    def noise(t0, t1, lo, hi, db, swell=None, pan=0.0, wob=0.0):
        n = int((t1 - t0) * SR); tt = np.arange(n) / SR; x = S.norm(S.bp(g_.standard_normal(n), lo, hi))
        if wob: x = x * (0.7 + 0.3 * np.sin(2 * np.pi * wob * tt))
        env = np.ones(n) if swell is None else np.interp(tt, np.linspace(0, tt[-1] if n else 1, len(swell)), swell)
        M.fx_(x * env * M.env(n, 0.04, 0.12), t0, db, pan)
    def tone(t0, d, f0, f1, db, pan=0.0, vib=0.0, rate=6.0):
        n = int(d * SR); tt = np.arange(n) / SR; f = f0 * (f1 / f0) ** (tt / tt[-1]) * (1 + vib * np.sin(2 * np.pi * rate * tt))
        M.fx_(np.sin(2 * np.pi * np.cumsum(f) / SR) * M.env(n, 0.02, 0.15), t0, db, pan)
    def siren(t0, t1, db, pan=0.0, rate=0.45, f0=620, f1=1250):
        n = int((t1 - t0) * SR); tt = np.arange(n) / SR; f = f0 + (f1 - f0) * (0.5 + 0.5 * np.sin(2 * np.pi * rate * tt))
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * np.sin(4 * np.pi * np.cumsum(f) / SR)
        M.fx_(S.lp(x, 4500) * M.env(n, 0.3, 0.4), t0, db, pan)
    def drone(t0, t1, db, swell=None):                                     # the tanker's big slow diesel: a low beat and a hum
        n = int((t1 - t0) * SR); tt = np.arange(n) / SR; f = 38 + 2 * np.sin(2 * np.pi * 0.2 * tt)
        x = S.norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.6 + 0.4 * np.sin(2 * np.pi * 4.2 * tt)) + 0.4 * S.bp(g_.standard_normal(n), 60, 300))
        env = np.ones(n) if swell is None else np.interp(tt, np.linspace(0, tt[-1], len(swell)), swell)
        M.fx_(x * env * M.env(n, 0.2, 0.3), t0, db)
    def clinks(t0, t1, rate, db, ms=(96, 100, 103, 91)):
        for k in range(int((t1 - t0) * rate)): M.fx_(fol('clink', m=int(g_.choice(ms))), t0 + k / rate + float(g_.uniform(0, 0.4 / rate)), db - float(g_.uniform(0, 6)), float(g_.uniform(-0.7, 0.7)))
    def steps(t0, t1, rate, db, surface='stone'):
        for k in range(int((t1 - t0) * rate)): M.fx_(fol('step', surface=surface), t0 + k / rate + float(g_.uniform(0, 0.2 / rate)), db - float(g_.uniform(0, 4)), float(g_.uniform(-0.5, 0.5)))
    def groan(t0, d, db, f0=70, f1=45):
        n = int(d * SR); tt = np.arange(n) / SR; f = f0 * (f1 / f0) ** (tt / tt[-1]) * (1 + 0.04 * np.sin(2 * np.pi * 7 * tt))
        x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.4 + np.sin(2 * np.pi * np.cumsum(f * 2.02) / SR)
        M.fx_(S.lp(x, 900) * M.env(n, 0.15, 0.4), t0, db)
    M.music_drop = 14.0
    M.lufs = -16.0; M.fx_under = 11.0; M.air = 0.0
    M.hype_score(bpm=100, key=50, db=-18, anchor=0.0, plan=[
        (0.0, B[3], 'build'), (B[3], B[5], 'full'), (B[5], B[9], 'light'), (B[9], B[11], 'full'), (B[11], B[13], 'light'),
        (B[13], B[16], 'full'), (B[16], END, 'build')])
    # river bed under everything (the same at both ends for the loop)
    noise(0.0, END, 150, 1200, -31, None, 0.0, 0.15); M.fx_(fol('waves', dur=END), 0.0, -30)
    # 0-2: the tanker bearing down: drone, bow-wave rush, its horn; 2-5: the dock (crowd, wheels, steps on the gangway)
    drone(0.0, T_HIT + 0.3, -21, [0.6, 0.8, 1.0, 1.0]); noise(0.0, T_HIT, 300, 4000, -24, [0.8, 1.0, 1.0, 1.1], -0.3, 0.6)
    M.fx_(fol('ship_horn', dur=2.4), 0.05, -17)
    M.fx_(fol('murmur', dur=B[2] + 1.0 - B[1]), B[1] - 0.2, -27); steps(B[1], B[2] + 0.4, 3.2, -24, 'wood')
    for k in range(int((B[2] - B[1]) * 14)): M.fx_(fol('tick', hi=bool(k % 2)), B[1] + k / 14, -32, 0.4)   # suitcase wheels on the seams
    M.fx_(S.whoosh(0.7, 400, 2200), 2.3, -22, 0.3); M.fx_(fol('swish'), 4.3, -24)
    # 5-8: up high, wind; the tanker's horn again (closer, longer); a riser into the hit
    noise(B[2], B[3], 200, 3000, -27, [0.4, 1.0, 0.7], 0.0, 0.3); M.fx_(S.whoosh(1.0, 300, 2600), 5.0, -21)
    M.fx_(fol('ship_horn', dur=1.6), 6.2, -19); M.fx_(fol('riser', dur=1.6), T_HIT - 1.6, -19); M.fx_(S.whoosh(0.8, 2600, 400), 7.0, -22, -0.4)
    # the hit: steel on steel, a deep boom, glass going, the splash, metal groaning after
    M.fx_(M.k('rooms/metal_hit', 2), T_HIT, -12); M.fx_(fol('boom'), T_HIT, -15); M.fx_(S.impact(1.2), T_HIT, -15)
    M.fx_(M.k('rooms/metal_slam', 1), T_HIT + 0.08, -16); noise(T_HIT, T_HIT + 1.1, 2500, 9000, -22, [1.0, 0.5, 0.1], 0.2)
    clinks(T_HIT + 0.05, T_HIT + 1.0, 18, -21); M.fx_(M.k('water/splash', 3), T_HIT + 0.15, -17, -0.3)
    groan(T_HIT + 0.4, 2.2, -20, 80, 50); M.fx_(fol('creak'), T_HIT + 1.2, -21)
    # 9-11: into the dining room: rush, then a hollow room tone; the shake: dishes rattle, a chair scrapes
    M.fx_(S.whoosh(0.6, 500, 2600), 9.4, -20); noise(10.0, T_ROLL, 60, 400, -27, [0.6, 1.0, 1.0, 1.2])
    clinks(10.7, 11.2, 8, -26); clinks(T_SHAKE - 0.1, T_SHAKE + 0.9, 16, -22); M.fx_(fol('thud'), T_SHAKE - 0.1, -20)
    noise(T_SHAKE + 0.3, T_SHAKE + 0.8, 300, 2500, -25, [0.2, 1.0, 0.1]); M.fx_(fol('creak'), 12.5, -23); M.fx_(S.whoosh(0.4, 700, 2000), 13.0, -26)
    # 13.5-17: the river pours in (a steady rush plus gurgles), the groan as she leans, chairs and plates sliding
    noise(13.4, 19.2, 200, 3500, -19, [0.2, 1.0, 1.0, 0.9, 0.7], -0.2, 1.3); noise(13.4, 19.2, 60, 300, -24, [0.2, 1.0, 1.0])
    for k in range(12): M.fx_(fol('splash'), 13.6 + 0.45 * k, -29, float(g_.uniform(-0.5, 0.5)))
    groan(T_LEAN - 0.3, 2.6, -20, 60, 38); M.fx_(fol('creak'), T_LEAN + 0.5, -22); noise(T_LEAN, T_LEAN + 1.4, 400, 2200, -25, [0.2, 1.0, 0.4], 0.3)
    clinks(T_LEAN + 0.2, T_LEAN + 1.4, 10, -23)
    # 17-22: out on deck: people shouting (low), steps, police running down the wharf, the first sirens
    M.fx_(S.whoosh(0.6, 500, 2400), 17.3, -21); M.fx_(fol('panic', dur=T_ROLL + 2.0 - 17.2), 17.2, -27)
    steps(17.6, 19.6, 4.5, -24, 'wood'); steps(T_POL - 0.6, T_POL + 3.0, 7.0, -24, 'stone')
    siren(19.8, END - 2.0, -31, 0.4); siren(21.0, END - 3.0, -33, -0.4, 0.55, 700, 1350)
    M.fx_(S.whoosh(0.7, 400, 2200), 20.3, -22); M.fx_(fol('creak'), 21.2, -21)
    # the roll: a huge groan, everything sliding, the wash as the upper decks hit the river, splashes
    groan(T_ROLL - 0.3, 3.0, -16, 55, 30); M.fx_(fol('riser', dur=1.0), T_ROLL - 0.6, -21); M.fx_(S.whoosh(1.4, 2400, 200), T_ROLL, -18)
    M.fx_(fol('boom'), T_ROLL + 1.0, -17); M.fx_(M.k('water/splash', 7), T_ROLL + 1.0, -15); M.fx_(M.k('water/splash', 11), T_ROLL + 1.3, -18, 0.4)
    noise(T_ROLL + 0.9, T_ROLL + 3.4, 150, 3000, -18, [1.0, 0.8, 0.4, 0.2], -0.2)
    for k in range(10): M.fx_(fol('splash'), T_ROLL + 1.4 + 0.22 * k, -26, float(g_.uniform(-0.7, 0.7)))
    # rescue boats coming in fast; the rescuers jump; the ambulances; the wide shot over the river
    M.fx_(fol('engines', dur=6.0, f0=120, rise=0.15), T_ROLL - 0.6, -27); M.fx_(fol('splash'), T_JUMP + 0.9, -18, 0.2); M.fx_(fol('splash'), T_JUMP + 1.0, -19, -0.2)
    M.fx_(S.whoosh(1.2, 300, 2400), 26.2, -21); noise(26.0, 31.8, 200, 3000, -27, [0.4, 1.0, 1.0, 0.6], 0.0, 0.25)
    M.fx_(fol('ship_horn', dur=1.4), 29.4, -27); M.fx_(S.whoosh(1.0, 2000, 300), 31.0, -21)
    siren(31.6, 34.2, -24, 0.2, 0.5, 650, 1300); M.fx_(M.k('rooms/door_close', 0), 32.9, -22, 0.3); steps(32.2, 33.6, 4, -25, 'stone')
    # to the tanker's bridge: a fast flight, then radio crackle and the steering alarm beeping
    M.fx_(S.whoosh(1.4, 300, 3000), 33.9, -18); noise(35.2, 36.4, 1200, 4500, -28, None, 0.0, 11.0)
    for k in range(8): tone(35.25 + 0.16 * k, 0.09, 2200 if k % 2 == 0 else 1800, 2200 if k % 2 == 0 else 1800, -24)
    # the call to action: down to the water, back into the bow wave and the drone (loops to frame one)
    M.fx_(S.whoosh(1.2, 2600, 300), 36.5, -20); M.fx_(fol('swish'), 37.8, -23)
    # fill the short dips the checker found (no quiet spots): bow rush swelling into the hit, a chair scrape, creaks, a boat pass, radio
    noise(7.3, T_HIT + 0.1, 200, 3500, -20, [0.3, 1.0, 1.3], -0.2); M.fx_(S.impact(0.4), 7.62, -22)
    noise(10.3, 11.0, 500, 3000, -22, [0.2, 1.0, 0.3], 0.3); M.fx_(fol('creak'), 10.35, -20); M.fx_(fol('thud'), 10.75, -22)
    M.fx_(fol('creak'), 21.8, -19); M.fx_(S.whoosh(0.6, 600, 2200), 21.9, -21, -0.3)
    M.fx_(S.whoosh(0.9, 400, 2600), 27.3, -20, 0.4); M.fx_(fol('splash'), 27.6, -21, -0.3); noise(27.4, 28.3, 150, 900, -22, [0.4, 1.0, 0.5])
    noise(35.8, 36.6, 1200, 4500, -22, None, 0.0, 13.0); M.fx_(fol('thud'), 35.95, -20)
    for k in range(4): tone(36.0 + 0.16 * k, 0.09, 2200 if k % 2 == 0 else 1800, 2200 if k % 2 == 0 else 1800, -22)
    M.fx_(fol('creak'), 14.3, -18); M.fx_(M.k('water/splash', 5), 14.8, -19, 0.3)
    # the breaths between lines: a punchy hit or whoosh right in each gap
    for g0, g1 in zip([v[1] for v in (M.T['voice'] if hasattr(M, 'T') else json.load(open(sys.argv[2]))['voice'])][:-1], [v[0] for v in (M.T['voice'] if hasattr(M, 'T') else json.load(open(sys.argv[2]))['voice'])][1:]):
        if g1 - g0 > 0.25: M.fx_(S.whoosh(g1 - g0 + 0.3, 500, 2600), g0 - 0.1, -15, float(g_.uniform(-0.4, 0.4))); M.fx_(S.impact(0.5), g0 + 0.05, -17)
    drone(37.2, END, -21, [0.0, 0.6, 1.0]); noise(37.4, END, 300, 4000, -24, [0.0, 0.8, 1.0], -0.3, 0.6)
elif name == 'sunz':
    # What if the Sun blinked out (first person). The Sun's rumble (same bed at both ends for the loop), the blink boom and ring;
    # a summer porch with a racing stopwatch; the ding and the power-down into an eerie night; Earth snapping off its orbit;
    # breath, wind and three glass tinks on the thermometer; frost crackle; pond ice zipping shut and lake ice singing; the dive
    # under the ice (bubbles, flow); the vent's roar and microbes' little noms; icy wind by Pluto; summer back, then into the Sun.
    from studio.sfx import foley as F
    def fol(nm, **kw): return np.asarray(F.Track.make(nm, **kw), float)
    g_ = np.random.default_rng(47)
    END = B[-1] + DUR[-1]
    def noise(t0, t1, lo, hi, db, swell=None, pan=0.0, wob=0.0):
        n = int((t1 - t0) * SR); tt = np.arange(n) / SR; x = S.norm(S.bp(g_.standard_normal(n), lo, hi))
        if wob: x = x * (0.7 + 0.3 * np.sin(2 * np.pi * wob * tt))
        env = np.ones(n) if swell is None else np.interp(tt, np.linspace(0, tt[-1] if n else 1, len(swell)), swell)
        M.fx_(x * env * M.env(n, 0.04, 0.12), t0, db, pan)
    def tone(t0, d, f0, f1, db, pan=0.0, vib=0.0):
        n = int(d * SR); tt = np.arange(n) / SR; f = f0 * (f1 / f0) ** (tt / tt[-1]) * (1 + vib * np.sin(2 * np.pi * 6 * tt))
        M.fx_(np.sin(2 * np.pi * np.cumsum(f) / SR) * M.env(n, 0.02, 0.15), t0, db, pan)
    def bird(t, db=-30, pan=0.0):
        n = int(0.16 * SR); tt = np.arange(n) / SR; f = 3200 + 1400 * np.sin(2 * np.pi * 9 * tt) + 900 * tt / tt[-1]
        M.fx_(np.sin(2 * np.pi * np.cumsum(f) / SR) * M.env(n, 0.01, 0.05), t, db, pan)
    def crackle(t0, t1, db=-27, rate=14):
        for k in range(int((t1 - t0) * rate)): M.fx_(fol('tick', hi=bool(k % 2)), t0 + k / rate + float(g_.uniform(0, 0.5 / rate)), db - float(g_.uniform(0, 6)), float(g_.uniform(-0.8, 0.8)))
    def tink(t, m, db=-24, pan=0.0): M.fx_(fol('clink', m=m), t, db, pan)
    def breath(t, db=-22):
        n = int(0.7 * SR); tt = np.arange(n) / SR; M.fx_(S.norm(S.bp(g_.standard_normal(n), 300, 2400)) * np.sin(np.pi * tt / tt[-1]) ** 1.5, t, db)
    def bubble(t, db=-25):
        n = int(0.2 * SR); tt = np.arange(n) / SR; f = 110 + 300 * tt / tt[-1]; M.fx_(np.sin(2 * np.pi * np.cumsum(f) / SR) * M.env(n, 0.005, 0.1), t, db, float(g_.uniform(-0.6, 0.6)))
    def sun_bed(t0, t1, db, swell=None): noise(t0, t1, 25, 140, db, swell, 0.0, 1.7); noise(t0, t1, 120, 700, db - 8, swell, 0.0, 0.6)
    M.music_drop = 14.0
    M.lufs = -16.0; M.fx_under = 11.0; M.air = 0.0
    M.hype_score(bpm=96, key=45, db=-18, anchor=B[1], plan=[
        (0.0, B[1], 'build'), (B[1], B[2], 'light'), (B[2], B[4], 'full'), (B[4], B[6], 'light'), (B[6], B[8], 'full'),
        (B[8], B[9], 'light'), (B[9], B[10], 'full'), (B[10], END, 'build')])
    # 0 the Sun: rumble already rolling (same as the tail), throbs, the suck-in, the blink boom and the ring past the camera
    sun_bed(0.0, 1.45, -19, [1.0, 1.0, 1.1, 0.4]); crackle(0.0, 1.35, -29, 12)
    for k, t in enumerate((0.3, 0.7, 1.0)): M.fx_(S.impact(0.5), t, -24 + 2 * k)
    M.fx_(S.whoosh(0.35, 300, 2200), 1.08, -21); M.fx_(S.impact(1.3), 1.40, -14); M.fx_(fol('boom'), 1.40, -18)
    M.fx_(S.bell(98, 1.2, dec=0.5), 1.42, -26); M.fx_(S.whoosh(0.8, 2600, 300), 1.45, -19, -0.5); noise(1.5, B[1], 3000, 9000, -31, [1.0, 0.1])
    # 1 the porch: birds, breeze, the stopwatch racing, a riser into the blackout
    noise(B[1], B[2] + 0.3, 200, 2500, -32, None, 0.2, 0.4)
    for k in range(int(DUR[1] / 0.38)): bird(B[1] + 0.1 + 0.38 * k + float(g_.uniform(0, 0.15)), -31 - float(g_.uniform(0, 4)), float(g_.uniform(-0.7, 0.7)))
    t = B[1] + 0.05; k = 0
    while t < 5.42: M.fx_(fol('tick', hi=bool(k % 2)), t, -22, 0.15); t += 0.125 * (1 - 0.35 * (t - B[1]) / (5.42 - B[1])); k += 1
    M.fx_(S.whoosh(0.5, 900, 2400), 3.2, -28, 0.4); M.fx_(S.whoosh(0.5, 900, 2400), 4.4, -28, -0.4); tone(4.9, 0.5, 300, 900, -27)
    # 2 lights out: the ding, the power-down thunk, an eerie night drone, switch clicks, the Moon's power-off tone
    M.fx_(S.bell(96, 0.9, dec=0.3), 5.44, -19); M.fx_(fol('thud'), 5.66, -16); tone(5.62, 0.5, 220, 55, -20)
    noise(5.66, B[3] + 0.2, 40, 400, -24, [0.6, 1.0, 1.0], 0.0, 0.3); tone(5.7, B[3] - 5.6, 110, 104, -30, 0.0, 0.01)
    for t in (5.9, 6.0, 6.1, 6.3, 6.5): M.fx_(fol('tick', hi=True), t, -21, float(g_.uniform(-0.5, 0.5)))
    noise(6.0, B[3], 100, 160, -32); M.fx_(S.whoosh(0.4, 600, 1800), 6.0, -25); tone(6.58, 0.6, 700, 180, -24)
    # 3 orbit: space hum, the Earth's pass, the snap, the straight whoosh, faint radio crackle
    noise(B[3], B[4], 30, 200, -24, [0.7, 1.0, 0.8], 0.0, 0.3); M.fx_(S.whoosh(0.8, 400, 1600), 7.4, -23, -0.4)
    M.fx_(fol('clink', m=88), 8.26, -20); M.fx_(S.impact(0.6), 8.26, -21); M.fx_(S.whoosh(1.3, 300, 2400), 8.3, -20, 0.3)
    noise(8.5, 9.8, 1200, 4000, -34, None, 0.0, 9.0); M.fx_(S.whoosh(0.3, 1500, 3000), 9.7, -26)
    # 4 the thermometer: cold wind, breaths, three glass tinks stepping down, a porch creak and a gust
    noise(B[4], B[6], 80, 900, -26, [0.5, 1.0, 0.8, 1.0], 0.0, 0.4); noise(B[4], B[5], 100, 150, -33)
    breath(10.12); breath(11.2, -23); tink(10.44, 98); tink(10.93, 93); tink(11.43, 88)
    M.fx_(fol('creak'), 11.6, -26); noise(11.85, 12.3, 300, 2500, -24, [0.2, 1.0, 0.3])
    # 5 day three: frost crackle spreading, jacket rustle, breaths, ice tinkles, a branch creak
    noise(12.1, 12.6, 1500, 6000, -26, [0.3, 1.0, 0.2]); crackle(12.2, 14.2, -25, 18); M.fx_(fol('ice_crack'), 12.6, -25, -0.3)
    breath(12.39); breath(13.59, -23)
    for k in range(9): tink(12.3 + 0.25 * k + float(g_.uniform(0, 0.1)), int(g_.choice([98, 100, 103, 105])), -33, float(g_.uniform(-0.8, 0.8)))
    M.fx_(fol('creak'), 13.0, -28, 0.5); M.fx_(S.whoosh(0.3, 1500, 3000), 14.4, -26)
    # 6 ponds and lakes: ice racing shut and the clack, the look up, lake ice singing, the rising rush into the dive
    noise(B[6], B[7], 80, 900, -28, None, 0.0, 0.5); crackle(14.68, 15.6, -22, 30); M.fx_(fol('ice_crack'), 15.63, -18)
    M.fx_(S.whoosh(0.5, 600, 1800), 15.6, -25)
    for t, f0 in ((15.7, 1800), (16.0, 1400), (16.25, 2000)): tone(t, 0.35, f0, f0 * 0.3, -27, float(g_.uniform(-0.5, 0.5)))
    M.fx_(S.whoosh(0.45, 300, 3000), 16.3, -19)
    # 7 under the ice: crunch through and splash, the underwater bed, bubbles, fish swishes, a creak above, the rush down
    M.fx_(fol('ice_crack'), 16.71, -18); M.fx_(fol('splash'), 16.75, -20); noise(B[7], B[8] + 0.2, 30, 500, -22, [0.8, 1.0, 0.9], 0.0, 0.25)
    for k in range(int(DUR[7] / 0.22)): bubble(B[7] + 0.1 + 0.22 * k + float(g_.uniform(0, 0.1)))
    M.fx_(S.whoosh(0.5, 400, 1400), 17.0, -24); M.fx_(S.whoosh(0.3, 800, 2000), 17.6, -28, 0.5); M.fx_(S.whoosh(0.3, 800, 2000), 18.6, -28, -0.5)
    M.fx_(fol('creak'), 18.4, -29); M.fx_(S.whoosh(0.4, 300, 2800), 19.05, -19)
    # 8 the vent: deep thump and roar, smoke swells, a hit on the label, the punch to the microbes and their noms
    M.fx_(S.impact(1.0), B[8], -19); noise(B[8], B[9], 25, 220, -20, [0.7, 1.0, 0.8, 1.0], 0.0, 0.8); noise(B[8], B[9], 1500, 5500, -31)
    noise(19.6, 20.4, 60, 600, -24, [0.2, 1.0, 0.3]); noise(20.4, 21.2, 60, 600, -24, [0.2, 1.0, 0.3]); M.fx_(S.impact(0.7), 20.57, -22)
    M.fx_(S.whoosh(0.3, 600, 2200), 21.15, -21); bubble(21.22, -20)
    for k in range(int((B[9] - 21.3) * 5)):
        n = int(0.06 * SR); tt = np.arange(n) / SR; f = float(g_.uniform(500, 900)) * (1 - 0.4 * tt / tt[-1])
        M.fx_(np.sin(2 * np.pi * np.cumsum(f) / SR) * M.env(n, 0.003, 0.03), 21.3 + k / 5 + float(g_.uniform(0, 0.08)), -27, float(g_.uniform(-0.7, 0.7)))
    M.fx_(S.whoosh(0.3, 1500, 3000), 22.8, -26)
    # 9 Pluto: icy space wind, Earth drifting in, frost crackle, the readout ticking down, a crunch at -400, a shimmer
    noise(B[9], B[10], 200, 2600, -26, [0.6, 1.0, 0.8], 0.3, 0.3); noise(B[9], B[10], 30, 150, -27); M.fx_(S.whoosh(1.5, 900, 200), 23.0, -22, -0.3)
    crackle(23.5, 25.0, -28, 10); [M.fx_(fol('tick', hi=bool(k % 2)), 23.66 + 0.1 * k, -27) for k in range(21)]
    M.fx_(fol('ice_crack'), 25.82, -20); M.fx_(S.bell(100, 1.0, dec=0.4), 24.2, -27); M.fx_(S.whoosh(0.3, 1500, 3000), 26.4, -26)
    # 10 summer again: the warm swell and birds, a rustle, the subscribe pop, then the zoom into the Sun and its rumble (into frame one)
    M.fx_(S.whoosh(0.6, 300, 2200), B[10], -20); noise(B[10], 30.6, 200, 2500, -31, [0.4, 1.0, 1.0], 0.2, 0.4)
    for k in range(int((30.55 - B[10]) / 0.4)): bird(B[10] + 0.1 + 0.4 * k + float(g_.uniform(0, 0.15)), -31 - float(g_.uniform(0, 4)), float(g_.uniform(-0.7, 0.7)))
    noise(26.9, 27.7, 1500, 6000, -28, [0.3, 1.0, 0.2]); tone(27.5, 1.0, 330, 392, -30)
    M.fx_(fol('clink', m=96), 28.78, -24); M.fx_(fol('tick', hi=True), 29.4, -21)
    M.fx_(S.whoosh(0.6, 300, 2600), 30.5, -19); noise(30.55, 31.15, 40, 900, -21, [0.2, 1.0])
    sun_bed(31.1, END, -19, [0.6, 1.0])

# ---- house sounds ----
def chime(t, db=-10):
    M.fx_(S.bell(84, 1.4, dec=0.6), t, db, -0.15)
    M.fx_(S.bell(91, 1.8, dec=0.8), t + 0.13, db + 1, 0.15)


def fold(t):
    n = int(0.42 * SR); tt = np.arange(n) / SR
    x = S.bp(np.random.default_rng(int(t * 100)).standard_normal(n), 1800, 7000)
    crk = (np.random.default_rng(int(t * 100) + 1).random(n) < 0.004).astype(float)
    crk = np.convolve(crk, np.exp(-np.arange(200) / 30.0))[:n]
    env_ = np.exp(-((tt - 0.16) / 0.12) ** 2)
    M.fx_(S.norm(x * (0.4 + crk)) * env_, t - 0.02, -19, 0.3)
    M.fx_(S.whoosh(0.4, 500, 1800), t, -24, -0.3)


import kit as _kit


try:
    _DIVE = getattr(__import__(name), 'DIVE', {})          # the Short's dive cuts, for the hybrid style
except Exception:
    _DIVE = {}


def cut_sound(t, i=0):
    """The sound of a cut, matched to the house cut style (kit.CUT)."""
    style = _kit.CUT if _kit.CUT != 'hybrid' else ('dive' if i in _DIVE else 'punch')
    if style == 'punch':                       # a tight whoosh into a soft low hit
        M.fx_(S.whoosh(0.16, 700, 3000), t - 0.14, -21)
        M.fx_(S.pop_note(38, 0.18), t, -21)
    elif style == 'dive':                         # rising rush into the point, air on the landing
        M.fx_(S.whoosh(0.32, 250, 3600), t - 0.22, -18)
        M.fx_(S.pop_note(36, 0.22), t + 0.01, -22)
    elif style == 'whip':
        M.fx_(S.whoosh(0.24, 3200, 400), t - 0.12, -19)
    else:
        fold(t)


for i in (range(1, len(B)) if name not in ('flan3d', 'celeste3d', 'tacoma3d', 'citicorp3d', 'vasa3d', 'kraken3d', 'atlas3d', 'mo3d', 'dam3d', 'tama3d', 'gem3d') else []):
    if name not in ('boat', 'glass', 'fork', 'egg', 'grape', 'fryer3d', 'pyr3d', 'rome3d', 'emu3d', 'peig3d', 'halifax3d', 'whale3d', 'maiden3d'): cut_sound(B[i], i)            # one-shot Shorts have no cuts
    k = 1
    while k * 3.5 < DUR[i] - 0.4:
        M.fx_(S.whoosh(0.18, 900, 2600), B[i] + k * 3.5 - 0.06, -24)
        k += 1

rt = B[reveal] + DUR[reveal] * 0.6
if name not in ('flan3d', 'celeste3d', 'tacoma3d', 'citicorp3d', 'vasa3d', 'kraken3d', 'atlas3d', 'mo3d', 'dam3d', 'tama3d', 'gem3d'): chime(rt, -19)                                    # brand chime, kept under the voice
(M.shape if name not in ('flan3d', 'celeste3d', 'tacoma3d', 'citicorp3d', 'vasa3d', 'kraken3d', 'atlas3d', 'mo3d', 'dam3d', 'tama3d', 'gem3d') else (lambda *a: None))(rt - 0.4, rt + 0.1, -4, 0.2)              # small dip before the reveal; the bed stays steady otherwise
M.finish(sys.argv[3], sys.argv[4])
print('ok', name)

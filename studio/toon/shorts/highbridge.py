#!/usr/bin/env python3
"""The world's highest bridge (Huajiang Grand Canyon Bridge, Guizhou, China). Dec 13 2026: IShowSpeed's 'JUMPING OFF THE TALLEST
BRIDGE IN THE WORLD!' was #4 on shortstrends.com's US list (#1-#2 were nursery songs); the bridge itself is the story.
Hyped look (owner, Nov 21): vivid colour, flash + punch + confetti on the big hits.
Opens on a bungee jumper already falling off the deck, a seconds counter running. Then: ~2,050 ft above the river; the Empire
State Building fits under with ~600 ft to spare; nearly 9x the Golden Gate; crossing took ~2 hours, now ~2 minutes; built in a
little over 3 years where 5-10 is normal; glass elevator to a cafe, glass floors; 3 million+ visitors in under a year; payoff: a
bridge built to save two hours of driving became a place people drive hours to jump off.
Facts: Smithsonian (opened Sep 28 2025 after 3+ years; ~2,050 ft above the Beipan River; two hours to two minutes (CCTV); Empire
State fits under with ~600 ft to spare; glass elevator to a cafe atop a tower). KSL/AP (625 m / 2,051 ft; a bungee jumper fell
for seven seconds; glass observation platforms; ~3.3 million visitors from opening through Aug 2026). Time Out (625 m vs Millau
343 m; cafe, glass walkway, bungee; academic via the Telegraph: similar projects typically take 5-10 years). Euronews (nearly 9
times higher than the Golden Gate)."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from body import *          # noqa: F401,F403
from cullcity import hype

ROCK = ramp('#c87a4a', '#8a4a2a', '#e8a070')
ROCK2 = ramp('#a85a3a', '#6a3a1a', '#d08a5a')
GREEN = ramp('#3ac86a', '#1a8a4a', '#8af0a8')
RIVER = ramp('#2ad8c8', '#0a8a9a', '#a0fff0')
TOWER = ramp('#e8e8f0', '#a8acb8', '#ffffff')
DECK = ramp('#ff5a3a', '#c02a1a', '#ff9a7a')
CABLE = ramp('#3a3a4a', '#1a1a24', '#6a6a7a')
GOLD = ramp('#ff5a3a', '#c02a1a', '#ff9a7a')
GLASS = ramp('#c8f0ff', '#7ac8e8', '#ffffff')
SKY = ramp('#8a8aa0', '#5a5a70', '#c0c0d0')
CAR = ramp('#ffd21a', '#d0a010', '#fff080')


def W2(cv, sx, sy):
    return cv.cx + sx / cv.zoom, cv.cy + sy / cv.zoom


def slabel(cv, txt, sx, sy, size, col, a=1.0):
    x, y = W2(cv, sx, sy); label(cv, txt, x, y, size / cv.zoom, col, a=a)


def sbadge(cv, txt, sy, col):
    x, y = W2(cv, 0, sy); badge(cv, txt, y=y, col=col, x=x)


def canyon(cv, top, bot, gap=360, T=0.0):
    """two cliff walls from y=top down to the river at y=bot"""
    for sd in (-1, 1):
        pts = [(sd * 900, top - 40), (sd * (gap + 60), top), (sd * (gap - 10), top + (bot - top) * 0.3),
               (sd * (gap + 40), top + (bot - top) * 0.55), (sd * (gap - 40), top + (bot - top) * 0.8), (sd * 110, bot), (sd * 900, bot + 200)]
        cv.shape(poly(pts), pbox(pts, 6), ROCK, ow=5)
        for j in range(4):                                                    # rock ledges
            y = top + (bot - top) * (0.15 + j * 0.2)
            line(cv, [(sd * (gap + 30), y), (sd * 800, y + 30)], 8, ROCK2, a=0.7)
        cv.shape(poly([(sd * 900, top - 60), (sd * (gap + 50), top - 10), (sd * (gap + 70), top + 30), (sd * 900, top + 20)]),
                 (min(sd * 900, sd * (gap + 50)) - 10, top - 70, max(sd * 900, sd * (gap + 70)) + 10, top + 40), GREEN, ow=4)
    pts = [(-140, bot + 10)] + [(x, bot - 6 + 6 * np.sin(x / 30 + T * 3)) for x in np.linspace(-130, 130, 12)] + [(140, bot + 10), (140, bot + 60), (-140, bot + 60)]
    cv.shape(poly(pts), pbox(pts, 4), RIVER, ow=3)


def bridge(cv, y, x0=-380, x1=380, th=380, s=1.0, deck_col=DECK, span=None, a=1.0):
    """a suspension bridge: deck at y, towers at x0/x1 rising th above the deck"""
    xs = np.linspace(-900, 900, 80)
    for x in (x0, x1):                                                        # towers
        for o in (-30, 30):
            line(cv, [(x + o * s, y + 60 * s), (x + o * 0.6 * s, y - th)], 26 * s, TOWER, ow=4, a=a)
        line(cv, [(x - 30 * s, y - th * 0.55), (x + 30 * s, y - th * 0.55)], 16 * s, TOWER, ow=3, a=a)
        line(cv, [(x - 22 * s, y - th + 20), (x + 22 * s, y - th + 20)], 16 * s, TOWER, ow=3, a=a)
    mid = (x0 + x1) / 2; half = (x1 - x0) / 2
    cab = [(x, y - th + 10 + (th - 40) * (1 - ((x - mid) / half) ** 2)) for x in np.linspace(x0, x1, 40)]
    for x, cy in cab[2:-2:2]:                                                 # hangers
        line(cv, [(x, cy), (x, y)], 3 * s, CABLE, a=0.8 * a)
    line(cv, cab, 9 * s, CABLE, ow=2, a=a)
    line(cv, [(x0, y - th + 10), (-900, y + 40)], 9 * s, CABLE, ow=2, a=a)
    line(cv, [(x1, y - th + 10), (900, y + 40)], 9 * s, CABLE, ow=2, a=a)
    lo, hi = (-900, 900) if span is None else span
    box(cv, (lo + hi) / 2, y + 16 * s, (hi - lo) / 2, 22 * s, deck_col, r=6, ow=4, alpha=a)
    for x in np.arange(lo + 30, hi, 60):                                      # truss
        line(cv, [(x, y + 2), (x + 30, y + 34 * s)], 4 * s, CABLE, a=0.6 * a)


def jumper(cv, x, y, s, T, flip=True):
    ang = T * 4 if flip else 0.0
    c, sn = np.cos(ang), np.sin(ang)

    def R(lx, ly):
        return (x + (lx * c - ly * sn) * s, y + (lx * sn + ly * c) * s)
    for sd in (-1, 1):
        line(cv, [R(0, 10), R(sd * 50, -40), R(sd * 70, -90)], 12 * s, ramp('#f0b48a'), ow=3)
        line(cv, [R(0, 50), R(sd * 30, 110)], 14 * s, ramp('#2a4aff'), ow=3)
    body = [R(-22, -10), R(22, -10), R(18, 60), R(-18, 60)]
    cv.shape(poly(body), pbox(body, 4), ramp('#ffd21a'), ow=3)
    hx, hy = R(0, -40); disc(cv, hx, hy, 24 * s, ramp('#f0b48a'), ow=3)
    hh = R(0, -52); disc(cv, hh[0], hh[1], 18 * s, ramp('#ff3a5a'), ow=0, shadow=0)


def car(cv, x, y, s=1.0, col=CAR, d=1):
    box(cv, x, y - 26 * s, 70 * s, 22 * s, col, r=14 * s, ow=4)
    box(cv, x - 6 * s * d, y - 56 * s, 40 * s, 18 * s, col, r=12 * s, ow=4)
    box(cv, x - 6 * s * d, y - 56 * s, 32 * s, 11 * s, GLASS, r=8 * s, ow=0, shadow=0)
    for wx in (-42, 42):
        disc(cv, x + wx * s, y - 4 * s, 16 * s, CABLE, ow=3)


def clock(cv, x, y, r, frac, col=(255, 255, 255)):
    disc(cv, x, y, r, ramp('#ffffff', '#e0e0e8', '#ffffff'), ow=6)
    for j in range(12):
        a = j / 12 * 2 * np.pi
        line(cv, [(x + 0.78 * r * np.cos(a), y + 0.78 * r * np.sin(a)), (x + 0.9 * r * np.cos(a), y + 0.9 * r * np.sin(a))], 5, CABLE)
    a = frac * 2 * np.pi - np.pi / 2
    line(cv, [(x, y), (x + 0.7 * r * np.cos(a), y + 0.7 * r * np.sin(a))], 12, ramp('#ff3a3a'), ow=2)
    a2 = frac / 12 * 2 * np.pi - np.pi / 2
    line(cv, [(x, y), (x + 0.45 * r * np.cos(a2), y + 0.45 * r * np.sin(a2))], 14, CABLE, ow=2)
    disc(cv, x, y, 12, CABLE, ow=0, shadow=0)


def mist(cv, T, y0, n=6, a=0.5):
    for j in range(n):
        x = -700 + ((T * 30 + j * 260) % 1400)
        cv.shape(ellipse(x, y0 + 40 * (j % 3), 220, 50), (x - 230, y0 - 60, x + 230, y0 + 160), ramp('#ffffff'), ow=0, alpha=a)


def skyscraper(cv, x, ybase, h, s=1.0):
    """a generic stepped art-deco skyscraper standing on ybase, h tall"""
    tiers = [(0.0, 0.62, 120), (0.62, 0.8, 84), (0.8, 0.9, 54), (0.9, 0.96, 30)]
    for a, b, w in tiers:
        y0, y1 = ybase - h * a, ybase - h * b
        box(cv, x, (y0 + y1) / 2, w * s, (y0 - y1) / 2, ramp('#d8d0c0', '#a89c88', '#f4ecdc'), r=4, ow=4)
        for k in range(int((y0 - y1) / 28)):
            line(cv, [(x - w * s * 0.8, y1 + 14 + k * 28), (x + w * s * 0.8, y1 + 14 + k * 28)], 4, ramp('#5a6a8a'), a=0.6)
    line(cv, [(x, ybase - h * 0.96), (x, ybase - h)], 8 * s, CABLE)


def redbridge(cv, x, y, w, s=1.0):
    """a small generic red suspension bridge icon"""
    for tx in (x - w * 0.3, x + w * 0.3):
        line(cv, [(tx, y + 10), (tx, y - 80 * s)], 14 * s, DECK, ow=3)
    cab = [(xx, y - 74 * s + 70 * s * (1 - ((xx - x) / (w * 0.3)) ** 2)) for xx in np.linspace(x - w * 0.3, x + w * 0.3, 14)]
    line(cv, cab, 5 * s, DECK)
    box(cv, x, y + 4, w / 2, 9 * s, DECK, r=4, ow=3)


# ---------------------------------------------------------------- beats
def b0_jump(lt, dur, T):
    """Frame one: a jumper already falling from the deck into the canyon, the clock running. Runs on lt only."""
    cv = Canvas(0, 0, 1.0)
    cv.background('#3aa8ff', '#c8ecff', vignette=0.25)
    canyon(cv, -400, 860, 330, lt)
    mist(cv, lt, 250, a=0.35)
    bridge(cv, -440, -400, 400, 260)
    t = lt + 2.2                                                              # seconds since the jump
    s = float(np.clip(t / 7.0, 0, 1))
    y = -400 + 1080 * (s ** 1.6)
    x = 40 + 30 * np.sin(t * 0.8)
    cord = [(40, -420)] + [(40 + (x - 40) * u + 26 * np.sin(u * 9 + lt * 3) * (1 - u) * (1 - s), -420 + (y - 30 + 540) * u) for u in np.linspace(0, 1, 16)][1:]
    line(cv, cord, 6, ramp('#ff3a8a'), ow=2)
    jumper(cv, x, y, 1.3, lt)
    for j in range(4):                                                        # wind streaks past the jumper
        line(cv, [(x - 60 + j * 40, y + 120), (x - 60 + j * 40, y + 260)], 5, flat(hexc('#ffffff')), a=0.6)
    box(cv, 330, -300, 120, 70, ramp('#1a1a28'), r=24, ow=5)
    label(cv, '%.1f s' % max(t, 0.0), 330, -300, 84, (255, 236, 80), stroke=0)
    hook_text(cv, '7 SECONDS', lt, y=-800, size=150, color=(255, 255, 255), pop_t=-10.0)
    return cv


def b1_height(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#ff8a3a', '#ffe08a', vignette=0.25)
    canyon(cv, -400, 860, 330, T)
    mist(cv, T, 200, a=0.4)
    bridge(cv, -440, -400, 400, 260)
    k = ease(np.clip(lt / (dur * 0.6), 0, 1))
    yb = -420 + (840 - (-420)) * k                                            # measuring arrow growing down to the river
    line(cv, [(-260, -420), (-260, yb)], 18, ramp('#ffffff'), ow=4)
    pts = [(-300, yb - 40), (-220, yb - 40), (-260, yb + 10)]
    cv.shape(poly(pts), pbox(pts, 4), ramp('#ffffff'), ow=4)
    n = int(2050 * k)
    label(cv, '{:,} FT'.format(n), 150, 160, 120, (255, 255, 255))
    hook_text(cv, 'HIGHEST BRIDGE', lt, y=-800, size=120, color=(255, 236, 80), pop_t=0.1)
    return cv


def b2_empire(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#5a3aff', '#c8a8ff', vignette=0.25)
    canyon(cv, -400, 860, 330, T)
    bridge(cv, -440, -400, 400, 260)
    k = ease(np.clip((lt - 0.2) / (dur * 0.45), 0, 1))
    skyscraper(cv, -600 + 600 * k, 860, 1060, 1.0)                              # 1,454 ft vs 2,050 ft: ~71%
    if k > 0.95:
        line(cv, [(170, -420), (170, -200)], 12, ramp('#ffd21a'), ow=3)
        for yy in (-420, -200):
            line(cv, [(130, yy), (210, yy)], 12, ramp('#ffd21a'), ow=3)
        label(cv, '600 FT', 350, -370, 90, (255, 236, 80))
        hook_text(cv, 'SPARE ROOM', lt, y=-800, size=140, color=(255, 255, 255), pop_t=dur * 0.6)
    return cv


def b3_golden(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#ff3a8a', '#ffd06a', vignette=0.25)
    n = 1 + int(np.clip(lt / (dur * 0.7), 0, 1) * 8)
    for j in range(n):                                                        # 9 small red bridges stacking up
        redbridge(cv, -150, 760 - j * 150, 360, 1.0)
    label(cv, 'x%d' % n, 300, 760 - (n - 1) * 150, 140, (255, 255, 255))
    if n == 9:
        hook_text(cv, '9X HIGHER', lt, y=-800, size=150, color=(255, 255, 255), pop_t=dur * 0.72)
    return cv


ROAD = [(-560, -620), (-420, -560), (-470, -300), (-300, -160), (-400, 120), (-200, 300), (-120, 640), (0, 700), (120, 640),
        (200, 300), (400, 120), (300, -160), (470, -300), (420, -560), (560, -620)]


def road_at(u):
    P = np.array(ROAD, float); seg = np.hypot(*np.diff(P, axis=0).T); c = np.concatenate([[0], np.cumsum(seg)])
    d = u * c[-1]; i = min(int(np.searchsorted(c, d, side='right') - 1), len(P) - 2)
    v = (d - c[i]) / seg[i]
    return P[i] + (P[i + 1] - P[i]) * v


def b4_before(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#3aa8ff', '#c8ecff', vignette=0.25)
    canyon(cv, -580, 860, 330, T)
    line(cv, ROAD, 40, ramp('#5a5a68'), ow=4)
    line(cv, ROAD, 4, ramp('#ffd21a'), a=0.7)
    u = float(np.clip(lt / dur, 0, 1))
    x, y = road_at(0.05 + 0.6 * u)
    car(cv, x, y, 0.8)
    clock(cv, 260, -330, 120, lt * 0.9)
    label(cv, '2 HOURS', 260, -150, 80, (255, 255, 255))
    hook_text(cv, 'THE LONG WAY', lt, y=-800, size=130, color=(255, 236, 80), pop_t=0.1)
    return cv


def b5_now(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#2ad88a', '#c8ffe0', vignette=0.25)
    canyon(cv, -400, 860, 330, T)
    bridge(cv, -440, -400, 400, 260)
    k = float(np.clip(lt / dur, 0, 1))
    x = -600 + 1300 * k
    car(cv, x, -426, 0.9)
    for j in range(4):
        line(cv, [(x - 100, -580 + j * 12), (x - 280, -580 + j * 12)], 5, flat(hexc('#ffffff')), a=0.7)
    label(cv, '2 MIN', 0, -200, 160, (255, 255, 255))
    return cv


def b6_build(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#ffb03a', '#ff5a6a', vignette=0.25)
    canyon(cv, -400, 860, 330, T)
    k = ease(np.clip(lt / (dur * 0.55), 0, 1))
    half = 900 * k                                                            # the deck growing out from both sides
    bridge(cv, -440, -400, 400, 260, span=(-900, -900 + half))
    box(cv, (900 + 900 - half) / 2, -424, half / 2, 22, DECK, r=6, ow=4)
    if k < 1:
        for sd in (-1, 1):
            xe = sd * (900 - half)
            line(cv, [(xe, -580), (xe, -440)], 4, CABLE)
            box(cv, xe, -440, 40, 16, ramp('#ffd21a'), r=4, ow=3)
    yrs = 1 + int(np.clip(lt / (dur * 0.5), 0, 1) * 2)
    box(cv, 0, 20, 230, 90, ramp('#1a1a28'), r=30, ow=5)
    label(cv, '%d YEARS' % yrs, 0, 20, 100, (154, 255, 190), stroke=0)
    if lt > dur * 0.55:
        label(cv, 'NORMAL: 5-10', 0, 190, 80, (255, 220, 210))
        hook_text(cv, 'SUPER FAST', lt, y=-800, size=140, color=(255, 255, 255), pop_t=dur * 0.55)
    return cv


def b7_lift(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#7a3aff', '#ff7ad0', vignette=0.25)
    for o in (-70, 70):                                                       # one tower, close up
        line(cv, [(o, 960), (o * 0.7, -440)], 60, TOWER, ow=5)
    for yy in (-200, 300, 700):
        line(cv, [(-80, yy), (80, yy)], 30, TOWER, ow=4)
    box(cv, 0, -640, 220, 90, ramp('#ffe8d0', '#e0c0a0', '#ffffff'), r=30, ow=6)   # the cafe on top
    label(cv, 'CAFE', 0, -660, 80, (140, 70, 30), stroke=0)
    disc(cv, 160, -640, 34, ramp('#ffffff'), ow=3); line(cv, [(194, -650), (214, -630)], 8, CABLE)
    k = ease(np.clip(lt / (dur * 0.8), 0, 1))
    y = 760 - 1280 * k
    box(cv, 190, y, 70, 100, GLASS, r=16, ow=5, alpha=0.85)                    # the glass elevator
    guy(cv, 190, y + 90, 0.22, face='happy', arms=((12, 0), (12, 0)))
    line(cv, [(190, -440), (190, y - 100)], 4, CABLE)
    hook_text(cv, 'GLASS ELEVATOR', lt, y=-800, size=110, color=(255, 255, 255), pop_t=0.1)
    return cv


def b8_floor(lt, dur, T):
    sx_, sy_ = 4 * np.sin(T * 19), 4 * np.sin(T * 23)
    cv = Canvas(sx_, sy_, 1.0)
    cv.background('#1a6a3a', '#0a2a1a', vignette=0.3)
    for j in range(5):                                                        # looking straight down: tiny river and cliffs far below
        r = 600 - j * 110
        cv.shape(ellipse(0, 300, r, r * 0.5), (-r, 300 - r, r, 300 + r), [ROCK2, ROCK, ROCK2, GREEN, ROCK][j], ow=3, alpha=0.9)
    line(cv, [(-300, 520), (-60, 330), (40, 260), (300, 60)], 30, RIVER, ow=3)
    mist(cv, T, 100, a=0.3)
    box(cv, 0, 300, 540, 600, GLASS, r=0, ow=8, alpha=0.18)                   # the glass floor
    for x in (-270, 0, 270):
        line(cv, [(x, -300), (x, 900)], 6, ramp('#ffffff'), a=0.5)
    for sd in (-1, 1):                                                        # two sneakers at the bottom of the shot
        box(cv, sd * 110, 760, 60, 120, ramp('#ff3a5a'), r=50, ow=5)
        box(cv, sd * 110, 860, 62, 26, ramp('#ffffff'), r=20, ow=4)
    hook_text(cv, 'LOOK DOWN', lt, y=-800, size=150, color=(255, 236, 80), pop_t=0.1)
    return cv


def b9_crowd(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#2ab8ff', '#c8f4ff', vignette=0.2)
    k = ease(np.clip(lt / (dur * 0.7), 0, 1))
    n = int(3000000 * k)
    for j in range(int(40 * k)):                                              # little crowd filling the deck
        x = -500 + (j % 10) * 110; y = 300 + (j // 10) * 130
        b = -abs(np.sin(T * 6 + j)) * 10
        disc(cv, x, y - 60 + b, 28, ramp('#f0b48a'), ow=3)
        box(cv, x, y + b, 30, 40, ramp(['#ff5a8a', '#ffd21a', '#2ad8a8', '#6ab0ff'][j % 4]), r=20, ow=3)
    label(cv, '{:,}+'.format(n), 0, -300, 150, (255, 255, 255))
    label(cv, 'VISITORS', 0, -140, 90, (255, 236, 80))
    return cv


def b10_irony(lt, dur, T):
    cv = Canvas(0, 0, 1.0 + 0.04 * ease(np.clip(lt / dur, 0, 1)))
    cv.background('#ff3a5a', '#7a1aff', vignette=0.25)
    canyon(cv, -400, 860, 330, T)
    bridge(cv, -440, -400, 400, 260)
    k = float(np.clip(lt / (dur * 0.45), 0, 1))
    if k < 1:
        car(cv, -600 + 640 * k, -426, 0.9)
        label(cv, 'SAVE 2 HRS', 0, -200, 110, (255, 255, 255))
    else:
        car(cv, 40, -426, 0.9)
        u = float(np.clip((lt - dur * 0.45) / (dur * 0.55), 0, 1))
        jumper(cv, 160 + 40 * u, -440 + 900 * u ** 1.6, 1.1, T)
        line(cv, [(150, -440), (160 + 40 * u, -440 + 900 * u ** 1.6 - 40)], 5, ramp('#ff3a8a'))
        label(cv, 'JUST TO JUMP', 0, -200, 110, (255, 236, 80))
        hook_text(cv, 'WORTH IT', lt, y=-800, size=160, color=(255, 255, 255), pop_t=dur * 0.45)
    return cv


BEATS = [hype(b0_jump, (0.5,), speed=True), hype(b1_height, (-0.6,)), hype(b2_empire, (-0.6,)), hype(b3_golden, (-0.72,)),
         hype(b4_before, (0.1,)), hype(b5_now, (0.05,), speed=True), hype(b6_build, (-0.55,)), hype(b7_lift, (-0.8,)),
         hype(b8_floor, (0.1,)), hype(b9_crowd, (-0.7,)), hype(b10_irony, (-0.45,))]

if __name__ == '__main__':
    run(BEATS)

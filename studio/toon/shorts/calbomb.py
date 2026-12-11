#!/usr/bin/env python3
"""Where food calories come from: the bomb calorimeter, Atwater's copper room, the 4-4-9 rule, and why labels are a guess
(Dec 11 2026: 'It's my calories!' was #4 on clip-short.com's most-viewed US Shorts; #1 was already made as babycalm).
Hyped look (owner, Nov 21): vivid colour, flash + punch + confetti on the big hits.
Opens on food already bursting into flame inside a steel bomb under water, the thermometer climbing.
Facts: IEEE Spectrum 'How counting calories became a science' (Atwater, Wesleyan; 1887 definition: heat to raise a kilogram of
water one degree C; bomb calorimeter: sample in a steel bomb in water, lit by electric current, water temperature recorded;
butter 3,691 vs turnips 139 Calories per pound; respiration calorimeter: copper box 6 x 4 x 7 ft, subjects inside up to 12 days,
oxygen, CO2 and heat measured). USDA ARS AgResearch (Sep 2013): Atwater factors 4 / 4 / 9 per gram; almonds labelled 168 per
ounce, measured 129, the gap lost as undigested food in stools. Live Science: labels on packaged food mostly come from the
Atwater system. Cleveland Clinic: FDA lets label calories vary by as much as 20%."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from body import *          # noqa: F401,F403
from cullcity import hype

STEEL = ramp('#c8ccd8', '#7a8090', '#ffffff')
WATER = ramp('#4ab0ff', '#1a6ad0', '#a8e0ff')
COPPER = ramp('#e8925a', '#a85a2a', '#ffc090')
BUTTER = ramp('#ffe070', '#e0b030', '#fff4b0')
TURNIP = ramp('#f4e8ff', '#c8a8e0', '#ffffff')
TURNTOP = ramp('#b060d0', '#7a3a9a', '#e0a0ff')
ALMOND = ramp('#c8865a', '#8a5030', '#e8b48a')
FLAME = ramp('#ffb020', '#ff5a1a', '#fff080')
GLASS = ramp('#e8f4ff', '#a8c8e0', '#ffffff')
REDC = ramp('#ff4a4a', '#c02020', '#ff9a9a')
LEAF = ramp('#3ac86a', '#1a8a4a', '#8af0a8')


def W2(cv, sx, sy):
    return cv.cx + sx / cv.zoom, cv.cy + sy / cv.zoom


def slabel(cv, txt, sx, sy, size, col, a=1.0):
    x, y = W2(cv, sx, sy); label(cv, txt, x, y, size / cv.zoom, col, a=a)


def sbadge(cv, txt, sy, col):
    x, y = W2(cv, 0, sy); badge(cv, txt, y=y, col=col, x=x)


def flames(cv, x, y, s, T, a=1.0):
    """a flickering fire, base at (x, y)"""
    for j in range(5):
        ph = T * 9 + j * 1.7
        h = (110 + 40 * np.sin(ph)) * s
        w = (40 - 5 * abs(j - 2)) * s
        fx = x + (j - 2) * 26 * s + 8 * np.sin(ph * 1.3) * s
        pts = [(fx - w, y), (fx - w * 0.4, y - h * 0.6), (fx + 6 * np.sin(ph) * s, y - h), (fx + w * 0.5, y - h * 0.55), (fx + w, y)]
        cv.shape(poly(pts), pbox(pts, 4), FLAME, ow=3, alpha=a)
    cv.glow(circle(x, y - 50 * s, 60 * s), (x - 200 * s, y - 250 * s, x + 200 * s, y + 100 * s), '#ffb020', 70 * s, 0.7 * a)


def thermo(cv, x, y, lvl, s=1.0, col=REDC):
    """a thermometer standing at (x, y) (bulb centre), lvl 0..1"""
    box(cv, x, y - 260 * s, 34 * s, 260 * s, GLASS, r=34 * s, ow=4)
    h = 480 * lvl * s
    box(cv, x, y - h / 2, 18 * s, h / 2 + 10 * s, col, r=18 * s, ow=0, shadow=0)
    disc(cv, x, y, 50 * s, col, ow=4)
    for j in range(6):
        line(cv, [(x + 30 * s, y - 80 * s - j * 80 * s), (x + 52 * s, y - 80 * s - j * 80 * s)], 5 * s, DARK)


def tank(cv, x, y, w, h, T):
    """a glass tank of water, bottom centre (x, y)"""
    box(cv, x, y - h / 2, w / 2, h / 2, GLASS, r=20, ow=6, alpha=0.9)
    wl = y - h * 0.85
    pts = [(x - w / 2 + 12, y - 12)] + [(xx, wl + 8 * np.sin(xx / 40 + T * 4)) for xx in np.linspace(x - w / 2 + 12, x + w / 2 - 12, 24)] + [(x + w / 2 - 12, y - 12)]
    cv.shape(poly(pts), pbox(pts, 6), WATER, ow=0, alpha=0.85)
    return wl


def bomb(cv, x, y, s, T, fire=0.0, food=None):
    """the steel bomb: a thick cylinder with a bolted lid; cutaway window shows the food burning"""
    box(cv, x, y, 120 * s, 170 * s, STEEL, r=30 * s, ow=6)
    box(cv, x, y - 190 * s, 150 * s, 30 * s, STEEL, r=14 * s, ow=6)
    for bx in (-110, -40, 40, 110):
        disc(cv, x + bx * s, y - 190 * s, 12 * s, ramp('#5a6070'), ow=2)
    box(cv, x, y + 20 * s, 80 * s, 100 * s, ramp('#2a1a1a', '#100808', '#4a2a2a'), r=20 * s, ow=4)
    if food:
        food(cv, x, y + 70 * s, 0.9 * s)
    if fire > 0:
        flames(cv, x, y + 100 * s, 0.9 * s * fire, T)
        for j in range(6):                                                    # sparks
            u = (T * 1.6 + j / 6) % 1
            dot(cv, x + (j - 2.5) * 22 * s + 30 * np.sin(T * 5 + j) * s, y + 80 * s - 160 * u * s, 6 * s, flat(hexc('#fff080')), a=1 - u)


def donut(cv, x, y, s):
    disc(cv, x, y - 30 * s, 60 * s, ramp('#e8a05a', '#b0703a', '#ffc890'), ow=4)
    disc(cv, x, y - 34 * s, 50 * s, ramp('#ff7ac0', '#d04a90', '#ffb0dc'), ow=3)
    disc(cv, x, y - 34 * s, 16 * s, ramp('#2a1a1a'), ow=3)


def butter(cv, x, y, s):
    box(cv, x, y - 40 * s, 80 * s, 40 * s, BUTTER, r=10 * s, ow=4)
    label(cv, 'BUTTER', x, y - 40 * s, 34 * s, (140, 100, 20), stroke=0)


def turnip(cv, x, y, s):
    disc(cv, x, y - 50 * s, 55 * s, TURNIP, ow=4)
    cv.shape(ellipse(x, y - 70 * s, 50 * s, 30 * s), (x - 60 * s, y - 110 * s, x + 60 * s, y - 30 * s), TURNTOP, ow=0, alpha=0.8)
    for j in (-1, 0, 1):
        line(cv, [(x + j * 10 * s, y - 100 * s), (x + j * 34 * s, y - 170 * s)], 12 * s, LEAF, ow=3)


def almond(cv, x, y, s, ang=0.0):
    c, sn = np.cos(ang), np.sin(ang)
    pts = []
    for t in np.linspace(0, 2 * np.pi, 20):
        lx, ly = 40 * np.cos(t) * s, 26 * np.sin(t) * s * (1 - 0.35 * np.cos(t))
        pts.append((x + lx * c - ly * sn, y + lx * sn + ly * c))
    cv.shape(poly(pts), pbox(pts, 4), ALMOND, ow=3)


def toilet(cv, x, y, s):
    box(cv, x - 40 * s, y - 220 * s, 50 * s, 90 * s, ramp('#ffffff', '#c8d0dc', '#ffffff'), r=16 * s, ow=5)
    cv.shape(ellipse(x + 20 * s, y - 110 * s, 110 * s, 34 * s), (x - 100 * s, y - 150 * s, x + 140 * s, y - 70 * s), ramp('#ffffff', '#c8d0dc', '#ffffff'), ow=5)
    box(cv, x + 20 * s, y - 50 * s, 60 * s, 55 * s, ramp('#ffffff', '#c8d0dc', '#ffffff'), r=20 * s, ow=5)


def scale_lbl(cv, x, y, s, cal, struck=None, T=0.0):
    """a nutrition label card"""
    box(cv, x, y, 230 * s, 300 * s, ramp('#ffffff', '#e8e8ee', '#ffffff'), r=14 * s, ow=6)
    label(cv, 'Nutrition Facts', x, y - 240 * s, 46 * s, (30, 30, 40), stroke=0)
    line(cv, [(x - 200 * s, y - 190 * s), (x + 200 * s, y - 190 * s)], 14 * s, DARK)
    label(cv, 'Calories', x - 100 * s, y - 100 * s, 50 * s, (30, 30, 40), stroke=0)
    label(cv, cal, x + 130 * s, y - 100 * s, 84 * s, (30, 30, 40), stroke=0)
    for j in range(4):
        line(cv, [(x - 200 * s, y + 0 * s + j * 60 * s), (x + 200 * s, y + j * 60 * s)], 5 * s, DARK, a=0.6)
        box(cv, x - 90 * s, y + 30 * s + j * 60 * s, 100 * s, 10 * s, ramp('#c8c8d0'), r=6 * s, ow=0, shadow=0)


# ---------------------------------------------------------------- beats
def b0_bomb(lt, dur, T):
    """Frame one: a donut already burning inside a steel bomb sunk in water; the thermometer climbing. Runs on lt only."""
    cv = Canvas(0, 90, 1.0)
    cv.background('#ff6a3a', '#ffd06a', vignette=0.3)
    box(cv, 0, 760, 900, 220, ramp('#8a5a3a', '#5a3a1a', '#b08060'), r=0, ow=0, shadow=0)
    sx_, sy_ = 5 * np.sin(lt * 37), 5 * np.sin(lt * 29)
    wl = tank(cv, -60 + sx_, 520, 640, 760, lt)
    for j in range(10):                                                       # bubbles rising off the hot bomb
        u = (lt * 0.8 + j / 10) % 1
        disc(cv, -60 + (j - 5) * 46 + 20 * np.sin(lt * 3 + j), 260 - 520 * u, 10 + 6 * (j % 3), ramp('#d0f0ff'), ow=2, alpha=1 - u)
    bomb(cv, -60 + sx_, 230 + sy_, 1.35, lt, fire=1.0, food=donut)
    fl = 0.75 + 0.25 * np.sin(lt * 11)
    cv.glow(circle(-60, 330, 90), (-500, -200, 400, 800), '#ffb020', 160, 0.8 * fl)
    flames(cv, -60 + sx_, 380 + sy_, 1.6, lt)
    for j in range(12):                                                       # spark burst
        a = j / 12 * 2 * np.pi + lt * 0.7
        u = (lt * 1.5 + j * 0.37) % 1
        dot(cv, -60 + np.cos(a) * (60 + 260 * u), 300 + np.sin(a) * (60 + 260 * u), 9, flat(hexc('#fff080')), a=1 - u)
    thermo(cv, 400, 560, 0.55 + 0.25 * np.sin(lt * 1.3) + 0.1, 1.15)
    for j in range(3):                                                        # the wires up to the spark switch
        line(cv, [(-60 + (j - 1) * 30, -30), (-60 + (j - 1) * 60, -300)], 6, ramp('#2a2a3a'))
    hook_text(cv, 'FOOD BOMB', lt, y=-800, size=150, color=(255, 255, 255), pop_t=-10.0)
    return cv


def b1_heat(lt, dur, T):
    cv = Canvas(0, 250, 1.0)
    cv.background('#3a8aff', '#a8e0ff', vignette=0.25)
    box(cv, -140, 300, 150, 260, GLASS, r=50, ow=6, alpha=0.9)                # a liter bottle
    box(cv, -140, 0, 60, 40, ramp('#2a6ae0'), r=14, ow=5)
    box(cv, -140, 340, 136, 210, WATER, r=40, ow=0, shadow=0, alpha=0.85)
    label(cv, '1 LITER', -140, 330, 64, WHT)
    flames(cv, -140, 640, 1.3, T)
    k = float(np.clip((lt - 0.4) / (dur * 0.6), 0, 1))
    thermo(cv, 260, 560, 0.3 + 0.12 * ease(k), 1.1)
    if k > 0.6:
        label(cv, '+1°', 380, 80, 110, (255, 236, 80))
    hook_text(cv, "IT'S HEAT", lt, y=-800, size=160, color=(255, 255, 255), pop_t=0.1)
    return cv


def b2_atwater(lt, dur, T):
    cv = Canvas(0, 250, 1.0)
    cv.background('#5a3aff', '#c8a8ff', vignette=0.25)
    box(cv, 0, 700, 900, 80, ramp('#8a5a3a', '#5a3a1a', '#b08060'), r=0, ow=0, shadow=0)   # lab bench
    guy(cv, -300, 660, 0.9, face='happy', coat=True, glasses=True, shirt=ramp('#ffffff'),
        arms=(reach(-1, 260, -380, bend=1), reach(1, 300, -300, bend=1)))
    p1, p2 = dur * 0.33, dur * 0.66
    wl = tank(cv, 220, 690, 420, 520, T)
    if lt < p1:                                                               # 1: seal the food inside
        k = ease(np.clip(lt / p1, 0, 1))
        bomb(cv, 220, 160 - 80 * (1 - k), 1.0, T, food=donut)
        slabel(cv, 'SEAL IT', 0, -520, 110, (255, 236, 80))
    elif lt < p2:                                                             # 2: sink it
        k = ease(np.clip((lt - p1) / (p2 - p1) * 1.5, 0, 1))
        bomb(cv, 220, 160 + 330 * k, 1.0, T, food=donut)
        slabel(cv, 'SINK IT', 0, -520, 110, (154, 240, 255))
    else:                                                                     # 3: spark
        bomb(cv, 220, 490, 1.0, T, fire=1.0, food=donut)
        zz = [(220, 300), (190, 230), (250, 170), (210, 80), (260, 0)]
        line(cv, zz, 14, ramp('#fff080'), ow=3, a=0.6 + 0.4 * np.sin(T * 30))
        slabel(cv, 'SPARK!', 0, -520, 130, (255, 160, 80))
    sbadge(cv, '1800s', -660, (255, 255, 255))
    return cv


def b3_butter(lt, dur, T):
    cv = Canvas(0, 250, 1.0)
    cv.background('#ff3a8a', '#ffd06a', vignette=0.25)
    k = ease(np.clip((lt - 0.3) / (dur * 0.55), 0, 1))
    for x, food, lvl, name in ((-240, butter, 0.15 + 0.8 * k, 'BUTTER'), (240, turnip, 0.15 + 0.08 * k, 'TURNIP')):
        tank(cv, x, 700, 380, 520, T)
        bomb(cv, x, 520, 0.8, T, fire=1.0, food=food)
        thermo(cv, x, 0, lvl, 0.9)
        label(cv, name, x, 800, 80, WHT)
    hook_text(cv, 'BUTTER WINS', lt, y=-800, size=140, color=(255, 236, 80), pop_t=dur * 0.6)
    return cv


def b4_room(lt, dur, T):
    cv = Canvas(0, 250, 1.0)
    cv.background('#2ad8a8', '#0a5a6a', vignette=0.3)
    box(cv, 0, 360, 380, 420, COPPER, r=24, ow=7)                              # the copper room
    for j in range(6):
        line(cv, [(-380, -40 + j * 140), (380, -40 + j * 140)], 6, ramp('#a85a2a'), a=0.6)
    box(cv, 0, 300, 230, 260, ramp('#1a2a3a', '#0a1420', '#2a3a4a'), r=16, ow=6)   # big window
    box(cv, 0, 430, 140, 24, WOOD if 'WOOD' in globals() else ramp('#c88a4a'), r=8, ow=3)
    guy(cv, -40, 520, 0.55, face='calm', shirt=ramp('#6ab0ff'), arms=(reach(-1, 120, -300, bend=1), (12, 0)))
    d = 1 + int(np.clip(lt / (dur * 0.8), 0, 1) * 11)
    box(cv, 0, -230, 220, 80, ramp('#1a1a28'), r=24, ow=5)
    label(cv, 'DAY %d' % d, 0, -230, 100, (255, 236, 80), stroke=0)
    hook_text(cv, '12 DAYS', lt, y=-800, size=160, color=(255, 255, 255), pop_t=dur * 0.75)
    return cv


def b5_measure(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#ffb03a', '#ff5a6a', vignette=0.25)
    items = ['FOOD', 'AIR', 'HEAT', 'POOP']
    for i, nm in enumerate(items):
        k = ease(np.clip((lt - i * dur * 0.2) / 0.3, 0, 1))
        if k <= 0:
            continue
        x, y = (-240 if i % 2 == 0 else 240), (-430 if i < 2 else 0) + 140
        box(cv, x, y, 200 * k, 190 * k, ramp('#ffffff', '#ffe8d0', '#ffffff'), r=30, ow=6)
        if nm == 'FOOD':
            donut(cv, x, y + 40, 1.4 * k)
        elif nm == 'AIR':
            for j in range(3):
                u = (T * 0.8 + j / 3) % 1
                disc(cv, x - 60 + 60 * j, y - 20 - 40 * u, (30 + 10 * j) * k, ramp('#c8e8ff'), ow=3, alpha=1 - 0.5 * u)
        elif nm == 'HEAT':
            flames(cv, x, y + 60, 1.1 * k, T)
        else:
            toilet(cv, x - 10, y + 110, 0.8 * k)
        label(cv, nm, x, y + 150, 64 * k, (30, 30, 40), stroke=0)
    hook_text(cv, 'EVERYTHING', lt, y=-800, size=140, color=(255, 255, 255), pop_t=0.1)
    return cv


def b6_rule(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#7a3aff', '#ff7ad0', vignette=0.25)
    rows = [('PROTEIN', '4', '#2ad88a'), ('CARBS', '4', '#6ab0ff'), ('FAT', '9', '#ffb03a')]
    for i, (nm, v, c) in enumerate(rows):
        k = ease(np.clip((lt - dur * 0.35 - i * 0.55) / 0.35, 0, 1))
        if k <= 0:
            continue
        y = -420 + i * 230
        w = (4 if v == '4' else 9) / 9 * 330 * k
        box(cv, -330 + w, y, w + 10, 80, ramp(c), r=30, ow=5)
        label(cv, nm, -200, y, 70, WHT)
        label(cv, v, 380, y, 140 * k, (255, 236, 80))
    slabel(cv, 'PER GRAM', 0, 260, 80, WHT, a=float(np.clip((lt - dur * 0.3) / 0.3, 0, 1)))
    scale_lbl(cv, 0, 650, 0.75, '250')
    hook_text(cv, '4 · 4 · 9', lt, y=-800, size=170, color=(255, 236, 80), pop_t=dur * 0.35)
    return cv


def b7_almond(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#2ab8ff', '#c8f4ff', vignette=0.2)
    rr = np.random.default_rng(7)
    for j in range(14):                                                       # a pile of almonds
        almond(cv, -300 + rr.uniform(-160, 160), 520 + rr.uniform(-70, 70), 1.3, rr.uniform(-1, 1) + 0.2 * np.sin(T + j))
    scale_lbl(cv, 140, -120, 1.0, '168')
    k = float(np.clip((lt - dur * 0.55) / 0.3, 0, 1))
    if k > 0:
        line(cv, [(170, -230), (170 + 180 * k, -170)], 22, REDC, ow=3)
        line(cv, [(170, -170), (170 + 180 * k, -230)], 22, REDC, ow=3)
        label(cv, '130', 300, 120, 160 * ease(k), (255, 70, 70))
        sbadge(cv, '23% LESS', 800, (255, 236, 80))
    hook_text(cv, 'ALMONDS', lt, y=-800, size=160, color=(255, 255, 255), pop_t=0.1)
    return cv


def b8_through(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#2ad88a', '#0a6a5a', vignette=0.3)
    pipe = [(-600, -300), (-100, -300), (60, -120), (-80, 120), (100, 360)]
    line(cv, pipe, 120, ramp('#ff9ab8', '#e06a90', '#ffd0dc'), ow=6)
    P = np.array(pipe, float); seg = np.hypot(*np.diff(P, axis=0).T); c = np.concatenate([[0], np.cumsum(seg)])
    for j in range(5):                                                        # almonds sliding through, untouched
        d = ((lt * 650 + j * 260) % c[-1])
        i = min(int(np.searchsorted(c, d) - 1), len(P) - 2); u = (d - c[max(i, 0)]) / seg[max(i, 0)]
        x, y = P[max(i, 0)] + (P[max(i, 0) + 1] - P[max(i, 0)]) * u
        almond(cv, x, y, 1.1, T * 3 + j)
    toilet(cv, 190, 720, 1.3)
    hook_text(cv, 'UNUSED', lt, y=-800, size=170, color=(255, 236, 80), pop_t=0.1)
    return cv


def b9_guess(lt, dur, T):
    cv = Canvas(0, 0, 1.0 + 0.05 * ease(np.clip(lt / dur, 0, 1)))
    cv.background('#ff3a5a', '#7a1aff', vignette=0.25)
    j = int(T * 8) % 9
    cal = str(250 + [-50, 30, -20, 50, -40, 10, 40, -30, 0][j])
    box(cv, 0, -20, 330, 300, ramp('#ffd040', '#e0a020', '#fff0a0'), r=60, ow=7)   # a snack bag
    label(cv, 'SNACK', 0, -230, 110, (140, 60, 20))
    scale_lbl(cv, 0, 60, 0.6, cal)
    k = float(np.clip((lt - dur * 0.25) / 0.3, 0, 1))
    if k > 0:
        label(cv, '±20%', 0, -510, 170 * ease(k), (255, 236, 80))
    hook_text(cv, "IT'S A GUESS", lt, y=-800, size=140, color=(255, 255, 255), pop_t=dur * 0.45)
    return cv


BEATS = [hype(b0_bomb, (0.4,), speed=True), hype(b1_heat, (-0.6,)), hype(b2_atwater, (-0.66,)), hype(b3_butter, (-0.6,)),
         hype(b4_room, (-0.75,)), hype(b5_measure, (-0.6,)), hype(b6_rule, (-0.35,)), hype(b7_almond, (-0.55,)),
         hype(b8_through, (0.1,)), hype(b9_guess, (-0.25, -0.45))]

if __name__ == '__main__':
    run(BEATS)

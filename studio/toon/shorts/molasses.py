#!/usr/bin/env python3
"""The Great Molasses Flood (Boston, Jan 15 1919). First of the incidents/disasters lane (owner Dec 14 2026: 25-30 s, frame one +
first line are the craziest moment, then explain).
Hyped look (owner, Nov 21): vivid colour, flash + punch + confetti on the big hits.
Opens on the wave already rolling down the street with people running ahead of it. Then: a 2.3-million-gallon tank burst; it
leaked from day one and was painted brown to hide it; the cold thickened the molasses and made rescue harder; 21 dead, 150 hurt;
fireboats sprayed harbor salt water to break it down; payoff: people say on hot days you can still smell it.
Facts: NPR (Jan 15 2019: 2.3 million gallons; a 30-foot-high wave; 35 mph down Commercial Street; 21 killed, 150 injured; the
tank leaked from day one and was painted brown to disguise the leaks; 'supposedly, you can still smell the molasses when it gets
hot enough'). Boston.gov (about 1 p.m.; 50-foot tank; saltwater broke the molasses down, sprayed from the harbor; fireboat Engine
31). Boston.com/AP (Nov 2016, Harvard, Nicole Sharp: the cold thickened the molasses quickly, complicating rescues)."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from body import *          # noqa: F401,F403
from cullcity import hype

MOL = ramp('#5a2608', '#2a1002', '#a05a1a')
MOL2 = ramp('#5a2a0a', '#3a1404', '#9a5418')
BRICK = ramp('#c85a3a', '#8a3a24', '#e88a6a')
BRICK2 = ramp('#a8704a', '#6a4428', '#d0a07a')
WIN = ramp('#2a3a5a', '#16203a', '#4a6a9a')
STEEL = ramp('#8a8ea0', '#5a5e70', '#c0c4d0')
RAIL = ramp('#3a3a4a', '#1a1a24', '#6a6a7a')
ROAD = ramp('#8a8a90', '#5a5a64', '#b0b0b8')
WATERC = ramp('#4ab0ff', '#1a6ad0', '#a8e0ff')
SKIN = ramp('#f0b48a', '#c8885a', '#ffd4b0')


def W2(cv, sx, sy):
    return cv.cx + sx / cv.zoom, cv.cy + sy / cv.zoom


def slabel(cv, txt, sx, sy, size, col, a=1.0):
    x, y = W2(cv, sx, sy); label(cv, txt, x, y, size / cv.zoom, col, a=a)


def sbadge(cv, txt, sy, col):
    x, y = W2(cv, 0, sy); badge(cv, txt, y=y, col=col, x=x)


def street(cv, ground=520, T=0.0, rail=True):
    """a 1919 Boston waterfront street: brick buildings, an elevated railway"""
    for j, (x, w, h, c) in enumerate(((-470, 170, 640, BRICK), (-150, 150, 520, BRICK2), (160, 170, 700, BRICK), (470, 160, 560, BRICK2))):
        box(cv, x, ground - h / 2, w, h / 2, c, r=6, ow=5)
        for k in range(int(h / 140)):
            for m in (-1, 1):
                box(cv, x + m * w * 0.45, ground - 90 - k * 140, 34, 44, WIN, r=4, ow=3)
        box(cv, x, ground - h - 14, w + 10, 16, ramp('#5a3a2a'), r=4, ow=3)
    if rail:                                                                  # the elevated railway
        y = ground - 360
        box(cv, 0, y, 900, 22, RAIL, r=4, ow=4)
        for x in range(-500, 560, 200):
            line(cv, [(x, y + 20), (x, ground)], 18, RAIL, ow=3)
            line(cv, [(x - 60, y + 20), (x, y + 80), (x + 60, y + 20)], 8, RAIL)
    box(cv, 0, ground + 400, 900, 400, ROAD, r=0, ow=0, shadow=0)
    for x in range(-560, 600, 140):
        box(cv, x, ground + 60, 40, 6, ramp('#e8e8e8'), r=3, ow=0, shadow=0)


def wave(cv, front, ground, h, T, a=1.0):
    """a wall of molasses whose leading edge is at x=front, rolling right"""
    pts = [(-1200, ground + 420), (-1200, ground - h * 0.92)]
    for k, x in enumerate(np.linspace(-1200, front - 120, 18)):
        pts.append((x, ground - h * (0.88 + 0.06 * np.sin(x / 70 + T * 5))))
    pts += [(front - 80, ground - h * 1.02), (front + 20, ground - h * 0.9), (front + 60, ground - h * 0.68),
            (front + 30, ground - h * 0.6), (front + 90, ground - h * 0.35), (front + 150, ground - 10), (front + 160, ground + 420)]
    cv.shape(poly(pts), pbox(pts, 8), MOL, ow=6, alpha=a)
    for k in range(5):                                                        # glossy streaks
        y = ground - h * (0.25 + 0.15 * k)
        line(cv, [(front - 700 + 60 * np.sin(T * 3 + k), y), (front - 200, y - 20)], 10, ramp('#e8a05a'), a=0.35 * a)
    for k in range(6):                                                        # flying globs off the crest
        u = (T * 1.3 + k / 6) % 1
        disc(cv, front + 40 + 200 * u, ground - h * 1.0 - 80 * np.sin(np.pi * u) + 120 * u * u, 22 * (1 - 0.5 * u), MOL, ow=3, alpha=a * (1 - u))


def runner(cv, x, y, s, T, ph=0.0, col=ramp('#2a4aff')):
    """a small running figure in 1919 clothes (cap, coat)"""
    sw = np.sin(T * 14 + ph)
    for sd in (-1, 1):
        line(cv, [(x, y - 70 * s), (x + sd * 30 * s * sw, y)], 12 * s, ramp('#3a3a4a'), ow=3)
        line(cv, [(x, y - 150 * s), (x - sd * 40 * s * sw + 10 * s, y - 100 * s)], 10 * s, col, ow=3)
    box(cv, x, y - 115 * s, 24 * s, 45 * s, col, r=14 * s, ow=3)
    disc(cv, x, y - 185 * s, 24 * s, SKIN, ow=3)
    box(cv, x - 4 * s, y - 206 * s, 26 * s, 9 * s, ramp('#3a3a4a'), r=6 * s, ow=2)


def tank(cv, x, y, s, T, burst=0.0, paint=0.0):
    """the 50-ft steel tank on its base at (x, y); burst 0..1 splits the side; paint 0..1 brown paint-over"""
    w, h = 300 * s, 620 * s
    col = STEEL if paint <= 0 else ramp('#8a5a3a', '#5a3a22', '#b08060')
    box(cv, x, y - h / 2, w, h / 2, col, r=20 * s, ow=6)
    cv.shape(ellipse(x, y - h, w, 50 * s), (x - w - 10, y - h - 60 * s, x + w + 10, y - h + 60 * s), col, ow=5)
    for k in range(7):                                                        # rivet rows
        yy = y - 60 * s - k * 80 * s
        for m in range(-5, 6):
            disc(cv, x + m * 50 * s, yy, 5 * s, RAIL, ow=0, shadow=0)
    if burst > 0:
        gap = 90 * s * burst
        rip = [(x - gap, y), (x - gap * 0.6, y - h * 0.4), (x - gap * 0.3, y - h * 0.9), (x + gap * 0.3, y - h * 0.9), (x + gap * 0.6, y - h * 0.4), (x + gap, y)]
        cv.shape(poly(rip), pbox(rip, 6), MOL2, ow=5)
        for k in range(4):
            u = (T * 1.2 + k / 4) % 1
            disc(cv, x + 260 * s * u * (1 if k % 2 else -1), y - h * 0.5 + 300 * s * u * u, 40 * s * (1 - 0.5 * u), MOL, ow=3, alpha=1 - u)


# ---------------------------------------------------------------- beats
def b0_wave(lt, dur, T):
    """Frame one: the molasses wave already rolling down the street, people running ahead of it. Runs on lt only."""
    cv = Canvas(0, 60, 1.0)
    cv.background('#8ac0ff', '#e0f0ff', vignette=0.25)
    street(cv, 420, lt)
    front = -560 + 230 * (lt + 1.65)
    for j, (ox, ph, c) in enumerate(((330, 0.0, ramp('#2a4aff')), (520, 1.7, ramp('#e2483d')), (760, 3.1, ramp('#2ad88a')))):
        runner(cv, front + ox + 40 * j * np.sin(lt), 660, 1.7, lt, ph, c)
    wave(cv, front, 640, 900, lt)
    sx = front - 300
    box(cv, 300, -420, 150, 70, ramp('#1a1a28'), r=24, ow=5)
    label(cv, '35 MPH', 300, -420, 80, (255, 236, 80), stroke=0)
    hook_text(cv, 'MOLASSES WAVE', lt, y=-800, size=120, color=(255, 210, 120), pop_t=-10.0)
    return cv


def b1_tank(lt, dur, T):
    sx_, sy_ = shake(lt, dur * 0.3, 18, dur * 0.7, 30)
    cv = Canvas(sx_, 120 + sy_, 1.0)
    cv.background('#ff8a3a', '#ffe0a0', vignette=0.25)
    box(cv, 0, 860, 900, 300, ROAD, r=0, ow=0, shadow=0)
    b = float(np.clip((lt - dur * 0.3) / 0.4, 0, 1))
    tank(cv, 0, 600, 1.0, T, burst=b)
    if b > 0:
        wave(cv, -200 + 900 * float(np.clip((lt - dur * 0.35) / (dur * 0.6), 0, 1)), 860, 260, T)
    n = int(2300000 * ease(np.clip(lt / (dur * 0.6), 0, 1)))
    box(cv, 0, -300, 340, 80, ramp('#1a1a28'), r=30, ow=5)
    label(cv, '{:,} GAL'.format(n), 0, -300, 90, (255, 236, 80), stroke=0)
    sbadge(cv, '1919', -680, (255, 255, 255))
    if b > 0:
        hook_text(cv, 'BURST!', lt, y=-800, size=180, color=(255, 255, 255), pop_t=dur * 0.3)
    return cv


def b2_paint(lt, dur, T):
    cv = Canvas(0, 120, 1.0)
    cv.background('#2ab8ff', '#c8f4ff', vignette=0.25)
    box(cv, 0, 860, 900, 300, ROAD, r=0, ow=0, shadow=0)
    k = float(np.clip((lt - dur * 0.3) / (dur * 0.55), 0, 1))
    tank(cv, 0, 600, 1.0, T, paint=1.0 if k > 0.99 else 0.0)
    if k < 1:                                                                 # brown paint creeping over the steel
        h = 620 * k
        box(cv, 0, 600 - 620 + h / 2, 300, h / 2, ramp('#8a5a3a', '#5a3a22', '#b08060'), r=16, ow=0, shadow=0)
    for j in range(5):                                                        # leak drips down the seams
        u = (T * 0.8 + j / 5) % 1
        x = -240 + j * 120
        line(cv, [(x, 60), (x, 60 + 400 * u)], 14, MOL, ow=2, a=1 - 0.6 * k)
        disc(cv, x, 60 + 400 * u, 16, MOL, ow=2, alpha=1 - 0.6 * k)
    ry = -20 + 620 * k                                                        # the paint roller
    box(cv, 380, ry, 50, 24, ramp('#8a5a3a'), r=12, ow=4)
    line(cv, [(430, ry), (500, ry + 120)], 12, RAIL, ow=2)
    label(cv, 'LEAKS', -330, -40, 80, (255, 120, 90), a=1 - k)
    hook_text(cv, 'PAINTED BROWN', lt, y=-800, size=125, color=(255, 236, 80), pop_t=dur * 0.3)
    return cv


def b3_cold(lt, dur, T):
    cv = Canvas(0, 60, 1.0)
    cv.background('#5a8aff', '#d0e8ff', vignette=0.3)
    street(cv, 420, T, rail=False)
    k = ease(np.clip(lt / (dur * 0.6), 0, 1))
    pts = [(-900, 640 - 260 * (1 - 0.4 * k))] + [(x, 640 - 260 * (1 - 0.4 * k) + 20 * np.sin(x / 90 + T * (3 - 2.6 * k))) for x in np.linspace(-900, 900, 30)] + [(900, 1200), (-900, 1200)]
    cv.shape(poly(pts), pbox(pts, 8), MOL, ow=6)
    for j in range(int(12 * k)):                                              # frost
        dot(cv, -500 + (j * 97) % 1000, -400 + (j * 61) % 400, 8, flat(hexc('#ffffff')), a=0.7)
    guy(cv, 160, 560, 0.7, face='worried', arms=(reach(-1, -260, -260, bend=1), reach(1, 200, -300, bend=-1)))   # a rescuer reaching in
    box(cv, 380, -260, 30, 160, ramp('#e8f4ff'), r=30, ow=5)                  # thermometer dropping
    lvl = 0.8 - 0.6 * k
    box(cv, 380, -260 + 150 * (1 - lvl), 16, 150 * lvl, ramp('#3a8aff'), r=16, ow=0, shadow=0)
    disc(cv, 380, -80, 44, ramp('#3a8aff'), ow=4)
    hook_text(cv, 'THICK AS GLUE', lt, y=-800, size=125, color=(255, 255, 255), pop_t=dur * 0.4)
    return cv


def b4_toll(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#1a1a2a', '#3a1a1a', vignette=0.45)
    for j in range(7):                                                        # candles
        x = -420 + j * 140
        box(cv, x, 520, 24, 70, ramp('#f4ecdc'), r=8, ow=3)
        fl = 0.8 + 0.2 * np.sin(T * 9 + j)
        cv.shape(ellipse(x, 420, 16 * fl, 30 * fl), (x - 30, 370, x + 30, 460), ramp('#ffd040', '#ff8a1a', '#fff4a0'), ow=0)
        cv.glow(circle(x, 420, 18), (x - 120, 300, x + 120, 540), '#ffb020', 50, 0.5 * fl)
    k = ease(np.clip(lt / 0.4, 0, 1))
    label(cv, '21', -200, -260, 260 * k, (255, 255, 255))
    label(cv, 'DIED', -200, -60, 80 * k, (255, 180, 170))
    k2 = ease(np.clip((lt - 0.8) / 0.4, 0, 1))
    label(cv, '150', 220, -260, 220 * k2, (255, 255, 255))
    label(cv, 'HURT', 220, -60, 80 * k2, (255, 220, 160))
    return cv


def b5_fireboat(lt, dur, T):
    cv = Canvas(0, 60, 1.0)
    cv.background('#2a8aff', '#c8ecff', vignette=0.25)
    k = float(np.clip(lt / (dur * 0.85), 0, 1))
    pts = [(-900, 100)] + [(x, 100 + 14 * np.sin(x / 60 + T * 3)) for x in np.linspace(-900, 0, 16)] + [(0, 1200), (-900, 1200)]
    cv.shape(poly(pts), pbox(pts, 6), WATERC, ow=4)                           # the harbor on the left
    box(cv, 450, 700, 450, 560, ROAD, r=0, ow=0, shadow=0)                    # the street on the right
    box(cv, 450, 360 + 0, 450 * (1 - k * 0.0), 210, MOL, r=0, ow=0, shadow=0, alpha=1 - 0.85 * k)
    box(cv, -320, 100, 170, 60, ramp('#e2483d'), r=24, ow=5)                  # the fireboat
    box(cv, -360, 20, 70, 50, ramp('#ffffff'), r=12, ow=4)
    line(cv, [(-260, 40), (-210, -60)], 16, RAIL, ow=3)
    for j in range(3):                                                        # spray arcs
        u0 = (T * 1.4 + j / 3) % 1
        arc = [(-210 + 700 * u, -60 - 500 * u + 760 * u * u) for u in np.linspace(0, 1, 20)]
        line(cv, arc, 16 - 4 * j, ramp('#c8ecff'), a=0.85)
        disc(cv, -210 + 700 * u0, -60 - 500 * u0 + 760 * u0 * u0, 18, ramp('#ffffff'), ow=2, alpha=0.9)
    label(cv, 'SALT WATER', -120, -330, 90, (255, 255, 255))
    hook_text(cv, 'FIREBOATS', lt, y=-800, size=160, color=(255, 236, 80), pop_t=0.1)
    return cv


def b6_smell(lt, dur, T):
    cv = Canvas(0, 60, 1.0 + 0.05 * ease(np.clip(lt / dur, 0, 1)))
    cv.background('#ffb03a', '#ff5a3a', vignette=0.25)
    street(cv, 420, T, rail=False)
    disc(cv, 360, -560, 110, ramp('#fff080', '#ffd21a', '#ffffff'), ow=5)     # hot sun
    for j in range(4):                                                        # brown smell wisps rising off the street
        pts = [(-300 + j * 200 + 40 * np.sin(u * 6 + T * 2 + j), 620 - 700 * u) for u in np.linspace(0, 1, 16)]
        line(cv, pts, 16, MOL, a=0.5)
    guy(cv, -60, 880, 0.75, face='shock', arms=((12, 0), reach(1, 60, -700, bend=-1)))
    hook_text(cv, 'STILL SMELLS', lt, y=-800, size=140, color=(255, 255, 255), pop_t=0.2)
    return cv


BEATS = [hype(b0_wave, (0.4,), speed=True), hype(b1_tank, (-0.3,)), hype(b2_paint, (-0.3,)), hype(b3_cold, (-0.4,)),
         hype(b4_toll), hype(b5_fireboat, (0.1,)), hype(b6_smell, (0.2,))]

if __name__ == '__main__':
    run(BEATS)

#!/usr/bin/env python3
"""Rocking works on grown-ups too (owner Dec 13 2026: 'make me another video like the baby one', i.e. babycalm).
Hyped look (owner, Nov 21): vivid colour, flash + punch + confetti on the big hits.
Opens on a baby's cradle and a grown-up's bed already swinging side by side. Then: a Swiss lab bed that sways ~4 in every 4 s;
18 young adults, a rocking night and a still night; ~17 min to fall asleep still vs ~10 rocking; more deep sleep, fewer wake-ups;
word pairs remembered better; rocked mice fell asleep faster; mice without working inner-ear balance sensors got no help;
payoff: the trick that puts babies to sleep was never just for babies.
Facts: Science News (Jan 24 2019; Current Biology, Bayer, Univ. of Geneva: 18 young adults; bed sways every 4 s, 10.5 cm each
way; light sleep reached in ~10 min rocked vs 16.7 min still; more deep N3 sleep, fewer wake-ups; better next-morning recall of
word pairs). Smithsonian (mice in rocking cages fell asleep faster; mice without functional otolithic organs did not benefit:
'If you cannot sense that you are rocking, the rocking does not help lull you to sleep'). Scientific American (rocking better
synchronised non-REM brain waves)."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from body import *          # noqa: F401,F403
from cullcity import hype
from babycalm import baby, mouse, BLANK, PINKB, WOOD, MOUSEC, PINK

QUILT = ramp('#6ab0ff', '#3a78d0', '#b0d8ff')
QUILT2 = ramp('#ff7ac0', '#d04a90', '#ffb0dc')
SKINR = ramp('#f0b48a', '#c8885a', '#ffd4b0')
PILLOW = ramp('#ffffff', '#d8dce8', '#ffffff')
METAL = ramp('#c8ccd8', '#7a8090', '#ffffff')
DARKR = ramp('#2a2a3a', '#101018', '#4a4a5a')
GOLD = ramp('#ffd21a', '#e0a010', '#fff080')
REDR = ramp('#ff3a3a', '#c02020', '#ff9a9a')
GREENR = ramp('#2ad88a', '#0a9a5a', '#8affc0')


def W2(cv, sx, sy):
    return cv.cx + sx / cv.zoom, cv.cy + sy / cv.zoom


def slabel(cv, txt, sx, sy, size, col, a=1.0):
    x, y = W2(cv, sx, sy); label(cv, txt, x, y, size / cv.zoom, col, a=a)


def sbadge(cv, txt, sy, col):
    x, y = W2(cv, 0, sy); badge(cv, txt, y=y, col=col, x=x)


def rot(px, py, ang, pts):
    c, s = np.cos(ang), np.sin(ang)
    return [(px + x * c - y * s, py + x * s + y * c) for x, y in pts]


def rrect(cv, px, py, ang, cx, cy, w, h, col, ow=4):
    """a rectangle (centre cx, cy in the pivot's frame, half sizes w, h) rotated by ang about (px, py)"""
    pts = rot(px, py, ang, [(cx - w, cy - h), (cx + w, cy - h), (cx + w, cy + h), (cx - w, cy + h)])
    cv.shape(poly(pts), pbox(pts, 6), col, ow=ow)


def zzz(cv, x, y, T, s=1.0, a=1.0):
    for j in range(3):
        u = (T * 0.5 + j / 3) % 1
        label(cv, 'z', x + 50 * u * s, y - 200 * u * s, (50 + 24 * j) * s, (255, 255, 255), a=a * (1 - u))


def swing_bed(cv, x, y, s, ang, T, asleep=True, quilt=QUILT, frame=True):
    """a grown-up asleep in a bed hung from a frame, swinging by ang; (x, y) is the hanging point"""
    if frame:
        for sd in (-1, 1):
            line(cv, [(x + sd * 300 * s, y + 520 * s), (x + sd * 260 * s, y - 20 * s)], 18 * s, METAL, ow=4)
        line(cv, [(x - 280 * s, y - 20 * s), (x + 280 * s, y - 20 * s)], 20 * s, METAL, ow=4)
    L = 300 * s
    for sd in (-1, 1):                                                        # hanging ropes
        a, b = rot(x, y, ang, [(sd * 200 * s, 0), (sd * 240 * s, L)])
        line(cv, [a, b], 8 * s, DARKR)
    rrect(cv, x, y, ang, 0, L + 30 * s, 270 * s, 34 * s, WOOD)              # bed base
    rrect(cv, x, y, ang, -190 * s, L - 10 * s, 60 * s, 26 * s, PILLOW)      # pillow
    hx, hy = rot(x, y, ang, [(-190 * s, L - 50 * s)])[0]
    disc(cv, hx, hy, 48 * s, SKINR, ow=4)
    hh = rot(x, y, ang, [(-210 * s, L - 74 * s)])[0]
    disc(cv, hh[0], hh[1], 34 * s, ramp('#3a2416'), ow=0, shadow=0)
    if asleep:
        for ex in (-6, 18):
            e = rot(x, y, ang, [(-190 * s + ex * s, L - 54 * s)])[0]
            line(cv, [(e[0] - 8 * s, e[1]), (e[0], e[1] + 4 * s), (e[0] + 8 * s, e[1])], 4 * s, DARKR)
    else:
        for ex in (-6, 18):
            e = rot(x, y, ang, [(-190 * s + ex * s, L - 54 * s)])[0]
            disc(cv, e[0], e[1], 7 * s, DARKR, ow=0, shadow=0)
    rrect(cv, x, y, ang, 40 * s, L - 6 * s, 210 * s, 40 * s, quilt)           # quilt
    for k in range(3):
        a, b = rot(x, y, ang, [(-100 * s + k * 90 * s, L - 40 * s), (-100 * s + k * 90 * s, L + 30 * s)])
        line(cv, [a, b], 5 * s, ramp('#ffffff'), a=0.5)
    if asleep:
        zzz(cv, hx + 40 * s, hy - 60 * s, T, s)


def cradle(cv, x, y, s, ang, T, asleep=True):
    """a small wooden cradle on rockers, tipping by ang about its base (x, y)"""
    arc = [(xx * s, -abs(xx) ** 2 / 2600 * s - 0) for xx in np.linspace(-200, 200, 20)]
    line(cv, rot(x, y, ang, arc), 16 * s, WOOD, ow=4)
    rrect(cv, x, y, ang, 0, -110 * s, 170 * s, 70 * s, WOOD)
    bx, by = rot(x, y, ang, [(-10 * s, -170 * s)])[0]
    baby(cv, bx, by, 0.9 * s, T, cry=0.0, sleep=asleep, blank=PINKB)


def clock(cv, x, y, r, frac, col=REDR):
    disc(cv, x, y, r, PILLOW, ow=7)
    for j in range(12):
        a = j / 12 * 2 * np.pi
        line(cv, [(x + 0.78 * r * np.cos(a), y + 0.78 * r * np.sin(a)), (x + 0.9 * r * np.cos(a), y + 0.9 * r * np.sin(a))], 6, DARKR)
    if frac > 0.01:
        wedge = [(x, y)] + [(x + 0.9 * r * np.cos(a), y + 0.9 * r * np.sin(a)) for a in np.linspace(-np.pi / 2, -np.pi / 2 + 2 * np.pi * frac, 30)]
        cv.shape(poly(wedge), pbox(wedge, 4), col, ow=3)
    disc(cv, x, y, 12, DARKR, ow=0, shadow=0)


def person(cv, x, y, s, col):
    disc(cv, x, y - 70 * s, 22 * s, SKINR, ow=2)
    box(cv, x, y - 20 * s, 22 * s, 30 * s, col, r=16 * s, ow=2)


def cage(cv, x, y, s, ang, T, asleep=True, ear_x=False):
    """a mouse cage hung on a cord, swinging by ang about (x, y)"""
    L = 260 * s
    a, b = rot(x, y, ang, [(0, 0), (0, L)])
    line(cv, [a, b], 8 * s, DARKR)
    rrect(cv, x, y, ang, 0, L + 150 * s, 230 * s, 150 * s, ramp('#e8f4ff', '#a8c8e0', '#ffffff'), ow=6)
    for k in range(7):
        p, q = rot(x, y, ang, [(-200 * s + k * 66 * s, L), (-200 * s + k * 66 * s, L + 300 * s)])
        line(cv, [p, q], 5 * s, METAL, a=0.7)
    mx, my = rot(x, y, ang, [(0, L + 250 * s)])[0]
    mouse(cv, mx, my, 0.9 * s, T, pup=0.0, run=0.0 if asleep else 0.5)
    if asleep:
        zzz(cv, mx + 120 * s, my - 120 * s, T, s)


def ear(cv, x, y, s, T):
    """an inner-ear balance organ: three loops plus a snail shell"""
    for k, (ox, oy, r) in enumerate(((-60, -90, 90), (60, -110, 80), (0, -20, 70))):
        pts = [(x + (ox + r * np.cos(t)) * s, y + (oy + r * 0.7 * np.sin(t)) * s) for t in np.linspace(0, 2 * np.pi, 30)]
        line(cv, pts, 26 * s, ramp('#ffb0c8', '#e07090', '#ffe0ea'), ow=4)
    pts = [(x + (100 + 10 * t * np.cos(t * 1.0)) * s, y + (110 + 10 * t * np.sin(t * 1.0)) * s) for t in np.linspace(1, 11, 60)]
    line(cv, pts, 24 * s, ramp('#ffb0c8', '#e07090', '#ffe0ea'), ow=4)


# ---------------------------------------------------------------- beats
def b0_swing(lt, dur, T):
    """Frame one: a baby's cradle and a grown-up's bed already swinging side by side. Runs on lt only."""
    cv = Canvas(0, 0, 1.0)
    cv.background('#5a3aff', '#ff9ad0', vignette=0.3)
    for j in range(20):                                                       # stars
        dot(cv, -520 + (j * 157) % 1040, -620 + (j * 97) % 500, 5, flat(hexc('#ffffff')), a=0.4 + 0.4 * np.sin(lt * 2 + j))
    disc(cv, 380, -540, 70, GOLD, ow=4)
    ang = 0.32 * np.sin(lt * np.pi / 2)                                       # one full sway every 4 seconds
    cradle(cv, -270, -420, 0.85, ang * 0.7, lt)
    swing_bed(cv, 40, -330, 1.15, ang, lt)
    for sd in (-1, 1):                                                        # motion arcs
        pts = [(40 + 420 * np.sin(t), -330 + 420 * np.cos(t)) for t in np.linspace(sd * 0.2, sd * 0.45, 10)]
        line(cv, pts, 8, flat(hexc('#ffffff')), a=0.5)
    hook_text(cv, 'GROWN UPS TOO', lt, y=-800, size=108, color=(255, 255, 255), pop_t=-10.0)
    return cv


def b1_bed(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#3aa8ff', '#c8ecff', vignette=0.25)
    ang = 0.18 * np.sin(lt * np.pi / 2)
    swing_bed(cv, 0, -250, 1.15, ang, T, asleep=False)
    off = 160 * np.sin(lt * np.pi / 2)                                         # the 4-inch sway marker
    for sd in (-1, 1):
        pts = [(sd * 260, 330), (sd * 200, 300), (sd * 200, 360)]
        cv.shape(poly(pts), pbox(pts, 4), GOLD, ow=4)
    line(cv, [(-200, 330), (200, 330)], 16, GOLD, ow=3)
    label(cv, '4 IN', -200, 230, 80, (255, 236, 80))
    box(cv, 250, 230, 110, 60, DARKR, r=24, ow=5)
    label(cv, '4 SEC', 250, 230, 70, (255, 255, 255), stroke=0)
    box(cv, 0, -640, 60, 60, REDR, r=8, ow=5)                                 # Swiss flag
    box(cv, 0, -640, 36, 11, PILLOW, r=2, ow=0, shadow=0)
    box(cv, 0, -640, 11, 36, PILLOW, r=2, ow=0, shadow=0)
    label(cv, 'SWITZERLAND', 0, -540, 70, (255, 255, 255))
    hook_text(cv, 'ROCKING BED', lt, y=-800, size=140, color=(255, 236, 80), pop_t=0.1)
    return cv


def b2_people(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#2ad88a', '#c8ffe0', vignette=0.25)
    n = int(np.clip(lt / (dur * 0.4), 0, 1) * 18)
    for j in range(n):
        person(cv, -400 + (j % 9) * 100, -480 + (j // 9) * 150, 1.0, ramp(['#ff5a8a', '#2a8aff', '#ffd21a'][j % 3]))
    slabel(cv, '%d ADULTS' % n, 0, -800, 130, (255, 255, 255))
    ang = 0.2 * np.sin(T * np.pi / 2)
    swing_bed(cv, -250, -20, 0.55, ang, T, frame=True)
    swing_bed(cv, 260, -20, 0.55, 0.0, T, frame=True, quilt=QUILT2)
    label(cv, 'ROCKING', -250, -90, 70, (20, 90, 50))
    label(cv, 'STILL', 260, -90, 70, (20, 90, 50))
    return cv


def b3_race(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#ff8a3a', '#ffe08a', vignette=0.25)
    k = float(np.clip(lt / (dur * 0.8), 0, 1))
    clock(cv, -230, -260, 200, min(k * 17, 17) / 60, col=ramp('#8a8aa0'))
    clock(cv, 230, -260, 200, min(k * 17, 10) / 60, col=GREENR)
    label(cv, '%d MIN' % int(min(k * 17, 17)), -230, 20, 90, (255, 255, 255))
    label(cv, '%d MIN' % int(min(k * 17, 10)), 230, 20, 90, (255, 255, 255))
    label(cv, 'STILL', -230, -520, 80, (120, 60, 20))
    label(cv, 'ROCKING', 230, -520, 80, (120, 60, 20))
    if k * 17 > 10:
        zzz(cv, 330, -400, T, 1.2)
    hook_text(cv, 'FASTER', lt, y=-800, size=170, color=(255, 255, 255), pop_t=dur * 0.48)
    return cv


def b4_deep(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#1a2a6a', '#06081a', vignette=0.4)
    k = ease(np.clip(lt / (dur * 0.7), 0, 1))
    xs = np.linspace(-480, 480, 80)
    pts = [(x, -300 + (0.5 + 0.5 * np.tanh((x + 200) / 120)) * 420 * k + 30 * np.sin(x / 22 + T * 6) * (1 + k)) for x in xs]
    line(cv, pts, 12, ramp('#8ac0ff'), ow=2)                                  # brain wave sinking into deep sleep
    label(cv, 'DEEP SLEEP', 200, 260, 100, (154, 200, 255))
    for j in range(3):
        a = 1.0 - k if j > 0 else 1.0
        label(cv, '!', -380 + j * 120, -520, 120, (255, 120, 110), a=a)
    hook_text(cv, 'DEEPER', lt, y=-800, size=170, color=(154, 220, 255), pop_t=0.1)
    return cv


WORDS = [('CAT', 'MOON'), ('TREE', 'BOAT'), ('SHOE', 'LAMP')]


def b5_words(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#7a3aff', '#ff7ad0', vignette=0.25)
    for j, (a, b) in enumerate(WORDS):
        k = ease(np.clip((lt - j * dur * 0.25) / 0.3, 0, 1))
        if k <= 0:
            continue
        y = -500 + j * 260
        box(cv, -210, y, 170 * k, 90 * k, PILLOW, r=24, ow=5)
        box(cv, 210, y, 170 * k, 90 * k, PILLOW, r=24, ow=5)
        label(cv, a, -210, y, 80 * k, (60, 40, 120), stroke=0)
        label(cv, b, 210, y, 80 * k, (60, 40, 120), stroke=0)
        line(cv, [(-40, y), (40, y)], 10, GOLD, ow=2, a=k)
    hook_text(cv, 'WORD PAIRS', lt, y=-800, size=150, color=(255, 255, 255), pop_t=0.1)
    return cv


def b6_recall(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#2ad8a8', '#0a5a6a', vignette=0.3)
    for j, (a, b) in enumerate(WORDS):
        y = -500 + j * 260
        box(cv, -120, y, 230, 90, PILLOW, r=24, ow=5)
        label(cv, a + ' - ' + b, -120, y, 70, (40, 90, 80), stroke=0)
        k = ease(np.clip((lt - 0.2 - j * 0.45) / 0.25, 0, 1))
        if k > 0:
            disc(cv, 300, y, 70 * k, GREENR, ow=5)
            line(cv, [(265, y), (290, y + 28), (335, y - 30)], 14, PILLOW, a=k)
    hook_text(cv, 'REMEMBERED', lt, y=-800, size=140, color=(255, 236, 80), pop_t=0.1)
    return cv


def b7_mice(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#ffb03a', '#ff5a6a', vignette=0.25)
    ang = 0.3 * np.sin(T * np.pi * 2)                                         # mice liked it four times faster
    line(cv, [(-400, -640), (400, -640)], 20, METAL, ow=4)
    cage(cv, 0, -640, 1.15, ang, T, asleep=lt > dur * 0.35)
    if lt > dur * 0.35:
        hook_text(cv, 'MICE TOO', lt, y=-800, size=170, color=(255, 255, 255), pop_t=dur * 0.35)
    return cv


def b8_ear(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#1a1a3a', '#5a2a8a', vignette=0.35)
    k = float(np.clip(lt / (dur * 0.35), 0, 1))
    if lt < dur * 0.45:
        ear(cv, 0, -250, 1.6, T)
        label(cv, 'BALANCE SENSOR', 0, 140, 80, (255, 200, 220))
        if k > 0.5:
            for sd in (-1, 1):
                line(cv, [(-200, -450 - 200 * sd), (200, -450 + 200 * sd)], 36, REDR, ow=4)
    else:
        ang = 0.3 * np.sin(T * np.pi * 2)
        line(cv, [(-400, -640), (400, -640)], 20, METAL, ow=4)
        cage(cv, 0, -640, 1.05, ang, T, asleep=False)
        hook_text(cv, 'NO HELP', lt, y=-800, size=170, color=(255, 120, 110), pop_t=dur * 0.45)
    return cv


def b9_payoff(lt, dur, T):
    cv = Canvas(0, 0, 1.0 + 0.05 * ease(np.clip(lt / dur, 0, 1)))
    cv.background('#ff3a8a', '#7a3aff', vignette=0.25)
    g = 0.7 + 0.3 * np.sin(T * 4)
    cv.glow(circle(0, -200, 300), (-700, -800, 700, 400), '#ffd21a', 200, 0.5 * g)
    ang = 0.32 * np.sin(T * np.pi / 2)
    cradle(cv, -270, -420, 0.85, ang * 0.7, T)
    swing_bed(cv, 40, -330, 1.15, ang, T)
    hook_text(cv, 'NOT JUST BABIES', lt, y=-800, size=100, color=(255, 236, 80), pop_t=0.2)
    return cv


BEATS = [hype(b0_swing, (0.5,), speed=True), hype(b1_bed, (-0.6,)), hype(b2_people, (-0.45,)), hype(b3_race, (-0.48,)),
         hype(b4_deep, (-0.7,)), hype(b5_words, (0.1,)), hype(b6_recall, (-0.5,)), hype(b7_mice, (-0.35,)),
         hype(b8_ear, (-0.45,)), hype(b9_payoff, (0.2, -0.6))]

if __name__ == '__main__':
    run(BEATS)

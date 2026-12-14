#!/usr/bin/env python3
"""Why soda can tabs have a hole (it's not a straw holder). Dec 13 2026: 'did you know all soda cans have a secret straw
compartment' (12.5M views) was #9 on shortstrends.com's US list; #1-#2 were kids' songs, #4 (the bridge) was already made.
Hyped look (owner, Nov 21): vivid colour, flash + punch + confetti on the big hits.
Opens on a straw already bobbing in the tab hole on a fizzing can. Then: 1950s church key, two holes (drink + air); 1959 Ermal
Fraze forgets his opener at a picnic and tries his car; the pull-ring tab you rip off; sharp tabs littered and cut fingers;
swallowed tabs, 'a serious medical problem'; hard to spot on x-rays; 1976 Daniel Cudzik (Reynolds) patents the stay-on tab;
payoff: the hole is a leftover from the old ring, a scar from when cans were dangerous.
Facts: Smithsonian 'How popping open a can became the sound of summer' (church key, two triangular holes, one to drink and one
for air, 1950s; Fraze at a 1959 picnic without his church key used his car; sharp detached tabs cut people and littered; 1974
NYT: swallowed tabs 'a serious medical problem'; Cudzik, Reynolds Metals, patented the Stay-On-Tab in 1976). Tedium (pull tabs
dropped into cans led to ER visits; tabs hard to see on X-rays). LADbible (the ring hole is a hangover from the old detachable
ring design; not meant for straws)."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from body import *          # noqa: F401,F403
from cullcity import hype

ALU = ramp('#dfe4ec', '#9aa2b0', '#ffffff')
ALU2 = ramp('#c0c6d2', '#7a8292', '#e8ecf4')
CANR = ramp('#ff3a4a', '#c01a2a', '#ff8a94')
CANB = ramp('#2a8aff', '#1a5ad0', '#8ac0ff')
STRAW = ramp('#ff6ab0', '#d03a80', '#ffb0d8')
GRASS = ramp('#5ad86a', '#2aa84a', '#a0f0a8')
RED = ramp('#ff3a3a', '#c02020', '#ff9a9a')
XRAY = ramp('#7ac8ff', '#3a78c0', '#c8ecff')
PAPER = ramp('#fff4d8', '#e8d8b0', '#ffffff')
CARC = ramp('#3ad8c8', '#1a9a8a', '#a0fff0')
SODA = ramp('#8a3a1a', '#5a1a0a', '#c06a3a')


def W2(cv, sx, sy):
    return cv.cx + sx / cv.zoom, cv.cy + sy / cv.zoom


def slabel(cv, txt, sx, sy, size, col, a=1.0):
    x, y = W2(cv, sx, sy); label(cv, txt, x, y, size / cv.zoom, col, a=a)


def sbadge(cv, txt, sy, col):
    x, y = W2(cv, 0, sy); badge(cv, txt, y=y, col=col, x=x)


def can(cv, x, y, s, col=CANR, tilt=0.0, word='FIZZ'):
    """a soda can standing on (x, y) bottom-centre"""
    h, w = 300 * s, 110 * s
    box(cv, x, y - h / 2, w, h / 2, col, r=30 * s, ow=6)
    cv.shape(ellipse(x, y - h, w, 30 * s), (x - w - 10, y - h - 40 * s, x + w + 10, y - h + 40 * s), ALU, ow=5)
    cv.shape(ellipse(x, y - h + 2 * s, w * 0.8, 22 * s), (x - w, y - h - 30 * s, x + w, y - h + 30 * s), ALU2, ow=2)
    box(cv, x, y - 10 * s, w * 0.92, 12 * s, ALU2, r=10 * s, ow=3)
    label(cv, word, x, y - h / 2, 70 * s, (255, 255, 255))
    line(cv, [(x - w * 0.6, y - h * 0.85), (x - w * 0.6, y - h * 0.2)], 10 * s, ramp('#ffffff'), a=0.4)


def lid(cv, x, y, s, T, tab='stay', open_=0.0, glow=0.0):
    """a can lid seen from above: tab = 'stay' (modern), 'ring' (old pull ring), 'none'"""
    disc(cv, x, y, 330 * s, ALU2, ow=7)
    disc(cv, x, y, 290 * s, ALU, ow=4)
    mo = [(x - 90 * s, y - 110 * s), (x + 90 * s, y - 110 * s), (x + 110 * s, y - 210 * s), (x, y - 250 * s), (x - 110 * s, y - 210 * s)]
    if tab == 'stay':
        cv.shape(poly(mo), pbox(mo, 6), ramp('#2a1a10') if open_ > 0.5 else ALU2, ow=4)
        lift = 40 * s * open_
        tb = [(x - 80 * s, y - 70 * s - lift * 0.3), (x + 80 * s, y - 70 * s - lift * 0.3), (x + 90 * s, y + 160 * s + lift), (x - 90 * s, y + 160 * s + lift)]
        cv.shape(poly(tb), pbox(tb, 6), ALU, ow=5)
        hy = y + 80 * s + lift * 0.8
        if glow > 0:
            cv.glow(circle(x, hy, 56 * s), (x - 200 * s, hy - 200 * s, x + 200 * s, hy + 200 * s), '#ffd21a', 70 * s, glow)
        disc(cv, x, hy, 52 * s, ramp('#3a3040', '#1a1420', '#5a5060'), ow=5)
        if glow > 0:
            ring = [(x + 74 * s * np.cos(t), hy + 74 * s * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 40)]
            line(cv, ring, 16 * s, ramp('#ffd21a', '#e0a010', '#fff080'), ow=3, a=min(1.0, glow * 1.3))
        disc(cv, x, y - 30 * s, 18 * s, ALU2, ow=3)                          # rivet
    elif tab == 'ring':
        cv.shape(poly(mo), pbox(mo, 6), ramp('#2a1a10') if open_ > 0.5 else ALU2, ow=4)
        if open_ < 0.5:
            disc(cv, x, y + 40 * s, 80 * s, ALU, ow=5)
            disc(cv, x, y + 40 * s, 50 * s, ALU2, ow=4)


def straw(cv, x, y, s, ang=0.0, a=1.0):
    c, sn = np.cos(ang), np.sin(ang)
    top = (x + sn * 620 * s, y - c * 620 * s)
    line(cv, [(x, y), top], 44 * s, STRAW, ow=5, a=a)
    for j in range(6):
        u = j / 6
        px, py = x + sn * 620 * s * u, y - c * 620 * s * u
        line(cv, [(px - c * 20 * s, py - sn * 20 * s), (px + c * 20 * s, py + sn * 20 * s)], 8 * s, ramp('#ffffff'), a=0.6 * a)


def bubbles(cv, T, x0, x1, y0, y1, n=14):
    for j in range(n):
        u = (T * (0.5 + 0.1 * (j % 4)) + j / n) % 1
        x = x0 + (x1 - x0) * ((j * 0.37) % 1) + 14 * np.sin(T * 4 + j)
        disc(cv, x, y0 + (y1 - y0) * u, 8 + 4 * (j % 3), ramp('#ffffff'), ow=2, alpha=1 - u)


def ringtab(cv, x, y, s, ang=0.0):
    """the old detached pull tab: a ring with a sharp tongue"""
    c, sn = np.cos(ang), np.sin(ang)

    def R(lx, ly):
        return (x + (lx * c - ly * sn) * s, y + (lx * sn + ly * c) * s)
    tongue = [R(-30, -10), R(30, -10), R(14, -170), R(0, -190), R(-14, -170)]
    cv.shape(poly(tongue), pbox(tongue, 4), ALU, ow=4)
    cx, cy = R(0, 40)
    disc(cv, cx, cy, 60 * s, ALU, ow=5)
    disc(cv, cx, cy, 34 * s, ALU2, ow=4)


def x_mark(cv, x, y, r, k, col=RED):
    if k <= 0:
        return
    for sd in (-1, 1):
        line(cv, [(x - r * k, y - r * k * sd), (x + r * k, y + r * k * sd)], 36, col, ow=4)


def hand(cv, x, y, s, finger=True, ang=0.0):
    """a cartoon hand reaching up, pointer finger out"""
    box(cv, x, y + 80 * s, 70 * s, 110 * s, ramp('#f0b48a', '#c8885a', '#ffd4b0'), r=60 * s, ow=5)
    if finger:
        box(cv, x - 30 * s, y - 70 * s, 22 * s, 70 * s, ramp('#f0b48a', '#c8885a', '#ffd4b0'), r=22 * s, ow=4)
    for j in range(3):
        box(cv, x + (5 + j * 24) * s, y - 20 * s, 14 * s, 40 * s, ramp('#f0b48a', '#c8885a', '#ffd4b0'), r=14 * s, ow=3)
    box(cv, x, y + 220 * s, 60 * s, 60 * s, ramp('#2a8aff'), r=20 * s, ow=4)


# ---------------------------------------------------------------- beats
def b0_straw(lt, dur, T):
    """Frame one: a straw already sliding down into the tab hole of a fizzing can, the lid tilting. Runs on lt only."""
    wob = 0.06 * np.sin(lt * 2.2)
    cv = Canvas(0, 100, 1.0)
    cv.background('#ff3a6a', '#ffd06a', vignette=0.3)
    lid(cv, 0, 200, 1.35, lt, tab='stay', open_=1.0)
    bubbles(cv, lt, -140, 140, -60, -450)
    dip = 40 * np.sin(lt * 3.1)                                               # the straw bobbing in the hole
    straw(cv, 0 + 30 * np.sin(lt * 1.7), 200 + 108 + dip, 1.0, ang=0.18 + wob)
    k = float(np.clip((lt - dur * 0.6) / 0.25, 0, 1)) if lt >= 0 else 0.0
    x_mark(cv, 0, -200, 170, ease(k))
    hook_text(cv, 'STRAW HOLDER', lt, y=-800, size=130, color=(255, 255, 255), pop_t=-10.0)
    return cv


def b1_churchkey(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#3aa8ff', '#c8ecff', vignette=0.25)
    disc(cv, 0, 100, 330, ALU2, ow=7); disc(cv, 0, 100, 290, ALU, ow=4)      # a flat old can top, no tab
    p1, p2 = dur * 0.25, dur * 0.6
    holes = []
    if lt > p1: holes.append(-130)
    if lt > p2: holes.append(130)
    for hx in holes:
        tri = [(hx - 50, 60), (hx + 50, 60), (hx, 160)]
        cv.shape(poly(tri), pbox(tri, 4), ramp('#2a1a10'), ow=4)
    tgt = -130 if lt < p2 else 130                                            # the church key punching down
    ph = (lt % (dur * 0.35)) / (dur * 0.35)
    yk = -260 + 200 * (1 - abs(np.cos(ph * np.pi)))
    box(cv, tgt + 120, yk - 120, 160, 34, ALU2, r=20, ow=5)
    tip = [(tgt - 20, yk - 120), (tgt + 30, yk - 150), (tgt, yk + 40)]
    cv.shape(poly(tip), pbox(tip, 4), ALU, ow=4)
    if lt > p1: label(cv, 'DRINK', -130, -10, 70, (40, 40, 60), stroke=0)
    if lt > p2: label(cv, 'AIR', 130, -10, 70, (40, 40, 60), stroke=0)
    sbadge(cv, '1950s', -560, (255, 255, 255))
    hook_text(cv, 'CHURCH KEY', lt, y=-800, size=140, color=(255, 236, 80), pop_t=0.1)
    return cv


def b2_picnic(lt, dur, T):
    cv = Canvas(0, 200, 1.0)
    cv.background('#ffb03a', '#ffe8a0', vignette=0.2)
    box(cv, 0, 760, 900, 400, GRASS, r=0, ow=0, shadow=0)
    for j in range(6):                                                        # checkered blanket
        for k in range(3):
            box(cv, -350 + j * 140, 520 + k * 70, 70, 35, ramp('#ff3a4a' if (j + k) % 2 == 0 else '#ffffff'), r=6, ow=2)
    box(cv, 320, 430, 110, 70, ramp('#c88a4a', '#8a5a2a', '#e8b070'), r=20, ow=5)   # basket
    line(cv, [(220, 380), (320, 290), (420, 380)], 14, ramp('#8a5a2a'), ow=3)
    can(cv, -200, 540, 0.6, CANB)
    look = 'worried' if lt > dur * 0.35 else 'happy'
    guy(cv, 60, 700, 0.75, face=look, arms=(reach(-1, -160, -560, bend=1), reach(1, 160, -560, bend=-1)))
    if lt > dur * 0.35:
        slabel(cv, 'NO OPENER!', 0, -500, 110, (255, 90, 80))
    sbadge(cv, '1959', -660, (255, 255, 255))
    return cv


def b3_car(lt, dur, T):
    sx_, sy_ = shake(lt, 0.0, 14, dur, 30)
    cv = Canvas(sx_, 200 + sy_, 1.0)
    cv.background('#2ad8a8', '#c8fff0', vignette=0.25)
    box(cv, 0, 760, 900, 400, ramp('#8a8a98'), r=0, ow=0, shadow=0)
    box(cv, 180, 460, 420, 140, CARC, r=60, ow=6)                             # a big old car with fins
    box(cv, 200, 300, 230, 80, CARC, r=50, ow=6)
    box(cv, 200, 300, 190, 54, ramp('#c8ecff'), r=30, ow=0, shadow=0)
    pts = [(-240, 400), (-160, 330), (-140, 420)]
    cv.shape(poly(pts), pbox(pts, 4), CARC, ow=5)
    for wx in (-80, 440):
        disc(cv, wx, 600, 70, ramp('#2a2a3a'), ow=5); disc(cv, wx, 600, 30, ALU, ow=3)
    bang = abs(np.sin(lt * 9))
    can(cv, -300 + 40 * bang, 420, 0.5, CANB)
    for j in range(5):
        a = j * 1.25 + lt * 6
        dot(cv, -220 + 60 * np.cos(a), 300 + 40 * np.sin(a), 8, flat(hexc('#fff080')), a=bang)
    guy(cv, -420, 760, 0.7, face='worried', arms=(reach(-1, 300, -500, bend=1), (12, 0)))
    hook_text(cv, 'BONK!', lt, y=-800, size=170, color=(255, 255, 255), pop_t=0.1)
    return cv


def b4_rip(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#7a3aff', '#ff7ad0', vignette=0.25)
    k = float(np.clip((lt - dur * 0.5) / 0.4, 0, 1))
    lid(cv, 0, 250, 1.3, T, tab='ring', open_=1.0 if k > 0 else 0.0)
    if k <= 0:
        hk = ease(np.clip(lt / (dur * 0.4), 0, 1))
        hand(cv, 0, 700 - 400 * hk, 1.3)
    else:
        u = ease(k)
        ringtab(cv, 200 * u, 260 - 700 * u, 1.3, ang=u * 4)
        hand(cv, 120 * u, 300 - 300 * u, 1.3, finger=True)
        bubbles(cv, T, -120, 120, 80, -300)
        hook_text(cv, 'RIP!', lt, y=-800, size=180, color=(255, 236, 80), pop_t=dur * 0.5)
    sbadge(cv, 'PULL RING', 760, (255, 255, 255))
    return cv


def b5_litter(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#3aa8ff', '#c8ecff', vignette=0.25)
    box(cv, 0, 600, 900, 500, ramp('#e8d090', '#c0a860', '#fff0b0'), r=0, ow=0, shadow=0)   # beach sand
    n = int(np.clip(lt / (dur * 0.5), 0, 1) * 18)
    rr = np.random.default_rng(5)
    for j in range(n):
        ringtab(cv, rr.uniform(-480, 480), rr.uniform(220, 880), 0.55, ang=rr.uniform(0, 6.3))
    if lt > dur * 0.5:                                                        # a cut finger with a bandage
        hand(cv, 0, -280, 1.4)
        box(cv, -42, -340, 34, 22, ramp('#ffd8b0', '#e0b080', '#fff0d8'), r=10, ow=4)
        disc(cv, -42, -340, 6, RED, ow=0, shadow=0)
        hook_text(cv, 'OUCH!', lt, y=-800, size=170, color=(255, 90, 80), pop_t=dur * 0.5)
    else:
        hook_text(cv, 'LITTER', lt, y=-800, size=170, color=(255, 255, 255), pop_t=0.1)
    return cv


def b6_gulp(lt, dur, T):
    cv = Canvas(0, 200, 1.0)
    cv.background('#ff5a3a', '#6a1a2a', vignette=0.35)
    k = float(np.clip(lt / (dur * 0.35), 0, 1))
    can(cv, 140, 640, 0.9, CANR)
    if k < 1:                                                                 # the tab dropped into the can
        ringtab(cv, 140, -200 + 520 * ease(k), 0.5, ang=k * 6)
    else:
        for j in range(4):
            u = (T * 1.2 + j / 4) % 1
            disc(cv, 140 + 20 * np.sin(T * 3 + j), 340 - 200 * u, 10, ramp('#ffffff'), ow=2, alpha=1 - u)
    guy(cv, -260, 760, 0.85, face='shock' if lt > dur * 0.55 else 'drink', arms=(reach(-1, 400, -560, bend=1), (12, 0)))
    if lt > dur * 0.4:
        hook_text(cv, 'GULP!', lt, y=-800, size=170, color=(255, 236, 80), pop_t=dur * 0.4)
    if lt > dur * 0.6:
        sbadge(cv, 'MEDICAL PROBLEM', -520, (255, 200, 190))
    return cv


def b7_xray(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#0a1a3a', '#020814', vignette=0.5)
    box(cv, 0, 0, 420, 620, ramp('#0a2a5a', '#06183a', '#1a3a7a'), r=30, ow=6)
    for j in range(7):                                                        # ribs and spine
        y = -360 + j * 100
        line(cv, [(-40, y), (-300, y + 70)], 18, XRAY, a=0.6)
        line(cv, [(40, y), (300, y + 70)], 18, XRAY, a=0.6)
    line(cv, [(0, -500), (0, 400)], 34, XRAY, a=0.7)
    ringtab(cv, 90, 120, 0.35, ang=0.7)                                       # the tab, faint
    mx = 90 + 160 * np.cos(T * 1.5); my = 120 + 120 * np.sin(T * 1.9)
    disc(cv, mx, my, 120, ramp('#c8ecff'), ow=8, alpha=0.25)
    line(cv, [(mx + 85, my + 85), (mx + 200, my + 200)], 30, ALU2, ow=5)
    hook_text(cv, 'HARD TO SEE', lt, y=-800, size=150, color=(154, 220, 255), pop_t=0.1)
    return cv


def b8_patent(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#2ad88a', '#0a5a4a', vignette=0.3)
    box(cv, 0, 80, 400, 560, PAPER, r=12, ow=6)
    label(cv, 'PATENT', 0, -400, 110, (60, 50, 40), stroke=0)
    for j in range(4):
        line(cv, [(-320, 520 + j * 0), (320, 520)], 4, ramp('#a89878'), a=0.0)
    lid(cv, 0, 60, 0.85, T, tab='stay', open_=0.5 + 0.5 * np.sin(T * 3))      # the tab pushing in, over and over
    for j in range(3):
        line(cv, [(-320, 420 + j * 50), (320, 420 + j * 50)], 6, ramp('#a89878'))
    k = float(np.clip((lt - dur * 0.5) / 0.3, 0, 1))
    if k > 0:
        ang = -0.25
        box(cv, 230, -230, 170 * ease(k), 70 * ease(k), RED, r=20, ow=5, alpha=0.9)
        label(cv, '1976', 230, -230, 100 * ease(k), (255, 255, 255))
    hook_text(cv, 'STAY ON TAB', lt, y=-800, size=140, color=(255, 255, 255), pop_t=0.1)
    return cv


def b9_leftover(lt, dur, T):
    cv = Canvas(0, 100, 1.0)
    cv.background('#ffb03a', '#ff5a6a', vignette=0.25)
    op = float(np.clip(lt / (dur * 0.35), 0, 1))
    g = float(np.clip((lt - dur * 0.45) / 0.3, 0, 1))
    lid(cv, 0, 200, 1.35, T, tab='stay', open_=1.0 if op > 0.6 else op, glow=g * (0.7 + 0.3 * np.sin(T * 5)))
    if op < 1:
        hand(cv, 60, 620 - 200 * op, 1.2)
    if g > 0:
        label(cv, 'LEFTOVER', 0, -380, 120, (255, 236, 80))
        hook_text(cv, 'FROM THE RING', lt, y=-800, size=112, color=(255, 255, 255), pop_t=dur * 0.45)
    else:
        hook_text(cv, 'NO MORE TRASH', lt, y=-800, size=130, color=(154, 255, 190), pop_t=0.1)
    return cv


def b10_scar(lt, dur, T):
    cv = Canvas(0, 100, 1.0 + 0.05 * ease(np.clip(lt / dur, 0, 1)))
    cv.background('#7a3aff', '#ff3a8a', vignette=0.25)
    g = 0.7 + 0.3 * np.sin(T * 5)
    lid(cv, 0, 200, 1.35, T, tab='stay', open_=1.0, glow=g)
    k = float(np.clip(lt / (dur * 0.3), 0, 1))
    if lt < dur * 0.45:
        straw(cv, 20, 308, 0.9, ang=0.2, a=1.0)
        x_mark(cv, 0, 0, 200, ease(k))
    else:
        hook_text(cv, "IT'S A SCAR", lt, y=-800, size=150, color=(255, 236, 80), pop_t=dur * 0.45)
    return cv


BEATS = [hype(b0_straw, (0.6,), speed=True), hype(b1_churchkey, (-0.6,)), hype(b2_picnic, (-0.35,)), hype(b3_car, (0.1,)),
         hype(b4_rip, (-0.5,), speed=True), hype(b5_litter, (-0.5,)), hype(b6_gulp, (-0.4,)), hype(b7_xray, (0.1,)),
         hype(b8_patent, (-0.5,)), hype(b9_leftover, (-0.45,)), hype(b10_scar, (-0.45,))]

if __name__ == '__main__':
    run(BEATS)

#!/usr/bin/env python3
"""How to stop a crying baby: the 'transport response' (Dec 11 2026: the #1 most-viewed US Short of the day on clip-short.com
was a toddler trying everything to stop a baby crying).
Hyped look (owner, Nov 21): vivid colour, flash + punch + confetti on the big hits.
Opens on a mom already walking fast with a wailing baby, tears flying. Then: a mother mouse carries her pup and it goes still;
lions, monkeys, dogs do it too, the 'transport response'; why: moms carry babies to escape predators; a crying baby gives them
away, so they hold still; the study: 21 moms walk their crying babies for 5 minutes; every baby stopped crying, about half fell
asleep; sitting while holding did nothing; laid down, more than 1 in 3 woke within 20 seconds; payoff: walk 5, sit and hold 8,
then lay down; a trick older than people.
Facts: RIKEN press release (Sep 14 2022: 5 min of walking, all babies stopped crying and heart rates dropped, about half asleep;
sitting/holding not calming; wake if put down before ~8 min asleep; carry 5 min then sit 5-8 min). ScienceDaily (Sep 13 2022,
Current Biology: 21 infants; nearly half asleep; more than one-third alert again within 20 s of lying down; transport response in
mice, dogs, monkeys, humans). Scientific American podcast (21 moms; mice, rats, lions, monkeys; carried young stop fidgeting and
keep quiet; parents carry infants to escape emergencies like an encroaching predator)."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from body import *          # noqa: F401,F403
from cullcity import hype

BLANK = ramp('#9ad0ff', '#5a9ae0', '#d0ecff')
PINKB = ramp('#ffb0d0', '#e07aa8', '#ffe0ee')
BSKIN = ramp('#ffcfaa', '#e8a07a', '#ffe8d4')
MOUSEC = ramp('#a8a8b8', '#70707e', '#d0d0dc')
PINK = ramp('#ffa0b8', '#e07090', '#ffd0dc')
LIONC = ramp('#f0b040', '#b07a20', '#ffd880')
MANE = ramp('#c8601a', '#8a3a0a', '#e8902a')
MONKC = ramp('#8a5a3a', '#5a3a1a', '#b08060')
DOGC = ramp('#e8c090', '#b08a5a', '#fff0d0')
WOOD = ramp('#c88a4a', '#8a5a2a', '#e8b070')
MOMTOP = ramp('#ff5a8a', '#c02a5a', '#ff9ab8')
TEAR = ramp('#6ac8ff', '#2a8ae0', '#d0f0ff')


def W2(cv, sx, sy):
    return cv.cx + sx / cv.zoom, cv.cy + sy / cv.zoom


def slabel(cv, txt, sx, sy, size, col, a=1.0):
    x, y = W2(cv, sx, sy); label(cv, txt, x, y, size / cv.zoom, col, a=a)


def sbadge(cv, txt, sy, col):
    x, y = W2(cv, 0, sy); badge(cv, txt, y=y, col=col, x=x)


def baby(cv, x, y, s, T, cry=0.0, sleep=False, blank=BLANK, tears=True):
    """a swaddled baby, head to the left: cry 0..1 (scrunched face, open mouth, tears), sleep = closed eyes + Zzz"""
    cv.shape(ellipse(x + 40 * s, y + 10 * s, 120 * s, 70 * s), (x - 90 * s, y - 70 * s, x + 170 * s, y + 90 * s), blank, ow=4)
    line(cv, [(x + 10 * s, y - 50 * s), (x + 30 * s, y + 70 * s)], 8 * s, ramp('#ffffff'), a=0.6)
    hx, hy = x - 70 * s, y - 10 * s
    disc(cv, hx, hy, 66 * s, BSKIN, ow=4)
    disc(cv, hx + 10 * s, hy - 52 * s, 16 * s, BSKIN, ow=3)                 # tuft
    if sleep:
        for ex in (-24, 22):
            pts = [(hx + (ex - 12) * s, hy - 8 * s), (hx + ex * s, hy - 2 * s), (hx + (ex + 12) * s, hy - 8 * s)]
            line(cv, pts, 5 * s, DARK)
        for j in range(3):                                                    # Zzz drifting up
            u = (T * 0.5 + j / 3) % 1
            label(cv, 'z', hx + 60 * s + 40 * u * s, hy - 90 * s - 160 * u * s, (40 + 20 * j) * s, (255, 255, 255), a=1 - u)
    elif cry > 0.3:
        for ex in (-24, 22):                                                  # squeezed eyes > <
            sd = -1 if ex < 0 else 1
            line(cv, [(hx + (ex - 12 * sd) * s, hy - 18 * s), (hx + (ex + 6 * sd) * s, hy - 8 * s), (hx + (ex - 12 * sd) * s, hy + 0 * s)], 5 * s, DARK)
        m = 0.7 + 0.3 * np.sin(T * 14)
        cv.shape(ellipse(hx, hy + 30 * s, 22 * s, 20 * s * m * cry), (hx - 30 * s, hy + 5 * s, hx + 30 * s, hy + 55 * s), ramp('#a02a3a'), ow=3)
        if tears:
            for sd in (-1, 1):                                                # tears flying off both sides
                for j in range(3):
                    u = (T * 2.2 + j / 3) % 1
                    tx = hx + sd * (40 + 120 * u) * s; ty = hy - 10 * s - 80 * u * s + 160 * u * u * s
                    disc(cv, tx, ty, 11 * s * (1 - 0.4 * u), TEAR, ow=2)
            for j in range(3):                                                # wail lines
                a = -2.2 + j * 0.5
                r0, r1 = 90 * s, (130 + 20 * np.sin(T * 12 + j)) * s
                line(cv, [(hx + r0 * np.cos(a), hy + r0 * np.sin(a)), (hx + r1 * np.cos(a), hy + r1 * np.sin(a))], 7 * s, ramp('#ffffff'), a=cry)
    else:
        for ex in (-24, 22):
            disc(cv, hx + ex * s, hy - 10 * s, 7 * s, DARK, ow=0, shadow=0)
        line(cv, [(hx - 12 * s, hy + 26 * s), (hx, hy + 32 * s), (hx + 12 * s, hy + 26 * s)], 5 * s, DARK)
    disc(cv, hx - 40 * s, hy + 14 * s, 12 * s, PINK, ow=0, shadow=0, alpha=0.6)


def mom(cv, x, y, s, T, face='worried', bob=0.0):
    """mom holding a baby at her chest"""
    guy(cv, x, y + bob, s, face=face, woman=True, shirt=MOMTOP,
        arms=(reach(-1, -10, -470, bend=1), reach(1, 40, -430, bend=1)))


def mouse(cv, x, y, s, T, pup=0.0, run=0.0):
    """a mouse walking right; pup 0..1 = a pink pup hanging limp from her mouth"""
    for j, lx in enumerate((-60, -20, 40, 80)):                               # legs
        ph = np.sin(T * 14 * run + j * 1.7) * 14 * run
        line(cv, [(x + lx * s, y + 30 * s), (x + (lx + ph) * s, y + 70 * s)], 10 * s, PINK, ow=2)
    pts = [(x - 120 * s + 30 * np.cos(t) * s * 0, 0) for t in range(1)]
    line(cv, [(x - 110 * s, y + 10 * s), (x - 190 * s, y - 10 * s), (x - 260 * s, y + 30 * s)], 9 * s, PINK, ow=2)
    cv.shape(ellipse(x, y, 120 * s, 60 * s), (x - 130 * s, y - 70 * s, x + 130 * s, y + 70 * s), MOUSEC, ow=4)
    hx, hy = x + 120 * s, y - 20 * s
    disc(cv, hx - 20 * s, hy - 50 * s, 34 * s, MOUSEC, ow=3); disc(cv, hx - 20 * s, hy - 50 * s, 20 * s, PINK, ow=0, shadow=0)
    cv.shape(ellipse(hx + 20 * s, hy, 60 * s, 40 * s), (hx - 50 * s, hy - 50 * s, hx + 90 * s, hy + 50 * s), MOUSEC, ow=4)
    disc(cv, hx + 78 * s, hy + 2 * s, 10 * s, PINK, ow=2)
    disc(cv, hx + 24 * s, hy - 12 * s, 8 * s, DARK, ow=0, shadow=0)
    if pup > 0:
        px, py = hx + 50 * s, hy + 70 * s
        sw = (1 - pup) * np.sin(T * 16) * 20 * s
        cv.shape(ellipse(px + sw, py, 30 * s, 46 * s), (px - 40 * s, py - 56 * s, px + 40 * s, py + 56 * s), PINK, ow=3)
        disc(cv, px + sw * 0.5, py - 40 * s, 22 * s, PINK, ow=3)


def animal(cv, kind, x, y, s, T):
    """a parent's head with a baby held in its mouth or arms, hanging still"""
    col = {'lion': LIONC, 'monkey': MONKC, 'dog': DOGC}[kind]
    if kind == 'lion':
        disc(cv, x, y, 130 * s, MANE, ow=4)
    if kind == 'dog':
        for sd in (-1, 1):
            cv.shape(ellipse(x + sd * 90 * s, y + 10 * s, 34 * s, 70 * s), (x + sd * 90 * s - 40 * s, y - 70 * s, x + sd * 90 * s + 40 * s, y + 90 * s), ramp('#8a5a2a'), ow=3)
    if kind == 'monkey':
        for sd in (-1, 1):
            disc(cv, x + sd * 100 * s, y - 10 * s, 34 * s, MONKC, ow=3)
    disc(cv, x, y, 90 * s, col, ow=4)
    if kind == 'monkey':
        cv.shape(ellipse(x, y + 20 * s, 60 * s, 50 * s), (x - 70 * s, y - 40 * s, x + 70 * s, y + 80 * s), ramp('#f0c8a0'), ow=3)
    for sd in (-1, 1):
        disc(cv, x + sd * 32 * s, y - 20 * s, 10 * s, DARK, ow=0, shadow=0)
    disc(cv, x, y + 22 * s, 14 * s, DARK, ow=0, shadow=0)
    cx, cy = x, y + 150 * s                                                   # the baby, hanging calm
    sw = 4 * np.sin(T * 2) * s
    disc(cv, cx + sw, cy, 52 * s, col, ow=3)
    for sd in (-1, 1):
        line(cv, [(cx + sd * 18 * s + sw, cy - 6 * s), (cx + sd * 30 * s + sw, cy - 4 * s)], 4 * s, DARK)


def bushes(cv, y, eyes=0.0, T=0.0, look=0.0):
    for j in range(7):
        disc(cv, -540 + j * 180, y + 30 * (j % 2), 150, ramp('#1a5a3a', '#0a3a1a', '#2a8a5a'), ow=4)
    if eyes > 0:
        for k, ex in enumerate((-280, 300)):
            ox = look * 14
            blink = 1.0 if (T * 0.7 + k * 0.4) % 1 > 0.07 else 0.15
            for sd in (-1, 1):
                cv.glow(circle(ex + sd * 34 + ox, y - 10, 12), (ex - 200, y - 200, ex + 200, y + 200), '#ffe040', 30, eyes)
                cv.shape(ellipse(ex + sd * 34 + ox, y - 10, 16, 14 * blink), (ex - 80, y - 40, ex + 80, y + 20), ramp('#ffe040'), ow=2, alpha=eyes)


def timer(cv, x, y, secs, col=(255, 255, 255), s=1.0):
    box(cv, x, y, 170 * s, 80 * s, ramp('#1a1a28'), r=24 * s, ow=5)
    m, sec = int(secs // 60), int(secs % 60)
    label(cv, '%d:%02d' % (m, sec), x, y, 100 * s, col, stroke=0)


def ground(cv, y, col=ramp('#6ad86a', '#3aa84a', '#9af09a')):
    box(cv, 0, y + 400, 900, 400, col, r=0, ow=0, shadow=0)


def tree(cv, x, y, s=1.0):
    line(cv, [(x, y), (x, y - 220 * s)], 30 * s, WOOD, ow=4)
    disc(cv, x, y - 280 * s, 110 * s, ramp('#3ac86a', '#1a8a4a', '#7af0a0'), ow=4)


# ---------------------------------------------------------------- beats
def b0_walk(lt, dur, T):
    """Frame one: mom already walking fast with a wailing baby, the park sliding past. Runs on lt only (the loop beat reuses it)."""
    cv = Canvas(0, 260, 1.0)
    cv.background('#ff9ac8', '#ffe0a0', vignette=0.25)
    ground(cv, 620)
    off = (lt * 380) % 520
    for j in range(4):                                                        # trees and path stones sliding by
        tree(cv, 700 - off - j * 520 + 260, 640, 1.4)
    for j in range(8):
        x = 600 - (lt * 380 + j * 160) % 1280
        box(cv, x, 700, 50, 14, ramp('#e8d8b0'), r=10, ow=2)
    bob = -abs(np.sin(lt * 6)) * 18
    mom(cv, 0, 900, 1.15, T, face='worried', bob=bob)
    baby(cv, 40, 900 - 470 * 1.15 + bob, 1.25, lt, cry=1.0)
    hook_text(cv, '5 MINUTES', lt, y=-800, size=150, color=(255, 255, 255), pop_t=-10.0)
    return cv


def b1_mouse(lt, dur, T):
    cv = Canvas(0, 380, 1.0)
    cv.background('#8a5aff', '#2a1a6a', vignette=0.3)
    ground(cv, 350, ramp('#c8a070', '#8a6a40', '#e8c890'))
    k = ease(np.clip((lt - dur * 0.25) / (dur * 0.3), 0, 1))
    x = -220 + 200 * ease(np.clip(lt / dur, 0, 1))
    mouse(cv, x, 220, 2.0, T, pup=0.3 + 0.7 * k, run=0.6)
    hr = 1.0 - 0.6 * k                                                        # pup's heartbeat slowing
    beat = (np.sin(T * 10 * hr) > 0.7) * 1.0
    disc(cv, 300, -260, 60 + 14 * beat, ramp('#ff4a6a'), ow=4)
    label(cv, 'PUP', 300, -150, 56, WHT)
    if k > 0.5:
        hook_text(cv, 'STILL', lt, y=-800, size=160, color=(255, 236, 80), pop_t=dur * 0.45)
    return cv


def b2_animals(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#ffb03a', '#ff5a6a', vignette=0.25)
    for i, (kind, x, y) in enumerate((('lion', -250, -470), ('monkey', 250, -420), ('dog', 0, -60))):
        k = ease(np.clip((lt - i * 0.45) / 0.35, 0, 1))
        if k > 0:
            animal(cv, kind, x, y + 60 * (1 - k), 1.45 * (0.6 + 0.4 * k), T)
    a = float(np.clip((lt - dur * 0.55) / 0.3, 0, 1))
    if a > 0:
        sbadge(cv, 'TRANSPORT RESPONSE', 620, (255, 255, 255))
    hook_text(cv, 'ALL MAMMALS', lt, y=-800, size=130, color=(255, 255, 255), pop_t=0.1)
    return cv


def b3_danger(lt, dur, T):
    cv = Canvas(0, 330, 1.0)
    cv.background('#1a2a5a', '#06081a', vignette=0.45)
    ground(cv, 520, ramp('#2a4a3a', '#1a2a20', '#3a6a4a'))
    bushes(cv, 200, eyes=float(np.clip((lt - 0.4) / 0.4, 0, 1)), T=T, look=np.sin(T))
    x = -700 + 1500 * ((lt / dur) % 1)                                        # mama mouse sprinting past with her pup
    mouse(cv, x, 470, 1.5, T, pup=1.0, run=1.4)
    for j in range(4):
        line(cv, [(x - 180 - j * 40, 440 + j * 22), (x - 320 - j * 40, 440 + j * 22)], 6, flat(hexc('#ffffff')), a=0.5)
    hook_text(cv, 'RUN!', lt, y=-800, size=180, color=(255, 90, 80), pop_t=dur * 0.35)
    return cv


def b4_quiet(lt, dur, T):
    cv = Canvas(0, 330, 1.0)
    cv.background('#1a2a5a', '#06081a', vignette=0.45)
    ground(cv, 520, ramp('#2a4a3a', '#1a2a20', '#3a6a4a'))
    loud = lt < dur * 0.5
    bushes(cv, 120, eyes=1.0, T=T, look=(1.0 if loud else 0.0))
    mouse(cv, -60, 450, 1.8, T, pup=1.0 if not loud else 0.2, run=0.0)
    if loud:                                                                  # the pup squeaks: rings going out
        for j in range(3):
            u = (lt * 1.5 + j / 3) % 1
            pts = [(120 + 300 * u * np.cos(t), 560 + 300 * u * np.sin(t)) for t in np.linspace(-np.pi, 0, 30)]
            line(cv, pts, 8, flat(hexc('#ff5a5a')), a=1 - u)
        slabel(cv, 'SQUEAK!', 0, 120, 100, (255, 120, 110))
    else:
        hook_text(cv, 'SHHH', lt, y=-800, size=170, color=(154, 240, 255), pop_t=dur * 0.5)
    return cv


def b5_study(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#2ab8ff', '#c8f4ff', vignette=0.2)
    n = int(np.clip(lt / (dur * 0.4), 0, 1) * 21)
    for j in range(min(n, 21)):                                               # 21 moms walking
        x = -420 + (j % 7) * 140; y = -260 + (j // 7) * 260
        b = -abs(np.sin(T * 6 + j)) * 10
        box(cv, x, y + b, 34, 70, MOMTOP, r=30, ow=3)
        disc(cv, x, y - 100 + b, 34, SKIN, ow=3)
        disc(cv, x + 14, y - 10 + b, 22, BLANK, ow=2)
    slabel(cv, '%d MOMS' % n, 0, -800, 130, (255, 236, 80))
    timer(cv, 0, 600, 300 * float(np.clip((lt - dur * 0.35) / (dur * 0.6), 0, 1)))
    slabel(cv, 'WALKING', 0, 720, 70, WHT)
    return cv


def b6_stop(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#2ad88a', '#0a5a6a', vignette=0.3)
    k = float(np.clip(lt / (dur * 0.4), 0, 1))
    for j in range(6):
        x = -250 + (j % 2) * 500; y = -420 + (j // 2) * 360
        crying = k < (j + 1) / 7
        asleep = (not crying) and j % 2 == 0 and lt > dur * 0.5
        baby(cv, x, y, 0.85, T + j, cry=1.0 if crying else 0.0, sleep=asleep)
    hook_text(cv, 'ALL STOPPED', lt, y=-800, size=140, color=(255, 255, 255), pop_t=dur * 0.4)
    if lt > dur * 0.5:
        sbadge(cv, 'HALF ASLEEP', 680, (255, 236, 80))
    return cv


def b7_sit(lt, dur, T):
    cv = Canvas(0, 300, 1.0)
    cv.background('#ff5a3a', '#6a1a2a', vignette=0.35)
    ground(cv, 700, ramp('#c89a6a', '#8a6a40', '#e8c090'))
    box(cv, 0, 380, 230, 40, WOOD, r=14, ow=5)                                # the chair
    box(cv, 0, 60, 40, 300, WOOD, r=14, ow=5)
    for sx in (-200, 200):
        line(cv, [(sx, 400), (sx, 700)], 24, WOOD, ow=4)
    for sd in (-1, 1):                                                        # seated legs
        box(cv, sd * 50 + 90, 350, 70, 34, JEANS, r=20, ow=4)
        box(cv, sd * 50 + 150, 520, 34, 150, JEANS, r=20, ow=4)
    guy(cv, 0, 620, 0.95, face='worried', woman=True, shirt=MOMTOP, legs=False,
        arms=(reach(-1, -10, -470, bend=1), reach(1, 40, -430, bend=1)))
    baby(cv, 40, 620 - 450, 1.1, T, cry=1.0)
    x_k = float(np.clip((lt - dur * 0.4) / 0.25, 0, 1))
    if x_k > 0:
        for sd in (-1, 1):
            line(cv, [(-260 * x_k, -120 - 260 * x_k * sd), (260 * x_k, -120 + 260 * x_k * sd)], 36, ramp('#e2483d'), ow=4)
    hook_text(cv, 'SITTING?', lt, y=-800, size=150, color=(255, 236, 80), pop_t=0.1)
    if lt > dur * 0.45:
        slabel(cv, 'NOPE', 0, 800, 120, (255, 200, 190))
    return cv


def b8_crib(lt, dur, T):
    cv = Canvas(0, 330, 1.0)
    cv.background('#3a3a8a', '#0a0a2a', vignette=0.4)
    for j in range(20):                                                       # night stars
        dot(cv, -520 + (j * 157) % 1040, -900 + (j * 97) % 700, 5, flat(hexc('#ffffff')), a=0.5 + 0.5 * np.sin(T * 2 + j))
    box(cv, 0, 360, 420, 40, WOOD, r=12, ow=5)                                # the crib
    for j in range(11):
        line(cv, [(-400 + j * 80, 120), (-400 + j * 80, 360)], 14, WOOD, ow=3)
    line(cv, [(-420, 120), (420, 120)], 22, WOOD, ow=4)
    for sx in (-410, 410):
        line(cv, [(sx, 100), (sx, 620)], 26, WOOD, ow=4)
    k = ease(np.clip(lt / (dur * 0.3), 0, 1))
    awake = lt > dur * 0.55
    baby(cv, 0, -200 + 480 * k, 1.1, T, cry=1.0 if awake else 0.0, sleep=not awake, blank=PINKB)
    timer(cv, 0, -280, 20 * float(np.clip((lt - dur * 0.3) / (dur * 0.25), 0, 1)), col=(255, 120, 110))
    if awake:
        hook_text(cv, 'AWAKE!', lt, y=-800, size=160, color=(255, 90, 80), pop_t=dur * 0.55)
        sbadge(cv, '1 IN 3', 760, (255, 236, 80))
    return cv


def b9_recipe(lt, dur, T):
    cv = Canvas(0, 0, 1.0 + 0.04 * ease(np.clip(lt / dur, 0, 1)))
    cv.background('#ff7ad0', '#7a3aff', vignette=0.25)
    steps = [('WALK', '5 MIN', '#2ad88a'), ('SIT', '8 MIN', '#ffb03a'), ('BED', 'ZZZ', '#6ab0ff')]
    k = float(np.clip(lt / (dur * 0.6), 0, 1))
    for i, (a, b, c) in enumerate(steps):
        on = k * 3 > i
        y = -460 + i * 260
        box(cv, 0, y, 360, 100, ramp(c if on else '#4a3a7a'), r=30, ow=5)
        label(cv, a, -150, y, 90, WHT)
        label(cv, b, 170, y, 80, (255, 255, 255) if on else (160, 150, 190))
        if i < 2:
            pts = [(0, y + 110), (-30, y + 140), (30, y + 140)]
            cv.shape(poly([(-30, y + 112), (30, y + 112), (0, y + 150)]), (-40, y + 100, 40, y + 160), ramp('#ffffff'), ow=3)
    baby(cv, 30, 540, 1.3, T, sleep=lt > dur * 0.55, cry=0.0)
    hook_text(cv, '5 + 8', lt, y=-800, size=180, color=(255, 236, 80), pop_t=0.2)
    return cv


BEATS = [hype(b0_walk, (0.5,), speed=True), hype(b1_mouse, (-0.45,)), hype(b2_animals, (-0.55,)), hype(b3_danger, (-0.35,), speed=True),
         hype(b4_quiet, (-0.5,)), hype(b5_study, (-0.4,)), hype(b6_stop, (-0.4,)), hype(b7_sit, (-0.4,)),
         hype(b8_crib, (-0.55,)), hype(b9_recipe, (0.2, -0.6))]

if __name__ == '__main__':
    run(BEATS)

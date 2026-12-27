#!/usr/bin/env python3
"""Babies learning in 2027 (Generation Beta) - 26 s. Hyped look (owner, Nov 21): vivid colour, flash + punch + confetti.
Opens on a baby with the sounds of the world's languages already flying into its ears.
Then: 2027 babies are Generation Beta, many will see the next century; they grow up with AI in almost everything; by the first
birthday they only keep the sounds they hear at home; payoff: Kuhl's 2003 study, 9-month-old American babies taught Mandarin
by real people learned it, babies who got the same people on a screen did not - so a baby's best teacher is you.
Facts: McCrindle via CBC / Fox / NBC (Gen Beta born 2025-2039, many live to see the 22nd century, AI embedded in everyday life).
UW I-LABS (babies tell apart the sounds of all languages until 6-8 months, lose it by 10-12 months). Kuhl, Tsao & Liu, PNAS
2003 (9-month-olds, 12 live Mandarin sessions = learning; DVD or audio of the same speakers = no learning).
No real people are shown; the scientist and parents are generic figures."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from body import *          # noqa: F401,F403
from cullcity import hype
from rocksleep import rot, rrect

SKIN = ramp('#f6c4a0', '#d4966e', '#ffe0c8')
ONESIE = ramp('#7ac8ff', '#3a8ad8', '#c0e8ff')
CHEEK = ramp('#ff8aa0')
GOLD = (255, 220, 60)
WHITE = (255, 255, 255)
SOUNDS = ['LA', 'RA', 'Ñ', 'Ü', 'TH', 'ZH', 'Ö', 'CH', 'Ç', 'Ø', 'Ł', 'É']
BUB = ['#ff5a7a', '#ffd21a', '#3af0a0', '#3ac0ff', '#b46aff', '#ff8a2a']


def ell(cv, x, y, rx, ry, rmp, ow=4, alpha=1.0):
    cv.shape(ellipse(x, y, rx, ry), (x - rx - 8, y - ry - 8, x + rx + 8, y + ry + 8), rmp, ow=ow, alpha=alpha)


def sitbaby(cv, x, y, s, T, mouth=0.0, look=0.0, ear_glow=0.0, blink=False, wow=False, onesie=ONESIE):
    """a sitting baby, feet on y: mouth 0..1 open, look -1..1 eyes left/right, ear_glow lights its ears"""
    bob = 4 * s * np.sin(T * 3)
    ell(cv, x - 52 * s, y - 18 * s, 44 * s, 24 * s, SKIN)                     # legs
    ell(cv, x + 52 * s, y - 18 * s, 44 * s, 24 * s, SKIN)
    ell(cv, x, y - 80 * s + bob, 82 * s, 78 * s, onesie, ow=5)               # body
    sw = 10 * s * np.sin(T * 5)
    ell(cv, x - 88 * s, y - 96 * s + sw + bob, 24 * s, 40 * s, SKIN)        # arms
    ell(cv, x + 88 * s, y - 96 * s - sw + bob, 24 * s, 40 * s, SKIN)
    hy = y - 225 * s + bob
    for ex in (-1, 1):                                                       # ears
        if ear_glow > 0:
            cv.glow(circle(x + ex * 98 * s, hy + 5 * s, 24 * s), (x + ex * 98 * s - 120 * s, hy - 115 * s, x + ex * 98 * s + 120 * s, hy + 125 * s),
                    '#ffe060', 70 * s, 0.7 * ear_glow)
        disc(cv, x + ex * 98 * s, hy + 5 * s, 24 * s, SKIN, ow=4)
    disc(cv, x, hy, 100 * s, SKIN, ow=5)                                     # head
    line(cv, [(x - 10 * s, hy - 95 * s), (x + 5 * s, hy - 125 * s), (x + 25 * s, hy - 112 * s)], 9 * s, ramp('#8a5a3a'))   # hair curl
    for ex in (-1, 1):
        ell(cv, x + ex * 58 * s, hy + 30 * s, 20 * s, 12 * s, CHEEK, ow=0, alpha=0.6)
        if blink:
            line(cv, [(x + ex * 36 * s - 12 * s, hy - 10 * s), (x + ex * 36 * s + 12 * s, hy - 10 * s)], 5 * s, ramp('#2a1a14'))
        else:
            r = 17 * s if wow else 14 * s
            disc(cv, x + ex * 36 * s, hy - 10 * s, r, ramp('#2a1a14'), ow=0, shadow=0)
            disc(cv, x + ex * 36 * s + 4 * s + look * 5 * s, hy - 15 * s, 5 * s, ramp('#ffffff'), ow=0, shadow=0)
    if mouth > 0.05:
        ell(cv, x, hy + 45 * s, 18 * s, 14 * s * mouth + 4 * s, ramp('#8a2a3a'), ow=3)
    else:
        line(cv, [(x - 18 * s, hy + 40 * s), (x, hy + 50 * s), (x + 18 * s, hy + 40 * s)], 5 * s, ramp('#8a3a3a'))


def bubble(cv, x, y, txt, col, s=1.0, a=1.0):
    disc(cv, x, y, 52 * s, flat(hexc(col)), ow=5, alpha=a)
    tri = [(x - 18 * s, y + 38 * s), (x + 6 * s, y + 40 * s), (x - 28 * s, y + 66 * s)]
    cv.shape(poly(tri), pbox(tri, 4), flat(hexc(col)), ow=0, alpha=a)
    label(cv, txt, x, y, 48 * s, WHITE, a=a)


def globe(cv, x, y, r, T):
    disc(cv, x, y, r, ramp('#3a8ae8', '#1a4aa8', '#8ac8ff'), ow=6)
    for j in range(4):                                                        # continents sliding round
        u = ((T * 0.08 + j / 4) % 1) * 2 - 1
        if abs(u) < 0.9:
            cx = x + u * r * 0.85
            ell(cv, cx, y + (j - 1.5) * r * 0.35, r * 0.28 * (1 - u * u) ** 0.5 + 6, r * 0.2, ramp('#4ac06a', '#2a8a44', '#8ae0a0'), ow=3)
    ell(cv, x - r * 0.35, y - r * 0.4, r * 0.3, r * 0.15, ramp('#ffffff'), ow=0, alpha=0.3)


def W2(cv, sx, sy):
    return cv.cx + sx / cv.zoom, cv.cy + sy / cv.zoom


def sbadge(cv, txt, sy, col):
    x, y = W2(cv, 0, sy); badge(cv, txt, y=y, col=col, x=x)


def robot(cv, x, y, s, T):
    box(cv, x, y, 60 * s, 70 * s, ramp('#e0e8f0', '#a0a8b8', '#ffffff'), r=20 * s, ow=5)
    box(cv, x, y - 120 * s, 70 * s, 50 * s, ramp('#e0e8f0', '#a0a8b8', '#ffffff'), r=22 * s, ow=5)
    box(cv, x, y - 120 * s, 52 * s, 30 * s, ramp('#1a2a3a'), r=12 * s, ow=0, shadow=0)
    on = 0.6 + 0.4 * np.sin(T * 6)
    for ex in (-1, 1):
        disc(cv, x + ex * 22 * s, y - 122 * s, 9 * s, flat(hexc('#3af0ff')), ow=0, shadow=0, alpha=on)
    line(cv, [(x, y - 170 * s), (x, y - 200 * s)], 6 * s, ramp('#a0a8b8'))
    disc(cv, x, y - 205 * s, 10 * s, flat(hexc('#ff3a5a')), ow=3)


def screen(cv, x, y, w, h, inner):
    box(cv, x, y, w + 18, h + 18, ramp('#2a2a34', '#14141a', '#4a4a58'), r=24, ow=6)
    box(cv, x, y, w, h, inner, r=10, ow=0, shadow=0)


# ---------------------------------------------------------------- beats
def b0_hears(lt, dur, T):
    """Frame one: sounds of every language flying into a baby's glowing ears, a globe spinning behind. Runs on lt only."""
    cv = Canvas(0, 0, 1.0 + 0.03 * np.sin(lt * 0.8))
    cv.background('#2a1a6a', '#ff6aa8', vignette=0.3)
    globe(cv, 0, -400, 260, lt)
    for j in range(12):                                                       # bubbles flying in from all sides
        u = ((lt * 0.55 + j / 12) % 1)
        a0 = j / 12 * 2 * np.pi + 0.3
        R = 620 * (1 - ease(u))
        tx = -98 * 1.15 if np.cos(a0) < 0 else 98 * 1.15
        x = tx + R * np.cos(a0)
        y = -20 + R * np.sin(a0) * 0.9
        bubble(cv, x, y, SOUNDS[j], BUB[j % 6], s=0.7 + 0.5 * (1 - u), a=min(1.0, 4 * (1 - u)))
    sitbaby(cv, 0, 290, 1.15, lt, mouth=0.4 + 0.3 * np.sin(lt * 4), look=np.sin(lt * 2), ear_glow=0.7 + 0.3 * np.sin(lt * 9),
            blink=((lt + 1.3) % 2.6) < 0.1, wow=True)
    hook_text(cv, 'HEARS IT ALL!', lt, y=-800, size=120, color=(255, 236, 80), pop_t=-10.0)
    return cv


def b1_beta(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#0a3a6a', '#2a7ac0', vignette=0.3)
    k = ease(np.clip(lt / 0.5, 0, 1))
    line(cv, [(-440, -300), (-440 + 880 * k, -300)], 22, ramp('#ffd21a'), ow=4)    # timeline 2025-2039
    for j, (yr, xx) in enumerate((('2025', -440), ('2039', 440))):
        if k > 0.2 + 0.6 * j:
            disc(cv, xx, -300, 26, ramp('#ffffff'), ow=4)
            label(cv, yr, xx, -380, 64, WHITE)
    px = -440 + 880 * 2 / 14
    if k > 0.4:
        cv.glow(circle(px, -300, 30), (px - 140, -440, px + 140, -160), '#ff5a7a', 80, 0.8)
        disc(cv, px, -300, 34, ramp('#ff5a7a', '#c02a4a', '#ff9ab0'), ow=5)
        label(cv, '2027', px + 40, -200, 74, GOLD)
    m = ease(np.clip((lt - 1.6) / 0.6, 0, 1))
    sitbaby(cv, -200, 270, 0.6, T, mouth=0.2, blink=(T % 2.2) < 0.1)
    if m > 0:                                                                  # the next century
        line(cv, [(-60, 120), (-60 + 200 * m, 120)], 16, ramp('#ffffff'), ow=3)
        rrect(cv, 270, 100, 0.06, 0, 0, 150 * m, 100 * m, ramp('#ffffff', '#e0e0e8', '#ffffff'))
        label(cv, '2100s', 270, 100, 90 * m, (200, 40, 50), stroke=0)
    sbadge(cv, 'GENERATION BETA', -560, (255, 236, 80))
    return cv


def b2_ai(lt, dur, T):
    cv = Canvas(0, 0, 1.0 + 0.05 * ease(np.clip(lt / dur, 0, 1)))
    cv.background('#0a1a3a', '#3a2a8a', vignette=0.35)
    for j in range(8):                                                         # circuit lines
        y = -700 + j * 140
        line(cv, [(-600, y), (-200 + 60 * j % 300, y), (-120 + 60 * j % 300, y + 60), (600, y + 60)], 4, ramp('#3af0ff'), a=0.25)
    robot(cv, -330, 120, 0.9, T)
    screen(cv, 330, -100, 140, 95, ramp('#3af0ff', '#1a8ab0', '#aaffff'))       # a tablet
    label(cv, 'AI', 330, -100, 120, (20, 40, 80), stroke=0)
    disc(cv, 360, 200, 58, ramp('#3a3a48', '#1a1a24', '#5a5a6a'), ow=5)        # a smart speaker
    on = 0.5 + 0.5 * np.sin(T * 8)
    ell(cv, 360, 150, 50, 10, flat(hexc('#3af0ff')), ow=0, alpha=on)
    for j in range(6):                                                         # AI chips popping around
        u = (T * 0.8 + j / 6) % 1
        x = -380 + j * 150
        y = -420 - 200 * u
        box(cv, x, y, 52, 34, flat(hexc('#3af0ff')), r=10, ow=4, alpha=1 - u)
        label(cv, 'AI', x, y, 46, (10, 30, 60), stroke=0, a=1 - u)
    sitbaby(cv, 0, 270, 0.8, T, mouth=0.5 + 0.3 * np.sin(T * 5), look=np.sin(T * 3), wow=True, blink=(T % 2.0) < 0.1)
    hook_text(cv, 'AI EVERYWHERE', lt, y=-800, size=120, color=(255, 255, 255), pop_t=0.3)
    return cv


def b3_home(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#ff9a4a', '#ff5a8a', vignette=0.3)
    house = [(-500, -330), (-380, -450), (-260, -330)]                          # home icon
    cv.shape(poly(house), pbox(house, 6), ramp('#e2483d', '#a82a26', '#ff8070'), ow=5)
    box(cv, -380, -260, 100, 80, ramp('#fff4e0', '#e0c8a0', '#ffffff'), r=8, ow=5)
    box(cv, -380, -230, 26, 50, ramp('#8a5a3a'), r=6, ow=3)
    box(cv, 330, 160, 160, 70, ramp('#fff0f4', '#f0c0d0', '#ffffff'), r=24, ow=5)  # birthday cake
    box(cv, 330, 100, 160, 16, ramp('#ff8ab0'), r=10, ow=0, shadow=0)
    box(cv, 330, 20, 14, 60, ramp('#3ac0ff'), r=6, ow=3)
    fl = 1 + 0.15 * np.sin(T * 20)
    cv.glow(circle(330, -55, 14), (250, -140, 410, 30), '#ffd21a', 60, 0.8)
    ell(cv, 330, -55, 14 * fl, 24 * fl, ramp('#ffd21a', '#ff8a2a', '#fff4a0'), ow=3)
    label(cv, '1', 330, 160, 110, (220, 60, 90), stroke=0)
    k = np.clip(lt / (dur * 0.8), 0, 1)
    keep = {0, 4, 8}
    for j in range(12):                                                        # the bubbles that are not from home fall away
        a0 = j / 12 * 2 * np.pi
        x, y = 330 * np.cos(a0) * 0.0 + (-420 + (j % 4) * 280), -620 + (j // 4) * 150
        if j in keep:
            tx, ty = -380 + (j // 4 - 1) * 110, -560
            xx, yy = x + (tx - x) * ease(k), y + (ty - y) * ease(k)
            bubble(cv, xx, yy, SOUNDS[j], BUB[j % 6], s=0.8)
        else:
            fall = 900 * ease(np.clip(k * 1.6 - (j % 5) * 0.08, 0, 1)) ** 2
            bubble(cv, x, y + fall, SOUNDS[j], '#9a8a9a', s=0.8, a=float(np.clip(1 - k * 1.4, 0, 1)))
    sitbaby(cv, -40, 280, 0.75, T, mouth=0.1, look=-0.8, blink=(T % 2.4) < 0.1)
    return cv


def b4_lab(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#e8f4ff', '#a8c8e8', vignette=0.35)
    for j in range(3):                                                         # lab shelf with flasks
        x = -380 + j * 120
        ell(cv, x, -330, 40, 46, ramp(['#3af0a0', '#ff5a7a', '#b46aff'][j], '#4a4a6a', '#ffffff'), ow=4, alpha=0.85)
        box(cv, x, -400, 14, 30, ramp('#d0e0f0'), r=4, ow=3)
    line(cv, [(-520, -270), (-140, -270)], 10, ramp('#8a6a4a'))
    guy(cv, 260, 300, 0.62, face='calm', arms=(reach(-1, -220, -520), reach(1, 160, -360)), coat=True, glasses=True,
        shirt=ramp('#ffffff', '#d8d8e0', '#ffffff'))
    sitbaby(cv, -180, 280, 0.75, T, mouth=0.3, look=0.9, wow=True, blink=(T % 2.1) < 0.1)
    k = ease(np.clip((lt - 0.8) / 0.4, 0, 1))
    if k > 0:
        rrect(cv, 0, -540, -0.05, 0, 0, 190 * k, 80 * k, ramp('#ffd21a', '#c09a10', '#fff0a0'))
        label(cv, 'NI HAO!', 0, -540, 90 * k, (60, 30, 10), stroke=0)
    sbadge(cv, '9 MONTHS OLD', 620, (255, 236, 80))
    hook_text(cv, 'CHINESE TEST', lt, y=-800, size=120, color=(255, 236, 80), pop_t=0.0)
    return cv


def b5_split(lt, dur, T):
    """left: a real person talks with a baby. right: the same person on a screen. only the left baby learns"""
    cv = Canvas(0, 0, 1.0)
    cv.background('#2a1a5a', '#5a3aa8', vignette=0.3)
    box(cv, -270, -60, 262, 640, ramp('#3ac07a', '#1a7a4a', '#7ae0aa'), r=30, ow=5, alpha=0.35)
    box(cv, 270, -60, 262, 640, ramp('#ff5a7a', '#a02a4a', '#ff9ab0'), r=30, ow=5, alpha=0.35)
    t_on = 0.0 if lt > dur * 0.3 else 1.0
    guy(cv, -300, 120, 0.5, face='calm', woman=True, arms=(reach(-1, -160, -420), reach(1, 180, -380)))
    screen(cv, 270, -220, 170, 125, ramp('#bfe8ff', '#7ab0d8', '#e8f8ff'))       # the same person on TV
    disc(cv, 270, -250, 55, SKIN, ow=4)
    ell(cv, 270, -160, 80, 35, ramp('#ff6a8a'), ow=3)
    for ex in (-1, 1):
        disc(cv, 270 + ex * 20, -258, 7, ramp('#2a1a14'), ow=0, shadow=0)
    line(cv, [(250, -228), (270, -220 - 6 * np.sin(T * 12)), (290, -228)], 5, ramp('#8a3a3a'))
    r = ease(np.clip((lt - dur * 0.62) / 0.35, 0, 1))
    sitbaby(cv, -160, 300, 0.55, T, mouth=0.3 + 0.3 * np.sin(T * 6) if r > 0 else 0.2, wow=r > 0, look=-0.9, blink=(T % 2.0) < 0.1)
    sitbaby(cv, 270, 300, 0.55, T, mouth=0.0, look=0.0, blink=(T % 1.4) < 0.3)
    if r > 0:
        disc(cv, -270, -560, 80 * r, ramp('#3ac07a', '#1a7a4a', '#7ae0aa'), ow=6)
        line(cv, [(-310, -560), (-280, -525), (-225, -600)], 18 * r, ramp('#ffffff'), ow=0)
        disc(cv, 270, -560, 80 * r, ramp('#ff3a5a', '#a01a3a', '#ff8a9a'), ow=6)
        line(cv, [(235, -595), (305, -525)], 18 * r, ramp('#ffffff'), ow=0)
        line(cv, [(305, -595), (235, -525)], 18 * r, ramp('#ffffff'), ow=0)
    label(cv, 'REAL', -270, -420, 76, WHITE)
    label(cv, 'SCREEN', 270, -420, 76, WHITE)
    hook_text(cv, 'ONLY ONE WORKED', lt, y=-800, size=96, color=(255, 236, 80), pop_t=dur * 0.62)
    return cv


def b6_you(lt, dur, T):
    cv = Canvas(0, 0, 1.0 + 0.06 * ease(np.clip(lt / dur, 0, 1)))
    cv.background('#ff6aa8', '#ffb04a', vignette=0.3)
    for j in range(12):                                                        # hearts floating up
        u = (T * 0.45 + j / 12) % 1
        x = -480 + (j * 89) % 960
        y = 300 - 1000 * u
        disc(cv, x - 14, y, 18, flat(hexc('#ff3a5a')), ow=3, alpha=1 - u)
        disc(cv, x + 14, y, 18, flat(hexc('#ff3a5a')), ow=3, alpha=1 - u)
        tri = [(x - 31, y + 6), (x + 31, y + 6), (x, y + 40)]
        cv.shape(poly(tri), pbox(tri, 4), flat(hexc('#ff3a5a')), ow=0, alpha=1 - u)
    guy(cv, -170, 320, 0.62, face='calm', woman=True, arms=(reach(-1, -150, -470), reach(1, 330, -380)))
    sitbaby(cv, 60, 110, 0.5, T, mouth=0.5 + 0.3 * np.sin(T * 6), look=-1, wow=True)
    k = ease(np.clip(lt / 0.4, 0, 1))
    label(cv, 'YOU!', 0, -540, 220 * k * (1 + 0.04 * np.sin(T * 8)), GOLD)
    sbadge(cv, 'BEST TEACHER', -380, (255, 255, 255))
    return cv


BEATS = [hype(b0_hears, (0.4,)), hype(b1_beta, (0.5,)), hype(b2_ai, (0.3,)), hype(b3_home, (0.2,)),
         hype(b4_lab, (0.8,)), hype(b5_split, (-0.62,)), hype(b6_you, (0.0,))]

if __name__ == '__main__':
    run(BEATS)

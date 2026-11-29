#!/usr/bin/env python3
"""The Army's Iowa lead azide detonation (Nov 25 2026; 'iowa lead detonation' a top rising YouTube search, vidIQ, Nov 26).
News-level only: what it was, why it had to go, how the town was protected, what the tests found. No how-to details.
Hyped look (owner, Nov 21): vivid colour, flash + punch + confetti on the big hits (none on the scary beats).
Opens on the blast itself: a dirt-and-dust burst behind farm fields, the shockwave rolling, a car driving away. Then: 68
barrels in bunkers for ~20 years; lead azide = the starter explosive that sets off ammo, used since WWI; crystals growing,
so touchy a bump, scrape or cold snap could set it off; crystals on the lids, no opening or moving, blow it up in place; lead
dust is poison, worst for kids; the fortress (two-story sand walls, giant water tanks, foam); the town packs up, windows shut
miles away; 9 a.m., blast pushed into the ground; payoff: air sensors read zero lead, first water tests clean.
Facts: Army.mil (Nov 2026: ~68 drums, >9,700 lb NEW, degraded/crystallized, more sensitive to shock, friction, heat,
vibration; crystals on barrels and lids prevent moving or opening; temperature swings add risk; in-place detonation Nov 25
~9 a.m.; two-story sand HESCO barriers, two walls of 16,000-gallon water tanks, foam, gel blocks, misting; 5-mile relocation
cone). CBS News (Nov 25: ~5 tons; Middletown pop. ~350; used in ammunition since WWI; ~20 years in storage; recrystallization;
blast driven into the ground; EPA zero lead in air at four stations; FEMA all-clear; '100% as planned'). PBS NewsHour (9,500
lb in 68 barrels; initiates munitions). Iowa HHS (Nov 24: windows/doors closed 24-48 h; 'No safe level of lead exposure').
CNN (Nov 28: preliminary tests show no lead in water bodies)."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from body import *          # noqa: F401,F403
from cullcity import hype

DIVE = {}
FIELD_C = ramp('#7ad04a', '#4a9a2a', '#a8f070')
DIRT = ramp('#a8764a', '#6a4a2a', '#d0a070')
SANDC = ramp('#e8c888', '#b89858', '#fff0c0')
BARREL = ramp('#4a7a3a', '#2a4a1a', '#6a9a5a')
CRYST = ramp('#c8f0ff', '#7ac8e8', '#ffffff')
TANKC = ramp('#e8eef6', '#a8b0bc', '#ffffff')
FOAM = ramp('#ffffff', '#d8e4f0', '#ffffff')
DUST = ramp('#b8a890', '#8a7a60', '#e0d4c0')
SKY = ('#5ab8ff', '#d8f0ff')


def W2(cv, sx, sy):
    return cv.cx + sx / cv.zoom, cv.cy + sy / cv.zoom


def slabel(cv, txt, sx, sy, size, col, a=1.0):
    x, y = W2(cv, sx, sy); label(cv, txt, x, y, size / cv.zoom, col, a=a)


def sbadge(cv, txt, sy, col):
    x, y = W2(cv, 0, sy); badge(cv, txt, y=y, col=col, x=x)


def farm(cv, gy=420):
    cv.background(*SKY, vignette=0.25)
    box(cv, 0, gy + 300, 1400, 320, FIELD_C, r=0, ow=0, shadow=0)
    for j in range(7):
        line(cv, [(-700, gy + 40 + j * 80), (700, gy + 20 + j * 86)], 6, flat(hexc('#5aa83a')), a=0.6)


def bunker(cv, x, y, s, door=True):
    """an earth-covered magazine: a grassy mound with a concrete front"""
    cv.shape(ellipse(x, y, 330 * s, 190 * s), (x - 340 * s, y - 200 * s, x + 340 * s, y + 10 * s), FIELD_C, ow=5)
    if door:
        box(cv, x, y - 70 * s, 140 * s, 70 * s, ramp('#c8ccd2', '#8a90a0', '#eef2f6'), r=10 * s, ow=5)
        box(cv, x, y - 60 * s, 80 * s, 60 * s, ramp('#6a7080'), r=6 * s, ow=4)


def barrel(cv, x, y, s, cryst=0.0, T=0.0, glow=0.0):
    box(cv, x, y, 60 * s, 90 * s, BARREL, r=14 * s, ow=4)
    for dy in (-45, 0, 45):
        line(cv, [(x - 60 * s, y + dy * s), (x + 60 * s, y + dy * s)], 6 * s, ramp('#2a3a1a'))
    if cryst > 0:
        rr = np.random.default_rng(abs(int(x * 7 + y * 13)))
        for j in range(int(22 * cryst)):                                      # spiky crystals growing on it, mostly the lid
            px = x + rr.uniform(-60, 60) * s
            py = y - 90 * s + rr.uniform(-10, 40) * s if j % 3 else y + rr.uniform(-80, 80) * s
            a = rr.uniform(-2.4, -0.7); L = rr.uniform(20, 55) * s * cryst
            pts = [(px - 7 * s, py), (px + L * np.cos(a), py + L * np.sin(a)), (px + 7 * s, py)]
            cv.shape(poly(pts), pbox(pts, 4), CRYST, ow=2, shadow=0)
        if glow > 0:
            cv.glow(rbox(x, y - 60 * s, 70 * s, 40 * s, 10), (x - 250 * s, y - 300 * s, x + 250 * s, y + 200 * s), '#9af0ff', 60 * s, glow * (0.6 + 0.4 * np.sin(T * 6)))


def blast(cv, x, y, s, k, T):
    """a dirt-and-dust burst rising from the ground (k: 0..1 growth)"""
    if k <= 0:
        return
    rr = np.random.default_rng(5)
    cv.glow(circle(x, y - 100 * s * k, 260 * s * k), (x - 700 * s, y - 900 * s, x + 700 * s, y + 300 * s), '#ffb050', 200 * s, 0.8 * (1 - 0.6 * k))
    for j in range(26):
        a = rr.uniform(np.pi * 1.05, np.pi * 1.95); d = rr.uniform(0.3, 1.0) * 520 * s * k
        px, py = x + d * np.cos(a), y + d * np.sin(a) * 1.2
        r = (50 + 90 * rr.random()) * s * (0.4 + 0.6 * k)
        disc(cv, px, py, r, DUST if j % 3 else DIRT, ow=3, alpha=0.95)
    for j in range(10):                                                       # flying clods
        a = rr.uniform(np.pi * 1.1, np.pi * 1.9); d = 700 * s * k * rr.uniform(0.7, 1.2)
        dot(cv, x + d * np.cos(a), y + d * np.sin(a) + 300 * s * k * k, 14 * s, DIRT)


def house(cv, x, y, s, col='#ff7a6a', win_open=0.0):
    box(cv, x, y - 70 * s, 100 * s, 70 * s, ramp(col), r=8 * s, ow=4)
    pts = [(x - 120 * s, y - 140 * s), (x, y - 230 * s), (x + 120 * s, y - 140 * s)]
    cv.shape(poly(pts), pbox(pts, 6), ramp('#7a4a3a', '#4a2a1a', '#a06a5a'), ow=4)
    box(cv, x - 45 * s, y - 80 * s, 26 * s, 26 * s, ramp('#9ad8ff'), r=4 * s, ow=3)
    box(cv, x + 45 * s, y - 80 * s, 26 * s, 26 * s * (0.2 + 0.8 * (1 - win_open)), ramp('#ffffff'), r=4 * s, ow=3)


def carside(cv, x, y, s, col='#2a8aff'):
    pts = [(x - 120 * s, y), (x - 110 * s, y - 50 * s), (x - 40 * s, y - 55 * s), (x - 10 * s, y - 95 * s), (x + 70 * s, y - 95 * s),
           (x + 100 * s, y - 55 * s), (x + 130 * s, y - 45 * s), (x + 135 * s, y)]
    cv.shape(poly(pts), pbox(pts, 8), ramp(col), ow=4)
    for wx in (x - 70 * s, x + 80 * s):
        disc(cv, wx, y + 6 * s, 26 * s, DARK, ow=3)
    box(cv, x + 25 * s, y - 120 * s, 70 * s, 22 * s, ramp('#e8a040'), r=6 * s, ow=3)                       # bags on the roof


def tank(cv, x, y, s):
    box(cv, x, y, 70 * s, 120 * s, TANKC, r=20 * s, ow=4)
    for dy in (-60, 0, 60):
        line(cv, [(x - 70 * s, y + dy * s), (x + 70 * s, y + dy * s)], 4 * s, ramp('#8a92a0'))


def sensor(cv, x, y, s, val, T, good=True):
    line(cv, [(x, y), (x, y + 300 * s)], 14 * s, ramp('#8a92a0'), ow=3)
    box(cv, x, y, 150 * s, 110 * s, ramp('#2a3040', '#161a24', '#3a4256'), r=18 * s, ow=5)
    box(cv, x, y - 10 * s, 120 * s, 70 * s, ramp('#0a1a12'), r=10 * s, ow=0, shadow=0)
    label(cv, val, x, y - 10 * s, 90 * s, (90, 255, 140) if good else (255, 90, 80), stroke=0)
    on = (T * 2) % 1 < 0.6
    disc(cv, x + 110 * s, y - 80 * s, 14 * s, ramp('#2aff8a' if on else '#1a4a2a'), ow=2)


# ---------------------------------------------------------------- beats
def b0_boom(lt, dur, T):
    """Frame one: the blast already bursting out of the ground behind the fields; a loaded-up car driving off."""
    tl = lt + 0.9
    sx_, sy_ = shake(tl, 0.0, 18, 1.6, 45)
    cv = Canvas(sx_, sy_, 1.0)
    farm(cv, gy=300)
    bunker(cv, 0, 330, 1.0, door=False)
    k = float(np.clip(tl / 1.6, 0, 1))
    blast(cv, 0, 320, 1.3, ease(k), T)
    r = 900 * k                                                               # the shockwave ring rolling out over the fields
    if 0 < k < 1:
        pts = [(r * np.cos(t), 420 + r * 0.25 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 50)]
        line(cv, pts, 10, flat(hexc('#ffffff')), a=0.7 * (1 - k))
    carside(cv, -300 - 140 * tl, 820, 1.2)
    hook_text(cv, 'ON PURPOSE!', lt, y=-800, size=140, color=(255, 210, 26), pop_t=-10.0)
    return cv


def b1_barrels(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#3a2a1a', '#120a06', vignette=0.4)
    box(cv, 0, 120, 520, 420, ramp('#8a8e96', '#5a5e66', '#b0b4bc'), r=30, ow=6)          # inside the bunker
    box(cv, 0, 120, 480, 380, ramp('#2a2c30', '#1a1c20', '#3a3c42'), r=20, ow=0, shadow=0)
    k = float(np.clip(lt / (dur * 0.6), 0, 1))
    n = int(68 * k)
    for j in range(min(n, 24)):
        barrel(cv, -360 + (j % 8) * 103, -120 + (j // 8) * 170, 0.62)
    yr = 2004 + int(22 * ease(np.clip(lt / (dur * 0.9), 0, 1)))
    slabel(cv, '%d BARRELS' % n, 0, -800, 120, (255, 210, 26))
    box(cv, 0, 640, 220, 90, ramp('#0a0a12'), r=20, ow=5)
    label(cv, str(min(yr, 2026)), 0, 640, 100, (255, 120, 90), stroke=0)
    return cv


def b2_starter(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#ff7a2a', '#5a1a3a', vignette=0.3)
    x, y = 0, -120                                                            # a big cartoon cartridge, base facing us
    box(cv, x, y - 60, 130, 330, ramp('#e8b040', '#b07a20', '#ffd880'), r=30, ow=6)
    cv.shape(ellipse(x, y - 420, 130, 120), (x - 140, y - 560, x + 140, y - 300), ramp('#c87a4a', '#8a4a2a', '#e8a070'), ow=6)
    box(cv, x, y + 300, 150, 40, ramp('#e8b040'), r=14, ow=6)
    k = (lt * 1.2) % 1
    cv.glow(circle(x, y + 300, 50), (x - 300, y + 100, x + 300, y + 500), '#fff4a0', 80, 1.0 * (1 - k))
    disc(cv, x, y + 300, 34, ramp('#ffe070', '#c8a030', '#fff4c0'), ow=4)
    for j in range(8):
        a = j * np.pi / 4
        line(cv, [(x + 40 * np.cos(a), y + 300 + 40 * np.sin(a)), (x + (60 + 80 * k) * np.cos(a), y + 300 + (60 + 80 * k) * np.sin(a))], 8, flat(hexc('#fff4a0')), a=1 - k)
    slabel(cv, 'STARTER EXPLOSIVE', 0, -820, 92, WHT)
    sbadge(cv, 'SINCE WORLD WAR 1', 600, (255, 236, 80))
    return cv


def b3_crystals(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#1a5a8a', '#0a1a3a', vignette=0.35)
    k = ease(np.clip(lt / (dur * 0.45), 0, 1))
    barrel(cv, 0, -200, 2.4, cryst=k, T=T, glow=k)
    icons = [('BUMP', -330), ('SCRAPE', 0), ('COLD', 330)]
    for i, (nm, x) in enumerate(icons):
        on = lt > dur * (0.45 + 0.15 * i)
        col = (255, 70, 60) if on else (154, 208, 255)
        box(cv, x, 640, 140, 70, ramp('#e2483d' if on else '#2a4a6a'), r=20, ow=4)
        label(cv, nm, x, 640, 52, WHT, stroke=0)
    hook_text(cv, 'TOUCHY!', lt, y=-800, size=170, color=(154, 240, 255), pop_t=dur * 0.45)
    return cv


def b4_stuck(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#5a2a8a', '#14063a', vignette=0.35)
    barrel(cv, -60, -60, 2.2, cryst=1.0, T=T, glow=0.8)
    k = ease(np.clip(lt / (dur * 0.35), 0, 1))                                # a gloved hand reaches... and stops
    hx, hy = 520 - 260 * k, -620 + 160 * k
    line(cv, [(900, -900), (hx + 40, hy - 40)], 90, ramp('#e8a040', '#b07020', '#ffd080'), ow=4)
    disc(cv, hx, hy, 60, ramp('#3a3a48'), ow=4)
    x_k = float(np.clip((lt - dur * 0.35) / 0.25, 0, 1))
    if x_k > 0:
        for sd in (-1, 1):
            line(cv, [(-60 - 220 * x_k, -280 - 220 * x_k * sd), (-60 + 220 * x_k, -280 + 220 * x_k * sd)], 34, ramp('#e2483d'), ow=4)
        slabel(cv, "CAN'T MOVE IT", 0, 600, 100, (255, 120, 110))
    sbadge(cv, 'BLOW IT UP HERE', -800, (255, 210, 26))
    return cv


def b5_poison(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#6a6a3a', '#1a1a0a', vignette=0.45)
    rr = np.random.default_rng(int(T * 6))
    for j in range(40):                                                       # drifting grey dust
        u = (T * 0.15 + j / 40) % 1
        disc(cv, -600 + 1200 * u + 60 * np.sin(j), -900 + (j * 47) % 1500, 20 + (j % 5) * 8, DUST, ow=0, shadow=0, alpha=0.35)
    pts = [(0, -680), (300, -160), (-300, -160)]                              # a warning sign
    cv.shape(poly(pts), pbox(pts, 10), ramp('#ffd21a', '#d0a010', '#fff080'), ow=8)
    label(cv, '!', 0, -330, 260, (30, 30, 30), stroke=0)
    slabel(cv, 'LEAD DUST = POISON', 0, -820, 86, (255, 236, 80))
    guy(cv, 0, 900, 0.55, face='worried', arms=(reach(-1, -120, -380), reach(1, 120, -380)))
    sbadge(cv, 'WORST FOR KIDS', 560, (255, 154, 140))
    return cv


def b6_fortress(lt, dur, T):
    cv = Canvas(0, 60, 1.0)
    farm(cv, gy=300)
    bunker(cv, 0, 360, 1.0)
    k1 = ease(np.clip(lt / (dur * 0.3), 0, 1))
    k2 = ease(np.clip((lt - dur * 0.3) / (dur * 0.3), 0, 1))
    k3 = ease(np.clip((lt - dur * 0.6) / (dur * 0.3), 0, 1))
    if k1 > 0:                                                                # two-story sand walls rising
        for sd in (-1, 1):
            h = 360 * k1
            box(cv, sd * 420, 380 - h / 2, 90, h / 2, SANDC, r=10, ow=5)
        slabel(cv, 'SAND WALLS', 0, -780, 100, (255, 236, 80), a=1 - k2 * 0.6)
    if k2 > 0:                                                                # water tanks dropping in
        for j in range(4):
            ty = -600 + (180 - (-600)) * min(1.0, k2 * 1.3 - j * 0.1)
            tank(cv, -270 + j * 180, min(ty, 180), 0.9)
        slabel(cv, 'WATER TANKS', 0, -660, 90, (154, 220, 255), a=1 - k3 * 0.6)
    if k3 > 0:                                                                # foam piling over everything
        rr = np.random.default_rng(2)
        for j in range(int(40 * k3)):
            disc(cv, rr.uniform(-380, 380), 300 - rr.uniform(0, 280) * k3, rr.uniform(40, 90), FOAM, ow=3)
        slabel(cv, 'FOAM', 0, -540, 90, WHT)
    return cv


def b7_leave(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#ff9a5a', '#5a2a6a', vignette=0.3)
    box(cv, 0, 560, 1400, 400, FIELD_C, r=0, ow=0, shadow=0)
    box(cv, 0, 470, 1400, 70, ramp('#4a4a58', '#2a2a34', '#6a6a7a'), r=0, ow=0, shadow=0)   # the road out
    for j, (x, col) in enumerate(((-380, '#ff7a6a'), (-120, '#6ab0ff'), (140, '#ffd06a'), (400, '#9a7aff'))):
        house(cv, x, 380, 1.0, col, win_open=float(np.clip(1 - (lt - 0.3 - 0.2 * j) / 0.3, 0, 1)))
    for j in range(3):
        u = (lt * 0.35 + j * 0.33) % 1
        carside(cv, -700 + 1500 * u, 520, 0.8, ['#2a8aff', '#ff3a5a', '#2aff8a'][j])
    slabel(cv, '5 MILE ZONE', 0, -760, 120, (255, 236, 80))
    slabel(cv, 'WINDOWS SHUT', 0, -620, 90, WHT, a=float(np.clip((lt - dur * 0.4) / 0.3, 0, 1)))
    return cv


def b8_blast(lt, dur, T):
    sx_, sy_ = shake(max(lt - dur * 0.25, 0), 0.0, 20, 1.8, 50) if lt > dur * 0.25 else (0, 0)
    cv = Canvas(sx_, sy_, 1.0)
    farm(cv, gy=300)
    bunker(cv, 0, 380, 1.0, door=False)
    for sd in (-1, 1):
        box(cv, sd * 420, 200, 90, 180, SANDC, r=10, ow=5)
    k = float(np.clip((lt - dur * 0.25) / 0.6, 0, 1))
    if k > 0:                                                                 # pushed DOWN: arrows into the ground, dust held low
        for j in range(5):
            x = -240 + j * 120
            line(cv, [(x, 360), (x, 360 + 260 * k)], 18, ramp('#ffb050'), ow=3)
            pts = [(x - 30, 360 + 240 * k), (x, 360 + 300 * k), (x + 30, 360 + 240 * k)]
            cv.shape(poly(pts), pbox(pts, 6), ramp('#ffb050'), ow=3)
        rr = np.random.default_rng(3)
        for j in range(30):
            disc(cv, rr.uniform(-360, 360), 340 - rr.uniform(0, 120) * k, rr.uniform(40, 80), FOAM if j % 2 else DUST, ow=3)
    box(cv, 0, -560, 230, 100, ramp('#0a0a12'), r=24, ow=5)
    label(cv, '9:00', 0, -560, 120, (255, 120, 90), stroke=0)
    if lt > dur * 0.6:
        slabel(cv, 'WAITING...', 0, -800, 120, WHT, a=0.6 + 0.4 * np.sin(T * 5))
    return cv


def b9_zero(lt, dur, T):
    cv = Canvas(0, 0, 1.0 + 0.05 * ease(np.clip(lt / dur, 0, 1)))
    cv.background('#2ad88a', '#0a5a6a', vignette=0.3)
    k = float(np.clip((lt - 0.3) / 0.5, 0, 1))
    sensor(cv, -230, -380, 1.5, '0' if k > 0.5 else '...', T)
    label(cv, 'AIR', -230, -170, 60, WHT)
    k2 = float(np.clip((lt - dur * 0.55) / 0.4, 0, 1))                         # the water test vial turns green, a check mark
    vx, vy = 250, -330
    box(cv, vx, vy, 60, 160, ramp('#e8f4ff', '#b8c8d8', '#ffffff'), r=26, ow=5, alpha=0.8)
    box(cv, vx, vy + 60, 52, 90 * k2 + 4, ramp('#2aff8a'), r=20, ow=0, shadow=0)
    if k2 > 0.6:
        line(cv, [(vx - 70, vy + 260), (vx - 20, vy + 310), (vx + 80, vy + 200)], 26, ramp('#ffffff'), ow=5)
    label(cv, 'WATER', vx, vy - 210, 60, WHT)
    hook_text(cv, 'ZERO LEAD', lt, y=-800, size=150, color=(255, 255, 255), pop_t=0.5)
    return cv


BEATS = [hype(b0_boom, (0.6,)), hype(b1_barrels, (-0.6,)), hype(b2_starter, (0.3,)), hype(b3_crystals, (-0.45,)),
         hype(b4_stuck, (-0.35,)), hype(b5_poison), hype(b6_fortress, (-0.3, -0.6)), hype(b7_leave),
         hype(b8_blast, (-0.25,)), hype(b9_zero, (0.5, -0.6))]

if __name__ == '__main__':
    run(BEATS)

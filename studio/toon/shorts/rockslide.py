#!/usr/bin/env python3
"""The Afton Mountain rockslide on I-64, Virginia (Dec 15 2026) - incidents/disasters lane, 25-30 s, the craziest moment first.
The VDOT traffic-camera video went national the week of Dec 15-21 2026.
Hyped look (owner, Nov 21): vivid colour, flash + punch + confetti on the big hits.
Opens on the mountainside already pouring onto the interstate and a semi tipping over. Then: Afton Mountain, I-64; 6,000 cubic
yards, two Olympic pools; the semi tipped onto two nursing students driving home from finals; their SUV flew, but all five
hurt survived; years of rain and freeze-thaw cracked the rock; payoff: this exact spot slid before, in 1989.
Facts: Gray News/WWBT (about 3 p.m. Tuesday Dec 15, I-64 mile marker 101, Nelson County; semitruck and vehicles overturned).
WWBT 12 On Your Side (Dec 17: nursing students Stan Squires and Alyssa Miller, driving home after final exams; the slide knocked
the semi onto its side and into their SUV; the SUV flew through the air; everyone survived). WDBJ/VDOT (three vehicles damaged,
five occupants hospitalised with non-life-threatening injuries). Cardinal News (6,000 cubic yards, enough to fill 43
tractor-trailers or two Olympic-sized swimming pools). WTVR (VDOT: road cut 54 years ago, freeze-thaw and water in the seams until
the slope failed). WSET (geologist: recent rain added water and weight to cracks). WWBT (1989 slide at milepost 101 among the
worst previous slides there). We never show the real people; generic figures only."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from body import *          # noqa: F401,F403
from cullcity import hype
from rocksleep import rot, rrect

ROCK = ramp('#a88a6a', '#6a5440', '#d0b490')
ROCK2 = ramp('#8a7058', '#54402e', '#b89a7a')
GRASS = ramp('#4aa85a', '#2a7a3a', '#8ad89a')
ROAD = ramp('#6a6a74', '#44444c', '#9a9aa4')
CAB = ramp('#e2483d', '#a02a20', '#ff8a7a')
TRAILER = ramp('#f0f0f4', '#b8bcc8', '#ffffff')
SUV = ramp('#2a6aff', '#1a40b0', '#8ab0ff')
TIRE = ramp('#2a2a32', '#101014', '#4a4a54')
DUST = ramp('#d8c8b0', '#a89878', '#f4ead8')
WATER = ramp('#4ab0ff', '#1a6ad0', '#a8e0ff')
ICE = ramp('#d8f4ff', '#8ac8e8', '#ffffff')
SIGN = ramp('#1a7a3a', '#0a4a20', '#3aa85a')
SHIELD = ramp('#2a4aff', '#1a2aa0', '#6a8aff')
POOL = ramp('#2ad8f0', '#0a8ab0', '#a0f8ff')


def W2(cv, sx, sy):
    return cv.cx + sx / cv.zoom, cv.cy + sy / cv.zoom


def slabel(cv, txt, sx, sy, size, col, a=1.0):
    x, y = W2(cv, sx, sy); label(cv, txt, x, y, size / cv.zoom, col, a=a)


def sbadge(cv, txt, sy, col):
    x, y = W2(cv, 0, sy); badge(cv, txt, y=y, col=col, x=x)


def shade(cv, x, y, rx, ry, a=0.35):
    """a soft contact shadow on the ground"""
    cv.shape(ellipse(x, y, rx, ry), (x - rx - 4, y - ry - 4, x + rx + 4, y + ry + 4), ramp('#000000'), ow=0, alpha=a)


def boulder(cv, x, y, r, ang, col=ROCK, cracks=True):
    """a chunky faceted rock: outline, a lit top face and a crack"""
    pts = [(x + r * (0.82 + 0.22 * np.sin(k * 2.3 + r)) * np.cos(ang + k * 2 * np.pi / 8),
            y + r * (0.82 + 0.22 * np.sin(k * 2.3 + r)) * np.sin(ang + k * 2 * np.pi / 8)) for k in range(8)]
    cv.shape(poly(pts), pbox(pts, 6), col, ow=4)
    face = [pts[5], pts[6], pts[7], (x + 0.15 * r * np.cos(ang + 4.5), y + 0.15 * r * np.sin(ang + 4.5))]
    cv.shape(poly(face), pbox(face, 4), ramp('#e8d2b0', '#c8ac88', '#fff0d8'), ow=0, alpha=0.55)
    if cracks and r > 30:
        line(cv, [pts[1], (x + 0.1 * r, y + 0.05 * r), pts[4]], 3, ramp('#3a2a1a'), a=0.6)


def rock_heap(cv, k, T, seed=11):
    """the debris pile spilling from the cliff foot across the lanes, made of rocks"""
    base = [(700, 280 - 520 * k), (330, 400 - 220 * k), (40, 760 - 180 * k), (-60, 960), (700, 960)]
    cv.shape(poly(base), pbox(base, 8), ramp('#9a7c5c', '#6a5038', '#c0a07a'), ow=4)
    rr = np.random.default_rng(seed)
    for m in range(int(90 * k)):
        u = rr.uniform(0, 1)
        x = 700 - u * (660 + 100 * rr.uniform(0, 1)) * k
        y = 960 - rr.uniform(0, 1) * (680 - 400 * (1 - u)) * k
        boulder(cv, x, y, rr.uniform(18, 46), rr.uniform(0, 6), ROCK if m % 2 else ROCK2, cracks=False)


def dust_cloud(cv, cx, cy, T, n=14, size=1.0, a=0.6):
    for j in range(n):
        u = (T * 0.35 + j / n) % 1
        ang = j * 2.4
        x = cx + np.cos(ang) * 260 * u * size
        y = cy - 260 * u * size + np.sin(ang) * 90 * size
        r = (70 + 150 * u) * size
        col = [DUST, ramp('#c8b494', '#a08a6a', '#e8dcc4'), ramp('#e8dcc8', '#c0b098', '#fff8ec')][j % 3]
        disc(cv, x, y, r, col, ow=0, shadow=0, alpha=a * (1 - u) ** 1.2)


def semi(cv, px, py, ang, s=1.0):
    """a semi seen from behind (trailer doors, reflective tape, lights), on its bottom-left corner (px, py), tipped left by ang"""
    g = rot(px, py, ang, [(170 * s, 30 * s)])[0]
    shade(cv, g[0], py + 34 * s, 190 * s, 22 * s, 0.3 * np.cos(ang) ** 2)
    rrect(cv, px, py, ang, 170 * s, -230 * s, 170 * s, 200 * s, TRAILER)
    rrect(cv, px, py, ang, 170 * s, -428 * s, 172 * s, 8 * s, ramp('#c8ccd8'), ow=2)          # roof rail
    a, b = rot(px, py, ang, [(170 * s, -420 * s), (170 * s, -40 * s)])
    line(cv, [a, b], 7 * s, ramp('#8a8e9a'))                                                    # door seam
    for xx in (85, 255):                                                                        # lock bars
        a, b = rot(px, py, ang, [(xx * s, -400 * s), (xx * s, -60 * s)])
        line(cv, [a, b], 6 * s, ramp('#9aa0ac'))
        for yy in (-330, -150):
            h_ = rot(px, py, ang, [(xx * s, yy * s)])[0]
            disc(cv, h_[0], h_[1], 9 * s, ramp('#6a6e7a'), ow=2)
    for k in range(8):                                                                          # red/white reflective tape
        x0 = 10 + k * 40
        rrect(cv, px, py, ang, (x0 + 20) * s, -42 * s, 19 * s, 7 * s, ramp('#ff3a3a' if k % 2 == 0 else '#ffffff'), ow=1)
    rrect(cv, px, py, ang, 170 * s, -18 * s, 170 * s, 14 * s, ramp('#3a3a44'))
    for xx in (25, 315):
        l_ = rot(px, py, ang, [(xx * s, -62 * s)])[0]
        cv.glow(circle(l_[0], l_[1], 14 * s), (l_[0] - 60 * s, l_[1] - 60 * s, l_[0] + 60 * s, l_[1] + 60 * s), '#ff2a2a', 30 * s, 0.7)
        disc(cv, l_[0], l_[1], 14 * s, ramp('#ff3a3a', '#c01010', '#ffaaaa'), ow=3)
    for xx in (50, 290):                                                                        # mud flaps
        rrect(cv, px, py, ang, xx * s, 20 * s, 26 * s, 24 * s, ramp('#1a1a20'), ow=2)
    for xx in (40, 100, 240, 300):
        w = rot(px, py, ang, [(xx * s, 8 * s)])[0]
        disc(cv, w[0], w[1], 30 * s, TIRE, ow=4)
        disc(cv, w[0], w[1], 11 * s, ramp('#9aa0ac'), ow=2)


def suv(cv, x, y, ang, s=1.0, riders=True, shadow=True):
    """a blue SUV seen from behind, bottom-centre (x, y), rotated by ang"""
    if shadow:
        shade(cv, x, y + 22 * s, 140 * s, 18 * s, 0.3)
    rrect(cv, x, y, ang, 0, -70 * s, 120 * s, 62 * s, SUV)
    rrect(cv, x, y, ang, 0, -160 * s, 100 * s, 40 * s, SUV)
    rrect(cv, x, y, ang, 0, -158 * s, 80 * s, 28 * s, ramp('#c8ecff', '#7ab0d8', '#ffffff'), ow=3)
    if riders:
        for hx in (-35, 35):
            h = rot(x, y, ang, [(hx * s, -158 * s)])[0]
            disc(cv, h[0], h[1], 16 * s, ramp('#f0b48a'), ow=2)
    rrect(cv, x, y, ang, 0, -60 * s, 34 * s, 14 * s, ramp('#ffffff', '#e0e0e8', '#ffffff'), ow=2)    # license plate
    rrect(cv, x, y, ang, 0, -18 * s, 122 * s, 10 * s, ramp('#2a2a36'), ow=2)                        # bumper
    for hx in (-100, 100):
        l_ = rot(x, y, ang, [(hx * s, -96 * s)])[0]
        cv.glow(circle(l_[0], l_[1], 12 * s), (l_[0] - 50 * s, l_[1] - 50 * s, l_[0] + 50 * s, l_[1] + 50 * s), '#ff2a2a', 26 * s, 0.6)
        rrect(cv, x, y, ang, hx * s, -96 * s, 16 * s, 22 * s, ramp('#ff3a3a', '#c01010', '#ffaaaa'), ow=2)
    for wx in (-90, 90):
        w = rot(x, y, ang, [(wx * s, -4 * s)])[0]
        disc(cv, w[0], w[1], 26 * s, TIRE, ow=4)


def sky(cv, hz=-120, T=0.0):
    """clouds and the far Blue Ridge, layered for depth"""
    for j in range(4):
        cx = -420 + ((j * 330 + T * 12) % 1300) - 100
        cy = -700 + (j % 2) * 140
        for m, (ox, oy, r) in enumerate(((0, 0, 70), (70, -20, 60), (-70, 10, 55), (30, 20, 60))):
            disc(cv, cx + ox, cy + oy, r, ramp('#ffffff', '#e6f0fa', '#ffffff'), ow=0, shadow=0, alpha=0.85)
    for j, (col, h, a) in enumerate((('#7a9ad8', 220, 0.9), ('#5a7ac0', 150, 1.0))):         # two ridge layers
        pts = [(-700, hz + 10)] + [(x, hz - h + 40 * np.sin(x / (160 + 60 * j) + j) + 25 * np.sin(x / 57 + 2 * j)) for x in np.linspace(-700, 700, 30)] + [(700, hz + 10)]
        cv.shape(poly(pts), pbox(pts, 6), ramp(col), ow=0, alpha=a)


def road(cv, hz=-120, bot=960):
    """the interstate running away from the camera: asphalt, edge lines, dashes, a guardrail on the left"""
    pts = [(-110, hz), (110, hz), (760, bot), (-760, bot)]
    cv.shape(poly(pts), pbox(pts, 6), ROAD, ow=0)
    for sd in (-1, 1):                                                                          # white edge lines
        line(cv, [(sd * 88, hz), (sd * 610, bot)], 10, ramp('#ffffff'), ow=0, a=0.9)
    for k in range(8):                                                                          # centre dashes
        u0, u1 = k / 8, k / 8 + 0.06
        y0, y1 = hz + (bot - hz) * u0 ** 1.6, hz + (bot - hz) * u1 ** 1.6
        line(cv, [(0, y0), (0, y1)], 4 + 18 * u1, ramp('#ffffff'), ow=0)
    gr = [(-120, hz - 10), (-700, hz + 520)]                                                    # guardrail
    line(cv, gr, 14, ramp('#d8dce4', '#9aa0ac', '#ffffff'), ow=3)
    for k in range(7):
        u = k / 7
        x, y = -120 - 580 * u, hz - 10 + 530 * u
        line(cv, [(x, y), (x, y + 30 + 60 * u)], 6 + 8 * u, ramp('#8a8e9a'), ow=2)


def cliff(cv, hz=-120, T=0.0):
    """the rock cut on the right: banded strata tilted toward the road, a catch fence, trees on top; grass bank on the left"""
    pts = [(120, hz), (220, -760), (700, -960), (700, 960), (560, 960)]
    cv.shape(poly(pts), pbox(pts, 8), ROCK2, ow=5)
    for k in range(9):                                                                          # strata bands
        y0 = -760 + k * 190
        band = [(200 + k * 12, y0), (700, y0 - 170), (700, y0 - 110), (210 + k * 12, y0 + 50)]
        cv.shape(poly(band), pbox(band, 4), ramp(['#b89878', '#8a6c50', '#a0805e'][k % 3]), ow=0, alpha=0.55)
        line(cv, [(205 + k * 12, y0 + 52), (700, y0 - 108)], 4, ramp('#4a3624'), a=0.6)
    for k in range(6):                                                                          # vertical joints
        x = 300 + k * 70
        line(cv, [(x, -700 + 40 * k), (x + 20, -300 + 60 * k)], 3, ramp('#3a2a1a'), a=0.5)
    line(cv, [(205, -560), (230, -720)], 10, ramp('#fff0d0'), a=0.5)                         # lit edge
    for k in range(5):
        x = 250 + k * 100
        tp = [(x, -930 + k * 25), (x + 60, -780 + k * 25), (x - 60, -780 + k * 25)]
        cv.shape(poly(tp), pbox(tp, 4), GRASS, ow=3)
    fp = [(140, hz + 40), (170, 120), (330, 560)]                                               # catch fence at the toe
    for k in range(6):
        u = k / 5
        x = 150 + 180 * u
        y = hz + 60 + 480 * u
        line(cv, [(x, y), (x, y - 90 - 60 * u)], 5, ramp('#9aa0ac'), ow=1)
    line(cv, [(150, hz - 30), (330, 380)], 4, ramp('#c8ccd8'), a=0.8)
    pts = [(-130, hz), (-700, hz + 60), (-700, 960), (-640, 960)]
    cv.shape(poly(pts), pbox(pts, 6), GRASS, ow=4)
    for k in range(4):                                                                          # trees on the left bank
        x, y = -330 - k * 110, hz + 20 + k * 10
        line(cv, [(x, y + 60), (x, y)], 12, ramp('#7a5a3a'), ow=2)
        tp = [(x, y - 110), (x + 50, y + 10), (x - 50, y + 10)]
        cv.shape(poly(tp), pbox(tp, 4), ramp('#2a8a4a', '#1a5a2a', '#5ac87a'), ow=3)


def scene(cv, T, hz=-120):
    sky(cv, hz, T)
    road(cv, hz)
    cliff(cv, hz, T)


# ---------------------------------------------------------------- beats
def b0_slide(lt, dur, T):
    """Frame one, looking down the interstate: the mountainside pouring onto the road from the right, a semi tipping over
    onto the SUV beside it. Runs on lt only (the loop beat reuses it)."""
    sx_, sy_ = 6 * np.sin(lt * 31), 6 * np.sin(lt * 23)
    cv = Canvas(sx_, sy_, 1.0)
    cv.background('#4aa8ff', '#d8f0ff', vignette=0.25)
    scene(cv, lt)
    tau = lt + 1.65                                                            # seconds since the slide began
    k = float(np.clip(tau / 3.0, 0, 1))
    rock_heap(cv, k, lt)
    for j in range(26):                                                       # boulders bounding across the road, right to left
        per = 1.5
        u = ((tau * 0.9 + j * 0.37) % per) / per
        x0 = 600 - (j * 37) % 200
        x, y = x0 - 1100 * u, -700 + (j * 61) % 500 + 1100 * u - 260 * np.sin(np.pi * u * 2) * (j % 2)
        if y < 900:
            shade(cv, x, min(960, max(y + 60, -100 + 900 * u)), 26 + (j % 5) * 10, 8, 0.18)
            boulder(cv, x, y, 26 + (j % 5) * 12, tau * 4 + j, ROCK if j % 2 else ROCK2)
    tip = ease(float(np.clip((tau - 0.6) / 2.6, 0, 1))) * np.pi * 0.5
    suv(cv, -250, 820, 0.0, 1.25)
    semi(cv, 0, 760, -tip, 1.0)
    dust_cloud(cv, 260, 560, tau, n=14, size=1.2, a=0.55)
    box(cv, -380, -440, 70, 40, ramp('#1a1a28'), r=14, ow=4)                  # traffic-camera REC tag
    disc(cv, -420, -440, 12, ramp('#ff3a3a'), ow=0, shadow=0, alpha=0.5 + 0.5 * (np.sin(lt * 6) > 0))
    label(cv, 'REC', -365, -440, 44, (255, 255, 255), stroke=0)
    hook_text(cv, 'MOUNTAIN FELL', lt, y=-800, size=125, color=(255, 236, 80), pop_t=-10.0)
    return cv


def b1_where(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#2a8aff', '#c8ecff', vignette=0.25)
    sky(cv, 120, T)
    road(cv, 120)
    k = ease(np.clip(lt / 0.4, 0, 1))
    for sd in (-1, 1):                                                        # an overhead sign gantry
        line(cv, [(sd * 380, 300), (sd * 380, -330)], 26, ramp('#c8ccd8', '#8a8e9a', '#ffffff'), ow=4)
    line(cv, [(-400, -320), (400, -320)], 22, ramp('#c8ccd8', '#8a8e9a', '#ffffff'), ow=4)
    box(cv, 0, -200 + 60 * (1 - k), 330, 130, SIGN, r=24, ow=7)
    box(cv, 0, -200 + 60 * (1 - k), 316, 116, ramp('#1a7a3a'), r=20, ow=4, shadow=0)
    label(cv, 'AFTON', 60, -250 + 60 * (1 - k), 110, (255, 255, 255))
    label(cv, 'MOUNTAIN', 60, -140 + 60 * (1 - k), 90, (255, 255, 255))
    pts = [(-300, -260), (-200, -260), (-190, -200), (-250, -130), (-310, -200)]           # interstate shield on the sign
    cv.shape(poly(pts), pbox(pts, 6), SHIELD, ow=5)
    box(cv, -250, -260, 50, 12, ramp('#e2483d'), r=4, ow=0, shadow=0)
    label(cv, '64', -250, -200, 60, (255, 255, 255))
    for j in range(3):                                                        # cars streaming under it
        u = (T * 0.5 + j / 3) % 1
        y = 160 + 700 * u * u
        x = (-1 if j % 2 else 1) * (40 + 300 * u * u)
        box(cv, x, y, 30 + 60 * u, 20 + 40 * u, ramp(['#e2483d', '#ffd21a', '#2ad8a8'][j]), r=10, ow=3)
    sbadge(cv, 'VIRGINIA', 640, (255, 255, 255))
    return cv


def pool(cv, y, kk, T, seed):
    """an Olympic pool seen from above: tiled deck, lanes, blocks, filling with rock"""
    box(cv, 0, y, 470, 190, ramp('#f4ecdc', '#d8ccb4', '#ffffff'), r=26, ow=6)              # deck
    box(cv, 0, y, 420, 150, POOL, r=10, ow=5)
    for ln in range(1, 8):                                                    # lane ropes
        yy = y - 150 + ln * 37.5
        for m in range(24):
            disc(cv, -410 + m * 35.6, yy, 6, ramp(['#ff3a3a', '#ffffff', '#2a6aff'][m % 3]), ow=0, shadow=0)
    for m in range(8):                                                        # starting blocks
        box(cv, -440, y - 132 + m * 37.5, 14, 12, ramp('#ffffff'), r=4, ow=2)
    for j in range(5):                                                        # water ripples
        u = (T * 0.6 + j / 5) % 1
        line(cv, [(-300 + j * 140 - 30, y - 60 + 30 * j % 120), (-300 + j * 140 + 30, y - 60 + 30 * j % 120)], 5, ramp('#ffffff'), a=0.5 * (1 - u))
    rr = np.random.default_rng(seed)
    for m in range(int(60 * kk)):
        boulder(cv, rr.uniform(-390, 390), y + 130 - rr.uniform(0, 260) * kk, rr.uniform(20, 40), rr.uniform(0, 6), ROCK if m % 2 else ROCK2, cracks=False)


def b2_pools(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#ff8a3a', '#ffe0a0', vignette=0.25)
    k = float(np.clip((lt - 0.4) / (dur * 0.6), 0, 1))
    for j, y in enumerate((-300, 160)):
        pool(cv, y, float(np.clip(k * 2 - j, 0, 1)), T, j + 3)
    for j in range(6):                                                        # rocks raining in
        u = (T * 1.4 + j / 6) % 1
        boulder(cv, -300 + j * 120, -700 + 900 * u * u, 30, T * 3 + j, ROCK)
    n = int(6000 * ease(np.clip(lt / (dur * 0.5), 0, 1)))
    box(cv, 0, -620, 330, 80, ramp('#1a1a28'), r=30, ow=5)
    label(cv, '{:,} CU YD'.format(n), 0, -620, 96, (255, 236, 80), stroke=0)
    hook_text(cv, '2 OLYMPIC POOLS', lt, y=-800, size=110, color=(255, 255, 255), pop_t=dur * 0.45)
    return cv


def b3_onto(lt, dur, T):
    sx_, sy_ = shake(lt, dur * 0.55, 20, dur * 0.45, 30)
    cv = Canvas(sx_, sy_, 1.0)
    cv.background('#ff5a6a', '#ffd06a', vignette=0.3)
    scene(cv, T)
    rock_heap(cv, 1.0, T)
    tip = ease(float(np.clip((lt - 0.3) / (dur * 0.5), 0, 1))) * np.pi * 0.42
    suv(cv, -250, 820, 0.0, 1.25)
    semi(cv, 0, 760, -tip, 1.0)
    dust_cloud(cv, 150, 620, T, n=10, size=1.0, a=0.45)
    if lt > dur * 0.55:                                                       # impact stars
        for j in range(6):
            a = j * 1.05 + T
            line(cv, [(-180 + 40 * np.cos(a), 600 + 40 * np.sin(a)), (-180 + 120 * np.cos(a), 600 + 120 * np.sin(a))], 10, ramp('#fff080'), a=0.9)
    for j in range(3):                                                        # textbooks flying out of the window
        u = (T * 0.8 + j / 3) % 1
        box(cv, -260 - 220 * u, 600 - 300 * u + 300 * u * u, 30, 40, ramp(['#ffd21a', '#2ad8a8', '#ff7ac0'][j]), r=4, ow=3, alpha=1 - u)
    sbadge(cv, 'NURSING STUDENTS', -560, (255, 255, 255))
    hook_text(cv, 'AFTER FINALS', lt, y=-800, size=135, color=(255, 236, 80), pop_t=0.1)
    return cv


def b4_flew(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#2ad88a', '#c8ffe0', vignette=0.25)
    sky(cv, -120, T)
    road(cv)
    k = float(np.clip(lt / (dur * 0.5), 0, 1))
    if k < 1:                                                                 # the SUV tumbling through the air
        x, y = -200 + 200 * k, 760 - 560 * np.sin(np.pi * k)
        for j in range(4):
            kk = max(k - 0.06 * (j + 1), 0)
            line(cv, [(-200 + 200 * kk - 160, 760 - 560 * np.sin(np.pi * kk) - 60 + 40 * j), (x - 170, y - 60 + 40 * j)], 8, flat(hexc('#ffffff')), a=0.6)
        shade(cv, x, 800, 140 * (1 - 0.5 * np.sin(np.pi * k)), 18, 0.3)
        suv(cv, x, y, -k * 2 * np.pi * 0.9, 1.25, shadow=False)
    else:
        suv(cv, 0, 760, 0.0, 1.25)
        dust_cloud(cv, 0, 760, T, n=8, size=0.6, a=0.4)
        for j in range(5):
            u = ease(np.clip((lt - dur * 0.5 - j * 0.18) / 0.25, 0, 1))
            if u > 0:
                x = -400 + j * 200
                disc(cv, x, -200, 70 * u, ramp('#2ad88a', '#0a9a5a', '#8affc0'), ow=5)
                line(cv, [(x - 30, -200), (x - 8, -170), (x + 34, -236)], 14, ramp('#ffffff'), a=u)
        slabel(cv, 'ALL 5 SURVIVED', 0, -460, 110, (255, 255, 255))
    return cv


def b5_crack(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#3a5aff', '#a8c8ff', vignette=0.3)
    for j in range(30):                                                       # rain
        u = (T * 1.8 + j / 30) % 1
        x = -540 + (j * 137) % 1080
        line(cv, [(x, -960 + 1920 * u), (x - 10, -900 + 1920 * u)], 4, flat(hexc('#c8e8ff')), a=0.6)
    box(cv, 0, 0, 440, 620, ROCK2, r=30, ow=7)                                # a close-up slab of the rock face
    for k in range(8):                                                        # its layers
        y0 = -560 + k * 150
        band = [(-430, y0 + 80), (430, y0 - 40), (430, y0 + 20), (-430, y0 + 140)]
        cv.shape(poly(band), pbox(band, 4), ramp(['#b89878', '#8a6c50', '#a0805e'][k % 3]), ow=0, alpha=0.6)
    k = ease(np.clip(lt / (dur * 0.8), 0, 1))
    crack = [(-300 + 80 * j * (1 + 0.6 * k), -500 + 150 * j + 40 * np.sin(j * 2)) for j in range(8)]
    line(cv, crack, 18 + 34 * k, ramp('#1a1410'), ow=0)
    for j in range(6):                                                        # rain running into the crack
        u = (T * 1.4 + j / 6) % 1
        x, y = crack[min(int(u * 7), 7)]
        disc(cv, x, y, 14, WATER, ow=2)
    for j in range(int(8 * k)):                                               # ice crystals wedging it open
        x, y = crack[j % 8]
        for a in range(3):
            ang = a * np.pi / 3
            line(cv, [(x - 32 * np.cos(ang), y - 32 * np.sin(ang)), (x + 32 * np.cos(ang), y + 32 * np.sin(ang))], 7, ICE)
        for sd in (-1, 1):                                                    # push-apart arrows
            line(cv, [(x + sd * 50, y), (x + sd * 100, y)], 8, ramp('#ffd21a'), a=0.8)
    label(cv, 'RAIN', -230, 420, 80, (154, 220, 255))
    label(cv, '+ ICE', 200, 420, 80, (220, 245, 255))
    hook_text(cv, 'CRACKED APART', lt, y=-800, size=125, color=(255, 255, 255), pop_t=dur * 0.6)
    return cv


def b6_before(lt, dur, T):
    cv = Canvas(0, 0, 1.0 + 0.05 * ease(np.clip(lt / dur, 0, 1)))
    cv.background('#ff3a5a', '#7a1aff', vignette=0.25)
    scene(cv, T)
    rock_heap(cv, 0.7, T, seed=5)
    k = ease(np.clip(lt / 0.4, 0, 1))
    box(cv, -200, -300, 210 * k, 130 * k, ramp('#ffffff', '#e0e0e8', '#ffffff'), r=24, ow=6)   # calendar
    box(cv, -200, -400, 210 * k, 30 * k, ramp('#e2483d'), r=12, ow=0, shadow=0)
    for sd in (-1, 1):
        disc(cv, -200 + sd * 120 * k, -425, 14 * k, ramp('#3a3a44'), ow=2)
    label(cv, '1989', -200, -280, 150 * k, (40, 40, 60), stroke=0)
    g = 0.6 + 0.4 * np.sin(T * 5)                                             # the same spot, circled
    ring = [(380 + 170 * np.cos(t), 130 + 110 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 40)]
    line(cv, ring, 14, ramp('#ffd21a'), ow=3, a=g)
    hook_text(cv, 'SLID BEFORE', lt, y=-800, size=150, color=(255, 236, 80), pop_t=0.2)
    return cv


BEATS = [hype(b0_slide, (0.5,), speed=True), hype(b1_where, (0.1,)), hype(b2_pools, (-0.45,)), hype(b3_onto, (-0.55,)),
         hype(b4_flew, (-0.5,)), hype(b5_crack, (-0.6,)), hype(b6_before, (0.2,))]

if __name__ == '__main__':
    run(BEATS)

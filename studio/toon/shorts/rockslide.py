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


def boulder(cv, x, y, r, ang, col=ROCK):
    pts = [(x + r * (0.8 + 0.25 * np.sin(k * 2.3)) * np.cos(ang + k * 2 * np.pi / 7), y + r * (0.8 + 0.25 * np.sin(k * 2.3)) * np.sin(ang + k * 2 * np.pi / 7)) for k in range(7)]
    cv.shape(poly(pts), pbox(pts, 6), col, ow=4)


def semi(cv, px, py, ang, s=1.0):
    """a semi seen from behind (trailer doors, lights), standing on its bottom-left corner (px, py), tipped left by ang"""
    rrect(cv, px, py, ang, 170 * s, -230 * s, 170 * s, 200 * s, TRAILER)
    for xx in (170,):
        a, b = rot(px, py, ang, [(xx * s, -420 * s), (xx * s, -40 * s)])
        line(cv, [a, b], 6 * s, ROCK2, a=0.7)
    for xx in (60, 280):
        a, b = rot(px, py, ang, [(xx * s, -300 * s), (xx * s, -160 * s)])
        line(cv, [a, b], 8 * s, ROCK2, a=0.6)
    rrect(cv, px, py, ang, 170 * s, -18 * s, 170 * s, 14 * s, ramp('#3a3a44'))
    for xx in (25, 315):
        l_ = rot(px, py, ang, [(xx * s, -45 * s)])[0]
        disc(cv, l_[0], l_[1], 14 * s, ramp('#ff3a3a'), ow=3)
    for xx in (40, 100, 240, 300):
        w = rot(px, py, ang, [(xx * s, 8 * s)])[0]
        disc(cv, w[0], w[1], 30 * s, TIRE, ow=4)


def suv(cv, x, y, ang, s=1.0, riders=True):
    """a blue SUV seen from behind, bottom-centre (x, y), rotated by ang"""
    rrect(cv, x, y, ang, 0, -70 * s, 120 * s, 62 * s, SUV)
    rrect(cv, x, y, ang, 0, -160 * s, 100 * s, 40 * s, SUV)
    rrect(cv, x, y, ang, 0, -158 * s, 80 * s, 28 * s, ramp('#c8ecff'), ow=3)
    if riders:
        for hx in (-35, 35):
            h = rot(x, y, ang, [(hx * s, -158 * s)])[0]
            disc(cv, h[0], h[1], 16 * s, ramp('#f0b48a'), ow=2)
    for hx in (-95, 95):
        l_ = rot(x, y, ang, [(hx * s, -90 * s)])[0]
        disc(cv, l_[0], l_[1], 12 * s, ramp('#ff3a3a'), ow=2)
    for wx in (-90, 90):
        w = rot(x, y, ang, [(wx * s, -4 * s)])[0]
        disc(cv, w[0], w[1], 26 * s, TIRE, ow=4)


def road(cv, hz=-120, bot=960):
    """the interstate running away from the camera to a horizon at y=hz"""
    pts = [(-90, hz), (90, hz), (700, bot), (-700, bot)]
    cv.shape(poly(pts), pbox(pts, 6), ROAD, ow=0)
    for k in range(7):                                                        # centre dashes
        u0, u1 = k / 7, k / 7 + 0.06
        y0, y1 = hz + (bot - hz) * u0 ** 1.6, hz + (bot - hz) * u1 ** 1.6
        line(cv, [(0, y0), (0, y1)], 4 + 16 * u1, ramp('#ffffff'), ow=0)


def cliff(cv, hz=-120, T=0.0):
    """the rock cut on the right side of the road, rising high"""
    pts = [(120, hz), (220, -760), (700, -960), (700, 960), (560, 960)]
    cv.shape(poly(pts), pbox(pts, 8), ROCK2, ow=5)
    for k in range(7):
        y0 = -700 + k * 220
        line(cv, [(260 + k * 30, y0), (700, y0 - 160)], 8, ROCK, a=0.6)
    for k in range(4):
        x = 260 + k * 110
        tp = [(x, -900 + k * 30), (x + 60, -760 + k * 30), (x - 60, -760 + k * 30)]
        cv.shape(poly(tp), pbox(tp, 4), GRASS, ow=3)
    pts = [(-120, hz), (-700, hz + 80), (-700, 960), (-560, 960)]
    cv.shape(poly(pts), pbox(pts, 6), GRASS, ow=4)


def slope(cv, top=-700, toe=340, T=0.0):
    """a steep rock road cut rising to the upper right, trees on top"""
    pts = [(-200, toe), (60, toe - 300), (220, top + 260), (420, top + 60), (700, top), (700, toe + 200)]
    cv.shape(poly(pts), pbox(pts, 8), ROCK2, ow=5)
    for k in range(6):                                                        # tilted rock layers dipping toward the road
        y0 = toe - 80 - k * 150
        line(cv, [(-120 + k * 60, y0 + 60), (700, y0 - 200)], 8, ROCK, a=0.6)
    for k in range(5):
        x = 260 + k * 100
        tp = [(x, top - 40 - 20 * (k % 2)), (x + 50, top + 80), (x - 50, top + 80)]
        cv.shape(poly(tp), pbox(tp, 4), GRASS, ow=3)


def highway(cv, y=360):
    box(cv, 0, y + 300, 900, 300, ROAD, r=0, ow=0, shadow=0)
    for x in range(-560, 600, 160):
        box(cv, x, y + 200, 50, 8, ramp('#ffd21a'), r=4, ow=0, shadow=0)
    box(cv, 0, y + 600, 900, 30, ramp('#c8c8d0'), r=0, ow=0, shadow=0)


# ---------------------------------------------------------------- beats
def b0_slide(lt, dur, T):
    """Frame one, looking down the interstate: the mountainside pouring onto the road from the right, a semi tipping over
    onto the SUV beside it. Runs on lt only (the loop beat reuses it)."""
    sx_, sy_ = 6 * np.sin(lt * 31), 6 * np.sin(lt * 23)
    cv = Canvas(sx_, sy_, 1.0)
    cv.background('#5ab0ff', '#d8f0ff', vignette=0.25)
    road(cv)
    cliff(cv)
    tau = lt + 1.65                                                            # seconds since the slide began
    k = float(np.clip(tau / 3.0, 0, 1))
    pile = [(700, 300 - 500 * k), (300, 420 - 200 * k), (120, 760 - 120 * k), (300, 960), (700, 960)]
    cv.shape(poly(pile), pbox(pile, 8), ROCK, ow=4)
    tip = ease(float(np.clip((tau - 0.6) / 2.6, 0, 1))) * np.pi * 0.5
    suv(cv, -250, 820, 0.0, 1.25)
    semi(cv, 0, 760, -tip, 1.0)
    for j in range(26):                                                       # boulders bounding across the road, right to left
        per = 1.5
        u = ((tau * 0.9 + j * 0.37) % per) / per
        x0 = 600 - (j * 37) % 200
        x, y = x0 - 1100 * u, -700 + (j * 61) % 500 + 1100 * u - 260 * np.sin(np.pi * u * 2) * (j % 2)
        if y < 900:
            boulder(cv, x, y, 26 + (j % 5) * 12, tau * 4 + j, ROCK if j % 2 else ROCK2)
    for j in range(10):                                                       # dust
        u = (tau * 0.5 + j / 10) % 1
        disc(cv, -200 + j * 80 + 40 * np.sin(j + tau), 640 - 400 * u, 60 + 100 * u, DUST, ow=0, shadow=0, alpha=0.5 * (1 - u))
    box(cv, -380, -440, 70, 40, ramp('#1a1a28'), r=14, ow=4)                  # traffic-camera REC tag
    disc(cv, -420, -440, 12, ramp('#ff3a3a'), ow=0, shadow=0, alpha=0.5 + 0.5 * (np.sin(lt * 6) > 0))
    label(cv, 'REC', -365, -440, 44, (255, 255, 255), stroke=0)
    hook_text(cv, 'MOUNTAIN FELL', lt, y=-800, size=125, color=(255, 236, 80), pop_t=-10.0)
    return cv


def b1_where(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#2a8aff', '#c8ecff', vignette=0.25)
    k = ease(np.clip(lt / 0.4, 0, 1))
    box(cv, 0, -200, 330 * k, 200 * k, SIGN, r=30, ow=7)                       # green highway sign
    label(cv, 'AFTON', 0, -280, 120 * k, (255, 255, 255))
    label(cv, 'MOUNTAIN', 0, -140, 100 * k, (255, 255, 255))
    pts = [(-120, 60), (120, 60), (140, 140), (0, 260), (-140, 140)]          # interstate shield
    cv.shape(poly(pts), pbox(pts, 6), SHIELD, ow=6)
    box(cv, 0, 60, 120, 30, ramp('#e2483d'), r=10, ow=0, shadow=0)
    label(cv, '64', 0, 160, 130, (255, 255, 255))
    sbadge(cv, 'VIRGINIA', 640, (255, 255, 255))
    return cv


def b2_pools(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#ff8a3a', '#ffe0a0', vignette=0.25)
    k = float(np.clip((lt - 0.4) / (dur * 0.6), 0, 1))
    for j, y in enumerate((-330, 150)):                                       # two Olympic pools filling with rock
        box(cv, 0, y, 420, 150, POOL, r=20, ow=7)
        for ln in range(1, 8):
            line(cv, [(-420 + ln * 105, y - 140), (-420 + ln * 105, y + 140)], 6, ramp('#ffffff'), a=0.5)
        kk = float(np.clip(k * 2 - j, 0, 1))
        rr = np.random.default_rng(j + 3)
        for m in range(int(40 * kk)):
            boulder(cv, rr.uniform(-380, 380), y + 120 - rr.uniform(0, 240) * kk, rr.uniform(22, 44), rr.uniform(0, 6), ROCK if m % 2 else ROCK2)
    n = int(6000 * ease(np.clip(lt / (dur * 0.5), 0, 1)))
    box(cv, 0, -620, 330, 80, ramp('#1a1a28'), r=30, ow=5)
    label(cv, '{:,} CU YD'.format(n), 0, -620, 96, (255, 236, 80), stroke=0)
    hook_text(cv, '2 OLYMPIC POOLS', lt, y=-800, size=110, color=(255, 255, 255), pop_t=dur * 0.45)
    return cv


def b3_onto(lt, dur, T):
    sx_, sy_ = shake(lt, dur * 0.55, 20, dur * 0.45, 30)
    cv = Canvas(sx_, sy_, 1.0)
    cv.background('#ff5a6a', '#ffd06a', vignette=0.3)
    road(cv)
    cliff(cv)
    tip = ease(float(np.clip((lt - 0.3) / (dur * 0.5), 0, 1))) * np.pi * 0.42
    suv(cv, -250, 820, 0.0, 1.25)
    semi(cv, 0, 760, -tip, 1.0)
    for j in range(3):                                                        # textbooks flying out of the window
        u = (T * 0.8 + j / 3) % 1
        box(cv, -260 - 220 * u, 600 - 300 * u + 300 * u * u, 30, 40, ramp(['#ffd21a', '#2ad8a8', '#ff7ac0'][j]), r=4, ow=3, alpha=1 - u)
    sbadge(cv, 'NURSING STUDENTS', -560, (255, 255, 255))
    hook_text(cv, 'AFTER FINALS', lt, y=-800, size=135, color=(255, 236, 80), pop_t=0.1)
    return cv


def b4_flew(lt, dur, T):
    cv = Canvas(0, 0, 1.0)
    cv.background('#2ad88a', '#c8ffe0', vignette=0.25)
    road(cv)
    k = float(np.clip(lt / (dur * 0.5), 0, 1))
    if k < 1:                                                                 # the SUV tumbling through the air
        suv(cv, -200 + 200 * k, 760 - 560 * np.sin(np.pi * k), -k * 2 * np.pi * 0.9, 1.25)
    else:
        suv(cv, 0, 760, 0.0, 1.25)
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
    box(cv, 0, 0, 440, 620, ROCK2, r=30, ow=7)                                # a close-up slab of the rock face
    k = ease(np.clip(lt / (dur * 0.8), 0, 1))
    crack = [(-300 + 80 * j * (1 + 0.6 * k), -500 + 150 * j + 40 * np.sin(j * 2)) for j in range(8)]
    line(cv, crack, 18 + 30 * k, ramp('#1a1410'), ow=0)
    for j in range(6):                                                        # rain running into the crack
        u = (T * 1.4 + j / 6) % 1
        x, y = crack[min(int(u * 7), 7)]
        disc(cv, x, y, 14, WATER, ow=2)
    for j in range(int(8 * k)):                                               # ice crystals wedging it open
        x, y = crack[j % 8]
        for a in range(3):
            ang = a * np.pi / 3
            line(cv, [(x - 30 * np.cos(ang), y - 30 * np.sin(ang)), (x + 30 * np.cos(ang), y + 30 * np.sin(ang))], 6, ICE)
    label(cv, 'RAIN', -230, 420, 80, (154, 220, 255))
    label(cv, '+ ICE', 200, 420, 80, (220, 245, 255))
    hook_text(cv, 'CRACKED APART', lt, y=-800, size=125, color=(255, 255, 255), pop_t=dur * 0.6)
    return cv


def b6_before(lt, dur, T):
    cv = Canvas(0, 0, 1.0 + 0.05 * ease(np.clip(lt / dur, 0, 1)))
    cv.background('#ff3a5a', '#7a1aff', vignette=0.25)
    road(cv)
    cliff(cv)
    for j in range(8):
        boulder(cv, -300 + j * 90, 760 - 40 * (j % 3), 40, j, ROCK)
    k = ease(np.clip(lt / 0.4, 0, 1))
    box(cv, -200, -300, 210 * k, 130 * k, ramp('#ffffff', '#e0e0e8', '#ffffff'), r=24, ow=6)   # calendar
    box(cv, -200, -400, 210 * k, 30 * k, ramp('#e2483d'), r=12, ow=0, shadow=0)
    label(cv, '1989', -200, -280, 150 * k, (40, 40, 60), stroke=0)
    hook_text(cv, 'SLID BEFORE', lt, y=-800, size=150, color=(255, 236, 80), pop_t=0.2)
    return cv


BEATS = [hype(b0_slide, (0.5,), speed=True), hype(b1_where, (0.1,)), hype(b2_pools, (-0.45,)), hype(b3_onto, (-0.55,)),
         hype(b4_flew, (-0.5,)), hype(b5_crack, (-0.6,)), hype(b6_before, (0.2,))]

if __name__ == '__main__':
    run(BEATS)

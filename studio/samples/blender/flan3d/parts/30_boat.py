
# ================================================================ the relief boat: a tarred clinker-built rowing boat from the tender. You sit in the bow; the
# stem post, the gunwales, a thwart and a coil of rope are in the bottom of the frame.
M_HULL = pbr('ph:weathered_plank_siding', 1.6, 'hull', tint=(0.2, 0.17, 0.14), bump=1.2, boxp=True, rough_add=-0.15)
M_HULLIN = pbr('ph:rough_wood', 1.3, 'hullin', tint=(0.42, 0.33, 0.24), bump=0.8, boxp=True)
M_ROPE = pbr('ph:Rope001', 9.0, 'rope', tint=(0.55, 0.48, 0.38), bump=1.0, boxp=True) if True else None
BOAT = empty('boat'); BL = 5.2; BB = 1.65; BD = 0.7
def _hull():
    vs = []; fs = []; NS = 28; NC = 14
    for i in range(NS + 1):
        s = i / NS; x = (s - 0.5) * BL                                          # stern -> bow
        bw = BB / 2 * (1 - abs(2 * s - 1) ** (2.4 if s > 0.5 else 3.5)) ** 0.55 + (0.0 if s > 0.5 else 0.08 * (1 - s))
        sheer = BD + 0.18 * (2 * s - 1) ** 2 + (0.06 if s > 0.5 else 0.0) * (2 * s - 1)
        keel = 0.04 + 0.12 * (2 * s - 1) ** 4
        for j in range(NC + 1):
            a_ = math.pi * j / NC                                               # round the bottom from port gunwale to starboard gunwale
            yy = -math.cos(a_) * bw; zz = keel + (sheer - keel) * (1 - math.sin(a_) ** 1.6)
            vs.append((x, yy, zz))
    for i in range(NS):
        for j in range(NC): fs.append((i * (NC + 1) + j, i * (NC + 1) + j + 1, (i + 1) * (NC + 1) + j + 1, (i + 1) * (NC + 1) + j))
    o = mesh('hull', vs, fs, M_HULL, BOAT); sl = o.modifiers.new('t', 'SOLIDIFY'); sl.thickness = 0.03; sl.offset = 1.0
    o.data.materials.append(M_HULLIN); sl.material_offset = 1; return o, vs, NS, NC
HULL, _hv, _NS, _NC = _hull()
def hull_pt(s, side):
    i = int(round(s * _NS)); j = 0 if side < 0 else _NC; return Vector(_hv[i * (_NC + 1) + j])
for sd in (-1, 1):                                                              # gunwale rails
    tube(f'gunwale{sd}', [hull_pt(s, sd) + Vector((0, 0, 0.02)) for s in np.linspace(0.02, 1.0, 26)], 0.032, M_HULLIN, BOAT, seg=8)
tube('stem', [hull_pt(1.0, 1) * 0 + Vector((BL / 2 - 0.02, 0, 0.1)), Vector((BL / 2 + 0.03, 0, 0.6)), Vector((BL / 2 + 0.02, 0, 1.0))], 0.05, M_HULLIN, BOAT, seg=8)
box('thwart', (0.24, BB * 0.86, 0.04), (0.9, 0, 0.46), M_HULLIN, parent=BOAT)
box('thwart2', (0.24, BB * 0.95, 0.04), (-0.4, 0, 0.46), M_HULLIN, parent=BOAT)
box('bowdeck', (0.6, 0.5, 0.03), (BL / 2 - 0.45, 0, 0.78), M_HULLIN, parent=BOAT)
for k in range(11):                                                             # ribs
    s = 0.1 + 0.8 * k / 10; x = (s - 0.5) * BL
    tube(f'rib{k}', [Vector((x, -math.cos(a_) * (hull_pt(s, 1).y - 0.03), 0.07 + (hull_pt(s, 1).z - 0.1) * (1 - math.sin(a_) ** 1.6))) for a_ in np.linspace(0.15, math.pi - 0.15, 9)],
         0.018, M_HULLIN, BOAT, seg=6)
_cv = []                                                                        # a coil of rope on the bow deck
for k in range(160):
    a_ = k / 160 * 2 * math.pi * 4; r_ = 0.09 + 0.012 * (k / 40)
    _cv.append(Vector((BL / 2 - 0.5 + r_ * math.cos(a_), 0.05 + r_ * math.sin(a_), 0.81 + 0.012 * (k // 40))))
tube('coil', _cv, 0.012, M_ROPE, BOAT, seg=8)
tube('painter', [Vector((BL / 2 - 0.4, 0.15, 0.82)), Vector((BL / 2 - 0.2, 0.08, 0.9)), Vector((BL / 2 + 0.01, 0.0, 0.92))], 0.012, M_ROPE, BOAT, seg=8)
OARS = []
for sd in (-1, 1):                                                              # oar looms visible at the edges as the crew pulls
    oa = empty(f'oarpiv{sd}', BOAT, loc=(-0.6, sd * BB * 0.47, 0.78))
    tube(f'oar{sd}', [Vector((0.0, sd * -0.9, 0.12)), Vector((0.0, sd * 2.6, -0.5))], 0.03, M_HULLIN, oa, seg=8)
    b_ = box(f'blade{sd}', (0.03, 0.55, 0.16), (0.0, sd * 2.5, -0.47), M_HULLIN, parent=oa); OARS.append(oa)
BOAT_PARTS = [BOAT] + list(BOAT.children_recursive)
BOAT_EYE = Vector((1.25, 0.0, 1.55))                                           # boat space: where your eyes are (sitting on the bow thwart)
def boat_set(p, heading, t, amp=1.0):
    """the boat at p (x, y; it floats), pointing along heading; it pitches and rolls with the swell; the oars pull"""
    BOAT.location = Vector((p.x, p.y, -0.32 + 0.16 * amp * math.sin(t * 1.1) + 0.06 * math.sin(t * 2.3 + 1)))
    BOAT.rotation_euler = (R(4.0) * amp * math.sin(t * 0.9 + 0.5), R(3.0) * amp * math.sin(t * 1.1 + 2.0), heading)
    ph = (t * 0.55) % 1.0
    for sd, oa in zip((-1, 1), OARS):
        sw = math.sin(ph * 2 * math.pi); oa.rotation_euler = (sd * R(8 + 6 * math.cos(ph * 2 * math.pi)), 0, sd * R(-25) * sw)

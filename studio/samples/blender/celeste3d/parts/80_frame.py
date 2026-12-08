# ================================================================ the twelve shots, frame by frame (hard cuts; first person except the night reconstruction)
def eyes(t, amt=1.0):
    return Vector((wob(t, 0.35, 1.0) * 0.012, wob(t, 0.3, 2.0) * 0.012, 0.006 * math.sin(t * 1.6) + wob(t, 0.4, 3.0) * 0.006)) * amt
def aim(t, amt=1.0):
    return Vector((wob(t, 0.45, 4.0), wob(t, 0.4, 5.0), wob(t, 0.5, 6.0) * 0.6)) * 0.012 * amt
def look_h(cp, tgt, lens, fstop, t, amt=1.0, focus=None, up=None, roll=0.0):
    d = (Vector(tgt) - Vector(cp)); L_ = d.length
    look(Vector(cp) + eyes(t, amt), Vector(tgt) + aim(t, amt) * L_, lens, fstop, focus=focus, up=up, roll=roll)
def walk_bob(u, spd=1.0):
    return Vector((0, 0, 0.018 * abs(math.sin(u * 5.2 * spd)) - 0.009)) + Vector((0.006 * math.sin(u * 2.6 * spd), 0, 0))
def toward(cp, a_, b_, k):
    """turn the head from a_ to b_ the way a person does: yaw and pitch each turn smoothly (shortest way round)"""
    da = (Vector(a_) - cp); db = (Vector(b_) - cp)
    ya, yb = math.atan2(da.y, da.x), math.atan2(db.y, db.x); dy = (yb - ya + math.pi) % (2 * math.pi) - math.pi
    pa, pb = math.atan2(da.z, da.xy.length), math.atan2(db.z, db.xy.length)
    yw, pt = ya + dy * k, lerp(pa, pb, k); L_ = lerp(da.length, db.length, k)
    return cp + Vector((math.cos(pt) * math.cos(yw), math.cos(pt) * math.sin(yw), math.sin(pt))) * L_
def chain(cp, pts, t, u):
    """look through a list of (target, t_start, t_end): each turn eases from the previous target to the next"""
    tg = pts[0][0]
    for p_, a_, b_ in pts[1:]: tg = toward(cp, tg, p_, smooth(a_, b_, u))
    return tg
def deck_up(amt=0.45):
    """the camera's up when standing aboard: mostly the world's up, a little of hers (you feel her roll)"""
    return (SHIP.matrix_world.to_3x3() @ Vector((0, 0, 1))).lerp(Vector((0, 0, 1)), 1 - amt).normalized()
def aboard(x, y, h=1.63): return sp(x, y, dz_at(x, y) + h)
SHIP_HEAD = R(28)                                                      # her mean heading (world)

# ---- the night: a gale, lightning; rain streaks round the camera
LTN = bpy.data.lights.new('lightning', 'SUN'); LTN.energy = 0.0; LTN.color = (0.75, 0.82, 1.0); LTN.angle = R(8)
LTN_O = bpy.data.objects.new('lightning', LTN); S.collection.objects.link(LTN_O); LTN_O.rotation_euler = (R(35), R(-25), R(80))
STRIKES = [(SH[9] + 0.9, 1.0), (SH[9] + 3.9, 0.8), (SH[9] + 7.2, 1.0), (SH[9] + 9.4, 0.7), (SH[10] + 1.4, 0.9), (SH[10] + 3.9, 0.6)]
def flash(t):
    v = 0.0
    for t0, s_ in STRIKES:
        d = t - t0
        if 0 <= d < 1.2: v += s_ * (math.exp(-d / 0.06) + 0.7 * math.exp(-max(0.0, d - 0.16) / 0.09) * (d > 0.16) + 0.25 * math.exp(-max(0.0, d - 0.42) / 0.2) * (d > 0.42))
    return v
N_RAIN = 1400
_rr = np.random.RandomState(31); _RX = _rr.uniform(-7, 7, N_RAIN); _RY = _rr.uniform(-9, 9, N_RAIN); _RZ0 = _rr.uniform(0, 1, N_RAIN); _RL = _rr.uniform(0.25, 0.6, N_RAIN)
M_RAIN = bpy.data.materials.new('rain'); M_RAIN.use_nodes = True; _rnt = M_RAIN.node_tree; _rnt.nodes.remove(_rnt.nodes['Principled BSDF'])
_rem = _rnt.nodes.new('ShaderNodeEmission'); _rem.inputs['Color'].default_value = (0.6, 0.66, 0.72, 1); _rem.inputs['Strength'].default_value = 0.35
_rtr = _rnt.nodes.new('ShaderNodeBsdfTransparent'); _rmx = _rnt.nodes.new('ShaderNodeMixShader'); _rmx.inputs['Fac'].default_value = 0.35
_rnt.links.new(_rtr.outputs[0], _rmx.inputs[1]); _rnt.links.new(_rem.outputs[0], _rmx.inputs[2]); _rnt.links.new(_rmx.outputs[0], _rnt.nodes['Material Output'].inputs['Surface'])
RAIN = mesh('rain', [(0, 0, 0)] * (N_RAIN * 4), [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(N_RAIN)], M_RAIN, smooth_=False); RAIN.hide_render = True
RAIN.visible_shadow = False; RAIN.visible_diffuse = False; RAIN.visible_glossy = False
def rain_frame(t, on, wind=Vector((-0.35, 0.15, -1.0))):
    RAIN.hide_render = not on
    if not on: return
    r_, u_, f_ = (CAM.rotation_quaternion.to_matrix().col[0], CAM.rotation_quaternion.to_matrix().col[1], -CAM.rotation_quaternion.to_matrix().col[2])
    c0 = CAM.location + f_ * 6.0; w = wind.normalized()
    zz = ((_RZ0 - t * 1.6) % 1.0) * 14.0 - 7.0
    P_ = np.zeros((N_RAIN, 4, 3)); side = np.array(r_.cross(w).normalized() if r_.cross(w).length > 1e-3 else Vector((1, 0, 0))) * 0.006
    for i_, (a_, b_) in enumerate(((0.0, -1), (0.0, 1), (1.0, 1), (1.0, -1))):
        P_[:, i_, :] = (np.array(c0)[None, :] + np.array(r_)[None, :] * _RX[:, None] + np.array(f_)[None, :] * _RY[:, None] * 0.6 + np.array((0, 0, 1))[None, :] * zz[:, None]
                        + np.array(w)[None, :] * (_RL[:, None] * a_) + side[None, :] * b_)
    RAIN.data.vertices.foreach_set('co', P_.reshape(-1)); RAIN.data.update()

def weather(night):
    if night:
        set_fog((0.07, 0.085, 0.1), 95.0); SKYB.inputs['Strength'].default_value = 0.16; bg_.inputs['Strength'].default_value = 0.12
        oc.wave_scale = 1.55; oc.choppiness = 1.25
    else:
        set_fog(FOG_COL, 260.0); SKYB.inputs['Strength'].default_value = 0.8; bg_.inputs['Strength'].default_value = 0.72
        oc.wave_scale = 1.4; oc.choppiness = 1.15
def storm_light(t, night):
    fl = flash(t) if night else 0.0
    LTN.energy = 7.0 * fl
    SKYB.inputs['Strength'].default_value *= (1.0 + 3.0 * fl); bg_.inputs['Strength'].default_value *= (1.0 + 2.5 * fl)
    return fl

def frame(f):
    t = f / FPS; k = shot_of(t); u = t - SH[k]; dur = SH[k + 1] - SH[k]; CAM.data.clip_start = 0.03
    sea_time(t); sky_drift(t)
    night = k in RECON; weather(night); storm_light(t, night)
    S.view_settings.exposure = -0.3
    ship_set(t, 1.8 if night else 1.0, SHIP_HEAD)
    show(OURS_PARTS, k == 0); show(BOAT_PARTS, k in (1, 9, 10)); crew_frame(t, k in (9, 10)); fume_frame(t, 0.0); tow_frame((0, 0, 0), (0, 0, 1), 0, t, on=False)
    TRAIL_O.hide_render = night; show(FRAY, not night)
    RAIN.hide_render = True; show(SWORD_TBL_PARTS, k == 8)
    inside({3: 'hold', 4: 'galley', 5: 'cabin', 7: 'cabin', 8: 'cabin'}.get(k, ''))
    bpy.context.view_layer.update()
    sl = math.atan2(math.sin(SHIP.rotation_euler.x), math.cos(SHIP.rotation_euler.x))
    slosh(HOLDW, _HW0, HOLD_WL, t, sl); slosh(GALW, _GW0, FH_FLOOR + 0.28, t, sl, 0.025, 2.5, 3.0)
    LAMP.rotation_euler = (-SHIP.rotation_euler.x * 0.9 + R(2) * math.sin(t * 1.9), -SHIP.rotation_euler.y * 0.9, 0)
    GLANT.rotation_euler = (-SHIP.rotation_euler.x * 0.9, -SHIP.rotation_euler.y * 0.9 + R(3) * math.sin(t * 1.3), 0)
    if k == 0:                                                         # ---- 1: from the Dei Gratia's bow: a ship ahead, drifting; then the telescope (its ring is added in the finish)
        set_fog(FOG_COL, 480.0)
        p = Vector((-118.0, -76.0)).lerp(Vector((-100.0, -64.0)), u / dur); hd = math.atan2(-p.y, -p.x) + R(24)
        ours_set(p, hd, t); bpy.context.view_layer.update()
        cp = OURS.matrix_world @ OURS_EYE; up = (OURS.matrix_world.to_3x3() @ Vector((0, 0, 1))).lerp(Vector((0, 0, 1)), 0.55).normalized()
        tg_s = sp(0.0, 0.0, 6.0); tg_d = sp(-2.0, 0.0, 2.9)
        tgl = word_t(1, 10) - 0.4                                     # "...the glass"
        ks = smooth(tgl - 0.3, tgl + 0.5, u)
        lens = lerp(lerp(34, 44, smooth(0.0, tgl - 0.5, u)), 120.0, ks)
        tg = tg_s.lerp(tg_d, ks) + shake(t, 0.7 * ks, 3.0, 1.1) + Vector((0, 0, 1.5 * (1 - ks) * math.sin(t * 0.4)))
        show(OURS_PARTS, ks < 0.6)
        sea_at(cp.x + 50, cp.y + 30); look_h(cp, tg, lens, 11 if ks < 0.5 else 22, t, 1.3, up=up, focus=sp(0, 0, 3))
    elif k == 1:                                                       # ---- 2: rowing over to her stern; the name; up at her empty rail
        p0 = Vector((-40.0, -15.0)); p1 = Vector((-18.6, -4.6)); kk = smooth(0.0, dur + 1.5, u) * 1.08
        pl = p0.lerp(p1, min(kk, 1.0)); pw = sp(pl.x, pl.y, 0.0)
        hd = SHIP.rotation_euler.z + math.atan2(p1.y - p0.y + 1.2, p1.x - p0.x) - R(5) * smooth(4.0, dur, u)
        boat_set(Vector((pw.x, pw.y)), hd, t, 0.9); bpy.context.view_layer.update()
        cp = BOAT.matrix_world @ BOAT_EYE; up = (BOAT.matrix_world.to_3x3() @ Vector((0, 0, 1))).lerp(Vector((0, 0, 1)), 0.6).normalized()
        tn = word_t(2, 9) - SH[1]; tl = word_t(2, 16) - SH[1]
        name = sp(SHIP_X0, 0.0, deck_z(SHIP_X0) + 0.25); rail = sp(-11.5, -1.2, 7.0); hull = sp(-6.0, -2.0, 2.2)
        tg = chain(cp, [(hull, 0, 0), (name, tn - 1.4, tn + 0.2), (rail, tl - 0.2, tl + 2.6)], t, u)
        sea_at(cp.x + 25, cp.y + 10); look_h(cp, tg, lerp(30, 24, smooth(tl - 0.2, tl + 2.6, u)), 9, t, 1.2, up=up)
    elif k == 2:                                                       # ---- 3: aboard, in the passage by the cabin, facing aft: the wheel turning by itself; the rope over the rail; the open lazarette; the binnacle
        cp = aboard(-11.3, -2.6).lerp(aboard(-11.85, -2.5), smooth(0.0, dur, u)) + walk_bob(u, 0.6) * (1 - smooth(1.2, 1.6, u))
        a0 = sp(-13.7, 0.0, deck_z(-13.7) + 1.25); a1 = sp(-12.75, -2.9, deck_z(-12.75) + 0.7); a2 = sp(LAZ_H[0], LAZ_H[1], deck_z(LAZ_H[0]) - 0.1); a3 = sp(-13.25, 0.3, deck_z(-13.25) + 1.15)
        tr = word_t(3, 10) - SH[2]; th = word_t(3, 16) - SH[2]; tc = word_t(3, 22) - SH[2]
        tg = chain(cp, [(a0, 0, 0), (a1, tr - 0.6, tr + 0.7), (a2, th - 0.6, th + 0.6), (a3, tc - 0.6, tc + 0.7)], t, u)
        sea_at(cp.x, cp.y); look_h(cp, tg, lerp(22, 27, smooth(tc - 0.6, tc + 1.5, u)), 5.5, t, 0.8, up=deck_up())
    elif k == 3:                                                       # ---- 4: the open fore hatch: down into the flooded hold; then the rod on the deck
        S.view_settings.exposure = 0.6
        cp = aboard(8.75, -1.45).lerp(aboard(9.2, -1.1, 1.42), smooth(0.0, 4.0, u))
        a0 = sp(10.2, 0.1, HOLD_WL + 0.3); a1 = sp(10.6, 0.35, HOLD_WL); a2 = sp(SOUND_P.x + 0.1, SOUND_P.y + 0.05, SOUND_P.z)
        tr = word_t(4, 18) - SH[3]
        tg = chain(cp, [(a0, 0, 0), (a1, 1.0, 4.0), (a2, tr - 0.5, tr + 1.2)], t, u)
        sea_at(cp.x, cp.y); look_h(cp, tg, lerp(24, 28, smooth(1.0, 4.0, u)) + 12 * smooth(tr - 0.5, tr + 1.2, u), 4.5, t, 0.6, up=deck_up(0.3))
    elif k == 4:                                                       # ---- 5: the galley from its door: neat, stowed; the stores; water over the floor
        S.view_settings.exposure = 0.35
        cp = sp(4.5, -2.4, FH_FLOOR + 1.3).lerp(sp(4.5, -1.5, FH_FLOOR + 1.38), smooth(0.0, 2.2, u))   # under the door head (it tops out at FH_Z0+1.75)
        a0 = sp(5.8, 0.55, FH_FLOOR + 0.85); a1 = sp(5.2, 1.35, FH_FLOOR + 1.15); a2 = sp(4.7, 1.1, FH_FLOOR + 0.45)
        tf = word_t(5, 11) - SH[4]
        tg = chain(cp, [(a0, 0, 0), (a1, 1.4, 2.6), (a2, tf - 0.6, tf + 0.9)], t, u)
        sea_at(cp.x, cp.y); look_h(cp, tg, 20, 4.0, t, 0.6, up=deck_up(0.3))
    elif k == 5:                                                       # ---- 6: the captain's cabin: the bunk with the small hollow; her dress, her doll; the organ; the sword
        S.view_settings.exposure = 0.45
        cp = sp(-8.6, -1.05, CAB_FL + 1.55).lerp(sp(-10.75, -0.75, CAB_FL + 1.35), smooth(0.0, dur, u))
        a0 = sp(DENT[0], DENT[1], BK_Z + 0.2); a1 = sp(BK_X1 - 0.6, BK_Y0, BK_Z + 0.25); a2 = sp(-10.3, 0.95, CAB_FL + 0.2)
        a3 = MEL.matrix_world @ Vector((0, 0, 0.85)); a4 = SWORD_BED.matrix_world.translation + Vector((0, 0, 0.02))
        t1 = word_t(6, 13) - SH[5]; t2 = word_t(6, 16) - SH[5]; t3 = word_t(6, 20) - SH[5]; t4 = word_t(6, 25) - SH[5]
        tg = chain(cp, [(a0, 0, 0), (a1, t1 - 0.4, t1 + 0.4), (a2, t2 - 0.2, t2 + 0.6), (a3, t3 - 0.9, t3 + 0.5), (a4, t4 - 0.3, t4 + 1.0)], t, u)
        sea_at(cp.x, cp.y); look_h(cp, tg, lerp(22, 32, smooth(t4 - 0.1, t4 + 1.2, u)), 3.5, t, 0.5, up=deck_up(0.25))
    elif k == 6:                                                       # ---- 7: the main hatch: the empty chocks where the yawl sat, its lashings slack
        cp = aboard(MAIN_H[0] - 0.9, -2.45).lerp(aboard(MAIN_H[0] - 0.7, -2.2), smooth(0.0, dur, u))
        sea_at(cp.x, cp.y); look_h(cp, sp(MAIN_H[0], 0.25, MAIN_TOP + 0.25), 22, 6, t, 0.7, up=deck_up())
    elif k == 7:                                                       # ---- 8: the chart desk: the open, empty instrument cases; (cut) the slate on the table; then nothing
        S.view_settings.exposure = 0.45
        TS = B[8] - 0.05
        if t < TS:
            cp = sp(-7.35, -0.85, CAB_FL + 1.5).lerp(sp(-7.45, -0.95, CAB_FL + 1.42), smooth(0.0, TS - SH[7], u))
            d0 = sp(DESK.x + 0.05, DESK.y + 0.05, DESK.z + 0.02); d1 = sp(DESK.x, DESK.y - 0.2, DESK.z + 0.35)
            tp = word_t(7, 14) - SH[7]
            tg = chain(cp, [(d0, 0, 0), (d1, tp - 0.6, tp + 0.6)], t, u)
            sea_at(cp.x, cp.y); look_h(cp, tg, 26, 3.2, t, 0.45, up=deck_up(0.25))
        else:
            u2 = t - TS; d2 = SH[8] - TS; tn = word_t(8, 17) - TS
            cp = sp(-9.35, -0.75, CAB_FL + 1.32).lerp(sp(-9.6, -0.5, CAB_FL + 1.16), smooth(0.0, tn, u2)).lerp(sp(-9.1, -0.95, CAB_FL + 1.5), smooth(tn - 0.3, d2, u2))
            sl_ = SLATE.matrix_world.translation
            tg = chain(cp, [(sl_, 0, 0), (sp(SKY_X + 1.3, -0.3, CAB_FL + 0.5), tn + 0.4, d2)], t, u2)
            sea_at(cp.x, cp.y); look_h(cp, tg, lerp(30, 36, smooth(0.0, tn, u2)) - 8 * smooth(tn, d2, u2), 3.2, t, 0.45, up=deck_up(0.25))
    elif k == 8:                                                       # ---- 9: the sword drawn on the table: the stains (not blood); the camera slides down the blade
        S.view_settings.exposure = 0.5
        bpy.context.view_layer.update(); a_, b_ = sword_axis()
        kk = smooth(0.0, dur, u); c_ = a_.lerp(b_, lerp(0.2, 0.8, kk)); side = (b_ - a_).cross(Vector((0, 0, 1))).normalized()
        if side.dot(c_ - SHIP.matrix_world @ TBL) < 0: side = -side         # from the table's edge, looking back across it at the slate
        cp = c_ + side * 0.32 + Vector((0, 0, 0.3)) - (b_ - a_).normalized() * 0.12
        sea_at(cp.x, cp.y); look_h(cp, c_ + (b_ - a_).normalized() * 0.08, 34, 2.2, t, 0.3, up=deck_up(0.2))
    elif k == 9:                                                       # ---- 10: the night: fumes from the hatch; the yawl alongside; it falls astern on its line
        S.view_settings.exposure = 0.0
        tf = word_t(10, 2) - SH[9]; tb = word_t(10, 10) - SH[9]
        fume_frame(t, smooth(tf - 0.8, tf + 0.8, u) * (1 - smooth(tb + 1.5, tb + 3.0, u)) * 0.9)
        ka = smooth(tb + 0.3, dur, u)
        yl = Vector((-7.5, -5.3)).lerp(Vector((-32.0, -9.5)), ka ** 1.3); yw = sp(yl.x, yl.y, 0)
        boat_set(Vector((yw.x, yw.y)), SHIP.rotation_euler.z + math.pi + R(6) * math.sin(t * 0.4), t, 1.6); bpy.context.view_layer.update()
        crew_frame(t, True, row=smooth(tb, tb + 1.0, u))
        bow = BOAT.matrix_world @ Vector((BL / 2, 0.0, 0.9))
        tow_frame(sp(TRAIL_TOP.x, TRAIL_TOP.y, TRAIL_TOP.z), bow, lerp(2.5, 0.4, ka), t)
        cp = sp(-26.0, -30.0, 15.5).lerp(sp(-30.0, -24.0, 11.0), smooth(0.0, dur, u))
        tg = sp(-6.0, -2.0, 3.0).lerp(sp(-18.0, -6.0, 1.0), smooth(tb, dur, u))
        look(cp + shake(t, 0.05, 6.0, 0.6), tg, lerp(26, 30, smooth(0.0, dur, u)), 14); sea_at(cp.x * 0.6, cp.y * 0.6)
        rain_frame(t, True)
    elif k == 10:                                                      # ---- 11: the yawl alone in the dark; the line slack and broken; she is gone into the murk
        S.view_settings.exposure = 0.0
        yl = Vector((-120.0, -30.0)); yw = sp(yl.x, yl.y, 0)
        boat_set(Vector((yw.x, yw.y)), SHIP.rotation_euler.z + R(170), t, 1.7); bpy.context.view_layer.update()
        crew_frame(t, True, row=0.25)
        bow = BOAT.matrix_world @ Vector((BL / 2, 0.0, 0.9)); fwd = (BOAT.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized()
        tow_frame(bow, bow + fwd * 9.0 + Vector((0, 0, -1.0)), 0.9, t)
        bh = BOAT.rotation_euler.z; fw = Vector((math.cos(bh), math.sin(bh), 0)); sd_ = Vector((-math.sin(bh), math.cos(bh), 0))
        cp = BOAT.location.copy(); cp.z = 0.0; cp = cp - fw * 7.5 + sd_ * 2.4 + Vector((0, 0, 2.7 + 0.3 * math.sin(t * 0.9)))
        tg = (BOAT.location + fw * 1.0 + Vector((0, 0, 0.6))).lerp(BOAT.location + fw * 16.0 + Vector((0, 0, 1.2)), smooth(0.0, dur, u) * 0.6)
        look(cp + shake(t, 0.05, 5.0, 0.7), tg, 26, 12); sea_at(cp.x, cp.y)
        rain_frame(t, True)
    else:                                                              # ---- 12: the stern: the rope over the taffrail, trailing in the sea to its frayed end; then the empty sea
        cp = aboard(-14.5, -1.05).lerp(aboard(-14.75, -1.0, 1.66), smooth(0.0, 3.0, u))
        near = sp(SHIP_X0 - 0.6, -0.95, 0.3); end = sp(SHIP_X0 - 0.35 - 26.0, -0.95 - 1.3 - 1.3, 0.0)
        mid = sp(SHIP_X0 - 0.35 - 11.0, -2.3, 0.0); sky = sp(SHIP_X0 - 120.0, -12.0, 4.0)
        tr = word_t(12, 9) - SH[11]; tsn = word_t(12, 22) - SH[11]; tq = word_t(12, 26) - SH[11]
        tg = chain(cp, [(sp(TRAIL_TOP.x, TRAIL_TOP.y, TRAIL_TOP.z - 0.3), 0, 0), (near, 0.6, 2.0), (mid, tr - 0.2, tr + 2.0), (end, tr + 1.8, tsn + 0.2), (sky, tq + 0.4, dur - 0.6)], t, u)
        lens = lerp(24, 34, smooth(tr - 0.2, tr + 2.0, u)) + 10 * smooth(tr + 1.8, tsn + 0.2, u) * (1 - smooth(tq + 0.4, dur - 0.6, u)) - 4 * smooth(tq + 0.4, dur - 0.6, u)
        sea_at(cp.x - 20, cp.y); look_h(cp, tg, lens, 7, t, 0.5, up=deck_up())
ALL_OBJS = [o for o in S.objects]

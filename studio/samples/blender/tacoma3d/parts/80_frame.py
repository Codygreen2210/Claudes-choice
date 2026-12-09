# ================================================================ the timeline: one continuous camera through all of it
# camera rigs (each a function of t -> (pos, target, lens)); the film crossfades between them with smooth handoffs
DOOR_C = bpy.data.objects['car_coats_door']
T_STOP = 33.0
def coats_x(t):
    x0 = 488.0; v = 18.0; t0 = 17.5
    if t <= T_TWIST0: return x0 - v * (t - t0)
    d_ = T_STOP - T_TWIST0; u = min(t - T_TWIST0, d_)
    return x0 - v * (T_TWIST0 - t0) - (v * u - v * u * u / (2 * d_))
def coats_y(t):
    if t < T_SLIDE: return 2.0
    k = smooth(T_SLIDE, T_SLIDE + 1.2, t); ph = 2 * math.pi * (t - T_SLIDE) / TW_P
    y = 2.0 + k * 0.95 * math.sin(ph) * (1 - smooth(T_OUT, T_OUT + 1.5, t)) + smooth(T_OUT - 0.5, T_OUT + 2.5, t) * 0.9
    return clamp(y, 0.95, 3.0)
def car_mat(c, t):
    """Coatsworth's car on the road (faces -x), or riding its falling piece down"""
    if c is CAR_C:
        tl = T_FALL + FALL_DT[3]
        if t >= tl:
            on, M = fall_tf(3, t); return M @ car_mat(c, tl - 1e-4)
        x = coats_x(t); y = coats_y(t); yaw = math.pi + (R(7) * math.sin(2 * math.pi * (t - T_SLIDE) / TW_P + 0.8) * smooth(T_SLIDE, T_SLIDE + 1.0, t) if t > T_SLIDE else 0.0)
        return deck_mat(x, y, t, 0.0) @ Matrix.Rotation(yaw, 4, 'Z')
    i = JOY.index(c); x0, y0, v = JOY_RUN[i]; x = x0 + v * t
    return deck_mat(x, y0, t, 0.0) @ Matrix.Rotation(0.0 if v > 0 else math.pi, 4, 'Z')
JOY_RUN = [(170.0, -2.0, 12.0), (330.0, 2.0, -11.0), (40.0, -2.0, 13.0), (262.0, 2.0, -10.0)]
# ---- Coatsworth on foot: out of the door, back toward the rear door for Tubby, thrown down, crawling east to the tower
def man_state(t):
    """(mesh key, world matrix) or None"""
    if t < T_OUT - 0.25 or t > T_SNAP - 0.5: return None
    Mc = car_mat(CAR_C, min(t, T_OUT + 2.5))
    def on_deck(p_car, face_dir_car, extra=Matrix()):
        pw = Mc @ Vector(p_car); dw = (Mc.to_3x3() @ Vector(face_dir_car)); yaw = math.atan2(dw.y, dw.x) + math.pi / 2
        return deck_mat(pw.x, pw.y, t, 0.0) @ Matrix.Rotation(yaw, 4, 'Z') @ extra
    if t < T_OUT + 0.55:                                                      # rising out of the seat beside the open door
        k = smooth(T_OUT - 0.25, T_OUT + 0.55, t); key = ('crouch', int(round(2 * (1 - k))))
        return key, on_deck((0.3, 1.3, 0), (0, 1, 0), Matrix.Translation((0, 0, -MAN_LOW[key])))
    if t < T_THROWN:                                                          # stumbling back along the car toward the rear door
        k = smooth(T_OUT + 0.55, T_THROWN, t); p = Vector((0.3, 1.3, 0)).lerp(Vector((-0.95, 1.45, 0)), k)
        key = ('stagger', int(((t - T_OUT) * 1.6 * 6)) % 6)
        return key, on_deck(p, (lerp(0.0, -1.0, smooth(0.0, 0.3, k)), lerp(1.0, 0.15, smooth(0.0, 0.3, k)), 0), Matrix.Translation((0, 0, -MAN_LOW[key])))
    p0 = Vector((-0.95, 1.45, 0)); fd = (-1.0, 0.15, 0)
    if t < T_THROWN + 0.6:                                                    # thrown down onto his hands
        k = smooth(T_THROWN, T_THROWN + 0.6, t)
        key = ('fall', min(4, int(k * 5)))
        return key, on_deck(p0, fd, Matrix.Rotation(R(78) * k * k, 4, 'X') @ Matrix.Translation((0, 0, -MAN_LOW[key])))
    u = max(0.0, t - T_THROWN - 0.6); ck = int(u * 1.15 * NCRAWL) % NCRAWL
    pw = Mc @ p0; xw = pw.x + 0.55 * u                                       # crawling toward the east tower
    return ('crawl', ck), deck_mat(xw, pw.y + 0.25 * math.sin(u * 0.4), t, 0.0) @ Matrix.Rotation(math.pi / 2, 4, 'Z') @ CRAWL_M

def rig(t, n):
    """the camera rigs: (pos, target, lens)"""
    if n == 0: u = smooth(0.0, 6.0, t); return V3(340, -16.5, 63.4).lerp(V3(322, -15.5, 66.5), u), V3(90, 0, 60.5), 75.0
    if n == 1: return V3(446, -27, 124) + V3(-1.5, 0.5, 0) * (t - 8), V3(-120, 0, 56), 45.0
    if n == 2: return V3(441, -27, 122) + V3(-1.0, 0.3, 0) * (t - 11), V3(200, 0, 60), 75.0
    if n == 3:                                                                # the storm wide; then follow Coatsworth's car past the east tower
        k = smooth(18.0, 20.6, t); pc = car_mat(CAR_C, max(t, T_CAR - 2.0)).translation
        p0 = V3(522, -212, 97) + V3(-3.0, 1.5, -0.4) * (t - 16)
        return p0.lerp(V3(478, -118, 79), k), V3(320, 4, 63).lerp(pc + V3(0, 0, 1.0), smooth(17.6, 18.8, t)), lerp(30.0, 55.0, k)   # (off to the side so the tower never blocks him)
    if n == 4:                                                                # riding beside the car, at the rear window: Tubby looking out
        Mc = car_mat(CAR_C, t); return Mc @ V3(-0.2, 3.0, 1.85), Mc @ V3(-0.85, 0.45, 1.35), 28.0
    if n == 5:                                                                # up behind the car, looking west down the road
        xc = coats_x(t); k = smooth(25.6, 31.0, t)
        return V3(xc + 34, -3.6, DZ + 11).lerp(V3(336, 0.0, DZ + 4.6), k), V3(xc - 90, 0, DZ - 3).lerp(V3(80, 0, DZ + 0.3), k), lerp(30.0, 35.0, k)   # low down the road: it twists like a ribbon
    if n == 6:                                                                # beside the car: the slide, the door, the man
        Mc = car_mat(CAR_C, min(t, T_OUT + 2.5)); pc = Mc.translation; ms = man_state(max(t, T_OUT + 0.7))
        tg = (pc + V3(0.4, -1.4, 0.9)).lerp(ms[1].translation * 0.6 + pc * 0.4 + V3(0, 0, 0.8), smooth(T_OUT - 0.3, T_OUT + 0.9, t))
        return pc + V3(-10.0, -4.2, 5.4), tg, 30.0                         # over the road (outside the girder it rose into the view)
    if n == 7:                                                                # behind him as he crawls, the east tower ahead
        ms = man_state(min(t, T_SNAP - 0.6)); pm = ms[1].translation if ms else V3(252, 1.6, DZ)
        return pm + V3(-5.2, -2.4, 2.2), pm + V3(10.0, 0.6, 0.2), 32.0
    if n == 8:                                                                # close on the ropes as they snap, then back for the whole 600 ft and the splash
        k = smooth(47.2, 51.0, t)
        return V3(292, -42, 71).lerp(V3(312, -152, 86), k), V3(245, 0, 63).lerp(V3(172, 0, 38), k), lerp(28.0, 24.0, k)
    if n == 9: return V3(WIND_X + 14.5, -0.6 + 0.04 * (t - 56), DZ - 0.6 - 0.02 * (t - 56)), V3(XA, 0.0, DZ - 0.8), 26.0
    if n == 10:
        k = smooth(70.3, 73.8, t)
        pts = [V3(WIND_X + 14.5, 0.0, DZ - 0.6), V3(110, -20, 38), V3(128, -30, 6), V3(136, -26, -16), V3(140, -16, -46)]
        seg = min(3, int(k * 4)); u = k * 4 - seg; p0 = pts[max(seg - 1, 0)]; p1 = pts[seg]; p2 = pts[seg + 1]; p3 = pts[min(seg + 2, 4)]
        u2 = u * u; u3 = u2 * u; p = 0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u2 + (-p0 + 3 * p1 - 3 * p2 + p3) * u3)
        return p, V3(XA, 0, DZ - 0.8).lerp(V3(WRECK[1].location.x, WRECK[1].location.y, -53), smooth(0.02, 0.85, k)), 26.0
    if n == 11:                                                               # gliding low along the wreck, the anemones close by
        k = smooth(73.8, TOTAL, t); w1 = WRECK[1].location; w2 = WRECK[2].location
        return V3(140, -16, -46).lerp(V3(w2.x + 4, w2.y - 13, -49.5), k), V3(w1.x, w1.y, -53.5).lerp(V3(w2.x - 3, w2.y, -53.5), k), 24.0
# handoffs: (rig from, rig to, t0, t1[, lift][, 'pt' = both rigs look at the same thing: blend the target points so the aim stays on it])
HAND = [(0, 1, 4.6, 8.0), (1, 2, 10.0, 12.2), (2, 3, 13.8, 18.0), (3, 4, 21.8, 24.2, 6.0, 'pt'), (4, 5, 25.4, 28.4), (5, 6, 33.3, 36.4), (6, 7, 40.0, 42.2),
        (7, 8, 44.4, 47.0, 9.0), (8, 9, 53.0, 56.2), (9, 10, 70.3, 70.31), (10, 11, 73.8, 73.81)]
def camera_at(t):
    cur = 0
    for (a_, b_, t0, t1, *lift) in HAND:
        if t < t0: break
        if t < t1:                                                      # move along a line, but turn the view by the shortest arc (no whip when a near target hands off to a far one)
            k = smooth(t0, t1, t); pa, ta, la = rig(t, a_); pb, tb, lb = rig(t, b_)
            p = pa.lerp(pb, k); fa = (ta - pa); fb = (tb - pb); da, db = fa.length, fb.length
            if lift and lift[0]: p = p + V3(0, 0, lift[0] * math.sin(math.pi * k))         # arc up over the deck edge
            if len(lift) > 1 and lift[1] == 'pt':                      # (turning by the arc let the aim drift off the car into the tower leg)
                # Orbit in on the target: the camera's bearing from the target turns by the arc and its distance shrinks evenly (in log),
                # so the view turns at a steady rate. A straight line in swung the aim 6 deg a frame in the last few metres.
                T_ = ta.lerp(tb, smooth(t0, t0 + 0.5 * (t1 - t0), t)); ua, ub = pa - T_, pb - T_
                qo = ua.normalized().rotation_difference(ub.normalized()); u_ = Quaternion().slerp(qo, k) @ ua.normalized()
                return T_ + u_ * math.exp(lerp(math.log(ua.length), math.log(ub.length), k)) + V3(0, 0, lift[0] * math.sin(math.pi * k)), T_, lerp(la, lb, k)   # lifted: it came in low beside the girder
            q = fa.normalized().rotation_difference(fb.normalized()); fw = Quaternion().slerp(q, k) @ fa.normalized()
            return p, p + fw * lerp(da, db, k), lerp(la, lb, k)
        cur = b_
    return rig(t, cur)

def frame(f):
    t = story_t(f / FPS)                     # film time -> the picture's own clock (see read.json in the head)
    # weather: summer until the fade into November 7
    kn = smooth(T_NOV, T_NOV1, t)
    cp, ct, ln = camera_at(t); under = cp.z < -0.3
    sky_set(kn, under)
    if under: set_fog((0.05, 0.18, 0.18), 70.0)
    FARSEA.material_slots[0].material = M_UNDERSURF if under else M_FARSEA
    UDOME.hide_render = not under; UDOME.location = cp
    sea_set(t, kn); sea_at(cp.x, cp.y); under_show(t > T_DIVE - 1.0)
    # the motion of the road
    MOT['gal'] = lerp(1.45, 0.9, kn) * (1 - smooth(T_TWIST0 - 0.5, T_TWIST1 + 0.5, t)) + 0.12 * smooth(T_TWIST0, T_TWIST1, t)
    MOT['tw_t0'] = word_of(6, 'rose') - TW_P / 4                               # at full tilt on "rose"
    tw = 0.52 * smooth(T_TWIST0, T_TWIST0 + 2.2, t)
    if t > T_DIAG: tw = lerp(0.52, 0.42, smooth(T_DIAG, T_DIAG + 2.0, t))                          # resonance: a steady rock
    if t > T_FLUT: tw = lerp(0.42, 1.25, smooth(T_FLUT + 0.5, word_of(11, 'apart') + 0.2, t))       # flutter: each twist bigger than the last
    MOT['tw'] = tw
    deck_frame(t); cables_frame(t)
    # cars
    for i, c in enumerate(JOY):
        on = t < 15.3; car_show(c, on)
        if on: c.matrix_world = car_mat(c, t)
    con = T_CAR - 2.0 < t < T_SPLASH + 2.5 and not under
    car_show(CAR_C, con)
    if con:
        CAR_C.matrix_world = car_mat(CAR_C, t)
        if t > T_SPLASH + 0.6 and CAR_C.matrix_world.translation.z < -3.0: car_show(CAR_C, False)
    DOOR_C.rotation_euler = (0, 0, -R(62) * smooth(T_OUT - 0.5, T_OUT - 0.05, t))
    for o in DOG_PARTS: o.hide_render = not con
    DOG.rotation_euler = (0, 0, R(10) * math.sin(t * 1.3))
    # Coatsworth
    ms = man_state(t)
    MAN.hide_render = ms is None
    if ms: man_set(ms[0], ms[1])
    # the splash, the diagram, under the water
    spray_frame(t); foam_frame(t); mist_frame(t)
    if under: FOAMP.hide_render = True
    DOGLT.data.energy = 6.0 * smooth(T_CAR + 1.0, T_CAR + 2.5, t) * (1 - smooth(VO[4][1] + 0.5, VO[4][1] + 2.0, t))
    dg = T_DIAG + 0.5 < t < T_DIVE + 1.4
    wv, thv = deck_wt([WIND_X], t)
    WIND_A.outputs[0].default_value = smooth(T_DIAG + 0.5, T_DIAG + 2.5, t) * (1 - smooth(T_DIVE, T_DIVE + 1.2, t))
    wind_frame(t, dg, float(thv[0]), DZ + ZC + float(wv[0]), smooth(T_FLUT, word_of(11, 'apart'), t))
    glow_frame(t, word_of(11, 'solid') - 0.2 < t < word_of(11, 'sail', end=True) + 0.8)
    if t > T_DIVE - 1.0: kelp_frame(t); fish_frame(t)
    # the camera
    sh = shake(t, 0.05 * kn * (1 - smooth(T_DIAG, T_DIAG + 1, t)) * (0 if under else 1), 2.0, 1.3)
    look(cp + sh, ct, ln, 11.0 if not under else 8.0)

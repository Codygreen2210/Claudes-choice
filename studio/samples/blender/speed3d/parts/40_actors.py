# ================================================================ the seven levels: who, how fast (m/s), how much the slow-motion run is slowed, which way it comes from
EV = json.load(open(os.path.join(HERE, 'events.json')))
MPH = 0.44704
EPS = 0.0254                      # it stops one inch from the lens
LV = []
_spec = [('car', CAR, 70, 4), ('ball', BALL, 100, 16), ('train', TRAIN, 200, 12), ('liner', LINER, 550, 25), ('jet', JET, 1875, 50),
         ('bullet', BUL, 2700, 2400), ('meteor', MET, 40000, 1500)]
for k, (nm, o, mph, K) in enumerate(_spec):
    x_, z_ = LANE[nm]; P = Vector((x_, 0.0, z_))
    d_ = (BALL_REL - P).normalized() if nm == 'ball' else (MET_COME.copy() if nm == 'meteor' else Vector((0, 1, 0)))
    if nm == 'bullet': d_ = (Quaternion((0, 0, 1), R(8)) @ Quaternion((1, 0, 0), R(3)) @ Vector((0, 1, 0))).normalized()   # a touch off-line, so its side shows
    look_ = MET_DIR.copy() if nm == 'meteor' else (Vector((0, 1, 0)) if nm == 'bullet' else d_)
    v = mph * MPH; go, stop = EV['GO'][k], EV['STOP'][k]
    Dreal = EPS + v * (stop - go) if nm != 'ball' else (BALL_REL - P).length
    if nm == 'ball': go = stop - (Dreal - EPS) / v
    w0, w1 = EV['REW1'][k], EV['SLOW1'][k]; Dslow = EPS + v * (w1 - w0) / K
    q = Vector((0, 1, 0)).rotation_difference(d_)
    LV.append(dict(nm=nm, o=o, mph=mph, v=v, K=K, P=P, dir=d_, look=look_, q=q, go=go, stop=stop, rew0=EV['REW0'][k], rew1=w0, slow1=w1, Dreal=Dreal, Dslow=Dslow))
    print(f'level {k + 1} {nm:7s} {mph:>6} mph  real run {Dreal:9.1f} m in {stop - go:4.2f} s   slow run {Dslow:6.1f} m in {w1 - w0:4.2f} s ({K}x)')
for o in (CAR, BALL, TRAIN, LINER, JET, BUL, MET):
    o.rotation_mode = 'QUATERNION'
def dist_at(L, t):
    """nose-to-lens distance (m) at time t; None before it sets off"""
    if t < L['go'] - 0.05: return None
    if t < L['stop']: return EPS + (L['Dreal'] - EPS) * clamp((L['stop'] - t) / (L['stop'] - L['go']), 0, 1)
    if t < L['rew0']: return EPS
    if t < L['rew1']: return EPS + (L['Dslow'] - EPS) * sm(clamp((t - L['rew0']) / (L['rew1'] - L['rew0']), 0, 1))
    if t < L['slow1']: return EPS + (L['Dslow'] - EPS) * (L['slow1'] - t) / (L['slow1'] - L['rew1'])
    return EPS
def mode_at(L, t):
    if t < L['stop']: return 'real'
    if t < L['rew0']: return 'held'
    if t < L['rew1']: return 'rewind'
    if t < L['slow1']: return 'slow'
    return 'frozen'
T_HALF, T_TWICE, T_QUART, T_BIG, T_CROSS, T_FIELD = EV['HALF'], EV['TWICE'], EV['QUART'], EV['BIG'], EV['CROSS'], EV['FIELD']
T_SOUND, T_HEAR, T_BOOM = EV['SOUND'], EV['HEAR'], EV['BOOM']
T_LATE, T_FILLS, T_GUESS, T_LOOKUP, T_STAR, T_MILES, T_REVEAL = EV['LATE'], EV['FILLS'], EV['GUESS'], EV['LOOKUP'], EV['STAR'], EV['MILES'], EV['REVEAL']
json.dump([dict(nm=L['nm'], mph=L['mph'], go=L['go'], stop=L['stop'], rew0=L['rew0'], rew1=L['rew1'], slow1=L['slow1'], Dreal=L['Dreal'], Dslow=L['Dslow'], K=L['K'])
           for L in LV], open(os.path.join(HERE, 'levels.json'), 'w'), indent=1) if os.environ.get('WRITE_LEVELS') else None

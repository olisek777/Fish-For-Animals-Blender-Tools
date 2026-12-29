# Clips of the V4 fish. One grammar for all of them: a wave travels down the body, fins answer late, the eyes look first.
# Every fish brings its own numbers, its own gesture and its own temper. Marker times come from the game source (moves.MARKS).
#
# spec of author(m, S)
#   spine   [(bone, share)] from the front of the bend to the tail; axis 'h' (side to side) or 'v' (up and down)
#   amp     degrees of the last link at full cruise per share 1;  lag = phase per link;  beat = seconds of one tail beat
#   sway    how much the front answers the tail (0 = needle, 1 = the whole animal wags)
#   fins    [dict(b=[bones root..tip], ax=axis, amp=deg, ax2=axis, amp2=deg (quarter turn later), lag=rad per link, grow=per link,
#            ph=phase, rate=cycles per body beat, fast=True (runs on the flutter clock), oax=axis, open=deg, fold=deg, alt=right side half a turn later)]
#            Chains whose names end in L are mirrored. Whiskers, ribbons and antennae are the same thing with more lag.
#   flutter cycles per second of the fast fins;  jaw = bone, gape = degrees of breathing
#   sig     (seconds, fn(P, t, u, A)) the fish's own gesture;  add = {clip: fn(P, t, u, A)} on top;  own = {clip: (seconds, loop, fn)} instead
import math, numpy as np
from mathutils import Quaternion, Vector
from kit import norm, LR
from moves import Pose, Face, bump, ease, flop, lin, MARKS, weight_class, TAU
FPS = dict(idle=15, lagoon=15, cradle=15, approach=15, cruise=24, signature=24, bite=30, struggle=24)
sin, cos, pi = math.sin, math.cos, math.pi

# ready fins: flap up = (0,-1,0) for the left one, fold back = (0,0,1); a fin on the back folds with -x, one below with +x
def pec(amp=18, open=24, fold=30, b=('PecL', 'PecTL'), **k): return {**dict(b=list(b), ax=(0, -1, 0), amp=amp, ax2=(0, 0, 1), amp2=amp*0.8, lag=0.8, fast=True, oax=(0, 0, 1), open=-open, fold=fold), **k}
def pel(amp=11, open=18, fold=-14, b=('PelL', 'PelTL'), **k): return {**dict(b=list(b), ax=(0, -1, 0), amp=amp, lag=0.8, ph=0.3, open=open, fold=fold), **k}
def dor(amp=7, open=8, fold=-20, b=('Dor', 'DorT'), **k): return {**dict(b=list(b), ax=(0, 1, 0), amp=amp, lag=0.9, oax=(1, 0, 0), open=open, fold=fold), **k}
def ana(amp=6, open=-6, fold=14, b=('Ana',), **k): return {**dict(b=list(b), ax=(0, 1, 0), amp=amp, lag=0.9, ph=0.2, oax=(1, 0, 0), open=open, fold=fold), **k}
def whisk(b, amp=9, amp2=7, lag=0.95, **k): return {**dict(b=list(b), ax=(1, 0, 0), amp=amp, ax2=(0, 1, 0), amp2=amp2, lag=lag, grow=1.15, rate=1, ph=0.15), **k}  # whiskers, ribbons, antennae: late and soft

class Act:
    def __init__(s, m, S):
        s.m, s.S = m, S; s.fins_ = S.get('fins', []); s.spine = S.get('spine', []); s.amp = S.get('amp', 10); s.lag = S.get('lag', 0.8); s.sway = S.get('sway', 0.5); s.flutter = S.get('flutter', 1.6); s.jaw = S.get('jaw', 'Jaw' if 'Jaw' in m.bi else None); s.gape = S.get('gape', 3.0); s.v = S.get('axis', 'h') == 'v'
        e = getattr(m, 'eyes', None); s.face = Face(m, e['side'], e['close']) if e else None; ys = [p.D[..., 1] for p in m.patches if p.name == 'body']; s.L = S.get('long') or (float(max(np.ptp(y) for y in ys)) if ys else 2.5); s.brow = 'BrowL' in m.bi
    def clock(s, t, u, sec, loop): s.t, s.u, s.sec = t, u, sec; s.fph = max(1, round(sec*s.flutter))*u if loop else s.flutter*t
    def wave(s, P, ph, a=1.0, lag=None, bias=0.0):  # ph in beats
        lag = s.lag if lag is None else lag; tot = sum(w for _, w in s.spine) or 1
        for i, (b, w) in enumerate(s.spine): (P.x if s.v else P.z)(b, s.amp*w*a*sin(TAU*ph-i*lag)+bias*w/tot)
        k = s.amp*s.sway*a; q = sin(TAU*ph+0.55); (P.x if s.v else P.z)('Root', -0.42*k*q)
        P.mv('Root', (0, 0, 0.0022*k*s.L*cos(TAU*ph+0.55)) if s.v else (0.0022*k*s.L*cos(TAU*ph+0.55), 0, 0))
    def fins(s, P, ph, a=1.0, o=0.0, k=None):  # ph = body beat, o = -1 folded .. 0 rest .. 1 open; may be a function of the link number
        for f in s.fins_:
            for side in ((1, -1) if f['b'][0].endswith('L') else (1,)):
                for i, b in enumerate(f['b']):
                    b = b if side > 0 else LR(b); mir = lambda x: x if side > 0 else (x[0], -x[1], -x[2]); p = TAU*((s.fph if f.get('fast') else ph*f.get('rate', 1))+f.get('ph', 0)+(0.5 if side < 0 and f.get('alt') else 0))-i*f.get('lag', 0.7); g = f.get('grow', 1.2)**i*a
                    if k is not None: g *= k(f, i)
                    if f.get('amp'): P.ax(b, mir(f['ax']), f['amp']*g*sin(p))
                    if f.get('amp2'): P.ax(b, mir(f['ax2']), f['amp2']*g*cos(p))
                    x = o(f, i) if callable(o) else o; d = f.get('open', 0)*x if x > 0 else f.get('fold', 0)*(-x)
                    if d: P.ax(b, mir(f.get('oax', f['ax'])), d/(1 if i == 0 else 1.6))
    def spread(s, P, names, deg, ax=None):  # one named chain on top of everything (names are roots of chains)
        for f in s.fins_:
            if f['b'][0] in names:
                for side in ((1, -1) if f['b'][0].endswith('L') else (1,)):
                    for i, b in enumerate(f['b']): d = deg(i) if callable(deg) else deg; x = ax or f.get('oax', f['ax']); P.ax(b if side > 0 else LR(b), x if side > 0 else (x[0], -x[1], -x[2]), d)
    def lids(s, P, k, r=None):
        if s.face: s.face.lids(P, k, r)
    def blink(s, P, t, times, rest=0.0): k = max([bump(t, a, a+0.22, 0.5) for a in times] or [0]); s.lids(P, rest+(1-rest)*min(1, k*1.6) if k > 0 else rest)
    def look(s, P, yaw=0, pitch=0):  # degrees; + looks to its left, + looks down
        if s.face: s.face.gaze(P, yaw, pitch)
    def mouth(s, P, deg):
        if s.jaw: P.x(s.jaw, deg)
    def bob(s, P, up=0.0, on=0.0, side=0.0): P.mv('Root', (side*s.L, -on*s.L, up*s.L))
    def brows(s, P, lift, tilt=0, one=0):
        if s.brow and s.face: s.face.brows(P, lift*s.L*0.3, tilt, one*s.L*0.3)

def author(m, S):
    A = Act(m, S); add = S.get('add', {}); own = S.get('own', {}); beat = S.get('beat', 0.8); cls = weight_class(m.name); slow = {'small': 1.0, 'heavy': 1.25, 'giant': 1.7}[cls]; m.fps = dict(FPS, **S.get('fps', {}))
    def clip(name, sec, loop, fn):
        if name in own: sec, loop, fn = own[name]
        def run(t, u):
            P = Pose(m); A.clock(t, u, sec, loop); fn(P, t, u, A)
            if name in add: add[name](P, t, u, A)
            return P.out()
        m.clips[name] = (sec, loop, run)
    T = S.get('rest', 4.0)*slow**0.5; hv = max(1, round(T/(beat*2.2)))
    def idle(P, t, u, A):  # hangs in the water: small corrections, a glance, a blink
        A.wave(P, u*hv, 0.30); A.fins(P, u*hv, 0.75, 0.16+0.12*sin(TAU*u)); A.bob(P, 0.012*sin(TAU*u)); P.y('Root', 2.6*sin(TAU*u+0.7)); P.x('Root', 2.0*sin(TAU*u+1.9)); A.mouth(P, A.gape*(0.5+0.5*sin(TAU*u*hv)))
        yaw = 15*bump(u, 0.26, 0.55, 0.10)-12*bump(u, 0.63, 0.86, 0.10); A.look(P, yaw, 5*bump(u, 0.63, 0.86, 0.1)); P.z('Neck', 0.45*(15*bump(u, 0.30, 0.58, 0.25)-12*bump(u, 0.67, 0.90, 0.25))); A.blink(P, t, (T*0.25, T*0.61, T*0.61+0.27)); A.brows(P, 0.05*bump(u, 0.26, 0.55, 0.2))
    clip('idle', T, True, idle)
    def cruise(P, t, u, A):  # two beats, the second a little lazier
        a = 1+0.14*cos(TAU*u); A.wave(P, u*2, a); A.fins(P, u*2, a, -0.35); P.y('Root', 3.2*sin(TAU*u)); A.mouth(P, A.gape*0.4*(1+sin(TAU*u*2))); A.look(P, 3*sin(TAU*u)); A.lids(P, 0)
    clip('cruise', beat*2, True, cruise)
    LT = S.get('stroll', 5.6)*slow**0.5; lc = max(2, round(LT/(beat*1.7)))
    def lagoon(P, t, u, A):  # at home: wanders in its own pool, turns to whoever looks
        A.wave(P, u*lc, 0.52); A.fins(P, u*lc, 0.85, 0.35*bump(u, 0.10, 0.48, 0.3)+0.55*bump(u, 0.56, 0.90, 0.3)); P.y('Root', 7*sin(TAU*u)); A.bob(P, 0.018*sin(TAU*u+0.8)); P.z('Root', 9*sin(TAU*u+0.4)); A.mouth(P, A.gape*(0.5+0.5*sin(TAU*u*3)))
        A.look(P, 16*bump(u, 0.08, 0.44, 0.08)-15*bump(u, 0.53, 0.88, 0.08), -4*bump(u, 0.53, 0.88, 0.08)); P.z('Neck', 7*bump(u, 0.12, 0.48, 0.25)-7*bump(u, 0.57, 0.92, 0.25)); A.blink(P, t, (LT*0.07, LT*0.50, LT*0.50+0.27, LT*0.91)); A.brows(P, 0.05*bump(u, 0.55, 0.88, 0.2))
    clip('lagoon', LT, True, lagoon)
    AT = 2.4*slow**0.5
    def approach(P, t, u, A):  # careful: glides, stops, sniffs at the bait
        s = bump(u, 0.18, 0.95, 0.35); A.wave(P, u*2, 0.55-0.35*s); A.fins(P, u*2, 0.8+0.5*s, -0.3+0.7*s); P.x('Neck', 7*s); A.look(P, 0, 9*s); A.mouth(P, 7*s*max(0, sin(TAU*u*6))); A.lids(P, -0.22*s); A.bob(P, 0.0, 0.05*s); A.brows(P, 0.04*s, one=0.05*s); P.y('Root', 5*s*sin(TAU*u))
    clip('approach', AT, True, approach)
    BT = 0.85*slow**0.5
    def bite(P, t, u, A):  # coils, snaps, recoils
        c = lin(u, (0, 0), (0.20, 1), (0.34, -0.55), (0.55, 0.12), (1, 0)); go = lin(u, (0, 0), (0.20, -0.055), (0.34, 0.13), (0.60, 0.03), (1, 0)); A.wave(P, 0.25, 1.15*c, 0.55); A.wave(P, u*4, 0.9*ease(u, 0.30, 0.42)*(1-ease(u, 0.5, 1)))
        A.fins(P, u*2, 0.7, lin(u, (0, 0), (0.2, 0.9), (0.34, -1), (0.62, 0.7), (1, 0))); A.bob(P, 0, go); P.x('Neck', lin(u, (0, 0), (0.20, -7), (0.34, 9), (0.6, -3), (1, 0))); A.mouth(P, lin(u, (0, 0), (0.18, 6), (0.29, 30), (0.37, 0), (0.5, 4), (1, 0))); A.look(P, 0, lin(u, (0, 0), (0.18, 8), (0.5, 0))); A.lids(P, lin(u, (0, 0), (0.15, -0.3), (0.32, 0.55), (0.6, -0.15), (1, 0))); P.y('Root', 9*flop(max(0, u-0.34), 2.4, 4.5))
    clip('bite', BT, False, bite)
    ST = S.get('fight', 1.5)*slow**0.7
    def struggle(P, t, u, A):  # on the line: hard beats, shaken head, fins thrown open against the pull
        A.wave(P, u*3, 1.55, A.lag*0.85); A.fins(P, u*3, 1.25, 0.65+0.35*sin(TAU*u*3)); P.y('Root', 15*sin(TAU*u)); P.z('Neck', 9*sin(TAU*u*2+0.7)); P.x('Root', 6*sin(TAU*u*2)); A.mouth(P, 10+8*sin(TAU*u*3)); A.look(P, 8*sin(TAU*u*2), -4); A.lids(P, -0.25+0.75*bump(u, 0.42, 0.56, 0.5)); A.brows(P, -0.05, 9)
    clip('struggle', ST, True, struggle)
    K = MARKS[cls]; ln, br, me, fa, re_, dn = (K[k] for k in ('lift', 'breach', 'meet', 'fall', 'rest', 'done')); span = re_-ln; hz = {'small': 3.3, 'heavy': 1.7, 'giant': 0.8}[cls]*S.get('whip', 1.0); end = dn+1.1; act = S.get('act')
    def reveal(P, t, u, A):  # the final pull, from the first tug to rest: curled under water, whips through the surface, opens at the top
        k = lin(t, (0, 0.15), (ln, 0.4), (br, 1), (me, 0.75), (fa, 0.45), (re_, 0.28), (dn, 0.20)); ph = hz*(t-ln)*(1-0.35*ease(t, me, dn)); c = lin(t, (0, 0), (ln, -1), (br, 0.15), (br+0.4*(me-br), 0.9), (me, 0.15), (fa, -0.4), (re_, 0.0)); n = max(1, len(A.spine))
        A.wave(P, ph, 1.45*k, A.lag*0.9, bias=30*c*S.get('curl', 1.0)); up = lin(t, (0, 0), (ln, -5), (br, -10), (me, 0), (fa, 6), (re_, 0))
        for b, w in A.spine: P.x(b, -up*0.5*w/n*1.6)
        P.x('Neck', 0.6*up); dl = lambda f, i: lin(t-i*0.045*span-abs(f.get('ph', 0))*0.12*span, (0, -0.4), (ln, -1), (br, -0.85), (br+0.65*(me-br), 0.8), (me, 1.0), (fa, 1.0), (re_, 0.55), (dn, 0.30)); A.fins(P, ph*0.8, 0.45+0.55*k, dl); P.y('Root', 7*sin(TAU*(t-br)*0.5*hz)*k)
        A.mouth(P, lin(t, (ln, 2), (br, 20), (me, 14), (fa, 8), (re_, 5), (dn, 2))); A.lids(P, -0.32*bump(t, br, fa+0.2*(re_-fa), 0.3)+0.9*max(bump(t, ln, br, 0.45)*0.6, bump(t, fa+0.55*(re_-fa), re_+0.05, 0.45), bump(t, dn+0.35, dn+0.58, 0.5))); A.look(P, 10*ease(t, re_, dn), -6*bump(t, me, re_)); A.brows(P, 0.06*bump(t, br, re_, 0.3))
        if act: act(P, t, K, A)
    clip('reveal_'+cls, end, False, reveal); m.fps['reveal_'+cls] = 24
    CT = 4.0*slow**0.4; cb = max(2, round(CT/(beat*2)))
    def cradle(P, t, u, A):  # afloat beside the pier, breathing water, eyes on the angler
        A.wave(P, u*cb, 0.36); A.fins(P, u*cb, 0.8, 0.30+0.25*sin(TAU*u)); A.bob(P, 0.014*sin(TAU*u*2)); P.y('Root', 5*sin(TAU*u)); P.x('Neck', -3-2*sin(TAU*u*2-0.5)); A.mouth(P, A.gape*(1+sin(TAU*u*3))); A.look(P, 12*bump(u, 0.12, 0.62, 0.08), -7*bump(u, 0.12, 0.62, 0.08)); A.blink(P, t, (CT*0.10, CT*0.66, CT*0.66+0.27)); A.brows(P, 0.05*bump(u, 0.12, 0.6, 0.2))
    clip('cradle', CT, True, cradle)
    if 'sig' in S:
        sec, fn = S['sig']
        def sg(P, t, u, A): A.edge = bump(u, 0, 1, 0.12); fn(P, t, u, A)
        clip('signature', sec, False, sg)
    for name, v in own.items():
        if name not in m.clips: clip(name, *v)
    return A

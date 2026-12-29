# Clip authoring: every family drives its own chains, so locomotion is never shared by accident.
# Signals are plain functions of time; chain links read the same signal later, which gives overlap and follow-through.
import math, numpy as np
from mathutils import Quaternion, Vector
from kit import norm
TAU = math.tau
def bump(t, a, b, soft=0.35):  # 0..1..0 window with eased shoulders
    if t <= a or t >= b: return 0.0
    s = (b-a)*soft; x = min(1, (t-a)/s, (b-t)/s); return x*x*(3-2*x)
def ease(t, a, b): x = min(1, max(0, (t-a)/(b-a))); return x*x*(3-2*x)
def flop(t, f=2.6, d=4.0): return 0 if t <= 0 else math.exp(-d*t)*math.sin(TAU*f*t)
def lin(t, *keys):  # smooth keyed curve (t0,v0),(t1,v1)...
    if t <= keys[0][0]: return keys[0][1]
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if t <= b: return x+(y-x)*ease(t, a, b)
    return keys[-1][1]
class Pose:
    def __init__(s, model): s.m = model; s.q = {}; s.l = {}
    def ax(s, b, axis, deg):
        if b in s.m.bi and abs(deg) > 1e-4: s.q[b] = Quaternion(Vector(norm(axis)), math.radians(deg)) @ s.q.get(b, Quaternion())
    def x(s, b, d): s.ax(b, (1, 0, 0), d)   # + nose down
    def y(s, b, d): s.ax(b, (0, 1, 0), d)   # roll
    def z(s, b, d): s.ax(b, (0, 0, 1), d)   # + turn to its left
    def mv(s, b, v):
        if b in s.m.bi: s.l[b] = s.l.get(b, Vector())+Vector(v)
    def out(s):
        r = {}
        for b in set(s.q) | set(s.l): r[b] = (s.q.get(b, Quaternion()), s.l.get(b)) if b in s.l else (s.q[b], None)
        return r
# spec keys: spine [(bone, weight)] nose to tail order, axis 'v'|'h', amp, wave (phase per link), beat (s per cycle)
# fins [{chain, axis, amp, phase, side}], legs [{chain, phase}], ears [{chain, side}], jaw, lids [(bone, dir, dist)], signature fn(P, t, u), tail [bones]
def author(m, S):
    spine = S.get('spine', []); fins = S.get('fins', []); legs = S.get('legs', []); ears = S.get('ears', []); lids = S.get('lids', []); jaw = S.get('jaw'); beat = S.get('beat', 1.5); amp = S.get('amp', 9); wv = S.get('wave', 0.75); axis = S.get('axis', 'v'); head = S.get('head', 'Head'); neck = S.get('neck', 'Neck'); tail = S.get('tail', [])
    extra = S.get('extra'); size = S.get('slow', 1.0)
    rig = S.get('face')
    def blink(P, t, times):
        k = max([bump(t, a, a+0.24, 0.5) for a in times] or [0])
        if rig: rig.lids(P, min(1, k*1.7)); return
        for (b, d, dist) in lids:
            if k > 0: P.mv(b, tuple(np.array(d)*dist*min(1, k*1.6)))
            else: P.mv(b, (0, 0, 0))
    def squint(P, k):
        if rig: rig.lids(P, k); return
        for (b, d, dist) in lids: P.mv(b, tuple(np.array(d)*dist*k))
    def swim(P, ph, a=1.0, fa=1.0, la=1.0):  # ph in cycles
        for i, (b, w) in enumerate(spine):
            v = amp*w*a*math.sin(TAU*ph-i*wv)
            if axis == 'v': P.x(b, v)
            elif axis == 'h': P.z(b, v)
        for f in fins:
            for i, b in enumerate(f['chain']):
                P.ax(b, f['axis'], f['amp']*fa*math.sin(TAU*(ph*f.get('rate', 1)+f.get('phase', 0))-i*f.get('lag', 0.8))*(0.7+0.3*i)+f.get('bias', 0)*fa)
        for g in legs:
            c = TAU*(ph+g['phase'])
            P.x(g['chain'][0], g.get('amp', 26)*la*math.sin(c))
            if len(g['chain']) > 1: P.x(g['chain'][1], g.get('amp', 26)*0.9*la*(math.sin(c-1.1)-0.2))
            if len(g['chain']) > 2: P.x(g['chain'][2], 20*la*math.sin(c-1.9))
    def ear(P, sig, spread=0):  # sig(t delayed)
        for e in ears:
            for i, b in enumerate(e['chain']):
                v = sig(i*0.09+(0.05 if e['side'] > 0 else 0)); P.x(b, v*(0.8+0.6*i)); P.y(b, spread*e['side']*(1+0.4*i))
    def clip(name, sec, loop, fn):
        def run(t, u): P = Pose(m); fn(P, t, u); (extra and extra(P, name, t, u)); return P.out()
        m.clips[name] = (sec, loop, run)
    T = 4.0*size; cyc = max(1, round(T/(beat*1.7)))
    def idle(P, t, u):
        swim(P, u*cyc, 0.34, 0.55, 0.35); g = bump(u, 0.52, 0.86, 0.3); P.z(neck, 9*g); P.y(head, 5*g); P.x(neck, 2.4*math.sin(TAU*u*2)); P.x(head, -2*math.sin(TAU*u*2-0.6))
        blink(P, t, (T*0.2, T*0.49, T*0.56)); ear(P, lambda d: 16*bump(u-d/T, 0.66, 0.74, 0.5)-10*bump(u-d/T, 0.72, 0.8, 0.5))
    clip('idle', T, True, idle)
    def cruise(P, t, u):
        swim(P, u, 1, 1, 1); P.x(neck, -amp*0.4*math.sin(TAU*u-0.2)); P.x(head, -amp*0.25*math.sin(TAU*u-0.4)); ear(P, lambda d: -14+7*math.sin(TAU*u-d*6)); blink(P, t, ())
    clip('cruise', beat*size, True, cruise)
    def turn(P, t, u):
        k = math.sin(math.pi*ease(u, 0, 1)); n = max(1, len(spine)); swim(P, u*1.0, 0.5*(1-k), 0.6, 0.6); P.z(neck, 16*k); P.z(head, 14*k)
        for i, (b, w) in enumerate(spine): P.z(b, -(46/n)*math.sin(math.pi*min(1, max(0, ease(u, 0.04*i, 1)))))
        P.y('Root', -16*k); ear(P, lambda d: -8*k)
    clip('turn', 1.1*size, False, turn)
    def startle(P, t, u):
        a = lin(t, (0, 0), (0.1, 1), (0.4, 0.75), (0.9, 0)); P.x(neck, -14*a); P.x(head, -8*a); P.mv('Root', (0, 0.35*a*m.pos('Root').shape[0]/3, 0.12*a))
        for f in fins:
            for i, b in enumerate(f['chain']): P.ax(b, f['axis'], f['amp']*1.5*a*f.get('flare', 1))
        for i, b in enumerate(tail): P.x(b, -10*a)
        ear(P, lambda d: -30*lin(t-d, (0, 0), (0.1, 1), (0.4, 0.8), (0.9, 0))); (jaw and P.x(jaw, 16*a)); blink(P, t, (0.62,))
    clip('startle', 0.9, False, startle)
    def bite(P, t, u):
        a = lin(t, (0, 0), (0.12, -0.6), (0.24, 1), (0.36, 0.5), (0.7, 0)); P.x(neck, 16*a); P.x(head, -9*a); P.mv('Root', (0, -0.4*max(0, a), 0)); (jaw and P.x(jaw, lin(t, (0, 0), (0.14, 34), (0.25, 2), (0.7, 0))))
        for i, b in enumerate(tail): P.x(b, 14*a*math.cos(i*0.7))
        ear(P, lambda d: -18*a)
    clip('bite', 0.7, False, bite)
    def struggle(P, t, u):
        swim(P, u*3, 1.5, 1.35, 1.4); P.y('Root', 17*math.sin(TAU*u)); P.z(neck, 17*math.sin(TAU*u*2+0.7)); P.x(head, 9*math.sin(TAU*u*3)); (jaw and P.x(jaw, 11+8*math.sin(TAU*u*3))); squint(P, 0); ear(P, lambda d: -24+14*math.sin(TAU*(u*3-d*2)))
    clip('struggle', 1.6*size, True, struggle)
    BT = 2.2
    def breach(P, t, u):
        n = max(1, len(spine)); up = lin(t, (0, 0.5), (0.25, 1), (0.95, 0.15), (1.5, -0.9), (2.2, -0.2)); kick = math.exp(-2.2*t)
        for i, (b, w) in enumerate(spine):
            d = i*0.055; P.x(b, 5*w*up/ max(0.6, n/5)*(1.0)-0) ; P.x(b, amp*0.9*w*kick*math.sin(TAU*(t-d)*2.4))
        P.x(neck, -13*lin(t, (0, 1), (0.8, 0.7), (1.4, -0.6), (2.2, 0))); P.x(head, -8*lin(t, (0, 1), (0.8, 0.3), (1.5, -0.8), (2.2, 0)))
        spread = lin(t, (0, -0.9), (0.35, 0.2), (0.85, 1.25), (1.5, 0.6), (2.2, 0))
        for f in fins:
            for i, b in enumerate(f['chain']): P.ax(b, f['axis'], f['amp']*f.get('flare', 1)*lin(t-i*0.09, (0, -0.9), (0.35, 0.2), (0.85, 1.25), (1.5, 0.6), (2.2, 0))*1.1+4*math.sin(TAU*(t*2.2-i*0.2)))
        for g in legs:
            for i, b in enumerate(g['chain']): P.x(b, (24 if g.get('front', True) else -26)*spread*(1 if i == 0 else -0.8)+6*math.sin(TAU*(t*1.8+g['phase'])))
        ear(P, lambda d: lin(t-d, (0, 46), (0.5, 24), (0.95, -14), (1.4, 10), (2.2, 0))); (jaw and P.x(jaw, 14*bump(t, 0.35, 1.3))); blink(P, t, (1.55,)); squint(P, 0)
    clip('breach', BT, False, breach)
    def land(P, t, u):
        a = lin(t, (0, 0.2), (0.12, 1), (0.42, -0.35), (0.8, 0.1), (1.3, 0)); P.mv('Root', (0, 0, -0.35*a)); P.x(neck, 15*a); P.x(head, 9*lin(t-0.05, (0, 0.2), (0.12, 1), (0.42, -0.4), (0.8, 0)))
        for i, (b, w) in enumerate(spine): P.x(b, -4.5*w*lin(t-i*0.05, (0, 0), (0.15, 1), (0.5, -0.4), (1.1, 0)))
        for f in fins:
            for i, b in enumerate(f['chain']): P.ax(b, f['axis'], -f['amp']*0.9*lin(t-0.07-i*0.08, (0, 0), (0.15, 1), (0.5, -0.5), (0.9, 0)))
        ear(P, lambda d: 40*lin(t-0.16-d, (0, 0), (0.12, 1), (0.34, -0.45), (0.56, 0.22), (0.85, 0))); blink(P, t, (0.1, 0.8))
    clip('land', 1.4, False, land)
    L = 5.2*size; lc = max(1, round(L/(beat*1.5)))
    def lagoon(P, t, u):
        swim(P, u*lc, 0.42, 0.7, 0.45); g = bump(u, 0.12, 0.42, 0.3)-0.8*bump(u, 0.55, 0.88, 0.3); P.z(neck, 17*g); P.y(head, 7*g); P.x(neck, 3*math.sin(TAU*u)); P.y('Root', 5*math.sin(TAU*u))
        for i, b in enumerate(tail): P.z(b, 9*math.sin(TAU*u*2-i*0.8))
        blink(P, t, (L*0.1, L*0.5, L*0.545, L*0.9)); ear(P, lambda d: 12*bump(u-d/L, 0.3, 0.37, 0.5)+14*bump(u-d/L, 0.8, 0.86, 0.5))
    clip('lagoon', L, True, lagoon)
    sig = S.get('signature')
    if sig:
        sec, fn = sig
        def sg(P, t, u): swim(P, u*max(1, round(sec/(beat*1.7))), 0.3, 0.45, 0.2); fn(P, t, u, ear, blink)
        clip('signature', sec, False, sg)

    if m.name in SPECIES:  # every species gets the whole final pull at its own weight, plus the cautious approach and the recoil after a miss
        [m.clips.pop(k, None) for k in ('breach', 'land')]; reveal(m, S, weight_class(m.name), S.get('act'), mood=S.get('mood')); approach(m, S); recover(m, S)
# Facial controls for sculpted animals. Every value is additive; lids are absolute (0 rest, 1 shut, negative = wide).
class Face:
    def __init__(s, m, side, close, extra=()): s.m, s.side, s.close = m, side, close; s.more = list(extra)
    def lids(s, P, k, r=None, low=None):  # k left, r right
        for sfx, v in (('L', k), ('R', k if r is None else r)):
            for up, lo, eye, sd, cl in [('LidU', 'LidD', 'Eye', s.side, s.close)]+s.more:
                a = np.array(sd)*(1 if sfx == 'L' else np.array((1, -1, -1))); P.q[up+sfx] = Quaternion(Vector(norm(a)), math.radians(-cl[0]*v)); w = v if low is None else low; P.q[lo+sfx] = Quaternion(Vector(norm(a)), math.radians(cl[1]*(w if w > 0 else w*0.5)))
    def gaze(s, P, yaw, pitch): [(P.z(e+x, yaw), P.x(e+x, pitch)) for e in ['Eye']+[q[2] for q in s.more] for x in 'LR']
    def brows(s, P, lift, tilt=0, one=0):  # lift in units, tilt + = inner ends up (worry), one = extra lift of the left brow only
        for x, g in (('L', 1), ('R', -1)): P.mv('Brow'+x, (0, 0, lift+(one if x == 'L' else 0))); P.y('Brow'+x, g*tilt)
    def cheeks(s, P, k, out=0.09): [P.mv('Cheek'+x, (g*out*k, -0.03*k, 0.06*k)) for x, g in (('L', 1), ('R', -1))]
    def smile(s, P, k): [P.mv('Lip'+x, (g*0.05*k, 0.03*k, 0.09*k)) for x, g in (('L', 1), ('R', -1))]
def performance(m, name, sec, fn, fps=30):  # one continuous acted take; always writes the face so nothing from another clip shows through
    def run(t, u): P = Pose(m); [P.q.setdefault(b[0], Quaternion(Vector((1, 0, 0)), 0.0021)) for b in m.bones]; fn(P, t); return P.out()
    m.clips[name] = (sec, False, run); m.fps = getattr(m, 'fps', {}); m.fps[name] = fps
# ---- the final pull -------------------------------------------------------------------------------------------------------
# Marker times and weight limits live in the game source; the game and these clips read the same numbers.
import os, re
_SH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'src', 'shared')
_W = open(os.path.join(_SH, 'Weight.luau'), encoding='utf8').read()
MARKS = {k: {a: float(v) for a, v in re.findall(r'(\w+) = (-?[\d.]+)', body)} for k, body in re.findall(r'^\t(small|heavy|giant) = \{(.*?)\},', _W, re.M)}
_N = {k: float(re.search(rf'Weight\.{k} = ([\d.]+)', _W).group(1)) for k in ('SmallMax', 'GiantMin', 'Slender')}
SPECIES = {i: (fam, float(ln)) for i, fam, ln in re.findall(r'^(?:sp|guest|new)\(\d+, "(\w+)", "[^"]*", "[^"]*", "\w+", [\d.]+, "(\w+)", ([\d.]+)', open(os.path.join(_SH, 'Catalog.luau'), encoding='utf8').read(), re.M)}
SPECIES.update({i: (fam, float(ln)) for i, fam, ln in re.findall(r'^n\("(\w+)", "[^"]*", "[^"]*", "\w+", "(\w+)", ([\d.]+)', open(os.path.join(_SH, 'Shoal.luau'), encoding='utf8').read(), re.M)})  # the shoals of V4.3
assert len(SPECIES) >= 30 and len(MARKS) == 3, (len(SPECIES), len(MARKS))
def weight_class(name): fam, ln = SPECIES[name]; w = ln*(_N['Slender'] if fam == 'serpent' else 1); return 'small' if w <= _N['SmallMax'] else 'heavy' if w < _N['GiantMin'] else 'giant'
def reveal(m, S, cls, act=None, tail_after=1.1, mood=None):
    """One take from the first pull to rest. act(P, t, K, ear, F) adds the animal's own expression and gesture on top."""
    K = MARKS[cls]; spine = S.get('spine', []); fins = S.get('fins', []); legs = S.get('legs', []); ears = S.get('ears', []); tail = S.get('tail', []); jaw = S.get('jaw'); amp = S.get('amp', 9); axis = S.get('axis', 'v'); F = S.get('face'); ln, br, me, fa, re, dn = (K[k] for k in ('lift', 'breach', 'meet', 'fall', 'rest', 'done')); n = max(1, len(spine)); span = re-ln; big = cls == 'giant'; tl = 0.05*span; lids = S.get('lids', [])
    end = dn+tail_after; mood = mood or {}
    def ear(P, sig, spread=0):
        for e in ears:
            for i, b in enumerate(e['chain']): v = sig(i*0.08+(0.045 if e['side'] > 0 else 0)); P.x(b, -v*(0.8+0.6*i)); P.y(b, spread*e['side']*(1+0.4*i))
    def shut(P, k):
        if F: F.lids(P, k)
        else: [P.mv(b, tuple(np.array(d)*dist*max(0, k))) for b, d, dist in lids]
    def fn(P, t):
        sway = math.sin(TAU*(t-re)*0.42)*ease(t, fa+0.2, re+0.3)
        for i, (b, w) in enumerate(spine):  # folded under the surface, uncurls from the front, the tail peels out last
            d = i*tl*1.5; q = t-d; curl = lin(q, (ln, 1.0), (br, 0.75), (br+0.55*(me-br), -0.15), (me+0.1*span, -0.38), (fa+0.35*(re-fa), 0.42), (re, 0.0)); lash = math.exp(-2.6*max(0, q-br)/span)*ease(q, ln, br)
            P.x(b, (15 if not big else 7)*w*curl*(3.2/max(3.2, n))); v = amp*w*(0.95*lash*math.sin(TAU*(q-br)*(1.5/span))+0.3*math.sin(TAU*(q*0.5)-i*0.7)*ease(t, fa, re))
            P.x(b, v*0.6) if axis != 'h' else (P.z(b, v), P.x(b, v*0.3))
        P.x(S.get('neck', 'Neck'), lin(t, (0, 12), (ln, 10), (br, -14), (me, -4), (fa, -3), (fa+0.4*(re-fa), 11), (re, 0))); P.x(S.get('head', 'Head'), lin(t, (0, 6), (br, -12), (me, 2), (fa, 2), (fa+0.45*(re-fa), 9), (re+0.1, 0)))
        for f in fins:  # pressed to the body, thrown open at the top, then they catch the fall
            for i, b in enumerate(f['chain']):
                q = t-i*tl*1.4-abs(f.get('phase', 0))*0.3*span; o = lin(q, (ln, -1.15), (br, -0.9), (br+0.5*(me-br), 0.8), (me, 1.55), (fa, 1.0), (fa+0.45*(re-fa), 1.5), (re, 0.15)); P.ax(b, f['axis'], f['amp']*f.get('flare', 1)*o+f['amp']*0.32*math.sin(TAU*(t*1.1/max(span, 0.8)+f.get('phase', 0))-i*0.8)*ease(t, br, me)+f.get('bias', 0))
        for g in legs:  # reach for the lure, then tuck to the cradle
            fr = 1 if g.get('front', True) else -1; q = t-0.04*span*(1+g['phase']); r = lin(q, (ln, 0.4), (br, 0.9), (me, 1.15), (fa, 0.55), (fa+0.45*(re-fa), 0.95), (re, 0.8)); ch = g['chain']; P.x(ch[0], -34*fr*r+5*math.sin(TAU*(t*0.7+g['phase'])))
            if len(ch) > 1: P.x(ch[1], 40*fr*lin(q, (br, 0.2), (me, 0.35), (fa, 0.9), (fa+0.45*(re-fa), 1.5), (re, 1.15)))
        for i, b in enumerate(tail): q = t-(i+1)*tl*2; P.z(b, 9*sway*math.sin(1+i)); P.x(b, 15*lin(q, (fa, 0), (fa+0.3*(re-fa), 0.7), (fa+0.75*(re-fa), -0.9), (re+0.1*span, 0.35), (re+0.35*span, 0))*(0.6 if big else 1))
        ear(P, lambda d: lin(t-d, (ln, 44), (br, 34), (me, -12), (fa, -8), (fa+0.35*(re-fa), 40), (fa+0.8*(re-fa), -16), (re+0.12*span, 9), (re+0.3*span, 0)))
        sq = bump(t, fa+0.12*(re-fa), fa+0.85*(re-fa), 0.4); P.mv('Root', (0, 0, -0.16*sq+0.05*sway)); P.y('Root', 3*sway)
        (jaw and P.x(jaw, lin(t, (ln, 4), (br, 16), (me, 12), (fa, 6), (re, 3)))); wide = -0.3*bump(t, br, fa+0.2*(re-fa), 0.3)
        shut(P, max(wide+0.0, -0.35)+1.2*bump(t, ln, br, 0.4)*0.5+bump(t, fa+0.2*(re-fa), fa+0.75*(re-fa), 0.4)*0.75+bump(t, dn+0.35, dn+0.6, 0.5))
        if F: F.brows(P, 0.05*bump(t, br, re, 0.3)-0.03*bump(t, ln, br)); F.smile(P, 0.5*ease(t, me, re))
        if act: act(P, t, K, ear, F)
    [m.clips.pop(k) for k in list(m.clips) if k.startswith('reveal_')]; performance(m, 'reveal_'+cls, end, fn, 30)
    def cradle(P, t, u):  # afloat beside the pier: breathing water, small corrections, eyes on the lure
        for i, (b, w) in enumerate(spine): v = amp*w*0.26*math.sin(TAU*u*2-i*0.7); P.x(b, v) if axis != 'h' else P.z(b, v)
        for f in fins: [P.ax(b, f['axis'], f['amp']*0.5*math.sin(TAU*(u*2+f.get('phase', 0))-i*0.8)+f.get('bias', 0)) for i, b in enumerate(f['chain'])]
        for g in legs:
            fr = 1 if g.get('front', True) else -1; P.x(g['chain'][0], -27*fr+7*math.sin(TAU*(u*2+g['phase']))); (len(g['chain']) > 1 and P.x(g['chain'][1], 46*fr+9*math.sin(TAU*(u*2+g['phase'])-1)))
        P.mv('Root', (0, 0, 0.05*math.sin(TAU*u*2))); P.x(S.get('neck', 'Neck'), 3*math.sin(TAU*u*2-0.5)); P.y(S.get('head', 'Head'), 9*bump(u, 0.35, 0.8, 0.2)); ear(P, lambda d: 20*bump(u-d/4, 0.34, 0.42, 0.5)-10*bump(u-d/4, 0.4, 0.78, 0.2)); shut(P, bump(t, 0.9, 1.14, 0.5)+bump(t, 3.1, 3.34, 0.5))
        for i, b in enumerate(tail): P.z(b, 8*math.sin(TAU*u*2-i*0.8))
        if F: F.smile(P, 0.5)
        if 'cradle' in mood: mood['cradle'](P, t, u, F, ear)
    m.clips['cradle'] = (4.0, True, lambda t, u: (lambda P: (cradle(P, t, u), P.out())[1])(Pose(m)))
def approach(m, S):  # cautious: glide, stop, stretch the neck, sniff, one ear first
    spine, fins, tail, jaw, F, amp, axis = S.get('spine', []), S.get('fins', []), S.get('tail', []), S.get('jaw'), S.get('face'), S.get('amp', 9), S.get('axis', 'v'); T = 2.4*S.get('slow', 1)
    def fn(t, u):
        P = Pose(m); [(P.x if axis != 'h' else P.z)(b, amp*0.4*w*math.sin(TAU*u*2-i*0.75)) for i, (b, w) in enumerate(spine)]
        for f in fins: [P.ax(b, f['axis'], f['amp']*0.55*math.sin(TAU*(u*2+f.get('phase', 0))-i*0.8)) for i, b in enumerate(f['chain'])]
        s = bump(u, 0.2, 0.95, 0.35); P.x(S.get('neck', 'Neck'), 9*s); P.x(S.get('head', 'Head'), -8*s+2.5*s*math.sin(TAU*u*9)); P.y(S.get('head', 'Head'), 8*bump(u, 0.4, 0.8)); (jaw and P.x(jaw, 5*s*max(0, math.sin(TAU*u*6))))
        for e in S.get('ears', []): [P.x(b, 13*bump(u-(0 if e['side'] < 0 else 0.14), 0.12, 0.82, 0.2)*(1+0.4*i)) for i, b in enumerate(e['chain'])]
        if F: F.lids(P, -0.25*s); F.brows(P, 0.03*s, one=0.05*s)
        return P.out()
    m.clips['approach'] = (T, True, fn)
def recover(m, S):  # a miss: recoil, shake it off, compose
    def fn(t, u):
        P = Pose(m); a = lin(t, (0, 0), (0.12, 1), (0.5, 0.4), (1.1, 0)); sh = bump(t, 0.3, 1.0, 0.25)*math.sin(TAU*3.2*t); P.x(S.get('neck', 'Neck'), -12*a); P.z(S.get('head', 'Head'), 13*sh); P.y('Root', 9*sh); [P.z(b, 9*sh*math.cos(i)) for i, b in enumerate(S.get('tail', []))]
        for f in S.get('fins', []): [P.ax(b, f['axis'], f['amp']*1.2*a) for b in f['chain']]
        if S.get('face'): S['face'].lids(P, bump(t, 0.35, 0.95, 0.2)); S['face'].brows(P, -0.03*a)
        return P.out()
    m.clips['recover'] = (1.2, False, fn)

# V4.2 server events: the tide dial on the plaza and what the river carries while an event runs (rainbow, meteors, star shards, the red
# moon, ice, frost on the pier's posts, watchers in the dark water). Front -Y, up +Z, 1 unit = 1 stud; sky pieces have radius 1.
import math, numpy as np
import tk
from tk import *
from cast4 import star5
from lucky import hoop, ringcol, facets, shard, badge, LIGHT
ALL = {}
FAR = ('TideDial',)
def reg(name):
    def d(f): ALL[name] = lambda: f(name); return f
    return d
def M(name, *parts, view=None):
    m = Model(name)
    for p in flat(parts): m.add(p)
    m.view = view or [(V(0, 0, 0), 1.4, 0, 0)]; return m
def lit(c0, c1, c2, k=0.8): return lambda n: mix(mix(c0, c1, sm((float(np.dot(n, LIGHT))+0.55)/1.0)), c2, k*sm((float(np.dot(n, LIGHT))-0.55)/0.35))
def paint(p, tone):  # colours a part by the direction of its surface
    n = np.zeros((len(p.V), 3)); N = facenormals(p)
    for f, v in zip(p.F, N):
        for i in f: n[i] += v
    p.C = np.array([tone(norm(v)) for v in n]); return p
def disc(r, y, c, seg=28, edge=0.0, deep=0.1):  # an enamel plate looking along -Y; colour may follow the place on it
    prof = [(0, 0), (r*0.7, 0), (r-0.03, 0.0), (r, 0.035), (r, deep)]; return lathe(prof, c, (0, y, 0), (math.pi/2, 0, 0), seg)
# -- the dial: which event runs, which one comes next ------------------------------------------------------------------------------------
DZ, DR = 7.5, 2.75  # middle and radius of the dial; the hand turns there (TideDial in the game source)
def arcs(R, c, w=0.1, a0=0.0, a1=math.pi, n=13, y=-0.06): return loft([(R*math.cos(a), y, R*math.sin(a)) for a in np.linspace(a0, a1, n)], [w]*n, c, None, 6)
def signs():
    """Six signs in the order of Events.List, drawn round their own middle; radius about 0.4."""
    gold = fishmark(0.86, (0, -0.04, 0.0), 0, '#FFF3C4', eye=True, t=0.1)
    bow = [arcs(R, c, 0.052, n=15) for R, c in ((0.42, '#FF6B6B'), (0.32, '#FFD84A'), (0.22, '#5FD9FF'))]; [setattr(p, 'V', p.V+V(0, 0, -0.2)) for p in bow]
    star = [star5(0.27, 0.09, (-0.1, -0.06, -0.1), ('#FFFFFF', '#E3E6FF'), '#B9C0FF', '#9BA4F0')]+[blade([(0.02+0.05*k, -0.05, 0.02+0.16*k), (0.24+0.05*k, -0.05, 0.22+0.12*k), (0.42, -0.05, 0.44)], [0.055, 0.035, 0.004], (0, -1, 0), '#D8DCFF', None, 0.03, 5, 3) for k in (0, 0.7)]
    moon = loft([(0.02+0.29*math.sin(a), -0.06, 0.29*math.cos(a)) for a in np.linspace(0.5, -3.9, 15)], [0.006+0.115*math.sin(math.pi*i/14)**0.8 for i in range(15)], '#FFD9CF', None, 8); moon.V[:, 1] = -0.02+(moon.V[:, 1]+0.06)*0.55-0.03
    flake = []
    for i in range(6):
        a = TAU*i/6; u, s = V(math.sin(a), 0, math.cos(a)), V(math.cos(a), 0, -math.sin(a)); o = V(0, -0.06, 0); flake.append(blade([o+u*0.02, o+u*0.22, o+u*0.42], [0.04, 0.038, 0.022], (0, -1, 0), '#FFFFFF', None, 0.03, 4, 3))
        flake += [blade([o+u*0.22, o+u*0.33+s*w*0.12], [0.03, 0.014], (0, -1, 0), '#F2FCFF', None, 0.026, 3, 3) for w in (1, -1)]
    snake = [arcs(R, '#FFE3CF', w, n=11) for R, w in ((0.17, 0.062), (0.12, 0.05))]; snake[0].V += V(-0.02, 0, -0.16); snake[1].V += V(0.27, 0, -0.16)
    snake += [loft([(-0.38, -0.06, -0.17), (-0.4, -0.06, 0.06), (-0.33, -0.06, 0.24), (-0.2, -0.06, 0.27)], [0.066, 0.06, 0.055, 0.05], '#FFE3CF', None, 7, 9), ball((-0.17, -0.07, 0.26), (0.13, 0.07, 0.085), '#FFF1E6', None, 10, 7), blade([(-0.24, -0.06, 0.3), (-0.33, -0.06, 0.44)], [0.045, 0.004], (0, -1, 0), '#FFF1E6', None, 0.03, 3, 3), ball((-0.13, -0.135, 0.285), 0.022, '#5A2413', None, 6, 4)]
    return [gold, bow, star, [moon], flake, snake]
ENAMEL = (('#E79A12', '#FFCB3F'), ('#3E86D8', '#7CC2FF'), ('#3B3FA6', '#6D7BEC'), ('#8E1B33', '#D6424E'), ('#4FA6D6', '#A6E2FA'), ('#B8430F', '#F2803A'))
@reg('TideDial')
def dial(n):
    ps = [cube((8.4, 3.2, 0.55), (0, 0, 0.27), (0, 0, 0), STONE, 0.16, 1, 0.02), cube((7.5, 2.5, 0.5), (0, 0, 0.78), (0, 0, 0), STONEL, 0.16, 2, 0.02)]
    for s in (-1, 1):  # two posts that end in hooks and hold the dial between them
        x = s*3.25; P = [(x, 0, 0.9), (x, 0, 4.0), (x, 0, 8.6), (x*1.02, 0, 9.9), (x*0.86, 0, 11.0), (x*0.6, 0, 11.35), (x*0.42, 0, 10.95), (x*0.47, 0, 10.45), (x*0.6, 0, 10.5)]
        ps.append(loft(P, [0.36, 0.33, 0.31, 0.3, 0.27, 0.23, 0.18, 0.13, 0.07], lambda p, u, a: mix(TIMBER, TIMBERD, 0.5+0.5*math.sin(p[2]*2.3+a*2)*0.7), None, 8 if tk.LOW else 12, 16 if tk.LOW else 34))
        ps += [torus(0.39, 0.11, GOLD, (x, 0, z), (0, 0, 0), 16, 6) for z in (1.25, 4.95, 8.75)]+[cyl(0.62, 0.5, 0.42, SLATE, (x, 0, 0.98), seg=12, bevel=0.08)]
        ps.append(rail([(x, 0, DZ), (s*(DR+0.05), 0, DZ)], 0.26, 0.26, GOLD, (0, 0, 1), 0.06, 2, 5, ends=True))  # the axle
    # the board under the dial: the game writes the event and its time on it
    ps += [cube((5.7, 0.34, 2.35), (0, -0.1, 3.3), (0, 0, 0), NAVY, 0.1, 11, 0.0, amp=0.03), cube((5.2, 0.1, 1.85), (0, -0.3, 3.3), (0, 0, 0), NAVYD, 0.04, 12, 0.0, amp=0.02)]
    ps += [rope([(-2.72, -0.32, z), (2.72, -0.32, z)], 0.1, GOLD, 20, 6) for z in (2.24, 4.36)]+[rope([(x, -0.32, 2.24), (x, -0.32, 4.36)], 0.1, GOLD, 10, 6) for x in (-2.72, 2.72)]
    ps += [ball((x, -0.36, z), 0.19, GOLD, None, 10, 7) for x in (-2.72, 2.72) for z in (2.24, 4.36)]
    # the dial: a navy bowl in a golden ring, a paler path for the hand, six enamel signs
    Z = V(0, 0, DZ); seg = 32 if tk.LOW else 56
    def field(p, *a):
        q = math.hypot(p[0], p[2]-DZ); d = (p[0]*0.5-(p[2]-DZ)*0.8)/DR; c = mix('#123A58', '#1F6280', sm(0.5+0.5*d))
        return mix(c, '#2F8AA0', 0.65) if q < 1.12 else c
    ps.append(lathe([(0, 0.02), (1.1, 0.0), (1.16, -0.05), (2.3, -0.02), (DR-0.1, -0.14), (DR, -0.1), (DR, 0.22), (DR-0.3, 0.34), (0, 0.38)], field, (0, 0, DZ), (-math.pi/2, 0, 0), seg))
    ring = hoop(DR+0.02, 0.25, ringcol('#B8740F', '#F0B73C', '#FFF0B4', DR+0.02, 0.25), seg, 7 if tk.LOW else 12); ring.V = ring.V+Z; ps.append(ring)
    thin = hoop(1.14, 0.055, GOLD, 40, 6); thin.V = thin.V+Z+V(0, -0.06, 0); ps.append(thin)
    for i, (sign, (lo, hi)) in enumerate(zip(signs(), ENAMEL)):
        a = TAU*i/6; at = Z+V(math.sin(a)*1.88, 0, math.cos(a)*1.88)
        rim = hoop(0.62, 0.07, ringcol('#B8740F', '#F0B73C', '#FFF0B4', 0.62, 0.07), 26, 6); rim.V = rim.V+at+V(0, -0.1, 0); ps.append(rim)
        plate_ = lathe([(0, 0), (0.4, 0.0), (0.6, 0.03), (0.6, 0.16)], lambda p, *q, c=at, lo=lo, hi=hi: mix(lo, hi, sm(0.5+0.8*(p[2]-c[2])-0.35*(p[0]-c[0]))), tuple(at+V(0, -0.1, 0)), (-math.pi/2, 0, 0), 26); ps.append(plate_)
        if not tk.LOW:
            for p in flat(sign): p.V = p.V*1.12+at+V(0, -0.11, 0); ps.append(p)
        b = a+TAU/12; ps.append(ball(tuple(Z+V(math.sin(b)*2.3, -0.1, math.cos(b)*2.3)), 0.075, GOLD, None, 8, 6))
    # a breaking wave with a star rides on top of the ring
    for s in (1, -1): ps.append(blade([(0, -0.02, DZ+DR+0.1), (s*0.55, -0.02, DZ+DR+0.42), (s*1.05, -0.02, DZ+DR+0.4), (s*1.32, -0.02, DZ+DR+0.08)], [0.2, 0.26, 0.17, 0.02], (0, -1, 0), lambda p, u=0, v=0: mix(TEAL, TEALL, sm(u*1.2)), None, 0.14, 10, 5))
    ps.append(star5(0.62, 0.2, (0, -0.06, DZ+DR+0.72)))
    back = fishmark(3.0, (0, 0, 0), 0, GOLD, eye=True, t=0.16); ps += [p for p in put(back, (0, 0.4, DZ), 180)]  # its back is not bare
    m = T(n, ps, floor=0, reach=4, dark=0.3); m.view = [(V(0, 0, 5.8), 6.6, 0, 4), (V(0, 0, 5.8), 6.6, 34, 12), (V(0, 0, DZ), 3.4, 0, 2), (V(0, 0, 5.8), 6.6, 180, 6)]; return m
@reg('TideHand')
def hand(n):  # turns round its own middle; at rest it points up
    G = lit('#A85E08', '#FFC02E', '#FFF6CC'); ps = [paint(ball((0, 0, 0), (0.25, 0.17, 0.25), GOLD, None, 18, 10), G)]
    out = [(0, 1.27), (0.24, 0.76), (0.075, 0.84), (0.09, 0.12), (-0.09, 0.12), (-0.075, 0.84), (-0.24, 0.76)]
    ps.append(badge(out, 0.075, ('#FFF0A8', '#FFC22A'), '#D98206', '#B86E06', (0, -0.08, 0), 1.0, 0.25, inset=0.86))
    ps.append(badge([(0, -0.66), (-0.17, -0.42), (-0.07, -0.12), (0.07, -0.12), (0.17, -0.42)], 0.06, ('#FFF0A8', '#FFC22A'), '#D98206', '#B86E06', (0, -0.07, 0), 1.0, 0.2)); return M(n, ps, view=[(V(0, 0, 0.35), 1.15, 0, 0), (V(0, 0, 0.35), 1.15, 40, 14)])
# -- sky --------------------------------------------------------------------------------------------------------------------------------
BOW = ('#F6B7C6', '#E8485C', '#F08A3C', '#F2CC46', '#58C878', '#46A4E6', '#7C6AE0', '#B79AE6')
@reg('EvRainbow')
def rainbow(n):  # one flat bow, radius 1 at its outer edge; colours run into each other, both rims pale
    A, R = np.linspace(-1.66, 1.66, 84), np.linspace(1.0, 0.79, len(BOW)); VV, F, C = [], [], []; k = len(R)
    for a in A:
        for r, c in zip(R, BOW): VV.append((r*math.sin(a), 0, r*math.cos(a))); C.append(rgb(c)*0.72)
    for i in range(len(A)-1):
        for j in range(k-1): F.append((i*k+j, i*k+j+1, (i+1)*k+j+1, (i+1)*k+j))
    p = Part(VV, F, np.array(C), angle=180); N = facenormals(p)
    if N[0][1] > 0: p.F = [f[::-1] for f in p.F]
    p.thin = True; return M(n, p, view=[(V(0, 0, 0.4), 1.2, 0, 0)])
@reg('EvMoon')
def moon(n):  # seen from one side only; light and craters are painted, for it shines by itself
    U, W = 40, 72; rng = np.random.RandomState(12); K = []
    while len(K) < 26:
        d = norm(rng.normal(size=3)); r = 0.07+0.26*rng.rand()**2.4
        if d[1] < -0.12 and all(math.acos(np.clip(float(d@e), -1, 1)) > (r+q)*0.86 for e, q in K): K.append((d, r))
    VV, C, F = [], [], []
    for i in range(U+1):
        t = math.pi*0.56*i/U
        for j in range(W):
            a = TAU*j/W; d = V(math.sin(t)*math.cos(a), -math.cos(t), math.sin(t)*math.sin(a)); seas = 0.5+0.5*math.sin(d[0]*5.1+1.3*math.sin(d[2]*4.2+0.6)+d[2]*2.2)
            c = mix('#A92F33', '#D9604A', sm(seas*1.1)); h = 0.0
            for e, r in K:
                q = math.acos(np.clip(float(d@e), -1, 1))/r
                if q < 1.25: side = float((d-e)@V(-0.6, 0, 0.8))/r; c = mix(c, '#7E1D2C', 0.62*(1-sm((q-0.72)/0.2))*(0.75+0.5*side)) if q < 0.92 else mix(c, '#F2997A', 0.62*(1-abs(q-1.02)/0.23)*sm(0.55-0.6*side+0.2)); h += -0.03*r*4*(1-sm(q/0.9)) if q < 0.9 else 0
            k = float(d@norm(V(-0.42, -0.8, 0.46))); c = mix(c, '#5A1428', 0.75*sm((0.42-k)/0.75)); c = mix(c, '#FFC4A0', 0.34*sm((k-0.72)/0.26)); VV.append(d*(1+h)); C.append(np.clip(rgb(c)*0.56, 0, 1))
    for i in range(U):
        for j in range(W): F.append((i*W+j, i*W+(j+1) % W, (i+1)*W+(j+1) % W, (i+1)*W+j))
    p = Part(VV, F, np.array(C), angle=180); N = facenormals(p)
    if N[U*W//2] @ p.V[p.F[U*W//2][0]] < 0: p.F = [f[::-1] for f in p.F]
    p.thin = True; return M(n, p, view=[(V(0, 0, 0), 1.15, 0, 0)])
@reg('EvMeteor')
def meteor(n):  # flies toward -Y: a chipped night-blue stone in a shell of light
    p = rock((1.7, 2.1, 1.6), '#ffffff', 5, 2, 0.35); facets(p, '#1D1B4A', '#4A4FA8', '#C6CCFF'); ps = [p]
    for d, h in ((V(0.7, 0.35, 0.5), 0.62), (V(-0.6, 0.5, 0.2), 0.5), (V(0.1, 0.4, -0.75), 0.55), (V(-0.2, 0.6, 0.7), 0.42)): ps.append(shard(norm(d)*0.6, h, 0.16, norm(d+V(0, 0.5, 0)), ('#5B63D8', '#A9B4FF', '#FFFFFF')))
    glow = lathe([(0, -0.3), (0.8, -0.2), (0.92, 0.25), (0.8, 0.95), (0.52, 1.9), (0.24, 3.0), (0, 4.0)], lambda q, *a: mix('#A9A6D8', '#5A5FC4', sm(q[1]/2.6)), (0, 0, 0), (-math.pi/2, 0, 0), 14, layer='glow')
    return M(n, ps, glow, view=[(V(0, 0.3, 0), 2.6, 60, 14), (V(0, 0, 0), 1.6, 20, 10)])
@reg('EvShard')
def evshard(n):  # a fallen star, half in the water
    a = star5(1.0, 0.42, (0, 0, 0), ('#FFFFFF', '#C9D0FF'), '#8E9AFA', '#5A62C8'); g = star5(0.62, 0.5, (0, 0, 0), ('#A9A2C8', '#9A92C0'), '#8F88BE', '#8F88BE', layer='glow'); return M(n, a, g, view=[(V(0, 0, 0), 1.3, 0, 0), (V(0, 0, 0), 1.3, 40, 20)])
# -- golden current -----------------------------------------------------------------------------------------------------------------------
def gild(lines, drops):
    """Ribbons of gold in the water: amber rim, warm body, a pale vein. Thin strands part from the wide one and run beside it."""
    def col(p, u=0, v=0): k = abs(v); return mix(mix('#FFF3B0', '#FFC936', sm(k/0.42)), '#D9820C', sm((k-0.5)/0.42))
    ps = []
    for path, wide, seed in lines:
        P = catmull([(x, y, 0.02) for x, y in path], 26); n = len(P)
        W = [max(0.012, wide*math.sin(math.pi*i/(n-1))**0.75*(1+0.24*math.sin(i*0.55+seed))) for i in range(n)]
        ps.append(blade(P, W, (0, 0, 1), col, None, 0.07, n, 6))
    for x, y, l, w, a in drops:
        c, q = math.cos(a), math.sin(a); ps.append(blade([(x-q*l*t, y+c*l*t, 0.02) for t in (-0.5, -0.25, 0.1, 0.5)], [0.01, w, w*0.85, 0.01], (0, 0, 1), col, None, 0.07, 11, 4))
    return ps
@reg('EvGildA')
def gilda(n):
    return M(n, gild([([(0.2, -14), (1.9, -9), (1.5, -4), (-0.8, 1), (-1.7, 6), (-0.2, 11), (0.9, 14.5)], 0.95, 1), ([(1.7, -7.5), (0.9, -3.4), (1.7, 0.6), (1.2, 5), (-0.4, 9.4)], 0.42, 3), ([(-1.3, -10), (-0.2, -6), (-0.9, -2), (-2.6, 2.4), (-3.1, 6)], 0.3, 5)],
        [(2.7, -10.6, 2.6, 0.24, 0.12), (-3.4, 9.4, 2.4, 0.22, -0.3), (3.1, 3.4, 3.0, 0.26, 0.1), (1.9, 11.6, 2.2, 0.2, -0.2)]), view=[(V(0, 0, 0), 15, 20, 50)])
@reg('EvGildB')
def gildb(n):
    return M(n, gild([([(-1.6, -9), (0.4, -5.4), (1.5, -1), (0.5, 3.4), (-1.3, 8.4)], 0.78, 3), ([(-0.6, -3.6), (0.0, 0.2), (-1.0, 4), (-2.6, 7)], 0.32, 1)],
        [(1.6, -7.4, 2.4, 0.24, -0.3), (2.3, 3.6, 2.6, 0.24, 0.2), (0.7, 7.6, 2.0, 0.2, 0.25)]), view=[(V(0, 0, 0), 10, 20, 50)])
# -- ice --------------------------------------------------------------------------------------------------------------------------------
def floe(R, seed, long=1.25, k=11, snow=0.92):
    """A broken plate of sea ice: deep blue foot, pale waist, a soft lid of snow."""
    r = rnd(seed); A = [TAU*(i+0.7*r.uniform(-0.5, 0.5))/k for i in range(k)]; Q = [r.uniform(0.82, 1.12) for _ in A]; VV, C, F = [], [], []; h = 0.16*R**0.5+0.28
    for s, z, c in ((0.62, -h*2.6, '#2C78B4'), (0.86, -h*1.4, '#4FA5D6'), (0.97, -0.1, '#8FD2EE'), (1.0, h*0.55, '#D4F2FC'), (0.95, h*0.92, '#E3F3FA'), (0.8, h*1.12, '#DCEEF7'), (0.42, h*1.2, '#E6F3FA')):
        for i, (a, q) in enumerate(zip(A, Q)): j = 1+0.05*r.uniform(-1, 1); VV.append((R*long*s*q*j*math.cos(a), R*s*q*j*math.sin(a), z+(0.05*r.uniform(-1, 1) if z > 0 else 0))); C.append(rgb(c))
    for i in range(6):
        for j in range(k): F.append((i*k+j, i*k+(j+1) % k, (i+1)*k+(j+1) % k, (i+1)*k+j))
    F.append(tuple(6*k+j for j in range(k))); F.append(tuple(reversed(range(k)))); p = Part(VV, F, np.array(C), angle=34); p.fix = True; return p, h
def ices(spots, seed=0):
    r = rnd(seed); out = []
    for x, y, z, h, w in spots: out.append(shard((x, y, z), h, w, norm(V(r.uniform(-0.3, 0.3), r.uniform(-0.3, 0.3), 1)), ('#3F93CF', '#A7E0F6', '#FFFFFF'), seg=5))
    return out
SNOW = lambda p, *a: mix('#9CCFE8', '#F4FAFD', sm((p[2]-0.62)/0.5))
@reg('EvFloeA')
def floea(n):
    p, h = floe(5.0, 3); return M(n, p, ices([(-3.4, 1.2, h*0.8, 2.5, 0.62), (-4.2, 0.3, h*0.6, 1.6, 0.46), (-2.7, 2.0, h*0.8, 1.5, 0.42)], 3), puff((3.4, 2.7, 1.7), SNOW, 4, 2, (-2.5, 0.6, h*1.1), 0.2), puff((2.6, 2.0, 1.2), SNOW, 6, 2, (2.4, -1.2, h*1.1), 0.2), puff((1.5, 1.3, 0.9), SNOW, 7, 2, (3.4, 0.1, h*1.1), 0.2), view=[(V(0, 0, 0.6), 6.8, 25, 24), (V(0, 0, 0.3), 6.8, 0, 4)])
@reg('EvFloeB')
def floeb(n):
    p, h = floe(3.3, 9, 1.4, 9); return M(n, p, ices([(1.9, 0.9, h*0.8, 1.35, 0.4), (2.5, 0.2, h*0.7, 0.9, 0.3)], 5), puff((2.3, 1.7, 1.2), SNOW, 8, 2, (-1.2, -0.3, h*1.1), 0.2), view=[(V(0, 0, 0.5), 4.8, 25, 24)])
@reg('EvFloeC')
def floec(n): p, h = floe(1.9, 21, 1.15, 8); return M(n, p, puff((1.4, 1.1, 0.8), SNOW, 2, 2, (0.3, 0.2, h*1.1), 0.2), view=[(V(0, 0, 0.4), 2.8, 25, 24)])
@reg('EvFrost')
def frost(n):  # sits on a pier post: z = 0 is the top of the timber, 1.9 wide
    r = rnd(4); cap = puff((2.75, 2.75, 1.15), lambda p, *a: mix('#BFE4F5', '#FFFFFF', sm((p[2]+0.05)/0.45)), 11, 3, (0, 0, 0.12), 0.12); cap.V[:, 2] = np.maximum(cap.V[:, 2], -0.34); ps = [cap]
    for i in range(18):
        a = TAU*i/18+r.uniform(-0.1, 0.1); q = max(abs(math.cos(a)), abs(math.sin(a))); d = 1.06/q; h = (0.45+1.15*r.rand())*(1.25 if i % 4 == 0 else 0.8); c = lathe([(0, -h), (0.045, -h*0.72), (0.1, -h*0.3), (0.15, 0.0), (0.1, 0.12)], lambda p, *b: mix('#E9FAFF', '#7CC4E8', sm(-p[2]/1.2)), (math.cos(a)*d, math.sin(a)*d, -0.16), seg=6); ps.append(c)
    return M(n, ps, view=[(V(0, 0, -0.2), 2.1, 25, 10)])
# -- the dark water ---------------------------------------------------------------------------------------------------------------------
@reg('EvLurker')
def lurker(n):  # only its head and back show; round eyes, a heavy lid, a row of soft fins. Swims toward -Y, z = 0 is the water
    def skin(p, *a): return mix(mix('#160A22', '#3B1836', sm((p[2]+0.2)/1.0)), '#8A3448', 0.55*sm((p[2]-0.75)/0.5))
    ps = [loft([(0, -2.1, -0.35), (0, -1.5, 0.02), (0, -0.2, 0.1), (0, 1.6, -0.05), (0, 3.4, -0.5), (0, 4.6, -1.0)], [(0.62, 0.5, 0.5), (1.28, 0.86, 0.8), (1.62, 1.05, 1.0), (1.3, 0.86, 0.9), (0.72, 0.5, 0.6), (0.16, 0.12, 0.2)], skin, None, 18, 20)]
    for i, (y, h) in enumerate(((-0.35, 0.95), (0.55, 1.25), (1.5, 1.0), (2.4, 0.66))): ps.append(blade([(0, y, 0.7-0.06*i*i*0.6), (0, y+0.28, 0.7+h*0.62-0.05*i*i), (0, y+0.72, 0.66+h-0.07*i*i)], [0.34, 0.3, 0.02], (1, 0, 0), lambda p, u=0, v=0: mix('#2A0F2C', '#C24A56', sm(u*1.15)), None, 0.1, 8, 4))
    g = []
    for s in (-1, 1):
        e = V(s*0.72, -1.42, 0.62); d = norm(V(s*0.3, -1, 0.35)); ps.append(ball(e-d*0.12, 0.47, skin, None, 14, 9)); g.append(ball(e+d*0.06, 0.4, '#A8772E', None, 16, 10, layer='glow'))
        ps.append(ball(e+d*0.43, (0.085, 0.06, 0.2), '#1A0716', None, 8, 6)); ps.append(blade([e+V(-0.44*s, -0.16, 0.24), e+V(0.02, -0.34, 0.42), e+V(0.46*s, -0.02, 0.26)], [0.13, 0.17, 0.12], (0, -0.55, 0.85), lambda p, u=0, v=0: rgb('#4A1D3A'), None, 0.12, 8, 4))
    return M(n, ps, g, view=[(V(0, 0.4, 0.3), 3.3, 28, 16), (V(0, -0.6, 0.4), 2.2, 0, 6)])

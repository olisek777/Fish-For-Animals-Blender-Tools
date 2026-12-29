# The things a float can win in the air, and the big water signs of a rare catch. "Fly*" have the catching radius 1 and face -Y, towards
# the player; the thin hoop round them (FlyHoop) is tinted by the game and shows exactly how far they reach. "Fx*" lie on the water,
# radius 1, +Z up; the game tints and turns them.
import math, numpy as np
from kit import *
from cast4 import star5, goldtube, TAU
from lucky import LIGHT, hoop, ringcol, facets, badge, leaf4, gem, shard, BOLT, GEMS
ALL = {}
def reg(name):
    def d(f): ALL[name] = lambda: f(name); return f
    return d
def M(name, *parts):
    m = Model(name)
    def put(p):
        if isinstance(p, (list, tuple)): [put(q) for q in p]
        elif p is not None: m.add(p)
    [put(p) for p in parts]; m.view = [(V(0, 0, 0), 1.45, 14, 8)] if name.startswith('Fly') else [(V(0, 0, 0.1), 1.35, 20, 32)]; return m
def tone(p, col):
    p.C = np.array([rgb(col(v)) for v in p.V]); return p
def lit(q, c0, c1, c2, a=0.55, k=0.3):
    """Three painted tones by how a point of a round body faces the light."""
    d = float(np.dot(norm(q), LIGHT)); return mix(mix(c0, c1, sm((d+0.85)/1.2)), c2, 0.9*sm((d-a)/k))

@reg('FlyHoop')
def flyhoop(n):
    ps = [hoop(1, 0.026, ringcol('#C4C4C4', '#F2F2F2', '#FFFFFF', 1, 0.026), 72, 8)]
    for i in range(12): a = TAU*i/12; ps.append(ball((math.sin(a), 0, math.cos(a)), 0.052 if i % 3 == 0 else 0.036, '#FFFFFF', None, 10, 7))
    return M(n, ps, hoop(1, 0.06, '#FFFFFF', 56, 7, 'glow'))

def heart(a, r, dep, cols, layer='body', seg=30, rings=7, fat=1.0):
    """One puffed heart leaf of a clover: its tip in the middle of the plant, its two lobes outwards along the angle a."""
    out = []
    for i in range(seg): # a heart, tip at the origin
        t = TAU*i/seg; x = 0.60*math.sin(t)**3; z = 0.47*math.cos(t)-0.20*math.cos(2*t)-0.075*math.cos(3*t)-0.035*math.cos(4*t); out.append((x*fat, z))
    lo = min(z for _, z in out); hi = max(z for _, z in out); out = [(x, (z-lo)/(hi-lo)) for x, z in out]; mx, mz = 0.0, 0.60
    c0, c1, c2 = cols; u = V(math.sin(a), 0, math.cos(a)); w = V(math.cos(a), 0, -math.sin(a)); VV, F, C = [], [], []
    def put(x, z, y, t):
        q = w*(x*r)+u*(z*r)+V(0, y*r, 0); fold = math.exp(-(x/0.075)**2)*sm(z/0.3)*(1-0.4*sm((z-0.7)/0.3)); VV.append(q+V(0, 0.045*r*fold*(1 if y < 0 else -1), 0))
        band = math.exp(-((t-0.62)/0.13)**2) # the pale arc every clover leaf wears
        n = norm(w*x*1.2+u*(z-0.6)*1.2+V(0, -0.75 if y <= 0 else 0.75, 0)); C.append(mix(mix(lit(n, c0, c1, c2, 0.62, 0.3), c2, 0.55*band), c0, 0.5*fold+0.35*sm((t-0.9)/0.1)))
    for side in (-1, 1):
        base = len(VV); put(mx, mz, side*dep, 0)
        for j in range(1, rings+1):
            t = j/rings; h = side*dep*math.sqrt(max(0, 1-t**2.4))
            for x, z in out: put(mx+(x-mx)*t, mz+(z-mz)*t, h, t)
        for k in range(seg):
            q = (k+1) % seg; tri = (base, base+1+k, base+1+q); F.append(tri if side < 0 else tri[::-1])
            for j in range(rings-1): A = base+1+j*seg; B = A+seg; quad = (A+k, B+k, B+q, A+q); F.append(quad if side < 0 else quad[::-1])
    p = Part(VV, F, np.array([rgb(c) for c in C]), None, layer, False, 75); p.fix = True; return p
@reg('FlyClover')
def flyclover(n):
    G = ('#0A6331', '#2FBE5E', '#DDFFC0'); at = V(0, 0, 0.06); ps = []
    for i in range(4): p = heart(TAU*(i+0.5)/4, 0.72, 0.17, G); p.V = p.V+at; ps.append(p)
    ps.append(loft([at+V(0, 0.02, 0), at+V(0.06, 0.03, -0.36), at+V(0.24, 0.02, -0.80)], [0.05, 0.04, 0.062], lambda p, *a: mix('#0A6331', '#58D67C', 0.45), None, 10, 12))
    ps.append(ball(at+V(0, -0.10, 0), (0.085, 0.06, 0.085), lambda p, *a: mix('#FFC62A', '#FFF6C0', sm((p[2]-0.02)/0.12)), None, 16, 10))
    for x, z, r in ((0.30, 0.42, 0.045), (-0.42, 0.26, 0.036), (0.30, -0.24, 0.032)): ps.append(ball((x, -0.155, z), (r, r*0.7, r), '#FFFFFF', None, 10, 7)) # dew
    halo = []
    for i in range(4): p = heart(TAU*(i+0.5)/4, 0.80, 0.21, ('#48E07C',)*3, 'glow', 20, 4, 1.08); p.V = p.V+at; halo.append(p)
    return M(n, ps, halo)

def crackle(R, seed, start, turn, steps=9, wild=0.34):
    """A broken path over a ball of radius R."""
    rng = np.random.default_rng(seed); d = norm(V(*start)); t = norm(np.cross(d, V(*turn))); pts = [d*R]
    for i in range(steps):
        t = norm(t+np.cross(d, t)*wild*(1 if i % 2 else -1)*(0.7+0.6*rng.random())); d = norm(d+t*0.30); t = norm(t-d*np.dot(t, d)); pts.append(d*R)
    return pts
def zig(pts, r, c, layer='body', taper=True):
    ps = []; k = len(pts)-1
    for i in range(k):
        r0, r1 = (r*(1-0.8*i/k), r*(1-0.8*(i+1)/k)) if taper else (r, r); ps.append(loft([pts[i], pts[i+1]], [r0, r1], c, None, 6, 2, layer=layer))
    return ps
@reg('FlyOrb')
def flyorb(n):
    R = 0.44
    def col(p, *a):
        q = norm(p); rim = 1-max(0, -q[1]); c = lit(q, '#0A1E7A', '#1E6CF0', '#BFF2FF', 0.7, 0.25); return mix(c, '#7FE6FF', 0.55*sm((rim-0.55)/0.4))
    ps = [ball((0, 0, 0), R, col, None, 30, 20)]
    for s, st, tr in ((1, (0.2, -1, 0.75), (0, 0.4, 1)), (2, (-0.8, -0.8, -0.2), (0.6, 0, 1)), (3, (0.9, -0.6, 0.1), (0, 1, -0.3)), (4, (0.1, -0.7, -0.9), (1, 0.2, 0)), (5, (-0.3, 0.8, 0.6), (1, 0, 0.4))):
        ps += zig(crackle(R*1.012, s, st, tr), 0.034, '#FFF6B0' if s % 2 else '#F4FFFF')
    for k, (tilt, roll) in enumerate(((1.15, 0.5), (1.2, -0.6))): # two bands that hold the charge
        ps.append(torus(R*1.36, 0.02, lambda p, *a: mix('#3FA6FF', '#EAFFFF', sm((p[2]+0.3)/0.6)), (0, 0, 0), (tilt, roll, 0), 48, 7))
        for a in (0.6, 0.6+math.pi): q = ball((R*1.36*math.cos(a), R*1.36*math.sin(a), 0), 0.055, '#FFF3A6', None, 10, 7); q.xf((tilt, roll, 0)); ps.append(q)
    for i in range(5): # bolts that leap off the ball
        a = TAU*(i+0.25)/5; u = V(math.sin(a), 0, math.cos(a)); s = V(math.cos(a), 0, -math.sin(a)); w = 0.07
        ps += zig([u*R*0.98, u*(R+0.12)+s*w, u*(R+0.20)-s*w*0.7, u*(R+0.36)+s*w*0.5], 0.032, '#D8FBFF')
    return M(n, ps, ball((0, 0, 0), R*1.16, '#46BEFF', None, 22, 14, layer='glow'))

@reg('FlyPearl')
def flypearl(n):
    R = 0.35
    def col(p, *a):
        q = norm(p-V(0, -0.05, 0)); c = lit(q, '#9C86D8', '#EBDDFB', '#FFFFFF', 0.74, 0.14); w = math.sin(q[0]*4.2+q[2]*3.1+1); return mix(mix(c, '#FFC6E6', 0.32*max(0, w)), '#B8ECFF', 0.34*max(0, -w))
    ps = [ball((0, -0.05, 0), R, col, None, 32, 22)]
    V1, V2 = ('#4A1C9A', '#9A5BF0', '#F3E6FF'), ('#2C6FC8', '#7CD4FF', '#F2FDFF')
    for i in range(12): # a crown of crystals opens round it, long and short by turns
        a = TAU*i/12; long = i % 2 == 0; u = V(math.sin(a), 0, math.cos(a)); tip = norm(u+V(0, 0.14 if long else -0.30, 0))
        ps.append(shard(u*(R*0.74)+V(0, 0.09 if long else 0.02, 0), 0.52 if long else 0.33, 0.105 if long else 0.08, tip, V1 if long else V2))
    ps.append(torus(R*0.98, 0.034, lambda p, *a: mix('#E08A10', '#FFF0A0', sm((p[2]+0.3)/0.6)), (0, 0.02, 0), (math.pi/2, 0, 0), 40, 8))
    return M(n, ps, ball((0, 0, 0), (0.68, 0.30, 0.68), '#B98CFF', None, 24, 14, layer='glow'))

BOW = ['#FF4D5E', '#FF9A3C', '#FFE14A', '#4FDB7C', '#4AA8FF', '#A06BFF']
def arm(i, count, r0, r1, turns, y0, y1, w0, w1, c, layer='body', seg=10, n=30, flat=0.55, start=0.0):
    pts, rad = [], []
    for k in range(9):
        u = k/8; a = start+TAU*i/count+turns*TAU*u; r = r0+(r1-r0)*u**0.85; pts.append(V(math.sin(a)*r, y0+(y1-y0)*u, math.cos(a)*r)); w = w0+(w1-w0)*math.sin(math.pi*(0.12+0.80*u))**1.3; rad.append((w, w*flat, w*flat))
    return loft(pts, rad, c, None, seg, n, layer=layer)
@reg('FlyVortex')
def flyvortex(n):
    ps = []
    for i, c in enumerate(BOW):
        def col(p, u, a, c=c): return mix(mix(mix(c, '#2A1650', 0.34), c, sm((math.sin(a)+1.1)/1.4)), '#FFFFFF', 0.75*sm((math.sin(a)-0.55)/0.4))
        ps.append(arm(i, 6, 0.30, 0.93, 0.62, 0.62, -0.10, 0.012, 0.118, col)); ps.append(arm(i, 6, 0.24, 0.80, 0.55, 0.70, 0.02, 0.008, 0.04, '#FFFFFF', seg=7, start=0.42))
    for i in range(9): a = TAU*i/9*2.3; r = 0.42+0.055*i; ps.append(ball((math.sin(a)*r, 0.1-0.03*i, math.cos(a)*r), 0.026+0.006*(i % 3), '#FFFFFF', None, 9, 6))
    ps.append(star5(0.17, 0.09, (0, 0.62, 0), ('#FFFFFF', '#FFF0B8'), '#FFD27A', '#E79AD0'))
    return M(n, ps, [arm(i, 6, 0.30, 0.95, 0.62, 0.62, -0.10, 0.03, 0.17, '#FFC4EC', 'glow', 8, 20) for i in range(6)])

@reg('FlyFish')
def flyfish(n):
    G0, G1, G2 = '#B9620A', '#FFC62A', '#FFF9CE'
    spine = [V(0.66, 0, 0.02), V(0.50, 0, 0.13), V(0.22, 0, 0.20), V(-0.08, 0, 0.16), V(-0.34, 0, 0.03), V(-0.50, 0, -0.12)]
    rad = [(0.05, 0.05, 0.05), (0.13, 0.17, 0.15), (0.17, 0.26, 0.25), (0.145, 0.22, 0.22), (0.08, 0.12, 0.12), (0.045, 0.07, 0.07)]
    def skin(p, u, a):
        base = mix(mix(G0, G1, sm((p[2]+0.18)/0.34)), G2, 0.85*sm((p[2]-0.20)/0.2))
        if u < 0.24: return mix(base, '#FFE27A', 0.4)
        k = math.sin(u*46+(math.floor(a/TAU*14) % 2)*math.pi); return mix(base, '#FFFDE8' if k > 0 else '#C9700C', 0.30*abs(k)) # rows of scales
    ps = [loft(spine, rad, skin, None, 28, 46)]
    def fin(p, u, v): return mix(mix('#FF8A1C', '#FFD94A', sm(u*1.1)), '#FFFCE0', 0.8*sm((u-0.62)/0.3)+(0.25 if abs(math.sin(v*7)) > 0.8 else 0))
    T = spine[-1]
    ps.append(blade([T+V(0.05, 0, 0.02), T+V(-0.12, 0, 0.16), T+V(-0.24, 0, 0.42)], [0.05, 0.14, 0.02], (0, -1, 0), fin, None, 0.03, 14, 9, 0.02))
    ps.append(blade([T+V(0.05, 0, -0.01), T+V(-0.17, 0, -0.06), T+V(-0.42, 0, -0.03)], [0.05, 0.14, 0.02], (0, -1, 0), fin, None, 0.03, 14, 9, 0.02))
    ps.append(blade([V(0.34, 0, 0.36), V(0.06, 0, 0.55), V(-0.22, 0, 0.48)], [0.10, 0.15, 0.02], (0, -1, 0), fin, None, 0.03, 14, 9))
    ps.append(blade([V(0.12, 0, -0.03), V(-0.02, 0, -0.16), V(-0.18, 0, -0.26)], [0.07, 0.08, 0.015], (0, -1, 0), fin, None, 0.025, 10, 7))
    for s in (-1, 1):
        ps.append(blade([V(0.30, s*0.13, 0.06), V(0.18, s*0.27, -0.06), V(0.02, s*0.34, -0.17)], [0.05, 0.10, 0.02], (0.2, s*0.8, 0.5), fin, None, 0.02, 12, 7))
        ps.append(ball((0.49, s*0.115, 0.17), 0.062, '#FFFFFF', None, 16, 11)); ps.append(ball((0.505, s*0.150, 0.172), 0.042, '#1B1430', None, 14, 9)); ps.append(ball((0.522, s*0.186, 0.192), 0.014, '#FFFFFF', None, 8, 6))
    for x, z, r in ((-0.30, 0.62, 0.10), (0.62, 0.46, 0.075), (0.42, -0.40, 0.085)): ps.append(star5(r, r*0.45, (x, -0.06, z), ('#FFFFFF', '#FFF3B0'), '#FFC93A', '#F0980E'))
    wide = [tuple(q+0.055 for q in r) for r in rad]
    return M(n, ps, loft(spine, wide, '#FFD24A', None, 18, 26, layer='glow'))

# --- the signs on the water --------------------------------------------------------------------------------------------------
@reg('FxWhirl')
def fxwhirl(n):
    """The whirlpool: a rim that stands above the river and a bowl that falls towards the eye."""
    VV, F, C = [], [], []; seg, rings = 80, 22
    for j in range(rings+1):
        r = 0.05+0.95*j/rings; h = 0.13*math.exp(-((r-0.80)/0.13)**2)+0.012-0.03*(1-r)**2
        for i in range(seg):
            a = TAU*i/seg; w = math.sin(5*(a+1.9*math.log(r+0.16))); VV.append((r*math.cos(a), r*math.sin(a), h+0.012*w*r)); k = sm((r-0.05)/0.85)
            C.append(mix(mix('#3E3E4A', '#C6CCD2', k), '#FFFFFF', 0.55*sm((w-0.35)/0.5)))
    for j in range(rings):
        for i in range(seg): q = (i+1) % seg; F.append((j*seg+i, (j+1)*seg+i, (j+1)*seg+q, j*seg+q))
    F.append(tuple(range(seg))[::-1]); p = Part(VV, F, C, None, angle=80); p.fix = True; return M(n, p)
@reg('FxArms')
def fxarms(n):
    """Five bright streams that run into the eye; the game lights them in the colours of the animal."""
    ps = []
    for i in range(5):
        pts, rad = [], []
        for k in range(12):
            u = k/11; r = 0.96-0.86*u; a = TAU*i/5+4.6*u**0.85; h = 0.15*math.exp(-((r-0.80)/0.13)**2)+0.05; pts.append(V(r*math.cos(a), r*math.sin(a), h)); w = 0.006+0.050*math.sin(math.pi*min(1, 0.06+u*0.98))**0.8*(0.35+0.65*r); rad.append((w, w*0.4, w*0.4))
        ps.append(loft(pts, rad, '#FFFFFF', None, 7, 40))
    return M(n, ps)
@reg('FxIce')
def fxice(n):
    """A crown of ice that shoots up where the animal breaks through."""
    rng = np.random.default_rng(5); ps = []
    for i in range(17):
        a = TAU*(i+0.6*rng.random())/17; u = V(math.cos(a), math.sin(a), 0); big = i % 3 == 0; h = (0.62 if big else 0.34)*(0.8+0.45*rng.random()); r = 0.80+0.14*rng.random()
        ps.append(shard(u*r+V(0, 0, -0.10), h, 0.15 if big else 0.10, norm(u*(0.34+0.3*rng.random())+V(0, 0, 1)), ('#4A8FD6', '#A9E2FF', '#FFFFFF')))
        if big: ps.append(shard(u*(r+0.13)+V(0, 0, -0.10), h*0.5, 0.075, norm(u*0.9+V(0, 0, 1)), ('#5FA6E6', '#C6EEFF', '#FFFFFF')))
    return M(n, ps)
@reg('FxFloe')
def fxfloe(n):
    """Cracked ice round the hole: plates with gaps between them."""
    rng = np.random.default_rng(9); ps = []; cuts = [(0.36, 0.64, 9), (0.67, 0.98, 14)]
    for r0, r1, k in cuts:
        off = rng.random(k)*0.28
        for i in range(k):
            a0, a1 = TAU*(i+off[i])/k+0.02, TAU*(i+1+off[(i+1) % k])/k-0.03; out = []
            for a, r in ((a0, r0), (a0, r1*(0.93+0.09*rng.random())), ((a0+a1)/2, r1*(0.97+0.08*rng.random())), (a1, r1*(0.93+0.09*rng.random())), (a1, r0), ((a0+a1)/2, r0*(0.96+0.1*rng.random()))): out.append(V(math.cos(a)*r, math.sin(a)*r, 0))
            z = 0.018+0.016*rng.random(); tilt = (rng.random(2)-0.5)*0.10; m = sum(out)/len(out); top = [m+(p-m)*0.95+V(0, 0, z+float(np.dot((p-m)[:2], tilt))) for p in out]; bot = [p+V(0, 0, -0.03) for p in out]; L = len(out); VV = top+bot; c = mix('#CDEEFF', '#FFFFFF', rng.random())
            F = [tuple(range(L))[::-1]]+[(j, (j+1) % L, L+(j+1) % L, L+j) for j in range(L)]; p = Part(VV, F, [rgb(c)]*L+[rgb('#6FB6E6')]*L, None, angle=15); p.fix = True; ps.append(p)
    return M(n, ps)
@reg('FxPortal')
def fxportal(n):
    """A small galaxy that opens over the water: four arms, a hot heart, stars between them."""
    rng = np.random.default_rng(3); ps = []; cols = ['#9A7BFF', '#FF8CE6', '#6CC6FF', '#C59CFF']
    for i in range(4):
        for w, dr, c in ((0.085, 0.0, cols[i]), (0.034, 0.05, '#FFFFFF'), (0.05, -0.09, mix(cols[i], '#3A1E96', 0.45))):
            pts, rad = [], []
            for k in range(12): u = k/11; r = 0.13+0.84*u; a = TAU*i/4+3.7*u**0.8; pts.append(V((r+dr*u)*math.cos(a), (r+dr*u)*math.sin(a), 0.03*(1-u))); q = 0.008+w*math.sin(math.pi*(0.08+0.88*u))**1.1; rad.append((q, q*0.28, q*0.28))
            ps.append(loft(pts, rad, c, None, 7, 34))
    ps.append(ball((0, 0, 0.01), (0.17, 0.17, 0.05), lambda p, *a: mix('#FFFFFF', '#FFB8F2', sm(math.hypot(p[0], p[1])/0.17)), None, 24, 10))
    for i in range(34): a, r = TAU*rng.random(), 0.25+0.75*math.sqrt(rng.random()); s = 0.010+0.016*rng.random(); ps.append(ball((math.cos(a)*r, math.sin(a)*r, 0.03+0.05*rng.random()), s, '#FFFFFF' if i % 3 else '#BFE6FF', None, 7, 5))
    return M(n, ps)
@reg('FxHalo')
def fxhalo(n):
    """The ring of the heavens: two thin circles, long and short rays between them."""
    def flat(R, r): return torus(R, r, '#FFFFFF', (0, 0, 0), (0, 0, 0), 72, 7)
    ps = [flat(1.0, 0.017), flat(0.80, 0.010)]
    for i in range(24):
        a = TAU*i/24; u = V(math.cos(a), math.sin(a), 0); long = i % 2 == 0; r0, r1 = (0.83, 1.17) if long else (0.84, 0.95); ps.append(loft([u*r0, u*(r0+(r1-r0)*0.35), u*r1], [0.004, 0.030 if long else 0.014, 0.003], '#FFFFFF', None, 6, 9))
    return M(n, ps)

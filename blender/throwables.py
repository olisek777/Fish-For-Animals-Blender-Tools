# V5: things to throw. Item space: +Z butt to tip, the grip centre is the origin, the flat of a blade lies in XZ and looks along -Y.
# The right hand holds z -0.5..0.5. `glow` pieces are neon in the game (deep, saturated colours: neon bleaches light ones).
import math, numpy as np
from kit import *
from gear import tubez, ringof
from rods import flat, helix, ring, shard, star, on, turned, cut
TAU = math.tau; PI = math.pi; ALL = {}
GOLD, GOLD_L, GOLD_D = '#f0b437', '#ffe08a', '#b06f1c'
def item(iid, view=None):
    def d(f):
        def make():
            m = Model('Item_'+iid)
            for p in flat(f()): m.add(p)
            m.view = view or [(V(0, 0, 3.4), 2.0, 25, 8), (V(0, 0, 0), 1.3, 35, 10)]; return m
        ALL['Item_'+iid] = make; return f
    return d
def gold(p, lo=GOLD_D, hi=GOLD_L, mid=GOLD):
    """Painted metal: every corner takes its tone from where it looks, so gold reads as gold without any reflection."""
    outward(p); N = facenormals(p); VN = np.zeros((len(p.V), 3))
    for f, n in zip(p.F, N):
        for i in f: VN[i] += n
    out = []
    for n in VN:
        n = norm(n); k = 0.7*n[2]-0.32*abs(n[1])+0.3*n[0]+0.12; out.append(mix(mid, hi, sm(k*1.25)) if k > 0 else mix(mid, lo, sm(-k*0.95)))
    p.C = np.clip(np.array(out), 0, 1); p.FC = None; return p
def head(at, d, L, W, cols, thick=0.1, barb=0.34, notch=0.5, lean=0.0, side=(1, 0, 0), layer='body', core=None):
    """A barbed point cut from one plate: four bright bevels round a darker field, a hard ridge down the middle."""
    d, s = norm(d), norm(side); n = np.cross(d, s); base, lite, rim = cols; at = V(at); ps = []
    def pt(x, z, y): return at+s*x+d*z+n*y
    ring = [(0, L), (W*0.62, L*0.42), (W, -L*barb), (W*0.4, -L*barb*notch), (0, -L*0.02), (-W*0.4, -L*barb*notch), (-W, -L*barb), (-W*0.62, L*0.42)]
    ring = [(x+lean*W*(1-z/L)*0.5, z) for x, z in ring]; inner = [(lean*W*0.5*(1-z/L)+(x-lean*W*0.5*(1-z/L))*0.66, z*0.74+L*0.05) for x, z in ring]
    VV, F, FC = [], [], []; k = len(ring)
    for y in (1, -1):
        o = len(VV); VV += [pt(x, z, 0) for x, z in ring]+[pt(x, z, y*thick*0.62) for x, z in inner]+[pt(lean*W*0.5*(1-z/L), z, y*thick) for z in (L*0.8, L*0.3, 0.02*L)]
        for i in range(k): j = (i+1) % k; F.append((o+i, o+j, o+k+j, o+k+i)); FC.append(mix(rim, lite, 0.0 if i in (0, 7, 1, 6) else 0.55))
        a, b, c = o+2*k, o+2*k+1, o+2*k+2; r = o+k; q = lambda t: mix(lite, base, t)
        for face, t in (((r, r+1, a), 0.1), ((r+7, r, a), 0.55), ((r+1, b, a), 0.15), ((r+7, a, b), 0.6), ((r+1, r+2, b), 0.35), ((r+6, r+7, b), 0.85), ((r+2, r+3, c, b), 0.55), ((r+5, r+6, b, c), 1.0), ((r+3, r+4, c), 0.7), ((r+4, r+5, c), 1.0)): F.append(face); FC.append(q(t))
    p = Part(np.array(VV), F, np.zeros((len(VV), 3)), None, layer, False, 8); p.FC = np.clip(np.array(FC), 0, 1); p.fix = True; return p
def edge(line, half, thick, light, dark, rim, normal=(0, -1, 0), n=16, spine=0.0, layer='body', bev=0.26):
    """A forged blade: two bright bevels, a darker flat and a raised spine, all crisp facets. half(t), thick(t) along the centre line."""
    P = catmull(line, n); N0 = norm(normal); VV, F, FC = [], [], []
    for i in range(n):
        t = i/(n-1); d = norm(P[min(i+1, n-1)]-P[max(i-1, 0)]); s = norm(np.cross(N0, d)); w, h = max(half(t), 0.004), max(thick(t), 0.004)
        for x, y in ((-1, 0), (-(1-bev), 0.72), (-spine, 1), (spine, 1), (1-bev, 0.72), (1, 0), (1-bev, -0.72), (spine, -1), (-spine, -1), (-(1-bev), -0.72)): VV.append(P[i]+s*x*w+N0*y*h)
    m = 10; tone = (rim, mix(light, dark, 0.2), mix(light, dark, 0.05), dark, mix(rim, dark, 0.25), mix(rim, dark, 0.25), dark, mix(light, dark, 0.05), mix(light, dark, 0.2), rim)
    for i in range(n-1):
        for k in range(m): F.append((i*m+k, i*m+(k+1) % m, (i+1)*m+(k+1) % m, (i+1)*m+k)); FC.append(mix(tone[k], rim, 0.16*i/(n-1)))
    F += [tuple(reversed(range(m))), tuple((n-1)*m+k for k in range(m))]; FC += [rgb(dark), rgb(rim)]
    p = Part(np.array(VV), F, np.zeros((len(VV), 3)), None, layer, False, 16); p.FC = np.clip(np.array(FC), 0, 1); p.fix = False; return outward(p)
def outward(p):
    """Turns every face away from the middle line it belongs to, so painted faces keep their order."""
    f = facenormals(p); c = p.V.mean(0); keep = []
    vol = sum(np.dot(p.V[q[0]]-c, np.cross(p.V[q[i]]-c, p.V[q[i+1]]-c)) for q in p.F for i in range(1, len(q)-1))
    if vol < 0: p.F = [q[::-1] for q in p.F]
    return p
def gem(at, r, h, cols=('#0a93ad', '#2fd0d4', '#07688f', '#56e6df'), d=(0, -1, 0), seg=8, layer='glow'):
    return turned(cut(lathe([(r*0.72, -h*0.3), (r, 0), (r*0.7, h*0.62), (r*0.34, h)], '#ffffff', seg=seg, layer=layer), [rgb(c) for c in cols], seg), d, at, PI/seg)
def collar(z, r, h, seg=14): return gold(tubez([(r*0.8, z-h/2), (r, z-h/2+h*0.16), (r*1.12, z), (r, z+h/2-h*0.16), (r*0.8, z+h/2)], '#ffffff', seg, angle=50))
def curl(c, r0, r1, turns, w, side=1, start=0.0, n=26, y=0.0):
    """A wave that rolls in on itself: the sign of the whole game."""
    pts = [V(c[0]+side*math.cos(start+TAU*turns*t)*(r0+(r1-r0)*t), y, c[1]+math.sin(start+TAU*turns*t)*(r0+(r1-r0)*t)) for t in np.linspace(0, 1, n)]
    return gold(loft(pts, [w, w*0.85, w*0.3], '#ffffff', None, 7, n))
def rune(z, k, r, face):
    """Carved signs of the tide: wave, hook, drop, eye. Thin raised lines that glow."""
    a = -PI/2+face*PI; out = []
    def at(u, v): b = a+u/r; return V(math.cos(b)*(r+0.012), math.sin(b)*(r+0.012), z+v)
    lines = ([(-0.09, 0), (-0.05, 0.07), (0, 0), (0.05, 0.07), (0.09, 0)], [(-0.05, -0.1), (0.05, -0.04), (0.05, 0.06), (-0.03, 0.09), (-0.05, 0.02)], [(0, 0.12), (0.06, 0), (0, -0.07), (-0.06, 0), (0, 0.12)], [(-0.09, 0), (0, 0.07), (0.09, 0), (0, -0.07), (-0.09, 0)])
    L = lines[k % 4]; out.append(loft([at(*q) for q in L], [0.017, 0.02, 0.017], '#18c9d8', None, 4, len(L)*2, layer='glow'))
    if k % 4 in (0, 3): out.append(ball(at(0, -0.075 if k % 4 == 0 else 0), 0.02, '#18c9d8', None, 6, 4, layer='glow'))
    return out

# Poseidon's Trident ------------------------------------------------------------------------------------------------------------
@item('Tidecrown', [(V(0, 0, 4.7), 1.9, 12, 6), (V(0, 0, 4.0), 1.15, -38, 12), (V(0, 0, -0.2), 1.0, 25, 8), (V(0, 0, -2.6), 0.75, 30, 6), (V(0, 0, 4.7), 1.9, 192, 6)])
def trident():
    ps = []; TEAL, DEEP, FOAM = '#14808f', '#0a3f5c', '#c9fff6'
    # the shaft: twisted sea-steel, swelling a little under the head
    ps.append(tubez([(0.1, -2.75), (0.125, -2.2), (0.115, -0.75), (0.115, 0.75), (0.12, 1.8), (0.14, 2.9), (0.17, 3.25)], lambda p, *a: mix(DEEP, TEAL, 0.5+0.5*math.sin(math.atan2(p[1], p[0])*2+p[2]*3.4)), 12, angle=60))
    ps += [gold(helix(0.95, 2.75, 0.125, 0.15, 2.25, 0.035, 0.035, '#ffffff', 34, k*PI, 5)) for k in range(2)]
    ps += [gold(helix(-2.25, -0.95, 0.13, 0.125, 1.5, 0.03, 0.03, '#ffffff', 24, k*PI, 5)) for k in range(2)]
    # the grip: dark sharkskin between two rings, bound with a cord
    ps.append(tubez([(0.13, -0.68)]+[(0.15+0.012*(i % 2), -0.64+0.08*i) for i in range(17)]+[(0.13, 0.68)], lambda p, *a: mix('#0c2f47', '#1d5a78', 0.5+0.5*math.sin(p[2]*39)), 12, angle=70))
    ps += [collar(z, r, h) for z, r, h in ((-0.76, 0.19, 0.16), (0.76, 0.19, 0.16), (2.86, 0.23, 0.2), (-2.32, 0.18, 0.14))]
    for i, z in enumerate((1.08, 1.42, 1.76, 2.1, 2.44)):
        for f in (0, 1): ps += rune(z, i+f, 0.127, f)
    # the butt: a closed shell with a drop of the sea in it
    ps += [gold(blade([on(-2.42, a, 0.1), on(-2.62, a, 0.25), on(-2.9, a, 0.27), on(-3.16, a, 0.1)], [0.05, 0.115, 0.1, 0.0], (math.cos(a), math.sin(a), 0.15), '#ffffff', None, 0.035, 7, 4)) for a in np.linspace(0, TAU, 6, endpoint=False)]
    ps.append(cut(lathe([(0.0, -3.42), (0.13, -3.1), (0.17, -2.84), (0.1, -2.6)], '#ffffff', seg=7, layer='glow'), [rgb(c) for c in ('#0a93ad', '#2fd0d4', '#07688f', '#56e6df')], 7))
    # the crown: a scallop under the tines, on both faces, with a great stone in the middle
    for s in (-1, 1):
        for i, a in enumerate(np.linspace(-1.15, 1.15, 7)):
            L = 0.78-0.16*abs(a); d = V(math.sin(a), 0, math.cos(a)); b = V(0, s*0.13, 3.18)
            ps.append(gold(blade([b, b+d*L*0.5+V(0, s*0.13, 0), b+d*L*0.86+V(0, s*0.1, 0), b+d*L+V(0, s*0.02, 0)], [0.05, 0.1, 0.12, 0.03], (0, s, 0.1), '#ffffff', None, 0.05, 6, 4)))
        ps.append(gold(torus(0.235, 0.05, '#ffffff', (0, s*0.27, 3.42), (PI/2, 0, 0), 18, 6))); ps.append(gem((0, s*0.27, 3.42), 0.215, 0.15, d=(0, s, 0)))
    ps.append(gold(lathe([(0.17, 3.05), (0.24, 3.2), (0.21, 3.5), (0.17, 3.75)], '#ffffff', seg=12)))
    # the arms: two breaking waves that carry the outer tines
    STEEL = ('#17627f', '#66c9d6', '#d6fff8')
    def tine(line, r0, r1, rib):  # a square forged bar with bright corners
        n = 9; P = catmull(line, n); up = V(0, 1, 0); VV, F, FC = [], [], []
        for i in range(n):
            d = norm(P[min(i+1, n-1)]-P[max(i-1, 0)]); sd = norm(np.cross(up, d)); r = r0+(r1-r0)*i/(n-1)
            for x, y in ((1, 0), (0, 0.72), (-1, 0), (0, -0.72)): VV.append(P[i]+sd*x*r+up*y*r)
        for i in range(n-1):
            for k in range(4): F.append((i*4+k, i*4+(k+1) % 4, i*4+4+(k+1) % 4, i*4+4+k)); FC.append(mix(('#7fd9e0', '#1d6d8a', '#2b86a0', '#66c9d6')[k], '#d6fff8', 0.35*i/(n-1)))
        p = Part(np.array(VV), F, np.zeros((len(VV), 3)), None, 'body', False, 12); p.FC = np.array(FC); p.fix = True; return p
    for s in (-1, 1):
        arm = [V(0, 0, 3.4), V(s*0.44, 0, 3.34), V(s*0.9, 0, 3.56), V(s*1.08, 0, 4.02), V(s*1.02, 0, 4.4)]
        ps.append(gold(loft(arm, [(0.2, 0.17, 0.17), (0.18, 0.15, 0.15), (0.15, 0.13, 0.13), (0.125, 0.11, 0.11), (0.1, 0.09, 0.09)], '#ffffff', None, 8, 15, (0, 1, 0), 2.6, angle=40)))
        ps.append(curl((s*0.7, 3.12), 0.25, 0.05, 1.2, 0.06, s, -PI*0.05, 18)); ps.append(curl((s*1.3, 3.95), 0.2, 0.03, 1.2, 0.045, s, PI*1.02, 16))
        ps += [gem((s*0.62, f*0.14, 3.43), 0.08, 0.07, d=(0, f, 0), seg=6) for f in (-1, 1)]
        top = V(s*0.92, 0, 5.36); ps.append(tine([V(s*1.02, 0, 4.36), V(s*1.05, 0, 4.85), top+V(0, 0, 0.1)], 0.1, 0.085, 0))
        ps.append(head(top, V(-s*0.16, 0, 1), 0.86, 0.29, STEEL, 0.095, 0.4, 0.4)); ps.append(collar(4.42, 0.155, 0.17, 10).move((s*1.02, 0, 0))); ps.append(collar(4.62, 0.12, 0.07, 8).move((s*1.03, 0, 0)))
        ps += [loft([V(s*0.94, f*0.1, 5.3), V(s*0.9, f*0.105, 5.55), V(s*0.83, f*0.06, 5.9)], [0.012, 0.03, 0.006], '#17c6d6', None, 4, 6, layer='glow') for f in (-1, 1)]
    # the middle tine: longer, broader, with a second pair of barbs lower down
    ps.append(tine([V(0, 0, 3.6), V(0, 0, 4.6), V(0, 0, 5.75)], 0.15, 0.115, 0)); ps.append(head((0, 0, 5.72), (0, 0, 1), 1.2, 0.4, STEEL, 0.13, 0.4, 0.42)); ps.append(head((0, 0, 4.86), (0, 0, 1), 0.55, 0.3, STEEL, 0.12, 0.62, 0.5))
    ps.append(collar(3.9, 0.22, 0.2, 12)); ps.append(collar(4.12, 0.165, 0.09, 10))
    for f in (-1, 1):
        ps.append(loft([V(0, f*0.13, 5.62), V(0, f*0.145, 6.0), V(0, f*0.06, 6.6)], [0.014, 0.042, 0.006], '#17c6d6', None, 4, 7, layer='glow'))
        ps += [gem((0, f*0.1, z), 0.05, 0.05, d=(0, f, 0), seg=5) for z in (4.42, 5.3)]
    return ps

def tsunami():
    """A breaking wave seen from behind and from the front: a bent wall of water, streaks that run up into a curled lip, foam that is thrown off it. Radius 1 each way, 1 high, runs to -Y."""
    n, prof = 26, [(0.62, 0.0), (0.40, 0.10), (0.22, 0.28), (0.10, 0.50), (0.02, 0.72), (-0.08, 0.90), (-0.24, 1.0), (-0.42, 0.985), (-0.55, 0.89), (-0.585, 0.77), (-0.50, 0.80), (-0.36, 0.86), (-0.22, 0.80), (-0.15, 0.62), (-0.14, 0.40), (-0.20, 0.20), (-0.34, 0.05), (-0.5, -0.02)]
    deep, mid, lite, foam = '#0B5E8C', '#159DC4', '#6FE3EA', '#F4FFFF'; P, C, F = [], [], []; m = len(prof)
    for i in range(n+1):
        t = -1+2*i/n; h = (1-abs(t)**2.6)*(0.93+0.07*math.sin(t*9)); w = 0.35+0.65*h; bow = 0.42*t*t
        for j, (y, z) in enumerate(prof):
            P.append(V(t*1.5, y*0.62*w+bow-0.1, z*h)); s = 0.5+0.5*math.sin(t*31+j*0.35); c = mix(mix(deep, mid, sm(z*1.7)), lite, sm((z-0.45)*1.7)*(0.35+0.65*s))
            C.append(rgb(foam if j in (7, 8, 9, 10) else mix(c, foam, 0.55 if j in (6, 11) else 0.0)))
    for i in range(n):
        for j in range(m-1): a = i*m+j; F.append((a, a+1, a+m+1, a+m))
    ps = [Part(np.array(P), F, np.array(C), None, 'body', False, 70)]; rng = np.random.default_rng(4)
    for i in range(34):
        t = -0.9+1.8*(i+0.7*rng.random())/34; h = 1-abs(t)**2.6; w = 0.35+0.65*h; r = (0.035+0.05*rng.random())*(0.5+0.5*h)
        ps.append(ball((t*1.5, (-0.5-0.12*rng.random())*0.62*w+0.42*t*t-0.1, h*(0.9+0.12*rng.random())), (r*1.25, r, r*0.9), foam, None, 8, 6))
    return ps
def _tsunami():
    m = Model('FxTsunami')
    for p in flat(tsunami()): m.add(p)
    m.view = [(V(0, 0, 0.5), 1.7, 14, 24)]; return m
ALL['FxTsunami'] = _tsunami

# Signs of the ceremonies above the shores. White: the game gives them their colour. "Up" signs stand on z = 0 or hang round the origin and look along -Y.
def sign(name, view=None):
    def d(f):
        def make():
            m = Model(name)
            for p in flat(f()): m.add(p)
            m.view = view or [(V(0, 0, 0), 1.25, 8, 14)]; return m
        ALL[name] = make; return f
    return d
def bar(a, b, w, t, col='#FFFFFF', w1=None):
    """A flat strip in the XZ plane from a to b, its broad side to -Y."""
    a, b = V(a), V(b); d = norm(b-a); s = V(d[2], 0, -d[0]); w1 = w if w1 is None else w1; n = V(0, 1, 0)
    P = [a-s*w-n*t, a+s*w-n*t, b+s*w1-n*t, b-s*w1-n*t, a-s*w+n*t, a+s*w+n*t, b+s*w1+n*t, b-s*w1+n*t]
    return outward(Part(P, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], np.array([rgb(col)]*8), None, 'body', False, 30))
def rim(R, r, seg=56, sec=6): return torus(R, r, '#FFFFFF', (0, 0, 0), (PI/2, 0, 0), seg, sec)
@sign('FxClock')
def fxclock():
    """The face of a clock: two rims, twelve hours cut like Roman strokes, sixty minutes, a small sun in the middle."""
    ps = [rim(1, 0.030, 72), rim(0.93, 0.012, 64), rim(0.60, 0.014, 56)]; ROM = [3, 1, 2, 3, 2, 1, 2, 3, 4, 2, 1, 2]
    for i in range(60):
        a = TAU*i/60; q = V(math.sin(a), 0, math.cos(a)); ps.append(bar(q*0.945, q*(0.975 if i % 5 else 0.985), 0.004 if i % 5 else 0.012, 0.012))
    for i in range(12):
        a = TAU*i/12; q, s = V(math.sin(a), 0, math.cos(a)), V(math.cos(a), 0, -math.sin(a)); n = ROM[i]
        for j in range(n): o = s*(j-(n-1)/2)*0.052; ps.append(bar(q*0.68+o, q*0.88+o, 0.013, 0.014))
        ps += [bar(q*0.675-s*0.03*n, q*0.675+s*0.03*n, 0.007, 0.014), bar(q*0.885-s*0.03*n, q*0.885+s*0.03*n, 0.007, 0.014)]
    for i in range(16): a = TAU*i/16; q = V(math.sin(a), 0, math.cos(a)); ps.append(bar(q*0.10, q*(0.24 if i % 2 else 0.34), 0.020, 0.008, w1=0.002))
    return ps+[ball((0, 0, 0), (0.09, 0.03, 0.09), '#FFFFFF', None, 14, 8)]
@sign('FxHand', [(V(0, 0, 0.5), 0.75, 8, 14)])
def fxhand():
    """A clock hand of length 1 that starts in the origin."""
    return [bar((0, 0, -0.16), (0, 0, 0.62), 0.016, 0.016), rim_at((0, 0, 0.62), 0.075, 0.016), bar((0, 0, 0.68), (0, 0, 1), 0.052, 0.016, w1=0.001), bar((0, 0, -0.16), (0, 0, -0.24), 0.045, 0.014, w1=0.02)]
def rim_at(at, R, r): return torus(R, r, '#FFFFFF', at, (PI/2, 0, 0), 20, 6)
@sign('FxInfinity', [(V(0, 0, 0), 1.35, 8, 14)])
def fxinfinity():
    """The endless line, two units wide, thick where it is near and thin where it crosses behind itself."""
    n = 60; P, R = [], []
    for i in range(n):
        t = TAU*i/n; k = 1/(1+math.sin(t)**2); P.append(V(math.cos(t)*k*1.0, 0.055*math.sin(t+0.0)*(1 if math.cos(t) > 0 else -1)*0+0.05*math.sin(t), math.sin(t)*math.cos(t)*k*1.22)); R.append(0.062+0.030*abs(math.cos(t)))
    P += P[:2]; R += R[:2]; import colorsys
    p = outward(loft(P, R, '#FFFFFF', None, 9)); N = facenormals(p); VN = np.zeros((len(p.V), 3))
    for f, n in zip(p.F, N):
        for i in f: VN[i] += n
    # the bow runs along the line, light on its upper front, deep below: neon shows exactly what is painted
    C = []
    for v, n in zip(p.V, VN):
        n = norm(n); h = (math.atan2(v[2]*2.2, v[0])/TAU+0.92) % 1; k = 0.5+0.5*(0.6*n[2]-0.8*n[1]); C.append(colorsys.hsv_to_rgb(h, 0.92-0.42*sm((k-0.55)/0.45), 0.34+0.5*sm(k)))
    p.C = np.array(C); p.FC = None; return [p]
@sign('FxQuery', [(V(0, 0, 0), 1.2, 8, 14)])
def fxquery():
    """A question mark drawn with a broad brush, one unit up and one down."""
    pts = [V(-0.46, 0, 0.52), V(-0.40, 0, 0.80), V(-0.05, 0, 0.98), V(0.34, 0, 0.84), V(0.46, 0, 0.50), V(0.30, 0, 0.20), V(0.04, 0, -0.02), V(0, 0, -0.38)]
    return [loft(catmull(pts, 26), [0.085+0.055*math.sin(PI*min(1, 0.25+i/25*0.8)) for i in range(len(catmull(pts, 26)))], '#FFFFFF', None, 9), ball((0, 0, -0.78), 0.145, '#FFFFFF', None, 16, 10)]
@sign('FxGate', [(V(0, 0, 1.1), 1.5, 6, 16)])
def fxgate():
    """The gate that opens in the clouds: fluted columns, a double arch, rays over the keystone. Two wide, a little over two high, the feet on z = 0."""
    ps = []; CR, SH, GD = '#FFFDF4', '#D8CBB0', '#F6CB6A'
    for s in (-1, 1):
        ps += [box((0.42, 0.34, 0.12), CR, 0.03, (s*0.86, 0, 0.06)), box((0.34, 0.27, 0.10), GD, 0.03, (s*0.86, 0, 0.17)), cyl(0.115, 0.098, 1.0, lambda p, *a: mix(SH, CR, 0.5+0.5*math.cos(math.atan2(p[1], p[0]-s*0.86)*10)), (s*0.86, 0, 0.21), (0, 0, 0), 40), box((0.32, 0.27, 0.08), GD, 0.025, (s*0.86, 0, 1.25)), box((0.40, 0.33, 0.10), CR, 0.03, (s*0.86, 0, 1.34))]
        for q in (-1, 1): ps.append(torus(0.055, 0.022, GD, (s*0.86+q*0.15, -0.15, 1.27), (PI/2, 0, 0), 16, 6))
    for R, r, c in ((0.86, 0.095, CR), (0.70, 0.035, GD), (1.0, 0.030, GD)):
        A = [V(-R*math.cos(PI*i/30), 0, 1.38+R*0.78*math.sin(PI*i/30)) for i in range(31)]; ps.append(loft(A, [r]*31, c, None, 10))
    for i in range(9):
        a = PI*(i+0.5)/9; q = V(-math.cos(a), 0, 0.78*math.sin(a)); ps.append(bar(V(0, 0, 1.38)+q*1.06, V(0, 0, 1.38)+q*(1.42 if i % 2 == 0 else 1.24), 0.035, 0.02, GD, 0.003))
    return ps+[ball((0, -0.06, 2.08), (0.12, 0.09, 0.14), GD, None, 16, 10)]
@sign('FxWing', [(V(0.6, 0, 0.2), 1.0, 8, 14)])
def fxwing():
    """One wing, its shoulder in the origin, spread to +X: three rows of feathers over a soft arm."""
    ps = []; arm = catmull([V(0, 0, 0), V(0.28, 0, 0.34), V(0.72, 0, 0.52), V(1.18, 0, 0.62)], 20)
    def feather(at, d, L, W, y, lo): 
        s = V(d[2], 0, -d[0]); Pp = [at-s*W*0.35, at+s*W*0.35, at+d*L*0.55+s*W*0.6, at+d*L*0.9+s*W*0.32, at+d*L, at+d*L*0.9-s*W*0.32, at+d*L*0.55-s*W*0.6]; m = at+d*L*0.5+V(0, -0.022, 0)
        VV = [p+V(0, y, 0) for p in Pp]+[m+V(0, y, 0), at+d*L*0.5+V(0, y+0.016, 0)]; F = []
        for i in range(7): j = (i+1) % 7; F += [(i, j, 7), (j, i, 8)]
        C = [rgb('#FFFFFF')]*7+[rgb(lo)]*2; p = Part(VV, F, C, None, angle=50); p.fix = True; return p
    for row, (n, L0, L1, W, y, u0, lo) in enumerate(((13, 0.42, 1.02, 0.115, 0.03, 0.06, '#E4E9F4'), (11, 0.28, 0.58, 0.105, 0.0, 0.04, '#EEF1F8'), (9, 0.16, 0.30, 0.095, -0.03, 0.02, '#F8F9FC'))):
        for i in range(n):
            u = u0+(1-u0)*i/(n-1); q = arm[min(len(arm)-1, int(u*(len(arm)-1)))]; a = math.radians(-100+92*u**1.15); ps.append(feather(q, V(math.cos(a), 0, math.sin(a)), L0+(L1-L0)*u**0.8, W, y, lo))
    return ps+[loft(arm, [0.055*(1-0.6*i/19) for i in range(20)], '#FFFFFF', None, 7)]

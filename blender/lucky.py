# V4.2 "Lucky Catch": one ring for every kind of gift. The kind is told by the outline and by the emblem on top, not by colour alone.
# Same rules as cast4.SkyRing: radius 1, standing in the XZ plane, `.glow` is the halo that the game fades in and out.
import math, numpy as np
from kit import *
from cast4 import star5, goldtube, TAU
ALL = {}
def reg(name):
    def d(f): ALL[name] = lambda: f(name); return f
    return d
def M(name, *parts):
    m = Model(name)
    def put(p):
        if isinstance(p, (list, tuple)): [put(q) for q in p]
        elif p is not None: m.add(p)
    [put(p) for p in parts]; m.view = [(V(0, 0, 0.12), 1.62, 8, 5)] if name.startswith('Ring') else []; return m
LIGHT = norm(V(-0.45, -0.62, 0.72))
def ringcol(c0, c1, c2, R=1.0, r=0.042):
    def col(p, *a):
        q = math.hypot(p[0], p[2])-R; front = -p[1]/r; side = q/r
        return mix(mix(c0, c1, sm((front+0.75)/1.1)), c2, 0.9*sm((front-0.55)/0.4)*sm((side+0.75)/0.6))
    return col
def hoop(R, r, col, seg=72, sec=12, layer='body', wave=None, angle=60):
    """A ring whose radius may follow `wave(angle from the top)`; seams closed, so light runs round it."""
    VV, F = [], []
    for i in range(seg):
        a = TAU*i/seg; q = R+(wave(a) if wave else 0)
        for k in range(sec): b = TAU*k/sec; s = q+r*math.cos(b); VV.append((s*math.sin(a), r*math.sin(b), s*math.cos(a)))
    for i in range(seg):
        for k in range(sec): j = (i+1) % seg; F.append((i*sec+k, i*sec+(k+1) % sec, j*sec+(k+1) % sec, j*sec+k))
    p = Part(VV, F, np.zeros((len(VV), 3)), None, layer, False, angle); p.C = np.array([rgb(col(v)) if callable(col) else rgb(col) for v in p.V]); p.fix = True; return p
def facets(p, dark, base, light):
    """Every face one flat colour, by how it faces the painted light: cut stone."""
    N = facenormals(p); FC = []
    for f, n in zip(p.F, N): k = float(np.dot(n, LIGHT)); FC.append(mix(mix(dark, base, sm((k+0.7)/0.9)), light, sm((k-0.35)/0.5)))
    p.FC = np.array(FC); p.angle = 12; return p
def badge(out, deep, front, rim, back, at=(0, 0, 0), size=1.0, ridge=0.0, layer='body', inset=0.8):
    """A flat sign with a soft rim, facing -Y. `out` runs clockwise seen from the front and every point can see the middle."""
    P = [V(x*size, 0, z*size) for x, z in out]; n = len(P); VV, F, C = [], [], []
    def poly(pts, cols): k = len(VV); VV.extend(pts); F.append(tuple(range(k, k+len(pts)))); C.extend([rgb(c) for c in cols])
    mid = sum(P)/n; f = [mid+(p-mid)*inset+V(0, -deep*0.7, 0) for p in P]; b = [mid+(p-mid)*inset+V(0, deep*0.7, 0) for p in P]; cf, cb = mid+V(0, -deep*(0.7+ridge), 0), mid+V(0, deep, 0)
    hi, lo = max(p[2] for p in P), min(p[2] for p in P)
    def tone(p, i): t = (p[2]-lo)/max(1e-6, hi-lo); c = mix(front[1], front[0], sm(t)); return c if not ridge else mix(c, front[0] if i % 2 else front[1], 0.35)
    for i in range(n):
        j = (i+1) % n
        poly([cf, f[j], f[i]], [tone(cf, i), tone(f[j], i), tone(f[i], i)]); poly([cb, b[i], b[j]], [back]*3)
        poly([P[i], P[j], f[j], f[i]], [rim, rim, mix(rim, front[0], 0.45), mix(rim, front[0], 0.45)]); poly([P[j], P[i], b[i], b[j]], [rim, rim, back, back])
    p = Part(VV, F, C, None, layer, False, 25); p.V = p.V+V(*at); p.fix = True; return p
BOLT = [(0.30, 1.0), (0.62, 1.0), (0.24, 0.24), (0.66, 0.24), (-0.30, -1.0), (-0.06, -0.14), (-0.62, -0.14), (-0.10, 1.0)]
GEMS = [(-0.56, 0.66), (0.0, 0.70), (0.56, 0.66), (1.0, 0.16), (0.0, -1.0), (-1.0, 0.16)]
def leaf4(r, at, cols=('#0F6E37', '#3FBE68', '#DDFFC4'), layer='body', stem=True, turn=0.0, seg=12):
    """Lucky clover: four heart leaves out of two soft lobes each, with a pale fold down the middle."""
    ps = []; c0, c1, c2 = cols; X = V(*at)
    def paint(p, *a):
        q = (p-X)/r; d = math.hypot(q[0], q[2]); k = -q[1]/0.2
        return mix(mix(c0, c1, sm((k+0.7)/1.2)), c2, 0.75*sm((float(np.dot(norm(V(q[0], -0.9, q[2])), LIGHT))-0.62)/0.3)*sm((d-0.12)/0.4))
    for i in range(4):
        a = turn+TAU*(i+0.5)/4; u = V(math.sin(a), 0, math.cos(a)); s = V(math.cos(a), 0, -math.sin(a))
        for w in (1, -1):
            q = ball((0, 0, 0), (0.235*r, 0.13*r, 0.33*r), '#FFFFFF', None, seg, 7, (0, a+w*0.42, 0), layer=layer); q.V = q.V+X+u*0.49*r+s*w*0.16*r; q.C = np.array([rgb(paint(v)) for v in q.V]); ps.append(q)
        if layer == 'body': ps.append(blade([X+u*0.16*r-V(0, 0.115*r, 0), X+u*0.45*r-V(0, 0.15*r, 0), X+u*0.74*r-V(0, 0.115*r, 0)], [0.03*r, 0.045*r, 0.006*r], (0, -1, 0), c2, None, 0.02*r, 5, 3))
    if stem and layer == 'body': ps.append(loft([X+V(0, 0, 0), X+V(0.1, 0.02, -0.45)*r, X+V(0.34, 0.02, -0.98)*r], [0.07*r, 0.055*r, 0.075*r], lambda p, *a: mix(c0, c1, 0.6), None, 7, 8))
    return ps
def gem(r, at, layer='body', cols=None):
    T1, TM, T2, Rr, B, L = [V(x, 0, z) for x, z in GEMS]; M1, M2 = V(-0.40, 0, 0.17), V(0.40, 0, 0.17); X = V(*at)
    d = lambda p, y: V(p[0], y, p[2])
    ft = [(T1, TM, M1, '#CFA6FF'), (TM, M2, M1, '#F3E4FF'), (TM, T2, M2, '#B987FF'), (L, T1, M1, '#A469F2'), (T2, Rr, M2, '#8A4BE0'), (L, M1, B, '#8743DE'), (M1, M2, B, '#B27BFF'), (M2, Rr, B, '#5F27B4')]
    VV, F, C = [], [], []
    def tri(a, b, c, col, flip=False): k = len(VV); VV.extend([a, b, c]); F.append((k, k+2, k+1) if flip else (k, k+1, k+2)); C.extend([rgb(col)]*3)
    def y(p, s): return s*(0.34 if p is M1 or p is M2 else 0.2 if p is TM else 0.0)
    for a, b, c, col in ft:
        tri(d(a, y(a, -1)), d(b, y(b, -1)), d(c, y(c, -1)), cols or col); tri(d(a, y(a, 1)), d(b, y(b, 1)), d(c, y(c, 1)), cols or '#6A34B8', True)
    p = Part(np.array(VV)*r, F, C, None, layer, False, 8); p.V = p.V+X; p.fix = True; return p
def shard(at, h, w, tip, cols=('#5F27B4', '#9A5BF0', '#EBD8FF'), layer='body', seg=6):
    """A six-sided crystal growing along `tip`."""
    p = lathe([(w*0.55, 0), (w, h*0.22), (w*0.92, h*0.66), (0, h)], '#FFFFFF', seg=seg, layer=layer); q = Vector((0, 0, 1)).rotation_difference(Vector(norm(tip))); p.V = p.V@np.array(q.to_matrix()).T+V(*at)
    return facets(p, *cols) if layer == 'body' else p
@reg('RingClover')
def ringclover(n):
    G = ('#157A40', '#4CC172', '#F2FFE2'); ps = [hoop(1, 0.042, ringcol(*G)), leaf4(0.36, (0, -0.03, 1.02))]
    for a in (0.9, 1.75, 2.6): # pairs of small leaves climb both sides of the ring
        for s in (1, -1): b = s*a; ps.append(leaf4(0.15, (math.sin(b)*1.0, -0.055, math.cos(b)*1.0), stem=False, turn=b, seg=8))
    return M(n, ps, hoop(1, 0.078, '#3FD873', 56, 8, 'glow'), leaf4(0.42, (0, 0.0, 1.02), ('#3FD873',)*3, 'glow'))
@reg('RingGem')
def ringgem(n):
    R = 1/math.cos(math.pi/8); turn = TAU/16
    def cut(r, col, layer='body', sec=6): # eight straight bars of cut stone; the inner circle that counts stays 1
        p = hoop(R, r, col, 8, sec, layer, None, 12); c, s = math.cos(turn), math.sin(turn); x, z = p.V[:, 0].copy(), p.V[:, 2].copy(); p.V[:, 0], p.V[:, 2] = x*c+z*s, -x*s+z*c; return p
    ps = [facets(cut(0.055, '#9A5BF0'), '#4C1D9C', '#9A5BF0', '#F1E2FF'), gem(0.34, (0, -0.02, 1.06))]
    for i in range(8): # a crystal on every corner, the lower ones longer
        a = TAU*(i+0.5)/8; k = 0.5-0.5*math.cos(a); u = V(math.sin(a), 0, math.cos(a)); s = V(math.cos(a), 0, -math.sin(a))
        for w, h in ((0, 1.0), (0.55, 0.62), (-0.55, 0.55)): ps.append(shard(u*(R-0.01), (0.15+0.13*k)*h, 0.036, norm(u+s*w)))
    return M(n, ps, cut(0.09, '#A86BFF', 'glow'), gem(0.42, (0, 0, 1.06), 'glow', '#A86BFF'))
@reg('RingBolt')
def ringbolt(n):
    def saw(a, amp=0.062, teeth=9): t = (a/TAU*teeth) % 1; return amp*(2*abs(2*((t+0.13*math.sin(a*3)) % 1)-1)-1)
    E = ('#0B4FD0', '#8FDCFF', '#FFFFFF'); ps = [hoop(1, 0.054, ringcol(*E, 1, 0.054), 90, 10, 'body', saw, 40), hoop(1, 0.022, lambda p: rgb('#F6FFFF'), 90, 5, 'body', lambda a: -1.25*saw(a+0.35), 40)]
    ps.append(badge(BOLT, 0.13, ('#FFFBD0', '#FFD21F'), '#F08A00', '#B65A00', (0, -0.03, 1.06), 0.42, 0.25))
    for a in (1.15, 2.05): # sparks that leap off the ring
        for s in (1, -1):
            b = s*a; q = badge(BOLT, 0.07, ('#FFFBD0', '#FFD21F'), '#F08A00', '#B65A00', (0, 0, 0), 0.19, 0.2); c, d = math.cos(b), math.sin(b); x, z = q.V[:, 0].copy(), q.V[:, 2].copy()+1.17; q.V[:, 0], q.V[:, 2] = x*c+z*d, -x*d+z*c; ps.append(q)
    return M(n, ps, hoop(1, 0.082, '#4FC6FF', 72, 7, 'glow', saw), badge(BOLT, 0.15, ('#FFE36A', '#FFE36A'), '#FFE36A', '#FFE36A', (0, 0, 1.06), 0.48, layer='glow'))
@reg('RingRainbow')
def ringrainbow(n):
    B = [(1.105, '#FF4D5E'), (1.053, '#FF9A3C'), (1.0, '#FFE14A'), (0.947, '#4FDB7C'), (0.895, '#4AA8FF'), (0.843, '#A06BFF')]
    ps = [hoop(R, 0.031, ringcol(mix(c, '#2A1650', 0.32), c, mix(c, '#FFFFFF', 0.75), R, 0.031), 72, 8) for R, c in B]
    ps.append(star5(0.34, 0.14, (0, -0.05, 1.03), ('#FFFFFF', '#FFE7F6'), '#FFC3E4', '#E79AD0'))
    def cloud(p, *a): return mix('#C9B7F2', '#FFFFFF', sm((p[2]+0.95)/0.42+0.25))
    for s in (1, -1): # the bow stands on two clouds
        for dx, dz, r in ((0, 0, 0.17), (0.17, -0.05, 0.12), (-0.16, -0.04, 0.13), (0.05, 0.1, 0.12)): ps.append(ball((s*0.80+dx, -0.03, -0.64+dz), (r, r*0.72, r*0.86), cloud, None, 14, 9))
    return M(n, ps, hoop(0.975, 0.16, '#FFB6E6', 56, 6, 'glow'), star5(0.42, 0.16, (0, 0, 1.03), ('#FFD0EE', '#FFD0EE'), '#FFD0EE', '#FFD0EE', layer='glow'))
W1 = '#FFFFFF'
def small(n, out, size=1.0): # both faces alike: it turns in the air
    P = [V(x*size, 0, z*size) for x, z in out]; k = len(P); mid = sum(P)/k; VV = [mid+V(0, -0.34, 0), mid+V(0, 0.34, 0)]+P
    p = Part(VV, [q for i in range(k) for q in ((0, 2+(i+1) % k, 2+i), (1, 2+i, 2+(i+1) % k))], np.ones((k+2, 3)), angle=20); p.fix = True; return M(n, p)
@reg('FxBolt')
def fxbolt(n): return small(n, BOLT)
@reg('FxGem')
def fxgem(n): return small(n, GEMS)
@reg('FxClover')
def fxclover(n):
    pts = []
    for i in range(4): # outline of four hearts, one polygon that sees the middle
        a = TAU*(i+0.5)/4
        for da, r in ((-0.62, 0.62), (-0.36, 0.98), (0, 0.80), (0.36, 0.98), (0.62, 0.62), (0.785, 0.2)): pts.append((math.sin(a+da)*r, math.cos(a+da)*r))
    return small(n, pts)

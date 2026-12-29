# Level badges: one round shield with an empty navy face for the number and a richer frame for every tier. Hook, scale, wave and the
# golden ring of the game's signs. Front -Y, up +Z, the middle of the face in the origin; the face has radius 0.62 in all of them.
import math, numpy as np
from kit import *
from cast4 import star5, goldtube, TAU
from lucky import hoop, ringcol, facets, shard, badge, LIGHT
ALL = {}
def reg(name):
    def d(f): ALL[name] = lambda: f(name); return f
    return d
def M(name, *parts):
    m = Model(name)
    def put(p):
        if isinstance(p, (list, tuple)): [put(q) for q in p]
        elif p is not None: m.add(p)
    [put(p) for p in parts]; m.view = [(V(0, 0, 0.1), 2.0, 0, 0), (V(0, 0, 0.1), 2.0, 40, 14)]; return m
def lit(c0, c1, c2, k=0.75):  # painted light of a round body: deep under, bright toward the upper left
    return lambda n: mix(mix(c0, c1, sm((float(np.dot(n, LIGHT))+0.55)/1.0)), c2, k*sm((float(np.dot(n, LIGHT))-0.62)/0.3))
def paint(p, tone):  # colours a part by the direction of its surface
    n = np.zeros((len(p.V), 3)); N = facenormals(p); A = np.array(p.V, float)
    vol = sum(float(np.dot(A[f[0]], np.cross(A[f[i]], A[f[i+1]]))) for f in p.F for i in range(1, len(f)-1)); N = N if vol >= 0 else -N  # a part whose faces still look inward
    for f, v in zip(p.F, N):
        for i in f: n[i] += v
    p.C = np.array([tone(norm(v)) for v in n]); return p
def face(rim='#2B6E8E', R=0.77):  # the navy field; a shallow bowl, so the light gathers low on the right
    prof = [(0, -0.05), (0.40, -0.052), (0.56, -0.065), (0.63, -0.10), (0.68, -0.15), (R, -0.10), (R, 0.13), (0.5, 0.15), (0, 0.15)]
    def col(p, *a):
        q = math.hypot(p[0], p[2]); d = (p[0]*0.55-p[2]*0.8)/0.62
        c = mix('#0B2A41', '#17506E', sm(0.5+0.42*d)) if q < 0.60 else mix(rim, '#BFF3F0', 0.35*sm((-d+0.1)/0.9))
        return c if p[1] < 0.1 else rgb('#0A2234')
    return lathe(prof, col, (0, 0, 0), (-math.pi/2, 0, 0), 48)
def back(c='#0F3A55'): return lathe([(0, 0.16), (0.72, 0.16), (0.70, 0.2), (0, 0.22)], c, (0, 0, 0), (-math.pi/2, 0, 0), 32)
def turn(p, a):  # clockwise, seen from the front
    c, s = math.cos(a), math.sin(a); x, z = p.V[:, 0].copy(), p.V[:, 2].copy(); p.V[:, 0], p.V[:, 2] = x*c+z*s, -x*s+z*c; return p
def flip(p):  # the other side of a pair
    p.V[:, 0] *= -1; p.F = [f[::-1] for f in p.F]
    if getattr(p, 'FC', None) is not None: p.FC = p.FC
    return p
def polar(r, a, y=0.0): return V(math.sin(a)*r, y, math.cos(a)*r)
def curl(a0, r0, size, tone, w=0.13, y=0.0, turns=1.15, n=26):  # a breaking wave: rises along the ring and rolls in at its end
    up, out = polar(1, a0-math.pi/2), polar(1, a0); pts, rad = [], []
    for i in range(n):
        t = i/(n-1)
        if t < 0.45: u = t/0.45; p = polar(r0, a0+0.75*(1-u))+out*(0.10*size*u*u)
        else:
            u = (t-0.45)/0.55; b = u*turns*TAU*0.8; q = size*0.30*(1-0.72*u)
            c = polar(r0, a0)+out*(0.10*size)+out*size*0.30; p = c-out*q*math.cos(b)+up*q*math.sin(b)
        pts.append(p+V(0, y-0.05*sm((t-0.4)/0.4), 0)); rad.append((w*size*(0.35+0.85*math.sin(min(1, t*1.25)*math.pi*0.62))*(1-0.55*t), )*2+(0,))
    p = loft([V(*q) for q in pts], [max(0.018, r[0]) for r in rad], '#FFFFFF', None, 9, 30, (0, -1, 0)); return paint(p, tone)
STRAW = ('#8A5E24', '#DDB25A', '#FFF0B4')
COPPER = ('#7A3014', '#DB7C40', '#FFE0BC')
SILVER = ('#4E6A7E', '#B7CBD8', '#FFFFFF')
GOLD = ('#C46F06', '#FFC61C', '#FFF7CC')
ROSE = ('#B4647C', '#F3B7BC', '#FFF6EE')

@reg('Medal_1')
def reed(n):  # a wreath of bent reed, tied with twine; two leaves cross below
    ps = [face('#7E9A4E')]
    def strand(k, ph):
        pts = [polar(0.86+0.055*math.cos(a*9+ph), a, -0.055*math.sin(a*9+ph)-0.02) for a in np.linspace(0, TAU, 73)[:-1]]
        VV, F = [], []; m = len(pts)
        for i, p in enumerate(pts):
            t = norm(pts[(i+1) % m]-pts[i-1]); s = norm(np.cross(t, V(0, 1, 0))); b = np.cross(t, s)
            for j in range(7): q = TAU*j/7; VV.append(p+(s*math.cos(q)+b*math.sin(q))*0.082)
        for i in range(m):
            for j in range(7): u = (i+1) % m; F.append((i*7+j, i*7+(j+1) % 7, u*7+(j+1) % 7, u*7+j))
        p = Part(VV, F, np.ones((len(VV), 3)), angle=70); p.fix = True; k0, k1, k2 = STRAW
        return paint(p, lit(mix(k0, '#5C7A2E', 0.35*k), mix(k1, '#B6C65C', 0.45*k), k2))
    ps += [strand(0, 0), strand(1, TAU/3), strand(0.4, TAU*2/3)]
    for a in (-0.95, 0.95, math.pi): # the ties
        for d in (-0.05, 0.03, 0.11): ps.append(turn(torus(0.155, 0.032, lambda p, *q: mix('#6B3B1E', '#D99A5C', sm((-p[1]+0.12)/0.26)), (0, 0, 0.865), (0, math.pi/2, 0), 14, 6), a+d*0.62))
    for s in (1, -1): # leaves
        for r, l, b in ((0.0, 1.0, 0.0), (0.42, 0.72, 0.03)):
            a = math.pi-s*(0.10+r*0.9); p0 = polar(0.92, a, -0.12-b); d = norm(V(s*0.94, 0, -0.16+r*1.1)); e = V(0, 0, 1)
            ps.append(blade([p0, p0+d*0.24*l+e*0.015-V(0, 0.05, 0), p0+d*0.50*l+e*0.10-V(0, 0.05, 0), p0+d*0.74*l+e*0.28], [0.035, 0.105*l, 0.085*l, 0.006], (0, -1, 0.15), lambda p, u, v, l=l: mix(mix('#3E7A2C', '#8CC44C', sm(u*1.1)), '#E9F6A0', 0.6*sm(1-abs(v)*5)), None, 0.03, 9, 4))
    return M(n, ps, back('#5A4420'))
@reg('Medal_2')
def copper(n):  # fish scales in copper; a hook hangs from it
    ps = [face('#C06A38'), paint(hoop(0.80, 0.115, '#FFFFFF', 56, 10), lit(*COPPER))]
    out = [(-0.5, 0), (-0.54, 0.34), (-0.42, 0.68), (-0.2, 0.92), (0, 1.0), (0.2, 0.92), (0.42, 0.68), (0.54, 0.34), (0.5, 0)]
    for row, (r0, k, sc) in enumerate(((0.88, 20, 0.34), (0.76, 20, 0.30), (0.66, 20, 0.25))): # rows of scales, each one over the root of the one behind it
        for i in range(k):
            a = TAU*(i+0.5*(row % 2))/k; q = badge(out, 0.055, ('#FFD9AE', '#E08646') if (i+row) % 2 else ('#FFE6C6', '#EE9A58'), '#A44E22', '#6E2E14', (0, 0, 0), sc, 0.5)
            t = 0.24; y, z = q.V[:, 1].copy(), q.V[:, 2].copy(); q.V[:, 1], q.V[:, 2] = y*math.cos(t)+z*math.sin(t)-0.03-0.062*row-0.06, z*math.cos(t)-y*math.sin(t)+r0; q.angle = 60; ps.append(turn(q, a))
    # the hook
    J = [V(0, -0.02, -1.02), V(0, -0.02, -1.22), V(0.02, -0.02, -1.44), V(0.14, -0.02, -1.62), V(0.33, -0.02, -1.62), V(0.44, -0.02, -1.46), V(0.43, -0.02, -1.29)]
    ps.append(paint(loft(J, [0.06, 0.062, 0.066, 0.068, 0.062, 0.05, 0.008], '#FFFFFF', None, 9, 26), lit(*COPPER)))
    ps.append(paint(loft([V(0.435, -0.02, -1.40), V(0.35, -0.02, -1.41), V(0.27, -0.02, -1.50)], [0.034, 0.03, 0.006], '#FFFFFF', None, 7, 6), lit(*COPPER)))
    ps.append(paint(torus(0.10, 0.036, '#FFFFFF', (0, -0.02, -1.02), (math.pi/2, 0, 0), 18, 7), lit(*COPPER)))
    return M(n, ps, back('#5A2A16'))
@reg('Medal_3')
def silver(n):  # two breaking waves hold a polished ring
    T = lit(*SILVER, 0.95); ps = [face('#7FA0B4'), paint(hoop(0.84, 0.13, '#FFFFFF', 60, 12), T), paint(hoop(1.0, 0.045, '#FFFFFF', 60, 7), lit('#33566E', '#7FA6BC', '#E6F6FF'))]
    for a0, z, w in ((1.62, 0.78, 0.17), (2.42, 0.62, 0.15), (0.92, 0.52, 0.13)): # three on each side, the middle one tallest
        p = curl(a0, 0.98, z, T, w); ps.append(p); ps.append(paint(flip(curl(a0, 0.98, z, T, w)), T))
    for a in (0, math.pi): ps.append(paint(turn(ball((0, -0.04, 1.02), (0.14, 0.10, 0.14), '#FFFFFF', None, 14, 9), a), T)); ps.append(paint(turn(torus(0.15, 0.03, '#FFFFFF', (0, -0.03, 1.02), (math.pi/2, 0, 0), 18, 6), a), lit('#33566E', '#7FA6BC', '#E6F6FF')))
    return M(n, ps, back('#26475C'))
@reg('Medal_4')
def gold(n):  # a sun of gold: long and short rays, beads, the star of a perfect throw on top
    T = lit(*GOLD, 0.9); ps = [face('#F0A81C'), paint(hoop(0.83, 0.125, '#FFFFFF', 60, 12), T)]
    for i in range(20):
        a = TAU*(i+0.5)/20; long_ = i % 2 == 0; l = 0.40 if long_ else 0.26; w = 0.105
        q = badge([(-w, 0), (0, l), (w, 0)], 0.10, ('#FFF0A0', '#FFC21A') if long_ else ('#FFD84A', '#F5A208'), '#D07C08', '#8A4C06', (0, -0.01, 0.90), 1.0, 0.9); ps.append(turn(q, a))
    for i in range(24): a = TAU*i/24; ps.append(paint(turn(ball((0, -0.075, 0.965), 0.045, '#FFFFFF', None, 8, 6), a), lit('#D88A10', '#FFE27A', '#FFFFFF')))
    ps.append(star5(0.46, 0.17, (0, -0.10, 1.20))); return M(n, ps, back('#7A4306'))
@reg('Medal_5')
def pearl(n):  # a scallop opens behind the ring and pearls run round it
    ps = [face('#E59AA8'), paint(hoop(0.83, 0.115, '#FFFFFF', 60, 12), lit(*ROSE, 0.95))]
    k, m = 97, 8; VV, F, C = [], [], []  # the shell: ribs that end in a wavy edge
    for i in range(k):
        t = i/(k-1); a = -1.72+3.44*t; rib = 0.5+0.5*math.cos(t*13*TAU)
        for j in range(m):
            u = j/(m-1); R = 0.62+(0.98+0.075*rib-0.10*abs(a/1.72)**3)*u*0.86; y = 0.10-0.16*math.sin(u*math.pi*0.85)-0.055*rib*(0.3+u); VV.append(polar(R, a, y)); C.append(mix(mix('#D9788E', '#FFC9BE', sm(u*1.15)), '#FFFDF2', (0.75*rib+0.1)*sm(u*1.4)))
    for i in range(k-1):
        for j in range(m-1): F.append((i*m+j, (i+1)*m+j, (i+1)*m+j+1, i*m+j+1))
    nV = len(VV); F += [tuple(q+nV for q in f[::-1]) for f in F]; VV2 = [v+V(0, 0.07, 0) for v in VV]; edge = [i*m+m-1 for i in range(k)]; F += [(edge[i], edge[i]+nV, edge[i+1]+nV, edge[i+1]) for i in range(k-1)]
    sh = Part(VV+VV2, F, C+[mix(c, '#A84E68', 0.55) for c in C], angle=60); sh.fix = False; sh.angle = 75; ps.append(sh)
    def shine(c): return lit(mix(c, '#8A7FA8', 0.55), c, '#FFFFFF', 1.0)
    for i in range(16): a = TAU*i/16; big = i % 4 == 0; ps.append(paint(turn(ball((0, -0.09, 0.845), 0.115 if big else 0.075, '#FFFFFF', None, 14 if big else 10, 9 if big else 7), a), shine('#FFF3E6' if i % 2 else '#F6E4F2')))
    for s in (1, -1): # the shell's two ears
        q = ball((s*0.30, 0.05, -1.02), (0.30, 0.07, 0.15), '#FFFFFF', None, 14, 8, (0, s*0.5, 0)); ps.append(paint(q, lit(*ROSE)))
    ps.append(paint(ball((0, -0.06, -1.06), 0.19, '#FFFFFF', None, 20, 13), shine('#FFF6EA'))); return M(n, ps, back('#8E4A60'))
@reg('Medal_6')
def crystal(n):  # an eight-sided setting with crystals growing out of it
    R = 0.84/math.cos(math.pi/8); ps = [face('#6FD8F2')]
    def cut(r, rad, cols):
        p = hoop(rad, r, '#FFFFFF', 8, 6, 'body', None, 12); return facets(turn(p, TAU/16), *cols)
    ICE, VIO = ('#1C6FB8', '#62D3F4', '#F2FFFF'), ('#4A22A8', '#9A6BF6', '#F3E8FF')
    ps += [cut(0.135, R, ICE), cut(0.05, R*1.16, VIO)]
    for a, h, w in ((0, 0.74, 0.150), (0.36, 0.50, 0.115), (0.74, 0.60, 0.125), (1.12, 0.36, 0.095), (1.52, 0.46, 0.110), (2.0, 0.30, 0.085), (2.5, 0.38, 0.095), (math.pi, 0.46, 0.115)):
        for s in ((1,) if a in (0, math.pi) else (1, -1)):
            b = s*a; i = int(a*10) % 2; ps.append(shard(polar(R*0.98, b, 0.0), h, w, norm(polar(1, b)+V(0, -0.10, 0)), ICE if i == 0 else VIO)); ps.append(shard(polar(R*0.98, b+s*0.10 if s*a else b+0.13, -0.09), h*0.45, w*0.62, norm(polar(1, b+s*0.35)+V(0, -0.35, 0)), VIO if i == 0 else ICE))
    return M(n, ps, back('#17406E'))
@reg('Medal_7')
def tide(n):  # the river that forgot which way is down: water climbs the golden ring and drips upward
    G = lit(*GOLD, 0.9); W = lit('#0B7FA6', '#35D6D0', '#F2FFFF', 0.95); W2 = lit('#1557A8', '#46A8EE', '#EAF8FF', 0.95)
    ps = [face('#FFD25A'), paint(hoop(0.83, 0.10, '#FFFFFF', 60, 12), G)]
    for a0, z, w, tone in ((2.55, 0.62, 0.17, W2), (1.95, 0.86, 0.20, W), (1.22, 1.02, 0.21, W2), (0.55, 0.80, 0.18, W)): # it climbs both sides and grows
        for s in (1, -1): p = curl(a0, 0.97, z, tone, w, -0.02); ps.append(paint(flip(p), tone) if s < 0 else p)
    ps.append(star5(0.42, 0.17, (0, -0.12, 1.12)))
    for x, z, r in ((0, 1.78, 0.105), (0.22, 1.60, 0.07), (-0.24, 1.64, 0.055), (0.40, 1.86, 0.045), (-0.44, 1.90, 0.05)): # drops falling up: the point is below
        q = lathe([(0, -1.9*r), (0.42*r, -0.85*r), (0.92*r, -0.1*r), (0.86*r, 0.5*r), (0.45*r, 0.86*r), (0, 0.96*r)], '#FFFFFF', (x, -0.03, z), seg=12); ps.append(paint(q, W))
    ps.append(paint(ball((0, -0.05, -0.98), (0.30, 0.13, 0.17), '#FFFFFF', None, 16, 9), W)); return M(n, ps, back('#0B4C6E'))

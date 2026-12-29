# Rods, reels, bait, effect meshes and harbor props. Rod space: +Z butt to tip, reel hangs on -Y, grip centre at the origin.
import math, numpy as np
from kit import *
TAU = math.tau
SEG0, LEN, NSEG = 1.1, 8.4, 9
def M(name, *parts):
    m = Model(name)
    for p in parts: m.add(*(p if isinstance(p, (list, tuple)) else [p]))
    return m
def lit(*ps, top=0.14, bottom=0.25):
    for p in ps: shade(p, top, bottom)
    return list(ps)
def tubez(rs, C, seg=10, W=None, **kw): return lathe(rs, C, seg=seg, W=W, **kw)
ALL = {}
def reg(name):
    def d(f): ALL[name] = lambda: f(name); return f
    return d
def rodmodel(rid, blank, handle, wraps, guides, extra=None, r0=0.115, r1=0.03, seg=8):
    def make():
        m = Model('Rod_'+rid); m.bone('Grip', None, (0, 0, 0)); step = (LEN-SEG0)/NSEG; names = []
        for i in range(NSEG): names.append(m.bone(f'Seg{i+1}', 'Grip' if i == 0 else names[-1], (0, 0, SEG0+step*i)))
        cw = m.chain(names, (0, 0, LEN), 0.5); W = lambda p: {'Grip': 1.0} if p[2] < SEG0-0.05 else cw(V(0, 0, p[2])); n = NSEG*2+3; VV = []
        prof = [(r0+(r1-r0)*(i/(n-1))**0.85, 0.7+(LEN-0.7)*i/(n-1)) for i in range(n)]
        m.add(tubez(prof, blank, seg, W, angle=60)); m.add(*handle(W))
        for z, c, w, r in wraps: m.add(tubez([(r*0.8, z-w/2), (r, z-w/2+0.02), (r, z+w/2-0.02), (r*0.8, z+w/2)], c, 10, W))
        for z in (1.7, 2.7, 3.7, 4.7, 5.6, 6.5, 7.3, 8.0):
            t = (z-0.7)/(LEN-0.7); rr = 0.17-0.1*t; b = r0+(r1-r0)*t**0.85; m.add(torus(rr, 0.022, guides, (0, -b-rr*0.95, z), (0, 0, 0), 10, 5, W=W)); m.add(tubez([(b+0.012, z-0.07), (b+0.02, z), (b+0.012, z+0.07)], guides, 8, W))
        m.add(torus(0.075, 0.022, guides, (0, 0, LEN+0.05), (math.pi/2, 0, 0), 12, 5, W=W))
        m.add(loft([(0, -0.05, 0.62), (0, -0.2, 0.74), (0, -0.3, 0.85), (0, -0.2, 0.98), (0, -0.05, 1.1)], [0.07, 0.07, 0.09, 0.07, 0.06], guides, 'Grip', 8, 12))
        if extra: m.add(*extra(W))
        return m
    ALL['Rod_'+rid] = make
band = lambda *cols, f=2.0: (lambda p, *a: rgb(cols[int(math.floor(p[2]*f)) % len(cols)]))
# 1 driftwood: a crooked branch with twine, one stubborn leaf
rodmodel('Driftwood', grad('#8a5a3a', '#c79a68', 0.8, 5), lambda W: [loft([(0.05, 0, -1.25), (-0.05, 0.02, -0.8), (0.03, -0.02, -0.2), (-0.02, 0, 0.4), (0, 0, 0.95)], [0.1, 0.17, 0.14, 0.16, 0.12], '#8a5a3a', W, 10, 16), ball((0.1, 0.05, -1.22), 0.17, '#74492e', W, 10, 7), loft([(0.1, 0, 0.55), (0.24, 0.03, 0.72), (0.3, 0.05, 0.92)], [0.06, 0.05, 0.03], '#74492e', W, 7, 6)],
    [(-0.42, '#e6d2a4', 0.34, 0.185), (0.18, '#e6d2a4', 0.26, 0.185), (2.7, '#c9553f', 0.16, 0.12), (4.7, '#c9553f', 0.12, 0.1)], '#5b4a3e', lambda W: [blade([(0.3, 0.05, 0.92), (0.46, 0.05, 1.1), (0.62, 0.0, 1.12)], [0.03, 0.11, 0.0], (0, 1, 0.3), '#7fbf5a', W, 0.03, 6)])
# 2 copperwheel: cork, turned copper ferrules
rodmodel('Copperwheel', '#3c4f52', lambda W: [tubez([(0.1, -1.3), (0.21, -1.26), (0.22, -1.1), (0.15, -1.0), (0.17, -0.6), (0.14, -0.15), (0.17, 0.3), (0.15, 0.55), (0.12, 0.6)], lambda p: mix('#d9a673', '#c08a58', 0.5+0.5*math.sin(p[2]*19)), 12, W), tubez([(0.13, 0.58), (0.18, 0.62), (0.18, 1.0), (0.13, 1.06)], '#d77f45', 12, W), tubez([(0.0, -1.42), (0.17, -1.38), (0.2, -1.25)], '#d77f45', 12, W)],
    [(1.35, '#f0a265', 0.2, 0.15), (3.2, '#f0a265', 0.22, 0.125), (5.1, '#f0a265', 0.18, 0.1), (6.9, '#f0a265', 0.14, 0.08)], '#e08a4c', None)
# 3 lanternreed: jointed reed with a caged light at the fore-grip
def lantern_bits(W):
    c = V(0, 0.0, 1.62); ps = [ball(c, (0.2, 0.2, 0.25), '#fff3b8', W, 12, 8)]
    for i in range(5): a = TAU*i/5; ps.append(loft([c+V(0, 0, -0.32), c+V(math.cos(a)*0.27, math.sin(a)*0.27, 0), c+V(0, 0, 0.32)], [0.03, 0.03, 0.03], '#35533a', W, 5, 8))
    return ps+[blade([(0, 0.05, 1.3), (0.2, 0.16, 1.15), (0.42, 0.18, 0.85)], [0.04, 0.12, 0.0], (0, 1, 0), '#7cc36a', W, 0.03, 6)]
rodmodel('Lantern', lambda p, *a: mix('#7fae5c', '#cfe08a', 0.5+0.5*math.cos(p[2]*TAU/0.9)), lambda W: [tubez([(0.12, -1.3), (0.18, -1.2), (0.14, -1.05), (0.15, -0.5), (0.19, -0.44), (0.15, -0.38), (0.15, 0.28), (0.19, 0.34), (0.15, 0.4), (0.13, 0.95)], band('#3f6a45', '#4e7d50', f=1.2), 10, W)],
    [(z, '#35533a', 0.07, 0.15-0.012*i) for i, z in enumerate((2.45, 3.35, 4.25, 5.15, 6.05, 6.95))], '#e3b455', lantern_bits)
# 4 stormglass: slate grip, glass sections in a copper coil
def coil(W): return [loft([V(math.cos(t*TAU*7)*(0.19-0.05*t), math.sin(t*TAU*7)*(0.19-0.05*t), 1.25+t*1.9) for t in np.linspace(0, 1, 90)], [0.022]*2, '#f1a35c', W, 5, 90)]+[blade([(s*0.12, 0.02, 0.75), (s*0.42, 0.02, 1.0), (s*0.3, 0.02, 1.2), (s*0.62, 0.02, 1.62)], [0.1, 0.1, 0.07, 0.0], (0, 1, 0), '#9fe8ff', W, 0.05, 8) for s in (1, -1)]
rodmodel('Stormglass', lambda p, *a: mix('#2f79c4', '#c9f6ff', 0.5+0.5*math.sin(p[2]*5)), lambda W: [tubez([(0.05, -1.45), (0.19, -1.25), (0.15, -1.1), (0.18, -0.5), (0.15, 0.1), (0.18, 0.5), (0.14, 1.0)], band('#33415c', '#3d4e6e', f=4), 8, W, angle=20)], [(3.3, '#f1a35c', 0.12, 0.13), (5.4, '#f1a35c', 0.1, 0.1)], '#8fdcff', coil)
# 5 prism: faceted white shaft, floating crystals
rodmodel('Prism', lambda p, *a: mix(mix('#f3f0ff', '#a9fff0', 0.5+0.5*math.sin(p[2]*1.7)), '#ffc9f0', 0.5+0.5*math.sin(p[2]*1.7+2.2)), lambda W: [tubez([(0.02, -1.5), (0.2, -1.2), (0.14, -1.0), (0.16, 0.5), (0.2, 0.75), (0.13, 1.0)], band('#6f6bc4', '#8783da', f=3), 6, W, angle=15)],
    [(2.2, '#ffd76b', 0.08, 0.15), (4.2, '#ffd76b', 0.08, 0.12), (6.1, '#ffd76b', 0.07, 0.09)], '#ffd76b', lambda W: [lathe([(0.0, -0.3), (0.13, 0), (0.0, 0.42)], c, (math.cos(a)*0.3, math.sin(a)*0.3+0.04, z), (0.25*math.sin(a), 0.25*math.cos(a), 0), 5, W, angle=10) for a, z, c in ((0.6, 1.5, '#aef7ff'), (2.5, 1.75, '#ffc4ef'), (1.55, 2.15, '#d6c9ff'))], seg=6)
# 6 tidecrown: gold wave climbing a deep teal staff
def crownwave(W):
    ps = [loft([V(math.cos(t*TAU*4.5)*(0.17-0.09*t), math.sin(t*TAU*4.5)*(0.17-0.09*t), 1.1+t*5.4) for t in np.linspace(0, 1, 110)], [0.035, 0.015], '#ffd35e', W, 5, 110)]
    for i in range(5): a = TAU*i/5+0.3; ps.append(blade([V(math.cos(a)*0.15, math.sin(a)*0.15, 0.85), V(math.cos(a)*0.36, math.sin(a)*0.36, 1.1), V(math.cos(a)*0.4, math.sin(a)*0.4, 1.4), V(math.cos(a)*0.24, math.sin(a)*0.24, 1.6)], [0.11, 0.12, 0.07, 0.0], (math.cos(a), math.sin(a), 0), '#ffd35e', W, 0.04, 8))
    return ps
rodmodel('Tidecrown', grad('#0f5a6b', '#5fe0d2', 1, 8), lambda W: [tubez([(0.04, -1.5), (0.16, -1.42), (0.22, -1.25), (0.13, -1.1), (0.17, -0.5), (0.14, 0.2), (0.18, 0.7), (0.13, 1.0)], band('#123c56', '#17506c', f=5), 12, W), ball((0, 0, -1.52), 0.15, '#fff1bf', W, 10, 7)], [(-1.08, '#ffd35e', 0.1, 0.2), (0.72, '#ffd35e', 0.1, 0.21)], '#ffe9a8', crownwave)
# reels spin as one piece around X; the knob sits at (0.62, 0, 0.34)
def reel(rid, rim, core, line, arm, knob, deco):
    def make():
        X = (0, math.pi/2, 0); ps = [lathe([(0.1, -0.24), (0.3, -0.24), (0.34, -0.21), (0.34, -0.17), (0.2, -0.15), (0.2, 0.15), (0.34, 0.17), (0.34, 0.21), (0.3, 0.24), (0.1, 0.24)], lambda p: rgb(rim) if abs(p[0]) > 0.16 else rgb(core), rot=X, seg=18), lathe([(0.2, -0.14), (0.27, -0.12), (0.27, 0.12), (0.2, 0.14)], lambda p: mix(line, '#ffffff', 0.25*(0.5+0.5*math.sin(p[0]*70))), rot=X, seg=16)]
        ps += [loft([(0.24, 0, 0), (0.4, 0, 0.02), (0.44, 0, 0.18), (0.46, 0, 0.34)], [0.05, 0.05, 0.045, 0.045], arm, None, 7, 9), lathe([(0.05, 0.42), (0.075, 0.46), (0.095, 0.6), (0.085, 0.74), (0.04, 0.8)], knob, (0, 0, 0.34), X, 10)]
        return M('Reel_'+rid, ps, deco())
    ALL['Reel_'+rid] = make
def ringof(n, f): return [f(TAU*i/n, i) for i in range(n)]
reel('Driftwood', '#a87448', '#8a5a3a', '#f3e6c4', '#74492e', '#c9553f', lambda: ringof(6, lambda a, i: cyl(0.04, 0.05, 0.6, '#c79a68', (-0.3, math.sin(a)*0.29, math.cos(a)*0.29), (0, math.pi/2, 0), 6)))
reel('Copperwheel', '#d77f45', '#5d3b2c', '#e9f4ef', '#3c4f52', '#d9a673', lambda: [torus(0.42, 0.045, '#f0a265', (-0.26, 0, 0), (0, math.pi/2, 0), 22, 6), torus(0.42, 0.045, '#f0a265', (0.26, 0, 0), (0, math.pi/2, 0), 22, 6)]+ringof(5, lambda a, i: loft([(-0.27, 0, 0), (-0.27, math.sin(a)*0.41, math.cos(a)*0.41)], [0.035, 0.03], '#f0a265', None, 6, 6))+[ball((-0.29, 0, 0), 0.09, '#ffd9a8', None, 10, 7)])
reel('Lantern', '#3f6a45', '#fff3b8', '#ffe27a', '#e3b455', '#7cc36a', lambda: ringof(8, lambda a, i: loft([(-0.24, math.sin(a)*0.33, math.cos(a)*0.33), (0, math.sin(a)*0.43, math.cos(a)*0.43), (0.24, math.sin(a)*0.33, math.cos(a)*0.33)], [0.03, 0.035, 0.03], '#e3b455', None, 5, 7)))
reel('Stormglass', '#33415c', '#9fe8ff', '#dffaff', '#f1a35c', '#8fdcff', lambda: [loft([V(-0.3+0.6*t, math.sin(t*TAU*4)*0.42, math.cos(t*TAU*4)*0.42) for t in np.linspace(0, 1, 56)], [0.03, 0.03], '#f1a35c', None, 5, 56)])
reel('Prism', '#8783da', '#a9fff0', '#ffffff', '#ffd76b', '#ffc4ef', lambda: [lathe([(0.05, -0.05), (0.32, -0.02), (0.36, 0), (0.32, 0.02), (0.05, 0.05)], '#c9fff6', (-0.3, 0, 0), (0, math.pi/2, 0), 8, angle=12)]+ringof(6, lambda a, i: lathe([(0, -0.1), (0.07, 0), (0, 0.16)], ('#aef7ff', '#ffc4ef', '#ffe59a')[i % 3], (-0.26, math.sin(a)*0.42, math.cos(a)*0.42), (-a, 0, 0), 4, angle=10)))
reel('Tidecrown', '#ffd35e', '#0f5a6b', '#7ff0e2', '#ffd35e', '#fff1bf', lambda: ringof(7, lambda a, i: blade([V(-0.22, math.sin(a)*0.32, math.cos(a)*0.32), V(-0.28, math.sin(a)*0.46, math.cos(a)*0.46), V(-0.2, math.sin(a+0.18)*0.58, math.cos(a+0.18)*0.58)], [0.1, 0.08, 0.0], (1, 0, 0), '#ffe9a8', None, 0.04, 6))+[ball((-0.27, 0, 0), 0.13, '#5fe0d2', None, 12, 8)])
@reg('Lure')
def lure(n):
    ps = [loft([(0, -0.5, 0), (0, -0.36, 0), (0, -0.1, 0), (0, 0.2, 0), (0, 0.42, 0)], [0.05, 0.19, 0.25, 0.15, 0.05], lambda p, *a: mix('#fff6d8', '#ff6f52', sm((p[1]+0.12)/0.1)), None, 14, 14), torus(0.24, 0.035, '#ffd35e', (0, -0.1, 0), (math.pi/2, 0, 0), 16, 6)]
    for i in range(3): a = TAU*i/3; ps.append(blade([V(math.cos(a)*0.1, 0.22, math.sin(a)*0.1), V(math.cos(a)*0.3, 0.42, math.sin(a)*0.3), V(math.cos(a)*0.34, 0.68, math.sin(a)*0.34)], [0.1, 0.12, 0.0], (-math.sin(a), 0, math.cos(a)), '#8df2e6', None, 0.03, 6))
    return M(n, ps)
@reg('Bait_Crumb')
def b1(n): return M(n, lit(rock((0.9, 0.8, 0.6), '#e2b06a', 2, 2, 0.1), rock((0.4, 0.4, 0.32), '#c98d47', 5, 1, 0.1, (0.5, -0.3, -0.12)), rock((0.3, 0.3, 0.25), '#f0cb8c', 7, 1, 0.1, (-0.42, -0.4, -0.15))))
@reg('Bait_Pebble')
def b2(n): return M(n, lit(rock((1.0, 0.85, 0.6), '#7fb4d6', 3, 2, 0.05)), torus(0.36, 0.03, '#e8fbff', (0, -0.06, 0.06), (0.4, 0.2, 0), 20, 5))
@reg('Bait_Glowgrub')
def b3(n): return M(n, [ball((0.0, -0.45+0.24*i, 0.06*math.sin(i*1.4)), (0.24-0.02*abs(i-1.5), 0.17, 0.22-0.02*abs(i-1.5)), mix('#b6f27a', '#fff7a0', i/4), None, 12, 8) for i in range(5)], [ball((s*0.1, -0.6, 0.08), 0.05, '#23304a', None, 8, 6) for s in (1, -1)])
@reg('Bait_Stardrop')
def b4(n): return M(n, [lathe([(0.0, -0.5), (0.2, -0.36), (0.34, -0.08), (0.22, 0.24), (0.0, 0.62)], grad('#8a7bff', '#fff3c4', -0.4, 0.5), seg=10, angle=20)], ringof(5, lambda a, i: blade([V(math.cos(a)*0.25, math.sin(a)*0.25, -0.05), V(math.cos(a)*0.5, math.sin(a)*0.5, 0.0), V(math.cos(a)*0.75, math.sin(a)*0.75, 0.1)], [0.14, 0.09, 0.0], (0, 0, 1), '#ffe08a', None, 0.05, 6)))
# effect meshes are white: the game tints them
W1 = '#ffffff'
@reg('FxRing')
def f1(n): return M(n, torus(0.94, 0.06, W1, seg=40, sec=5, sq=(1, 0.5)))
@reg('FxCrown')
def f2(n):
    VV, F = [], []; k = 36
    for i in range(k):
        a = TAU*i/k; h = (1.0 if i % 4 == 0 else 0.55 if i % 2 == 0 else 0.38)*(1+0.12*math.sin(i*2.3))
        for r, z in ((0.62, 0), (0.7, 0.28), (0.82, h*0.72), (1.0 if i % 4 == 0 else 0.92, h), (0.76, h*0.7), (0.6, 0.22), (0.5, 0)): VV.append((r*math.cos(a), r*math.sin(a), z))
    for i in range(k):
        for j in range(6): F.append((i*7+j, ((i+1) % k)*7+j, ((i+1) % k)*7+j+1, i*7+j+1))
    p = Part(VV, F, np.ones((len(VV), 3)), angle=70); p.fix = True; return M(n, p)
@reg('FxSplit')
def f2b(n):  # the crown of a breach, open on one side (-Y) so the face stays clear
    VV, F = [], []; k = 40; A0, A1 = -0.5*math.pi+0.95, 1.5*math.pi-0.95; row = 7
    for i in range(k+1):
        u = i/k; a = A0+(A1-A0)*u; edge = math.sin(math.pi*u)**0.45; h = max(0.03, edge*((1.0 if i % 5 == 0 else 0.6 if i % 5 in (2, 3) else 0.42)+0.16*math.sin(i*1.9))); lean = 0.24*math.sin(i*0.9)
        for r, z in ((0.6, 0), (0.68, h*0.3), (0.84, h*0.7), (1.02+0.05*lean, h), (0.8, h*0.68), (0.6, h*0.26), (0.5, 0)): aa = a+lean*z*0.4; VV.append((r*math.cos(aa), r*math.sin(aa), z))
    for i in range(k):
        for j in range(row-1): F.append((i*row+j, (i+1)*row+j, (i+1)*row+j+1, i*row+j+1))
    p = Part(VV, F, np.ones((len(VV), 3)), angle=70); p.fix = True; return M(n, p)
@reg('FxDrop')
def f2c(n): return M(n, lathe([(0, -0.5), (0.3, -0.4), (0.46, -0.16), (0.42, 0.08), (0.22, 0.32), (0.0, 0.62)], W1, rot=(math.pi/2, 0, 0), seg=8))
@reg('FxStar')
def f2d(n):
    P = [(math.cos(TAU*i/10+math.pi/2)*(1 if i % 2 == 0 else 0.52), 0, math.sin(TAU*i/10+math.pi/2)*(1 if i % 2 == 0 else 0.52)) for i in range(10)]; VV = [(0, -0.42, 0), (0, 0.42, 0)]+P
    return M(n, Part(VV, [q for i in range(10) for q in ((0, 2+(i+1) % 10, 2+i), (1, 2+i, 2+(i+1) % 10))], np.ones((12, 3)), angle=80))
@reg('FxCradle')
def f2e(n):  # a crescent bowl of water: thick keel, thin curling lips fore and aft, unit length 2
    k, row = 30, 12; VV, F = [], []
    for i in range(k+1):
        y = -1+2*i/k; w = max(0.012, 0.5*(1-abs(y)**2.6)**0.62); rise = 0.42*abs(y)**2.4; d = 0.3*(1-abs(y)**2)**0.8+0.012
        for j in range(row): a = TAU*j/row; c, q = math.cos(a), math.sin(a); VV.append((w*c*(1+0.05*math.sin(i*1.1+j)), y*(1+0.03*q), rise+(0.05*q*(1+0.5*math.sin(i*0.9)) if q > 0 else d*q)))
    for i in range(k):
        for j in range(row): F.append((i*row+j, (i+1)*row+j, (i+1)*row+(j+1) % row, i*row+(j+1) % row))
    F += [tuple(range(row)), tuple(k*row+j for j in reversed(range(row)))]; p = Part(VV, F, np.ones((len(VV), 3)), angle=80); return M(n, p)
@reg('FxLip')
def f2f(n):  # the bright rim that runs along the crescent
    ps = []
    for s in (1, -1): ps.append(loft([(s*max(0.02, 0.5*(1-abs(y)**2.6)**0.62), y, 0.42*abs(y)**2.4+0.03+0.02*math.sin(y*9+s)) for y in np.linspace(-0.99, 0.99, 34)], [0.012, 0.03, 0.036, 0.03, 0.012], W1, None, 6, 34))
    return M(n, ps)
@reg('FxWake')
def f3(n): return M(n, [blade([(0, -1, 0), (s*0.35, -0.2, 0), (s*0.75, 0.5, 0), (s*1.0, 1.0, 0)], [0.03, 0.09, 0.07, 0.0], (0, 0, 1), W1, None, 0.03, 12, 3) for s in (1, -1)])
@reg('FxShadow')
def f4(n):
    def w(y): return max(0.02, 0.5*max(0, 1-((y+0.2)/0.8)**2)**0.5, 0.95*math.exp(-((y+0.12-0.0)/0.13)**2)*(y > -0.4), 0.5*math.exp(-((y-0.92)/0.12)**2), 0.09)
    ys = np.linspace(-1, 1, 21); VV = [(0, 0, 0)]+[(w(y)*(0.1 if i == 0 else 1), y, 0) for i, y in enumerate(ys)]+[(-w(y)*(0.1 if i == 0 else 1), y, 0) for i, y in reversed(list(enumerate(ys)))]; k = len(VV)-1
    F = [(0, 1+i, 1+(i+1) % k) for i in range(k)]; base = len(VV); VV2 = VV+[(x, y, -0.02) for x, y, z in VV]; F += [(base, base+1+(i+1) % k, base+1+i) for i in range(k)]
    return M(n, Part(VV2, F, np.ones((len(VV2), 3))))
@reg('FxPetal')
def f5(n): return M(n, blade([(0, -0.34, 0), (0, -0.05, 0.08), (0, 0.32, -0.02)], [0.06, 0.24, 0.05], (0, 0, 1), W1, None, 0.03, 7, 4))
@reg('FxHalo')
def f6(n): return M(n, torus(0.92, 0.08, W1, seg=32, sec=7), ringof(8, lambda a, i: blade([V(math.cos(a)*0.98, math.sin(a)*0.98, 0), V(math.cos(a)*1.14, math.sin(a)*1.14, 0), V(math.cos(a)*1.34, math.sin(a)*1.34, 0)], [0.07, 0.06, 0.0], (0, 0, 1), W1, None, 0.03, 5, 3)))
@reg('Gate')
def f7(n):
    def pt(a, r, y=0): return V(math.cos(a)*r, y, math.sin(a)*r)
    ps = [loft([pt(TAU*i/72, 0.95+0.035*math.cos(i*TAU/72*9+ph), 0.035*math.sin(i*TAU/72*9+ph)) for i in range(73)], [0.026, 0.026], W1, None, 6, 73, up=(0, 1, 0), closed=False) for ph in (0, math.pi)]
    ps += ringof(9, lambda a, i: blade([pt(a, 0.98), pt(a+0.07, 1.1), pt(a+0.2, 1.2)], [0.02, 0.05, 0.0], (0, 1, 0), W1, None, 0.02, 6, 3)); return M(n, ps)
# harbor ------------------------------------------------------------------------------------------------
WOOD, WOOD2, DARKW, ROPE, STONE = '#b0794c', '#c99462', '#7c4f36', '#ead7ae', '#a7a29b'
def plank(size, at, rot=(0, 0, 0), c=WOOD, bev=0.07, seed=0): return shade(box(size, c, bev, at, rot, jitter=0.03, seed=seed), 0.12, 0.25)
@reg('Post')
def h1(n): return M(n, lit(cyl(0.78, 0.66, 16.2, lambda p: mix('#5f7f62', WOOD, sm((p[2]-6.5)/2.5)), seg=9, bevel=0.12)), [torus(0.74, 0.11, ROPE, (0, 0, z), (0.06*k, 0.05, 0), 14, 6) for k, z in enumerate((13.2, 13.42, 13.64))], lit(lathe([(0.72, 16.1), (0.8, 16.2), (0.74, 16.42), (0.2, 16.6)], '#4aa7a0', seg=9)))
@reg('Lamp')
def h2(n):
    ps = [cyl(0.12, 0.1, 1.3, DARKW, (0, 0, 0), seg=8), loft([(0, 0, 1.2), (0, -0.45, 1.75), (0, -0.95, 1.7)], [0.09, 0.07, 0.06], DARKW, None, 7, 10), lathe([(0.1, 1.55), (0.42, 1.28), (0.36, 1.2)], '#c9553f', (0, -0.98, 0), seg=8), lathe([(0.36, 0.42), (0.3, 0.32), (0.1, 0.28)][::-1], '#c9553f', (0, -0.98, 0), seg=8), ball((0, -0.98, 0.8), (0.29, 0.29, 0.4), '#ffe39a', layer='glow', seg=10, rings=8)]
    return M(n, ps+ringof(4, lambda a, i: cyl(0.035, 0.035, 0.85, DARKW, (math.cos(a+0.78)*0.32, -0.98+math.sin(a+0.78)*0.32, 0.38), seg=5)))
@reg('Rope')
def h3(n): return M(n, loft([(0, y, -0.75*(1-(y/4.8)**2)) for y in np.linspace(-4.8, 4.8, 9)], [0.12, 0.12], lambda p, u, a: mix(ROPE, '#c9ae7c', 0.5+0.5*math.sin(u*150+a)), None, 6, 26))
@reg('Crates')
def h4(n):
    def crate(at, s, r, c): 
        q = [plank((s, s, s*0.94), V(at)+V(0, 0, s*0.47), (0, 0, r), c, 0.08)]; 
        for z in (0.12, 0.82): q.append(plank((s*1.05, s*1.05, s*0.13), V(at)+V(0, 0, s*z), (0, 0, r), DARKW, 0.04))
        return q
    return M(n, crate((0, 0, 0), 2.0, 0.1, WOOD2), crate((2.0, 0.4, 0), 1.5, 0.5, WOOD), crate((0.3, 0.1, 1.95), 1.4, 0.75, WOOD), torus(0.55, 0.14, ROPE, (2.0, 0.4, 1.55), seg=16, sec=6), torus(0.42, 0.14, ROPE, (2.05, 0.42, 1.76), seg=14, sec=6))
@reg('Bucket')
def h5(n): return M(n, lit(lathe([(0.55, 0), (0.62, 0.05), (0.82, 1.45), (0.86, 1.5), (0.74, 1.5), (0.6, 0.9), (0.02, 0.85)], '#3aa99f', seg=14, cap=False)), torus(0.8, 0.05, '#e9f2ea', (0, 0, 1.1), seg=16, sec=5), torus(0.78, 0.04, '#e9f2ea', (0, 0, 1.5), (math.pi/2, 0, 0.5), 16, 5, arc=0.5), [loft([(0.1*i-0.2, 0.15*(-1)**i, 0.85), (0.2*i-0.4, 0.22*(-1)**i, 1.7), (0.24*i-0.48, 0.36*(-1)**i, 1.95)], [(0.12, 0.2, 0.2), (0.08, 0.14, 0.14), (0.05, 0.3, 0.3)], ('#ff8a6b', '#8fb7d9', '#ffd35e')[i % 3], None, 8, 8) for i in range(4)])
@reg('Buoy')
def h6(n): return M(n, lit(lathe([(0.3, -1.4), (1.15, -0.5), (1.25, 0.1), (1.09, 0.44), (1.07, 0.47), (0.61, 1.43), (0.6, 1.47), (0.4, 1.9), (0.28, 2.3)], lambda p: rgb('#fff4e2') if 0.45 < p[2] < 1.45 else rgb('#ff6f52'), seg=14)), torus(1.24, 0.14, ROPE, (0, 0, 0.12), seg=20, sec=6), ball((0, 0, 2.6), 0.3, '#fff0b0', layer='glow', seg=10, rings=7), ringof(3, lambda a, i: loft([V(math.cos(a)*0.3, math.sin(a)*0.3, 2.2), V(math.cos(a)*0.42, math.sin(a)*0.42, 2.6), V(0, 0, 3.05)], [0.04, 0.04, 0.04], DARKW, None, 5, 7)))
def hut(n, roof, roof2, deco):  # open front faces -Y; 16 wide, 10 deep, wall top 9
    ps = []; rng = np.random.RandomState(len(n))
    for x in (-7.2, 7.2):
        for y in (-4.3, 4.3): ps.append(plank((0.9, 0.9, 10), (x, y, 5), (0.02*rng.randn(), 0.03*rng.randn(), 0), DARKW, 0.14))
    for i in range(7): ps.append(plank((2.1, 0.4, 8.6+0.5*rng.rand()), (-6.3+2.1*i, 4.3, 4.5), c=(WOOD, WOOD2, '#bd875a')[i % 3], seed=i))
    for s in (-1, 1):
        for i in range(4): ps.append(plank((0.4, 2.1, 5.2+0.4*rng.rand()), (s*7.2, 3.2-2.1*i, 2.8), c=(WOOD2, WOOD)[i % 2], seed=i+9))
    ps += [plank((15, 1.7, 0.45), (0, -4.6, 3.6), c=WOOD2, bev=0.14), plank((14.2, 0.35, 3.3), (0, -4.0, 1.75), c=WOOD)]
    for row in range(5):  # scalloped roof shingles
        t = row/4; y = -6.6+6.2*t; z = 9.3+3.7*t
        for i in range(8): ps.append(shade(box((2.22, 2.0, 0.36), roof if (i+row) % 3 else roof2, 0.16, (-7.8+2.23*i+(0.35 if row % 2 else -0.35), y, z), (0.54, 0, 0.03*rng.randn())), 0.1, 0.2))
    ps += [plank((17.4, 7.2, 0.4), (0, 2.9, 11.1), (-0.52, 0, 0), roof2, 0.12), plank((17.8, 0.8, 0.8), (0, -0.2, 13.05), c=DARKW, bev=0.2)]
    ps += [plank((12.6, 0.5, 2.9), (0, -5.25, 12.2), c='#6b4a86' if 'Bait' not in n else '#1f6f73', bev=0.22), plank((0.3, 1.6, 0.3), (-5.2, -4.6, 11.4), (0.6, 0, 0), DARKW), plank((0.3, 1.6, 0.3), (5.2, -4.6, 11.4), (0.6, 0, 0), DARKW)]
    return M(n, ps, deco())
@reg('HutRod')
def h7(n):
    def deco():
        ps = []
        for i, c in enumerate(('#c79a68', '#d77f45', '#7fae5c', '#7fd0f0', '#d8d2ff', '#5fe0d2')): x = -5.4+2.15*i; ps += [loft([(x, 3.85, 1.2), (x+0.1, 3.7, 4.4), (x+0.24, 3.5, 8.8)], [0.14, 0.1, 0.05], c, None, 7, 10), torus(0.34, 0.1, '#ffd35e', (x, 3.55, 2.6), (0, math.pi/2, 0), 12, 5)]
        ps += [torus(0.6, 0.16, ROPE, (5.2, -4.6, 4.0), seg=16, sec=6), lathe([(0.45, 0), (0.6, 0.1), (0.5, 0.9), (0.3, 1.0)], '#ff6f52', (-5.2, -4.6, 3.85), seg=12)]
        return ps+[loft([(-1.2, -4.7, 4.1), (0, -4.7, 4.35), (1.5, -4.7, 4.1)], [0.1, 0.16, 0.05], '#d77f45', None, 8, 8)]
    return hut(n, '#e0634a', '#c74f3d', deco)
@reg('HutBait')
def h8(n):
    def deco():
        ps = []
        for i, c in enumerate(('#e2b06a', '#7fb4d6', '#b6f27a', '#a99bff')): x = -4.8+3.2*i; ps += [lathe([(0.5, 0), (0.66, 0.1), (0.66, 1.0), (0.45, 1.25), (0.45, 1.45)], c, (x, -4.6, 3.83), seg=12), lathe([(0.52, 0), (0.52, 0.22)], DARKW, (x, -4.6, 5.25), seg=10)]
        for r in range(2):
            ps.append(plank((13, 1.0, 0.25), (0, 3.6, 5.2+2.1*r)))
            for i in range(6): ps.append(lathe([(0.3, 0), (0.42, 0.1), (0.36, 0.8), (0.2, 0.95)], ('#ffcf5a', '#ff9db0', '#8fe0c4', '#c9b6ff')[(i+r) % 4], (-5+2*i, 3.5, 5.33+2.1*r), seg=9))
        return ps
    return hut(n, '#2fa79b', '#238a84', deco)
@reg('Dummy')
def h9(n):  # training target: painted float on a spring post
    ps = lit(lathe([(2.0, 0), (2.1, 0.12), (1.9, 0.4), (0.5, 0.5)], STONE, seg=12))+[loft([V(0.22*math.cos(t*TAU*5), 0.22*math.sin(t*TAU*5), 0.4+2.2*t) for t in np.linspace(0, 1, 50)], [0.09, 0.09], '#4b5a66', None, 6, 50)]
    for r, c, y in ((1.75, '#fff4e2', 0), (1.3, '#ff6f52', -0.08), (0.85, '#fff4e2', -0.16), (0.42, '#ffcf5a', -0.24)): ps.append(lathe([(r*0.94, -0.2), (r, -0.1), (r, 0.1), (r*0.94, 0.2)], c, (0, y, 4.3), (math.pi/2, 0, 0), 24))
    return M(n, ps, plank((0.4, 0.4, 7), (-3.4, 0.4, 3.5), c=DARKW), plank((0.4, 0.4, 7), (3.4, 0.4, 3.5), c=DARKW), plank((9.4, 0.35, 2.7), (0, 0.3, 7.2), c='#b8791f', bev=0.2))
@reg('BookStand')
def h10(n):
    ps = [plank((0.9, 0.9, 3), (0, 0.4, 1.5), c=DARKW), plank((3.2, 0.3, 2.2), (0, 0, 3.4), (-0.7, 0, 0), WOOD2)]
    for s in (-1, 1): ps += [shade(box((1.45, 0.24, 1.9), '#fff8e6', 0.06, (s*0.72, -0.22, 3.55), (-0.7, 0, s*0.12))), loft([(s*0.4, -0.55, 3.75), (s*0.8, -0.56, 3.9), (s*1.1, -0.5, 3.72)], [0.05, 0.12, 0.03], '#5d66c4', None, 6, 7)]
    return M(n, ps, plank((3.3, 0.16, 2.1), (0, -0.05, 3.46), (-0.7, 0, 0), '#8a5fc0'), plank((0.4, 0.4, 7), (-3.4, 0.4, 3.5), c=DARKW), plank((0.4, 0.4, 7), (3.4, 0.4, 3.5), c=DARKW), plank((9.4, 0.35, 2.7), (0, 0.3, 7.2), c='#6d4a9c', bev=0.2))
@reg('DrillPool')
def h11(n): return M(n, lit(*[rock((1.7, 1.5, 1.2), STONE if i % 3 else '#bdb8b0', i, 1, 0.2, (math.cos(TAU*i/15)*4.6, math.sin(TAU*i/15)*4.6, 0.25), (0, 0, i)) for i in range(15)]), lathe([(0.1, 0.24), (4.5, 0.24), (4.5, 0.1)], '#59d3d6', seg=24, cap=False), [lathe([(0.4, 0), (0.55, 0.1), (0.3, 0.5), (0.1, 0.6)], c, (x, y, 0.2), seg=10) for x, y, c in ((-2, 1, '#ff6f52'), (1.5, -1.6, '#ffcf5a'), (1.8, 1.9, '#fff4e2'))])
@reg('PoolRocks')
def h12(n): return M(n, lit(*[rock(s, c, i+3, 2, 0.2, p, (0, 0, i)) for i, (s, c, p) in enumerate((((5.5, 4.6, 4.2), '#b6aea4', (0, 0, 1)), ((3.6, 3.2, 2.8), '#a29a92', (3.6, 1.2, 0.5)), ((2.6, 2.6, 1.8), '#c4bcb0', (-3.2, 1.8, 0.4)), ((4.8, 3.6, 1.0), '#cfc7ba', (1.2, -2.6, 1.5))))]), [ball((x, y, z), (0.9, 0.8, 0.35), '#7fb35e', None, 10, 6) for x, y, z in ((-0.4, 0.2, 3.0), (3.5, 1.3, 1.85))])
@reg('Perch')
def h13(n): return M(n, loft([(-3.6, 0, 0), (-1.5, 0.3, 1.0), (1.0, 0, 1.6), (3.4, -0.6, 2.8)], [0.75, 0.7, 0.55, 0.3], lambda p, u, a: mix(DARKW, WOOD, 0.5+0.5*math.sin(a*3+u*9)), None, 10, 18), loft([(0.8, 0, 1.6), (1.4, 0.9, 2.4), (1.6, 1.9, 3.5)], [0.36, 0.28, 0.14], WOOD, None, 8, 9), [puff((1.7, 1.5, 0.9), '#7fb35e', 3, 1, (-1.4, 0.3, 1.7)), puff((1.0, 1.0, 1.0), '#8fc46b', 4, 1, (1.6, 1.9, 3.6))])
@reg('Lilies')
def h14(n):
    def pad(x, y, r, a): VV = [(x, y, 0.08)]+[(x+math.cos(a+0.25+t*(TAU-0.5))*r, y+math.sin(a+0.25+t*(TAU-0.5))*r, 0.12+0.1*(1 if i % 2 else 0)) for i, t in enumerate(np.linspace(0, 1, 15))]; k = len(VV); F = [(0, i, i+1) for i in range(1, k-1)]; return Part(VV+[(v[0], v[1], v[2]-0.07) for v in VV], F+[tuple(k+j for j in f[::-1]) for f in F]+[(i, k+i, k+i+1, i+1) for i in range(1, k-1)], [rgb('#a5dc7a')]+[rgb('#4f9f5a')]*(k-1)+[rgb('#3d7f4c')]*k)
    def flower(x, y, c): return ringof(6, lambda a, i: blade([V(x, y, 0.2), V(x+math.cos(a)*0.4, y+math.sin(a)*0.4, 0.35), V(x+math.cos(a)*0.62, y+math.sin(a)*0.62, 0.75)], [0.1, 0.2, 0.0], (math.cos(a), math.sin(a), 1), c, None, 0.05, 5, 3))+[ball((x, y, 0.42), 0.2, '#ffcf5a', None, 8, 5)]
    return M(n, [pad(0, 0, 1.9, 0.5), pad(3.0, 1.0, 1.4, 2), pad(-2.4, 1.9, 1.2, 4), pad(0.6, 2.9, 1.0, 1)], flower(0.4, 0.1, '#ffc1dc'), flower(-2.3, 1.8, '#fff1f7'))
@reg('SignPost')
def h15(n): return M(n, plank((0.7, 0.7, 6.2), (-6.0, 0, 3.1), c=DARKW, bev=0.14), plank((0.7, 0.7, 6.2), (6.0, 0, 3.1), c=DARKW, bev=0.14), plank((13.6, 0.5, 2.3), (0, 0, 5.1), c='#8a5c3c', bev=0.24), [ball((s*6.0, 0, 6.4), 0.42, '#4aa7a0', None, 10, 7) for s in (1, -1)])
@reg('Arch')
def h16(n):
    ps = [plank((1.4, 1.4, 14), (s*9.6, 0, 7), (0, 0.02*s, 0), DARKW, 0.22) for s in (1, -1)]+[loft([(-11, 0, 14.4), (-5, 0, 15.6), (0, 0, 16.0), (5, 0, 15.6), (11, 0, 14.4)], [0.6, 0.62, 0.62, 0.62, 0.6], WOOD, None, 8, 18, power=5), plank((16, 0.5, 3.1), (0, 0.6, 13.2), c='#1f6f73', bev=0.3)]
    ps += [torus(0.95, 0.14, ROPE, (s*9.6, 0, z), seg=14, sec=6) for s in (1, -1) for z in (4, 4.3, 11.2)]
    for i in range(9): x = -8+2*i; ps.append(blade([(x-0.5, 0, 15.1-0.02*x*x), (x, 0, 14.2-0.02*x*x), (x, 0, 13.55-0.02*x*x)] if False else [(x, -0.1, 15.0-0.012*x*x+0.4), (x, -0.12, 14.6-0.012*x*x), (x, -0.1, 14.0-0.012*x*x)], [0.62, 0.42, 0.0], (0, 1, 0), ('#ff6f52', '#ffcf5a', '#fff4e2', '#8fdcff')[i % 4], None, 0.04, 5, 3))
    return M(n, ps)
@reg('GoalBoard')
def h17(n): return M(n, plank((0.5, 0.5, 5.0), (-2.4, 0.1, 2.2), c=DARKW), plank((0.5, 0.5, 5.0), (2.4, 0.1, 2.2), c=DARKW), plank((5.6, 0.36, 3.2), (0, 0, 2.9), c='#27566b', bev=0.2), plank((6.2, 0.6, 0.4), (0, 0, 4.7), c=WOOD2, bev=0.1), loft([(-1.0, -0.2, 5.3), (0, -0.2, 5.15), (0.9, -0.2, 5.3), (1.4, -0.2, 5.65)], [0.05, 0.2, 0.14, 0.05], '#ffcf5a', None, 8, 10))
# harbor instructor: layered waterproofs worn over a plain R15 body. Every piece is centred on the body part that carries it.
COAT, COAT2, OIL, SKIN = '#2f7381', '#235866', '#f0b23a', '#e9b48c'
@reg('NpcHat')
def n1(n):
    brim = lathe([(0.55, 0.42), (0.98, 0.34), (1.28, 0.16), (1.3, 0.1), (0.95, 0.26), (0.5, 0.3)], OIL, (0, 0.12, 0), (-0.16, 0, 0), 24, cap=False)
    crown = lathe([(0.74, 0.3), (0.76, 0.5), (0.68, 0.86), (0.42, 1.08), (0.05, 1.12)], OIL, (0, 0.03, 0), (-0.1, 0, 0), 20)
    beard = [puff((1.2, 0.8, 0.95), '#f4efe6', 3, 2, (0, -0.42, -0.5)), puff((0.75, 0.6, 0.85), '#fffaf0', 5, 2, (0, -0.52, -0.82)), puff((0.6, 0.55, 0.75), '#f4efe6', 8, 1, (0.44, -0.28, -0.3)), puff((0.6, 0.55, 0.75), '#f4efe6', 9, 1, (-0.44, -0.28, -0.3))]
    stache = [loft([(s*0.02, -0.66, -0.16), (s*0.24, -0.7, -0.22), (s*0.46, -0.6, -0.14)], [0.1, 0.13, 0.03], '#fffaf0', None, 8, 8) for s in (1, -1)]
    beard += [puff(z_, '#f4efe6', i_, 2, a_) for i_, (z_, a_) in enumerate((((1.24, 0.6, 0.72), (0, 0.4, -0.12)), ((0.42, 0.8, 0.66), (0.5, 0.18, -0.12)), ((0.42, 0.8, 0.66), (-0.5, 0.18, -0.12)), ((0.9, 0.5, 0.5), (0, 0.42, -0.44))))]
    return M(n, lit(brim, crown), beard, stache, torus(0.77, 0.07, '#c9553f', (0, 0.02, 0.4), (-0.1, 0, 0), 22, 6), ball((0, -0.66, 0.0), (0.13, 0.13, 0.12), '#dd8f6d', None, 10, 7), loft([(0.62, -0.1, 0.72), (0.9, 0.1, 1.15), (0.86, 0.3, 1.5)], [0.05, 0.12, 0.02], '#ff6f52', None, 7, 8))
@reg('NpcCoat')
def n2(n):
    ps = [shade(box((2.26, 1.28, 1.72), COAT, 0.22, (0, 0, 0))), plank((0.3, 0.1, 1.6), (0, -0.67, -0.02), c=COAT2, bev=0.04)]
    ps += [ball((0.0, -0.75, z), 0.09, OIL, None, 8, 6) for z in (-0.5, -0.05, 0.4)]
    ps += [torus(0.68, 0.24, '#e7634a', (0, -0.02, 0.86), (0.08, 0, 0), 20, 8, (1.25, 0.95)), loft([(-0.36, -0.7, 0.8), (-0.44, -0.84, 0.4), (-0.34, -0.8, -0.02)], [0.17, 0.2, 0.12], '#e7634a', None, 8, 8), plank((0.72, 0.16, 0.5), (0.6, -0.68, -0.38), c=COAT2, bev=0.07), plank((0.76, 0.2, 0.16), (0.6, -0.7, -0.12), c='#3f8d9c', bev=0.05)]
    ps += [loft([(1.04, 0.0, 0.9), (0.55, -0.74, 0.42), (-0.35, -0.8, -0.35), (-1.16, -0.42, -0.95)], [0.13, 0.13, 0.13, 0.13], '#8a5c3c', None, 6, 16), loft([(1.04, 0.0, 0.9), (0.55, 0.72, 0.42), (-0.35, 0.76, -0.35), (-1.16, 0.42, -0.95)], [0.13, 0.13, 0.13, 0.13], '#8a5c3c', None, 6, 16)]
    return M(n, ps)
@reg('NpcHem')
def n3(n):
    ps = [shade(lathe([(1.02, 0.34), (1.12, 0.1), (1.3, -0.52), (1.24, -0.62), (0.9, -0.3)], COAT, (0, 0, 0), seg=18, cap=False))]
    for p in ps: p.V[:, 1] *= 0.72
    ps += [plank((0.92, 0.62, 0.86), (1.42, 0.05, -0.32), (0, 0.06, 0), '#a8693f', 0.16), plank((0.98, 0.68, 0.36), (1.42, 0.02, -0.02), (0, 0.06, 0), '#8a5230', 0.12), ball((1.5, -0.36, -0.1), 0.09, OIL, None, 8, 6)]
    ps += [loft([(1.3+0.16*i, -0.12, 0.1), (1.32+0.2*i, -0.2, 0.62+0.12*(i % 2))], [0.05, 0.1], c, None, 7, 5) for i, c in enumerate(('#ff6f52', '#8fdcff', '#ffcf5a'))]
    return M(n, ps)
@reg('NpcSleeve')
def n4(n): return M(n, shade(box((1.14, 1.14, 1.24), COAT, 0.2)))
@reg('NpcCuff')
def n5(n): return M(n, [torus(0.52, 0.17, '#3f8d9c', (0, 0, 0.42), seg=14, sec=6), torus(0.5, 0.14, '#5ba6b2', (0, 0, 0.2), seg=14, sec=6)])
@reg('NpcBoot')
def n6(n): return M(n, [shade(box((1.12, 1.12, 1.1), OIL, 0.18, (0, 0, -0.1))), torus(0.52, 0.17, '#d99527', (0, 0, 0.44), seg=14, sec=6)])
@reg('NpcSole')
def n7(n): return M(n, [shade(box((1.14, 1.32, 0.36), OIL, 0.12, (0, -0.1, 0.04))), plank((1.2, 1.4, 0.14), (0, -0.1, -0.16), c='#5d4632', bev=0.04)])
@reg('Planter')
def h18(n):
    ps = [plank((4.4, 1.7, 1.3), (0, 0, 0.65), c=WOOD, bev=0.14), plank((4.7, 2.0, 0.3), (0, 0, 1.3), c=WOOD2, bev=0.1)]+[puff((0.8, 0.7, 0.7), ('#6fbf6a', '#8fce74', '#5aa866')[i % 3], i, 1, (-1.6+0.8*i, 0.1*(-1)**i, 1.75)) for i in range(5)]
    for x, y, z, c in ((-1.4, -0.3, 2.3, '#ff9db0'), (-0.3, 0.2, 2.45, '#fff4e2'), (0.7, -0.35, 2.3, '#ffcf5a'), (1.6, 0.1, 2.35, '#ff9db0')):
        ps += ringof(5, lambda a, j: blade([V(x, y, z), V(x+math.cos(a)*0.22, y+math.sin(a)*0.22, z+0.12), V(x+math.cos(a)*0.38, y+math.sin(a)*0.38, z+0.05)], [0.08, 0.16, 0.0], (0, 0, 1), c, None, 0.04, 5, 3))+[ball((x, y, z+0.06), 0.11, '#fff0b0', None, 7, 5)]
    return M(n, ps)
@reg('Barrel')
def h19(n): return M(n, lit(lathe([(0.86, 0), (1.06, 0.5), (1.16, 1.25), (1.06, 2.0), (0.86, 2.5), (0.76, 2.42)], lambda p, *a: mix(WOOD, WOOD2, 0.5+0.5*math.sin(8*math.atan2(p[1], p[0]))), seg=16)), [torus(r, 0.07, '#4b5a66', (0, 0, z), seg=18, sec=5) for r, z in ((1.05, 0.45), (1.05, 2.05))])
@reg('Bench')
def h20(n): return M(n, [plank((5.4, 0.62, 0.24), (0, y, 1.7), c=WOOD2, seed=i) for i, y in enumerate((-0.7, 0, 0.7))], [plank((5.4, 0.2, 0.62), (0, 1.16, z), (-0.16, 0, 0), WOOD2) for z in (2.5, 3.25)], [plank((0.4, 2.0, 1.6), (s*2.1, 0, 0.8), c=DARKW) for s in (1, -1)], [plank((0.4, 0.3, 2.3), (s*2.1, 1.3, 2.5), (-0.16, 0, 0), DARKW) for s in (1, -1)])
@reg('Garland')
def h21(n):
    cat = lambda x: 9.0-1.6*(1-(x/9)**2)
    return M(n, cyl(0.24, 0.18, 9.6, DARKW, (-9, 0, 0), seg=8), loft([(x, 0, cat(x)) for x in np.linspace(-9, 9, 19)], [0.05, 0.05], ROPE, None, 5, 19), [lathe([(0.12, 0.2), (0.34, -0.1), (0.3, -0.45), (0.1, -0.6)], '#ffe39a', (x, 0, cat(x)-0.1), seg=10, layer='glow') for x in np.linspace(-7.2, 7.2, 7)])

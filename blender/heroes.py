# The first three animals: Moonwake Fox, River Otter, Lantern Ray. Hand-tuned proportions.
import math, numpy as np
from kit import *
from moves import author, bump, ease, flop, lin, TAU
from mathutils.bvhtree import BVHTree
from mathutils import Vector
class Skin:  # finds the outer surface of unfused body parts, so eyes, dots and patches sit on it
    def __init__(s, parts):
        VV, F = [], []
        for p in parts: b = len(VV); VV += [tuple(v) for v in p.V]; F += [tuple(i+b for i in f) for f in p.F]
        s.t = BVHTree.FromPolygons(VV, F)
    def hit(s, o, d):
        d = Vector(norm(d)); o = Vector(o); h = s.t.ray_cast(o+d*40, -d, 80); return (np.array(h[0]), np.array(h[1])) if h[0] else (np.array(o), np.array(d))
def eyes(m, skin, o, d, r, iris, fur, look=None, lash='#20233f', head='Head', out=0.12, brow=0.3, tilt=0.0, **kw):
    p, n = skin.hit(o, d); look = norm(look if look is not None else n*0.6+norm(d)*0.4+V(0, -0.5, 0)); at = p+norm(d)*r*(out-0.3)
    for ps in eye(at, r, look, iris, head, **kw): m.both(ps)
    b = m.bone('LidL', head, at); m.bone('LidR', head, at*V(-1, 1, 1))
    q = Vector((0, 0, 1)).rotation_difference(Vector(look)); M = np.array(q.to_matrix())
    lid_ = ball((0, 0, 0), (r*1.07, r*1.07, r*0.9), fur, None, 16, 10); lid_.V = lid_.V @ M.T+at-look*r*0.34; lid_.W = [{'LidL': 1.0}]*len(lid_.V); m.both(lid_)
    side = norm(np.cross(look, (0, 0, 1))); up = np.cross(side, look)
    if brow < 1:  # resting upper lid: a slanted cap that turns a round eyeball into an expression
        c = ball((0, 0, 0), (r*1.05, r*1.05, r*0.9), fur, None, 18, 16); L = c.V.copy(); c.V = c.V @ M.T; h = (c.V @ up)/r-tilt*(c.V @ side)/r*(-1 if look[0] > 0 else 1); keep = [f for f in c.F if np.mean([h[i] for i in f]) > brow and np.mean([L[i][2] for i in f]) > -0.3*r]
        c.F = keep; c.C = np.array([mix(lash, fur, sm((q-brow-0.02)/0.16)) for q in h]); used = sorted({i for f in keep for i in f}); mp = {o: i for i, o in enumerate(used)}; q = Part(c.V[used]+at-look*r*0.02, [tuple(mp[i] for i in f) for f in keep], c.C[used]); q.W = [{head: 1.0}]*len(used); m.both(q)
    arc = [at-look*r*0.34+look*r*0.9*math.cos(a*0.75)*1.06+side*r*1.05*math.sin(a)*0.8-up*r*(0.16+0.24*math.cos(a)) for a in np.linspace(-1.1, 1.1, 7)]
    l = loft(arc, [r*0.03, r*0.075, r*0.03], lash, None, 6, 10); l.W = [{'LidL': 1.0}]*len(l.V); m.both(l)
    return [('LidL', look, r*0.36), ('LidR', look*V(-1, 1, 1), r*0.36)]
def dots(m, skin, W, pts, color, layer='glow', flat=0.35):
    for (o, d, r) in pts:
        p, n = skin.hit(o, d); b = ball((0, 0, 0), (r, r, r*flat), color, None, 8, 5, layer=layer); q = Vector((0, 0, 1)).rotation_difference(Vector(n)); b.V = b.V @ np.array(q.to_matrix()).T+p-n*r*0.1; w = W(p) if callable(W) else {W: 1.0}; b.W = [w]*len(b.V); m.add(b)
def pairbones(m, names, parent, pts):
    for i, (n, p) in enumerate(zip(names, pts)):
        m.bone(n, parent if i == 0 else names[i-1], p); m.bone(LR(n), (LR(parent) if parent.endswith('L') and LR(parent) in m.bi else parent) if i == 0 else LR(names[i-1]), V(p)*V(-1, 1, 1))
def ribbon(m, names, parent, pts, widths, normal, C, thick=0.08, wave=0.05, n=12, **kw):
    H = catmull(pts, 60); k = len(names); pairbones(m, names, parent, [H[int(59*i/k)] for i in range(k)])
    b = blade(pts, widths, normal, C, m.chain(names, pts[-1], 0.6), thick, n, 4, wave, **kw); m.both(b); return b

def moonfox():
    m = Model('MoonFox'); m.target = 2900; m.smooth = 6
    NIGHT, BACK, SIDE, BELLY, PALE, MOON, INNER = '#2b2f6e', '#5d66c4', '#8f9bf0', '#fbf3ff', '#cdeeff', '#ffe7a6', '#f2b7d8'
    m.bone('Root', None, (0, 0, 0)); m.bone('Chest', 'Root', (0, -0.75, 0.08)); m.bone('Neck', 'Chest', (0, -1.5, 0.42)); m.bone('Head', 'Neck', (0, -1.95, 0.86)); m.bone('Jaw', 'Head', (0, -2.5, 0.62))
    m.bone('Hip', 'Root', (0, 0.75, 0)); m.bone('Tail1', 'Hip', (0, 1.5, 0)); m.bone('Tail2', 'Tail1', (0, 2.15, 0.06)); m.bone('Tail3', 'Tail2', (0, 2.75, 0.16))
    front = m.chain(['Root', 'Chest', 'Neck'], (0, -2.0, 0.9), 0.55); back = m.chain(['Root', 'Hip', 'Tail1', 'Tail2', 'Tail3'], (0, 3.5, 0.3), 0.55); BW = lambda p: front(p) if p[1] < 0 else back(p)
    body = loft([(0, -1.75, 0.62), (0, -1.25, 0.24), (0, -0.55, 0.02), (0, 0.4, -0.02), (0, 1.3, 0.0), (0, 2.1, 0.06), (0, 2.85, 0.18)], [(0.42, 0.4, 0.42), (0.72, 0.6, 0.72), (0.84, 0.68, 0.8), (0.72, 0.6, 0.64), (0.47, 0.44, 0.4), (0.25, 0.27, 0.23), (0.12, 0.15, 0.12)], SIDE, BW, 20, 26, fuse=True)
    hd = lambda p: {'Head': 1.0}
    skull = ball((0, -2.2, 1.12), (0.98, 0.86, 0.84), SIDE, hd, 22, 14, fuse=True)
    muzzle = loft([(0, -2.55, 0.9), (0, -3.0, 0.82), (0, -3.38, 0.82)], [(0.52, 0.36, 0.34), (0.3, 0.24, 0.2), (0.13, 0.12, 0.1)], BELLY, hd, 16, 10, fuse=True)
    cheeks = [ball((s*0.6, -2.42, 0.78), (0.42, 0.38, 0.34), BELLY, hd, 14, 9, fuse=True) for s in (1, -1)]
    ruff = ball((0, -1.5, 0.28), (0.7, 0.52, 0.72), BELLY, BW, 16, 10, fuse=True)
    m.add(body, skull, muzzle, *cheeks, ruff); skin = Skin([body, skull, muzzle, *cheeks, ruff])
    def paint(p, c):
        x, y, z = p; ax = abs(x)
        if y < -1.85:  # head: pale mask below a clean brow line, dark forehead blaze
            bridge = 0.3-0.24*sm((-2.5-y)/0.75); line = 0.98+0.34*max(0, ax-0.6)-0.3*(1-sm((ax-bridge)/0.09+0.5)); k = sm((z-line)/0.08+0.5); col = mix(BELLY, mix(SIDE, BACK, sm((z-1.3)/0.6)), k)
            star = math.hypot(ax*1.5, (z-1.62)*0.8+(y+2.6)*0.25); return mix(MOON, col, sm((star-0.15)/0.05))
        mid = -0.04+0.09*math.sin(y*5.2)*(1 if y < 1.6 else 0.3)+0.06*y+(0.3 if y < -1.2 else 0); col = mix(BELLY, mix(SIDE, BACK, sm((z-0.12)/0.5)), sm((z-mid)/0.1+0.5))
        return mix(col, NIGHT, sm((y-1.9)/0.8))
    m.paint = paint
    # nose and mouth
    m.add(ball((0, -3.47, 0.89), (0.13, 0.1, 0.1), '#23244a', 'Head', 12, 8)); m.add(loft([(0, -2.62, 0.62), (0, -2.95, 0.6), (0, -3.24, 0.64)], [(0.3, 0.05, 0.12), (0.2, 0.05, 0.1), (0.08, 0.04, 0.05)], BELLY, 'Jaw', 12, 8)); m.add(loft([(0, -2.66, 0.67), (0, -2.95, 0.65), (0, -3.18, 0.67)], [(0.24, 0.03, 0.05), (0.15, 0.03, 0.05), (0.05, 0.02, 0.03)], '#e98bb0', 'Jaw', 10, 6))
    for s in (1,): m.both(loft([(0.03, -3.42, 0.78), (0.16, -3.28, 0.72), (0.34, -3.02, 0.76)], [0.012, 0.03, 0.012], '#3b3c74', 'Head', 6, 9))
    lids = eyes(m, skin, (0, -2.2, 1.14), (0.6, -0.95, 0.1), 0.3, '#ffc84a', BACK, V(0.46, -1, 0.02), out=0.0, pr=0.52, ir=0.84, brow=0.5, tilt=0.2, lash=NIGHT)
    # cheek tufts: three tapered locks per side
    for i, (z, l, a) in enumerate(((0.98, 0.62, 0.32), (0.76, 0.74, 0.02), (0.56, 0.5, -0.32))):
        m.both(blade([(0.62, -2.34, z), (0.62+l*0.62, -2.12, z+a*0.35), (0.62+l, -1.82, z+a*0.8)], [0.2, 0.19, 0.0], (0, -1, 0.2), grad(BELLY, '#dfe0ff', 0.4, 1.2), 'Head', 0.11, 7))
    for i, (x, l) in enumerate(((0.0, 0.6), (0.24, 0.48), (-0.24, 0.48))): m.add(blade([(x, -1.98, 0.5), (x*1.5, -2.06, 0.14), (x*1.9, -1.86, 0.5-l)], [0.19, 0.17, 0.0], (0, -1, 0), BELLY, 'Neck', 0.1, 7))
    # ears: two joints, dark tips, soft inner shell
    pairbones(m, ['Ear1L', 'Ear2L'], 'Head', [(0.52, -2.02, 1.72), (0.86, -1.9, 2.42)]); ew = m.chain(['Ear1L', 'Ear2L'], (1.06, -1.72, 3.0), 0.7)
    epts = [(0.44, -2.06, 1.56), (0.7, -2.0, 2.02), (0.92, -1.9, 2.44), (1.12, -1.7, 2.84)]; m.both(blade(epts, [0.4, 0.5, 0.36, 0.0], (0.18, -1, 0.1), lambda p, u, v: mix(BACK, NIGHT, sm((u-0.55)/0.2)), ew, 0.15, 12)); m.both(blade([V(p)+V(0.0, -0.1, 0.02) for p in epts[:3]]+[(1.04, -1.86, 2.62)], [0.2, 0.29, 0.19, 0.0], (0.18, -1, 0.1), lambda p, u, v: mix(INNER, BELLY, abs(v)*0.5), ew, 0.07, 10))
    # three pairs of ribbon fins; the first frames the face from the front
    fin = lambda lo, hi: (lambda p, u, v: mix(mix(lo, hi, sm(u*1.15)), '#ffffff', 0.35*max(0, 1-abs(abs(v)-0.0)*4)*(u*0.6)))
    ribbon(m, ['FinA1L', 'FinA2L', 'FinA3L'], 'Chest', [(0.62, -0.85, 0.08), (1.4, -1.05, 0.34), (2.15, -0.75, 0.2), (2.9, -0.05, 0.5)], [0.24, 0.42, 0.36, 0.0], (0.1, 0.25, 1), fin(BACK, PALE))
    ribbon(m, ['FinB1L', 'FinB2L', 'FinB3L'], 'Root', [(0.62, 0.35, -0.02), (1.2, 0.55, 0.02), (1.75, 1.05, -0.14), (2.2, 1.85, 0.1)], [0.2, 0.34, 0.28, 0.0], (0.1, 0.1, 1), fin(BACK, PALE))
    ribbon(m, ['FinC1L', 'FinC2L'], 'Hip', [(0.34, 1.25, 0.06), (0.78, 1.55, 0.2), (1.08, 2.05, 0.12), (1.28, 2.6, 0.32)], [0.13, 0.24, 0.18, 0.0], (0.1, 0.1, 1), fin(BACK, PALE), n=10)
    # crescent moon tail, tips up
    m.add(blade([(0, 4.05, 1.72), (0, 3.38, 1.28), (0, 2.98, 0.62), (0, 2.94, 0.02), (0, 3.22, -0.62), (0, 3.78, -1.08)], [0.0, 0.34, 0.5, 0.48, 0.3, 0.0], (1, 0, 0), lambda p, u, v: mix(NIGHT, MOON, sm((math.hypot(p[1]-2.72, p[2]-0.2)-0.2)/0.3)), 'Tail3', 0.17, 18, 5))
    # luminous freckles along flank and brow, laid out like a small constellation
    pts = []
    for (y, z, r) in ((-1.05, 0.42, 0.07), (-0.62, 0.26, 0.1), (-0.2, 0.44, 0.06), (0.22, 0.24, 0.085), (0.68, 0.38, 0.055), (1.08, 0.2, 0.07), (1.55, 0.24, 0.05), (2.0, 0.2, 0.045)): pts += [((0, y, z*0.5), (1, 0, z), r), ((0, y, z*0.5), (-1, 0, z), r)]
    dots(m, skin, BW, pts, '#c9fbff'); dots(m, skin, 'Head', [((0, -2.2, 1.0), (s*x, -1, z), r) for s in (1, -1) for (x, z, r) in ((0.98, -0.2, 0.045), (1.2, -0.05, 0.035), (0.9, -0.36, 0.03))], '#c9fbff')
    S = 1; F = lambda n, k, ax, a, ph, **kw: [dict(chain=[f'Fin{n}{i+1}{s}' for i in range(k)], axis=(0, sgn, 0) if ax == 'y' else ax, amp=a, phase=ph, **kw) for s, sgn in (('L', -1), ('R', 1))]
    def sig(P, t, u, ear, blink):  # head shake; the wet ears keep going after the head stops
        sh = bump(t, 0.35, 1.25, 0.2)*math.sin(TAU*3.4*t); P.z('Head', 20*sh); P.z('Neck', 9*sh); P.y('Head', 12*sh); P.x('Neck', 9*bump(t, 0.1, 1.4, 0.2)-9*bump(t, 1.5, 2.6, 0.3))
        for b, s in (('Ear1L', 1), ('Ear2L', 1), ('Ear1R', -1), ('Ear2R', -1)):
            d = 0.1 if '2' in b else 0.04; k = bump(t-d, 0.35, 1.3, 0.2)*math.sin(TAU*3.4*(t-d-0.06))+1.1*flop(t-1.28-d, 2.7, 3.2); P.y(b, 26*k*(1.3 if '2' in b else 1)); P.x(b, 18*bump(t-d, 0.2, 1.5, 0.3))
        for (b, d, dist) in lids: P.mv(b, tuple(np.array(d)*dist*max(bump(t, 0.25, 1.35, 0.15), bump(t, 2.2, 2.45, 0.5))))
    author(m, dict(spine=[('Chest', 0.5), ('Root', 0.0), ('Hip', 0.8), ('Tail1', 1.2), ('Tail2', 1.5), ('Tail3', 1.9)], amp=9, wave=0.8, beat=1.5, axis='v', tail=['Tail1', 'Tail2', 'Tail3'], jaw='Jaw', lids=lids,
        fins=F('A', 3, 'y', 17, 0, bias=3)+F('B', 3, 'y', 17, -0.17, bias=2)+F('C', 2, 'y', 17, -0.34), ears=[dict(chain=['Ear1L', 'Ear2L'], side=-1), dict(chain=['Ear1R', 'Ear2R'], side=1)], signature=(3.0, sig)))
    return m

def limb(m, names, parent, pts, radii, C, seg=12, n=12, **kw):
    pairbones(m, names, parent, pts[:len(names)]); p = loft(pts, radii, C, m.chain(names, pts[-1], 0.55), seg, n, **kw); m.both(p); return p
def toes(m, bone, at, r, color, web=None, fwd=(0, -1, 0), spread=0.55, n=4, long=1.4):
    f = norm(fwd); side = norm(np.cross(f, (0, 0, 1)))
    ends = []
    for i in range(n):
        a = (i-(n-1)/2)/(max(1, n-1))*2*spread; d = f*math.cos(a)+side*math.sin(a); ends.append(V(at)+d*r*long); m.both(loft([V(at)+d*r*0.3, V(at)+d*r*long*0.8, V(at)+d*r*long], [r*0.3, r*0.3, r*0.16], color, bone, 6, 4))
    if web:
        for a, b in zip(ends, ends[1:]): m.both(blade([V(at)+f*r*0.3, (a+b)/2*0.5+V(at)*0.5, (a+b)/2-f*r*0.12], [r*0.15, r*0.22, r*0.2], np.cross(b-a, f), web, bone, 0.03, 5, 3))
def otter():
    m = Model('RiverOtter'); m.target = 3000
    DARK, FUR, WARM, CREAM = '#5a3423', '#a9663c', '#cf8a52', '#ffe9c9'
    m.bone('Root', None, (0, 0, 0)); m.bone('Chest', 'Root', (0, -0.55, 0.06)); m.bone('Neck', 'Chest', (0, -1.05, 0.26)); m.bone('Head', 'Neck', (0, -1.35, 0.5)); m.bone('Jaw', 'Head', (0, -1.75, 0.38)); m.bone('Hip', 'Root', (0, 0.5, 0)); m.bone('Tail1', 'Hip', (0, 1.05, -0.02)); m.bone('Tail2', 'Tail1', (0, 1.6, -0.02)); m.bone('Tail3', 'Tail2', (0, 2.1, 0))
    front = m.chain(['Root', 'Chest', 'Neck'], (0, -1.5, 0.55), 0.6); back = m.chain(['Root', 'Hip', 'Tail1', 'Tail2', 'Tail3'], (0, 2.6, 0), 0.6); BW = lambda p: front(p) if p[1] < 0 else back(p)
    body = loft([(0, -1.3, 0.42), (0, -0.85, 0.14), (0, -0.2, 0.0), (0, 0.5, 0.0), (0, 1.05, -0.02), (0, 1.7, -0.02), (0, 2.45, 0.02)], [(0.42, 0.36, 0.42), (0.56, 0.46, 0.52), (0.62, 0.5, 0.56), (0.62, 0.48, 0.52), (0.4, 0.34, 0.32), (0.26, 0.2, 0.19), (0.1, 0.07, 0.07)], FUR, BW, 18, 24, fuse=True)
    skull = ball((0, -1.6, 0.66), (0.7, 0.62, 0.56), FUR, 'Head', 20, 12, fuse=True); muz = ball((0, -2.08, 0.52), (0.4, 0.28, 0.25), CREAM, 'Head', 16, 10, fuse=True); pads = [ball((s*0.17, -2.2, 0.48), (0.21, 0.16, 0.17), CREAM, 'Head', 12, 8, fuse=True) for s in (1, -1)]; hips = [ball((s*0.34, 0.55, -0.12), (0.3, 0.42, 0.34), FUR, 'Hip', 12, 8, fuse=True) for s in (1, -1)]
    parts = [body, skull, muz, *pads, *hips]; m.add(*parts); skin = Skin(parts)
    def paint(p, c):
        x, y, z = p; ax = abs(x)
        if y < -1.2: line = 0.62-0.1*ax+0.1*sm((-1.9-y)/0.3); return mix(CREAM, mix(WARM, FUR, sm((z-0.85)/0.35)), sm((z-line)/0.07+0.5))
        col = mix(CREAM, mix(WARM, FUR, sm((z+0.02)/0.4)), sm((z-(-0.16+0.05*y))/0.1+0.5)); return mix(col, DARK, sm((y-1.5)/0.9)*0.85)
    m.paint = paint
    m.add(ball((0, -2.36, 0.64), (0.14, 0.09, 0.095), '#2b1a18', 'Head', 12, 8)); m.add(loft([(0, -1.95, 0.33), (0, -2.1, 0.31), (0, -2.26, 0.35)], [(0.22, 0.04, 0.09), (0.16, 0.04, 0.08), (0.06, 0.03, 0.04)], CREAM, 'Jaw', 10, 7)); m.add(ball((0, -2.12, 0.36), (0.11, 0.13, 0.04), '#ee8a8f', 'Jaw', 10, 6))
    m.both(loft([(0.0, -2.36, 0.48), (0.1, -2.33, 0.39), (0.24, -2.22, 0.4)], [0.01, 0.022, 0.01], '#5a3423', 'Head', 6, 8))
    for i, z in enumerate((0.0, 0.06, -0.06)): m.both(loft([(0.24, -2.26, 0.5+z), (0.52, -2.24, 0.53+z*2.2), (0.8, -2.08, 0.52+z*3.6)], [0.014, 0.012, 0.004], '#fff7ea', 'Head', 5, 6))
    lids = eyes(m, skin, (0, -1.6, 0.68), (0.62, -1, 0.17), 0.19, '#6d3b1c', FUR, V(0.42, -1, 0.08), out=0.08, pr=0.62, ir=0.9, brow=0.62, lash=DARK)
    pairbones(m, ['EarL'], 'Head', [(0.5, -1.42, 1.0)]); m.both(ball((0.55, -1.42, 1.04), (0.19, 0.1, 0.18), FUR, 'EarL', 12, 8)); m.both(ball((0.56, -1.49, 1.04), (0.11, 0.06, 0.11), '#e7a08a', 'EarL', 10, 6))
    limb(m, ['ArmA1L', 'ArmA2L', 'ArmA3L'], 'Chest', [(0.42, -0.72, -0.1), (0.62, -0.92, -0.42), (0.56, -1.26, -0.6), (0.5, -1.4, -0.62)], [0.23, 0.19, 0.15, 0.14], grad(DARK, FUR, -0.6, -0.15)); toes(m, 'ArmA3L', (0.5, -1.36, -0.62), 0.17, DARK, '#7d4a34')
    limb(m, ['LegB1L', 'LegB2L', 'LegB3L'], 'Hip', [(0.44, 0.6, -0.16), (0.66, 0.82, -0.44), (0.66, 1.16, -0.52), (0.68, 1.34, -0.54)], [0.27, 0.2, 0.15, 0.14], grad(DARK, FUR, -0.55, -0.15)); toes(m, 'LegB3L', (0.68, 1.3, -0.54), 0.24, DARK, '#8a543a', fwd=(0.15, 1, -0.1), spread=0.6)
    m.add(rock((0.34, 0.3, 0.22), '#8fb6c9', 3, 2, 0.1, (0.0, -1.62, -0.56), W=lambda p: {'ArmA3L': 0.5, 'ArmA3R': 0.5}))
    def sig(P, t, u, ear, blink):  # lies back and turns the pebble in its paws
        k = bump(t, 0.1, 3.7, 0.16); P.y('Root', 180*0); P.x('Root', -38*k); P.x('Chest', 16*k); P.x('Neck', 20*k); P.x('Head', 14*k); w = math.sin(TAU*1.5*t)
        for s, sg in (('L', 1), ('R', -1)): P.x('ArmA1'+s, -30*k); P.x('ArmA2'+s, (-22+12*w*sg)*k); P.x('ArmA3'+s, 18*w*sg*k); P.z('ArmA1'+s, 14*sg*k)
        P.y('Head', 9*math.sin(TAU*0.75*t)*k); P.x('Tail1', 14*k); P.x('Tail2', 12*k); blink(P, t, (1.0, 2.6))
    def wiggle(P, name, t, u):  # otters corkscrew when they cruise
        if name == 'cruise': P.y('Root', 14*math.sin(TAU*u)); P.z('Tail2', 10*math.sin(TAU*u-1))
        if name == 'breach': P.y('Root', 360*ease(t, 0.35, 1.45))
    legs = [dict(chain=['ArmA1L', 'ArmA2L', 'ArmA3L'], phase=0, amp=20), dict(chain=['ArmA1R', 'ArmA2R', 'ArmA3R'], phase=0.08, amp=20), dict(chain=['LegB1L', 'LegB2L', 'LegB3L'], phase=0.5, amp=30, front=False), dict(chain=['LegB1R', 'LegB2R', 'LegB3R'], phase=0.0, amp=30, front=False)]
    author(m, dict(spine=[('Chest', 0.4), ('Hip', 0.9), ('Tail1', 1.3), ('Tail2', 1.6), ('Tail3', 1.9)], amp=8, wave=0.9, beat=0.95, axis='v', tail=['Tail1', 'Tail2', 'Tail3'], jaw='Jaw', lids=lids, legs=legs, ears=[dict(chain=['EarL'], side=-1), dict(chain=['EarR'], side=1)], signature=(3.8, sig), extra=wiggle)); return m

def lantern_ray():
    m = Model('LanternRay'); TOP, MID, EDGE, UNDER, GOLD = '#2f7f8d', '#4fb5ad', '#ffd98a', '#eafcf4', '#ffcf5a'
    m.bone('Root', None, (0, 0, 0)); m.bone('Neck', 'Root', (0, -0.7, 0.05)); m.bone('Head', 'Neck', (0, -0.95, 0.08))
    L = 3.3; cols = 25; rows = 17; pairbones(m, ['Wing1L', 'Wing2L', 'Wing3L', 'Wing4L'], 'Root', [(0.7, -0.1, 0.02), (1.35, -0.05, 0.02), (2.05, 0.1, 0.02), (2.7, 0.35, 0.02)])
    w = m.chain(['Root', 'Wing1L', 'Wing2L', 'Wing3L', 'Wing4L'], (3.4, 0.6, 0), 0.6)
    def wing(p):
        r = w(V(abs(p[0]), p[1]*0.35, 0)); return {(LR(k) if p[0] < 0 else k): v for k, v in r.items()}
    m.bone('Tail1', 'Root', (0, 1.25, 0.05)); m.bone('Tail2', 'Tail1', (0, 1.85, 0.12)); m.bone('Tail3', 'Tail2', (0, 2.45, 0.32)); m.bone('Lantern', 'Tail3', (0, 3.0, 0.72))
    VV, F, C, W = [], [], [], []
    for sgn in (1, -1):  # wide diamond with a thick centre and thin living edge
        b = len(VV)
        for i in range(cols):
            x = -L+2*L*i/(cols-1); a = abs(x)/L; lead = -1.62+2.05*a**1.25-0.2*math.exp(-((abs(x)-0.42)/0.22)**2); trail = 1.42-0.75*a**0.8+0.12*math.sin(a*9)*(1-a); 
            if a > 0.985: lead = trail = 0.52
            for j in range(rows):
                v = j/(rows-1); y = lead+(trail-lead)*v; e = min(1, (1-(2*v-1)**2))**0.6*(1-a**1.6); h = (0.56 if sgn > 0 else 0.3)*e*(0.25+0.75*math.exp(-(a*2.3)**2))+0.035*e**0.2
                VV.append((x, y, 0.04+sgn*h+0.1*a*a)); rim = max(sm((a-0.86)/0.1), 1-sm(v/0.07), sm((v-0.92)/0.06)); band = sm((math.sin(a*13-v*2.4)-0.55)/0.25)*(a > 0.2)*(1-rim)
                C.append(mix(mix(mix(TOP, MID, sm(a*1.3)), '#a7ead2', band*0.65), EDGE, rim) if sgn > 0 else mix(UNDER, EDGE, rim*0.6)); W.append(wing(V(x, y, 0)))
        for i in range(cols-1):
            for j in range(rows-1): q = (b+i*rows+j, b+(i+1)*rows+j, b+(i+1)*rows+j+1, b+i*rows+j+1); F.append(q if sgn > 0 else q[::-1])
    n = cols*rows
    for i in range(cols-1):
        for j in (0, rows-1): F.append((i*rows+j, n+i*rows+j, n+(i+1)*rows+j, (i+1)*rows+j))
    p = Part(VV, F, C, W, angle=70); p.fix = True; m.add(p); skin = Skin([p])
    hum = ball((0, -0.72, 0.36), (0.66, 0.7, 0.34), TOP, 'Head', 18, 10); hum.C = _tint(hum, TOP, MID, 0.2, 0.7); m.add(hum); skin = Skin([hum])
    lids = eyes(m, skin, (0, -0.8, 0.4), (0.8, -0.62, 0.32), 0.2, GOLD, TOP, V(0.62, -1, 0.12), out=0.34, pr=0.55, ir=0.85)
    m.add(loft([(-0.34, -1.33, 0.18), (0, -1.5, 0.1), (0.34, -1.33, 0.18)], [0.02, 0.035, 0.02], '#1d5563', 'Head', 6, 12))  # small smile
    for s in (1,): m.both(blade([(0.36, -1.35, 0.08), (0.5, -1.72, 0.1), (0.4, -1.98, 0.02)], [0.14, 0.16, 0.0], (0.4, 0, 1), EDGE, 'Head', 0.06, 7))
    TW = m.chain(['Tail1', 'Tail2', 'Tail3', 'Lantern'], (0, 3.2, 0.9), 0.6); m.add(loft([(0, 1.1, 0.06), (0, 1.7, 0.1), (0, 2.35, 0.27), (0, 2.85, 0.6), (0, 3.02, 0.95)], [0.2, 0.12, 0.08, 0.06, 0.05], grad(TOP, GOLD, 0.2, 0.9), TW, 10, 20))
    # paper-lantern bud: ribs over a glowing core
    m.add(ball((0, 3.02, 1.28), (0.26, 0.26, 0.31), '#fff0b0', 'Lantern', 14, 10, layer='glow'))
    for i in range(6): a = TAU*i/6; m.add(loft([V(0, 3.02, 0.94), V(math.cos(a)*0.31, 3.02+math.sin(a)*0.31, 1.28), V(0, 3.02, 1.64)], [0.03, 0.035, 0.03], '#b5562c', 'Lantern', 6, 9))
    m.add(cyl(0.12, 0.16, 0.1, '#b5562c', (0, 3.02, 0.9), W='Lantern', seg=10)); m.add(cyl(0.15, 0.06, 0.14, '#b5562c', (0, 3.02, 1.57), W='Lantern', seg=10))
    dots(m, Skin([p]), lambda q: wing(q), [((s*x, y, 0), (0, 0, 1), r) for s in (1, -1) for (x, y, r) in ((0.95, 0.2, 0.09), (1.4, 0.35, 0.07), (1.8, 0.42, 0.055), (2.2, 0.5, 0.045))], '#ffe39a')
    fins = [dict(chain=[f'Wing{i+1}{s}' for i in range(4)], axis=(0, g, 0), amp=13, phase=0, lag=0.75, flare=-1) for s, g in (('L', -1), ('R', 1))]
    def extra(P, name, t, u):
        w = {'idle': 2, 'cruise': 1, 'struggle': 3, 'lagoon': 2}.get(name)
        if w: P.mv('Root', (0, 0, 0.14*math.sin(TAU*u*w+2.2))); [P.z(b, 7*math.sin(TAU*u*w-i*0.7)) for i, b in enumerate(('Tail1', 'Tail2', 'Tail3'))]; P.x('Lantern', 8*math.sin(TAU*u*w-2.4))
        if name == 'breach': [P.x(b, 16*math.sin(TAU*(t*1.1-i*0.12))*math.exp(-t*0.6)) for i, b in enumerate(('Tail1', 'Tail2', 'Tail3', 'Lantern'))]; P.y('Root', 14*math.sin(t*2.6))
        if name == 'turn': P.y('Root', -20*math.sin(math.pi*u))
    def sig(P, t, u, ear, blink):  # lantern dips to the nose, then swings back up
        k = bump(t, 0.2, 3.0, 0.3)
        for i, b in enumerate(('Tail1', 'Tail2', 'Tail3')): P.x(b, 40*k)
        P.x('Lantern', -50*k); P.y('Lantern', 25*math.sin(TAU*1.2*t)*k); P.x('Neck', -8*k); blink(P, t, (0.9, 1.25, 2.9))
    author(m, dict(spine=[], axis='none', amp=6, beat=1.9, lids=lids, fins=fins, tail=['Tail1', 'Tail2', 'Tail3'], signature=(3.4, sig), extra=extra)); return m
def _tint(p, lo, hi, a, b): return np.array([mix(lo, hi, sm((q[2]-a)/(b-a))) for q in p.V])
ALL = dict(MoonFox=moonfox, RiverOtter=otter, LanternRay=lantern_ray)

# The title screen: the painted 3D name of the game (every letter on its own bone), two block figures in the classic avatar
# proportions (an angler with one long acted loop, and a friend who cannot believe it), their jetty, a palm islet and a coin.
# Space: front -Y, up +Z, 1 unit = 1 stud. The figures stand on z = 0. The logo is centred on the origin, about 13 wide.
import math, os, glob, numpy as np
import bpy, bmesh
import kit
from kit import *
from moves import Pose, bump, ease, lin, TAU
from cast4 import star5
import tk
ALL = {}
def reg(name):
    def d(f): ALL[name] = lambda: f(name); return f
    return d

# -- letters ---------------------------------------------------------------------------------------------------------------------
def glyph(ch, size, grow, depth, bevel, cuts):
    """One fat letter as (points, triangles): foot on z = 0, left edge of the plain letter at x = 0, front towards -Y, extra rings at `cuts`."""
    f = sorted(glob.glob(os.path.join(os.environ['LOCALAPPDATA'], 'Roblox', 'Versions', '*', 'content', 'fonts', 'LuckiestGuy-Regular.ttf')))[-1]
    cu = bpy.data.curves.new('t', 'FONT'); cu.font = bpy.data.fonts.load(f, check_existing=True); cu.body = ch; cu.size = size; cu.offset = grow
    cu.extrude = depth/2-bevel; cu.bevel_depth = bevel; cu.bevel_resolution = 1 if bevel > 0 and cuts else 0; cu.resolution_u = (2 if ch in 'SO' else 3) if cuts else 2 if ch not in 'S' else 1
    o = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update()
    me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); bm = bmesh.new(); bm.from_mesh(me); bpy.data.objects.remove(o)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    for z in cuts: bmesh.ops.bisect_plane(bm, geom=list(bm.verts)+list(bm.edges)+list(bm.faces), plane_co=(0, z, 0), plane_no=(0, 1, 0), dist=1e-4)
    bmesh.ops.triangulate(bm, faces=bm.faces); bm.verts.index_update()
    P = np.array([(v.co.x, -v.co.z, v.co.y) for v in bm.verts]); F = [tuple(v.index for v in q.verts) for q in bm.faces]; bm.free(); back = P[:, 1].max()-1e-3
    return P, [q for q in F if not all(P[i][1] > back for i in q)]  # nobody ever sees the back
def ramp(stops):
    def at(t):
        for (a, x), (b, y) in zip(stops, stops[1:]):
            if t <= b: return mix(x, y, 0 if t <= a else (t-a)/(b-a))
        return rgb(stops[-1][1])
    return at
BLUE = ramp([(0, '#0A55D6'), (0.38, '#12A5F2'), (0.62, '#28DDF0'), (1, '#A9FFF0')])
GOLD = ramp([(0, '#F2520A'), (0.36, '#FF9512'), (0.64, '#FFCB1E'), (1, '#FFF27E')])
FOAM = ramp([(0, '#8FD8F5'), (0.45, '#DDF6FF'), (1, '#FFFFFF')])
NAVY, NAVYD = '#0B2547', '#06152C'
def letter(ch, size, col, bone, at, turn, H):
    """Navy shell, coloured letter in front of it, and a pale gloss that covers its upper half like wet paint."""
    cuts = [H*k/5 for k in range(1, 5)]; ps = []
    P, F = glyph(ch, size, 0, 0.62, 0.07, cuts); x0, x1 = P[:, 0].min(), P[:, 0].max(); mid = np.array([(x0+x1)/2, 0, H/2])
    def done(P, C, layer='body', angle=50):
        ca, sa = math.cos(math.radians(turn)), math.sin(math.radians(turn)); Q = P-mid; Q = np.stack([Q[:, 0]*ca+Q[:, 2]*sa, Q[:, 1], -Q[:, 0]*sa+Q[:, 2]*ca], 1)+np.array(at)
        return Q
    C = np.array([col(p[2]/H)*(1 if p[1] < -0.2 else 0.62) for p in P]); q = Part(done(P, C), F, C, [{bone: 1.0}]*len(P), angle=42); ps.append(q)
    S, G = glyph(ch, size, size*0.052, 1.25, 0.0, []); S[:, 2] = np.clip(S[:, 2], -size*0.075, H+size*0.075); S = S+np.array([0, 0.42, 0]); ps.append(Part(done(S, None), G, np.array([rgb(NAVY if p[1] < 0 else NAVYD) for p in S]), [{bone: 1.0}]*len(S), angle=40))
    # glint: the bare front of the letter, white, a layer of its own; the game lets a slanted stripe of it run over the name
    B, J = glyph(ch, size, -size*0.01, 0.02, 0.0, []); B = B+np.array([0, -0.37, 0]); ps.append(Part(done(B, None), [f for f in J if all(B[i][1] < -0.375 for i in f)], np.ones((len(B), 3)), [{bone: 1.0}]*len(B), 'glint', angle=80))
    # gloss: the same letter a little thinner, only its upper part, cut along a soft wave
    T, K = glyph(ch, size, -size*0.034, 0.02, 0.0, [H*0.56, H*0.66, H*0.8]); T = T+np.array([0, -0.345, 0]); keep = [f for f in K if min(T[i][2] for i in f) > H*0.555 and all(T[i][1] < -0.345 for i in f)]
    if keep:
        ids = sorted({i for f in keep for i in f}); m = {o: i for i, o in enumerate(ids)}; W = T[ids]
        ps.append(Part(done(W, None), [tuple(m[i] for i in f) for f in keep], np.array([mix(col(p[2]/H), '#FFFFFF', 0.30+0.5*sm((p[2]/H-0.6)/0.4)) for p in W]), [{bone: 1.0}]*len(W), angle=80))
    return ps, x1-x0
def width(ch, size): P, _ = glyph(ch, size, 0, 0.1, 0, []); return P[:, 0].max()-P[:, 0].min(), P[:, 2].max()
def drop(at, r, tilt=0.0, bone='Root'):
    p = lathe([(0.02, 1.75), (0.34, 1.05), (0.72, 0.45), (0.98, -0.1), (0.9, -0.62), (0.5, -0.95), (0.02, -1.02)][::-1], lambda p: '#FFFFFF', seg=10, angle=80)
    p.C = np.array([mix('#1C9BE8', '#C9FBFF', sm((v[2]+1)/2.2)) for v in p.V]); p.V = p.V*r; p.xf((0, tilt, 0), at); p.W = [{bone: 1.0}]*len(p.V)
    g = ball((at[0]-0.3*r, at[1]-0.86*r, at[2]+0.1*r), (0.18*r, 0.1*r, 0.3*r), '#FFFFFF', bone, 8, 6); return [p, g]
@reg('TitleLogo')
def logo(n):
    m = Model(n); m.bone('Root', None, (0, 0, 0)); rows = [('FISH', 4.15, BLUE, 2.5), ('FOR', 3.0, FOAM, 2.95), ('ANIMALS', 3.75, GOLD, -0.5)]
    gap, place, i = 0.30, [], 0
    def line(word, size): w = [width(c, size) for c in word]; return w, sum(a for a, _ in w)+gap*(len(word)-1)
    wf, lf = line('FISH', rows[0][1]); wo, lo = line('FOR', rows[1][1]); wa, la = line('ANIMALS', rows[2][1]); x = -(lf+0.95+lo)/2-0.35
    for (word, size, col, z), ws, x0 in ((rows[0], wf, x), (rows[1], wo, x+lf+0.95), (rows[2], wa, -la/2)):
        for c, (w, h) in zip(word, ws):
            cx = x0+w/2; x0 += w+gap; lift = 0.18*math.cos(cx*0.42)+(0.10 if i % 2 else -0.06); m.bone(f'L{i}', 'Root', (cx, 0, z+lift)); ps, _ = letter(c, size, col, f'L{i}', (cx, -0.02*i % 0.05, z+lift), cx*0.9+(2.2 if i % 2 else -2.0), h); [m.add(p) for p in ps]; i += 1
    print('NOTE logo widths', round(lf, 2), round(lo, 2), round(la, 2), 'letters', i)
    # the rod runs behind the letters, its tip leans over the end of the name
    m.bone('Rod', 'Root', (-6.6, 0.9, -2.6)); pts = [(-7.9, 1.0, -3.5), (-5.6, 1.0, -1.75), (0, 1.15, 2.4), (4.9, 1.1, 5.75), (6.9, 1.0, 6.3), (7.75, 0.95, 5.9)]
    def wood(p, u, a): return mix('#5A2A12', '#C97A34', 0.5+0.5*math.cos(a-1.1)) if u > 0.2 else mix('#F6C35C', '#FFE9A8', 0.5+0.5*math.sin(u*160))
    m.add(loft(pts, [0.34, 0.27, 0.19, 0.14, 0.10, 0.06], wood, 'Rod', 10, 44)); m.add(loft([(p[0], p[1]+0.52, p[2]) for p in pts], [0.52, 0.45, 0.36, 0.30, 0.26, 0.2], NAVYD, 'Rod', 10, 34))
    m.add(torus(0.62, 0.17, lambda p: mix('#C9820F', '#FFE07A', sm((p[2]+3.1)/1.4)), (-6.3, 0.35, -2.75), (math.pi/2, 0, 0), 22, 8, W='Rod')); m.add(ball((-6.3, 0.25, -2.75), (0.42, 0.22, 0.42), '#2B4C7E', 'Rod', 14, 8))
    m.add(torus(0.62, 0.32, NAVYD, (-6.3, 0.55, -2.75), (math.pi/2, 0, 0), 22, 6, W='Rod'))
    # line, float and hook swing from the tip
    tip = (7.75, 0.6, 5.9); m.bone('Float', 'Rod', tip); fx, fz = 7.75, 1.75
    m.add(loft([tip, (7.8, 0.4, 4.2), (fx, 0.2, fz+0.9)], [0.05]*3, '#F4FBFF', 'Float', 6, 10)); R = 0.74
    m.add(ball((fx, 0.1, fz), R, lambda p, *a: mix('#D3121C', '#FF5A4A', sm((p[2]-fz)/R)) if p[2] > fz+0.03 else mix('#C9DCEB', '#FFFFFF', sm((p[2]-fz+R)/R)), 'Float', 18, 12)); m.add(ball((fx, 0.42, fz), R*1.2, NAVYD, 'Float', 16, 8))
    m.add(torus(R*0.99, 0.055, NAVY, (fx, 0.1, fz), (0, 0, 0), 24, 6, W='Float')); m.add(cyl(0.13, 0.09, 0.55, '#FFD23E', (fx, 0.1, fz+R*0.9), seg=10, W='Float')); m.add(ball((fx-0.28, -0.5, fz+0.34), (0.15, 0.06, 0.2), '#FFFFFF', 'Float', 8, 6))
    hk = [(fx, 0.1, fz-0.7), (fx, 0.1, fz-1.75), (fx-0.1, 0.1, fz-2.25), (fx-0.5, 0.1, fz-2.5), (fx-0.92, 0.1, fz-2.25), (fx-0.98, 0.1, fz-1.78)]
    m.add(loft(hk, [0.05, 0.13, 0.14, 0.14, 0.12, 0.03], lambda p, u, a: mix('#7E93AC', '#F6FBFF', 0.5+0.5*math.cos(a-1.3)), 'Float', 8, 20)); m.add(loft([(a, 0.32, c) for a, _, c in hk], [0.1, 0.27, 0.28, 0.28, 0.26, 0.14], NAVYD, 'Float', 7, 16))
    # a small happy fish leaps over FOR
    fo = np.array((4.7, -0.35, 6.5)); m.bone('Fish', 'Root', tuple(fo)); m.bone('FishTail', 'Fish', tuple(fo+V(0.95, 0, -0.25)))
    def skin(p, *a): q = p-fo; return mix(mix('#F0306E', '#FF7FA6', sm((q[2]+0.2)/0.9)), '#FFE3D2', sm((-q[2]-0.12)/0.3))
    parts = [ball(tuple(fo), (1.18, 0.62, 0.86), skin, 'Fish', 20, 13, rot=(0, 0.2, 0))]
    for s in (-1, 1): parts.append(ball(tuple(fo+V(1.55, 0, -0.3+s*0.42)), (0.62, 0.16, 0.3), lambda p, *a: mix('#FF9A2E', '#FFE07A', sm((p[0]-fo[0]-1.0)/1.1)), 'FishTail', 14, 8, rot=(0, -s*0.65, 0)))
    parts += [ball(tuple(fo+V(0.18, 0, 0.92)), (0.5, 0.12, 0.34), '#FF9A2E', 'Fish', 14, 8, rot=(0, 0.35, 0)), ball(tuple(fo+V(0.3, -0.6, -0.22)), (0.36, 0.1, 0.2), '#FFB23E', 'Fish', 12, 8, rot=(0, 0.5, 0.2))]
    shell = [Part((p.V-fo)*np.array((1.13, 1, 1.17))+fo+V(0.02, 0.42, 0), p.F, np.tile(rgb(NAVYD), (len(p.V), 1)), p.W, angle=80) for p in parts[:4]]
    e = fo+V(-0.52, -0.5, 0.2); parts += [ball(tuple(e), (0.29, 0.13, 0.33), '#FFFFFF', 'Fish', 14, 10), ball(tuple(e+V(-0.05, -0.1, -0.01)), (0.17, 0.07, 0.21), '#10203A', 'Fish', 12, 8), ball(tuple(e+V(-0.1, -0.165, 0.08)), (0.06, 0.03, 0.08), '#FFFFFF', 'Fish', 8, 6)]
    parts += [loft([fo+V(-0.95, -0.36, -0.10), fo+V(-0.72, -0.52, -0.27), fo+V(-0.42, -0.58, -0.22)], [0.035, 0.05, 0.03], '#7A0E33', 'Fish', 6, 10), ball(tuple(fo+V(-0.18, -0.56, -0.1)), (0.13, 0.04, 0.09), '#FF5C86', 'Fish', 10, 6)]
    [m.add(p) for p in shell+parts]
    for at, r, t in (((-7.3, -0.2, 3.5), 0.42, -0.7), ((-6.75, -0.1, 4.75), 0.28, -0.45), ((2.7, 0.1, 6.6), 0.26, -0.3), ((6.9, -0.1, 7.5), 0.32, 0.6), ((-7.6, 0, -0.2), 0.26, -1.2)): [m.add(p) for p in drop(at, r, t)]
    for i, (at, r) in enumerate((((-5.9, -0.1, 6.1), 0.62), ((7.0, -0.2, -2.6), 0.55), ((-0.2, 0.2, 6.2), 0.36))): m.bone(f'Star{i}', 'Root', at); s = star5(r, 0.2, (0, 0, 0)); s.V = s.V+np.array(at); s.W = [{f'Star{i}': 1.0}]*len(s.V); b = star5(r*1.42, 0.12, (0, 0, 0)); b.V = b.V+np.array(at)+V(0, 0.22, 0); b.C = np.tile(rgb(NAVYD), (len(b.V), 1)); b.W = s.W[:1]*len(b.V); m.add(b); m.add(s)
    c = {}; [c.__setitem__(k, c.get(k, 0)+sum(len(f)-2 for f in p.F)) for p in m.parts for k in [next(iter(p.W[0]))[:4]]]; print('NOTE tris', c)
    m.view = [(V(0.3, 0, 2.0), 8.2, 0, 4), (V(0.3, 0, 2.0), 8.2, 24, 12)]; return m

# -- figures ---------------------------------------------------------------------------------------------------------------------
BONES = [('Root', None, (0, 0, 0)), ('Hips', 'Root', (0, 0, 2.0)), ('Chest', 'Hips', (0, 0, 2.6)), ('Head', 'Chest', (0, 0, 4.0)), ('Brow', 'Head', (0, -0.6, 4.9)),
         ('UpArmL', 'Chest', (1.5, 0, 3.72)), ('LoArmL', 'UpArmL', (1.5, 0, 2.98)), ('UpArmR', 'Chest', (-1.5, 0, 3.72)), ('LoArmR', 'UpArmR', (-1.5, 0, 2.98)), ('Rod', 'LoArmR', (-1.5, -0.1, 2.18)),
         ('UpLegL', 'Hips', (0.5, 0, 1.95)), ('LoLegL', 'UpLegL', (0.5, 0, 1.0)), ('UpLegR', 'Hips', (-0.5, 0, 1.95)), ('LoLegR', 'UpLegR', (-0.5, 0, 1.0))]
def tone(c, z0, z1, k=0.16): return lambda p, *a: np.clip(rgb(c)*(1-k+2*k*sm((p[2]-z0)/max(z1-z0, 0.01))), 0, 1)
def block(size, at, c, bone, bev=0.11, k=0.13): return box(size, tone(c, at[2]-size[2]/2, at[2]+size[2]/2, k), bev, at, seg=3, W=bone, angle=50)
def body(m, skin, sleeve, shirt, trousers, boot, bare=0.55):
    for s, S in ((1, 'L'), (-1, 'R')):
        m.add(block((0.98, 0.98, 1.16), (s*0.5, 0, 1.46), trousers, 'UpLeg'+S)); m.add(block((0.97, 0.97, 0.72), (s*0.5, 0, 0.86), trousers, 'LoLeg'+S)); m.add(block((1.06, 1.22, 0.62), (s*0.5, -0.09, 0.31), boot, 'LoLeg'+S, 0.13)); m.add(block((1.12, 1.3, 0.16), (s*0.5, -0.1, 0.08), '#2A1A18', 'LoLeg'+S, 0.05))
        m.add(block((0.96, 0.96, 1.2), (s*1.5, 0, 3.4), sleeve, 'UpArm'+S)); m.add(block((0.94, 0.94, 0.72), (s*1.5, 0, 2.74), sleeve if bare < 0.5 else skin, 'LoArm'+S)); m.add(block((0.92, 0.92, 0.56), (s*1.5, 0, 2.27), skin, 'LoArm'+S, 0.14))
        if bare >= 0.5: m.add(block((1.04, 1.04, 0.24), (s*1.5, 0, 2.94), '#FFFFFF', 'UpArm'+S, 0.07))
    m.add(block((2.0, 1.0, 0.8), (0, 0, 2.38), trousers, 'Hips')); m.add(block((2.0, 1.0, 1.55), (0, 0, 3.24), shirt, 'Chest')); m.add(cyl(0.3, 0.3, 0.2, skin, (0, 0, 3.96), seg=16, W='Chest'))
    m.add(lathe([(0.02, 4.06), (0.42, 4.06), (0.58, 4.12), (0.64, 4.26), (0.64, 5.02), (0.58, 5.17), (0.42, 5.24), (0.02, 5.24)], tone(skin, 4.0, 5.2, 0.09), seg=32, W='Head', angle=70))
def face(m, wow):
    f = lambda x, z, o=0.0: (x, -math.sqrt(max(0.05, 0.64**2-x*x))-o, z)
    for s in (-1, 1):
        if wow:
            m.add(ball(f(s*0.25, 4.76), (0.19, 0.06, 0.23), '#FFFFFF', 'Head', 16, 10, rot=(0, 0, s*0.38))); m.add(ball(f(s*0.23, 4.76, 0.05), (0.085, 0.04, 0.115), '#141420', 'Head', 12, 8, rot=(0, 0, s*0.38))); m.add(ball(f(s*0.23-0.03, 4.81, 0.09), (0.03, 0.015, 0.035), '#FFFFFF', 'Head', 8, 5))
            m.add(box((0.3, 0.07, 0.075), '#4A2413', 0.025, f(s*0.26, 5.07, 0.03), (0, s*0.34, s*0.38), W='Brow'))
        else:
            m.add(ball(f(s*0.23, 4.66), (0.1, 0.05, 0.165), '#141420', 'Head', 14, 10, rot=(0, 0, s*0.35))); m.add(ball(f(s*0.23-0.03, 4.72, 0.045), (0.034, 0.02, 0.045), '#FFFFFF', 'Head', 8, 6)); m.add(box((0.27, 0.07, 0.07), '#5A2A12', 0.025, f(s*0.25, 4.93, 0.02), (0, s*0.22, s*0.38), W='Brow'))
        m.add(ball(f(s*0.42, 4.46, -0.02), (0.1, 0.03, 0.06), '#FF9C8A', 'Head', 10, 6, rot=(0, 0, s*0.7)))
    if wow: m.add(ball(f(0, 4.38, -0.01), (0.17, 0.06, 0.21), '#5E1022', 'Head', 16, 12)); m.add(ball(f(0, 4.27, 0.03), (0.11, 0.03, 0.08), '#FF6F7E', 'Head', 12, 8)); m.add(box((0.2, 0.03, 0.05), '#FFFFFF', 0.012, f(0, 4.52, 0.035), W='Head'))
    else:
        VV = [f(0.26*math.cos(a), 4.44+0.2*math.sin(a), 0.015) for a in np.linspace(math.pi, TAU, 13)]; p = Part(VV, [tuple(range(13))[::-1]], np.tile(rgb('#6B1526'), (13, 1)), [{'Head': 1.0}]*13); p.fix = False; m.add(p)
        t = [f(0.235*q, z, 0.028) for z in (4.44, 4.39) for q in np.linspace(-1, 1, 9)]; p = Part(t, [(i, i+9, i+10, i+1) for i in range(8)], np.tile(rgb('#FFFFFF'), (18, 1)), [{'Head': 1.0}]*18); p.fix = False; m.add(p)
def rig(n): m = Model(n); [m.bone(*b) for b in BONES]; return m
SKIN = '#FFCB94'
@reg('TitleAngler')
def angler(n):
    m = rig(n); body(m, SKIN, '#F7F3E6', '#F7F3E6', '#FF7A1A', '#FFC928'); face(m, False)
    for s, S in ((1, 'L'), (-1, 'R')):  # blue hoops on the shirt
        for z in (3.62, 3.26): m.add(block((0.99, 0.99, 0.17), (s*1.5, 0, z), '#2B8FE0', 'UpArm'+S, 0.03))
        m.add(block((0.34, 1.1, 1.3), (s*0.62, 0, 3.42), '#E65F0C', 'Chest', 0.05)); m.add(cyl(0.13, 0.13, 0.08, '#FFE07A', (s*0.62, -0.54, 3.42), (math.pi/2, 0, 0), 14, W='Chest'))
    for z in (3.84, 3.6): m.add(block((2.03, 1.03, 0.12), (0, 0, z), '#2B8FE0', 'Chest', 0.03))
    m.add(block((1.5, 1.1, 1.0), (0, 0, 2.98), '#FF7A1A', 'Chest', 0.1)); m.add(block((0.8, 0.16, 0.5), (0, -0.58, 3.02), '#E65F0C', 'Chest', 0.05)); m.add(block((2.08, 1.08, 0.24), (0, 0, 2.5), '#7A3B12', 'Hips', 0.05)); m.add(block((0.42, 0.14, 0.32), (0, -0.56, 2.5), '#FFD23E', 'Hips', 0.05))
    # straw hat with a band and a lure in it
    straw = lambda p: mix('#D99A2E', '#FFEFA8', sm((p[2]-5.0)/0.9)*0.7+0.3*(0.5+0.5*math.sin(math.atan2(p[1], p[0])*26)))
    k0 = len(m.parts); m.add(lathe([(0.60, 4.98), (1.16, 4.86), (1.28, 4.90), (1.24, 4.98), (0.72, 5.10), (0.66, 5.52), (0.56, 5.72), (0.3, 5.80), (0.02, 5.82)], straw, seg=30, W='Head', cap=False, angle=60)); m.add(lathe([(0.735, 5.08), (0.75, 5.10), (0.71, 5.32), (0.69, 5.33)], '#E8323C', seg=30, W='Head', cap=False))
    m.add(ball((0.5, -0.62, 5.26), (0.24, 0.09, 0.13), '#2BD9C4', 'Head', 12, 8, rot=(0, 0.3, 0.6))); m.add(ball((0.37, -0.72, 5.3), (0.045, 0.03, 0.05), '#10203A', 'Head', 8, 5))
    for p in m.parts[k0:]: p.V = p.V+np.array([0, 0.05, 0.14])  # pushed back, so that the eyes get the sun
    m.add(lathe([(0.65, 4.55), (0.70, 4.62), (0.70, 5.0), (0.6, 5.05)], '#8A4A1E', seg=30, W='Head', cap=False)); h = m.parts[-1]; h.F = [f for f in h.F if np.mean([h.V[i][1] for i in f]) > -0.12]  # hair under the brim, not over the face
    def rod(P, up, lo, chest, pitch): P.x('UpArmR', up); P.x('LoArmR', lo); P.x('Rod', pitch-up-lo-chest)  # the rod is told where to point, whatever the arm does
    def loop(t, u):
        P = Pose(m); w = lambda per, ph=0: math.sin(TAU*(u*per+ph)); fight = lin(t, (2.9, 0), (3.3, 1), (6.4, 1), (9.0, 0.5), (9.8, 0)); pull = fight*(0.5+0.5*math.sin(TAU*u*24)); awe = lin(t, (6.2, 0), (6.7, 1), (8.4, 1), (9.4, 0))
        chest = lin(t, (0, 1), (2.9, 2), (3.15, -15), (6.0, -13), (6.7, -19), (8.5, -15), (9.0, 7), (9.8, 0), (11.4, 0), (12.45, -13), (12.75, 17), (13.6, 4), (15, 1), (20, 1))-4*pull*(1-awe)+0.8*w(5)
        up = lin(t, (0, -36), (2.9, -36), (3.2, -72), (6.2, -66), (6.7, -84), (8.5, -78), (9.2, -40), (11.4, -36), (12.4, -158), (12.72, -96), (13.4, -58), (14.6, -36), (20, -36))-7*pull+1.5*w(5, 0.1)
        lo = lin(t, (0, -52), (2.9, -52), (3.2, -46), (6.2, -52), (6.7, -34), (8.5, -44), (9.2, -56), (11.4, -52), (12.4, -74), (12.72, -8), (13.4, -30), (14.6, -52), (20, -52))
        pitch = lin(t, (0, 42), (2.85, 46), (3.15, -2), (6.2, 8), (6.7, -12), (8.5, 2), (9.0, 38), (11.4, 42), (12.42, -78), (12.74, 74), (13.5, 52), (14.6, 42), (20, 42))-9*pull*(1-awe)+1.2*w(5, 0.2)
        P.x('Chest', chest); rod(P, up, lo, chest, pitch); P.z('UpArmR', 10+6*fight)
        P.z('Chest', lin(t, (0, 0), (3.0, 0), (3.4, 9), (8.6, 9), (9.6, 0), (11.5, 0), (12.4, -26), (12.75, 14), (14, 0), (20, 0)))
        # left arm: to the reel in the fight, a fist in the air after it, back at the side
        joy = bump(t, 9.4, 11.4, 0.25); la = lin(t, (0, -12), (2.9, -14), (3.4, -64), (6.2, -60), (6.7, -72), (8.7, -60), (9.4, -20), (11.6, -18), (12.4, -66), (12.8, -10), (14.4, -12), (20, -12)); P.x('UpArmL', la-128*joy); P.y('UpArmL', -6-10*joy); P.z('UpArmL', -26*fight); P.x('LoArmL', lin(t, (0, -20), (3.0, -20), (3.4, -66), (8.6, -60), (9.4, -30), (20, -20))-20*joy+9*pull)
        P.x('LoArmL', 12*joy*math.sin(TAU*t*2.0))
        P.x('Head', lin(t, (0, 3), (3.0, 6), (3.3, 4), (6.2, 2), (6.8, -12), (8.4, -4), (9.2, 8), (10, -3), (12.4, 6), (12.8, -10), (14.6, 4), (20, 3))-0.6*chest+w(4, 0.2)); P.z('Head', lin(t, (0, 4), (2.9, 4), (9.6, 0), (10.0, 34), (11.1, 34), (11.6, 0), (16, 0), (16.4, 16), (17.6, 16), (18.2, 4), (20, 4))); P.mv('Brow', (0, 0, 0.09*awe+0.05*joy))
        hop = 0.42*abs(math.sin(TAU*(t-9.6)*1.35))*bump(t, 9.6, 11.1, 0.2); sink = 0.14*fight+0.05*pull; P.mv('Root', (0, 0, hop)); P.mv('Hips', (0, 0.1*fight, -sink+0.015*w(5)))
        for S, g in (('L', -1), ('R', 1)): a = 13+7*fight; P.x('UpLeg'+S, g*a-9*sink*6); P.x('LoLeg'+S, 9*sink*6+(6 if g > 0 else 0)*fight+30*hop)
        return P.out()
    m.clips['loop'] = (20.0, True, loop); m.view = [(V(0, 0, 2.9), 3.3, 28, 6), (V(0, 0, 4.7), 1.3, 16, 4)]; return m
@reg('TitleFriend')
def friend(n):
    m = rig(n); body(m, '#F2B27A', '#FF5C9A', '#FF5C9A', '#3A63D8', '#FFFFFF', 0.6); face(m, True)
    m.add(block((0.9, 0.14, 0.62), (0, -0.52, 2.98), '#FF86B6', 'Chest', 0.06)); m.add(star5(0.34, 0.09, (0, -0.55, 3.55))); m.parts[-1].W = [{'Chest': 1.0}]*len(m.parts[-1].V)
    for s in (-1, 1): m.add(loft([(s*0.2, -0.53, 3.95), (s*0.24, -0.58, 3.6), (s*0.22, -0.56, 3.3)], [0.05, 0.05, 0.06], '#FFFFFF', 'Chest', 7, 10))
    m.add(torus(0.5, 0.2, tone('#E0407F', 3.8, 4.2), (0, 0.06, 4.02), (0.15, 0, 0), 24, 10, W='Chest'))  # hood
    hair = [((0, 0.1, 5.16), (0.72, 0.68, 0.36)), ((0, 0.42, 4.78), (0.62, 0.4, 0.56)), ((0.42, -0.34, 5.32), (0.32, 0.28, 0.18)), ((-0.06, -0.46, 5.36), (0.34, 0.26, 0.18)), ((-0.46, -0.28, 5.32), (0.3, 0.3, 0.18)), ((0.18, 0.05, 5.5), (0.3, 0.3, 0.24)), ((0.62, 0.14, 4.88), (0.16, 0.3, 0.34)), ((-0.62, 0.14, 4.88), (0.16, 0.3, 0.34))]
    for at, r in hair: m.add(ball(at, r, tone('#7A3B1A', at[2]-r[2], at[2]+r[2], 0.22), 'Head', 16, 10))
    def loop(t, u):
        P = Pose(m); w = lambda per, ph=0: math.sin(TAU*(u*per+ph)); wow = lin(t, (3.2, 0), (3.6, 0.35), (6.2, 0.4), (6.5, 1), (8.8, 1), (9.7, 0.25), (11.2, 0)); shake = wow*math.sin(TAU*u*60); clap = bump(t, 9.7, 12.2, 0.2); wave = bump(t, 15.2, 18.2, 0.2)
        P.mv('Root', (0, 0, 0.5*max(0, math.sin(TAU*(t-6.3)*0.9))*bump(t, 6.3, 8.6, 0.2))); P.x('Chest', -9*wow+w(5)); P.x('Head', -13*wow+4*bump(t, 3.0, 5.8, 0.2)+w(4, 0.3)); P.z('Head', 7*w(2, 0.1)*(1-wow)); P.mv('Brow', (0, 0, 0.09*wow+0.02*w(5)))
        for S, g in (('L', 1), ('R', -1)):
            P.x('UpArm'+S, -148*lin(t, (6.2, 0), (6.6, 1), (8.7, 1), (9.5, 0))-58*clap-46*lin(t, (3.2, 0), (3.7, 1), (6.2, 1), (6.6, 0))+3*w(5, 0.2)); P.y('UpArm'+S, -g*(5+15*lin(t, (6.2, 0), (6.6, 1), (8.7, 1), (9.5, 0)))+3*shake); P.z('UpArm'+S, -g*(22+16*math.sin(TAU*t*2.5))*clap)
            P.x('LoArm'+S, -10-26*lin(t, (3.2, 0), (3.7, 1), (9.2, 1), (9.7, 0))-34*clap); P.x('UpLeg'+S, g*7); P.x('LoLeg'+S, 5)
        P.x('UpArmL', -150*wave); P.y('UpArmL', -16*wave); P.y('LoArmL', 24*wave*math.sin(TAU*(t-15.2)*1.6)); return P.out()
    m.clips['loop'] = (20.0, True, loop); m.view = [(V(0, 0, 2.9), 3.3, -28, 6), (V(0, 0, 4.7), 1.3, -10, 4)]; return m

# -- things ----------------------------------------------------------------------------------------------------------------------
def coinside(s):
    f = tk.fishmark(1.15, (0, 0, 0), 0, '#FFF3B0', eye=False, t=0.1); q = tk.put(f, (0, -0.13, 0)); return q if s > 0 else tk.put(q, yaw=180)
@reg('TitleCoin')
def coin(n):
    m = Model(n); r = 1.0; col = lambda p: mix(mix('#D9780A', '#FFC21E', sm((p[2]+0.9)/1.1)), '#FFF0A0', 0.8*sm((p[2]-0.35)/0.6))
    m.add(lathe([(0.02, -0.09), (0.76, -0.09), (0.8, -0.16), (0.96, -0.16), (1.0, -0.1), (1.0, 0.1), (0.96, 0.16), (0.8, 0.16), (0.76, 0.09), (0.02, 0.09)], '#FFC21E', (0, 0, 0), (math.pi/2, 0, 0), 30)); m.parts[-1].C = np.array([col(p) for p in m.parts[-1].V])
    for s in (1, -1): [m.add(p) for p in coinside(s)]
    m.view = [(V(0, 0, 0), 1.2, 20, 8)]; return m
def palm(at, h, lean, seed, k=1.0):
    r = tk.rnd(seed); at = V(at); top = at+V(lean[0], lean[1], h); ps = []; pts = [at+V(lean[0]*q**2, lean[1]*q**2, h*q) for q in (0, 0.25, 0.5, 0.75, 1)]
    ps.append(loft(pts, [0.95*k, 0.66*k, 0.55*k, 0.48*k, 0.5*k], lambda p, u, a: mix('#8A5526', '#E2B06A', (0.55+0.45*math.cos(a-0.9))*(0.55+0.45*(u*11 % 1))), None, 12, 34))
    for i in range(1, 11): u = i/11; q = at+V(lean[0]*u*u, lean[1]*u*u, h*u); ps.append(torus((0.72-0.3*u)*k, 0.09*k, '#7A4820', tuple(q), (0, 0, 0), 14, 5))
    for i in range(9):  # broad notched leaves, two rows
        a = TAU*i/9+r.uniform(-0.12, 0.12); d = V(math.cos(a), math.sin(a), 0); L = (5.6 if i % 2 else 4.7)*k*r.uniform(0.92, 1.08); up = 1.5*k if i % 2 else 2.3*k; side = V(-d[1], d[0], 0); base = tk.rgb('#1F9E4A') if i % 2 else tk.rgb('#49C846')
        n = 9; VV, F, C = [], [], []
        for j in range(n+1):
            u = j/n; q = top+d*L*u+V(0, 0, up*math.sin(math.pi*min(1, u*0.62+0.02))*1.15-3.0*k*u**2.6); w = (0.16+1.05*math.sin(math.pi*min(1, u*0.93+0.06))**0.8)*k*(1 if j % 2 else 0.66)
            for s in (-1, 0, 1): VV.append(q+side*w*s-V(0, 0, 0.42*w*abs(s))); C.append(np.clip(mix(base, '#D8F56A', 0.55*sm((u-0.3)/0.7)+(0.18 if s == 0 else 0)), 0, 1))
        for j in range(n):
            for s in (0, 1): b = j*3+s; F.append((b, b+3, b+4, b+1))
        N = len(VV); VV += [v-V(0, 0, 0.13*k) for v in VV]; C += [c*0.62 for c in C]; F += [tuple(x+N for x in f)[::-1] for f in F]
        rim = [j*3 for j in range(n+1)]+[n*3+1]+[j*3+2 for j in range(n, -1, -1)]+[1]; F += [(a_, b_, b_+N, a_+N) for a_, b_ in zip(rim, rim[1:]+rim[:1])]; p = Part(VV, F, np.array(C), None, angle=35); p.fix = True; ps.append(p)
    for i in range(3): a = TAU*i/3+0.4; ps.append(ball(tuple(top+V(0.62*math.cos(a)*k, 0.62*math.sin(a)*k, -0.35*k)), 0.46*k, tone('#8A4A1E', top[2]-0.8*k, top[2]+0.1*k, 0.25), None, 12, 8))
    return ps
@reg('TitleIsle')
def isle(n):  # sand, block rocks, two palms, a chest nobody has opened yet
    ps = [lathe([(9.4, -2.2), (8.8, -0.4), (7.6, 0.35), (5.4, 0.95), (2.4, 1.35), (0.02, 1.45)], tone('#FFE09A', -0.5, 1.4, 0.12), seg=30)]; ps[0].V[:, 1] *= 0.72
    ps += palm((-1.6, 0.3, 1.0), 12.5, (-3.0, 0.4), 3)+palm((1.8, 1.0, 1.0), 9.0, (3.4, -0.6), 8, 0.86)
    for s, at, q in (((4.4, 3.4, 4.2), (5.2, 1.0, 1.0), 4), ((3.0, 2.6, 2.6), (-5.4, -0.4, 0.8), 9), ((2.0, 1.8, 1.4), (3.4, -2.6, 0.9), 12)): ps.append(tk.boulder(s, at, q, '#8FA9B8', '#DDEBEE', '#5CC84E'))
    ps += tk.put([p for s in ((0, 0, 0, 0),) for p in chest()], (-0.6, -2.9, 1.1), 12)
    ps += tk.small(*[tk.bloom((x, y, z), 0.42, c, (0, -0.4, 1)) for x, y, z, c in ((-3.2, -2.4, 1.0, '#FF5C9A'), (-4.0, -1.6, 1.0, '#FFD23E'), (2.0, -2.3, 1.2, '#FF5C9A'))])
    return tk.T(n, ps, floor=-0.6)
def chest():
    w, d, h = 2.2, 1.4, 1.0; ps = [box((w, d, h), tone('#B5651D', 0, h, 0.2), 0.08, (0, 0, h/2))]; lid = cyl(d/2, d/2, w, tone('#C97A2A', h, h+0.7, 0.2), (-w/2, 0, h), (0, math.pi/2, 0), 16); lid.V[:, 2] = np.maximum(lid.V[:, 2], h); ps.append(lid)
    for x in (-w/2+0.18, 0, w/2-0.18): ps.append(box((0.22, d+0.1, h+0.04), tone('#FFC928', 0, h, 0.16), 0.03, (x, 0, h/2))); b = cyl(d/2+0.05, d/2+0.05, 0.22, tone('#FFC928', h, h+0.8, 0.16), (x-0.11, 0, h), (0, math.pi/2, 0), 16); b.V[:, 2] = np.maximum(b.V[:, 2], h); ps.append(b)
    return ps+[box((0.42, 0.14, 0.5), '#FFF0A0', 0.05, (0, -d/2-0.08, h-0.05))]
@reg('TitleJetty')
def jetty(n):  # deck at z = 0 (the figure stands on the origin), posts go down into the river
    W, D = 13.0, 9.0; ps = list(tk.planks((-W/2, -D/2, -0.3), (W, 0, 0), (0, D, 0), 7, 0.34, '#C87A3C', 0.06, 5, 0.3, 0.10, 0.06, 2))
    for y in (-D/2+0.7, D/2-0.7): ps.append(tk.rail([(-W/2-0.2, y, -0.72), (W/2+0.2, y, -0.72)], 0.75, 0.6, '#8A4A22', (0, 0, 1), 0.1, 6, 3, ends=True))
    for i, (x, y) in enumerate(((-W/2+0.5, -D/2+0.2), (W/2-0.5, -D/2+0.2), (-W/2+0.5, D/2-0.2), (W/2-0.5, D/2-0.2))):
        top = 1.5 if y < 0 else 2.6; ps.append(cyl(0.62, 0.56, top+6.5, lambda p: mix('#7A3F1C', '#D08A48', sm((p[2]+2)/4)), (x, y, -6.5), seg=12, bevel=0.1)); ps.append(cyl(0.64, 0.5, 0.26, '#F3E7D2', (x, y, top-0.02), seg=12, bevel=0.08)); ps += [torus(0.66, 0.12, '#EBD6A4', (x, y, z), (0.05*i, 0, 0), 16, 6) for z in (top-0.62, top-0.42, top-0.22)]
    ps.append(tk.rope([(-W/2+0.5, D/2-0.2, 2.0), (-2, D/2-0.2, 1.1), (2, D/2-0.2, 1.1), (W/2-0.5, D/2-0.2, 2.0)], 0.13)); ps += tk.barrel((-4.9, 2.6, 0), 2.3, 0.95, '#B5651D', 4); ps += tk.crate((2.1, 1.7, 1.3), (-2.7, 3.0, 0), 10, '#E2A45C', 6)
    for i in range(4): ps += tk.put(tk.fishmark(1.25, (0, 0, 0), 0, ('#FF7A3E', '#36C6F0', '#FFD23E', '#FF5C9A')[i], t=0.3), (-3.2+0.36*i, 2.7+0.14*i, 1.5+0.05*i), 0, 70-12*i)
    ps += tk.lantern((-4.9, 2.6, 4.2), 1.0, '#E8323C', 0.35)+[tk.rail([(-5.9, 3.9, 0), (-5.9, 3.9, 4.6)], 0.34, 0.34, '#8A4A22', (0, 1, 0), 0.06, None, 5), tk.rail([(-6.0, 4.0, 4.4), (-4.7, 2.4, 4.4)], 0.26, 0.26, '#8A4A22', (0, 0, 1), 0.05, None, 6)]
    ps += [lathe([(0.52, 0), (0.7, 1.0), (0.76, 1.02), (0.7, 0.98), (0.6, 0.7), (0.02, 0.7)], lambda p: mix('#1C78C8', '#7AD8FF', sm(p[2]/1.0)), (4.9, 2.7, 0), seg=18, cap=False)]+tk.coil((4.5, -2.6, 0.12), 0.75, 3, 0.14)
    ps += [tk.boulder((5.2, 4.2, 5.0), (-7.6, 3.0, -4.6), 21, '#8FA9B8', '#DDEBEE', '#5CC84E'), tk.boulder((3.6, 3.2, 3.6), (7.4, 3.6, -4.4), 27, '#8FA9B8', '#DDEBEE', '#5CC84E')]
    return tk.T(n, ps, floor=None)

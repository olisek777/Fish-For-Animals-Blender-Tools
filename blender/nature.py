# Nature of the harbour town: the pool, the streams, the cliff and the plaza trees. (The mountains moved to peaks.py.)
# Blender units = studs, front -Y, up +Z. Rock palette shared by the whole town: lilac-grey stone, wet dark foot, lit moss.
import math
import numpy as np
import tk, realm
from tk import *
from sculpt import fbm, noise, smv, lerp, nrm
TAU = math.tau
FAR = ('TownTreeA', 'TownTreeB', 'TownTreeC')
LIGHT, BODY, DEEP, WET, MOSS, MOSSL = '#F4E9D0', '#DCCBA9', '#9C8B73', '#93A48C', '#7FB455', '#B8DA70'
BARK, BARKL = '#6B5E6E', '#B9AEBB'
SUNDIR = nrm(np.array([-0.4, -0.5, 0.8]))
def _n(p, s):  # one value of smooth noise at a point, -1..1
    return float(noise(np.array([p], float), s)[0])
# -- pond, streams, cliff ----------------------------------------------------------------------------------------------------------------------
@reg('PondRim')
def pond_rim(name):
    rs = np.random.RandomState(31); lo = tk.LOW; parts = []
    xs = np.linspace(-50, 50, 26 if lo else 51); ys = np.linspace(-13, 13, 14 if lo else 27); X, Y = np.meshgrid(xs, ys, indexing='ij')
    Z = -1.6-0.8*smv((np.hypot(X/50, Y/13)-0.6)/0.4)+0.08*noise(np.stack([X, Y, 0*X], -1)*0.2, 4)  # basin: deepest in the middle, edges fall away under the rim
    Cc = lerp(rgb('#A9D6C4'), rgb('#6FB5AC'), np.clip(0.4+0.6*smv((Y+2)/10)+0.3*smv((np.hypot(X/50, Y/13)-0.8)/0.2), 0, 1))*(1+0.1*noise(np.stack([X, Y, 0*X], -1)*0.6, 7))[..., None]
    P = np.stack([X, Y, Z], -1); Fq = [(i*len(ys)+j, i*len(ys)+j+1, (i+1)*len(ys)+j+1, (i+1)*len(ys)+j) for i in range(len(xs)-1) for j in range(len(ys)-1)]
    floor_ = Part(P.reshape(-1, 3), Fq, np.clip(Cc.reshape(-1, 3), 0, 1), angle=40)
    if np.sum(facenormals(floor_)[:, 2]) < 0: floor_.F = [f[::-1] for f in floor_.F]
    parts.append(floor_)
    # one long low shelf along the terrace side, with the two outlet gaps left open (x ±38.1 .. ±45.9)
    parts.append(realm.block((76.2, 3.0, 0.6), (0, -11.6, 0.0), (0, 0, 0), 17, WET, BODY, 0.1, 0.05))
    for sx in (-1, 1): parts.append(realm.block((4.2, 3.0, 0.6), (sx*47.9, -11.6, 0.0), (0, 0, 0), 18+sx, WET, BODY, 0.1, 0.05))
    # rocks in groups of 2-4 with plants between them, on the sides and the back
    groups = [(-47, 6), (-47, -4), (47, 6), (47, -4), (-30, 11.6), (-18, 11.6), (-6, 11.6), (8, 11.6), (20, 11.6), (32, 11.6)]
    for gi, (gx, gy) in enumerate(groups):
        back = gy > 0; k = int(rs.randint(2, 5))
        for j in range(k):
            x = gx+rs.uniform(-4, 4)*(0 if gx in (-47, 47) else 1)+(0 if gx in (-47, 47) else 0); y = gy+(rs.uniform(-2.5, 2.5) if gx in (-47, 47) else rs.uniform(-1, 1))
            if back and abs(x) < 6: continue
            if back:  # the back boulders frame the fall, up to 5 high
                sz = (rs.uniform(4.4, 6.0), rs.uniform(3.6, 4.6), rs.uniform(4.2, 5.2)); parts.append(boulder(sz, (x, y+1.0, sz[2]/2-1.1), gi*7+j, WET, BODY, MOSS if rs.rand() < 0.5 else None, 1 if lo else 2))
            else:
                sz = (rs.uniform(2.2, 4.2), rs.uniform(2.0, 3.2), rs.uniform(1.8, 2.8)); parts.append(boulder(sz, (x, y, sz[2]/2-0.9), gi*7+j+40, WET if rs.rand() < 0.5 else BODY, LIGHT, MOSS if rs.rand() < 0.5 else None, 1 if lo else 2))
        if rs.rand() < 0.7: parts.append(grass([(gx+rs.uniform(-3, 3), gy+rs.uniform(-1.5, 1.5), 0.0) for _ in range(3)], 4, 1.1, '#3F7A45', MOSSL, gi, 0.07, 0.4))
    for k, (x, y) in enumerate(((-44.5, 9.8), (44.5, -9.8))):  # reeds in two corners
        for i in range(6 if lo else 9):
            q = (x+rs.uniform(-1.5, 1.5), y+rs.uniform(-1.5, 1.5), -0.6)
            parts += realm.cattail(V(q), rs.uniform(4.0, 6.0), (rs.uniform(-0.6, 0.6), rs.uniform(-0.6, 0.6)), '#7D9A4C', DEEP, k*20+i)
    for k in range(9 if lo else 16):  # lily pads on the water, out of the splash
        x, y = rs.uniform(-40, 40), rs.uniform(-7, 6)
        if math.hypot(x, y-7) < 5.5: continue
        parts.append(cyl(0.85, 0.85, 0.05, '#6FAE5A', (x, y, -0.3), (0, 0, rs.uniform(0, TAU)), 9))
    return T(name, parts, floor=None, reach=10.0, dark=0.4, rays=16)
@reg('TownStream')
def stream(name):  # the channel of one side; the same mesh serves both sides of the terrace
    lo = tk.LOW; parts = []; rs = np.random.RandomState(9); ys = np.linspace(-20, 20, 21 if lo else 41)
    bed = np.array([[[x, y, -1.7+0.05*_n((x, y, 0.0), 3)] for y in ys] for x in np.linspace(-3.9, 3.9, 9)])
    parts.append(Part(bed.reshape(-1, 3), [(i*len(ys)+j, i*len(ys)+j+1, (i+1)*len(ys)+j+1, (i+1)*len(ys)+j) for i in range(8) for j in range(len(ys)-1)], np.tile(rgb(WET), (bed.shape[0]*bed.shape[1], 1)), angle=40))
    for side in (-1, 1):  # banks: a rock slope from the bed up to the top at |x| 4.5, wet below the water
        prof = [(3.9, -1.7), (4.0, -0.6), (4.2, -0.1), (4.5, 0.3)]
        G = np.array([[[side*px, y, pz+0.1*_n((px, y, pz), side+5)] for (px, pz) in prof] for y in ys])
        Cb = np.array([[lerp(rgb(WET), rgb(LIGHT), smv((pz+0.6)/0.9)) for (px, pz) in prof] for y in ys])
        parts.append(Part(G.reshape(-1, 3), [(i*len(prof)+j, i*len(prof)+j+1, (i+1)*len(prof)+j+1, (i+1)*len(prof)+j) for i in range(len(ys)-1) for j in range(len(prof)-1)], np.clip(Cb.reshape(-1, 3), 0, 1), angle=40))
        for k, y in enumerate(np.linspace(-18, 18, 7)):  # stones on the bank tops and moss at their feet
            parts.append(boulder((rs.uniform(1.6, 2.2), 2.4, rs.uniform(1.2, 1.8)), (side*(4.5+0.3*rs.rand()), y, 0.1), k+(11 if side > 0 else 50), WET, BODY, MOSS if rs.rand() < 0.6 else None, 1 if lo else 2))
    # the front wall behind the small fall: a stepped wet rock with four ledges the water splashes on, between cut stone jambs
    Fx = np.array([[[x, -20.0, z+0.1*_n((x, -20.0, z), 13)] for z in np.linspace(-13, 0.3, 14 if lo else 26)] for x in np.linspace(-4.5, 4.5, 11)])
    Cx = np.array([[lerp(rgb(WET), rgb(BODY), smv((z+8)/8)) for z in np.linspace(-13, 0.3, 14 if lo else 26)] for x in np.linspace(-4.5, 4.5, 11)])
    parts.append(Part(Fx.reshape(-1, 3), [(i*Fx.shape[1]+j, i*Fx.shape[1]+j+1, (i+1)*Fx.shape[1]+j+1, (i+1)*Fx.shape[1]+j) for i in range(10) for j in range(Fx.shape[1]-1)], np.clip(Cx.reshape(-1, 3), 0, 1), angle=40))
    for k, z in enumerate((-9.6, -6.6, -3.6, -0.6)):
        parts.append(realm.block((8.4, 1.8, 1.2), (0, -20.9, z-0.6), (0, 0, 0.01*k), 60+k, WET, BODY, 0.1, 0.06))
    for sx in (-1, 1): parts.append(realm.block((1.3, 2.2, 13.6), (sx*4.1, -20.9, -6.5), (0, 0, 0), 70+sx, BODY, LIGHT, 0.1, 0.06))
    parts.append(grass([(x, y, 0.3) for x, y in ((-4.2, -12), (4.2, -6), (-4.3, 8), (4.3, 16))], 4, 1.0, '#3F7A45', MOSSL, 5, 0.07, 0.3))
    return T(name, parts, floor=None, reach=8.0, dark=0.45, rays=16)
@reg('TownCliff')
def cliff(name):  # a rock wall that carries the terrace on the outside (+X); foot z = 0; inner side x = -4.5 touches the stream
    lo = tk.LOW; parts = []; rs = np.random.RandomState(4)
    top = lambda y: 14.2+1.1*math.sin(y/6.0)  # terrace edge 13-15.5
    cols = [-23, -17, -10.5, -2, 6.5, 14.5, 23]  # five cracks between six blocks
    rows = [0.0, 3.4, 6.6, 9.8, 12.8]
    for ci in range(6):
        y0, y1 = cols[ci]+0.15, cols[ci+1]-0.15; yc = (y0+y1)/2; wy = y1-y0; tc = top(yc)
        for ri in range(5):
            z0 = rows[ri]; z1 = rows[ri+1] if ri < 4 else tc
            shelf = ri in (1, 3) or (ri == 4)  # every other course sticks out as a ledge
            out = (3.6+rs.uniform(0.5, 1.4)) if shelf and ri < 4 else (3.0 if ri in (0, 2) else 3.2) if ri < 4 else 3.6
            if ri == 4: out = 3.6+rs.uniform(-0.2, 0.4)
            wx = out+4.5; cx = (-4.5+out)/2
            c_, l_ = (BODY, LIGHT) if ri > 0 else (WET, BODY)
            parts.append(realm.block((wx, wy, z1-z0-0.25), (cx, yc, (z0+z1)/2), (0, 0, rs.uniform(-0.015, 0.015)), 100+ci*9+ri, c_, l_, 0.14, 0.1))
            if shelf and ri < 4 and not lo and rs.rand() < 0.8:  # ivy on the ledge lip, grass on the top of it
                parts.append(loft([(out-0.2, yc+rs.uniform(-2, 2), z1-0.2), (out+0.1, yc, z1-2.4), (out-0.1, yc, z1-4.0)], [0.12, 0.1, 0.05], '#4F8A44', None, 4, 6))
        if lo: continue
        parts.append(realm.cluster([((3.2, yc, tc+0.6), (1.9, wy*0.4, 0.9))], 70, 0.6, '#3F7A45', MOSSL, 30+ci, 'round', True, 0.4))
        parts.append(grass([(3.5+rs.uniform(-1, 1), yc+rs.uniform(-wy/3, wy/3), tc+0.1) for _ in range(4)], 4, 1.0, '#3F7A45', MOSSL, 7+ci, 0.07, 0.35))
    for (x, y, sz, sd) in ((6.2, -14.0, 3.0, 5), (7.8, 4.0, 2.4, 6), (6.0, 16.5, 2.0, 8)):  # fallen boulders at the foot
        parts.append(boulder((sz, sz*0.8, sz*0.6), (x, y, sz*0.2), sd, WET, BODY, MOSS if sd == 5 else None, 1 if lo else 2))
    return T(name, parts, floor=0.0, reach=10.0, dark=0.4, rays=16)
# -- plaza trees -------------------------------------------------------------------------------------------------------------------------------
def _pit(seed):  # round stone pit of radius 2.3; grass and flowers inside
    rs = np.random.RandomState(seed); out = []; k = 7 if tk.LOW else 10
    for i in range(k):
        a = TAU*i/k+rs.uniform(-0.1, 0.1); out.append(boulder((1.7+rs.rand()*0.5, 1.5, 0.9), (2.3*math.cos(a), 2.3*math.sin(a), 0.0), seed+i, BODY, LIGHT, MOSS if rs.rand() < 0.4 else None, 1 if tk.LOW else 2))
    inside = [(rs.uniform(-1.8, 1.8), rs.uniform(-1.8, 1.8), 0.0) for _ in range(6 if tk.LOW else 12)]
    out.append(grass(inside, 4, 0.8, '#3F7A45', MOSSL, seed, 0.07, 0.5))
    out += [bloom((x, y, 0.35), 0.22, FLOWERS[i % len(FLOWERS)], (0, 0, 1)) for i, (x, y, z) in enumerate(inside[:5])]
    return out
def _leaf(base, t, n, L, W, col, back_col):  # a pointed oval, folded a little along its middle, visible from both sides
    s = nrm(np.cross(t, n)); pts = [V(base)]; C = [col]
    for k in range(1, 5):
        u = k/5; c = V(base)+t*L*u+n*(0.12*W*math.sin(math.pi*u)); w = W*math.sin(math.pi*u)**0.8*0.9+0.02
        pts += [c-s*w, c+s*w]; C += [col*0.92, col*0.92]
    pts.append(V(base)+t*L); C.append(col*1.05)
    F = [(0, 1, 2)]+[(1+2*(k-1), 1+2*k, 2+2*k, 2+2*(k-1)) for k in range(1, 4)]+[(8, 9, 7)]
    VV = np.array(pts); p = Part(VV, F, np.clip(np.array(C), 0, 1), angle=60)
    if np.dot(facenormals(p)[0], n) < 0: p.F = [f[::-1] for f in p.F]
    p.N = np.tile(nrm(n), (len(VV), 1)); p.leaf = True; p.thin = True
    return [p]
def _lobe(c, r, tone, trunk_xy, seed, leaf, per):  # one round lobe: a dark round body, leaves lying like fish scales on it, a few sprays below
    dk, md, lt = [rgb(t) for t in tone]; rs = np.random.RandomState(seed); c = V(c); per = per*(0.35 if tk.LOW else 1.0)
    parts = [ball(c, r*0.96, dk, None, 6 if tk.LOW else 10, 4 if tk.LOW else 6)]; tx = V(trunk_xy[0], trunk_xy[1], 0)
    for i in range(int(per*r*r)):
        d = nrm(rs.normal(size=3))
        if d[2] > 0.8: continue
        t = V(0, 0, -1)-d*d[2]
        if np.linalg.norm(t) < 0.3: continue
        t = nrm(t); a = rs.uniform(-0.35, 0.35); t = nrm(t*math.cos(a)+np.cross(d, t)*math.sin(a))
        L = rs.uniform(*leaf); p = c+d*r*0.98; base = p-t*L*0.3
        hz = np.clip((p[2]-c[2]+r)/(2*r), 0, 1); lit = max(0.0, float(d@SUNDIR)); k = 0.55*hz+0.45*lit+rs.uniform(-0.12, 0.12)
        col = lt if k > 0.62 else md if k > 0.34 else dk
        out = nrm(V(c[0]-tx[0], c[1]-tx[1], 0)+V(1e-6, 0, 0)); dxy = nrm(V(d[0], d[1], 0)+V(1e-9, 0, 0))
        side = 0.82+0.18*float(np.clip(0.5+0.5*(dxy@out), 0, 1))  # the trunk side of a lobe is the darker one
        parts += _leaf(base, t, d, L, L*0.42, np.clip(col*side, 0, 1), [0.82, 0.82, 0.82])
    for i in range(0 if tk.LOW else (3 if r > 1.7 else 1)):  # hanging sprays break the lower outline
        q = c+V(rs.uniform(-0.6, 0.6)*r, rs.uniform(-0.6, 0.6)*r, -r*0.82)
        for k in range(4): L = rs.uniform(*leaf)*0.9; parts += _leaf(q-V(0, 0, k*0.55), V(0, 0, -1), nrm(V(rs.normal(), rs.normal(), 0)+V(1e-6, 0, 0)), L, L*0.38, np.clip(md*(0.95-0.07*k), 0, 1), [0.8, 0.8, 0.8])
    return parts
def _tree(name, trunk, tr, lobes, tone, leaf, per, seed, spots, limb_pick=3):
    ps = [realm.bark(trunk, tr, BARK, 9, 14, 1.5, BARKL)]; tip = V(trunk[-1])
    for k in range(4):  # four roots grip the pit
        a = TAU*k/4+0.4+0.3*math.sin(k); ps.append(realm.bark([(math.cos(a)*0.5, math.sin(a)*0.5, 0.2), (math.cos(a)*1.5, math.sin(a)*1.5, 0.15), (math.cos(a)*2.4, math.sin(a)*2.4, -0.05)], [0.55, 0.3, 0.1], BARK, 6, 8, 1, BARKL))
    big = sorted(lobes, key=lambda l: -l[1])[:limb_pick]
    for c, r in big:  # limbs reach up into the lobes
        m = (tip+V(c))/2; m[2] = max(m[2], trunk[-2][2]+0.4); ps.append(realm.bark([tip-V(0, 0, 0.6), V(m[0], m[1], m[2]), V(c)*0.75+tip*0.25], [0.42, 0.26, 0.1], BARK, 6, 8, 1, BARKL))
    for i, (c, r) in enumerate(lobes): ps += _lobe(c, r, tone, (trunk[-1][0], trunk[-1][1]), seed+i*13, leaf, per)
    return sway(T(name, ps, _pit(seed), floor=0.0, reach=8.0, dark=0.42, rays=18), spots)
@reg('TownTreeA')
def tree_a(name):  # broad and round, the trunk one S-curve like a rolling wave
    lobes = [((0, 0, 11.8), 3.2), ((-3.3, 0.8, 12.2), 2.4), ((3.6, -0.4, 11.2), 2.6), ((-1.3, -2.9, 10.2), 1.9), ((1.8, 2.3, 13.6), 2.2), ((-4.5, -1.3, 9.3), 1.4), ((4.7, 1.3, 9.6), 1.3), ((0.3, 3.5, 9.7), 1.3)]
    trunk = [(0, 0, -0.5), (0.5, 0.3, 2.6), (-0.4, -0.2, 6.0), (0.3, 0.2, 8.8), (0, 0, 10.5)]
    return _tree(name, trunk, [1.0, 0.6, 0.45, 0.4, 0.3], lobes, ('#2F7A3C', '#5DB04A', '#B5E068'), (0.7, 1.1), 16, 21, [(0, 0, 10), (3.6, 1.2, 11), (-3.6, -1.2, 11), (1, -3.2, 12), (-1, 3, 12)])
@reg('TownTreeB')
def tree_b(name):  # pink blossom, an umbrella of cloud layers
    lobes = [((0, 0, 10.2), 2.6), ((2.5, 0.8, 10.5), 1.8), ((-2.4, -0.6, 10.8), 1.8), ((0.2, 1.8, 12.4), 1.8), ((-0.6, -1.4, 12.4), 1.3), ((1.3, -0.7, 13.6), 1.0), ((0.5, 0.3, 8.9), 1.4)]
    trunk = [(0, 0, -0.5), (-0.2, 0, 3.0), (0.2, 0, 6.2), (0, 0, 8.2)]
    return _tree(name, trunk, [0.9, 0.5, 0.4, 0.3], lobes, ('#D9637C', '#FF9DAC', '#FFDFDA'), (0.5, 0.8), 24, 32, [(0, 0, 10), (3.5, 0.6, 11), (-3.5, -0.6, 11), (0.4, 0, 12.5)])
@reg('TownTreeC')
def tree_c(name):  # tall and slim, layered crown like fish scales, blue-green
    lobes = [((0, 0, 9.6), 1.9), ((0.6, 0.2, 10.8), 2.0), ((-0.5, -0.3, 12.0), 2.1), ((0.4, 0.1, 13.2), 1.8), ((-0.3, 0.2, 14.2), 1.6), ((0.2, 0, 15.2), 1.2), ((0.2, 0, 15.6), 0.9), ((-1.0, 0.5, 11.4), 1.4)]
    trunk = [(0, 0, -0.5), (0.2, 0, 4.0), (-0.1, 0, 9.0), (0.1, 0, 12.0)]
    return _tree(name, trunk, [0.8, 0.45, 0.35, 0.22], lobes, ('#2C6F6A', '#4FB0A0', '#A6E6D2'), (0.6, 0.9), 18, 41, [(0, 0, 10), (2.5, 0.5, 12), (-2.5, -0.5, 12), (0, 1.5, 14)])

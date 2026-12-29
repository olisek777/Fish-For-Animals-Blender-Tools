# Boats, the lighthouse, harbour gear, water pieces and the gull of the harbour town (tag boat).
# Space: Blender, front -Y, up +Z, 1 unit = 1 stud. Boats and gear stand on z = 0 (the boats float: origin on the water line).
# Water pieces and the gull are plain Models, normalised to a unit box per axis: the game stretches them (see the game source).
import math, numpy as np
import tk
from tk import *
from kit import Model, Part, V, norm, catmull, loft, ball, lathe, cyl, torus, blade, rgb, mix, sm
TAU = math.tau
FAR = ('BoatSail', 'BoatTrawler', 'Lighthouse')  # light copies for phones and distance
WHITE_WATER, SHADE_WATER = '#FFFFFF', '#D6E8EF'
def part(VV, F, C, W=None, angle=60, layer='body'): return Part(np.array(VV, float), [tuple(f) for f in F], np.array(C, float), W, layer, False, angle)
def cols(VV, fn): return np.array([fn(v) for v in VV], float)
def two_sided(F): return list(F)+[tuple(reversed(f)) for f in F]
def unit(ps):  # every axis of the whole piece runs -0.5..0.5, centred on the origin
    P = np.concatenate([p.V for p in ps]); lo, hi = P.min(0), P.max(0); c = (lo+hi)/2; s = np.where(hi-lo > 1e-9, hi-lo, 1.0)
    for p in ps: p.V = (p.V-c)/s
    return ps
def model(name, ps): m = Model(name); m.add(*ps); return m
def zipper(O, I):  # triangles that join two loops (outer n points, inner m points), both in the same order
    n, m = len(O), len(I); out = []; i = j = 0
    while i < n or j < m:
        if j >= m or (i < n and i/n <= j/m): out.append((O[i % n], O[(i+1) % n], I[j % m])); i += 1
        else: out.append((I[j % m], I[(j+1) % m], O[i % n])); j += 1
    return out
def face_sign(VV, tris):  # total normal of a triangle list
    s = np.zeros(3)
    for a, b, c in tris: s += np.cross(VV[b]-VV[a], VV[c]-VV[a])
    return s
def hash1(i, k=0.0): return (math.sin(i*12.9898+k*78.233)*43758.5453) % 1.0
# -- water ---------------------------------------------------------------------------------------------------------------------------------
@reg('FallSheet')
def fallsheet(n):  # curtain of water: vertical folds, a bent lip at the top, a frayed lower edge; both sides
    N, M = 15, 13; VV, C = [], []
    def fold(u): return 0.08*math.sin(u*TAU*2.6+0.4) + 0.05*math.sin(u*TAU*5.3+1.9) + 0.02*math.sin(u*TAU*11.7)
    for i in range(N):
        u = i/(N-1); x = u-0.5
        zb = -0.5 if i % 4 == 2 else -0.5+0.15+0.1*abs(math.sin(i*2.3))  # every fourth strand is a long tongue
        for j in range(M):
            t = j/(M-1); z = 0.5+(zb-0.5)*t; h = 0.5-z
            lip = -0.25*(1-math.cos((1-min(h/0.2, 1))*math.pi/2))  # the top edge curls forward over the lip
            y = lip+fold(u)+0.03*math.sin(t*3.0+i)*t
            VV.append((x, y, z)); C.append(mix(WHITE_WATER, SHADE_WATER, min(1, max(0, (0.5-z)*0.35+0.15*t))))
    F = []
    for i in range(N-1):
        for j in range(M-1):
            a, b, c, d = i*M+j, (i+1)*M+j, (i+1)*M+j+1, i*M+j+1; F.append((a, b, c, d))
    m = model(n, unit([part(VV, two_sided(F), C)])); m.view = [((0, 0, 0), 0.8, 0, 0), ((0, 0, 0), 0.8, 70, 12)]
    return m
@reg('FallStreak')
def fallstreak(n):  # one strand of falling water: a lens, pointed at both ends
    pts = [(0, 0, -0.5), (0, 0, -0.25), (0, 0, 0), (0, 0, 0.25), (0, 0, 0.5)]; rad = [0.012, 0.13, 0.2, 0.13, 0.012]
    p = loft(pts, rad, lambda q, *a: mix(WHITE_WATER, SHADE_WATER, 0.35*sm(q[2]+0.5)), None, 4, 6)
    return model(n, unit([p]))
@reg('FoamPuff')
def foampuff(n):  # lumpy ball of foam
    rng = np.random.RandomState(5); p = ball((0, 0, 0), (0.5, 0.5, 0.5), lambda q: mix(WHITE_WATER, SHADE_WATER, sm(-q[2]*1.2+0.2)), None, 9, 6)
    k = 1+0.22*rng.uniform(-1, 1, len(p.V)); p.V = p.V*k[:, None]
    return model(n, unit([p]))
@reg('FoamStreak')
def foamstreak(n):  # flat fleck of foam with lobes and a hole; lies in the XY plane, Z is the thickness
    O = [(0.5*(0.72+0.28*math.cos(3*TAU*k/12))*math.cos(TAU*k/12)*1.3, 0.5*(0.72+0.28*math.cos(3*TAU*k/12))*math.sin(TAU*k/12)*0.7, 0.05) for k in range(12)]
    I = [(0.1+0.14*math.cos(TAU*k/6), 0.1*math.sin(TAU*k/6)*0.8, 0.05) for k in range(6)]
    VV = O+I; Ob = [(x, y, -0.05) for x, y, _ in O]; Ib = [(x, y, -0.05) for x, y, _ in I]; VV = VV+Ob+Ib
    top = zipper(list(range(12)), list(range(12, 18))); bot = zipper(list(range(18, 30)), list(range(30, 36)))
    if face_sign(np.array(VV), top)[2] < 0: top = [t[::-1] for t in top]
    if face_sign(np.array(VV), bot)[2] > 0: bot = [t[::-1] for t in bot]
    p = part(VV, top+bot, [mix(WHITE_WATER, SHADE_WATER, 0.25*(v[2] < 0)) for v in VV])
    return model(n, unit([p]))
# -- the gull ------------------------------------------------------------------------------------------------------------------------------
@reg('Gull')
def gull(n):  # real size: body 1.6 long, wing span 4; bones Root, WingL, WingR at the shoulders; front -Y
    m = Model(n); m.bone('Root', None, (0, 0, 0)); m.bone('WingL', 'Root', (0.25, 0, 0.05)); m.bone('WingR', 'Root', (-0.25, 0, 0.05))
    body = ball((0, 0, 0.02), (0.36, 0.78, 0.36), lambda q: mix('#FBFBF7', '#D9E0E6', sm(q[2]*1.4)), None, 10, 7)
    head = ball((0, -0.92, 0.2), (0.27, 0.3, 0.27), '#FBFBF7', None, 10, 6)
    tail = ball((0, 0.94, 0.04), (0.2, 0.3, 0.1), lambda q: mix('#FBFBF7', '#AEBBC6', sm(q[1]*1.2-0.6)), None, 8, 5)
    beak = loft([(0, -1.1, 0.18), (0, -1.42, 0.12)], [(0.09, 0.09, 0.09), (0.025, 0.025, 0.025)], '#F5C040', None, 6, 6)
    eyes = [ball((s*0.14, -1.0, 0.3), 0.035, '#15191F', None, 6, 4) for s in (-1, 1)]
    parts = [body, head, tail, beak]+eyes
    for p in parts: p.W = [{'Root': 1.0}]*len(p.V)
    for side, bone, sign in (('L', 'WingL', 1), ('R', 'WingR', -1)):
        st = [0.0, 0.25, 0.5, 0.75, 1.0]; VV, FF, W, C = [], [], [], []
        for k, s in enumerate(st):
            x = sign*(0.25+1.75*s); chord = 0.9*(1-0.4*s); zc = 0.03*s+0.25*s*s
            lead, trail = -chord*0.55+0.1*s, chord*0.45+0.22*s*s
            for c_, y in enumerate((lead, (lead+trail)/2, trail)):
                VV.append((x, y, zc)); tipc = mix('#B9C6CF', '#3A4655', sm((s-0.45)*1.8)); C.append(mix(tipc, '#8D9AA6', 0.35*(c_ == 2)))
                W.append({bone: 1.0} if k > 0 else {'Root': 0.5, bone: 0.5})
        for k in range(len(st)-1):
            for c_ in range(2):
                a = k*3+c_; FF.append((a, a+3, a+4, a+1))
        wing = part(VV, two_sided(FF), C, W)
        parts.append(wing)
    m.add(*parts); return m
# -- hulls: strakes follow the curve of the shell; each strake is a band of boards with a thickness and an inner face ---------------------
def hull_point(s, t, side, L, B, zk, zg, bow):  # s 0 bow .. 1 stern, t 0 keel .. 1 gunwale, side +-1 -> point and its axis point
    y = -L/2+s*L; bc = max(0.0, (0.3-s)/0.3)**2; y -= 0.6*bc
    w = B/2*max(0.04, math.sin(math.pi*s)**0.6)
    q = abs(2*s-1)**2; zkk = zk[0]+(zk[1]-zk[0])*q; zgg = zg[0]+(zg[1]-zg[0])*q+bow*bc; D = zgg-zkk
    return np.array([side*w*math.sin(t*math.pi/2), y, zkk+D*(1-math.cos(t*math.pi/2))]), np.array([0.0, y, zkk+0.5*D])
def solid(c, n): return np.tile(rgb(c), (n, 1))
def hull(L, B, zk, zg, bow, bands, nst=14, K=3, th=0.1, inner=WOOD):
    out = []; rims = []
    for (t0, t1, col) in bands:
        for side in (1, -1):
            O = np.zeros((nst+1, K+1, 3)); I = np.zeros((nst+1, K+1, 3)); A = np.zeros((nst+1, 3))
            for i in range(nst+1):
                for k in range(K+1):
                    P, ax = hull_point(i/nst, t0+(t1-t0)*k/K, side, L, B, zk, zg, bow); nn = P-ax; nn = nn/max(np.linalg.norm(nn), 1e-9)
                    O[i, k] = P; I[i, k] = P-th*nn; A[i] = ax
            ix = lambda i, k: i*(K+1)+k; VO = O.reshape(-1, 3); VI = I.reshape(-1, 3); FO, FI = [], []
            for i in range(nst):
                for k in range(K):
                    q = (ix(i, k), ix(i+1, k), ix(i+1, k+1), ix(i, k+1)); nv = np.cross(VO[q[1]]-VO[q[0]], VO[q[2]]-VO[q[0]]); ref = (A[i]+A[i+1])/2
                    FO.append(q if np.dot(nv, VO[list(q)].mean(0)-ref) >= 0 else q[::-1])
                    r = tuple(j+len(VO) for j in q); nv = np.cross(VI[q[1]]-VI[q[0]], VI[q[2]]-VI[q[0]])
                    FI.append(q if np.dot(nv, VI[list(q)].mean(0)-ref) <= 0 else q[::-1])
            out.append(part(VO, FO, solid(col, len(VO)), None, 60)); out.append(part(VI, FI, solid(inner, len(VI)), None, 60))
            VR = np.vstack([VO, VI]); off = len(VO); R = []
            for k in (0, K):
                for i in range(nst): R.append((ix(i, k), ix(i+1, k), ix(i+1, k)+off, ix(i, k)+off))
            for i in (0, nst):
                for k in range(K): R.append((ix(i, k), ix(i, k+1), ix(i, k+1)+off, ix(i, k)+off))
            rims.append(part(VR, two_sided(R), solid(col, len(VR)), None, 60))
    return out+rims
def gunwale(L, B, zk, zg, bow, c, w=0.3, h=0.26, nst=10):  # a rounded rail along each gunwale, bow to stern
    out = []
    for side in (1, -1):
        pts = []
        for s in np.linspace(0.04, 0.96, nst):
            P, ax = hull_point(s, 1.0, side, L, B, zk, zg, bow); pts.append(P+np.array([side*0.02, 0, h*0.25]))
        out.append(rail(pts, w, h, c, (0, 0, 1), 0.12, None, 11+(side > 0), None, 0.0, 1.1, 0.0, 'body', True))
    return out
def fish_head(at, s=1.0, c=GOLD):  # carved fish at the bow, head to -Y
    x, y, z = at
    ps = [ball((0, y, z), (0.42*s, 1.5*s, 0.45*s), lambda q: mix(c, GOLDD, sm(-q[2]*2+0.2)), None, 10, 6),
          blade([(0, y+1.3*s, z), (0, y+2.2*s, z+0.5*s), (0, y+3.0*s, z+0.95*s)], [0.16*s, 1.0*s, 0.3*s], (1, 0, 0), c, None, 0.12*s, 8, 4),
          ball((s*0.24, y-1.0*s, z+0.2*s), 0.14*s, '#FFF7E6', None, 6, 4), ball((-s*0.24, y-1.0*s, z+0.2*s), 0.14*s, '#FFF7E6', None, 6, 4),
          ball((s*0.3, y-1.02*s, z+0.2*s), 0.07*s, '#1B2638', None, 5, 4), ball((-s*0.3, y-1.02*s, z+0.2*s), 0.07*s, '#1B2638', None, 5, 4)]
    return ps
# -- the rowing boat -------------------------------------------------------------------------------------------------------------------------
@reg('BoatRow')
def boat_row(n):  # clinker rowing boat in warm wood with a teal gunwale, two oars, a rope coil and a small lantern
    L, B = 8.5, 3.6; zk, zg, bow = (-0.55, -0.35), (0.7, 0.9), 0.3
    lo = tk.LOW; bands = [(0.0, 0.2, WOOD), (0.2, 0.4, WOODL), (0.4, 0.6, WOOD), (0.6, 0.8, WOODL), (0.8, 1.0, WOOD)]
    ps = hull(L, B, zk, zg, bow, bands, 6 if lo else 8, 1 if lo else 2, 0.07, WOODL)
    ps += gunwale(L, B, zk, zg, bow, TEAL, 0.3, 0.13, 7 if lo else 9)
    for yy in (-1.6, 1.8):  # thwarts
        ps.append(rail([(-1.5, yy, 0.8), (1.5, yy, 0.8)], 0.3, 0.2, WOODD, (0, 1, 0), 0.06, None, 4))
    for side in (1, -1):
        ps.append(rail([(side*0.6, -1.5, 1.45), (side*2.0, -1.6, 1.0), (side*3.2, -1.9, 0.45)], 0.14, 0.14, WOODL, (0, 0, 1), 0.05, 6, 21+(side > 0)))
        ps.append(blade([(side*3.2, -1.9, 0.45), (side*4.0, -2.0, 0.3), (side*4.5, -2.0, 0.22)], [0.1, 0.36, 0.06], (0, 0, 1), WOODL, None, 0.05, 8, 4))
    ps += small(*coil((0.4, 2.3, 0.95), 0.45, 2, 0.1))
    ps.append(rail([(0, 3.7, 0.6), (0, 3.7, 2.4)], 0.09, 0.09, WOODD, (1, 0, 0), 0.03, 3, 5))
    ps += lantern((0, 3.7, 2.45), 0.55, CORALD, 0.5, 2)
    m = T(n, ps, floor=None); m.view = [((0, 0, 0.5), 5.5, 35, 22), ((0, 0, 0.5), 5.5, 110, 6), ((0, 0, 1.0), 2.4, 20, 40)]
    return m
# -- the gaffer -----------------------------------------------------------------------------------------------------------------------------
TEAL_A, TEAL_B = '#1F776F', '#247F76'
@reg('BoatSail')
def boat_sail(n):  # small gaffer: teal hull with a cream strake, half-set coral and cream sail with scales, carved fish at the bow
    lo = tk.LOW; L, B = 15.0, 5.5; zk, zg, bow = (-0.9, -0.5), (1.1, 1.7), 1.1; ym = -0.6
    bands = [(0.0, 0.25, TEAL_A), (0.25, 0.5, TEAL_B), (0.5, 0.7, TEAL_A), (0.7, 0.78, CREAM), (0.78, 1.0, TEAL_B)]
    ps = hull(L, B, zk, zg, bow, bands, 6 if lo else 14, 1 if lo else 3, 0.1, WOODL)
    ps += gunwale(L, B, zk, zg, bow, WOOD, 0.3, 0.26, 6 if lo else 10)
    ps.append(planks((2.0, -4.2, 0.35), (0, 8.4, 0), (-4.0, 0, 0), 4 if lo else 7, 0.22, WOOD, 0.05, 2))
    ps.append(rail([(0, ym, 0.4), (0, ym, 17.0)], 0.22, 0.22, WOODD, (0, 1, 0), 0.05, None, 3))  # mast
    ps.append(rail([(0, ym, 2.6), (0, ym+5.0, 2.5)], 0.18, 0.18, WOOD, (1, 0, 0), 0.05, None, 5))  # boom
    ps.append(rail([(0, ym, 13.0), (0, ym+4.4, 12.6)], 0.16, 0.16, WOOD, (1, 0, 0), 0.05, None, 6))  # gaff
    A, Bc, Cc, D = V(0, ym, 2.6), V(0, ym+5.0, 2.6), V(0, ym+4.4, 12.6), V(0, ym, 13.0); vmax = 0.62; nu, nv = (4, 5) if lo else (10, 12)
    P = lambda u, v: (1-v*vmax)*((1-u)*A+u*Bc)+v*vmax*((1-u)*D+u*Cc)+V(0.8*math.sin(math.pi*u)*(0.6+0.4*v*vmax), 0, 0)
    VV = [P(i/nu, j/nv) for i in range(nu+1) for j in range(nv+1)]; ix = lambda i, j: i*(nv+1)+j; F, FC = [], []
    for i in range(nu):
        for j in range(nv):
            F.append((ix(i, j), ix(i+1, j), ix(i+1, j+1), ix(i, j+1)))
            u, v = (i+0.5)/nu, (j+0.5)/nv; row = int(v*7.0); cell = (u*5.0+(0.5 if row % 2 else 0.0)) % 1.0; sc = (v*7.0) % 1.0
            dome = math.sqrt(max(0.0, 1.0-(2.0*cell-1.0)**2))  # each scale is an arch: coral at its foot, cream where the next one covers it
            FC.append(rgb(CORAL) if sc < 0.1+0.5*dome else rgb(CREAM))
    sail = part(VV, F, solid(CREAM, len(VV)), None, 60); sail.F = two_sided(F); sail.FC = np.array(FC+FC)
    ps.append(sail)
    top0, top1 = P(0.0, 1.0), P(1.0, 1.0)
    ps.append(loft([top0, top1], [0.36, 0.36], CORAL, None, 4 if lo else 6, 6))  # the furled part of the sail along the gaff
    for side in (1, -1):  # shrouds from the mast head to the gunwales
        g, _ = hull_point(0.46, 1.0, side, L, B, zk, zg, bow); ps.append(rope([V(0, ym, 16.4), g+V(0, 0, 0.1)], 0.07, ROPE, None, 4))
    g0, _ = hull_point(0.02, 1.0, 1, L, B, zk, zg, bow); ps.append(rope([V(0, ym, 16.4), g0+V(0, 0, 0.05)], 0.07, ROPE, None, 4))  # forestay
    ps.append(blade([(0, ym, 16.6), (0, ym-0.9, 16.4), (0, ym-2.0, 16.7)], [0.35, 0.5, 0.1], (1, 0, 0), CORAL, None, 0.06, 6, 3))  # pennant
    ps.append(cyl(0.5, 0.58, 0.85, CREAM, (0.9, 2.5, 0.35), (0, 0, 0), 8 if lo else 12, 0.06))  # bucket on the deck
    ps.append(torus(0.5, 0.05, IRON, (0.9, 2.5, 1.2), (math.pi/2, 0, 0), 8 if lo else 12, 4))
    for i, s in enumerate((0.25, 0.62)):  # floats hanging on the gunwales
        for side in (1, -1):
            g, _ = hull_point(s, 1.0, side, L, B, zk, zg, bow); f = g+V(side*0.55, 0, -0.35)
            ps.append(ball(f, 0.32, CORAL if (i+(side > 0)) % 2 else CREAM, None, 8, 5)); ps.append(rope([g+V(0, 0, 0.05), f+V(0, 0, 0.3)], 0.05, ROPE, None, 3))
    ps.append(rail([(0, 6.6, 0.9), (0, 8.7, 1.3)], 0.18, 0.18, WOOD, (1, 0, 0), 0.05, None, 7))  # tiller
    ps += fish_head((0, -7.6, 2.4), 1.0, GOLD)
    m = T(n, ps, floor=None); m.view = [((0, 0, 4.0), 11, 35, 14), ((0, 0, 4.0), 11, 100, 5), ((0, 0, 4.0), 11, 0, 20)]
    return m
# -- the trawler -----------------------------------------------------------------------------------------------------------------------------
@reg('BoatTrawler')
def boat_trawler(n):  # chubby working boat: navy hull, cream wheelhouse with a coral scale roof, net drum, crane, lamps, crates, tyre fenders
    lo = tk.LOW; L, B = 20.0, 7.5; zk, zg, bow = (-0.9, -0.6), (2.0, 2.4), 0.8
    bands = [(0.0, 0.3, NAVYD), (0.3, 0.6, NAVY), (0.6, 0.8, NAVYD), (0.8, 1.0, NAVY)]
    ps = hull(L, B, zk, zg, bow, bands, 6 if lo else 14, 1 if lo else 3, 0.12, WOODD)
    ps += gunwale(L, B, zk, zg, bow, WOOD, 0.36, 0.32, 6 if lo else 10)
    ps.append(planks((3.0, -8.2, 1.1), (0, 16.2, 0), (-6.0, 0, 0), 5 if lo else 9, 0.28, WOOD, 0.05, 4))  # deck
    ps.append(cube((5.0, 4.0, 2.6), (0, 3.6, 2.7), (0, 0, 0), PLASTER, 0.14, 8))  # wheelhouse
    for s in (-1, 1): ps += put(window(1.3, 1.1, (0, 0, 0), 0, TIMBERD, True, (1, 1), True, None, 0.0, None, 10+s), (s*1.25, 1.45, 3.0), 0)
    roof, S = gable(2.9, 3.9, 5.6, 1.1, 6.1, (CORAL, CORALD, CORALL), 0.8, 0.3, 0.3, 0.6, TIMBERD, 2, 0.8, True, CORALD)
    ps += roof
    ps.append(cyl(1.0, 1.0, 6.0, WOOD, (-3.0, -1.2, 2.2), (0, math.pi/2, 0), 8 if lo else 12))  # net drum on the axis
    ps += [cyl(1.3, 1.3, 0.25, IRON, (-3.2, -1.2, 2.2), (0, math.pi/2, 0), 8 if lo else 12), cyl(1.3, 1.3, 0.25, IRON, (2.95, -1.2, 2.2), (0, math.pi/2, 0), 8 if lo else 12)]
    ps += small(*net((-2.8, -2.3, 3.6), (2.8, -2.3, 3.6), 1.7, 9, 5, '#CFE3DA'))
    ps.append(rail([(0, -5.6, 1.4), (0, -5.6, 10.6)], 0.34, 0.34, WOODD, (1, 0, 0), 0.08, 4, 12))  # crane mast
    ps.append(rail([(0, -5.6, 10.6), (0, -8.8, 10.8)], 0.24, 0.24, WOODD, (1, 0, 0), 0.06, 3, 13))  # boom
    ps.append(rope([V(0, -8.7, 10.7), V(0, -8.7, 5.8)], 0.06, ROPE, None, 4))  # hook line
    ps.append(torus(0.35, 0.08, IRON, (0, -8.7, 5.5), (math.pi/2, 0, 0), 8 if lo else 12, 5, arc=0.8))
    ps.append(rope([V(0, -5.6, 10.6), V(0, -2.4, 3.6)], 0.06, ROPE, None, 3))  # stay from the crane to the wheelhouse
    ps += small(*crate((2.2, 1.8, 1.6), (-1.6, 6.6, 1.3), 4, WOODL, 21), *crate((2.0, 1.7, 1.5), (1.9, 6.9, 1.3), -6, WOODL, 22), *crate((1.8, 1.6, 1.4), (0.2, 7.0, 2.9), 10, WOODL, 23))  # crates on the stern deck
    for side in (1, -1):
        for s in (0.25, 0.7):
            g, _ = hull_point(s, 1.0, side, L, B, zk, zg, bow)
            ps.append(torus(0.62, 0.26, '#3A3F46', g+V(side*0.35, 0, -0.9), (0, math.pi/2, 0), 8 if lo else 12, 6))  # tyre fender
        ps += small(*lantern((side*3.0, -1.3, 3.9), 0.7, CORALD, 0.4, 3+(side > 0)))
    m = T(n, ps, floor=None); m.view = [((0, 0, 3.5), 15, 35, 14), ((0, 0, 3.5), 15, 120, 6), ((0, 0, 3.5), 14, 0, 26)]
    return m
# -- the lighthouse --------------------------------------------------------------------------------------------------------------------------
@reg('Lighthouse')
def lighthouse(n):  # bent tapered tower with a spiral of coral scales on cream, gallery, glowing lantern room, gold ring, fish vane; rock islet, hut, jetty
    lo = tk.LOW; H = 28.0
    bend = lambda z: 2.0*(z/H)**2.2; rad = lambda z: 3.3-1.25*(z/H)**1.3
    ps = [rock((17.0, 17.0, 3.4), lambda p: mix(STONE, STONEL, sm((p[2]-0.2)/1.4))*np.array([1, 1, 1])*(1-0.25*sm((p[2]-0.8)/0.6))+0.25*sm((p[2]-0.8)/0.6)*rgb(MOSS), 2, 2 if lo else 3, 0.3, (0, 0, -0.9), (0, 0, 0), True)]
    ps.append(cube((5.2, 3.8, 2.9), (6.4, -2.9, 2.6), (0, 0, 0), PLASTER, 0.14, 31))  # keeper's hut
    roof, _ = gable(2.5, 5.1, 6.4, -4.9, -1.0, (CORAL, CORALD, CORALL), 0.6, 0.25, 0.25, 0.4, TIMBERD, 4, 0.5, True, CORALD)
    ps += put(roof, (6.4, 0, 0))
    ps.append(door(1.2, 2.4, (6.4, -4.86, 1.2), 0, NAVY, TIMBERD, 0.5, 3))
    ps.append(rail([(-6.0, 1.2, 0.1), (-8.9, 1.2, 0.1)], 0.3, 0.3, WOODD, (0, 1, 0), 0.04, 2, 8))  # jetty joists in the water
    ps.append(planks((-6.0, 1.2, 1.3), (-2.9, 0, 0), (0, -2.4, 0), 3 if lo else 4, 0.22, WOOD, 0.04, 9))
    for yy in (1.2, -1.2): ps.append(rail([(-8.9, yy, 0.0), (-8.9, yy, 1.4)], 0.2, 0.2, WOODD, (0, 1, 0), 0.05, None, 10))
    pts = [V(bend(z), 0, z) for z in np.linspace(0, H, 9)]
    def scale_at(q):  # crisp coral scales in staggered rows wound round the tower: a spiral of scales
        th = math.atan2(q[1], q[0]-bend(q[2])); row = int(q[2]*0.9); cell = ((th/TAU)*18.0+(0.5 if row % 2 else 0.0)) % 1.0; sc = (q[2]*0.9) % 1.0
        dome = math.sqrt(max(0.0, 1.0-(2.0*cell-1.0)**2))
        return rgb(CORAL) if sc < 0.06+0.34*dome else rgb(PLASTER)
    tower = loft(pts, [(rad(z),)*3 for z in np.linspace(0, H, 9)], lambda q, *a: scale_at(q), None, 12 if lo else 32, 16 if lo else 48)
    tower.FC = np.array([scale_at(tower.V[list(f)].mean(0)) for f in tower.F])
    ps.append(tower)
    ps.append(door(2.1, 3.4, (bend(0)*0.0, -rad(0)-0.05, 1.5), 0, NAVY, TIMBERD, 0.8, 5))
    for z in (9.0, 18.0):
        ps += put(porthole(0.46, (0, 0, 0), 0, GOLD, True, 3), (bend(z), -rad(z)-0.03, z+1.0), 0)
    gx = bend(H)
    ps.append(cyl(3.6, 3.4, 0.7, WOODD, (bend(H), 0, H-0.4), (0, 0, 0), 12 if lo else 20, 0.1))  # gallery floor
    ps.append(torus(3.2, 0.14, WOODL, (bend(H), 0, H+0.9), (0, 0, 0), 12 if lo else 24, 6))  # gallery rail
    for k in range(8 if lo else 16):
        a = TAU*k/(8 if lo else 16); ps.append(cyl(0.08, 0.08, 1.1, IRON, (bend(H)+3.2*math.cos(a), 3.2*math.sin(a), H+0.3), (0, 0, 0), 4, 0.0))
    ps.append(cyl(2.3, 2.3, 0.4, IRON, (gx, 0, H+0.1), (0, 0, 0), 8 if lo else 12))  # lantern room sill
    for k in range(8):
        a = TAU*k/8; ps.append(cyl(0.11, 0.11, 3.5, IRON, (gx+2.15*math.cos(a), 2.15*math.sin(a), H+0.5), (0, 0, 0), 4, 0.0))
    ps.append(cyl(2.0, 2.0, 3.0, '#FFF0C0', (gx, 0, H+0.6), (0, 0, 0), 8, 0.0, layer='glow'))  # the lamp, the glow heart
    ps.append(torus(2.45, 0.16, GOLD, (gx, 0, H+4.0), (0, 0, 0), 12 if lo else 24, 6))  # gold ring under the roof
    roof_c, _ = cone(2.8, H+4.1, H+6.8, 10 if lo else 16, (CORAL, CORALD, CORALL), 0.6)
    ps += put(roof_c, (gx, 0, 0))
    ps.append(rail([(gx, 0, H+6.6), (gx, 0, H+9.2)], 0.12, 0.12, IRON, (0, 1, 0), 0.03, 2, 14))  # vane spindle
    ps += put(fishmark(2.6, (0, 0, 0), 0, GOLD), (gx, 0, H+8.5), 0)
    m = T(n, ps, floor=0.0); m.view = [((0, 0, 20), 26, 35, 6), ((0, 0, 20), 26, 110, 4), ((0, 0, 30), 9, 20, 10)]
    return m
# -- harbour gear -------------------------------------------------------------------------------------------------------------------------
@reg('QuayCrane')
def quay_crane(n):  # wooden slewing crane 11 high: stone base, mast, jib with pulley and hook, counterweight of stone
    lo = tk.LOW; ps = []
    ps.append(cube((3.2, 3.2, 1.2), (0, 0, 0.6), (0, 0, 0), STONE, 0.18, 1))
    ps.append(cyl(1.6, 1.6, 0.5, WOODD, (0, 0, 1.2), (0, 0, 0), 10 if lo else 16, 0.08))
    ps.append(rail([(0, 0, 1.6), (0, 0, 11.0)], 0.7, 0.7, WOOD, (0, 1, 0), 0.12, None, 3))  # mast
    for s in (-1, 1):
        ps.append(rail([(0, s*0.5, 2.2), (0, s*0.5, 7.0)], 0.12, 0.12, WOODD, (1, 0, 0), 0.04, None, 4))
        ps.append(rail([(0, s*0.36, 4.0), (0, s*1.0, 1.8)], 0.3, 0.3, WOODD, (1, 0, 0), 0.05, None, 6))
    ps.append(rail([(0, 0, 10.2), (-7.4, 0, 9.4)], 0.55, 0.55, WOODD, (0, 1, 0), 0.1, None, 7))  # jib
    ps.append(rail([(0, 0, 10.2), (2.8, 0, 10.3)], 0.55, 0.55, WOODD, (0, 1, 0), 0.1, None, 8))  # counter jib
    ps.append(rail([(0, 0, 6.8), (-5.4, 0, 9.2)], 0.22, 0.22, WOOD, (0, 1, 0), 0.05, None, 9))  # strut
    ps.append(cube((1.5, 1.5, 1.6), (2.7, 0, 9.0), (0, 0, 0), STONE, 0.2, 10))  # stone weight
    ps.append(torus(0.5, 0.12, WOODL, (-7.2, 0, 9.0), (math.pi/2, 0, 0), 10 if lo else 16, 5))  # pulley
    ps.append(rope([V(-7.2, 0, 8.4), V(-7.2, 0, 6.0)], 0.07, ROPE, None, 4))  # hook line
    ps.append(torus(0.36, 0.08, IRON, (-7.2, 0, 5.6), (math.pi/2, 0, 0), 8 if lo else 12, 5, arc=0.8))  # big hook
    ps.append(cube((0.6, 0.5, 0.8), (-7.2, 0, 6.5), (0, 0, 0), IRON, 0.08, 11))
    ps.append(ball((0, 0, 11.2), 0.42, GOLD, None, 8, 5))
    m = T(n, ps, floor=0.0); m.view = [((-1, 0, 6), 9, 35, 12), ((-1, 0, 6), 9, 110, 6), ((0, 0, 6), 6, 0, 20)]
    return m
def net_panel(a, b, drop, nu=8, nw=5, c='#EAF5EE'):  # a drying net: cells of mesh hung from the line a-b, sagging, with gaps between them; both sides
    a, b = V(a), V(b); P = {}
    for j in range(nw+1):
        w = j/nw
        for i in range(nu+1):
            u = i/nu; P[i, j] = a*(1-u)+b*u+V(0, -0.22*math.sin(math.pi*w)*math.sin(math.pi*u), -drop*w)
    VO, FO, CO = [], [], []
    for j in range(nw):
        for i in range(nu):
            q = [(i, j), (i+1, j), (i+1, j+1), (i, j+1)]; cen = sum(P[k] for k in q)/4; base = len(VO)
            for k in q: w = k[1]/nw; VO.append(cen+(P[k]-cen)*0.78); CO.append(mix(c, '#9FB8A8', 0.6*w+0.25*(k[0] in (0, nu))))
            FO.append((base, base+1, base+2, base+3))
    return part(np.array(VO), two_sided(FO), np.array(CO), None, 60)
@reg('NetRack')
def net_rack(n):  # drying nets on posts with floats, both sides visible; the nets sway
    ps = []; still = []
    for x in (-4.2, 4.2):
        for y in (-0.8, 0.8): ps.append(rail([(x, y, 0), (x, y, 6.5)], 0.32, 0.32, WOODD, (0, 1, 0), 0.06, None, 2+int(x > 0)))
    ps.append(rail([(-4.5, -0.8, 6.0), (4.5, -0.8, 6.0)], 0.3, 0.3, WOOD, (0, 1, 0), 0.06, None, 4))
    ps.append(rail([(-4.5, 0.8, 6.0), (4.5, 0.8, 6.0)], 0.3, 0.3, WOOD, (0, 1, 0), 0.06, None, 5))
    ps.append(rail([(-4.5, 0.0, 1.2), (4.5, 0.0, 1.2)], 0.22, 0.22, WOOD, (0, 1, 0), 0.05, None, 6))
    nets = []
    for y in (-0.5, 0.5):
        nets.append(net_panel((-3.9, y, 5.8), (3.9, y, 5.8), 4.2, 8, 5))
        nets.append(rope([V(-3.9, y, 5.8), V(3.9, y, 5.8)], 0.05, ROPE, None, 3))
        nets.append(rope([V(-3.9, y, 1.6), V(3.9, y, 1.6)], 0.05, ROPE, None, 3))
    ps.append(nets)
    for p in flat(ps): p.still = not any(p is q for q in flat(nets))
    m = T(n, ps, floor=0.0)
    spots = [(-3.9, -0.5, 5.8), (0.0, -0.5, 5.8), (3.9, -0.5, 5.8), (-3.9, 0.5, 5.8), (0.0, 0.5, 5.8), (3.9, 0.5, 5.8)]
    m = sway(m, spots, hold=3.0, full=5.8)
    m.view = [((0, 0, 3.2), 7.5, 25, 8), ((0, 0, 3.2), 7.5, 100, 4)]
    return m
def striped_shade(w, y0, y1, zf, zb, c1, c2, n=6):  # a striped market shade: one cloth strip per stripe, both sides, front edge lower
    out = []
    for k in range(n):
        x0 = -w/2+w*k/n; x1 = -w/2+w*(k+1)/n; P = [V(x0, y0, zf), V(x1, y0, zf), V(x1, y1, zb), V(x0, y1, zb)]
        out.append(part(P, two_sided([(0, 1, 2, 3)]), solid(c1 if k % 2 else c2, 4), None, 60))
    return out
@reg('FishCart')
def fish_cart(n):  # two-wheeled market cart, 6 long (Y), 3.5 wide (X), 6 high: crates of shells under a berry and cream striped shade
    lo = tk.LOW; ps = []
    for s in (-1, 1):
        ps.append(torus(1.3, 0.18, WOODD, (s*1.5, 0, 1.4), (0, math.pi/2, 0), 10 if lo else 16, 6))  # wheel ring in the YZ plane
        ps.append(cyl(0.2, 0.2, 0.4, IRON, (s*1.6, 0, 1.4), (0, math.pi/2, 0), 8))  # hub
    ps.append(cube((2.6, 4.6, 0.45), (0, 0, 1.9), (0, 0, 0), WOOD, 0.08, 2))  # bed
    ps.append(cube((0.18, 4.6, 0.9), (-1.3, 0, 2.6), (0, 0, 0), WOODL, 0.07, 5)); ps.append(cube((0.18, 4.6, 0.9), (1.3, 0, 2.6), (0, 0, 0), WOODL, 0.07, 6))
    ps.append(cube((2.6, 0.18, 0.9), (0, -2.3, 2.6), (0, 0, 0), WOODL, 0.07, 3)); ps.append(cube((2.6, 0.18, 0.9), (0, 2.3, 2.6), (0, 0, 0), WOODL, 0.07, 4))
    ps.append(crate((1.7, 1.3, 1.1), (-0.5, -0.9, 2.15), 0, WOODL, 7, 2, lambda z: [ball((x, y, z+0.1), 0.3, c, None, 7, 4) for x, y, c in ((-0.5, 0.3, CORAL), (0.0, -0.2, CREAM), (0.5, 0.2, TEALL), (0.2, 0.4, '#F1E3C6'))]))
    ps.append(crate((1.5, 1.2, 0.9), (0.4, 0.9, 2.15), 6, WOODL, 8, 2, lambda z: [ball((x, y, z+0.1), 0.3, c, None, 7, 4) for x, y, c in ((-0.4, 0.0, GOLD), (0.4, 0.2, CREAM), (0.0, -0.3, CORALL))]))
    for s in (-1, 1): ps.append(rail([(s*0.6, -2.3, 2.1), (s*0.6, -3.6, 1.0)], 0.16, 0.16, WOODD, (1, 0, 0), 0.05, 3, 8+(s > 0)))  # shafts
    ps.append(rail([(-0.6, -3.6, 1.0), (0.6, -3.6, 1.0)], 0.18, 0.18, WOOD, (0, 1, 0), 0.06, None, 10))
    for x in (-1.2, 1.2):  # posts of the striped shade, front and back
        for y, zt in ((-2.1, 5.2), (2.1, 5.6)): ps.append(rail([(x, y, 2.3), (x, y, zt)], 0.18, 0.18, WOODD, (0, 1, 0), 0.05, None, 12))
    ps += striped_shade(3.2, -2.4, 2.4, 5.2, 5.6, BERRY, CREAM, 6)
    m = T(n, ps, floor=0.0); m.view = [((0, 0, 2.5), 6.5, 35, 12), ((0, 0, 2.5), 6.5, 130, 8)]
    return m
@reg('HarborSet')
def harbor_set(n):  # barrels, crates, a rope coil and an anchor
    ps = []
    ps += barrel((-1.7, -1.0, 0), 2.0, 0.8, WOOD, 1)
    ps += barrel((1.5, -0.9, 0), 1.7, 0.72, WOODL, 2)
    ps += crate((1.6, 1.4, 1.4), (-0.4, 1.3, 0), 8, WOODL, 2, 2)
    ps += crate((1.4, 1.3, 1.1), (-0.5, 1.2, 1.4), -5, WOODL, 4, 2)
    ps += coil((0.9, -2.3, 0.05), 0.7, 3, 0.15)
    ax, ay = 2.0, 0.9  # anchor stood on its shank
    ps.append(torus(0.4, 0.11, IRON, (ax, ay, 2.5), (math.pi/2, 0, 0), 8, 5))
    ps.append(rail([(ax, ay, 0.4), (ax, ay, 2.3)], 0.2, 0.2, IRON, (0, 1, 0), 0.05, None, 5))
    ps.append(rail([(ax-0.7, ay, 1.6), (ax+0.7, ay, 1.6)], 0.2, 0.2, IRON, (0, 1, 0), 0.05, None, 6))
    ps.append(blade([(ax-0.2, ay, 0.6), (ax-0.8, ay, 0.12), (ax-1.0, ay, 0.05)], [0.12, 0.45, 0.08], (0, 1, 0), IRON, None, 0.06, 6, 3))
    ps.append(blade([(ax+0.2, ay, 0.6), (ax+0.8, ay, 0.12), (ax+1.0, ay, 0.05)], [0.12, 0.45, 0.08], (0, 1, 0), IRON, None, 0.06, 6, 3))
    m = T(n, ps, floor=0.0); m.view = [((0, 0, 1.2), 5.5, 35, 14), ((0, 0, 1.2), 5.5, 120, 8)]
    return m
@reg('PicnicSet')
def picnic_set(n):  # round table, four stools and a sun yellow and cream parasol
    lo = tk.LOW; ps = []
    ps.append(cyl(0.9, 0.9, 0.2, WOODD, (0, 0, 0), (0, 0, 0), 10 if lo else 16, 0.06))
    ps.append(cyl(0.22, 0.22, 2.3, WOODD, (0, 0, 0.2), (0, 0, 0), 8 if lo else 12))
    ps.append(cyl(1.9, 1.9, 0.25, WOOD, (0, 0, 2.5), (0, 0, 0), 12 if lo else 20, 0.08))
    for k in range(4):
        a = TAU*k/4+0.4; x, y = 2.5*math.cos(a), 2.5*math.sin(a)
        ps.append(cyl(0.7, 0.7, 0.3, WOOD, (x, y, 1.45), (0, 0, 0), 10 if lo else 14, 0.06))
        for j in range(3):
            b = TAU*j/3+0.3; ps.append(cyl(0.07, 0.07, 1.5, WOODD, (x+0.45*math.cos(b), y+0.45*math.sin(b), 0.0), (0, 0, 0), 5))
    ps.append(cyl(0.07, 0.07, 4.2, WOODD, (0, 0, 2.6), (0, 0, 0), 6))  # parasol pole
    canopy, _ = cone(3.3, 5.5, 7.0, 8 if lo else 9, (SUN, SUND, CREAM), 1.1, 0.4, (0, 0))
    ps.append(canopy)
    ps.append(ball((0, 0, 7.0), 0.22, GOLD, None, 6, 4))
    m = T(n, ps, floor=0.0); m.view = [((0, 0, 2.5), 5.2, 35, 12), ((0, 0, 2.5), 5.2, 120, 8)]
    return m

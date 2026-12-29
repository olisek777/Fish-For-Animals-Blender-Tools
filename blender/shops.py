# The two shops of the harbour town: HouseMarket (a berry stall under a swept striped awning, a brass balance on the counter end)
# and HouseBait (a round alchemist's house under a giant teal fishing float). Front -Y, up +Z, 1 unit = 1 stud.
# Built from the town kit in tk.py; the light copies come from the same code with tk.LOW = True.
import math
import numpy as np
import tk
from tk import *
FAR = ('HouseMarket', 'HouseBait')
WATER, WATERL = '#269EAC', '#7FDCE8'
GLASS = '#CFFBF4'
HOOP = '#B07A4A'
FINS = ((CORAL, GOLD, TEALL), (SUN, CORALL, CREAM))
FIN_PTS = [(0.0, 0.0), (-0.42, 0.52), (-0.15, 0.3), (0.0, 0.66), (0.16, 0.3), (0.44, 0.5)]
TAIL_PTS = [(0.0, 0.0), (-0.5, 0.42), (-0.24, 0.12), (-0.46, -0.2), (0.0, -0.1), (0.46, -0.22), (0.24, 0.12), (0.5, 0.42)]

def shingle(S, us, ws, size, c, seed, inside, row=0.86, thick=0.2):
    """Roof scales on any surface S(u, w). Rows climb with w and each tile's rounded lower end lies toward small w.
    inside(u, w) is a point inside the piece, so every scale faces away from it (scales() assumes N.z > 0, which breaks on undercut shapes)."""
    size = size*(1.75 if tk.LOW else 1); r = rnd(seed+11); VV, F, C = [], [], []
    g = np.linspace(ws[0], ws[1], 41); mid = np.array([S(0.5*(us[0]+us[1]), w) for w in g]); arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(mid, axis=0), axis=1))])
    rows = max(2, int(round(arc[-1]/(size*row))))
    for j in range(rows):
        w = float(np.interp(arc[-1]*(j+0.5)/rows, arc, g)); e = np.array([S(u, w) for u in np.linspace(us[0], us[1], 9)])
        L = np.linalg.norm(np.diff(e, axis=0), axis=1).sum(); k = max(2, int(round(L/size))); wd = L/k
        for i in range(k):
            u = us[0]+(us[1]-us[0])*(i+(0.5 if j % 2 else 0.0))/k
            X = norm(S(u+0.01, w)-S(u-0.01, w)); Y = norm(S(u, min(ws[1], w+0.01))-S(u, max(ws[0], w-0.01)))
            p = S(u, w); N = np.cross(X, Y)
            if np.dot(N, p-inside(u, w)) < 0: N = -N
            q = r.rand(); col = mix(c[0], c[1], 0.7*(q-0.6)/0.4) if q > 0.6 else mix(c[0], c[2], 0.5*(0.25-q)/0.25) if q < 0.25 else c[0]
            v, f, cc = tile(p+N*r.uniform(0, 0.04), X, Y, N, wd, size*row*1.75, col, r, thick, 2 if tk.LOW or wd < 0.6 else 3)
            b = len(VV); VV += v; F += [tuple(b+x for x in y) for y in f]; C += list(cc)
    return Part(VV, F, np.clip(C, 0, 1), angle=38)

def cloth(yb, zb, yf, zf, hw, nst, cols, sag=0.45, thick=0.16):
    """Striped awning from its back edge (yb, zb) to its front edge (yf, zf): sags across its width, with a scalloped hem
    that hangs below the front edge. One pair of sheets per stripe (crisp colour edges); the underside is `thick` lower."""
    taus = np.linspace(0, 1, 7 if tk.LOW else 13); fl = np.linspace(0, 1, 3 if tk.LOW else 5)[1:]; sw = 2*hw/nst; out = []; M = len(taus)+len(fl)
    for s in range(nst):
        x0 = -hw+s*sw; xs = np.linspace(x0, x0+sw, 2 if tk.LOW else 4); base = rgb(cols[s % len(cols)]); P = np.zeros((len(xs), M, 3)); K = np.ones((len(xs), M))
        for i, x in enumerate(xs):
            f = (x-x0)/sw; D = 0.3+0.8*abs(math.sin(math.pi*f))**0.7; sg = sag*(1-(x/hw)**2)
            for j, t in enumerate(taus): P[i, j] = (x, yb+(yf-yb)*t, zb+(zf-zb)*t-sg*math.sin(math.pi*t)); K[i, j] = 1.08-0.12*t
            for j, e in enumerate(fl): P[i, len(taus)+j] = (x, yf-0.25*e, zf-D*e); K[i, len(taus)+j] = 0.95-0.12*e
        Cc = (base[None, None, :]*K[..., None]).reshape(-1, 3)
        top = Part(P.reshape(-1, 3), quads(P), np.clip(Cc, 0, 1), angle=50)
        if np.dot(facenormals(top).mean(0), V(0, -0.4, 1)) < 0: top.F = [f[::-1] for f in top.F]
        out += [top]
        if not tk.LOW:  # the light copy keeps the top sheet only
            under = Part((P+V(0, 0.05, -thick)).reshape(-1, 3), quads(P), np.clip(Cc*0.8, 0, 1), angle=50)
            if np.dot(facenormals(under).mean(0), V(0, 0.4, -1)) < 0: under.F = [f[::-1] for f in under.F]
            out += [under]
    return out

def tub(at, fins):  # open tub of water on a surface at z = at[2]; fins = (tail colour, fin colour); its water is the top disc
    x, y, z = at; sg = 8 if tk.LOW else 16; ps = [lathe([(0.72, z+0.02), (0.8, z+0.5), (0.72, z+1.0), (0.64, z+1.0), (0.7, z+0.5), (0.66, z+0.02)], WOODL, (x, y, 0.0), (0, 0, 0), sg, cap=False)]
    ps += [cyl(0.7, 0.7, 0.02, WOODD, (x, y, z), (0, 0, 0), sg), cyl(0.64, 0.64, 0.02, WATER, (x, y, z+0.78), (0, 0, 0), sg)]
    ps += [torus(0.76, 0.05, HOOP, (x, y, z+0.45), (0, 0, 0), sg, 5), torus(0.79, 0.05, HOOP, (x, y, z+0.92), (0, 0, 0), sg, 5)]
    ps += [relief(TAIL_PTS, 0.14, (x-0.22, y-0.4, z+0.7), 0, fins[0], 0.06, 0.8), relief(FIN_PTS, 0.14, (x+0.3, y-0.2, z+0.7), 0, fins[1], 0.06, 0.9)]
    return ps

# -- HouseMarket -------------------------------------------------------------------------------------------------------------------------
@reg('HouseMarket')
def market(n):
    ps = []; TOP = 3.76; SX, SY = -6.2, -4.0; BZ = 8.3; HALF = 3.9  # counter top, balance centre, beam height, beam half length
    # counter (solid x +-9, y -5.8..-2.2, z 0..3.4): planked front, a bright top board
    ps += [cube((18.0, 3.6, 3.4), (0, -4.0, 1.7), (0, 0, 0), WOOD, 0.12, 60), cube((18.7, 3.95, 0.36), (0, -4.0, 3.58), (0, 0, 0), WOODL, 0.14, 61, 0.02)]
    ps += planks((-9.0, -5.8, 0.05), (18.0, 0, 0), (0, 0, 3.3), 5, 0.26, '#C9935F', 0.05, 62, 0.0, 0.1)
    # back wall (solid x +-11, y 5..8, z 0..12): plaster face, a timber cap
    ps += [panel((-11.0, 5.0, 0.0), (22.0, 0, 0), (0, 0, 12.0), PLASTER, PLASTER2, seed=21, foot=0.9)]
    ps += [rail([(-11.4, 5.25, 12.25), (11.4, 5.25, 12.25)], 0.5, 0.5, TIMBERD, (0, 0, 1), 0.1, 10, 22)]
    # the brass balance: a post on the counter's left end, a beam at BZ, a dial with a hook for pointer, two pans
    ps += [cube((2.6, 2.3, 0.42), (SX, SY, TOP+0.21), (0, 0, 0), GOLDD, 0.14, 63)]
    ps += [cyl(0.27, 0.21, BZ-(TOP+0.42), GOLD, (SX, SY, TOP+0.42), (0, 0, 0), 12, 0.05)]
    ps += [ball((SX, SY, BZ), (0.66, 0.66, 0.66), GOLD, None, 8 if tk.LOW else 14, 5 if tk.LOW else 8)]
    ps += [rail([(SX-HALF, SY, BZ), (SX+HALF, SY, BZ)], 0.34, 0.44, GOLD, (0, 0, 1), 0.1, 8, 64)]
    ps += [ball((SX+s*HALF, SY, BZ), 0.3, GOLDD, None, 10, 6) for s in (-1, 1)]
    ps += [torus(0.95, 0.13, GOLD, (SX, SY-0.76, BZ), (math.pi/2, 0, 0), 16 if tk.LOW else 28, 6 if tk.LOW else 8), cyl(0.85, 0.85, 0.1, CREAM, (SX, SY-0.74, BZ), (math.pi/2, 0, 0), 12 if tk.LOW else 24)]
    ps += [rail([(SX, SY-0.9, BZ), (SX, SY-0.9, BZ+0.9), (SX+0.35, SY-0.9, BZ+1.15), (SX+0.5, SY-0.9, BZ+0.85)], 0.16, 0.16, BERRYD, (0, 0, 1), 0.05, 6, 65)]
    ps += [ball((SX, SY-0.92, BZ), 0.1, BERRYD, None, 6, 4)]
    PZ = BZ-2.6
    for s in (-1, 1):
        ex = SX+HALF*s
        ps += [loft([(ex-0.95, SY, PZ), (ex, SY, BZ), (ex+0.95, SY, PZ)], [0.05]*3, GOLDD, None, 6, 12)]
        ps += [lathe([(1.6, PZ), (1.48, PZ-0.3), (0.0, PZ-0.32)], GOLD, (ex, SY, 0.0), (0, 0, 0), 12 if tk.LOW else 20)]
    ps += [fishmark(1.7, (SX-HALF, SY-0.02, PZ+0.02+0.41), 0, WOOD, WOODD, True, False, 0.22)]  # the carved fish on the left pan
    ps += [torus(0.45, 0.17, GOLD, (SX+HALF, SY, PZ+0.62), (math.pi/2, 0, 0), 16, 7)]  # a brass weight on the right pan
    # front posts (solid, 11 high), front fascia on them, and the awning from the back beam
    ps += [rail([(s*11.0, -7.0, 0.0), (s*11.0, -7.0, 11.0)], 1.4, 1.4, TIMBER, (0, 0, 1), 0.14, None, 70+int(s > 0)) for s in (-1, 1)]
    ps += [rail([(-11.9, -7.9, 10.8), (11.9, -7.9, 10.8)], 0.8, 0.8, TIMBER, (0, 0, 1), 0.1, 10, 68)]
    ps += [rail([(s*10.6, 6.6, 12.0), (s*10.6, 6.6, 14.6)], 0.9, 0.9, TIMBER, (0, 0, 1), 0.12, None, 72+int(s > 0)) for s in (-1, 1)]
    ps += [rail([(-11.8, 6.6, 14.9), (11.8, 6.6, 14.9)], 2.2, 1.6, TIMBERD, (0, 0, 1), 0.2, 4, 67)]
    ps += cloth(6.8, 15.2, -8.4, 10.95, 12.0, 13, (BERRY, CREAM), 0.45)
    for s in (-1, 1): ps += [rail([(s*12.1, 6.7, 15.1), (s*12.1, -8.3, 11.0)], 0.3, 0.3, BERRYD, (0, 0, 1), 0.08, 4, 90+int(s > 0))]
    # the scalloped crest: a wave-shaped half tube of scales along the back beam, with curled finials
    ps += [shingle(lambda u, w: V(-11.6+23.2*u, 6.6-1.3*math.cos(math.pi*w), 15.4+1.3*math.sin(math.pi*w)), (0, 1), (0, 1), 1.35, (BERRY, BERRYD, BERRYL), 3,
                   lambda u, w: V(-11.6+23.2*u, 6.6, 15.4))]
    ps += [ball((s*11.6, 6.6, 15.4), 0.5, GOLDD, None, 10, 6) for s in (-1, 1)]
    # rafters and ropes seen from below
    ps += [rail([(x, 6.7, 14.3), (x, -8.2, 10.3)], 0.34, 0.4, TIMBER, (0, 0, 1), 0.05, 4, 80+int(x)) for x in (-10, -6, -2, 2, 6, 10)]
    ps += [rope([(x, 6.4, 14.0), (x+0.3, -2.0, 11.6), (x+0.3, -8.0, 10.1)], 0.07) for x in (-7.5, 7.5)]
    # hanging lanterns (warm) under the fascia, the sign, and the net of floats on the back wall
    ps += [q for s in (-1, 1) for q in lantern((s*8.6, -8.1, 10.4), 0.95, BERRYD, 0.5, 5+s)]
    ps += signboard(10.4, 2.1, (0, -8.75, 12.7), 0, BERRYD, GOLD, 4)
    ps += net((-10.2, 4.3, 11.8), (10.2, 4.3, 11.8), drop=1.8, nx=6, nz=3, c='#7FB3A8')  # in front of the wall face (y 5)
    ps += small(fishmark(2.4, (0.0, 4.92, 5.0), 0, GOLD, GOLDD, True, False, 0.2))  # the town's fish on the back wall, above the goods
    # two shelves of jars on the back wall (the wall is solid from y 5), clear of the merchant's patch and under the net
    for (x0, x1) in ((-10.0, -4.5), (4.5, 10.0)):
        for z in (6.7, 8.6):
            ps += [cube((x1-x0, 0.5, 0.26), ((x0+x1)/2, 4.75, z), (0, 0, 0), WOODL, 0.06, int(z*9+x0))]
            ps += small(*[ball((x0+0.7+k*1.1, 4.75, z+0.42), (0.3, 0.28, 0.36), c, None, 8, 6) for k, c in enumerate((CORAL, TEALL, GOLD, VIOLETL, CORAL, TEALL)) if x0+0.7+k*1.1 < x1-0.4])
    # the counter's goods, all on the top board, kept low between the balance and the merchant's patch (x 0.5..4.5, y -1.4..2.6)
    ps += tub((-4.2, -4.6, TOP), (SUN, CORAL)) + tub((-4.2, -2.9, TOP), (CORAL, TEALL)) + tub((7.0, -4.6, TOP), (SUN, CORAL))
    ps += crate((2.0, 1.3, 0.9), (4.2, -4.6, TOP), 0, WOODL, 5, 2, lambda z: small(*[ball((x, y, z+0.1), (0.22, 0.2, 0.15), c, None, 7, 5) for x, y, c in ((-0.5, 0.2, CREAM), (0.1, -0.15, '#FFD9C7'), (0.55, 0.15, CREAM), (-0.1, 0.35, '#FFD9C7'))]))
    ps += coil((6.4, -2.9, TOP), 0.5, 3, 0.11)
    ps += barrel((7.8, -4.5, TOP), 1.6, 0.8, WOOD, 9, True)
    for x in (-6.0, -1.5, 3.0):  # price tags: fish marks, no text
        ps += [cube((1.1, 0.14, 1.1), (x, -6.12, 2.4), (0, 0, 0), CREAM, 0.06, int(x*3)+20)]
        ps += [fishmark(0.7, (x, -6.22, 2.4), 0, BERRYD, BERRYD, True, False, 0.12)]
    return T(n, ps, floor=0)

# -- HouseBait ---------------------------------------------------------------------------------------------------------------------------
@reg('HouseBait')
def bait(n):
    ps = []; RC = 7.0/math.cos(math.radians(22.5)); TEALS = (TEALD, '#17544F', TEAL)
    cr = lambda deg, r=RC: V(r*math.cos(math.radians(deg)), r*math.sin(math.radians(deg)), 0)
    # the walls: an octagon of apothem 7 on a stone plinth, timber corners, round windows, a door
    for k in range(8):
        A, B = cr(45*k-22.5), cr(45*k+22.5)
        ps += small(*stones(A, B, 1.1, 0.8, 1, 30+k, full=True))
        ps += [panel(A+V(0, 0, 1.0), B-A, V(0, 0, 7.0), PLASTER, PLASTER2, step=1.7, bump=0.05, seed=40+k, foot=0.9)]
        p = cr(45*k+22.5); ps += [rail([(p[0], p[1], 1.0), (p[0], p[1], 8.2)], 0.7, 0.7, TIMBER, (0, 0, 1), 0.14, None, 50+k)]
        ps += [rail([A+V(0, 0, 7.9), B+V(0, 0, 7.9)], 0.55, 0.5, TIMBERD, (0, 0, 1), 0.1, 3, 60+k)]
    # buttresses: the plan's collision is the union of two boxes, so it reaches 9.9 at every 45 degrees. Stone ribs cover those tips.
    for deg in (0, 45, 90, 135, 180, 225, 315):
        p = cr(deg, 8.2); ps += [cube((3.4, 1.8, 7.6), (p[0], p[1], 3.8), (0, 0, math.radians(deg)), STONE, 0.22, 90+deg, 0.0)]
        ps += small(cube((3.6, 2.1, 0.5), (p[0], p[1], 7.75), (0, 0, math.radians(deg)), STONEL, 0.16, 91+deg))
    for deg in (0, 90, 180):
        c = math.radians(deg); ps += [porthole(1.0, (7.1*math.cos(c), 7.1*math.sin(c), 5.2), deg-270, GOLD, True, 70+deg)]
    ps += small(door(2.2, 4.4, (7.0*math.cos(math.radians(225)), 7.0*math.sin(math.radians(225)), 0.0), 225-270, TEALD, TIMBERD, 0.6, 80))
    # the float: a teal dome above a cream band, lower half in deep teal scales that tuck under the band, stem and gold ring on top
    ps += [lathe([(6.6, 7.6), (7.5, 7.8), (7.3, 8.4), (6.9, 8.6)], STONEL, (0, 0, 0), (0, 0, 0), 12 if tk.LOW else 40)]  # the stone cornice the float sits in
    sc = lambda u, w: V(math.sin(2*math.pi*u)*(5.4+2.8*w**0.6), -math.cos(2*math.pi*u)*(5.4+2.8*w**0.6), 8.6+3.5*w)
    ps += [shingle(sc, (0, 1), (0, 0.78), 1.35, TEALS, 5, lambda u, w: V(0, 0, 8.6+3.5*w))]  # scales stop below the cream band
    ps += [lathe([(8.0, 12.05), (8.5, 12.55), (8.2, 13.0)], CREAM, (0, 0, 0), (0, 0, 0), 12 if tk.LOW else 40)]
    ps += [lathe([(8.15, 13.0), (8.0, 13.9), (7.0, 15.2), (5.2, 16.5), (3.2, 17.5), (1.6, 18.1), (0.5, 18.35), (0.0, 18.4)], grad(TEAL, TEALL, 13.0, 18.4), (0, 0, 0), (0, 0, 0), 12 if tk.LOW else 40)]
    ps += [lathe([(0.22, 18.0), (0.24, 18.8), (0.18, 19.5), (0.0, 19.6)], GOLDD, (0, 0, 0), (0, 0, 0), 8 if tk.LOW else 14)]
    ps += [torus(0.65, 0.15, GOLD, (0, 0, 19.1), (math.pi/2, 0, 0), 20 if tk.LOW else 28, 6 if tk.LOW else 8)]
    # porch: two posts standing on the counter ends, a fascia, a scaled canopy over the counter and the brewer's space
    ps += [rail([(s*4.2, -10.4, 3.2), (s*4.2, -10.4, 8.5)], 0.7, 0.7, TIMBER, (0, 0, 1), 0.12, None, 100+int(s > 0)) for s in (-1, 1)]
    ps += [rail([(-5.7, -10.25, 8.45), (5.7, -10.25, 8.45)], 0.7, 0.7, TIMBER, (0, 0, 1), 0.1, 8, 102)]
    ps += [shingle(lambda u, w: V(-5.7+11.4*u, -10.6+3.6*w, 8.4+1.1*w), (0, 1), (0, 1), 1.0, TEALS, 7, lambda u, w: V(-5.7+11.4*u, -10.6+3.6*w, 3.0), 0.86, 0.16)]
    # the counter (solid x +-4.5, y -11.5..-9.3, z 0..3.2) with planks, a top board and fish-mark price tags
    ps += [cube((9.0, 2.2, 3.2), (0, -10.4, 1.6), (0, 0, 0), WOOD, 0.12, 70), cube((9.5, 2.5, 0.34), (0, -10.45, 3.37), (0, 0, 0), WOODL, 0.12, 71)]
    ps += planks((-4.5, -11.5, 0.05), (9.0, 0, 0), (0, 0, 3.1), 3, 0.25, '#B98253', 0.05, 72, 0.0, 0.1)
    for x in (-2.6, 2.6):
        ps += [cube((1.0, 0.14, 0.9), (x, -11.62, 2.3), (0, 0, 0), CREAM, 0.06, int(x*5)+60)]
        ps += [fishmark(0.55, (x, -11.7, 2.3), 0, TEALD, TEALD, True, False, 0.12)]
    # goods on the counter top, all between the porch posts: a still with a glowing flask, a cauldron, a mortar, jars
    ps += [lathe([(0.8, 3.7), (0.95, 4.2), (0.85, 4.7), (0.5, 5.1), (0.0, 5.2)], COPPER, (-1.9, -10.6, 0.0), (0, 0, 0), 14)]
    ps += [loft([(-1.9, -10.6, 5.0), (-1.9, -10.6, 5.8), (-1.2, -10.6, 6.4)], [0.16, 0.14, 0.14], COPPER, None, 6, 12)]
    ps += [ball((-0.9, -10.6, 6.3), 0.6, '#8ED9CF', None, 12, 8), cyl(0.16, 0.16, 0.5, '#8ED9CF', (-0.9, -10.6, 6.8), (0, 0, 0), 8), cyl(0.2, 0.2, 0.14, WOODL, (-0.9, -10.6, 7.3), (0, 0, 0), 8)]
    ps += [ball((-0.9, -10.6, 6.3), 0.36, GLASS, None, 10, 6, layer='glow')]  # the glowing bait inside the flask
    ps += [lathe([(0.95, 3.7), (1.12, 4.3), (1.08, 4.75), (0.0, 4.8)], COPPER, (2.7, -10.6, 0.0), (0, 0, 0), 16), torus(1.1, 0.1, IRON, (2.7, -10.6, 4.75), (math.pi/2, 0, 0), 20, 6)]
    ps += [lathe([(0.5, 3.7), (0.56, 3.9), (0.45, 4.0), (0.0, 4.0)], STONEL, (0.2, -10.7, 0.0), (0, 0, 0), 12), loft([(0.1, -10.5, 4.0), (0.6, -10.2, 4.5)], [0.07, 0.09], WOODL, None, 5, 8)]
    for (x, y, c) in ((-3.4, -10.9, CORAL), (-3.4, -10.1, TEALL)):
        ps += [cyl(0.3, 0.3, 0.7, c, (x, y, 3.7), (0, 0, 0), 12), cyl(0.33, 0.33, 0.12, WOODL, (x, y, 4.37), (0, 0, 0), 12)]
    # lanterns (warm) and hanging herbs under the porch, and a sign plank that hangs in front of the fascia
    ps += [q for s in (-1, 1) for q in lantern((s*3.5, -10.5, 8.1), 0.95, TEALD, 0.5, 9+s)]
    ps += small(*[bush([((s*1.5, -10.4, 7.6), (0.5, 0.5, 0.6))], 30, 0.45, LEAFD, LEAFL, 20+s) for s in (-1, 1)])
    ps += signboard(9.0, 1.8, (0, -11.35, 9.5), 0, TEALD, GOLD, 6)
    return T(n, ps, floor=0)

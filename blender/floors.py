# Floors of the harbour town: mosaic plaza, paving, monumental stairs with flower terraces, the arrival terrace, quays, canals,
# the main pier and the promenades. Piece space: front -Y toward the river, z = 0 is the walking surface. Every stone is a flat
# quad with one bevelled edge ring (10 triangles); the joints show a plate 0.03 below. Built with the town kit (tk.py).
import math, numpy as np
import tk
from tk import *
from kit import Part, V, norm, rgb, mix, cyl, ball, torus, lathe

FAR = ('TownPlaza', 'TownCore', 'TownStairs', 'TownTerrace', 'PierDeck', 'QuaySide', 'QuayWide', 'TownCanal',
       'TownQuarterL', 'TownQuarterR', 'PromenadeA', 'PromenadeB')
STONE, STONEL, STONED = '#D9C7A3', '#EEDFBF', '#B29D7C'  # warm limestone instead of the kit's grey
JOINT, JOINTD, BED = '#A58A68', '#7C6850', '#7FB3A8'
SAND, SAND2, SANDD = '#DEC193', '#CFAE7C', '#BD9763'
LAWN, LAWND, SOIL = '#6E9D4F', '#4F7F3D', '#5E4A36'
PIERW, PIERWD = '#A86B46', '#74452D'
COBBLE = ('#C2A985', '#B39B79', '#CDB896', '#A8957A', STONE)  # warm cobbles, a few cool stones
FLOWERS_MAIN = (CORAL, SUN, VIOLET, CREAM)  # one main colour per terrace step
ARMS = 10  # curling wave arms of the mosaic

# -- helpers -------------------------------------------------------------------------------------------------------------------------
def C3(c): return rgb(c) if isinstance(c, str) else np.asarray(c, float)
def jit(c, r, a=0.03):  # one tone of a colour family: a little lighter or darker, a little warmer or cooler
    b = C3(c); k = 1+r.uniform(-a, a); t = r.uniform(-a, a)*0.6
    return np.clip(b*k*np.array([1+t, 1, 1-t]), 0, 1)
class Mesh:  # quads and triangles with one tone per face; each face is turned to look along `out`
    def __init__(s): s.V, s.F, s.C, s.T = [], [], [], []
    def quad(s, P, c, out, t=1.0):
        P = [np.asarray(p, float) for p in P]; b = len(s.V); n = np.zeros(3)
        for i in range(len(P)): n += np.cross(P[i], P[(i+1) % len(P)])
        f = tuple(range(b, b+len(P)))
        if np.dot(n, np.asarray(out, float)) < 0: f = f[::-1]
        cs = [C3(k) for k in c] if isinstance(c, list) else [C3(c)]*len(P)
        s.V += P; s.F.append(f); s.C += cs; s.T.append(t); return s
    def part(s, layer='body'):
        p = Part(np.array(s.V, float), s.F, np.clip(np.array(s.C, float), 0, 1), layer=layer, angle=26); p.tone = np.array(s.T, float); return p
def box(M, x0, x1, y0, y1, z0, z1, c, top=1.05, side=0.92, bot=0.7):  # closed block; faces that touch another piece are still built
    M.quad([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], c, (0, 0, 1), top)
    M.quad([(x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0)], c, (0, 0, -1), bot)
    M.quad([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], c, (0, -1, 0), 1.0)
    M.quad([(x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0)], c, (0, 1, 0), side)
    M.quad([(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], c, (-1, 0, 0), side)
    M.quad([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], c, (1, 0, 0), side)
def flag(M, P, c, t=0.045, bev=0.08):  # one flat stone: top quad, and a bevel ring that slopes down to the joint plate
    P = np.asarray(P, float)[:, :2]; cen = P.mean(0)
    if np.sum(P[:, 0]*np.roll(P[:, 1], -1)-np.roll(P[:, 0], -1)*P[:, 1]) < 0: P = P[::-1]
    Q = P*(1-bev)+cen*bev; c = C3(c)
    M.quad([(Q[i, 0], Q[i, 1], t) for i in range(4)], c, (0, 0, 1), 1.06)
    for i in range(4):
        j = (i+1) % 4; m = (P[i]+P[j])/2-cen; o = (m[0], m[1], 0.5*np.linalg.norm(m))
        M.quad([(P[i, 0], P[i, 1], 0.0), (P[j, 0], P[j, 1], 0.0), (Q[j, 0], Q[j, 1], t), (Q[i, 0], Q[i, 1], t)], [c*0.72, c*0.72, c, c], o, 0.9)
def field(M, x0, x1, y0, y1, cell, pick, ok=None, r=None, t=0.045):  # rectangular flags that fit the rectangle exactly
    nx = max(1, int(round((x1-x0)/cell))); ny = max(1, int(round((y1-y0)/cell))); dx, dy = (x1-x0)/nx, (y1-y0)/ny; g = 0.07
    for i in range(nx):
        for j in range(ny):
            cx, cy = x0+(i+0.5)*dx, y0+(j+0.5)*dy
            if ok is not None and not ok(cx, cy): continue
            flag(M, [(cx-dx/2+g, cy-dy/2+g), (cx+dx/2-g, cy-dy/2+g), (cx+dx/2-g, cy+dy/2-g), (cx-dx/2+g, cy+dy/2-g)], pick(cx, cy, r), t)
def plate(M, x0, x1, y0, y1, c=JOINT, z=-0.03): M.quad([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], C3(c), (0, 0, 1), 0.9)
def rill(M, y0, y1):  # a 2-wide water bed at z -0.4 with curbs that stand flush with the paving
    M.quad([(-1, y0, -0.4), (1, y0, -0.4), (1, y1, -0.4), (-1, y1, -0.4)], C3(BED), (0, 0, 1), 0.8)
    for s in (-1, 1): M.quad([(s, y0, -0.4), (s, y1, -0.4), (s, y1, 0.045), (s, y0, 0.045)], C3(STONEL), (-s, 0, 0), 0.9)
def scatter_grass(r, x0, x1, y0, y1, z, n):
    return [(r.uniform(x0, x1), r.uniform(y0, y1), z) for _ in range(n)]
# -- the mosaic plaza -------------------------------------------------------------------------------------------------------------------
def arm_pick(th, rm, k, j, r):  # wave arms that curl with the radius: teal, a cream line, deep teal, a cream line, then sand
    s = (ARMS*th/(2*math.pi)+rm*0.11) % 1.0
    if s < 0.24: return jit(TEAL, r, 0.03)
    if s < 0.28: return jit(CREAM, r, 0.02)
    if s < 0.36: return jit(TEALD, r, 0.03)
    if s < 0.40: return jit(CREAM, r, 0.02)
    return jit(SAND if (j+k) % 3 else SAND2, r, 0.025)
@reg('TownPlaza')
def plaza(n):
    M = Mesh(); r = rnd(71); big = 1.9 if tk.LOW else 1.0
    N = 96  # joint plate: wedges round the disc, the rill notch left out
    for k in range(N):
        a0, a1 = 2*math.pi*k/N, 2*math.pi*(k+1)/N; am = (a0+a1)/2; cx, cy = 20*math.cos(am), 20*math.sin(am)
        if abs(cx) < 1.6 and cy < -10: continue
        M.quad([(0, 0, -0.03), (27*math.cos(a0), 27*math.sin(a0), -0.03), (27*math.cos(a1), 27*math.sin(a1), -0.03)], C3(JOINT), (0, 0, 1), 0.9)
    for k in range(48): a0, a1 = 2*math.pi*k/48, 2*math.pi*(k+1)/48; M.quad([(0, 0, 0.0), (11*math.cos(a0), 11*math.sin(a0), 0.0), (11*math.cos(a1), 11*math.sin(a1), 0.0)], C3(SAND2), (0, 0, 1), 0.9)
    bands = [(11.0, 19.6, 'arm'), (19.6, 21.0, 'scale'), (21.0, 24.2, 'arm'), (24.2, 25.4, 'gold'), (25.4, 27.0, 'border')]
    for ra_, rb_, kind in bands:
        nr = max(1, int(round((rb_-ra_)/(1.45*big)))); radii = np.linspace(ra_, rb_, nr+1)
        for k in range(nr):
            ra, rb = radii[k], radii[k+1]; rm = (ra+rb)/2
            m = max(8, int(round(2*math.pi*rm/((2.8 if kind == 'border' else 1.5)*big))))
            ga = 0.07/rm
            for j in range(m):
                a0 = 2*math.pi*j/m+ga; a1 = 2*math.pi*(j+1)/m-ga; am = (a0+a1)/2
                if abs(rm*math.cos(am)) < 1.9 and rm*math.sin(am) < -10: continue  # the rill
                P = [(ra+0.07)*np.array([math.cos(a0), math.sin(a0)]), (ra+0.07)*np.array([math.cos(a1), math.sin(a1)]),
                     (rb-0.07)*np.array([math.cos(a1), math.sin(a1)]), (rb-0.07)*np.array([math.cos(a0), math.sin(a0)])]
                if kind == 'arm': c = arm_pick(am, rm, k, j, r)
                elif kind == 'scale': c = jit(TEALL if (j+k) % 2 == 0 else CREAM, r, 0.03)
                elif kind == 'gold': c = jit(GOLD if j % 3 else GOLDD, r, 0.03)
                else: c = jit(SANDD if j % 2 else SAND2, r, 0.03)
                flag(M, P, c)
    rill(M, -27, -11)
    return T('TownPlaza', M.part(), floor=None, rays=10)
# -- paving round the plaza -----------------------------------------------------------------------------------------------------------
LAWNS = ((-37, -28, -42, -37), (28, 37, -42, -37), (27, 37, 24, 40), (-37, -27, 24, 40))  # planters with a stone kerb, four corners
TREES = ((31, 16), (-31, 16), (33, -33), (-33, -33))  # each tree brings its own pit
def core_ok(x, y):
    if math.hypot(x, y+7) < 28.3: return False  # the plaza disc
    if abs(x) < 27.2 and 15.8 <= y <= 42.2: return False  # the stairs
    if any(math.hypot(x-tx, y-ty) < 3.1 for tx, ty in TREES): return False
    if any(a-1.4 <= x <= b+1.4 and c-1.4 <= y <= d+1.4 for a, b, c, d in LAWNS): return False
    return True
def core_pick(x, y, r):
    d = math.hypot(x, y+7); ring = int(max(0, d-28.3)//2.3); sec = int(((math.atan2(y+7, x)+math.pi)/(2*math.pi))*16)
    if ring % 4 == 3: return jit(SAND2, r, 0.03)  # bands that flow round the plaza
    if (ring*7+sec*3) % 13 == 0: return jit(STONEL, r, 0.03)
    return jit(SAND, r, 0.025)
def lawn(M, box_, r):  # planter: stone kerb 0.4 high, soil at 0.22, grass tufts
    a, b, c, d = box_; k = 0.5
    box(M, a, b, c, c+k, -0.03, 0.4, C3(STONE)); box(M, a, b, d-k, d, -0.03, 0.4, C3(STONE))
    box(M, a, a+k, c, d, -0.03, 0.4, C3(STONE)); box(M, b-k, b, c, d, -0.03, 0.4, C3(STONE))
    from coast import shrub, TURFD, TURFL
    from sculpt import noise, lerp
    s = int(abs(a*7+c)); q = rnd(400+s); w, h = b-a, d-c; X, Y = np.linspace(a+k-0.1, b-k+0.1, 5), np.linspace(c+k-0.1, d-k+0.1, 5 if h < 8 else 8)
    top = lambda x, y: 0.42+0.75*math.sin(math.pi*(x-a)/w)*math.sin(math.pi*(y-c)/h)+0.12*float(noise(np.array([[x*0.4, y*0.4, s]]), 5)[0])
    U = np.array([[(x, y, top(x, y)) for y in Y] for x in X]); ps = [Part(U.reshape(-1, 3), quads(U), np.clip(np.array([lerp(rgb(TURFD), rgb(TURFL), 0.55+0.4*float(noise(p[None]*0.6, 9)[0])) for p in U.reshape(-1, 3)]), 0, 1), angle=60)]
    n = max(2, int(w*h/26)); P = [(a+1.7+(w-3.4)*((i*0.618+0.3) % 1), c+1.6+(h-3.2)*(i+0.5)/n) for i in range(n)]
    ps += [shrub((x, y, top(x, y)-0.1), q.uniform(0.9, 1.55), 500+s+i) for i, (x, y) in enumerate(P)]
    for i, (x, y) in enumerate(P):  # flowers stand in one-colour patches beside the shrubs
        col = (CORAL, '#FFD86B', '#FF8FAE', '#FFF1E0')[(i+s) % 4]; m = (min(b-1.2, max(a+1.2, a+b-x)), y)
        ps += small(*[bloom((np.clip(m[0]+q.normal(0, 0.8), a+0.9, b-0.9), np.clip(m[1]+q.normal(0, 0.7), c+0.9, d-0.9), top(*m)+0.35+q.uniform(0, 0.3)), q.uniform(0.3, 0.44), col, (q.uniform(-0.4, 0.4), q.uniform(-0.6, 0.1), 1), 5) for _ in range(6)])
    return ps+small(grass(scatter_grass(r, a+k, b-k, c+k, d-k, 0.4, 14), n=4, h=0.6, lo=TURFD, hi=TURFL, seed=int(a*7), w=0.07, spread=0.4))
@reg('TownCore')
def core(n):
    M = Mesh(); r = rnd(105); big = 2.0 if tk.LOW else 1.0; extra = []
    for x0, x1, y0, y1 in ((-38, -1, -43, 43), (1, 38, -43, 43), (-1, 1, -34, 43)):
        plate(M, x0, x1, y0, y1); field(M, x0, x1, y0, y1, 1.8*big, core_pick, core_ok, r)
    rill(M, -43, -34)  # the rill goes on to the quay
    for L in LAWNS: extra.append(lawn(M, L, r))
    return T('TownCore', M.part(), extra, floor=None, rays=10)
# -- monumental stairs with flower terraces ------------------------------------------------------------------------------------------
@reg('TownStairs')
def stairs(n):
    M = Mesh(); r = rnd(134); extra = []; big = 2 if tk.LOW else 1
    RUN = (TEAL, CREAM, TEAL, TEALD)  # the wave runner up the middle, one tile row per step
    for i in range(24):
        y0, y1 = -12.0+i, -11.0+i; zb, zt = i*0.5, (i+1)*0.5
        M.quad([(-10.8, y0, zb), (10.8, y0, zb), (10.8, y0, zt), (-10.8, y0, zt)], jit(mix(STONE, STONEL, 0.4), r, 0.03), (0, -1, 0), 1.0)
        for xa, xb, col in ((-10.8, -2.2, STONE), (-2.2, 2.2, RUN[i % 4]), (2.2, 10.8, STONE)):
            M.quad([(xa, y0, zt), (xb, y0, zt), (xb, y0+0.22, zt), (xa, y0+0.22, zt)], jit(mix(col, '#FFFFFF', 0.3), r, 0.02), (0, 0, 1), 1.1)
            M.quad([(xa, y0+0.22, zt), (xb, y0+0.22, zt), (xb, y1, zt), (xa, y1, zt)], jit(col, r, 0.03), (0, 0, 1), 1.04)
    prof = [(-12.0, 0.0)]  # stepped profile of a side string, 1.2 wide
    for i in range(24): prof += [(-12.0+i, (i+1)*0.5), (-11.0+i, (i+1)*0.5)]
    prof += [(12.0, 0.0)]
    Pf = np.array(prof); cen = Pf.mean(0); area = np.sum(Pf[:, 0]*np.roll(Pf[:, 1], -1)-np.roll(Pf[:, 0], -1)*Pf[:, 1])
    for s in (-1, 1):
        x_in, x_out = (10.8*s, 11.9*s); lo, hi = min(x_in, x_out), max(x_in, x_out)
        for k in range(len(Pf)):
            q = (k+1) % len(Pf); d = Pf[q]-Pf[k]; nn = np.array([d[1], -d[0]]) if area > 0 else np.array([-d[1], d[0]])
            if np.dot(nn, (Pf[k]+Pf[q])/2-cen) < 0: nn = -nn
            if np.linalg.norm(d) < 1e-6: continue
            M.quad([(lo, Pf[k, 0], Pf[k, 1]), (lo, Pf[q, 0], Pf[q, 1]), (hi, Pf[q, 0], Pf[q, 1]), (hi, Pf[k, 0], Pf[k, 1])], jit(STONE, r, 0.04), (0, nn[0], nn[1]), 0.92)
        for i in range(24):  # the outer cap of the string
            M.quad([(x_out, -12.0+i, 0), (x_out, -11.0+i, 0), (x_out, -11.0+i, (i+1)*0.5), (x_out, -12.0+i, (i+1)*0.5)], jit(STONED, r, 0.03), (s, 0, 0), 0.95)
        for k in range(4):  # flower terraces: a stone block, a grass top, cushions of one colour per step
            y0 = -12.0+6*k; y1 = y0+6; top = 3.0*(k+1); xo = 26.0*s; xi = 11.9*s; lo2, hi2 = min(xi, xo), max(xi, xo)
            box(M, lo2, hi2, y0, y1, 0.0, top, jit(STONE, r, 0.04), 1.05, 0.9)
            M.quad([(lo2+0.35, y0+0.35, top+0.02), (hi2-0.35, y0+0.35, top+0.02), (hi2-0.35, y1-0.35, top+0.02), (lo2+0.35, y1-0.35, top+0.02)], C3(LAWN), (0, 0, 1), 1.0)
            col = FLOWERS_MAIN[k]; xs = np.linspace(lo2+1.1, hi2-1.1, 3 if tk.LOW else 6); ys = np.linspace(y0+1.2, y1-1.2, 2 if tk.LOW else 3)
            for x in xs:
                for y in ys:
                    at = (x+r.uniform(-0.2, 0.2), y+r.uniform(-0.15, 0.15), top+0.12)
                    extra.append(ball(at, (0.72, 0.72, 0.42), jit(col, r, 0.05), None, 6 if not tk.LOW else 5, 4))
                    if not tk.LOW: extra.append(bloom((at[0]+0.1, at[1]-0.1, top+0.5), 0.2, FLOWERS[r.randint(0, len(FLOWERS))], (0, 0, 1)))
            if not tk.LOW: extra.append(grass(scatter_grass(r, lo2+0.5, hi2-0.5, y0+0.5, y1-0.5, top+0.02, 8), n=3, h=0.42, lo=LEAFD, hi=LEAFL, seed=k*9+int(s), w=0.06, spread=0.3))
    return T('TownStairs', M.part(), extra, floor=None, rays=10)
# -- arrival terrace ------------------------------------------------------------------------------------------------------------------
def terr_ok(x, y): return math.hypot(x, y+8.2) > 7.9
@reg('TownTerrace')
def terrace(n):
    M = Mesh(); r = rnd(162); extra = []; big = 1.5 if tk.LOW else 1.0
    def pick(x, y, r): return jit(SAND if (int(x//2.4)+int(y//2.4)) % 3 else SAND2, r, 0.03)
    plate(M, -38, 38, -16, 16)
    field(M, -38, 38, -16, 16, 1.65*big, pick, terr_ok, r); cy = -8.2
    # the compass every visit begins on: two mosaic rings, a sea of small stones and an eight-pointed star laid in two tones
    for ra_, rb_, kind in ((6.9, 7.9, 'edge'), (6.2, 6.9, 'gold'), (2.2, 6.2, 'sea'), (0.0, 2.2, 'heart')):
        nr = max(1, int(round((rb_-ra_)/(0.95*big)))); radii = np.linspace(ra_, rb_, nr+1)
        for k in range(nr):
            ra, rb = radii[k], radii[k+1]; rm = (ra+rb)/2; m = max(8, int(round(TAU*rm/(1.25*big))))
            for j in range(m):
                a0, a1 = TAU*(j+0.5*(k % 2))/m+0.05/max(rm, .8), TAU*(j+1+0.5*(k % 2))/m-0.05/max(rm, .8); am = (a0+a1)/2; w = (am*4/math.pi+0.09*rm) % 1.0
                c = jit(SANDD if j % 2 else SAND2, r, 0.04) if kind == 'edge' else jit(GOLD if j % 4 else CORAL, r, 0.04) if kind == 'gold' else jit((TEAL, TEALL, '#2B7C9C')[(j*5+k*3) % 3], r, 0.05) if kind == 'sea' else jit(CREAM, r, 0.03)
                flag(M, [((ra+0.04)*math.cos(a0), cy+(ra+0.04)*math.sin(a0)), ((ra+0.04)*math.cos(a1), cy+(ra+0.04)*math.sin(a1)), ((rb-0.04)*math.cos(a1), cy+(rb-0.04)*math.sin(a1)), ((rb-0.04)*math.cos(a0), cy+(rb-0.04)*math.sin(a0))], c)
    for k in list(range(1, 16, 4))+list(range(3, 16, 4))+list(range(0, 16, 4)):
        big_ = k % 4 == 0; R0 = 6.0 if big_ else 4.2; a = k*TAU/16+(0 if big_ else -TAU/16+TAU/16); a = (k//4)*TAU/4 if big_ else (k//2)*TAU/8+(TAU/8 if (k//2) % 2 == 0 else 0); z = 0.085 if big_ else 0.07
        for s in (-1, 1): b = a+s*TAU/16*(1.0 if big_ else 0.8); q = 1.55 if big_ else 1.5; M.quad([(0, cy, z+0.03), (R0*math.cos(a), cy+R0*math.sin(a), z), (q*math.cos(b), cy+q*math.sin(b), z)], C3((CREAM if s > 0 else GOLD) if big_ else (NAVYL if s > 0 else NAVY)), (0, 0, 1), 1.05)
    for s in (-1, 1):  # balustrade with wave-shaped balusters and a stone cap (its collision is in the plan)
        for xi in np.linspace(13.0, 38.0, 13 if tk.LOW else 26):
            extra.append(lathe([(0.24, 0), (0.24, 0.3), (0.16, 0.45), (0.33, 1.05), (0.3, 1.5), (0.15, 2.1), (0.25, 2.4), (0.25, 2.8)], STONEL, at=(s*xi, -15.5, 0), seg=6 if not tk.LOW else 4))
        lo, hi = sorted((13.0*s, 38.0*s)); box(M, lo, hi, -16.0, -15.0, 2.75, 3.15, C3(STONEL), 1.08, 0.9); box(M, lo, hi, -16.0, -15.0, 0.0, 0.3, C3(STONE), 1.0, 0.9)
        for xi in np.linspace(13.6, 37.4, 5): extra += [cube((1.3, 1.3, 3.3), (s*xi, -15.5, 1.65), (0, 0, 0), STONE, 0.14, int(xi)), cube((1.6, 1.6, 0.4), (s*xi, -15.5, 3.4), (0, 0, 0), STONEL, 0.12, int(xi)+1)]
        for xa in np.arange(26.0, 38.0, 4.8 if tk.LOW else 2.4):  # rubble front wall below the terrace, from z 0 to -12
            for za in np.arange(-12.0, 0.0, 3.0 if tk.LOW else 1.5):
                box(M, s*(xa+0.04), s*(xa+2.4-0.04), -16.9, -16.0, za+0.04, za+(3.0 if tk.LOW else 1.5)-0.04, jit(mix(STONE, STONED, r.uniform(0, 0.6)), r, 0.05), 1.0, 0.9)
        extra.append(porthole(0.9, (s*32, -16.92, -6), 0, GOLD, True, 4+(s > 0)))
        box(M, 37.3*s if s > 0 else -38.0, 38.0 if s > 0 else -37.3, -16, 16, 0.0, 0.3, C3(STONEL), 1.05, 0.9)  # low kerb at the sides
        extra.append(cube((4.4, 0.95, 0.42), (s*28.0, 3.5, 0.21), (0, 0, 0), STONEL, 0.1, 3))  # bench for the view
        extra.append(cube((0.3, 0.95, 0.8), (s*26.6, 3.5, 0.0), (0, 0, 0), WOODD, 0.05, 4))
        extra.append(cube((0.3, 0.95, 0.8), (s*29.4, 3.5, 0.0), (0, 0, 0), WOODD, 0.05, 5))
        extra.append(cube((3.6, 1.3, 0.7), (s*20.0, 11.5, 0.35), (0, 0, 0), STONEL, 0.12, 6))
        extra.append(grass(scatter_grass(r, s*20-1.5, s*20+1.5, 10.8, 12.2, 0.7, 6), n=3, h=0.6, lo=LEAFD, hi=LEAFL, seed=9+int(s), w=0.07))
    return T('TownTerrace', M.part(), extra, floor=None, rays=10)
# -- quays and canals -------------------------------------------------------------------------------------------------------------------
def quay_parts(hx, r, big):
    M = Mesh(); extra = []; courses = [(0.6, 0.0), (0.0, -1.5), (-1.5, -3.0), (-3.0, -4.5), (-4.5, -6.0), (-6.0, -7.5), (-7.5, -9.0)]
    bw = 2.4*big*(2 if tk.LOW else 1)
    for ci, (zt, zb) in enumerate(courses):
        off = 0.0 if ci % 2 == 0 else bw/2; i0 = -2
        for i in range(i0, int(2*hx/bw)+3):
            x0 = max(-hx, -hx+off+i*bw); x1 = min(hx, -hx+off+(i+1)*bw)
            if x1-x0 < 0.3: continue
            col = jit(STONE if (i+ci) % 3 else STONEL, r, 0.04) if ci < 6 else jit('#6D7C7A', r, 0.03)
            box(M, x0+0.06, x1-0.06, -1.6, 0.0, zb+0.06, zt-0.06, col, 1.06, 0.92)
    M.quad([(-hx, 0.0, -9.0), (hx, 0.0, -9.0), (hx, 0.0, 0.6), (-hx, 0.0, 0.6)], C3(JOINTD), (0, 1, 0), 0.8)  # the joints behind the blocks
    if not tk.LOW:
        for x in np.arange(-hx+3.0, hx-2.5, 6.0):  # timber fenders and iron rings
            box(M, x-0.45, x+0.45, -2.2, -1.5, -8.0, 0.2, C3(PIERWD), 1.0, 0.9)
            extra.append(torus(0.3, 0.07, IRON, (x, -2.25, -2.6), (math.pi/2, 0, 0), 10, 4))
        lx = hx-1.4
        for s in (-1, 1): extra.append(rail([(lx+s*0.3, -1.95, -6.0), (lx+s*0.3, -1.95, 0.5)], 0.14, 0.14, WOODD, (0, 1, 0), 0.04, 2))
        for zi in np.linspace(-5.5, -0.5, 4): box(M, lx-0.3, lx+0.3, -2.0, -1.8, zi-0.07, zi+0.07, C3(WOODD), 1.0, 0.9)
        extra.append(rope([(-hx+1.5, -1.95, -1.4), (-hx+3.5, -2.5, -2.2), (-hx+6.0, -2.0, -1.2)], 0.07))
    return M.part(), extra
@reg('QuaySide')
def quayside(n):
    r = rnd(23); big = 1.0; p, extra = quay_parts(14.5, r, big)
    return T('QuaySide', p, extra, floor=None, rays=10)
@reg('QuayWide')
def quaywide(n):
    r = rnd(64); big = 1.0; p, extra = quay_parts(18.0, r, big)
    return T('QuayWide', p, extra, floor=None, rays=10)
@reg('TownCanal')
def canal(n):
    M = Mesh(); r = rnd(42); extra = []; big = 2 if tk.LOW else 1
    for y in np.arange(-43, 43, 2.0*big):  # bed of pebbles and weeds
        for x in np.arange(-4, 4, 2.0*big):
            M.quad([(x, y, -2.4), (x+2.0*big, y, -2.4), (x+2.0*big, y+2.0*big, -2.4), (x, y+2.0*big, -2.4)], jit(mix(BED, STONE, r.uniform(0, 1)), r, 0.05), (0, 0, 1), 0.9)
    for s in (-1, 1):  # wall stones with a green water line
        for ya in np.arange(-43, 43, 4.8 if tk.LOW else 2.4):
            for za, zb in ((-2.4, -1.4), (-1.4, -0.4), (-0.4, 0.5)):
                c = jit(STONE, r, 0.04) if za < -1.4 or za > -0.4 else jit(mix(STONE, MOSS, 0.35), r, 0.03)
                M.quad([(4.0*s, ya, za), (4.0*s, ya, zb), (4.0*s, ya+(4.6 if tk.LOW else 2.3), zb), (4.0*s, ya+(4.6 if tk.LOW else 2.3), za)], c, (-s, 0, 0), 0.92)
        if not tk.LOW:
            for y in (-31.0, 31.0): extra.append(torus(0.32, 0.06, IRON, (3.7*s, y, -1.0), (0, math.pi/2, 0), 10, 4))
    for s in (-1, 1):  # kerb shelf 0.9 wide with its top at z 0.6, left out where the footbridges stand
        for ya, yb in ((-43, -26.6), (-17.4, -3.6), (5.6, 43)):
            box(M, 4.0*s if s > 0 else -4.9, 4.9 if s > 0 else -4.0, ya, yb, 0.0, 0.6, C3(STONEL), 1.08, 0.9)
    M.quad([(-4, 43, -2.4), (4, 43, -2.4), (4, 43, 0.5), (-4, 43, 0.5)], C3(STONED), (0, -1, 0), 0.8)  # the cliff at the back end
    return T('TownCanal', M.part(), extra, floor=None, rays=10)
# -- the two building quarters ----------------------------------------------------------------------------------------------------
HOUSES_L = ((3, -14, 9, 8), (-7, 22, 10.5, 8), (-2, -31, 14, 6.5))  # rod shop, forge, casting range deck (plan sizes)
HOUSES_R = ((-3, -14, 8.5, 12), (0, 24, 10, 10))  # market, bait shop
PATH_L = (((-17.1, -17), (-9.5, -15)), ((-17.1, 6), (-7, 8.5)), ((-17.1, -17), (-8, -31.5)))
PATH_R = (((17.1, -17), (8, -14)), ((17.1, 6), (9.4, 12.8)))
def seg_d(p, a, b):
    a, b, p = np.array(a, float), np.array(b, float), np.array(p, float); t = np.clip(np.dot(p-a, b-a)/np.dot(b-a, b-a), 0, 1); return np.linalg.norm(p-(a+(b-a)*t))
def quarter(side, r, big):
    M = Mesh(); extra = []
    xa, xb = (-17.1, 18.0) if side < 0 else (-18.0, 17.1); houses = HOUSES_L if side < 0 else HOUSES_R; paths = PATH_L if side < 0 else PATH_R
    outer = xb if side < 0 else xa; so = 1 if side < 0 else -1
    def inside_house(x, y, grow): return any(abs(x-cx) < hx+grow and abs(y-cy) < hy+grow for cx, cy, hx, hy in houses)
    def ok(x, y): return y < 29.6 and not inside_house(x, y, 0.3) and abs(x-outer) > 0.9
    def pick(x, y, rr):
        if any(seg_d((x, y), a, b) < 1.25 for a, b in paths): return jit('#E9D0A0', rr, 0.03)
        if inside_house(x, y, 2.6): return jit('#D9CBB4', rr, 0.03)
        return jit(COBBLE[int(rr.uniform(0, len(COBBLE))) % len(COBBLE)], rr, 0.03)
    plate(M, xa, xb, -38, 38, c='#7A6B58'); field(M, xa, xb, -38, 38, 2.2*big, pick, ok, r)
    M.quad([(xa, 29.6, 0.03), (xb, 29.6, 0.03), (xb, 38, 0.03), (xa, 38, 0.03)], C3(LAWN), (0, 0, 1), 1.0)  # back lawn
    if not tk.LOW: extra.append(grass(scatter_grass(r, xa+0.5, xb-0.5, 30.5, 37.5, 0.03, 40), n=3, h=0.55, lo=LEAFD, hi=LEAFL, seed=13+side, w=0.07))
    box(M, min(outer-0.8, outer), max(outer-0.8, outer), -38, 38, 0.0, 0.25, C3(STONEL), 1.06, 0.9)  # kerb at the promenade side
    M.quad([(outer, -38, -1.0), (outer, 38, -1.0), (outer, 38, 0.25), (outer, -38, 0.25)], C3(STONED), (so, 0, 0), 0.9)  # side wall down to z -1
    return M.part(), extra
@reg('TownQuarterL')
def quarter_l(n):
    r = rnd(64+7); big = 1.5 if tk.LOW else 1.0; p, extra = quarter(-1, r, big)
    return T('TownQuarterL', p, extra, floor=None, rays=10)
@reg('TownQuarterR')
def quarter_r(n):
    r = rnd(64+9); big = 1.5 if tk.LOW else 1.0; p, extra = quarter(1, r, big)
    return T('TownQuarterR', p, extra, floor=None, rays=10)
# -- the main pier --------------------------------------------------------------------------------------------------------------------
@reg('PierDeck')
def pier(n):
    M = Mesh(); r = rnd(31); extra = []; nb = 24 if tk.LOW else 48; w = 62.0/nb
    plate(M, -9.2, 9.2, -31, 31, c=PIERWD, z=-0.3)
    for k in range(nb):  # planks across the pier, slightly different tones
        y0 = -31+k*w+0.03; y1 = y0+w-0.06
        box(M, -9.2, 9.2, y0, y1, -0.35, 0.0, jit(PIERW, r, 0.05), 1.05, 0.9)
    for s in (-1, 1): box(M, 8.9, 9.4, -31, 31, -0.9, -0.1, C3(PIERWD), 1.0, 0.9) if s > 0 else box(M, -9.4, -8.9, -31, 31, -0.9, -0.1, C3(PIERWD), 1.0, 0.9)
    for y in np.linspace(-27.5, 27.5, 5 if tk.LOW else 8): box(M, -9.2, 9.2, y-0.25, y+0.25, -1.3, -0.35, C3(PIERWD), 1.0, 0.9)
    for ya in np.arange(-28, 28.5, 8.0):  # brass fish-scales lead the eye to the tip
        M.quad([(0, ya+0.7, 0.012), (0.45, ya, 0.012), (0, ya-0.7, 0.012), (-0.45, ya, 0.012)], C3(GOLD), (0, 0, 1), 1.1)
    M.quad([(-0.08, -31, 0.012), (0.08, -31, 0.012), (0.08, 31, 0.012), (-0.08, 31, 0.012)], C3(GOLDD), (0, 0, 1), 1.1)
    box(M, -9.5, 9.5, -31.9, -30.7, -0.45, 0.04, C3(PIERWD), 1.0, 0.9)  # the tip: a brass-bound end beam
    box(M, -9.55, 9.55, -32.0, -31.7, -0.5, 0.05, C3(GOLD), 1.08, 0.9)
    if not tk.LOW:
        for s in (-1, 1):
            for y in np.arange(-28, 29, 7.0): extra.append(cyl(0.42, 0.42, 7.7, C3(PIERWD), at=(s*8.0, y, -9.0), seg=8))
    return T('PierDeck', M.part(), extra, floor=None, rays=10)
@reg('PierSpot')
def pierspot(n):
    M = Mesh(); extra = []; N = 28
    for k in range(N):  # brass ring inlaid flush, a wave mark in its middle
        a0, a1 = 2*math.pi*k/N, 2*math.pi*(k+1)/N
        M.quad([(1.45*math.cos(a0), 1.45*math.sin(a0), 0.05), (1.45*math.cos(a1), 1.45*math.sin(a1), 0.05), (1.7*math.cos(a1), 1.7*math.sin(a1), 0.05), (1.7*math.cos(a0), 1.7*math.sin(a0), 0.05)], C3(GOLD), (0, 0, 1), 1.08)
    xs = np.linspace(-0.9, 0.9, 9); pts = [(x, 0.3*math.sin(x*math.pi*1.4)) for x in xs]
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        d = np.array([x1-x0, y1-y0]); d = d/np.linalg.norm(d); nn = np.array([-d[1], d[0]])*0.07
        M.quad([(x0-nn[0], y0-nn[1], 0.055), (x1-nn[0], y1-nn[1], 0.055), (x1+nn[0], y1+nn[1], 0.055), (x0+nn[0], y0+nn[1], 0.055)], C3(GOLDD), (0, 0, 1), 1.1)
    extra.append(cyl(0.09, 0.09, 1.2, C3(IRON), at=(0, -1.9, 0), seg=8))  # rod rest, facing the water
    extra.append(rail([(-0.28, -1.9, 1.2), (0.28, -1.9, 1.2)], 0.14, 0.14, GOLD, (0, 1, 0), 0.04, 3))
    extra.append(rail([(0.28, -1.9, 1.2), (0.3, -2.25, 1.3)], 0.12, 0.12, GOLD, (0, 1, 0), 0.04, 2))
    return T('PierSpot', M.part(), extra, floor=None, rays=10)
# -- promenades -------------------------------------------------------------------------------------------------------------------------
def prom(variant):
    def build(n):
        M = Mesh(); r = rnd(60+variant); extra = []; nb = 11 if tk.LOW else 23; bw = 12.6/nb
        plate(M, -6.3, 6.3, -10, 10, c=PIERWD, z=-0.25)
        for i in range(nb):  # boards along Y, side by side
            x0 = -6.3+i*bw+0.02; x1 = x0+bw-0.04
            box(M, x0, x1, -10, 10, -0.25, 0.0, jit(PIERW, r, 0.05), 1.05, 0.9)
        box(M, -6.3, 6.3, -10.4, -9.6, -0.5, 0.04, C3(PIERWD), 1.04, 0.9)  # timber edge at the beach
        for xi in np.linspace(-5.5, 5.5, 5): box(M, xi-0.18, xi+0.18, -10.6, -10.1, -4.0, -0.5, C3(PIERWD), 1.0, 0.9)
        if variant == 0:
            extra.append(boulder((1.3, 1.0, 0.9), (-3.5, 9.2, 0.4), 3, STONE, STONEL, MOSS))
            extra.append(boulder((1.0, 0.9, 0.7), (4.0, 9.5, 0.3), 5, STONE, STONEL, MOSS))
            if not tk.LOW: extra.append(grass(scatter_grass(r, -6, 6, 9.0, 9.7, 0.0, 12), n=4, h=0.7, lo=LEAFD, hi=LEAFL, seed=variant, w=0.07))
        else:
            box(M, -5.7, 5.7, 8.6, 9.8, -0.1, 0.8, C3(WOODD), 1.05, 0.9)  # planter with grasses along the back edge
            if not tk.LOW: extra.append(grass(scatter_grass(r, -5.2, 5.2, 8.9, 9.5, 0.8, 16), n=4, h=0.8, lo=LEAFD, hi=LEAFL, seed=variant, w=0.07))
        return T('PromenadeA' if variant == 0 else 'PromenadeB', M.part(), extra, floor=None, rays=10)
    return build
ALL_PROM = {}
reg('PromenadeA')(prom(0)); reg('PromenadeB')(prom(1))

# The gear that brings a catch in: the landing net, the reel on the fishing button, and the fishing boat for giants with every part that moves.
# Space: Blender, front (bow) -Y, up +Z, 1 unit = 1 stud. The boat floats: z = 0 is the water line. Its deck lies at DECK; the giant surfaces
# on its +X side (the game's -X). Where the game puts the moving parts: the game source, table AT, same numbers as below.
import math, numpy as np
import tk
from tk import *
from kit import Model, Part, V, norm, catmull, loft, ball, lathe, cyl, torus, blade, rgb, mix, sm
TAU = math.tau
FAR = ('Hunter', 'HunterHouse')
DECK = 4.2
_loft = loft
def loft(pts, radii, *a, **k): return _loft(pts, [(*r, r[1]) if hasattr(r, '__len__') and len(r) == 2 else r for r in radii], *a, **k)
STEEL, STEELD, STEELL = '#8C9BA6', '#5C6B78', '#C4D0D6'
def shiny(c, z0=-1.0, z1=1.0): return lambda p, *a: mix(mix(c, '#1d2430', 0.28), mix(c, '#ffffff', 0.3), sm((p[2]-z0)/(z1-z0)))
def tube(pts, r, c, n=None, sec=6): return loft([V(p) for p in pts], [r]*len(pts), c, None, 4 if tk.LOW else sec, n or max(2, len(pts)*3))
def bolt(at, d, r=0.09, c=GOLDD): return nail(at, d, r, c)
def ropey(p, u, a): return mix(ROPE, '#b99c68', 0.5+0.5*math.sin(u*60+a))
# -- landing net -----------------------------------------------------------------------------------------------------------------------------
def cords(F, nu, nv, r, c, W=None, wrap=False):  # diamond mesh over a surface F(u, v); W(u, v) -> weights
    ps = []; hu = 1/nu
    for i in range(nu) if wrap else range(-nv//2-1, nu+nv//2+2):
        for s in (1, -1):
            pts, ws = [], []
            for k in range(nv+1):
                u = (i+s*k*0.5)*hu
                if not wrap and not -1e-6 <= u <= 1+1e-6: continue
                pts.append(V(F(u % 1 if wrap else u, k/nv))); ws.append(W(u, k/nv) if W else None)
            if len(pts) < 2: continue
            VV, FF, WW, n = [], [], [], len(pts)
            for k, p in enumerate(pts):
                d = norm(pts[min(k+1, n-1)]-pts[max(k-1, 0)]); a = norm(np.cross(d, (0.3, 0.2, 0.93))); b = np.cross(d, a)
                for j in range(3): t = TAU*j/3; VV.append(p+(a*math.cos(t)+b*math.sin(t))*r); WW.append(ws[k])
            for k in range(n-1):
                for j in range(3): FF.append((k*3+j, k*3+(j+1) % 3, k*3+3+(j+1) % 3, k*3+3+j))
            q = Part(VV, FF, np.array([rgb(c)*(0.9+0.14*((k//3+i) % 2)) for k in range(len(VV))]), WW if W else None, angle=80); q.thin = True; ps.append(q)
    return ps
@reg('LandingNet')
def landing_net(n):
    """Round hoop of steam-bent ash, brass ferrule at the throat, knotted bag. The bag hangs from bone Sag, the rim stays with Root."""
    R, D = 2.4, 1.75
    def rim(a): k = 0.5+0.5*math.sin(a); return V(math.cos(a)*R*(1-0.1*k**3), math.sin(a)*R*(1+0.05*k**6), 0)
    ring = [rim(a) for a in np.linspace(0, TAU, 41)]; wood = []
    for off, w, c in ((0.0, 0.17, '#C98F55'), (0.11, 0.075, '#7E4B2C')):
        P = [p*(1+off/R) for p in ring]; VV, FF, C = [], [], []
        for i in range(40):
            d = norm(P[(i+1) % 40]-P[i-1]); s = np.cross(d, (0, 0, 1))
            for j in range(8): t = TAU*j/8; VV.append(P[i]+s*math.cos(t)*w*0.7+V(0, 0, math.sin(t)*w)); C.append(rgb(c)*(1+0.12*math.sin(t)+0.05*math.sin(i*2.1)))
        for i in range(40):
            for j in range(8): FF.append((i*8+j, ((i+1) % 40)*8+j, ((i+1) % 40)*8+(j+1) % 8, i*8+(j+1) % 8))
        q = Part(VV, FF, np.clip(C, 0, 1), angle=60); q.fix = True; wood.append(q)
    lash = [torus(0.2, 0.05, ropey_plain, rim(a), (0, 0, a), 10, 5) for a in np.linspace(0, TAU, 25)[:-1]]
    throat = [tube([rim(math.pi/2+s*0.5)+V(0, 0.02, 0), (s*0.42, R+0.42, 0), (s*0.1, R+0.95, 0)], 0.11, '#9A623A', 8, 7) for s in (-1, 1)]
    neck = [lathe([(0.12, -0.62), (0.25, -0.55), (0.22, -0.4), (0.2, 0.3), (0.26, 0.36), (0.26, 0.48), (0.16, 0.55)], shiny(GOLD, -0.3, 0.3), (0, R+0.62, 0), (math.pi/2, 0, 0), 14), fishmark(0.62, (0, R+0.5, 0.2), 0, CORAL)]
    neck[1] = [p.xf((-math.pi/2, 0, 0), (0, R+0.4, 0.22)) for p in fishmark(0.7, (0, 0, 0), 0, CORAL, t=0.08)]
    def F(u, v):
        a = u*TAU; e = rim(a)*0.985; k = math.cos(v*math.pi/2)**0.62; return V(e[0]*k, e[1]*k, -0.06-D*math.sin(v*math.pi/2)**1.25)
    def W(u, v): k = sm(v*1.15); return {'Root': 1-k, 'Sag': k}
    bag = cords(F, 26, 11, 0.032, '#DDEBDD', W, True); knots = []
    for q in range(3):
        v = (q+1)*0.235; P = [F(u, v) for u in np.linspace(0, 1, 27)]; t = loft(P, [0.045]*27, '#7FC4B6', None, 4, 40); t.W = [dict(W(0, v))]*len(t.V); knots.append(t)
    T_ = T(n, wood, lash, throat, neck, bag, knots, floor=None, reach=1.2)
    T_.bone('Root', None, (0, 0, 0)); T_.bone('Sag', 'Root', (0, 0, -D))
    for p in T_.parts:
        if p.W is None: p.W = [{'Root': 1.0}]*len(p.V)
    T_.view = [((0, 0.6, -0.5), 3.4, 30, 28), ((0, 0.6, -0.5), 3.2, 60, -20)]; return T_
def ropey_plain(p): return mix(ROPE, '#B49255', 0.5+0.5*math.sin(p[0]*31+p[1]*27))
@reg('LandingGrip')
def landing_grip(n):  # the handle where the hands are: cork, wound cord, brass rings; origin = right hand, hoop toward -Y
    prof = [(0.05, -1.16), (0.17, -1.1), (0.19, -0.96), (0.15, -0.8), (0.135, -0.5), (0.15, 0.0), (0.135, 0.45), (0.13, 1.2), (0.15, 1.8), (0.135, 2.2), (0.12, 2.35)]
    body = lathe(prof, lambda p: mix('#B9793F', '#E0A867', 0.5+0.5*math.sin(p[1]*5+math.sin(p[0]*20)*0.7)), (0, 0, 0), (math.pi/2, 0, 0), 12)
    rings = [lathe([(0.13, -0.06), (0.2, -0.05), (0.2, 0.05), (0.13, 0.06)], shiny(GOLD, -0.2, 0.2), (0, -z, 0), (math.pi/2, 0, 0), 12) for z in (-0.8, 0.62, 1.1, 2.3)]
    wrap = [torus(0.15, 0.036, TEAL if i % 6 else CREAM, (0, -(0.7+0.056*i), 0), (math.pi/2, 0, 0), 10, 5) for i in range(7)]
    loop = [tube([(0, 1.1, 0), (0.05, 1.45, -0.16), (0, 1.62, -0.34), (-0.05, 1.42, -0.2), (0, 1.12, 0)], 0.035, ROPE, 14, 5)]
    m = T(n, body, rings, wrap, loop, floor=None, reach=0.8); m.view = [((0, -0.5, 0), 1.9, 90, 10)]; return m
@reg('LandingShaft')
def landing_shaft(n):  # one stud of the blank, stretched by the game along its length
    m = T(n, loft([(0, -0.5, 0), (0, 0.5, 0)], [0.1, 0.1], lambda p, u, a: mix('#35566F', '#7FA3BC', 0.5+0.5*math.sin(a+0.6)), None, 10, 2), floor=None, reach=0.3); return m
# -- the reel on the button ------------------------------------------------------------------------------------------------------------------
@reg('HudReel')
def hud_reel(n):
    """A brass and turquoise reel seen from the front (-Y): rim with a wave of scales, spool full of line, hub, foot."""
    q = math.pi/2; ps = [lathe([(1.02, -0.3), (1.22, -0.24), (1.27, -0.12), (1.27, 0.2), (1.18, 0.3), (1.0, 0.3)], lambda p: mix('#C98A1E', '#FFE08A', sm((p[2]+1.2)/2.4)), (0, 0, 0), (q, 0, 0), 40, cap=False)]
    ps += [lathe([(0.0, 0.0), (1.08, 0.0)][::-1], lambda p: mix('#0F4E66', '#1C7F95', sm((p[2]+1)/2)), (0, 0.24, 0), (q, 0, 0), 40)]
    ps += [torus(0.42+0.075*i, 0.052, mix('#EAF9F4', '#8FE6D6', (i % 3)/2.4), (0, -0.02-0.012*i, 0), (q, 0, 0), 36, 6) for i in range(8)]
    ps += [nail((math.cos(TAU*(i+0.5)/8)*1.13, -0.3, math.sin(TAU*(i+0.5)/8)*1.13), (0, -1, 0), 0.075, '#FFF3C4') for i in range(8)]
    for i in range(3):  # curved spokes of the side plate
        a = TAU*i/3+0.5; pts = [(math.cos(a+k*0.5)*(0.3+0.78*k), -0.2, math.sin(a+k*0.5)*(0.3+0.78*k)) for k in np.linspace(0, 1, 6)]; ps.append(loft(pts, [(0.13, 0.08), (0.1, 0.07), (0.13, 0.08)], lambda p, *a_: mix('#D59A2B', '#FFE59A', sm((p[2]+1)/2)), None, 8, 10))
    ps += [lathe([(0.36, 0.1), (0.36, -0.3), (0.28, -0.4), (0.0, -0.42)], lambda p: mix('#B0641F', '#FFC978', sm((p[2]+0.35)/0.7)), (0, 0, 0), (-q, 0, 0), 24)]
    ps[-1].xf((0, 0, 0), (0, 0, 0)); ps[-1].fix = True; ps[0].fix = True
    ps += [cube((0.34, 0.3, 0.5), (0, 0.05, 1.42), (0, 0, 0), '#D59A2B', 0.08), cube((1.5, 0.34, 0.2), (0, 0.05, 1.68), (0, 0, 0), '#1C7F95', 0.09)]
    m = T(n, ps, floor=None, reach=0.9, dark=0.55); m.view = [((0, 0, 0.1), 1.9, 0, 10)]; return m
@reg('HudReelCrank')
def hud_crank(n):  # turns about the axis that points at the player (Y); the knob comes toward the finger
    q = math.pi/2; arm = loft([(-0.42, -0.5, 0), (0, -0.54, 0), (0.55, -0.52, 0), (1.0, -0.5, 0)], [(0.2, 0.08), (0.21, 0.09), (0.12, 0.08), (0.15, 0.08)], lambda p, *a: mix('#8FA5B2', '#F4FBFF', sm((p[2]+0.2)/0.4)), None, 10, 14)
    ps = [arm, lathe([(0.0, -0.68), (0.13, -0.66), (0.2, -0.56), (0.2, -0.42)], lambda p: mix('#C98A1E', '#FFE79B', sm((p[2]+0.2)/0.4)), (0, 0, 0), (-q, 0, 0), 16), ball((-0.42, -0.5, 0), (0.17, 0.12, 0.17), GOLD, None, 12, 8)]
    ps[1].V[:, 1] = -np.abs(ps[1].V[:, 1]); ps[1].fix = True
    ps += [lathe([(0.07, 0.0), (0.12, 0.1), (0.23, 0.22), (0.27, 0.42), (0.2, 0.6), (0.0, 0.66)], lambda p: mix('#E2512F', '#FFA27A', sm((p[2]+0.25)/0.5)), (1.0, -0.52, 0), (q, 0, 0), 18)]
    m = T(n, ps, floor=None, reach=0.6, dark=0.6); m.view = [((0.2, -0.5, 0), 1.5, 25, 15)]; return m
# -- the fishing boat ------------------------------------------------------------------------------------------------------------------------
L, B = 42.0, 14.0
def beam(s): return max(0.16, B/2*(1-(1-min(s/0.46, 1))**2.3)**0.72*(1-0.17*sm((s-0.6)/0.4)))
def keel(s): return -2.3+5.0*(max(0, 0.17-s)/0.17)**1.7+1.3*sm((s-0.7)/0.3)
def sheer(s): return 6.0+3.2*(max(0, 0.5-s)/0.5)**2+0.9*(max(0, s-0.55)/0.45)**2
def shell(s, z, side, inset=0.0):  # point of the hull at station s (0 stem, 1 transom) and height z
    a, b = keel(s), sheer(s); t = min(1, max(0, (z-a)/(b-a))); e = 0.2+0.72*(max(0, 0.42-s)/0.42)**1.15
    x = max(0.05, beam(s)*t**e-inset); y = -22+L*s+4.2*(1-t)**1.25*(max(0, 0.22-s)/0.22); return V(side*x, y, a+(b-a)*t)
def strake(side, zf0, zf1, c, n, step=0.0, inset=0.0, k=1, flip=False, c2=None):  # one plank from bow to stern between two height functions
    S = np.linspace(0, 1, n)**1.12; VV, C = [], []; r = rnd(int(rgb(c).sum()*999)+7*(side > 0))
    for i, s in enumerate(S):
        z0, z1 = zf0(s), zf1(s); g = 1+0.05*math.sin(s*61+side)+0.04*r.uniform(-1, 1)
        for j in range(k+1): u = j/k; p = shell(s, z0+(z1-z0)*u, side, inset); p[0] += side*step*(1-u); VV.append(p); C.append(rgb(mix(c, c2 or c, u))*g)
    F = [(i*(k+1)+j, (i+1)*(k+1)+j, (i+1)*(k+1)+j+1, i*(k+1)+j+1) for i in range(n-1) for j in range(k)]
    if (side < 0) != flip: F = [f[::-1] for f in F]
    if step:  # the lower edge of a clinker plank is visible
        b = len(VV)
        for i, s in enumerate(S): p = shell(s, zf0(s), side, inset); VV += [p]; C.append(rgb(c)*0.6)
        for i in range(n-1): f = (b+i, b+i+1, (i+1)*(k+1), i*(k+1)); F.append(f if side > 0 else f[::-1])
    q = Part(VV, F, np.clip(C, 0, 1), angle=40); q.thin = False; return q
def on_rail(s, side, dz=0.0, out=0.0): p = shell(s, sheer(s), side); return p+V(side*out, 0, dz)
def hullset():
    lo = tk.LOW; n = 13 if lo else 30; ps = []
    lo_z = lambda a: (lambda s: max(a, keel(s)+0.02)); top = lambda k: (lambda s: max(0.75, keel(s)+0.05)+(sheer(s)-max(0.75, keel(s)+0.05))*k)
    for side in (1, -1):
        ps.append(strake(side, keel, lo_z(0.35), CORALD, n, k=2 if lo else 4)); ps.append(strake(side, lo_z(0.35), lo_z(0.75), CREAM, n))
        tones = [NAVYD, NAVY, NAVY, mix(NAVY, NAVYL, 0.35), TEAL, CREAM]; edge = [0, 0.19, 0.38, 0.57, 0.75, 0.9, 1.0]
        for i, c in enumerate(tones): ps.append(strake(side, top(edge[i]), top(edge[i+1]), c, n, 0 if lo else 0.09))
        ps.append(strake(side, lambda s: DECK-0.3, sheer, CREAM, n, 0, 0.42, 1, True, '#DCC9A4'))  # inside of the bulwark
        cap = [on_rail(s, side, 0.1, -0.16) for s in np.linspace(0, 1, 9 if lo else 17)]; ps.append(rail(cap, 0.78, 0.34, WOODL, (0, 0, 1), 0.12, None, 5+side, ends=True))
        rub = [shell(s, top(0.75)(s), side)+V(side*0.1, 0, 0) for s in np.linspace(0.03, 1, 8 if lo else 15)]; ps.append(rail(rub, 0.34, 0.34, GOLD, (0, 0, 1), 0.1, None, 9+side))
        if not lo:
            for s in np.linspace(0.09, 0.96, 17):  # frames along the bulwark
                a, b = shell(s, DECK, side, 0.5), shell(s, sheer(s)-0.1, side, 0.5); ps.append(rail([a, b], 0.34, 0.3, WOODD, (0, 1, 0), 0.06, 2, int(s*90)))
    # transom, planked across, with a carved plate
    e = [keel(1), 0.35, 0.75]+[top(k)(1) for k in (0.19, 0.38, 0.57, 0.75, 0.9, 1.0)]; cs = [CORALD, CREAM, NAVYD, NAVY, NAVY, NAVYL, TEAL, CREAM]
    for a, b, c in zip(e[:-1], e[1:], cs):
        P = [shell(1, a, -1), shell(1, a, 1), shell(1, b, 1), shell(1, b, -1)]; ps.append(Part(P, [(1, 0, 3, 2)], np.tile(rgb(c), (4, 1)), angle=30))
    w = shell(1, DECK, 1)[0]; ps.append(cube((w*2-0.4, 0.4, sheer(1)-DECK+0.2), (0, 19.75, (DECK+sheer(1))/2), (0, 0, 0), CREAM, 0.08)); ps.append(rail([(-w-0.1, 20, sheer(1)+0.1), (w+0.1, 20, sheer(1)+0.1)], 0.78, 0.34, WOODL, (0, 0, 1), 0.12, 3, 3, ends=True))
    ps += put(fishmark(3.4, (0, 0, 0), 0, GOLD, t=0.24), (0, 20.05, 3.9), 180)
    stem = [(0, -22.35, sheer(0)+1.0)]+[(0, shell(0, z, 1)[1]-0.12, z) for z in (8.6, 7.2, 5.8, 4.4, 3.2)]+[(0, shell(q, keel(q), 1)[1]-0.1, keel(q)-0.05) for q in (0.02, 0.06, 0.1, 0.15, 0.22, 0.32)]; ps.append(rail(stem, 0.5, 0.62, WOODD, (1, 0, 0), 0.12, 6 if lo else 14, 3, ends=True))
    # deck
    under = [shell(s, DECK, 1, 0.3) for s in np.linspace(0.02, 1, 14)]; VV = [(q*p[0], p[1], DECK-0.12) for p in under for q in (-1, 1)]; ps.append(Part(VV, [(i*2, i*2+1, i*2+3, i*2+2) for i in range(13)], np.tile(rgb('#4E3424'), (28, 1)), angle=30))
    SS = np.linspace(0, 1, 160); W_ = np.array([shell(s, DECK, 1, 0.36) for s in SS]); m = 7 if lo else 17; w = 13.4/m; r = rnd(4)
    for i in range(m):
        x = -6.7+w*(i+0.5); ok = W_[W_[:, 0] > abs(x)+w*0.42]
        if len(ok) < 4: continue
        y0, y1 = ok[0][1], min(ok[-1][1], 19.6); cut = [y0]+([] if lo else sorted([y0+(y1-y0)*r.uniform(0.25, 0.45), y0+(y1-y0)*r.uniform(0.6, 0.8)]))+[y1]
        for a, b in zip(cut[:-1], cut[1:]): ps.append(slat((x, a+0.03, DECK-0.14), (x, b-0.03, DECK-0.14), w-0.06, 0.16, (0, 0, 1), hue(WOOD, r, 0.09), 0.05, None, i*5))
    return ps
def buoy(at, yaw, s=1.0):  # lifebuoy flat against a wall that looks along -Y before yaw
    ps = []
    for i in range(8): q = torus(0.72, 0.2, CORAL if i % 2 else '#FFF8EA', (0, 0, 0), (0, 0, TAU*i/8), 24, 6 if tk.LOW else 9, (1, 0.85), arc=1/8); q.xf((math.pi/2, 0, 0), (0, 0, 0)); ps.append(q)
    ps += small(*[torus(0.23, 0.045, ROPE, (math.cos(a)*0.72, 0, math.sin(a)*0.72), (0, 0, 0), 8, 4) for a in (0.4, 2.0, 3.5, 5.1)]); return put([p.xf((0, 0, 0), (0, 0, 0), s) for p in ps], at, yaw)
def searchlight(at, yaw, tilt=8):  # lamp on a fork; lens in the glow layer
    q = math.pi/2; pot = lathe([(0.0, 0.62), (0.34, 0.58), (0.56, 0.3), (0.66, -0.16), (0.76, -0.22), (0.76, -0.4), (0.64, -0.42), (0.62, -0.3)], shiny(STEELL, -0.7, 0.7), (0, 0, 0), (-q, 0, 0), 9 if tk.LOW else 18, cap=False); pot.fix = True
    lens = lathe([(0.63, -0.33), (0.4, -0.42), (0.0, -0.46)], lambda p: mix('#FFF6D2', '#FFE08A', sm(abs(p[0])+abs(p[2]))), (0, 0, 0), (-q, 0, 0), 9 if tk.LOW else 18, cap=False); lens.fix = True; lens.layer = 'glow'
    for p in (pot, lens): p.xf((math.radians(tilt), 0, 0), (0, 0, 1.15))
    fork = [tube([(0, 0, 0), (0, 0, 0.3)], 0.14, IRON, 2, 7), tube([(-0.8, 0, 1.15), (-0.78, 0, 0.55), (0, 0, 0.3), (0.78, 0, 0.55), (0.8, 0, 1.15)], 0.08, IRON, 12, 6)]
    return put([pot, lens]+fork, at, yaw)
def anchor(at, yaw=0, s=1.0):
    c = shiny(STEELD, -2, 1); ps = [tube([(0, 0, 1.0), (0, 0, -1.5)], 0.14, c, 3, 8), torus(0.27, 0.08, c, (0, 0, 1.26), (math.pi/2, 0, 0), 14, 6), tube([(-0.85, 0, 0.62), (0.85, 0, 0.62)], 0.1, WOODD, 2, 7), tube([(-1.2, 0, -0.62), (-0.85, 0, -1.25), (0, 0, -1.62), (0.85, 0, -1.25), (1.2, 0, -0.62)], 0.15, c, 14, 8)]
    for q in (-1, 1): ps.append(blade([(q*1.02, 0, -1.02), (q*1.22, 0, -0.6), (q*1.34, 0, -0.2)], [0.1, 0.3, 0.02], (0, 1, 0), STEELD, None, 0.1, 6, 4))
    return put([p.xf((0, 0, 0), (0, 0, 0), s) for p in ps], at, yaw)
def cabin():
    lo = tk.LOW; z = DECK; ps = []; x, y0, y1, h = 3.7, 3.0, 12.0, 6.6
    ps += [cube((x*2, y1-y0, 2.3), (0, (y0+y1)/2, z+1.15), (0, 0, 0), NAVY, 0.1, 3)]  # planked lower half
    for s in (-1, 1):
        ps += small(*[slat((s*(x+0.0), y0+0.45+i*0.9, z+0.1), (s*(x+0.0), y0+0.45+i*0.9, z+2.2), 0.8, 0.14, (s, 0, 0), hue(NAVY, rnd(i), 0.07), 0.05, 2, i) for i in range(10)])
    ps += [cube((x*2-0.1, y1-y0-0.1, h-2.2), (0, (y0+y1)/2, z+2.2+(h-2.2)/2), (0, 0, 0), PLASTER, 0.1, 5), cube((x*2+0.3, y1-y0+0.3, 0.3), (0, (y0+y1)/2, z+2.35), (0, 0, 0), WOODL, 0.1, 6)]
    for sx in (-1, 1):
        for y in (y0, y1): ps.append(rail([(sx*x, y, z), (sx*x, y, z+h)], 0.5, 0.5, TIMBERD, (0, 1, 0), 0.1, 3, int(y)+sx))
        for y in (5.3, 9.6): ps += window(2.6, 2.3, (sx*(x+0.02), y, z+3.1), 90*sx, TIMBERD, True, (1, 1), True, None, 0.35, None, int(y))
        ps += buoy((sx*(x+0.22), 7.45, z+3.9), 90*sx, 0.95)
        ps.append(rail([(sx*(x-0.1), -0.4, z), (sx*(x-0.1), -0.4, z+h-0.1)], 0.42, 0.42, TIMBERD, (0, 1, 0), 0.09, 3, 30+sx)); ps.append(brace((sx*(x-0.1), -0.4, z+h-1.9), (sx*(x-0.1), 1.3, z+h-0.2), 0.34, TIMBERD, 0.3, 3)); ps.append(rail([(sx*x, -0.7, z+h), (sx*x, y1+0.5, z+h)], 0.46, 0.5, TIMBERD, (0, 0, 1), 0.1, 4, 8+sx))
    for i in (-1, 0, 1): ps += window(1.9, 2.5, (i*2.35, y0-0.03, z+3.0), 0, TIMBERD, True, (0, 0), False, None, 0.25, None, 20+i)
    ps += door(2.0, 4.6, (0, y1+0.03, z), 180, TEAL, TIMBERD, 0.5, 5)
    roof, _ = gable(x+1.0, z+h-0.1, z+h+2.7, -1.2, y1+1.0, (CORAL, CORALD, CORALL), 1.25, 0.32, 0.3, 0.5, TIMBER, 4, 0.75, False); ps += roof
    # gable ends
    for y, s in ((-0.7, 1), (y1+0.5, -1)):
        q = Part([(-x-0.3, y, z+h), (x+0.3, y, z+h), (0, y, z+h+2.35)], [(0, 1, 2) if s > 0 else (2, 1, 0)], np.tile(rgb(PLASTER), (3, 1)), angle=20); ps.append(q)
    ps += put(fishmark(2.2, (0, 0, 0), 0, GOLD), (0, -0.78, z+h+0.8), 0); ps += lantern((-2.7, -0.95, z+h-0.1), 0.62, CORALD, 0.35, 2)+lantern((2.7, -0.95, z+h-0.1), 0.62, CORALD, 0.35, 3)
    # helm stand under the porch; the wheel itself turns (HunterWheel)
    ps += [loft([(0, 1.7, z), (0, 1.7, z+1.2), (0, 1.5, z+2.4)], [(0.62, 0.5), (0.42, 0.36), (0.6, 0.45)], lambda p, *a: mix(TIMBERD, WOOD, sm((p[2]-z)/2.4)), None, 10, 8), lathe([(0.0, 0.3), (0.36, 0.26), (0.44, 0.0), (0.44, -0.1)][::-1], GOLD, (0, 1.65, z+2.55), (0, 0, 0), 14), lathe([(0.16, 0), (0.16, 0.5)], GOLDD, (0, 1.6, z+2.4), (math.pi/2, 0, 0), 10)]
    # mast with radar bar, horn and lights
    ps += [tube([(0, 9.5, z+h+2.2), (0, 9.5, z+h+7.2)], 0.17, WOODD, 4, 8), tube([(-1.5, 9.5, z+h+5.4), (1.5, 9.5, z+h+5.4)], 0.09, WOODD, 2, 6), ball((0, 9.5, z+h+7.35), 0.27, GOLD, None, 10, 7)]
    ps += small(*[rope([(s*1.4, 9.5, z+h+5.4), (s*2.6, 11.5, z+h+1.6)], 0.045) for s in (-1, 1)], blade([(0.1, 9.55, z+h+6.7), (0.1, 10.6, z+h+6.5), (0.1, 11.6, z+h+6.75)], [0.55, 0.45, 0.05], (1, 0, 0), CORAL, None, 0.04, 8, 4, 0.12))
    for s in (-1, 1): ps += searchlight((s*2.35, -0.55, z+h+0.72), s*7, 10)
    return ps
def engine():  # aft deck: open steam-age engine; flywheel and shaft turn as HunterGear, smoke leaves the funnel
    z = DECK; b = shiny(TEALD, z, z+3); ps = [cube((3.3, 3.4, 1.0), (0, 15.6, z+0.5), (0, 0, 0), IRON, 0.14, 2), cube((2.5, 2.7, 1.6), (0, 15.6, z+1.7), (0, 0, 0), TEALD, 0.24, 3)]
    ps += [lathe([(0.62, 0), (0.62, 1.1), (0.74, 1.14), (0.74, 1.34), (0.5, 1.42), (0.2, 1.6)], shiny(COPPER, -0.6, 0.6), (s*0.68, 15.6, z+2.45), (0, 0, 0), 9 if tk.LOW else 16) for s in (-1, 1)]
    ps += [tube([(s*0.68, 15.6, z+4.0), (s*0.68, 15.6, z+4.45), (s*0.5, 14.4, z+4.6), (0, 13.6, z+4.7)], 0.13, GOLD, 12, 7) for s in (-1, 1)]
    ps += [lathe([(0.7, 0), (0.78, 0.2), (0.68, 0.4), (0.62, 4.6), (0.62, 6.0), (0.86, 6.35), (0.92, 6.8), (0.74, 6.82), (0.66, 6.3)], lambda p: rgb(NAVYD) if p[2] > z+10.4 else rgb(CREAM) if p[2] > z+8.7 else mix(CORALD, CORAL, sm((p[2]-z-4)/4)), (0, 13.6, z+4.2), (0, 0, 0), 12 if tk.LOW else 20, cap=False)]
    ps += [loft([(0, 13.6, z), (0, 13.6, z+4.3)], [0.72, 0.72], IRON, None, 14, 3), torus(0.68, 0.09, GOLD, (0, 13.6, z+8.7), (0, 0, 0), 18, 6)]
    ps += [cube((0.6, 0.7, 1.5), (s*1.75, 15.6, z+1.6), (0, 0, 0), IRON, 0.1) for s in (-1, 1)]+small(*[porthole(0.36, (s*0.62, 14.22, z+1.75), 0, GOLD, False, 3, False, 6) for s in (-1, 1)], *[bolt((sx*1.55, y, z+1.02), (0, 0, 1), 0.11) for sx in (-1, 1) for y in (14.2, 15.6, 17.0)])
    return ps
def bowgear():
    z = DECK; ps = []; q = math.pi/2
    # the reel stand: two iron cheeks on a brass bound plinth (drum = HunterReel at y -10, crank = HunterCrank at y -8.35, both 3 above the deck)
    ps += [cube((4.4, 3.9, 0.42), (0, -9.4, z+0.2), (0, 0, 0), WOODD, 0.12, 2), cube((4.0, 3.5, 0.14), (0, -9.4, z+0.46), (0, 0, 0), GOLDD, 0.05, 2)]
    for s in (-1, 1):
        for a, b in (((s*1.75, -11.0, z+0.5), (s*1.75, -10.05, z+3.05)), ((s*1.75, -8.0, z+0.5), (s*1.75, -10.0, z+3.05)), ((s*1.75, -7.9, z+0.5), (s*1.75, -8.35, z+3.0))): ps.append(rail([a, b], 0.3, 0.42, STEELD, (1, 0, 0), 0.08, 3, 4))
        ps += [cyl(0.42, 0.42, 0.5, GOLD, (s*1.75, -10, z+3), (0, q, 0), 16), cyl(0.32, 0.32, 0.46, GOLD, (s*1.75, -8.35, z+3), (0, q, 0), 14), rail([(s*1.75, -10, z+3), (s*1.75, -8.35, z+3)], 0.2, 0.34, STEEL, (0, 0, 1), 0.06, 2, 3)]
    # bow arch with the line roller
    yb = -18.6; ps += [rail([(s*2.05, yb+0.8, z), (s*1.8, yb, z+3.4), (s*0.75, yb-1.0, z+6.0)], 0.42, 0.42, TIMBERD, (0, 1, 0), 0.1, 8, 9+s) for s in (-1, 1)]
    ps += [cyl(0.34, 0.34, 1.7, GOLD, (0, yb-1.05, z+6.1), (0, q, 0), 14), cyl(0.5, 0.5, 0.14, GOLDD, (-0.72, yb-1.05, z+6.1), (0, q, 0), 16), cyl(0.5, 0.5, 0.14, GOLDD, (0.72, yb-1.05, z+6.1), (0, q, 0), 16)]
    ps += searchlight((0, yb+0.05, z+6.3), 0, 4) if False else []
    # windlass with chain, anchor at the bow
    ps += [cyl(0.45, 0.45, 1.8, IRON, (0, -15.2, z+0.85), (0, q, 0), 14), cube((0.3, 1.0, 1.4), (-1.05, -15.2, z+0.7), (0, 0, 0), TIMBERD, 0.08), cube((0.3, 1.0, 1.4), (1.05, -15.2, z+0.7), (0, 0, 0), TIMBERD, 0.08)]
    ps += small(*[torus(0.2, 0.06, STEEL, (0.0+0.04*(i % 2), -15.7-i*0.3, z+0.95+0.02*i), (q*(i % 2), 0, 0), 8, 5, (1, 1)) for i in range(9)])
    for s in (-1, 1): p = shell(0.13, 6.2, s); ps += anchor(p+V(s*0.42, 0, -0.2), 62*s, 0.95)
    # carved bow fish and cleats
    for s in (-1, 1): p = shell(0.2, 5.3, s); ps += put(fishmark(2.6, (0, 0, 0), 0, GOLD, right=s < 0, t=0.18), (p[0]+s*0.05, p[1], p[2]), s*66)
    for s in (-1, 1):
        for f in (0.28, 0.9): p = on_rail(f, s, 0.42, -0.2); ps += [tube([p+V(0, -0.55, 0.12), p+V(0, 0, 0), p+V(0, 0.55, 0.12)], 0.1, STEELD, 6, 6)]
    return ps
def workdeck():  # hoist mast, winch bed, net roller, fenders, stores
    z = DECK; ps = []; q = math.pi/2; mx, my = 4.7, 0.6
    ps += [lathe([(0.75, 0), (0.75, 0.35), (0.5, 0.5), (0.42, 3.0), (0.36, 11.2), (0.46, 11.3), (0.46, 11.7), (0.2, 11.8)], lambda p: mix(TIMBERD, WOOD, sm((p[2]-z)/12)), (mx, my, z), (0, 0, 0), 9 if tk.LOW else 14), torus(0.45, 0.1, GOLD, (mx, my, z+3.0), (0, 0, 0), 16, 6), torus(0.42, 0.1, GOLD, (mx, my, z+10.9), (0, 0, 0), 16, 6), cyl(0.62, 0.62, 0.5, IRON, (mx, my, z+4.2), (0, 0, 0), 14)]
    ps += small(*[rope([(mx, my, z+11.2), (a, b, c)], 0.05) for a, b, c in ((5.9, 7.5, 6.6), (3.7, -0.4, z+6.6))])
    ps += [cube((2.3, 1.9, 0.4), (3.6, -2.6, z+0.2), (0, 0, 0), IRON, 0.1, 3)]+[rail([(3.6+s*0.95, -2.6, z+0.3), (3.6+s*0.95, -2.6, z+1.75)], 0.24, 0.8, STEELD, (0, 1, 0), 0.08, 2, 5) for s in (-1, 1)]+[cube((0.75, 1.2, 1.1), (2.05, -2.6, z+0.75), (0, 0, 0), TEALD, 0.12, 4)]
    # roller along the +X rail that the net runs over
    a, b = V(6.85, -8.8, 7.0), V(6.85, 3.2, 7.0); ps += [cyl(0.3, 0.3, 12.0, WOODL, ((a+b)/2), (q, 0, 0), 10 if tk.LOW else 14)]+[cube((0.7, 0.4, 1.4), (6.75, y, 6.6), (0, 0, 0), IRON, 0.1) for y in (-9.0, -2.8, 3.4)]+[cyl(0.42, 0.42, 0.2, GOLD, (6.85, y, 7.0), (q, 0, 0), 14) for y in (-8.6, 3.0)]
    for s in (-1, 1):
        for f in (0.34, 0.62, 0.88):
            if s > 0 and f < 0.5: continue
            p = on_rail(f, s, 0, 0.1); g = lathe([(0.1, -1.0), (0.42, -0.8), (0.5, 0), (0.42, 0.8), (0.1, 1.0)], lambda v: mix('#E9DDC2', CORAL, 1 if abs(v[2]-(p[2]-1.7)) < 0.28 else 0), (p[0]+s*0.4, p[1], p[2]-1.7), (0, 0, 0), 8 if tk.LOW else 12); ps += [g]+small(rope([p+V(s*0.1, 0, 0.3), p+V(s*0.4, 0, -0.8)], 0.06))
    ps += crate((2.0, 1.8, 1.5), (-4.4, 14.2, z), 6, WOODL, 5)+crate((1.8, 1.7, 1.4), (-4.2, 16.3, z), -9, WOOD, 6)+small(*barrel((4.4, 14.4, z), 2.3, 0.85, WOOD, 3), *barrel((4.6, 16.4, z), 2.1, 0.8, TEAL, 4), *coil((-4.7, -3.2, z), 0.85, 4, 0.13), *coil((-3.9, -13.0, z), 0.6, 3, 0.11), *coil((4.6, 11.6, z), 0.6, 3, 0.11))
    ps += put([cube((3.0, 2.6, 0.5), (0, 0, 0.25), (0, 0, 0), WOODD, 0.1), planks((-1.4, -1.2, 0.5), (2.8, 0, 0), (0, 2.4, 0), 4, 0.12, WOODL, 0.05, 3)], (-3.4, 18.0, z), 0)
    ps += lantern((-5.4, 19.2, 8.6), 0.6, CORALD, 0.3, 4)+[tube([(-5.4, 19.7, 6.8), (-5.4, 19.7, 8.4), (-5.4, 19.2, 8.65)], 0.09, IRON, 8, 6)]
    return ps
def tidy(ps): return [p for p in flat(ps) if p is not None]
@reg('Hunter')
def hunter(n):
    """Working boat of the harbour for what no pier can hold: high flared bow, clinker planks, wheelhouse with a coral scale roof, hoist and engine."""
    m = T(n, tidy([hullset(), bowgear(), workdeck()]), floor=None, reach=4.5, dark=0.45)
    m.view = [((0, -1, 6), 24, 38, 16), ((0, -1, 6), 24, -50, 22), ((0, -1, 6), 23, 125, 14), ((0, -9, 7), 9, 30, 30), ((0, 0, 7), 10, 5, 12)]; return m
@reg('HunterHouse')
def hunter_house(n):  # wheelhouse and engine: the second half of the boat, same origin
    m = T(n, tidy([cabin(), engine()]), floor=DECK, reach=4.5, dark=0.45); m.view = [((0, 7, 11), 13, 38, 12), ((0, 7, 11), 13, 150, 14)]; return m
@reg('HunterWheel')
def hunter_wheel(n):  # helm: turns about Y, 2.1 across
    q = math.pi/2; ps = [torus(0.82, 0.1, lambda p: mix(TIMBERD, WOODL, sm(p[2]+0.5)), (0, 0, 0), (q, 0, 0), 28, 8, (1, 1.3)), torus(0.82, 0.05, GOLD, (0, -0.11, 0), (q, 0, 0), 28, 6), lathe([(0.0, -0.2), (0.16, -0.18), (0.24, -0.08), (0.24, 0.12)], GOLD, (0, 0, 0), (-q, 0, 0), 14)]
    for i in range(8): a = TAU*i/8; d = V(math.cos(a), 0, math.sin(a)); ps.append(loft([d*0.18, d*0.45, d*0.8, d*0.95, d*1.12, d*1.24], [0.06, 0.085, 0.06, 0.06, 0.09, 0.05], WOOD, None, 8, 12))
    ps[2].fix = True; m = T(n, ps, floor=None, reach=0.8, dark=0.6); m.view = [((0, 0, 0), 1.6, 25, 10)]; return m
@reg('HunterReel')
def hunter_reel(n):  # the great drum, axis X: brass flanges with spokes, gear rim, wound turquoise line
    q = math.pi/2; ps = [cyl(0.24, 0.24, 3.4, STEELL, (0, 0, 0), (0, q, 0), 12)]
    ps += [torus(0.98, 0.1, mix('#BFF3E8', '#54CDBB', (i % 2)*0.7), (-1.05+i*0.175, 0, 0), (0, q, 0), 26, 6) for i in range(13)]
    for s in (-1, 1):
        ps += [torus(1.3, 0.12, shiny(GOLD), (s*1.24, 0, 0), (0, q, 0), 32, 8), cyl(0.44, 0.44, 0.3, GOLDD, (s*1.24, 0, 0), (0, q, 0), 16)]
        for i in range(7): a = TAU*i/7; d = V(0, math.cos(a), math.sin(a)); e = V(0, math.cos(a+0.35), math.sin(a+0.35)); ps.append(loft([d*0.38+V(s*1.24, 0, 0), (d+e)*0.42+V(s*1.24, 0, 0), e*1.25+V(s*1.24, 0, 0)], [(0.1, 0.07), (0.08, 0.06), (0.1, 0.07)], GOLD, None, 6, 6))
    ps += [cube((0.24, 0.2, 0.2), (1.42, math.cos(a)*1.32, math.sin(a)*1.32), (a, 0, 0), STEEL, 0.04) for a in np.linspace(0, TAU, 27)[:-1]]
    m = T(n, ps, floor=None, reach=1.2); m.view = [((0, 0, 0), 2.1, 35, 15)]; return m
@reg('HunterCrank')
def hunter_crank(n):  # axle along X with a bow for two hands, 0.55 off the axis
    r = 0.55; st = lambda p, *a: mix(STEELD, STEELL, sm((p[2]+0.7)/1.4)); ps = [tube([(-1.9, 0, 0), (-1.02, 0, 0), (-0.98, 0, 0.08), (-0.98, 0, r-0.08), (-0.9, 0, r), (0.9, 0, r), (0.98, 0, r-0.08), (0.98, 0, 0.08), (1.02, 0, 0), (1.9, 0, 0)], 0.1, st, 60, 9)]
    for s in (-1, 1): ps += [lathe([(0.1, -0.36), (0.17, -0.33), (0.15, 0), (0.17, 0.33), (0.1, 0.36)], lambda p: mix(CORALD, CORALL, sm((p[2]-r+0.2)/0.4)), (s*0.45, 0, r), (0, math.pi/2, 0), 12), cyl(0.36, 0.36, 0.16, GOLD, (s*1.36, 0, 0), (0, math.pi/2, 0), 16)]
    m = T(n, ps, floor=None, reach=0.7, dark=0.6); m.view = [((0, 0, 0.2), 1.9, 20, 25)]; return m
@reg('HunterGear')
def hunter_gear(n):  # flywheel pair and shaft of the engine, axis X
    q = math.pi/2; ps = [cyl(0.17, 0.17, 5.0, STEELL, (0, 0, 0), (0, q, 0), 10)]
    for s in (-1, 1):
        ps += [torus(1.35, 0.2, shiny(CORAL, -1.4, 1.4), (s*2.3, 0, 0), (0, q, 0), 28, 8, (0.8, 1.1)), cyl(0.38, 0.38, 0.5, GOLD, (s*2.3, 0, 0), (0, q, 0), 14)]
        for i in range(6): a = TAU*i/6; d = V(0, math.cos(a), math.sin(a)); ps.append(loft([d*0.3+V(s*2.3, 0, 0), d*1.25+V(s*2.3, 0, 0)], [(0.13, 0.08), (0.1, 0.08)], IRON, None, 7, 4))
    m = T(n, ps, floor=None, reach=1.2); m.view = [((0, 0, 0), 3, 40, 12)]; return m
@reg('HunterWinch')
def hunter_winch(n):  # cable drum of the hoist, axis X
    q = math.pi/2; ps = [cyl(0.2, 0.2, 2.3, STEELL, (0, 0, 0), (0, q, 0), 10)]+[torus(0.46, 0.08, STEELL if i % 2 else STEEL, (-0.6+i*0.15, 0, 0), (0, q, 0), 18, 6) for i in range(9)]+[lathe([(0.2, -0.1), (0.78, -0.08), (0.78, 0.08), (0.2, 0.1)], shiny(GOLD), (s*0.75, 0, 0), (0, q, 0), 20) for s in (-1, 1)]
    ps += [ball((s*0.86, math.cos(a)*0.55, math.sin(a)*0.55), 0.1, IRON, None, 6, 4) for s in (-1, 1) for a in np.linspace(0, TAU, 6)[:-1]]
    m = T(n, ps, floor=None, reach=0.8); m.view = [((0, 0, 0), 1.5, 35, 15)]; return m
@reg('HunterJib')
def hunter_jib(n):  # hoist arm: pivot at the origin, 15 long toward -Y; a lattice of steel with a wooden heart and two sheaves
    J = 15.0; ps = [rail([(0, 0.6, 0), (0, -J+0.4, 0)], 0.46, 0.5, TIMBER, (0, 0, 1), 0.1, 5, 3, taper=[1.15, 1, 0.8]), cyl(0.5, 0.5, 0.9, IRON, (0, 0, 0), (0, math.pi/2, 0), 14)]
    top = [(0, 0.3, 0.7), (0, -J*0.4, 1.35), (0, -J+0.7, 0.42)]; ps.append(tube(top, 0.1, STEEL, 10, 6)); P = catmull([V(p) for p in top], 13)
    ps += [tube([P[i], (0, P[i][1]-0.6*(1 if i % 2 else -1), 0.2)], 0.055, STEEL, 2, 5) for i in range(1, 12)]
    for y in (-J, -J*0.55): ps += [torus(0.42, 0.1, GOLD, (0, y, -0.12), (0, math.pi/2, 0), 18, 6), cyl(0.14, 0.14, 0.7, GOLDD, (0, y, -0.12), (0, math.pi/2, 0), 10)]
    ps += [cube((0.12, 1.0, 1.0), (s*0.27, -J+0.05, 0.02), (0, 0, 0), IRON, 0.05) for s in (-1, 1)]+[torus(0.27, 0.05, GOLD, (0, -J*k, 0), (math.pi/2, 0, 0), 12, 5, (1, 1)) for k in (0.25, 0.75)]
    m = T(n, ps, floor=None, reach=1.5); m.view = [((0, -7, 0.3), 8.5, 60, 14)]; return m
@reg('HunterSpar')
def hunter_spar(n):  # floating beam at the outer edge of the great net, 12.4 long along Y
    ps = [rail([(0, -6.2, 0), (0, 6.2, 0)], 0.5, 0.5, WOODL, (0, 0, 1), 0.12, 5, 3, ends=True)]+[ball((0, y, -0.1), (0.62, 0.78, 0.62), CORAL if i % 2 else CREAM, None, 12, 8) for i, y in enumerate(np.linspace(-5.3, 5.3, 7))]
    ps += [torus(0.34, 0.08, GOLD, (0, y, 0), (math.pi/2, 0, 0), 12, 6) for y in (-6, -3, 3, 6)]+[rope([(0, -3, 0.2), (0, 0, 2.2), (0, 3, 0.2)], 0.09), torus(0.3, 0.08, IRON, (0, 0, 2.35), (0, math.pi/2, 0), 12, 6)]
    m = T(n, ps, floor=None, reach=1.2); m.view = [((0, 0, 0.4), 7.5, 60, 14)]; return m
@reg('HunterNet')
def hunter_net(n):
    """The great net, bind pose flat: 15 across (X, bones Row0..Row5 every 3) and 11.5 long (Y). The game lays the rows on a curve: rolled up, paid out, loaded."""
    F = lambda u, v: V(v*15, -5.75+u*11.5, 0)
    def W(u, v): x = v*5; i = min(int(x), 4); f = x-i; return {f'Row{i}': 1-f, f'Row{i+1}': f}
    ps = cords(F, 13, 15, 0.055, '#CFE6D8', W)
    for u in (0, 0.33, 0.67, 1): t = loft([F(u, v) for v in np.linspace(0, 1, 11)], [0.1]*11, ROPE, None, 5, 11); t.W = [W(0, float(np.clip(p[0]/15, 0, 1))) for p in t.V]; t.thin = True; ps.append(t)
    m = Model(n); m.bone('Root', None, (0, 0, 0)); [m.bone(f'Row{i}', 'Root', (i*3.0, 0, 0)) for i in range(6)]; m.add(*ps); m.view = [((7.5, 0, 0), 8.5, 20, 60)]; return m
@reg('HunterCable')
def hunter_cable(n):  # one stud of wire rope along Y, stretched by the game
    return T(n, loft([(0, -0.5, 0), (0, 0.5, 0)], [0.075, 0.075], lambda p, u, a: mix(STEELD, STEELL, 0.5+0.5*math.sin(a+u*9)), None, 7, 2), floor=None, reach=0.3)

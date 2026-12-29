# V5 "Deep Sea": what the bait passes on its way down. Collectibles stand in the XZ plane and look the same from both sides; scenery
# faces -Y. Things that the game tints are painted in light greys, so a tint gives light and shade of its own colour.
import math, numpy as np
from kit import *
TAU = math.tau; PI = math.pi; ALL = {}
def M(name, *parts):
    m = Model(name)
    def put(p):
        if isinstance(p, (list, tuple)): [put(q) for q in p]
        elif p is not None: m.add(p)
    [put(p) for p in parts]; return m
def reg(name):
    def d(f): ALL[name] = lambda: M(name, f()); return f
    return d
def pillow(out, deep, col, rings=4, layer='body', at=(0, 0, 0), rot=0.0, groove=0.0):
    """A soft cushion over a closed outline in the XZ plane. col(edge 0..1, x, z, side) is its paint; both sides are alike."""
    P = [V(x, 0, z) for x, z in out]; n = len(P); mid = sum(P)/n; VV, F, C = [], [], []
    for side in (-1, 1):
        b = len(VV)
        for i in range(rings+1):
            e = 1-(i/(rings+0.6))**1.35; h = deep*math.sqrt(max(0, 1-e*e))
            for p in P: q = mid+(p-mid)*e; VV.append(q+V(0, side*(h-groove*max(0, 1-abs(q[0])*9)*(1-e)), 0)); C.append(rgb(col(e, q[0], q[2], side)))
        for i in range(rings):
            for k in range(n): j = (k+1) % n; F.append((b+i*n+k, b+i*n+j, b+(i+1)*n+j, b+(i+1)*n+k))
        F.append(tuple(b+rings*n+k for k in range(n)))
    p = Part(VV, F, C, None, layer, False, 80); p.fix = True
    c, s = math.cos(rot), math.sin(rot); p.V = np.array([(x*c+z*s, y, -x*s+z*c) for x, y, z in p.V])+V(*at)
    # the two halves share their rim
    return p
def heart(l, w, n=22):
    pts = []
    for i in range(n): t = TAU*i/n; x = 16*math.sin(t)**3; y = 13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t)+(4.6*math.exp(-(x/4.2)**2) if math.cos(t) > 0 else 0); pts.append((x/16*w, (y+17)/29*l))
    return pts
def clover(paint, stem, boss, s=1.0):
    out = heart(1.24*s, 0.74*s, 26); parts = []
    for k in range(4): a = PI/4+k*PI/2; parts.append(pillow(out, 0.25*s, lambda e, x, z, side, k=k: paint(k, e, x, z), 5, rot=a, at=(math.sin(a)*0.05*s, 0, math.cos(a)*0.05*s), groove=0.03*s))
    parts.append(loft([(0, 0, -0.1), (0.1*s, 0, -0.75*s), (0.42*s, 0, -1.42*s)], [0.085*s, 0.09*s, 0.13*s], stem, None, 8, 8)); parts.append(ball((0, 0, 0), (0.17*s, 0.27*s, 0.17*s), boss, None, 10, 6)); return parts
@reg('DvClover')
def dv_clover():
    def paint(k, e, x, z): t = 0.7+0.12*sm(z/1.1); return rgb('#ffffff')*(t+0.22*sm((e-0.62)/0.3)-0.1*max(0, 1-abs(x)*10)*(1-e))
    return clover(paint, '#b4b4b4', '#ffffff')
@reg('DvRainbow')
def dv_rainbow():
    H = (('#ff5f8f', '#ffb0c8'), ('#ffb52e', '#ffe78a'), ('#38d8c8', '#b0fff0'), ('#8f6bff', '#d6c2ff'))
    def paint(k, e, x, z): return mix(mix(H[k][0], H[(k+1) % 4][0], 0.5*sm((x+0.5)/1.0)), mix(H[k][1], '#ffffff', 0.35), sm((e-0.6)/0.3))
    return clover(paint, '#ffcf4a', '#fff6cf')+[torus(1.42, 0.075, lambda p: mix(H[int((math.atan2(p[2], p[0])/TAU % 1)*4) % 4][0], '#ffffff', 0.25), (0, 0, 0), (PI/2, 0, 0), 40, 8)]
def gem(at, r, h, tones, seg=6, layer='body', rot=(0, 0, 0)):
    p = lathe([(0.0, -h*0.55), (r, -h*0.08), (r*0.86, h*0.16), (0.0, h*0.55)], '#ffffff', at, rot, seg, layer=layer); p.FC = np.array([rgb(tones[(i*2+i//seg) % len(tones)]) for i in range(len(p.F))]); p.angle = 8; return p
@reg('DvCrystal')
def dv_crystal():
    T = ('#7fd8ff', '#d8f8ff', '#58b8f0', '#b4ecff', '#96e0ff')
    core = lathe([(0.0, -0.86), (0.5, -0.7), (0.82, -0.26), (0.82, 0.26), (0.5, 0.7), (0.0, 0.86)], '#ffffff', seg=9); core.FC = np.array([rgb(T[(i*3+i//9) % 5]) for i in range(len(core.F))]); core.angle = 8
    return [core]+[gem((math.sin(a)*1.12, 0, math.cos(a)*1.12), 0.17, 0.72, T, 5, rot=(0, a, 0)) for a in (TAU*k/6 for k in range(6))]+[torus(1.0, 0.055, '#e8fbff', (0, 0, 0), (PI/2, 0, 0), 30, 6), torus(1.14, 0.05, '#ffffff', (0, 0, 0), (PI/2, 0.7, 0), 34, 6, layer='glow'), torus(1.14, 0.05, '#ffffff', (0, 0, 0), (PI/2, -0.7, 0), 34, 6, layer='glow')]
BOLT = [(0.12, 0.66), (-0.4, -0.06), (-0.08, -0.06), (-0.2, -0.66), (0.4, 0.12), (0.07, 0.12), (0.3, 0.66)]
@reg('DvThunder')
def dv_thunder():
    body = ball((0, 0, 0), (0.92, 0.8, 0.92), lambda p, *a: mix('#2c2470', '#7a63e8', sm((p[2]+0.7)/1.6)), None, 20, 12)
    bolt = [pillow(BOLT, 0.1, lambda e, x, z, s: '#ffffff', 1, 'glow', (0, y, 0)) for y in (-0.8, 0.8)]
    return [body, torus(1.02, 0.12, lambda p: mix('#c98a1b', '#ffe07a', sm((p[2]+0.9)/1.8)), (0, 0, 0), (PI/2, 0, 0), 32, 9)]+[ball((math.sin(a)*1.08, 0, math.cos(a)*1.08), 0.17, '#fff0a8', None, 9, 6) for a in (TAU*k/4+PI/4 for k in range(4))]+bolt+[torus(1.3, 0.035, '#ffffff', (0, 0, 0), (PI/2, 0.5, 0.2), 30, 5, layer='glow')]
@reg('DvCoin')
def dv_coin():
    prof = [(0.0, -0.12), (0.74, -0.12), (0.8, -0.2), (0.96, -0.2), (1.04, -0.12), (1.04, 0.12), (0.96, 0.2), (0.8, 0.2), (0.74, 0.12), (0.0, 0.12)]
    disc = lathe(prof, lambda p: mix('#ffd23e', '#fff2a0', sm((math.hypot(p[0], p[2])-0.76)/0.1)) if math.hypot(p[0], p[2]) < 1.02 else rgb('#d8901c'), rot=(PI/2, 0, 0), seg=28, angle=30)
    fish = [(0.52, 0.0), (0.4, 0.2), (0.12, 0.32), (-0.16, 0.2), (-0.32, 0.06), (-0.58, 0.3), (-0.5, 0.0), (-0.58, -0.3), (-0.32, -0.06), (-0.16, -0.2), (0.12, -0.32), (0.4, -0.2)]
    return [disc]+[q for y in (-0.13, 0.13) for q in (pillow(fish, 0.09, lambda e, x, z, s: mix('#e08e14', '#ffb92e', 1-e), 2, at=(0, y, 0)), ball((0.3, y*1.45, 0.07), 0.055, '#7a4208', None, 7, 5))]
@reg('DvHook')
def dv_hook():
    steel = lambda p, *a: mix('#7f95ab', '#f2f8ff', sm((p[0]+0.35)/0.9))
    J = [(0, 0, 1.0), (0, 0, -0.7), (0.03, 0, -1.25), (0.3, 0, -1.68), (0.7, 0, -1.55), (0.86, 0, -1.15), (0.84, 0, -0.72)]
    return [torus(0.17, 0.05, '#ffd24a', (0, 0, 1.42), (PI/2, 0, 0), 14, 6), lathe([(0.08, 0), (0.15, 0.05), (0.15, 0.2), (0.08, 0.26)], '#e0a42a', (0, 0, 1.0), seg=12), loft(J, [0.075, 0.08, 0.085, 0.09, 0.085, 0.07, 0.012], steel, None, 9, 30), loft([(0.86, 0, -0.98), (0.68, 0, -1.12)], [0.05, 0.006], '#cfdce8', None, 6, 4)]

# scenery ------------------------------------------------------------------------------------------------------------------------------
def nz(x, y, s=0): return 0.5*math.sin(x*0.21+s)*math.cos(y*0.17-s*1.7)+0.3*math.sin(x*0.47+y*0.31+s*2.1)+0.2*math.cos(y*0.63-x*0.29+s)
@reg('DvShell')
def dv_shell():  # the far water: closed round the lens, seen from inside, bright toward the surface
    p = ball((0, 0, 0), 100, '#ffffff', None, 24, 16); p.F = [f[::-1] for f in p.F]; p.C = np.array([rgb('#ffffff')*(0.3+0.7*sm((v[2]/100+0.62)/1.45)) for v in p.V]); p.angle = 180; return p
@reg('DvFloor')
def dv_floor():
    nx, ny = 46, 34; VV, F, C = [], [], []
    def h(x, y): edge = sm((abs(x)-34)/44); far = sm((-y-34)/40); return 0.9*nz(x, y, 1)+(9*edge+7*far)*(0.8+0.35*nz(x*0.5, y*0.5, 4))+0.22*math.sin(y*0.62+2*nz(x, y, 3))*(1-edge)*(1-far)-1.0*math.exp(-((x/16)**2+((y-14)/14)**2))*0.6
    for j in range(ny):
        for i in range(nx):
            x, y = -92+184*i/(nx-1), -72+116*j/(ny-1); VV.append((x, y, h(x, y))); k = 0.64+0.13*math.sin(y*0.62+2*nz(x, y, 3))+0.1*nz(x*0.8, y*0.8, 7); C.append(rgb('#fffaf0')*min(1, k+0.16))
    F = [(j*nx+i, j*nx+i+1, (j+1)*nx+i+1, (j+1)*nx+i) for j in range(ny-1) for i in range(nx-1)]
    out = [Part(VV, F, C, None, 'body', False, 60)]; rng = np.random.RandomState(4)
    for k in range(26):
        x, y = rng.uniform(-60, 60), rng.uniform(-50, 30)
        if abs(x) < 15 and y > -12: continue
        s = rng.uniform(1.2, 4.2); out.append(shade(rock((s*1.4, s*1.2, s), '#c8c2ba', k, 1, 0.2, (x, y, h(x, y)+s*0.12), (0, 0, rng.uniform(0, 6)))))
    for k in range(9): a = rng.uniform(0, TAU); x, y = 12*math.cos(a)*rng.uniform(1, 2), 8+10*math.sin(a); out.append(ball((x, y, h(x, y)+0.1), (0.5, 0.42, 0.26), '#fff4e4', None, 9, 6))
    return out
@reg('DvLedge')
def dv_ledge():  # a shelf that grows out of the wall toward -X, flat enough to stand on
    rng = np.random.RandomState(12); out = []
    paint = lambda p, *a: mix('#7d776f', '#e6e0d6', sm((p[2]+9)/10))
    for at, size, seed in (((5, 0, -1.6), (18, 13, 5.6), 3), ((-3.4, 0.4, -1.1), (12, 9.5, 4.0), 8), ((8, 1, -6.5), (15, 11, 9), 5), ((3.6, -1, -5.6), (9, 8, 6.4), 17), ((11, 0, -12), (12, 9, 9), 21), ((9.5, 2.5, 2.6), (10, 8, 6), 27)):
        p = rock(size, '#ffffff', seed, 2, 0.24, at, (0, 0, seed)); top = 1.15 if at[0] < 9 else 99; p.V[:, 2] = np.where(p.V[:, 2] > top, top+(p.V[:, 2]-top)*0.12, p.V[:, 2]); p.C = np.array([paint(v) for v in p.V]); out.append(shade(p, 0.35, 0.4))
    for k in range(7): x = rng.uniform(-7, 5); y = rng.uniform(-4, 4); s = rng.uniform(0.6, 1.5); out.append(shade(rock((s*1.3, s, s*0.8), '#cfc8be', 40+k, 1, 0.2, (x, y, 1.1), (0, 0, k))))
    for k in range(6): x = -7+k*2.2; out.append(shade(rock((1.5, 1.3, 2.6), '#8f8981', 60+k, 1, 0.2, (x, rng.uniform(-3, 3), -3.4-0.55*k), (0, 0, k))))
    return out
def branch(p, d, l, r, rng, col, depth, out, tip):
    q = p+d*l*0.5+rng.normal(size=3)*l*0.06; e = p+d*l; out.append(loft([p, q, e], [r, r*0.84, r*0.7], col, None, 8, 6))
    if depth == 0: out.append(ball(e, r*0.92, tip, None, 8, 6)); return
    for s in range(2 if depth < 3 else 3):
        a = TAU*(s/3+rng.uniform(0, 0.3)); w = norm(d+0.72*V(math.cos(a), math.sin(a)*0.8, 0.25)); branch(e, w, l*rng.uniform(0.62, 0.82), r*0.72, rng, col, depth-1, out, tip)
@reg('DvCoral')
def dv_coral():
    rng = np.random.RandomState(6); out = [shade(rock((4.4, 3.6, 1.7), '#cdb9a2', 2, 2, 0.2, (0, 0, 0.2)))]
    branch(V(-0.6, 0, 0.6), norm(V(-0.15, 0, 1)), 1.7, 0.36, rng, lambda p, *a: mix('#e23c62', '#ff8e84', sm(p[2]/5)), 3, out, '#ffe2c8')
    branch(V(1.1, 0.5, 0.6), norm(V(0.35, 0, 1)), 1.0, 0.24, rng, lambda p, *a: mix('#f08a24', '#ffd27a', sm(p[2]/3.4)), 2, out, '#fff2c0')
    for x, y, h, r in ((-1.8, -0.9, 1.7, 0.34), (-1.2, -1.35, 2.3, 0.4), (-2.1, -0.1, 1.2, 0.28)):  # tube sponges
        out.append(lathe([(r*0.8, 0), (r, h*0.4), (r*1.12, h), (r*0.86, h*1.02), (r*0.62, h*0.8), (0, h*0.7)], lambda p, z=h: rgb('#3a1c66') if math.hypot(p[0], p[1]) < 0.02 else mix('#7a42c8', '#c89cff', sm((p[2]-0.3)/z)), (x, y, 0.4), (0.1*y, 0.12*x, 0), 12))
    out += [ball((1.9, -1.0, 0.75), (0.75, 0.75, 0.55), lambda p, *a: mix('#f2c23a', '#fff0a0', 0.5+0.5*math.sin(p[0]*17)*math.sin(p[1]*17)), None, 14, 9)]
    return out
@reg('DvKelp')
def dv_kelp():
    rng = np.random.RandomState(3); out = [shade(rock((2.4, 2, 0.9), '#a8a8a8', 4, 1))]
    for k in range(6):
        a = TAU*k/6; h = rng.uniform(8, 14); x, y = 0.55*math.cos(a), 0.5*math.sin(a); ph = rng.uniform(0, 6)
        P = [V(x+math.sin(t*0.55+ph)*0.09*t+0.09*t*math.cos(a), y+0.05*t*math.sin(a), t) for t in np.linspace(0, h, 9)]; out.append(loft(P, [0.1, 0.07, 0.03], '#8c8c8c', None, 5, 14))
        for i, t in enumerate(np.arange(1.2, h-0.4, 1.05)):
            q = P[0]*0+np.array([np.interp(t, [p[2] for p in P], [p[j] for p in P]) for j in range(3)]); s = 1 if i % 2 else -1; w = V(math.cos(a+PI/2*s), 0.35*math.sin(a+i), 0.5); L = 2.5*(1-0.4*t/h)
            out.append(blade([q, q+norm(w)*L*0.5+V(0, 0, 0.2), q+norm(w)*L-V(0, 0, 0.25)], [0.16, 0.5, 0.03], (0, 1, 0.2), lambda p, u, v, z=t/h: rgb('#ffffff')*(0.55+0.3*z+0.15*u), None, 0.05, 6, 3)); i % 3 == 0 and out.append(ball(q, 0.15, '#f2f2f2', None, 7, 5))
    return out
@reg('DvBulbs')
def dv_bulbs():
    rng = np.random.RandomState(9); out = [shade(rock((3.4, 2.8, 1.2), '#4c4a78', 5, 2, 0.2))]
    for k in range(9):
        a = TAU*k/9+rng.uniform(-0.2, 0.2); r = rng.uniform(0.3, 1.2); h = rng.uniform(1.6, 4.4); s = rng.uniform(0.3, 0.56); b = V(math.cos(a)*r, math.sin(a)*r, 0.3); t = b+V(math.cos(a)*h*0.28, math.sin(a)*h*0.2, h)
        out += [loft([b, (b+t)/2+V(math.cos(a)*0.3, 0, -0.2), t], [0.15, 0.1, 0.09], lambda p, *q: mix('#3a3a72', '#8f8ad8', sm(p[2]/4)), None, 7, 9), lathe([(0.1, -0.1), (s*0.8, 0.0), (s*0.95, s*0.4), (s*0.5, s*0.5)], '#6a64b4', t, seg=10), ball(t+V(0, 0, s*0.75), (s, s, s*1.12), '#ffffff', None, 12, 8, layer='glow')]
    return out
@reg('DvJelly')
def dv_jelly():
    bell = lathe([(0.0, 1.5), (0.7, 1.4), (1.25, 1.02), (1.55, 0.42), (1.62, 0.0), (1.4, -0.12), (1.1, 0.12), (0.6, 0.5), (0.0, 0.62)], lambda p: mix('#8d6fd8', '#efe4ff', sm((p[2]+0.1)/1.5)), seg=20, angle=60, cap=False); out = [bell]
    for k in range(10): a = TAU*k/10; r = 1.35; out.append(loft([(math.cos(a)*(r-0.1*i+0.16*math.sin(i*1.3+k)), math.sin(a)*(r-0.1*i+0.16*math.cos(i*1.1+k)), -0.75*i) for i in range(6)], [0.09, 0.06, 0.02], lambda p, *q: mix('#6a54c4', '#e6d6ff', sm((p[2]+3.6)/3.4)), None, 5, 14))
    for k in range(4): a = TAU*k/4+0.4; out.append(blade([(math.cos(a)*0.3, math.sin(a)*0.3, 0.4), (math.cos(a)*0.55, math.sin(a)*0.55, -1.1), (math.cos(a+0.6)*0.4, math.sin(a+0.6)*0.4, -2.4)], [0.22, 0.34, 0.05], (-math.sin(a), math.cos(a), 0), '#ffd6f2', None, 0.06, 12, 4, wave=0.12))
    out += [ball((math.cos(TAU*k/10)*1.6, math.sin(TAU*k/10)*1.6, 0.02), 0.13, '#ffffff', None, 7, 5, layer='glow') for k in range(10)]+[ball((0, 0, 0.55), (0.6, 0.6, 0.42), '#ffffff', None, 10, 7, layer='glow')]+[torus(1.02, 0.05, '#ffffff', (0, 0, 1.24), (0, 0, 0), 22, 5, layer='glow')]
    return out
@reg('DvEyes')
def dv_eyes():
    out = []
    for s in (-1, 1):
        almond = [(s*(-0.95+1.9*t), 0.42*math.sin(PI*t)**0.8*(1.15-0.3*t)) for t in np.linspace(0, 1, 9)]+[(s*(0.95-1.9*t), -0.5*math.sin(PI*t)**0.9) for t in np.linspace(0, 1, 9)][1:-1]
        eye = pillow(almond, 0.2, lambda e, x, z, d: rgb('#ffffff')*(1-0.35*sm((e-0.75)/0.25)), 3, at=(s*1.5, 0, 0), rot=-s*0.26); out += [eye, ball((s*1.5, -0.16, 0.0), (0.1, 0.12, 0.42), '#040408', None, 8, 8)]
    return out
BONE = lambda p, *a: mix('#a8987c', '#f4ecd8', sm((p[2]+0.5)/6))
@reg('DvRibs')
def dv_ribs():
    out = [loft([(0, y, 0.55+0.25*math.sin(y*0.5)) for y in np.linspace(-6, 6, 7)], [0.3, 0.5, 0.52, 0.45, 0.25], BONE, None, 8, 26)]
    for i in range(7):
        y = -5+i*1.62; k = 1-abs(i-2.6)*0.12; h = 6.6*k
        out.append(rock((0.9, 0.8, 1.0), '#d8cbb0', i, 1, 0.15, (0, y, 0.95)))
        for s in (-1, 1):
            if (i, s) in ((5, 1), (1, -1)): out.append(loft([(s*0.3, y, 0.7), (s*2.2*k, y+0.2, 1.6*k), (s*3.0*k, y+0.3, h*0.42)], [0.3, 0.26, 0.2], BONE, None, 7, 12)); continue  # a broken one
            out.append(loft([(s*0.3, y, 0.7), (s*2.3*k, y+0.2, 1.4*k), (s*3.2*k, y+0.4, h*0.55), (s*2.2*k, y+0.7, h*0.92), (s*0.7*k, y+0.9, h)], [0.32, 0.3, 0.25, 0.18, 0.05], BONE, None, 8, 20))
    out += [shade(rock((3.4, 9, 0.9), '#8a7f74', 31, 2, 0.2, (0.6, 0, -0.1)))]; return out
@reg('DvSkull')
def dv_skull():  # something that lived down here and was larger than a ship
    bone = lambda p, *a: mix(mix('#8f8068', '#efe4cc', sm((p[2]+2)/8)), '#6a5c4a', 0.5*sm((p[1]-3)/5))
    out = [ball((0, 1.4, 4.2), (4.3, 5.2, 3.6), bone, None, 24, 16), loft([(0, -1.5, 3.4), (0, -5, 2.6), (0, -8.6, 1.9)], [(3.3, 2.2, 2.2), (2.5, 1.6, 1.6), (1.2, 0.8, 0.8)], bone, None, 16, 12, up=(0, 0, 1)), loft([(-3.5, 2.6, 0.8), (-2.9, -3.4, -1.0), (0, -8.0, -0.5), (2.9, -3.4, -1.0), (3.5, 2.6, 0.8)], [0.9, 0.7, 0.6, 0.7, 0.9], bone, None, 9, 26)]
    for s in (-1, 1):
        out += [ball((s*2.5, -2.5, 4.9), (1.25, 0.8, 1.15), '#17101a', None, 14, 9), loft([(s*0.9, -3.75, 5.0), (s*2.3, -3.5, 6.0), (s*3.75, -1.9, 6.75)], [0.5, 0.62, 0.3], bone, None, 9, 14), ball((0, 0, 0), (0.72, 0.3, 0.2), '#ffffff', None, 12, 8, layer='glow').xf((0, -s*0.42, -s*0.0), (s*2.5, -3.15, 4.85)), ball((s*0.5, -8.4, 2.3), (0.26, 0.4, 0.3), '#17101a', None, 8, 6)]
        out += [loft([(s*2.4, 3, 7), (s*4.2, 4.4, 9.2), (s*4.6, 6.8, 11.6)], [0.9, 0.55, 0.06], bone, None, 9, 14)]
        for k in range(7): y = -8.1+k*0.95; x = s*(0.7+1.75*sm(k/5)); L = 1.6-0.13*k; out += [lathe([(0.26, 0), (0.17, -L*0.5), (0, -L)], '#fff8e4', (x, y, 1.25-0.02*k), (0, 0, 0), 6)]; k % 2 or out.append(lathe([(0.24, 0), (0.15, L*0.4), (0, L*0.8)], '#fff8e4', (x*1.02, y+0.4, -0.55), (0, 0, 0), 6))
    out.append(shade(rock((11, 14, 2.2), '#6b5d62', 9, 2, 0.2, (0, 0, -1.7)))); return out
STONE, AQUA, BRASS = '#d9d4bd', '#2f9c9a', '#e0a83a'
def column(at, h, r=0.8, broken=False, seed=0):
    x, y, z = at; seg = 24
    def flute(p): a = math.atan2(p[1]-y, p[0]-x); return 1-0.06*(0.5+0.5*math.cos(a*12))
    shaft = lathe([(r, 0), (r*1.02, h*0.3), (r*0.9, h)], '#ffffff', (x, y, z+0.7), seg=seg, angle=60)
    for v in shaft.V: k = flute(v); v[0] = x+(v[0]-x)*k; v[1] = y+(v[1]-y)*k
    shaft.C = np.array([mix(mix('#7fb0a4', STONE, sm((v[2]-z)/h*1.6)), '#9c9a80', 0.55 if flute(v) < 0.96 else 0) for v in shaft.V])
    if broken:
        for v in shaft.V:
            if v[2] > z+h*0.6: v[2] += 0.9*math.sin(v[0]*2.1+seed)+0.5*math.cos(v[1]*3+seed)-0.5
    out = [shade(box((r*2.9, r*2.9, 0.4), STONE, 0.1, (x, y, z+0.2))), torus(r*1.12, 0.18, BRASS, (x, y, z+0.55), (0, 0, 0), 20, 7), shaft]
    if not broken: out += [torus(r*0.98, 0.14, BRASS, (x, y, z+h+0.62), (0, 0, 0), 20, 6), lathe([(r*0.9, 0), (r*1.5, 0.45), (r*1.5, 0.55), (r*0.8, 0.6)], AQUA, (x, y, z+h+0.7), seg=12), shade(box((r*3, r*3, 0.35), STONE, 0.08, (x, y, z+h+1.4)))]
    return out
@reg('DvColumn')
def dv_column():
    fallen = column((0, 0, 0), 4.2, 0.8, True, 3)[2].xf((PI/2-0.05, 0, 0.7), (2.6, 1.5, 0.75))
    return column((0, 0, 0), 9, 0.95, True, 1)+column((-3.4, 1.2, -0.1), 5.2, 0.8, True, 6)+[fallen, shade(rock((8, 5, 1.2), '#8f9a86', 3, 2, 0.2, (0.3, 0.6, -0.4)))]+[shade(rock((s, s*0.9, s*0.7), STONE, 20+i, 1, 0.12, (x, y, 0.3), (0, 0, i))) for i, (x, y, s) in enumerate(((1.8, -1.6, 1.2), (-1.7, -1.5, 0.9), (4.6, 0, 1.0)))]
@reg('DvTemple')
def dv_temple():  # one hall of the drowned city
    out = [shade(box((22-2*i, 14-1.6*i, 0.9), mix('#8fae9e', STONE, i/3), 0.18, (0, 0, 0.45+0.9*i))) for i in range(3)]; z = 2.7
    for x in (-7.2, -4.3, 4.3, 7.2): out += column((x, -3.6, z), 7, 0.8)
    out += column((-7.2, 3.6, z), 7, 0.8)+column((7.2, 3.6, z), 7, 0.8)
    out += [shade(box((13, 7.4, 7.6), mix('#5f8f88', STONE, 0.45), 0.2, (0, 1.6, z+3.8))), box((4.2, 0.5, 6), '#0f3038', 0.1, (0, -2.05, z+3.0)), box((3.2, 0.3, 5.1), '#8ff6e6', 0.1, (0, -2.25, z+2.7), layer='glow')]
    out += [torus(2.1, 0.32, BRASS, (0, -2.2, z+5.6), (PI/2, 0, 0), 20, 7, arc=0.5)]
    top = z+8.55; out += [shade(box((18.4, 10.6, 1.1), STONE, 0.18, (0, 0, top+0.5))), shade(box((18.8, 11, 0.35), BRASS, 0.08, (0, 0, top+1.2)))]
    roof = Part([(-9.6, -5.6, 0), (9.6, -5.6, 0), (0, -5.6, 4.4), (-9.6, 5.6, 0), (9.6, 5.6, 0), (0, 5.6, 4.4)], [(0, 1, 2), (5, 4, 3), (0, 2, 5, 3), (2, 1, 4, 5), (1, 0, 3, 4)], [rgb(STONE)]*6, None, 'body', False, 10).move((0, 0, top+1.35)); roof.fix = True; roof.FC = np.array([rgb(q) for q in (STONE, STONE, AQUA, '#247f80', STONE)]); out.append(roof)
    for i in range(6):  # scales of the roof, both sides
        for s in (-1, 1): u = (i+0.5)/6; out.append(box((1.95, 11.6, 0.26), '#3bb4ac' if i % 2 else '#2a8f90', 0.08, (s*9.6*(1-u), 0, top+1.45+4.4*u), (0, s*math.atan2(4.4, 9.6), 0)))
    out += [torus(1.05, 0.22, BRASS, (0, -5.75, top+2.9), (PI/2, 0, 0), 20, 7), ball((0, -5.8, top+2.9), (0.62, 0.3, 0.62), '#ffffff', None, 12, 8, layer='glow'), lathe([(0.7, 0), (0.45, 0.5), (0.9, 1.2), (0, 2.6)], BRASS, (0, -5.2, top+5.6), seg=10)]
    return out
@reg('DvVent')
def dv_vent():
    out = [shade(rock((8, 7, 2.4), '#5a4440', 7, 2, 0.24, (0, 0, 0.2)))]
    for (x, y, h, r), s in zip(((0, 0, 8, 1.9), (2.6, 0.6, 5, 1.3), (-2.4, -0.4, 4, 1.15)), (1, 5, 9)):
        prof = [(r*1.35, 0), (r*1.05, h*0.25), (r*0.85, h*0.5), (r*0.62, h*0.8), (r*0.72, h*0.96), (r*0.5, h), (r*0.32, h*0.93)]; p = lathe(prof, '#ffffff', (x, y, 0), seg=11, angle=25)
        for v in p.V: k = 1+0.16*math.sin(math.atan2(v[1]-y, v[0]-x)*4+v[2]*1.4+s); v[0] = x+(v[0]-x)*k; v[1] = y+(v[1]-y)*k
        p.C = np.array([mix(mix('#2e2224', '#7a5a50', sm(v[2]/h)), '#ff8a3c', 0.6*sm((v[2]/h-0.86)/0.12)) for v in p.V]); out.append(shade(p, 0.1, 0.2)); out.append(lathe([(r*0.42, 0), (0, 0.1)], '#ffffff', (x, y, h*0.95), seg=10, layer='glow'))
        for q in range(3):
            a = s+q*2.1; P = [(x+math.cos(a+0.3*math.sin(i*1.9))*(np.interp(z, [p_[1] for p_ in prof[:5]], [p_[0] for p_ in prof[:5]])*1.12), y+math.sin(a+0.3*math.sin(i*1.9))*(np.interp(z, [p_[1] for p_ in prof[:5]], [p_[0] for p_ in prof[:5]])*1.12), z) for i, z in enumerate(np.linspace(h*0.86, h*0.2, 6))]; out.append(loft(P, [0.17, 0.13, 0.04], '#ffffff', None, 5, 14, layer='glow'))
    out += [shade(rock((1.3, 1.1, 0.9), '#6a4e48', 20+i, 1, 0.2, (math.cos(i*1.3)*3.4, math.sin(i*1.3)*2.8, 0.9), (0, 0, i))) for i in range(6)]; return out

# The bed of a private lagoon and what its owner can put there. Origin on the sand (8.4 studs under the surface), front -Y looks at the
# promenade. Colours are warm and pale on purpose: 3 to 8 studs of turquoise water lie over them.
import math
import numpy as np
import tk, realm
from tk import *
from coast import crownlet, PINKD, PINKL, TURFD, TURF, TURFL
from lucky import facets, shard
from kit import eye
from sculpt import noise, smv, lerp
ALL = {}
FAR = ('ReefBed',)
def reg(name):
    def d(f): ALL[name] = lambda: f(name); return f
    return d
def done(n, *ps, view=None, reach=3.0, dark=0.42): m = T(n, *ps, floor=0, reach=reach, dark=dark, rays=16); m.view = view or []; return m
ROCK, ROCKL, ALGA = '#8E8794', '#E2D8C4', '#C98AA8'  # reef limestone, its lit side, the pink crust that grows on it
PINK, ORANGE, LILAC, YELLOW, SEA, RED = ('#C93A70', '#FF7FA8', '#FFDCE6'), ('#CF4A24', '#FF8E48', '#FFE0AE'), ('#6B3FA8', '#A97CE8', '#E9D8FF'), ('#CF8A16', '#FFCB45', '#FFF3BE'), ('#137C7C', '#3FCDB6', '#CBFBEA'), ('#A3223E', '#F0566A', '#FFC1BC')
def stone(size, at, seed, moss=ALGA, sub=1): return boulder(size, at, seed, ROCK, ROCKL, moss, sub)
def staghorn(at, s, cols, seed, stems=5, forks=2, fat=0.1):
    """Antler coral: stems that fork, the youngest fingers pale."""
    r = rnd(seed); at = V(at); out = []; c0, c1, c2 = cols
    def grow(p, d, L, R, k):
        q = p+d*L; m = p+d*L*0.5+r.uniform(-0.14, 0.14, 3)*L; tip = k == 0
        def col(v, u, a): return mix(mix(c0, c1, sm((v[2]-at[2])/(s*0.7)+0.15)), c2, 0.95*sm((u-0.45)/0.5) if tip else 0.0)
        out.append(loft([p-d*R*0.4, m, q], [R, R*0.88, R*(0.62 if tip else 0.8)], col, None, 5 if tk.LOW else 6, 4))
        if tip: out.append(ball(q, R*0.68, c2, None, 6, 4)); return
        b = r.uniform(0, TAU); j = 2 if r.rand() < 0.6 else 3
        for i in range(j): w = V(math.cos(b+i*TAU/j), math.sin(b+i*TAU/j), 0.2); w = norm(w-d*np.dot(w, d)); grow(q, norm(d+w*r.uniform(0.5, 0.8)+V(0, 0, 0.25)), L*r.uniform(0.62, 0.85), R*0.8, k-1)
    for i in range(stems): a = i*TAU/stems+r.uniform(-0.3, 0.3); grow(at+V(math.cos(a), math.sin(a), 0)*s*0.1, norm(V(math.cos(a)*0.55, math.sin(a)*0.55, 1)), s*r.uniform(0.36, 0.46), s*fat, 1 if tk.LOW else forks)
    return out
def seafan(at, s, cols, seed, yaw=0.0, ribs=11, arcs=6):
    """Gorgonian: a net of ribs in one bent plane, thick at the root, pale along the edge."""
    r = rnd(seed); c0, c1, c2 = cols; out = []; W = r.uniform(-0.05, 0.05, (ribs, 9)); tall = r.uniform(0.86, 1.04, ribs)
    def pt(i, t):
        a = -1.15+2.3*i/(ribs-1); k = min(int(t*8), 7); f = t*8-k; j = min(max(int(round(i)), 0), ribs-1); w = W[j][k]*(1-f)+W[j][k+1]*f; h = tall[j]*(1-0.16*abs(a)**2); b = a*(0.35+0.65*sm(t*1.6))+w
        return V(math.sin(b)*t*h*s, 0.22*s*math.sin(t*1.7)*math.cos(a*1.3), 0.06*s+math.cos(b*0.86)*t*h*s)
    col = lambda v, *_: mix(mix(c0, c1, sm(v[2]/(s*0.6))), c2, 0.9*sm((math.hypot(v[0], v[2])/s-0.72)/0.2))
    for i in range(ribs): out.append(loft([pt(i, t) for t in (0, 0.25, 0.5, 0.75, 1)], [0.05*s, 0.036*s, 0.028*s, 0.022*s, 0.02*s], col, None, 4, 8))
    for k in range(arcs):
        t = 0.34+0.6*k/(arcs-1); pts = [pt(i, t+0.03*math.sin(i*2.3+k)) for i in range(ribs)]; out.append(loft(pts, [0.017*s]*ribs, col, None, 3, ribs*2-1))
    out.append(ball((0, 0, 0.03*s), (0.1*s, 0.08*s, 0.09*s), c0, None, 7, 5)); return put(out, at, yaw)
def brain(at, r_, cols, seed):
    """A dome of winding ridges."""
    p = ball((0, 0, 0), (r_, r_*0.96, r_*0.78), '#ffffff', None, 16 if tk.LOW else 30, 8 if tk.LOW else 17); q = p.V/r_; w = noise(q*1.5, seed)*2.4+noise(q*3.1, seed+4)*0.9; g = np.sin((q[:, 0]*1.4+q[:, 1]*0.8+q[:, 2]*1.2)*5.4+w*3.1); k = smv(0.5+0.75*g)
    p.V = p.V*(1+0.055*(k-0.6))[:, None]; p.C = lerp(lerp(rgb(cols[0]), rgb(cols[1]), k), rgb(cols[2]), k*0.55*smv(q[:, 2]*1.4)); p.angle = 80; return p.move(V(at)+V(0, 0, r_*0.12))
def tubes(at, s, cols, seed, n=5):
    """Sponges like organ pipes, dark inside."""
    r = rnd(seed); out = []
    for i in range(n):
        a = i*2.4; d = 0 if i == 0 else s*r.uniform(0.2, 0.36); h = s*(1.0 if i == 0 else r.uniform(0.45, 0.85)); w = s*r.uniform(0.12, 0.17)
        def col(p, *_, h=h): return mix(cols[0], cols[1], sm(p[2]/(h*0.8)))
        t = lathe([(w*0.9, -0.1*h), (w*1.02, h*0.35), (w*0.92, h*0.78), (w*1.22, h*0.97), (w*1.16, h), (w*0.86, h*0.985), (w*0.72, h*0.86), (0.01, h*0.7)], '#ffffff', seg=6 if tk.LOW else 11, cap=False, angle=70); z = t.V[:, 2].copy(); q = np.hypot(t.V[:, 0], t.V[:, 1])
        C = np.array([col(v) for v in t.V]); m = len(C)//8; C[m*4:m*5] = rgb(cols[2]); C[m*3:m*4] = lerp(C[m*3:m*4], rgb(cols[2]), 0.6); C[m*6:] = rgb(cols[0])*0.45; t.C = C; t.V[:, 2] = z; out.append(put([t], V(at)+V(math.cos(a)*d, math.sin(a)*d, 0), a*57, r.uniform(-7, 7)))
    return out
def plates(at, s, cols, seed, n=3):
    """Table coral: ruffled discs that shade one another."""
    r = rnd(seed); out = []; z = 0
    for i in range(n):
        R = s*(0.62-0.12*i)*r.uniform(0.9, 1.08); seg = 10 if tk.LOW else 20; t = lathe([(R*0.16, 0), (R*0.14, R*0.34), (R*0.8, R*0.52), (R, R*0.62), (R*0.97, R*0.7), (R*0.6, R*0.62), (0, R*0.56)], '#ffffff', seg=seg, angle=60); a = np.arctan2(t.V[:, 1], t.V[:, 0]); q = np.hypot(t.V[:, 0], t.V[:, 1])/R
        t.V[:, 2] += 0.07*R*np.sin(a*5+i)*q**2; t.V[:, :2] *= (1+0.06*np.sin(a*7+i*2)*q)[:, None]; t.C = lerp(lerp(rgb(cols[0]), rgb(cols[1]), smv(q*1.1)), rgb(cols[2]), smv((q-0.86)/0.12)); out.append(put([t], V(at)+V(r.uniform(-0.16, 0.16)*s, r.uniform(-0.16, 0.16)*s, z), i*50, r.uniform(-8, 8))); z += R*0.55
    return out
def buttons(at, s, cols, seed, n=7):
    """Mushroom corals: caps on short stalks."""
    r = rnd(seed); out = []
    for i in range(n):
        a = i*2.4; d = s*0.13*math.sqrt(i)*2.1; k = s*r.uniform(0.2, 0.34); h = s*r.uniform(0.2, 0.5); q = V(at)+V(math.cos(a)*d, math.sin(a)*d, 0)
        out += [lathe([(k*0.36, -0.1), (k*0.28, h*0.8), (k*0.95, h), (k*1.02, h+k*0.2), (k*0.62, h+k*0.52), (0, h+k*0.6)], lambda p, *_, z=q[2], h=h, k=k: mix(cols[0], mix(cols[1], cols[2], sm((p[2]-z-h-k*0.2)/(k*0.35))), sm((p[2]-z)/(h+0.01))), q, (r.uniform(-0.2, 0.2), r.uniform(-0.2, 0.2), 0), 6 if tk.LOW else 10, angle=70)]
    return out
def anemone(at, s, cols, seed, arms=30, fat=0.052):
    """A stout foot and a crown of soft arms with round tips, all leaning with the current."""
    r = rnd(seed); at = V(at); c0, c1, c2 = cols; out = [lathe([(0.34*s, -0.1*s), (0.3*s, 0.1*s), (0.36*s, 0.3*s), (0.3*s, 0.36*s), (0, 0.33*s)], lambda p, *_: mix(c0, c1, sm((p[2]-at[2])/(0.4*s))), at, (0, 0, 0), 8 if tk.LOW else 14, angle=70)]; n = arms//2 if tk.LOW else arms
    for i in range(n):
        a = i*2.39996; q = math.sqrt((i+0.5)/n); d = V(math.cos(a), math.sin(a), 0); p = at+d*q*0.3*s+V(0, 0, 0.32*s); L = s*r.uniform(0.5, 0.7)*(1.05-0.25*q); e = p+d*L*(0.25+0.75*q)+V(0.16*s, 0, L*(1.0-0.62*q)); m = p+d*L*0.42*q+V(0, 0, L*0.6)
        out += [loft([p, m, e], [fat*s, fat*s*0.86, fat*s*0.7], lambda v, u, a_: mix(mix(c0, c1, sm(u*1.5)), c2, 0.7*sm((u-0.7)/0.3)), None, 4 if tk.LOW else 5, 5), ball(e, fat*s*1.28, c2, None, 6, 4)]
    return out
def kelpstem(at, h, seed, cols=('#1E6A4C', '#4FB36A', '#CDEB7A'), leaves=12, w=0.42):
    """One plant that reaches for the light: a stalk, leaves on both sides, a little float at the root of each."""
    r = rnd(seed); at = V(at); a0 = r.uniform(0, TAU); P = [at+V(math.cos(a0+t*2.2)*0.5*t, math.sin(a0+t*2.2)*0.5*t, h*t) for t in np.linspace(0, 1, 6)]; C = catmull(P, 40)
    col = lambda p, u, *_: mix(cols[0], cols[1], sm(u*1.3)); out = [loft(P, [0.1, 0.085, 0.075, 0.06, 0.05, 0.035], col, None, 4 if tk.LOW else 5, 12)]; k = leaves//2 if tk.LOW else leaves
    for i in range(k):
        t = 0.1+0.88*i/(k-1); p = C[int(t*39)]; b = a0+i*2.4; d = V(math.cos(b), math.sin(b), 0); L = h*0.33*(1.12-0.62*t)*r.uniform(0.85, 1.15)
        out.append(blade([p, p+d*L*0.4+V(0, 0, L*0.34), p+d*L*0.82+V(0, 0, L*0.62), p+d*L*1.05+V(0, 0, L*1.02)], [0.05, w*0.72, w*0.6, 0.02], (-d[0]*0.6, -d[1]*0.6, 1), lambda v, u, x: mix(mix(cols[0], cols[1], sm(u*1.6)), cols[2], 0.75*sm((u-0.45)/0.5)*(1-0.5*abs(x))+0.25*(1-abs(x))**3), None, 0.035, 4 if tk.LOW else 6, 3, 0.05))
        if i % 2 == 0 and not tk.LOW: out.append(ball(p+d*0.12+V(0, 0, 0.06), 0.12, '#E9C65A', None, 6, 4))
    return out
def star(at, s, c, yaw=0.0, tilt=0.0):
    c1 = mix(c, '#FFF3D6', 0.55); out = [ball((0, 0, 0.09*s), (0.3*s, 0.3*s, 0.16*s), lambda p: mix(c, c1, sm(p[2]/(0.2*s))), None, 10, 5)]
    for i in range(5): a = i*TAU/5; d = V(math.cos(a), math.sin(a), 0); out.append(loft([d*0.1*s+V(0, 0, 0.08*s), d*0.55*s+V(0, 0, 0.09*s), d*s+V(0, 0, 0.03*s)], [(0.24*s, 0.13*s, 0.1*s), (0.17*s, 0.1*s, 0.08*s), (0.05*s, 0.04*s, 0.04*s)], lambda p, u, a_: mix(c, c1, 0.8*sm((p[2]/s-0.08)/0.08)), None, 6, 5))
    return put(out, at, yaw, tilt)
def urchin(at, s, seed, c=('#3A2358', '#8E5CC8')):
    r = rnd(seed); out = [ball(V(at)+V(0, 0, 0.2*s), (0.3*s, 0.3*s, 0.24*s), c[0], None, 8, 6)]
    for i in range(12 if tk.LOW else 30):
        z = 1-1.25*(i+0.5)/30*(2.5 if tk.LOW else 1); a = i*2.4; q = math.sqrt(max(0, 1-z*z)); d = V(math.cos(a)*q, math.sin(a)*q, z); p = V(at)+V(0, 0, 0.2*s)+d*0.22*s; out.append(lathe([(0.035*s, 0), (0.004*s, 0.5*s*r.uniform(0.8, 1.15))], lambda v, *_: '#ffffff', seg=3, angle=80, cap=False)); L = out[-1]; L.C = np.array([rgb(c[0])]*3+[rgb(c[1])]*3); from mathutils import Vector; R = np.array(Vector((0, 0, 1)).rotation_difference(Vector(d)).to_matrix()); L.V = L.V@R.T+p
    return out
def cockle(at, s, yaw, c='#F6C9B0', c2='#FFF4E6'): return put(realm.shell((0, 0, 0.18*s), s, 0, c, c2, -0.2, 0, 9, 4), at, yaw, 0)
def pebbles(spots, seed):
    r = rnd(seed); return [stone((w*1.3, w, w*0.7), (x+r.uniform(-1, 1), y+r.uniform(-1, 1), w*0.12), seed+i, None) for i, (x, y) in enumerate(spots) for w in [r.uniform(0.35, 0.9)]]
WEED = ('#2E8A66', '#A6EC92')

@reg('ReefBed')
def reefbed(n):
    """What every lagoon has: a wall of boulders under the shore, grown over, with the sand free in the middle. This is one half (y > 0 side);
    the game sets a second copy turned by half a circle."""
    r = rnd(23); X = []
    def edge(a, g): c, s = math.cos(a), math.sin(a); k = (abs(c/(24+g))**4+abs(s/(20+g))**4)**-0.25; return c*k, s*k
    N = 11 if tk.LOW else 20
    for j in range(N):  # two courses: big feet on the sand, a broken row above that hides the shore's underside
        a = math.pi*(j+0.5+r.uniform(-0.25, 0.25))/N; w = r.uniform(4.4, 6.6); h = r.uniform(3.6, 6.2); x, y = edge(a, 0.4+r.uniform(-0.9, 0.5)); X.append(stone((w, w*0.8, h), (x, y, h*0.26), 100+j, ALGA if j % 3 else '#7FB08A', 2 if j % 3 == 0 and not tk.LOW else 1))
        x, y = edge(a+0.07, 1.1); w = r.uniform(4.0, 5.6); X.append(stone((w, w*0.72, r.uniform(2.8, 3.8)), (x, y, 5.7), 160+j, '#7FB08A'))
    cols = (PINK, ORANGE, LILAC, YELLOW, SEA, RED); K = 5 if tk.LOW else 9
    for i, k in enumerate('sfbtapmks'[:K]):
        a = math.pi*(i+0.5)/K+r.uniform(-0.08, 0.08); x, y = edge(a, -2.6-r.uniform(0, 0.8)); c = cols[(i*5) % 6]; q = (x, y, r.uniform(0.0, 0.5)); s = r.uniform(1.8, 2.6); yaw = math.degrees(math.atan2(y, x))+90
        X += [stone((s*1.3, s*1.1, s*0.7), (x, y, 0.1), 200+i)] if k != 'k' else []
        X += {'s': lambda: staghorn(q, s*1.05, c, i, 4, 1, 0.12), 'f': lambda: seafan(q, s*1.35, c, i, yaw, 9, 4), 'b': lambda: [brain(q, s*0.62, c, i)], 't': lambda: tubes(q, s*1.2, c, i, 4), 'p': lambda: plates(q, s*1.1, c, i), 'm': lambda: buttons(q, s, c, i, 6), 'a': lambda: anemone(q, s*0.9, c, i, 16, 0.07), 'k': lambda: kelpstem(q, 6.0, i, leaves=9)}[k]()
    for i, a in enumerate((0.42, 1.3, 1.95, 2.72)): x, y = edge(a, -1.8); X += kelpstem((x, y, 0.4), r.uniform(4.8, 6.4), 40+i, leaves=9)
    X.append(grass([(x, y, -0.05) for _ in range(38) for a in [r.uniform(0, math.pi)] for x, y in [edge(a, -r.uniform(3.0, 7.5))]], 6, 1.5, *WEED, 5, 0.1, 0.4))
    X += pebbles([edge(r.uniform(0, math.pi), -r.uniform(3, 9)) for _ in range(6 if tk.LOW else 14)], 300)
    if not tk.LOW:
        for i, (a, g, c) in enumerate(((0.3, -4.6, '#FF7E5B'), (1.72, -4.2, '#FFB04C'), (2.95, -4.8, '#F0566A'))): x, y = edge(a, g); X += star((x, y, 0.02), 0.85, c, i*31)
        x, y = edge(1.05, -4.0); X += urchin((x, y, 0), 1.1, 1)
        for i, a in enumerate((0.7, 2.35)): x, y = edge(a, -4.6); X += cockle((x, y, 0), 0.7, i*77)
    return done(n, X, view=[(V(0, 8, 3), 20, 0, 36), (V(-14, 12, 3), 8, 20, 18)], reach=3.5)
@reg('Decor_Coral')
def d_coral(n):
    X = [stone((5.2, 4.2, 2.2), (0, 0.6, 0.35), 1, ALGA, 2), stone((3.0, 2.6, 1.5), (-3.0, -0.8, 0.25), 2, ALGA, 2), stone((2.6, 2.4, 1.3), (3.0, -0.9, 0.2), 3, ALGA, 2), stone((1.6, 1.4, 0.8), (0.4, -2.7, 0.1), 4)]
    X += staghorn((0.2, 0.7, 1.1), 3.9, PINK, 5, 6, 2, 0.075)+seafan((-2.7, 1.3, 0.6), 4.0, LILAC, 6, -14)+[brain((2.9, -1.1, 0.75), 1.25, YELLOW, 7)]+plates((-3.0, -1.1, 0.7), 2.5, ORANGE, 8)+tubes((2.7, 1.7, 0.4), 2.9, SEA, 9, 6)+buttons((0.5, -2.5, 0.35), 1.7, RED, 10, 7)
    X += star((-0.7, -2.0, 0.9), 0.62, '#FFB04C', 20, 24)+[grass([(math.cos(a)*q, math.sin(a)*q, -0.05) for a in np.linspace(0, TAU, 13) for q in (3.9+0.5*math.sin(a*3),)], 6, 1.2, *WEED, 3, 0.09, 0.4)]
    return done(n, X, view=[(V(0, 0, 2.0), 4.6, 22, 16)])
@reg('Decor_Kelp')
def d_kelp(n):
    r = rnd(4); X = [stone((3.6, 3.0, 1.3), (0, 0.2, 0.15), 11, '#7FB08A', 2), stone((2.0, 1.8, 0.9), (2.3, -1.2, 0.1), 12, '#7FB08A'), stone((1.6, 1.5, 0.7), (-2.2, -1.0, 0.1), 13, '#7FB08A')]
    for i, (x, y, h) in enumerate(((0, 0.3, 6.7), (-1.5, 0.9, 5.7), (1.6, 0.8, 6.1), (-0.8, -1.1, 4.7), (1.2, -1.0, 4.2), (-2.6, -0.2, 3.8), (2.8, -0.1, 4.6))): X += kelpstem((x, y, 0.3), h, 60+i, (('#1E6A4C', '#4FB36A', '#CDEB7A'), ('#5A4A1C', '#B0963A', '#F1E08A'), ('#1D5E63', '#3FA98F', '#B4F0C4'))[i % 3], 12, 0.5)
    X.append(grass([(r.uniform(-3, 3), r.uniform(-2.6, 2.2), 0) for _ in range(16)], 6, 1.4, *WEED, 9, 0.1, 0.4)); return done(n, X+star((1.0, -2.3, 0.05), 0.6, '#FF7E5B', 12), view=[(V(0, 0, 4), 5.4, 20, 8)])
@reg('Decor_Arch')
def d_arch(n):
    pts = [(-5.4, 0.3, -0.6), (-5.2, 0.1, 2.4), (-3.5, -0.1, 4.7), (0.2, 0.1, 5.7), (3.7, 0.2, 4.6), (5.2, 0, 2.2), (5.5, -0.2, -0.6)]; p = loft(pts, [(2.0, 1.9, 1.9), (1.5, 1.6, 1.4), (1.35, 1.5, 1.25), (1.15, 1.4, 1.1), (1.4, 1.5, 1.25), (1.6, 1.7, 1.5), (2.1, 2.0, 2.0)], '#ffffff', None, 9, 20, (0, 1, 0), angle=16); C = catmull(pts, 60); r = rnd(5)
    near = C[np.argmin(np.linalg.norm(p.V[:, None]-C[None], axis=2), axis=1)]; d = p.V-near; L = np.linalg.norm(d, axis=1)+1e-6; d /= L[:, None]; p.V = p.V+d*(0.95*noise(p.V*0.62, 3)+0.3*r.uniform(-1, 1, len(L)))[:, None]; p.fix = True; Nf = facenormals(p); up = np.array([n[2] if np.dot(n, np.mean(p.V[list(f)], axis=0)-C[np.argmin(np.linalg.norm(C-np.mean(p.V[list(f)], axis=0), axis=1))]) > 0 else -n[2] for f, n in zip(p.F, Nf)])
    p.FC = np.array([mix(mix(mix(ROCK, '#6E6A7C', sm(-u*0.9)), ROCKL, sm(u*0.8+0.32+0.12*r.uniform(-1, 1))), ALGA, 0.62*sm((np.mean(p.V[list(f)], axis=0)[2]-4.6)/1.2)*sm(u+0.35)) for f, u in zip(p.F, up)])
    for i, (t, w) in enumerate(((0.2, 2.6), (0.33, 2.2), (0.46, 1.8), (0.57, 2.0), (0.7, 2.3), (0.83, 2.5))): q = C[int(t*59)]; X0 = stone((w*1.15, w, w*0.85), (q[0]+r.uniform(-0.5, 0.5), q[1]+(0.8 if i % 2 else -0.8), q[2]+0.55), 400+i, ALGA, 2); p = [*(p if isinstance(p, list) else [p]), X0]
    X = [*p, stone((4.4, 3.4, 2.6), (-5.6, -0.6, 0.6), 21, ALGA, 2), stone((3.8, 3.4, 2.2), (5.9, 0.6, 0.5), 22, ALGA, 2), stone((2.4, 2.0, 1.4), (4.0, -1.9, 0.3), 23), stone((2.0, 1.8, 1.1), (-3.7, -2.0, 0.2), 24)]
    X += seafan((-1.9, 0.1, 6.0), 1.9, PINK, 25, 8, 9, 5)+staghorn((1.5, 0.1, 6.3), 1.5, ORANGE, 26, 4, 1, 0.1)+tubes((5.9, -1.2, 1.2), 2.0, YELLOW, 27, 4)+plates((-6.0, -1.7, 1.1), 1.9, LILAC, 28)+[brain((4.0, -2.1, 0.9), 0.8, SEA, 29)]+buttons((-3.7, -2.2, 0.7), 1.1, RED, 30, 5)
    for i, (x, h) in enumerate(((-3.1, 1.3), (-2.7, 2.1), (-1.5, 1.5), (-1.1, 2.4), (0.6, 1.7), (1.0, 2.6), (2.2, 1.4), (2.6, 2.0))): z = 4.75-0.1*x*x; y = -0.5+0.25*(i % 3); X.append(blade([(x, y, z), (x+0.14, y-0.1, z-0.4-h*0.45), (x-0.12, y, z-0.4-h)], [0.13, 0.2, 0.02], (0.3, -1, 0), lambda v, u, q: mix('#24785A', '#A6EC92', u), None, 0.03, 5, 3, 0.05))
    return done(n, X+[grass([(x, y, 0) for x in (-7, -6, -4.4, 4.4, 6.4, 7.2) for y in (-1.8, 1.2)], 6, 1.3, *WEED, 8, 0.1, 0.4)], view=[(V(0, 0, 3.6), 6.6, 16, 10)])
@reg('Decor_Anemone')
def d_anemone(n):
    X = [stone((4.4, 3.8, 1.4), (0, 0.4, 0.1), 31, ALGA, 2), stone((2.6, 2.2, 1.0), (-2.9, -0.9, 0.1), 32), stone((2.4, 2.2, 0.9), (2.8, -1.0, 0.1), 33), stone((1.6, 1.4, 0.7), (0.2, -2.7, 0.05), 34)]
    for i, (x, y, z, s, c, a) in enumerate(((0.1, 0.5, 0.7, 2.7, (LILAC[0], '#C79BFF', '#FF9FD0'), 40), (-2.9, -0.9, 0.45, 1.9, ('#B0522A', '#FFB070', '#FFF0B4'), 30), (2.8, -1.0, 0.4, 1.8, (SEA[0], '#6FE0C0', '#F4FFC8'), 30), (0.2, -2.7, 0.25, 1.35, (PINK[0], '#FF9FBC', '#FFFFFF'), 22), (-1.9, 2.3, 0.1, 1.4, (RED[0], '#FF8A7A', '#FFE2B8'), 22), (2.2, 2.0, 0.1, 1.3, ('#A8801C', '#FFE07A', '#FFFFFF'), 22))): X += anemone((x, y, z), s, c, 70+i, a, 0.055)
    return done(n, X+star((-1.3, -2.0, 0.05), 0.6, '#FF7E5B', 40)+[grass([(math.cos(a)*3.9, math.sin(a)*3.4, 0) for a in np.linspace(0.2, TAU, 9)], 5, 1.0, *WEED, 5, 0.09, 0.4)], view=[(V(0, 0, 1.3), 3.9, 18, 24)])
@reg('Decor_Shell')
def d_shell(n):
    def half(up, k):  # one valve: deep ribs, a lip that waves with them, mother of pearl inside
        A, B = (49, 8) if not tk.LOW else (25, 5); VV, C, IV, IC = [], [], [], []
        for i in range(A):
            a = -1.42+2.84*i/(A-1); rib = math.cos(a*19.9)
            for j in range(B):
                u = j/(B-1); q = 3.1*(0.1+0.9*u)*(1-0.1*abs(a)**2)*(1+0.045*rib*u); h = (1.18*math.sin(min(1, u*1.02)*2.5)*(1-0.13*a*a)+0.13*rib*min(1, u*1.5)); VV.append((math.sin(a)*q, -math.cos(a)*q+0.35, h)); t = 0.5+0.5*rib; C.append(mix(mix('#A8527C', '#EFA3B8', u), '#FFF2E4', 0.9*sm(t*1.3-0.15)*sm(u*2.2)))
                IV.append((math.sin(a)*q*0.985, -math.cos(a)*q*0.985+0.35, h-0.16*(1-0.55*u))); IC.append(mix(mix(mix('#D98FC0', '#FFEFE8', sm(u*1.25)), '#A6E6E6', 0.4*sm(math.sin(u*5+a*2))), '#C47AAE', 0.45*(1-t)*sm(u*1.6)))
        F = [(i*B+j, i*B+j+1, (i+1)*B+j+1, (i+1)*B+j) for i in range(A-1) for j in range(B-1)]; m = len(VV); G = [tuple(m+x for x in f[::-1]) for f in F]; R = [(i*B+B-1, m+i*B+B-1, m+(i+1)*B+B-1, (i+1)*B+B-1) for i in range(A-1)]+[(x, x+1, m+x+1, m+x) for x in range(B-1)]+[((A-1)*B+x+1, (A-1)*B+x, m+(A-1)*B+x, m+(A-1)*B+x+1) for x in range(B-1)]
        p = Part(VV+IV, F+G+R, np.clip(C+IC, 0, 1), angle=70)
        if facenormals(p)[0][2] < 0: p.F = [f[::-1] for f in p.F]
        p.fix = True
        if not up: p.V[:, 2] *= -0.72; p.F = [f[::-1] for f in p.F]
        else: p.xf((-0.92, 0, 0), (0, 0.55, 0.28))
        return p
    X = [half(False, 0), half(True, 1), stone((5.0, 4.4, 1.0), (0, 0.2, -0.15), 41, ALGA, 2)]; X[0].move((0, 0.2, 1.05)); X[1].move((0, 0.2, 1.0))
    lip = [(math.sin(a)*2.35*(1+0.05*math.sin(a*13)), -math.cos(a)*2.25+0.45, 0.82+0.13*math.sin(a*13+1)) for a in np.linspace(-1.75, 1.75, 23)]; X.append(loft(lip, [(0.42, 0.24, 0.2)]*23, lambda p, u, a: mix('#167F8C', '#7CF0DC', sm(0.5+0.5*math.sin(u*60)*math.cos(a))), None, 7, 34))
    X += [ball((0, -0.35, 1.36), 0.86, lambda p: mix(mix('#D9C6EC', '#FFFFFF', sm((p[2]-0.8)/0.9)), '#FFE3EE', 0.35*sm(p[0]+0.4)), None, 22, 14), ball((-0.28, -0.86, 1.86), 0.17, '#FFFFFF', None, 8, 6)]
    X += anemone((-2.9, 0.9, 0.1), 1.2, (LILAC[0], '#C79BFF', '#FF9FD0'), 5, 18, 0.07)+buttons((2.9, 0.7, 0.1), 1.2, ORANGE, 6, 5)+star((2.2, -2.4, 0.05), 0.6, '#FFB04C', 10)+[grass([(-2.6, -1.4, 0), (-3.2, -0.4, 0), (2.9, -0.9, 0), (1.6, 2.6, 0), (-1.4, 2.7, 0)], 6, 1.2, *WEED, 5, 0.09, 0.4)]
    return done(n, X, view=[(V(0, 0, 1.6), 3.7, 14, 20)], dark=0.34)
@reg('Decor_Lamp')
def d_lamp(n):
    BR, BRL = '#2F6E6A', '#8FD8BC'; X = []; pat = lambda p, *_: mix(BR, BRL, sm(0.45+0.6*float(noise(np.array([[p[0]*1.3, p[1]*1.3, p[2]*0.9]]), 4)[0])))
    X += [lathe([(1.0, -0.2), (1.05, 0.25), (0.72, 0.5), (0.5, 0.95), (0.3, 1.3), (0.24, 3.6), (0.34, 3.75), (0.34, 3.95), (0.2, 4.1), (0.16, 5.6), (0.26, 5.75), (0.1, 6.1), (0, 6.3)], pat, seg=12, angle=40), torus(0.3, 0.1, GOLD, (0, 0, 1.75), seg=14, sec=6)]
    X += [loft([(0, 0, 5.3), (0.5, 0, 6.15), (1.35, 0, 6.35), (1.9, 0, 5.85), (1.72, 0, 5.4), (1.45, 0, 5.55)], [0.13, 0.13, 0.12, 0.11, 0.09, 0.07], pat, None, 7, 22), loft([(0.12, 0, 4.3), (0.75, 0, 4.7), (0.95, 0, 5.5), (0.6, 0, 6.12)], [0.08, 0.09, 0.08, 0.06], GOLDD, None, 6, 14)]+lantern((1.72, 0, 5.42), 1.5, SEA[0], 0.25, 3)
    X = put(X, (0, 0, 0), -18, 0); X = [p.xf((0.1, -0.13, 0), (0, 0, 0)) for p in tk.flat(X)]
    r = rnd(8); X += [lathe([(0.13, 0), (0.11, 0.12), (0.06, 0.16), (0.05, 0.1)], lambda p, *_: mix('#CBB9A4', '#FFF6E6', sm(p[2])), (math.cos(a)*q, math.sin(a)*q, z), (0, 0, a), 6) for a, q, z in ((r.uniform(0, TAU), 0.75, r.uniform(0.2, 0.5)) for _ in range(10))]
    X += [stone((2.6, 2.2, 1.3), (-1.5, 0.7, 0.2), 51, ALGA, 2), stone((1.8, 1.6, 0.9), (1.3, -1.0, 0.1), 52)]+staghorn((-1.6, 0.8, 0.7), 1.9, RED, 53, 4, 1, 0.1)+buttons((1.3, -1.1, 0.5), 1.1, YELLOW, 54, 5)+coil((0.2, -1.75, 0.02), 0.55, 3, 0.1)
    return done(n, X if isinstance(X, list) else [X], view=[(V(0.4, 0, 3.0), 3.9, 18, 8)])
@reg('Decor_Chest')
def d_chest(n):
    r = rnd(6); W, D, H = 3.5, 2.2, 1.55; IR = '#C9962E'; X = []
    for i in range(3): z = 0.06+i*H/3; X += [cube((W, 0.2, H/3-0.05), (0, -D/2, z+H/6), (0, 0, 0), WOODL if i % 2 else WOOD, 0.06, i), cube((W, 0.2, H/3-0.05), (0, D/2, z+H/6), (0, 0, 0), WOOD, 0.06, i+3), cube((0.2, D, H/3-0.05), (-W/2+0.1, 0, z+H/6), (0, 0, 0), WOOD, 0.06, i+6), cube((0.2, D, H/3-0.05), (W/2-0.1, 0, z+H/6), (0, 0, 0), WOODL, 0.06, i+9)]
    X += [cube((W, D, 0.2), (0, 0, 0.1), (0, 0, 0), WOODD, 0.05)]+[cube((0.3, D+0.28, H+0.1), (s*(W/2-0.32), 0, H/2+0.04), (0, 0, 0), IR, 0.07, 3+s) for s in (-1, 1)]+[cube((W+0.16, 0.12, 0.2), (0, -D/2-0.1, H-0.05), (0, 0, 0), IR, 0.05)]
    lidp = []
    for i in range(7): a0, a1 = math.pi*i/7, math.pi*(i+1)/7; f = lambda a, q: V(0, -math.cos(a)*D/2*q, math.sin(a)*0.82*q); a = (a0+a1)/2; p = f(a, 1); lidp.append(cube((W, 0.52, 0.18), (0, p[1], p[2]), (math.atan2(math.sin(a)*D/2, math.cos(a)*0.82)*1.0-math.pi/2+math.pi/2 if False else math.atan2(math.cos(a)*0.82, math.sin(a)*D/2), 0, 0), WOODL if i % 2 else WOOD, 0.05, 20+i))
    for s in (-1, 1): lidp.append(loft([(s*(W/2-0.32), -math.cos(a)*(D/2+0.1), math.sin(a)*0.93) for a in np.linspace(0, math.pi, 9)], [(0.17, 0.07, 0.07)]*9, IR, None, 6, 15, (1, 0, 0)))
    lidp += [Part([(s*(W/2-0.08), -math.cos(a)*D/2*0.97, math.sin(a)*0.8) for a in np.linspace(0, math.pi, 9)], [tuple(range(9)) if s < 0 else tuple(range(9))[::-1]], np.tile(rgb(WOODD), (9, 1)), angle=30) for s in (-1, 1)]+[cube((0.55, 0.16, 0.62), (0, -D/2-0.1, 0.02), (0, 0, 0), GOLD, 0.06)]
    X += [p.move((0, -D/2, 0)).xf((-1.18, 0, 0), (0, D/2, H+0.02)) for p in tk.flat(lidp)]
    heap = ball((0, 0, 0), (W/2-0.25, D/2-0.2, 0.62), '#ffffff', None, 22, 10); heap.V[:, 2] += 0.1*noise(heap.V*3.0, 5); heap.C = lerp(rgb('#C9861A'), rgb('#FFD95E'), smv(0.5+noise(heap.V*4.0, 9)*0.9+0.4*(heap.V[:, 2]))); X.append(heap.move((0, 0, H-0.12)))
    def coin(p, e, s=0.27): return lathe([(s*0.9, 0), (s, 0.03), (s, 0.07), (s*0.9, 0.1), (s*0.74, 0.075), (0, 0.075)], lambda q, *_: '#ffffff', p, e, 9, angle=30)
    for i in range(34):
        if i < 20: a, q = r.uniform(0, TAU), math.sqrt(r.rand()); p = V(math.cos(a)*q*1.3, math.sin(a)*q*0.75, H+0.44-0.34*q*q)
        else: a = r.uniform(-2.7, -0.4); q = r.uniform(1.6, 2.9); p = V(math.cos(a)*q, math.sin(a)*q*0.8-0.3, 0.02)
        c = coin(p, (r.uniform(-0.6, 0.6), r.uniform(-0.6, 0.6), 0) if i < 20 else (r.uniform(-0.12, 0.12), r.uniform(-0.12, 0.12), 0)); q = np.hypot(c.V[:, 0]-p[0], c.V[:, 1]-p[1])/0.27; c.C = lerp(rgb('#F6B92C'), rgb('#FFF0A0'), smv((q-0.72)/0.2)); X.append(c)
    for i, (x, y, z, s, cc) in enumerate(((-0.75, -0.3, H+0.45, 0.36, ('#1B6FB8', '#4FC0FF', '#E6FAFF')), (0.7, 0.1, H+0.5, 0.42, ('#A3223E', '#FF5A78', '#FFE0E4')), (0.05, -0.55, H+0.42, 0.3, ('#137C4C', '#4FE08C', '#E2FFE8')), (1.7, -1.9, 0.18, 0.32, ('#6B3FA8', '#B486FF', '#F2E6FF')))): g = lathe([(0, -s), (s*0.92, 0), (s*0.62, s*0.42), (0, s*0.42)], '#ffffff', (x, y, z), (r.uniform(-0.5, 0.5), r.uniform(-0.5, 0.5), i), 8, angle=10); X.append(facets(g, *cc))
    X += [ball((math.cos(t)*1.0-0.7, -D/2-0.18-0.1*math.sin(t*2), H-0.1-0.75*math.sin(t)), 0.1, '#FFF8EE', None, 7, 5) for t in np.linspace(0.1, 3.0, 13)]
    X = [p.xf((0.03, 0.07, 0.12)) for p in tk.flat(X)]+[stone((2.0, 1.8, 0.9), (-2.4, 0.9, 0.1), 61), stone((1.3, 1.2, 0.6), (2.4, 0.8, 0.05), 62)]+buttons((-2.4, 0.8, 0.4), 1.2, PINK, 63, 6)+[grass([(-2.4, -0.8, 0), (2.5, -0.6, 0), (2.2, 1.6, 0), (-1.2, 1.7, 0)], 6, 1.2, *WEED, 5, 0.09, 0.4)]
    return done(n, X, view=[(V(0, 0, 1.3), 3.2, 20, 22)], dark=0.36)
@reg('Decor_Wreck')
def d_wreck(n):
    r = rnd(12); L, B, H = 13.0, 4.2, 2.9; X = []
    def S(s, u, w):  # hull: u bow (0) .. stern (1), w keel (0) .. gunwale (1)
        y = -L/2+L*u; full = max(0.0, math.sin(math.pi*min(1, max(0, (u+0.02)*0.93))))**0.62; sheer = 0.85*(2*u-0.85)**2; x = s*B/2*full*(w**0.52)*(0.94+0.06*w); return V(x, y+(-0.9*(1-w)*0-0.0)+(w-0.5)*-0.7*max(0, 0.25-u)*4*0.5, 0.15+(H+sheer)*w+0.9*max(0, 0.16-u)*4*(1-w))
    gaps = {(1, 1): [(0, .36), (.62, 1)], (1, 2): [(0, .3), (.7, .97)], (1, 3): [(.0, .42), (.6, .9)], (1, 4): [(.03, .55), (.82, 1)], (1, 5): [(0, .66), (.79, 1)], (-1, 4): [(0, .2), (.34, 1)], (-1, 5): [(.0, .48), (.64, 1)], (-1, 2): [(0, .72), (.86, 1)]}
    for s in (1, -1):
        for k in range(6):
            for a, b in gaps.get((s, k), [(0, 1)]):
                w0, w1 = k/6, (k+1)/6; m = max(3, int(7*(b-a))+2); t = np.linspace(a, b, m); jag = r.uniform(-0.02, 0.02, 4); G0 = [S(s, u, w0+0.012) for u in t]; G1 = [S(s, u, w1-0.012) for u in t]; G1[0] = S(s, t[0]+jag[0]*2, w1-0.02); G1[-1] = S(s, min(1, t[-1]+jag[1]*3), w1-0.02); c = hue(('#8A6A50', '#A07C5C', '#75604E')[k % 3], r, 0.12)
                nn = [norm(np.cross(G1[i]-G0[i], G0[min(i+1, m-1)]-G0[max(i-1, 0)]))*(1 if s < 0 else -1) for i in range(m)]; nn = [q if q[0]*s > 0 or abs(q[0]) < 0.05 else -q for q in nn]; O0 = [p+q*0.12 for p, q in zip(G0, nn)]; O1 = [p+q*0.12 for p, q in zip(G1, nn)]; VV = G0+G1+O0+O1; F = []
                for i in range(m-1): F += [(2*m+i, 2*m+i+1, 3*m+i+1, 3*m+i), (i, m+i, m+i+1, i+1), (m+i, 3*m+i, 3*m+i+1, m+i+1), (i, i+1, 2*m+i+1, 2*m+i)]
                F += [(0, 2*m, 3*m, m), (m-1, 2*m-1, 4*m-1, 3*m-1)]; p = Part(VV, F, np.array([c*0.62]*(2*m)+[c*(0.95+0.1*math.sin(i*1.7+k)) for i in range(m)]*2), angle=30); p = orient_out(p, s); p.C = np.clip(lerp(p.C, rgb('#6FA382'), 0.5*smv((noise(p.V*0.7, 5)-0.05)/0.3)[:, None] if False else 0.5*smv((noise(p.V*0.7, 5)-0.05)/0.3)), 0, 1); X.append(p)
    X += [loft([S(-1, u, 1.0), S(-1, u, 0.62), S(-1, u, 0.22), S(1, u, 0.0)+V(0, 0, 0.12), S(1, u, 0.22), S(1, u, 0.62), S(1, u, 0.98)], [0.15]*7, lambda p, *_: mix(TIMBERD, WOOD, sm(p[2]/3)), None, 4, 15) for u in (0.14, 0.27, 0.4, 0.53, 0.66, 0.79, 0.91)]
    for s, spans in ((1, [(0, .66), (.8, 1)]), (-1, [(0, 1)])):
        for a, b in spans: X.append(rail([S(s, u, 1.03) for u in np.linspace(a, b, 7)], 0.42, 0.24, '#8E5A3C', bev=0.06, n=9, seed=4))
    X += [rail([S(1, u, 0)+V(0, 0, -0.1) for u in np.linspace(0, 1, 6)], 0.34, 0.4, TIMBERD, bev=0.06, n=8), loft([S(1, 0.0, 0)+V(0, -0.1, 0), V(0, -L/2-0.55, 2.2), V(0, -L/2-0.75, 4.2), V(0, -L/2-0.35, 4.9), V(0, -L/2+0.1, 4.6)], [0.24, 0.22, 0.2, 0.17, 0.1], lambda p, *_: mix(TIMBERD, '#B07B52', sm(p[2]/5)), None, 6, 16)]
    X += [cube((B*0.86, 0.8, 0.16), (0, y, 1.75), (0, 0.03, 0), WOOD, 0.05, i) for i, y in enumerate((-2.4, 2.6))]+[loft([(0, 0.4, 0.4), (0.12, 0.3, 2.6), (0.35, 0.15, 4.7)], [0.27, 0.25, 0.21], lambda p, *_: mix(TIMBERD, WOOD, sm(p[2]/4)), None, 8, 8), lathe([(0.21, 0), (0.12, 0.35), (0.02, 0.6)], WOODL, (0.35, 0.15, 4.65), (0.2, 0.2, 0), 5, angle=20)]
    X += [loft([(0.3, 0.1, 4.3), (1.6, -1.6, 3.0), (3.6, -3.6, 0.4)], [0.16, 0.15, 0.13], lambda p, *_: mix(TIMBERD, WOOD, 0.5), None, 7, 8)]+[rope([(0.3, 0.1, 4.5), (-0.9, -1.2, 3.9), (-1.9, -2.6, 3.3)], 0.06)]
    X = [p.xf((0.05, 0.3, 0), (0, 0, -0.35)) for p in tk.flat(X)]
    X += [stone((3.2, 2.6, 1.6), (2.7, 2.6, 0.2), 71, ALGA, 2), stone((2.4, 2.0, 1.2), (-2.6, -3.6, 0.1), 72, ALGA, 2), stone((1.7, 1.5, 0.8), (3.2, -1.2, 0.05), 73)]+staghorn((2.8, 2.7, 0.9), 2.4, ORANGE, 74, 5, 1, 0.09)+seafan((-2.8, -3.4, 0.6), 2.6, LILAC, 75, 20, 9, 5)+tubes((3.2, -1.2, 0.35), 1.7, PINK, 76, 4)+buttons((-1.0, 4.4, 2.6), 1.0, YELLOW, 77, 5)
    return done(n, X+star((0.8, -6.0, 0.05), 0.65, '#FF7E5B', 8)+[grass([(math.cos(a)*3.0, math.sin(a)*6.4, 0) for a in np.linspace(0.3, TAU, 15)], 6, 1.3, *WEED, 5, 0.1, 0.5)], view=[(V(0, 0, 2.0), 7.0, 50, 20)], reach=2.6)
def orient_out(p, s):
    N = facenormals(p); c = np.mean(p.V, axis=0); p.F = [f if np.dot(n, np.mean(p.V[list(f)], axis=0)-c) >= 0 else f[::-1] for f, n in zip(p.F, N)]; p.fix = True; return p
@reg('Decor_Crystal')
def d_crystal(n):
    r = rnd(15); X = [stone((4.6, 3.8, 1.8), (0, 0.2, 0.2), 81, None, 2), stone((2.4, 2.0, 1.1), (-2.4, -1.0, 0.1), 82), stone((2.0, 1.8, 0.9), (2.3, -1.2, 0.1), 83)]
    for p in X: p.C = p.C*np.array([0.62, 0.62, 0.9])
    for i, (x, y, z, h, w, t) in enumerate(((0, 0.3, 0.6, 5.4, 0.72, (0.05, 0.02, 1)), (-1.2, 0.2, 0.5, 3.9, 0.56, (-0.34, 0.05, 1)), (1.2, 0.4, 0.5, 4.3, 0.6, (0.3, 0.1, 1)), (0.5, -1.0, 0.5, 2.9, 0.46, (0.16, -0.42, 1)), (-0.7, -1.1, 0.4, 2.3, 0.4, (-0.24, -0.5, 1)), (2.2, -1.1, 0.2, 2.2, 0.38, (0.42, -0.2, 1)), (-2.4, -0.9, 0.2, 2.5, 0.4, (-0.42, -0.12, 1)), (0.2, 1.5, 0.4, 3.1, 0.46, (0.06, 0.46, 1)))):
        cc = (('#1C5FC0', '#4FD0FF', '#E8FCFF'), ('#6130B8', '#A877FF', '#F1E6FF'), ('#0F8C94', '#4FF0DC', '#EFFFFA'))[i % 3]; c = shard((x, y, z), h, w, t, cc); c = c if isinstance(c, Part) else c[0]
        if i in (3, 4, 5, 6): g = (('#1D6FA8', '#2F9FD0', '#58C4E8'), ('#5B34A0', '#8A5AD0', '#AE86EA'), ('#12807E', '#26AC9E', '#58D4C2'))[i % 3]; c = facets(c, *g); c.layer = 'glow'
        X.append(c)
    X += buttons((-2.6, -1.5, 0.35), 1.0, LILAC, 84, 5)+[grass([(math.cos(a)*3.3, math.sin(a)*2.9, 0) for a in np.linspace(0.3, TAU, 9)], 5, 1.0, '#2E6A8A', '#92DCEC', 5, 0.09, 0.4)]; return done(n, X, view=[(V(0, 0, 2.6), 4.2, 20, 12)], dark=0.3)
@reg('Decor_Guardian')
def d_guardian(n):
    """The old turtle that carries an island. It swims: origin on the water line, the island dry, flippers well above the sand."""
    SC, SCL, SCD = '#4C9F90', '#D2F0C6', '#2A6066'; SH, SHL, SHD = '#C49C66', '#F6E2B2', '#76553F'; X = []; low = tk.LOW
    b = ball((0, 0, 0), (6.0, 7.0, 5.0), '#ffffff', None, 24 if low else 52, 12 if low else 26); keep = b.V[:, 2] > -2.4; b.V[:, 2] = np.maximum(b.V[:, 2], -1.7-0.12*np.hypot(b.V[:, 0], b.V[:, 1])*0)
    seeds_ = [V(0, y, 5) for y in (-5.4, -2.9, 0, 2.9, 5.4)]+[V(s*3.6, y, 3.6) for s in (1, -1) for y in (-4.4, -1.5, 1.5, 4.4)]+[V(math.cos(a)*6.2, math.sin(a)*7.2, 0.4) for a in np.linspace(0, TAU, 21)[:-1]]; Q = np.array(seeds_); P = b.V; D = np.linalg.norm(P[:, None]-Q[None], axis=2); i0 = np.argsort(D, axis=1); d1, d2 = np.take_along_axis(D, i0[:, :1], 1)[:, 0], np.take_along_axis(D, i0[:, 1:2], 1)[:, 0]; g = smv((d2-d1)/0.75)
    N_ = P/np.array([36.0, 49.0, 25.0]); N_ /= np.linalg.norm(N_, axis=1)[:, None]; top = P[:, 2] > -1.2; b.V = P+N_*((g-0.75)*0.5*top+0.12*noise(P*0.9, 3))[:, None]; tone = 0.88+0.2*((i0[:, 0]*7 % 5)/5); C = lerp(rgb(SHD), lerp(rgb(SH), rgb(SHL), smv((P[:, 2]+1.5)/5.5)), g)*tone[:, None]; moss = smv((P[:, 2]-3.2+1.2*noise(P*0.6, 8))/1.0); C = lerp(C, lerp(rgb('#5E9A4A'), rgb('#B8DC6C'), smv(0.5+noise(P*1.3, 2))), moss); b.C = np.clip(C, 0, 1); b.angle = 60; b.move((0, 0, 5.6)); X.append(b)
    X.append(torus(1.0, 0.13, '#ffffff', (0, 0, 0), seg=26 if low else 48, sec=6)); t = X[-1]; q = np.arctan2(t.V[:, 1], t.V[:, 0]); R = np.hypot(t.V[:, 0], t.V[:, 1])-1; t.V = np.stack([np.cos(q)*(6.25+R*4.2)*(1+0.02*np.sin(q*22)), np.sin(q)*(7.25+R*4.2)*(1+0.02*np.sin(q*22)), 5.2+t.V[:, 2]*4.6], 1); t.C = lerp(rgb(SHD), rgb(SHL), smv(0.35+0.6*np.sin(q*22)))
    skin = lambda p, *_: mix(mix(SCD, SC, sm(p[2]/5)), SCL, 0.75*sm(0.42+1.1*float(noise(np.array([[p[0]*0.9, p[1]*0.9, p[2]*0.9]]), 6)[0])))
    X += [loft([(0, -5.2, 4.3), (0, -7.4, 4.9), (0, -9.0, 6.4), (0, -10.0, 7.7)], [(2.1, 1.8, 1.8), (1.75, 1.6, 1.6), (1.5, 1.45, 1.4), (1.4, 1.3, 1.3)], skin, None, 14, 12)]
    X += [ball((0, -10.9, 8.3), (1.85, 2.35, 1.6), skin, None, 22, 14), ball((0, -12.55, 7.75), (1.2, 1.1, 0.86), skin, None, 18, 11), ball((0, -13.3, 7.86), (0.62, 0.5, 0.5), skin, None, 12, 8), loft([(-1.28, -12.1, 7.72), (-0.98, -13.0, 7.4), (-0.5, -13.55, 7.34), (0, -13.74, 7.42), (0.5, -13.55, 7.34), (0.98, -13.0, 7.4), (1.28, -12.1, 7.72)], [0.05, 0.075, 0.08, 0.08, 0.08, 0.075, 0.05], SCD, None, 5, 19), ball((0, -12.2, 7.02), (1.12, 1.3, 0.56), skin, None, 14, 8)]
    for s in (1, -1):
        at = V(s*1.42, -11.75, 8.72); d = norm(V(s*0.86, -0.62, 0.1)); u = norm(V(0, 0, 1)-d*d[2]); w = np.cross(u, d); arc = lambda r_, a0, a1, k, lift: [at+d*(0.14+lift*math.cos(q))+(w*math.sin(q)+u*math.cos(q))*r_ for q in np.linspace(a0, a1, k)]
        X += [ball(at-d*0.3, (0.66, 0.66, 0.64), SCD, None, 14, 9), *eye(at, 0.58, d, '#25C2B0', None, pr=0.46, ir=0.8), loft(arc(0.6, -1.5, 1.5, 9, 0.12), [0.05, 0.13, 0.18, 0.2, 0.21, 0.2, 0.18, 0.13, 0.05], skin, None, 7, 18), loft(arc(0.62, 2.0, 4.28, 7, 0.0), [0.04, 0.09, 0.11, 0.12, 0.11, 0.09, 0.04], skin, None, 6, 14), ball((s*0.24, -13.68, 8.04), 0.085, SCD, None, 6, 4)]
        X += [loft([(s*4.2, -4.2, 3.4), (s*6.6, -6.6, 2.2), (s*8.0, -9.2, 0.7), (s*8.2, -11.2, 0.3)], [(1.9, 0.95, 0.95), (2.1, 0.8, 0.8), (1.7, 0.55, 0.55), (0.5, 0.25, 0.25)], skin, None, 12, 14, (0, 0, 1)), loft([(s*4.0, 4.6, 3.0), (s*5.9, 6.6, 1.6), (s*6.6, 8.6, 0.45)], [(1.6, 0.85, 0.85), (1.6, 0.7, 0.7), (0.6, 0.3, 0.3)], skin, None, 10, 9, (0, 0, 1))]
    X += [loft([(0, 6.4, 3.6), (0, 8.2, 2.6), (0, 9.6, 2.2)], [0.9, 0.55, 0.1], skin, None, 8, 7), torus(0.62, 0.12, GOLD, (0, -11.6, 9.86), (0.35, 0, 0), 20, 7)]; g = ball((0, -11.62, 9.86), (0.4, 0.4, 0.16), '#7CFFE6', None, 12, 6, (0.35, 0, 0)); g.layer = 'glow'; X.append(g)
    # the island on the back: a crooked cherry, a stone lamp, grass; all of it above the water (the surface is at 8.4)
    X += crownlet((0.9, 1.4, 10.0), 5.4, 3.0, 5, (PINKD, PINKL), 'petal', 60 if low else 150, 0.3)+[stone((1.6, 1.4, 1.0), (-1.9, 0.2, 10.4), 91, '#8FC06A'), stone((1.1, 1.0, 0.7), (2.6, -1.1, 10.0), 92, '#8FC06A')]
    X += [lathe([(0.5, 0), (0.5, 0.18), (0.24, 0.3), (0.22, 1.15), (0.55, 1.3), (0.55, 1.42), (0.05, 1.42)], lambda p, *_: mix(ROCK, ROCKL, sm((p[2]-10)/1.5)), (-1.3, -2.1, 10.05), (0, 0, 0.4), 6, angle=25), lathe([(0.8, 2.0), (0.86, 2.08), (0.3, 2.5), (0.12, 2.72), (0, 2.75)], lambda p, *_: mix(ROCK, ROCKL, sm((p[2]-12)/0.8)), (-1.3, -2.1, 10.05), (0, 0, 0.4), 6, angle=25)]+[cube((0.12, 0.12, 0.66), (-1.3+math.cos(a)*0.42, -2.1+math.sin(a)*0.42, 11.78), (0, 0, a), ROCKL, 0.02) for a in np.linspace(0.5, 0.5+TAU, 5)[:-1]]
    l = cube((0.5, 0.5, 0.58), (-1.3, -2.1, 11.76), (0, 0, 0.4), '#FFD98A', 0.08); l.layer = 'glow'; X.append(l); r = rnd(3)
    X.append(grass([(x, y, 10.45-0.075*x*x-0.055*y*y) for x, y in ((r.uniform(-3.4, 3.4), r.uniform(-3.8, 3.8)) for _ in range(34))], 6, 0.75, '#5E9A4A', '#C8EC7C', 5, 0.07, 0.4)); X = tk.flat(X)
    for p in X: p.V = (p.V-V(0, 1.0, 7.3))*0.62
    m = T(n, *X, floor=None, reach=2.5, dark=0.36, rays=16); m.view = [(V(0, -1.5, -0.6), 6.6, 32, 14), (V(0, -7.4, 0.7), 2.6, 28, 6)]; return m

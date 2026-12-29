# The town kit: timber, plaster, stone, scale roofs, windows, lanterns and planting shared by every piece of the harbour town.
# Space: Blender, front -Y, up +Z, right-handed; 1 unit = 1 stud; a piece stands on z = 0 unless its floor says otherwise.
# Colour lives in the vertices: p.C per vertex x p.tone per face (crisp bevels) x baked occlusion. `T(name, parts...)` closes a piece.
import math, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from kit import *
from sculpt import fbm, noise, smv, lerp, nrm
TAU = math.tau; ALL = {}
LOW = False  # True while the light copy (<name>.lod1) is built: fewer pieces, same silhouette
# -- palette (fish-art-director) ---------------------------------------------------------------------------------------------------------
WOOD, WOODL, WOODD, TIMBER, TIMBERD = '#B98A5E', '#D4AB7C', '#7A5540', '#94664A', '#6B4738'
PLASTER, PLASTER2 = '#FBF0DA', '#EBD9B8'
STONE, STONEL, STONED, SLATE = '#D2C1A2', '#EFE2C8', '#A08D74', '#8C8E88'  # the warm limestone of the coast
MOSS, LEAF, LEAFL, LEAFD = '#8FB05E', '#6FA84E', '#B4DB6E', '#3F7A45'
CORAL, CORALD, CORALL = '#E8694A', '#C44D38', '#F79168'; TEAL, TEALD, TEALL = '#2F9F96', '#1F776F', '#63C9BC'
VIOLET, VIOLETD, VIOLETL = '#8F6BB8', '#6A4B92', '#B797DA'; NAVY, NAVYD, NAVYL = '#35566F', '#223B50', '#5F86A2'
BERRY, BERRYD, BERRYL = '#C94F6D', '#9E3652', '#E88299'; BLUE, BLUED, BLUEL = '#4490CC', '#2B6A9E', '#86C2EC'; SUN, SUND, SUNL = '#E2A12E', '#B97A1C', '#F6CB6B'
GOLD, GOLDD, COPPER, IRON, CREAM, ROPE = '#E9B84E', '#B98427', '#CB7B4B', '#4C5763', '#F3E7D2', '#E6D3AA'
FLOWERS = ('#FFB7C8', '#FFF1E0', '#FF8FA6', '#FFD36B', '#C9A7F0')
def reg(name):
    def d(f): ALL[name] = lambda: f(name); return f
    return d
# -- small helpers -----------------------------------------------------------------------------------------------------------------------
def rnd(seed): return np.random.RandomState(int(seed) % 2**31)
def hue(c, r, a=0.05): t = r.uniform(-a, a)*0.45; return np.clip(rgb(c)*(1+r.uniform(-a, a))*np.array([1+t, 1, 1-t]), 0, 1)  # one tone of a family
def grain(P, c, seed=0, amp=0.07, f=0.8): return np.clip(np.tile(rgb(c), (len(P), 1))*(1+amp*fbm(np.asarray(P)*f+seed*3.7, seed, 2))[:, None], 0, 1)
def flat(ps):  # nested lists of parts -> one list
    out = []
    for p in ps:
        if p is None: continue
        out += flat(p) if isinstance(p, (list, tuple)) else [p]
    return out
def put(ps, at=(0, 0, 0), yaw=0.0, tilt=0.0, scale=1.0):  # moves a whole group; yaw in degrees, counter-clockwise from above
    for p in flat([ps]):
        p.xf((math.radians(tilt), 0, math.radians(yaw)), at, scale)
        if getattr(p, 'N', None) is not None: a = math.radians(yaw); p.N = np.asarray(p.N) @ np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]])
    return flat([ps])
def dup(ps):
    out = []
    for p in flat([ps]):
        q = p.copy()
        for k in ('tone', 'fix', 'leaf', 'N', 'thin', 'soft'):
            if hasattr(p, k): v = getattr(p, k); setattr(q, k, v.copy() if isinstance(v, np.ndarray) else v)
        out.append(q)
    return out
def flip(ps):  # mirrored copy (x -> -x)
    out = []
    for p in dup(ps):
        p.V[:, 0] *= -1; p.F = [f[::-1] for f in p.F]
        if getattr(p, 'N', None) is not None: p.N = np.asarray(p.N)*np.array([-1, 1, 1])
        out.append(p)
    return out
def small(*ps): return [] if LOW else list(ps)  # details that the light copy leaves out
def quads(P):  # part from a grid of points [i][j]; faces look along d/di x d/dj
    n, m = P.shape[:2]; return [(i*m+j, (i+1)*m+j, (i+1)*m+j+1, i*m+j+1) for i in range(n-1) for j in range(m-1)]
# -- timber ------------------------------------------------------------------------------------------------------------------------------
def rail(pts, w, h=None, c=TIMBER, up=(0, 0, 1), bev=0.1, n=None, seed=0, taper=None, amp=0.07, cut=1.1, wob=0.0, layer='body', ends=False):
    """A sawn beam with chamfered corners swept along a line of points: w sideways, h along `up`. taper = list of size factors.
    bev=0 gives a plain square stick (12 triangles); ends=True also rounds the end grain where a beam's end shows."""
    h = h or w; P0 = np.array(pts, float); L = np.linalg.norm(np.diff(P0, axis=0), axis=1).sum(); r = rnd(seed+int(abs(P0.sum())*13)+7)
    n = n or max(2, int(L/(9 if LOW else 4.2))+1, (len(P0)*2 if LOW else len(P0)*3) if len(P0) > 2 else 2); P = catmull(P0, n); K = catmull([(t,) for t in taper], n)[:, 0] if taper else np.ones(n)
    if bev <= 0 or (LOW and L*max(w, h) < 3): return stick(P, K, w, h, c, up, seed, amp, layer)
    bev = min(bev, w*0.42, h*0.42); base = hue(c, r); streak = r.uniform(-amp, amp, 8); up = norm(up); VV, C, last = [], [], None
    D = [norm(P[min(i+1, n-1)]-P[max(i-1, 0)]) for i in range(n)]; e = min(bev*0.8, L/8); ends = ends and not LOW; rows = ([(P[0], D[0], K[0], bev*0.75, 0.0)] if ends else [])+[(P[i]+((D[0]*e if i == 0 else -D[-1]*e if i == n-1 else 0) if ends else 0), D[i], K[i], 0.0, i/(n-1)) for i in range(n)]+([(P[-1], D[-1], K[-1], bev*0.75, 1.0)] if ends else [])
    for (p, d, k, ins, t) in rows:
        s = np.cross(d, up)
        if np.linalg.norm(s) < 0.12: s = last if last is not None else V(1, 0, 0)-d*d[0]
        s = norm(s-d*np.dot(s, d)); last = s; u = np.cross(s, d); a, b = max(0.01, w/2*k-ins), max(0.01, h/2*k-ins); q = max(0.008, bev*k-ins*0.45); j = 1+wob*r.uniform(-1, 1)
        for i, (x, y) in enumerate(((a, -b+q), (a, b-q), (a-q, b), (-a+q, b), (-a, b-q), (-a, -b+q), (-a+q, -b), (a-q, -b))):
            VV.append(p+s*x*j+u*y*j); f = 1+streak[i]+amp*float(noise(np.array([[t*L*0.55+seed, i*0.6, seed*1.3]]), 3)[0]); C.append(base*f*(cut if ins else 1))
    m = len(rows); F = [tuple(range(8))]+[(i*8+(k+1) % 8, i*8+k, (i+1)*8+k, (i+1)*8+(k+1) % 8) for i in range(m-1) for k in range(8)]+[tuple(range((m-1)*8, m*8))[::-1]]
    p = Part(VV, F, np.clip(C, 0, 1), layer=layer, angle=24); p.tone = np.array([1.06]+[1.13 if k % 2 else (1.0, 1.05, 0.98, 0.9)[(k//2) % 4] for i in range(m-1) for k in range(8)]+[1.06]); return p
def stick(P, K, w, h, c, up, seed, amp, layer='body'):  # plain square section, 12 triangles when straight: battens, rafters, bars
    r = rnd(seed+int(abs(np.sum(P))*13)+7); base = hue(c, r); VV, C, last, n = [], [], None, len(P); up = norm(up)
    for i in range(n):
        d = norm(P[min(i+1, n-1)]-P[max(i-1, 0)]); s = np.cross(d, up)
        if np.linalg.norm(s) < 0.12: s = last if last is not None else V(1, 0, 0)-d*d[0]
        s = norm(s-d*np.dot(s, d)); last = s; u = np.cross(s, d); a, b = w/2*K[i], h/2*K[i]
        for x, y in ((a, -b), (a, b), (-a, b), (-a, -b)): VV.append(P[i]+s*x+u*y); C.append(base*(1+amp*r.uniform(-0.6, 0.6)))
    F = [(0, 1, 2, 3)]+[(i*4+(k+1) % 4, i*4+k, (i+1)*4+k, (i+1)*4+(k+1) % 4) for i in range(n-1) for k in range(4)]+[tuple(range((n-1)*4, n*4))[::-1]]; p = Part(VV, F, np.clip(C, 0, 1), layer=layer, angle=24); p.tone = np.array([1.08]+[1.0, 1.08, 1.0, 0.88]*(n-1)+[1.08]); return p
def slat(a, b, w, t, nn, c=WOOD, bev=0.07, n=None, seed=0, amp=0.07, back=False):
    """A board seen from one side only: face, two sloping edges and the ends (8-16 triangles). a, b = middle of its back; it stands t out along nn."""
    a, b, nn = V(a), V(b), norm(nn); d = norm(b-a); L = np.linalg.norm(b-a); s = np.cross(d, nn); n = n or (2 if LOW else max(2, int(L/3.4)+1)); r = rnd(seed+int(abs(a.sum()+b.sum())*13)+5); base = hue(c, r); bev = min(bev, w*0.4, L*0.3); sk = r.uniform(-amp, amp, 4); VV, C = [], []
    for i in range(n):
        q = a+(b-a)*i/(n-1); e = bev if i == 0 else -bev if i == n-1 else 0; f = 1+amp*float(noise(np.array([[i*1.7+seed, seed*0.7, 0.3]]), 4)[0])
        for x, z, m in ((w/2, 0, 0), (w/2-bev, t, 1), (-w/2+bev, t, 1), (-w/2, 0, 0)): VV.append(q+s*x+nn*z+d*(e if m else 0)); C.append(base*(f+sk[len(VV) % 4]))
    F = [(i*4+k+1, i*4+k, (i+1)*4+k, (i+1)*4+k+1) for i in range(n-1) for k in range(3)]+[(0, 1, 2, 3), tuple(range((n-1)*4, n*4))[::-1]]; tone = [1.1, 1.0, 1.1]*(n-1)+[1.08, 1.08]
    if back: F += [(i*4, i*4+3, (i+1)*4+3, (i+1)*4) for i in range(n-1)]; tone += [0.9]*(n-1)
    p = Part(VV, F, np.clip(C, 0, 1), angle=20); p.tone = np.array(tone); return p
def cube(size, at=(0, 0, 0), rot=(0, 0, 0), c=WOOD, bev=0.1, seed=0, jit=0.0, taper=1.0, amp=0.06, f=0.7, edge=1.13, layer='body'):
    """Bevelled block, its centre at `at`; bevels catch the light, the underside is deeper. taper < 1 narrows the top."""
    r = rnd(seed+int(abs(sum(at))*17)); p = box(size, '#ffffff', bev, (0, 0, 0), (0, 0, 0), taper, 1, None, jit, seed); N = facenormals(p); k = np.abs(N).max(1) > 0.96
    p.tone = np.where(k, np.where(N[:, 2] > 0.9, 1.07, np.where(N[:, 2] < -0.9, 0.82, 1.0)), edge); p.xf(rot, at); p.C = grain(p.V, hue(c, r), seed, amp, f); p.layer = layer; return p
def planks(o, u, v, n, thick=0.3, c=WOOD, gap=0.05, seed=0, jag=0.25, tones=0.09, bev=0.07, split=0):
    """n boards side by side along v, each running the length of u; they stand `thick` out toward u x v (seen from that side only). jag varies their ends."""
    o, u, v = V(o), V(u), V(v); L = np.linalg.norm(u); W = np.linalg.norm(v); du, dv = u/L, v/W; nn = np.cross(du, dv); r = rnd(seed+31); n = max(2, n//2) if LOW else n; w = r.uniform(0.82, 1.18, n); w = w/w.sum()*W; q = 0; out = []
    for i in range(n):
        cuts = [0]+sorted(r.uniform(0.3, 0.7, 1 if split and r.rand() < split and not LOW else 0))+[1]
        for a, b in zip(cuts[:-1], cuts[1:]):
            j0, j1 = (r.uniform(0, jag) if a == 0 else 0.03), (r.uniform(0, jag) if b == 1 else 0.03); m = o+dv*(q+w[i]/2)+nn*r.uniform(-0.03, 0.03); out.append(slat(m+du*(a*L+j0), m+du*(b*L-j1), w[i]-gap, thick, nn, hue(c, r, tones), bev, None, seed*7+i))
        q += w[i]
    return out
def curl(R, a0, a1, at=(0, 0, 0), n=9, squash=1.0): return [V(at)+V(0, -math.cos(a0+(a1-a0)*i/(n-1))*R, math.sin(a0+(a1-a0)*i/(n-1))*R*squash) for i in range(n)]  # arc in the y-z plane
def brace(a, b, w=0.5, c=TIMBER, bow=0.35, seed=0):  # curved bracket between a post and a beam, belly toward the corner
    a, b = V(a), V(b); m = (a+b)/2; k = V(b[0], b[1], a[2]) if a[2] > b[2] else V(a[0], a[1], b[2]); return rail([a, m+(m-k)*-bow, b], w, w*0.9, c, np.cross(b-a, k-a) if np.linalg.norm(np.cross(b-a, k-a)) > 1e-6 else (0, 0, 1), 0.08, 3 if LOW else 5, seed)
def nail(at, d, r=0.09, c=IRON): q = norm(d); s = norm(np.cross(q, (0.31, 0.2, 0.93))); u = np.cross(q, s); VV = [V(at)+q*r*0.7]+[V(at)+(s*math.cos(TAU*k/6)+u*math.sin(TAU*k/6))*r for k in range(6)]; p = Part(VV, [(0, 1+k, 1+(k+1) % 6) for k in range(6)], np.tile(rgb(c), (7, 1)), angle=180); p.C[0] = np.minimum(p.C[0]*1.6, 1); p.fix = False; return orient(p, V(at)-q)
def orient(p, inside):  # every face looks away from one inner point
    inside = V(inside)
    for i, f in enumerate(p.F):
        a = p.V[list(f)]; k = np.cross(a[1]-a[0], a[2]-a[0])
        if np.dot(k, a.mean(0)-inside) < 0: p.F[i] = f[::-1]
    return p
# -- plaster and stone -------------------------------------------------------------------------------------------------------------------
def panel(o, u, v, c=PLASTER, c2=PLASTER2, step=1.7, bump=0.06, seed=0, holes=(), foot=0.86, amp=0.05, keep=None):
    """Hand-trowelled wall seen from outside: o lower left corner, u to the right, v up; it looks along u x v. holes = (u0, v0, u1, v1) in studs.
    keep(a, b) -> bool cuts shapes such as gables (use `gablewall` for a clean edge)."""
    o, u, v = V(o), V(u), V(v); A, B = np.linalg.norm(u), np.linalg.norm(v); du, dv = u/A, v/B; nn = np.cross(du, dv); step = step*(2 if LOW else 1)
    def cuts(L, e): g = sorted(set([round(x, 4) for x in np.linspace(0, L, max(2, int(round(L/step))+1))]+[round(min(max(x, 0), L), 4) for x in e])); return [g[0]]+[x for i, x in enumerate(g[1:], 1) if x-g[i-1] > 0.12 or any(abs(x-q) < 1e-3 for q in e) or x == g[-1]]
    a, b = cuts(A, [h[i] for h in holes for i in (0, 2)]), cuts(B, [h[i] for h in holes for i in (1, 3)]); ga, gb = np.meshgrid(a, b, indexing='ij'); P = o+ga[..., None]*du+gb[..., None]*dv; q = fbm(P*0.55, seed+3, 2); P = P+nn*(bump*q)[..., None]
    n, m = len(a), len(b); F = [f for f in quads(P) if not any(h[0]-1e-3 < np.mean([ga.flat[i] for i in f]) < h[2]+1e-3 and h[1]-1e-3 < np.mean([gb.flat[i] for i in f]) < h[3]+1e-3 for h in holes) and (keep is None or keep(np.mean([ga.flat[i] for i in f]), np.mean([gb.flat[i] for i in f])))]
    t = smv(0.45+0.9*fbm(P*0.3, seed+8, 2)); C = lerp(rgb(c), rgb(c2), t)*(1+amp*noise(P*1.3, seed))[..., None]*(foot+(1-foot)*smv(gb/2.6))[..., None]; return Part(P.reshape(-1, 3), F, np.clip(C.reshape(-1, 3), 0, 1), angle=40)
def fan(o, pts, nn, c=PLASTER, c2=PLASTER2, step=1.6, seed=0, bump=0.05, foot=1.0):
    """Flat wall of any convex outline (gables, tympana): rings toward the middle o, so occlusion and paint have vertices to live in."""
    o = V(o); P = np.array(pts, float); n = len(P); R = max(1, int(np.linalg.norm(P-o, axis=1).max()/step/(2 if LOW else 1))); Q = np.array([o+(P-o)*k/R for k in range(R, 0, -1)]+[np.tile(o, (n, 1))]); W = Q+V(nn)*(bump*fbm(Q*0.55, seed+3, 2))[..., None]*(np.arange(R+1) > 0)[:, None, None]
    F = [(i*n+k, i*n+(k+1) % n, (i+1)*n+(k+1) % n, (i+1)*n+k) for i in range(R-1) for k in range(n)]+[((R-1)*n+k, (R-1)*n+(k+1) % n, R*n) for k in range(n)]; C = lerp(rgb(c), rgb(c2), smv(0.45+0.9*fbm(Q*0.3, seed+8, 2)))*(1+0.05*noise(Q*1.3, seed))[..., None]; p = Part(W.reshape(-1, 3), F, np.clip(C.reshape(-1, 3), 0, 1), angle=40)
    if np.dot(facenormals(p)[0], V(nn)) < 0: p.F = [f[::-1] for f in p.F]
    return p
def stones(a, b, h, t=0.9, rows=1, seed=0, c=STONE, c2=STONEL, size=2.0, bev=0.2, tones=0.08, full=False):
    """Coursed rubble between two points on the ground, rows of worn blocks standing t/2 out of the line a-b. Like `panel`, a is the left end seen
    from outside; full=True gives whole blocks for walls that are seen from both sides."""
    a, b = V(a), V(b); L = np.linalg.norm(b-a); d = (b-a)/L; yaw = math.atan2(d[1], d[0]); r = rnd(seed+5); out = []; z = 0; hh = r.uniform(0.85, 1.15, rows); hh = hh/hh.sum()*h; size = size*(1.8 if LOW else 1)
    for j in range(rows):
        k = max(1, int(round(L/size))); w = r.uniform(0.7, 1.35, k); w = w/w.sum()*L; q = 0
        for i in range(k): p = a+d*(q+w[i]/2)+V(0, 0, z+hh[j]/2); q += w[i]; col = mix(c, c2, r.uniform(0, 0.9)); out.append(cube((w[i]-0.06, t+r.uniform(-0.08, 0.1), hh[j]-0.04), p, (r.uniform(-0.02, 0.02), r.uniform(-0.02, 0.02), yaw+r.uniform(-0.03, 0.03)), col, bev, seed*31+j*17+i, 0.05, amp=0.09) if full else ashlar(p, d, w[i]-0.05, hh[j]-0.03, t/2+r.uniform(-0.06, 0.1), col, bev, seed*31+j*17+i))
        z += hh[j]
    return out
def ashlar(p, d, w, h, t, c=STONE, bev=0.2, seed=0):  # one dressed stone of a wall: worn face and four slopes, 10 triangles; p = middle on the wall line, d = along it
    r = rnd(seed+17); o = np.cross(d, V(0, 0, 1)); q = lambda x, z, y: V(p)+V(d)*x+V(0, 0, z)+o*y; j = lambda k=0.05: r.uniform(-k, k); bev = min(bev, w*0.35, h*0.35)
    VV = [q(sx*w/2, sz*h/2, 0) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]+[q(sx*(w/2-bev)+j(), sz*(h/2-bev)+j(), t+j(0.06)) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; F = [(4, 5, 6, 7)]+[(i, (i+1) % 4, 4+(i+1) % 4, 4+i) for i in range(4)]
    c = hue(c, r, 0.05); C = np.array([c*0.8]*4+[c*(1+j(0.05)) for _ in range(4)]); s = Part(VV, F, np.clip(C, 0, 1), angle=20); s.tone = np.array([1.0, 0.86, 1.0, 1.16, 1.0]); return s
def boulder(size, at, seed=0, c=STONE, c2=STONEL, moss=None, sub=2):  # weathered stone, brighter on top
    p = rock(size, '#ffffff', seed, 1 if LOW else sub, 0.2, at, (0, 0, seed*1.7)); N = facenormals(p); z0, z1 = p.V[:, 2].min(), p.V[:, 2].max(); p.C = grain(p.V, '#ffffff', seed, 0.1, 0.6)*lerp(rgb(c)*0.86, rgb(c2), smv((p.V[:, 2]-z0)/(z1-z0+1e-6))); p.tone = 1+0.1*np.maximum(N[:, 2], 0)
    if moss: k = smv((p.V[:, 2]-z0-(z1-z0)*0.72+0.25*fbm(p.V*0.8, seed+2, 2))/0.35); p.C = lerp(p.C, rgb(moss), k)
    return p
# -- roofs -------------------------------------------------------------------------------------------------------------------------------
def swept(x, z0, z1, y0, y1, flare=0.34, sag=0.5, lift=0.8):
    """Gable roof with its ridge along Y: S(side, u, w) with u 0..1 front to back and w 0 eave .. 1 ridge. Concave slopes, a sagging ridge that lifts at both ends."""
    def S(side, u, w): e = 2*u-1; top = z1-sag*(1-e*e)+lift*abs(e)**3.2; return V(side*x*(1-w), y0+(y1-y0)*u, z0+0.35*lift*abs(e)**3.2*(1-w)+(top-z0)*(w+flare*(w*w-w)))
    return S
def tile(p, X, Y, N, w, L, c, r, t=0.2, k=3):  # one roof scale: round lower end, a spine that catches the light, dark where the next one covers it
    s = 1 if np.dot(np.cross(X, Y), N) > 0 else -1; e = [(-0.5, 0.46), (-0.4, 0.17), (0, 0), (0.4, 0.17), (0.5, 0.46)] if k > 2 else [(-0.5, 0.3), (0, 0), (0.5, 0.3)]; m = len(e)//2
    top = [V(p)+X*(a*w)+Y*(b*w)+N*(t*(1-b*w/L)+(0.1*w if i == m else 0)) for i, (a, b) in enumerate(e)]; low = [q-N*t*0.95 for q in top]; bk = [V(p)+X*(a*w)+Y*L+N*h for a, h in ((-0.5, 0.0), (0, 0.06*w), (0.5, 0.0))]
    VV = top+bk+low; n = len(e); F = [tuple(range(m+1))+(n+1, n), tuple(range(m, n))+(n+2, n+1)]+[(i, n+3+i, n+4+i, i+1) for i in range(n-1)]; F = F if s > 0 else [f[::-1] for f in F]
    c = hue(c, r, 0.075); C = np.array([c*1.06]*n+[c*0.62]*3+[c*0.72]*n); C[m] = c*1.16; return VV, F, C
def scales(S, u_len, w_len, size=1.35, c=(CORAL, CORALD, CORALL), seed=0, row=0.86, thick=0.2, wob=0.05, us=(0.0, 1.0), ws=(0.0, 0.985)):
    """Covers a surface S(u, w) -> point (w climbs) with roof scales in half-shifted rows. c = main, deep, bright tones."""
    size = size*(1.75 if LOW else 1); r = rnd(seed+11); VV, F, C, T_ = [], [], [], []; g = np.linspace(ws[0], ws[1], 41); mid = np.array([S(0.5*(us[0]+us[1]), w) for w in g]); arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(mid, axis=0), axis=1))]); rows = max(2, int(round(arc[-1]/(size*row))))
    for j in range(rows):
        w = float(np.interp(arc[-1]*j/rows, arc, g)); e = np.array([S(u, w) for u in np.linspace(us[0], us[1], 9)]); L = np.linalg.norm(np.diff(e, axis=0), axis=1).sum()
        k = max(2, int(round(L/size))); wd = L/k
        for i in range(k+(j % 2)):
            u = us[0]+(us[1]-us[0])*min(1, max(0, (i+(0 if j % 2 else 0.5))/k)); d = 0.01; X = norm(S(min(1, u+d), w)-S(max(0, u-d), w)); Y = norm(S(u, min(1, w+d))-S(u, max(0, w-d))); N = np.cross(X, Y); N = N if N[2] > 0 else -N; a = r.uniform(-wob, wob); X, Y = X*math.cos(a)+Y*math.sin(a), Y*math.cos(a)-X*math.sin(a)
            q = r.rand(); col = mix(c[0], c[1], 0.75*(q-0.6)/0.4) if q > 0.6 else mix(c[0], c[2], 0.55*(0.25-q)/0.25) if q < 0.25 else c[0]; half = 0.55 if j % 2 and i in (0, k) else 1.0; p = S(u, w)+(X*wd*0.22*(1 if i == 0 else -1) if half < 1 else 0)
            v, f, cc = tile(p+N*r.uniform(0, 0.05), X, Y, N, wd*half*1.0, size*row*1.75, col, r, thick, 2 if LOW else 3); b = len(VV); VV += v; F += [tuple(b+x for x in y) for y in f]; C += list(cc)
    return Part(VV, F, np.clip(C, 0, 1), angle=38)
def under(S, side, c=WOODD, off=0.16, nu=8, nw=5):  # boarded underside of a slope, visible below the eaves
    nu, nw = (4, 2) if LOW else (nu, nw); P = np.array([[S(side, u, w)-V(0, 0, off) for w in np.linspace(0, 0.98, nw)] for u in np.linspace(0, 1, nu)]); p = Part(P.reshape(-1, 3), quads(P), grain(P.reshape(-1, 3), c, 5, 0.12), angle=60)
    if facenormals(p)[0][2] > 0: p.F = [f[::-1] for f in p.F]
    return p
def gable(x, z0, z1, y0, y1, c=(CORAL, CORALD, CORALL), size=1.35, flare=0.34, sag=0.5, lift=0.9, trim=TIMBER, seed=0, hook=1.4, rafters=True, ridge=None):
    """Complete swept roof, ridge along Y: scales, boarded underside, rafters, barge boards and a ridge beam whose ends curl like a wave.
    Returns (parts, S). x half width at the eaves, z0 eaves, z1 ridge."""
    S = swept(x, z0, z1, y0, y1, flare, sag, lift); ps = []
    for s in (-1, 1):
        ps += [scales(lambda u, w, s=s: S(s, u, w), y1-y0, z1-z0, size, c, seed+s), under(S, s)]
        for u, dy in ((0, -0.1), (1, 0.1)): ps.append(rail([S(s, u, w)+V(0, dy, -0.12) for w in np.linspace(-0.035, 1.0, 5 if LOW else 9)], 0.42, 0.95, trim, (0, 0, 1), 0.1, 4 if LOW else 8, seed+3))
        ps.append(rail([S(s, u, 0.0)+V(-s*0.35, 0, -0.42) for u in np.linspace(0.01, 0.99, 5)], 0.3, 0.42, trim, (0, 0, 1), 0.07, 5, seed+4))
        if rafters and not LOW:
            for u in np.linspace(0.07, 0.93, max(3, int((y1-y0)/2.1))): a, b = S(s, u, -0.045)-V(0, 0, 0.42), S(s, u, 0.2)-V(0, 0, 0.42); ps.append(rail([a, b], 0.36, 0.42, trim, (0, 0, 1), 0, 2, int(u*99)))
    top = [S(1, u, 1.0)+V(0, 0, 0.26) for u in np.linspace(0, 1, 7)]; a, b = top[0], top[-1]; h = hook
    front = [a+V(0, -0.55*h, 0.42*h), a+V(0, -0.95*h, 1.05*h), a+V(0, -0.72*h, 1.62*h), a+V(0, -0.2*h, 1.6*h), a+V(0, -0.12*h, 1.22*h)]; back = [b+V(0, 0.5*h, 0.4*h), b+V(0, 0.78*h, 0.95*h)]
    ps.append(rail(front[::-1]+top+back, 0.78, 0.86, ridge or c[1], (1, 0, 0), 0.2, 14 if LOW else 28, seed+9, [0.28, 0.5, 0.72, 0.9]+[1]*8+[0.75, 0.35], amp=0.05)); return ps, S  # the ridge is one long beam, so its curl never shows a joint
def cone(R, z0, z1, n=12, c=(VIOLET, VIOLETD, VIOLETL), size=1.2, flare=0.4, at=(0, 0), seed=0, top=0.03):  # round scale roof of a tower: S(u, w) goes round and up
    def S(u, w): a = TAU*u; r = R*(1-w)*(1-flare*w*(1-w)*1.3)+R*top; return V(at[0]+r*math.sin(a), at[1]-r*math.cos(a), z0+(z1-z0)*(w+flare*0.55*(w*w-w)))
    r = rnd(seed+2); VV, F, C = [], [], []; size = size*(1.75 if LOW else 1); H = math.hypot(R, z1-z0); rows = max(3, int(H/(size*0.86)))
    for j in range(rows):
        w = j/rows*0.97; Rr = np.linalg.norm((S(0, w)-V(at[0], at[1], 0))[:2]); k = max(5, int(round(TAU*Rr/size))); wd = TAU*Rr/k*1.02
        for i in range(k):
            u = ((i+0.5*(j % 2))/k) % 1.0; d = 0.004; X = norm(S(u+d, w)-S(u-d, w)); Y = norm(S(u, min(1, w+0.02))-S(u, max(0, w-0.02))); N = np.cross(X, Y); N = N if np.dot(N, V(math.sin(TAU*u), -math.cos(TAU*u), 0.4)) > 0 else -N; q = r.rand(); col = mix(c[0], c[1], 0.7*(q-0.6)/0.4) if q > 0.6 else mix(c[0], c[2], 0.5*(0.25-q)/0.25) if q < 0.25 else c[0]
            v, f, cc = tile(S(u, w), X, Y, N, wd, size*1.5, col, r, 0.17, 2 if LOW or wd < 0.6 else 3); b = len(VV); VV += v; F += [tuple(b+x for x in y) for y in f]; C += list(cc)
    ps = [Part(VV, F, np.clip(C, 0, 1), angle=38)]; k = 8 if LOW else 20; Q = [S(i/k, 0)-V(0, 0, 0.12) for i in range(k)]; o = V(at[0], at[1], z0+0.5); u_ = Part(Q+[o], [(i, (i+1) % k, k) for i in range(k)], grain(Q+[o], WOODD, 3, 0.1), angle=60); u_.F = [f if np.cross(u_.V[f[1]]-u_.V[f[0]], u_.V[f[2]]-u_.V[f[0]])[2] < 0 else f[::-1] for f in u_.F]; return ps+[u_], S
# -- openings ----------------------------------------------------------------------------------------------------------------------------
def glass(w, h, y=0.0, warm=True, seed=0, arch=0.0):  # pane at y looking to -Y, centred on x, foot at z = 0; painted glow or sky reflection
    n = 3 if LOW else 6; X = np.linspace(-w/2, w/2, n+1); Z = np.linspace(0, 1, n+1); P = np.array([[V(x, y, z*(h+arch*(1-(2*x/w)**2))) for z in Z] for x in X]); U = np.array([[(i/n, j/n) for j in range(n+1)] for i in range(n+1)])
    lo, hi = (('#FFC46B', '#FFE9B0') if warm else ('#4FA6BE', '#BFE9F0')); k = smv(U[..., 1]*0.9+0.1) if not warm else 1-np.clip(np.hypot(U[..., 0]-0.5, (U[..., 1]-0.42)*0.9)*1.5, 0, 1); C = lerp(rgb(lo), rgb(hi), k); s = np.abs(U[..., 0]+U[..., 1]*0.8-0.95); C = lerp(C, np.ones(3), 0.4*smv((0.13-s)/0.1)); p = Part(P.reshape(-1, 3), quads(P), np.clip(C.reshape(-1, 3), 0, 1), angle=60)
    if facenormals(p)[0][1] > 0: p.F = [f[::-1] for f in p.F]
    p.thin = True; return p
def shutter(w, h, c, seed=0, moon=False):  # hinge edge at x = 0, spreads to +x, foot z = 0, front at -Y
    return [slat((w*(i+0.5)/3, 0, 0), (w*(i+0.5)/3, 0, h), w/3-0.04, 0.2, (0, -1, 0), c, 0.05, 2, seed+i, back=True) for i in range(3)]+[slat((w*0.04, -0.18, h*k), (w*0.96, -0.18, h*k), 0.34, 0.14, (0, -1, 0), mix(c, '#000000', 0.12), 0.05, 2, seed+7+i) for i, k in enumerate((0.2, 0.8))]
def window(w, h, at=(0, 0, 0), yaw=0.0, frame=TIMBERD, warm=True, bars=(1, 1), sill=True, shut=None, arch=0.0, box=None, seed=0, t=0.34, depth=0.42):
    """Framed window; `at` = middle of its foot on the wall face, looking along -Y before yaw. shut = shutter colour, box = flower colours, arch = rise of the head."""
    ps = [glass(w, h, -0.05, warm, seed, arch)]; hd = [V(x, -depth/2, h+arch*(1-(2*x/w)**2)+t*0.2) for x in np.linspace(-w/2-t*0.7, w/2+t*0.7, 2 if not arch else 7)]
    ps += [slat((s*(w/2+t*0.3), 0.05, -0.05), (s*(w/2+t*0.3), 0.05, h+0.05), t, depth, (0, -1, 0), frame, 0.07, 2, seed+s) for s in (-1, 1)]+([rail(hd, depth, t, frame, (0, 0, 1), 0.07, len(hd), seed+3)] if arch else [slat(hd[0]+V(0, depth/2+0.05, 0), hd[-1]+V(0, depth/2+0.05, 0), t, depth+0.04, (0, -1, 0), frame, 0.07, 2, seed+3)])
    ps += small(*[slat((-w/2+w*(i+1)/(bars[0]+1), -0.05, 0), (-w/2+w*(i+1)/(bars[0]+1), -0.05, h+arch*(1-(2*(-w/2+w*(i+1)/(bars[0]+1))/w)**2)), 0.16, 0.16, (0, -1, 0), frame, 0.04, 2, seed+i) for i in range(bars[0])], *[slat((-w/2, -0.05, h*(i+1)/(bars[1]+1)), (w/2, -0.05, h*(i+1)/(bars[1]+1)), 0.16, 0.14, (0, -1, 0), frame, 0.04, 2, seed+7+i) for i in range(bars[1])])
    if sill: ps.append(cube((w+t*2+0.5, 0.95, 0.32), (0, -0.4, -0.2), (0, 0, 0), frame, 0.09, seed+5))
    if shut and not LOW: L = shutter(w*0.52, h, shut, seed); R = flip(dup(L)); ps += put(L, (w/2+t*0.85, -0.12, 0), -9)+put(R, (-w/2-t*0.85, -0.12, 0), 9)
    if box: ps += put(flowerbox(w+0.5, box, seed), (0, -0.62, -0.05))
    return put(ps, at, yaw)
def porthole(r, at=(0, 0, 0), yaw=0.0, ring=GOLD, warm=True, seed=0, cross=True, studs=8):  # round window, centre at `at`
    n = 12 if LOW else 22; pane = Part([V(0, 0, 0)]+[V(math.cos(TAU*i/n)*r*k, 0, math.sin(TAU*i/n)*r*k) for k in (0.55, 1.0) for i in range(n)], [(0, 1+(i+1) % n, 1+i) for i in range(n)]+[(1+i, 1+(i+1) % n, 1+n+(i+1) % n, 1+n+i) for i in range(n)], np.zeros((1+2*n, 3)), angle=60); lo, hi = ('#FFBE62', '#FFECB8') if warm else ('#4FA6BE', '#C6EDF2'); k = np.linalg.norm(pane.V-V(r*0.2, 0, r*0.25), axis=1)/r; pane.C = lerp(rgb(hi), rgb(lo), smv(k*0.8)); pane.move((0, -0.06, 0)); orient(pane, (0, 9, 0)); pane.thin = True
    ps = [pane, torus(r*1.08, r*0.13, lambda p: mix(ring, '#FFF0BE', 0.35*sm((p[2])/(r*1.3)+0.2)), (0, -0.16, 0), (math.pi/2, 0, 0), n, 5 if LOW else 6, (1, 1.15)), torus(r*0.93, r*0.05, mix(ring, '#5b3a12', 0.35), (0, -0.2, 0), (math.pi/2, 0, 0), n, 5)]
    if cross: ps += small(slat((-r, -0.05, 0), (r, -0.05, 0), 0.18, 0.16, (0, -1, 0), ring, 0.05, 2, seed), slat((0, -0.05, -r), (0, -0.05, r), 0.18, 0.17, (0, -1, 0), ring, 0.05, 2, seed+1))
    ps += small(*[nail((math.cos(TAU*(i+0.5)/studs)*r*1.09, -0.16-r*0.15, math.sin(TAU*(i+0.5)/studs)*r*1.09), (0, -1, 0), 0.1*max(1, r*0.6), mix(ring, '#8a5a18', 0.35)) for i in range(studs)]); return put(ps, at, yaw)
def door(w, h, at=(0, 0, 0), yaw=0.0, c=NAVY, frame=TIMBERD, arch=0.7, seed=0, lamp=False):  # planked door with a round head, foot at `at`, looking to -Y
    n = 2 if LOW else 5; ps = []; r = rnd(seed)
    for i in range(n): x0, x1 = -w/2+w*i/n, -w/2+w*(i+1)/n; xm = (x0+x1)/2; ps.append(slat((xm, 0, 0.05), (xm, 0, h+arch*(1-(2*xm/w)**2)), w/n-0.05, 0.22, (0, -1, 0), hue(c, r, 0.06), 0.05, 3, seed+i))
    ps += [rail([(s*(w/2+0.22), -0.2, 0), (s*(w/2+0.22), -0.2, h)], 0.46, 0.55, frame, (0, 1, 0), 0.09, 3, seed+9) for s in (-1, 1)]+[rail([V(x, -0.2, h+arch*(1-(2*x/w)**2)+0.18) for x in np.linspace(-w/2-0.35, w/2+0.35, 7)], 0.55, 0.46, frame, (0, 0, 1), 0.09, 7, seed+8)]
    ps += small(*[slat((-w/2+0.08, -0.2, z), (w/2-0.3, -0.2, z), 0.34, 0.12, (0, -1, 0), IRON, 0.05, 2, 3) for z in (h*0.22, h*0.74)], torus(0.2, 0.05, GOLD, (w/2-0.45, -0.36, h*0.47), (math.pi/2, 0, 0), 12, 6), nail((w/2-0.45, -0.27, h*0.47+0.2), (0, -1, 0), 0.12, GOLDD)); ps.append(cube((w+1.4, 1.1, 0.35), (0, -0.5, 0.12), (0, 0, 0), STONEL, 0.1, seed+4)); return put(ps, at, yaw)
# -- shop front --------------------------------------------------------------------------------------------------------------------------
def awning(w, d, drop, cols=(CORAL, CREAM), n=9, at=(0, 0, 0), yaw=0.0, sag=0.25, hem=0.75, seed=0, poles=False):
    """Striped cloth; `at` = middle of its upper edge at the wall. n stripes, a scalloped hem, real thickness so it lights from both sides."""
    n = max(3, n//2) if LOW else n; k = 2 if LOW or w/n < 0.8 else 3; ps = []; VV, F, C, T_ = [], [], [], []; m = 2 if LOW else max(2, int(round(d/1.1)))
    for i in range(n):
        c = rgb(cols[i % len(cols)]); X = np.linspace(-w/2+w*i/n, -w/2+w*(i+1)/n, k+1); b = len(VV)
        for j in range(m+3):  # down the slope, over the edge, scallop
            for q, x in enumerate(X):
                t = min(1, j/m); e = q/k; hump = math.sin(math.pi*e)*0.07; y = -d*t; z = -drop*(t**1.12)-sag*math.sin(math.pi*t)*(0.7+0.3*math.sin(math.pi*(x/w+0.5)))+hump
                if j > m: g = (j-m)/2; y -= 0.05*g; z -= g*hem*(0.55+0.45*math.sin(math.pi*e))
                VV.append(V(x, y, z)); C.append(c*(1.05-0.1*t+(0.06 if j > m else 0))*(1-0.1*abs(2*e-1)))
        F += [(b+j*(k+1)+q, b+(j+1)*(k+1)+q, b+(j+1)*(k+1)+q+1, b+j*(k+1)+q+1) for j in range(m+2) for q in range(k)]
    p = Part(VV, F, np.clip(C, 0, 1), angle=50); p2 = Part(np.array(VV)-V(0, 0, 0.09)+V(0, 0.05, 0), [f[::-1] for f in F], np.clip(np.array(C)*0.86, 0, 1), angle=50); ps = [p, p2, rail([(-w/2, -d+0.05, -drop-0.12), (w/2, -d+0.05, -drop-0.12)], 0.2, 0.2, WOODD, (0, 0, 1), 0.05, 2)]
    if poles: ps += [rail([(s*(w/2-0.2), -d+0.05, -drop-0.1), (s*(w/2-0.2), 0, -drop-1.6)], 0.2, 0.2, IRON, (0, 0, 1), 0.04, 2) for s in (-1, 1)]
    return put(ps, at, yaw)
def signboard(w, h, at=(0, 0, 0), yaw=0.0, c=NAVY, frame=GOLD, seed=0, hang=None, back=False):
    """Board for a painted name. `at` = centre of the lettering plane; the plank face lies just behind it. hang = height of the chains."""
    ps = [cube((w+0.7, 0.42, h+0.55), (0, 0.24, 0), (0, 0, 0), c, 0.16, seed, amp=0.03)]; W, H = w/2+0.36, h/2+0.28; q = [(-W, 0.05, -H), (-W-0.22, 0.05, 0), (-W, 0.05, H), (0, 0.05, H+0.16), (W, 0.05, H), (W+0.22, 0.05, 0), (W, 0.05, -H), (0, 0.05, -H-0.16)]
    for a, b in zip(q, q[1:]+q[:1]): ps.append(rail([a, b], 0.26, 0.44, frame, (0, 1, 0), 0.08, 2, seed+3, amp=0.04))
    ps += small(*[ball((x, -0.05, z), 0.2, GOLDD, None, 6, 4) for x in (-W, W) for z in (-H, H)])
    if back: ps += [cube((w+0.5, 0.2, h+0.3), (0, 0.46, 0), (0, 0, 0), c, 0.08, seed+1)]
    if hang: ps += small(*[loft([(x, 0.2, h/2+0.3), (x*0.97, 0.2, h/2+0.3+hang)], [0.07, 0.07], IRON, None, 5, 3) for x in (-w*0.38, w*0.38)])
    return put(ps, at, yaw)
def lantern(at=(0, 0, 0), s=1.0, c=CORALD, hang=0.6, seed=0):  # `at` = hook; the lamp hangs below; its heart is the glow layer
    k = 6; ps = [loft([(0, 0, 0), (0, 0, -hang*0.6)], [0.05, 0.05], IRON, None, 5, 3)]+[lathe([(0.06, 0.0), (0.2, -0.05), (0.62, -0.42), (0.55, -0.5), (0.1, -0.5)][::-1], lambda p: mix(c, '#ffffff', 0.12*sm(p[2]+0.6)), (0, 0, -hang*0.5), (0, 0, 0), k), lathe([(0.5, -1.42), (0.56, -1.36), (0.5, -1.24), (0.1, -1.22)], c, (0, 0, -hang*0.5), (0, 0, 0), k)]
    ps += small(*[loft([(0.47*math.cos(TAU*i/k), 0.47*math.sin(TAU*i/k), -0.48-hang*0.5), (0.47*math.cos(TAU*i/k), 0.47*math.sin(TAU*i/k), -1.28-hang*0.5)], [0.045, 0.045], IRON, None, 4, 2) for i in range(k)]); g = lathe([(0.16, -1.24), (0.34, -1.08), (0.34, -0.66), (0.16, -0.5)], '#FFE2A0', (0, 0, -hang*0.5), (0, 0, 0), k, layer='glow'); g.thin = True
    for p in ps+[g]: p.V = p.V*s+V(at)
    return ps+[g]
def flowerbox(w, cols=FLOWERS, seed=0, c=WOODD):  # trough with leaves and blossoms; middle of its back edge at the origin, z = 0 at its foot
    ps = [cube((w, 0.85, 0.62), (0, -0.42, 0.3), (0, 0, 0), c, 0.1, seed)]; n = max(1, int(w/0.9)); r = rnd(seed+3)
    ps += [bush([((x, -0.45, 0.72), (0.62, 0.42, 0.36)) for x in np.linspace(-w/2+0.4, w/2-0.4, n)], int(16*w), 0.42, seed=seed)]
    return ps+small(*[bloom((r.uniform(-w/2+0.2, w/2-0.2), -0.45+r.uniform(-0.42, 0.25), 0.95+r.uniform(-0.1, 0.2)), r.uniform(0.17, 0.26), cols[i % len(cols)], (r.uniform(-0.4, 0.4), -0.7, 0.8)) for i in range(int(w*3))])
def relief(pts, t=0.2, at=(0, 0, 0), yaw=0.0, c=GOLD, bev=0.12, k=1.0, puffy=0.35):
    """Carved plate from an outline seen from the front, [(x, z)...] star-shaped round (0, 0): sloped edge, slightly domed face, looking along -Y."""
    P = np.array(pts, float)*k; n = len(P); R = np.linalg.norm(P, axis=1); I = P*np.maximum(0.3, 1-bev/np.maximum(R, 1e-6))[:, None]; VV = [(x, 0, z) for x, z in P]+[(x, -t, z) for x, z in I]+[(0, -t*(1+puffy), 0)]; c = rgb(c)
    F = [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]+[(n+i, n+(i+1) % n, 2*n) for i in range(n)]; p = Part(VV, F, np.array([c*0.8]*n+[c]*n+[np.minimum(c*1.12, 1)]), angle=35)
    if facenormals(p)[-1][1] > 0: p.F = [f[::-1] for f in p.F]
    return put([p], at, yaw)
def fishmark(L=2.0, at=(0, 0, 0), yaw=0.0, c=GOLD, fin=None, eye=True, right=False, t=0.22):  # the town's emblem: a leaping fish with a wave-shaped tail; looks left unless right=True
    s = 1 if right else -1; fin = fin or mix(c, '#7a4a12', 0.25); body = [(0.5, 0.02), (0.38, 0.16), (0.15, 0.25), (-0.12, 0.21), (-0.34, 0.08), (-0.34, -0.08), (-0.12, -0.2), (0.15, -0.24), (0.38, -0.13)]; tail = [(0.16, 0), (0.02, 0.1), (-0.2, 0.3), (-0.12, 0.04), (-0.2, -0.24), (0.02, -0.08)]; top = [(0.17, -0.08), (0.02, 0.14), (-0.22, 0.12), (-0.14, -0.08)]
    f = lambda q: [(x*s, z) for x, z in q][::s]; ps = relief(f(tail), t*0.7, (-0.42*L*s, 0, 0), 0, fin, 0.08, L)+relief(f(top), t*0.7, (0.02*L*s, 0, 0.24*L), 0, fin, 0.06, L)+relief(f(body), t, (0, -0.03, 0), 0, c, 0.1*min(1, L/2), L)
    if eye: ps += [ball((0.29*L*s, -t*1.25, 0.05*L), 0.05*L, '#22364A', None, 6, 4)]
    return put(ps, at, yaw)
def sway(m, spots, hold=3.0, full=9.0):
    """Wind for a finished piece: bones Wind1, Wind2... at `spots`. Whatever lies above `hold` follows the nearest spots, fully from `full` up (the game slides
    each bone up to half a stud). A part with p.hang = i follows bone i alone, one with p.still = True never moves. Light copies stay still."""
    if LOW: return m
    S = np.array(spots, float); m.bone('Root', None, (0, 0, 0))
    for i, q in enumerate(S): m.bone(f'Wind{i+1}', 'Root', q)
    for p in m.parts:
        if getattr(p, 'still', False): p.W = [{'Root': 1.0}]*len(p.V); continue
        if hasattr(p, 'hang'): p.W = [{f'Wind{p.hang}': 1.0}]*len(p.V); continue
        d = np.linalg.norm(p.V[:, None]-S[None], axis=2); k = 1/np.maximum(d, 0.4)**3; o = np.argsort(-k, axis=1)[:, :3]; u = np.clip((p.V[:, 2]-hold)/max(full-hold, 1e-3), 0, 1); u = u*u*(3-2*u); p.W = []
        for i in range(len(p.V)):
            if u[i] < 0.02: p.W.append({'Root': 1.0}); continue
            t = k[i, o[i]].sum(); w = {f'Wind{j+1}': float(u[i]*k[i, j]/t) for j in o[i]}; w['Root'] = float(1-u[i]); p.W.append(w)
    return m
# -- plants ------------------------------------------------------------------------------------------------------------------------------
def bush(blobs, n=70, size=0.6, lo=LEAFD, hi=LEAFL, seed=0, kind='leaf', **kw):  # leaf cards round soft hearts of the same green; blobs = [(centre, radii)]
    import realm; from kit import puff, grad
    realm.LOW = LOW; ps = realm.cluster(blobs, int(n*1.35), size, mix(lo, hi, 0.2), hi, seed, kind, core=False, **kw)
    for p in ps: p.thin = getattr(p, 'leaf', False)
    return ps+[puff(V(s)*1.7, grad(lo, mix(lo, hi, 0.42), c[2]-s[2]*0.8, c[2]+s[2]*0.8), seed+i, 1, c, 0.2) for i, (c, s) in enumerate(blobs)]
def bloom(at, r, c, d=(0, 0, 1), petals=5, heart='#F6C24B'):  # open flower facing d
    d = norm(d); s = norm(np.cross(d, (0.3, 0.9, 0.2))); u = np.cross(d, s); at = V(at); VV, F, C = [at+d*r*0.12], [], [rgb(heart)]; c = rgb(c)
    for i in range(petals):
        a = TAU*i/petals; w = TAU/petals*0.46; b = len(VV)
        for (q, k, h) in ((-w, 0.62, 0.16), (0, 1.0, 0.1), (w, 0.62, 0.16)): VV.append(at+(s*math.cos(a+q)+u*math.sin(a+q))*r*k+d*r*h); C.append(c*(1.0 if q else 1.12))
        F += [(0, b, b+1), (0, b+1, b+2)]
    p = Part(VV, F, np.clip(C, 0, 1), angle=180); p.N = np.tile(norm(d+V(0, 0, 0.4)), (len(VV), 1)); p.leaf = True; p.thin = True; return p
def grass(spots, n=6, h=0.9, lo=LEAFD, hi=LEAFL, seed=0, w=0.09, spread=0.35):  # tufts at (x, y, z)
    r = rnd(seed); VV, F, C, NN = [], [], [], []; lo, hi = rgb(lo), rgb(hi)
    for g in spots[::2] if LOW else spots:
        for _ in range(max(3, n//2) if LOW else n):
            a = r.uniform(0, TAU); q = V(g)+V(math.cos(a), math.sin(a), 0)*r.uniform(0, spread); b = r.uniform(0, TAU); d = V(math.cos(b), math.sin(b), 0); s = V(-d[1], d[0], 0); H = h*r.uniform(0.6, 1.25); k = r.uniform(0.2, 0.5)*H; m = len(VV); c1 = mix(lo, hi, r.uniform(0.35, 1))
            VV += [q-s*w, q+s*w, q+V(0, 0, H*0.55)+d*k*0.35+s*w*0.8, q+V(0, 0, H*0.55)+d*k*0.35-s*w*0.8, q+V(0, 0, H*0.96)+d*k]; F += [(m, m+1, m+2, m+3), (m+3, m+2, m+4)]; C += [lo*0.7, lo*0.7, c1*0.95, c1*0.95, np.minimum(c1*1.18, 1)]; NN += [norm(d*0.25+V(0, 0, 1))]*5
    p = Part(VV, F, np.clip(C, 0, 1), angle=180); p.N = np.array(NN); p.leaf = True; p.thin = True; return p
# -- odds and ends -----------------------------------------------------------------------------------------------------------------------
def rope(pts, r=0.12, c=ROPE, n=None, seg=6): return loft(pts, [r]*len(pts), lambda p, u, a: mix(c, '#b99c68', 0.5+0.5*math.sin(u*len(pts)*34+a)), None, 4 if LOW else seg, n or (len(pts)*(2 if LOW else 6)))
def coil(at, R=0.7, k=3, r=0.13): return [torus(R*(1-0.05*i), r, lambda p: mix(ROPE, '#c2a26a', 0.5+0.5*math.sin(p[0]*9+p[1]*7)), (at[0]+0.04*i, at[1], at[2]+r+i*r*1.7), (0.03*(i % 2), 0.04, i), 9 if LOW else 14, 4) for i in range(k)]
def barrel(at=(0, 0, 0), h=2.4, r=0.95, c=WOOD, seed=0, lid=True): z = [0, 0.05, 0.3, 0.5, 0.7, 0.95, 1]; q = [0.8, 0.84, 0.97, 1.0, 0.97, 0.84, 0.8]; k = 7 if LOW else 14; R = rnd(seed); tones = R.uniform(0.88, 1.08, k); p = lathe([(r*a, h*b) for a, b in zip(q, z)], c, (0, 0, 0), (0, 0, 0), k); a = np.arctan2(p.V[:, 1], p.V[:, 0]); p.C = np.clip(p.C*tones[(np.round(a/TAU*k).astype(int)) % k][:, None], 0, 1); return [x.move(at) for x in [p]+[torus(r*b*1.0, 0.07, IRON, (0, 0, h*t), (0, 0, 0), k, 5, (0.6, 1.8)) for b, t in ((0.93, 0.16), (0.93, 0.84))]+([cyl(r*0.74, r*0.74, 0.06, mix(c, '#000000', 0.1), (0, 0, h*0.965), seg=k)] if lid else [])]
def crate(size=(2, 2, 1.7), at=(0, 0, 0), yaw=0.0, c=WOODL, seed=0, n=3, fill=None):  # slatted box, foot at `at`
    x, y, z = size; ps = [cube((x-0.22, y-0.22, z-0.15), (0, 0, z/2), (0, 0, 0), mix(c, '#3b2418', 0.55), 0.04, seed)]; n = 2 if LOW else n; r = rnd(seed)
    for s in (-1, 1):
        for i in range(n): zz = z*(i+0.5)/n; ps += [cube((x, 0.16, z/n-0.1), (0, s*y/2, zz), (0, 0, 0), hue(c, r, 0.08), 0.04, seed+i), cube((0.16, y-0.1, z/n-0.1), (s*x/2, 0, zz), (0, 0, 0), hue(c, r, 0.08), 0.04, seed+i+9)]
        for q in (-1, 1): ps.append(cube((0.3, 0.3, z+0.06), (s*(x/2-0.02), q*(y/2-0.02), z/2), (0, 0, 0), mix(c, WOODD, 0.45), 0.05, seed+3))
    if fill: ps += fill(z)
    return put(ps, at, yaw)
def net(a, b, drop=1.6, nx=9, nz=5, c='#CFE3DA', r=0.035, floats=True):  # hanging net between two hooks, with glass floats
    if LOW: return []
    a, b = V(a), V(b); f = lambda u, w: a*(1-u)+b*u+V(0, 0, -drop*(w*(0.65+0.35*math.sin(math.pi*u))+0.28*math.sin(math.pi*u))); ps = []
    for i in range(nx): ps.append(loft([f((i+k)/nx if (i+k)/nx <= 1 else 1, k/nz) for k in range(nz+1) if (i+k)/nx <= 1.0001] if i < nx-1 else [f(1, 0), f(1, 0.3)], [r]*2, c, None, 3, None)) if i < nx-1 else None; ps.append(loft([f((i+1-k)/nx, k/nz) for k in range(nz+1) if (i+1-k)/nx >= -1e-6], [r]*2, c, None, 3, None)) if i > 0 else None
    ps = [p for p in ps if p is not None]+[rope([f(u, 0) for u in np.linspace(0, 1, 5)], 0.07)]
    if floats: ps += [ball(f(u, w)+V(0, -0.12, 0), 0.24, col, None, 10, 7) for u, w, col in ((0.2, 0.8, '#7FD0C6'), (0.52, 0.97, CORAL), (0.82, 0.72, '#F2C14E'))]
    return ps
# -- finishing ---------------------------------------------------------------------------------------------------------------------------
def wind(p):  # consistent outward faces for closed shapes that were built without caring about it
    if not getattr(p, 'fix', False): return p
    me = bpy.data.meshes.new('w'); me.from_pydata([tuple(v) for v in p.V], [], p.F); bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); p.F = [tuple(v.index for v in f.verts) for f in bm.faces]; bm.free(); bpy.data.meshes.remove(me); p.fix = False; return p
def occlude(parts, floor=None, reach=5.5, dark=0.4, rays=22, up=0.07, tint=(0.97, 0.985, 1.05)):
    """Bakes soft contact shade into the vertex colours: corners, eaves and gaps go deeper and slightly cooler, tops a little brighter."""
    parts = [wind(p) for p in parts]; VV, F, b = [], [], 0
    for p in parts:
        if p.layer == 'glow' or getattr(p, 'thin', False): continue
        VV += p.V.tolist(); F += [tuple(int(i)+b for i in f) for f in p.F]; b += len(p.V)
    if floor is not None and VV: P = np.array(VV); c, r = P.mean(0), np.ptp(P, axis=0).max()*2; VV += [[c[0]-r, c[1]-r, floor], [c[0]+r, c[1]-r, floor], [c[0]+r, c[1]+r, floor], [c[0]-r, c[1]+r, floor]]; F.append((b, b+1, b+2, b+3))
    tree = BVHTree.FromPolygons(VV, F, epsilon=0.0); g = (1+5**0.5)/2; n = 12 if LOW else rays; i = np.arange(n)+0.5; ph = np.arccos(1-2*i/n); th = TAU*i/g; D = np.stack([np.sin(ph)*np.cos(th), np.sin(ph)*np.sin(th), np.cos(ph)], 1)
    for p in parts:
        if p.layer == 'glow': continue
        if getattr(p, 'N', None) is not None: N = nrm(np.asarray(p.N, float))
        else:
            N = np.zeros_like(p.V)
            for f in p.F:
                a = p.V[list(f)]; k = np.zeros(3)
                for j in range(1, len(a)-1): k += np.cross(a[j]-a[0], a[j+1]-a[0])
                N[list(f)] += k/max(np.linalg.norm(k)**0.5, 1e-9)
            N = nrm(N)
        A = np.empty(len(p.V)); O = p.V+N*0.06
        for v in range(len(p.V)):
            q = N[v]+D*0.999; q = q/np.maximum(np.linalg.norm(q, axis=1), 1e-6)[:, None]; o = Vector(O[v]); s = 0.0
            for d in q:
                h = tree.ray_cast(o, Vector(d), reach)
                if h[0] is not None and h[1].dot(Vector(d)) < 0: s += 1-h[3]/reach
            A[v] = s/n
        a = np.clip(1-A*1.25, 0, 1)[:, None]; T_ = dark+(1-dark)*a; cool = 1+(np.array(tint)-1)*(1-a)*1.6; k = T_*cool*(1+up*N[:, 2:3]); t = np.asarray(getattr(p, 'tone', np.ones(len(p.F)))); base = p.C*k; p.K = [np.clip((base[list(f)] if p.FC is None else p.FC[i]*k[list(f)])*t[i], 0, 1) for i, f in enumerate(p.F)]; p.FC = None; p.C = np.clip(base, 0, 1)
    return parts
def T(name, *parts, floor=0.0, reach=5.5, dark=0.4, rays=22, bones=None):
    """Closes a piece: flattens the lists, bakes occlusion, names the light copy. floor = height of the ground it stands on (None in the air)."""
    m = Model(name+('.lod1' if LOW else '')); ps = flat(parts); occlude(ps, floor, reach, dark, rays)
    for p in ps:
        if LOW and p.layer == 'glow': p.layer = 'body'
        m.add(p)
    if not LOW:
        c = {}
        for p in ps: c[p.layer] = c.get(p.layer, 0)+sum(len(f)-2 for f in p.F)
        print('TRIS', name, c)
        if os.environ.get('WHERE'):  # which shapes eat the budget: triangles per part x how many such parts
            q = {}
            for p in ps: k = sum(len(f)-2 for f in p.F); q[k] = q.get(k, 0)+1
            print('NOTE', ' '.join(f'{k}x{v}={k*v}' for k, v in sorted(q.items(), key=lambda x: -x[0]*x[1])[:22]))
    return m

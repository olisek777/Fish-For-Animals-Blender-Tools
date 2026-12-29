# Light stand-ins for every mesh, for devices that cannot build meshes: each model becomes a short list of coloured balls,
# cylinders and blocks fitted to its own parts, riding the same bones. Run with Blender's Python (numpy, zstandard):
#   "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" tools/proxy.py [names...]
# Output: assets/proxy/Proxies.txt (one text the client reads only when a mesh fails) and build/proxy.json for the preview.
import os, sys, struct, base64, json, math, re
import numpy as np, zstandard
from concurrent.futures import ProcessPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); MESH = os.path.join(ROOT, 'assets', 'mesh'); FILES = set(os.listdir(MESH))
SKIP = re.compile(r'^(Fx|SkyClouds|SkyStars|Fall|Foam|Omen)|\.lod1$')  # effects have their own plain shapes, light copies reuse the first parts
FLOOR = {'PierDeck', 'TownPlaza', 'PromenadeA', 'PromenadeB', 'TownTerrace', 'TownStairs', 'QuaySide', 'QuayWide', 'TownQuarterL', 'TownQuarterR', 'TownCore', 'RangeDeck', 'TownCanal'}
LAND = re.compile(r'^(Bank\d+b?|Hill\d+|LagoonRim|HookGreen|MassifA|MassifB|TownCliff|PondRim)$')
BALL, BLOCK, ROD = 0, 1, 2
HOUSE = re.compile(r'^(House|Home|Hut|Lighthouse|Tower|TownGate|GateName|LagoonGate|Boat|Land1$|Forge|RankBoard|HarborSet|QuayCrane)')  # beams, planks and letters never melt into a ball

def blob(name):
    if name+'.txt' not in FILES: return None
    s = open(os.path.join(MESH, name+'.txt')).read(); i = 2
    while f'{name}~{i}.txt' in FILES: s += open(os.path.join(MESH, f'{name}~{i}.txt')).read(); i += 1
    return zstandard.ZstdDecompressor().decompress(base64.b64decode(s[1:])) if s[0] == 'Z' else base64.b64decode(s)
class R: pass
def read(name):
    b = blob(name); r = R(); mg, nv, nt, nb, k = struct.unpack_from('<4sHHBf', b, 0); at = 13; r.bones = []
    for _ in range(nb): n = b[at]; nm = b[at+1:at+1+n].decode(); pr = struct.unpack_from('<b', b, at+1+n)[0]; r.bones.append((nm, pr, struct.unpack_from('<3f', b, at+2+n))); at += 14+n
    uv = mg == b'SKM2'; n = 12+(8 if nb else 0)+(4 if uv else 0); q = np.frombuffer(b, np.uint8, nv*n, at).reshape(nv, n)
    r.v = q[:, :6].copy().view('<i2').astype(float)*k; r.c = q[:, 9:12]/255.0; r.f = np.frombuffer(b, '<u2', nt*3, at+nv*n).reshape(nt, 3).astype(int)
    if uv:  # painted animals keep their colours in the picture
        p = blob(name+'.Color')
        if p: w, h = struct.unpack_from('<HH', p, 0); im = np.frombuffer(p, np.uint8, w*h*3, 4).reshape(h, w, 3)/255.0; t = q[:, -4:].copy().view('<u2').astype(float)/65535; r.c = im[np.clip((t[:, 1]*h).astype(int), 0, h-1), np.clip((t[:, 0]*w).astype(int), 0, w-1)]
    if nb: r.bi = q[:, 12:16].astype(int); r.bw = q[:, 16:20].astype(float)
    return r

def parts(v, f):  # connected shells, by welded corners
    size = np.ptp(v, 0).max(); _, inv = np.unique(np.round(v/(size*2e-4)).astype(np.int64), axis=0, return_inverse=True); inv = inv.ravel(); g = inv[f]; lab = np.arange(inv.max()+1)
    while True:
        new = lab.copy(); np.minimum.at(new, g.ravel(), np.repeat(lab[g].min(1), 3)); new = new[new]
        if (new == lab).all(): return np.unique(lab[g[:, 0]], return_inverse=True)[1].ravel()
        lab = new
def inside(P, T):  # generalized winding number of points against triangles
    out = np.zeros(len(P))
    for i in range(0, len(P), 256):
        a, b, c = (T[None, :, k]-P[i:i+256, None] for k in range(3)); la, lb, lc = (np.linalg.norm(x, axis=2) for x in (a, b, c))
        num = np.einsum('ijk,ijk->ij', a, np.cross(b, c)); den = la*lb*lc+np.einsum('ijk,ijk->ij', a, b)*lc+np.einsum('ijk,ijk->ij', b, c)*la+np.einsum('ijk,ijk->ij', c, a)*lb
        out[i:i+256] = np.arctan2(num, den).sum(1)/(2*math.pi)
    return np.abs(out)
def turn(axis, a): k = axis/np.linalg.norm(axis); K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K
def pca(P, w):
    c = (P*w[:, None]).sum(0)/w.sum(); q = P-c; e, A = np.linalg.eigh((q*w[:, None]).T@q/w.sum()); A = A[:, ::-1]
    if np.linalg.det(A) < 0: A[:, 2] *= -1
    return c, A, np.sqrt(np.maximum(e[::-1], 1e-12))
def frame(P, w):  # tightest box around points: world axes, turns about the upright, or the points' own axes
    best = None; _, A, _ = pca(P, w); trial = [turn(np.array((0., 1, 0)), math.radians(a)) for a in range(0, 90, 6)]+[A@turn(np.array((1., 0, 0)), math.radians(a)) for a in range(0, 90, 10)]
    for i, M in enumerate(trial):
        q = P@M; lo, hi = q.min(0), q.max(0); s = np.maximum(hi-lo, 1e-4); vol = s.prod()*(1 if i == 0 else 1.04)
        if best is None or vol < best[0]: best = (vol, M, (lo+hi)/2, s)
    return best[1], best[1]@best[2], best[3]
def far(q, h, shape):  # distance of local points to the primitive's skin
    if shape == BALL: k = np.linalg.norm(q/h, axis=1); return np.abs(k-1)*np.linalg.norm(q, axis=1)/np.maximum(k, 1e-6)
    if shape == ROD: r = math.sqrt(h[1]*h[2]); d = np.c_[np.abs(q[:, 0])-h[0], np.hypot(q[:, 1], q[:, 2])-r]
    else: d = np.abs(q)-h
    return np.abs(np.linalg.norm(np.maximum(d, 0), axis=1)+np.minimum(d.max(1), 0))
def skin(shape, s):  # surface of a primitive
    a, b, c = s
    if shape == BLOCK: return 2*(a*b+b*c+c*a)
    if shape == ROD: r = math.sqrt(b*c)/2; return 2*math.pi*r*(r+a)
    return math.pi*(((a*b)**1.6+(b*c)**1.6+(c*a)**1.6)/3)**(1/1.6)
AROUND = np.array([(math.cos(i*2.39996)*math.sqrt(1-y*y), y, math.sin(i*2.39996)*math.sqrt(1-y*y)) for i in range(260) for y in [1-2*(i+.5)/260]])
def outer(P): return P[np.unique((P@AROUND.T).argmax(0))]  # the points a tight wrapping would touch
def single(P, w, dome=True):  # best one primitive for a shell given by its skin points
    M, c, s = frame(P, w); q = (P-c)@M; o = np.argsort(-s); best = None
    if dome:
        for i in range(3):
            for side in (-1, 1):
                h = s/2; h = h.copy(); h[i] *= 2; off = np.zeros(3); off[i] = side*s[i]/2; e = (far(q-off, np.maximum(h, 1e-4), BALL)*w).sum()/w.sum()*1.25
                if best is None or e < best[0]: best = (e, BALL, c+M@off, M.copy(), h*2)
    for shape in (BLOCK, BALL, ROD):
        for lead in (range(3) if shape == ROD else (0,)):
            p = [lead]+[i for i in range(3) if i != lead] if shape == ROD else [0, 1, 2]; h = s[p]/2
            if shape == ROD and min(h[1], h[2]) < .72*max(h[1], h[2]): continue
            e = (far(q[:, p], np.maximum(h, 1e-4), shape)*w).sum()/w.sum()*(1.06 if shape == BLOCK else 1)
            if best is None or e < best[0]: N = M[:, p].copy(); N[:, 2] *= np.sign(np.linalg.det(N)); best = (e, shape, c, N, s[p])
    return best
def hoop(P, w, big):  # a ring or a part of one: thin, flat and all at one radius. Gives its straight pieces.
    _, A, sd = pca(P, w); q = P@A; x, y = q[:, 0], q[:, 1]; G = np.c_[2*x, 2*y, np.ones(len(x))]; k = np.linalg.lstsq(G, x*x+y*y, rcond=None)[0]; r = np.hypot(x-k[0], y-k[1]); R0 = r.mean(); z = q[:, 2]; th = max(np.ptp(np.percentile(r, (4, 96))), 1e-4); tall = np.ptp(z)
    if R0 > 1.5*big or th > .3*R0 or tall > .8*R0: return None
    n = 14; a = np.arctan2(y-k[1], x-k[0]); at = np.floor((a+math.pi)/(2*math.pi)*n).astype(int) % n; on = np.bincount(at, minlength=n) > len(P)/n*.18
    if on.sum() < 4 or on.sum()*2*math.pi*R0/n < 2.6*max(th, tall*.5): return None
    c = A@np.array((k[0], k[1], (z.min()+z.max())/2)); out = []
    for j in np.where(on)[0]:
        b = -math.pi+2*math.pi*(j+.5)/n; d = A[:, 0]*math.cos(b)+A[:, 1]*math.sin(b); t = -A[:, 0]*math.sin(b)+A[:, 1]*math.cos(b); wide = tall > 2.2*th or th > 2.2*tall
        out.append((BLOCK if wide else ROD, c+d*R0, np.c_[t, d, np.cross(t, d)], np.array((2*R0*math.tan(math.pi/n)*1.1, th if wide else (th+tall)/2, tall if wide else (th+tall)/2))))
    return out, bool(on.all())
def lathe(P, w):  # turned on a wheel: the same radius all around at every height. Gives a stack of discs.
    c, A, sd = pca(P, w); best = None
    for ax in [np.array((0., 1, 0)), A[:, 0], A[:, 2], np.array((0., 0, 1)), np.array((1., 0, 0))]:
        u = np.cross(ax, (0, 0, 1) if abs(ax[2]) < .8 else (1, 0, 0)); u /= np.linalg.norm(u); v = np.cross(ax, u); y = P@ax; x1, x2 = P@u, P@v; m1, m2 = (np.percentile(x1, 1)+np.percentile(x1, 99))/2, (np.percentile(x2, 1)+np.percentile(x2, 99))/2; r = np.hypot(x1-m1, x2-m2); g = np.floor((np.arctan2(x2-m2, x1-m1)+math.pi)/(2*math.pi)*8).astype(int) % 8; lo, hi = np.percentile(y, (.5, 99.5)); n = 7; h = np.clip(((y-lo)/(hi-lo+1e-9)*n).astype(int), 0, n-1); R = np.zeros(n); bad = 0; seen = 0
        for i in range(n):
            q = [r[(h == i) & (g == k)] for k in range(8)]; q = [x.max() for x in q if len(x)]
            if len(q) < 5: continue
            R[i] = np.mean(q); bad += np.std(q); seen += R[i]
        if seen <= 0 or (R > 0).sum() < 4: continue
        e = bad/seen
        if best is None or e < best[0]: best = (e, ax, u, v, m1, m2, lo, hi, R)
    if best is None or best[0] > .105: return None
    _, ax, u, v, m1, m2, lo, hi, R = best; n = len(R); R = np.where(R > 0, R, np.interp(range(n), np.where(R > 0)[0], R[R > 0])); out = []; i = 0
    while i < n:
        j = i
        while j+1 < n and abs(R[j+1]-R[i]) < .13*R.max(): j += 1
        a, b = lo+(hi-lo)*i/n, lo+(hi-lo)*(j+1)/n; rr = R[i:j+1].mean()*1.94; out.append((ROD, ax*(a+b)/2+u*m1+v*m2, np.c_[ax, u, np.cross(ax, u)], np.array((b-a, rr, rr)), (a, b))); i = j+1
    return out, ax
def full_sheet(P, w):  # a wall, a board, a sail: flat and mostly there
    _, A, sd = pca(P, w)
    if sd[2] > .1*sd[1]: return False
    M, c, s = frame(P, w); q = (P-c)@M/s+.5; k = np.argsort(-s)[:2]; n = 6; return len(np.unique(np.floor(np.clip(q[:, k], 0, .999)*n)@np.array((n, 1)))) > .62*n*n
def fit(P, W, C):  # ellipsoid or block from a cloud that fills the volume
    c, A, sd = pca(P, W); q = (P-c)@A; k5, k3 = sd*math.sqrt(5), sd*math.sqrt(3); ball = (np.linalg.norm(q/np.maximum(k5, 1e-4), axis=1) < 1).mean(); block = (np.abs(q) < k3).all(1).mean()
    return (BLOCK, c, A, k3*2) if block > ball+.07 else (BALL, c, A, k5*2.12)
def groups(X, k, seed=3):
    rng = np.random.default_rng(seed); m = X[[rng.integers(len(X))]]
    for _ in range(k-1): d = ((X[:, None]-m[None])**2).sum(2).min(1); m = np.r_[m, X[[d.argmax()]]]
    for _ in range(14):
        l = ((X[:, None]-m[None])**2).sum(2).argmin(1); m = np.array([X[l == i].mean(0) if (l == i).any() else m[i] for i in range(k)])
    return l
def land(r, n):  # ground: slabs that follow the surface, one per cell of a grid
    v, f = r.v, r.f; T = v[f]; nrm = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); a = np.linalg.norm(nrm, axis=1); up = nrm[:, 1]/np.maximum(a, 1e-9); lo, hi = v.min(0), v.max(0); s = hi-lo; big = parts(v, f); sizes = np.bincount(big, a); own = big == sizes.argmax(); nx = max(2, round(math.sqrt(n*s[0]/s[2]))); nz = max(2, round(n/nx)); out = []
    rng = np.random.default_rng(5); t = np.where((np.abs(up) > .25) & own)[0]; i = rng.choice(t, 9000, p=a[t]/a[t].sum()); u = rng.random((9000, 2)); u[u.sum(1) > 1] = 1-u[u.sum(1) > 1]; P = T[i, 0]+(T[i, 1]-T[i, 0])*u[:, :1]+(T[i, 2]-T[i, 0])*u[:, 1:]; col = (r.c[f[i]]**2.2).mean(1); dx, dz = s[0]/nx, s[2]/nz
    for i in range(nx):
        for j in range(nz):
            x0, z0 = lo[0]+dx*i, lo[2]+dz*j; m = (P[:, 0] >= x0) & (P[:, 0] < x0+dx) & (P[:, 2] >= z0) & (P[:, 2] < z0+dz)
            if m.sum() < 30: continue
            q = P[m]; x1, x2 = np.percentile(q[:, 0], (1, 99)); z1, z2 = np.percentile(q[:, 2], (1, 99)); mx, mz = (x1+x2)/2, (z1+z2)/2; G = np.c_[np.ones(len(q)), q[:, 0]-mx, q[:, 2]-mz]; k = np.linalg.lstsq(G, q[:, 1], rcond=None)[0]; k[1:] = np.clip(k[1:], -1.2, 1.2); n_ = np.array((-k[1], 1, -k[2])); n_ /= np.linalg.norm(n_); X = np.array((1, k[1], 0)); X -= n_*X.dot(n_); X /= np.linalg.norm(X); M = np.c_[X, n_, np.cross(X, n_)]; th = max(.22*max(dx, dz), s[1]*.16)
            out.append((dx*dz, BLOCK, np.array((mx, k[0], mz))-n_*th/2, M, np.array(((x2-x1)*math.hypot(1, k[1])*1.09, th, (z2-z1)*math.hypot(1, k[2])*1.09)), np.median(col[m], 0), 0))
    return out
def solid(c, M, s, X, reach):  # how much of a ball is really near one of its pieces: a ring or a frame leaves its middle empty
    q = c+((AROUND[::2, None]*np.array((.35, .7, .95))[None, :, None]).reshape(-1, 3)*s/2)@M.T; return (np.linalg.norm(q[:, None]-X[None], axis=2).min(1) < reach).mean()
def swarm(items, big, house=False):  # tiles, shingles, leaves: many small shells of one colour become a few sheets or puffs. items: (centre, extent, colour, area, points)
    out = []; N = np.array([pca(i[4], np.ones(len(i[4])))[1][:, 2] for i in items]); C = np.array([i[2] for i in items]); X = np.array([i[0] for i in items]); E = np.array([i[1] for i in items]); used = np.zeros(len(items), bool)
    for s0 in np.argsort(-np.array([i[3] for i in items])):
        if used[s0]: continue
        same = np.where(~used & (np.abs(C**.45-C[s0]**.45).max(1) < .17))[0]
        def grow(ok):
            group = {int(s0)}; edge = [int(s0)]
            while edge:
                k = edge.pop(); near = [int(j) for j in ok if int(j) not in group and np.linalg.norm(X[j]-X[k]) < 1.7*(E[j]+E[k])/2+.012*big]; group.update(near); edge += near
            return np.array(sorted(group))
        g = grow(same); roof = grow(same[np.abs(N[same]@N[s0]) > .86]) if len(g) >= 8 else g[:0]
        if len(roof) >= 8:
            Q = np.concatenate([items[k][4] for k in roof]); _, _, sd = pca(Q, np.ones(len(Q)))
            if sd[2] < .13*sd[1]:
                used[roof] = True; M, c1, s1 = frame(Q, np.ones(len(Q))); A = sum(items[k][3] for k in roof); k = int(np.clip(round(s1.max()/np.sort(s1)[1]*1.2), 1, 3)); ax = int(np.argmax(s1)); th = int(np.argmin(s1)); col = (C[roof]*np.array([items[z][3] for z in roof])[:, None]).sum(0)/A
                for j in range(k):
                    z = ((Q-c1)@M[:, ax]/s1[ax]+.5)*k; z = Q[(z > j-.1) & (z < j+1.1)]
                    if len(z) < 4: continue  # a gap between two halves of a roof
                    M2, c2, s2 = frame(z, np.ones(len(z))); s2[np.argmin(s2)] = max(s2.min()*.7, .02*big); out.append((A*4/k, BLOCK, c2, M2, s2*np.array((1.02,)*3), col, 0))
                continue
        used[g] = True
        if len(g) < 5: continue
        P = np.concatenate([items[k][4] for k in g]); A = sum(items[k][3] for k in g); col = (C[g]*np.array([items[k][3] for k in g])[:, None]).sum(0)/A; ext = np.ptp(P, 0).max(); w = np.ones(len(P)); err = single(P, w, False)[0]/ext; reach = .02*big+.9*float(np.median(E[g]))
        h = hoop(P, w, big) if len(g) >= 8 and ext > .2*big else None
        if h:
            for sp, c1, M1, s1 in h[0]: out.append((A*2.2/len(h[0]), sp, c1, M1, s1, col, 0))
            continue
        for n in sorted({1 if err < .035 else int(np.clip(round(len(g)**.42), 2, 7)), 8, 14}):  # more and more pieces until none of them spans a hole
            if n > max(1, len(g)//2): break
            l = groups(P/ext, n) if n > 1 else np.zeros(len(P), int); got = []; gaps = 0
            for j in range(n):
                z = P[l == j]
                if len(z) < 12: continue
                c, B, sd = pca(z, np.ones(len(z))); flat = sd[2] < .24*sd[1]
                if flat: _, sp, c1, M1, s1 = single(z, np.ones(len(z)), False); s1 = np.maximum(s1, .05*s1.max())*1.03
                else: sp, c1, M1, s1 = BALL, c, B, sd*4.1
                if sp == BALL and (house or solid(c1, M1, s1, z, reach) < .62): gaps += 1; continue
                got.append((max(A, skin(sp, s1)*.4)*len(z)/len(P)*2.2, sp, c1, M1, s1, col, 0))
            if house or not gaps: break
        out += got
    return out
def make(name):
    r = read(name); T = r.v[r.f]; nrm = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); area = np.linalg.norm(nrm, axis=1)/2+1e-12; cen = T.mean(1); col = (r.c[r.f]**2.2).mean(1); lab = parts(r.v, r.f); size = np.ptp(r.v, 0); total = area.sum(); rig = len(r.bones) > 0 and not any(b[0].startswith('Wind') for b in r.bones)
    if LAND.match(name) and not rig: base = land(r, 20 if name.startswith(('Bank', 'Hill')) else 30)
    else: base = []
    if rig: own = np.zeros((len(r.v), len(r.bones))); [np.add.at(own, (np.arange(len(r.v)), r.bi[:, k]), r.bw[:, k]) for k in range(4)]; tb = own[r.f].sum(1).argmax(1)
    else: tb = np.zeros(len(r.f), int)
    big = float(size.max()); K = int(np.clip(12*math.log2(2+big), 24, 52)) if not rig else 50 if big > 14 else 40
    if name in FLOOR: K = 12
    if re.match(r'^(House|Lighthouse|Land\d|Boat|TownGate|HutRod|HutBait|Forge|Tower|LagoonGate)', name) and not name.endswith('.glow'): K = 64
    if name.startswith('LeviathanStatue'): K = 110
    if name.startswith('Flora'): K = 16 if name.endswith('B') else 11
    if name.startswith(('Rock', 'Pool')): K = 5
    found = list(base); small = []
    for q in range(lab.max()+1):
        m = np.where(lab == q)[0]; share = area[m].sum()/total
        if base and share > .2: continue  # the ground itself is done
        for b in np.unique(tb[m]):
            t = m[tb[m] == b]; A = area[t].sum(); sh = A/total
            if sh < 2.5e-4 and (rig or np.ptp(T[t].reshape(-1, 3), 0).max() > .13*big or len(small) > 1500): continue
            if not rig and sh < .02 and np.ptp(T[t].reshape(-1, 3), 0).max() < .13*big: small.append((cen[t].mean(0), np.ptp(T[t].reshape(-1, 3), 0).max(), (col[t]*area[t][:, None]).sum(0)/A, A, T[t].reshape(-1, 3)[::max(1, len(t)*3//14)], q))
            if sh < 2.5e-4: continue
            # evenly spread skin points
            rng = np.random.default_rng(q*7+int(b)); n = int(np.clip(len(t)*3, 60, 500)); i = rng.choice(t, n, p=area[t]/A); u = rng.random((n, 2)); u[u.sum(1) > 1] = 1-u[u.sum(1) > 1]; P = T[i, 0]+(T[i, 1]-T[i, 0])*u[:, :1]+(T[i, 2]-T[i, 0])*u[:, 1:]; w = np.ones(n); c = (col[t]*area[t][:, None]).sum(0)/A; spread = math.sqrt((((col[t]-c)**2).sum(1)*area[t]).sum()/A); ext = np.ptp(P, 0).max(); err, shape, at, M, s = single(P, w); full = len(t) == len(m); got = None
            weight = A*(1+2.2*ext/big); h = hoop(P, w, big) if full and sh > .0012 and ext > .1*big else None
            if h:
                for sp, c1, N, s1 in h[0]: found.append((max(weight/len(h[0]), .0011*total)*(3.2 if ext > .3*big else 1.3), sp, c1, N, s1, c, int(b)))
                continue
            if full and sh > .004 and full_sheet(P, w): M, at, s = frame(P, w); found.append((weight*1.3, BLOCK, at, M, s, np.median(col[i], 0), int(b))); continue
            l = lathe(P, w) if (full or sh > .05 and not rig) and sh > .01 and err > .02*ext else None
            if l:
                y = P@l[1]; pc = col[i]
                for sp, c1, N, s1, (y0, y1) in l[0]: z = (y >= y0) & (y <= y1); found.append((weight/len(l[0])*1.5, sp, c1, N, s1, np.median(pc[z] if z.any() else pc, 0), int(b)))
                continue
            H = outer(P); eh, sp, ah, Mh, zh = single(H, np.ones(len(H))); like = skin(sp, zh)/A
            if full and eh < .05*ext and .4 < like < 1.3 and not (spread > .13 and sh > .03): err, shape, at, M, s = min((err, shape, at, M, s), (eh, sp, ah, Mh, zh), key=lambda z: z[0])  # a bucket or a crate reads by its outside
            want = 1; _, B, sd = pca(P, w); thin = sd[0] > 2.6*sd[1]
            if name in ('Rope', 'Garland') and thin and ext > .5*big: want = 6
            elif sh > .012 and (err > .055*ext or (spread > .13 and sh > .03)): want = int(np.clip(round((sh*K*1.15+1.4)*(1.25 if err > .1*ext else 1)), 2, 9 if rig else max(16, K//2)))
            if want > 1 and thin:  # posts, ropes, towers: short straight pieces along the length
                y = (P-P.mean(0))@B[:, 0]; lo_, hi_ = y.min(), y.max(); got = []; want = max(want, 3); pc = col[i]
                for j in range(want):
                    a0, a1 = lo_+(hi_-lo_)*j/want, lo_+(hi_-lo_)*(j+1)/want; pad = (hi_-lo_)/want*.16; z = (y > a0-pad) & (y < a1+pad)
                    if z.sum() < 8: continue
                    _, sp, c1, M1, s1 = single(P[z], np.ones(z.sum()), False); core = (y > a0) & (y < a1); got.append((A*z.mean(), ROD if sp == BALL else sp, c1, M1, s1*(1 if sp != BALL else .93), np.median(pc[core if core.any() else z], 0), int(b)))
                if [g for g in got if g[1] == ROD and g[4][0] < .5*max(g[4][1:])]: got = [g for g in got]
            elif want > 1:
                lo, hi = P.min(0), P.max(0); X = lo+(hi-lo)*rng.random((2600 if len(m) < 3000 else 1300, 3)); keep = inside(X, T[t] if full else T[m]) > .5
                if not full: keep &= (np.linalg.norm(X[:, None]-P[None, ::3], axis=2).min(1) < ext*.22)
                X = X[keep]
                if len(X) < 90 or not full and len(X) < 160: X = P  # a sheet or an open shell: its skin is all there is
                near = ((X[:, None]-cen[t][None, ::max(1, len(t)//400)])**2).sum(2).argmin(1); xc = col[t][::max(1, len(t)//400)][near]; l = groups(np.c_[X/ext, xc*(.55 if spread > .13 else .12)], want); got = []
                for j in range(want):
                    z = l == j
                    if z.sum() < 9: continue
                    if X is P: _, sp, c1, M1, s1 = single(X[z], np.ones(z.sum())); s1 = s1*1.06
                    else: sp, c1, M1, s1 = fit(X[z], np.ones(z.sum()), None)
                    got.append((A*z.mean()*1.4, sp, c1, M1, np.maximum(s1, ext*.02), np.median(xc[z], 0), int(b)))
            if got: found += got
            elif rig or shape != BALL or sh > .05 or solid(at, M, s, P, .16*ext) > .55:  # a handrail winding round a tower is no ball
                k = (1+2.2*ext/big)*(1.6 if thin else 1)+(.6 if spread > .2 else 0)+(.9 if rig and re.search('Head|Eye|Lid|Jaw', r.bones[int(b)][0]) and ext < .2*big else 0)
                found.append((A*k, shape, at, M, s*(1.0 if shape != BALL else 1.02), c, int(b)))
    if small and not rig and name not in FLOOR and name != 'GateName': found += swarm(small[:1500], big, bool(HOUSE.match(name)))
    if name == 'GateName': found = [q for q in found if np.mean(q[5]) < .5]  # its letters are written by the client
    found.sort(key=lambda q: -q[0]); keep = found[:K+len(base)]; out = []
    if rig:  # paired pieces stay paired: an eye without its twin reads as damage
        for q in found[K:K+30]:
            if any(abs(q[2][0]+p[2][0]) < .02*big and np.linalg.norm(q[2][1:]-p[2][1:]) < .02*big and abs(p[2][0]) > .01*big and abs(p[0]/q[0]-1) < .5 for p in keep): keep.append(q)
    for _, shape, at, M, s, c, b in keep: out.append((shape, [round(float(x), 4) for x in at], [[round(float(x), 5) for x in row] for row in M], [round(float(max(x, .02)), 4) for x in s], [int(round(255*float(np.clip(x, 0, 1))**(1/2.2))) for x in c], b))
    return name, [[float(x) for x in r.v.min(0)], [float(x) for x in r.v.max(0)]], rig, out
def quat(m):
    t = m[0][0]+m[1][1]+m[2][2]
    if t > 0: s = math.sqrt(t+1)*2; q = ((m[2][1]-m[1][2])/s, (m[0][2]-m[2][0])/s, (m[1][0]-m[0][1])/s, s/4)
    else:
        i = max(range(3), key=lambda k: m[k][k]); j, k = (i+1) % 3, (i+2) % 3; s = math.sqrt(max(1+m[i][i]-m[j][j]-m[k][k], 1e-12))*2; q = [0, 0, 0, 0]; q[i], q[j], q[k], q[3] = s/4, (m[j][i]+m[i][j])/s, (m[k][i]+m[i][k])/s, (m[k][j]-m[j][k])/s
    n = math.sqrt(sum(x*x for x in q)); return [x/n for x in q]
if __name__ == '__main__':
    every = sorted(f[:-4] for f in FILES if '~' not in f and not f.endswith(('.Color.txt', '.Normal.txt', '.Rough.txt')) and not SKIP.search(f[:-4])); names = [n for n in sys.argv[1:] if n in every] or every
    store = os.path.join(ROOT, 'build', 'proxy.json'); done = json.load(open(store)) if os.path.exists(store) and len(names) < len(every) else {}
    with ProcessPoolExecutor(12) as ex:
        for name, box, rig, out in ex.map(make, names, chunksize=2): done[name] = {'box': box, 'rig': rig, 'parts': out}
    json.dump(done, open(store, 'w')); b = struct.pack('<H', len(done)); n = 0
    for name, d in sorted(done.items()):
        lo, hi = np.array(d['box'][0]), np.array(d['box'][1]); k = max(np.abs(np.r_[lo, hi]).max(), 1e-3)*1.4/32000; b += struct.pack('<B', len(name))+name.encode()+struct.pack('<BBf6f', len(d['parts']), 1 if d['rig'] else 0, k, *lo, *hi)
        for shape, at, M, s, c, bone in d['parts']: b += struct.pack('<BB3B3H3h4h', shape, bone, *c, *(min(65000, max(1, int(x/k))) for x in s), *(int(np.clip(x/k, -32700, 32700)) for x in at), *(int(round(x*32767)) for x in quat(M))); n += 1
    text = 'Z'+base64.b64encode(zstandard.ZstdCompressor(level=19).compress(b)).decode(); os.makedirs(os.path.join(ROOT, 'assets', 'proxy'), exist_ok=True)
    for i in range(0, len(text), 190000): open(os.path.join(ROOT, 'assets', 'proxy', 'Proxies'+(f'~{i//190000+1}' if i else '')+'.txt'), 'w').write(text[i:i+190000])
    print(len(done), 'models', n, 'parts', len(text), 'characters')

# The limestone coast of V4.1: cliffs, sea stacks, the arch and the hill that carries the town.
# One generator: a field of seeds, each seed one block of stone with its own height. Blocks share their walls, so only what can be
# seen is built; open edges are worn, split by beds and lean a little; turf hangs over the edges of the flat tops.
# Blender units = studs, front -Y, up +Z.
import math, os
import numpy as np
WEAR = float(os.environ.get('WEAR', 2.2))  # how far the weather has rounded and hollowed the blocks; 1 = fresh cut
import tk, realm
from tk import *
from sculpt import fbm, noise, smv, lerp, nrm
ALL = {}
FAR = ('CragFall', 'HillWest', 'HillEast', 'MassifA', 'MassifB', 'SeaRockA', 'SeaRockB', 'SeaArch', 'TreePink', 'TreeGreen', 'Bank1', 'Bank1b', 'Bank2', 'Bank2b', 'Hill1', 'Hill2', 'Shore1', 'Shore2', 'Land2')
LIME, LIMEL, LIMED, WARM, STAIN, WETC = '#F7E8CC', '#FFFAEC', '#BBA88F', '#EFCB9A', '#A9AE7E', '#8E9276'
TURF, TURFL, TURFD = '#78B649', '#B4DE63', '#457F3A'
PINK, PINKL, PINKD = '#FF9FAE', '#FFE2DD', '#EC7488'
def reg(name):
    def d(f): ALL[name] = lambda: f(name); return f
    return d
# -- blocks ----------------------------------------------------------------------------------------------------------------------------------
def clip(P, n, c, lab):  # convex outline [(x, y, name of the edge that starts here)] cut by n.p <= c
    out = []; m = len(P)
    for i in range(m):
        a, b = P[i], P[(i+1) % m]; da, db = a[0]*n[0]+a[1]*n[1]-c, b[0]*n[0]+b[1]*n[1]-c
        if da <= 0: out.append(a)
        if da < 0 < db or db < 0 < da: t = da/(da-db); out.append((a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t, lab if da < 0 else a[2]))
    return out
def cells(S, k=20, bound=None):  # each seed's own ground; every edge knows the neighbour behind it
    out = []
    for i, s in enumerate(S):
        d = np.linalg.norm(S-s, axis=1); o = np.argsort(d)[1:k+1]; R = d[o[:5]].mean()*0.72; P = [(s[0]-R, s[1]-R, -1), (s[0]+R, s[1]-R, -1), (s[0]+R, s[1]+R, -1), (s[0]-R, s[1]+R, -1)]
        for j in o: n = S[j]-s; P = clip(P, n, float((S[j]+s)/2 @ n), int(j))
        if bound:
            for nx, ny, c in ((-1, 0, -bound[0]), (1, 0, bound[1]), (0, -1, -bound[2]), (0, 1, bound[3])): P = clip(P, (nx, ny), c, -1)
        Q = [p for q, p in enumerate(P) if math.hypot(p[0]-P[q-1][0], p[1]-P[q-1][1]) > 0.02]; out.append(Q)
    return out
def seeds(x0, x1, y0, y1, d, seed, d1=None):  # big and small blocks mixed: discs of d..d1 studs that do not overlap
    r = rnd(seed); d1 = d1 or d*2.1; S = np.zeros((0, 2)); R = np.zeros(0)
    for t in range(int(26*(x1-x0)*(y1-y0)/(d*d))):
        q = np.array([r.uniform(x0, x1), r.uniform(y0, y1)]); w = d+(d1-d)*r.rand()**1.6*(1-min(1, t*1.2/(26*(x1-x0)*(y1-y0)/(d*d)))**0.5)
        if len(S) == 0 or (np.linalg.norm(S-q, axis=1) > (R+w)*0.5).all(): S = np.vstack([S, q]); R = np.append(R, w)
    return S
def limes(P, h, seed, foot):  # sunlit cream, long grey streaks, warm rust, green stains under the turf, a wet dark foot
    n = fbm(P*np.array([0.09, 0.09, 0.05])+seed*1.3, seed, 2); v = fbm(P*np.array([0.5, 0.5, 0.04])+seed*2.1, seed+1, 2); s = fbm(P*0.8, seed+2, 2)
    C = lerp(rgb(LIME), rgb(LIMEL), smv(0.45+1.1*n)); C = lerp(C, rgb(LIMED), 0.85*smv((v-0.03)/0.26)); C = lerp(C, rgb(WARM), 0.42*smv((-n-0.08)/0.3)); C = C*(1+0.08*s)[:, None]
    C = lerp(C, rgb(STAIN), 0.4*smv((P[:, 2]-h+2.6+3.4*v)/2.8)); return lerp(C, rgb(WETC), 0.75*smv((foot+1.2-P[:, 2]+0.8*s)/0.9)) if foot is not None else C
def crags(S, H, turf=None, seed=0, z0=-4.0, step=5.5, amp=1.0, bev=0.8, lean=0.045, beds=(), foot=0.0, wide=6.0, cs=None, tilt=0.16, jut=1.5, base=None, crack=0.62, bound=None, vault=None, wear=None):
    """H = height of each block (None: nothing there), turf = which tops carry grass, base = underside of blocks that span an opening.
    Returns (parts, cells)."""
    cs = cs or cells(S, bound=bound); wear = wear or WEAR; fresh = amp; bev, amp, tilt = bev*(1+0.9*(wear-1)), amp*wear, tilt*(1+0.5*(wear-1)); r = rnd(seed+3); turf = [False]*len(S) if turf is None else turf; hh = [z0 if h is None else h for h in H]; VV, F, HT, tone = [], [], [], []; b = 0; bb = [z0 if base is None or base[i] is None else base[i] for i in range(len(S))]
    if vault: bb = [z0 if base[i] is None else min(vault(q[0], q[1]) for q in cs[i]) if len(cs[i]) else base[i] for i in range(len(S))]  # the underside of a bridge follows one curve
    if tk.LOW: step, beds, wide = step*2.2, (), wide*2
    push = r.uniform(-1, 1, len(S))*jut
    for i, P in enumerate(cs):
        h = hh[i]; m = len(P); tint_ = 1+r.uniform(-0.07, 0.05); mood = (push[i]+r.uniform(-0.45, 0.45, 40))*fresh*(1+0.3*(wear-1)); tl = r.uniform(-tilt, tilt, 2); bv = bev*r.uniform(0.45, 1.7)
        if H[i] is None or h <= z0+0.4 or m < 3: continue
        Q = np.array([p[:2] for p in P]); low = np.array([hh[p[2]] if p[2] >= 0 else z0 for p in P]); und = np.array([bb[p[2]] if p[2] >= 0 and H[p[2]] is not None else z0 for p in P]); opened = low < h-0.5; und[opened] = z0; under_ = bb[i] > z0; gate = und > z0+0.3
        if not opened.any() and not under_ and not gate.any():
            if not turf[i]: VV += [(*q, h) for q in Q]; HT += [h+9]*m; F.append(tuple(range(b, b+m))); tone.append(1.06*tint_); b += m
            continue
        side = [1e9 if opened[a] or (P[a][2] >= 0 and push[P[a][2]] > push[i]+0.25) else min(low[a-1] if opened[a-1] else 1e9, low[(a+1) % m] if opened[(a+1) % m] else 1e9) for a in range(m)]  # a wall shared with a block that stands further back
        e = np.roll(Q, -1, 0)-Q; L = np.linalg.norm(e, axis=1); u = e/L[:, None]; n = np.stack([u[:, 1], -u[:, 0]], 1); pts, own, vis, cor, dn = [], [], [], [], []
        for a in range(m):
            b0, b1 = min(bv, L[a-1]*(0.34+0.08*(wear > 1))), min(bv, L[a]*(0.34+0.08*(wear > 1)))
            if tk.LOW: pts.append(Q[a]); own.append((a-1, a)); vis.append(low[a] if opened[a] else side[a]); cor.append(False); dn.append(und[a])
            else: pts += [Q[a]-u[a-1]*b0, Q[a]+u[a]*b1]; own += [(a-1, a)]*2; vis += [min(low[a-1], low[a]), low[a] if opened[a] else side[a]]; cor += [True, False]; dn += [max(und[a-1], und[a]), und[a]]
            k = int(L[a]//wide) if opened[a] else 0
            for q in range(1, k+1): pts.append(Q[a]+e[a]*(q/(k+1)+r.uniform(-0.08, 0.08))); own.append((a,)); vis.append(low[a]); cor.append(False); dn.append(und[a])
        pts = np.array(pts); K = len(pts); nn = np.array([sum((n[q]*opened[q] for q in set(o)), np.zeros(2)) for o in own]); ln = np.linalg.norm(nn, axis=1); nn = nn/np.maximum(ln, 1)[:, None]
        zlo = bb[i] if under_ else z0 if gate.any() else max(z0, min(vis)-1.6); top = h if turf[i] else h-min(bv, 0.9); lv = [(zlo, 0.0, 0)]; cuts = sorted(z+r.uniform(-0.8, 0.8) for z in beds if zlo+1.5 < z < top-2.2 and r.rand() < crack); z = zlo; bed = 0
        while True:
            z2 = min(z+step*r.uniform(0.75, 1.2), top)
            for c in [c for c in cuts if z < c <= z2]:
                if c-0.45 > lv[-1][0]+0.4: lv.append((c-0.42, 0.0, bed))
                lv.append((c, -0.75, bed)); bed += 1; lv.append((c+0.42, 0.0, bed))
            if z2 >= top-0.01: break
            if z2 > lv[-1][0]+1.2 and not any(abs(z2-c) < 1.6 for c in cuts): lv.append((z2, 0.0, bed))
            z = z2
        if top <= lv[-1][0]+0.3: lv.pop()
        lv.append((top, 0.0, bed)); rows = []
        for z, pin, k in lv:
            p = np.column_stack([pts, np.full(K, z)]); d = amp*1.5*fbm(p*np.array([0.13, 0.13, 0.09])+seed, seed+5, 2)+amp*0.5*noise(p*0.42, seed+6)+0.35*fresh*(wear-1)+lean*(h-z)+mood[k % 40]; d = np.maximum(d, -1.0*fresh)+pin; p[:, :2] += nn*d[:, None]  # blocks are hollow: they may bulge, never sink
            rows.append(p)
        if vault and under_:  # everything under the curve is lifted onto it
            vz = np.minimum(np.array([vault(*q) for q in pts])+0.5*noise(np.column_stack([pts, np.zeros(K)])*0.35, seed+8), top-1.2)
            for p in rows[:-1]: p[:, 2] = np.maximum(p[:, 2], vz)
        if vault and gate.any(): dn = [max(d, vault(*q)+2.5) if d > z0+0.3 else d for d, q in zip(dn, pts)]
        if not turf[i]:
            c0 = Q.mean(0); sl = (rows[-1][:, :2]-c0) @ tl; rows[-1][:, 2] = np.maximum(rows[-1][:, 2]+sl, lv[-2][0]+0.2); p = rows[-1].copy(); p[:, 2] += min(bv, 0.9)+0.25*noise(p*0.5, seed+7); p[:, :2] -= nn*min(bv, 0.9)+(p[:, :2]-c0)*0.06; rows.append(p); lv.append((h, 0.0, bed))
        VV += [q for p in rows for q in p]; HT += [h]*(K*len(rows)) if turf[i] else [h+6]*(K*len(rows))
        for k in range(len(rows)-1):
            t = tint_*(1+0.05*math.sin(lv[k][2]*5.1+i))*(0.72 if lv[k+1][1] < 0 else 0.86 if lv[k][1] < 0 else 1.0)*(1.1 if not turf[i] and k == len(rows)-2 else 1.0)
            for s in range(K):
                s2 = (s+1) % K
                if rows[k+1][s][2]-rows[k][s][2] < 0.06 and rows[k+1][s2][2]-rows[k][s2][2] < 0.06: continue
                if lv[k+1][0] > vis[s]-0.15 or lv[k][0] < dn[s]-0.1: F.append((b+k*K+s, b+k*K+s2, b+(k+1)*K+s2, b+(k+1)*K+s)); tone.append(t*(1.07 if cor[s] else 1.0))
        if not turf[i]: F.append(tuple(range(b+(len(rows)-1)*K, b+len(rows)*K))); tone.append(1.08*tint_)
        if under_: F.append(tuple(range(b, b+K))[::-1]); tone.append(0.7*tint_)
        b += K*len(rows)
    V_ = np.array(VV); used = np.unique(np.concatenate([list(f) for f in F])); new = np.full(len(V_), -1); new[used] = np.arange(len(used)); V_ = V_[used]; p = Part(V_, [tuple(int(new[x]) for x in f) for f in F], np.clip(limes(V_, np.array(HT)[used], seed, foot), 0, 1), angle=24); p.tone = np.array(tone); return [p], cs
def rims(cs, H, turf, tol=0.45):  # the open edges of the lawns as chains of points, outside to the right
    segs = {}
    for i, P in enumerate(cs):
        if not turf[i]: continue
        for a, p in enumerate(P):
            j = p[2]; hj = H[j] if j >= 0 and H[j] is not None else -99
            if hj < H[i]-tol: q = P[(a+1) % len(P)]; segs[(round(p[0], 1), round(p[1], 1), round(H[i], 1))] = (V(p[0], p[1], H[i]), V(q[0], q[1], H[i]))
    out = []
    while segs:
        k = next(iter(segs)); a, c = segs.pop(k); ch = [a, c]
        while True:
            k = (round(ch[-1][0], 1), round(ch[-1][1], 1), round(a[2], 1)); s = segs.pop(k, None) or next((segs.pop(q) for q in list(segs) if abs(q[0]-k[0]) < 0.16 and abs(q[1]-k[1]) < 0.16 and q[2] == k[2]), None)
            if s is None: break
            ch.append(s[1])
        while True:  # grow backwards as well
            s = next((q for q, w in segs.items() if np.linalg.norm(w[1]-ch[0]) < 0.16), None)
            if s is None: break
            ch.insert(0, segs.pop(s)[0])
        out.append(np.array(ch))
    return out
def even(ch, d):  # points at equal steps, corners rounded; (points, closed?)
    shut = np.linalg.norm(ch[0]-ch[-1]) < 0.3; q = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(ch, axis=0), axis=1))]); n = max(4, int(q[-1]/d)); t = np.linspace(0, q[-1], n+1); P = np.stack([np.interp(t, q, ch[:, k]) for k in range(3)], 1)
    if shut: P = P[:-1]
    for _ in range(3): M = (np.roll(P, 1, 0)+P*2+np.roll(P, -1, 0))/4; P = M if shut else np.concatenate([P[:1], M[1:-1], P[-1:]])
    return P, shut
def lawns(cs, H, turf, seed=0, drop=1.3, out=0.7, step=1.5, c=(TURFD, TURF, TURFL)):
    """Turf on the flat tops: a soft lip that hangs over every open edge and plates between. Returns (parts, lip points)."""
    ps, lip = [], []; step = step*(2.4 if tk.LOW else 1); cd, cm, cl = rgb(c[0]), rgb(c[1]), rgb(c[2]); VV, F, C = [], [], []; b = 0
    def green(P, k=0.0): n = fbm(P*np.array([0.12, 0.12, 0.02]), seed+4, 2); return lerp(cm, cl, np.clip(0.42+1.3*n+k, 0, 1))
    for i, P in enumerate(cs):
        if turf[i]: Q = np.array([(p[0], p[1], H[i]+0.06) for p in P]); VV += list(Q); C += list(green(Q)); F.append(tuple(range(b, b+len(Q)))); b += len(Q)
    if VV: ps.append(Part(VV, F, np.clip(C, 0, 1), angle=80))
    for ch in rims(cs, H, turf):
        P, shut = even(ch, step); n = len(P)
        if n < 3: continue
        t = (np.roll(P, -1, 0)-np.roll(P, 1, 0)) if shut else np.gradient(P, axis=0); t = t/np.maximum(np.linalg.norm(t, axis=1), 1e-6)[:, None]; o = np.stack([t[:, 1], -t[:, 0], 0*t[:, 0]], 1); q = noise(P*0.55, seed+8); w = noise(P*0.21, seed+9); dr = drop*(0.62+0.75*np.clip(q, -0.5, 1)+0.5*np.clip(w, -0.4, 1)); ins = 1.5; up = V(0, 0, 1)
        if shut: x, y = P[:, 0], P[:, 1]; A = 0.5*abs(np.dot(x, np.roll(y, -1))-np.dot(y, np.roll(x, -1))); ins = min(1.5, 0.75*2*A/max(step*n, 1))
        wob = (0.25*w)[:, None]*o; rows = [P+o*(out*0.35)-up*dr[:, None]+wob, P+o*out-up*(dr*0.45)[:, None]+wob, P+o*(out*0.95)+up*0.16+wob, P-o*0.35+up*0.5, P-o*ins+up*0.12]
        if tk.LOW: rows = [rows[0], rows[2], rows[4]]
        G = np.array(rows); m = len(rows); j = np.arange(n if shut else n-1); f = [(k*n+a, k*n+(a+1) % n, (k+1)*n+(a+1) % n, (k+1)*n+a) for k in range(m-1) for a in j]; W = G.reshape(-1, 3); k = np.repeat(np.linspace(0, 1, m), n)
        col = lerp(np.tile(cd, (len(W), 1)), green(W, 0.12), np.clip(k*2.2, 0, 1)); ps.append(Part(W, f, np.clip(col*(1+0.1*noise(W*1.1, seed+3))[:, None], 0, 1), angle=75)); lip += [(a, d) for a, d in zip(P, o)]
    return ps, lip
# -- what grows ------------------------------------------------------------------------------------------------------------------------------
def leaves(blobs, n, size, c, seed, kind='leaf', heart=0.42, up=0.45):  # soft heart in the crown's own colour, small leaves over it
    lo, hi = rgb(c[0]), rgb(c[1]); ps = realm.cluster(blobs, n, size, lerp(lo, hi, 0.18), hi, seed, kind, core=False, up=up); q = rnd(seed)
    for p in ps: p.thin = True
    for a, r in blobs: ps.append(puff(V(r)*1.72, grad(lo, lerp(lo, hi, heart), a[2]-r[2]*0.8, a[2]+r[2]*0.8), int(q.randint(1e6)), 1, a, 0.2))
    return ps
def shrub(at, r, seed, c=(TURFD, TURFL), n=40, kind='leaf', size=None):  # a dense round bush
    q = rnd(seed); a = q.uniform(0, TAU); d = V(math.cos(a), math.sin(a), 0); at = V(at)+V(0, 0, r*0.5); return leaves([(at, V(r, r, r*0.76)), (at+d*r*0.85-V(0, 0, r*0.16), V(r, r, r*0.8)*0.62)], n, size or max(0.55, r*0.46), c, seed, kind, 0.62)
def crownlet(at, h, r, seed, c=(PINKD, PINKL), kind='petal', n=200, lean=0.12, trunk='#7A5560', size=None):  # small tree for tops seen from afar: bent trunk, a crown of clouds
    q = rnd(seed); a = q.uniform(0, TAU); d = V(math.cos(a), math.sin(a), 0); at = V(at); m = at+d*r*0.3+V(0, 0, h*0.55); e = at+d*r*lean+V(0, 0, h); s = V(-d[1], d[0], 0); up = V(0, 0, 1)
    B = [(e+up*r*0.34, V(r*0.72, r*0.72, r*0.42)), (m+s*r*0.7+up*(h*0.3), V(r*0.5, r*0.5, r*0.31)), (m-s*r*0.72+up*(h*0.38), V(r*0.46, r*0.46, r*0.3)), (e+d*r*0.62+up*r*0.05, V(r*0.44, r*0.44, r*0.28)), (e-d*r*0.6+up*r*0.12, V(r*0.42, r*0.42, r*0.27))]
    return [realm.bark([at-up*0.8, at+d*r*0.16+up*h*0.25, m, e], [r*0.12, r*0.09, r*0.07, r*0.05], trunk, 6, 8, 1.5, '#B08A90')]+small(realm.bark([m-up*h*0.1, m+s*r*0.35+up*h*0.1, B[1][0]], [r*0.06, r*0.05, r*0.03], trunk, 5, 5), realm.bark([m, m-s*r*0.35+up*h*0.16, B[2][0]], [r*0.06, r*0.05, r*0.03], trunk, 5, 5))+leaves(B, n, size or r*0.15, c, seed, kind, 0.5)
def boulders(spots, seed, c=(LIME, LIMEL), foot=0.0):  # rounded blocks in the surf: (x, y, z, size)
    q = rnd(seed); return [realm.crag((s*1.35, s*1.1, s*0.95), (x, y, z), seed+i, mix(c[0], LIMED, 0.25), c[1], 1 if s < 4 else 2, 11, (q.uniform(-0.2, 0.2), q.uniform(-0.2, 0.2), q.uniform(0, 6)), True) for i, (x, y, z, s) in enumerate(spots)]
def dress(lip, seed, k=0.12, r=(0.9, 2.0), n=30):  # bushes along the lips
    q = rnd(seed); out = []
    for a, o in lip:
        if q.rand() < k*(2.0 if tk.LOW else 1.0): s = q.uniform(*r); out += shrub(a-o*s*q.uniform(0.0, 0.9)+V(0, 0, -0.2), s, int(q.randint(1e6)), n=n)
    return out
def done(name, *parts, floor=None, reach=16, dark=0.42, view=()):
    m = T(name, *parts, floor=floor, reach=reach, dark=dark, rays=20); m.view = list(view); return m
# -- pieces --------------------------------------------------------------------------------------------------------------------------------------
@reg('SeaRockA')
def searock_a(n):  # a broad stack with a grove on top, a lower shoulder and boulders in the surf
    S = seeds(-36, 36, -32, 32, 5.2, 4); H, G = [], []; r = rnd(8)
    for x, y in S:
        w = 2.6*math.sin(math.atan2(y, x)*3+1)+1.5*math.sin(math.atan2(y, x)*5); d = math.hypot(x/1.2, y)+w; e = math.hypot((x+18)/0.9, y+5); k = math.hypot((x-19), (y+9)/0.9)
        h = 35 if d < 11 else 27.5 if d < 17 else 15.5 if e < 9.5 else 8.5 if k < 7.5 else r.uniform(17, 24) if d < 19.5 and r.rand() < 0.5 else r.uniform(3, 11) if d < 22 and r.rand() < 0.75 else None
        H.append(h); G.append(h in (35, 27.5, 15.5, 8.5))
    rock_, cs = crags(S, H, G, 3, -5, beds=(5, 11.5, 18.5, 24, 30.5)); g, lip = lawns(cs, H, G, 3)
    tr = crownlet((1, 2, 35), 8.5, 8, 5)+crownlet((-18, -5, 15.5), 6, 5.4, 9)+crownlet((-9, 7, 27.5), 5, 5, 17, (TURFD, TURFL), 'leaf')+shrub((7, 3, 35), 2.6, 11)+shrub((-6, -5, 35), 2.2, 12)+shrub((13, -3, 27.5), 2.4, 13)+shrub((20, -10, 8.5), 2.2, 14)
    b = [(math.cos(a)*q, math.sin(a)*q*0.92, 0.1, s) for a, q, s in ((-1.3, 25, 5.5), (-1.0, 29, 3.4), (-1.75, 24, 4.2), (-2.2, 28, 6), (-0.35, 29, 4.5), (0.5, 26, 5), (1.6, 25, 5), (2.5, 28, 4.4), (-1.52, 30, 2.4), (-2.45, 32, 3))]
    return done(n, rock_, g, dress(lip, 5, 0.16), tr, boulders(b, 40), floor=-0.5, view=[((0, 0, 18), 34, 20, 8)])
@reg('SeaRockB')
def searock_b(n):  # two slim towers that lean together, a natural stair between them
    S = seeds(-30, 30, -24, 24, 4.6, 14); H, G = [], []; r = rnd(18)
    for x, y in S:
        a, b, c = math.hypot(x+10, (y-2)/1.1), math.hypot((x-12)/0.95, y+3), math.hypot((x-1)/1.3, y+8); h = 46 if a < 8 else 31 if b < 7.6 else 38 if a < 10.6 and y > -4 else 14 if c < 7 else 21 if b < 10.4 and x > 13 else r.uniform(3, 9) if min(a-3, b-2, c) < 10.6 and r.rand() < 0.7 else None
        H.append(h); G.append(h in (46, 31, 14, 21, 38))
    k, cs = crags(S, H, G, 13, -5, beds=(6, 12, 19, 26.5, 34, 40), lean=0.06); g, lip = lawns(cs, H, G, 13)
    tr = crownlet((-10, 3, 46), 7.5, 6.6, 25)+crownlet((12, -2, 31), 6, 5.6, 27)+shrub((-14, -1, 46), 2, 21)+shrub((2, -9, 14), 2.6, 22)+shrub((17, -4, 21), 1.8, 23)
    b = [(-22, -8, 0, 5), (-17, -14, 0.2, 3.4), (22, -9, 0, 4.6), (5, -19, 0, 4), (9, -17, 0, 2.6), (-6, 17, 0, 5), (24, 5, 0, 5)]
    return done(n, k, g, dress(lip, 15, 0.17), tr, boulders(b, 60), floor=-0.5, view=[((0, 0, 24), 36, 15, 6)])
@reg('SeaArch')
def seaarch(n):  # the gate of the bay: a wall of limestone with a hole worn through it, water runs under
    S = seeds(-58, 58, -17, 17, 4.6, 24, 9.5); H, G, B = [], [], []; r = rnd(28); X, W, Z = 7.0, 13.5, 25.0  # opening: middle, half width, height
    for x, y in S:
        wob = 1.6*math.sin(x*0.21)+1.1*math.sin(x*0.47+2); d = abs(y)-wob*0.6; u = (x-X)/W; hole = abs(u) < 1.0; b = None
        top = 57 if -50 < x < -22 else 44 if x < -8 else 36 if x < 24 else 41 if x < 40 else 24
        h = top if d < 9.5-0.05*abs(x+10) and -53 < x < 50 else None
        if hole:
            if h is not None: b = max(Z*math.sqrt(max(0, 1-u*u)), 1.0); h = 36
        elif h is None and d < 15 and r.rand() < 0.62 and -57 < x < 55: h = r.uniform(0.25, 0.62)*top if d < 12.5 else r.uniform(2, 8)
        H.append(h); G.append(h in (57, 44, 36, 41, 24)); B.append(b)
    k, cs = crags(S, H, G, 23, -5, beds=(7, 14, 21, 29, 37, 45, 52), base=B, lean=0.05, jut=1.3, vault=lambda x, y: max(Z*math.sqrt(max(0, 1-((x-X)/W)**2)), 1.0)); g, lip = lawns(cs, H, G, 23)
    tr = crownlet((-34, 0, 57), 9, 8.6, 35)+crownlet((-16, 1, 44), 6.5, 6, 36, (TURFD, TURFL), 'leaf')+crownlet((31, 1, 41), 7.5, 7, 37)+crownlet((10, -1, 36), 4.6, 4.6, 38, (TURFD, TURFL), 'leaf')+shrub((-43, -3, 57), 2.6, 31)+shrub((-25, -5, 57), 2.4, 32)+shrub((18, -4, 36), 2, 33)+shrub((44, -1, 24), 2.6, 34)
    b = [(-48, -15, 0, 5), (-30, -16, 0, 6), (-18, -15, 0, 4), (24, -14, 0, 5), (38, -15, 0, 6), (52, -8, 0, 5), (-9.5, -8, 0, 4), (23.5, 6, 0, 4)]
    return done(n, k, g, dress(lip, 25, 0.15), tr, boulders(b, 80), floor=-0.5, view=[((0, 0, 26), 52, 14, 7), ((4, 0, 18), 36, 180, 4), ((4, 0, 18), 30, 0, 2)])
def massif(n, seed, plan, r_=(9, 24), beds=(16, 31, 46, 60, 75, 90)):  # far mountains in the same stone, big blocks, forests as clouds of green
    S = seeds(-88, 88, -70, 70, r_[0], seed, r_[1]); H, G = [], []; r = rnd(seed+4)
    for x, y in S:
        h = None
        for (cx, cy, rx, ry, top) in plan:
            q = math.hypot((x-cx)/rx, (y-cy)/ry)+0.09*math.sin(math.atan2(y-cy, x-cx)*4+cx)
            if q < 1: h = max(h or 0, top)
            elif q < 1.24 and r.rand() < 0.6: h = max(h or 0, top*r.uniform(0.35, 0.75))
        H.append(h); G.append(h is not None and (h in [p[4] for p in plan] or r.rand() < 0.55))
    k, cs = crags(S, H, G, seed, -2, 13, 2.2, 2.0, 0.07, beds, 0, 16, tilt=0.12, jut=3.2); g, lip = lawns(cs, H, G, seed, 4.2, 2.0, 4.2); q = rnd(seed+9); t = []
    for a, o in lip:
        if q.rand() < (0.26 if tk.LOW else 0.2): z = q.uniform(5, 9.5); t += leaves([(a-o*z*q.uniform(0.3, 1.8)+V(0, 0, z*0.42), V(z, z, z*0.7))], 14, z*0.36, (PINKD, PINKL) if q.rand() < 0.22 else (TURFD, TURFL), int(q.randint(1e6)), 'leaf', 0.6)
    return done(n, k, g, t, floor=-1, reach=40, view=[((0, 0, 48), 96, 20, 7)])
@reg('MassifA')
def massif_a(n): return massif(n, 31, [(-8, 6, 34, 28, 104), (22, -4, 40, 30, 78), (-40, -8, 34, 30, 60), (44, 10, 32, 30, 48), (-6, -30, 44, 22, 34)])
@reg('MassifB')
def massif_b(n): return massif(n, 47, [(16, 8, 30, 26, 92), (-18, 4, 36, 30, 66), (44, -6, 34, 28, 52), (-50, -4, 28, 28, 40), (4, -28, 52, 20, 26)])
def shelf(x, y, a, b, w=0): return a+b*math.sin(x*0.071+w)+0.5*b*math.sin(x*0.19+1+w)
@reg('CragFall')
def cragfall(n):  # the tower behind the town: a stream drops from a cleft into the pool; ledges climb to it from both sides
    S = seeds(-44, 44, -40, 4, 6.0, 51, 12); S = np.array([q for q in S if abs(q[0]) > 15 or q[1] > -20]+[(s*x, y) for s in (1, -1) for x, y in ((3.2, -37.2), (3.4, -30.4), (3.2, -23.6), (10.6, -36.6), (10.2, -29.8), (10.8, -23))]); H, G = [], []; r = rnd(52)
    for x, y in S:
        a = abs(x+1.2*math.sin(y*0.3)); s = 1 if x > 0 else -1; q = y+40+1.6*math.sin(x*0.33); h = None  # q = depth behind the pool's edge
        if abs(x) < 7 and y < -22: h = 87.6 if y > -34 else None
        elif a < 15: h = (36 if s < 0 else 58) if y < -34 else (72 if s < 0 else 92) if y < -27 else 101 if s < 0 else 92
        elif a < 24: h = 27 if q < 5 else 45 if q < 11 and s > 0 else 66 if q < 15 else 110 if s < 0 else 82
        elif a < 33: h = 38 if q < 8 else 58 if q < 18 else 74 if s < 0 else 66
        elif a < 41: h = 30 if q < 12 else 46
        else: h = r.uniform(18, 30) if r.rand() < 0.6 else None
        g = h is not None and a > 7.2
        if g and r.rand() < 0.14: h, g = h-r.uniform(3, 9), False
        H.append(h); G.append(g)
    k, cs = crags(S, H, G, 53, 9, 8, 1.2, 1.0, 0.03, (17, 24, 31, 39, 48, 56, 63, 71, 79, 87, 95, 103), None, 8.5, tilt=0.12, jut=1.6, crack=0.5, wear=1.35, bound=(-46, 46, -40.5, 6)); g, lip = lawns(cs, H, G, 53, 1.8, 0.9, 1.8)
    lipstone = [realm.block((9.6, 8, 2.4), (0, -31.2, 86.9), (0.05, 0, 0.02), 7, LIME, LIMEL, 0.5, 0.3), realm.block((26, 21, 58), (0, -20.5, 40), (0, 0, 0), 9, LIMED, LIME, 0.5, 0.3)]  # the core closes the view through the joints
    return done(n, k, lipstone, g, dress(lip, 55, 0.07, (1.4, 2.8), 24), ivy(lip, 56, 0.035, (3, 8)), floor=None, reach=20, view=[((0, -20, 60), 56, 0, 6)])
LEVELS = (27.0, 43.0, 60.0)  # lawns of the hill town
def hill(n, side):  # three terraces of limestone beside the fall; local x = -(game x - 88 side), y = game z - 246
    S = seeds(-56, 56, -48, 46, 9.4, 70+side, 20); H, G = [], []; r = rnd(72+side); ph = 1.7*side
    for x, y in S:
        X = abs(88*side-x); z = y+246; f1, f2, f3 = 201.5+shelf(X, 0, 0, 1.6, ph), 226+shelf(X, 0, 0, 2.2, ph+1), 249+shelf(X, 0, 0, 2.2, ph+2); h = None
        if z > 272 and 52 < X < 112+4*side: h = 96 if abs(X-(80+5*side)) < 13 else 78
        elif z > f3 and X < 112+3*side+0.2*(z-250): h = LEVELS[2]
        elif z > f2 and X < 126+4*side: h = LEVELS[1]
        elif z > f1 and X < 135+3*math.sin(z*0.2): h = LEVELS[0]
        elif z > f1-5 and X < 139: h = r.uniform(10, 18) if r.rand() < 0.5 else None
        elif z > f1+4 and X < 142: h = r.uniform(12, 20)
        H.append(h); G.append(h in LEVELS or h in (96, 78))
    k, cs = crags(S, H, G, 73+side, 4, 9, 1.1, 0.9, 0.05, (12, 19.5, 35, 51, 69, 87), None, 10, tilt=0.14, jut=1.7, crack=0.5); g, lip = lawns(cs, H, G, 73+side, 1.5, 0.8); q = rnd(75+side)
    bush_ = [w for a, o in lip if q.rand() < (0.16 if tk.LOW else 0.08) for s_ in [q.uniform(1.2, 2.3)] for w in shrub(a-o*s_*0.7, s_, int(q.randint(1e6)), n=24)]
    return done(n, k, g, bush_, floor=5, reach=20, view=[((0, 0, 48), 78, 0, 8)])
reg('HillEast')(lambda n: hill(n, 1)); reg('HillWest')(lambda n: hill(n, -1))
@reg('TreePink')
def tree_pink(n): return done(n, crownlet((0, 0, 0), 9, 7.6, 5, n=300), floor=0, reach=6)  # cherry of the cliffs, k = 1 is 15 studs tall
@reg('TreeGreen')
def tree_green(n): return done(n, crownlet((0, 0, 0), 8.5, 7.6, 8, (TURFD, TURFL), 'leaf', 280, trunk='#7A5A44'), floor=0, reach=6)
# -- the shores of the first two biomes ----------------------------------------------------------------------------------------------------------
# A shore piece is 64 x 72: river edge at x = 0, land toward -X. Every block is a stone of its own, so neighbours need no seam: they overlap a little.
SAND, SANDL, SANDW = '#E8D5A8', '#F8EBCB', '#B79C6E'
def beach(pts, seed, ny=37, y=37.0):
    def paint(x, yy, z, N, ao):
        P = np.stack([x, yy, z*2], -1); n = fbm(P*0.22, seed, 2); c = lerp(rgb(SAND), rgb(SANDL), smv(0.5+1.2*n)); return lerp(c, rgb(SANDW), 0.8*smv((0.55+0.4*n-z)/0.5))
    return realm.surf(pts, [4, 4, 4, 3, 2][:len(pts(0))-1], paint, lambda x, yy, z: 0.22*fbm(np.stack([x, yy, z], -1)*0.35, seed+1, 2), ny, -y, y, 70)
def ivy(lip, seed, k=0.08, h=(2.2, 5.0), c=(TURFD, TURFL)):  # green curtains under the lips
    q = rnd(seed); out = []
    for a, o in lip:
        if q.rand() < k: l = q.uniform(*h); out += realm.cluster([(V(a)+V(o)*0.55-V(0, 0, l*0.5), (0.85+0.5*abs(o[1]), 0.85+0.5*abs(o[0]), l*0.55))], int(9*l), 0.8, c[0], c[1], int(q.randint(1e6)), 'leaf', core=False, up=0.2, droop=0.8)
    for p in out: p.thin = True
    return out
def shore1(v):
    sd = 110+(v == 'b'); r = rnd(sd); cove = lambda y: 5.5+2.6*math.sin(y*0.11+(0 if v == 'a' else 2.2))+1.4*math.sin(y*0.27+sd)
    S = seeds(-61, -3, -37, 37, 6.4, sd, 13); H, G = [], []; hd = (-14, 9) if v == 'a' else (-13, -15)
    for x, y in S:
        i = -x; c = cove(y); e = math.hypot((x-hd[0])/1.0, (y-hd[1])/1.15)
        h = 11.2 if e < 5.6 and i < 21 else 7.4 if i > 15.5 or (i > c+9) else 4.9 if i > c+4.2 else r.uniform(1.5, 3.4) if i > c and r.rand() < 0.72 else None
        if i > 53: h = 3.4
        H.append(h); G.append(h in (11.2, 7.4, 4.9, 3.4) or (h or 0) > 2.7)
    return S, H, G, sd, r, cove
def shore2(v):
    sd = 120+(v == 'b'); r = rnd(sd); cove = lambda y: 1.2+2.4*math.sin(y*0.13+(0.6 if v == 'a' else 3.0))+1.2*math.sin(y*0.31+sd)
    S = seeds(-61, 3, -37, 37, 6.0, sd, 13.5); H, G = [], []; T_ = ((-24, 17, 8), (-19, -24, 6.5)) if v == 'a' else ((-22, -6, 8.5), (-27, 27, 7))
    for x, y in S:
        i = -x; c = cove(y); hi = min(math.hypot(x-a, (y-b)/1.2)/w for a, b, w in T_)
        h = 27 if hi < 1 else 17.5 if i > c+10.5 else 9.4 if i > c+5.0 else r.uniform(2.2, 7) if i > c else r.uniform(0.8, 2.4) if i > c-4 and r.rand() < 0.5 else None
        if h == 9.4 and r.rand() < 0.22: h = r.uniform(11, 15)
        if i > 53: h = 8
        H.append(h); G.append(h in (27, 17.5, 9.4, 8) or (h or 0) > 11)
    return S, H, G, sd, r, cove
def ground(z, v):  # rock and lawns of a shore, before anything grows on it
    S, H, G, sd, r, cove = (shore1 if z == 1 else shore2)(v)
    k, cs = crags(S, H, G, sd, -4, 5.5 if z == 1 else 6.5, 0.8 if z == 1 else 1.0, 0.8, 0.05, (3.4, 6.2, 9.5) if z == 1 else (4.6, 9, 13.4, 17.8, 22), 0.0, 7.5, tilt=0.13, jut=1.0 if z == 1 else 1.7, crack=0.5, bound=(-61, 9, -37, 37))
    g, lip = lawns(cs, H, G, sd, 1.0 if z == 1 else 1.5, 0.65 if z == 1 else 0.8, 1.9); base = []
    if z == 1: base = [beach(lambda y: [(-7, -4.4), (-1.5+0.5*(cove(y)-5.5), -0.3), (3.5+0.6*(cove(y)-5.5), 1.0), (10+0.4*(cove(y)-5.5), 1.9), (16, 2.2)], sd)]
    return base+k, g, lip, sd, r, cove, S, H
class Rough:  # what realm.heights() needs to read the ground of a shore
    def __init__(s, z, v):
        k, g, *_ = ground(z, v); VV, F = [], []
        for p in k+g: b = len(VV); VV += [tuple(q) for q in p.V]; F += [tuple(i+b for i in f) for f in p.F]
        s.parts = [Part(VV, F, np.ones((len(VV), 3)))]
_bank = realm.bank
realm.bank = lambda z, v: Rough(z, v) if z in (1, 2) else _bank(z, v)
def bank1(n, v):
    k, g, lip, sd, r, cove, S, H = ground(1, v); L = realm.Land(*k, *g); X = dress(lip, sd, 0.1, (0.9, 1.7), 26)+ivy(lip, sd+1, 0.05, (1.6, 3.0))
    sp = lambda s, m, a, b, gap: [(x, y) for x, y in realm.scatter(sd+s, m, a, b, gap)]
    X += [realm.tufts(L, sp(3, 34, 12, 44, 2.6), 8, 1.5, '#5E9A40', '#C6E57A', sd, 0.5, 0.1, 0.8), realm.tufts(None, [(x, y) for x, y in sp(4, 9, -2.6, 0.6, 3)], 10, 4.4, '#5f7a38', '#b9c765', sd, 0.3, 0.12, 1.1)]
    for x, y in sp(5, 22, 12, 40, 2.4): q = L.at(x, y, 0.55+0.5*r.rand()); X.append(ball(q, (0.3, 0.3, 0.18), ('#FFFFFF', '#F7A9C6', '#FFD75E')[int(r.randint(3))], None, 5, 3))
    b = [(-(cove(y)+r.uniform(-6.5, 2.5)), y, r.uniform(-0.1, 0.5), r.uniform(1.2, 3.6)) for y in np.linspace(-33, 33, 11)+r.uniform(-2, 2, 11)]
    return done(n, k, g, X, boulders(b, sd*7), floor=-1.5, reach=8, view=[((-20, 0, 5), 34, 62, 18)])
def bank2(n, v):
    k, g, lip, sd, r, cove, S, H = ground(2, v); L = realm.Land(*k, *g); X = dress(lip, sd, 0.11, (1.0, 2.0), 26)+ivy(lip, sd+1, 0.09)
    X.append(realm.tufts(L, realm.scatter(sd+3, 26, 8, 40, 2.8), 7, 1.4, '#5E9A40', '#C6E57A', sd, 0.5, 0.1, 0.8))
    for i, (x, y, h_, rr) in enumerate(((8.5, -14, 8, 5.2), (9.5, 9, 7, 4.6), (24, 17, 9, 6.4)) if v == 'a' else ((9, 17, 8, 5), (8.5, -25, 7, 4.8), (22, -6, 9, 6.6))): X += crownlet(L.at(x, y, 0), h_, rr, sd+i, lean=0.2, n=170)
    for x, y in realm.scatter(sd+7, 40, -3.4, 14, 1.2): q = L.at(x, y, 0.08); X.append(ball((q[0], q[1], max(q[2], 0.1)), (0.3, 0.22, 0.06), mix('#FF9CC4', '#FFFFFF', 0.7*r.rand()), None, 5, 3))
    b = [(-(cove(y)+r.uniform(-7, -1)), y, r.uniform(-0.2, 0.3), r.uniform(1.6, 4.4)) for y in np.linspace(-32, 32, 8)+r.uniform(-3, 3, 8)]
    return done(n, k, g, X, boulders(b, sd*7), floor=-1.5, reach=12, view=[((-16, 0, 10), 36, 62, 16)])
for _z, _f in ((1, bank1), (2, bank2)):
    for _v in 'ab': reg(f'Bank{_z}'+('b' if _v == 'b' else ''))(lambda n, f=_f, v=_v: f(n, v))
def hills(n, seed, plan, pink, size=(-60, 60, -50, 50), r_=(8, 20), beds=(12, 23, 34, 45)):
    S = seeds(*size, r_[0], seed, r_[1]); H, G = [], []; r = rnd(seed+4)
    for x, y in S:
        h = None
        for (cx, cy, rx, ry, top) in plan:
            q = math.hypot((x-cx)/rx, (y-cy)/ry)+0.1*math.sin(math.atan2(y-cy, x-cx)*4+cx)
            if q < 1: h = max(h or 0, top)
            elif q < 1.22 and r.rand() < 0.55: h = max(h or 0, top*r.uniform(0.35, 0.7))
        H.append(h); G.append(h is not None and (h in [p[4] for p in plan] or r.rand() < 0.6))
    k, cs = crags(S, H, G, seed, -3, 10, 1.7, 1.6, 0.06, beds, None, 13, tilt=0.12, jut=2.4, crack=0.5); g, lip = lawns(cs, H, G, seed, 3.0, 1.5, 3.4); q = rnd(seed+9); t = []
    for a, o in lip:
        if q.rand() < 0.2: z = q.uniform(3.4, 6.6); t += leaves([(a-o*z*q.uniform(0.3, 1.8)+V(0, 0, z*0.42), V(z, z, z*0.72))], 14, z*0.36, (PINKD, PINKL) if q.rand() < pink else (TURFD, TURFL), int(q.randint(1e6)), 'leaf', 0.6)
    return done(n, k, g, t, floor=-1, reach=26, view=[((0, 0, 22), 62, 20, 8)])
@reg('Hill1')
def hill1(n): return hills(n, 131, [(-4, 0, 26, 24, 44), (22, 8, 26, 24, 31), (-30, -8, 24, 24, 24), (6, -26, 40, 18, 15)], 0.12)
@reg('Hill2')
def hill2(n): return hills(n, 137, [(4, 2, 24, 22, 60), (-20, -4, 26, 24, 43), (30, -6, 24, 24, 31), (-4, -26, 42, 18, 19)], 0.62)
@reg('Rock1')
def rock1(n): S = np.array([(0, 0), (3.6, 1.6), (-3.4, 0.8), (0.6, -3.6), (-1.2, 3.6)]); k, cs = crags(S, [6.4, 3.8, 2.6, 4.6, 1.8], [True, True, False, False, False], 141, -3, 4, 0.6, 0.7, 0.08, (3.0,), 0, 5); g, lip = lawns(cs, [6.4, 3.8, 2.6, 4.6, 1.8], [True, True, False, False, False], 141, 0.8, 0.5); return done(n, k, g, shrub((-0.6, 0.6, 6.4), 1.1, 5), floor=-1, reach=6)
@reg('Rock2')
def rock2(n): S = np.array([(0, 0), (3.4, 2.0), (-3.6, 1.2), (1.2, -3.6), (-1.6, -3.0)]); H = [8.8, 5.2, 3.4, 2.4, 4.0]; G = [True, True, False, False, False]; k, cs = crags(S, H, G, 143, -3, 4, 0.7, 0.7, 0.08, (3.2, 6.2), 0, 5); g, lip = lawns(cs, H, G, 143, 0.9, 0.5); return done(n, k, g, crownlet((0, 0, 8.8), 4.4, 3.2, 6, n=110), floor=-1, reach=6)
def islet(n, seed, plan, extra, R=8.2):
    S = seeds(-R-1, R+1, -R-1, R+1, 3.6, seed, 7); H, G = [], []; r = rnd(seed)
    for x, y in S: d = math.hypot(x, y*1.05)+0.8*math.sin(math.atan2(y, x)*3); h = next((t for q, t in plan if d < q), None); h = r.uniform(0.7, 1.9) if h is None and d < R and r.rand() < 0.62 else h; H.append(h); G.append(h in [t for q, t in plan])
    k, cs = crags(S, H, G, seed, -3.5, 4, 0.7, 0.7, 0.08, (3, 6), 0, 6); g, lip = lawns(cs, H, G, seed, 0.8, 0.5, 1.3); return done(n, k, g, dress(lip, seed, 0.14, (0.8, 1.4), 24), extra(r), floor=-1, reach=8)
@reg('Shore1')
def isle1(n): return islet(n, 151, [(4.6, 3.0), (6.6, 1.7)], lambda r: crownlet((0.6, 0.4, 3.0), 6.4, 4.6, 7, (TURFD, TURFL), 'leaf', 170, trunk='#7A5A44')+[q for a in (0.4, 1.1, 2.5, 3.6, 4.4) for q in realm.cattail(V(math.cos(a)*7.4, math.sin(a)*7.4, -0.6), r.uniform(4, 6), (r.uniform(-0.5, 0.5), r.uniform(-0.5, 0.5)))]+[w for i, a in enumerate((0.9, 2.0, 3.1, 5.2, 5.8)) for w in realm.pad(math.cos(a)*r.uniform(8.6, 11), math.sin(a)*r.uniform(8.6, 11), r.uniform(1.0, 1.7), i, flower='#FFD2DC' if i % 2 == 0 else None)])
@reg('Shore2')
def isle2(n): return islet(n, 157, [(3.2, 11.5), (5.0, 6.4), (6.6, 2.8)], lambda r: crownlet((0.2, 0, 11.5), 6, 4.8, 9, n=170)+crownlet((3.6, 2.4, 6.4), 3.6, 2.8, 11, n=70))
@reg('Land2')
def gate2(n):  # the way into the Blossoming Orchard: two towers joined by a bridge of living rock, a fall on each side
    S = seeds(-66, 66, -17, 17, 6.2, 164, 12); H, G, B = [], [], []; r = rnd(165)
    for x, y in S:
        X = abs(x); s = 1 if x > 0 else -1; w = 1.5*math.sin(x*0.23+1); b = None; h = None; top = 58 if s > 0 else 66
        if X < 25.5:
            if -14+w < y < 6.5+w: b = 25+19*math.sqrt(max(0, 1-(X/26.5)**2)); h = 52 if X > 9 else 54.5
        elif X < 34.5:
            if y >= -1.5: b, h = (33.5, top-12) if y < 6.5 else (None, None)  # the fall comes out from under this roof
            else: h = top-12 if y > -13 else r.uniform(18, 30)
        elif X < 62-3*math.sin(y*0.3): h = top if y < 7 and X < 50 else top-16 if y < 10 and X < 57 else 30 if y < 13 else r.uniform(6, 18)
        elif X < 66: h = r.uniform(3, 14) if r.rand() < 0.7 else None
        if h is None and 24 < X < 35 and y > 5 and r.rand() < 0.4: h = r.uniform(0.6, 1.8)
        H.append(h); G.append(h in (52, 54.5, 58, 66, 46, 42, 50, 54, 30)); B.append(b)
    k, cs = crags(S, H, G, 163, -5, 8, 1.4, 1.0, 0.05, (8, 16, 25, 33, 42, 50, 59), 0.0, 8, base=B, tilt=0.12, jut=1.8, crack=0.5, vault=lambda x, y: 25+19*math.sqrt(1-(x/26.5)**2) if abs(x) < 25 else 33.5); g, lip = lawns(cs, H, G, 163, 2.0, 1.0, 1.8)
    tr = [w for i, (x, y, z, h_, rr) in enumerate(((42, -3, 58, 11, 10), (-44, -2, 66, 12, 10.5), (12, -3, 52, 8, 7), (-13, -4, 52, 7, 6.4), (-54, 4, 50, 9, 7.6), (54, 4, 42, 8, 7), (44, 11, 30, 7, 5.6), (-46, 11, 30, 7.5, 6))) for w in crownlet((x, y, z), h_, rr, 170+i, lean=0.2, n=110)]
    bo = [(s*x, y, 0, z) for s in (1, -1) for x, y, z in ((26.5, 6, 3.4), (33, 7.5, 4.6), (39, 15, 5), (50, 16, 6), (24, 1, 2.6))]
    return done(n, k, g, dress(lip, 167, 0.08, (1.3, 2.6), 26), ivy(lip, 168, 0.05, (3, 7)), tr, boulders(bo, 169), floor=-1, reach=18, view=[((0, 0, 30), 64, 0, 4), ((0, 0, 30), 64, 180, 4)])

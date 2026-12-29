# Motion for long bodies. A clip describes the animal's centre line (a path it follows, or headings along the body) and a few
# gestures; joints are solved from that line, then every soft part (whiskers, frills, blades, wing tips, tail fan) is simulated
# at 120 Hz against the finished motion, so overlap comes from the real movement of its root and not from a shared sine.
import math, numpy as np
from mathutils import Quaternion, Matrix
from kit import V, norm
from moves import ease, bump, lin, flop, TAU
def rot(axis, deg):
    a = norm(axis); t = math.radians(deg); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); return np.eye(3)+math.sin(t)*K+(1-math.cos(t))*K@K
def between(a, b, most=180):
    a, b = norm(a), norm(b); c = np.cross(a, b); s = np.linalg.norm(c); d = float(a@b)
    return np.eye(3) if s < 1e-7 else rot(c, min(most, math.degrees(math.atan2(s, d))))
def frame3(d, up): d = norm(d); u = norm(up-(up@d)*d); return np.stack([np.cross(d, u), d, u], 1)
def turnmix(A, B, k): return np.array(Matrix(A).to_quaternion().slerp(Matrix(B).to_quaternion(), k).to_matrix())
class Line:  # smooth curve through points, measured by length
    def __init__(s, pts, n=600):
        P = np.array(pts, float); k = len(P); Q = np.vstack([2*P[0]-P[1], P, 2*P[-1]-P[-2]]); t = np.linspace(0, k-1-1e-9, n); i = t.astype(int); f = (t-i)[:, None]; a, b, c, d = Q[i], Q[i+1], Q[i+2], Q[i+3]
        s.P = 0.5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f**2+(3*b-a-3*c+d)*f**3); s.L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(s.P, axis=0), axis=1))]; s.len = s.L[-1]
    def at(s, x):  # runs straight on past either end
        x = np.asarray(x, float); r = np.stack([np.interp(x, s.L, s.P[:, j]) for j in range(3)], -1); lo = np.minimum(x, 0)[..., None]; hi = np.maximum(x-s.len, 0)[..., None]
        return r+lo*norm(s.P[3]-s.P[0])+hi*norm(s.P[-1]-s.P[-4])
class Serpent:
    def __init__(s, m, joints, root, front, back, chains, hinges):
        """joints: rest points neck to tail; root: joint index; front/back: bone names by segment index; chains: [(bones, tip, stiffness, drag, limit)]; hinges alike with one bone"""
        s.m = m; s.J = np.array(joints, float); s.r = root; s.front, s.back = front, back; s.seg = np.linalg.norm(np.diff(s.J, axis=0), axis=1); s.s = np.r_[0, np.cumsum(s.seg)]; s.len = s.s[-1]; s.names = [b[0] for b in m.bones]; s.par = {b[0]: b[1] for b in m.bones}; s.pos = {b[0]: b[2] for b in m.bones}; s.chains = chains; s.hinges = hinges
    def headings(s, yaw, pitch):  # degrees by distance from the neck; + yaw bends the tail side to the left (+x)
        mid = (s.s[1:]+s.s[:-1])/2; y, p = np.radians([yaw(q) for q in mid]), np.radians([pitch(q) for q in mid]); D = np.stack([np.sin(y)*np.cos(p), np.cos(y)*np.cos(p), np.sin(p)], 1)*s.seg[:, None]; P = np.vstack([np.zeros(3), np.cumsum(D, 0)]); s.back_dir = np.stack([np.sin(y), np.cos(y), 0*y], 1); return P-P[s.r]+s.J[s.r]
    def follow(s, line, head):  # neck joint at `head` along the line, the body behind it on the same track
        s.back_dir = None; return line.at(head-s.s)
    def solve(s, X, look, roll=lambda q: 0.0, up=V(0, 0, 1), neck=0.5, tip=V(0, 0, 1), soft=0.0):
        """X joint points -> local rotations. look: direction the head faces; tip: which way the crown points."""
        X = np.array(X, float); D = np.array([norm(X[i+1]-X[i]) for i in range(len(X)-1)]); G = {}; r = s.r; mid = (s.s[1:]+s.s[:-1])/2; bd = getattr(s, 'back_dir', None); bd = np.tile(V(0, 1, 0), (len(D), 1)) if bd is None else bd
        def dorsal(d, b): return frame3(d, V(0, 0, 1)-d[2]*norm(b)*1.0+1e-6)  # crown up when level, toward the tail side when rearing: no drift, no flips
        dr = norm(D[r-1]+D[r]); G['Root'] = rot(dr, roll(s.s[r]))@dorsal(dr, bd[r-1]+bd[r])
        for i in range(len(D)): G[s.front[i] if i < r else s.back[i]] = rot(D[i], roll(mid[i]))@dorsal(D[i], bd[i])
        first = G[s.front[0]]; hd = frame3(-norm(look), tip); G['Head'] = hd; G['Neck'] = turnmix(first, hd, neck); L = {}
        for b in G: p = s.par[b]; L[b] = G[b] if p is None else (G[p] if p in G else np.eye(3)).T@G[b]
        k = {'rot': L, 'root': X[r]-s.J[r]}; return k
    def world(s, L, root):
        G, T = {}, {}
        for b in s.names:
            p = s.par[b]; l = L.get(b); l = np.eye(3) if l is None else l
            if p is None: G[b] = l; T[b] = s.pos[b]+root
            else: G[b] = G[p]@l; T[b] = T[p]+G[p]@(s.pos[b]-s.pos[p])
        return G, T
    def take(s, name, sec, loop, fn, fps=15, stiff=1.0):
        """fn(t) -> dict(pose=solve(...), add={bone: 3x3 local}, )"""
        hz = 120; n = int(round(sec*hz)); cyc = 3 if loop else 1; F = [fn(sec*i/n) for i in range(n+1)]; pre = 0 if loop else 60; dt = 1/hz; soft = []
        for bones, tipp, k, c, lim, grav in s.chains:
            pts = [s.pos[b] for b in bones]+[tipp]; soft.append(dict(b=bones, r=[pts[i+1]-pts[i] for i in range(len(bones))], k=k*stiff, c=c, lim=lim, g=grav, x=None, v=None))
        out = [None]*(n+1); seq = [0]*pre+[i % n for i in range(n*cyc)]+[0 if loop else n]
        base = [s.world({**f['pose']['rot'], **f.get('add', {})}, f['pose']['root']) for f in F]
        for q, i in enumerate(seq):
            f = F[i]; L = {**f['pose']['rot'], **f.get('add', {})}; G, T = base[i]
            for c in soft:
                p = s.par[c['b'][0]]; Gp, o = G[p], T[c['b'][0]]; goal = []; g_, o_ = Gp, o; pg = Gp
                if c['x'] is None:
                    c['x'], c['v'] = [], []
                    for b, r in zip(c['b'], c['r']): g_ = g_@f.get('add', {}).get(b, np.eye(3)); o_ = o_+g_@r; c['x'].append(o_.copy()); c['v'].append(np.zeros(3))
                at = o
                for j, (b, r) in enumerate(zip(c['b'], c['r'])):
                    want = pg@f.get('add', {}).get(b, np.eye(3)); aim = at+want@r; ln = np.linalg.norm(r); x, v = c['x'][j], c['v'][j]
                    kk = c['k']*(1-0.55*j/max(1, len(c['b']))); a = kk*(aim-x)-c['c']*v-V(0, 0, c['g']*f.get('air', 0.0)); v = v+a*dt; x = x+v*dt; d = x-at; x = at+d/max(1e-9, np.linalg.norm(d))*ln; v = (x-c['x'][j])/dt if q else v; c['x'][j], c['v'][j] = x, v
                    R_ = between(want@r, x-at, c['lim'])@want; L[b] = pg.T@R_; pg = R_; at = at+R_@r; c['x'][j] = at
            if q >= len(seq)-(n+1): out[q-(len(seq)-(n+1))] = (L, f['pose']['root'])
        if loop: out[n] = out[0] if out[0] else out[n]
        if loop:  # close the seam that is left by the simulation
            pass
        def run(t, u):
            L, r = out[min(n, int(round(t*hz)))]; P = {b: (Matrix(x).to_quaternion(), None) for b, x in L.items()}; P['Root'] = (P['Root'][0], tuple(r)); return P
        s.m.clips[name] = (sec, loop, run); s.m.fps[name] = fps

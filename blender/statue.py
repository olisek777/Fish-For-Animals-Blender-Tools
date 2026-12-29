# The heart of the square: the game's own Crystal Leviathan, cast in crystal stone, swimming through the fountain, and the
# game's name over the gate. The animal is never remodelled here: its real mesh is laid along three curves (neck, arch, tail).
# Curves are written in game space relative to the fountain (x right seen from the stairs, y up, z toward the stairs).
import tk, view, struct, bpy, os, glob, math, numpy as np
from tk import *
from kit import *
RG = np.array([[-1., 0, 0], [0, 0, 1], [0, 1, 0]])  # game <-> Blender (its own inverse)
Kth = 3.2  # how much bigger than the catch
NECK = [((10.2, 17.5, 5.4), (0, 1, .15)), ((10.9, 17.9, 2.6), (.1, .9, -.4)), ((11.0, 15.9, .3), (.35, .35, -.9)), ((10.1, 11.6, -.2), (.35, 0, -.95)), ((8.6, 7.2, 1.5), (.3, .2, -.95)), ((7.5, 3.3, 3.7), (.2, .4, -.9)), ((7.0, 0, 4.9), (.2, .3, -.95)), ((6.9, -2.4, 5.4), (.2, .2, -.95))]
ARCH = [((7.0, -2.4, -2.7), (1, .1, 0)), ((7.6, 0, -2.9), (1, .05, 0)), ((8.1, 4.2, -3.1), (1, .1, 0)), ((7.0, 8.8, -3.2), (.85, .55, 0)), ((3.9, 11.9, -3.2), (.45, .9, 0)), ((0, 12.9, -3.2), (0, 1, 0)), ((-3.9, 11.9, -3.2), (-.45, .9, 0)), ((-7.0, 8.8, -3.1), (-.85, .55, 0)), ((-8.1, 4.2, -3.0), (-1, .1, 0)), ((-7.6, 0, -2.8), (-1, .05, 0)), ((-7.0, -2.4, -2.6), (-1, .1, 0))]
TAIL = [((-5.7, -2.4, 4.0), (.5, .1, -.9)), ((-5.5, 0, 4.6), (.5, .1, -.9)), ((-5.8, 3.4, 5.0), (.6, .1, -.8)), ((-7.0, 6.6, 5.0), (.7, .4, -.6)), ((-9.1, 9.1, 4.5), (.5, .8, -.4)), ((-11.6, 10.4, 3.8), (.2, .95, -.2))]
Z0, Z1, GAP = -7.36, 10.2, 0.5  # head joint, root of the tail fan (rest pose), what the floor hides twice
class Path:
    def __init__(s, q, n=240):
        P = np.array([p for p, _ in q], float); D = np.array([d for _, d in q], float); s.P = np.array(catmull([V(*p) for p in P], n)); s.D = nrm(np.array(catmull([V(*d) for d in D], n)))
        s.s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(s.P, axis=0), axis=1))]); s.L = s.s[-1]; T_ = nrm(np.gradient(s.P, s.s, axis=0)); s.Z = T_  # toward the tail
        s.Y = nrm(s.D-T_*(s.D*T_).sum(1)[:, None]); s.X = np.cross(s.Y, s.Z)
    def at(s, l):
        l = np.asarray(l, float); q = np.clip(l, 0, s.L); f = lambda A: np.stack([np.interp(q, s.s, A[:, i]) for i in range(3)], -1); z = nrm(f(s.Z)); return f(s.P)+z*(l-q)[..., None], nrm(f(s.X)), nrm(f(s.Y)), z
paths = [Path(q) for q in (NECK, ARCH, TAIL)]; KL = sum(p.L for p in paths)/(Z1-Z0-2*GAP)
A1 = Z0+paths[0].L/KL; B0 = A1+GAP; B1 = B0+paths[1].L/KL; C0 = B1+GAP
def spot(z):  # rest z -> place and axes on the curves
    z = np.atleast_1d(np.asarray(z, float)); O = np.zeros((len(z), 3)); X = O.copy(); Y = O.copy(); Z = O.copy()
    for p, z0, m in ((paths[0], Z0, z < A1+GAP/2), (paths[1], B0, (z >= A1+GAP/2) & (z < B1+GAP/2)), (paths[2], C0, z >= B1+GAP/2)):
        if m.any(): O[m], X[m], Y[m], Z[m] = p.at((z[m]-z0)*KL)
    return O, X, Y, Z
def rot(ax, deg): from mathutils import Matrix as M_; return np.array(M_.Rotation(math.radians(deg), 3, Vector(ax)))
AIM = V(-.5, -.13, .86); JAW, SPREAD, SWEEP, WING = -15, 26, 10, 1.45
def matrices(bones):  # rest -> posed, 3x4, for every bone that is not part of the trunk (None = trunk)
    M = []; ix = {b[0]: i for i, b in enumerate(bones)}
    z = -norm(AIM); y = norm(V(.08, 1, 0)-z*np.dot(V(.08, 1, 0), z)); Rh = np.stack([np.cross(y, z), y, z], 1)
    for i, (b, par, p) in enumerate(bones):
        if b in ('Root',) or (b[0] == 'S' and b[1:].isdigit()): M.append(None); continue
        if b == 'Neck': M.append(None); continue
        pm = M[par] if par >= 0 else None; E, k = np.eye(3), 1.0
        if b == 'Jaw': E = rot((1, 0, 0), JAW)
        sd = 1 if b.endswith('R') else -1
        if b in ('WingAL', 'WingAR'): E = rot((0, 0, 1), sd*SPREAD)@rot((0, 1, 0), -sd*SWEEP); k = WING
        if b in ('WingBL', 'WingBR'): E = rot((0, 0, 1), sd*18); k = 1.3
        if b == 'Head': O = paths[0].P[0]; M.append((Rh*Kth, O-Rh*Kth@p)); continue
        if pm is None: O, X, Y, Z = (q[0] for q in spot(p[2])); A = np.stack([X, Y, Z], 1)*Kth; t = O-A@V(0, 0, p[2])
        else: A, t = pm
        at = A@p+t; A = A@E*k; M.append((A, at-A@p))
    return M
def pose(r):
    M = matrices(r.bones); v, n = r.v, r.n; O, X, Y, Z = spot(v[:, 2]); body = O+Kth*(X*v[:, :1]+Y*v[:, 1:2]); bn = X*n[:, :1]+Y*n[:, 1:2]+Z*n[:, 2:]; P = np.zeros_like(v); N = np.zeros_like(v)
    for k in range(4):
        w = r.bw[:, k:k+1]
        for b in np.unique(r.bi[:, k]):
            m = (r.bi[:, k] == b) & (w[:, 0] > 0)
            if not m.any(): continue
            if M[b] is None: P[m] += w[m]*body[m]; N[m] += w[m]*bn[m]
            else: A, t = M[b]; P[m] += w[m]*(v[m]@A.T+t); N[m] += w[m]*nrm(n[m]@A.T)
    return P@RG.T, nrm(N)@RG.T
def skin(r):  # the colour map read at every vertex
    if r.uv is None: return r.c.copy()
    b = view.blob(r.name+'.Color'); w, h = struct.unpack_from('<HH', b, 0); q = np.frombuffer(b, np.uint8, w*h*3, 4).reshape(h, w, 3).astype(float)/255; x = np.clip((r.uv[:, 0]*w).astype(int), 1, w-2); y = np.clip((r.uv[:, 1]*h).astype(int), 1, h-2)
    return sum(q[y+j, x+i] for j in (-1, 0, 1) for i in (-1, 0, 1))/9
def stoned(c):  # crystal stone: the living colours paler and cooler, their pattern kept, metal left alone
    L = (c@V(.3, .55, .15))[:, None]; gold = np.clip((c[:, :1]-c[:, 2:]-.12)/.15, 0, 1); lo, mid, hi = rgb('#2d6f8c'), rgb('#7cc4d6'), rgb('#f2fbf4'); u = np.clip((L-.12)/.72, 0, 1); q = np.where(u < .5, lo+(mid-lo)*u*2, mid+(hi-mid)*(u*2-1))
    return np.clip((q*.62+c*.38)*(1-gold)+(c*1.05+V(.05, .03, 0))*gold, 0, 1)
def beast(name, src, layer='body', cut=-1.6):
    r = view.read(src); P, N = pose(r); c = skin(r); F = [f for f in r.f if P[f, 2].min() > cut and np.ptp(P[f], axis=0).max() < 9]; used = np.unique(F); new = -np.ones(len(P), int); new[used] = np.arange(len(used))
    p = Part(P[used], [tuple(new[f]) for f in F], stoned(c[used]) if layer == 'body' else c[used], layer=layer, angle=180); p.N = N[used]; p.soft = True; return p
FAR = ('LeviathanStatue', 'LeviathanFountain', 'GateName')
@reg('LeviathanStatue')
def statue(n):
    if tk.LOW: return T(n, beast(n, 'CrystalLeviathan.lod1'), floor=0.6, reach=7, dark=.42)
    print('NOTE curves', [round(p.L, 1) for p in paths], 'stretch', round(KL/Kth, 2), 'cuts', round(A1, 2), round(B1, 2)); return T(n, beast(n, 'CrystalLeviathan'), beast(n, 'CrystalLeviathan.glow', 'glow'), floor=0.6, reach=7, dark=.42)

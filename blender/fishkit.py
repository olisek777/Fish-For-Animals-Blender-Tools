# The V4 fish kit. A fish is a set of smooth patches: every patch is a dense grid of points with its own rectangle in one
# atlas, so the mesh, the painted colour, the relief and the skin weights all come from the same surface and always agree.
# Front -Y, up +Z, the animal's left is +X. Author at a comfortable size (body about 2-4 units), `fit` brings it to the game.
import bpy, math, os, json, copy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import kit
from kit import rgb, V, norm, Model, ROOT, limit4, LR
from sculpt import noise, fbm, nrm, image
TAU = math.tau
OUT4 = os.path.join(os.path.dirname(ROOT), 'Fish_Animated_V4')

# -- small maths -------------------------------------------------------------------------------------------------------------
def H(c): return np.array(rgb(c), float)
def S(a, b, x): x = np.clip((np.asarray(x, float)-a)/(b-a), 0, 1); return x*x*(3-2*x)
def mixc(a, b, t): t = np.asarray(t, float)[..., None]; return np.asarray(a, float)*(1-t)+np.asarray(b, float)*t
def ramp(x, *keys):  # colour ramp: (position, colour) ...
    x = np.asarray(x, float); out = np.broadcast_to(H(keys[0][1]), x.shape+(3,)).copy()
    for (a, _), (b, c) in zip(keys, keys[1:]): out = mixc(out, H(c), S(a, b, x))
    return out
PALE = np.array([0.86, 0.72, 0.64])  # what a shadow does to white and cream; a fish of ice sets a cool one
def deepen(c, k):  # painted shadow: darker and more saturated, never grey; white and cream go warm
    c = np.asarray(c, float); k = np.clip(np.asarray(k, float), 0, 1)[..., None]; hi, lo = c.max(-1, keepdims=True), c.min(-1, keepdims=True); pale = S(0.38, 0.12, (hi-lo)/np.maximum(hi, 1e-6))*S(0.55, 0.80, hi); return c*(1-k)+(np.maximum(c, 0)**1.5*np.array([0.90, 0.70, 0.84])*(1-pale)+c*PALE*pale)*k
def lift(c, k): k = np.clip(np.asarray(k, float), 0, 1)[..., None]; return c+(1-c)*k
def curve(pts, n, soft=0.0, smooth=False, closed=False, cols=None, power=1.0):
    """n samples of a curve through the points, evenly spaced along it. smooth=False never overshoots."""
    P = np.array(pts, float); P = np.vstack([P, P[:1]]) if closed else P; K = P if cols is None else P[:, cols]
    d = np.maximum(np.linalg.norm(np.diff(K, axis=0), axis=1)**power, 1e-6); t = np.r_[0, np.cumsum(d)]/d.sum(); h = np.diff(t)[:, None]; g = np.diff(P, axis=0)/h; s = np.zeros_like(P)
    if len(P) > 2:
        a, b = g[:-1], g[1:]; h0, h1 = h[:-1], h[1:]
        if smooth: s[1:-1] = (a*h1+b*h0)/(h0+h1)
        else:
            with np.errstate(divide='ignore', invalid='ignore'): s[1:-1] = np.where(a*b > 0, 3*(h0+h1)/((2*h1+h0)/a+(h1+2*h0)/b), 0)
        s[0], s[-1] = ((g[0]*h[-1]+g[-1]*h[0])/(h[0]+h[-1]),)*2 if closed else (1.5*g[0]-0.5*s[1], 1.5*g[-1]-0.5*s[-2])
    else: s[:] = g[0]
    x = np.linspace(0, 1, n); i = np.clip(np.searchsorted(t, x, 'right')-1, 0, len(t)-2); f = ((x-t[i])/(t[i+1]-t[i]))[:, None]; hh = h[i]
    Q = (2*f**3-3*f**2+1)*P[i]+(f**3-2*f**2+f)*hh*s[i]+(-2*f**3+3*f**2)*P[i+1]+(f**3-f**2)*hh*s[i+1]
    if soft:
        k = max(1, int(3*soft*n)); w = np.exp(-0.5*(np.arange(-k, k+1)/(soft*n))**2); w /= w.sum(); E = np.vstack([Q[-k-1:-1], Q, Q[1:k+1]]) if closed else np.vstack([2*Q[0]-Q[k:0:-1], Q, 2*Q[-1]-Q[-2:-k-2:-1]])
        Q = np.stack([np.convolve(E[:, c], w, 'valid') for c in range(E.shape[1])], 1)
    return Q
def weights(n, t):  # rows of cubic interpolation weights: positions t in 0..1 over n samples
    x = np.clip(np.asarray(t, float), 0, 1)*(n-1); i = np.clip(np.floor(x).astype(int), 0, n-2); f = x-i; A = np.zeros((len(x), n+2)); r = np.arange(len(x))
    for k, w in ((0, -0.5*f+f*f-0.5*f**3), (1, 1-2.5*f*f+1.5*f**3), (2, 0.5*f+2*f*f-1.5*f**3), (3, -0.5*f*f+0.5*f**3)): A[r, i+k] += w
    B = A[:, 1:-1].copy(); B[:, 0] += 2*A[:, 0]; B[:, 1] -= A[:, 0]; B[:, -1] += 2*A[:, -1]; B[:, -2] -= A[:, -1]; return B
def resample(G, us, vs): return np.einsum('ai,ijk,bj->abk', weights(G.shape[0], us), G, weights(G.shape[1], vs), optimize=True)

def sample(G, u, v):  # a grid read at scattered places
    a, b = G.shape[:2]; x, y = np.clip(u, 0, 1)*(a-1), np.clip(v, 0, 1)*(b-1); i, j = np.minimum(x.astype(int), a-2), np.minimum(y.astype(int), b-2); f, g = (x-i)[..., None], (y-j)[..., None]; return (G[i, j]*(1-f)+G[i+1, j]*f)*(1-g)+(G[i, j+1]*(1-f)+G[i+1, j+1]*f)*g
def full(D):  # half sections to whole ones, so the two sides can carry different marks
    return np.concatenate([D, (D*np.array([-1, 1, 1]))[:, ::-1][:, 1:]], 1)

# -- patches -----------------------------------------------------------------------------------------------------------------
class Q: pass  # what a painter sees: u, v, P, N (arrays of one shape), au, av = painted position in world units
def dense_normals(D, half=False):
    def slope(axis):  # a closed ring has no seam
        a, b = np.take(D, 0, axis), np.take(D, -1, axis)
        if D.shape[axis] < 4 or np.abs(a-b).max() > 1e-6 or np.linalg.norm(a-a.mean(0), axis=-1).max() < 1e-6: return np.gradient(D, axis=axis)
        q = np.delete(D, -1, axis); g = (np.roll(q, -1, axis)-np.roll(q, 1, axis))/2; return np.concatenate([g, np.take(g, [0], axis)], axis)
    du, dv = slope(0), slope(1); n = np.cross(du, dv); l = np.linalg.norm(n, axis=-1); big = l.max()*1e-5
    for e, k in ((0, 1), (-1, -2)):
        if l[e].max() < big*50 or np.linalg.norm(D[e]-D[e].mean(0), axis=1).max() < 1e-6: q = n[k].mean(0); n[e] = q if np.linalg.norm(q) > 0 else n[k]
        if l[:, e].max() < big*50: q = n[:, k].mean(0); n[:, e] = q if np.linalg.norm(q) > 0 else n[:, k]
    if half: n[:, 0, 0] = 0; n[:, -1, 0] = 0
    return nrm(n)
def adapt(D, axis, n, bend=0.55):  # n+1 positions: evenly by length, closer together where the outline turns
    A = np.moveaxis(D, axis, 0); d = np.diff(A, axis=0); l = np.linalg.norm(d, axis=-1); t = nrm(d); a = np.arccos(np.clip(np.sum(t[1:]*t[:-1], -1), -1, 1))*(np.minimum(l[1:], l[:-1]) > l.max()*1e-3); k = max(2, len(A)//(3*n)); a = np.concatenate([a[:1], a])
    a = np.stack([np.convolve(np.pad(c, k, 'edge'), np.ones(2*k+1)/(2*k+1), 'valid') for c in a.T], 1); w = l.mean(1)/max(l.mean(1).sum(), 1e-9)*(1-bend)+a.mean(1)/max(a.mean(1).sum(), 1e-9)*bend; c = np.r_[0, np.cumsum(w)]; return np.interp(np.linspace(0, c[-1], n+1), c, np.linspace(0, 1, len(c)))
def focus(D, axis, n, places, bend=0.55):
    """Like adapt, but closer together near given places: (centre, radius, how many times denser)."""
    t = adapt(D, axis, 720, bend); A = np.moveaxis(D, axis, 0); i = np.round((t[1:]+t[:-1])/2*(len(A)-1)).astype(int); w = np.ones(720)
    for c, r, f in places: w = np.maximum(w, 1+(f-1)*np.exp(-np.maximum(np.linalg.norm(A[i]-V(c), axis=-1).min(1)-0.5*r, 0)**2/(0.45*r)**2))
    w = np.convolve(np.pad(w, 12, 'edge'), np.ones(25)/25, 'valid'); c = np.r_[0, np.cumsum(w)]; return np.interp(np.linspace(0, c[-1], n+1), c, t)
class Patch:
    def __init__(s, D, paint, W, nu, nv, px, half=False, mirror=False, out=None, layer='body', lod=None, us=None, vs=None, twin=None, ao=1.0, name='', rough=0.36, relief=1.0, bend=0.55, lus=None, lvs=None, only=None, under=None, fixed=False):
        s.fixed = fixed; s.only = only; s.under = under  # only: 'lod' = just in the light copy; under(q) = place on the body whose light this patch borrows
        s.D = np.asarray(D, float); assert np.isfinite(s.D).all(), 'patch %s has places without a number' % (name or '?'); s.paint = paint; s.W = W; s.px = px; s.half = half; s.mirror = mirror or half; s.layer = layer; s.twin = twin; s.ao = ao; s.name = name; s.rough = rough; s.relief = relief
        s.us = adapt(s.D, 0, nu, bend) if us is None else np.asarray(us, float); s.vs = adapt(s.D, 1, nv, bend) if vs is None else np.asarray(vs, float); lod = lod or (max(2, round(nu*0.42)), max(3, round(nv*0.5))); s.lu = adapt(s.D, 0, lod[0], bend) if us is None else np.interp(np.linspace(0, 1, lod[0]+1), np.linspace(0, 1, len(s.us)), s.us); s.lv = adapt(s.D, 1, lod[1], bend) if vs is None else np.interp(np.linspace(0, 1, lod[1]+1), np.linspace(0, 1, len(s.vs)), s.vs); s.ND = dense_normals(s.D, half); s.lu = s.lu if lus is None else np.asarray(lus, float); s.lv = s.lv if lvs is None else np.asarray(lvs, float)
        if out is None: c = s.D.mean(1, keepdims=True); c = c*np.array([0, 1, 1]) if half else c; out = np.sign(np.sum(s.ND*(s.D-c))) or 1
        elif not np.isscalar(out): out = np.sign(np.sum(s.ND*np.asarray(out, float))) or 1
        s.sgn = out; s.ND = s.ND*out
    def grid(s, us, vs):
        P = resample(s.D, us, vs); N = nrm(resample(s.ND, us, vs))
        if s.half:
            for j, v in enumerate(vs):
                if v in (0.0, 1.0): P[:, j, 0] = 0; N[:, j, 0] = 0
            N = nrm(N)
        return P, N
    def onmesh(s, D, us, vs):
        """Places of D as the finished mesh shows them, flat between its corners: a line painted by them stays straight on big triangles."""
        P = resample(D, s.us, s.vs); G = resample(s.D, s.us, s.vs); d1, d2 = np.linalg.norm(G[1:, 1:]-G[:-1, :-1], axis=-1), np.linalg.norm(G[1:, :-1]-G[:-1, 1:], axis=-1); one = np.ones(d1.shape, bool) if s.fixed else d1 <= d2*1.0001
        i, j = np.clip(np.searchsorted(s.us, us, 'right')-1, 0, len(s.us)-2), np.clip(np.searchsorted(s.vs, vs, 'right')-1, 0, len(s.vs)-2); a, b = ((us-s.us[i])/np.maximum(s.us[i+1]-s.us[i], 1e-12))[:, None, None], ((vs-s.vs[j])/np.maximum(s.vs[j+1]-s.vs[j], 1e-12))[None, :, None]
        A, B, C, E = P[i][:, j], P[i+1][:, j], P[i+1][:, j+1], P[i][:, j+1]; return np.where(one[i][:, j][..., None], np.where(a >= b, A+a*(B-A)+b*(C-B), A+b*(E-A)+a*(C-E)), np.where(a+b <= 1, A+a*(B-A)+b*(E-A), C+(1-a)*(E-C)+(1-b)*(B-C)))
    def q(s, us, vs):
        q = Q(); q.P, q.N = s.grid(us, vs); ex = s.layer == 'body' and getattr(getattr(s, 'owner', None), 'exact', False); q.P = s.onmesh(s.D, us, vs) if ex else q.P; q.u, q.v = np.meshgrid(us, vs, indexing='ij'); S0 = getattr(getattr(s, 'owner', None), 'solid', None) if s.name == 'body' else None; q.R = q.P
        if S0 is not None:  # skin folded away under an eye or into the mouth is painted like the place it came from
            S0 = full(S0) if getattr(s.owner, 'whole', False) and S0.shape[1] != s.D.shape[1] else S0
            if S0.shape == s.D.shape: q.P = s.onmesh(S0, us, vs) if ex else resample(S0, us, vs)
        return q
    def mesh(s, us, vs):
        P, N = s.grid(us, vs); a, b = len(us), len(vs); ix = np.arange(a*b).reshape(a, b); F = []; eq = lambda p, r: np.abs(p-r).max() < 1e-7
        d1, d2 = np.linalg.norm(P[1:, 1:]-P[:-1, :-1], axis=-1), np.linalg.norm(P[1:, :-1]-P[:-1, 1:], axis=-1); one = np.ones(d1.shape, bool) if s.fixed else d1 <= d2*1.0001  # the diagonal of every square; both faces of a fin use the same one
        for i in range(a-1):
            for j in range(b-1):
                f = [(i, j), (i+1, j), (i+1, j+1), (i, j+1)]
                for t in (((0, 1, 2), (0, 2, 3)) if one[i, j] else ((0, 1, 3), (1, 2, 3))):
                    q = [f[k] for k in t]
                    if not (eq(P[q[0]], P[q[1]]) or eq(P[q[1]], P[q[2]]) or eq(P[q[2]], P[q[0]])): g = [int(ix[k]) for k in q]; F.append(tuple(g if s.sgn > 0 else g[::-1]))
        U, V_ = np.meshgrid(us, vs, indexing='ij'); return P.reshape(-1, 3), N.reshape(-1, 3), F, U.ravel(), V_.ravel()
    def skin(s, P, U, V_):
        w = s.W(P, U, V_) if callable(s.W) else s.W; n = len(P); ks = list(w); A = np.stack([np.broadcast_to(np.asarray(w[k], float), (n,)) for k in ks], 1); return [{ks[j]: r[j] for j in np.nonzero(r > 0.004)[0]} for r in A]
    def colour(s, q, ss=None):
        r = s.paint(q) if callable(s.paint) else np.broadcast_to(H(s.paint), q.P.shape); r = r if isinstance(r, tuple) else (r,); c = np.broadcast_to(r[0], q.P.shape).astype(float); h = r[1] if len(r) > 1 and r[1] is not None else 0.0; ro = r[2] if len(r) > 2 else s.rough
        for inside, col in getattr(getattr(s, 'owner', None), 'pits', ()) if s.name == 'body' else (): c = mixc(c, col, inside(getattr(q, 'R', q.P)))  # skin that was folded into the mouth is dark like the mouth
        return c, np.broadcast_to(h, q.u.shape).astype(float), np.broadcast_to(ro, q.u.shape).astype(float)

class Fish(Model):
    def __init__(s, name, atlas=(1024, 512), fit=None):
        super().__init__(name); s.patches = []; s.atlas = atlas; s.fit = fit; s.fps = {}; s.info = {}; s.sat = 1.0; s.exact = True  # exact: painted by the places on the finished mesh, so lines stay straight on big triangles
    def add(s, *ps):
        for p in [p for q in ps for p in (q if isinstance(q, (list, tuple)) else [q])]: p.owner = s; s.patches.append(p)
        return ps[0]
    def bones_(s, *rows):  # (name, parent, position); names ending in L get their right twin
        for n, p, at in rows:
            s.bone(n, p, at)
            if n.endswith('L'): s.bone(LR(n), LR(p) if p and p.endswith('L') else p, V(at)*V(-1, 1, 1))

# -- shapes ------------------------------------------------------------------------------------------------------------------
def ring(w, up, dn, pu, pl, n):  # half of a cross-section from the top to the bottom, evenly spaced along its outline
    a = np.linspace(0, math.pi, 361); c, si = np.cos(a), np.sin(a); hi = c >= 0; p = np.where(hi, pu, pl); x = w*np.abs(si)**(2/p); z = np.where(hi, up*np.abs(c)**(2/pu), -dn*np.abs(c)**(2/pl)); x[0] = x[-1] = 0
    d = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(z)))]; t = np.linspace(0, d[-1], n) if d[-1] > 1e-9 else np.zeros(n); return np.interp(t, d, x), np.interp(t, d, z)
def loft(rows, nu=221, nv=141, soft=0.008):
    """Body through sections (y, top, bottom, half width, power above, power below, z of the widest line or None)."""
    R = np.array([[r[0], r[1], r[2], r[3], r[4], r[5], (r[1]+r[2])/2 if len(r) < 7 or r[6] is None else r[6]] for r in rows], float); A = curve(R, nu, soft, cols=[0, 1, 2, 3]); A[:, 3] = np.maximum(A[:, 3], 0); D = np.zeros((nu, nv, 3))
    for i, (y, t, b, w, pu, pl, m) in enumerate(A): x, z = ring(w, max(t-m, 0), max(m-b, 0), pu, pl, nv); D[i] = np.stack([x, np.full(nv, y), m+z], 1)
    return D
def along(axis, rows, nu=221, nv=121, soft=0.008):
    """Body along a curve in the YZ plane: rows (t 0..1, back, belly, half width, power, power); back = to the outside of `up`."""
    C = curve(axis, 601, 0.006, smooth=True); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; d /= d[-1]; R = np.array(rows, float); A = curve(R, nu, soft, cols=[0, 1, 2, 3]); D = np.zeros((nu, nv, 3)); T = np.gradient(C, axis=0)
    for i, (t, up, dn, w, pu, pl) in enumerate(A):
        c = [np.interp(t, d, C[:, k]) for k in (0, 1)]; g = norm(V(np.interp(t, d, T[:, 0]), np.interp(t, d, T[:, 1]))); n = V(-g[1], g[0]); x, z = ring(max(w, 0), max(up, 0), max(dn, 0), pu, pl, nv); D[i] = np.stack([x, c[0]+n[0]*z, c[1]+n[1]*z], 1)
    return D
def push(D, bumps, half=True):
    """Local modelling along the surface: ('b', centre, radius, height) soft bump, ('r', centre, radius, height, width) raised rim."""
    N = dense_normals(D, half); c = D.mean(1, keepdims=True)*np.array([0 if half else 1, 1, 1]); N = N*(np.sign(np.sum(N*(D-c))) or 1); d = np.zeros(D.shape[:2])
    for b in bumps:
        e = b[4] if len(b) > 4 and b[0] == 'b' else (1, 1, 1); q = np.linalg.norm((D-V(b[1]))/V(*e), axis=-1)/b[2]
        d += b[3]*(1-S(0, 1, q)) if b[0] == 'b' else b[3]*(1-S(b[4], 1, q)) if b[0] == 'p' else b[3]*np.exp(-((q-1)/b[4])**2)
    E = D+N*d[..., None]
    if half: E[..., 0] = np.where(np.abs(D[..., 0]) < 1e-9, 0.0, E[..., 0])  # the middle stays closed, also at the tip of the nose
    return E
class Skin:  # the dense body as something that can be asked "what lies in this direction"
    def __init__(s, D, step=2):
        s.D = D[::step, ::step] if (D.shape[0]-1) % step == 0 and (D.shape[1]-1) % step == 0 else D; a, b = s.D.shape[:2]; s.n = (a, b); ix = np.arange(a*b).reshape(a, b); f = np.stack([ix[:-1, :-1], ix[1:, :-1], ix[1:, 1:], ix[:-1, 1:]], -1).reshape(-1, 4); s.tree = BVHTree.FromPolygons(s.D.reshape(-1, 3).tolist(), f.tolist())
    def hit(s, at, dirs, far):  # distance, u, v for every direction
        sh = dirs.shape[:-1]; o = Vector(at); R = np.full((int(np.prod(sh)), 3), np.nan); a, b = s.n
        for k, d in enumerate(dirs.reshape(-1, 3)):
            h = s.tree.ray_cast(o, Vector(d), far)
            if h[0] is None: h = s.tree.ray_cast(o, Vector((d[0]+2.3e-4, d[1]+1.1e-4, d[2]+1.7e-4)), far)  # a ray along the seam between the two halves
            if h[0] is None: continue
            i, j = divmod(h[2], b-1); q = s.D[i:i+2, j:j+2]; p = np.array(h[0]); eu, ev = q[1].mean(0)-q[0].mean(0), q[:, 1].mean(0)-q[:, 0].mean(0); m = p-q.mean((0, 1)); g = np.array([[eu@eu, eu@ev], [eu@ev, ev@ev]])+np.eye(2)*1e-12; fu, fv = np.linalg.solve(g, [m@eu, m@ev]); R[k] = h[3], (i+.5+np.clip(fu, -.5, .5))/(a-1), (j+.5+np.clip(fv, -.5, .5))/(b-1)
        return R.reshape(*sh, 3)
def ringblur(a, k):  # soft in both directions, closed along the first
    for _ in range(k): q = a[:-1]; q = (np.roll(q, 1, 0)+2*q+np.roll(q, -1, 0))/4; b = np.pad(q, ((0, 0), (1, 1)), 'edge'); q = (b[:, :-2]+2*b[:, 1:-1]+b[:, 2:])/4; a = np.concatenate([q, q[:1]])
    return a
def tube(pts, radii, n=97, m=41, squash=1.0, up=(0, 0, 1), closed=False, soft=0.004, smooth=True):
    """Round-ended tube. radii: list of radius or (across, up) along the curve."""
    C = curve(pts, n, soft, smooth, closed); R = curve([(i, *(r if isinstance(r, (tuple, list)) else (r, r*squash))) for i, r in enumerate(radii)], n, 0, cols=[0])[:, 1:] if len(radii) > 1 else np.tile([radii[0], radii[0]*squash], (n, 1)); T = np.gradient(C, axis=0)
    if closed: T[0] = T[-1] = C[1]-C[-2]
    T = nrm(T); a = np.linspace(0, TAU, m); D = np.zeros((n, m, 3)); u0 = V(up)
    if np.linalg.norm(np.cross(T, u0), axis=1).min() < 0.22:  # the way runs along `up` somewhere: carry the frame along instead
        x = np.eye(3)[np.abs(T).max(0).argmin()]; sd = norm(np.cross(T[0], x))
        for i in range(n): sd = norm(sd-T[i]*(sd@T[i])); uu = np.cross(sd, T[i]); D[i] = C[i]+np.outer(np.cos(a)*R[i, 0], sd)+np.outer(np.sin(a)*R[i, 1], uu)
        return D
    for i in range(n): sd = norm(np.cross(T[i], u0)); uu = np.cross(sd, T[i]); D[i] = C[i]+np.outer(np.cos(a)*R[i, 0], sd)+np.outer(np.sin(a)*R[i, 1], uu)
    return D
def cap(r, end=0.18, start=0.0, n=33, r0=None):  # radius list along a tube with a round tip: r(t) for t in 0..1
    t = np.linspace(0, 1, n); f = np.interp(t, np.linspace(0, 1, len(r)), r); k = np.clip((1-t)/end, 0, 1); f = f*np.sqrt(1-(1-k)**2)
    if start: k = np.clip(t/start, 0, 1); f = f*np.sqrt(1-(1-k)**2)
    return list(np.maximum(f, 1e-5))

def calm(N, k=8):  # normals that stay on one side
    for _ in range(k):
        b = np.pad(N, ((1, 1), (2, 2), (0, 0)), 'edge'); N = nrm((b[:-2, 2:-2]+2*b[1:-1, 2:-2]+b[2:, 2:-2])/4+(b[1:-1, :-4]+b[1:-1, 1:-3]+b[1:-1, 3:-1]+b[1:-1, 4:])/4+1e-9)
    return N
def upright(p, N, least=0.35): d = np.sum(p.ND*N, -1, keepdims=True); p.ND = nrm(p.ND+N*np.clip(least-d, 0, 2)*1.6); return p

# -- fins --------------------------------------------------------------------------------------------------------------------
def fin(root, tip, mid=None, rays=8, scallop=0.0, lobe=0.7, t0=0.05, t1=0.016, pleat=0.006, nr=7, ns=None, px=(96, 160), paint=None, W=None, mirror=False, smooth=True, lead=1.35, ref=(1, 0, 0), layer='body', rough=0.42, ao=1.0, name='', notch=None, lod=None, inset=0.10, full_=0.0, edges=None, pairs=False, sweep=None, knots=False):
    """Soft-rayed fin between a root line and a tip line (both run from the leading to the trailing edge). Points are (y, z) in the
    middle plane or full 3D points. Returns both faces; they share one painted rectangle: u = root..tip, v = leading..trailing.
    full_ > 0 lets the leading and trailing edges bulge outwards; edges = (leading, trailing) gives both outlines from root to tip.
    pairs = the root line (and `mid`, if given) has one point for every point of the tip line (for spikes and rags); sweep = how far the middle of the rays
    is pushed; knots = a column of the mesh on every point of the tip line, so spikes and notches keep their shape."""
    p3 = lambda L_: [V(0, *p) if len(p) == 2 else V(p) for p in L_]; ns = ns or max(10, rays*2); n, k = 45, 601 if knots else max(97, rays*12+1); c = None
    if pairs and mid: q3 = curve(np.hstack([p3(tip), p3(root), p3(mid)]), k, 0.0015, smooth, cols=[0, 1, 2]); a, b, c = q3[:, 3:6], q3[:, :3], q3[:, 6:]
    else: a, b = (curve(p3(root), k, 0.004), curve(p3(tip), k, 0.004, smooth)) if not pairs else (lambda q: (q[:, 3:], q[:, :3]))(curve(np.hstack([p3(tip), p3(root)]), k, 0.0015, smooth, cols=[0, 1, 2]))
    c = c if c is not None else curve(p3(mid), k, 0.01, smooth) if mid else (a+b)/2; c = c if sweep is None else c+p3([sweep])[0]; c = c+(c-c.mean(0))*full_*(np.abs(np.linspace(-1, 1, k))**2)[:, None]; a = a-nrm((c-a).mean(0))*inset; a = a if edges else a+(a.mean(0)-a)*min(0.35, 1.6*inset); s = np.linspace(0, 1, k); r = np.linspace(0, 1, n)
    e = 1-scallop*(1-np.abs(np.sin(math.pi*rays*s))**lobe) if scallop else np.ones(k)
    if notch is not None: e = e*notch(s)
    x = (r[:, None]*e[None])[..., None]; B = (1-x)**2*a+2*x*(1-x)*c+x*x*b
    if edges:  # a sheet stretched between its four outlines
        def side(pts, p0, p1): C = curve(p3(pts), 201, 0.004, True); t = np.linspace(0, 1, 201)[:, None]; return C+(1-t)*(p0-C[0])+t*(p1-C[-1])
        LE, TE = side(edges[0], a[0], b[0]), side(edges[1], a[-1], b[-1]); at_ = lambda C: np.stack([np.interp(x[..., 0], np.linspace(0, 1, 201), C[:, i]) for i in range(3)], -1); sv = s[None, :, None]; B = (1-sv)*at_(LE)+sv*at_(TE)+(1-x)*a+x*b-((1-x)*((1-sv)*a[0]+sv*a[-1])+x*((1-sv)*b[0]+sv*b[-1]))
    N = dense_normals(B); N = N*(np.sign(np.sum(N*V(ref))) or 1); N = calm(N); R_, S_ = np.meshgrid(r, s, indexing='ij')
    B = B+N*(pleat*np.cos(TAU*rays*S_)*S(0.02, 0.6, R_))[..., None]; edge = np.sqrt(np.clip(np.minimum(np.minimum((1-R_)/0.10, S_/0.045), (1-S_)/0.03), 0, 1)); t = (t0*(1-R_)**1.4*(1+0.4*(1-S(0, 0.14, R_)))*(0.30+0.70*np.sin(math.pi*S_)**0.7)+t1)*edge*(1+(lead-1)*(1-S(0.02, 0.16, S_)))
    us = np.r_[np.linspace(0, 0.89, nr-1), 0.945, 0.982, 1]; vs = np.r_[0, 0.010, 0.030, np.linspace(0.062, 0.955, ns-4), 0.980, 0.994, 1]
    if knots:
        t3 = np.array(p3(tip)); l3 = np.r_[0, np.cumsum(np.linalg.norm(np.diff(t3, axis=0), axis=1))]; l3 = l3/l3[-1]; gap_ = 1.35/max(ns, 1); vs = [0.0]
        for p_, q_ in zip(l3[:-1], l3[1:]): vs += list(np.linspace(p_, q_, max(1, round((q_-p_)/gap_))+1)[1:])
        vs = np.unique(np.round(np.r_[vs, 0.006, 0.994], 5)); ns = len(vs)-1
    one = Patch(B+N*t[..., None], paint, W, nr, ns, px, mirror=mirror, out=N, us=us, vs=vs, layer=layer, rough=rough, ao=ao, name=name, lod=lod or (3, max(5, rays)), fixed=True)
    upright(one, N); two = Patch(B-N*t[..., None], paint, W, nr, ns, px, mirror=mirror, out=-N, us=us, vs=vs, layer=layer, rough=rough, twin=one, ao=ao, name=name, lod=lod or (3, max(5, rays)), fixed=True); upright(two, -N); one.fin = two.fin = not mirror; return [one, two]
RAYS = 1.0  # how strongly rays are drawn; Pix (the board fish) softens them
def finish_fin(c0, c1, rays=8, edge=None, edgew=0.1, ray=None, rayk=0.6, web=0.12, fine=7, scal=0.0, spots=None, h=0.02, rough=0.36, r0=0.0, r1=0.9, hem=0.8):
    """Painter of a soft fin: ground from root to tip, raised rays, a border of its own colour that follows the edge.
    hem = how wide the same border runs back along the leading and trailing edges (0 = not at all)."""
    rayk, web = rayk*RAYS, web*RAYS; C0, C1 = H(c0), H(c1); RC = H(ray) if ray else None; ed = [(H(c), w) for c, w in edge] if isinstance(edge, list) else [(H(edge), edgew)] if edge else []
    def f(q):
        r, s = q.u, q.v; c = mixc(C0, C1, S(r0, r1, r)); k = np.cos(TAU*rays*s); ridge = np.clip(k, 0, 1)**fine; side = np.exp(-(((s*rays-0.13) % 1.0-0.0)/0.10)**2); fade = S(0.02, 0.16, r)*(1-0.75*S(0.72, 0.96, r)); c = deepen(c, web*(0.5-0.5*k)*fade+0.30*RAYS*side*fade)
        c = mixc(c, RC, rayk*ridge*fade) if RC is not None else lift(c, rayk*ridge*fade*0.55)
        if spots is not None: c = spots(q, c)
        lob = scal*np.abs(np.sin(math.pi*rays*s)); far = 0; side_ = 9.0
        if hem and ed and min(q.P.shape[:2]) > 1: L_ = np.linalg.norm(np.gradient(q.P, axis=0), axis=-1).sum(0).mean(); M_ = np.linalg.norm(np.gradient(q.P, axis=1), axis=-1).sum(1, keepdims=True); side_ = np.minimum(s, 1-s)*M_/max(L_, 1e-6)
        for col, w in ed: k2 = np.maximum(S(1-w-0.018-lob*w, 1-w+0.006-lob*w, r), S(0.012, -0.008, side_-w*hem*S(0.05, 0.75, r)+0.02*S(0.30, 0.05, r))); c = mixc(c, col*(1-0.10*(0.5-0.5*k)[..., None]), k2); far = np.maximum(far, k2)
        gap = np.linalg.norm(np.gradient(q.P, axis=1), axis=-1)*q.P.shape[1]/rays if min(q.P.shape[:2]) > 1 else 1.0; return c, np.minimum(h, 0.13*gap)*(ridge*fade+0.25*k*fade+0.5*S(0.90, 0.96, r)), rough
    return f
def chain(names, cuts=None, base=None):  # weights along the rays of a fin: first bone at the root, last at the tips
    n = len(names); cuts = cuts or [i/n for i in range(1, n)]
    def w(P, r, s):
        o = {}; left = np.ones(len(r))
        for i, b in enumerate(names):
            k = S(cuts[i]-0.16, cuts[i]+0.16, r) if i < n-1 else np.zeros(len(r)); o[b] = left*(1-k); left = left*k
        return o
    return w
def spine(rows, head=None):
    """Weights along the body: rows (bone, y of its joint, softness) from the tail root forwards or backwards in any order; bones in front of the first joint keep the first bone."""
    rows = sorted(rows, key=lambda r: r[1])
    def w(P, u=None, v=None):
        y = P[..., 1]; o = {}; left = np.ones(y.shape)
        for i, (b, at, so) in enumerate(rows):
            k = S(rows[i+1][1]-rows[i+1][2], rows[i+1][1]+rows[i+1][2], y) if i+1 < len(rows) else np.zeros(y.shape); o[b] = o.get(b, 0)+left*(1-k); left = left*k
        return o
    return w
def jawed(w, z, y, soft=0.08, back=0.3, bone='Jaw', of='Head'):  # the lower front of the head follows the jaw: below line z(y), in front of y+back
    def f(P, u=None, v=None):
        o = dict(w(P, u, v)); zz = z(P[..., 1]) if callable(z) else z; k = S(zz+soft, zz-soft, P[..., 2])*S(y+back, y, P[..., 1]); h = o.get(of, 0); o[of] = h*(1-k); o[bone] = h*k; return o
    return f

# -- eyes --------------------------------------------------------------------------------------------------------------------
def eyeframe(look): l = norm(look); s = norm(np.cross(l, (0, 0, 1))); return s, np.cross(s, l), l  # s points to the front of the animal on its left side
def eye(m, D, at, r, look, skin, iris=('#FFC21E', '#D9720C', '#5A2208'), lash='#1E1018', open_=47, out=33, gaze=(16, -2), lidr=1.075, pupil=0.56, size=0.60, white='#FBF1E6', line=(3.6, 0.7), flick=0.30, rest=None, tilt=0.0, head='Head', shine=1.0, px=(96, 190), wing=0, brow=None, oval=1.0, lidc=None, ao=1.0, ringpx=(210, 76), whole=False, W=None, sock=0.22, low=None, fine=1.0, clear=8, spot=False, spark=((0.115, 0.165), (-0.15, -0.17)), core=(0.0, 0.0), hood=None):
    """A ball with a painted iris in a round opening. The soft rim carries the lash line, thick above and drawn out behind, and runs out
    onto the body (D, painted by `skin`) without a seam; two lids wait under it and turn round the ball to blink. Returns the body with
    room for the ball. gaze = degrees the iris sits forward / up of the opening's axis, rest = height of a lowered upper lid,
    brow = (colour, thickness, lift), fine = share of the usual mesh for eyes that are small on the animal,
    clear = degrees past the opening up to which the body stays below the rim (more for a coarse body), spot = the rim takes its paint
    from where it really is, not from the skin behind it (for outlines that run close by the eye), spark = the two lights in the
    pupil (forward, up[, size of the second one]), core = where the pupil sits in the iris (forward, up, in radii of the iris),
    hood = (width, forward, up): the dark edge of the lids reaches into the opening from that side (width as a share of the opening)."""
    cnt = lambda n, s=1: s*max(2, round(n*fine/s))
    vmap = (lambda v: v/2) if whole else (lambda v: v); m.solid = D if getattr(m, 'solid', None) is None else m.solid; m.whole = whole
    at = V(at); Sx, U, L = eyeframe(look); q = math.radians(tilt); Sx, U = Sx*math.cos(q)+U*math.sin(q), U*math.cos(q)-Sx*math.sin(q); m.bones_(('EyeL', head, at), ('LidUL', head, at), ('LidDL', head, at))
    if not whole:  # the head swells round a ball that would stick out of it
        def swell(D):
            d = D-at; n = np.maximum(np.linalg.norm(d, axis=-1), 1e-9); th = np.degrees(np.arccos(np.clip(d@L/n, -1, 1))); e, s = 1.075*r, 0.10*r; k = np.clip(0.5+0.5*(n-e)/s, 0, 1); k = (e*(1-k)+n*k+s*k*(1-k)-n)*S(140, 90, th)*(D[..., 0] >= -1e-6); d = d/n[..., None]*k[..., None]; d[..., 0] *= S(0, 0.30*r, D[..., 0]); return D+d
        same = m.solid is D; D = swell(D); m.solid = D if same else swell(m.solid)
    ga, gb = (math.radians(x) for x in gaze); G = norm(L*math.cos(ga)*math.cos(gb)+Sx*math.sin(ga)*math.cos(gb)+U*math.sin(gb)); GS = norm(Sx-G*(Sx@G)); GU = np.cross(GS, G); GU = GU if GU@U > 0 else -GU
    t = np.linspace(0, math.radians(128), 49); a = np.linspace(0, TAU, 73); B = at+r*(np.cos(t)[:, None, None]*G+np.sin(t)[:, None, None]*(np.cos(a)[None, :, None]*GS+np.sin(a)[None, :, None]*GU)); I0, I1, I2, WH = H(iris[0]), H(iris[1]), H(iris[2]), H(white)
    def ball(k):
        d = nrm(k.P-at); x, y, z = d@GS, d@GU, d@G; rad = np.arccos(np.clip(z, -1, 1))/size/0.92; an = np.arctan2(y, x); e = np.degrees(np.arccos(np.clip(d@L, -1, 1)))/open_  # rad 1 = edge of the iris, e 1 = edge of the opening
        st = 0.5+0.5*noise(np.stack([np.cos(an)*6, np.sin(an)*6, rad*1.4], -1), 5); dn = -y/np.maximum(np.hypot(x, y), 1e-6); c = mixc(I1, I0, np.clip(S(-0.35, 0.80, dn)*S(pupil*0.95, 0.84, rad)+0.16*(st-0.5), 0, 1)); c = mixc(c, I2, 0.72*S(0.15, -0.95, dn))
        c = mixc(c, I2, S(0.84, 0.985, rad)*0.85); rp = np.hypot(rad*np.cos(an)-core[0], rad*np.sin(an)-core[1]); c = mixc(c, I2, 0.5*S(pupil+0.12, pupil, rp)); w = mixc(WH, WH*np.array([0.86, 0.72, 0.72]), 0.75*S(0.72, 1.10, e)); c = mixc(c, w, S(0.965, 1.015, rad)); c = mixc(c, H('#0B0712'), S(pupil+0.025, pupil-0.015, rp))
        if hood: hx_, hy_ = d@Sx, d@U; hw = hood[0]*np.clip((hx_*hood[1]+hy_*hood[2])/np.maximum(np.hypot(hx_, hy_), 1e-6)/math.hypot(hood[1], hood[2]), 0, 1)**0.8; c = mixc(c, H(lash), S(1-hw-0.10, 1-hw+0.02, e)*S(0, 0.03, hw))
        c = deepen(c, 0.50*S(0.35, 1.05, e*np.clip(d@U*1.5, 0, 1)**0.5)); (hx, hy), (sx, sy, *sr) = spark; hr = 0.118*shine
        for bx, by, br, ba in ((hx, hy, hr, 1), (sx, sy, hr*(sr[0] if sr else 0.42), 0.85)): c = mixc(c, np.ones(3), ba*S(br, br-0.028, np.hypot(x-bx, y-by)))
        return c, 0.0, 0.20
    m.add(Patch(B, ball, {'EyeL': 1.0}, cnt(11), cnt(24, 2), px, mirror=True, us=(np.linspace(0, 1, cnt(11)+1)**0.85), name='eye', ao=0.15, lod=(5, 12), lus=np.r_[np.array([0, pupil-0.05, pupil+0.05, 0.86, 1.0, 1.06])*size*0.92/math.radians(128), 0.62, 1])); hr = 0.118*shine
    rr, aa = np.meshgrid(np.linspace(0, 1, 4)*hr*0.95, np.linspace(0, TAU, 13), indexing='ij'); hx, hy = spark[0][0]+rr*np.cos(aa), spark[0][1]+rr*np.sin(aa); m.add(Patch(at+r*1.012*(hx[..., None]*GS+hy[..., None]*GU+np.sqrt(1-hx*hx-hy*hy)[..., None]*G), '#FFFFFF', {'EyeL': 1.0}, 2, 8, (4, 4), mirror=True, out=G, name='glint', ao=0.0, only='lod', lod=(1, 8)))
    # the rim: a turn round the axis times a rounded edge, then the way out onto the skin
    body = Skin(D); an = np.linspace(0, TAU, 73); ca, sa = np.cos(an), np.sin(an); side = ca[:, None]*Sx+sa[:, None]*U*oval; edge = curve([(-1.0, 0.985), (-1.6, 1.030), (0.2, 1+(lidr-1)*0.93), (2.6, lidr)], 13, 0.0); ot = np.linspace(0, 1, 25)[1:]
    def toward(th): th = np.radians(th); return nrm(np.cos(th)[..., None]*L+np.sin(th)[..., None]*side[:, None])
    probe = np.linspace(open_+4, open_+out, 33); pd = toward(np.tile(probe, (73, 1))); hp = body.hit(at, pd, 6*r); own = np.nan_to_num(hp[..., 0], nan=9*r); ND = dense_normals(D); nr = lambda h: ND[np.clip(np.round(np.nan_to_num(h[..., 1])*(D.shape[0]-1)).astype(int), 0, D.shape[0]-1), np.clip(np.round(np.nan_to_num(h[..., 2])*(D.shape[1]-1)).astype(int), 0, D.shape[1]-1)]
    pn = nr(hp); pn = pn*(np.sign(np.sum(pn*pd)) or 1); ok = ((at+pd*own[..., None])[..., 0] > 0.03*r) & np.isfinite(hp[..., 0]) & (pn@L > 0.25); lim = np.zeros(73)  # stop before the middle of the face and before the skin turns away ...
    for i in range(73): bad = np.nonzero(~ok[i])[0]; end = bad[0]-1 if len(bad) else len(probe)-1; high = np.nonzero(own[i] > 1.07*r)[0]; need = high[0]+5 if len(high) else len(probe)-1; lim[i] = probe[min(max(need, 12), len(probe)-1)] if end < need else probe[max(12, min(end, need+8))]  # ... but not before the skin covers the lids
    lim = ringblur(lim[:, None], 5)[:, 0]
    th = np.concatenate([np.tile(open_+edge[:, 0], (73, 1)), open_+2.6+(lim[:, None]-open_-2.6)*ot[None]], 1); dirs = toward(th); h = body.hit(at, dirs, 6*r); own = h[..., 0]; seen = np.isfinite(own); own = np.where(seen, own, lidr*r); own[:, len(edge)-2:] = ringblur(own[:, len(edge)-2:], 2); k = np.concatenate([np.zeros(len(edge)), S(0.05, 1, ot)])[None]; R = np.concatenate([np.tile(edge[:, 1]*r, (73, 1)), np.full((73, len(ot)), lidr*r)], 1); R = np.where(k > 0, R*(1-k)+own*k, R); R[:, len(edge):] = np.maximum(R[:, len(edge):], own[:, len(edge):]*1.003); R[:, len(edge):] = np.maximum(R[:, len(edge):], 1.05*r); R = np.concatenate([R[:, :len(edge)], ringblur(R, 1)[:, len(edge):]], 1); R[:, -4:] = np.minimum(R[:, -4:], own[:, -4:]*np.array([1.002, 0.998, 0.990, 0.975])); hoop = at+dirs*R[..., None]
    bu = np.where(seen, h[..., 1], np.nan); bv = np.where(seen, h[..., 2], np.nan)
    for q_ in (bu, bv): col = np.nanmean(q_); q_[~np.isfinite(q_)] = col
    BP = np.concatenate([(at+dirs*own[..., None]), nr(h), bu[..., None], bv[..., None]], -1); sg = np.sign(np.sum(BP[..., 3:6]*dirs)); BP[..., 3:6] *= sg; dk = H(lash); hoop[:, -5:] -= BP[:, -5:, 3:6]*(r*np.array([0, 0.004, 0.016, 0.040, 0.075]))[None, :, None]
    def there(k): g = resample(BP, k.u[:, 0], k.v[0]); return g[..., :3], nrm(g[..., 3:6]), np.clip(g[..., 6], 0, 1), vmap(np.clip(g[..., 7], 0, 1))
    def under(k): q = Q(); q.P, q.N, q.u, q.v = there(k); q.P = k.P if spot else q.P; c = skin(q); return c if isinstance(c, tuple) else (c, 0.0, 0.36)  # the body's own paint at the same place
    LO = H(low) if low else None
    def rimc(k):
        d = nrm(k.P-at); x, y = -(d@Sx), d@U; o = np.degrees(np.arccos(np.clip(d@L, -1, 1)))-open_; n = np.maximum(np.hypot(x, y), 1e-6); tp = S(-0.35, 0.45, y/n); w = line[1]*(0.55+0.95*tp); w = w if rest is None else w*S(rest+16, rest+4, np.degrees(np.arctan2(y, d@L)))-0.5*S(rest+4, rest+16, np.degrees(np.arctan2(y, d@L))); b_ = under(k); g = S(w-0.35, w+0.35, o); c = deepen(b_[0], sock*np.exp(-((o-5.5)/4.5)**2)*(0.25+0.75*tp)); return mixc(mixc(LO if LO is not None else deepen(deepen(b_[0], 1), 0.75), dk, 0.30+0.70*tp), c, g), b_[1]*S(4, 14, o), b_[2]*g+0.30*(1-g)
    rim = m.add(Patch(hoop, rimc, W or {head: 1.0}, cnt(36, 2), 11, ringpx, mirror=True, out=dirs, name='rim', ao=ao, us=np.linspace(0, 1, cnt(36, 2)+1), vs=[0, .055, .13, .22, .31, .335, .40, .50, .62, .76, .89, 1], lus=np.linspace(0, 1, 17), lvs=[0, .16, .27, .335, .55, 1], under=lambda k: there(k)[1:])); tk = np.concatenate([np.zeros(len(edge)), S(0.0, 0.7, ot)])[None, :, None]; rim.ND = nrm(rim.ND*(1-tk)+BP[..., 3:6]*tk)
    d = D-at; n = np.linalg.norm(d, axis=-1); w = S(open_+clear, open_+clear-7, np.degrees(np.arccos(np.clip((d@L)/np.maximum(n, 1e-9), -1, 1))))*(D[..., 0] > 0); D = at+d*(1+(np.minimum(n, 0.92*r)/np.maximum(n, 1e-9)-1)*w)[..., None]
    LI = under if lidc is None else lidc if callable(lidc) else (lambda k, c=H(lidc): np.broadcast_to(c, k.P.shape)); tone = None
    if lidc is None: q = Q(); g = BP[4:33, -6].mean(0); q.P, q.N, q.u, q.v = g[None, None, :3], nrm(g[None, None, 3:6]), g[None, None, 6], vmap(g[None, None, 7]); tone = skin(q); tone = (tone[0] if isinstance(tone, tuple) else tone)[0, 0]; LI = lambda k: np.broadcast_to(tone, k.P.shape)
    e0u = open_+7 if rest is None else rest; e0d = open_+7; lr = 1.03
    for bone, sg, e0 in (('LidUL', 1, e0u), ('LidDL', -1, e0d)):
        lo = np.linspace(-1, 1, 65)*math.radians(64); prof = curve([(0.985, 0.02), (1.005, -0.015), (lr, 0.0), (lr*1.004, 0.05), (lr, 0.25), (lr*0.998, 0.5), (lr*0.99, 0.8), (lr*0.97, 1.12)], 41, 0.008, cols=[1]); el = math.radians(e0)+prof[:, 1][:, None]*np.ones(65)[None]; rr = 1+(prof[:, 0][:, None]-1)*(1-0.6*np.abs(np.sin(lo))**6)[None]
        dE = Sx*np.sin(lo)[None, :, None]+np.cos(lo)[None, :, None]*(L*np.cos(el)[..., None]+U*sg*np.sin(el)[..., None]); own_ = body.hit(at, dE, 6*r)[..., 0]; far_ = np.degrees(np.arccos(np.clip(dE@L, -1, 1))) > open_+15; rr = np.where(far_ & np.isfinite(own_), np.minimum(rr, np.maximum(1.012, 0.982*np.nan_to_num(own_, nan=9.0)/r)), rr); E = at+r*rr[..., None]*dE
        def lp(k, sg=sg): base = LI(k); base = base[0] if isinstance(base, tuple) else base; w = 0.085 if sg > 0 else 0.055; return mixc(dk, base*0.97, S(w, w+0.02, k.u)), 0.0, 0.34
        m.add(Patch(E, lp, {bone: 1.0}, 8, cnt(18, 2), (48, 80), mirror=True, out=nrm(E-at), name='lid', ao=0.0, us=[0, .03, .06, .10, .17, .30, .52, .78, 1], lod=(3, 8)))
    def ray(an, t_, up=0.0):  # a point on the rim or the skin next to it: an = 0 behind the eye, pi/2 above it, pi in front
        x = ((math.pi-an) % TAU)/TAU*72; i = int(x) % 72; f = x-int(x); rr_ = (1-f)*np.interp(t_, th[i], R[i])+f*np.interp(t_, th[i+1], R[i+1]); far_ = t_ > open_+7; t_ = math.radians(t_); d_ = math.cos(t_)*L+math.sin(t_)*(-math.cos(an)*Sx+math.sin(an)*U*oval); hit_ = body.hit(at, d_[None], 6*r)[0, 0] if far_ else np.nan; rr_ = max(rr_, hit_*1.004) if np.isfinite(hit_) else rr_; return at+(rr_+up*r)*d_
    if line[0]:  # the upper lash line is a real edge; it runs over the eye and leaves it behind as a small flick
        hv = line[0]/3.6; path = [ray(x, open_+0.9, 0.012) for x in np.linspace(2.65, 0.62, 12)]; path += [ray(0.50, open_+2+6*flick, 0.016), ray(0.52, open_+3+20*flick, 0.02+0.05*flick)] if flick < 0.6 else [ray(0.48, open_+3.5, 0.014), ray(0.37, open_+8, 0.02), ray(0.30, open_+15*flick, 0.022), ray(0.29, open_+23*flick, 0.022)]; long_ = [0.012, 0.024, 0.036, 0.045, 0.051, 0.056, 0.058, 0.058, 0.052, 0.034, 0.006]
        m.add(Patch(tube(path, cap([0.010*r, 0.022*r*hv, 0.034*r*hv, 0.043*r*hv, 0.049*r*hv, 0.053*r*hv, 0.054*r*hv, 0.046*r*hv, 0.026*r*hv, 0.008*r] if flick < 0.6 else [v*r*hv for v in long_], 0.05), 129, 13, up=L), lash, {head: 1.0}, cnt(24), max(5, cnt(7)), (64, 16), mirror=True, name='lash', ao=0.1, rough=0.3, lod=(8, 4)))
        for w in range(wing): x = 0.62+0.34*w; m.add(Patch(tube([ray(x, open_+1, 0.0), ray(x-0.05, open_+8, 0.03), ray(x-0.02, open_+15, 0.10)], cap([0.046*r, 0.038*r, 0.022*r, 0.008*r], 0.15), 33, 11, up=L), lash, {head: 1.0}, 7, 5, (16, 12), mirror=True, name='lash', ao=0.1, rough=0.3, lod=(3, 3)))
    if brow:  # a soft ridge above the eye that can frown and wonder
        bc, bt, bl = brow; m.bones_(('BrowL', head, at+U*r*1.1+L*r*0.4)); b = [ray(x, open_+bl+4*math.sin((x-0.5)*1.5), 0.0) for x in np.linspace(0.25, 2.75, 9)]; m.add(Patch(tube(b, cap([bt*r*0.7, bt*r, bt*r*1.1, bt*r, bt*r*0.7], 0.22, 0.18), 97, 21, up=L), bc if callable(bc) else (lambda k, c=H(bc): (lift(np.broadcast_to(c, k.P.shape), 0.25*S(0.2, 0.9, k.N@U)), 0.0, 0.32)), {'BrowL': 1.0}, 14, 8, (72, 32), mirror=True, name='brow', ao=0.5, lod=(6, 5)))
    m.eyes = dict(side=Sx, up=U, look=L, r=r, at=at, close=(e0u+7, e0d-9)); return D

# -- mouths ------------------------------------------------------------------------------------------------------------------
def pout(m, at, fwd, wide, high, lip, inner, thick=(0.10, 0.09), bow=0.35, open_=1.0, head='Head', jaw='Jaw', px=(160, 48), corner=0.45, smile=0.0, rough=0.26):
    """Full lips round a small opening: a closed roll that is thickest in the middle of each lip, with a cupid's bow above."""
    at = V(at); f = norm(fwd); sx = V(1, 0, 0); up = np.cross(sx, f); up = up if up[2] > 0 else -up; a = np.linspace(0, TAU, 129); ca, sa = np.cos(a), np.sin(a); mid = lambda w: np.exp(-((a-math.pi/2)/w)**2)  # a = 0 at the left corner, pi/2 above
    th = np.where(sa > 0, thick[0], thick[1])*(corner+(1-corner)*np.abs(sa)**0.8); fw = 0.10*wide*(1-np.abs(ca)**2)-0.22*wide*np.abs(ca)**3
    ox, oz = (wide+thick[0]*corner)*ca, (high*open_**0.5+np.where(sa > 0, thick[0], thick[1]))*sa*(1-0.20*bow*mid(0.34)); ix, iz = (wide-0.8*thick[0]*corner)*ca, np.maximum(high-np.where(sa > 0, thick[0], thick[1]), 0.02)*open_*sa*(1-0.75*bow*mid(0.42)); sm = smile*np.abs(ca)**2
    O_, I_ = (at+x[:, None]*sx+(z+sm)[:, None]*up+fw[:, None]*f for x, z in ((ox, oz), (ix, iz))); C = (O_+I_)/2; hw = (O_-I_)/2; b = np.linspace(0, TAU, 37); D = C[:, None]+np.cos(b)[None, :, None]*hw[:, None]+np.sin(b)[None, :, None]*f*th[:, None, None]; xc, zc = (ox+ix)/2, (oz+iz)/2+sm; LC, IC = H(lip), H(inner)
    def paint(k): b_ = k.v*TAU; ins = np.cos(b_); c = np.broadcast_to(LC, k.P.shape); c = deepen(c, 0.55*S(-0.2, -0.95, ins)); c = mixc(c, IC, S(-0.72, -0.97, ins)*0.9); c = lift(c, 0.30*np.exp(-((b_-1.35)/0.45)**2)*np.abs(np.sin(k.u*TAU))**0.6); return c, 0.0, rough
    lw = lambda P, u, v: (lambda k: {jaw: k, head: 1-k})(S(0.25, -0.35, np.sin(u*TAU))); m.add(Patch(D, paint, lw, 40, 12, px, name='lips', ao=0.8, out=(D-C[:, None]), lod=(16, 6)))
    rr = np.linspace(0, 1, 13); B = at+(rr[:, None, None]*(xc[None, :, None]*sx+zc[None, :, None]*up)*1.05)-f*(0.62*wide*(1-rr**2))[:, None, None]+fw[None, :, None]*f*rr[:, None, None]
    m.add(Patch(B, lambda k: (mixc(IC*0.42, IC, S(0.06, 0.52, k.u)), 0.0, 0.4), lw, 5, 24, (24, 48), name='throat', ao=1.0, out=f, lod=(2, 10)))

# -- surface patterns --------------------------------------------------------------------------------------------------------
def spots(P, pts, soft=0.012, squash=None):  # signed coverage 0..1 and distance to the nearest rim
    best = np.full(P.shape[:-1], 9.0)
    for x, y, z, r in pts: best = np.minimum(best, np.linalg.norm(P-V(x, y, z), axis=-1)-r)
    return S(soft, -soft, best), best
def scales(a, b, size=1.0, over=1.18):
    """Overlapping scales on a flat map (a runs from head to tail, b round the body, both in scale widths). Returns dome 0..1, rim 0..1, id."""
    a, b = np.asarray(a, float), np.asarray(b, float); hit = np.zeros(a.shape, bool); dome = np.zeros(a.shape); rim = np.zeros(a.shape); ia, ib = np.zeros(a.shape), np.zeros(a.shape); row = np.floor(a/0.62)
    for k in (-2, -1, 0, 1):  # the row nearest to the head lies on top
        i = row+k; o = (i % 2)*0.5
        for dj in (0, 1):
            j = np.floor(b-o)+dj; ca, cb = i*0.62, j+o; d = np.hypot((a-ca)*0.86, (b-cb)*1.0); near = np.abs(b-cb) <= 0.5001; inn = (d < 0.62*over) & near & (a >= ca-0.02) & ~hit; dome[inn] = 1-(d[inn]/(0.62*over)); rim[inn] = S(0.70, 0.96, d[inn]/(0.62*over)); ia[inn], ib[inn] = i[inn], j[inn]; hit |= inn
    return dome, rim, ia, ib
def arcs(D):  # length along the body for every u, and half girth for every u, for patterns that keep their size
    c = np.linalg.norm(np.diff(D.mean(1), axis=0), axis=1); g = np.linalg.norm(np.diff(D, axis=1), axis=-1).sum(1); return np.r_[0, np.cumsum(c)], g

# -- finishing ---------------------------------------------------------------------------------------------------------------
def fit_atlas(ps, W_, H_):  # the largest common scale that still fits
    base = {id(p): p.px for p in ps}; k = min(2.4, math.sqrt(0.97*W_*H_/sum(p.px[0]*p.px[1] for p in ps if p.twin is None)))
    while k > 0.3:
        for p in ps: p.px = tuple(max(4, int(round(q*k))) for q in base[id(p)])
        try: return pack(ps, W_, H_), k
        except AssertionError: k *= 0.985
    raise RuntimeError('atlas')
def pack(ps, W_, H_, gap=3):
    """Rectangles into the atlas: the free space is kept as overlapping rectangles, every piece goes where the least is left over."""
    free = [(gap, gap, W_-gap, H_-gap)]; used = 0
    for p in sorted([p for p in ps if p.twin is None], key=lambda p: -p.px[0]*p.px[1]):
        w, h = p.px[0]+gap, p.px[1]+gap; fit = [(min(x1-x0-w, y1-y0-h), max(x1-x0-w, y1-y0-h), x0, y0) for x0, y0, x1, y1 in free if x1-x0 >= w and y1-y0 >= h]
        assert fit, f'atlas {W_}x{H_} is full at {p.name} {p.px}, {used/(W_*H_):.0%} used'
        _, _, x, y = min(fit); p.rect = (x, y, *p.px); used += w*h; new = []
        for x0, y0, x1, y1 in free:
            if x >= x1 or x+w <= x0 or y >= y1 or y+h <= y0: new.append((x0, y0, x1, y1)); continue
            new += [r for r in ((x0, y0, x, y1), (x+w, y0, x1, y1), (x0, y0, x1, y), (x0, y+h, x1, y1)) if r[2]-r[0] > gap and r[3]-r[1] > gap]
        new = list(set(new)); free = [r for r in new if not any(o != r and o[0] <= r[0] and o[1] <= r[1] and o[2] >= r[2] and o[3] >= r[3] for o in new)]
    for p in ps:
        if p.twin is not None: p.rect = p.twin.rect
    return used
def shell(ps, lod=False):  # every vertex and triangle of the animal, both sides
    VV, F, N, U, W, own, base = [], [], [], [], [], [], 0
    for k, p in enumerate(ps):
        P, n, f, u, v = p.mesh(*((p.lu, p.lv) if lod else (p.us, p.vs))); w = p.skin(P, u, v)
        for sg in ((1, -1) if p.mirror else (1,)):
            VV.append(P*V(sg, 1, 1)); N.append(n*V(sg, 1, 1)); F += [tuple(i+base for i in (q if sg > 0 else q[::-1])) for q in f]; U.append(np.stack([u, v], 1)); W += w if sg > 0 else [{LR(b): x for b, x in r.items()} for r in w]; own.append(np.full(len(P), k)); base += len(P)
    return np.vstack(VV), F, np.vstack(N), np.vstack(U), W, np.concatenate(own)
_DIR = None
def soften(a, k=2):
    for _ in range(k): b = np.pad(a, 1, 'edge'); a = (4*b[1:-1, 1:-1]+2*(b[:-2, 1:-1]+b[2:, 1:-1]+b[1:-1, :-2]+b[1:-1, 2:])+b[:-2, :-2]+b[2:, 2:]+b[:-2, 2:]+b[2:, :-2])/16
    return a
def shadow(tree, P, N, far, rays=48, off=0.012):  # open sky share, cosine weighted
    global _DIR
    if _DIR is None: rng = np.random.default_rng(3); u, a = (np.arange(rays)+0.5)/rays, np.arange(rays)*2.39996; r = np.sqrt(u); _DIR = np.stack([r*np.cos(a), r*np.sin(a), np.sqrt(1-u)], 1)
    out = np.ones(len(P))
    for i, (p, n) in enumerate(zip(P, N)):
        t = norm(np.cross(n, (0, 0, 1) if abs(n[2]) < 0.9 else (1, 0, 0))); b = np.cross(n, t); o = Vector(p+n*far*off); s = 0.0
        for d in _DIR@np.stack([t, b, n]):
            h = tree.ray_cast(o, Vector(d), far)
            if h[0] is not None: s += 1-(h[3]/far)**0.8
        out[i] = 1-s/len(_DIR)
    return out
def sky(m, ps):
    """Open sky of every patch. The body is taken as it was before room for the eyes was cut into it, and what lies on the skin borrows the skin's light."""
    body = next((p for p in ps if p.name == 'body'), None); m.skinpatch = body; S0 = getattr(m, 'solid', None); solid = body
    if body is not None and S0 is not None: solid = copy.copy(body); solid.D = full(S0) if m.whole else S0; solid.ND = (dense_normals(solid.D, body.half) if getattr(m, 'solidN', None) is None else m.solidN)*body.sgn; body.ND = solid.ND
    seam = getattr(m, 'seam', None); cast = lambda p: solid if p is body else p
    if seam:  # a cut body (jawcut): light falls on it as if it were still whole, and beside the cut it keeps the whole body's normals
        n_, w_ = seam['body']; solid.ND = nrm(solid.ND*(1-w_[..., None])+n_*w_[..., None]); body.ND = solid.ND; hull = copy.copy(body); hull.D, hull.ND, hull.us, hull.vs = seam['hull'], seam['n'], adapt(seam['hull'], 0, 60), adapt(seam['hull'], 1, 30); hull.name = 'hull'; cast = lambda p: hull if p is body else p
    hide = ('rim', 'lash', 'lid', 'eye', 'brow', 'glint', 'lips', 'throat', 'tongue'); T0 = shell([cast(p) for p in ps if p.name not in hide and p.under is None and not (seam and p.name == 'jaw')]); tree = BVHTree.FromPolygons([Vector(v) for v in T0[0]], T0[1]); far = 0.26*np.ptp(T0[0][:, 2])*getattr(m, 'aofar', 1.0)
    for p in ps:
        if p.under is not None: p.sky = None; continue
        q = solid if p is body else p
        if seam and p is body: r_, d_, n_ = seam['roof']; q = copy.copy(solid); q.D, q.ND = np.where(r_[..., None], d_, solid.D), np.where(r_[..., None], n_, solid.ND)
        if seam and p.name == 'jaw': q = copy.copy(p); q.D, q.ND = seam['jaw']
        au, av = np.linspace(0, 1, min(65, 3*len(p.us))), np.linspace(0, 1, min(65, 3*len(p.vs))); P, Nn = q.grid(au, av); k = soften(shadow(tree, P.reshape(-1, 3), Nn.reshape(-1, 3), far, off=getattr(p, 'off', 0.07 if p.fixed else 0.014)).reshape(len(au), len(av)))
        if np.abs(p.D[:, 0]-p.D[:, -1]).max() < 1e-6: e = (k[:, 0]+k[:, -1])/2; k[:, 0] = k[:, -1] = e
        p.sky = k[..., None]
def light(m, p, q):  # the sky and the normal the painted light works with
    if p.under is not None: q.NL, u, v = p.under(q); q.sky = np.clip(sample(m.skinpatch.sky, u, v)[..., 0], 0, 1)
    else: q.NL = q.N; q.sky = np.clip(resample(p.sky, q.u[:, 0], q.v[0])[..., 0], 0, 1)
def paint_all(m, ss=2):
    W_, H_ = m.atlas; al = [p for p in m.patches if p.layer == 'body']; ps = [p for p in al if p.only != 'lod']; used, m.info['pixels'] = fit_atlas(ps, W_, H_); C = np.zeros((H_, W_, 3)); N = np.zeros((H_, W_, 3)); N[..., 2] = 1; R = np.full((H_, W_), 0.5); fill = np.zeros((H_, W_), bool); sky(m, al)
    for p in ps:
        if p.twin is not None: continue
        x, y, w, h = p.rect; us, vs = (np.arange(w*ss)+0.5)/(w*ss), (np.arange(h*ss)+0.5)/(h*ss); q = p.q(us, vs); light(m, p, q); c, ht, ro = p.colour(q); c = finish_colour(c, q, p.ao, m)
        P = q.P; du = np.linalg.norm(np.gradient(P, axis=0), axis=-1); dv = np.linalg.norm(np.gradient(P, axis=1), axis=-1); hu = np.gradient(ht, axis=0)/np.maximum(du, 1e-5); hv = np.gradient(ht, axis=1)/np.maximum(dv, 1e-5); k = p.relief; hu, hv = np.clip(hu*k, -1.3, 1.3), np.clip(hv*k, -1.3, 1.3)
        n = nrm(np.stack([-hu, hv, np.ones_like(hu)], -1))  # v runs down the picture
        down = lambda a: a.reshape(w, ss, h, ss, -1).mean((1, 3)).transpose(1, 0, 2)[::-1]; ys = slice(y, y+h); xs = slice(x, x+w); C[ys, xs] = np.clip(down(c), 0, 1); N[ys, xs] = nrm(down(n)); R[ys, xs] = down(ro[..., None])[..., 0]; fill[ys, xs] = True
    def spread(a, f, k=4):
        a, f = a.copy(), f.copy()
        for _ in range(k):
            acc = np.zeros_like(a); cnt = np.zeros(f.shape)
            for s_ in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)): g = np.roll(f, s_, (0, 1)); acc += np.roll(a, s_, (0, 1))*g[..., None]; cnt += g
            w = ~f & (cnt > 0); a[w] = acc[w]/cnt[w][:, None]; f |= w
        a[~f] = a[f].mean(0); return a
    C = spread(C, fill); N = nrm(spread(N, fill)); R = spread(np.repeat(R[..., None], 3, -1), fill); half = lambda a: a.reshape(a.shape[0]//2, 2, a.shape[1]//2, 2, -1).mean((1, 3)); m.maps = dict(Color=C, Normal=nrm(half(N))*0.5+0.5, Rough=half(half(R))); m.info['atlas'] = [W_, H_]; m.info['fill'] = round(float(fill.mean()), 3); m.info['maps'] = {}
    for key, im in m.maps.items():
        st = 4 if key == 'Color' else 4 if key == 'Normal' else 16; a = np.clip(np.round(np.clip(im, 0, 1)*255/st)*st, 0, 255).astype(np.uint8)[::-1]; m.info['maps'][key] = kit.pack(os.path.join(ROOT, 'assets', 'mesh', f'{m.name}.{key}'), np.uint16([a.shape[1], a.shape[0]]).tobytes()+(a.tobytes() if key != 'Rough' else a[..., 0].tobytes()))
def finish_colour(c, q, ao, m):  # soft painted light, the same for the atlas and for the vertex-coloured light copy
    k = (1-q.sky)*ao; c = deepen(c, 0.80*np.clip(k*1.2-0.10, 0, 1)); nz = q.NL[..., 2]; c = deepen(c, 0.22*S(0.1, -1.0, nz)*ao); return np.clip(lift(c, 0.08*S(0.35, 1.0, nz)*ao), 0, 1)
def around(t, k):  # k places round every value, half way to its neighbours: a corner of the light copy carries the mean of its surroundings
    if k == 1: return t
    t = np.asarray(t, float); e = np.r_[t[0], (t[1:]+t[:-1])/2, t[-1]]; f = (np.arange(k)+0.5)/k; return np.maximum.accumulate((e[:-1, None]+(e[1:]-e[:-1])[:, None]*f[None]).ravel()+np.arange(len(t)*k)*1e-9)
def agree(P, F, N, least=0.12, turns=8):
    """The shading normals come from the smooth shape. Where a big triangle bridges a tight fold (the depth of a mouth, the root of a lip) they would look
    away from it; there, and only there, they lean towards the faces round the point."""
    T = np.array([t for f in F for t in ((f[0], f[i], f[i+1]) for i in range(1, len(f)-1))]); n = np.cross(P[T[:, 1]]-P[T[:, 0]], P[T[:, 2]]-P[T[:, 0]]); a = np.linalg.norm(n, axis=1); on = a > 1e-10; T, n, a = T[on], n[on]/a[on, None], a[on]; N = N/np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); w = np.sqrt(a/a.mean())
    for _ in range(turns):
        d = np.einsum('ij,ij->i', n, N[T].mean(1)); bad = d < least
        if not bad.any(): break
        add = np.zeros_like(N)
        for k in range(3): e = np.einsum('ij,ij->i', n[bad], N[T[bad, k]]); np.add.at(add, T[bad, k], n[bad]*(np.maximum(0.35-e, 0)*np.minimum(w[bad], 1.5))[:, None])
        N = N+0.7*add; N = N/np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    return N
def objects(m, ps, name, lod=False, painted=True):
    VV, F, N, U, W, own = shell(ps, lod); N = agree(VV, F, N); G = m.G; me = bpy.data.meshes.new(name); me.from_pydata((VV*G).tolist(), [], F); ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob); at = me.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER'); li = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', li); col = np.ones((len(VV), 3))
    if not painted:
        o = 0
        for p in ps:
            us, vs = (p.lu, p.lv) if lod else (p.us, p.vs); wide = lod and p.layer == 'body'; K = 5 if wide else 1; q = p.q(around(us, K), around(vs, K)); c = p.colour(q)[0]
            if p.layer == 'body': light(m, p, q); c = finish_colour(c, q, p.ao, m)
            c = np.clip(c, 0, 1); c = c.reshape(len(us), K, len(vs), K, 3).mean((1, 3)) if wide else c; n = c.shape[0]*c.shape[1]
            for _ in range(2 if p.mirror else 1): col[o:o+n] = c.reshape(-1, 3); o += n
    at.data.foreach_set('color_srgb', np.c_[col[li], np.ones(len(li))].ravel())
    if painted:
        W_, H_ = m.atlas; r = np.array([p.rect for p in ps], float)[own]; uv = np.stack([(r[:, 0]+U[:, 0]*r[:, 2])/W_, (r[:, 1]+(1-U[:, 1])*r[:, 3])/H_], 1); l = me.uv_layers.new(name='UV'); l.data.foreach_set('uv', uv[li].ravel())
    me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); me.normals_split_custom_set_from_vertices(N.tolist())
    for b in m.bones: ob.vertex_groups.new(name=b[0])
    for i, w in enumerate(W):
        for k, x in limit4(w): ob.vertex_groups[k].add([i], x, 'REPLACE')
    return ob
def skinmat(m):
    mt = bpy.data.materials.new(m.name+'Skin'); mt.use_nodes = True; mt.use_backface_culling = True; nt = mt.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Specular IOR Level'].default_value = 0.22
    for k, sock in (('Color', 'Base Color'), ('Rough', 'Roughness')): t = nt.nodes.new('ShaderNodeTexImage'); t.image = image(f'{m.name}_{k}', m.maps[k]); nt.links.new(t.outputs[0], b.inputs[sock])
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = image(f'{m.name}_Normal', m.maps['Normal']); q = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(t.outputs[0], q.inputs['Color']); nt.links.new(q.outputs[0], b.inputs['Normal']); return mt
def rooted(W, hold, a=0.02, b=0.32):  # the foot of a fin belongs to the body it grows from, so it never lifts off when the fin turns
    def w(P, u, v):
        k = S(a, b, np.asarray(u, float)); full_ = lambda x: np.broadcast_to(np.asarray(x, float), k.shape); o = {n: full_(x)*k for n, x in (W(P, u, v) if callable(W) else W).items()}
        for n, x in (hold(P, None, None) if callable(hold) else hold if isinstance(hold, dict) else {hold: 1.0}).items(): o[n] = o.get(n, 0)+full_(x)*(1-k)
        return o
    return w
def finish(m):
    hold = getattr(m, 'hold', None) or next((p.W for p in m.patches if p.name == 'body'), None)
    for p in m.patches:
        if getattr(p, 'fin', False) and hold is not None: p.W = rooted(p.W, hold); p.fin = False
    al = [p for p in m.patches if p.layer == 'body']; ps = [p for p in al if p.only != 'lod']; gl = [p for p in m.patches if p.layer != 'body']; VV = shell(ps)[0]; long = float(np.ptp(VV[:, 1])); m.G = m.fit/max(long, float(np.ptp(VV[:, 2])) if getattr(m, 'tall', False) else 0) if m.fit else 1.0; paint_all(m)
    assert len(m.bones) < 120, len(m.bones); m.bones = [(b, p, V(at)*m.G) for b, p, at in m.bones]; obs = {'body': objects(m, ps, m.name)}; m.info['body'] = kit.export_mesh(obs['body'], m.bones, m.name); obs['body'].data.materials.append(skinmat(m)); paint = kit.paint_material()
    if gl:
        obs['glow'] = objects(m, gl, m.name+'.glow', painted=False); m.info['glow'] = kit.export_mesh(obs['glow'], m.bones, m.name+'.glow'); g = bpy.data.materials.new(m.name+'Glow'); g.use_nodes = True; nt = g.node_tree; b = nt.nodes['Principled BSDF']; a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; nt.links.new(a.outputs['Color'], b.inputs['Emission Color']); b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Specular IOR Level'].default_value = 0.0; b.inputs['Emission Strength'].default_value = 1.0; g.use_backface_culling = True; obs['glow'].data.materials.append(g)
    low = objects(m, al, m.name+'.lod1', lod=True, painted=False); low.data.materials.append(paint); m.info['lod1'] = kit.export_mesh(low, m.bones, m.name+'.lod1'); low.hide_render = True; low.hide_set(True); m.low = low
    arm = bpy.data.armatures.new(m.name+'Rig'); rig = bpy.data.objects.new(m.name+'Rig', arm); bpy.context.collection.objects.link(rig); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
    for n, par, at in m.bones: e = arm.edit_bones.new(n); e.head = at; e.tail = at+V(0, 0.12*max(m.G, 0.3), 0); e.roll = 0; e.parent = arm.edit_bones[par] if par else None
    bpy.ops.object.mode_set(mode='OBJECT'); arm.display_type = 'STICK'
    for o in [*obs.values(), low]: md = o.modifiers.new('Armature', 'ARMATURE'); md.object = rig; o.parent = rig
    obs['rig'] = rig; G = m.G; run = lambda fn: (lambda t, u: {b: (q, None if l is None else tuple(float(x)*G for x in l)) for b, (q, l) in fn(t, u).items()}); m.clips = {k: (a, b, run(f)) for k, (a, b, f) in m.clips.items()}; m.info['bones'] = len(m.bones)
    if m.clips: m.info['clipBytes'] = kit.bake_clips(m, rig); m.info['clips'] = {k: round(v[0], 2) for k, v in m.clips.items()}; rig.animation_data.action = None
    lo, hi = kit.bounds({k: v for k, v in obs.items() if k != 'rig'}); m.info['size'] = [round(float(x), 2) for x in hi-lo]; m.low_hi = (lo, hi); return obs, m.info

# Long flowing fins in layers, as on a veil tail. Every petal is a strip between two outlines read off the board (cross-sections from the
# foot to the tip). Its paint is lifted from the board along the strip; where another petal covers it, it is filled in from what shows
# of the same strip and gets darker towards the foot.
#   blender -b --factory-startup -P blender/petals.py -- d04      writes blender/paint/d04.npz and the check picture build/fish/d04_flow.jpg
import os, sys, math, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from fishbits import *
from fishbits import St
import fishkit as fk

def read(text): return [tuple(float(x) for x in a.split(',')) for a in text.split()]
def flow(secs, n, k):
    """Picture places of a strip: rows from the foot to the tip, columns from the leading to the trailing outline."""
    S = np.array(secs, float)[:, :4]; C = curve(np.c_[(S[:, :2]+S[:, 2:])/2, S], n, 0.008, smooth=True, cols=[0, 1]); v = np.linspace(0, 1, k)[None, :, None]; return C[:, None, 2:4]*(1-v)+C[:, None, 4:6]*v
def put(X, px, py, x):
    """X() for whole arrays."""
    q = ((px-X.cx)/X.K)[..., None]*X.R_+((X.cy-py)/X.K)[..., None]*X.U_; w = (x-q[..., 0])/(X.cam[0]-q[..., 0]/X.far); return X.mid+q*(1-w/X.far)[..., None]+X.cam*w[..., None]
_tabs = {}
def table(key, name):
    if key not in _tabs: z = np.load(os.path.join(HERE, 'paint', key+'.npz')); _tabs[key] = {k: z[k] for k in z.files}
    return _tabs[key][name].astype(float)/255
def gauss(A, s, axis):  # blur along one axis, ends held
    if s <= 0: return A
    r = max(1, int(math.ceil(3*s))); w = np.exp(-0.5*(np.arange(-r, r+1)/s)**2); w /= w.sum(); p = [(0, 0)]*A.ndim; p[axis] = (r, r); return np.apply_along_axis(lambda a: np.convolve(a, w, 'valid'), axis, np.pad(A, p, 'edge'))
def lifted(key, name, rough=0.34, rise=0.0045, tone=None):
    """Painter of a petal: the colours lifted from the board; what is light there stands up a little, what is dark lies in a groove."""
    C = T = table(key, name); L = T@np.array([.30, .59, .11]); R = np.clip((L-gauss(L, L.shape[1]*0.13, 1))/0.10, -1, 1); R = gauss(gauss(R, 1.5, 0), 0.7, 1)[..., None]
    def f(q): c = np.clip(sample(C, q.u, q.v), 0, 1); c = tone(c, q) if tone else np.concatenate([unlit(c)[..., :2], c[..., 2:]], -1); return c, rise*sample(R, q.u, q.v)[..., 0]*St(0, .08, q.u)*St(1, .90, q.u)*St(0, .10, q.v)*St(1, .90, q.v), rough
    return f
def petal(m, X, name, secs, xs, W, paint, nr=12, cols=5, px=(200, 44), bow=0.07, twist=0.03, t=(0.018, 0.008), lod=(4, 2), mirror=False, ao=0.0, rough=0.30):
    """Both faces of a strip. xs = [(way from the foot 0..1, how far its middle stands off the middle plane)...], bow = how far the middle of the
    strip bulges towards the camera (share of its width), twist = how much nearer its leading edge lies than its trailing one."""
    n, k = 61, 25; G = flow(secs, n, k); u, v = np.linspace(0, 1, n), np.linspace(0, 1, k); w = np.linalg.norm(G[:, -1]-G[:, 0], axis=-1)/X.K; a = np.array(xs, float); x0 = curve([(p, q) for p, q in a], 201, 0.01, smooth=True, cols=[0]); x0 = np.interp(u, x0[:, 0], x0[:, 1])
    x = x0[:, None]+twist*np.minimum(1, w/0.30)[:, None]*(1-2*v)[None]+bow*w[:, None]*(1-(2*v-1)**2)[None]; D = put(X, G[..., 0], G[..., 1], x); N = dense_normals(D); N = N*(np.sign(np.sum(N*X.cam)) or 1); N = calm(N)
    e = np.sqrt(np.clip(np.minimum(np.minimum(v, 1-v)[None]/0.07, (1-u)[:, None]/0.05), 0, 1)); T = np.minimum(t[0]*(1-u)**1.3+t[1], 0.30*w+0.001)[:, None]*e; ed = {3: [0, .32, .68, 1], 4: [0, .22, .5, .78, 1], 5: [0, .06, .34, .66, .94, 1], 6: [0, .05, .27, .5, .73, .95, 1], 7: [0, .045, .22, .41, .59, .78, .955, 1]}[cols]
    us = adapt(D, 0, nr, 0.70); us = np.unique(np.r_[us, 1-(1-us[-2])*0.45]); one = Patch(D+N*T[..., None], paint, W, nr, cols, px, mirror=mirror, out=N, us=us, vs=ed, rough=rough, ao=ao, name=name, lod=lod, fixed=True); two = Patch(D-N*T[..., None], paint, W, nr, cols, px, mirror=mirror, out=-N, us=us, vs=ed, rough=rough, twin=one, ao=ao, name=name, lod=lod, fixed=True)
    for q, s in ((one, 1), (two, -1)): fk.upright(q, N*s, 1.0); q.lv = np.array([0, .5, 1.0]) if lod[1] == 2 else np.array([0, .30, .70, 1.0]); q.fin = False
    m.add(one, two); return one, two
def spine_of(X, secs, xs, at):
    """Places on the middle line of a petal, for its bones."""
    G = flow(secs, 101, 3)[:, 1]; a = np.array(xs, float); return [put(X, G[int(round(p*100)), 0], G[int(round(p*100)), 1], float(np.interp(p, a[:, 0], a[:, 1]))) for p in at]

# -- lifting the paint -----------------------------------------------------------------------------------------------------
def fill(poly, W, H):  # even-odd raster of a closed outline
    P = np.vstack([poly, poly[:1]]); ins = np.zeros((H, W), bool); xs = np.arange(W)+.5
    for (x0, y0), (x1, y1) in zip(P[:-1], P[1:]):
        if y0 == y1: continue
        ys = np.arange(H)+.5; j = np.nonzero((ys >= min(y0, y1)) & (ys < max(y0, y1)))[0]; xi = x0+(ys[j]-y0)*(x1-x0)/(y1-y0); ins[j] ^= xs[None] < xi[:, None]
    return ins
def grow(M, r):
    out = M.copy()
    for a in range(-r, r+1):
        for b in range(-r, r+1):
            if a*a+b*b <= r*r+.5: out |= np.roll(np.roll(M, a, 0), b, 1)
    return out
def outline(secs, n=161): G = flow(secs, n, 2); return np.vstack([G[:, 0], G[::-1, 1]])
def lift(pic, box, size, order, secs, hull, n=56, k=44, root='#4A0410', clear=2):
    """pic = the whole board (sRGB 0..1), secs = {name: sections}, order = from the back to the front ('HULL' = the body)."""
    W, H_ = size; j, i = np.meshgrid(np.arange(W), np.arange(H_)); at = lambda px, py: read_at(pic, box[0]+px/2-.5, box[2]+py/2-.5); B = at(j+.5, i+.5); bg = (B.min(-1) > 0.76) & (B.max(-1)-B.min(-1) < 0.20); bg = grow(bg, 3); mask = {a: fill(np.array(hull, float) if a == 'HULL' else outline(secs[a]), W, H_) for a in order}; out = {}; share = {}
    for z, name in enumerate(order):
        if name == 'HULL': continue
        front = np.zeros((H_, W), bool)
        for o in order[z+1:]: front |= mask[o]
        front = grow(front, clear); G = flow(secs[name], n, k); C = at(G[..., 0], G[..., 1]); a, b = np.clip(G[..., 0].astype(int), 0, W-1), np.clip(G[..., 1].astype(int), 0, H_-1); ok = ~(front[b, a] | bg[b, a]) & (G[..., 0] >= 0) & (G[..., 0] < W) & (G[..., 1] >= 0) & (G[..., 1] < H_); share[name] = float(ok.mean()); w = ok.astype(float); done = np.zeros((n, k), bool); F = np.zeros((n, k, 3))
        for su, sv in ((1.3, .35), (3, .6), (6, 1.0), (12, 1.6), (24, 3), (48, 8), (90, 30)):
            q = gauss(gauss(w, su, 0), sv, 1); c = np.stack([gauss(gauss(C[..., e]*w, su, 0), sv, 1) for e in range(3)], -1)/np.maximum(q, 1e-9)[..., None]; new = ~done & (q > (0.30 if su < 2 else 0.04)); F[new] = c[new]; done |= new
        if not done.all(): F[~done] = np.array(fk.H('#B0101E'))
        free = np.array([np.argmax(ok[:, c]) if ok[:, c].any() else n for c in range(k)], float); free = gauss(free, 3, 0); u = np.arange(n)[:, None]; dk = np.clip(1-u/np.maximum(free[None], 1), 0, 1)**0.8*np.clip(free[None]/6, 0, 1); rt = np.array([int(root[e:e+2], 16)/255 for e in (1, 3, 5)]); F = F*(1-.62*dk[..., None])+rt*.62*dk[..., None]
        soft = np.stack([gauss(gauss(F[..., e], 1.2, 0), .5, 1) for e in range(3)], -1); wide = np.stack([gauss(F[..., e], 2.2, 1) for e in range(3)], -1); out[name] = (np.clip(soft+.35*(soft-wide), 0, 1)*255+.5).astype(np.uint8)
    return out, share, mask, B
def read_at(pic, x, y):
    h, w = pic.shape[:2]; x, y = np.clip(x, 0, w-1.001), np.clip(y, 0, h-1.001); i, j = y.astype(int), x.astype(int); f, g = (y-i)[..., None], (x-j)[..., None]; return pic[i, j]*(1-f)*(1-g)+pic[i+1, j]*f*(1-g)+pic[i, j+1]*(1-f)*g+pic[i+1, j+1]*f*g
if __name__ == '__main__':
    import importlib, fish as F_
    for key in [a for a in sys.argv[sys.argv.index('--')+1:] if not a.startswith('--')]:
        P = importlib.import_module('fish_'+key[0]).PETALS[key]; pic = F_.load(os.path.join(F_.PACK, F_.BOARD[key[0]]))[..., :3].astype(float); secs = {a: read(t) for a, t in P['secs'].items()}; T, share, mask, B = lift(pic, P['box'], P['size'], P['order'], secs, P['hull']); os.makedirs(os.path.join(HERE, 'paint'), exist_ok=True); np.savez_compressed(os.path.join(HERE, 'paint', key+'.npz'), **T)
        W, H_ = P['size']; V2 = np.full((H_, W, 3), .95); lay = B.copy(); tint = np.array([[.1, .4, 1], [.1, 1, .5], [1, 1, .1], [1, .2, 1], [.2, 1, 1]])
        for z, name in enumerate(P['order']):
            if name == 'HULL': V2[mask[name]] = B[mask[name]]; Q = np.array(P['hull'], float); Q = np.vstack([Q, Q[:1]])
            else:
                G = flow(secs[name], 700, 160); u, v = np.meshgrid(np.linspace(0, 1, 700), np.linspace(0, 1, 160), indexing='ij'); c = sample(T[name].astype(float)/255, u, v); x, y = np.clip(G[..., 0].astype(int), 0, W-1), np.clip(G[..., 1].astype(int), 0, H_-1); V2[y, x] = np.clip(c, 0, 1); Q = outline(secs[name]); Q = np.vstack([Q, Q[:1]])
            for a, b in zip(Q[:-1], Q[1:]):
                for s in np.linspace(0, 1, int(np.hypot(*(b-a)))+2): p = a*(1-s)+b*s; lay[int(np.clip(p[1], 0, H_-1)), int(np.clip(p[0], 0, W-1))] = tint[z % 5]
        F_.save(os.path.join(F_.OUT, key+'_flow.jpg'), np.concatenate([lay, V2], 0)); print('LIFT', key, ' '.join('%s %.2f' % (a, b) for a, b in share.items()))

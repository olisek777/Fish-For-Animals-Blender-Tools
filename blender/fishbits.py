# More tools for the V4 fish, on top of fishkit: places and patterns read straight off the design board, and real mouths.
# Board pixels here are the pixels of build/v4/grid/<key>.jpg (the crop of the board enlarged `sc` times).
import os
import math, numpy as np
from fishkit import *
from fishkit import S as St
import fishkit as fk

class Pix:
    """The camera of one board picture: pixels <-> places on the animal. x = how far to its left the place lies."""
    def __init__(s, az, el, k, org, sc, size=(1200, 900)):
        fk.RAYS = 0.72
        s.sc = sc; s.az, s.el = az, el; t, f = math.radians(az), math.radians(el); s.st, s.ct, s.sf, s.cf = math.sin(t), math.cos(t), math.sin(f), math.cos(f); s.K = k*sc; s.ox, s.oy = org[0]*sc, org[1]*sc; s.cam = V(s.ct*s.cf, -s.st*s.cf, s.sf); s.size = size
    def lens(s, cx, cy, far):
        """For long animals: the same picture taken from `far` units away, looking at (cx, cy) - near parts come out smaller on the model, far ones larger."""
        s.mid = s(cx, cy); s.far, s.cx, s.cy = far, cx, cy
        if s.R_ is None: s.R_, s.U_ = V(s.st, s.ct, 0), V(-s.ct*s.sf, s.st*s.sf, s.cf)
        return s
    def tilt(s, deg):
        """The animal leans to one side on the picture: the picture turned by `deg` (call it before lens)."""
        t = math.radians(deg); R, U = V(s.st, s.ct, 0), V(-s.ct*s.sf, s.st*s.sf, s.cf); s.R_, s.U_ = R*math.cos(t)-U*math.sin(t), U*math.cos(t)+R*math.sin(t); s.turned = True; return s
    far = None; R_ = None; turned = False
    def deep(s, P): return 1.0 if s.far is None else 1-((np.asarray(P, float)-s.mid)@s.cam)/s.far  # units per picture pixel at a place, relative to the middle
    def ray(s, px, py):  # from the camera through a picture point: start, direction
        if s.far is None: return s(px, py)+s.cam*9, -s.cam
        e = s.mid+s.cam*s.far; d = norm(s(px, py)-e); return s(px, py)-d*9, d
    def __call__(s, px, py, x=0.0):
        if s.far is None:
            X, Z = (px-s.ox)/s.K, (s.oy-py)/s.K
            if s.turned: a, b = X-x*s.R_[0], Z-x*s.U_[0]; k = s.R_[1]*s.U_[2]-s.R_[2]*s.U_[1]; return V(x, (a*s.U_[2]-b*s.R_[2])/k, (b*s.R_[1]-a*s.U_[1])/k)
            y = (X-x*s.st)/s.ct; return V(x, y, (Z+(x*s.ct-y*s.st)*s.sf)/s.cf)
        q = s.R_*((px-s.cx)/s.K)+s.U_*((s.cy-py)/s.K); w = (x-q[0])/(s.cam[0]-q[0]/s.far); return s.mid+q*(1-w/s.far)+s.cam*w
    def l(s, pts, x=0.0): return [s(p[0], p[1], p[2] if len(p) > 2 else x) for p in pts]
    def seen(s, P):
        """Where a place really shows on the picture, the far side included (at() folds the far side onto the near one)."""
        p = np.asarray(P, float)-(0 if s.far is None else s.mid); R, U = (V(s.st, s.ct, 0), V(-s.ct*s.sf, s.st*s.sf, s.cf)) if s.R_ is None else (s.R_, s.U_)
        if s.far is None: return s.ox+(p@R)*s.K, s.oy-(p@U)*s.K
        k = s.K*s.far/(s.far-p@s.cam); return s.cx+(p@R)*k, s.cy-(p@U)*k
    def at(s, P):
        if s.far is not None: p = np.stack([np.abs(P[..., 0]), P[..., 1], P[..., 2]], -1)-s.mid; k = s.K*s.far/(s.far-p@s.cam); return s.cx+(p@s.R_)*k, s.cy-(p@s.U_)*k
        if s.turned: p = np.stack([np.abs(P[..., 0]), P[..., 1], P[..., 2]], -1); return s.ox+(p@s.R_)*s.K, s.oy-(p@s.U_)*s.K
        x = np.abs(P[..., 0]); X = x*s.st+P[..., 1]*s.ct; Z = P[..., 2]*s.cf-(x*s.ct-P[..., 1]*s.st)*s.sf; return X*s.K+s.ox, s.oy-Z*s.K
    def rows(s, R):  # (px, py of the back, py of the belly, half width, power above, power below, py of the widest line)
        out = []
        for r in R: a, b = s(r[0], r[1]), s(r[0], r[2]); out.append((a[1], a[2], b[2], r[3], r[4] if len(r) > 4 else 2.2, r[5] if len(r) > 5 else 2.2)+((s(r[0], r[6])[2],) if len(r) > 6 and r[6] is not None else ()))
        return out
    def eye(s, px, py, x, r, look=None, out=0.60): l = norm(look) if look is not None else norm(s.cam+V(0.05, 0.0, 0)); return s(px, py, x)-l*r*out, r, l
    # -- drawing: distances in board pixels, positive inside
    def _grid(s, step): return np.arange(0, s.size[0]+step, step, float), np.arange(0, s.size[1]+step, step, float)
    def shape(s, pts, smooth=True, n=None, step=1.5, far=36.0):
        """Closed outline. smooth=None takes the points as they are."""
        P = np.array(pts, float); P = np.vstack([P, P[:1]]) if smooth is None else curve(P, n or max(48, 16*len(P)), smooth=smooth, closed=True); xs, ys = s._grid(step); d = np.full((len(xs), len(ys)), far); ins = np.zeros(d.shape, bool)
        for (x0, y0), (x1, y1) in zip(P[:-1], P[1:]):
            s._near(d, xs, ys, x0, y0, x1, y1, 0, 0, far, step)
            if y0 != y1: j = np.nonzero((ys >= min(y0, y1)) & (ys < max(y0, y1)))[0]; xi = x0+(ys[j]-y0)*(x1-x0)/(y1-y0); ins[:, j] ^= xs[:, None] < xi[None]
        return s._read(np.where(ins, d, -d), step, far)
    def _near(s, d, xs, ys, x0, y0, x1, y1, w0, w1, far, step):
        a = slice(max(0, int((min(x0, x1)-far)/step)), int((max(x0, x1)+far)/step)+2); b = slice(max(0, int((min(y0, y1)-far)/step)), int((max(y0, y1)+far)/step)+2); gx, gy = xs[a][:, None], ys[b][None]; dx, dy = x1-x0, y1-y0; t = np.clip(((gx-x0)*dx+(gy-y0)*dy)/max(dx*dx+dy*dy, 1e-9), 0, 1); d[a, b] = np.minimum(d[a, b], np.hypot(gx-x0-t*dx, gy-y0-t*dy)-(w0+(w1-w0)*t))
    def line(s, pts, w, smooth=True, n=None, step=1.5, far=36.0):
        """A stroke of half width w (a number or one per point)."""
        w = list(w) if isinstance(w, (list, tuple)) else [w]*len(pts); Q = curve([(*p[:2], a) for p, a in zip(pts, w)], n or max(24, 12*len(pts)), smooth=smooth, cols=[0, 1]); xs, ys = s._grid(step); d = np.full((len(xs), len(ys)), far)
        for a, b in zip(Q[:-1], Q[1:]): s._near(d, xs, ys, a[0], a[1], b[0], b[1], max(a[2], 0), max(b[2], 0), far, step)
        return s._read(-d, step, far)
    def _read(s, G, step, far):
        a, b = G.shape
        def f(px, py):
            x, y = px/step, py/step; i, j = np.clip(np.floor(x).astype(int), 0, a-2), np.clip(np.floor(y).astype(int), 0, b-2); u, v = np.clip(x-i, 0, 1), np.clip(y-j, 0, 1); r = (G[i, j]*(1-u)+G[i+1, j]*u)*(1-v)+(G[i, j+1]*(1-u)+G[i+1, j+1]*u)*v; return np.where((x < 0) | (y < 0) | (x > a) | (y > b), -far, r)
        return f
def ink(d, soft=1.1): return St(-soft, soft, d)  # coverage from a distance
def scal(pts, n, amp, power=0.72, side=1, ends=0.0):
    """A border of n rounded lobes along a smooth line (picture points). side 1 = lobes to the tail side of a way that runs downwards."""
    C = curve(np.array(pts, float), n*20+1, smooth=True); T = np.gradient(C, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9); N = np.stack([T[:, 1], -T[:, 0]], 1); t = np.linspace(ends, n-ends, len(C)); return (C+N*(side*amp*np.abs(np.sin(math.pi*t))**power)[:, None]).tolist()
def star(cx, cy, r, turn=0.0, inner=0.50, round_=0.0):  # five points
    a = [(-90+turn+36*i, r if i % 2 == 0 else r*inner) for i in range(10)]; return [(cx+q*math.cos(math.radians(d)), cy+q*math.sin(math.radians(d))) for d, q in a]

def coat(D, count, half=True, along=1.0):
    """Coordinates for overlapping scales whose number round the body stays the same, so they shrink towards the tail. Returns f(u, v) -> a, b."""
    c = np.linalg.norm(np.gradient(D[:, D.shape[1]//2], axis=0), axis=1); g = np.maximum(np.linalg.norm(np.diff(D, axis=1), axis=-1).sum(1)*(1 if half else 0.5), 1e-3); g = np.maximum(g, 0.16*g.max()); a = np.r_[0, np.cumsum((c*count/g)[1:])]/along; x = np.linspace(0, 1, len(a))
    return lambda u, v: (np.interp(u, x, a), (np.asarray(v)*(1 if half else 2))*count)

def dirp(f, g): a, b = np.radians(f), np.radians(g); return np.stack([np.sin(a)*np.cos(b), -np.cos(a)*np.cos(b), np.sin(b)], -1)
def ball(c, r, n=25, m=33, up=(0, 0, 1), fwd=(0, -1, 0)):  # an ellipsoid, radii (across, along, up)
    f = norm(fwd); u = norm(V(up)-f*(V(up)@f)); s = np.cross(f, u); t, a = np.meshgrid(np.linspace(0, math.pi, n), np.linspace(0, TAU, m), indexing='ij'); return V(c)+np.cos(t)[..., None]*f*r[1]+(np.sin(t)*np.cos(a))[..., None]*s*r[0]+(np.sin(t)*np.sin(a))[..., None]*u*r[2]

def maw(m, D, at, skin, wide=50.0, up=2.0, low=2.0, psi=0.0, smile=8.0, lip=0.07, lowlip=1.0, corner=0.45, lipc=None, lowc=None, inner=('#C9463A', '#4A0D16'), depth=0.55, W=None, whole=False, run=2.4, roll=1.0, px=(230, 64), inpx=(44, 110), tongue=None, soft=12.0, back=None, head='Head', jaw='Jaw', crease=0.45, rough=0.26, peak=1.0, bow=0.0, shine=0.18, dimple=0.6, nose=0.0, shape=None, apron=0.0, shy=(), rise=None):
    """A mouth cut into the body D (half sections, painted by `skin`). All angles are measured from `at`, a place inside the snout:
    wide = where the corners lie round the snout, up / low = how far the lips stand apart in the middle, smile = lift of the corners.
    lip = radius of the roll in units, lipc = its colour (None = the skin's own). Returns the body with the hole and the weights that let
    the jaw open. shape = measured outline instead of up / low / psi / smile / nose: rows (angle round the snout, upper lip, lower lip) from the middle
    to the corner, where both lips meet. apron = least width in units of the skirt round the lips: it has to reach over one square of the body's mesh,
    or the torn edge of the hole shows beside the corners. shy = [(place, radius)...]: balls the skirt has to stay out of, such as the rim of an eye close by. lowlip = thickness of the lower
    lip as a share of the upper one, or (in the middle, at the corners); lowc = its colour, or (in the middle, at the corners). rise = how thick the skirt lies on the skin (as if the
    lips were that thick): thick lips need a smaller one, or the skirt ends in a step."""
    m.solid = D if getattr(m, 'solid', None) is None else m.solid; m.whole = whole; at = V(at); FD = full(D); body = Skin(FD); FN = dense_normals(FD); mid = lambda f: psi+smile*np.minimum(np.abs(f)/wide, 1.25)**2-nose*np.exp(-(f/(0.30*wide))**2); UP, LO = (lambda f: up*(1-bow*np.exp(-(f/(0.16*wide))**2))), (lambda f: low+0*f)
    if shape is not None:
        q = np.array(shape, float); wide = float(q[-1, 0]); fr_ = q[:, 0]/wide; hf = (q[:-1, 1]-q[:-1, 2])/2/np.sqrt(1-fr_[:-1]**2)**peak; hf = np.r_[hf, hf[-1]*0.9]; md = (q[:, 1]+q[:, 2])/2; tt = np.linspace(0, 1, 241); blur = lambda y: np.convolve(np.pad(np.interp(tt, fr_, y), (20, 20), 'reflect', reflect_type='even')+0, np.hanning(43)[1:-1]/np.hanning(43)[1:-1].sum(), 'valid')
        mdy = np.interp(tt, fr_, md); hfy = blur(hf); k_ = np.hanning(43)[1:-1]; k_ = k_/k_.sum(); mdy = np.convolve(np.r_[mdy[20:0:-1], mdy, 2*mdy[-1]-mdy[-2:-22:-1]], k_, 'valid'); sl = (mdy[-1]-mdy[-9])/(tt[-1]-tt[-9]); mid = lambda f: np.interp(np.abs(f)/wide, tt, mdy)+sl*np.clip(np.abs(f)/wide-1, 0, 0.25); UP = LO = lambda f: np.interp(np.abs(f)/wide, tt, hfy); psi, smile, up, low = float(mdy[0]), 0.0, float(hfy.max()), float(hfy.max())
    def oval(b): f = wide*np.cos(b); s_ = np.sin(b); return f, mid(f)+np.where(s_ >= 0, UP(f), LO(f))*np.sign(s_)*np.abs(s_)**peak
    b = np.linspace(0, TAU, 6001); f, g = oval(b); x, y = f*np.cos(np.radians(g)), g; l = np.hypot(np.diff(x), np.diff(y)); an = np.unwrap(np.arctan2(np.diff(y), np.diff(x))); tn = np.r_[np.abs(np.diff(an)), 0]; c = np.r_[0, np.cumsum(0.66*l/l.sum()+0.34*tn/max(tn.sum(), 1e-9))]; bs = np.interp(np.linspace(0, c[-1], 97), c, b); bs[0], bs[-1] = 0, TAU; f, g = oval(bs)
    e = 1e-4; fa, ga = oval(bs-e); fb, gb = oval(bs+e); tx, ty = (fb-fa)*np.cos(np.radians(g)), gb-ga; q = np.maximum(np.hypot(tx, ty), 1e-12); nx, ny = ty/q, -tx/q; nx[0] = nx[-1] = 1; ny[0] = ny[-1] = 0
    sb = np.sin(bs); R0 = body.hit(at, dirp(f, g), 20.0)[..., 0]; R0 = np.where(np.isfinite(R0), R0, np.nanmedian(R0)); R0 = ringblur(R0[:, None], 3)[:, 0]; ll_ = lowlip if np.isscalar(lowlip) else lowlip[1]+(lowlip[0]-lowlip[1])*np.abs(sb)**0.8; rho = lip*(corner+(1-corner)*np.abs(sb)**0.8)*(1+(ll_-1)*(St(0.25, -0.25, sb) if np.isscalar(lowlip) else St(-0.02, -0.52, sb))); rho = ringblur(rho[:, None], 2)[:, 0]; dg = rho*57.3/R0
    P1 = curve([(0.34, -2.6), (0.10, -1.6), (0.0, -0.75), (0.05, -0.05), (0.40, 0.60), (0.95, 0.86), (1.48, 0.62), (1.90, 0.14), (2.20, 0.012)], 21, 0.0); ot = np.linspace(0, 1, 15)[1:]; O = np.r_[P1[:, 0], 2.20+run*ot]; Hh = np.r_[P1[:, 1], np.zeros(len(ot))]; n1 = len(P1)
    # the skirt spreads along softened normals and draws back where it would run into itself (above a corner that turns up)
    n2 = np.stack([nx, ny], 1); n2 = nrm(np.concatenate([ringblur(n2[:, :1], 14), ringblur(n2[:, 1:], 14)], 1)) if apron else n2; wd = np.maximum(rho, apron/run)*57.3/R0
    def laid(wd): a = np.minimum(O, 2.20)*dg[:, None]; b_ = np.maximum(O-2.20, 0)*wd[:, None]; p_ = g[:, None]+ny[:, None]*a+n2[:, 1:]*b_; return f[:, None]+(nx[:, None]*a+n2[:, :1]*b_)/np.maximum(np.cos(np.radians(p_)), 0.3), p_
    for _ in range(24 if apron else 0):
        fx, fy = laid(wd); d0 = np.stack([np.diff(fx, axis=0), np.diff(fy, axis=0)], -1); d1 = np.stack([np.diff(fx, axis=1), np.diff(fy, axis=1)], -1); w_ = np.hypot(np.diff(f), np.diff(g))[:, None]*np.maximum(np.linalg.norm(d1[:-1], axis=-1), 1e-9); ar = (d0[:, :-1, 0]*d1[:-1, :, 1]-d0[:, :-1, 1]*d1[:-1, :, 0])/w_; ar = ar[:, n1-1:]*np.sign(np.median(ar)); bad = (ar < 0.12).any(1)
        if not bad.any(): break
        z = np.zeros(len(f)); z[:-1] = bad; z[1:] = np.maximum(z[1:], bad); z = np.convolve(np.r_[z[-6:-1], z, z[1:6]], np.ones(11), 'valid') > 0; wd = np.maximum(ringblur((wd*np.where(z, 0.82, 1.0))[:, None], 2)[:, 0], rho*57.3/R0)
    for c_, r_ in shy:
        for _ in range(40):
            fx, fy = laid(wd); d_ = dirp(fx, fy)[:, n1:]; o_ = body.hit(at, d_, 20.0)[..., 0]; far_ = np.linalg.norm(at+d_*np.where(np.isfinite(o_), o_, R0[:, None])[..., None]-V(c_), axis=-1).min(1); z = far_ < r_
            if not z.any(): break
            wd = np.where(z, wd*0.86, wd)
        wd = np.minimum(wd, ringblur(wd[:, None], 3)[:, 0])
    phi_, psi_ = laid(wd); dirs = dirp(phi_, psi_); h = body.hit(at, dirs, 20.0); own = h[..., 0]; ok = np.isfinite(own); own = np.where(ok, own, R0[:, None]); R = own+Hh[None]*rho[:, None]*roll*np.where(Hh[None] > 0, 1, 1/roll); R[:, n1:] = own[:, n1:]*1.003; R[:, -4:] = own[:, -4:]*np.array([1.001, 0.998, 0.992, 0.982]); R = np.concatenate([ringblur(R[:, :n1], 1) if not apron else own[:, :n1]+ringblur(R[:, :n1]-own[:, :n1], 1), R[:, n1:]], 1); hoop = at+dirs*R[..., None]
    iu, iv = np.clip(np.nan_to_num(h[..., 1]), 0, 1), np.clip(np.nan_to_num(h[..., 2]), 0, 1); N = FN[np.round(iu*(FD.shape[0]-1)).astype(int), np.round(iv*(FD.shape[1]-1)).astype(int)]; N = N*(np.sign(np.sum(N*dirs)) or 1); fl = (rise or max(lip, 0.034))*(1.7 if apron else 1.0)*np.r_[np.interp(O[:n1], [1.1, 1.5], [0.0, .24]), np.interp(np.linspace(0, 1, len(ot)), [0, .15, .50, .75, .90, 1], [.24, .27, .23, .04, -.22, -.60])][None]; hoop += N*np.where(O > 1.1, np.maximum(fl-Hh[None]*rho[:, None]*roll, np.where(fl < 0, fl, 0)), 0)[..., None]; hv = iv if whole else np.where(iv <= 0.5, 2*iv, 2-2*iv); BP = np.concatenate([at+dirs*own[..., None], N, iu[..., None], hv[..., None]], -1)
    def there(k): z = resample(BP, k.u[:, 0], k.v[0]); return z[..., :3], nrm(z[..., 3:6]), np.clip(z[..., 6], 0, 1), np.clip(z[..., 7], 0, 1)
    def under(k): z = Q(); z.P, z.N, z.u, z.v = there(k); r = skin(z); return r if isinstance(r, tuple) else (r, 0.0, 0.36)
    vv = np.linspace(0, 1, len(O)); LC, LW, IA, IB = H(lipc) if lipc else None, H((lowc[0] if isinstance(lowc, tuple) else lowc) or lipc) if (lowc or lipc) else None, H(inner[0]), H(inner[1]); LE_ = H(lowc[1]) if isinstance(lowc, tuple) else None
    def ringc(k):
        if os.environ.get('SHOWLIPS'): return mixc(np.broadcast_to(H('#20C040'), k.P.shape), H('#1050E0'), St(2.0, 2.4, np.interp(k.v, vv, O))), 0.0, .5
        o, z = np.interp(k.v, vv, O), np.interp(k.v, vv, Hh); a = np.interp(k.u, np.linspace(0, 1, 97), sb); base = under(k); lc = lift(base[0], 0.10) if LC is None else mixc(np.broadcast_to(LW, k.P.shape), LC, St(-0.2, 0.2, a)) if LE_ is None else mixc(mixc(np.broadcast_to(LE_, k.P.shape), LW, St(0.24, 0.92, -a)), LC, St(-0.46, -0.16, a)); lc = lift(deepen(lc, 0.40*St(0.45, 0.0, o)), shine*np.exp(-((o-0.85)/0.40)**2)*St(-0.5, 0.6, a)); gg = St(1.72, 2.16, o); c = mixc(lc, base[0], gg)
        c = deepen(c, crease*np.exp(-((o-2.02)/0.30)**2)*(0.55+0.45*np.abs(a))+dimple*np.exp(-(a/0.10)**2)*np.exp(-((o-1.2)/1.3)**2)); c = mixc(c, IA, St(0.02, -0.55, z)); return c, np.broadcast_to(base[1], k.u.shape)*St(2.3, 3.2, o), np.broadcast_to(rough, k.u.shape)*(1-gg)+base[2]*gg
    # the jaw: below the line between the lips, sharp in the opening, soft behind the corners
    cp = at+dirp(np.array([wide]), np.array([mid(np.array([wide]))[0]]))[0]*R0[0]; tipy = float(FD[..., 1].min()); y0, y1 = back or (float(cp[1]), float(cp[1])+0.9*(float(cp[1])-tipy)+0.10); m.jawat = V(0, y0+0.35*(y1-y0), cp[2])
    if jaw not in [r[0] for r in m.bones]: m.bones_((jaw, head, m.jawat))
    def split(P): d = P-at; n = np.maximum(np.linalg.norm(d, axis=-1), 1e-9); ff = np.degrees(np.arctan2(d[..., 0], -d[..., 1])); gg = np.degrees(np.arcsin(np.clip(d[..., 2]/n, -1, 1))); sf = 0.35+soft*St(0.60*wide, 1.10*wide, np.abs(ff)); return St(sf, -sf, gg-mid(ff))*St(y1, y0, P[..., 1])
    def WJ(P, u=None, v=None):
        w = dict(W(P, u, v)) if callable(W) else dict(W or {head: 1.0}); k = split(P); hd = np.broadcast_to(np.asarray(w.get(head, 0.0), float), k.shape); w[head] = hd*(1-k); w[jaw] = hd*k; return w
    ring = m.add(Patch(hoop, ringc, WJ, 44, 12, px, name='lips', out=dirs, us=np.linspace(0, 1, 45), vs=[0, .10, .20, .28, .36, .44, .51, .57, .63, .72, .84, .95, 1], lus=np.linspace(0, 1, 21), lvs=[0, .16, .28, .40, .52, .62, 1], under=lambda k: there(k)[1:])); tk = np.r_[np.zeros(n1-2), St(0.0, 0.35, np.linspace(0, 1, len(O)-n1+2))][None, :, None]; ring.ND = nrm(ring.ND*(1-tk)+N*tk)
    # inside: a pocket that starts under the lips
    t = np.linspace(0, 1, 17); kk, ss = np.cos(t*math.pi/2), np.sin(t*math.pi/2); gm = mid(np.zeros(1))[0]+(up-low)/2+0.25*smile if shape is None else float(np.mean(mdy[:130])); kk = kk*(1+0.07*(1-t)**3); over = np.clip(1-t/0.13, 0, 1)[:, None]*rho[None]*0.9; Re = R[:, 0]; Rb = float(np.median(R0[np.abs(f) < 0.5*wide]))*(1-depth); fe, ge = phi_[:, 0], psi_[:, 0]; B = at+dirp(fe[None]*kk[:, None], gm+(ge-gm)[None]*kk[:, None])*(Re[None]+over+(Rb-Re)[None]*ss[:, None])[..., None]
    m.add(Patch(B, lambda k: (mixc(mixc(IA, IB, St(0.05, 0.75, k.u)), IA*0.92, 0.45*St(-0.1, -0.9, np.interp(k.v, np.linspace(0, 1, 97), sb))*St(0.9, 0.3, k.u)), 0.0, 0.42), WJ, 7, 32, inpx, name='throat', ao=0.55, out=at-B+dirp(np.zeros(1), np.array([gm]))[0]*9, lod=(3, 14)))
    if tongue:  # (colour, half width, half length, half height, share of the way out, angle)
        tc, tw, tl, th, tr, ta = tongue; fr = dirp(np.zeros(1), np.array([ta]))[0]; tb = ball(at+fr*float(np.median(R0[np.abs(f) < 0.5*wide]))*tr, (tw, tl, th), up=V(0, 0, 1), fwd=fr); TC = H(tc); m.add(Patch(tb, lambda k: (deepen(lift(np.broadcast_to(TC, k.P.shape), 0.16*St(0.2, 0.9, k.N[..., 2])), 0.45*np.exp(-(k.P[..., 0]/(0.10*tw))**2)*St(0.2, 0.7, k.N[..., 2])), 0.0, 0.24), {jaw: 1.0}, 8, 12, (40, 56), name='tongue', ao=0.5, lod=(4, 7)))
    d = D-at; n = np.maximum(np.linalg.norm(d, axis=-1), 1e-9); ff = np.degrees(np.arctan2(d[..., 0], -d[..., 1])); gg = np.degrees(np.arcsin(np.clip(d[..., 2]/n, -1, 1))); X_ = np.stack([ff*np.cos(np.radians(gg)), gg], -1).reshape(-1, 2); keep = (np.abs(ff) < wide+25).reshape(-1) & (np.abs(gg-psi) < max(up, low)+abs(smile)+25).reshape(-1); sd = np.full(len(X_), 99.0); oq = np.stack([f*np.cos(np.radians(g)), g], 1); I = np.nonzero(keep)[0]
    for i in np.array_split(I, max(1, len(I)//4000)):
        if len(i): dd = np.linalg.norm(X_[i][:, None]-oq[None], axis=-1); j = dd.argmin(1); fi, gi = ff.reshape(-1)[i], gg.reshape(-1)[i]; s2 = np.sqrt(np.clip(1-(fi/wide)**2, 0, 1))**peak; inn = (np.abs(fi) < wide) & (gi < mid(fi)+UP(fi)*s2) & (gi > mid(fi)-LO(fi)*s2); sd[i] = np.where(inn, -9.0, dd[np.arange(len(i)), j]/dg[j])
    def inside(P):
        e = P-at; q = np.maximum(np.linalg.norm(e, axis=-1), 1e-9); a = np.degrees(np.arctan2(e[..., 0], -e[..., 1])); b_ = np.degrees(np.arcsin(np.clip(e[..., 2]/q, -1, 1))); k = np.zeros(q.shape); I_ = (np.abs(a) < 1.2*wide) & (b_ < mid(a)+1.3*up+9) & (b_ > mid(a)-1.3*low-9) & (q < 1.3*R0.max())
        if I_.any(): own_ = body.hit(at, (e[I_]/q[I_][:, None])[None], 20.0)[0, ..., 0]; k[I_] = np.where(np.isfinite(own_), St(*getattr(m, 'pitedge', (0.996, 0.965)), q[I_]/np.nan_to_num(own_, nan=1.0)), 0); z = a[I_]; s2 = np.sqrt(np.clip(1-(z/(1.05*wide))**2, 0, 1))**peak; e_ = 2.5 if hasattr(m, 'pitedge') else -99.0; k[I_] = np.maximum(k[I_], (np.abs(z) < 1.05*wide) & (b_[I_] < mid(z)+UP(z)*s2+e_) & (b_[I_] > mid(z)-LO(z)*s2-e_))  # whatever shows through the opening is dark
        return k
    m.pits = getattr(m, 'pits', [])+[(inside, IA*0.8)]; wb = 1.0+0.7*max(0.0, run-1.6); w = St(wb+0.45, wb, sd).reshape(ff.shape)  # a wide skirt lets the hole in the body be wider than the opening
    # skin inside the opening goes behind the pocket, and to its roof or its floor first, so that no face crosses the mouth
    s2 = np.maximum(np.sqrt(np.clip(1-(ff/wide)**2, 0, 1))**peak, 1e-3); hh = np.where(gg > mid(ff), UP(ff), LO(ff))*s2; y_ = np.clip((gg-mid(ff))/np.maximum(hh, 1e-3), -1, 1); g2 = np.where((sd < 0).reshape(ff.shape), mid(ff)+np.sign(y_)*np.abs(y_)**0.22*hh*1.06, gg)
    return at+dirp(ff, g2)*(n+(np.minimum(n, Rb*0.86)-n)*w)[..., None], WJ

def barbel(m, X, name, pts, x, radii, colour, parent='Head', cuts=None, tip=None, px=(120, 22), mirror=True, n=20, k=8):
    """A whisker or ribbon along picture points; its bones sit on it. Returns the names from root to tip."""
    P = [X(p[0], p[1], p[2] if len(p) > 2 else x) for p in pts]; P = [X(pts[0][0], pts[0][1], P[0][0]-1.6*max(radii))]+P; C = curve(P, 201, 0.004, smooth=True); L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; L_ /= L_[-1]; cuts = cuts or [0, .25, .5, .75]; at = [[np.interp(c, L_, C[:, i]) for i in range(3)] for c in cuts]; names = [f'{name}{i+1}'+('L' if mirror else '') for i in range(len(cuts))]; m.bones_(*[(nm, parent if i == 0 else names[i-1], a) for i, (nm, a) in enumerate(zip(names, at))])
    def w(P_, u, v):
        o = {}; left = np.ones(len(u))
        for i, nm in enumerate(names): q = St(cuts[i+1]-0.10, cuts[i+1]+0.10, u) if i+1 < len(names) else np.zeros(len(u)); o[nm] = left*(1-q); left = left*q
        return o
    c0, c1 = H(colour), H(tip or colour); m.add(Patch(tube(P, radii, 161, 21), lambda q: (mixc(c0, c1, St(0.3, 1, q.u)), 0.0, 0.32), w, n, k, px, mirror=mirror, name='barbel', lod=(max(5, n//2), 5), ao=0.6)); return names

def lobes(C, h, side=1, n=14, power=0.72):
    """A border through given cusps, every stretch between two of them a rounded lobe. h = height in pixels (one or a list); side 1 = to the tail side of a way that runs downwards."""
    out = []
    for i, (a, b) in enumerate(zip(C[:-1], C[1:])):
        a, b = np.array(a[:2], float), np.array(b[:2], float); d = b-a; N = np.array([d[1], -d[0]])/max(np.linalg.norm(d), 1e-9)*side; q = h[i] if isinstance(h, (list, tuple)) else h; t = np.linspace(0, 1, n, endpoint=False); out += [tuple(a+d*x+N*q*math.sin(math.pi*x)**power) for x in t]
    return out+[tuple(C[-1][:2])]
def behind(X, L_, far=2600): return X.shape([tuple(p[:2]) for p in L_]+[(far, L_[-1][1]+400), (far, L_[0][1]-400)], smooth=None)  # everything on the tail side of a border that runs from the back to the belly

class Surf:
    """What the board's camera sees of the near side: the solid body and the rims of the eyes."""
    def __init__(s, m, X):
        g = [m.solid]+[p.D for p in m.patches if p.name in ('rim', 'jaw')]; VV, F, b = [], [], 0
        for D in g: a, c = D.shape[:2]; ix = np.arange(a*c).reshape(a, c)+b; F += np.stack([ix[:-1, :-1], ix[1:, :-1], ix[1:, 1:], ix[:-1, 1:]], -1).reshape(-1, 4).tolist(); VV += D.reshape(-1, 3).tolist(); b += a*c
        s.t = BVHTree.FromPolygons(VV, F); s.X = X
    def __call__(s, px, py, miss=None):  # place on the surface under a picture point
        o, d = s.X.ray(px, py); h = s.t.ray_cast(Vector(o), Vector(d), 20); return np.array(h[0]) if h[0] is not None else miss
def onto(m, X, pts, sink=0.05, surf=None):  # picture points -> places just under the skin of the near side, for the roots of paired fins
    surf = surf or Surf(m, X); c = m.solid.mean((0, 1)); out = []
    for p in pts: q = surf(p[0], p[1], X(p[0], p[1], 0.3)); out.append(q-norm(V(X.cam[0], X.cam[1]*0.4, X.cam[2]))*(p[2] if len(p) > 2 else sink))
    return out
def crest(m, X, pts, w, h, colour, W=None, n=20, k=6, px=(110, 26), name='crest', lod=None, sink=0.30, mirror=True, smooth=True, prof=0.62, ends=0.0, surf=None, rough=0.32, ao=0.8, turn=0.0):
    """A soft raised shape laid over the animal along picture points: a brow, a plate edge, a lip. w = half width in units (one or per point), h = height."""
    surf = surf or Surf(m, X); w = list(w) if isinstance(w, (list, tuple)) else [w]*len(pts); h = list(h) if isinstance(h, (list, tuple)) else [h]*len(pts); C = curve([(p[0], p[1], a, b) for p, a, b in zip(pts, w, h)], 65, 0.004, smooth=smooth, cols=[0, 1]); T = np.gradient(C[:, :2], axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9); O = np.linspace(-1, 1, 17); G = np.zeros((65, 17, 3)); last = X(*pts[0][:2], 0.3)
    for i in range(65):
        for j in range(17): q = C[i, :2]+np.array([-T[i, 1], T[i, 0]])*O[j]*max(C[i, 2], 1e-4)*X.K; last = surf(q[0], q[1], last); G[i, j] = last
    G = np.stack([ringblur(np.concatenate([G[..., c], G[:1, :, c]]), 0)[:-1] for c in range(3)], -1); mid = G[:, 8]; A = nrm(np.gradient(mid, axis=0)+1e-9); B = nrm(G[:, -1]-G[:, 0]+1e-9); N = np.cross(A, B); N = N*np.where(np.sum(N*X.cam, 1, keepdims=True) < 0, -1, 1); N = nrm(np.stack([np.convolve(np.pad(N[:, c], 6, 'edge'), np.ones(13)/13, 'valid') for c in range(3)], 1)); e = np.sqrt(np.clip(np.minimum(np.arange(65)/max(ends*64, 1e-6), np.arange(65)[::-1]/max(ends*64, 1e-6)), 0, 1)) if ends else np.ones(65)
    D = G+N[:, None]*((np.clip(1-O**2, 0, 1)**prof*(1+sink)-sink)[None]*(C[:, 3]*e)[:, None])[..., None]; paint = colour if callable(colour) else (lambda q, c=H(colour): (lift(deepen(np.broadcast_to(c, q.P.shape), 0.22*St(0.55, 1.0, np.abs(2*q.v-1))), 0.10*St(0.4, 0.9, q.N[..., 2])), 0.0, rough))
    return m.add(Patch(D, paint, W or {'Head': 1.0}, n, k, px, mirror=mirror, out=N[:, None], name=name, lod=lod or (max(4, n//3), 4), ao=ao, rough=rough))

def paddle(m, X, root, ahead, tip, astern, sink=0.05, mirror=True, **k):
    """A paired fin from picture points (px, py, x): three root points on the skin, the way out along the leading edge, the outer border, the way out along the trailing edge."""
    r = onto(m, X, root, sink) if mirror else X.l(root); return m.add(*fin(r, X.l(tip), edges=([r[0]]+X.l(ahead)+X.l(tip[:1]), [r[-1]]+X.l(astern)+X.l(tip[-1:])), mirror=mirror, **k))
def mail(q, f, c, h=0.0, size=0.016, rim=0.30, glow=0.16, tint=0.0, k=1.0, hue=None):
    """Overlapping scales in paint and relief: every scale lit in front, its free edge light, the one below in its shade. k = where they show."""
    a, b = f(q.u, q.v); dome, ed, ia, ib = scales(a, b); r = np.abs(np.sin(ia*12.9898+ib*78.233)*43758.5453) % 1.0
    c = lift(c, k*glow*St(0.0, 0.85, dome)*(0.6+0.4*r)); c = lift(deepen(c, k*rim*St(0.16, 0.02, dome)), k*0.5*rim*np.exp(-((dome-0.17)/0.05)**2)); c = c if not tint else deepen(lift(c, k*tint*St(0.6, 1, r)), k*tint*St(0.4, 0, r)); return c, h+k*size*np.clip(1-dome, 0, 1)**1.5

class Decal:
    """A flat mark laid on the skin under a picture point: local coordinates in units of its radius, so dots stay round and stars keep their shape on every side."""
    def __init__(s, X, surf, px, py, r, turn=0.0):
        e = 4.0; c = surf(px, py); s.ok = c is not None
        if not s.ok: return
        a, b = surf(px+e, py, c+X.st*0), surf(px, py+e, c); a = a-c if np.linalg.norm(a-c) > 1e-6 else V(X.st, X.ct, 0); b = b-c if np.linalg.norm(b-c) > 1e-6 else V(0, 0, -1); n = np.cross(a, b); n = norm(n if n@X.cam > 0 else -n) if np.linalg.norm(n) > 1e-9 else X.cam; right = V(X.st, X.ct, 0); u = norm(right-n*(right@n)); w = np.cross(n, u); q = math.radians(turn); s.u, s.w = u*math.cos(q)+w*math.sin(q), w*math.cos(q)-u*math.sin(q); s.n, s.c, s.r = n, c, r/X.K
    def __call__(s, P): d = np.stack([np.abs(P[..., 0]), P[..., 1], P[..., 2]], -1)-s.c; return (d@s.u)/s.r, (d@s.w)/s.r, (d@s.n)/s.r
def starry(a, b, inner=0.50, soft_=0.05):  # five points in local coordinates (radius 1), signed coverage and distance
    t = np.arctan2(a, b); k = TAU/5; t = np.abs((t+k/2) % k-k/2); r = np.hypot(a, b); x, y = r*np.cos(t), r*np.sin(t); p0, p1 = np.array([1.0, 0.0]), np.array([inner*math.cos(k/2), inner*math.sin(k/2)]); e = p1-p0; n = np.array([e[1], -e[0]])/np.linalg.norm(e); n = n if n@p0 > 0 else -n; d = -((x-p0[0])*n[0]+(y-p0[1])*n[1]); return St(-soft_, soft_, d), d

def cup(B, R, th=0.04, nu=141, nv=121, p=2.3, soft=0.004):
    """Half of a shell with a thick rim: B = its keel in the middle plane from the tip to the back, R = its rim on the left side, point for point. v = 0 keel outside .. 0.5 rim .. 1 keel inside."""
    Q_ = curve(np.hstack([B, R]), nu, soft, smooth=True, cols=[0, 1, 2, 3, 4, 5]); b, r = Q_[:, None, :3], Q_[:, None, 3:]; h = nv//2+1; a = np.linspace(0, math.pi/2, h); si, co = np.sin(a)**(2/p), np.cos(a)**(2/p); O = b+(r-b)*(1-co)[None, :, None]; O[..., 0] = r[..., 0]*si[None]; e = r-b; e = e*np.array([0, 1, 1]); e = e/np.maximum(np.linalg.norm(e, axis=-1, keepdims=True), 1e-6)
    T = np.gradient(O, axis=1); tx, ty = T[..., 0], np.sum(T*e, -1); l = np.maximum(np.hypot(tx, ty), 1e-9); k = th*np.clip(np.linspace(0, 1, nu)/0.14, 0, 1)[:, None]; I = O+(-ty/l*k)[..., None]*np.array([1.0, 0, 0])+(tx/l*k)[..., None]*e; I[..., 0] = np.maximum(I[..., 0], 0); I[:, 0, 0] = 0; O[:, 0, 0] = 0; return np.concatenate([O, I[:, ::-1][:, (0 if nv % 2 == 0 else 1):]], 1)
def snake(X, st, nu=481, nv=101, soft=0.006):
    """Body along picture points in the middle plane: rows (px, py, back, belly, half width in pixels[, power, power]). Returns the half sections and how far along every row lies."""
    yz = np.array([X(r[0], r[1])[1:] for r in st]); C = curve(yz, 1201, 0.002, smooth=True); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; d /= d[-1]; t, i0 = [], 0
    for q in yz: i = i0+int(np.linalg.norm(C[i0:i0+500]-q, axis=1).argmin()); t.append(d[i]); i0 = i
    A = curve([(a, r[2]/X.K, r[3]/X.K, r[4]/X.K, r[5] if len(r) > 5 else 2.2, r[6] if len(r) > 6 else 2.2) for a, r in zip(t, st)], nu, soft, cols=[0, 1, 2, 3]); T = np.gradient(C, axis=0); D = np.zeros((nu, nv, 3))
    for i, (a, up, dn, w, pu, pl) in enumerate(A): c = [np.interp(a, d, C[:, k]) for k in (0, 1)]; g = norm(V(np.interp(a, d, T[:, 0]), np.interp(a, d, T[:, 1]))); n = V(-g[1], g[0]); x, z = fk.ring(max(w, 0), max(up, 0), max(dn, 0), pu, pl, nv); D[i] = np.stack([x, c[0]+n[0]*z, c[1]+n[1]*z], 1)
    near = lambda px, py: float(d[np.linalg.norm(C-X(px, py)[1:], axis=1).argmin()]); return D, A[:, 0], near
def along_t(names, cuts, soft=0.03):  # weights by a running number (0..1): bone i from cuts[i-1] on
    def w(t):
        o = {}; left = np.ones(np.shape(t))
        for i, nm in enumerate(names): k = St(cuts[i]-soft, cuts[i]+soft, t) if i < len(cuts) else np.zeros(np.shape(t)); o[nm] = o.get(nm, 0)+left*(1-k); left = left*k
        return o
    return w

BOARDS = dict(a='A_Laguna', b='B_Miod_i_Sad', c='C_Burza_i_Ksiezyc', d='D_Slonce_i_Lod'); _BD = {}
def tone(X, letter, box, keep, hide=(), sig=4.0, inset=5.0):
    """The board's own soft colours as a field over the picture: keep = signed shape of the part, hide = shapes lying on it (eye, fins). Holes are filled from around them; fine marks are left to the painter."""
    if letter not in _BD:
        im = bpy.data.images.load(os.path.join(ROOT, '..', 'Fish_V4', BOARDS[letter]+'.png')); w, h = im.size; a = np.empty(w*h*4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); _BD[letter] = a.reshape(h, w, 4)[::-1, :, :3].astype(float)
    x0, x1, y0, y1 = box; A = _BD[letter][y0:y1, x0:x1]; h, w = A.shape[:2]; gx, gy = np.meshgrid((np.arange(w)+0.5)*X.sc, (np.arange(h)+0.5)*X.sc); M = (keep(gx, gy) > inset).astype(float)
    for q in hide: M = M*(q(gx, gy) < -inset)
    def blur(a, g):
        n = int(3*g)+1; k = np.exp(-0.5*(np.arange(-n, n+1)/g)**2); k /= k.sum()
        for ax in (0, 1): p = [(0, 0)]*a.ndim; p[ax] = (n, n); b = np.pad(a, p, 'edge'); a = sum(k[i]*np.take(b, range(i, i+a.shape[ax]), axis=ax) for i in range(2*n+1))
        return a
    out, got = np.zeros_like(A), np.zeros((h, w))
    for g in (sig/X.sc*1.0, sig*2/X.sc, sig*5/X.sc, sig*12/X.sc, sig*30/X.sc): m_ = blur(M, g); c = blur(A*M[..., None], g)/np.maximum(m_, 1e-6)[..., None]; k = np.clip(m_*4, 0, 1)*(1-got); out += c*k[..., None]; got += k
    out = out/np.maximum(got, 1e-6)[..., None]
    def f(px, py):
        x, y = np.clip(np.asarray(px)/X.sc-0.5, 0, w-1.001), np.clip(np.asarray(py)/X.sc-0.5, 0, h-1.001); i, j = y.astype(int), x.astype(int); a, b = (y-i)[..., None], (x-j)[..., None]; return out[i, j]*(1-a)*(1-b)+out[i+1, j]*a*(1-b)+out[i, j+1]*(1-a)*b+out[i+1, j+1]*a*b
    return f
def outline(rows): return [(r[0], r[1]) for r in rows]+[(r[0], r[2]) for r in rows[::-1]]
def disc(cx, cy, r, ry=None): return lambda x, y: r*(1-np.hypot((x-cx)/r, (y-cy)/(ry or r)))

# -- shared by boards B, C and D ---------------------------------------------------------------------------------------------
def rig(m, X, root, neck, head, tail, soft=0.42):
    """Backbone from picture points: Root, Neck, Head and T1.. to the tail. Returns the weights along the body."""
    m.bones_(('Root', None, X(*root)), ('Neck', 'Root', X(*neck)), ('Head', 'Neck', X(*head))); up = 'Root'
    for i, t in enumerate(tail): m.bones_((f'T{i+1}', up, X(*t))); up = f'T{i+1}'
    y = lambda p: float(X(*p)[1]); r, n, h = y(root), y(neck), y(head); J = [('Neck', (n+h)/2), ('Root', n+0.45*(r-n))]+[(f'T{i+1}', y(t)) for i, t in enumerate(tail)]; ys = [h-0.6*(n-h)-0.2]+[a for _, a in J]
    return spine([('Head', ys[0]-9, .1)]+[(b, a, soft*min(a-ys[i], (ys[i+2]-a) if i+2 < len(ys) else 9)) for i, (b, a) in enumerate(J)])
def comb(X, outline_, walls, rim=13, wall=3.6, cell=('#EA8A0C', '#FAAA12', '#FFD23C'), light=('#FFCB22', '#FFF3A6'), band=('#F6A21A', '#FFC93E'), h=0.034, smooth=True):
    """Honeycomb on a flat fin: cells of clear honey between thin bright walls, in a thick amber rim; all from picture points."""
    out = X.shape(outline_, smooth=smooth); L_ = [X.line(w, wall, smooth=None) for w in walls]; A, B, G, E0, E1, R0, R1 = [H(c) for c in (*cell, *light, *band)]
    def dist(x, y): return np.maximum(np.maximum.reduce([f(x, y) for f in L_]), rim+3-out(x, y))
    def f(q):
        x, y = X.at(q.P); o = out(x, y); d = dist(x, y); up, dn = -dist(x-7, y-9), -dist(x+8, y+10); c = mixc(A, B, St(-1, 13, -d)); c = mixc(c, A, 0.60*St(7, -3, up)); c = mixc(c, G, 0.85*St(13, 0, dn)*St(1, 8, -d)); c = lift(c, 0.35*St(9, 12, up)*St(17, 13, up)*St(3, 9, -d))
        w = np.maximum.reduce([f_(x, y) for f_ in L_]); line = np.maximum(w, 3.2-np.abs(o-rim)); k = ink(line, 1.3); c = mixc(c, mixc(E0, E1, St(0.2, 2.6, line)), k); r = ink(rim-o, 1.2)*(1-k); c = mixc(c, lift(mixc(R0, R1, St(rim*0.9, 0, o)), 0.45*St(4.0, 0.5, o)), r); return c, h*np.maximum(St(-5, 2.5, w), 0.8*St(-5, 2, rim-o)), 0.18+0.10*r
    return f
def loopblur(a, k):  # a closed line of points, softened along itself
    for _ in range(k): q = a[:-1]; q = (np.roll(q, 1, 0)+2*q+np.roll(q, -1, 0))/4; a = np.concatenate([q, q[:1]])
    return a
def gem(F, S_, R, T, apex, skirt=0.22, keep=0.94, blunt=0.07, soft=2):
    """A cut stone on four corners (front, side, rear, other side) with a point: dense surface, seam in the middle of a facet. Corners lie at u = 1/8, 3/8, 5/8, 7/8."""
    C = [V(p) for p in (F, S_, R, T)]; m_ = (C[3]+C[0])/2; pts = [m_]+C+[m_]; a = np.array([0, .125, .375, .625, .875, 1]); u = np.linspace(0, 1, 97); ring_ = np.stack([np.interp(u, a, [p[i] for p in pts]) for i in range(3)], 1); ring_ = loopblur(ring_, soft); c = sum(C)/4; A = V(apex)
    v = np.linspace(0, 1, 41); hh = np.interp(v, [0, .16, .94, 1], [0, skirt, 0.985, 1.0]); s = np.interp(v, [0, .16, .94, 1], [1, keep, blunt, 0]); return ring_[:, None]*0+(c+(A-c)*hh[:, None])[None]+(ring_[:, None]-c)*s[None, :, None]
def gempaint(cols, edge='#FFE7A0', dark='#B4530E', tipc=None, k=0.030, w=0.020, rough=0.16):
    """cols = colours of the facets front, rear, far rear, far front (seam in the last one)."""
    C, E, D_, T_ = [H(c) for c in cols], H(edge), H(dark), H(tipc or edge)
    def f(q):
        u, v = q.u, q.v; c = np.zeros(u.shape+(3,)); seg = [(.125, .375, 0), (.375, .625, 1), (.625, .875, 2)]; c[:] = C[3]
        for a, b, i in seg: c = mixc(c, C[i], St(a-0.004, a+0.004, u)*St(b+0.004, b-0.004, u))
        c = mixc(c, T_, 0.42*St(0.45, 0.98, v)); c = mixc(c, D_, 0.62*St(0.17, 0.13, v)); e = np.minimum.reduce([np.abs(u-a) for a in (.125, .375, .625, .875)])*(1-0.82*St(.16, 1, v)); c = mixc(c, E, 0.80*np.exp(-(e/w)**2)*St(0.10, 0.2, v)); c = mixc(c, E, 0.75*np.exp(-((v-0.16)/k)**2)); return mixc(c, E, 0.7*St(0.90, 0.97, v)), 0.0, rough
    return f
def ovals(L_):
    """Many soft-edged spots (cx, cy, rx, ry[, tilt]) as one field: signed distance in picture pixels."""
    L_ = [(*s, 0.0) if len(s) < 5 else s for s in L_]
    def f(x, y):
        d = np.full(np.shape(x), -36.0)
        for cx, cy, rx, ry, a in L_: c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a)); ex, ey = x-cx, y-cy; p, q = ex*c+ey*s_, ey*c-ex*s_; r = np.hypot(p/rx, q/ry); d = np.maximum(d, (1-r)*np.where(r > 1e-6, np.hypot(p, q)/np.maximum(r, 1e-6), min(rx, ry)))
        return d
    return f

class Mail:
    """Overlapping scales that each carry one colour, read at the scale's own middle. m(q) -> dome (1 middle .. 0 free edge), px, py of the middle, a random number."""
    def __init__(s, D, count, X, half=True, along=1.0):  # along = how much longer than wide a scale is
        s.f = coat(D, count, half, along); u, v = np.meshgrid(np.linspace(0, 1, 701), np.linspace(0, 1, 361), indexing='ij'); P = sample(D, u, v); d, _, ia, ib = scales(*s.f(u, v)); k = s.key(ia, ib).ravel(); x, y = X.at(P); o = np.lexsort((-d.ravel(), k)); k = k[o]; one = np.r_[True, k[1:] != k[:-1]]; s.k, s.x, s.y = k[one], x.ravel()[o][one], y.ravel()[o][one]
    def key(s, ia, ib): return np.round(ia*2).astype(int)*8192+np.round(ib*2).astype(int)
    def __call__(s, q):
        d, _, ia, ib = scales(*s.f(q.u, q.v)); k = s.key(ia, ib); i = np.clip(np.searchsorted(s.k, k), 0, len(s.k)-1); return d, s.x[i], s.y[i], np.abs(np.sin(ia*12.9898+ib*78.233)*43758.5453) % 1.0
def unlit(c, gain=0.94, veil=0.012):
    """The paint that looks like colour c once the light has fallen on it: light multiplies it by `gain` and lays a thin white veil over it."""
    c = np.asarray(c, float); l = np.where(c <= 0.04045, c/12.92, ((np.maximum(c, 0)+0.055)/1.055)**2.4); g, v = (np.asarray(k, float)[..., None] if np.ndim(k) else k for k in (gain, veil)); l = np.clip((l-v)/g, 0, 1); return np.where(l <= 0.0031308, l*12.92, 1.055*l**(1/2.4)-0.055)
class Shingle:
    """Tall scales in tightly overlapping rows, like a tiled roof. count = scales round half the body, pitch = distance of the rows and bulge = how far
    the free edge reaches back, both in scale heights. s(q) -> way to its own free edge, way behind the edge that covers it, place across (-.5 top .. .5
    bottom), px, py of its middle, a random number."""
    def __init__(s, D, count, X, pitch=0.38, bulge=0.38, half=True):
        s.f, s.P, s.B = coat(D, count, half), pitch, bulge; u, v = np.meshgrid(np.linspace(0, 1, 901), np.linspace(0, 1, 361), indexing='ij'); P = sample(D, u, v); e, g, t, i, j = s.cell(u, v); k = s.key(i, j).ravel(); x, y = X.at(P); o = np.lexsort((np.abs(e-0.30*pitch-0.1).ravel()+np.abs(t).ravel(), k)); k = k[o]; one = np.r_[True, k[1:] != k[:-1]]; s.k, s.x, s.y = k[one], x.ravel()[o][one], y.ravel()[o][one]
    def key(s, i, j): return np.round(i).astype(int)*8192+np.round(j*2).astype(int)
    def cell(s, u, v):
        a, b = s.f(u, v); a, b = np.broadcast_arrays(np.asarray(a, float), np.asarray(b, float)); r0 = np.floor((a-s.B)/s.P); own = np.full(a.shape, 9e9); I, J, T, C = np.zeros(a.shape), np.zeros(a.shape), np.zeros(a.shape), np.ones(a.shape); cover = np.full(a.shape, -9e9); hit = np.zeros(a.shape, bool)
        for k in range(-2, 4):
            i = r0+k; o = (i % 2)*0.5; j = np.round(b-o); t = b-o-j; g = np.sqrt(np.maximum(1-3.7*t*t, 0.02)); ed = i*s.P+s.B*g; sl = s.B*3.7*t/g; c = 1/np.sqrt(1+sl*sl); inn = (a < ed) & ~hit; own[inn], I[inn], J[inn], T[inn], C[inn] = (ed-a)[inn]*c[inn], i[inn], (j+o)[inn], t[inn], c[inn]; up = (a >= ed) & ~hit & ~inn; cover = np.where(up, np.maximum(cover, -(a-ed)*c), cover); hit |= inn
        return own, -cover, T, I, J
    def __call__(s, q):
        e, g, t, i, j = s.cell(q.u, q.v); k = s.key(i, j); n = np.clip(np.searchsorted(s.k, k), 0, len(s.k)-1); return e, g, t, s.x[n], s.y[n], np.abs(np.sin(i*12.9898+j*78.233)*43758.5453) % 1.0
def shingled(sh, q, col, line='#6A0418', shine='#FF7480', dark=0.5, light=0.10, vary=0.05, size=0.006, w=(0.030, 0.10, 0.035), glow=0.75):
    """Paint and relief of a Shingle: a crisp dark line and a soft shade behind the covering edge, light on the upper part of the own free edge."""
    e, g, t, x, y, r = sh(q); c = col(x, y); c = lift(c, vary*St(0.5, 1, r)); c = deepen(c, 2*vary*St(0.5, 0, r)); c = lift(c, light*St(0.30, 0.04, e)); c = deepen(c, dark*np.exp(-(g/w[1])**1.3)); c = mixc(c, H(shine), (glow(x, y) if callable(glow) else glow)*np.exp(-((e-1.3*w[2])/w[2])**2)*St(0.34, -0.22, t)); c = mixc(c, H(line), 0.92*np.exp(-(g/w[0])**2)); c = mixc(c, H(line), 0.92*np.exp(-(e/(0.45*w[0]))**2)); return c, size*np.maximum(np.clip(1-e/0.42, 0, 1)**1.4, np.exp(-g/0.05))
def tiles(ml, q, col, dark=0.34, light=0.16, edge=0.55, line=None, vary=0.05, size=0.018, width=0.045):
    """Paint and relief of a Mail: the part under the scale in front lies in its shade, the free edge catches the light."""
    d, x, y, r = ml(q); c = col(x, y); c = lift(c, vary*St(0.55, 1, r)); c = deepen(c, vary*2*St(0.45, 0, r)); c = deepen(c, dark*St(0.36, 0.78, d)); c = lift(c, light*St(0.42, 0.10, d)); e = np.exp(-((d-0.075)/width)**2); c = mixc(c, H(line), edge*e) if line else lift(c, edge*0.7*e); return c, size*np.clip(1-d, 0, 1)**1.5

def jawcut(m, X, F, lips, back, hinge, skin, roof=('#B8463C', '#4E1016'), roll=0.020, groove=0.022, lw=0.030, nin=13, nj=(26, 12), px=(420, 110), lod=(11, 7), sink=0.07, head='Head', jaw='Jaw', under=True, short=0.0, tail=0.22, cols=22, line=('#3A1712', 0.80, 0.012), tongue=None, ao=0.7):
    """A long mouth. The body F (half sections of a loft) is cut along the picture line `lips` (front -> corner) and on along `back` (corner -> belly);
    the lower part becomes a jaw of its own that turns round `hinge`. Both parts keep the surface and the paint of F, so the seam cannot be seen.
    under=False: the line starts on the belly, not at the tip of the snout. Returns the body, its painter and the columns (vs, lvs) for its patch."""
    m.solid = F if getattr(m, 'solid', None) is None else m.solid; m.whole = False; sf = Surf(m, X); pt = [X(*p) if len(p) > 2 else sf(*p, X(*p)) for p in lips+back]; ys, zs = np.array([p[1] for p in pt]), np.array([p[2] for p in pt]); nl = len(lips); o = np.argsort(ys); yc, zq = ys[nl-1], zs[nl-1]; C = curve(np.stack([ys[o], zs[o]], 1), 301, 0.004, smooth=False); C = C[np.argsort(C[:, 0])]
    zc = lambda y: np.interp(y, C[:, 0], C[:, 1], left=C[0, 1] if under else -99.0, right=-99.0); sl = lambda y: (np.interp(y+.01, C[:, 0], C[:, 1])-np.interp(y-.01, C[:, 0], C[:, 1]))/.02; sd = lambda P: (P[..., 2]-np.interp(P[..., 1], C[:, 0], C[:, 1]))/np.sqrt(1+sl(P[..., 1])**2)  # above the line = positive
    N = dense_normals(F, True); c = F.mean(1, keepdims=True)*np.array([0, 1, 1]); N = N*(np.sign(np.sum(N*(F-c))) or 1); d = sd(F); on = St(yc+0.02, yc-0.20, F[..., 1])*(1 if under else St(ys[0]-0.02, ys[0]+0.16, F[..., 1])); F = F+N*((roll*np.exp(-((np.abs(d)-lw)/(0.6*lw))**2)-groove*np.exp(-(d/(0.32*lw))**2))*on)[..., None]
    NF = dense_normals(F, True); NF = NF*(np.sign(np.sum(NF*(F-c))) or 1); arc = lambda L_: float(np.linalg.norm(np.diff(L_, axis=0), axis=1).sum())
    def of_hull(i, l): e = np.r_[0, np.cumsum(np.linalg.norm(np.diff(F[i], axis=0), axis=1))]; return np.stack([np.interp(l, e, NF[i, :, k]) for k in range(3)], 1)  # the uncut body's normals at these lengths along section i
    nu, nv = F.shape[:2]; ve = (nv-1)/(nv-1+nin-1); t1, t2 = np.linspace(0, 1, nv), np.linspace(0, 1, nin)
    def walk(L_, t): l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L_, axis=0), axis=1))]; return np.stack([np.interp(t*l[-1], l, L_[:, i]) for i in range(3)], 1) if l[-1] > 1e-9 else np.repeat(L_[:1], len(t), 0)
    def halves(S_, z):  # one section cut at height z
        k = np.nonzero(S_[:, 2] < z)[0]
        if not len(k) or k[0] == 0: return (S_, S_[-1:]) if not len(k) else (S_[:1], S_)
        j = k[0]; f = (S_[j-1, 2]-z)/max(S_[j-1, 2]-S_[j, 2], 1e-9); E = S_[j-1]*(1-f)+S_[j]*f; return np.vstack([S_[:j], E]), np.vstack([E, S_[j:]])
    U, L_ = np.zeros((nu, nv+nin-1, 3)), []; NU, SU, J0, NJ = np.zeros((nu, nv+nin-1, 3)), np.zeros((nu, nv+nin-1, 3)), [], []; zj = lambda y: zc(y) if y <= yc else zq-0.25*(y-yc); y1 = C[-1, 0]+tail
    for i in range(nu):
        y = float(F[i, :, 1].mean()); a, b = halves(F[i], float(zc(y))); n_ = of_hull(i, t1*arc(a)); NU[i] = np.vstack([n_, np.repeat(n_[-1:], nin-1, 0)]); a = walk(a, t1); SU[i] = np.vstack([a, np.repeat(a[-1:], nin-1, 0)]); U[i] = np.vstack([a, a[-1:]*np.array([1, 1, 1])*(1-t2[1:, None])+(a[-1:]*np.array([0, 1, 1]))*t2[1:, None]])
        if y < y1 and zj(y) > F[i, -1, 2]+1e-4:
            a, b = halves(F[i], float(zj(y))); nn = N[i]; n_ = of_hull(i, arc(F[i])-arc(b)*(1-t1)); NJ.append(np.vstack([np.repeat(n_[:1], nin-1, 0), n_])); b = walk(b, t1); J0.append(np.vstack([np.repeat(b[:1], nin-1, 0), b]))
            if y > yc: n_ = np.stack([np.interp(b[:, 2], F[i, ::-1, 2], nn[::-1, k]) for k in range(3)], 1); s_ = (b[:, 2]-np.interp(b[:, 1], C[:, 0], C[:, 1], right=-9.0))/np.sqrt(1+sl(b[:, 1])**2); b = b-n_*(sink*St(0.0, 0.16, s_))[:, None]; b[:, 0] = np.maximum(b[:, 0], 0)
            e = b[:1]; L_.append(np.vstack([(e*np.array([0, 1, 1]))*(1-t2[:-1, None])+e*t2[:-1, None], b]))
    J = np.array(L_); g = J.mean(1, keepdims=True)*np.array([0, 1, 1]); J = np.concatenate([g[:1]*0.7+J[:1, :1]*0.3+0*J[:1], J, g[-1:]+0*J[-1:]], 0); ends = lambda A: np.concatenate([A[:1], A, A[-1:]], 0); J0, NJ = ends(np.array(J0)), ends(np.array(NJ)); near = lambda P: St(yc-0.02, yc+0.06, P[..., 1])*St(0.24, 0.12, np.abs(sd(P)))*(P[..., 1] < C[-1, 0]+0.12); wU, wJ = near(SU), near(J0); wU[:, nv:] = 0; wJ[:, :nin-1] = 0; wJ[[0, -1]] = 0; J[..., 1] += short*St(J[..., 1].min()+0.45, J[..., 1].min(), J[..., 1]); vj = (nin-1)/(nv-1+nin-1); IA, IB = H(roof[0]), H(roof[1]); LN = H(line[0]); yt = float(F[..., 1].min())
    def mouth(q): dp = St(yt+0.1, yc, q.P[..., 1]); return mixc(IA, IB, 0.25+0.75*dp)
    def lipline(q, c): d = np.abs(sd(q.P)); k = line[1]*np.exp(-(d/line[2])**2)*St(yc+0.03, yc-0.05, q.P[..., 1])*(1 if under else St(ys[0]-0.01, ys[0]+0.08, q.P[..., 1])); return mixc(c, LN, k)
    def upper(q): r = skin(q); r = r if isinstance(r, tuple) else (r, 0.0, 0.36); k = St(ve+0.0015, ve+0.004, q.v)*St(yc+0.10, yc, q.P[..., 1]); return mixc(lipline(q, r[0]), mouth(q), k), r[1]*(1-k), r[2]
    def lower(q): r = skin(q); r = r if isinstance(r, tuple) else (r, 0.0, 0.36); k = St(vj-0.0015, vj-0.004, q.v); return mixc(lipline(q, r[0]), mouth(q), k), r[1]*(1-k), r[2]
    back_ = np.ones(SU.shape[:2], bool) if under else SU[..., 1] > yc+0.02; m.seam = dict(hull=F, n=NF, body=(NU, wU), roof=(back_ & (np.arange(nv+nin-1) >= nv)[None], SU, NU), jaw=(J0, NJ))
    m.bones_((jaw, head, X(*hinge))); n1 = nj[1]-3; js = np.r_[np.linspace(0, vj, 4), vj+(1-vj)*adapt(J[:, nin-1:], 1, n1, 0.45)[1:]]; m.add(Patch(J, lower, {jaw: 1.0}, nj[0], len(js)-1, px, half=True, name='jaw', vs=js, lvs=np.r_[0, vj, vj+(1-vj)*np.linspace(0, 1, lod[1])[1:]], lod=(lod[0], lod[1]), ao=ao, out=J-J.mean(1, keepdims=True)*np.array([0, 1, 1]))); pj = m.patches[-1]; pj.ND = nrm(pj.ND*(1-wJ[..., None])+NJ*wJ[..., None])
    if tongue: tc, cx, cy, tw, tl, th = tongue; TC = H(tc); m.add(Patch(ball(X(cx, cy), (tw, tl, th)), lambda k: (deepen(lift(np.broadcast_to(TC, k.P.shape), 0.16*St(0.2, 0.9, k.N[..., 2])), 0.45*np.exp(-(k.P[..., 0]/(0.10*tw))**2)*St(0.2, 0.7, k.N[..., 2])), 0.0, 0.24), {jaw: 1.0}, 8, 10, (40, 40), name='tongue', ao=0.6, lod=(4, 6)))
    m.solid = U; vs = np.r_[adapt(U[:, :nv], 1, cols, 0.45)*ve, ve+(1-ve)*np.array([.34, .68, 1.0])]; return U, upper, dict(vs=vs, lvs=np.r_[np.linspace(0, ve, 15), ve+(1-ve)*0.5, 1.0])

def streaks(L_, colour, base, soft=0.10):
    """Petal-like strokes on a fin, from the root outwards: (place across 0..1, half width, how far out). `base` is the painter underneath."""
    C = H(colour)
    def f(q):
        c, h, r = base(q); k = np.zeros(q.u.shape)
        for v, w, l in L_: x = q.u/l; k = np.maximum(k, St(0.0, soft, 1-np.maximum(np.abs(q.v-v)/(w*(0.30+0.70*np.clip(x, 0, 1)**0.6)*np.sqrt(np.clip(1-np.clip((x-0.72)/0.28, 0, 1)**2, 1e-4, 1))), x)))
        return mixc(c, lift(np.broadcast_to(C, c.shape), 0.12*St(0.3, 0.9, q.u)), k*0.92), h, r
    return f
def leaf(m, X, root, lead, tip, trail, paint, W, x=0.0, px=(140, 180), nr=6, ns=12, t0=0.045, t1=0.024, name='petal', lod=None, mirror=False, free=False, **k):
    """A petal or a lock of hair in (or beside) the middle plane, all four outlines as picture points; a third number is the place across.
    free = it grows out of another fin, not out of the body."""
    P = lambda L_: X.l(L_, x); ps = fin(P(root), P(tip), edges=(P(lead), P(trail)), px=px, paint=paint, W=W, nr=nr, ns=ns, t0=t0, t1=t1, name=name, lod=lod or (max(3, nr//2), max(5, ns//2)), mirror=mirror, **k)
    for p in ps: p.fin = p.fin and not free
    return m.add(*ps)
def bead(m, X, px, py, x, r, colour, W, stalk=None, thick=0.012, n=(5, 7), name='bead', top=0.35):
    """A little ball (and the stalk that carries it), on both sides."""
    c = X(px, py, x); C = H(colour); m.add(Patch(globals()['ball'](c, (r, r, r)), lambda q: (lift(deepen(np.broadcast_to(C, q.P.shape), 0.35*St(0.1, -0.9, q.N[..., 2])), top*St(0.55, 0.95, q.N@norm(V(0.5, -0.45, 0.75)))), 0.0, 0.25), W, n[0], n[1], (18, 22), mirror=True, name=name, lod=(3, 5), ao=0.4))
    if stalk: a = X(*stalk); m.add(Patch(tube([a, (a+c)/2+V(0.01, 0, 0.01), c], [thick*0.8, thick, thick], 17, 9), lambda q, C=C: (deepen(np.broadcast_to(C, q.P.shape), 0.30), 0.0, 0.3), W, 2, 4, (8, 12), mirror=True, name=name, lod=(1, 3), ao=0.4))
def arcs_up(L_, bow=9.0, n=10):  # a border of pointed scales: valley, peak, valley ... every flank bowed outwards (upwards)
    out = []
    for i, (a, b) in enumerate(zip(L_[:-1], L_[1:])): a, b = np.array(a, float), np.array(b, float); d = b-a; N = np.array([d[1], -d[0]])/max(np.hypot(*d), 1e-9); N = N if N[1] < 0 else -N; t = np.linspace(0, 1, n, endpoint=False); out += [tuple(a+d*x+N*bow*4*x*(1-x)) for x in t]
    return out+[tuple(L_[-1])]

def gilded(d, x, y, dx=3.5, dy=4.5, base='#F0B838', light='#FFF0A2', dark='#B8761A', soft=3.0):
    """Raised gold: d = signed shape in picture pixels. Lit along its upper left edge, brown along the lower right."""
    a, b = d(x-dx, y-dy), d(x+dx, y+dy); c = np.broadcast_to(H(base), x.shape+(3,)); c = mixc(c, H(dark), 0.85*St(soft, -soft, b)); return mixc(c, H(light), 0.95*St(soft, -soft, a))
def goldband(q):  # the same gold for a crest whose first edge looks up
    v = q.v; c = mixc(mixc(H('#FFEC92'), H('#F2BC3C'), St(0.12, 0.50, v)), H('#B8741A'), St(0.62, 1.0, v)); return c, 0.0, 0.20
def bud(m, X, p1, p2, w, x, colour, W, tip=None, n=(7, 9), px=(30, 34), name='bud', x2=None):
    """A flower bud or a petal: a drop between two picture points, w = half width in pixels, on both sides."""
    A, B = X(*p1, x), X(*p2, x if x2 is None else x2); C0, C1 = H(colour), H(tip or colour); m.add(Patch(ball((A+B)/2, (w/X.K, np.linalg.norm(B-A)/2, w/X.K), up=X.cam, fwd=B-A), lambda q: (lift(deepen(mixc(C1, C0, St(0.15, 0.85, q.u)), 0.45*St(0.15, -0.9, q.N[..., 2])), 0.35*St(0.45, 0.95, q.N@norm(V(0.5, -0.45, 0.75)))), 0.0, 0.24), W, n[0], n[1], px, mirror=True, name=name, lod=(3, 5), ao=0.5))
def lock(X, keys, rims=(), lines=(0.30, 0.55, 0.78), glow='#E6F8EA', k=0.34, h=0.008, rough=0.30, shade=0.16):
    """Painter of a long lock of hair: colours from root to tip, soft strands along it, gold rims given as (picture points, half width)."""
    R = [X.line(p, w) for p, w in rims]; G = H(glow)
    def f(q):
        x, y = X.at(q.P); r, s = q.u, q.v; c = ramp(r, *keys); w = np.cos(TAU*(len(lines)+1)*s); c = deepen(c, shade*(0.5-0.5*w)*St(1.0, 0.4, r)); hh = 0.5*h*w
        for v in lines: e = np.exp(-((s-v-0.03*np.sin(3*r))/0.016)**2)*St(0.02, 0.2, r)*St(1.0, 0.8, r); c = mixc(c, G, k*e); hh = hh+h*e
        c = mixc(c, G, 0.75*np.exp(-((s-0.02)/0.016)**2)); g = np.zeros(r.shape)
        for d in R: e = d(x, y); a = ink(e, 1.0); gc = mixc(mixc(H('#F0B62E'), H('#FFE98A'), St(0.0, 3.4, e)*St(-1, 1, d(x+1.5, y+2.0)-d(x-1.5, y-2.0))), H('#C07E18'), St(-0.5, -2.5, d(x+1.5, y+2.0)-d(x-1.5, y-2.0))*0.6); c = deepen(c, 0.30*np.exp(-(np.minimum(e, 0)/3.5)**2)*(1-a)); c = mixc(c, gc, a); g = np.maximum(g, a)
        return c, hh*(1-g)+0.030*g, rough-0.10*g
    return f

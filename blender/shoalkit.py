# The shoals of V4.3: a drawing table for new fish on top of fishkit. No design boards here, every species is drawn from the side on a sheet of
# 1200 x 900 (nose to the left, y down); all lengths and radii are sheet pixels, K of them make one unit. What is shared: skeleton rules, the face,
# painters and clip grammar. What every species brings on its own: outline, fins, pattern, a feature nobody else has, and its gesture.
import math, copy, os, numpy as np, bpy
from fishbits import *
from fishbits import St
import fishkit, fishbits, fishmoves as fm, moves
from fish_c import lantern, visor, softsheet
from moves import bump, lin, ease, flop
from sculpt import noise, fbm
SHOAL = {}
def species(f): SHOAL['ffb'+f.__name__[1:3]+'_'+f.__name__[4:6]] = f; return f  # def z05_01(): ...
IRIS = dict(gold=('#FFC92A', '#D07A0C', '#54260A'), amber=('#FFB02E', '#B8560C', '#4A1C08'), green=('#B4EC58', '#3A9A3C', '#0E4326'), mint=('#8FF0C4', '#1F9C88', '#0A4146'), sky=('#8FE0FF', '#2382D8', '#0C2C66'), blue=('#6FB2FF', '#2456C8', '#0B1C56'), violet=('#D0A2FF', '#7440C8', '#2C1160'), rose=('#FFA6C4', '#D23C74', '#56102E'), red=('#FF8A5C', '#C8281C', '#4E0A0C'), silver=('#EAF2F8', '#8CA2BC', '#2C3850'), brown=('#D8A062', '#7C4A20', '#331A0A'), fire=('#FFE25A', '#FF7A12', '#7A1606'))
FPS = dict(idle=10, lagoon=10, cradle=10, approach=12, cruise=16, signature=15, bite=20, struggle=16)

def act(sec, rate=1.5, wave=0.35, **ch):
    """A gesture written as keyed curves (second, value): pitch (+ nose down) roll yaw up on side nod turn mouth fins look gaze brow; wag = beats added on top; lid 0..1; blink = [seconds]."""
    def fn(P, t, u, A):
        g = lambda k: lin(t, *ch[k]) if k in ch else 0.0
        A.wave(P, t*rate, (wave+g('wag'))*A.edge); A.fins(P, t*rate, (0.6+0.5*abs(g('wag')))*A.edge, g('fins'))
        P.x('Root', g('pitch')); P.y('Root', g('roll')); P.z('Root', g('yaw')); A.bob(P, g('up'), g('on'), g('side')); P.x('Neck', g('nod')); P.z('Neck', g('turn')); A.mouth(P, g('mouth')); A.look(P, g('look'), g('gaze')); A.brows(P, g('brow'))
        A.lids(P, max([g('lid')]+[bump(t, b, b+0.24, 0.5) for b in ch.get('blink', [])]))
        if 'more' in ch: ch['more'](P, t, u, A)
    return sec, fn

def turns(s, deg):  # what a long body does on top of its up and down wave: it snakes sideways as well; deg = how far every joint turns
    J = [b for b in s.chain_ if b not in ('Root', 'Head')]
    return lambda P, t, u, A: [P.z(b, (-0.5 if b[0] == 'N' else 1.0)*deg*math.sin(TAU*u*2-i*0.7)) for i, b in enumerate(J)]
def snaking(s, k=1.0): return dict(idle=turns(s, 2.2*k), cruise=turns(s, 4.5*k), lagoon=turns(s, 3.0*k), struggle=turns(s, 8.0*k), cradle=turns(s, 2.0*k))

class Sketch:
    def __init__(s, id, atlas=(512, 512), k=300, org=(560, 450), tall=False, az=0, el=0):
        s.id = id; s.m = Fish(id, atlas, fit=moves.SPECIES[id][1]); s.m.tall = tall; s.X = Pix(az, el, k, org, 1.0); s.K = k; s.fins_ = []; s.box = (0.9, -0.44, 0.06); s.Wj = None; s.body_done = False; s.view = (32, 9); s.flat = False; s.tt = None; s.ve = None; s.up = V(0, 0, 1); s.more = []
    # -- the body ----------------------------------------------------------------------------------------------------------
    def body(s, rows, pw=(2.2, 2.2), nu=241, nv=121, soft=0.008, bumps=None):
        """rows: (px, back, belly, half width[, power above, power below[, height of the widest line]])."""
        R = [(r[0], r[1], r[2], r[3]/s.K, *(r[4:6] if len(r) > 5 else pw), *(r[6:7])) for r in rows]; s.D = loft(s.X.rows(R), nu, nv, soft)
        if bumps: s.D = push(s.D, [('b', s.X(b[0], b[1], b[2]/s.K), b[3]/s.K, b[4]/s.K, *(b[5:])) for b in bumps])
        s.m.solid = s.D; s.m.whole = False; s.tt = np.linspace(0, 1, nu); s.edge_(); return s
    def edge_(s):
        a, b = s.D[:, 0], s.D[:, -1]; X = s.X; s.pt = (X.ox+a[:, 1]*s.K, X.oy-a[:, 2]*s.K); s.pb = (X.ox+b[:, 1]*s.K, X.oy-b[:, 2]*s.K)
    def top(s, px): return float(np.interp(px, *s.pt))
    def bot(s, px): return float(np.interp(px, *s.pb))
    def mid(s, px): px = min(max(px, s.pt[0].min()+3), s.pt[0].max()-3); return (s.top(px)+s.bot(px))/2
    def bones(s, head, neck, root, tail, soft=0.42):
        """Joints along the body (px). The last one of the tail lies inside the tail fin."""
        s.W = rig(s.m, s.X, (root, s.mid(root)), (neck, s.mid(neck)), (head, s.mid(head)), [(t, s.mid(t)) for t in tail], soft); s.joint = [('Head', head), ('Neck', neck), ('Root', root)]+[(f'T{i+1}', t) for i, t in enumerate(tail)]; s.nt = len(tail); s.Wj = s.W; return s
    def holder(s, px, py=None):  # the joint of the body that carries what grows at px
        if hasattr(s, 'chain_'): w = s.wr(np.array([s.near(px, s.top(px) if py is None else py)])); r = max(w, key=lambda b: float(np.ravel(w[b])[0])); return r
        r = 'Head'
        for n, p in s.joint[1:]:
            if n == f'T{s.nt}': break
            if px >= p-(18 if n[0] == 'T' else 60): r = n
        return r if r != 'Head' else 'Neck'
    def snake(s, rows, joints, nu=361, nv=101, soft=0.030, pw=2.2):
        """A long body along places of the sheet: rows (px, py, back, belly, half width) in pixels; joints = {bone: (px, py)} from the head to the tail, 'Root' among them."""
        s.D, s.tt, s.near = snake(s.X, [(*r[:5], *(r[5:7] if len(r) > 5 else (pw, pw))) for r in rows], nu, nv); s.m.solid = s.D; s.m.whole = False; X = s.X; order = list(joints); at = {k: s.near(*p) for k, p in joints.items()}; i0 = order.index('Root'); ahead, behind_ = order[:i0], order[i0+1:]
        s.m.bones_(('Root', None, X(*joints['Root']))); up = 'Root'
        for b in ahead[::-1]: s.m.bones_((b, up, X(*joints[b]))); up = b
        up = 'Root'
        for b in behind_: s.m.bones_((b, up, X(*joints[b]))); up = b
        cuts = [at[b] for b in ahead]+[at[b] for b in behind_]; wr = along_t(order, cuts, soft); Cm = (s.D[:, 0]+s.D[:, -1])[:, 1:]/2
        def tP(P): P = np.asarray(P, float); f = P.reshape(-1, 3)[:, 1:]; return s.tt[np.concatenate([np.linalg.norm(k[:, None]-Cm[None], axis=2).argmin(1) for k in np.array_split(f, max(1, len(f)//4000))])].reshape(P.shape[:-1])
        s.wr, s.tP, s.jt, s.chain_ = wr, tP, at, order; s.W = lambda P, u=None, v=None: wr(np.interp(np.asarray(u, float), np.linspace(0, 1, len(s.tt)), s.tt)) if u is not None and np.shape(u) == np.shape(P)[:-1] and v is not None and getattr(P, 'body', False) else wr(tP(P)); s.m.hold = s.W; s.Wj = s.W; s.nt = len(behind_); s.edge_(); return s
    def place(s, t, side='back'):  # a place of the outline, in sheet pixels, and the way out of the body there
        i = int(np.abs(s.tt-t).argmin()); j = 0 if side == 'back' else -1; p = s.D[i, j]; o = p-(s.D[i, 0]+s.D[i, -1])/2; o = o/max(np.linalg.norm(o), 1e-9); return (s.X.ox+p[1]*s.K, s.X.oy-p[2]*s.K), (o[1], -o[2])
    def mane(s, name, t0, t1, high, side='back', lean=0.35, n=None, lobes=0, cut=0.35, power=0.7, paint=None, col=('#888888', '#CCCCCC'), rays=None, links=3, nr=4, ns=None, px=(56, 260), t=(12, 5), sink=0.12, mv=None, lod=None, layer='body', spiky=0.0, **k):
        """A long fin along the body between two shares of its length. high = heights in pixels along it, lean = how far it is swept back, lobes = rounded flaps it is cut into, spiky = pointed ones instead."""
        n = n or max(17, lobes*8+1); q = np.linspace(0, 1, n); hs = np.interp(q, np.linspace(0, 1, len(high)), high); rays = rays or (lobes*2 if lobes else 14); R_, T_ = [], []
        if lobes: f = q*lobes % 1.0; f = np.where((q*lobes % 1.0 < 1e-9) & (q > 0), 1.0, f); hs = hs*((1-cut)+cut*(np.where(f < .72, f/.72, (1-f)/.28) if spiky else np.abs(np.sin(math.pi*f))**power))
        for a, h_ in zip(q, hs): (x, y), (ox, oy) = s.place(t0+(t1-t0)*a, side); R_.append((x-ox*h_*0-ox*sink*20, y-oy*sink*20)); w = (-oy, ox) if side == 'back' else (oy, -ox); w = w if True else w; T_.append((x+ox*h_+abs(lean)*h_*(w[0] if lean > 0 else -w[0]), y+oy*h_+abs(lean)*h_*(w[1] if lean > 0 else -w[1])))
        X = s.X; fk = {a: k.pop(a) for a in ('edge', 'ew', 'ray', 'web', 'spots', 'r', 'rayk', 'hem', 'h', 'fine') if a in k}; paint = paint or s.fan(col, rays, **fk); nm = []
        for i in range(links): c = (i+0.5)/links; j = int(c*(n-1)); tc = t0+(t1-t0)*c; w = s.wr(np.array([tc])) if hasattr(s, 'wr') else s.W(np.array([X(*R_[j])])); par = max(w, key=lambda b: float(np.ravel(w[b])[0])); nm.append(f'{name}{"ABCDEFG"[i]}'); s.m.bones_((nm[-1], par, X(*R_[j])))
        def W(P, u, v):
            u, v = np.asarray(u, float), np.asarray(v, float); a = St(0.10, 0.80, u); b_ = s.wr(t0+(t1-t0)*v) if hasattr(s, 'wr') else s.W(np.stack([np.zeros_like(v), np.interp(v, q, [X(*r)[1] for r in R_]), np.zeros_like(v)], -1)); o = {b: x*(1-a) for b, x in b_.items()}; left = np.ones(v.shape)
            for i, b in enumerate(nm): g = St((i+1)/links-0.12, (i+1)/links+0.12, v) if i < links-1 else np.zeros(v.shape); o[b] = o.get(b, 0)+a*left*(1-g); left = left*g
            return o
        s.m.add(*fin(X.l(R_), X.l(T_), pairs=True, knots=lobes > 0, smooth=False if spiky else True, rays=rays, paint=paint, px=px, W=W, nr=nr, ns=ns or max(18, min(64, n)), t0=t[0]/s.K, t1=t[1]/s.K, name=name.lower(), lod=lod or (2, max(10, min(20, n//3))), layer=layer, inset=0.06, **k))
        for i, b in enumerate(nm): a, c = s.place(t0+(t1-t0)*max(0, (i+0.1)/links)), s.place(t0+(t1-t0)*min(1, (i+0.9)/links)); ax = norm(X(*c[0])-X(*a[0])); s.fins_.append({**dict(b=[b], ax=tuple(ax), amp=8, lag=0, rate=1, ph=-0.17*i-0.1, oax=(1, 0, 0), open=5, fold=-9), **(mv or {})})
        return s
    def ray(s, edge, mid, nt=61, nb=45, nu=181, thick=9, wings=(0.36, 0.70), root=None, soft=0.0015):
        """A flat body, drawn from above. edge = its rim from the nose to the root of the tail: (px, py, height, px of its row on the middle line), py 100 = the middle; mid rows (px, back, belly, half width of the hump) with heights in pixels over the sheet of the wings."""
        s.flat = True; K, X = s.K, s.X; E = curve([((p[1]-100)/K, (p[0]-X.ox)/K, p[2]/K, (p[3]-X.ox)/K) for p in edge], nu, soft, smooth=True, cols=[0, 1]); E[:, 0] = np.maximum(E[:, 0], 0); M_ = curve([((r[0]-X.ox)/K, r[1]/K, r[2]/K, r[3]/K) for r in mid], 301, 0.004, cols=[0]); g = lambda y, i: np.interp(y, M_[:, 0], M_[:, i]); D = np.zeros((nu, nt+nb-1, 3)); th = thick/K
        for i, (ex, ey, ez, ym) in enumerate(E):
            for top, n in ((1, nt), (0, nb)):
                f = 1-(1-np.linspace(0, 1, n))**1.35; x = ex*f; y = ym+(ey-ym)*f**1.4; base = ez*f**1.7; w = np.maximum(g(y, 3), 1e-3); hump = np.exp(-np.abs(x/w)**2.4); rim = np.sqrt(np.clip(1-f**3.2, 0, 1)); hgt = (g(y, 1) if top else g(y, 2))*hump*rim+th*rim*min(1, ex/(4*th)+0.15); z = base+hgt if top else base-hgt; z = z if top else z[::-1]; P = np.stack([x if top else x[::-1], y if top else y[::-1], z], 1); D[i, (0 if top else nt-1):(nt if top else None)] = P if top else P
        D[:, 0, 0] = D[:, -1, 0] = 0; D[0] = D[0].mean(0)*np.array([0, 1, 1]); D[-1] = D[-1].mean(0)*np.array([0, 1, 1]); kr = np.array([1, 2, 3, 2, 1])/9
        for _ in range(3): B = D.copy(); B[2:-2] = sum(k_*D[2+j:len(D)-2+j] for j, k_ in zip(range(-2, 3), kr)); D = B
        D[:, 0, 0] = D[:, -1, 0] = 0; s.D = D; s.ve = (nt-1)/(nt+nb-2); s.m.solid = D; s.m.whole = False; s.tt = np.linspace(0, 1, nu); s.sheet_z(); s.edge_(); s.wide = float(E[:, 0].max()); s.wings_ = wings; return s
    def sheet_z(s):  # the height of the middle of the sheet over every place of the flat animal, kept from before the face was cut in
        D = s.D; nt = int(round(s.ve*(D.shape[1]-1)))+1; T = D[:, :nt]; f = np.linspace(0, 1, nt); fb = np.linspace(1, 0, D.shape[1]-nt+1); B = np.stack([np.stack([np.interp(f, fb[::-1], D[i, nt-1:, k][::-1]) for k in range(3)], -1) for i in range(len(D))]); M_ = (T+B)/2; n = 140; s.zl = lo = np.array([0, D[..., 1].min()]); s.zs = sp = np.array([D[..., 0].max(), np.ptp(D[..., 1])])/(n-1); I = np.round((M_[..., :2].reshape(-1, 2)-lo)/sp).astype(int).clip(0, n-1); Z, C = np.zeros((n, n)), np.zeros((n, n)); np.add.at(Z, (I[:, 0], I[:, 1]), M_[..., 2].ravel()); np.add.at(C, (I[:, 0], I[:, 1]), 1.0)
        for _ in range(60):
            if (C > 0).all(): break
            Zp, Cp = np.pad(Z, 1), np.pad(C, 1); a = sum(np.roll(Zp, d, (0, 1)) for d in ((0, 1), (1, 0), (0, -1), (-1, 0)))[1:-1, 1:-1]; b = sum(np.roll(Cp, d, (0, 1)) for d in ((0, 1), (1, 0), (0, -1), (-1, 0)))[1:-1, 1:-1]; e = (C == 0) & (b > 0); Z[e], C[e] = a[e]/b[e], 1.0
        s.zm = Z/np.maximum(C, 1e-9)
    def below(s, P):  # how far a place lies under the middle of the sheet, in pixels
        q = (np.stack([np.abs(P[..., 0]), P[..., 1]], -1)-s.zl)/s.zs; n = len(s.zm); q = q.clip(0, n-1.001); i = q.astype(int); f = q-i; g = lambda a, b: s.zm[np.minimum(i[..., 0]+a, n-1), np.minimum(i[..., 1]+b, n-1)]; z = (g(0, 0)*(1-f[..., 1])+g(0, 1)*f[..., 1])*(1-f[..., 0])+(g(1, 0)*(1-f[..., 1])+g(1, 1)*f[..., 1])*f[..., 0]; return (z-P[..., 2])*s.K
    def raybones(s, head, neck, root, tail):
        """tail = places (px, py seen from the side) of its joints; the wings get two links on every side."""
        X = s.X; w1, w2 = (a*s.wide for a in s.wings_); y = X(root, 450)[1]; z = X(root, s.mid(root))[2]; s.m.bones_(('Root', None, (0, y, z)), ('Neck', 'Root', X(neck, s.mid(neck))), ('Head', 'Neck', X(head, s.mid(head)))); up = 'Root'
        for i, p in enumerate(tail): s.m.bones_((f'T{i+1}', up, X(*p))); up = f'T{i+1}'
        s.m.bones_(('WingL', 'Root', (w1, y, z)), ('WingTL', 'WingL', (w2, y, z))); s.nt = len(tail); s.joint = [('Head', head), ('Neck', neck), ('Root', root), ('T1', tail[0][0])]; yh, yn, yt = X(head, 0)[1], X(neck, 0)[1], X(tail[0][0], 0)[1]; W0 = s.wide
        def W(P, u=None, v=None):
            x, yy = np.abs(P[..., 0]), P[..., 1]; a = St(w1-0.16*W0, w1+0.16*W0, x); b = St(w2-0.14*W0, w2+0.14*W0, x); c = 1-a; h_ = St((yh+yn)/2+0.10, (yh+yn)/2-0.10, yy); n = St((yn+y)/2+0.14, (yn+y)/2-0.14, yy)*(1-h_); t_ = St(yt-0.12, yt+0.10, yy); return {'Head': c*h_, 'Neck': c*n, 'T1': c*t_*(1-h_-n), 'Root': c*(1-h_-n)*(1-t_), 'WingL': a*(1-b), 'WingTL': a*b}
        s.W = s.Wj = W; s.m.hold = W; s.fins_.append(dict(b=['WingL', 'WingTL'], ax=(0, -1, 0), amp=15, ax2=(1, 0, 0), amp2=4, lag=0.85, rate=1, ph=0, oax=(0, -1, 0), open=10, fold=-12)); return s
    def whip(s, pts, radii, col, tip=None, n=22, k=8, px=(170, 30), bands=0, band=None, par0='Root', W=None, first=0):
        """The tail of a ray along places (px, py) of the side view, riding T1, T2 ..."""
        X = s.X; P = X.l(pts); D = tube(P, cap([r/s.K for r in radii], 0.05), 121, 33); L_ = D.mean(1)[:, 1]; Cn = D.mean(1); at = [np.linalg.norm(Cn-s.m.pos(f'T{i+1}'), axis=1).argmin()/(len(Cn)-1) for i in range(s.nt)]; wr = along_t([par0]+[f'T{i+1}' for i in range(s.nt)], at, 0.05); A, B = H(col), H(tip or col); C = H(band) if band else None
        def paint(q): c = mixc(A, B, St(0.1, 0.9, q.u)); c = mixc(c, C, St(0.60, 0.75, 0.5+0.5*np.cos(TAU*q.u*bands))) if band else c; return lift(deepen(c, 0.30*St(0, -1, q.N[..., 2])), 0.12*St(0.4, 1, q.N[..., 2])), 0.0, 0.34
        s.m.add(Patch(D, paint, lambda P_, u, v: wr(u), n, k, px, name='whip', ao=0.6, lod=(max(6, n//2), 5))); return s
    def arm(s, name, pts, radii, col, tip=None, par='Head', cuts=(0, 0.28, 0.55, 0.8), mirror=True, n=16, k=7, px=(110, 30), mv=None, under=None, dots=0, dot=None, fk=None):
        """A tentacle: a thicker barbel with its own chain and, if wanted, suckers or bands along it."""
        X = s.X; P = [X(p[0], p[1], p[2]/s.K) for p in pts]; C = curve(P, 201, 0.004, smooth=True); L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; L_ /= L_[-1]; names = [f'{name}{i+1}'+('L' if mirror else '') for i in range(len(cuts))]; s.m.bones_(*[(nm, par if i == 0 else names[i-1], [np.interp(c, L_, C[:, j]) for j in range(3)]) for i, (nm, c) in enumerate(zip(names, cuts))]); wr = along_t(names, list(cuts[1:]), 0.08); A, B = H(col), H(tip or col); U = H(under) if under else None; O = H(dot) if dot else None
        def paint(q):
            c = mixc(A, B, St(0.25, 1, q.u)); h = 0.0; dn = np.cos(TAU*q.v+(math.pi/2 if True else 0)); c = mixc(c, U, St(0.35, 0.70, dn)) if under else c
            if dots: a = np.abs((q.u**0.85*dots) % 1-0.5); r = np.hypot(a*2.0, (1-dn)*2.6); g = St(0.62, 0.45, r); c = mixc(c, O, g); h = 0.010*g
            return lift(deepen(c, 0.25*St(0, -1, q.N[..., 2])), 0.12*St(0.4, 1, q.N[..., 2])), h, 0.30
        s.m.add(Patch(tube(P, cap([r/s.K for r in radii], 0.08), 161, 33), paint, lambda P_, u, v: wr(u), n, k, px, mirror=mirror, name='arm', lod=(max(5, n//2), 4), ao=0.7)); s.fins_.append({**fm.whisk(names, 10, 8, 0.8), **(mv or {})}); return s
    # -- the skin ----------------------------------------------------------------------------------------------------------
    def paint(s, *layers, rough=0.32):
        X = s.X
        def skin(q):
            x, y = s.sheet(q.P); c = np.zeros(q.P.shape); h = np.zeros(x.shape); r = np.full(x.shape, float(rough)); k = Q(); k.q, k.x, k.y, k.v, k.u, k.N, k.P, k.r = q, x, y, q.v, q.u, q.N, q.P, r; k.t = np.interp(q.u, np.linspace(0, 1, len(s.tt)), s.tt)
            for f in layers: c, h = f(c, h, k)
            return c, h, k.r
        s.skin = skin; return s
    def surf(s): return Surf(s.m, s.X)
    def sheet(s, P): return (s.X.ox+P[..., 1]*s.K, 100+np.abs(P[..., 0])*s.K) if s.flat else s.X.at(P)  # a flat animal is drawn from above: py 100 is its middle line
    def hit(s, px, py, sf=None):
        sf = sf or s.surf()
        if not s.flat: return sf(px, py)
        h = sf.t.ray_cast(Vector(((py-100)/s.K, (px-s.X.ox)/s.K, 9)), Vector((0, 0, -1)), 20); return np.array(h[0]) if h[0] is not None else None
    def ground(s, back, side, belly, a=(0.12, 0.42), b=(0.58, 0.80), sheen=0.16):
        B, M_, L = H(back), H(side), H(belly)
        def f(c, h, k): c = mixc(B, M_, St(*a, k.v)); c = mixc(c, L, St(*b, k.v)); return lift(c, sheen*np.exp(-((k.v-0.20)/0.07)**2)), h
        return f
    def along(s, *keys, k=1.0, top=0.0, low=1.0):  # colours from nose to tail (px, colour), between two heights of the flank
        def f(c, h, q): return mixc(c, ramp(q.x, *keys), k*St(top-0.06, top+0.06, q.v)*St(low+0.06, low-0.06, q.v) if (top, low) != (0.0, 1.0) else np.full(q.x.shape, k)), h
        return f
    def patch(s, pts, col, soft=1.6, rim=None, rimw=5.0, k=1.0, high=0.0, col2=None, smooth=True, shade=0.0):
        d_ = s.X.shape(pts, smooth=True if smooth else None); C = H(col); R = H(rim) if rim else None; C2 = H(col2) if col2 else None
        def f(c, h, q):
            d = d_(q.x, q.y); c = deepen(c, shade*np.exp(np.minimum(d, 0)/7)*St(1, -1, d)) if shade else c; g = C if C2 is None else mixc(C, C2, St(0.12, 0.85, q.v)); c = mixc(c, R, k*ink(d+rimw, soft)) if rim else c; return mixc(c, g, k*ink(d, soft)), h+high/s.K*St(-3, 4, d)
        return f
    def line(s, pts, w, col, soft=1.4, rim=None, rimw=4.0, k=1.0, high=0.0, smooth=True):
        d_ = s.X.line(pts, w, smooth=smooth if smooth else None); C = H(col); R = H(rim) if rim else None
        def f(c, h, q): d = d_(q.x, q.y); c = mixc(c, R, k*ink(d+rimw, soft)) if rim else c; return mixc(c, C, k*ink(d, soft)), h+high/s.K*St(-3, 3, d)
        return f
    def bars(s, xs, w, col, col2=None, bend=26, top=0.0, low=1.0, soft=2.0, rim=None, rimw=6, k=1.0, wob=0.0, taper=0.0, high=0.0):
        """Upright stripes: xs = their places on the middle line, w = half widths; they bow towards the tail like the muscles do."""
        ws = list(w) if isinstance(w, (list, tuple)) else [w]*len(xs); C, C2 = H(col), H(col2 or col); R = H(rim) if rim else None
        def f(c, h, q):
            d = np.full(q.x.shape, -99.0)
            for i, (a, b) in enumerate(zip(xs, ws)): d = np.maximum(d, b*(1-taper*St(0.35, 0.95, q.v))-np.abs(q.x-a-bend*(1-(2*q.v-1)**2)+bend*0.5+wob*np.sin(q.y*0.055+i*1.9)))
            g = k*St(top-0.05, top+0.05, q.v) if top > 0 else k; g = g*St(low+0.05, low-0.05, q.v) if low < 1 else g; c = mixc(c, R, g*ink(d+rimw, soft)) if rim else c; return mixc(c, mixc(C, C2, St(0.1, 0.8, q.v)), g*ink(d, soft)), h+high/s.K*St(-3, 3, d)*g
        return f
    def dots(s, L_, col, ring=None, ringw=4.0, soft=1.2, high=0.0, core=None, k=1.0):
        """Round spots (px, py, radius) that stay round on the skin."""
        sf = Surf(s.m, s.X); P_ = [(abs(p[0]), p[1], p[2], a[2]/s.K) for a in L_ for p in [s.hit(a[0], a[1], sf)] if p is not None]; C = H(col); R = H(ring) if ring else None; O = H(core) if core else None
        def f(c, h, q):
            A = np.stack([np.abs(q.P[..., 0]), q.P[..., 1], q.P[..., 2]], -1); _, d = spots(A, P_); d = -d*s.K; c = mixc(c, R, k*ink(d+ringw, soft)) if ring else c; c = mixc(c, C, k*ink(d, soft))
            if core: _, e = spots(A, [(*p[:3], p[3]*0.45) for p in P_]); c = mixc(c, O, k*ink(-e*s.K, soft))
            return c, h+high/s.K*St(-2, 4, d)
        return f
    def scales(s, count=9, x0=None, x1=None, size=4.0, rim=0.26, glow=0.15, tint=0.0, low=1.0):
        g = coat(s.D, count); a = x0 if x0 is not None else -999
        def f(c, h, q): k = St(a, a+26, q.x)*(St(x1+30, x1, q.x) if x1 else 1)*(St(low+0.05, low-0.05, q.v) if low < 1 else 1); return mail(q, g, c, h, size=size/s.K, rim=rim, glow=glow, tint=tint, k=k)
        return f
    def gill(s, pts, shade=0.40, light=0.30, high=4.0, col=None, w=6.0):
        """The edge of the gill cover: an open line from top to bottom; the cheek in front of it stands out."""
        d_ = s.X.shape([(-400, pts[0][1]-40)]+list(pts)+[(-400, pts[-1][1]+40)]); C = H(col) if col else None; y0, y1 = pts[0][1], pts[-1][1]
        def f(c, h, q):
            d = d_(q.x, q.y); e = St(y0-6, y0+22, q.y)*St(y1+6, y1-22, q.y); c = mixc(c, C, ink(d, 2)) if col else c; c = deepen(c, e*shade*np.exp(-((d+w)/w)**2)*St(1, -2, d)); return lift(c, e*light*np.exp(-((d-w*0.55)/(w*0.55))**2)), h+high/s.K*St(-2, 5, d)*e
        return f
    def glow(s, px, py, r, col, k=0.6):  # a soft spot: a cheek, a warm belly
        C = H(col)
        def f(c, h, q): return mixc(c, C, k*np.exp(-(((q.x-px)/r)**2+((q.y-py)/r)**2)**1.2)), h
        return f
    def mottle(s, col, size=5.0, at=0.55, soft=0.12, k=1.0, seed=0, top=0.0, low=1.0, high=0.0, stretch=(1, 1, 1)):  # cloudy patches
        C = H(col); O = V(seed*3.1, seed*1.7, seed*2.3); T_ = V(*stretch)
        def f(c, h, q): n = 0.5+0.5*noise(np.stack([np.abs(q.P[..., 0]), q.P[..., 1], q.P[..., 2]], -1)*size*T_+O, seed+3); g = St(at-soft, at+soft, n)*(St(top-0.08, top+0.08, q.v) if top > 0 else 1)*(St(low+0.08, low-0.08, q.v) if low < 1 else 1); return mixc(c, C, k*g), h+high/s.K*g
        return f
    def snout(s, x0, x1, col, k=1.0):  # the face from x0 forward in its own colour
        C = H(col)
        def f(c, h, q): return mixc(c, C, k*St(x1, x0, q.x)), h
        return f
    def under(s, col, col2=None, soft=0.012, keep=None):  # the pale underside of a flat animal
        C = H(col); C2 = H(col2 or col)
        def f(c, h, q): k = St(-1.0, 7.0, s.below(q.P)); return mixc(c, mixc(C2, C, St(0.0, 0.55, (q.v-s.ve)/(1-s.ve))), k), h*(1-k)
        return f
    def rimmed(s, col, w=0.05, col2=None):  # a border of its own along the edge of the wings
        C = H(col)
        def f(c, h, q): d = (s.ve-q.v)/s.ve; return mixc(c, C, St(w, w*0.7, d)*St(-0.001, 0.0, d)), h
        return f
    def bloom(s, px, py, r, petal, petal2, heart, heart2, n=8, fringe=None, dark=0.30, turn=0.0, power=0.5):
        """A flower painted on the skin: n petals, a fringe of threads, a heart."""
        A, B, C, D_ = H(petal), H(petal2), H(heart), H(heart2); F_ = [H(c) for c in fringe] if fringe else None
        def f(c, h, q):
            dx, dy = q.x-px, q.y-py; d = np.hypot(dx, dy)/r; a = np.arctan2(dy, dx)+turn; w = np.abs(np.cos(n/2*a)); e = 0.62+0.38*w**power; k = St(e+0.03, e-0.03, d); c = deepen(c, dark*np.exp(-np.maximum(d-e, 0)/0.10)*(1-k)); g = mixc(B, A, St(0.2, 0.95, d/e)); g = deepen(g, 0.30*np.exp(-(w/0.16)**2)*St(0.2, 0.5, d)); g = lift(g, 0.25*np.exp(-((w-1)/0.10)**2)*St(0.3, 0.6, d)); hh = 5.0*k*(0.5+0.5*w)
            if fringe: t = 0.5+0.5*np.cos(a*n*5); m_ = St(0.62, 0.58, d)*St(0.20, 0.24, d); g = mixc(g, mixc(F_[0], F_[1], St(0.38, 0.44, d)), m_*(0.45+0.55*St(0.3, 0.6, t)))
            g = mixc(g, C, St(0.26, 0.22, d)); g = mixc(g, D_, St(0.13, 0.10, d)); return mixc(c, g, k), h*(1-k)+hh/s.K*k
        return f
    def waves(s, col, gap=34, w=8, amp=9, freq=0.045, slant=0.0, x0=-999, x1=9999, k=1.0, soft=2.0, high=0.0, upright=False, drift=0.0):  # wavy lines along (or across) the flank
        C = H(col)
        def f(c, h, q):
            a, b = (q.y, q.x) if upright else (q.x, q.y); p = (b+slant*a+amp*np.sin(a*freq)+amp*0.4*np.sin(a*freq*2.3+1.0))/gap; d = w-np.abs(p-np.round(p))*gap; g = k*St(x0, x0+30, q.x)*St(x1, x1-30, q.x)*ink(d, soft); return mixc(c, C, g), h+high/s.K*g
        return f
    def tbars(s, ts, w, col, bow=0.012, rim=None, rimw=0.004, soft=0.0018, top=0.0, low=1.0, k=1.0, high=0.0):  # rings round a long body at shares of its length
        ws = list(w) if isinstance(w, (list, tuple)) else [w]*len(ts); C = H(col); R = H(rim) if rim else None
        def f(c, h, q):
            d = np.full(q.t.shape, -9.0)
            for a, b in zip(ts, ws): d = np.maximum(d, b-np.abs(q.t-a-bow*(2*q.v-1)**2))
            g = k*(St(top-0.05, top+0.05, q.v) if top > 0 else 1)*(St(low+0.05, low-0.05, q.v) if low < 1 else 1); c = mixc(c, R, g*St(-soft, soft, d+rimw)) if rim else c; return mixc(c, C, g*St(-soft, soft, d)), h+high/s.K*g*St(-soft, soft, d)
        return f
    def tdots(s, L_, col, ring=None, ringw=4, core=None, soft=1.3, high=0.0, squash=1.0):  # spots at (share of the length, share from back to belly, radius in pixels)
        C = H(col); R = H(ring) if ring else None; O = H(core) if core else None; P_ = []
        for t, v, r in L_: i, j = int(np.abs(s.tt-t).argmin()), int(round(v*(s.D.shape[1]-1))); P_.append((*s.D[i, j], r/s.K))
        def f(c, h, q):
            A = np.stack([np.abs(q.P[..., 0]), q.P[..., 1], q.P[..., 2]], -1); _, d = spots(A, P_); d = -d*s.K; c = mixc(c, R, ink(d+ringw, soft)) if ring else c; c = mixc(c, C, ink(d, soft)); c = mixc(c, O, ink(-spots(A, [(*p[:3], p[3]*.45) for p in P_])[1]*s.K, soft)) if core else c; return c, h+high/s.K*St(-2, 4, d)
        return f
    def tramp(s, *keys, k=1.0, top=0.0, low=1.0):  # colours along the length of a long body
        def f(c, h, q): return mixc(c, ramp(q.t, *keys), k*(St(top-0.06, top+0.06, q.v) if top > 0 else 1)*(St(low+0.06, low-0.06, q.v) if low < 1 else np.ones(q.t.shape))), h
        return f
    def cracks(s, col, n=60, w=1.6, seed=3, x0=-999, x1=9999, k=1.0, soft=0.9, low=1.0, high=0.0, glow=None, glowk=0.0):
        """Fine cracks: the borders between n cells scattered over the skin. glow = a halo of its own along them."""
        rng = np.random.default_rng(seed); I = [(rng.integers(3, s.D.shape[0]-3), rng.integers(0, s.D.shape[1])) for _ in range(n*30)]; Q_ = []; gap = 0.0
        P_ = np.array([s.D[i, j] for i, j in I]); keep = [0]; d0 = np.linalg.norm(P_-P_[0], axis=1)
        for _ in range(n-1): j = int(d0.argmax()*0+np.argmax(d0*rng.uniform(0.7, 1.0, len(d0)))); keep.append(j); d0 = np.minimum(d0, np.linalg.norm(P_-P_[j], axis=1))
        S_ = P_[keep]; C = H(col); G = H(glow) if glow else None
        def f(c, h, q):
            A = np.stack([np.abs(q.P[..., 0]), q.P[..., 1], q.P[..., 2]], -1); sh = A.shape[:-1]; A = A.reshape(-1, 3); wob = 0.05*noise(A*7, seed)[:, None]; F = np.empty(len(A))
            for i in range(0, len(A), 40000): d = np.partition(np.linalg.norm((A[i:i+40000]+wob[i:i+40000])[:, None]-S_[None], axis=2), 1, axis=1); F[i:i+40000] = d[:, 1]-d[:, 0]
            F = F.reshape(sh)*s.K*0.5; m_ = k*St(x0, x0+20, q.x)*St(x1, x1-20, q.x)*(St(low+0.05, low-0.05, q.v) if low < 1 else 1); c = mixc(c, G, glowk*m_*np.exp(-F/(w*5))) if glow else c; g = m_*ink(w-F, soft); return mixc(c, C, g), h+high/s.K*g
        return f
    def art(s, lines=(), dots=(), shapes=(), col='#1F4FB4', wash=0.35, k=1.0):  # brush painting in one colour: lines (points, width), leaves (px, py, length, half width, degrees), filled shapes with a paler inside
        L_ = [s.X.line(p, w) for p, w in lines]; Z = [s.X.shape(p, smooth=True) for p in shapes]; C = H(col)
        def f(c, h, q):
            d = np.full(q.x.shape, -99.0)
            for l in L_: d = np.maximum(d, l(q.x, q.y))
            for x, y, l, w, a in dots: r = math.radians(a); u, v = (q.x-x)*math.cos(r)+(q.y-y)*math.sin(r), -(q.x-x)*math.sin(r)+(q.y-y)*math.cos(r); d = np.maximum(d, (1-np.sqrt((u/l)**2+(v/w)**2))*min(l, w))
            for z in Z: e = z(q.x, q.y); c = mixc(c, C, k*wash*ink(e, 1.5)); d = np.maximum(d, 2.6-np.abs(e))
            return mixc(c, C, k*ink(d, 1.1)), h
        return f
    def band_fan(s, base, col, at=(0.3, 0.55, 0.8), w=0.06, k=1.0):  # stripes across the rays of a fin
        C = H(col)
        def f(q): c, h, r = base(q); g = np.max([St(w, w*0.7, np.abs(q.u-a-0.02*np.sin(q.v*19))) for a in at], axis=0); return mixc(c, C, k*g), h, r
        return f
    def seam(s, pts, r, col='#FFD24A', layer='glow', n=None, tip=None, k=5, mirror=True, sink=0.35, name='seam'):
        """A thin raised line that follows the skin through places of the flank."""
        sf = s.surf(); C = curve([(p[0], p[1]) for p in pts], 41, 0.003, smooth=False); P = []
        for a, b in C:
            q = s.hit(a, b, sf)
            if q is not None: P.append(q)
        P = np.array(P); n = n or max(4, int(len(pts)*2.5)); nrm_ = P-np.stack([np.zeros(len(P)), P[:, 1], P[:, 2]], 1); P = P+norm(V(1, 0, 0))*r*(1-sink)*0.3/s.K; D = tube([P[i] for i in np.linspace(0, len(P)-1, 17).round().astype(int)], cap([r/s.K]*9, 0.06), 65, 17); A, B = H(col), H(tip or col)
        s.m.add(Patch(D, (lambda q: mixc(A, B, St(-0.2, 0.8, q.N[..., 0]))) if layer == 'glow' else (lambda q: (lift(np.broadcast_to(A, q.P.shape), 0.4*St(0.5, 1, q.N[..., 2])), 0.0, 0.15)), lambda P_, u, v: s.W(P_), n, k, (max(20, n*5), 8), mirror=mirror, layer=layer, name=name, lod=(max(2, n//3), 3), ao=0.3)); return s
    def tpx(s, px): return float(s.tt[np.abs(s.X.ox+(s.D[:, 0, 1]+s.D[:, -1, 1])/2*s.K-px).argmin()])  # which share of a lofted body lies at px
    # -- the face ----------------------------------------------------------------------------------------------------------
    def mouth(s, px, py, wide=42, up=1.0, low=2.0, smile=12, lip=14, lipc=None, lowc=None, inner=('#C9463A', '#4A0D16'), px_=(150, 40), inpx=(28, 70), **k):
        """px, py = a place inside the snout, a little behind its tip; lip in pixels."""
        s.D, s.Wj = maw(s.m, s.D, s.X(px, py), s.skin, wide=wide, up=up, low=low, smile=smile, lip=lip/s.K, lipc=lipc, lowc=lowc or lipc, inner=inner, W=s.W, px=px_, inpx=inpx, **{**dict(run=1.8, corner=0.45, depth=0.55, crease=0.3), **k}); return s
    def eye(s, px, py, r, look=(0.86, -0.50, 0.08), iris='gold', lash='#1B1420', out=0.60, brow=None, **k):
        sf = Surf(s.m, s.X); p = sf(px, py); x = abs(p[0]) if p is not None else 0.3; E = s.X.eye(px, py, x, r/s.K, look, out=out); s.at = E[0]
        s.D = eye(s.m, s.D, *E, s.skin, iris=IRIS[iris] if isinstance(iris, str) else iris, lash=lash, low=k.pop('low', lash), **{**dict(gaze=(18, 0), size=0.66, pupil=0.62, line=(5.0, 1.0), flick=0.5, fine=0.62, px=(56, 110), ringpx=(110, 44), out=31, brow=brow, clear=10), **k}); return s
    def close(s, nu=30, nv=18, px=(330, 210), lod=(15, 8), dense=None):
        """Lays the skin over the finished head and body."""
        kw = {}
        if dense: pl = [(tuple(s.X(a[0], a[1], (a[3] if len(a) > 3 else 60)/s.K)), a[2]/s.K, 1.8) for a in dense]; kw = dict(us=focus(s.D, 0, nu, pl), vs=focus(s.D, 1, nv, pl))
        s.m.add(Patch(s.D, s.skin, s.Wj, nu, nv, px, half=True, name='body', lod=lod, ao=0.35 if s.flat else 1.0, **kw)); s.body_done = True; return s
    # -- fins --------------------------------------------------------------------------------------------------------------
    def fan(s, col, rays=9, edge=None, ew=0.10, ray=None, scal=0.0, web=0.26, spots=None, r=(0.0, 0.9), rayk=0.7, hem=0.8, h=0.022, fine=5):  # the usual painter of a soft fin
        return finish_fin(col[0], col[1], rays=rays, edge=edge, edgew=ew, ray=ray, rayk=rayk, web=web, scal=scal, fine=fine, h=h, rough=0.32, r0=r[0], r1=r[1], hem=hem, spots=spots)
    def spotted(s, L_, col, ring=None, ringw=3.0):  # marks on a fin: (px, py, r)
        C = H(col); R = H(ring) if ring else None
        def f(q, c):
            x, y = s.X.at(q.P); d = np.full(x.shape, -99.0)
            for a, b, r in L_: d = np.maximum(d, r-np.hypot(x-a, y-b))
            c = mixc(c, R, ink(d+ringw)) if ring else c; return mixc(c, C, ink(d))
        return f
    def bone2(s, name, a, b, par, links=2, side=''):  # a chain of `links` bones from place a towards place b
        names = [name+side] if links == 1 else [f'{name}{"" if i == 0 else "T" if i == 1 else "U"}{side}' for i in range(links)]; a, b = V(a), V(b)
        s.m.bones_(*[(n, par if i == 0 else names[i-1], a+(b-a)*(i/links)*0.95) for i, n in enumerate(names)]); return names
    def median(s, name, root, tip, lead=(), trail=(), paint=None, col=('#888888', '#CCCCCC'), rays=9, links=2, px=(64, 120), nr=5, ns=None, t=(14, 5), par=None, mv=None, sink=0.0, scal=0.0, kind=None, lod=None, straight=False, layer='body', **k):
        """A fin in the middle plane. root = (px, px) along the back ('Dor..') or belly ('Ana..'), or a list of places; tip = its free edge from front to back; lead, trail = places on the way out along both edges."""
        up = not name.startswith('Ana'); X = s.X; fk = {a: k.pop(a) for a in ('edge', 'ew', 'ray', 'web', 'spots', 'r', 'rayk', 'hem', 'h', 'fine') if a in k}; paint = paint or s.fan(col, rays, scal=scal, **fk)
        R_ = [(p, (s.top(p)+sink) if up else (s.bot(p)-sink)) for p in np.linspace(root[0], root[1], 6)] if not isinstance(root[0], (tuple, list)) else list(root); a = np.array([p[:2] for p in R_], float).mean(0); b = np.array([p[:2] for p in tip], float).mean(0)
        nm = s.bone2(name, X(*a), X(*b), par or s.holder(*a[:2]), links); W = chain(nm, [0.5]) if links == 2 else chain(nm, [0.36, 0.68]) if links == 3 else {nm[0]: 1.0}
        E = None if straight else (X.l([R_[0], *lead, tip[0]]), X.l([R_[-1], *trail, tip[-1]])); s.m.add(*fin(X.l(R_), X.l(tip), edges=E, rays=rays, paint=paint, px=px, W=W, nr=nr, ns=ns or max(12, min(26, rays*2)), t0=t[0]/s.K, t1=t[1]/s.K, name=name.lower(), lod=lod or (2, max(4, rays//2+1)), scallop=scal, layer=layer, **k))
        s.fins_.append((fm.dor if up else fm.ana)(**{**(dict(amp=5, open=7, fold=-16) if up else dict(amp=5)), **(mv or {})}, b=tuple(nm))); return s
    def tail(s, root, tip, lead=(), trail=(), paint=None, col=('#888888', '#CCCCCC'), rays=10, px=(130, 130), nr=8, ns=None, t=(20, 7), scal=0.0, name='tail', bones=None, cut=0.36, x=0.0, mirror=False, lod=None, **k):
        """The tail fin: root = its foot from above to below, tip = the free edge from above to below."""
        fk = {a: k.pop(a) for a in ('edge', 'ew', 'ray', 'web', 'spots', 'r', 'rayk', 'hem', 'h', 'fine') if a in k}; paint = paint or s.fan(col, rays, scal=scal, **fk); X = s.X; b = bones or [f'T{s.nt-1}', f'T{s.nt}']
        s.m.add(*fin(X.l(root, x), X.l(tip, x), edges=(X.l([root[0], *lead, tip[0]], x), X.l([root[-1], *trail, tip[-1]], x)), rays=rays, paint=paint, px=px, W=chain(b, [cut] if len(b) == 2 else None), nr=nr, ns=ns or max(14, min(30, rays*2)), t0=t[0]/s.K, t1=t[1]/s.K, name=name, scallop=scal, lod=lod or (3, max(6, rays//2+2)), mirror=mirror, **{**dict(lead=1.0), **k})); return s
    def pair(s, name, root, tip, lead=(), trail=(), out=(0.55, 0.0), paint=None, col=('#888888', '#CCCCCC'), rays=8, links=2, px=(80, 90), nr=6, ns=None, t=(13, 6), par=None, mv=None, sink=16, scal=0.0, lod=None, kind=None, **k):
        """A pair of fins: root = three places on the flank, out = how fast it leaves the body (sideways per length, and per length squared)."""
        fk = {a: k.pop(a) for a in ('edge', 'ew', 'ray', 'web', 'spots', 'r', 'rayk', 'hem', 'h', 'fine') if a in k}; paint = paint or s.fan(col, rays, scal=scal, **fk); X = s.X; sf = Surf(s.m, X); c = np.array([p[:2] for p in root], float).mean(0); p = sf(*c); x0 = abs(p[0]) if p is not None else 0.2
        far = lambda p: (p[0], p[1], p[2]/s.K) if len(p) > 2 else (p[0], p[1], x0+(lambda d: out[0]*d+out[1]*d*d)(math.hypot(p[0]-c[0], p[1]-c[1])/s.K)); L_ = lambda ps: [far(p) for p in ps]; tp = L_(tip)
        b = np.array(tp, float).mean(0); nm = s.bone2(name, X(*c, x0*0.95), X(*b), par or s.holder(*c[:2]), links, 'L'); W = chain(nm, [0.5]) if links == 2 else chain(nm, [0.36, 0.68]) if links == 3 else {nm[0]: 1.0}
        paddle(s.m, X, root, L_(lead), tp, L_(trail), sink=sink/s.K, rays=rays, paint=paint, px=px, W=W, name=name.lower(), nr=nr, ns=ns or max(11, min(22, rays*2)), t0=t[0]/s.K, t1=t[1]/s.K, scallop=scal, lod=lod or (2, max(4, rays//2+1)), **k)
        s.fins_.append({**((kind or (fm.pel if name.startswith('Pel') else fm.pec))(**{**({} if not mv else mv), 'b': tuple(nm)}))}); return s
    # -- extras ------------------------------------------------------------------------------------------------------------
    def spike(s, pts, radii, col, tip=None, W=None, mirror=False, n=10, k=7, px=(70, 26), name='spike', squash=1.0, bands=0, band=None, rough=0.28, ao=0.6, up=(0, 0, 1), end=0.12, layer='body', twist=0.0):
        """A horn, spine, stalk or tusk along places (px, py[, x in pixels])."""
        P = [s.X(p[0], p[1], (p[2] if len(p) > 2 else 0)/s.K) for p in pts]; D = tube(P, cap([r/s.K for r in radii], end), 65, 25, squash=squash, up=up); A, B = H(col), H(tip or col); C = H(band) if band else None
        def paint(q):
            c = mixc(A, B, St(0.15, 0.95, q.u)); h = 0.0
            if bands: g = 0.5+0.5*np.cos(TAU*(q.u*bands+q.v*twist)); c = mixc(c, C, St(0.55, 0.8, g)) if band else deepen(c, 0.35*St(0.6, 0.95, g)); h = 0.012*g
            return lift(deepen(c, 0.25*St(-0.2, -1, q.N[..., 2])), 0.18*St(0.4, 1, q.N[..., 2])), h, rough
        s.m.add(Patch(D, paint, W or {'Head': 1.0}, n, k, px, mirror=mirror, name=name, ao=ao, lod=(max(3, n//2), max(4, k//2+1)), layer=layer)); return s
    def bead(s, px, py, x, r, col, W=None, mirror=False, layer='body', n=(6, 9), name='bead', rough=0.2, tip=None, sq=(1, 1, 1)):
        c = s.X(px, py, x/s.K); D = ball(c, tuple(r/s.K*q for q in sq), n=21, m=25); A, B = H(col), H(tip or col); s.m.add(Patch(D, lambda q: (lift(mixc(A, B, St(-0.6, 0.8, q.N[..., 2])), 0.3*St(0.6, 0.98, q.N@norm((0.5, -0.5, 0.7)))), 0.0, rough), W or {'Head': 1.0}, n[0], n[1], (30, 40), mirror=mirror, layer=layer, name=name, ao=0.4, lod=(3, 5))); return c
    def whisker(s, name, pts, radii, col, tip=None, x=None, par='Head', cuts=(0, 0.33, 0.66), mirror=True, n=12, k=6, px=(80, 16), mv=None):
        """A pair of barbels: places (px, py, x in pixels)."""
        b = barbel(s.m, s.X, name, [(p[0], p[1], p[2]/s.K) for p in pts], 0.2, cap([r/s.K for r in radii], 0.06), col, parent=par, cuts=list(cuts), tip=tip, px=px, mirror=mirror, n=n, k=k); s.fins_.append(fm.whisk(b, **(mv or {}))); return s
    def ridge(s, pts, w, high, col, W=None, n=12, k=5, px=(70, 20), name='crest', **kw):  # a soft raised line laid on the flank
        crest(s.m, s.X, pts, [a/s.K for a in w] if isinstance(w, (list, tuple)) else w/s.K, [a/s.K for a in high] if isinstance(high, (list, tuple)) else high/s.K, col, W=W, n=n, k=k, px=px, name=name, **kw); return s
    def lamp(s, px, py, rx, ry=None, tilt=0, W=None, cols=('#FFFDD2', '#FEF6A4', '#FFD244', '#F3A620'), rise=10, n=6, name='lamp', rows=(0, .55, .80, 1.0), mirror=True, star=0.0, bone=None):
        """A glowing disc (or a star: star = share by which the rim is drawn in between its points) lying on the skin."""
        ry = ry or rx; sf = s.surf(); m0 = s.hit(px, py, sf)
        if m0 is None: raise ValueError(('lamp off the body', px, py))
        g = lambda a, b: (lambda p: p if p is not None and np.linalg.norm(p-m0) < 3*max(rx, ry)/s.K else m0)(s.hit(px+a, py+b, sf)); N = np.cross(g(4, 0)-g(-4, 0), g(0, 4)-g(0, -4)); N = norm(N) if np.linalg.norm(N) > 1e-9 else V(1, 0, 0); N = N if N@(V(0, 0, 1) if s.flat else V(1, 0, 0)) > 0 else -N
        m_ = 10 if star else 4*n; fi = np.linspace(0, TAU, (41 if star else 4*n+1)); wave_ = 1-star*(0.5-0.5*np.cos(5*fi)) if star else np.ones(len(fi)); t = math.radians(tilt); hh = np.interp(rows, [0, .55, .8, 1.0], [1.0, .9, .62, -.4])*rise/s.K; D = np.zeros((len(rows), len(fi), 3))
        for i, r in enumerate(rows):
            for j, a in enumerate(fi): dx, dy = rx*r*math.sin(a)*wave_[j], -ry*r*math.cos(a)*wave_[j]; D[i, j] = g(dx*math.cos(t)-dy*math.sin(t), dx*math.sin(t)+dy*math.cos(t))+N*hh[i]
        A = [H(c) for c in cols]; ro = np.array(rows); W = {bone: 1.0} if bone else W or (lambda P, u, v: s.W(P)); at_ = lambda u: np.interp(u, np.linspace(0, 1, len(ro)), ro)
        s.m.add(Patch(D, lambda k: mixc(mixc(mixc(A[0], A[1], St(.05, .50, at_(k.u))), A[2], St(.50, .82, at_(k.u))), A[3], St(.84, 1.0, at_(k.u))), W, len(rows)-1, 10 if star else n+3, (8, 8), mirror=mirror, layer='glow', name=name, out=N, lod=(1, 5 if not star else 10), us=np.linspace(0, 1, len(rows)), vs=np.linspace(0, 1, 11) if star else None, lus=[0, 1], lvs=np.linspace(0, 1, 11) if star else None))
        if bone: s.m.bones_((bone, s.holder(px) if not s.flat else 'Root', m0-N*0.02))
        return s
    def teeth(s, L_, col='#FFF8EA', W=None, r=5, n=3, k=5):  # small cones on the lips: (px, py, x, dx, dy) in pixels
        for a in L_: s.spike([(a[0], a[1], a[2]), (a[0]+a[3]*0.6, a[1]+a[4]*0.6, a[2]), (a[0]+a[3], a[1]+a[4], a[2])], [r, r*0.7, r*0.1], col, W=W or {'Head': 1.0}, mirror=abs(a[2]) > 2, n=n, k=k, px=(10, 10), name='tooth', ao=0.2)
        return s
    def fangs(s, n=5, size=16, r=6, low=True, up=True, wide=0.80, col='#FFF8EA', lean=0.35, big=None, out=0):
        """Teeth that stand on the lips and close towards each other; big = {number: times larger}."""
        out0 = out; L_ = next(p for p in s.m.patches if p.name == 'lips').D; f_ = L_[:-1, 2]; c = f_.mean(0); jaw = 'Jaw'
        for sg, on, bone in ((1, up, 'Head'), (-1, low, jaw)):
            if not on: continue
            for i, a in enumerate(np.linspace(-wide, wide, n)):
                b = math.acos(np.clip(a, -1, 1)); b = b if sg > 0 else TAU-b; g = b/TAU*96; j = int(round(g)) % 96; k_ = np.linalg.norm(np.diff(f_, axis=0), axis=1); arc = np.r_[0, np.cumsum(k_)]; want = f_[int(np.interp(b, np.linspace(0, TAU, len(f_)), np.arange(len(f_))))]
                j = int(np.argmin(np.where(np.sign(f_[:, 2]-np.interp(f_[:, 0], np.sort(f_[[0, len(f_)//2], 0]), f_[[0, len(f_)//2], 2][np.argsort(f_[[0, len(f_)//2], 0])])) == sg, np.abs(f_[:, 0]-a*f_[:, 0].max()), 99))); p = f_[j]; k = (big or {}).get(i, 1.0)*(1-0.35*abs(a)); out = norm(V(p[0]-c[0], p[1]-c[1]-0.25, 0)); o_ = out0; d = norm(V(0, 0, -sg)+out*lean); e = p-V(0, 0, -sg)*r*0.5/s.K; e = e+V(p[0]-c[0], p[1]-c[1]-0.25, 0)/max(np.linalg.norm(p-c), 1e-6)*0+norm(V(0.6*(p[0]-c[0]), -0.25, 0))*o_/s.K; q = size*k/s.K; D = tube([e, e+d*q*0.55, e+d*q-out*q*0.10], cap([r*k/s.K, r*k*0.75/s.K, r*k*0.18/s.K], 0.10), 33, 17); s.m.add(Patch(D, lambda q_, c_=H(col): deepen(np.broadcast_to(c_, q_.P.shape), 0.30*St(0.35, 0.0, q_.u)), {bone: 1.0}, 3, 5, (12, 12), name='tooth', ao=0.2, lod=(2, 3), rough=0.2))
        return s
    def beak(s, pts, radii, hinge, col, tip=None, squash=0.7, n=14, k=8, px=(110, 30), **kw):  # the lower half of a long bill, on a jaw of its own
        s.m.bones_(('Jaw', 'Head', s.X(*hinge))); return s.spike(pts, radii, col, tip, W={'Jaw': 1.0}, n=n, k=k, px=px, name='beak', squash=squash, up=(0, 0, 1), end=0.05, **kw)
    def leaf(s, name, root, tip, w, c0, c1, vein, par='Root', x=0.0, mirror=False, bend=(0, 0), rim=None, px=(50, 40), t=(7, 3), W=None, nr=5, ns=8, mv=None, notch=0.0, wave=0.0):
        """One leaf or petal from a place to its point (px, py, x in pixels), w = half its width."""
        a, b = V(*s.X(root[0], root[1], (root[2] if len(root) > 2 else 0)/s.K)), V(*s.X(tip[0], tip[1], (tip[2] if len(tip) > 2 else 0)/s.K)); d = norm(b-a); L_ = np.linalg.norm(b-a); up = V(0, d[2], -d[1]); up = norm(up) if np.linalg.norm(up) > 0.2 else V(0, 1, 0); sd = norm(np.cross(d, up)); m_ = V(0, bend[0], -bend[1])/s.K; g = lambda q, o: a+(b-a)*q+m_*math.sin(math.pi*q)+up*o*w/s.K
        lead, trail = [g(q, o) for q, o in ((0.0, 0.10), (0.18, 0.55), (0.45, 1.0), (0.75, 0.75), (0.93, 0.30))], [g(q, -o) for q, o in ((0.0, 0.10), (0.18, 0.55), (0.45, 1.0), (0.75, 0.75), (0.93, 0.30))]; tp = [lead[-1], g(1.0-notch, 0.0), trail[-1]]; A, B, C = H(c0), H(c1), H(vein); R = H(rim) if rim else None
        def paint(q): v = np.abs(q.v-0.5)*2; c = mixc(A, B, St(0.05, 0.95, q.u)); c = mixc(c, C, 0.9*St(0.13, 0.05, v)*St(1.0, 0.8, q.u)); z = np.abs(((q.u*5-v*1.1) % 1)-0.5); c = mixc(c, C, 0.55*St(0.07, 0.02, z)*St(0.05, 0.2, v)*St(0.98, 0.8, v)); c = mixc(c, R, np.maximum(St(0.80, 0.92, v), St(0.90, 0.96, q.u))) if rim else c; return c, 0.012*St(0.16, 0.04, v), 0.34
        W = W or None; nm = None
        if W is None: nm = s.bone2(name, a, b, par, 1, 'L' if mirror else ''); W = {nm[0]: 1.0}
        s.m.add(*fin([lead[0], a, trail[0]], tp, edges=(lead, trail), rays=2, pleat=0.0, paint=paint, px=px, W=W, nr=nr, ns=ns, t0=t[0]/s.K, t1=t[1]/s.K, name=name.lower(), mirror=mirror, inset=0.05, lod=(2, 3), ref=tuple(np.cross(d, up)))); 
        if nm: s.fins_.append({**dict(b=nm, ax=tuple(sd), amp=6, lag=0, rate=1, ph=root[0]*0.0013, oax=tuple(sd), open=6, fold=-8), **(mv or {})})
        return s
    # -- the finished animal -----------------------------------------------------------------------------------------------
    def move(s, sig, amp=11, lag=0.8, beat=0.8, sway=0.45, flutter=2.0, gape=3.5, spine=None, axis='h', fins=(), **k):
        n = s.nt; sp = spine or ([(b, -0.55 if i < s.chain_.index('Root') else 1.0+0.03*i) for i, b in enumerate(s.chain_) if b not in ('Root', 'Head')] if hasattr(s, 'chain_') else [(f'T{i+1}', 0.25+1.15*(i/max(n-1, 1))**1.1) for i in range(n)]); S = dict(spine=sp, amp=amp, lag=lag, beat=beat, sway=sway, flutter=flutter, gape=gape, axis=axis, fins=s.fins_+list(fins), sig=sig, fps=FPS, **k); fm.author(s.m, S); s.m.fps['reveal_'+moves.weight_class(s.id)] = 16
        q_ = lambda q: type(q)([round(x*1024)/1024 for x in q]); wrap = lambda f: lambda t, u: {b: (q_(q), l) for b, (q, l) in f(t, u).items()}; s.m.clips = {k_: (a, b, wrap(f)) for k_, (a, b, f) in s.m.clips.items()}; s.m.view = s.view; return s.m

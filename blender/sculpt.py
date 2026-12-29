# Sculpting with signed distance fields: smooth unions, carved sockets, analytic normals, baked paint.
# A Sculpt is modelled for x >= 0 and mirrored, so both sides share one texture area. Everything is original geometry.
import bpy, bmesh, math, numpy as np, os, base64
from kit import *
from kit import _w, _c
import kit
def nrm(a): return a/np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)
def smv(x): x = np.clip(x, 0, 1); return x*x*(3-2*x)
def lerp(a, b, t): t = np.asarray(t)[..., None]; return np.asarray(a)*(1-t)+np.asarray(b)*t
# -- noise -------------------------------------------------------------------------------------------------------
def _hash(i, j, k, s=0):
    h = (i*374761393+j*668265263+k*2147483647+s*1274126177) & 0xffffffff; h = ((h ^ (h >> 13))*1274126177) & 0xffffffff; return ((h ^ (h >> 16)) & 0xffff)/65535.0
def noise(P, s=0):  # value noise -1..1, vectorised
    P = np.asarray(P, float); I = np.floor(P).astype(np.int64); f = P-I; u = f*f*(3-2*f); r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): r = r+_hash(I[..., 0]+a, I[..., 1]+b, I[..., 2]+c, s)*(u[..., 0] if a else 1-u[..., 0])*(u[..., 1] if b else 1-u[..., 1])*(u[..., 2] if c else 1-u[..., 2])
    return r*2-1
def fbm(P, s=0, o=3): return sum(noise(np.asarray(P)*2.03**i, s+i)*0.5**i for i in range(o))/(2-0.5**(o-1))
def strands(P, flow=(0, 1, 0), fine=13, long=1.7, s=0):  # hair-like streaks running along `flow`
    f = norm(flow); a = norm(np.cross(f, (0.3, 0.2, 1))); b = np.cross(f, a); W = P+0.12*np.stack([fbm(P*1.7, s+5, 2), fbm(P*1.7, s+9, 2), fbm(P*1.7, s+11, 2)], -1)
    return 0.62*noise(np.stack([W@a*fine, W@f*long, W@b*fine], -1), s)+0.38*noise(np.stack([W@a*fine*2.1, W@f*long*1.8, W@b*fine*2.1], -1), s+3)
# -- primitives: each returns distance for an (N,3) array and knows its bounds -------------------------------------
class Prim:
    def __init__(s, f, lo, hi, W, k, op): s.f, s.lo, s.hi, s.W, s.k, s.op = f, np.array(lo, float), np.array(hi, float), W, k, op
def rotm(rot): from mathutils import Euler; return np.array(Euler(rot, 'XYZ').to_matrix())
def ell(c, r, rot=(0, 0, 0), W=None, k=0.12, op='+'):
    c = V(c); r = np.array(r if hasattr(r, '__len__') else (r, r, r), float); R_ = rotm(rot); m = float(max(r))
    def f(P): q = (P-c)@R_; a = np.linalg.norm(q/r, axis=1); b = np.linalg.norm(q/(r*r), axis=1); return np.where(b > 1e-6, a*(a-1)/np.maximum(b, 1e-6), -min(r))
    return Prim(f, c-m, c+m, W, k, op)
def tube(pts, radii, W=None, k=0.12, op='+', squash=(1, 1, 1), n=None, power=None):
    sq = np.array(squash, float); n = n or max(6, 5*(len(pts)-1)); C = catmull(pts, n)/sq; Rr = np.maximum(catmull([(r,) for r in radii], n)[:, 0], 0.004); ms = float(min(sq))
    lo = (C-Rr[:, None]).min(0)*sq; hi = (C+Rr[:, None]).max(0)*sq
    def f(P):
        q = P/sq; best = np.full(len(P), 1e9)
        for i in range(n-1): a, d = C[i], C[i+1]-C[i]; t = np.clip(((q-a)@d)/max(d@d, 1e-9), 0, 1); best = np.minimum(best, np.linalg.norm(q-a-t[:, None]*d, axis=1)-(Rr[i]+(Rr[i+1]-Rr[i])*t))
        return best*ms
    return Prim(f, lo, hi, W, k, op)
def smin(a, b, k):
    if k <= 0: return np.minimum(a, b)
    h = np.clip(0.5+0.5*(b-a)/k, 0, 1); return b*(1-h)+a*h-k*h*(1-h)
class Sculpt:
    def __init__(s, cell=0.045, tris=3000, focus=None, paint=None, height=None, rough=0.8, tau=0.05, name=''): s.p = []; s.cell, s.tris, s.focus, s.paint, s.height, s.rough, s.tau = cell, tris, focus, paint, height, rough, tau
    def add(s, *ps):
        for p in ps: s.p.append(p)
        return s
    def field(s, P):  # mirrored field; prims are only written for x >= 0
        Q = P.copy(); Q[:, 0] = np.abs(Q[:, 0]); d = np.full(len(P), 1.0)
        for p in s.p:
            m = np.all((Q > p.lo-p.k-0.3) & (Q < p.hi+p.k+0.3), axis=1)
            if not m.any(): continue
            v = p.f(Q[m]); d[m] = smin(d[m], v, p.k) if p.op == '+' else -smin(-d[m], v, p.k)
        return d
    def grad(s, P, e=0.012): return nrm(np.stack([s.field(P+np.array(a)*e)-s.field(P-np.array(a)*e) for a in ((1, 0, 0), (0, 1, 0), (0, 0, 1))], 1))
    def weights(s, P):
        ps = [p for p in s.p if p.op == '+' and p.W is not None]; D = np.stack([np.where(np.all((P > p.lo-0.6) & (P < p.hi+0.6), axis=1), p.f(P), 9.0) for p in ps], 1); D -= D.min(1, keepdims=True); K = np.exp(-D/s.tau); K[K < 0.02] = 0; K /= K.sum(1, keepdims=True); out = []
        for i, q in enumerate(P):
            acc = {}
            for j in np.nonzero(K[i])[0]:
                w = ps[j].W; w = {w: 1.0} if isinstance(w, str) else w if isinstance(w, dict) else w(q)
                for b, v in w.items(): acc[b] = acc.get(b, 0)+v*K[i, j]
            out.append(acc)
        return out
    def mesh(s, tris):
        import openvdb
        c = s.cell; pl = [p for p in s.p if p.op == '+']; lo = np.min([p.lo for p in pl], 0)-3*c; hi = np.max([p.hi for p in pl], 0)+3*c; lo[0] = -3*c; n = np.ceil((hi-lo)/c).astype(int)+1
        G = np.stack(np.meshgrid(*[lo[i]+np.arange(n[i])*c for i in range(3)], indexing='ij'), -1).reshape(-1, 3); D = np.concatenate([s.field(g) for g in np.array_split(G, max(1, len(G)//400000))]).reshape(n)
        g = openvdb.FloatGrid(1.0); g.copyFromArray(np.clip(D, -1, 1).astype(np.float32)); pts, tr, qd = g.convertToPolygons(0.0, 0.0); pts = np.array(pts)*c+lo; F = [tuple(int(i) for i in q) for q in qd]+[tuple(int(i) for i in t) for t in tr]
        me = bpy.data.meshes.new('sc'); me.from_pydata(pts.tolist(), [], F); ob = bpy.data.objects.new('sc', me); bpy.context.collection.objects.link(ob); bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=(0, 0, 0), plane_no=(1, 0, 0), clear_inner=True, dist=1e-4)
        for v in bm.verts:
            if v.co.x < 1e-3: v.co.x = 0
        bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free(); vg = ob.vertex_groups.new(name='keep'); co = np.array([v.co[:] for v in me.vertices]); w = np.clip(s.focus(co), 0, 1) if s.focus else np.zeros(len(co))
        for i, q in enumerate(w): vg.add([i], float(q), 'REPLACE')
        md = ob.modifiers.new('d', 'DECIMATE'); md.ratio = min(1, tris/2/max(1, len(me.polygons))); md.vertex_group = 'keep'; md.invert_vertex_group = True; md.vertex_group_factor = 1.6 if s.focus else 0.0
        dg = bpy.context.evaluated_depsgraph_get(); em = ob.evaluated_get(dg).data; P = np.array([v.co[:] for v in em.vertices]); FF = [tuple(q.vertices) for q in em.polygons]; bpy.data.objects.remove(ob)
        P[np.abs(P[:, 0]) < 1.5e-3, 0] = 0
        for _ in range(2):  # settle vertices back onto the exact surface
            d = s.field(P); N = s.grad(P); step = -N*d[:, None]; step[P[:, 0] == 0, 0] = 0; P = P+np.clip(step, -0.04, 0.04)
        N = s.grad(P); N[P[:, 0] == 0, 0] = 0; N = nrm(N); return P, FF, N
    def part(s, tris=None, layer='body'):
        P, F, N = s.mesh(tris or s.tris); C = s.paint(P, N) if s.paint else np.ones((len(P), 3))*0.8; p = Part(P, F, C, s.weights(P), layer=layer); p.N = N; p.tex = s.paint; p.height = s.height; p.rough = s.rough; p.half = True
        for i in np.nonzero(P[:, 0] == 0)[0]:  # the seam belongs to both sides equally
            w = {}
            for b, v in p.W[i].items(): w[b] = w.get(b, 0)+v/2; w[LR(b)] = w.get(LR(b), 0)+v/2
            p.W[i] = w
        return p
# -- eyes ------------------------------------------------------------------------------------------------------------
def frame(look): l = norm(look); side = norm(np.cross(l, (0, 0, 1))); return side, np.cross(side, l), l  # side points to -x*look... up stays up
def uvball(at, r, seg, rings, axes, t0=0.0, t1=math.pi):  # sphere whose pole is axes[2]
    S, U, L = axes; VV, F = [], []
    for i in range(rings+1):
        t = t0+(t1-t0)*i/rings
        for k in range(seg): a = 2*math.pi*k/seg; VV.append(V(at)+r*(L*math.cos(t)+(S*math.cos(a)+U*math.sin(a))*math.sin(t)))
    for i in range(rings):
        for k in range(seg): F.append((i*seg+k, i*seg+(k+1) % seg, (i+1)*seg+(k+1) % seg, (i+1)*seg+k))
    return np.array(VV), F
def hero_eye(m, at, r, look, iris, iris2, fur, lash, open_=(38, 30), head='Head', pr=0.40, ir=0.74, slit=1.0, white='#fdfbff', lidr=1.09, tilt=0.0, scale=2.6, wet=0.12, catch=0.21):
    """Eyeball that turns, two lids that rotate round it. Returns the control record used by the clips."""
    S, U, L = frame(look); at = V(at); q = math.radians(tilt); S, U = S*math.cos(q)+U*math.sin(q), U*math.cos(q)-S*math.sin(q)
    for n in ('EyeL', 'LidUL', 'LidDL'): m.bone(n, head, at); m.bone(LR(n), head, at*V(-1, 1, 1))
    VV, F = uvball(at, r, 22, 14, (S, U, L)); I1, I2, WH = rgb(iris), rgb(iris2), rgb(white)
    def paint(P, N):
        d = nrm(P-at); x, y, z = d@S, d@U, d@L; a = np.arctan2(y, x); t = np.arccos(np.clip(z, -1, 1)); rad = t/(math.pi*0.5)/0.62; q = np.hypot(x/slit, y)/np.maximum(np.hypot(x, y), 1e-6)*rad  # rad 1 = edge of a big iris
        streak = 0.5+0.5*noise(np.stack([np.cos(a)*7, np.sin(a)*7, rad*2.2], -1), 3); k = smv((rad-pr)/(ir-pr)); c = lerp(I2, I1, np.clip(k*0.8+0.35*streak-0.1-0.45*y/np.maximum(np.hypot(x, y), 1e-6)*(rad < ir), 0, 1))
        c = lerp(c, rgb('#fff6cf'), 0.55*smv((-y-0.12)/0.4)*smv((rad-pr)/0.12)*(rad < ir))  # light pooling low in the iris
        c = lerp(c, I2*0.35, smv((rad-ir+0.07)/0.07)); c = lerp(c, WH*np.array([0.93, 0.93, 1]), smv((rad-ir-0.02)/0.05)); c = lerp(rgb('#0c0b22'), c, smv((q-pr)/0.045)); c = c*(1-0.42*smv((y-0.18)/0.5))[:, None]
        for (hx, hy, hr) in ((-0.17, 0.2, catch), (0.17, -0.17, catch*0.45)): c = lerp(c, np.ones(3), smv((hr-np.hypot(x-hx, y-hy))/0.035))
        return np.clip(c, 0, 1)
    p = Part(VV, F, paint(VV, None), [{'EyeL': 1.0}]*len(VV)); p.N = nrm(VV-at); p.tex = paint; p.rough = wet; p.uvscale = scale; m.both(p)
    fc, lc = rgb(fur) if not callable(fur) else fur, rgb(lash)
    for nm, sg, op in (('LidUL', 1, open_[0]), ('LidDL', -1, open_[1])):
        # a thick shell: its rim is the lash line, its axis is the eye's side axis, so rotation closes it exactly. op = resting angle above/below the gaze
        ax = S; ang = math.radians(op)*sg; D = L*math.cos(ang)+U*math.sin(ang); UU = np.cross(ax, D); UU = UU if UU@U > 0 else -UU; rows, segs = 9, 18; VV, F, E = [], [], []
        for sh, rr in ((0, lidr), (1, 1.012)):
            for i in range(rows+1):
                for k in range(segs+1):
                    u = -1+2*k/segs; v = i/rows; lon = u*math.radians(94); lat = v*math.radians(96)*sg; e = (1-abs(u)**5)
                    d = ax*math.sin(lon)+(D*math.cos(lat)+UU*math.sin(lat))*math.cos(lon); bulge = (0.05*math.exp(-(v/0.11)**2)+0.0)*(1-sh); VV.append(at+d*r*(rr+bulge)); E.append(v)
        n0 = (rows+1)*(segs+1); st = segs+1
        for sh in (0, 1):
            for i in range(rows):
                for k in range(segs): a = sh*n0+i*st+k; f = (a, a+1, a+st+1, a+st); F.append(f if (sh == 0) else f[::-1])
        for k in range(segs): F.append((k+1, k, n0+k, n0+k+1))
        VV = np.array(VV); E = np.array(E)
        if sg < 0: F = [f[::-1] for f in F]
        def lp(P, N, D=D, UU=UU, sg=sg):
            d = nrm(P-at); la = np.degrees(np.arctan2(d@UU*sg, np.maximum(d@D, 1e-3))); base = fc(P, N) if callable(fc) else np.tile(fc, (len(P), 1)); return lerp(np.tile(lc, (len(P), 1)), base, smv((la-(7 if sg > 0 else 2.5))/6))
        q = Part(VV, F, lp(VV, None), [{nm: 1.0}]*len(VV)); q.tex = lp; q.rough = 0.75; q.angle = 60; q.uvscale = 1.3; fixface(q, at); m.both(q)
    m.eyes = dict(side=S, up=U, look=L, r=r, at=at, close=(open_[0]+4, open_[1]-2)); return m.eyes
def fixface(p, at):  # outer faces away from `at`; keeps authored order otherwise
    n = facenormals(p); c = np.array([p.V[list(f)].mean(0) for f in p.F])-at; R0 = np.linalg.norm(c, axis=1); s = np.sum(n*c, 1)
    half = len(p.F)
    if np.sum(s[:max(1, (half-18)//2)]) < 0: p.F = [f[::-1] for f in p.F]
# -- finishing: unwrap, bake, detail levels -------------------------------------------------------------------------------
def unwrap(parts, size):
    VV, F, base, own = [], [], 0, []
    for i, p in enumerate(parts): VV += list(p.V); F += [tuple(q+base for q in f) for f in p.F]; own += [i]*len(p.F); base += len(p.V)
    me = bpy.data.meshes.new('uv'); me.from_pydata([tuple(v) for v in VV], [], F); ob = bpy.data.objects.new('uv', me); bpy.context.collection.objects.link(ob); bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=0.0, area_weight=0.3, correct_aspect=True, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
    uv = np.empty(len(me.loops)*2); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); co = np.array(VV); li = 0; faces = []
    for f in me.polygons: faces.append(list(f.loop_indices))
    for i, p in enumerate(parts):  # equalise texel density, then give faces and eyes more room
        idx = [j for j in range(len(F)) if own[j] == i]; a3 = a2 = 0
        for j in idx[::max(1, len(idx)//400)]: f, l = F[j], faces[j]; a3 += np.linalg.norm(np.cross(co[f[1]]-co[f[0]], co[f[2]]-co[f[0]])); e1, e2 = uv[l[1]]-uv[l[0]], uv[l[2]]-uv[l[0]]; a2 += abs(e1[0]*e2[1]-e1[1]*e2[0])
        k = math.sqrt(a3/max(a2, 1e-12))*getattr(p, 'uvscale', 1.0); ls = np.concatenate([faces[j] for j in idx]); uv[ls] = uv[ls]*k
    me.uv_layers.active.data.foreach_set('uv', uv.ravel()); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, margin=3.0/size, margin_method='FRACTION'); bpy.ops.object.mode_set(mode='OBJECT')
    uv = np.empty(len(me.loops)*2); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); j = 0
    for p in parts: p.UV = [uv[faces[j+q]] for q in range(len(p.F))]; j += len(p.F)
    bpy.data.objects.remove(ob)
def occlusion(parts, rays=26, far=1.6):
    from mathutils.bvhtree import BVHTree
    VV, F = [], []
    for p in parts:
        for s in (1, -1): b = len(VV); VV += [tuple(v*V(s, 1, 1)) for v in p.V]; F += [tuple(i+b for i in f) for f in p.F]
    t = BVHTree.FromPolygons(VV, F); g = math.pi*(3-math.sqrt(5)); D = [Vector((math.cos(i*g)*math.sqrt((i+.5)/rays), math.sin(i*g)*math.sqrt((i+.5)/rays), math.sqrt(1-(i+.5)/rays))) for i in range(rays)]
    for p in parts:
        ao = np.empty(len(p.V)); N = vnormals(p)
        for i, (v, n) in enumerate(zip(p.V, N)):
            n = Vector(n); q = Vector((0, 0, 1)).rotation_difference(n); o = Vector(v)+n*0.03; hit = 0
            for d in D:
                h = t.ray_cast(o, q @ d, far)
                if h[0] is not None: hit += 1-h[3]/far
            ao[i] = 1-hit/rays
        p.ao = ao
def vnormals(p):
    if getattr(p, 'N', None) is not None: return p.N
    N = np.zeros((len(p.V), 3))
    for f, n in zip(p.F, facenormals(p)):
        for i in f: N[i] += n
    return nrm(N)
def bake(model, parts, size, out):
    H_ = W_ = size; pos = np.zeros((H_, W_, 3)); nor = np.zeros((H_, W_, 3)); col = np.zeros((H_, W_, 3)); ao = np.ones((H_, W_)); own = np.full((H_, W_), -1); dens = []
    for pi, p in enumerate(parts):
        N = vnormals(p); a3 = a2 = 0
        for f, u in zip(p.F, p.UV):
            for k in range(1, len(f)-1):
                ix = (f[0], f[k], f[k+1]); T = np.array([u[0], u[k], u[k+1]])*[W_, H_]; x0, y0 = np.floor(T.min(0)-1).astype(int); x1, y1 = np.ceil(T.max(0)+1).astype(int); x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, W_), min(y1, H_)
                if x1 <= x0 or y1 <= y0: continue
                e1, e2 = T[1]-T[0], T[2]-T[0]; det = e1[0]*e2[1]-e1[1]*e2[0]
                if abs(det) < 1e-9: continue
                X, Y = np.meshgrid(np.arange(x0, x1)+.5-T[0, 0], np.arange(y0, y1)+.5-T[0, 1]); b = (X*e2[1]-Y*e2[0])/det; c = (Y*e1[0]-X*e1[1])/det; a = 1-b-c; m = (a > -0.02) & (b > -0.02) & (c > -0.02)
                if not m.any(): continue
                yy, xx = np.nonzero(m); B = np.stack([a[m], b[m], c[m]], 1); r, q = yy+y0, xx+x0; pos[r, q] = B@p.V[list(ix)]; nor[r, q] = B@N[list(ix)]; col[r, q] = B@p.C[list(ix)]; ao[r, q] = B@p.ao[list(ix)]; own[r, q] = pi
                a3 += np.linalg.norm(np.cross(p.V[ix[1]]-p.V[ix[0]], p.V[ix[2]]-p.V[ix[0]])); a2 += abs(det)
        dens.append(math.sqrt(a3/max(a2, 1e-9)))
    hgt = np.zeros((H_, W_)); rgh = np.full((H_, W_), 0.8); spt = np.full((H_, W_), 0.02)
    for pi, p in enumerate(parts):
        m = own == pi
        if not m.any(): continue
        P, N = pos[m], nrm(nor[m]); c = np.clip(p.tex(P, N), 0, 1) if getattr(p, 'tex', None) else col[m]; k = 1-ao[m]*1.0; st = 0.0 if getattr(p, 'uvscale', 1) > 2 else 0.5; tint = np.array([0.6, 0.56, 0.8]); c = c if getattr(p, 'over', None) else c*(1-(k*st)[:, None]*(1-tint)); col[m] = c; spt[m] = dens[pi]
        if getattr(p, 'over', None): c = np.clip(p.over(P, N, c), 0, 1); col[m] = c*(1-(k*st)[:, None]*(1-tint))
        if getattr(p, 'height', None): hgt[m] = p.height(P, N)
        r = getattr(p, 'rough', 0.8); rgh[m] = r(P, N) if callable(r) else r
    fill = own >= 0; G = [col[..., 0], col[..., 1], col[..., 2], hgt, rgh, spt]
    for _ in range(5):
        cnt = np.zeros((H_, W_)); acc = [np.zeros((H_, W_)) for _ in G]
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)):
            f = np.roll(fill, (dy, dx), (0, 1)); cnt += f
            for a, g in zip(acc, G): a += np.roll(g, (dy, dx), (0, 1))*f
        new = (~fill) & (cnt > 0)
        for a, g in zip(acc, G): g[new] = a[new]/cnt[new]
        fill |= new
    col = np.stack(G[:3], -1); gx = (np.roll(hgt, -1, 1)-np.roll(hgt, 1, 1))/(2*spt); gy = (np.roll(hgt, -1, 0)-np.roll(hgt, 1, 0))/(2*spt); edge = own < 0; safe = ~(np.roll(edge, 1, 0) | np.roll(edge, -1, 0) | np.roll(edge, 1, 1) | np.roll(edge, -1, 1) | edge); gx, gy = gx*safe, gy*safe; n = nrm(np.stack([-gx, -gy, np.ones_like(gx)], -1))
    avg = col[own >= 0].mean(0); col[~fill] = avg
    half = lambda a: a.reshape(a.shape[0]//2, 2, a.shape[1]//2, 2, a.shape[2]).mean((1, 3)); nn = nrm(half(n))*0.5+0.5 if size > 512 else n*0.5+0.5; rr = np.repeat(rgh[..., None], 3, -1); rr = half(half(rr)) if size > 512 else half(rr); model.maps = dict(Color=col, Normal=nn, Rough=rr); info = {}
    for k, im in model.maps.items():  # rows bottom-up here (uv space); images are stored top-down
        q = 4 if k == 'Color' else 8 if k == 'Normal' else 16; a = np.clip(np.round(np.clip(im, 0, 1)*255/q)*q, 0, 255).astype(np.uint8)[::-1]; info[k] = kit.pack(os.path.join(ROOT, 'assets', 'mesh', f'{out}.{k}'), np.uint16([a.shape[1], a.shape[0]]).tobytes()+(a.tobytes() if k != 'Rough' else a[..., 0].tobytes()))
    return info
def image(name, a):
    H_, W_ = a.shape[:2]; im = bpy.data.images.new(name, W_, H_, alpha=False); im.colorspace_settings.name = 'sRGB' if name.endswith('Color') else 'Non-Color'; q = np.ones((H_, W_, 4), np.float32); q[..., :3] = a; im.pixels.foreach_set(q.ravel()); im.pack(); return im
# -- hero models: half modelled, mirrored at the end, one texture set, one light version -----------------------------------------
class Hero(Model):
    def __init__(s, name, size=512, lod=0.3): super().__init__(name); s.hero = True; s.size = size; s.lod = lod; s.sculpts = []; s.fps = {}; s.lodtris = 4200
    def add(s, *ps):  # centred pieces
        for p in ps: p.mir = False; s.parts.append(p)
        return ps[0] if ps else None
    def both(s, p): p.mir = True; s.parts.append(p); return p
    def sculpt(s, sc, both=False, uvscale=1.0, tris=None):  # both: a one-sided piece (ear, paw) that is copied to the other side
        s.sculpts.append((sc, both, uvscale, tris)); return sc
    def pairs(s, names, parent, pts):
        for i, (n, p) in enumerate(zip(names, pts)): s.bone(n, parent if i == 0 else names[i-1], p); s.bone(LR(n), (LR(parent) if LR(parent) in s.bi else parent) if i == 0 else LR(names[i-1]), V(p)*V(-1, 1, 1))
class OneSided(Sculpt):  # not mirrored through x = 0
    def field(s, P):
        d = np.full(len(P), 1.0)
        for p in s.p:
            m = np.all((P > p.lo-p.k-0.3) & (P < p.hi+p.k+0.3), axis=1)
            if not m.any(): continue
            v = p.f(P[m]); d[m] = smin(d[m], v, p.k) if p.op == '+' else -smin(-d[m], v, p.k)
        return d
    def mesh(s, tris):
        import openvdb
        c = s.cell; pl = [p for p in s.p if p.op == '+']; lo = np.min([p.lo for p in pl], 0)-3*c; hi = np.max([p.hi for p in pl], 0)+3*c; n = np.ceil((hi-lo)/c).astype(int)+1
        G = np.stack(np.meshgrid(*[lo[i]+np.arange(n[i])*c for i in range(3)], indexing='ij'), -1).reshape(-1, 3); D = s.field(G).reshape(n); g = openvdb.FloatGrid(1.0); g.copyFromArray(np.clip(D, -1, 1).astype(np.float32)); pts, tr, qd = g.convertToPolygons(0.0, 0.0); pts = np.array(pts)*c+lo
        me = bpy.data.meshes.new('sc'); me.from_pydata(pts.tolist(), [], [tuple(int(i) for i in q) for q in qd]+[tuple(int(i) for i in t) for t in tr]); ob = bpy.data.objects.new('sc', me); bpy.context.collection.objects.link(ob); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free()
        md = ob.modifiers.new('d', 'DECIMATE'); md.ratio = min(1, tris/max(1, len(me.polygons))); em = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; P = np.array([v.co[:] for v in em.vertices]); F = [tuple(q.vertices) for q in em.polygons]; bpy.data.objects.remove(ob)
        for _ in range(2): P = P+np.clip(-s.grad(P)*s.field(P)[:, None], -0.03, 0.03)
        return P, F, s.grad(P)
def orient(p):  # outward faces, judged by the analytic normals
    n = facenormals(p); k = sum(1 for f, q in zip(p.F, n) if q@p.N[list(f)].sum(0) < 0)
    if k > len(p.F)/2: p.F = [f[::-1] for f in p.F]
def sculpted(sc, both, uvs, tris):
    p = sc.part(tris or sc.tris); orient(p)
    if isinstance(sc, OneSided): p.half = False; p.W = [dict(w) for w in sc.weights(p.V)]
    p.mir = both or getattr(p, 'half', False); p.uvscale = uvs; return p
def recalc(p):  # consistent winding for hand-built pieces
    me = bpy.data.meshes.new('t'); me.from_pydata([tuple(v) for v in p.V], [], p.F); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.faces.ensure_lookup_table(); p.F = [tuple(v.index for v in f.verts) for f in bm.faces]; bm.free(); bpy.data.meshes.remove(me)
def hero_object(name, parts, bones, uv, mat):
    VV, F, C, N, UV, W, base = [], [], [], [], [], [], 0
    for p in parts:
        nn = vnormals(p)
        for sgn in ((1, -1) if p.mir else (1,)):
            VV += [tuple(v*V(sgn, 1, 1)) for v in p.V]; N += [tuple(v*V(sgn, 1, 1)) for v in nn]; W += [w if sgn > 0 else {LR(k): v for k, v in w.items()} for w in (p.W or [{}]*len(p.V))]
            for i, f in enumerate(p.F):
                q = f if sgn > 0 else f[::-1]; F.append(tuple(v+base for v in q))
                for v in q: C.append(p.C[v]*(1 if uv else lerp(np.array([0.62, 0.6, 0.8]), np.ones(3), getattr(p, 'ao', np.ones(len(p.V)))[v])))
                if uv: u = p.UV[i]; UV += list(u if sgn > 0 else u[::-1])
            base = len(VV)
    me = bpy.data.meshes.new(name); me.from_pydata(VV, [], F); ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob); at = me.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER'); flat = np.ones((len(me.loops), 4)); flat[:, :3] = 1.0 if uv else np.clip(np.array(C), 0, 1); at.data.foreach_set('color_srgb', flat.ravel())
    if uv: l = me.uv_layers.new(name='UV'); l.data.foreach_set('uv', np.array(UV).ravel())
    me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); me.normals_split_custom_set_from_vertices(N)
    for b in bones: ob.vertex_groups.new(name=b[0])
    for i, w in enumerate(W):
        for k, v in limit4(w): ob.vertex_groups[k].add([i], v, 'REPLACE')
    me.materials.append(mat); return ob
def hero_material(m):
    mt = bpy.data.materials.new(m.name+'Skin'); mt.use_nodes = True; nt = mt.node_tree; b = nt.nodes['Principled BSDF']
    for k, sock in (('Color', 'Base Color'), ('Rough', 'Roughness')): t = nt.nodes.new('ShaderNodeTexImage'); t.image = image(f'{m.name}_{k}', m.maps[k]); nt.links.new(t.outputs[0], b.inputs[sock])
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = image(f'{m.name}_Normal', m.maps['Normal']); q = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(t.outputs[0], q.inputs['Color']); nt.links.new(q.outputs[0], b.inputs['Normal']); return mt
def hero_finish(m):
    import time; t0 = time.time(); extra = [p for p in m.parts if p.layer == 'body']; glow = [p for p in m.parts if p.layer != 'body']
    for p in extra+glow:
        if getattr(p, 'fix', False): recalc(p)
    parts = [sculpted(*s) for s in m.sculpts]+extra; unwrap(parts, m.size); occlusion(parts); info = {'maps': bake(m, parts, m.size, m.name)}; obs = {'body': hero_object(m.name, parts, m.bones, True, hero_material(m))}
    paint = paint_material()
    if glow: obs['glow'] = hero_object(m.name+'.glow', glow, m.bones, False, paint)
    info['body'] = export_mesh(obs['body'], m.bones, m.name)
    if glow: info['glow'] = export_mesh(obs['glow'], m.bones, m.name+'.glow')
    low = [sculpted(sc, b, u, int((t or sc.tris)*m.lod)) for sc, b, u, t in m.sculpts]+extra; occlusion(low, 10)
    for p in low:
        if getattr(p, 'tex', None): p.C = np.clip(p.tex(p.V, vnormals(p)), 0, 1)
        elif getattr(p, 'over', None): p.C = np.clip(p.over(p.V, vnormals(p), np.array([rgb(c) for c in p.C])), 0, 1)
    ob = lighter(hero_object(m.name+'.lod1', low, m.bones, False, paint), m.lodtris); info['lod1'] = export_mesh(ob, m.bones, m.name+'.lod1'); ob.hide_render = True; ob.hide_set(True); lod = ob
    arm = bpy.data.armatures.new(m.name+'Rig'); rig = bpy.data.objects.new(m.name+'Rig', arm); bpy.context.collection.objects.link(rig); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
    for (n, par, pos) in m.bones: e = arm.edit_bones.new(n); e.head = pos; e.tail = pos+V(0, 0.45, 0); e.roll = 0; e.parent = arm.edit_bones[par] if par else None
    bpy.ops.object.mode_set(mode='OBJECT'); arm.display_type = 'STICK'
    for ob in [*obs.values(), lod]: md = ob.modifiers.new('Armature', 'ARMATURE'); md.object = rig; ob.parent = rig
    obs['rig'] = rig; info['clipBytes'] = bake_clips(m, rig); info['clips'] = list(m.clips); info['bones'] = len(m.bones); return obs, info

def lighter(ob, tris):
    n = len(ob.data.polygons); nm = ob.name
    if n > tris:
        md = ob.modifiers.new('d', 'DECIMATE'); md.ratio = tris/n; me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()), preserve_all_data_layers=True, depsgraph=bpy.context.evaluated_depsgraph_get()); ob.modifiers.clear(); ob.data = me
        if me.attributes.get('custom_normal'): me.attributes.remove(me.attributes['custom_normal'])
    return ob

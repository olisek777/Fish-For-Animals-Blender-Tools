# Shared modelling kit (run inside Blender: blender -b -P blender/build.py -- names...)
# Model space is Blender's: +Z up, creatures face -Y, 1 unit = 1 stud. Export converts to Roblox (-x, z, y).
import bpy, bmesh, math, os, struct, base64, numpy as np
from mathutils import Vector, Quaternion, kdtree
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def rgb(h):
    if isinstance(h, str):
        h = h.lstrip('#'); return np.array([int(h[i:i+2], 16)/255 for i in (0, 2, 4)])
    return np.array(h, float)
def mix(a, b, t): return rgb(a)*(1-t) + rgb(b)*t
def sm(x): x = min(1, max(0, x)); return x*x*(3-2*x)
def V(*a): return np.array(a if len(a) > 1 else a[0], float)
def norm(v): v = np.array(v, float); n = np.linalg.norm(v); return v/n if n > 1e-9 else v
def catmull(pts, n):
    P = np.array(pts, float); k = len(P)
    if k == 2: return np.array([P[0]*(1-t)+P[1]*t for t in np.linspace(0, 1, n)])
    out = []
    for t in np.linspace(0, k-1, n):
        i = min(int(t), k-2); f = t-i
        p1, p2 = P[i], P[i+1]; p0 = P[i-1] if i > 0 else 2*p1-p2; p3 = P[i+2] if i+2 < k else 2*p2-p1
        out.append(0.5*((2*p1)+(-p0+p2)*f+(2*p0-5*p1+4*p2-p3)*f*f+(-p0+3*p1-3*p2+p3)*f**3))
    return np.array(out)

class Part:
    def __init__(s, V, F, C, W=None, layer='body', fuse=False, angle=60, lift=0.0):
        s.V = np.array(V, float); s.F = [tuple(f) for f in F]; s.C = np.array(C, float); s.W = W; s.layer = layer; s.fuse = fuse; s.angle = angle; s.FC = None
    def move(s, d): s.V = s.V + np.array(d, float); return s
    def xf(s, rot=(0, 0, 0), at=(0, 0, 0), scale=1):
        from mathutils import Euler
        M = np.array(Euler(rot, 'XYZ').to_matrix()); s.V = (s.V*np.array(scale)) @ M.T + np.array(at, float)
        if np.prod(np.array(scale)*np.ones(3)) < 0: s.F = [f[::-1] for f in s.F]
        return s
    def copy(s):
        p = Part(s.V.copy(), list(s.F), s.C.copy(), s.W, s.layer, s.fuse, s.angle); p.FC = None if s.FC is None else s.FC.copy(); return p
    def mirror(s, ren=None):
        p = s.copy(); p.V[:, 0] *= -1; p.F = [f[::-1] for f in p.F]
        if ren and p.W: p.W = [{ren(k): v for k, v in w.items()} for w in p.W]
        return p
def LR(k): return k[:-1]+'R' if k.endswith('L') else k

class Model:
    def __init__(s, name): s.name = name; s.parts = []; s.bones = []; s.bi = {}; s.clips = {}; s.paint = None; s.voxel = None; s.target = 2600; s.smooth = 5
    def bone(s, name, parent, pos): s.bi[name] = len(s.bones); s.bones.append((name, parent, np.array(pos, float))); return name
    def pos(s, n): return s.bones[s.bi[n]][2]
    def add(s, *ps):
        for p in ps: s.parts.append(p)
        return ps[0] if ps else None
    def both(s, p): s.parts.append(p); s.parts.append(p.mirror(LR)); return p
    # smooth weights along a chain of bones (projected on the polyline through their heads)
    def chain(s, names, end=None, soft=0.5):
        H = [s.pos(n) for n in names]; H.append(np.array(end, float) if end is not None else 2*H[-1]-H[-2] if len(H) > 1 else H[-1]+V(0, 1, 0))
        seg = [np.linalg.norm(H[i+1]-H[i])+1e-6 for i in range(len(names))]
        def w(p):
            best, at = 1e9, 0
            for i in range(len(names)):
                d = H[i+1]-H[i]; t = float(np.clip(np.dot(p-H[i], d)/np.dot(d, d), 0, 1)); q = np.linalg.norm(p-(H[i]+d*t))
                if q < best-1e-7: best, at = q, i+t
            i = min(int(at), len(names)-1); f = at-i
            r = {names[i]: 1.0}
            if f < soft and i > 0: k = 0.5+0.5*sm(f/soft); r = {names[i]: k, names[i-1]: 1-k}
            elif f > 1-soft and i+1 < len(names): k = 0.5*sm((f-(1-soft))/soft); r = {names[i]: 1-k, names[i+1]: k}
            return r
        return w

def _w(W, P):
    if W is None: return None
    if isinstance(W, str): return [{W: 1.0}]*len(P)
    if callable(W): return [W(p) for p in P]
    return W
def _c(C, P, U=None):
    if callable(C): return np.array([C(p, *(U[i] if U is not None else ())) for i, p in enumerate(P)])
    return np.tile(rgb(C), (len(P), 1))

# tube of elliptical rings along a curve. radii: (side, up, down). power>2 squares the section.
def loft(pts, radii, C, W=None, seg=16, n=None, up=(0, 0, 1), power=2.0, closed=True, **kw):
    n = n or max(6, len(pts)*4); P = catmull(pts, n)
    R = catmull([r if hasattr(r, '__len__') else (r, r, r) for r in radii], n); R = np.maximum(R, 0.004)
    VV, U = [], []; prev = None
    for i in range(n):
        d = norm(P[min(i+1, n-1)]-P[max(i-1, 0)])  # sections are carried along the curve, so vertical stems never flip
        if prev is None: prev = np.cross(d, norm(up)); prev = V(1, 0, 0) if np.linalg.norm(prev) < 0.2 else prev
        s = norm(prev-d*np.dot(prev, d)); prev = s; u1 = np.cross(s, d)
        for k in range(seg):
            a = 2*math.pi*k/seg; c, q = math.cos(a), math.sin(a)
            c2, q2 = math.copysign(abs(c)**(2/power), c), math.copysign(abs(q)**(2/power), q)
            VV.append(P[i]+s*c2*R[i][0]+u1*q2*(R[i][1] if q > 0 else R[i][2])); U.append((i/(n-1), a))
    F = [(i*seg+k, i*seg+(k+1) % seg, (i+1)*seg+(k+1) % seg, (i+1)*seg+k) for i in range(n-1) for k in range(seg)]
    if closed:
        for i, rev in ((0, True), (n-1, False)):
            VV.append(P[i]); U.append((i/(n-1), math.pi/2)); c = len(VV)-1
            for k in range(seg): t = (i*seg+k, i*seg+(k+1) % seg, c); F.append(t[::-1] if rev else t)
    VV = np.array(VV); p = Part(VV, F, _c(C, VV, U), None, **kw); p.W = _w(W, VV); fixwind(p); return p
def ball(at, r, C, W=None, seg=16, rings=10, rot=(0, 0, 0), **kw):
    r = np.array(r if hasattr(r, '__len__') else (r, r, r), float); VV = [(0, 0, 1)]
    for i in range(1, rings):
        t = math.pi*i/rings
        for k in range(seg): a = 2*math.pi*k/seg; VV.append((math.sin(t)*math.cos(a), math.sin(t)*math.sin(a), math.cos(t)))
    VV.append((0, 0, -1)); L = len(VV)-1; F = [(0, 1+k, 1+(k+1) % seg) for k in range(seg)]
    for i in range(rings-2):
        for k in range(seg): a = 1+i*seg; F.append((a+k, a+seg+k, a+seg+(k+1) % seg, a+(k+1) % seg))
    a = 1+(rings-2)*seg; F += [(L, a+(k+1) % seg, a+k) for k in range(seg)]
    p = Part(np.array(VV)*r, F, np.zeros((len(VV), 3)), None, **kw).xf(rot, at); p.C = _c(C, p.V); p.W = _w(W, p.V); return p
# thin leaf-shaped blade: centre curve, half widths, face normal. Lens section with a soft edge. C(p, u, v) v in -1..1 across
def blade(pts, widths, normal, C, W=None, thick=0.07, n=10, across=4, wave=0.0, **kw):
    P = catmull(pts, n); Wd = np.maximum(catmull([(w,) if not hasattr(w, '__len__') else w for w in widths], n), 0.0)
    N0 = norm(normal); VV, U = [], []; m = across
    for i in range(n):
        d = norm(P[min(i+1, n-1)]-P[max(i-1, 0)]); s = norm(np.cross(d, N0)); N = np.cross(s, d)
        lo = -Wd[i][0]; hi = Wd[i][-1] if len(Wd[i]) > 1 else Wd[i][0]
        for side in (1, -1):
            for k in range(m):
                v = -1+2*k/(m-1); x = lo*(-v) if v < 0 else hi*v; t = thick*(1-v*v)*(1-0.6*i/(n-1))+0.012
                VV.append(P[i]+s*x+N*(side*t+wave*math.sin(v*5+i*0.9)*(i/(n-1)))); U.append((i/(n-1), v))
    st = 2*m; F = []
    for i in range(n-1):
        a, b = i*st, (i+1)*st
        for k in range(m-1): F += [(a+k, a+k+1, b+k+1, b+k), (a+m+k+1, a+m+k, b+m+k, b+m+k+1)]
        F += [(a+m-1, a+2*m-1, b+2*m-1, b+m-1), (a+m, a, b, b+m)]
    a = (n-1)*st; F.append(tuple([a+k for k in range(m)]+[a+m+k for k in reversed(range(m))])); F.append(tuple([k for k in reversed(range(m))]+[m+k for k in range(m)]))
    VV = np.array(VV); p = Part(VV, F, _c(C, VV, U), None, **kw); p.W = _w(W, VV); fixwind(p); return p
def fixwind(p): p.fix = True
# eyeball with crisp painted rings: pupil, iris, dark rim, white. dir = where it looks.
def eye(at, r, dirv, iris, W, pupil='#141726', white='#FFFFFF', rim='#1d2238', pr=0.42, ir=0.72, slit=1.0, squash=0.72, hl=True):
    d = norm(dirv); q = Vector((0, 0, 1)).rotation_difference(Vector(d)); M = np.array(q.to_matrix()); ps = []
    bands = [(0, pr, pupil), (pr, ir, iris), (ir, ir+0.09, rim), (ir+0.09, 1.0, white), (1.0, 1.9, white)]; seg = 16
    VV, F, CC = [], [], []
    def pt(t, a): x, y = math.sin(t)*math.cos(a), math.sin(t)*math.sin(a); return M @ (np.array((x, y, math.cos(t)*squash))*r)+np.array(at, float)
    for (a0, a1, c) in bands:
        for (t0, t1) in ((a0, a1),) if a1-a0 < 0.45 else ((a0, (a0+a1)/2), ((a0+a1)/2, a1)):
            b = len(VV)
            for t in (t0, t1):
                for k in range(seg):
                    sl = 1.0
                    a = 2*math.pi*k/seg; VV.append(pt(t*1.0, a)); top = norm(pt(t, a)-np.array(at))[2]
                    CC.append(mix(c, '#ffffff', 0.35*max(0, -top)) if c is iris else rgb(c))
            for k in range(seg): F.append((b+k, b+(k+1) % seg, b+seg+(k+1) % seg, b+seg+k))
    p = Part(VV, F, CC); p.W = _w(W, p.V); p.fix = True; ps.append(p)
    if hl:
        side = norm(np.cross(d, (0, 0, 1))); up = np.cross(side, d)
        for (sx, su, rr) in ((-0.26, 0.34, 0.2), (0.24, -0.22, 0.1)):
            ps.append(ball(np.array(at)+d*r*squash*0.86+(side*sx*(1 if d[0] <= 0 else 1)+up*su)*r, (r*rr,)*3, '#FFFFFF', W, 8, 6))
    return ps
def lid(at, r, color, W, squash=1.0):  # closed shape is the upper-front half shell; bone rotates it down over the eye
    b = ball((0, 0, 0), r, color, None, 14, 10); keep = [f for f in b.F if np.mean([b.V[i][2] for i in f]) > -0.02*r]
    b.F = keep; used = sorted({i for f in keep for i in f}); m = {o: i for i, o in enumerate(used)}
    p = Part(b.V[used]+np.array(at, float), [tuple(m[i] for i in f) for f in keep], b.C[used]); p.W = _w(W, p.V); return p

# hard-surface pieces ------------------------------------------------------------------------------
def from_bm(bm, C, W=None, **kw):
    bm.verts.index_update(); VV = np.array([v.co[:] for v in bm.verts]); F = [tuple(v.index for v in f.verts) for f in bm.faces]; bm.free()
    p = Part(VV, F, _c(C, VV), None, **kw); p.W = _w(W, VV); return p
def box(size, C, bevel=0.12, at=(0, 0, 0), rot=(0, 0, 0), taper=1.0, seg=1, W=None, jitter=0, seed=0, **kw):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); rng = np.random.RandomState(seed)
    for v in bm.verts:
        k = taper if v.co.z > 0 else 1
        v.co = Vector((v.co.x*size[0]*k, v.co.y*size[1]*k, v.co.z*size[2]))
        if jitter: v.co += Vector(rng.uniform(-jitter, jitter, 3))
    if bevel > 0: bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(bevel, min(size)*0.45), segments=seg, profile=0.6, affect='EDGES')
    kw.setdefault('angle', 32); p = from_bm(bm, '#ffffff', None, **kw).xf(rot, at); p.C = _c(C, p.V); p.W = _w(W, p.V); return p
def cyl(r0, r1, h, C, at=(0, 0, 0), rot=(0, 0, 0), seg=12, bevel=0.0, W=None, **kw):
    prof = [(r0-bevel, 0), (r0, bevel), (r1, h-bevel), (r1-bevel, h)] if bevel > 0 else [(r0, 0), (r1, h)]
    return lathe(prof, C, at, rot, seg, W, **kw)
def lathe(prof, C, at=(0, 0, 0), rot=(0, 0, 0), seg=16, W=None, cap=True, **kw):
    VV, F = [], []; n = len(prof)
    for (r, z) in prof:
        for k in range(seg): a = 2*math.pi*k/seg; VV.append((max(r, 0.001)*math.cos(a), max(r, 0.001)*math.sin(a), z))
    for i in range(n-1):
        for k in range(seg): F.append((i*seg+k, i*seg+(k+1) % seg, (i+1)*seg+(k+1) % seg, (i+1)*seg+k))
    if cap: F.append(tuple(reversed(range(seg)))); F.append(tuple((n-1)*seg+k for k in range(seg)))
    kw.setdefault('angle', 35); p = Part(VV, F, np.zeros((len(VV), 3)), None, **kw).xf(rot, at); p.C = _c(C, p.V); p.W = _w(W, p.V); return p
def torus(R, r, C, at=(0, 0, 0), rot=(0, 0, 0), seg=24, sec=8, sq=(1, 1), W=None, arc=1.0, **kw):
    VV, F = [], []; full = arc >= 1; m = seg if full else seg+1
    for i in range(m):
        a = 2*math.pi*arc*i/seg
        for k in range(sec): b = 2*math.pi*k/sec; q = R+r*sq[0]*math.cos(b); VV.append((q*math.cos(a), q*math.sin(a), r*sq[1]*math.sin(b)))
    for i in range(seg):
        for k in range(sec): j = (i+1) % m; F.append((i*sec+k, j*sec+k, j*sec+(k+1) % sec, i*sec+(k+1) % sec))
    if not full: F.append(tuple(range(sec))); F.append(tuple(reversed([seg*sec+k for k in range(sec)])))
    p = Part(VV, F, np.zeros((len(VV), 3)), None, **kw).xf(rot, at); p.C = _c(C, p.V); p.W = _w(W, p.V); p.fix = True; return p
def rock(size, C, seed=0, sub=2, rough=0.22, at=(0, 0, 0), rot=(0, 0, 0), flat=True, squash=None, **kw):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); rng = np.random.RandomState(seed); D = rng.normal(size=(9, 3)); D /= np.linalg.norm(D, axis=1)[:, None]; K = rng.uniform(0.62, 0.95, 9)
    for v in bm.verts:
        c = np.array(v.co)  # chiselled: clip against random planes
        for d, k in zip(D, K):
            q = c.dot(d)
            if q > k: c = c-d*(q-k)*0.92
        v.co = Vector(c*np.array(size)*0.5*(1+rough*0.3*rng.uniform(-1, 1)))
    kw.setdefault('angle', 28 if flat else 70); W = kw.pop('W', None); p = from_bm(bm, '#ffffff', None, **kw).xf(rot, at); p.C = _c(C, p.V); p.W = _w(W, p.V); return p
def puff(size, C, seed=0, sub=2, at=(0, 0, 0), bumps=0.16, **kw):  # rounded leaf mass
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); rng = np.random.RandomState(seed); D = rng.normal(size=(14, 3)); D /= np.linalg.norm(D, axis=1)[:, None]
    for v in bm.verts:
        c = np.array(v.co); c = c*(1+bumps*(max(D@c)-0.75)*2.2); v.co = Vector(c*np.array(size)*0.5)
    kw.setdefault('angle', 80); p = from_bm(bm, '#ffffff', None, **kw).move(at); p.C = _c(C, p.V); return p
def grad(lo, hi, z0, z1): return lambda p, *a: mix(lo, hi, sm((p[2]-z0)/(z1-z0)))
def shade(p, top=0.12, bottom=0.22):  # painted light: brighter above, deeper below, by face normal
    N = facenormals(p); k = N[:, 2]; FC = np.array([np.mean(p.C[list(f)], axis=0) for f in p.F])
    p.FC = np.clip(FC*(1-bottom*np.maximum(0, -k))[:, None]+(1-FC)*(top*np.maximum(0, k))[:, None], 0, 1); return p
def facenormals(p):
    out = []
    for f in p.F:
        a = p.V[list(f)]; n = np.zeros(3)
        for i in range(len(a)): n += np.cross(a[i], a[(i+1) % len(a)])
        out.append(norm(n))
    return np.array(out)

# Building the Blender scene -----------------------------------------------------------------------------
def fuse(model, parts):
    VV, F, C, W = [], [], [], []
    for p in parts: b = len(VV); VV += list(p.V); F += [tuple(i+b for i in f) for f in p.F]; C += list(p.C); W += (p.W or [{}]*len(p.V))
    me = bpy.data.meshes.new('src'); me.from_pydata([tuple(v) for v in VV], [], F); ob = bpy.data.objects.new('src', me); bpy.context.collection.objects.link(ob)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    r = ob.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; ext = np.ptp(np.array(VV), axis=0); r.voxel_size = model.voxel or max(ext)/95; r.use_smooth_shade = True
    s = ob.modifiers.new('s', 'SMOOTH'); s.factor = 0.5; s.iterations = model.smooth
    tri = ob.modifiers.new('t', 'TRIANGULATE'); d = ob.modifiers.new('d', 'DECIMATE')
    dg = bpy.context.evaluated_depsgraph_get(); n = len(ob.evaluated_get(dg).data.polygons); d.ratio = 1.0
    d.show_viewport = False; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); n = len(ob.evaluated_get(dg).data.polygons)
    d.show_viewport = True; d.ratio = min(1, model.target/max(n, 1)); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); em = ob.evaluated_get(dg).data
    P = np.array([v.co[:] for v in em.vertices]); FF = [tuple(p.vertices) for p in em.polygons]
    kd = kdtree.KDTree(len(VV))
    for i, v in enumerate(VV): kd.insert(v, i)
    kd.balance(); C2, W2 = [], []
    for v in P:
        hits = kd.find_n(v, 7); ws = [1/(h[2]**2+1e-3) for h in hits]; t = sum(ws); C2.append(sum(rgb(C[h[1]])*w for h, w in zip(hits, ws))/t); acc = {}
        for h, w in zip(hits, ws):
            for b, k in W[h[1]].items(): acc[b] = acc.get(b, 0)+k*w/t
        W2.append(acc)
    bpy.data.objects.remove(ob); out = Part(P, FF, C2, W2); out.fix = True; return out
def limit4(w):
    items = sorted(w.items(), key=lambda x: -x[1])[:4]; t = sum(v for _, v in items) or 1; return [(k, v/t) for k, v in items if v/t > 0.01]
def mesh_object(name, parts, bones):
    VV, F, CC, W, base = [], [], [], [], 0; sharp = []
    for p in parts:
        me = bpy.data.meshes.new('tmp'); me.from_pydata([tuple(v) for v in p.V], [], p.F); bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
        if getattr(p, 'fix', False): bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        for i, f in enumerate(bm.faces):
            vs = [v.index for v in f.verts]; F.append(tuple(v+base for v in vs)); sharp.append(p.angle)
            K = getattr(p, 'K', None); k = {q: K[i][j] for j, q in enumerate(p.F[i])} if K is not None else None  # one colour per face corner, when a piece brings its own shading
            for v in vs: CC.append(k[v] if k else p.FC[i] if p.FC is not None else p.C[v])
        bm.free(); bpy.data.meshes.remove(me); VV += list(p.V); W += (p.W or [{}]*len(p.V)); base = len(VV)
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in VV], [], F); ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    at = me.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER')
    flat = np.ones((len(me.loops), 4)); flat[:, :3] = np.clip(np.array(CC), 0, 1); at.data.foreach_set('color_srgb', flat.ravel())
    for poly in me.polygons: poly.use_smooth = True
    # per-part crease angle
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    for e in bm.edges:
        if len(e.link_faces) == 2: a = e.calc_face_angle(0); e.smooth = a < math.radians(min(sharp[f.index] for f in e.link_faces))
    bm.to_mesh(me); bm.free()
    if any(getattr(p, 'N', None) is not None and getattr(p, 'leaf', None) is not None or getattr(p, 'soft', False) for p in parts):
        LN = np.empty(len(me.loops)*3); me.corner_normals.foreach_get('vector', LN); LN = LN.reshape(-1, 3); VN = np.concatenate([np.asarray(p.N) if getattr(p, 'soft', False) or getattr(p, 'leaf', False) else np.zeros((len(p.V), 3)) for p in parts]); li = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', li); own = np.linalg.norm(VN[li], axis=1) > 0.1; LN[own] = VN[li][own]; me.normals_split_custom_set(LN.tolist())
    for b in bones: ob.vertex_groups.new(name=b[0])
    if bones:
        for i, w in enumerate(W):
            for k, v in limit4(w): ob.vertex_groups[k].add([i], v, 'REPLACE')
    m = bpy.data.materials.get('Paint') or paint_material(); me.materials.append(m); return ob
def paint_material():
    m = bpy.data.materials.new('Paint'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'
    nt.links.new(a.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.55; return m
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def build(model):
    layers = {}
    fz = [p for p in model.parts if p.fuse]; rest = [p for p in model.parts if not p.fuse]
    body = [p for p in rest if p.layer == 'body']
    if fz:
        f = fuse(model, fz)
        if model.paint: f.C = np.array([model.paint(v, c) for v, c in zip(f.V, f.C)])
        body = [f]+body
    layers['body'] = body
    for p in rest:
        if p.layer != 'body': layers.setdefault(p.layer, []).append(p)
    obs = {}
    for k, ps in layers.items():
        if ps: obs[k] = mesh_object(model.name if k == 'body' else model.name+'.'+k, ps, model.bones)
    if model.bones:
        arm = bpy.data.armatures.new(model.name+'Rig'); rig = bpy.data.objects.new(model.name+'Rig', arm); bpy.context.collection.objects.link(rig); bpy.context.view_layer.objects.active = rig
        bpy.ops.object.mode_set(mode='EDIT')
        for (n, par, pos) in model.bones:
            e = arm.edit_bones.new(n); e.head = pos; e.tail = pos+V(0, 0.45, 0); e.roll = 0
            if par: e.parent = arm.edit_bones[par]
        bpy.ops.object.mode_set(mode='OBJECT'); arm.display_type = 'STICK'
        for ob in obs.values(): md = ob.modifiers.new('Armature', 'ARMATURE'); md.object = rig; ob.parent = rig
        obs['rig'] = rig
    return obs
def put(path, s):  # StringValues hold 200k characters, so long data continues in name~2, name~3
    import glob; made = set()  # each file appears whole: other workers may be reading the town while this one builds
    for i in range(0, len(s), 190000):
        f = path+('' if i == 0 else f'~{i//190000+1}')+'.txt'; tmp = f'{f}.{os.getpid()}.part'; made.add(os.path.normcase(os.path.abspath(f)))
        with open(tmp, 'w', newline='') as h: h.write(s[i:i+190000])
        for _ in range(40):
            try: os.replace(tmp, f); break
            except PermissionError: import time; time.sleep(0.1)
        else: raise RuntimeError('cannot replace '+f)
    for f in glob.glob(glob.escape(path)+'~*.txt'):
        if os.path.normcase(os.path.abspath(f)) not in made: os.remove(f)
def pack(path, raw):  # zstd then base64: read back with EncodingService:DecompressBuffer
    import zstandard
    s = base64.b64encode(zstandard.ZstdCompressor(level=19, write_content_size=True).compress(raw)).decode(); put(path, 'Z'+s); return len(s)
def R(v): return (-v[0], v[2], v[1])
CAP = 0  # most triangles a light copy may have; set by build.py while it builds one
def export_mesh(ob, bones, name):
    me = ob.data; me.calc_loop_triangles()
    if CAP and name.endswith('.lod1') and len(me.loop_triangles) > CAP:  # seen from afar the outline and the colours count, not every leaf
        d = ob.modifiers.new('far', 'DECIMATE'); d.ratio = CAP/len(me.loop_triangles); d.use_collapse_triangulate = True; bpy.context.view_layer.update()
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); ob.modifiers.remove(d); me.calc_loop_triangles()
    n = len(me.loops); N = np.empty(n*3); me.corner_normals.foreach_get('vector', N); N = N.reshape(-1, 3)
    C = np.empty(n*4); me.color_attributes['Col'].data.foreach_get('color_srgb', C); C = C.reshape(-1, 4); U = None
    if me.uv_layers.get('UV'): U = np.empty(n*2); me.uv_layers['UV'].data.foreach_get('uv', U); U = U.reshape(-1, 2)
    scale = max(abs(c) for v in me.vertices for c in v.co)/32000 or 1e-4; ids, verts, tris = {}, [], []; gi = {g.index: g.name for g in ob.vertex_groups}; bi = {b[0]: i for i, b in enumerate(bones)}
    for t in me.loop_triangles:
        tri = []
        for li in t.loops:
            vi = me.loops[li].vertex_index; nn = tuple(int(round(x*120)) for x in R(N[li])); cc = tuple(int(round(min(1, max(0, x))*255)) for x in C[li][:3]); uu = (int(round((U[li][0] % 1.0000001)*65535)), int(round((1-U[li][1])*65535))) if U is not None else (0, 0); key = (vi, tuple(x//6 for x in nn), tuple(x//3 for x in cc), uu[0]//24, uu[1]//24)
            if key not in ids: ids[key] = len(verts); verts.append((vi, nn, cc, uu))
            tri.append(ids[key])
        tris.append(tri)
    b = struct.pack('<4sHHBf', b'SKM2' if U is not None else b'SKM1', len(verts), len(tris), len(bones), scale)
    for (nm, par, pos) in bones: s = nm.encode(); b += struct.pack('<B', len(s))+s+struct.pack('<b3f', bi[par] if par else -1, *R(pos))
    for (vi, nn, cc, uu) in verts:
        v = me.vertices[vi]; b += struct.pack('<3h3b3B', *[int(round(x/scale)) for x in R(v.co)], *nn, *cc)
        if bones:
            gs = sorted(((g.weight, bi[gi[g.group]]) for g in v.groups), reverse=True)[:4] or [(1.0, 0)]; t = sum(g[0] for g in gs); w = [int(round(g[0]/t*255)) for g in gs]; w[0] += 255-sum(w)
            ids4 = [g[1] for g in gs]+[0]*(4-len(gs)); w += [0]*(4-len(w)); b += struct.pack('<8B', *ids4, *w)
        if U is not None: b += struct.pack('<2H', *[min(65535, max(0, q)) for q in uu])
    for t in tris: b += struct.pack('<3H', *t)
    assert len(verts) < 60000 and len(tris) < 20000, (name, len(verts), len(tris))
    return dict(verts=len(verts), tris=len(tris), bytes=pack(os.path.join(ROOT, 'assets', 'mesh', name), b))
# clips: dict name -> (seconds, loop, fn(t, u) -> {bone: (rx, ry, rz) degrees or ((rx,ry,rz),(x,y,z))}) in model axes
FPS = 15
def bake_clips(model, rig):
    out = struct.pack('<B', len(model.clips)); names = [b[0] for b in model.bones]
    for pb in rig.pose.bones: pb.rotation_mode = 'QUATERNION'
    rig.animation_data_create()
    for cname, (sec, loop, fn) in model.clips.items():
        fps = model.fps.get(cname, FPS) if hasattr(model, 'fps') else FPS; frames = max(2, int(round(sec*fps))+1); rot = {}; loc = {}
        for f in range(frames):
            u = f/(frames-1); pose = fn(sec*u, u)
            for b, val in pose.items():
                if b not in model.bi: continue
                q, l = val
                rot.setdefault(b, {})[f] = q
                if l is not None: loc.setdefault(b, {})[f] = Vector(l)
        act = bpy.data.actions.new(model.name+'_'+cname); act.use_fake_user = True; rig.animation_data.action = act; keep = []
        for b in names:
            if b not in rot or max(q.rotation_difference(Quaternion()).angle for q in rot[b].values()) < 0.002 and b not in loc: continue
            keep.append(b); pb = rig.pose.bones[b]; last = None
            for f in range(frames):
                q = rot[b].get(f, Quaternion())
                if last and last.dot(q) < 0: q = -q
                last = q; rot[b][f] = q; pb.rotation_quaternion = q; pb.keyframe_insert('rotation_quaternion', frame=1+f*30/fps)
                if b in loc: pb.location = loc[b].get(f, Vector()); pb.keyframe_insert('location', frame=1+f*30/fps)
        s = cname.encode(); out += struct.pack('<B', len(s))+s+struct.pack('<BHBB', fps, frames, 1 if loop else 0, len(keep))
        for b in keep:
            s = b.encode(); hp = b in loc; out += struct.pack('<B', len(s))+s+struct.pack('<B', 1 if hp else 0)
            for f in range(frames):
                q = rot[b][f]; x, y, z = R((q.x, q.y, q.z)); out += struct.pack('<4h', *[int(round(max(-1, min(1, k))*32767)) for k in (x, y, z, q.w)])
                if hp: out += struct.pack('<3h', *[int(round(k*1000)) for k in R(loc[b].get(f, Vector()))])
        for pb in rig.pose.bones: pb.rotation_quaternion = Quaternion(); pb.location = Vector()
    return pack(os.path.join(ROOT, 'assets', 'clip', model.name), out)
def finish(model, clips=True):
    if getattr(model, 'coat', False): model = coat(model)
    if getattr(model, 'hero', False): import sculpt; return sculpt.hero_finish(model)
    obs = build(model); info = {}
    for k in obs:
        if k != 'rig': info[k] = export_mesh(obs[k], model.bones, obs[k].name)
    if model.clips and 'rig' in obs: info['clipBytes'] = bake_clips(model, obs['rig']); info['clips'] = list(model.clips); info['bones'] = len(model.bones)
    return obs, info
# preview renders ----------------------------------------------------------------------------------------
def stage(obs, bg='#9fd3e0'):
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE'; sc.render.film_transparent = False; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (*[c**2.2 for c in rgb(bg)], 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.75
    sc.view_settings.view_transform = 'Standard'
    for (e, r) in ((3.2, (0.75, 0.1, 0.6)), (0.8, (1.1, 0, -2.2))):
        l = bpy.data.lights.new('s', 'SUN'); l.energy = e; l.angle = 0.1; o = bpy.data.objects.new('s', l); o.rotation_euler = r; bpy.context.collection.objects.link(o)
    if 'glow' in obs:
        m = bpy.data.materials.new('Glow'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; nt.links.new(a.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.4; obs['glow'].data.materials[0] = m
def shoot(path, center, radius, az, el, size=(520, 400)):
    sc = bpy.context.scene; cam = bpy.data.objects.get('Cam')
    if not cam: cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); bpy.context.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 60
    a, e = math.radians(az), math.radians(el); d = radius*3.6; c = Vector(center); cam.location = c+Vector((math.sin(a)*math.cos(e), -math.cos(a)*math.cos(e), math.sin(e)))*d; cam.rotation_euler = (c-cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.clip_end = 2000
    sc.render.resolution_x, sc.render.resolution_y = size; sc.render.filepath = path; sc.render.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True)
def bounds(obs):
    P = np.array([(o.matrix_world @ v.co)[:] for k, o in obs.items() if k != 'rig' for v in o.data.vertices]); return P.min(0), P.max(0)

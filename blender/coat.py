# Turns the authored species of herd.py into characters of the same class as stars.py: dense fused body, painted 1K skin with
# relief, turning eyes with real lids and brows, and a final pull in which every species performs its own habit.
from sculpt import *
from kit import _w, _c, kdtree
import kit, herd, herd as H_
from heroes import Skin, limb as _limb
from moves import Face, bump, ease, author as _author, TAU
from kit import mix
# -- relief: each coat returns (colour gain, relief height, roughness) and may tint the colour ----------------------------------------
def worley(P, f, s=0):  # nearest two feature points
    Q = np.asarray(P)*f; I = np.floor(Q).astype(np.int64); d1 = np.full(len(Q), 9.0); d2 = np.full(len(Q), 9.0); idh = np.zeros(len(Q))
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for c in (-1, 0, 1):
                J = I+np.array((a, b, c)); C = J+0.15+0.7*np.stack([kit_hash(J, s+k) for k in range(3)], -1); d = np.linalg.norm(Q-C, axis=1); n = d < d1; d2 = np.where(n, d1, np.minimum(d2, d)); idh = np.where(n, kit_hash(J, s+9), idh); d1 = np.where(n, d, d1)
    return d1, d2, idh
def kit_hash(J, s): import sculpt; return sculpt._hash(J[..., 0], J[..., 1], J[..., 2], s)
def fur(flow=(0, 0.9, -0.35), fine=8, long=1.3, amp=0.03, gain=0.13, rough=0.78):
    def f(P, N, c, k): st = strands(P*k, flow, fine, long); n = fbm(P*k*1.6, 4); c = c*(1+gain*st+0.07*n)[:, None]; return lerp(c, np.ones(3), 0.1*smv((st-0.35)/0.4)), amp*st/k, rough
    return f
def fish(rows=5.0, amp=0.04, gain=0.2, rough=0.3, sheen='#ffffff', head=-0.55):  # overlapping scales, smooth on the face
    def f(P, N, c, k):
        y = P[:, 1]*k; a = np.arctan2(np.abs(P[:, 0]), P[:, 2]+1e-6); u = y*rows; r = np.floor(u); v = a*rows*0.72+0.5*(r % 2); du, dv = u-r, np.abs(v-np.floor(v)-0.5); s = np.clip(1-np.hypot(du*0.95, dv*1.55), 0, 1); m = smv((y-head)/0.35); n = fbm(P*k*1.4, 6)
        c = c*(1+0.07*n+m*gain*(s-0.45))[:, None]; return lerp(c, rgb(sheen), m*0.28*smv((s-0.72)/0.2)), amp*m*smv(s*1.4)/k, rough
    return f
def skin(cell=3.2, amp=0.03, gain=0.16, rough=0.4, spot=None, dens=0.8):  # moist hide with soft cells and freckles
    def f(P, N, c, k):
        d1, d2, h = worley(P*k, cell); e = smv((d2-d1)/0.22); n = fbm(P*k*1.3, 6); c = c*(1+0.08*n+gain*(e-0.8))[:, None]
        if spot is not None: q1, _, hh = worley(P*k, cell*0.62, 30); c = lerp(c, rgb(spot), 0.75*smv((0.2+0.16*hh-q1)/0.05)*(hh > dens))
        return c, amp*e/k, rough
    return f
def porcelain(ink='#3a63b8', rough=0.14):  # glaze: brush clouds, fine crackle, hard shine
    def f(P, N, c, k): n = fbm(P*k*1.1, 4); d1, d2, _ = worley(P*k+0.2*fbm(P*k*3, 8)[:, None], 1.5); c = lerp(c, rgb(ink), 0.14*smv((n-0.15)/0.4)); return lerp(c, rgb('#9fa9c8'), 0.4*smv((0.022-(d2-d1))/0.02)), 0.01*n/k, rough
    return f
def iron(glow='#ff7a2e', rough=0.46):  # hammered casting with worn edges and a few hot seams
    def f(P, N, c, k): d1, d2, _ = worley(P*k, 2.6); n = fbm(P*k*2.2, 3); s = np.abs(noise(P*k*1.3, 12)+0.4*noise(P*k*3.4, 13)); c = c*(1+0.16*n+0.12*(0.5-d1))[:, None]; c = lerp(c, np.minimum(c*1.7+0.08, 1), 0.4*smv((n-0.3)/0.2)); return lerp(c, rgb(glow), 0.85*smv((0.022-s)/0.02)), (0.05*d1-0.05*smv((0.04-s)/0.04))/k, rough
    return f
def feather(rows=3.6, amp=0.05, rough=0.6, tip='#ffffff'):
    def f(P, N, c, k):
        y = (P[:, 1]-0.35*P[:, 2])*k; a = np.arctan2(np.abs(P[:, 0]), P[:, 2]+1e-6)+0.12*np.linalg.norm(P, axis=1); u = y*rows; r = np.floor(u); v = a*rows*0.9+0.5*(r % 2); du, dv = u-r, v-np.floor(v)-0.5; s = np.clip(1-np.hypot(du*0.9, dv*1.5), 0, 1); barb = np.sin((np.abs(dv)*3+du)*22); n = fbm(P*k, 4)
        c = c*(1+0.08*n+0.22*(s-0.5)+0.04*barb)[:, None]; return lerp(c, rgb(tip), 0.2*smv((0.3-s)/0.15)*smv(s/0.1)), amp*smv(s*1.3)/k, rough
    return f
def plain(gain=0.08, rough=0.5): return lambda P, N, c, k: (c*(1+gain*fbm(P*k*2.2, 4))[:, None], 0.006*fbm(P*k*5, 7)/k, rough)
COAT = dict(Bellfin=fish(4.6), PetalKoi=fish(5.2, sheen='#ffe9f2'), Drumjaw=fish(2.4, head=-1.1, rough=0.35, sheen='#9fd0e0'), Cinderfin=iron(), WaxwingEel=skin(4.5, rough=0.28), KiteSerpent=fish(3.0, 0.03, head=-4.4), CrownHydra=fish(2.7, head=-1.5), VineSkate=plain(0.14), PearlManta=porcelain('#ffd9d6', 0.2),
    BoltLynx=fur(), BloomPanther=fur(fine=9, amp=0.02, rough=0.55), SkyRabbit=fur(fine=6, long=1.6, amp=0.045, gain=0.1), HoneyBear=fur(fine=6.5, amp=0.04), StormSeal=fur(fine=10, amp=0.014, gain=0.1, rough=0.3), PorcelainStag=porcelain(), ForgeRam=iron(rough=0.6), CanopyAxolotl=skin(4.6, 0.008, 0.05, 0.3, spot='#d85d90', dens=0.72), FurnaceNewt=iron(), TideDragon=fish(2.6, 0.05, head=-5.2, sheen='#a9e6ff'),
    ReedHeron=feather(), LensOwl=feather(3.2), AmberCrab=skin(2.0, 0.03, 0.14, 0.24, '#ffd98a', 0.7), TeacupTurtle=skin(3.6, 0.02, 0.12, spot='#6fae98', dens=0.7), PrismNarwhal=skin(1.6, 0.012, 0.05, 0.26, '#6f67b0', 0.62), NimbusWhale=skin(1.0, 0.012, 0.05, 0.3, '#e9f5ff', 0.78), OrbitSquid=skin(2.4, 0.02, 0.1, 0.25, '#4b3a9c', 0.6))
ASYM = {'WaxwingEel', 'KiteSerpent'}
FUR = {'BoltLynx', 'BloomPanther', 'SkyRabbit', 'HoneyBear'}
TRIS = dict(EclipseLeviathan=5000, NimbusWhale=6400, TideDragon=7200, CrownHydra=7600)
class Coat(Hero):
    def __init__(s, name): super().__init__(name, 1024); s.hero = False; s.coat = True; s.face_ = None; s.smooth = 5; s.eyes_n = 0
    def add(s, *ps):
        for p in ps: p.mir = False; s.parts.append(p)
        return ps[0] if ps else None
    def both(s, p):
        w = p.W[0] if p.W else {}
        if p.layer == 'body' and len(w) == 1 and next(iter(w))[:3] in ('Arm', 'Leg') and len(p.V) > 70 and float(min(np.ptp(p.V, axis=0))) > 0.4: p.fuse = p.own = True  # paws melt into the leg
        p.mir = True; s.parts.append(p); return p
def limb(m, names, parent, pts, radii, C, seg=12, n=12, **kw):
    p = _limb(m, names, parent, pts, radii, C, max(seg, 14), n+4, **kw)
    if m.name not in ('ReedHeron', 'AmberCrab'): p.fuse = p.own = True
    return p
def eyes(m, sk, o, d, r, iris, fur, look=None, lash='#20233f', head='Head', out=0.12, brow=0.3, tilt=0.0, pr=0.42, ir=0.72, slit=1.0, **kw):
    p, n = sk.hit(o, d); fierce = tilt > 0.25; look = norm(look if look is not None else n*0.6+norm(d)*0.4+V(0, -0.5, 0)); q = min(1, (0.5 if fierce else 0.2)*abs(look[1])/max(abs(look[0]), 1e-6)); look = norm(look*V(q, 1, 1)); R0 = r; r = r*(1.2 if fierce else 1.32); at = p+norm(d)*R0*(out-0.62); at[0] = max(at[0], r*1.02); base = rgb(fur)
    g = hero_eye(m, at, r, look, iris, mix(iris, '#3a1026', 0.62), base, lash, open_=(36, 34) if fierce else (54, 40), head=head, pr=min(0.56, pr*1.08+0.03), ir=0.9 if fierce else 0.95, slit=0.62 if fierce and slit == 1 else slit, tilt=-4 if fierce else 14)
    m.face_ = Face(m, g['side'], g['close']); S, U, L = g['side'], g['up'], g['look']; out_ = S if S[0] > 0 else -S; b = at+U*r*(1.3 if not fierce else 0.88)+L*r*(0.05 if not fierce else 0.18); m.pairs(['BrowL'], head, [b]); q = ball((0, 0, 0), (r*(0.92 if fierce else 0.62), r*0.5, r*(0.26 if fierce else 0.2)), base*(0.86 if m.name not in ('SkyRabbit', 'PorcelainStag') else 1), None, 14, 9)
    sl = 0.3 if fierce else -0.12; X = norm(out_*math.cos(sl)+U*math.sin(sl)); Z = norm(U-X*(U@X)); Y = np.cross(Z, X); q.V = q.V@np.array([X, Y, Z])+b; q.W = [{'BrowL': 0.75, head: 0.25}]*len(q.V); q.fuse = True; m.both(q); return []
def finish(m, S):
    F = m.face_
    if F: S['face'] = F
    if S.get('signature') and 'act' not in S:
        sec, sig = S['signature']
        def act(P, t, K, ear, Fc):  # after it settles the animal does the thing it is known for
            a, b = K['rest']+0.08, K['done']+1.5; u = (t-a)/(b-a)
            if Fc: Fc.lids(P, -0.35*bump(t, K['meet']-0.14, K['meet']+0.2, 0.35)+0.75*bump(t, K['fall']+0.1, K['rest']-0.05, 0.4)); Fc.brows(P, 0.05*bump(t, K['meet']-0.12, K['fall'], 0.3))
            if 0 < u < 1: sig(P, u*sec, u, ear, lambda P_, t_, times: Fc and Fc.lids(P_, min(1, 1.7*max([bump(t_, q, q+0.24, 0.5) for q in times] or [0]))))
        S['act'] = act
    _author(m, S); return m
def dense(m, parts, sym):  # fused, smooth, one half when the body is symmetrical
    src = []
    for p in parts: src += [p, p.mirror(LR)] if p.mir else [p]
    VV = np.concatenate([p.V for p in src]); F, C, W, b = [], [], [], 0
    for p in src: F += [tuple(i+b for i in f) for f in p.F]; C += list(p.C); W += (p.W or [{}]*len(p.V)); b += len(p.V)
    me = bpy.data.meshes.new('src'); me.from_pydata([tuple(v) for v in VV], [], F); ob = bpy.data.objects.new('src', me); bpy.context.collection.objects.link(ob); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); ext = float(max(np.ptp(VV, axis=0)))
    r = ob.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = min(m.voxel or 9, ext/170); s = ob.modifiers.new('s', 'SMOOTH'); s.factor = 0.5; s.iterations = int(m.smooth*2.2); me2 = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(ob); ob = bpy.data.objects.new('d', me2); bpy.context.collection.objects.link(ob); me2.update(); PN = np.array([v.normal[:] for v in me2.vertices]); PV = np.array([v.co[:] for v in me2.vertices]); tn = kdtree.KDTree(len(PV)); [tn.insert(v, i) for i, v in enumerate(PV)]; tn.balance()
    bm = bmesh.new(); bm.from_mesh(me2)
    if sym:
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=(0, 0, 0), plane_no=(1, 0, 0), clear_inner=True, dist=1e-4)
        for v in bm.verts:
            if v.co.x < 1e-3: v.co.x = 0
    bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.to_mesh(me2); bm.free(); n = len(me2.polygons); T = TRIS.get(m.name, 7000); hy = min(p.V[:, 1].mean() for p in parts); vg = ob.vertex_groups.new(name='k'); [vg.add([v.index], float(np.clip((m.pos('Head')[1]+0.12*ext-v.co.y)/(0.1*ext), 0, 1))*0.8, 'REPLACE') for v in me2.vertices]
    md = ob.modifiers.new('d', 'DECIMATE'); md.ratio = min(1, T/(2 if sym else 1)/n); md.vertex_group = 'k'; md.invert_vertex_group = True; md.vertex_group_factor = 1.2; md.use_symmetry = False; em = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; P = np.array([v.co[:] for v in em.vertices]); FF = [tuple(q.vertices) for q in em.polygons]; bpy.data.objects.remove(ob)
    if sym: P[np.abs(P[:, 0]) < 2e-3, 0] = 0
    N = np.array([PN[tn.find(v)[1]] for v in P]); N[P[:, 0] == 0, 0] = 0 if sym else N[P[:, 0] == 0, 0]; N = nrm(N); kd = kdtree.KDTree(len(VV)); [kd.insert(v, i) for i, v in enumerate(VV)]; kd.balance(); CA = np.array([rgb(c) for c in C])
    def blend(Q, k=7): idx, ws = [], []; H = [kd.find_n(v, k) for v in Q]; idx = np.array([[h[1] for h in hs] for hs in H]); ws = np.array([[1/(h[2]**2+1e-3) for h in hs] for hs in H]); return idx, ws/ws.sum(1, keepdims=True)
    idx, ws = blend(P); W2 = []
    for i in range(len(P)):
        acc = {}
        for j, w in zip(idx[i], ws[i]):
            for b_, v in W[j].items(): acc[b_] = acc.get(b_, 0)+v*w
        if sym and P[i, 0] == 0:
            q = {}
            for b_, v in acc.items(): q[b_] = q.get(b_, 0)+v/2; q[LR2(b_)] = q.get(LR2(b_), 0)+v/2
            acc = q
        W2.append(acc)
    C2 = (CA[idx]*ws[..., None]).sum(1); out = Part(P, FF, C2, W2); own = np.concatenate([np.full(len(p.V), float(getattr(p, 'own', False))) for p in src]); out.blend = (lambda Q: (lambda i, w: ((CA[i]*w[..., None]).sum(1), smv(((own[i]*w).sum(1)-0.3)/0.4)))(*blend(Q, 5))) if own.any() else None; out.N = N; out.half = sym; out.mir = sym
    if m.paint: out.paint = m.paint
    return out
def LR2(k): return k[:-1]+'R' if k.endswith('L') else k[:-1]+'L' if k.endswith('R') else k
def coated(p, m, k, kind):
    def base(P, c):
        if not getattr(p, 'paint', None): return c
        a = np.array([rgb(m.paint(q, r_)) for q, r_ in zip(P, c)])
        if getattr(p, 'blend', None): oc, ow = p.blend(P); a = lerp(a, oc, ow)
        return a
    p.over = lambda P, N, c: np.clip(kind(P, N, base(P, c), k)[0], 0, 1); p.height = lambda P, N: kind(P, N, np.ones((len(P), 3))*0.5, k)[1]; p.rough = lambda P, N: np.full(len(P), kind(P[:1], N[:1], np.ones((1, 3))*0.5, k)[2])
def prepare(m):  # called from kit.finish: hands the model over to the hero pipeline
    fz = [p for p in m.parts if p.fuse]; rest = [p for p in m.parts if not p.fuse]; hy = np.concatenate([p.V for p in m.parts]); k = 5.0/float(max(np.ptp(hy, axis=0))); k = max(k, 0.42); kind = COAT.get(m.name, plain()); done = []
    if fz: b = dense(m, fz, m.name not in ASYM); b.uvscale = 1.0; coated(b, m, k, kind); done.append(b)
    big = max(len(p.V) for p in rest) if rest else 0
    for p in rest:
        if p.layer == 'body' and not getattr(p, 'tex', None):
            body = not fz and len(p.V) == big and len(p.V) > 200 or getattr(p, 'hide', False); coated(p, m, k, kind if body else plain(0.1, 0.42))
        if not hasattr(p, 'mir'): p.mir = False
    m.parts = done+rest; m.sculpts = []; m.hero = True; return m
kit.coat = prepare
herd.Model, herd.eyes, herd.finish, herd.limb = Coat, eyes, finish, limb
ALL = {k: f for k, f in herd.ALL.items() if k in COAT}

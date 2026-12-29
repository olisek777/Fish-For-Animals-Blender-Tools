# Bridge from the V2 art pack (pack/Models, never written) to the game's own mesh, map and clip format.
# The pack's silhouettes and colour planes are kept; joints, eyes, mouth, surface maps and clips are made here.
import bpy, bmesh, math, os, sys, json, numpy as np
from mathutils import Matrix, Vector, Quaternion
import kit
from kit import *
from kit import limit4
from sculpt import nrm, smv, lerp, noise, fbm, strands, vnormals
PACK = os.path.join(os.path.dirname(ROOT), 'pack', 'Models'); OUT = os.path.join(os.path.dirname(ROOT), 'Fish_Animated_V2')
def source(name, lite=False):
    for d in [*(os.path.join(PACK, d) for d in sorted(os.listdir(PACK))), os.path.join(os.path.dirname(PACK), 'Dock')]:
        p = os.path.join(d, name)
        if os.path.isdir(p): return p
    raise KeyError(name)
class Skin:
    """Editable copy of one pack mesh: vertices, faces, atlas corners, shells and named weights."""
    def __init__(s, name, lite=False):
        s.name = name; d = source(name); have = set(bpy.data.objects)
        if lite: bpy.ops.import_scene.fbx(filepath=os.path.join(d, name+'_Lite.fbx'))
        else:
            with bpy.data.libraries.load(os.path.join(d, name+'.blend')) as (a, b): b.objects = list(a.objects)
        new = [o for o in bpy.data.objects if o not in have]; ob = next(o for o in new if o.type == 'MESH'); rig = next(o for o in new if o.type == 'ARMATURE')
        for o in new:
            if o.name not in bpy.context.scene.objects and o in (ob, rig): bpy.context.collection.objects.link(o)
        bpy.context.view_layer.update(); M = np.array(ob.matrix_world); me = ob.data; n = len(me.vertices); v = np.empty(n*3); me.vertices.foreach_get('co', v); s.V = v.reshape(-1, 3)@M[:3, :3].T+M[:3, 3]
        s.F = [tuple(p.vertices) for p in me.polygons]; uv = np.empty(len(me.loops)*2); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); s.T = [uv[list(p.loop_indices)] for p in me.polygons]
        sm_ = np.empty(len(me.polygons), bool); me.polygons.foreach_get('use_smooth', sm_); s.sm = list(sm_); sharp = me.attributes.get('sharp_edge'); s.sharp = {tuple(sorted(e.vertices)) for e in me.edges if sharp and sharp.data[e.index].value}
        N = np.empty(len(me.loops)*3); me.corner_normals.foreach_get('vector', N); N = N.reshape(-1, 3)@np.linalg.inv(M[:3, :3]); s.N = [nrm(N[list(p.loop_indices)]) for p in me.polygons]
        g = {q.index: q.name for q in ob.vertex_groups}; s.W = [{g[q.group]: q.weight for q in w.groups if q.weight > 1e-4} for w in me.vertices]
        R_ = np.array(rig.matrix_world); s.B = {b.name: (b.parent.name if b.parent else None, R_[:3, :3]@np.array(b.head_local)+R_[:3, 3], R_[:3, :3]@np.array(b.tail_local)+R_[:3, 3]) for b in rig.data.bones}
        im = next((i for i in bpy.data.images if i.name.startswith(name+'_Tones') and i.size[0]), None) or bpy.data.images.load(os.path.join(d, name+'.png')); s.atlas = np.array(im.pixels[:], np.float32).reshape(im.size[1], im.size[0], 4)[..., :3]
        for o in new: bpy.data.objects.remove(o)
        s.find()
    def find(s):  # connected pieces
        n = len(s.V); par = list(range(n))
        def f(a):
            while par[a] != a: par[a] = par[par[a]]; a = par[a]
            return a
        for q in s.F:
            for b in q[1:]: par[f(b)] = f(q[0])
        root = [f(i) for i in range(n)]; ids = {}; s.sh = np.array([ids.setdefault(r, len(ids)) for r in root]); s.shells = [np.nonzero(s.sh == i)[0] for i in range(len(ids))]
    def colour(s, uv): h, w = s.atlas.shape[:2]; i = np.clip((uv[:, 1] % 1*h).astype(int), 0, h-1); j = np.clip((uv[:, 0] % 1*w).astype(int), 0, w-1); return s.atlas[i, j]
    def tone(s, i): ix = [k for k, q in enumerate(s.F) if s.sh[q[0]] == i]; return np.mean([s.colour(s.T[k].mean(0)[None])[0] for k in ix], 0)
    def owner(s, i):
        t = {}
        for v in s.shells[i]:
            for b, w in s.W[v].items(): t[b] = t.get(b, 0)+w
        return max(t, key=t.get)
    def drop(s, ids):
        ids = set(ids); keep = np.array([s.sh[i] not in ids for i in range(len(s.V))]); m = np.cumsum(keep)-1; f = [k for k, q in enumerate(s.F) if keep[q[0]]]
        s.F, s.T, s.sm = [tuple(int(m[v]) for v in s.F[k]) for k in f], [s.T[k] for k in f], [s.sm[k] for k in f]; s.N = None; s.sharp = {tuple(sorted((int(m[a]), int(m[b])))) for a, b in s.sharp if keep[a]}; s.V = s.V[keep]; s.W = [w for w, k in zip(s.W, keep) if k]; s.find()
    def warp(s, X):  # X: bone -> 4x4; linear blend, used to lay the animal out straight before it is rigged again
        P = np.zeros_like(s.V); H = np.c_[s.V, np.ones(len(s.V))]; G = [np.zeros((3, 3)) for _ in s.V]
        for i, w in enumerate(s.W):
            t = sum(w.values()) or 1
            for b, k in w.items(): x = X.get(b); x = np.eye(4) if x is None else x; P[i] += (x@H[i])[:3]*k/t; G[i] = G[i]+x[:3, :3]*k/t
        s.V = P; s.N = None
    def symmetrise(s, ren, most=0.4):  # right side becomes an exact mirror of the left, so both can share one texture area
        C = np.array([s.V[x].mean(0) for x in s.shells]); L = [i for i in range(len(C)) if C[i][0] > 0.04]; pair = {}
        for i in L:
            c = [j for j in range(len(C)) if C[j][0] < -0.02 and len(s.shells[j]) == len(s.shells[i]) and j not in pair.values() and s.owner(j) == ren(s.owner(i))]
            if c:
                j = min(c, key=lambda j: np.linalg.norm(C[j]*V(-1, 1, 1)-C[i]))
                if np.linalg.norm(C[j]*V(-1, 1, 1)-C[i]) < most: pair[i] = j
        fs = {i: [k for k, q in enumerate(s.F) if s.sh[q[0]] == i] for i in pair}; add = []
        for i in pair:
            ix = s.shells[i]; b = {int(v): n for n, v in enumerate(ix)}; add.append((s.V[ix]*V(-1, 1, 1), [{ren(k): w for k, w in s.W[v].items()} for v in ix], [tuple(b[v] for v in s.F[k][::-1]) for k in fs[i]], [s.T[k][::-1] for k in fs[i]], [s.sm[k] for k in fs[i]], [(b[a], b[c]) for a, c in s.sharp if a in b]))
        s.drop(pair.values())
        for VV, W, F, T, SM, SH in add: o = len(s.V); s.V = np.vstack([s.V, VV]); s.W += W; s.F += [tuple(v+o for v in f) for f in F]; s.T += T; s.sm += SM; s.sharp |= {tuple(sorted((a+o, c+o))) for a, c in SH}
        s.N = None; s.find(); return len(pair)
    def rename(s, f): s.W = [{f(b): w for b, w in q.items()} for q in s.W]
def rounder(s, ids, rings=(), upto=1e9):  # one subdivision pass for the big smooth forms; planes of colour stay where they are
    ids = set(ids); bm = bmesh.new(); D = bm.verts.layers.deform.new(); U = bm.loops.layers.uv.new('t'); vs = [bm.verts.new(v) for v in s.V]; bm.verts.ensure_lookup_table(); bm.verts.index_update(); names = sorted({b for w in s.W for b in w})
    for v, w in zip(vs, s.W):
        for b, k in w.items(): v[D][names.index(b)] = k
    fs = []
    for q, t, sm_ in zip(s.F, s.T, s.sm):
        f = bm.faces.new([vs[i] for i in q]); f.smooth = bool(sm_); fs.append(f)
        for l, u in zip(f.loops, t): l[U].uv = u
    for e in bm.edges: e.smooth = tuple(sorted(v.index for v in e.verts)) not in s.sharp
    ed = [e for e in bm.edges if s.sh[e.verts[0].index] in ids and (s.sh[e.verts[0].index] not in rings or max(e.verts[0].co.y, e.verts[1].co.y) < upto and abs(e.verts[0].co.y-e.verts[1].co.y) < 0.35*e.calc_length())]
    if ed: bmesh.ops.subdivide_edges(bm, edges=ed, cuts=1, smooth=0.55, smooth_falloff='LINEAR', use_grid_fill=True)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.verts.index_update(); bm.normal_update()
    s.V = np.array([v.co[:] for v in bm.verts]); s.W = [{names[k]: w for k, w in v[D].items() if w > 1e-3} for v in bm.verts]; s.F = [tuple(v.index for v in f.verts) for f in bm.faces]; s.T = [np.array([l[U].uv[:] for l in f.loops]) for f in bm.faces]; s.sm = [f.smooth for f in bm.faces]; s.sharp = {tuple(sorted(v.index for v in e.verts)) for e in bm.edges if not e.smooth}; s.N = None; bm.free(); s.find()
class Animal(Model):
    def __init__(s, name): super().__init__(name); s.skin = None; s.lite = None; s.size = 1024; s.lodtris = 6000; s.fps = {}; s.surface = None; s.glow = set(); s.uvs = {}
    def add(s, *ps):
        for p in ps: s.parts.append(p)
    def both(s, p): s.parts.append(p); q = p.mirror(LR); t = getattr(p, 'tex', None); q.tex = (lambda P, N, t=t: t(P*V(-1, 1, 1), N*V(-1, 1, 1))) if t else None; q.rough = getattr(p, 'rough', 0.5); q.uvscale = getattr(p, 'uvscale', 1); q.fix = getattr(p, 'fix', False); s.parts.append(q); return p
    def pairs(s, names, parent, pts):
        for n, p in zip(names, pts): s.bone(n, parent, p); s.bone(LR(n), LR(parent) if parent else None, V(p)*V(-1, 1, 1)); parent = n
def assemble(m, s, parts, name, ids=None):  # one Blender mesh from pack shells plus new pieces; keeps the pack's hard edges
    from sculpt import recalc
    sel = [k for k, q in enumerate(s.F) if ids is None or s.sh[q[0]] in ids]; used = sorted({v for k in sel for v in s.F[k]}); mp = {v: i for i, v in enumerate(used)}
    VV = [s.V[v] for v in used]; F = [tuple(mp[v] for v in s.F[k]) for k in sel]; T = [s.T[k] for k in sel]; SM = [bool(s.sm[k]) for k in sel]; PID = [int(s.sh[s.F[k][0]]) for k in sel]; W = [s.W[v] for v in used]; sharp = {tuple(sorted((mp[a], mp[b]))) for a, b in s.sharp if a in mp}; C = [s.colour(t) for t in T]
    for j, p in enumerate(parts):
        if getattr(p, 'fix', False): recalc(p)
        b = len(VV); VV += list(p.V); W += [w for w in (p.W or [{}]*len(p.V))]; vc = np.array([c[:3] if not isinstance(c, str) else rgb(c) for c in p.C])
        for f in p.F: F.append(tuple(int(v)+b for v in f)); T.append(np.zeros((len(f), 2))); SM.append(True); PID.append(1000+j); C.append(vc[list(f)])
        ang = math.cos(math.radians(getattr(p, 'angle', 60))); E = {}
        for f in p.F:
            q = p.V[list(f)]; n_ = norm(np.cross(q[1]-q[0], q[2]-q[0]))
            for a, c in zip(f, f[1:]+f[:1]): E.setdefault(tuple(sorted((int(a)+b, int(c)+b))), []).append(n_)
        sharp |= {k for k, v in E.items() if len(v) == 2 and v[0]@v[1] < ang}
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in VV], [], F); ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    me.polygons.foreach_set('use_smooth', SM); a = me.attributes.new('sharp_edge', 'BOOLEAN', 'EDGE'); a.data.foreach_set('value', [tuple(sorted(e.vertices)) in sharp for e in me.edges])
    a = me.attributes.new('pid', 'FLOAT', 'FACE'); a.data.foreach_set('value', np.float32(PID)); l = me.uv_layers.new(name='Tide'); l.data.foreach_set('uv', np.concatenate(T).ravel()); col = np.concatenate(C); a = me.color_attributes.new('Tone', 'FLOAT_COLOR', 'CORNER'); a.data.foreach_set('color', np.c_[col, np.ones(len(col))].astype(np.float32).ravel())
    for b in m.bones: ob.vertex_groups.new(name=b[0])
    for i, w in enumerate(W):
        for k, v in limit4(w).items() if isinstance(limit4(w), dict) else limit4(w): ob.vertex_groups[k].add([i], v, 'REPLACE')
    ob['pids'] = PID; return ob
def check(ob):  # closed, outward pieces only: Roblox does not draw back faces
    bm = bmesh.new(); bm.from_mesh(ob.data); seen = set(); bad = []
    for f0 in bm.faces:
        if f0 in seen: continue
        q, fs = [f0], []; seen.add(f0)
        while q:
            f = q.pop(); fs.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g not in seen: seen.add(g); q.append(g)
        c = sum((v.co for f in fs for v in f.verts), Vector())/sum(len(f.verts) for f in fs); vol = sum((f.verts[0].co-c).dot((f.verts[i].co-c).cross(f.verts[i+1].co-c)) for f in fs for i in range(1, len(f.verts)-1)); op = any(len(e.link_faces) != 2 for f in fs for e in f.edges)
        if op or vol < -1e-7: bad.append((len(fs), 'open' if op else 'inside out', [round(x, 2) for x in c]))
    bm.free(); return bad
def twins(ob):  # faces on the right that mirror a face of another piece on the left -> loop pairs
    me = ob.data; co = np.array([v.co[:] for v in me.vertices]); pid = np.array(ob['pids']); left = {}; key = lambda c: tuple(np.round(c, 3)); out = {}
    for f in me.polygons:
        c = co[list(f.vertices)].mean(0)
        if c[0] > 1e-3: left.setdefault(key(c), []).append(f.index)
    for f in me.polygons:
        c = co[list(f.vertices)].mean(0)
        if c[0] >= -1e-3: continue
        c = c*V(-1, 1, 1)
        for d in ((0, 0, 0), *[tuple(np.eye(3)[a]*g*1e-3) for a in range(3) for g in (1, -1)]):
            for j in left.get(key(c+V(d)), []):
                g = me.polygons[j]
                if pid[j] == pid[f.index] or len(g.vertices) != len(f.vertices): continue
                P = co[list(g.vertices)]*V(-1, 1, 1); m = [int(np.argmin(np.linalg.norm(P-co[v], axis=1))) for v in f.vertices]
                if len(set(m)) == len(m) and max(np.linalg.norm(P[a]-co[v]) for a, v in zip(m, f.vertices)) < 2e-3: out[f.index] = [g.loop_indices[a] for a in m]; break
            if f.index in out: break
    return out
def unwrap(ob, size, scales):
    bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = ob; ob.select_set(True); me = ob.data; l = me.uv_layers.new(name='UV'); me.uv_layers.active = l; l.active_render = True
    tw = twins(ob); ob['tw'] = len(tw); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT'); me.polygons.foreach_set('hide', [f.index in tw for f in me.polygons]); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(58), island_margin=0.0, area_weight=0.4, correct_aspect=True, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
    n = len(me.loops); uv = np.empty(n*2); me.uv_layers['UV'].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); co = np.array([v.co[:] for v in me.vertices]); pid = np.array(ob['pids']); a3, a2 = {}, {}
    for f in me.polygons:
        if f.index in tw: continue
        li = list(f.loop_indices); q = co[list(f.vertices)]; u = uv[li]; p = int(pid[f.index])
        for i in range(1, len(li)-1): e1, e2 = u[i]-u[0], u[i+1]-u[0]; a2[p] = a2.get(p, 0)+abs(e1[0]*e2[1]-e1[1]*e2[0]); a3[p] = a3.get(p, 0)+np.linalg.norm(np.cross(q[i]-q[0], q[i+1]-q[0]))
    for f in me.polygons:
        if f.index in tw: continue
        p = int(pid[f.index]); uv[list(f.loop_indices)] *= math.sqrt(a3[p]/max(a2[p], 1e-12))*scales.get(p, 1.0)
    me.uv_layers['UV'].data.foreach_set('uv', uv.ravel()); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, margin=3.0/size, margin_method='FRACTION'); bpy.ops.mesh.reveal(); bpy.ops.object.mode_set(mode='OBJECT')
    me.uv_layers['UV'].data.foreach_get('uv', uv2 := np.empty(n*2)); uv = uv2.reshape(-1, 2); off = uv.copy()
    for f, src in tw.items(): li = list(me.polygons[f].loop_indices); uv[li] = uv[src]; off[li] = uv[src]+V(3.0, 0)
    l = me.uv_layers.new(name='Bake'); l.data.foreach_set('uv', off.ravel()); me.uv_layers['UV'].data.foreach_set('uv', uv.ravel()); me.uv_layers.active = me.uv_layers['Bake']  # the mirrored side is baked once
def gpu():
    c = bpy.context.scene.cycles; p = bpy.context.preferences.addons['cycles'].preferences
    try: p.compute_device_type = 'OPTIX'; p.get_devices(); [setattr(d, 'use', d.type == 'OPTIX') for d in p.devices]; c.device = 'GPU'
    except Exception: c.device = 'CPU'
def bakes(ob, n, bevel, ao):  # position, piece, colour, occlusion and a rounded-edge normal, all read from the real mesh
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; gpu(); mt = bpy.data.materials.new('bake'); mt.use_nodes = True; nt = mt.node_tree; nd = nt.nodes; nd.clear(); o = nd.new('ShaderNodeOutputMaterial'); em = nd.new('ShaderNodeEmission'); t = nd.new('ShaderNodeTexImage'); nd.active = t; ob.data.materials.clear(); ob.data.materials.append(mt); R_ = {}
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    def go(key, kind, src, samples):
        im = bpy.data.images.new(key, n, n, alpha=True, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; im.generated_color = (0, 0, 0, 0); t.image = im; sc.cycles.samples = samples; [nt.links.remove(l) for l in list(o.inputs['Surface'].links)]
        if kind == 'EMIT': nt.links.new(src, em.inputs['Color']); nt.links.new(em.outputs[0], o.inputs['Surface'])
        else: nt.links.new(src, o.inputs['Surface'])
        bpy.ops.object.bake(type=kind, margin=6, margin_type='EXTEND', use_clear=False); a = np.empty(n*n*4, np.float32); im.pixels.foreach_get(a); R_[key] = a.reshape(n, n, 4); bpy.data.images.remove(im)
    g = nd.new('ShaderNodeNewGeometry'); at = nd.new('ShaderNodeAttribute'); at.attribute_name = 'pid'; tn = nd.new('ShaderNodeAttribute'); tn.attribute_name = 'Tone'; bs = nd.new('ShaderNodeBsdfPrincipled'); bv = nd.new('ShaderNodeBevel'); bv.samples = 8; bv.inputs['Radius'].default_value = bevel; nt.links.new(bv.outputs[0], bs.inputs['Normal']); ap = nd.new('ShaderNodeAmbientOcclusion'); ap.inputs['Distance'].default_value = ao; ap.samples = 32; sub = nd.new('ShaderNodeVectorMath'); sub.operation = 'DOT_PRODUCT'; nt.links.new(bv.outputs[0], sub.inputs[0]); nt.links.new(g.outputs['Normal'], sub.inputs[1])
    go('pos', 'EMIT', g.outputs['Position'], 1); go('nor', 'EMIT', g.outputs['Normal'], 1); go('pid', 'EMIT', at.outputs['Fac'], 1); go('tone', 'EMIT', tn.outputs['Color'], 1); go('ao', 'EMIT', ap.outputs['Color'], 24); go('edge', 'EMIT', sub.outputs['Value'], 24); go('bev', 'NORMAL', bs.outputs[0], 24); return R_
def maps(m, ob, parts, bevel=0.05, ao=0.9, relief=1.0):
    n = m.size*2; B = bakes(ob, n, bevel, ao); fill = B['pos'][..., 3] > 0.5; P, N = B['pos'][fill][:, :3].astype(float), nrm(B['nor'][fill][:, :3].astype(float)); pid = np.round(B['pid'][fill][:, 0]).astype(int); c = B['tone'][fill][:, :3].astype(float); a = np.clip(B['ao'][fill][:, 0], 0, 1).astype(float); e = np.clip(1-B['edge'][fill][:, 0], 0, 1).astype(float); h = np.zeros(len(P)); r = np.full(len(P), 0.5)
    k = pid < 1000; c[k], h[k], r[k] = m.surface(P[k], N[k], c[k], pid[k], a[k], e[k])
    for j, p in enumerate(parts):
        q = pid == 1000+j
        if q.any():
            if getattr(p, 'tex', None): c[q] = p.tex(P[q], N[q])
            ro = getattr(p, 'rough', 0.5); r[q] = ro(P[q], N[q]) if callable(ro) else ro
    sh = (1-a)[:, None]*np.where(pid >= 1000, 0.55, 0.85)[:, None]; c = np.clip(c*(1-sh*(1-np.array([0.42, 0.45, 0.72]))), 0, 1)
    G = np.zeros((n, n, 3)); G[fill] = c; H = np.zeros((n, n)); H[fill] = h; Q = np.full((n, n), 0.5); Q[fill] = r; bn = np.where(fill[..., None], B['bev'][..., :3]*2-1, [0, 0, 1.0]); own = np.full((n, n), -1); own[fill] = pid
    # texel size for turning painted relief into slopes
    d = np.linalg.norm(np.diff(B['pos'][..., :3], axis=1), axis=2); ok = fill[:, 1:] & fill[:, :-1] & (own[:, 1:] == own[:, :-1]); tx = float(np.median(d[ok])); gx = np.zeros((n, n)); gy = np.zeros((n, n)); gx[:, 1:-1] = (H[:, 2:]-H[:, :-2])/(2*tx); gy[1:-1] = (H[2:]-H[:-2])/(2*tx); safe = fill.copy()
    for s_ in ((1, 0), (-1, 0), (0, 1), (0, -1)): safe &= np.roll(own, s_, (0, 1)) == own
    flat = (np.abs(np.roll(B['pos'][..., :3], 1, 1)-B['pos'][..., :3]).max(-1) < 5*tx) & (np.abs(np.roll(B['pos'][..., :3], 1, 0)-B['pos'][..., :3]).max(-1) < 5*tx); gx, gy = np.clip(gx*(safe & flat)*relief, -1.2, 1.2), np.clip(gy*(safe & flat)*relief, -1.2, 1.2)
    nn = nrm(np.stack([bn[..., 0]-gx*np.maximum(bn[..., 2], .2), bn[..., 1]-gy*np.maximum(bn[..., 2], .2), np.maximum(bn[..., 2], .05)], -1))
    def spread(x, f, k=8):
        x = x.copy(); f = f.copy()
        for _ in range(k):
            acc = np.zeros_like(x); cnt = np.zeros(f.shape)
            for s_ in ((0, 1), (0, -1), (1, 0), (-1, 0)): g = np.roll(f, s_, (0, 1)); acc += np.roll(x, s_, (0, 1))*g[..., None]; cnt += g
            w = ~f & (cnt > 0); x[w] = acc[w]/cnt[w][:, None]; f |= w
        x[~f] = x[f].mean(0); return x
    half = lambda x: x.reshape(x.shape[0]//2, 2, x.shape[1]//2, 2, -1).mean((1, 3)); G = half(spread(G, fill)); nn = nrm(half(half(spread(nn, fill))))*0.5+0.5; Q = half(half(half(spread(np.repeat(Q[..., None], 3, -1), fill)))); m.maps = dict(Color=G, Normal=nn, Rough=Q); info = {}
    for key, im in m.maps.items():
        q = 4 if key == 'Color' else 8 if key == 'Normal' else 16; x = np.clip(np.round(np.clip(im, 0, 1)*255/q)*q, 0, 255).astype(np.uint8)[::-1]; info[key] = kit.pack(os.path.join(ROOT, 'assets', 'mesh', f'{m.name}.{key}'), np.uint16([x.shape[1], x.shape[0]]).tobytes()+(x.tobytes() if key != 'Rough' else x[..., 0].tobytes()))
    m.texel = tx; m.fillrate = float(fill.mean()); return info
def tint(ob, f=None):  # vertex colours for the far mesh and the light layer
    me = ob.data; n = len(me.loops); a = np.empty(n*4, np.float32); me.color_attributes['Tone'].data.foreach_get('color', a); a = a.reshape(-1, 4)[:, :3].astype(float); vi = np.empty(n, int); me.loops.foreach_get('vertex_index', vi); co = np.array([v.co[:] for v in me.vertices])[vi]; a = np.clip(f(co, a), 0, 1) if f else a
    c = me.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER'); c.data.foreach_set('color_srgb', np.c_[a, np.ones(n)].ravel())
def resize(m, G):  # everything is authored at one comfortable size, then brought to the size the species has in the game
    m.G = G; s = m.skin; s.V = s.V*G; m.bones = [(b, p, pos*G) for b, p, pos in m.bones]
    for p in m.parts:
        p.V = p.V*G
        if getattr(p, 'tex', None): p.tex = (lambda P, N, f=p.tex: f(P/G, N))
        if callable(getattr(p, 'rough', None)): p.rough = (lambda P, N, f=p.rough: f(P/G, N))
    f0 = m.surface; m.surface = lambda P, N, c, pid, ao, e: (lambda r: (r[0], r[1]*G, r[2]))(f0(P/G, N, c, pid, ao, e))
    def run(fn): return lambda t, u: {b: (q, None if l is None else tuple(float(x)*G for x in l)) for b, (q, l) in fn(t, u).items()}
    m.clips = {k: (sec, loop, run(fn)) for k, (sec, loop, fn) in m.clips.items()}
def finish(m):
    from sculpt import hero_material
    if len(m.bones) > 120:  # a parent's number has to fit in seven bits: joints that carry others go first
        up = {b[1] for b in m.bones}; m.bones = [b for b in m.bones if b[0] in up]+[b for b in m.bones if b[0] not in up]; m.bi = {b[0]: i for i, b in enumerate(m.bones)}
    parts = [p for p in m.parts if p.layer == 'body']; gp = [p for p in m.parts if p.layer != 'body']; s = m.skin; body = set(range(len(s.shells)))-m.glow; ob = assemble(m, s, parts, m.name, body); info = {'faults': check(ob), 'bones': len(m.bones)}
    unwrap(ob, m.size, {**m.uvs, **{1000+j: getattr(p, 'uvscale', 1.0) for j, p in enumerate(parts)}}); u = getattr(m, 'G', 1.0); info['maps'] = maps(m, ob, parts, 0.05*u, 0.9*u); info['texel'] = round(m.texel, 4); info['uvfill'] = round(m.fillrate, 3); info['twins'] = ob['tw']; ob.data.uv_layers.active = ob.data.uv_layers['UV']; ob.data.uv_layers['UV'].active_render = True; ob.data.uv_layers.remove(ob.data.uv_layers['Bake'])
    c = ob.data.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER'); c.data.foreach_set('color_srgb', np.ones(len(ob.data.loops)*4)); info['body'] = export_mesh(ob, m.bones, m.name); ob.data.materials.clear(); ob.data.materials.append(hero_material(m)); obs = {'body': ob}; paint = kit.paint_material()
    if m.glow or gp: g = assemble(m, s, gp, m.name+'.glow', m.glow); tint(g); g.data.materials.append(paint); info['glow'] = export_mesh(g, m.bones, m.name+'.glow'); obs['glow'] = g
    if m.lite:  # the far mesh is the pack's own light version (same joints), or the full one reduced
        low = assemble(m, m.lite, [p for p in m.parts if getattr(p, 'far', False)], m.name+'.lod1')
    else: low = assemble(m, s, parts, m.name+'.lod1')
    tint(low, lambda P, c: c*(0.86+0.14*np.clip(P[:, 2:]*0.4+0.7, 0, 1))); t = sum(len(f.vertices)-2 for f in low.data.polygons)
    if t > m.lodtris:
        md = low.modifiers.new('d', 'DECIMATE'); md.ratio = m.lodtris/t; dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(low.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); low.modifiers.clear(); low.data = me
    for l in list(low.data.uv_layers): low.data.uv_layers.remove(l)
    low.data.materials.clear(); low.data.materials.append(paint); info['lod1'] = export_mesh(low, m.bones, m.name+'.lod1'); low.hide_render = True; low.hide_set(True)
    arm = bpy.data.armatures.new(m.name+'Rig'); rig = bpy.data.objects.new(m.name+'Rig', arm); bpy.context.collection.objects.link(rig); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
    for (n, par, pos) in m.bones: e = arm.edit_bones.new(n); e.head = pos; e.tail = pos+V(0, 0.45, 0); e.roll = 0; e.parent = arm.edit_bones[par] if par else None
    bpy.ops.object.mode_set(mode='OBJECT'); arm.display_type = 'STICK'
    for o in [*obs.values(), low]: md = o.modifiers.new('Armature', 'ARMATURE'); md.object = rig; o.parent = rig
    obs['rig'] = rig; info['clipBytes'] = bake_clips(m, rig) if m.clips else 0; info['clips'] = {k: round(v[0], 2) for k, v in m.clips.items()}; lo, hi = kit.bounds({k: v for k, v in obs.items() if k != 'rig'}); info['size'] = [round(float(x), 2) for x in hi-lo]; return obs, info

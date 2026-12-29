# The pack's dock set in the game's own spaces: two rods (split into a bending blank and a turning reel), the glass lure
# with its own spinner, and the harbor guide cut into the fifteen pieces of an R15 figure.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pack import *
SEG0, LEN, NSEG = 1.1, 8.4, 9
def slices(s, i, zs):  # extra rings along one long tube so that it bends as a curve
    ids = [k for k, q in enumerate(s.F) if s.sh[q[0]] == i]
    for z in zs:
        cut, F, T, S = {}, [], [], []; n = len(s.V); newV, newW = [], []
        def mid(a, b):
            k = (min(a, b), max(a, b))
            if k not in cut:
                t = (z-s.V[k[0]][2])/(s.V[k[1]][2]-s.V[k[0]][2]); cut[k] = n+len(newV); newV.append(s.V[k[0]]*(1-t)+s.V[k[1]]*t); newW.append(dict(s.W[k[0]]))
            return cut[k]
        for k, q in enumerate(s.F):
            zz = s.V[list(q)][:, 2]
            if s.sh[q[0]] != i or zz.max() <= z+1e-3 or zz.min() >= z-1e-3: F.append(q); T.append(s.T[k]); S.append(s.sm[k]); continue
            for up in (True, False):
                f, t = [], []
                for a, b, ua, ub in zip(q, q[1:]+q[:1], s.T[k], np.roll(s.T[k], -1, 0)):
                    ia, ib = (s.V[a][2] > z) == up, (s.V[b][2] > z) == up
                    if ia: f.append(a); t.append(ua)
                    if ia != ib: w = (z-s.V[a][2])/(s.V[b][2]-s.V[a][2]); f.append(mid(a, b)); t.append(ua*(1-w)+ub*w)
                if len(f) >= 3: F.append(tuple(f)); T.append(np.array(t)); S.append(s.sm[k])
        s.V = np.vstack([s.V, newV]) if newV else s.V; s.W += newW; s.F, s.T, s.sm = F, T, S; s.N = None; s.find(); i = int(s.sh[F[[k for k, q in enumerate(F) if any(v >= n for v in q)][0]][0]]) if newV else i
    return i
def occlusion(ob, dist=0.5, samples=48):  # one value per corner, from the assembled object
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; gpu(); sc.cycles.samples = samples; sc.world = sc.world or bpy.data.worlds.new('w'); sc.world.light_settings.distance = dist; a = ob.data.color_attributes.new('AO', 'FLOAT_COLOR', 'CORNER'); ob.data.color_attributes.active_color = a; ob.data.attributes.active_color = a
    if not ob.data.materials: ob.data.materials.append(kit.paint_material())
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob; bpy.ops.object.bake(type='AO', target='VERTEX_COLORS'); v = np.empty(len(ob.data.loops)*4, np.float32); ob.data.color_attributes['AO'].data.foreach_get('color', v); return v.reshape(-1, 4)[:, 0].astype(float)
def paint(ob, ao, lift=None, depth=0.62):  # painted planes, cool shade in the creases, a warm lit rim on top
    me = ob.data; n = len(me.loops); c = np.empty(n*4, np.float32); me.color_attributes['Tone'].data.foreach_get('color', c); c = c.reshape(-1, 4)[:, :3].astype(float); vi = np.empty(n, int); me.loops.foreach_get('vertex_index', vi); P = np.array([v.co[:] for v in me.vertices])[vi]; N = np.empty(n*3); me.corner_normals.foreach_get('vector', N); N = N.reshape(-1, 3)
    c = np.maximum(c, 0.02); dk = c.max(1) < 0.42; c[dk] = c[dk]*1.35+np.array([0.02, 0.03, 0.05]); g = fbm(P*2.6, 7, 3)
    if lift: c = lift(P, N, c)
    c = c*(1+0.09*g)[:, None]; s = (1-np.clip(ao*1.15, 0, 1))[:, None]*depth; c = c*(1-s*(1-np.array([0.42, 0.45, 0.72]))); c = c*(1+0.12*np.clip(N[:, 2:], -1, 1)); a = me.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER'); a.data.foreach_set('color_srgb', np.c_[np.clip(c, 0, 1), np.ones(n)].astype(np.float32).ravel()); return ob
def strip(ob):
    for l in list(ob.data.uv_layers): ob.data.uv_layers.remove(l)
def shot(obs, name, views):
    pm = kit.paint_material(); kit.stage(obs, '#5b93ad')
    for o in obs.values(): o.data.materials.clear(); o.data.materials.append(pm)
    for i, v in enumerate(views): kit.shoot(os.path.join(ROOT, 'build', 'pv', f'{name}_{i}.png'), *v, size=(900, 600))
def rod(src, rid):
    kit.reset(); s = Skin(src); blank = next(i for i, x in enumerate(s.shells) if len(x) == 130); slices(s, blank, [0.73+6.6*k/22 for k in range(1, 22)])
    own = [s.owner(i) for i in range(len(s.shells))]; lo = [s.V[x].min(0) for x in s.shells]; hi = [s.V[x].max(0) for x in s.shells]; drum = {i for i in range(len(own)) if own[i] == 'Handle' or (own[i] == 'Body' and hi[i][1] < -0.08 and hi[i][2] < 0.05)}
    base = Model('Rod_'+rid); base.bone('Grip', None, (0, 0, 0)); step = (LEN-SEG0)/NSEG; names = []
    for i in range(NSEG): names.append(base.bone(f'Seg{i+1}', 'Grip' if i == 0 else names[-1], (0, 0, SEG0+step*i)))
    cw = base.chain(names, (0, 0, LEN), 0.5); zmap = lambda z: float(np.interp(z, [-1.35, -0.7, 0.73, 7.37], [-1.3, 0.48, 1.91, LEN])); wt = lambda z: {'Grip': 1.0} if z < SEG0-0.05 else cw(V(0, 0, z))
    fat = 1.0  # the grip keeps its girth, the blank tapers as painted
    for i, x in enumerate(s.shells):
        if i in drum: continue
        c = (lo[i][2]+hi[i][2])/2; long = hi[i][2]-lo[i][2] > 1.5
        for v in x:
            z = s.V[v][2]; nz = zmap(z) if long else zmap(c)+(z-c); s.V[v] = V(s.V[v][0], s.V[v][1], nz); s.W[v] = wt(nz) if long else wt(zmap(c))
    m = Model('x'); m.bones = base.bones; m.bi = base.bi; body = assemble(m, s, [], 'Rod_'+rid, set(range(len(s.shells)))-drum); paint(body, occlusion(body, 0.35)); strip(body); info = {'faults': check(body), 'rod': export_mesh(body, base.bones, 'Rod_'+rid)}
    # the reel turns as one piece about X; its knob ends up at (0.62, 0, 0.34)
    c = V(0, -0.4, -0.33); hub = [i for i in drum if own[i] != 'Handle']; arm = [i for i in drum if own[i] == 'Handle']; k = max(arm, key=lambda i: hi[i][0]); q = s.V[s.shells[k]].mean(0)-c; a = math.atan2(q[1], q[2]); r = math.hypot(q[1], q[2])
    for i in drum:
        for v in s.shells[i]:
            p = s.V[v]-c
            if i in arm: y, z = p[1]*math.cos(-a)+p[2]*math.sin(-a), -p[1]*math.sin(-a)+p[2]*math.cos(-a); z = z*0.34/r if i != k else z+0.34-r; p = V(p[0]+0.02*(p[0] > 0.3), y, z)
            else: p = p*V(1.08, 1.12, 1.12)
            s.V[v] = p; s.W[v] = {}
    e = Model('y'); reel = assemble(e, s, [], 'Reel_'+rid, drum); paint(reel, occlusion(reel, 0.3)); strip(reel); info['reel'] = export_mesh(reel, [], 'Reel_'+rid); print('INFO', rid, json.dumps(info)); reel.location = (0, -0.42, 0.85); shot({'body': body, 'reel': reel}, 'Rod_'+rid, [((0, 0, 3.6), 4.6, 60, 10), ((0, -0.1, 0.6), 1.7, 42, 12), ((0, -0.1, 0.6), 1.7, 130, 12)])
def lure():
    kit.reset(); s = Skin('Glass_Lure'); k = 0.72; mid = 1.12; s.V = np.stack([s.V[:, 0]*k, (s.V[:, 2]-mid)*k, -s.V[:, 1]*k], 1); m = Model('Lure'); m.bone('Lure', None, (0, 0, 0)); m.bone('Spin', 'Lure', (0, (0.6-mid)*k, 0)); s.rename(lambda b: 'Spin' if b == 'Spinner' else 'Lure')
    glass = lambda P, N, c: np.where((c[:, 2:] > c[:, :1]*2) & (c.max(1) > 0.4)[:, None], lerp(c, rgb('#c9fff6'), np.clip(0.55*smv((0.25-np.abs(P[:, 1]*1.2-P[:, 0]*0.6+0.05))/0.12), 0, 1)), c)  # a band of light through the glass
    ob = assemble(m, s, [], 'Lure'); paint(ob, occlusion(ob, 0.4), glass); strip(ob); print('INFO lure', json.dumps({'faults': check(ob), 'mesh': export_mesh(ob, m.bones, 'Lure')})); ob.rotation_euler = (math.pi/2, 0, 0); shot({'body': ob}, 'Lure', [((0, 0, 0), 1.1, 30, 8), ((0, 0, 0), 1.1, 0, 2)])
def guide():
    kit.reset(); s = Skin('Harbor_Guide'); names = sorted(s.B); m = Model('g'); [m.bone(b, None, s.B[b][1]) for b in names]; whole = assemble(m, s, [], 'Guide'); ao = occlusion(whole, 0.6); paint(whole, ao); col = np.empty(len(whole.data.loops)*4, np.float32); whole.data.color_attributes['Col'].data.foreach_get('color_srgb', col); col = col.reshape(-1, 4); own = np.array([s.owner(i) for i in range(len(s.shells))]); start = np.cumsum([0]+[len(f) for f in s.F]); print('FAULTS', check(whole))
    J = lambda b: V(s.B[b][1]); K = 1.36
    def limb(a, b, za, zb, k=1.55):  # joint a -> za, joint b -> zb on the part's own axis
        d = norm(b-a); ax = norm(np.cross(d, (0, 0, -1))) if abs(d[2]) < 0.99999 else V(1, 0, 0); th = math.acos(np.clip(-d[2], -1, 1)); R_ = np.array(Matrix.Rotation(th, 3, Vector(ax))); L = np.linalg.norm(b-a); return lambda P: ((P-a)@R_.T)*V(k, k, (za-zb)/L)+V(0, 0, za)
    out = {}
    for sd, S in ((-1, 'Right'), (1, 'Left')):
        sh, el, wr, hi, kn, an = J(f'Arm{sd}'), J(f'Forearm{sd}'), J(f'Glove{sd}'), J(f'Thigh{sd}'), J(f'Calf{sd}'), J(f'Boot{sd}'); fore = limb(el, wr, 0.259, -0.501)
        out[S+'UpperArm'] = (f'Arm{sd}', limb(sh, el, 0.394, -0.334)); out[S+'LowerArm'] = (f'Forearm{sd}', fore); g = limb(wr, wr+(wr-el), 0, -np.linalg.norm(wr-el)*K); out[S+'Hand'] = (f'Glove{sd}', lambda P, g=g: g(P)+V(0, 0, 0.125)); out[S+'UpperLeg'] = (f'Thigh{sd}', limb(hi, kn, 0.421, -0.401)); out[S+'LowerLeg'] = (f'Calf{sd}', limb(kn, an, 0.379, -0.547)); out[S+'Foot'] = (f'Boot{sd}', lambda P, an=an: (P-an)*V(K, K, 0.252/0.26)+V(0, 0, 0.102))
    nz = J('Head')[2]; out['UpperTorso'] = ('Chest', lambda P: np.stack([P[:, 0]*1.62, P[:, 1]*1.45, 0.8+(P[:, 2]-nz)*(2.0/(nz-1.92))], 1)); out['Head'] = ('Head', lambda P: (P-J('Head'))*1.42+V(0, 0, -0.62)); obs = {}
    at = dict(Head=(0, 0, 4.9), UpperTorso=(0, 0, 3.5), LowerTorso=(0, 0, 2.5)); info = {}
    for sd, S in ((-1, 'Right'), (1, 'Left')): at.update({S+'UpperArm': (1.5*sd, 0, 3.67), S+'LowerArm': (1.5*sd, 0, 3.08), S+'Hand': (1.5*sd, 0, 2.45), S+'UpperLeg': (0.5*sd, 0, 1.88), S+'LowerLeg': (0.5*sd, 0, 1.1), S+'Foot': (0.5*sd, 0, 0.45)})
    for part, (b, f) in out.items():
        ids = set(np.nonzero(own == b)[0].tolist()); sel = [k for k, q in enumerate(s.F) if s.sh[q[0]] in ids]; c = np.concatenate([col[start[k]:start[k+1]] for k in sel]); V0 = s.V.copy(); u = np.isin(s.sh, list(ids)); s.V[u] = f(s.V[u]); ob = assemble(m, s, [], 'Guide'+part, ids); s.V = V0; a = ob.data.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER'); a.data.foreach_set('color_srgb', c.ravel()); strip(ob); ob.vertex_groups.clear(); info[part] = export_mesh(ob, [], 'Guide'+part)['tris']; ob.location = at[part]; obs[part] = ob
    whole.hide_render = True; print('INFO guide', json.dumps(info)); shot(obs, 'Guide', [((0, 0, 3.4), 3.9, 30, 6), ((0, 0, 3.4), 3.9, 0, 2), ((0, 0, 3.4), 3.9, 200, 8)]); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'Source', 'Harbor_Guide_R15.blend'), compress=True)
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--')+1:]
    if 'rods' in a: rod('Reed_Rod', 'Driftwood'); rod('Tide_Rod', 'Tidecrown')
    if 'lure' in a: lure()
    if 'guide' in a: guide()

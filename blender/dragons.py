# Kite Serpent and Eclipse Leviathan: same bones of craft as the Crystal Leviathan (straight layout, rearing neck, turning
# eyes, folding wings, hinged blades), each with its own fins, light and manner. Head constants are written for Crystal's size.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pack import *
import leviathan as LV, fabric
from leviathan import straight, N
from kit import mix, loft, ball, blade
from serpent import *
from sculpt import hero_eye
CFG = {
    'KiteSerpent': dict(src='Kite_Serpent', k=1.0, scale=13.6/22.0, iris=('#8ff4ea', '#0f8f94', '#c9432f', '#ffd27a'), white='#ffe9b8', mouth=('#5a1f35', '#d9707a', '#4a1830', '#7e2f45', '#e0506a'), body=('scale', 1.15), upto=-3.0),
    'EclipseLeviathan': dict(src='Eclipse_Leviathan', k=1.166, scale=20.4/22.9, iris=('#ffe98a', '#d9861a', '#43278f', '#ffc95a'), white='#241640', mouth=('#3a1450', '#a4549c', '#2c1040', '#5b2a70', '#c0508e'), body=('scale', 1.0), upto=-5.0),
}
def dragon(name, motion=True):
    cf = CFG[name]; k0 = cf['k']; m = Animal(name); s = m.skin = Skin(cf['src']); X, J, new = straight(s); a = math.atan2(0.51, 1.26); c, q = math.cos(-a), math.sin(-a); x = np.eye(4); x[:3, :3] = [[c, -q, 0], [q, c, 0], [0, 0, 1]]; x[:3, 3] = new[0]-x[:3, :3]@J[0]
    for b in s.B:
        if b in ('Head', 'Jaw') or b.startswith('Ribbon'): X[b] = x
    if 'Eclipse' in s.B:  # the black sun stands upright, straight behind the horns
        n = norm(V(0.34, -0.94, 0)); g = math.atan2(n[0], -n[1]); R = np.array([[math.cos(-g), -math.sin(-g), 0], [math.sin(-g), math.cos(-g), 0], [0, 0, 1]]); y = np.eye(4); y[:3, :3] = R@x[:3, :3]; y[:3, 3] = R@(x[:3, 3]-V(-0.43, -6.42, 2.95))+V(0, -6.35, 3.05); X['Eclipse'] = y
    s.warp(X); s.P = {b: (X[b]@np.r_[s.B[b][1], 1])[:3] for b in X}; pv = V(0, -7.6, 0); sz = lambda p: pv+(V(p)-pv)/k0; s.V = pv+(s.V-pv)/k0; J = [sz(p) for p in new]; s.P = {b: sz(p) for b, p in s.P.items()}
    twin = lambda b: b.replace('_1', '_-1') if b.startswith('Wing') else b.replace('Ribbon1', 'Ribbon-1'); m.pairs_n = s.symmetrise(twin); [s.P.__setitem__(twin(b), s.P[b]*V(-1, 1, 1)) for b in list(s.P) if b in ('Wing3_1', 'Wing11_1') or b.startswith('Ribbon1')]; m.lodtris = 6000
    own = [s.owner(i) for i in range(len(s.shells))]; cnt = [len(z) for z in s.shells]; mid = [s.V[z].mean(0) for z in s.shells]; lo = [s.V[z].min(0) for z in s.shells]; hd = [i for i, b in enumerate(own) if b == 'Head']; back = 8
    s.rename(lambda b: f'S{int(b[5:])+1}' if b.startswith('Spine') else b); B = m.bone; B('Root', None, J[back])
    for i in range(back-1, -1, -1): B(f'S{i+1}', 'Root' if i == back-1 else f'S{i+2}', J[i+1])
    for i in range(back, N): B(f'S{i+1}', 'Root' if i == back else f'S{i}', J[i])
    B('Neck', 'S1', J[0]); B('Head', 'Neck', s.P['Head'] if k0 == 1 else (0, -7.36, 0)); B('Jaw', 'Head', (0, -7.95, -0.2)); chains = []; add = lambda ids, f: [s.W.__setitem__(v, f(s.V[v])) for i in ids for v in s.shells[i]]; side2 = ((1, 'L'), (-1, 'R'))
    def hinge(nm, ids, parent, k=210, cc=13, lim=26, piv=None):
        Q = np.vstack([s.V[s.shells[i]] for i in ids]); a = V(*J[int(parent[1:])-1]) if parent[0] == 'S' else V(0, Q[:, 1].min(), Q[:, 2].min()); d = np.linalg.norm(Q-(a if piv is None else V(piv)), axis=1); base = Q[d <= np.quantile(d, 0.12)].mean(0) if piv is None else V(piv); end = Q[np.argmax(np.linalg.norm(Q-base, axis=1))]
        B(nm, parent, base); add(ids, lambda p: {nm: 1.0}); chains.append(([nm], end, k, cc, lim, 0)); return base, end
    j = 0; js = {1: 0, -1: 0}
    for i, b in enumerate(own):
        if cnt[i] != 35 or not b.startswith('Spine') or (b == 'Spine19' and lo[i][1] > J[20][1]-0.4): continue
        par = f'S{int(b[5:])+1}'
        if abs(mid[i][0]) < 0.36 and abs(mid[i][2]) > 0.3 or abs(mid[i][0]) < 0.08: j += 1; hinge(f'Fan{j}', [i], par, 190, 11, 22)
        else:
            g = 1 if mid[i][0] > 0 else -1; js[g] += 1
            if js[g] <= 6: hinge(f'Side{js[g]}{"L" if g > 0 else "R"}', [i], par, 150, 9.5, 26)
    for k, i in enumerate([i for i in hd if cnt[i] == 35 and abs(mid[i][0]) < 0.1]): hinge(f'Crest{k+1}', [i], 'Head', 240, 13, 20)
    tail = [i for i, b in enumerate(own) if b == 'Spine19' and cnt[i] == 35 and lo[i][1] > J[20][1]-0.4]; Q = np.vstack([s.V[s.shells[i]] for i in tail])-J[20]; ax = np.linalg.svd(Q[:, [0, 2]]-Q[:, [0, 2]].mean(0))[2][0]; ax = ax*np.sign(ax[np.argmax(np.abs(ax))]); m.fanaxis = V(ax[1], 0, -ax[0])  # fan plane: whatever way the tail opens
    tip = lambda i: (lambda z: float((z[np.argmax(np.linalg.norm(z, axis=1))]@ax)))((s.V[s.shells[i]]-J[20])[:, [0, 2]]); tail.sort(key=tip); names = ('TailD3', 'TailD2', 'TailD1', 'TailU1', 'TailU2', 'TailU3')
    for k, ids in enumerate(np.array_split(tail, 6)): hinge(names[k], list(ids), 'S20', 95, 8.5, 34, J[20]-V(0, 0.16, 0))
    for g, x_ in side2:
        side = [i for i in hd if mid[i][0]*g > 0.2 and cnt[i] == 35]; root = {i: lo[i][1] for i in side}; ear = [i for i in side if root[i] < -9.18 and name == 'KiteSerpent']; brow = [i for i in side if root[i] < -8.9 and i not in ear]; mane = sorted([i for i in side if root[i] > -8.0], key=lambda i: -mid[i][2]); fr = sorted([i for i in side if i not in brow+mane+ear], key=lambda i: -mid[i][2])
        B('Brow'+x_, 'Head', (0.36*g, -8.98, 0.26)); add(brow, lambda p, x_=x_: {'Brow'+x_: 1.0})
        for k, ids in enumerate((fr[:2], fr[2:3], fr[3:4], fr[4:5], fr[5:6])): hinge(f'Frill{k+1}{x_}', ids, 'Head', 230-18*k, 12.5, 30, (0.68*g, -8.05, 0.55-0.33*k))
        if ear: hinge('EarF'+x_, ear, 'Head', 170, 10, 30, (0.46*g, -9.1, 0.3))
        mn = [mane[:2], mane[2:4], mane[4:]] if name == 'KiteSerpent' else [[i] for i in mane]
        for k, ids in enumerate(mn): hinge(f'Mane{k+1}{x_}', ids, 'Head', 120-10*k, 8.5, 32, (0.6*g, -7.6, 0.4-0.28*k))
        tube_ = next(i for i, b in enumerate(own) if b == f'Ribbon{g}_0'); leaf = next(i for i, b in enumerate(own) if b == f'Ribbon{g}_2'); ix = s.shells[tube_]; ring = np.array([s.V[ix[k*6:k*6+6]].mean(0) for k in range(13)]); nb = 6; prev = 'Head'; bn = []
        for k in range(nb): B(f'Rib{k+1}{x_}', prev, ring[k*2]); prev = f'Rib{k+1}{x_}'; bn.append(prev)
        for k in range(13):
            u = k/2-0.5; l0 = int(np.clip(math.floor(u), 0, nb-1)); hi = min(nb-1, l0+1); w = np.clip(u-l0, 0, 1)
            for v in ix[k*6:k*6+6]: s.W[v] = {bn[l0]: 1.0} if hi == l0 or w < 0.02 else {bn[l0]: 1-w, bn[hi]: w}
        add([leaf], lambda p: {bn[-1]: 1.0}); chains.append((bn, s.V[s.shells[leaf]][np.argmax(s.V[s.shells[leaf]][:, 1])], 50 if name == 'KiteSerpent' else 62, 6.0 if name == 'KiteSerpent' else 7.0, 22, 9.0))
        for nm, src, par in (('WingA', 3, 'S4'), ('WingB', 11, 'S12')):
            ids = [i for i, b in enumerate(own) if b == f'Wing{src}_{g}' and cnt[i] != 85]; piv = s.P[f'Wing{src}_{g}']; Q = np.vstack([s.V[s.shells[i]] for i in ids]); rel = Q-piv; R1 = np.linalg.norm(rel, axis=1).max(); ang = lambda p: math.degrees(math.atan2(p[1]-piv[1], abs(p[0]-piv[0]))); far_ = rel[np.linalg.norm(rel, axis=1) > R1*0.55]; an = np.degrees(np.arctan2(far_[:, 1], np.abs(far_[:, 0]))); A0, A1 = float(np.quantile(an, 0.02)), float(np.quantile(an, 0.98)); B(nm+x_, par, piv); W3 = [A0+0.05*(A1-A0), (A0+A1)/2, A1-0.05*(A1-A0)]; plane = norm(np.cross(Q[np.argmax(np.abs(rel[:, 0]))]-piv, Q[np.argmax(rel[:, 1])]-piv)); s.P[nm+x_] = plane if plane[2] > 0 else -plane
            for k, a in enumerate(W3):
                near = Q[np.abs(np.array([ang(p) for p in Q])-a) < 12]; far = near[np.argmax(np.linalg.norm(near-piv, axis=1))]; d = norm(far-piv); B(f'{nm}{k+1}{x_}', nm+x_, piv+d*0.45); B(f'{nm}{k+1}t{x_}', f'{nm}{k+1}{x_}', piv+(far-piv)*0.52); chains.append(([f'{nm}{k+1}{x_}', f'{nm}{k+1}t{x_}'], far, 130, 9.5, 24, 0))
            def wt(p, nm=nm, x_=x_, piv=piv, R1=R1, W3=W3, a=None):
                d = np.linalg.norm(p-piv); a = ang(p) if a is None else a; u = np.clip((a-W3[0])/(W3[1]-W3[0]), 0, 1) if a < W3[1] else 1+np.clip((a-W3[1])/(W3[2]-W3[1]), 0, 1); l0 = min(1, int(u)); f = u-l0; hub = 1-ease(d, 0.35, 0.95); t = ease(d, R1*0.42, R1*0.7); w = {nm+x_: hub}
                for k, q in ((l0, 1-f), (l0+1, f)): w[f'{nm}{k+1}{x_}'] = w.get(f'{nm}{k+1}{x_}', 0)+(1-hub)*q*(1-t); w[f'{nm}{k+1}t{x_}'] = (1-hub)*q*t
                return {b: v for b, v in w.items() if v > 0.02}
            if name == 'KiteSerpent':  # loose feathers: each one keeps a single place in the fan
                for i in ids: z = s.V[s.shells[i]]; e = z[np.argmax(np.linalg.norm(z-piv, axis=1))]; add([i], lambda p, e=e: wt(p, a=ang(e)))
            else: add(ids, wt)
        clasp = [i for i, b in enumerate(own) if b in (f'Wing11_{g}', f'Wing3_{g}') and cnt[i] == 85]
        for i in clasp: add([i], lambda p: {'S12': 1.0})
    if 'Eclipse' in s.B:
        ids = [i for i, b in enumerate(own) if b == 'Eclipse']; C = np.vstack([s.V[s.shells[i]] for i in ids]); cen = V(0, C[:, 1].mean(), (C[:, 2].min()+C[:, 2].max())/2); B('Halo', 'Neck', (0, -7.3, 0.35)); B('Eclipse', 'Halo', cen); add(ids, lambda p: {'Eclipse': 1.0}); m.disc = cen
    # new eyes, lids and mouth
    m.glow = {i for i in range(len(cnt)) if cnt[i] == 8 or (cnt[i] == 25 and own[i] == 'Head' and np.ptp(s.V[s.shells[i]][:, 1]) < 0.12) or (own[i] == 'Eclipse' and cnt[i] in (6, 20))}; m.glow |= set([i for i, b in enumerate(own) if b == 'Eclipse' and cnt[i] == 185][1:])  # the corona burns
    disc = next(i for i in hd if cnt[i] == 12 and mid[i][0] > 0 and s.tone(i)[0] < 0.1); q = s.V[s.shells[disc]]; c0 = q.mean(0); _, _, vt = np.linalg.svd(q-c0); n_ = vt[2]*np.sign(vt[2][0]); gone = {i for i in hd if cnt[i] == 12 or (cnt[i] == 30 and np.ptp(s.V[s.shells[i]][:, 1]) < 0.15)}
    if name == 'KiteSerpent': gone |= {i for i, b in enumerate(own) if b.startswith('Wing11') and cnt[i] == 35 and fabric.isgold(s.tone(i)[None])[0] > 0.5}  # hidden doubles behind the small rear feathers
    keep = [i for i in range(len(cnt)) if i not in gone]; info = {}
    for i in keep: info[(cnt[i], tuple(np.round(mid[i], 2)))] = (i in m.glow, own[i])
    s.drop(gone); big = [i for i in range(len(s.shells)) if len(s.shells[i]) in (574, 154, 60)]; n0 = [len(z) for z in s.shells]; rounder(s, big, [i for i in big if n0[i] == 574], cf.get('upto', 1e9))
    m.glow = {i for i in range(len(s.shells)) if info.get((len(s.shells[i]), tuple(np.round(s.V[s.shells[i]].mean(0), 2))), (False, ''))[0]}; kinds, hubs = {}, {}; Jn = np.array(J)
    for i, ix in enumerate(s.shells):
        n, b, y = len(ix), s.owner(i), s.V[ix].mean(0); hubs[i] = Jn[int(np.argmin(np.abs(Jn[:, 1]-s.V[ix][:, 1].min())))]
        if b[0] == 'W': hubs[i] = m.pos(b[:5]+b[-1])
        kinds[i] = cf['body'] if n > 300 or n == 9 else ('scale', 1.7) if n > 154 and b in ('Head', 'Neck') else 'belly' if n == 18 or b == 'Jaw' and n > 40 else 'gold' if n == 85 or b == 'Eclipse' else 'plate' if n == 15 and name == 'EclipseLeviathan' and b[0] != 'W' else 'feather' if name == 'KiteSerpent' and n in (35, 15) else 'fin' if n in (35, 9, 15) else 'ivory' if n == 20 else 'plate'
    m.surface = fabric.surface(s, kinds, hubs); C_ = [s.V[z].mean(0) for z in s.shells]; hdi = {i for i in range(len(s.shells)) if s.owner(i).startswith(('Head', 'Jaw', 'Brow', 'Frill', 'Crest'))}; bigi = int(np.argmax([len(z) for z in s.shells])); m.uvs = {i: 1.75 if i in hdi else 0.55 if i == bigi else float(np.interp(C_[i][1], [-6, 0, 6, 12], [1.15, 0.95, 0.7, 0.85])) for i in range(len(s.shells))}
    look = norm(n_*V(1, 1, 0)+V(-0.18, -0.35, 0)); i1, i2, fur, lash = cf['iris']; hero_eye(m, c0-n_*0.19, 0.36, look, i1, i2, fur, lash, open_=(30, 28) if name == 'KiteSerpent' else (23, 25), pr=0.26, ir=0.8, slit=0.42 if name == 'KiteSerpent' else 0.28, tilt=-7 if name == 'KiteSerpent' else -14, white=cf['white'], scale=2.4, wet=0.06, lidr=1.1); from moves import Face; m.face = Face(m, m.eyes['side'], m.eyes['close'])
    p1, p2, f1, f2, tg_ = cf['mouth']; pal = ball((0, -8.95, -0.2), (0.5, 0.9, 0.1), p1, 'Head', 14, 6); pal.tex = lambda P, N: lerp(rgb(p1), rgb(p2), smv((np.abs(np.sin(P[:, 1]*11))-0.55)/0.4)*0.5); pal.rough = 0.22; flo = ball((0, -8.85, -0.36), (0.46, 0.86, 0.09), f1, 'Jaw', 14, 6); flo.tex = lambda P, N: lerp(rgb(f1), rgb(f2), smv(0.5+0.8*fbm(P*3, 4))); flo.rough = 0.22; m.add(pal, flo)
    B('Tongue1', 'Jaw', (0, -8.35, -0.31)); B('Tongue2', 'Tongue1', (0, -8.85, -0.27)); B('Tongue3', 'Tongue2', (0, -9.25, -0.27)); tg = loft([(0, -8.2, -0.33), (0, -8.6, -0.27), (0, -9.0, -0.25), (0, -9.4, -0.27), (0, -9.62, -0.24)], [0.16, 0.2, 0.18, 0.12, 0.02], tg_, lambda p, *a: {'Tongue1': 1.0} if p[1] > -8.7 else {'Tongue2': 1.0} if p[1] > -9.1 else {'Tongue3': 1.0}, 10, 9); tg.V[:, 2] = -0.27+(tg.V[:, 2]+0.27)*0.42; tg.tex = lambda P, N: lerp(rgb(tg_)*0.75, np.minimum(rgb(tg_)*1.25+0.05, 1), smv(0.5+N[:, 2]*0.5))*(1-0.35*smv((0.03-np.abs(P[:, 0]))/0.03)[:, None]); tg.rough = 0.2; m.add(tg); chains.append((['Tongue1', 'Tongue2', 'Tongue3'], V(0, -9.62, -0.24), 260, 16, 4, 0))
    m.joints = J; m.chains = chains; m.backroot = back
    if motion: import dragon_acts; dragon_acts.author(m)
    G = cf['scale']*k0; resize(m, G); m.view = [(V(0, -8.4, 0.35)*G, 1.9*G, 40, 6), (V(0, -8.4, 0.35)*G, 1.9*G, 4, 2), (V(0, -8.4, 0.35)*G, 1.9*G, 88, 4), (V(0, 1.4, 1.6)*G, 11.6*G, 60, 24)]
    return m

def show(m, obs, clips=None, tag=None):  # stills, or twelve frames of each clip
    pv = os.path.join(ROOT, 'build', 'pv'); os.makedirs(pv, exist_ok=True); tag = tag or m.name; kit.stage(obs, '#5c7f96')
    if clips is None: [kit.shoot(os.path.join(pv, f'{tag}_{i}.png'), *v, size=(960, 720)) for i, v in enumerate(m.view)]; return
    rig = obs['rig']; sc = bpy.context.scene; c, r, az, el = m.view[-1]
    for n in clips:
        rig.animation_data_create(); rig.animation_data.action = bpy.data.actions[f'{m.name}_{n}']; sec = m.clips[n][0]; w = 1.18 if n in ('jump', 'breach', 'reveal_giant', 'land') else 1.0
        for k in range(12): sc.frame_set(int(1+sec*30*k/11)); kit.shoot(os.path.join(pv, f'{tag}m_{n}_{k:02d}.png'), c, r*w, az, el, size=(480, 330))
def main(build):
    import time; a = sys.argv[sys.argv.index('--')+1:]; names = [x for x in a if not x.startswith('-') and '=' not in x]; cl = [x[5:].split(',') for x in a if x.startswith('clip=')]
    for n in names:
        kit.reset(); t0 = time.time(); m = build(n, '--still' not in a); obs, info = finish(m); mn = os.path.join(ROOT, 'blender', 'built.json'); D = json.load(open(mn, encoding='utf8')); D[n] = {**info, 'bones': len(m.bones), 'source': 'FishForAnimals_V2 pack', 'seconds': round(time.time()-t0, 1)}; json.dump(D, open(mn, 'w', encoding='utf8'), indent=1); print('INFO', n, json.dumps(info))
        if not cl: show(m, obs)
        show(m, obs, cl[0] if cl and cl[0] != ['all'] else list(m.clips) if cl else []) if cl else None
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'Source', f'{n}_animated.blend'), compress=True)
if __name__ == '__main__': main(dragon)

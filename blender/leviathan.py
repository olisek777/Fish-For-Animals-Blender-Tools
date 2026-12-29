# Crystal Leviathan: the quality bar of the game. Pack model laid out straight, re-jointed for a neck that can rear while
# the body stays in the water, with turning eyes, lids, brows, tongue, frills, folding wings and hinged dorsal blades.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pack import *
from kit import mix, loft, ball, blade, catmull
from sculpt import hero_eye, frame
N = 20
def straight(s, z0=0.0, y0=-7.6):
    J = [s.B[f'Spine{i}'][1] for i in range(N)]+[s.B[f'Spine{N-1}'][2]]; X = {}; new = [V(0, y0, z0)]
    for i in range(N): new.append(new[-1]+V(0, np.linalg.norm(J[i+1]-J[i]), 0))
    def fr(t): t = norm(t); side = norm(np.cross(t, (0, 0, 1))); return np.stack([side, t, np.cross(side, t)], 1)
    for i in range(N):
        A = fr(J[i+1]-J[i]); Q = fr((0, 1, 0))@A.T; x = np.eye(4); x[:3, :3] = Q; x[:3, 3] = new[i]-Q@J[i]; X[f'Spine{i}'] = x
        for k in (3, 11):
            if i == k: X[f'Wing{k}_1'] = X[f'Wing{k}_-1'] = x
    return X, J, new
def lay(s):
    X, J, new = straight(s); a = math.atan2(0.51, 1.26); c, q = math.cos(-a), math.sin(-a); x = np.eye(4); x[:3, :3] = [[c, -q, 0], [q, c, 0], [0, 0, 1]]; x[:3, 3] = new[0]-x[:3, :3]@J[0]
    for b in s.B:
        if b in ('Head', 'Jaw') or b.startswith('Ribbon'): X[b] = x
    s.warp(X); s.P = {b: (X[b]@np.r_[s.B[b][1], 1])[:3] for b in X}; return new

from serpent import *
GOLD, NAVY, TEAL, ICE = '#ffc24a', '#0e2f5a', '#12a5a6', '#aef4ee'
def cls(c):  # what a painted plane is made of, read from its colour
    r, g, b = c.T; gold = smv((r-b*1.25-0.05)/0.12)*(r > 0.35); ivory = smv((np.minimum(r, g)-0.62)/0.12)*(r > b*0.98)*(1-gold*(r > b*1.45)); gold = gold*(1-ivory); dark = smv((0.2-c.max(1))/0.05); navy = smv((0.42-g)/0.1)*(1-gold)*(1-ivory)*(1-dark); return gold, ivory, dark, navy, np.clip(1-gold-ivory-dark-navy, 0, 1)
def surface_for(crystal, plates, trims):
    cr, pl = np.array(sorted(crystal)), np.array(sorted(plates))
    def f(P, N, c, pid, ao, e):
        g, iv, dk, nv, tl = cls(c); y = P[:, 1]; an = np.arctan2(np.abs(P[:, 0]), P[:, 2]+1e-6); n1, n2 = fbm(P*1.3, 3, 4), fbm(P*4.1, 7, 3); isc, isp = np.isin(pid, cr), np.isin(pid, pl); h = np.zeros(len(P)); r = np.full(len(P), 0.42)
        # hide: two sizes of overlapping scales, small round the eyes and on the muzzle, broad on the flanks
        k = np.where(y < -7.9, 5.4, 3.1); u = y*k; row = np.floor(u); v = an*k*0.62+0.5*(row % 2); du, dv = u-row, np.abs(v-np.floor(v)-0.5); sc = np.clip(1-np.hypot(du*0.95, dv*1.6), 0, 1); m = nv*(~isc)*(1-0.9*smv((-9.5-y)/0.35))
        c = c*(1+m*(1.1*(sc-0.45)+0.3*n1))[:, None]; c = lerp(c, rgb('#2f7fc0'), m*0.55*smv((sc-0.66)/0.2)*smv(0.55+n1)); c = lerp(c, rgb('#123a86'), m*0.35*smv((n2-0.05)/0.3)); h += m*0.10*smv(sc*1.25)*np.where(y < -7.9, 0.55, 1); r = np.where(m > 0.5, 0.62-0.16*sc, r)
        # fins, frills and blades: barbs run from root to rim
        q = tl*(~isc)*(~isp); bar = np.sin((P[:, 2]*1.0+np.abs(P[:, 0])*0.9-y*0.35)*26+3*n1); st = noise(np.stack([P[:, 0]*9, y*1.4, P[:, 2]*9], 1), 5); c = c*(1+q*(0.2*bar+0.22*st+0.14*n1))[:, None]; c = lerp(c, rgb('#8ff6e4'), q*0.4*smv((n1-0.12)/0.35)); h += q*0.022*bar; r = np.where(q > 0.5, 0.56, r)
        # belly plates: pearl bands
        b = isp*1.0; seg = np.abs(((y*2.6) % 1)-0.5)*2; c = c*(1-b*(0.26*(1-smv(seg/0.4))))[:, None]; c = lerp(c, rgb('#dff4ff'), b*0.35*smv(0.3+n1)); h += b*0.03*smv(seg/0.4); r = np.where(b > 0, 0.42, r)
        # crystal: inner veins and a clear, hard shine
        x = isc*1.0; vein = np.abs(noise(P*2.3+n1[:, None]*0.6, 19)); c = lerp(c, rgb('#eafcff'), x*0.75*smv((0.05-vein)/0.04)); c = c*(1+x*0.35*noise(P*np.array([1.2, 1.2, 0.7]), 23))[:, None]; c = lerp(c, rgb('#6a7cf0'), x*0.28*smv(0.35+fbm(P*0.8+5, 29, 2))); r = np.where(isc, 0.2, r)
        # old gold: hammered, darker where hands and water never reach
        c = c*(1+g*(0.2*n2+0.12*n1))[:, None]; c = lerp(c, rgb('#7a4316'), g*0.5*smv((0.72-ao)/0.4)); h += g*0.012*n2; r = np.where(g > 0.5, 0.4+0.12*smv(n2+0.4), r)
        c = lerp(c, rgb('#b99a62'), iv*0.55*smv((0.6-ao)/0.4)); c = c*(1+iv*0.08*n2)[:, None]; r = np.where(iv > 0.5, 0.25, r); r = np.where(dk > 0.5, 0.3, r); c = lerp(c, rgb('#0a0f26'), dk*0.8)
        c = lerp(c, np.minimum(c*1.55+0.07, 1), np.clip(e*3.2, 0, 0.6)*(1-dk)); return np.clip(c, 0, 1), h, r  # light catches every worn edge
    return f
def leviathan(motion=True):
    m = Animal('CrystalLeviathan'); s = m.skin = Skin('Crystal_Leviathan'); J = lay(s); m.pairs_n = s.symmetrise(lambda b: b.replace('_1', '_-1') if b.startswith('Wing') else b.replace('Ribbon1', 'Ribbon-1')); [s.P.__setitem__(b.replace('_1', '_-1') if b[0] == 'W' else b.replace('Ribbon1', 'Ribbon-1'), s.P[b]*V(-1, 1, 1)) for b in list(s.P) if b in ('Wing3_1', 'Wing11_1') or b.startswith('Ribbon1')]; m.lodtris = 6500
    own = [s.owner(i) for i in range(len(s.shells))]; cnt = [len(x) for x in s.shells]; mid = [s.V[x].mean(0) for x in s.shells]; hd = [i for i, b in enumerate(own) if b == 'Head']; back = 8
    s.rename(lambda b: f'S{int(b[5:])+1}' if b.startswith('Spine') else b); B = m.bone; B('Root', None, J[back])
    for i in range(back-1, -1, -1): B(f'S{i+1}', 'Root' if i == back-1 else f'S{i+2}', J[i+1])
    for i in range(back, N): B(f'S{i+1}', 'Root' if i == back else f'S{i}', J[i])
    B('Neck', 'S1', J[0]); B('Head', 'Neck', s.P['Head']); B('Jaw', 'Head', (0, -7.95, -0.2)); chains = []; add = lambda ids, f: [s.W.__setitem__(v, f(s.V[v])) for i in ids for v in s.shells[i]]
    def hinge(name, ids, parent, k=210, c=13, lim=26, piv=None):
        Q = np.vstack([s.V[s.shells[i]] for i in ids]); a = V(*J[int(parent[1:])-1]) if parent[0] == 'S' else V(0, Q[:, 1].min(), Q[:, 2].min()); d = np.linalg.norm(Q-(a if piv is None else V(piv)), axis=1); base = Q[d <= np.quantile(d, 0.12)].mean(0) if piv is None else V(piv); end = Q[np.argmax(np.linalg.norm(Q-base, axis=1))]
        B(name, parent, base); add(ids, lambda p: {name: 1.0}); chains.append(([name], end, k, c, lim, 0)); return base, end
    # dorsal blades, crest and tail fan on hinges; the crystals themselves never bend
    j = 0
    for i, b in enumerate(own):
        if cnt[i] == 35 and b.startswith('Spine') and b != 'Spine19': j += 1; hinge(f'Fan{j}', [i], f'S{int(b[5:])+1}', 190, 11, 22)
    for k, i in enumerate([i for i in hd if cnt[i] == 35 and abs(mid[i][0]) < 0.1]): hinge(f'Crest{k+1}', [i], 'Head', 240, 13, 20)
    tail = sorted([i for i, b in enumerate(own) if b == 'Spine19' and cnt[i] == 35], key=lambda i: s.V[s.shells[i]][:, 2].max()+s.V[s.shells[i]][:, 2].min()); fan = {}
    for k, nm in enumerate(('TailD3', 'TailD2', 'TailD1', 'TailU1', 'TailU2', 'TailU3')): hinge(nm, tail[2*k:2*k+2], 'S20', 95, 8.5, 34, (0, 10.2, 0))
    # head: brows, cheek frills, whiskers
    for g, x in ((1, 'L'), (-1, 'R')):
        side = [i for i in hd if mid[i][0]*g > 0.2 and cnt[i] == 35]; brow = [i for i in side if mid[i][1] < -8.0]; fr = sorted([i for i in side if i not in brow], key=lambda i: -mid[i][2]); B('Brow'+x, 'Head', (0.36*g, -8.98, 0.26)); add(brow, lambda p, x=x: {'Brow'+x: 1.0})
        for k, ids in enumerate((fr[:2], fr[2:3], fr[3:4], fr[4:5], fr[5:6])): hinge(f'Frill{k+1}{x}', ids, 'Head', 230-18*k, 12.5, 30, (0.68*g, -8.05, 0.55-0.33*k))
        tube_ = next(i for i, b in enumerate(own) if b == f'Ribbon{g}_0'); leaf = next(i for i, b in enumerate(own) if b == f'Ribbon{g}_2'); ix = s.shells[tube_]; ring = np.array([s.V[ix[k*6:k*6+6]].mean(0) for k in range(13)]); nb = 6; prev = 'Head'; bn = []
        for k in range(nb): B(f'Rib{k+1}{x}', prev, ring[k*2]); prev = f'Rib{k+1}{x}'; bn.append(prev)
        for k in range(13):
            u = k/2-0.5; lo = int(np.clip(math.floor(u), 0, nb-1)); hi = min(nb-1, lo+1); w = np.clip(u-lo, 0, 1)
            for v in ix[k*6:k*6+6]: s.W[v] = {bn[lo]: 1.0} if hi == lo or w < 0.02 else {bn[lo]: 1-w, bn[hi]: w}
        add([leaf], lambda p: {bn[-1]: 1.0}); chains.append((bn, s.V[s.shells[leaf]][np.argmax(s.V[s.shells[leaf]][:, 1])], 62, 7.0, 21, 9.0))
        # wings: shoulder, three fingers and their tips; the membrane folds between fingers
        for nm, src, par in (('WingA', 3, 'S4'), ('WingB', 11, 'S12')):
            ids = [i for i, b in enumerate(own) if b == f'Wing{src}_{g}']; piv = s.P[f'Wing{src}_{g}']; Q = np.vstack([s.V[s.shells[i]] for i in ids]); rel = Q-piv; R1 = np.linalg.norm(rel, axis=1).max(); ang = lambda p: math.degrees(math.atan2(p[1]-piv[1], abs(p[0]-piv[0]))); A0, A1 = 0.0, 78.0; B(nm+x, par, piv); W3 = [A0+4, 40, A1-6]; plane = norm(np.cross(Q[np.argmax(np.abs(rel[:, 0]))]-piv, Q[np.argmax(rel[:, 1])]-piv)); s.P[nm+x] = plane if plane[2] > 0 else -plane
            for k, a in enumerate(W3):
                near = Q[np.abs(np.array([ang(p) for p in Q])-a) < 9]; far = near[np.argmax(np.linalg.norm(near-piv, axis=1))]; d = norm(far-piv); B(f'{nm}{k+1}{x}', nm+x, piv+d*0.45); B(f'{nm}{k+1}t{x}', f'{nm}{k+1}{x}', piv+(far-piv)*0.52); chains.append(([f'{nm}{k+1}{x}', f'{nm}{k+1}t{x}'], far, 130, 9.5, 24, 0))
            def wt(p, nm=nm, x=x, piv=piv, R1=R1):
                d = np.linalg.norm(p-piv); a = ang(p); u = np.clip((a-W3[0])/(W3[1]-W3[0]), 0, 1) if a < W3[1] else 1+np.clip((a-W3[1])/(W3[2]-W3[1]), 0, 1); lo = min(1, int(u)); f = u-lo; hub = 1-ease(d, 0.35, 0.95); t = ease(d, R1*0.42, R1*0.7); w = {nm+x: hub}
                for k, q in ((lo, 1-f), (lo+1, f)): w[f'{nm}{k+1}{x}'] = w.get(f'{nm}{k+1}{x}', 0)+(1-hub)*q*(1-t); w[f'{nm}{k+1}t{x}'] = (1-hub)*q*t
                return {b: v for b, v in w.items() if v > 0.02}
            add(ids, wt)
    # light layer: small gems only
    m.glow = {i for i in range(len(cnt)) if cnt[i] == 8 or (cnt[i] == 25 and own[i] == 'Head' and np.ptp(s.V[s.shells[i]][:, 1]) < 0.12)}
    crystal = {i for i in range(len(cnt)) if cnt[i] == 20 and s.tone(i)[2] > 0.4 and not (cnt[i] == 20 and s.tone(i)[0] > 0.75)}; crystal |= {i for i in hd if cnt[i] == 6 and s.tone(i)[2] > 0.8}; plates = {i for i in range(len(cnt)) if cnt[i] == 18}; keep = {id(x): x for x in ()}
    # flat paper eyes make way for turning ones
    disc = next(i for i in hd if cnt[i] == 12 and mid[i][0] > 0 and s.tone(i)[0] < 0.1); q = s.V[s.shells[disc]]; c0 = q.mean(0); _, _, vt = np.linalg.svd(q-c0); n_ = vt[2]*np.sign(vt[2][0]); gone = [i for i in hd if cnt[i] == 12 or (cnt[i] == 30 and np.ptp(q := s.V[s.shells[i]][:, 1]) < 0.15)]
    marks = {k: [s.shells[i][0] for i in v] for k, v in (('glow', m.glow), ('crystal', crystal), ('plates', plates))}; tag = np.zeros(len(s.V), int)
    for b_, k in enumerate(marks): tag[[v for v in marks[k]]] |= 1 << b_
    s.W = [{**w, '#': 0.0} if False else w for w in s.W]; keepv = np.array([s.sh[i] not in set(gone) for i in range(len(s.V))]); s.drop(gone); tag = tag[keepv]
    P0, S0 = s.V.copy(), s.sh.copy(); big = [i for i in range(len(s.shells)) if len(s.shells[i]) in (574, 154, 60)]; first = {b: [int(S0[v]) for v in np.nonzero(tag & (1 << k))[0]] for k, b in enumerate(marks)}; cen = {k: [P0[S0 == i].mean(0) for i in v] for k, v in first.items()}; num = {k: [int((S0 == i).sum()) for i in v] for k, v in first.items()}
    rounder(s, big, [i for i in big if len(s.shells[i]) == 574]); C_ = np.array([s.V[x].mean(0) for x in s.shells]); n2 = np.array([len(x) for x in s.shells])
    pick = lambda k: {int(np.argmin(np.linalg.norm(C_-c, axis=1)+(n2 != n)*9)) for c, n in zip(cen[k], num[k])}
    m.glow, crystal, plates = pick('glow'), pick('crystal'), pick('plates'); m.surface = surface_for(crystal, plates, ()); hdi = {i for i in range(len(s.shells)) if s.owner(i) in ('Head', 'Jaw', 'BrowL', 'BrowR') or s.owner(i).startswith(('Frill', 'Crest'))}; m.uvs = {i: 1.75 if i in hdi else 0.55 if i == int(np.argmax(n2)) else float(np.interp(C_[i][1], [-6, 0, 6, 12], [1.15, 0.95, 0.7, 0.85])) for i in range(len(s.shells))}
    look = norm(n_*V(1, 1, 0)+V(-0.18, -0.35, 0)); r = 0.36; at = c0-n_*0.19; hero_eye(m, at, r, look, '#a8fbff', '#0d6d9c', '#143d6c', '#ffc24a', open_=(27, 27), pr=0.26, ir=0.8, slit=0.34, tilt=-10, white='#f2c766', scale=2.4, wet=0.06, lidr=1.1); from moves import Face; F = m.face = Face(m, m.eyes['side'], m.eyes['close'])
    dark = lambda a, b: (lambda P, N: lerp(rgb(a), rgb(b), smv(0.5+0.8*fbm(P*3, 4))))
    pal = ball((0, -8.95, -0.2), (0.5, 0.9, 0.1), '#3b1a4a', 'Head', 14, 6); pal.tex = lambda P, N: lerp(rgb('#5a2560'), rgb('#e0809a'), smv((np.abs(np.sin(P[:, 1]*11))-0.55)/0.4)*0.5); pal.rough = 0.22; flo = ball((0, -8.85, -0.36), (0.46, 0.86, 0.09), '#4a1d4d', 'Jaw', 14, 6); flo.tex = dark('#431a4c', '#7a2f62'); flo.rough = 0.22; m.add(pal, flo)
    B('Tongue1', 'Jaw', (0, -8.35, -0.31)); B('Tongue2', 'Tongue1', (0, -8.85, -0.27)); B('Tongue3', 'Tongue2', (0, -9.25, -0.27)); tg = loft([(0, -8.2, -0.33), (0, -8.6, -0.27), (0, -9.0, -0.25), (0, -9.4, -0.27), (0, -9.62, -0.24)], [0.16, 0.2, 0.18, 0.12, 0.02], '#c84a7c', lambda p, *a: {'Tongue1': 1.0} if p[1] > -8.7 else {'Tongue2': 1.0} if p[1] > -9.1 else {'Tongue3': 1.0}, 10, 9); tg.V[:, 2] = -0.27+(tg.V[:, 2]+0.27)*0.42; tg.tex = lambda P, N: lerp(rgb('#a92f63'), rgb('#f27ba0'), smv(0.5+N[:, 2]*0.5))*(1-0.35*smv((0.03-np.abs(P[:, 0]))/0.03)[:, None]); tg.rough = 0.2; m.add(tg); chains.append((['Tongue1', 'Tongue2', 'Tongue3'], V(0, -9.62, -0.24), 260, 16, 4, 0))
    m.view = [((0, -8.4, 0.35), 1.9, 40, 6), ((0, -8.4, 0.35), 1.9, 4, 2), ((0, -8.4, 0.35), 1.9, 88, 4), ((0, 1, 0.3), 9.0, 60, 22)]; m.joints = J; m.chains = chains; m.backroot = back
    if motion: import leviathan_acts; leviathan_acts.author(m)
    return m
if __name__ == '__main__' and '--dump' in sys.argv:
    kit.reset(); s = Skin('Crystal_Leviathan'); new = lay(s); print('JOINTS', [round(float(p[1]), 2) for p in new]); print({k: v.round(2).tolist() for k, v in s.P.items() if not k.startswith('Spine')})
    for i, ix in enumerate(s.shells):
        v = s.V[ix]; print('SH', i, len(ix), s.owner(i), v.min(0).round(2).tolist(), v.max(0).round(2).tolist(), (s.tone(i)*255).astype(int).tolist())

if __name__ == '__main__' and '--still' in sys.argv:
    import time; kit.reset(); t0 = time.time(); m = leviathan('--motion' in sys.argv); print('ACTED', round(time.time()-t0, 1)); obs, info = finish(m); print('INFO', json.dumps(info)); kit.stage(obs, '#4a7f9a'); os.makedirs(os.path.join(ROOT, 'build', 'pv'), exist_ok=True)
    for i, v in enumerate(m.view if not any(a.startswith('clip=') for a in sys.argv) else []): kit.shoot(os.path.join(ROOT, 'build', 'pv', f'CL_{i}.png'), *v, size=(960, 720))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'Source', 'Crystal_Leviathan_animated.blend'), compress=True)

    if '--motion' in sys.argv:  # acting check: frames through each clip on one sheet
        rig = obs['rig']; sc = bpy.context.scene; want = [a for a in sys.argv if a.startswith('clip=')]; names = want[0][5:].split(',') if want else list(m.clips)
        for n in names:
            rig.animation_data.action = bpy.data.actions[f'{m.name}_{n}']; sec = m.clips[n][0]
            for k in range(12): sc.frame_set(int(1+sec*30*k/11)); kit.shoot(os.path.join(ROOT, 'build', 'pv', f'CLm_{n}_{k:02d}.png'), (0, 1.0 if n != 'jump' else 0, 1.5 if n not in ('reveal_giant', 'cradle', 'breach') else 3.4), 8.2 if n not in ('jump', 'breach', 'reveal_giant', 'land') else 10.5, 58 if n not in ('turn', 'lagoon', 'signature', 'struggle') else 35, 16 if n not in ('turn', 'lagoon', 'signature', 'struggle', 'cruise', 'fast') else 42, size=(480, 330))

# The four benchmark animals, sculpted as characters: Moonwake Fox, River Otter, Lantern Ray, Eclipse Leviathan.
# Half is modelled (x >= 0). Face bones: Eye, LidU, LidD, Brow, Cheek, Lip, Jaw.
from sculpt import *
from moves import author, bump, ease, flop, lin, TAU, Face, performance, reveal, approach, recover, MARKS, weight_class
from kit import mix
ALL = {}
def hexs(*a): return [rgb(q) for q in a]
def locks(sc, L, W, k=0.07, op='+'):  # tapered fur locks: (start, end, radius, bend)
    for (a, b, r, bend) in L: a, b = V(a), V(b); sc.add(tube([a, (a+b)/2+V(bend), b], [r, r*0.75, 0.012], W, k, op, n=9))
def fins(m, names, parent, pts, widths, normal, lo, hi, rim, thick=0.07, n=20, wave=0.05, rays=4, across=7):
    Hh = catmull(pts, 60); k = len(names); m.pairs(names, parent, [Hh[int(59*i/k)] for i in range(k)])
    def C(p, u, v): r = 0.5+0.5*math.cos(v*math.pi*rays); return mix(mix(mix(lo, hi, sm(u*1.2)), '#ffffff', 0.22*r*u), rim, 0.75*sm((abs(v)-0.72)/0.2)*sm(u*3))
    b = blade(pts, widths, normal, C, m.chain(names, pts[-1], 0.6), thick, n, across, wave); b.uvscale = 0.9; b.rough = 0.45; m.both(b); return b
def moonfox():
    m = Hero('MoonFox', 1024); NIGHT, INDIGO, BACK, SIDE, PEARL, SHADE, PALE, MOON, INNER = '#1b1d50', '#292b73', '#5560c6', '#8c9af2', '#fdf6ff', '#c9c4f0', '#c8f1ff', '#ffe49a', '#f7a9cd'
    B = m.bone; B('Root', None, (0, 0, 0)); B('Chest', 'Root', (0, -0.75, 0.05)); B('Neck', 'Chest', (0, -1.45, 0.45)); B('Head', 'Neck', (0, -1.95, 1.0)); B('Jaw', 'Head', (0, -2.62, 0.84)); B('Hip', 'Root', (0, 0.75, 0.02)); B('Tail1', 'Hip', (0, 1.5, 0.06)); B('Tail2', 'Tail1', (0, 2.15, 0.12)); B('Tail3', 'Tail2', (0, 2.75, 0.2))
    for n, p in (('BrowL', (0.42, -2.75, 1.62)), ('CheekL', (0.55, -2.4, 1.0)), ('LipL', (0.26, -3.02, 0.9))): m.pairs([n], 'Head', [p])
    m.pairs(['ArmL', 'PawL'], 'Chest', [(0.5, -0.9, -0.22), (0.57, -1.08, -0.82)]); m.pairs(['LegL', 'FootL'], 'Hip', [(0.42, 1.05, -0.2), (0.47, 1.5, -0.68)]); m.pairs(['Ear1L', 'Ear2L'], 'Head', [(0.5, -2.05, 1.85), (0.82, -1.95, 2.6)])
    front = m.chain(['Root', 'Chest', 'Neck'], (0, -2.0, 1.0), 0.6); back = m.chain(['Root', 'Hip', 'Tail1', 'Tail2', 'Tail3'], (0, 3.4, 0.3), 0.6); BW = lambda p: front(p) if p[1] < 0 else back(p)
    eye_at, er = V(0.475, -2.73, 1.32), 0.315
    mouth = lambda op, r, W=None: tube([(0, -2.55, 0.8), (0, -3.0, 0.79), (0, -3.32, 0.86)], [0.3*r, 0.2*r, 0.09*r], W, 0.03, op, squash=(1, 1, 0.42)); cavity = mouth('-', 1.12)
    face = lambda b, k: {'Head': 1-k, b: k}
    def paint(P, N):
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; st = strands(P*V(1, 1, 1), (0, 0.85, -0.5), 9, 1.3); n1 = fbm(P*2.2, 4); C = np.zeros((len(P), 3))
        # body
        edge = -0.1+0.05*y+0.1*np.sin(y*4.7+0.5*np.sin(y*2))+0.11*st+0.28*smv((-0.95-y)/0.5); up = smv((z-edge)/0.07+0.5); top = lerp(rgb(SIDE), rgb(BACK), smv((z-0.12)/0.5+0.25*st)); under = lerp(rgb(SHADE), rgb(PEARL), smv((z+0.75)/0.6)); body = lerp(under, top, up); body = lerp(body, rgb(NIGHT), smv((y-1.7+0.25*st)/0.9))
        leg = smv((-0.52-z+0.12*st)/0.16)*(x > 0.22); body = lerp(body, rgb(INDIGO), leg); body = lerp(body, rgb(BACK), 0.8*smv((-0.3-z)/0.15)*(1-leg)*(x > 0.3)*(np.abs(y-0.2) > 0.6))
        # head: pearl muzzle, dark mask, brighter crown
        line = 1.12+0.22*smv((x-0.5)/0.5)+0.05*st-0.02; bridge = smv((0.17-0.09*smv((-2.9-y)/0.5)-x)/0.05+0.5)*smv((z-1.02)/0.04); muz = smv((-3.0-y)/0.1); mask = np.maximum(smv((z-line)/0.045+0.5)*(1-muz), bridge*muz)
        crown = smv((z-1.86+0.35*np.maximum(0, x-0.3)-0.2*smv((y+2.4)/0.5)+0.09*st)/0.1+0.5); h = lerp(rgb(PEARL), lerp(rgb(NIGHT), rgb(INDIGO), smv((z-1.2)/0.5+0.3*st)), mask); h = lerp(h, lerp(rgb(BACK), rgb(SIDE), smv(0.5+0.8*st)), np.maximum(crown, smv((y+2.02)/0.22+0.3*st)*smv((z-1.05)/0.1))); h = lerp(h, rgb('#ffc4dd'), 0.5*smv((0.24-np.hypot(x-0.74, (z-0.98)))/0.2)*(y < -2.35)*(1-mask))
        mx = np.hypot(x, (z-1.86)*1.0)*(1); cr = smv((0.17-mx)/0.02+0.5)*smv((np.hypot(x, z-1.945)-0.145)/0.02+0.5)*(y < -2.6); h = lerp(h, rgb(MOON), cr)  # moon on the brow
        for (fx, fz, r) in ((0.72, 1.12, 0.03), (0.84, 1.22, 0.022), (0.62, 1.05, 0.02), (0.92, 1.36, 0.026), (0.78, 1.66, 0.024), (0.24, 1.55, 0.022), (0.17, 1.38, 0.018)):  # four-point star freckles
            a, b = np.abs(x-fx), np.abs(z-fz); h = lerp(h, rgb('#e2fbff'), smv((r*1.7-np.sqrt(a*b)*2.2-0.6*np.maximum(a, b))/0.012+0.3)*(y < -2.2))
        H = smv((-1.62-y)/0.18+0.35*st*(z < 1.3))*smv((z-0.35-0.1*st)/0.2); C = lerp(body, h, H); ruff = smv((-1.25-y)/0.2+0.3*st)*smv((0.72-z)/0.25)*(1-smv((-2.4-y)/0.1)); C = lerp(C, lerp(rgb('#e4def8'), rgb(PEARL), smv(0.7+0.9*st)), ruff*smv((z+0.95)/0.2))
        ml = np.abs(z-(0.875+0.07*smv((x-0.2)/0.16)+0.02*np.cos(x*14)))+0*y; C = lerp(C, rgb('#3a2a5e'), 0.85*smv((0.016-ml)/0.012+0.3)*(y < -2.82)*(x < 0.37)*smv((-2.8-y)/0.06)); phil = smv((0.012-x)/0.008+0.3)*(y < -3.44)*(z > 0.88)*(z < 1.0); C = lerp(C, rgb('#3a2a5e'), 0.8*phil); cav = smv((0.03-cavity.f(np.stack([x, y, z], 1)))/0.03)*(z < 0.86); C = lerp(C, rgb('#5a2547'), cav); return C*(1+0.06*st+0.03*n1)[:, None]
    def height(P, N): soft = np.clip((np.linalg.norm(P*V(1, 1, 1)-V(0, -3.25, 1.0), axis=1)-0.35)/0.7, 0.12, 1); return strands(P, (0, 0.85, -0.5), 8, 1.2)*0.03*soft
    s = Sculpt(0.04, 8600, lambda P: smv((-1.9-P[:, 1])/0.4)*0.85, paint, height, 0.72)
    s.add(tube([(0, -1.25, 0.18), (0, -0.55, 0.02), (0, 0.4, 0.04), (0, 1.2, 0.07), (0, 2.0, 0.12), (0, 2.85, 0.22)], [0.66, 0.7, 0.58, 0.43, 0.26, 0.13], BW, 0.2), tube([(0, -1.95, 1.0), (0, -1.5, 0.55), (0, -1.0, 0.12)], [0.52, 0.55, 0.62], BW, 0.2))
    s.add(ell((0, -2.2, 1.32), (0.9, 0.84, 0.76), W='Head', k=0.2), ell((0, -2.62, 1.68), (0.46, 0.38, 0.34), W='Head', k=0.2), ell((0.52, -2.42, 1.0), (0.44, 0.42, 0.33), W=face('CheekL', 0.6), k=0.16), tube([(0, -2.72, 1.08), (0, -3.15, 0.99), (0, -3.5, 1.0)], [0.4, 0.26, 0.15], 'Head', 0.16, squash=(1.05, 1, 0.84)), ell((0.17, -3.12, 0.92), (0.17, 0.28, 0.12), W=face('LipL', 0.5), k=0.08))
    s.add(ell((0.47, -2.87, 1.71), (0.22, 0.12, 0.085), (0.1, 0.12, 0.36), face('BrowL', 0.72), 0.08), ell((0.72, -2.68, 1.06), (0.2, 0.2, 0.1), (0, -0.4, 0.6), face('CheekL', 0.75), 0.1))
    s.add(ell((0.4, -0.82, -0.08), (0.32, 0.42, 0.42), W='Chest', k=0.16), tube([(0.5, -0.86, -0.25), (0.57, -1.03, -0.78), (0.57, -1.28, -1.06)], [0.25, 0.17, 0.15], m.chain(['ArmL', 'PawL'], (0.57, -1.5, -1.15), 0.5), 0.12), ell((0.57, -1.42, -1.13), (0.2, 0.27, 0.15), W='PawL', k=0.09)); s.add(*[ell((0.57+q, -1.63+abs(q)*0.35, -1.16), (0.082, 0.12, 0.095), W='PawL', k=0.025) for q in (-0.125, 0, 0.125)])
    s.add(ell((0.34, 0.98, -0.1), (0.32, 0.5, 0.42), W='Hip', k=0.16), tube([(0.42, 1.12, -0.32), (0.47, 1.48, -0.68), (0.47, 1.86, -0.82)], [0.25, 0.16, 0.13], m.chain(['LegL', 'FootL'], (0.47, 2.1, -0.9), 0.5), 0.12), ell((0.47, 2.0, -0.87), (0.17, 0.27, 0.12), W='FootL', k=0.08))
    locks(s, [((0.62, -2.3, 1.1), (1.34, -1.86, 1.2), 0.21, (0.04, -0.06, -0.05)), ((0.62, -2.36, 0.96), (1.3, -1.98, 0.84), 0.21, (0.05, -0.06, -0.05)), ((0.55, -2.38, 0.82), (0.98, -2.12, 0.46), 0.18, (0.06, -0.05, -0.03))], face('CheekL', 0.45), 0.09)
    locks(s, [((0.0, -1.95, 0.62), (0.0, -2.0, -0.42), 0.24, (0, -0.2, 0)), ((0.26, -1.82, 0.6), (0.34, -1.82, -0.28), 0.22, (0.04, -0.17, 0)), ((0.5, -1.62, 0.6), (0.68, -1.46, -0.04), 0.2, (0.08, -0.1, 0))], 'Neck', 0.08); locks(s, [((0.0, -1.55, 0.2), (0.0, -1.5, -0.86), 0.25, (0, -0.2, 0)), ((0.3, -1.4, 0.15), (0.34, -1.3, -0.62), 0.22, (0.04, -0.14, 0))], 'Chest', 0.08)
    locks(s, [((0.0, -2.42, 1.98), (0.03, -2.1, 2.5), 0.16, (0, -0.06, 0.05)), ((0.12, -2.36, 1.98), (0.24, -2.0, 2.36), 0.14, (0.02, -0.05, 0.06))], 'Head', 0.06); locks(s, [((0.42, 1.3, 0.0), (0.72, 1.85, 0.12), 0.17, (0.05, 0, 0.03)), ((0.36, 1.45, 0.14), (0.5, 2.05, 0.3), 0.15, (0.04, 0, 0.02))], 'Hip', 0.08)
    s.add(ell(eye_at, er*1.0, k=0.05, op='-'), cavity); m.sculpt(s, uvscale=1.0)
    jw = Sculpt(0.03, 460, None, lambda P, N: lerp(rgb(PEARL), rgb('#e77ba5'), smv((N[:, 2]-0.45)/0.2)), None, 0.6); jw.add(mouth('+', 0.94, 'Jaw')); m.sculpt(jw)
    # ears: a scooped shell, dark tips, three layers of tuft inside
    ep = [(0.5, -2.05, 1.72), (0.74, -2.02, 2.28), (0.98, -1.94, 2.78), (1.16, -1.8, 3.24)]; ew = m.chain(['Ear1L', 'Ear2L'], ep[-1], 0.7); hollow = tube([V(p)+V(0.0, -0.19, 0.03) for p in ep[:3]]+[(1.1, -1.96, 3.02)], [0.27, 0.34, 0.2, 0.02], None, 0.05, '-', squash=(1, 0.52, 1))
    def epaint(P, N):
        u = (P[:, 2]-1.75)/1.45; st = strands(P, (0.35, 0, 0.9), 10, 1.3); c = lerp(lerp(rgb(BACK), rgb(SIDE), smv(0.4+0.7*st)), rgb(NIGHT), smv((u-0.55+0.1*st)/0.14)); inn = smv((0.055-hollow.f(P))/0.05); c = lerp(c, lerp(rgb(INNER), rgb('#c9609c'), smv((0.45-u)/0.5)), inn); tf = np.min([t.f(P) for t in tufts], 0); return lerp(c, lerp(rgb(SHADE), rgb(PEARL), smv(0.6+st)), smv((0.02-tf)/0.02))*(1+0.06*st)[:, None]
    er_ = OneSided(0.036, 900, None, epaint, lambda P, N: strands(P, (0.35, 0, 0.9), 9, 1.2)*0.022, 0.75); er_.add(tube(ep, [0.4, 0.46, 0.3, 0.02], ew, 0.08, squash=(1, 0.42, 1)), hollow)
    tl = [((0.34, -2.2, 1.86), (0.62, -2.2, 2.62), 0.12, (-0.03, -0.05, 0)), ((0.48, -2.24, 1.84), (0.82, -2.22, 2.48), 0.12, (0, -0.06, 0)), ((0.64, -2.2, 1.88), (1.02, -2.16, 2.36), 0.11, (0.03, -0.04, 0))]; n0 = len(er_.p); locks(er_, tl, 'Ear1L', 0.03); tufts = er_.p[n0:]; m.sculpt(er_, both=True)
    e = hero_eye(m, eye_at, er, V(0.4, -1, 0.02), '#ffcb45', '#b4551c', lambda P, N: lerp(rgb(INDIGO), rgb('#3d42a0'), smv((P[:, 2]-1.4)/0.25)), '#0f1034', open_=(43, 36), pr=0.5, ir=0.93, tilt=4, slit=0.9)
    F_ = Face(m, e['side'], e['close']); nz = ball((0, -3.62, 1.06), (0.125, 0.09, 0.09), '#17183a', 'Head', 14, 10); nz.rough = 0.2; m.add(nz)
    tg = blade([(0, -2.75, 0.86), (0, -3.0, 0.875), (0, -3.2, 0.9)], [0.12, 0.12, 0.05], (0, 0, 1), '#ff8fb6', 'Jaw', 0.03, 7, 5); m.add(tg)
    # six ribbon fins, the first pair frames the face
    fins(m, ['FinA1L', 'FinA2L', 'FinA3L'], 'Chest', [(0.58, -0.72, 0.18), (1.35, -0.95, 0.5), (2.15, -0.7, 0.3), (3.0, 0.05, 0.62)], [0.22, 0.46, 0.4, 0.0], (0.1, 0.25, 1), BACK, PALE, MOON)
    fins(m, ['FinB1L', 'FinB2L', 'FinB3L'], 'Root', [(0.55, 0.3, 0.1), (1.2, 0.5, 0.18), (1.8, 1.05, 0.0), (2.35, 1.95, 0.26)], [0.2, 0.37, 0.3, 0.0], (0.1, 0.1, 1), BACK, PALE, MOON); fins(m, ['FinC1L', 'FinC2L'], 'Hip', [(0.32, 1.3, 0.16), (0.8, 1.6, 0.34), (1.12, 2.1, 0.24), (1.36, 2.75, 0.46)], [0.13, 0.26, 0.2, 0.0], (0.1, 0.1, 1), BACK, PALE, MOON, n=14)
    cres = [(0, 4.25, 1.95), (0, 3.52, 1.5), (0, 3.02, 0.76), (0, 2.94, 0.04), (0, 3.26, -0.72), (0, 3.92, -1.26)]; t = blade(cres, [0.0, 0.36, 0.54, 0.52, 0.32, 0.0], (1, 0, 0), lambda p, u, v: mix(mix(NIGHT, '#7a6fd0', sm((math.hypot(p[1]-2.72, p[2]-0.25)-0.2)/0.22)), MOON, sm((math.hypot(p[1]-2.72, p[2]-0.25)-0.42)/0.22)), 'Tail3', 0.2, 26, 8); t.rough = 0.4; m.add(t)
    rim = loft([V(p)+V(0, w, 0) for p, w in zip(cres, (0, 0.3, 0.5, 0.52, 0.34, 0.02))], [0.012, 0.035, 0.045, 0.045, 0.035, 0.012], '#fff1b8', 'Tail3', 6, 26, layer='glow'); m.add(rim)
    for (y, z, r) in ((-1.0, 0.5, 0.05), (-0.62, 0.34, 0.075), (-0.2, 0.46, 0.045), (0.2, 0.28, 0.065), (0.66, 0.38, 0.045), (1.05, 0.26, 0.055), (1.52, 0.24, 0.04), (2.0, 0.22, 0.035)):  # constellation sits on the surface
        o, d = V(0, y, 0.1), norm(V(1, 0, z*0.9)); lo, hi = 0.0, 1.4
        for _ in range(24): md = (lo+hi)/2; lo, hi = (md, hi) if s.field((o+d*md)[None])[0] < 0 else (lo, md)
        p = o+d*lo; b = ball((0, 0, 0), (r, r, r*0.3), '#d6fbff', None, 8, 5, layer='glow'); q = Vector((0, 0, 1)).rotation_difference(Vector(s.grad(p[None])[0])); b.V = b.V @ np.array(q.to_matrix()).T+p; b.W = [BW(p)]*len(b.V); m.both(b)
    G = lambda n, k, a, ph, **kw: [dict(chain=[f'Fin{n}{i+1}{x}' for i in range(k)], axis=(0, g, 0), amp=a, phase=ph, **kw) for x, g in (('L', -1), ('R', 1))]
    S = dict(spine=[('Chest', 0.5), ('Root', 0.0), ('Hip', 0.8), ('Tail1', 1.2), ('Tail2', 1.5), ('Tail3', 1.9)], amp=9, wave=0.8, beat=1.5, axis='v', tail=['Tail1', 'Tail2', 'Tail3'], jaw='Jaw', face=F_, legs=[dict(chain=['Arm'+x, 'Paw'+x], phase=p, amp=20) for x, p in (('L', 0), ('R', 0.5))]+[dict(chain=['Leg'+x, 'Foot'+x], phase=p, amp=18, front=False) for x, p in (('L', 0.55), ('R', 0.05))],
        fins=G('A', 3, 17, 0, bias=3)+G('B', 3, 17, -0.17, bias=2)+G('C', 2, 17, -0.34), ears=[dict(chain=['Ear1L', 'Ear2L'], side=-1), dict(chain=['Ear1R', 'Ear2R'], side=1)])
    def sig(P, t, u, ear, blink):  # the shake: head first, wet ears keep going after it stops, a small sneeze to finish
        sh = bump(t, 0.35, 1.25, 0.2)*math.sin(TAU*3.4*t); P.z('Head', 20*sh); P.z('Neck', 9*sh); P.y('Head', 12*sh); P.x('Neck', 9*bump(t, 0.1, 1.4, 0.2)-9*bump(t, 1.5, 2.6, 0.3))
        for b, g in (('Ear1L', 1), ('Ear2L', 1), ('Ear1R', -1), ('Ear2R', -1)): d = 0.1 if '2' in b else 0.04; k = bump(t-d, 0.35, 1.3, 0.2)*math.sin(TAU*3.4*(t-d-0.06))+1.1*flop(t-1.28-d, 2.7, 3.2); P.y(b, 26*k*(1.3 if '2' in b else 1)); P.x(b, 18*bump(t-d, 0.2, 1.5, 0.3))
        F_.lids(P, max(bump(t, 0.25, 1.35, 0.15), bump(t, 2.2, 2.45, 0.5))); F_.smile(P, bump(t, 1.4, 2.9, 0.2)); F_.cheeks(P, 0.7*bump(t, 0.3, 1.3))
    S['signature'] = (3.0, sig)
    def act(P, t, K, ear, F):  # meets the player's eyes, tries to hold it in, sneezes a star, folds its ears, reaches for the lure again
        me, fa, re, dn = K['meet'], K['fall'], K['rest'], K['done']; hush = bump(t, me+0.04, me+0.2, 0.4); sn = lin(t, (me+0.17, 0), (me+0.215, 1), (me+0.3, 0.35), (me+0.45, 0)); P.y('Head', 9*bump(t, me-0.06, fa+0.05, 0.3)); P.x('Neck', -9*hush+15*sn); P.x('Head', -12*hush+17*sn); P.x('Jaw', 9*hush+17*sn)
        F.lids(P, -0.45*bump(t, me-0.14, me+0.1, 0.35)+0.55*hush+1.05*bump(t, me+0.13, me+0.34, 0.3)+0.7*bump(t, fa+0.12, re-0.12, 0.35)+bump(t, re+0.62, re+0.84, 0.5)); F.cheeks(P, 1.0*hush+0.3*sn); F.brows(P, 0.09*bump(t, me-0.12, me+0.12)-0.05*sn+0.04*ease(t, re, dn), tilt=9*bump(t, me+0.25, re, 0.3))
        fold = ease(t, me+0.16, me+0.3)-0.55*ease(t, re+0.1, re+0.42)-0.45*ease(t, dn, dn+0.5); ear(P, lambda d: 46*fold*(1 if d < 0.13 else 1.15), 16*fold)  # ears stay back through the landing, one at a time they come up again
        r = ease(t, re+0.12, re+0.4)-0.6*ease(t, dn+0.35, dn+0.8); pat = bump(t, re+0.34, dn+0.7, 0.2)*math.sin(TAU*2.3*(t-re)); P.x('ArmR', -44*r+9*pat); P.x('PawR', -26*r+22*pat); P.y('Head', -13*r); P.z('Neck', -5*r); P.x('Neck', 7*r); P.y('Ear1L', 10*r); F.smile(P, 0.9*r); [P.z(b, 12*r*math.sin(TAU*1.5*t-i*0.9)) for i, b in enumerate(('Tail1', 'Tail2', 'Tail3'))]
    def soft(P, t, u, F, ear): k = bump(u, 0.55, 0.92, 0.25); P.x('ArmR', -30*k+8*k*math.sin(TAU*2*t)); P.x('PawR', -30*k); P.z('Head', -6*k)
    S['act'] = act; S['mood'] = dict(cradle=soft); author(m, S)
    m.face_ = F_; m.view = [((0, -2.4, 1.3), 1.45, 32, 6), ((0, -2.4, 1.3), 1.45, 0, 4)]; return m
ALL['MoonFox'] = lambda: moonfox()

def whiskers(m, at, dirs, r=0.013, col='#fff7ea', W='Head'):
    for d in dirs: a = V(at); d = V(d); b = loft([a, a+d*0.55+V(0, 0.02, 0.03), a+d], [r, r*0.8, r*0.25], col, W, 5, 6); b.uvscale = 0.4; m.both(b)
def ribline(p, a, b, r):  # painted stroke helper: distance of points to a segment
    a, b = V(a), V(b); t = np.clip(((p-a)@(b-a))/max((b-a)@(b-a), 1e-9), 0, 1); return smv((r-np.linalg.norm(p-a-t[:, None]*(b-a), axis=1))/(r*0.5)+0.3)
# ---- River Otter: mischievous. Rounded shoulders, one long taper, webbed paws and the pebble it would rather trade than give away ----
def otter():
    m = Hero('RiverOtter', 1024); DARK, FUR, WARM, GOLDEN, CREAM, SHADE = '#4a2a20', '#8a4f31', '#bd7a48', '#dda066', '#fff0d8', '#e2bf9c'
    B = m.bone; B('Root', None, (0, 0, 0)); B('Chest', 'Root', (0, -0.55, 0.04)); B('Neck', 'Chest', (0, -1.05, 0.26)); B('Head', 'Neck', (0, -1.36, 0.52)); B('Jaw', 'Head', (0, -1.74, 0.46)); B('Hip', 'Root', (0, 0.55, 0)); B('Tail1', 'Hip', (0, 1.1, -0.02)); B('Tail2', 'Tail1', (0, 1.6, -0.03)); B('Tail3', 'Tail2', (0, 2.08, -0.01))
    for n, p in (('BrowL', (0.3, -2.02, 1.03)), ('CheekL', (0.4, -1.86, 0.6)), ('LipL', (0.2, -2.14, 0.5))): m.pairs([n], 'Head', [p])
    m.pairs(['ArmL', 'PawL', 'HandL'], 'Chest', [(0.4, -0.72, -0.12), (0.54, -0.98, -0.44), (0.4, -1.3, -0.56)]); m.pairs(['LegL', 'FootL', 'ToeL'], 'Hip', [(0.4, 0.62, -0.14), (0.56, 0.92, -0.4), (0.58, 1.22, -0.46)]); m.pairs(['EarL'], 'Head', [(0.52, -1.48, 0.98)])
    front = m.chain(['Root', 'Chest', 'Neck'], (0, -1.4, 0.52), 0.6); back = m.chain(['Root', 'Hip', 'Tail1', 'Tail2', 'Tail3'], (0, 2.62, 0), 0.6); BW = lambda p: front(p) if p[1] < 0 else back(p); face = lambda b, k: {'Head': 1-k, b: k}
    eye_at, er = V(0.34, -1.95, 0.83), 0.2; mouth = lambda op, r, W=None: tube([(0, -1.72, 0.47), (0, -2.0, 0.44), (0, -2.2, 0.48)], [0.24*r, 0.2*r, 0.09*r], W, 0.03, op, squash=(1, 1, 0.42)); cavity = mouth('-', 1.12)
    def paint(P, N):
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; st = strands(P, (0, 0.9, -0.35), 12, 1.8); n1 = fbm(P*2.6, 4)
        top = lerp(lerp(rgb(GOLDEN), rgb(WARM), smv((z+0.12)/0.3+0.25*st)), rgb(FUR), smv((z-0.16)/0.34+0.3*st)); line = -0.13+0.04*y+0.06*np.sin(y*3.1)+0.07*st+0.42*smv((-0.8-y)/0.45); body = lerp(lerp(rgb(SHADE), rgb(CREAM), smv((z+0.6)/0.5+0.3*st)), top, smv((z-line)/0.08+0.5))
        body = lerp(body, rgb(DARK), 0.9*smv((y-1.35+0.25*st)/0.9)); body = lerp(body, rgb(DARK), smv((-0.38-z+0.1*st)/0.18)*smv((x-0.27)/0.05)*(np.abs(y+0.2) > 0.5))
        ln = 0.7+0.1*smv((x-0.25)/0.3)+0.04*st+0.05*smv((y+1.9)/0.3); up = smv((z-ln)/0.05+0.5)*(1-smv((-2.12-y)/0.06)*smv((0.74-z)/0.04)); h = lerp(rgb(CREAM), lerp(lerp(rgb(WARM), rgb(GOLDEN), smv(0.2+0.5*st+(0.92-z)*1.6)), rgb(FUR), smv((z-0.94)/0.24+0.3*st)), up)
        spec = np.hypot((x-0.34)*0.9, z-0.86); h = lerp(h, rgb(DARK), 0.75*smv((0.3-spec)/0.08)*(y < -1.62)*(z > 0.66)); h = lerp(h, rgb(GOLDEN), 0.8*smv((0.075-np.hypot(x-0.27, (z-1.1)*1.6))/0.04)*(y < -1.8))  # pale brow spots
        h = lerp(h, rgb('#ffab93'), 0.5*smv((0.17-np.hypot(x-0.46, z-0.56))/0.14)*(y < -1.7)); H = smv((-1.18-y)/0.16+0.35*st)*smv((z-0.2-0.1*st)/0.18); C = lerp(body, h, H)
        for i, (a, b) in enumerate(((-2.2, 0.56), (-2.12, 0.6), (-2.16, 0.52))): C = lerp(C, rgb(FUR), 0.7*smv((0.02-np.hypot(np.hypot(y-a, z-b), x-0.2-0.035*i))/0.01))  # whisker roots
        ml = np.abs(z-(0.5+0.09*smv((x-0.12)/0.13))); C = lerp(C, rgb('#3a1c1c'), 0.9*smv((0.014-ml)/0.01+0.3)*(y < -1.92)*(x < 0.27)); phil = smv((0.011-x)/0.007+0.3)*(y < -2.28)*(z > 0.5)*(z < 0.66); C = lerp(C, rgb('#3a1c1c'), 0.85*phil)
        cav = smv((0.025-cavity.f(np.stack([x, y, z], 1)))/0.025)*(z < 0.52); C = lerp(C, rgb('#6e2636'), cav); return C*(1+0.09*st+0.04*n1)[:, None]
    def height(P, N): return strands(P, (0, 0.9, -0.35), 11, 1.7)*0.022*np.clip((np.linalg.norm(P-V(0, -2.2, 0.6), axis=1)-0.25)/0.5, 0.15, 1)
    s = Sculpt(0.032, 8200, lambda P: smv((-1.25-P[:, 1])/0.3)*0.85, paint, height, 0.6)
    s.add(tube([(0, -1.2, 0.24), (0, -0.75, 0.05), (0, -0.1, 0.0), (0, 0.55, -0.02), (0, 1.1, -0.03), (0, 1.75, -0.03), (0, 2.5, 0.02)], [0.46, 0.55, 0.56, 0.53, 0.33, 0.21, 0.07], BW, 0.2, squash=(1.04, 1, 0.9)), tube([(0, -1.5, 0.62), (0, -1.15, 0.34), (0, -0.8, 0.06)], [0.45, 0.45, 0.5], BW, 0.18), ell((0.33, -0.72, -0.02), (0.27, 0.34, 0.33), W='Chest', k=0.16), ell((0.3, 0.6, -0.08), (0.28, 0.42, 0.34), W='Hip', k=0.16))
    s.add(ell((0, -1.6, 0.76), (0.63, 0.58, 0.46), W='Head', k=0.16), ell((0.36, -1.76, 0.6), (0.31, 0.33, 0.26), W=face('CheekL', 0.6), k=0.12), tube([(0, -1.8, 0.8), (0, -2.05, 0.7), (0, -2.24, 0.64)], [0.24, 0.18, 0.13], 'Head', 0.1), ell((0.135, -2.13, 0.57), (0.175, 0.17, 0.125), W=face('LipL', 0.5), k=0.05), ell((0, -1.98, 0.38), (0.2, 0.2, 0.09), W='Jaw', k=0.03), ell((0.33, -1.96, 1.03), (0.15, 0.1, 0.05), (0.3, 0.12, 0.25), face('BrowL', 0.75), 0.09))
    s.add(tube([(0.4, -0.72, -0.14), (0.55, -0.97, -0.43), (0.42, -1.26, -0.55)], [0.2, 0.15, 0.13], m.chain(['ArmL', 'PawL', 'HandL'], (0.34, -1.5, -0.56), 0.5), 0.1), ell((0.36, -1.38, -0.56), (0.13, 0.17, 0.1), (0, 0, 0.25), 'HandL', 0.06)); s.add(*[ell((0.32+q, -1.53+abs(q)*0.4, -0.55), (0.045, 0.085, 0.05), (0, 0, 0.2), 'HandL', 0.02) for q in (-0.12, -0.04, 0.04, 0.12)])
    s.add(tube([(0.4, 0.66, -0.16), (0.56, 0.92, -0.4), (0.58, 1.2, -0.46)], [0.24, 0.15, 0.12], m.chain(['LegL', 'FootL', 'ToeL'], (0.6, 1.6, -0.5), 0.5), 0.1), ell((0.6, 1.38, -0.48), (0.16, 0.24, 0.06), (0, 0, -0.1), 'ToeL', 0.05)); s.add(*[ell((0.6+q, 1.6-abs(q)*0.3, -0.49), (0.045, 0.1, 0.045), (0, 0, -q*1.6), 'ToeL', 0.03) for q in (-0.15, -0.05, 0.05, 0.15)])
    locks(s, [((0.44, -1.62, 0.66), (0.76, -1.4, 0.62), 0.14, (0.03, -0.03, -0.03)), ((0.42, -1.66, 0.54), (0.68, -1.46, 0.4), 0.13, (0.03, -0.03, -0.03))], face('CheekL', 0.4), 0.07); locks(s, [((0.0, -1.7, 1.12), (0.02, -1.42, 1.4), 0.09, (0, -0.04, 0.03)), ((0.08, -1.66, 1.12), (0.2, -1.4, 1.32), 0.08, (0.01, -0.03, 0.04))], 'Head', 0.05); locks(s, [((0.0, -1.3, 0.1), (0.0, -1.26, -0.42), 0.18, (0, -0.12, 0)), ((0.2, -1.2, 0.08), (0.24, -1.12, -0.32), 0.16, (0.03, -0.1, 0))], 'Chest', 0.08)
    s.add(ell(eye_at, er, k=0.035, op='-'), cavity); m.sculpt(s)
    jw = Sculpt(0.024, 420, None, lambda P, N: lerp(rgb(CREAM), rgb('#ee7f92'), smv((N[:, 2]-0.45)/0.2)), None, 0.5); jw.add(mouth('+', 0.94, 'Jaw')); m.sculpt(jw)
    cup = ell((0.6, -1.6, 1.04), (0.1, 0.09, 0.1), k=0.03, op='-'); ea = OneSided(0.026, 420, None, lambda P, N: lerp(lerp(rgb(FUR), rgb(DARK), smv((P[:, 2]-1.08)/0.12)), rgb('#d98a78'), smv((0.03-cup.f(P))/0.03)), None, 0.7); ea.add(ell((0.58, -1.5, 1.04), (0.17, 0.09, 0.16), (0, 0.35, 0.35), 'EarL', 0.05), cup); m.sculpt(ea, both=True)
    e = hero_eye(m, eye_at, er, V(0.42, -1, 0.03), '#a8642f', '#3a1a10', rgb(DARK)*1.12, '#24110d', open_=(46, 38), pr=0.56, ir=0.98, tilt=3); F_ = Face(m, e['side'], e['close'])
    nz = Sculpt(0.02, 420, None, lambda P, N: np.tile(rgb('#2b1719'), (len(P), 1))+0.25*smv((N[:, 2]-0.5)/0.4)[:, None], None, 0.18); nz.add(ell((0, -2.32, 0.7), (0.125, 0.07, 0.07), W='Head', k=0.03), ell((0.07, -2.33, 0.665), (0.055, 0.05, 0.045), W='Head', k=0.03), ell((0.062, -2.4, 0.675), (0.022, 0.03, 0.018), k=0.012, op='-')); m.sculpt(nz)
    tooth = ball((0.034, -2.175, 0.455), (0.03, 0.018, 0.045), '#fffdf4', 'Head', 8, 6); tooth.rough = 0.25; m.both(tooth); m.add(blade([(0, -1.85, 0.44), (0, -2.0, 0.445), (0, -2.12, 0.46)], [0.08, 0.08, 0.04], (0, 0, 1), '#f47f94', 'Jaw', 0.02, 6, 4)); whiskers(m, (0.22, -2.2, 0.56), [(0.42, 0.05, 0.02), (0.4, 0.1, 0.12), (0.38, 0.1, -0.09), (0.3, 0.02, 0.17)])
    for q in (-0.1, 0.0, 0.1): m.both(blade([(0.6+q, 1.36, -0.49), (0.6+q*1.1, 1.6, -0.5)], [0.05, 0.075], (0, 0, 1), '#b47d66', 'ToeL', 0.018, 3, 3))  # webbing
    pb = rock((0.3, 0.27, 0.2), '#8fc0d2', 3, 3, 0.05, (0.0, -1.52, -0.46), W=lambda p: {'HandR': 1.0}); pb.tex = lambda P, N: lerp(lerp(rgb('#5f97b4'), rgb('#a9dbe6'), smv(0.5+fbm(P*4, 2))), rgb('#f3fbff'), smv((0.025-np.abs((P[:, 2]+0.5)-0.35*(P[:, 1]+1.5)-0.03*np.sin(P[:, 0]*14)))/0.015)); pb.rough = 0.22; m.add(pb)
    ld = lambda c, ph, a, **k: dict(chain=c, phase=ph, amp=a, **k)
    S = dict(spine=[('Chest', 0.5), ('Hip', 0.9), ('Tail1', 1.3), ('Tail2', 1.6), ('Tail3', 1.9)], amp=8, wave=0.9, beat=0.95, axis='v', tail=['Tail1', 'Tail2', 'Tail3'], jaw='Jaw', face=F_, legs=[ld(['ArmL', 'PawL', 'HandL'], 0, 14), ld(['ArmR', 'PawR', 'HandR'], 0.08, 14), ld(['LegL', 'FootL', 'ToeL'], 0.5, 30, front=False), ld(['LegR', 'FootR', 'ToeR'], 0, 30, front=False)], ears=[dict(chain=['EarL'], side=-1), dict(chain=['EarR'], side=1)])
    def sig(P, t, u, ear, blink):  # on its back, juggling the pebble; a wink when it lands
        k = bump(t, 0.1, 3.7, 0.16); w = math.sin(TAU*1.5*t); P.x('Root', -34*k); P.x('Chest', 14*k); P.x('Neck', 22*k); P.x('Head', 14*k)
        for x, g in (('L', 1), ('R', -1)): P.x('Arm'+x, -26*k+10*w*g*k); P.x('Paw'+x, (-16+12*w*g)*k); P.z('Arm'+x, -9*g*k); P.x('Leg'+x, 14*w*g*k)
        P.y('Head', 10*math.sin(TAU*0.75*t)*k); P.x('Tail1', 14*k); P.x('Tail2', 12*k); F_.lids(P, bump(t, 1.0, 1.2, 0.5)+bump(t, 2.5, 3.0, 0.3), bump(t, 1.0, 1.2, 0.5)); F_.cheeks(P, 1.5*bump(t, 2.3, 3.2, 0.25)); F_.smile(P, k)
    S['signature'] = (3.8, sig)
    def act(P, t, K, ear, F):  # rolls once in the air; lands, puffs its cheeks, thinks, then holds the pebble out and reaches for the lure
        me, fa, re, dn = K['meet'], K['fall'], K['rest'], K['done']; P.y('Root', 360*ease(t, K['breach']-0.06, me+0.02)); F.lids(P, -0.4*bump(t, me-0.12, fa, 0.3)+0.8*bump(t, fa, fa+0.16, 0.4)+bump(t, re+0.12, re+0.26, 0.5)+0.45*bump(t, re+0.3, dn+0.4, 0.2)); F.brows(P, 0.05*bump(t, me-0.1, me+0.2)-0.015*ease(t, re, re+0.2), one=0.075*bump(t, re+0.22, dn+0.9, 0.15)); F.cheeks(P, 1.8*bump(t, re-0.02, re+0.34, 0.35)); F.smile(P, 1.3*ease(t, re+0.24, re+0.42))
        o = ease(t, re+0.2, re+0.44)-0.7*ease(t, dn+0.75, dn+1.1); g = math.sin(TAU*2.6*(t-re))*bump(t, re+0.4, dn+0.9, 0.2); P.x('ArmR', -40*o+5*g); P.x('PawR', -22*o); P.z('ArmR', 10*o); P.x('ArmL', -48*o-12*g); P.x('PawL', -34*o-20*g); P.z('ArmL', -14*o); P.y('Head', 12*o); P.z('Head', -7*o); P.x('Neck', -6*o); [P.z(b, 14*o*math.sin(TAU*1.6*t-i*0.8)) for i, b in enumerate(('Tail1', 'Tail2', 'Tail3'))]
    def soft(P, t, u, F, ear): k = bump(u, 0.45, 0.95, 0.2); P.x('ArmL', -34*k+9*k*math.sin(TAU*2.2*t)); P.x('PawL', -26*k); P.x('ArmR', -22*k); P.y('Head', 9*k); F.cheeks(P, 1.4*bump(u, 0.1, 0.22, 0.4))
    def ex(P, name, t, u):
        if name == 'cruise': P.y('Root', 14*math.sin(TAU*u)); P.z('Tail2', 10*math.sin(TAU*u-1))
        if name == 'struggle': P.y('Root', 180*bump(u, 0.15, 0.85, 0.4))  # rolls on its back while the line pulls
        if name == 'lagoon': P.y('Root', 160*bump(u, 0.58, 0.96, 0.25)); P.x('Head', -10*bump(u, 0.6, 0.94))
    S['act'] = act; S['mood'] = dict(cradle=soft); S['extra'] = ex; author(m, S); m.view = [((0, -1.8, 0.75), 0.95, 34, 6), ((0, -1.8, 0.75), 0.95, 0, 4)]; return m
ALL['RiverOtter'] = otter

# ---- Lantern Ray: shy. A folded paper kite with a warm belly and a lantern it can hide behind -------------------------------------------
def lantern_ray():
    m = Hero('LanternRay', 1024); INK, TEAL, SEA, MINT, CREAM, GOLD, EMBER = '#17475a', '#2a7f90', '#54bdb4', '#a9efd8', '#fff3cf', '#ffcf5a', '#ff9d4d'
    B = m.bone; B('Root', None, (0, 0, 0)); B('Neck', 'Root', (0, -0.55, 0.05)); B('Head', 'Neck', (0, -0.85, 0.12)); B('Tail1', 'Root', (0, 1.2, 0.06)); B('Tail2', 'Tail1', (0, 1.8, 0.14)); B('Tail3', 'Tail2', (0, 2.35, 0.34)); B('Lantern', 'Tail3', (0, 2.92, 0.78)); wn = ['Wing1L', 'Wing2L', 'Wing3L', 'Wing4L']; m.pairs(wn, 'Root', [(0.62, -0.05, 0.02), (1.25, 0.0, 0.04), (1.95, 0.12, 0.1), (2.6, 0.32, 0.24)])
    for n, p in (('BrowL', (0.5, -1.25, 0.72)), ('CheekL', (0.52, -1.3, 0.26)), ('LipL', (0.22, -1.62, 0.14))): m.pairs([n], 'Head', [p])
    WC = m.chain(['Root', *wn], (3.3, 0.6, 0), 0.6); wing = lambda p: WC(V(abs(p[0]), 0.35*p[1], 0)); L = 3.35
    lead = lambda a: -1.42+0.18*a+1.72*a**1.7-0.16*math.sin(a*math.pi)**2; trail = lambda a: 1.28-0.62*a**0.75+0.13*math.sin(a*15)*(1-a)*(a > 0.12)
    curl = lambda a: 0.16*a*a+0.5*smv((a-0.66)/0.34)**1.3  # folded tips
    def paint(P, N):
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; a = x/L; up = smv(N[:, 2]*2.2+0.5); ld = np.array([lead(min(1, q)) for q in a]); tr = np.array([trail(min(1, q)) for q in a]); v = np.clip((y-ld)/np.maximum(tr-ld, 1e-3), 0, 1); n = fbm(P*1.8, 3)
        top = lerp(rgb(INK), rgb(TEAL), smv(0.35+0.9*a+0.3*n)); top = lerp(top, rgb(SEA), smv((v-0.35)*1.4+0.25*n)*smv(a*2)); vein = np.abs(np.sin((a*9.5-1.5*v)*math.pi*0.5))**26+0.6*np.abs(np.sin((a*19-3*v+0.4)*math.pi*0.5))**40; top = lerp(top, rgb(MINT), np.clip(vein, 0, 1)*0.55*smv((a-0.12)/0.1)*smv(v*5)); 
        for (cx, cy, r) in ((0.95, -0.12, 0.2), (1.55, 0.05, 0.15), (2.08, 0.22, 0.11)): d = np.hypot(x-cx, (y-cy)*1.15); top = lerp(top, rgb(MINT), smv((r-d)/0.03+0.4)); top = lerp(top, rgb(GOLD), smv((r*0.62-d)/0.03+0.4)); top = lerp(top, rgb(INK), smv((r*0.3-d)/0.03+0.4))
        und = lerp(rgb('#ffd98f'), rgb(CREAM), smv(0.2+a*1.5+0.3*n)); und = lerp(und, rgb(EMBER), 0.45*np.clip(vein, 0, 1)*smv((a-0.1)/0.1)); C = lerp(und, top, up); rim = np.maximum.reduce([1-smv(v/0.035), smv((v-0.955)/0.03), smv((a-0.965)/0.02)]); C = lerp(C, rgb(GOLD), rim*smv((a-0.16)/0.06))
        hd = smv((-0.55-y)/0.25)*smv((0.95-x)/0.2); C = lerp(C, lerp(rgb(CREAM), lerp(rgb(TEAL), rgb(INK), smv((z-0.45)/0.3+0.3*n)), smv((z-0.2-0.1*smv((x-0.2)/0.4))/0.07+0.5)), hd); lobe = smv((-1.44-y)/0.14)*(x > 0.36)*(z < 0.24); C = lerp(C, lerp(rgb(TEAL), rgb(GOLD), smv((-1.66-y)/0.16)), lobe); C = lerp(C, rgb('#ff9f8e'), 0.5*smv((0.14-np.hypot(x-0.56, z-0.24))/0.12)*(y < -1.0)*(1-lobe)); ml = np.abs(z-(0.1+0.1*smv((x-0.12)/0.2))); C = lerp(C, rgb('#24505c'), 0.9*smv((0.016-ml)/0.01+0.3)*(y < -1.3)*(x < 0.3)); fre = np.sin(P[:, 0]*13)*np.sin(P[:, 1]*13+2); C = lerp(C, rgb(MINT), 0.7*smv((fre-0.86)/0.06)*up*hd*(z > 0.5)); return C
    s = Sculpt(0.034, 4600, lambda P: smv((-0.8-P[:, 1])/0.3)*0.7, paint, lambda P, N: fbm(P*5, 2)*0.012, 0.42)
    s.add(tube([(0, -1.05, 0.2), (0, -0.4, 0.2), (0, 0.4, 0.12), (0, 1.15, 0.07)], [0.5, 0.56, 0.4, 0.14], 'Root', 0.2, squash=(1.25, 1, 0.75)), ell((0, -1.08, 0.36), (0.72, 0.56, 0.42), W='Head', k=0.16), ell((0.48, -1.18, 0.2), (0.3, 0.3, 0.2), W={'Head': 0.4, 'CheekL': 0.6}, k=0.1), tube([(0, -1.2, 0.24), (0, -1.5, 0.16)], [0.32, 0.18], 'Head', 0.12), ell((0.17, -1.52, 0.13), (0.15, 0.12, 0.075), W={'Head': 0.5, 'LipL': 0.5}, k=0.05), ell((0.49, -1.22, 0.66), (0.2, 0.16, 0.06), (0.35, 0.12, 0.45), {'Head': 0.25, 'BrowL': 0.75}, 0.1))
    s.add(tube([(0.66, -1.12, 0.14), (0.78, -1.5, 0.12), (0.62, -1.84, 0.1), (0.42, -1.86, 0.16)], [0.15, 0.13, 0.08, 0.02], 'Head', 0.12, squash=(1, 1, 0.55)), tube([(0, 1.1, 0.07), (0, 1.75, 0.13), (0, 2.35, 0.34), (0, 2.8, 0.66), (0, 2.96, 1.0)], [0.17, 0.12, 0.09, 0.07, 0.055], m.chain(['Tail1', 'Tail2', 'Tail3', 'Lantern'], (0, 3.0, 1.0), 0.6), 0.12))
    eye_at, er = V(0.47, -1.35, 0.46), 0.235; s.add(ell(eye_at, er, k=0.04, op='-')); m.sculpt(s)
    cols, rows = 30, 19; VV, F = [], []
    for sgn in (1, -1):
        b = len(VV)
        for i in range(cols):
            a = (0.03+0.97*i/(cols-1)); ld, tr = lead(a), trail(a)
            if a > 0.99: tr = ld+0.03
            for j in range(rows): v = j/(rows-1); e = max(0, 1-(2*v-1)**2)**0.55; h = (0.3 if sgn > 0 else 0.17)*e*math.exp(-(a*2.4)**2)+0.05*e*(1-0.7*a); VV.append((a*L*(1-0.1*curl(a)), ld+(tr-ld)*v, 0.06+sgn*h+curl(a)+0.03*math.sin(a*15)*v*a))
        for i in range(cols-1):
            for j in range(rows-1): q = (b+i*rows+j, b+(i+1)*rows+j, b+(i+1)*rows+j+1, b+i*rows+j+1); F.append(q if sgn > 0 else q[::-1])
    n = cols*rows
    for i in range(cols-1):
        for j in (0, rows-1): q = (i*rows+j, n+i*rows+j, n+(i+1)*rows+j, (i+1)*rows+j); F.append(q if j else q[::-1])
    VV = np.array(VV); w = Part(VV, F, np.ones((len(VV), 3)), [wing(p) for p in VV]); w.tex = paint; w.rough = 0.38; w.fix = True; m.both(w)
    e = hero_eye(m, eye_at, er, V(0.5, -1, 0.05), '#ffd873', '#c2571f', rgb(INK)*1.15, '#0c2733', open_=(44, 36), pr=0.52, ir=0.98, tilt=-3); F_ = Face(m, e['side'], e['close'])
    # paper lantern: glowing core, ribs, caps, a tassel
    at = V(0, 2.98, 1.38); m.add(ball(at, (0.27, 0.27, 0.32), '#ffe9a0', 'Lantern', 16, 12, layer='glow'))
    for i in range(8): a = TAU*i/8; d = V(math.cos(a), math.sin(a), 0); m.add(loft([at+V(0, 0, -0.36), at+d*0.24+V(0, 0, -0.2), at+d*0.315, at+d*0.24+V(0, 0, 0.2), at+V(0, 0, 0.36)], [0.022]*5, '#b5462c', 'Lantern', 5, 12))
    for z, a, b_ in ((-0.37, 0.12, 0.17), (0.3, 0.17, 0.09)): m.add(cyl(a, b_, 0.09, '#8f3524', at+V(0, 0, z), W='Lantern', seg=12))
    for i in range(5): m.add(ball((0, 0.05+i*0.26, -0.2+0.03*i), (0.05-0.005*i, 0.05-0.005*i, 0.02), '#fff0b0', 'Root', 8, 5, layer='glow'))
    for x_, y_, r in ((0.55, 0.1, 0.05), (0.95, 0.16, 0.045), (1.4, 0.26, 0.04), (1.85, 0.38, 0.032)): p = ball((x_, y_, -0.02+curl(x_/L)), (r, r, 0.03), '#fff0b0', None, 8, 5, layer='glow'); p.W = [wing(q) for q in p.V]; m.both(p)
    fn = [dict(chain=[f'Wing{i+1}{s_}' for i in range(4)], axis=(0, g, 0), amp=13, phase=0, lag=0.75, flare=-1) for s_, g in (('L', -1), ('R', 1))]
    def ex(P, name, t, u):
        w_ = {'idle': 2, 'cruise': 1, 'struggle': 3, 'lagoon': 2}.get(name)
        if w_:
            P.mv('Root', (0, 0, 0.14*math.sin(TAU*u*w_+2.2))); [P.z(b, 7*math.sin(TAU*u*w_-i*0.7)) for i, b in enumerate(('Tail1', 'Tail2', 'Tail3'))]; P.x('Lantern', 8*math.sin(TAU*u*w_-2.4))
            for s_ in 'LR': [P.x(f'Wing{i+1}{s_}', 6*math.sin(TAU*u*w_-i*0.5+0.9)) for i in range(4)]  # the wave also rolls front to back
        if name == 'turn': P.y('Root', -20*math.sin(math.pi*u))
    def hide(P, k, lift):  # right wing folds over the face; lift lowers it a little to peek
        for i, d in enumerate((-46, -40, -34, -26)): P.y(f'Wing{i+1}R', -d*k*(1-0.42*lift))
        P.z('Wing1R', 30*k); P.x('Wing1R', 14*k); P.x('Head', 8*k*(1-lift)); P.y('Head', -10*k*lift)
    def sig(P, t, u, ear, blink):
        k = bump(t, 0.2, 3.2, 0.22); pk = bump(t, 1.2, 2.6, 0.25); hide(P, k, pk); F_.lids(P, 0.35*k-0.6*pk*k+bump(t, 1.0, 1.25, 0.5)+bump(t, 2.0, 2.2, 0.5)); [P.x(b, 40*k) for b in ('Tail1', 'Tail2', 'Tail3')]; P.x('Lantern', -50*k); F_.gaze(P, 14*pk*math.sin(TAU*0.9*t), 0)
    S = dict(spine=[], axis='none', amp=6, beat=1.9, face=F_, fins=fn, tail=['Tail1', 'Tail2', 'Tail3'], signature=(3.4, sig), extra=ex)
    def act(P, t, K, ear, F):
        me, fa, re, dn = K['meet'], K['fall'], K['rest'], K['done']; k = ease(t, fa+0.1, re-0.02)-ease(t, dn+0.55, dn+0.95); pk = ease(t, re+0.12, re+0.3); hide(P, k, pk); F.lids(P, -0.5*bump(t, me-0.1, fa, 0.3)+0.55*k*(1-pk)-0.3*pk*k+bump(t, re+0.42, re+0.58, 0.5)); F.brows(P, 0.05*k, tilt=10*k); F.smile(P, 0.9*ease(t, re+0.4, dn)); [P.x(b, 26*k) for b in ('Tail1', 'Tail2', 'Tail3')]; F.gaze(P, -10*k*(1-pk), 0)
    def soft(P, t, u, F, ear): k = bump(u, 0.5, 0.9, 0.25); hide(P, 0.8*k, bump(u, 0.6, 0.86, 0.3)); F.brows(P, 0.03, tilt=6)
    S['act'] = act; S['mood'] = dict(cradle=soft); author(m, S); m.view = [((0, -1.0, 0.4), 1.15, 34, 14), ((0, -1.0, 0.4), 1.15, 0, 6)]; return m
ALL['LanternRay'] = lantern_ray

# ---- Eclipse Leviathan: ancient. Two chipped crescent horns that almost close a ring over a broad armoured brow ------------------------------
def leviathan():
    m = Hero('EclipseLeviathan', 1024); m.lodtris = 6000; ABYSS, HIDE, SLATE, VIO, BELLY, BONE, OLD, GOLD = '#0f0d24', '#231f4a', '#3a3a78', '#6a5cb8', '#b9b2e6', '#f0e4c8', '#b79a72', '#ffcf5a'
    H = V(0, -6.9, 2.2); names = ['S1', 'S2', 'S3', 'S4', 'S5', 'S6', 'S7', 'S8']; sp = [(0, -5.6, 1.45), (0, -4.2, 0.55), (0, -2.5, 0.55), (0, -0.7, 1.1), (0, 1.3, 1.05), (0, 3.2, 0.1), (0, 5.1, -0.1), (0, 7.0, 0.5), (0, 9.0, 1.5)]; rr = [1.12, 1.18, 1.4, 1.52, 1.36, 1.1, 0.8, 0.5, 0.07]
    B = m.bone; B('Root', None, (0, 0, 0.9)); B('S3', 'Root', (0, -1.0, 1.0)); B('S2', 'S3', (0, -3.0, 0.5)); B('Neck', 'S2', (0, -4.9, 0.9)); B('Head', 'Neck', (0, -6.0, 1.8)); B('Jaw', 'Head', (0, -6.9, 1.35)); prev = 'Root'
    for n, y, z in (('S4', 1.4, 1.0), ('S5', 3.2, 0.1), ('S6', 4.9, -0.1), ('S7', 6.4, 0.3), ('S8', 7.8, 0.9)): B(n, prev, (0, y, z)); prev = n
    for n, p in (('BrowL', (0.9, -7.75, 3.0)), ('CheekL', (1.1, -7.1, 1.7)), ('LipL', (0.6, -8.7, 1.5))): m.pairs([n], 'Head', [p])
    front = m.chain(['Root', 'S3', 'S2', 'Neck', 'Head'], (0, -6.6, 2), 0.6); back = m.chain(['Root', 'S4', 'S5', 'S6', 'S7', 'S8'], (0, 9.0, 1.5), 0.6); BW = lambda p: front(p) if p[1] < 0 else back(p); face = lambda b, k: {'Head': 1-k, b: k}; CV = catmull(sp, 160); mid = lambda y: np.interp(y, CV[:, 1], CV[:, 2]); RV = catmull([(r,) for r in rr], 160)[:, 0]; rad = lambda y: np.interp(y, CV[:, 1], RV)
    def scales(P, f):  # overlapping plates along the body
        y = P[:, 1]; ang = np.arctan2(np.abs(P[:, 0]), P[:, 2]-mid(y)); u = y*f; k = np.floor(u); v = ang*3.1+0.5*(k % 2); du = u-k; dv = np.abs(v-np.floor(v)-0.5); return np.clip(1-np.hypot((du-0.15)*0.95, dv*1.5), 0, 1), ang
    def bpaint(P, N):
        sc, ang = scales(P, 1.25); y = P[:, 1]; n = fbm(P*0.9, 2, 4); up = 1-smv((ang-1.75+0.12*n)/0.22); c = lerp(rgb(ABYSS), rgb(HIDE), smv(0.35+0.8*n+0.5*sc)); c = lerp(c, rgb(SLATE), smv((sc-0.55)/0.35)*0.7*smv((ang-0.25)/0.7)); c = lerp(c, rgb(VIO), 0.55*smv((sc-0.8)/0.12)*smv((ang-0.7)/0.6)); belly = lerp(rgb(VIO), rgb(BELLY), smv((ang-1.95)/0.5)); seg = np.abs(((y*1.6) % 1)-0.5)*2; belly = belly*(0.62+0.38*smv(seg/0.3))[:, None]; c = lerp(belly, c, up); return lerp(c, rgb('#2f7a80'), 0.35*smv((fbm(P*1.6+9, 7)-0.22)/0.2)*up)  # old algae
    def bheight(P, N): sc, ang = scales(P, 1.25); return 0.11*smv(sc*1.3)*(ang < 1.85)+0.02*fbm(P*3, 5)
    s = Sculpt(0.105, 3500, None, bpaint, bheight, 0.45); s.add(tube(sp, rr, BW, 0.2, squash=(1.08, 1, 0.94), n=46)); m.sculpt(s, uvscale=0.62)
    # head
    eye_at, er = V(1.06, -7.72, 2.42), 0.36; mouth = lambda op, r, W=None: tube([(0.0, -6.7, 1.38), (0, -7.9, 1.3), (0, -9.15, 1.36)], [1.12*r, 0.98*r, 0.62*r], W, 0.05, op, squash=(1, 1, 0.3)); cavity = mouth('-', 1.03)
    def hpaint(P, N):
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; n = fbm(P*1.4, 2, 4); pit = fbm(P*5, 8); c = lerp(rgb(ABYSS), rgb(SLATE), smv(0.35+0.9*n)); low = smv((1.62+0.18*smv((x-0.5)/0.6)-z+0.08*n)/0.12+0.5); c = lerp(c, lerp(rgb(VIO), rgb(BELLY), smv(0.4+n)), low)
        pl = np.min([p.f(np.stack([x, y, z], 1)) for p in plates], 0); arm = smv((0.05-pl)/0.05); bone = lerp(rgb(OLD), rgb(BONE), smv(0.45+0.9*n)); bone = lerp(bone, rgb('#5a4a5c'), 0.6*smv((pit-0.28)/0.15)); c = lerp(c, bone, arm); crack = np.abs(noise(P*2.3, 21)+0.35*noise(P*6, 22)); c = lerp(c, rgb('#4a3550'), arm*smv((0.035-crack)/0.03)*0.9); c = lerp(c, rgb(GOLD), 0.8*smv((0.045-np.abs(np.hypot(x-1.06, z-2.42)-0.52))/0.03)*(y < -7.2)*(1-arm)*(z < 2.5)); cav = smv((0.04-cavity.f(np.stack([x, y, z], 1)))/0.04)*(z < 1.52); c = lerp(c, rgb('#5b2350'), cav); c = lerp(c, rgb('#0b0918'), smv((0.1-np.hypot(x-0.3, (z-1.98)*1.4))/0.04)*(y < -8.9)); return lerp(c, rgb('#2f7a80'), 0.3*smv((fbm(P*1.9+4, 7)-0.25)/0.2)*(1-low)*(1-cav))
    plates = [ell((0, -7.35, 3.05), (0.66, 1.05, 0.24), (0.12, 0, 0), 'Head', 0.05), ell((0, -8.35, 2.62), (0.42, 0.62, 0.17), (0.5, 0, 0), 'Head', 0.04), ell((0.86, -7.72, 2.96), (0.62, 0.62, 0.2), (0.22, 0.42, 0.2), face('BrowL', 0.8), 0.05), ell((0.98, -6.75, 2.95), (0.5, 0.55, 0.24), (0, 0.55, -0.1), 'Head', 0.05), ell((0, -9.02, 2.16), (0.34, 0.34, 0.14), (0.75, 0, 0), 'Head', 0.04)]
    h = Sculpt(0.062, 3000, lambda P: smv((-6.9-P[:, 1])/0.4)*0.6, hpaint, lambda P, N: 0.035*fbm(P*3.2, 5)+0.03*np.clip(noise(P*7, 9), 0, 1), 0.5)
    h.add(tube([(0, -5.0, 1.0), (0, -5.9, 1.72), (0, -6.7, 2.1)], [1.05, 1.12, 1.15], BW, 0.25), ell((0, -7.0, 2.15), (1.42, 1.25, 0.98), W='Head', k=0.25), tube([(0, -7.3, 2.0), (0, -8.3, 1.98), (0, -9.0, 1.84)], [1.0, 0.86, 0.6], 'Head', 0.2, squash=(1.12, 1, 0.72)), ell((1.02, -7.05, 1.72), (0.62, 0.72, 0.5), W=face('CheekL', 0.6), k=0.2), ell((0.45, -8.75, 1.66), (0.42, 0.52, 0.22), W=face('LipL', 0.45), k=0.12), *plates, ell((0.3, -9.42, 1.98), (0.11, 0.16, 0.08), k=0.05, op='-'), ell(eye_at, er*1.02, k=0.06, op='-'), cavity); m.sculpt(h, uvscale=1.25)
    jw = Sculpt(0.055, 700, None, lambda P, N: lerp(lerp(rgb(VIO), rgb(BELLY), smv(0.5+fbm(P*1.4, 2))), rgb('#a24a86'), smv((N[:, 2]-0.5)/0.2)*(np.abs(P[:, 0]) < 0.72)), None, 0.45); jw.add(tube([(0, -6.7, 1.2), (0, -7.9, 1.1), (0, -9.2, 1.2)], [1.02, 0.9, 0.56], 'Jaw', 0.05, squash=(1, 1, 0.3)), ell((0, -9.2, 1.02), (0.4, 0.3, 0.2), W='Jaw', k=0.12)); m.sculpt(jw)
    for y, x, r, up in ((-8.95, 0.42, 0.085, -1), (-8.45, 0.72, 0.075, -1), (-7.9, 0.86, 0.065, -1), (-9.25, 0.2, 0.09, 1), (-8.75, 0.64, 0.1, 1)): m.both(loft([(x, y, 1.42 if up < 0 else 1.2), (x*1.02, y-0.02, 1.42+0.16*up if up < 0 else 1.42), (x*1.02, y-0.02, 1.13 if up < 0 else 1.66)], [r, r*0.8, 0.012], '#f3e8cf', 'Head' if up < 0 else 'Jaw', 8, 5))
    hp = [(0.95, -6.7, 3.0), (1.9, -6.35, 3.55), (2.42, -6.3, 4.6), (2.2, -6.55, 5.7), (1.3, -6.95, 6.45), (0.42, -7.2, 6.6)]; chips = [ell(p, r, k=0.03, op='-') for p, r in (((2.72, -6.2, 4.35), 0.24), ((2.0, -6.6, 6.0), 0.13), ((2.5, -6.55, 5.1), 0.12), ((0.62, -7.2, 6.85), 0.16))]
    def horn(P, N): n = fbm(P*2, 3); d = np.linalg.norm(P-V(0.95, -6.7, 3.0), axis=1); c = lerp(rgb('#4b3a56'), lerp(rgb(OLD), rgb(BONE), smv(0.45+n)), smv((d-0.3)/1.2)); ring = np.abs(((d*3.2) % 1)-0.5)*2; c = c*(0.8+0.2*smv(ring/0.35))[:, None]; f = np.min([q.f(P) for q in chips], 0); return lerp(c, rgb('#8a6c5a'), smv((0.05-f)/0.04))
    hn = OneSided(0.07, 800, None, horn, lambda P, N: 0.04*np.abs(((np.linalg.norm(P-V(0.95, -6.7, 3.0), axis=1)*3.2) % 1)-0.5), 0.4); hn.add(tube(hp, [0.42, 0.42, 0.36, 0.27, 0.16, 0.03], 'Head', 0.05, n=26), *chips); m.sculpt(hn, both=True)
    # three gill plates that open like shutters
    for i, (y, z, r) in enumerate(((-5.95, 1.72, 0.98), (-5.35, 1.4, 0.92), (-4.8, 1.12, 0.84))):
        n = f'Gill{i+1}L'; m.pairs([n], 'Neck', [(0.86, y-0.42, z)]); g = OneSided(0.06, 340, None, lambda P, N, y=y: lerp(lerp(rgb(HIDE), rgb(SLATE), smv(0.4+fbm(P*2, 4))), rgb(BONE), smv((P[:, 1]-(y+0.3))/0.16)), lambda P, N: 0.03*np.abs(np.sin(P[:, 2]*9)), 0.45); g.add(ell((1.06, y, z), (0.17, 0.56, r), (0, 0.05, -0.28), n, 0.05), ell((0.94, y-0.12, z), (0.17, 0.56, r), (0, 0.05, -0.28), k=0.03, op='-')); m.sculpt(g, both=True)
    e = hero_eye(m, eye_at, er, V(0.72, -1, 0.02), '#ffd35c', '#c03a1c', rgb(HIDE), '#0a0819', open_=(34, 34), pr=0.3, ir=0.86, slit=0.42, tilt=12, white='#efe0c0'); F_ = Face(m, e['side'], e['close'])
    # translucent sails: thin membranes in the light layer between dark spines
    fan_names = []
    for i, (y, hgt, W_) in enumerate(((-3.6, 1.9, 'S2'), (-1.4, 2.7, 'S3'), (0.8, 2.6, 'S4'), (2.9, 2.0, 'S5'), (4.9, 1.4, 'S6'), (6.8, 0.9, 'S7'))):
        n = f'Fan{i+1}'; b0 = V(0, y, mid(y)+rad(y)*0.86); m.bone(n, W_, b0); fan_names.append(n); q = 5; tips = []
        for j in range(q): a = math.radians(-8+68*j/(q-1)); l = hgt*(1-0.16*abs(j-1.4)); base = b0+V(0, 0.34*(j-1), -0.05); tip = base+V(0.04*(-1)**j, math.sin(a)*l, math.cos(a)*l); tips.append((base, tip)); m.add(loft([base, (base+tip)/2+V(0, 0.08, 0), tip], [0.075, 0.05, 0.015], SLATE, n, 6, 6))
        VV, F = [], []; C = []
        for j in range(q-1):
            for a_ in range(5):
                for b_ in range(6): u, v = a_/4, b_/5; p0, p1 = tips[j], tips[j+1]; bot, top = p0[0]*(1-u)+p1[0]*u, p0[1]*(1-u)+p1[1]*u; sag = 0.86+0.14*(2*u-1)**2; VV.append(bot+(top-bot)*v*sag); C.append(mix(mix('#2a1f5e', '#6b55b0', sm(v*1.1)), '#f0c25a', 0.75*sm((v-0.86)/0.14)))
            k = len(VV)-30
            for a_ in range(4):
                for b_ in range(5): F.append((k+a_*6+b_, k+(a_+1)*6+b_, k+(a_+1)*6+b_+1, k+a_*6+b_+1))
        VV = np.array(VV); nn = len(VV); VV = np.concatenate([VV+V(0.012, 0, 0), VV-V(0.012, 0, 0)]); F = F+[tuple(z_+nn for z_ in f[::-1]) for f in F]; m.add(Part(VV, F, C+C, [{n: 1.0}]*len(VV), layer='glow', angle=70))
    m.pairs(['Fin1L', 'Fin2L', 'Fin3L'], 'S3', [(1.2, -2.0, 0.3), (2.5, -1.7, 0.2), (3.7, -1.0, -0.1)]); fb = blade([(1.15, -2.0, 0.35), (2.5, -1.9, 0.3), (3.7, -1.1, -0.05), (4.6, 0.7, -0.5)], [0.6, 0.95, 0.75, 0.0], (0.1, 0.1, 1), lambda p, u, v: mix(mix(HIDE, VIO, sm(u*1.3)), BONE, 0.7*sm((abs(v)-0.78)/0.15)*sm(u*3)), m.chain(['Fin1L', 'Fin2L', 'Fin3L'], (4.6, 0.7, -0.5), 0.6), 0.2, 18, 8, 0.05); fb.rough = 0.45; m.both(fb)
    fl = blade([(0, 7.6, 0.8), (0, 8.8, 1.9), (0, 9.4, 3.4)], [0.35, 1.0, 0.0], (1, 0, 0), lambda p, u, v: mix(HIDE, VIO, sm(u*1.2)), 'S8', 0.12, 12, 6); m.add(fl); m.add(blade([(0, 7.9, 0.7), (0, 9.2, 0.5), (0, 10.0, -0.5)], [0.3, 0.7, 0.0], (1, 0, 0), lambda p, u, v: mix(HIDE, VIO, sm(u*1.2)), 'S8', 0.12, 12, 6))
    for y_ in np.arange(-3.9, 6.2, 0.95):  # quiet star marks down the flank
        r = 0.1*(1-0.05*abs(y_)); p = ball((rad(y_)*1.065, y_, mid(y_)-0.05*rad(y_)), (0.04, r, r), '#e7d9ff', None, 8, 5, layer='glow'); p.W = [BW(q) for q in p.V]; m.both(p)
    G = lambda k: [dict(chain=[f'Fin{i+1}{x}' for i in range(3)], axis=(0, g, 0), amp=k, phase=0) for x, g in (('L', -1), ('R', 1))]
    def gills(P, k): [P.z(f'Gill{i+1}{x}', g*(-14*k)*(1-0.12*i)) for i in range(3) for x, g in (('L', 1), ('R', -1))]
    def fans(P, k, w=0): [P.x(n, -(-34*(1-k))+5*math.sin(w-i*0.7)) for i, n in enumerate(fan_names)]
    S = dict(spine=[('S3', 0.5), ('S2', 0.6), ('S4', 0.8), ('S5', 1.0), ('S6', 1.2), ('S7', 1.4), ('S8', 1.6)], amp=9, wave=0.7, beat=3.0, axis='h', slow=1.3, tail=['S6', 'S7', 'S8'], jaw='Jaw', face=F_, fins=G(14))
    def ex(P, name, t, u): w = TAU*u*(2 if name in ('idle', 'lagoon') else 1); gills(P, 0.5+0.5*math.sin(w)); fans(P, 0.75 if name != 'cruise' else 0.45, w)
    def sig(P, t, u, ear, blink):  # turns slowly in a ring round the light, then one long look
        k = bump(t, 0.1, 5.0, 0.3); [P.z(b, 21*k) for b in ('S2', 'S3', 'S4', 'S5', 'S6', 'S7', 'S8')]; P.z('Neck', -16*k); P.x('Head', 8*k); gills(P, 1.2*bump(t, 1.4, 3.4)); fans(P, 0.3+0.7*k, t*3); F_.lids(P, 0.5*k+0.6*bump(t, 3.2, 3.9, 0.4))
    S['signature'] = (5.2, sig); S['extra'] = ex
    def act(P, t, K, ear, F):  # the eye opens a beat before the head rises; plates part and drain; one slow, deliberate blink
        ln, br, me, fa, re, dn = (K[k] for k in ('lift', 'breach', 'meet', 'fall', 'rest', 'done')); op = ease(t, br-0.22, br+0.02); F.lids(P, 1.0*(1-op)-0.25*bump(t, br, me, 0.3)+0.95*bump(t, fa+0.05, re-0.05, 0.4)); up = ease(t, br+0.02, me); P.x('Neck', 16*(1-up)-11*up); P.x('Head', -7*(1-up)+25*up+7*bump(t, fa, re, 0.4)); gills(P, 1.4*bump(t, br+0.1, re, 0.35)+0.3); fans(P, ease(t, br+0.1, me+0.15), t*3); P.x('Jaw', 9*bump(t, br+0.25, me+0.35, 0.3)); F.brows(P, -0.08*(1-op)+0.13*bump(t, br-0.1, me+0.2, 0.3)-0.03*ease(t, re, dn)); F.gaze(P, 7*ease(t, me-0.2, me), 6*ease(t, me-0.2, me)); P.z('Neck', 6*ease(t, me, re))
    def soft(P, t, u, F, ear): gills(P, 0.6+0.5*math.sin(TAU*u*2)); fans(P, 0.9, TAU*u*2); P.x('Neck', -11); P.x('Head', 24); P.z('Neck', 6); F.gaze(P, 6*math.sin(TAU*u), 4)
    S['act'] = act; S['mood'] = dict(cradle=soft); author(m, S); m.view = [((0, -7.4, 2.9), 3.1, 36, 6), ((0, -7.4, 3.2), 3.4, 0, 2)]; return m
ALL['EclipseLeviathan'] = leviathan

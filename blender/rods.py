# V4.2: eight more rods with their reels. Rod space as in gear.py: +Z butt to tip, the reel hangs on -Y, the grip centre is the origin.
# Hands hold z -0.5..0.5 and the reel knob, so big shapes live between z 1.0 and 3.2 and behind the butt. `.glow` pieces are lit by the game.
import math, numpy as np
from mathutils import Quaternion
from kit import *
from gear import SEG0, LEN, NSEG, tubez, ringof, band
TAU = math.tau; PI = math.pi; ALL = {}; X = (0, PI/2, 0)
GUIDES = (1.7, 2.7, 3.7, 4.7, 5.6, 6.5, 7.3, 8.0)
def on(z, a, r): return V(math.cos(a)*r, math.sin(a)*r, z)
def rad(r0, r1): return lambda z: r0+(r1-r0)*max(0.0, (z-0.7)/(LEN-0.7))**0.85
def flat(ps):
    for p in ps:
        if isinstance(p, (list, tuple)): yield from flat(p)
        elif p is not None: yield p
def rod(rid, drift=None):
    def d(body):
        def make():
            m = Model('Rod_'+rid); m.bone('Grip', None, (0, 0, 0)); step = (LEN-SEG0)/NSEG; names = []
            for i in range(NSEG): names.append(m.bone(f'Seg{i+1}', 'Grip' if i == 0 else names[-1], (0, 0, SEG0+step*i)))
            cw = m.chain(names, (0, 0, LEN), 0.5); W = lambda z: {'Grip': 1.0} if z < SEG0-0.05 else cw(V(0, 0, z))
            def put(*q, at=None):  # everything bends with the blank; `at` keeps a solid piece whole, carried by the blank at that height
                for x in flat(q):
                    if drift: x.V = x.V+np.array([[drift(p[2] if at is None else at), 0, 0] for p in x.V])
                    x.W = [W(at)]*len(x.V) if at is not None else [W(p[2]) for p in x.V]; m.add(x)
            body(put); m.view = [(V(0, 0, 1.2), 1.5, 40, 10), (V(0, 0, 1.2), 1.5, 205, 14), (V(0, 0, -0.9), 1.2, 205, 10)]; return m
        ALL['Rod_'+rid] = make; return body
    return d
def richer(rid):
    """Keeps a rod of gear.py exactly as it is and lays more craft on its grip."""
    import gear
    base = gear.ALL['Rod_'+rid]
    def d(body):
        def make():
            m = base(); cw = m.chain([f'Seg{i+1}' for i in range(NSEG)], (0, 0, LEN), 0.5); W = lambda z: {'Grip': 1.0} if z < SEG0-0.05 else cw(V(0, 0, z))
            def put(*q, at=None):
                for x in flat(q): x.W = [W(at)]*len(x.V) if at is not None else [W(p[2]) for p in x.V]; m.add(x)
            body(put); m.view = [(V(0, 0, 1.2), 1.5, 40, 10), (V(0, 0, 1.2), 1.5, 205, 14), (V(0, 0, -0.9), 1.2, 205, 10)]; return m
        ALL['Rod_'+rid] = make; return body
    return d
def reel(rid):
    def d(f):
        def make():
            m = Model('Reel_'+rid)
            for p in flat(f()): m.add(p)
            m.view = [(V(0, 0, 0), 0.62, -62, 14), (V(0, 0, 0), 0.62, 52, 14)]; return m
        ALL['Reel_'+rid] = make; return f
    return d
def faced(rid):
    """Keeps a reel of gear.py and puts a worked plate on the side the player sees."""
    import gear
    base = gear.ALL['Reel_'+rid]
    def d(f):
        def make():
            m = base()
            for p in flat(f()): m.add(p)
            m.view = [(V(0, 0, 0), 0.62, -62, 14), (V(0, 0, 0), 0.62, 52, 14)]; return m
        ALL['Reel_'+rid] = make; return f
    return d
def drum(rim, core, line, arm, knob, R=0.34, seg=18):
    """Spool, line and crank, the same size in every reel: the left hand of the angler knows where the knob is."""
    return [lathe([(0.1, -0.24), (R-0.04, -0.24), (R, -0.21), (R, -0.17), (0.2, -0.15), (0.2, 0.15), (R, 0.17), (R, 0.21), (R-0.04, 0.24), (0.1, 0.24)], lambda p: rgb(rim) if abs(p[0]) > 0.16 else rgb(core), rot=X, seg=seg),
        lathe([(0.2, -0.14), (0.27, -0.12), (0.27, 0.12), (0.2, 0.14)], lambda p: mix(line, '#ffffff', 0.25*(0.5+0.5*math.sin(p[0]*70))), rot=X, seg=16),
        loft([(0.24, 0, 0), (0.4, 0, 0.02), (0.44, 0, 0.18), (0.46, 0, 0.34)], [0.05, 0.05, 0.045, 0.045], arm, None, 7, 9), lathe([(0.05, 0.42), (0.075, 0.46), (0.095, 0.6), (0.085, 0.74), (0.04, 0.8)], knob, (0, 0, 0.34), X, 10), ball((0.27, 0, 0), 0.07, arm, None, 10, 6)]
def guides(put, b, color, bind, first=1.7, thick=0.024, seg=10, sec=5, more=None, angle=60):
    for z in GUIDES:
        t = (z-0.7)/(LEN-0.7); rr = 0.17-0.1*t; r = b(z)
        if z >= first: put(torus(rr, thick*(1-0.3*t), color, (0, -r-rr*0.95, z), (0, 0, TAU/seg/2), seg, sec, angle=angle), tubez([(r+0.01, z-0.075), (r+0.022, z-0.05), (r+0.022, z+0.05), (r+0.01, z+0.075)], bind, 8), at=z); more and put(more(z, r, rr), at=z)
    put(torus(0.075, 0.024, color, (0, 0, LEN+0.05), (PI/2, 0, 0), 12, 5), at=LEN)
def seat(color, r=0.07): return loft([(0, -0.05, 0.62), (0, -0.2, 0.74), (0, -0.3, 0.85), (0, -0.2, 0.98), (0, -0.05, 1.1)], [r, r, r+0.02, r, r-0.01], color, None, 8, 12)
def twine(z0, z1, r, light, dark, n, seg=11, deep=0.022):
    s = (z1-z0)/n; prof = [q for i in range(n) for q in ((r-deep, z0+s*i), (r, z0+s*(i+0.3)), (r, z0+s*(i+0.7)))]+[(r-deep, z1)]
    return tubez(prof, lambda p, *a: mix(dark, light, sm((math.hypot(p[0], p[1])-(r-deep))/deep)), seg, angle=80)
def ring(z, r, h, c, seg=12, soft=0.02): return tubez([(r-soft*1.6, z-h/2), (r, z-h/2+soft), (r, z+h/2-soft), (r-soft*1.6, z+h/2)], c, seg)
def helix(z0, z1, r0, r1, turns, w0, w1, c, n=60, start=0.0, seg=5, **kw): return loft([on(z0+(z1-z0)*t, start+TAU*turns*t, r0+(r1-r0)*t) for t in np.linspace(0, 1, n)], [w0, w1], c, None, seg, n, **kw)
def turned(p, d, at, spin=0.0):
    M = np.array((Vector((0, 0, 1)).rotation_difference(Vector(norm(d))) @ Quaternion((0, 0, 1), spin)).to_matrix()); p.V = p.V @ M.T + V(*at); return p
def cut(p, tones, seg, twist=1):  # every face one flat colour, neighbours always different: cut stone that shows its facets from any side
    p.FC = np.array([rgb(tones[(i % seg*2+twist*(i//seg)) % len(tones)]) for i in range(len(p.F))]); p.angle = 10; return p
def shard(at, d, L, r, tones, seg=5, spin=0.0, tip=0.72): return turned(cut(lathe([(r*0.7, -0.14*L), (r, 0.2*L), (r*0.82, tip*L), (0, L)], '#ffffff', seg=seg), tones, seg), d, at, spin)
def star(at, s, c, layer='body', slim=0.42, d=(0, 0, 1)): return turned(lathe([(0, -s), (s*slim, 0), (0, s)], c, seg=4, layer=layer, angle=10), d, at)
def scaled(rows, n, h, surf, col, sink=0.0):
    """Real overlapping scales, each a small shield with a raised middle, pointing to the butt. `surf(z, a, lift)` is the skin below them."""
    VV, F, FC = [], [], []
    for r, z in enumerate(rows):
        for k in range(n):
            a = TAU*(k+0.5*(r % 2))/n-PI/2; w = TAU/n*0.56; b = len(VV); VV += [surf(z, a-w*0.8, -0.004), surf(z, a+w*0.8, -0.004), surf(z-h*0.75, a+w, 0.01), surf(z-h*1.45, a, 0.02), surf(z-h*0.75, a-w, 0.01), surf(z-h*0.62, a, 0.032)]
            c0, c1 = col(z, a); F += [(b, b+1, b+5), (b+1, b+2, b+5), (b+2, b+3, b+5), (b+3, b+4, b+5), (b+4, b, b+5)]; t = (0.0, 0.45, 1.0, 1.0, 0.45); FC += [mix(c0, c1, q*0.85+0.1*((k*7+r*3) % 3-1)*0.8) for q in t]
    p = Part(VV, F, np.zeros((len(VV), 3)), None, 'body', False, 32); p.FC = np.clip(np.array(FC), 0, 1); f = facenormals(p); mids = np.array([p.V[list(q)].mean(0) for q in F]); out = mids*V(1, 1, 0)
    p.F = [q if np.dot(m, o) > 0 else q[::-1] for q, m, o in zip(p.F, f, out)]; return p
def cat_eye(at, r, d, along, iris, pupil, white, rim, squash=0.72, w=0.17, h=0.62):
    """kit.eye with a standing slit instead of the round pupil."""
    d = norm(d); a = norm(V(*along)-d*np.dot(V(*along), d)); M = np.stack([np.cross(a, d), a, d], 1); q = ball((0, 0, 0), (w*r, h*r, 0.1*r), pupil, None, 12, 8); q.V = q.V @ M.T + V(*at)+d*r*(squash*0.985); hl = ball((0, 0, 0), (0.17*r, 0.17*r, 0.09*r), '#ffffff', None, 8, 6); hl.V = hl.V @ M.T + V(*at)+d*r*squash*1.0+a*r*0.3+np.cross(a, d)*r*0.24
    return eye(at, r, d, iris, None, pupil=iris, white=white, rim=rim, squash=squash, hl=False)+[q, hl]
def leafcol(edge, mid, tip): return lambda p, u, v: mix(mix(mid, edge, sm(abs(v)*1.3)), tip, 0.7*sm((u-0.45)/0.55))

# Bamboo: a yellow cane that grew a little crooked, twine, a red cord and the leaves that nobody cut off ---------------------------------
NODES = (1.36, 2.22, 3.2, 4.2, 5.16, 6.06, 6.92, 7.66)
BENT = lambda z: 0.04*math.sin(z*1.75)*sm((z-1.0)/1.2)*(1-sm((z-6.2)/2))
@rod('Bamboo', BENT)
def bamboo(put):
    b = rad(0.13, 0.034); prof = [(0.12, 0.7)]
    for i, z in enumerate(NODES):
        r = b(z); prof += [(r*0.95, z-0.3), (r, z-0.07), (r+0.026, z-0.025), (r-0.004, z), (r+0.022, z+0.025), (r, z+0.07)]
    prof += [(0.034, LEN)]
    def cane(p, *a):
        k = min(NODES, key=lambda n: abs(p[2]-n)); d = p[2]-k; i = NODES.index(k); q = math.atan2(p[1], p[0]); c = mix('#e3a83a', '#f7d67c', 0.5+0.5*math.sin(q*3+i*2.1)); c = mix(c, '#cfd06a', 0.35*sm((p[2]-5)/3))
        return rgb('#8a5a22') if abs(d) < 0.012 else mix('#fff2c6', c, sm((abs(d)-0.03)/0.08)) if d < 0 else mix('#b67a2e', c, sm((abs(d)-0.02)/0.1))
    put(tubez(prof, cane, 10, angle=70))
    culm = lambda p, *a: rgb('#4a2d14') if math.hypot(p[0], p[1]) < 0.105 and p[2] < -1.2 else rgb('#fff0c4') if p[2] < -1.355 else mix('#d99a34', '#f3cd6c', 0.5+0.5*math.sin(math.atan2(p[1], p[0])*3+1))
    put(tubez([(0.0, -1.22), (0.1, -1.24), (0.112, -1.37), (0.16, -1.37), (0.168, -1.32), (0.158, -1.16), (0.188, -1.1), (0.16, -1.05), (0.155, 0.6), (0.188, 0.68), (0.158, 0.74), (0.14, 0.98), (0.1, 1.0)], culm, 12, angle=50))
    put(twine(-0.92, -0.1, 0.186, '#f2e3bd', '#a98a5a', 13), twine(-0.02, 0.5, 0.186, '#f2e3bd', '#a98a5a', 8), [ring(z, 0.196, 0.06, '#d8402f') for z in (-0.95, -0.06, 0.53)])
    put([loft([(0, 0.17, 0.53), (s*0.13, 0.25, 0.63), (s*0.22, 0.25, 0.55), (s*0.12, 0.22, 0.49), (0, 0.18, 0.53)], [0.024, 0.028, 0.03, 0.026, 0.022], '#e8513d', None, 6, 14) for s in (1, -1)], ball((0, 0.2, 0.53), 0.045, '#c93526', None, 8, 6), [blade([(0, 0.2, 0.52), (s*0.06, 0.24, 0.38), (s*0.1, 0.22, 0.22)], [0.024, 0.032, 0.03], (0, 1, 0), '#e8513d', None, 0.016, 5, 3) for s in (1, -1)], at=0.5)
    put(seat('#8a5a22'), [ring(z, 0.17, 0.07, '#d8402f') for z in (0.66, 1.08)])
    lc = leafcol('#5fa83c', '#a5d65a', '#e2f08a')
    for z, a, s in ((1.36, 0.5, 1.0), (1.36, 1.35, 0.85), (1.36, 2.6, 0.95), (2.22, 1.1, 0.62), (2.22, 2.0, 0.7), (4.2, 2.2, 0.6), (4.2, 0.9, 0.52)):
        o = V(math.cos(a), math.sin(a), 0); r = b(z); q = on(z, a, r*0.7); put(loft([q, q+o*0.1*s+V(0, 0, 0.09*s)], [0.02, 0.014], '#8aa63e', None, 6, 5), blade([q+o*0.09*s+V(0, 0, 0.07*s), q+o*0.3*s+V(0, 0, 0.3*s), q+o*0.55*s+V(0, 0, 0.36*s), q+o*0.78*s+V(0, 0, 0.2*s)], [0.02, 0.085*s, 0.07*s, 0.0], norm(V(-o[0]*0.4, -o[1]*0.4, 1)), lc, None, 0.02, 9, 4), at=z)
    guides(put, b, '#8a5526', '#d8402f')
@reel('Bamboo')
def bamboo_reel():
    grain = lambda p: mix('#d39a38', '#fbe6a4', round(math.hypot(p[1], p[2])/0.03) % 2) if math.hypot(p[1], p[2]) < 0.35 else rgb('#a56a2a')
    face = [(0.03*i, -0.05-0.004*(i % 2)) for i in range(12)]
    return [drum('#d99a34', '#8a5a22', '#f7ecd0', '#8a5526', '#e8513d')]+[lathe(face+[(0.375, -0.05), (0.41, -0.025), (0.415, 0.0), (0.41, 0.025), (0.37, 0.045), (0.0, 0.045)], grain, (-0.25, 0, 0), X, 18, angle=50)]+ringof(8, lambda a, i: cyl(0.028, 0.028, 0.42, '#f3cd6c', (-0.23, math.sin(a)*0.31, math.cos(a)*0.31), X, 7))+[ball((-0.31, 0, 0), (0.05, 0.1, 0.1), '#e8513d', None, 10, 6)]+ringof(6, lambda a, i: ball((-0.3, math.sin(a)*0.25, math.cos(a)*0.25), 0.03, '#7a4a1e', None, 7, 5))

# Coral: a living branch, pearls, a starfish that will not let go ------------------------------------------------------------------------
@rod('Coral')
def coral(put):
    b0 = rad(0.135, 0.034); b = lambda z: b0(z)*(1+0.1*math.sin(z*7.3)+0.06*math.sin(z*13.1+1)); zs = np.linspace(0.7, LEN, 46)
    skin = lambda p, *a: mix(mix('#e8434f', '#ff7a6b', 0.5+0.5*math.sin(p[2]*7.3+math.atan2(p[1], p[0]))), '#ffd3b8', sm((p[2]-3.5)/4.6))
    put(tubez([(b(z), z) for z in zs], skin, 9, angle=80))
    put([ball(on(z, i*2.4, b(z)), 0.026-0.0016*z, '#fff0e2', None, 6, 4) for i, z in enumerate(np.linspace(1.2, 7.4, 34)) if not (math.sin(i*2.4) < -0.75)])
    def branch(z, a, L, up, c0, c1, fork=1):
        o = V(math.cos(a), math.sin(a), 0); q = on(z, a, b0(z)*0.6); s = V(-o[1], o[0], 0); mid = q+o*L*0.5+V(0, 0, L*up*0.55); end = q+o*L*0.8+V(0, 0, L*up*1.25); cc = lambda p, u, v: mix(c0, c1, sm(u*1.2-0.15))
        ps = [loft([q, mid, end], [0.075*L+0.03, 0.05*L+0.02, 0.045*L+0.012], cc, None, 7, 9), ball(end, 0.055*L+0.02, c1, None, 7, 5)]
        for k, (t, w, g) in enumerate(((0.45, 1, 0.5), (0.7, -1, 0.42), (0.85, 1, 0.3))[:fork+1]):
            f = q+(end-q)*t+(mid-(q+end)/2)*4*t*(1-t); e = f+s*w*L*g+o*L*g*0.35+V(0, 0, L*g*0.8); ps += [loft([f, (f+e)/2+o*0.03, e], [0.04*L+0.016, 0.034*L+0.014, 0.03*L+0.012], lambda p, u, v, t=t: mix(c0, c1, sm((t+(1-t)*u)*1.2-0.15)), None, 6, 6), ball(e, 0.04*L+0.017, c1, None, 7, 5)]
        put(ps, at=z)
    branch(1.32, 0.5, 0.62, 1.0, '#e8434f', '#ffc9a8', 2); branch(1.5, 2.55, 0.56, 1.1, '#f0605a', '#ffe0c0', 2); branch(2.05, 1.5, 0.5, 1.2, '#e8434f', '#ffc9a8', 2); branch(2.75, 0.2, 0.36, 1.2, '#ff7a6b', '#ffe6cf'); branch(3.2, 2.9, 0.33, 1.2, '#ff7a6b', '#ffe6cf'); branch(4.15, 1.2, 0.24, 1.3, '#ff9583', '#fff0e2', 0)
    put(tubez([(0.13, -1.3), (0.17, -1.22), (0.15, -1.08), (0.15, 0.6), (0.17, 0.72), (0.16, 0.95), (0.12, 1.02)], '#f3dcae', 12), twine(-1.02, 0.5, 0.182, '#fff1d2', '#c9a673', 22))
    put(ring(1.06, 0.178, 0.1, '#17a398'))
    for z in (-1.1, 0.58): put(ring(z, 0.2, 0.15, '#17a398'), [ball(on(z, TAU*i/7, 0.198), 0.034, '#ffffff', None, 7, 5) for i in range(7)])
    # a scallop closes the butt
    rib = lambda i: V(math.sin((i-4)*0.27), 0, -math.cos((i-4)*0.27))
    put([blade([V(0, 0, -1.2)+rib(i)*0.04, V(0, 0, -1.2)+rib(i)*0.26+V(0, -0.0, 0), V(0, 0, -1.2)+rib(i)*(0.47-0.012*abs(i-4)**2)], [0.02, 0.05, 0.075], (0, 1, 0), lambda p, u, v: mix(mix('#ff9f8a', '#fff1e4', 0.5+0.5*math.cos(u*11)), '#ffffff', 0.5*(1-abs(v))), None, 0.075, 7, 3) for i in range(9)], ball((0, 0, -1.22), (0.13, 0.1, 0.07), '#ff8f7c', None, 10, 6))
    # the starfish sits on the back of the rod, above the reel
    c = V(0, 0.185, 0.86); arms = []
    for i in range(5):
        a = TAU*i/5+0.3; d = V(math.sin(a), 0, math.cos(a)); e = c+d*0.27; e[1] = 0.185-0.5*abs(d[0])*0.17; arms.append(loft([c, c+d*0.14+V(0, 0.012-0.12*abs(d[0])*0.14, 0), e], [(0.075, 0.05, 0.03), (0.058, 0.045, 0.03), (0.02, 0.018, 0.014)], lambda p, u, v: mix('#ffb52e', '#ffe08a', sm(math.sin(v))), None, 8, 8, up=(0, 1, 0)))
        arms += [ball(c+d*t+V(0, 0.05-0.1*t-0.03*abs(d[0]), 0), 0.014, '#fff6d8', None, 6, 4) for t in (0.07, 0.13, 0.19)]
    put(arms, at=1.0); put(seat('#17a398')); guides(put, b, '#fff3e6', '#17a398', thick=0.03)
@reel('Coral')
def coral_reel():  # a sand dollar: five petals pressed into a pale disc, pearls round the rim
    petal = lambda a, i: blade([V(-0.305, math.sin(a)*0.07, math.cos(a)*0.07), V(-0.315, math.sin(a)*0.17, math.cos(a)*0.17), V(-0.3, math.sin(a)*0.28, math.cos(a)*0.28)], [0.012, 0.062, 0.02], (-1, 0, 0), '#ff7a6b', None, 0.02, 7, 4)
    return [drum('#fff1dc', '#e8434f', '#d9fff7', '#17a398', '#ff7a6b'), lathe([(0.0, -0.06), (0.2, -0.055), (0.36, -0.03), (0.4, 0.0), (0.36, 0.035), (0.0, 0.04)], lambda p: mix('#fff6e6', '#ecc9a2', sm((math.hypot(p[1], p[2])-0.2)/0.2)), (-0.255, 0, 0), X, 20, angle=60), ringof(5, petal), ball((-0.315, 0, 0), 0.045, '#ffffff', None, 10, 7), ringof(12, lambda a, i: ball((-0.255, math.sin(a)*0.4, math.cos(a)*0.4), 0.04 if i % 2 else 0.028, '#ffffff' if i % 2 else '#ffb4a4', None, 7, 5))]

# Glacier: stacked ice, a crown of shards, white fur where the hand would freeze ---------------------------------------------------------
ICE = ('#f4fdff', '#a9e2fa', '#5fb4ea', '#cdf1ff', '#7cc8f2')
@rod('Glacier')
def glacier(put):
    b = rad(0.14, 0.034); z = 0.9; i = 0
    while z < LEN-0.05:
        h = 0.98-0.05*i; e = min(LEN, z+h); r0, r1 = b(z), b(e); put(turned(cut(lathe([(r0*0.86, 0), (r0*0.95, 0.08), (r1*1.22, e-z-0.13), (r1*0.8, e-z)], '#ffffff', seg=6), ICE, 6), (0, 0, 1), (0, 0, z), 0.5*(i % 2))); z = e; i += 1
    snow = lambda p: mix('#b9dcf2', '#ffffff', sm((p[1]+0.12)/0.3))
    def cluster(z, items, s, puffs):
        for a, lean, L, r in items: o = V(math.cos(a), math.sin(a), 0); put(shard(on(z, a, b(z)*0.7), o*math.sin(lean)+V(0, 0, math.cos(lean)), L*s, r*s, ICE, 5, a*3), at=z)
        put([ball(on(z-0.03, a, b(z)+0.02*s), (0.11*s*k, 0.1*s*k, 0.075*s*k), snow, None, 8, 6) for a, k in puffs], at=z)
    cluster(1.22, ((1.57, 0.34, 1.0, 0.115), (0.45, 0.62, 0.78, 0.1), (2.7, 0.62, 0.78, 0.1), (-0.35, 0.86, 0.5, 0.075), (3.5, 0.86, 0.5, 0.075), (1.0, 0.8, 0.5, 0.07), (2.15, 0.8, 0.52, 0.07), (4.4, 0.9, 0.3, 0.06), (5.05, 0.9, 0.3, 0.06)), 1.0, [(0.0, 1.0), (0.8, 1.15), (1.57, 1.25), (2.35, 1.15), (3.14, 1.0), (4.1, 0.85), (5.3, 0.85)])
    cluster(3.02, ((1.2, 0.5, 0.9, 0.11), (2.6, 0.7, 0.7, 0.09), (0.1, 0.8, 0.55, 0.08)), 0.55, [(0.4, 1.1), (1.5, 1.3), (2.6, 1.1)]); cluster(4.98, ((1.9, 0.5, 0.9, 0.11), (0.6, 0.7, 0.65, 0.09)), 0.38, [(0.8, 1.2), (1.9, 1.3)])
    for z, L in ((2.18, 0.3), (2.34, 0.2), (2.05, 0.16), (3.3, 0.2), (4.3, 0.15)): put(shard((0.02*math.sin(z*9), -b(z)*0.5, z), (0, -1, 0), L, 0.036, ICE, 5, z, 0.3), at=z)
    put(tubez([(0.12, -1.24), (0.17, -1.18), (0.155, -1.0), (0.165, -0.4), (0.15, 0.1), (0.162, 0.5), (0.15, 0.95), (0.13, 1.0)], lambda p, *a: mix('#1c3560', '#31558c', 0.5+0.5*math.sin(p[2]*9)), 12, angle=70), [helix(-1.0, 0.52, 0.166, 0.166, s*3.5, 0.016, 0.016, '#a9d4f2', 56, seg=4) for s in (1, -1)])
    def fur(z, r, k):
        roll = torus(r, 0.066*k, '#ffffff', (0, 0, z), seg=22, sec=9, angle=80)
        for v in roll.V: a = math.atan2(v[1], v[0]); c = on(z, a, r); v[:] = c+(v-c)*(1+0.13*math.sin(a*11+v[2]*40)+0.08*math.sin(a*17-v[2]*60))
        roll.C = np.array([mix('#a9cde4', '#ffffff', sm((v[2]-z+0.05*k)/(0.09*k))) for v in roll.V]); ps = [roll]
        for row, lean in enumerate((1.1, 0.25, -0.75)):
            for i in range(17): a = TAU*(i+0.5*(row % 2)+0.25*math.sin(i*4.1+row*2))/17; o = norm(V(math.cos(a), math.sin(a), lean)); q = lathe([(0.026, 0), (0.028, 0.02), (0.0, 0.075+0.02*math.sin(i*2.7))], lambda p: mix('#d3e8f4', '#ffffff', sm(p[2]/0.05)), seg=4, angle=80); q.V = q.V*k; ps.append(turned(q, o-V(0, 0, 0.55), on(z, a, r)+o*0.05*k, i))
        return ps
    put(fur(0.62, 0.155, 1.0), fur(-1.1, 0.15, 0.85)); put(cut(lathe([(0.0, -1.72), (0.17, -1.42), (0.13, -1.2)], '#ffffff', seg=6), ICE, 6)); put(seat('#31558c')); guides(put, b, '#d8f4ff', '#2f6fb8', first=2.7, seg=6, thick=0.03, angle=20)
@reel('Glacier')
def glacier_reel():
    def arm(a, i):
        d, s = V(0, math.sin(a), math.cos(a)), V(0, math.cos(a), -math.sin(a)); o = V(-0.27, 0, 0); q = [loft([o, o+d*0.47], [0.036, 0.03], '#eafaff', None, 6, 4, angle=20), turned(cut(lathe([(0, -0.02), (0.045, 0.03), (0, 0.13)], '#ffffff', seg=4), ICE, 4), d, o+d*0.45)]
        return q+[loft([o+d*t, o+d*(t+0.11)+s*w*0.12*k], [0.026, 0.014], '#bfeaff', None, 5, 4, angle=20) for t, k in ((0.19, 1.1), (0.31, 0.75)) for w in (1, -1)]
    return [drum('#7cc8f2', '#1c3560', '#ffffff', '#a9d4f2', '#1c3560', seg=12), ringof(6, arm), cut(lathe([(0.0, -0.07), (0.09, -0.05), (0.13, 0.02), (0.0, 0.03)], '#ffffff', (-0.28, 0, 0), X, 6), ICE, 6)]

# Volcano: basalt with fire under the skin, a crater the blank grows out of ---------------------------------------------------------------
ROCK = ('#2b2427', '#41373a', '#352c2f', '#4d4143'); HOT, EMBER = '#ffb02e', '#ff6a14'; LAVA = '#b8480c'
def vein(put, pts, w0, w1, b=None, at=None):
    P = [V(*p) for p in pts]; c = lambda p, u, a: mix(HOT, EMBER, sm(abs(math.sin(u*PI*2))))
    put(loft(P, [w0, w1], c, None, 5, len(P)*2), loft([p*V(1.006, 1.006, 1) for p in P], [w0*0.86, w1*0.86], lambda p, u, a: mix('#b86a10', LAVA, sm(abs(math.sin(u*PI*2)))), None, 5, len(P)*2, layer='glow'), at=at)
@rod('Volcano')
def volcano(put):
    b = rad(0.14, 0.036); rng = np.random.RandomState(4); z, prof = 1.6, []
    while z < LEN-0.1: r = b(z); prof += [(r*rng.uniform(0.9, 1.0), z), (r*rng.uniform(1.06, 1.2), z+0.05)]; z += rng.uniform(0.26, 0.42)
    put(cut(tubez(prof+[(0.034, LEN)], '#ffffff', 7), ROCK, 7, 3))
    for a, z0, z1 in ((0.4, 2.0, 3.5), (2.6, 2.3, 4.3), (1.5, 3.9, 5.6), (4.0, 3.0, 4.7), (0.2, 5.0, 6.6), (2.9, 5.9, 7.4)): vein(put, [on(q, a+0.42*math.sin(k*2.3+a), b(q)*1.06) for k, q in enumerate(np.linspace(z0, z1, 9))], 0.022, 0.012)
    # the mountain: wide side toward the hand, streams come over the rim and lie on the slope
    RC = lambda z: float(np.interp(z, [1.02, 1.08, 1.2, 1.36, 1.54, 1.72, 1.88], [0.4, 0.43, 0.352, 0.292, 0.243, 0.208, 0.19])); ridge = lambda z, a: 1+(0.075*math.sin(a*4+z*3)+0.05*math.sin(a*9+z*7)+0.03*math.sin(a*13-z*17))*sm((1.92-z)/0.3); lip = lambda a: 0.03*math.sin(a*3+1)+0.018*math.sin(a*5)
    m = tubez([(0.14, 1.0), (0.4, 1.02)]+[(RC(z), z) for z in (1.08, 1.14, 1.2, 1.28, 1.36, 1.45, 1.54, 1.63, 1.72, 1.8, 1.88)]+[(0.175, 1.9), (0.155, 1.86), (0.14, 1.78)], '#ffffff', 20, angle=22)
    for v in m.V:
        r, a = math.hypot(v[0], v[1]), math.atan2(v[1], v[0])
        if r > 0.18: q = ridge(v[2], a); v[0] *= q; v[1] *= q
        v[2] += lip(a)*sm((v[2]-1.6)/0.25)
    n = facenormals(m); tone = np.random.RandomState(9).uniform(-0.05, 0.05, len(m.F)); mid = [m.V[list(f)].mean(0) for f in m.F]; ruts = [ridge(q[2], math.atan2(q[1], q[0]))-1 for q in mid]
    m.FC = np.clip(np.array([mix(mix(mix('#2f272a', '#6a5650', sm((h+0.09)/0.18)), '#7a5348', 0.4*sm((q[2]-1.2)/0.5)), '#b8492a', 0.85*sm((q[2]-1.68)/0.18))*((0.7 if v[2] < -0.5 else 1.0)+t) for q, h, v, t in zip(mid, ruts, n, tone)]), 0, 1); put(m, at=1.4)
    pool = lambda layer, c0, c1, r: tubez([(r, 1.8), (r*0.8, 1.83), (0.1, 1.845)], lambda p, *a: mix(c0, c1, sm((math.hypot(p[0], p[1])-0.1)/0.07)), 13, layer=layer)
    put(pool('body', HOT, EMBER, 0.17), pool('glow', '#b87a14', LAVA, 0.165), at=1.4)
    for a, end, w in ((1.62, 1.06, 1.75), (1.05, 1.34, 1.15), (0.1, 1.2, 1.4), (2.85, 1.14, 1.55), (3.3, 1.46, 1.0), (4.15, 1.4, 1.2), (5.35, 1.3, 1.3)):
        zs = list(np.linspace(1.86, end, 7)); P = [on(1.83, a, 0.12), on(1.885+lip(a), a, 0.168)]+[on(z, a+0.13*math.sin(k*1.3), RC(z)*ridge(z, a+0.13*math.sin(k*1.3))+0.008) for k, z in enumerate(zs)]; o = V(math.cos(a), math.sin(a), 0)
        rr = [(0.05*w, 0.016, 0.02), (0.056*w, 0.018, 0.02), (0.05*w, 0.02, 0.02), (0.042*w, 0.022, 0.02), (0.04*w, 0.024, 0.02), (0.044*w, 0.028, 0.02), (0.052*w, 0.036, 0.02), (0.056*w, 0.044, 0.02), (0.022*w, 0.02, 0.01)]
        put(loft(P, rr, lambda p, u, v: mix(mix('#e23f0c', EMBER, sm(math.sin(v))), HOT, sm(math.sin(v)*1.6-0.7)*(1-0.5*u)), None, 8, 20, up=o), loft([p+o*0.012 for p in P[1:-1]], [(q[0]*0.3, q[1]*0.85, 0.01) for q in rr[1:-1]], lambda p, u, v: mix('#c07a18', LAVA, sm(u*1.2)), None, 6, 16, up=o, layer='glow'), at=1.4)
    put([rock((0.13, 0.12, 0.1), ROCK[i % 4], i+20, 1, 0.12, on(1.07, a, 0.4), (i, a, 0)) for i, a in enumerate((0.75, 2.05, 3.3, 4.5, 5.9))], at=1.4)
    put(twine(-1.14, 0.54, 0.178, '#6b4036', '#33201f', 9, 12, 0.026), tubez([(0.13, 0.5), (0.158, 0.55), (0.158, 0.96), (0.14, 1.02)], '#33201f', 11), helix(-1.06, 0.5, 0.176, 0.176, 4.5, 0.012, 0.012, EMBER, 70, seg=4))
    for z in (-1.1, 0.6): put(ring(z, 0.2, 0.17, '#c4622c'), [ball(on(z, TAU*i/8, 0.2), 0.026, '#ffb27a', None, 6, 4) for i in range(8)])
    put(rock((0.46, 0.46, 0.5), '#41373a', 7, 2, 0.14, (0, 0, -1.42))); [vein(put, [V(math.cos(a+0.5*math.sin(k*2))*0.215*math.sin(t), math.sin(a+0.5*math.sin(k*2))*0.215*math.sin(t), -1.42-0.24*math.cos(t)) for k, t in enumerate(np.linspace(0.5, 2.3, 6))], 0.02, 0.012) for a in (0.3, 2.4, 4.5)]
    put(seat('#4d4143', 0.075)); guides(put, b, '#5b4f52', '#c4622c', first=2.7, thick=0.032, seg=9, more=lambda z, r, rr: torus(rr*0.82, 0.012, EMBER, (0, -r-rr*0.95, z), (0, 0, 0), 10, 4))
@reel('Volcano')
def volcano_reel():
    def spoke(a, i): d = V(0, math.sin(a), math.cos(a)); s = V(0, math.cos(a), -math.sin(a)); o = V(-0.285, 0, 0); P = [o+d*0.08, o+d*0.18+s*0.03, o+d*0.28-s*0.02, o+d*0.38]; return [loft(P, [0.026, 0.016], lambda p, u, v: mix(HOT, EMBER, u), None, 5, 8), loft([p+V(-0.006, 0, 0) for p in P], [0.022, 0.012], lambda p, u, v: mix('#c07a18', LAVA, u), None, 5, 8, layer='glow')]
    return [drum('#41373a', '#2b2427', '#ffcf8a', '#c4622c', '#3d2526', seg=12), cut(lathe([(0.0, -0.05), (0.3, -0.05), (0.38, -0.02), (0.38, 0.03), (0.0, 0.04)], '#ffffff', (-0.255, 0, 0), X, 11), ROCK, 11, 3), ringof(6, lambda a, i: rock((0.17, 0.2, 0.2), ROCK[i % 4], i+3, 1, 0.1, (-0.25, math.sin(a)*0.4, math.cos(a)*0.4), (a, 0.4*i, 0))), ringof(6, lambda a, i: spoke(a+0.5, i)), ball((-0.3, 0, 0), (0.07, 0.1, 0.1), HOT, None, 10, 7), ball((-0.306, 0, 0), (0.07, 0.096, 0.096), '#c07a18', None, 10, 7, layer='glow')]

# Dragon: the blank is what the dragon breathes out ---------------------------------------------------------------------------------------
GOLD, DEEPGOLD, RED, DARKRED = '#ffcb45', '#c98a1b', '#d8302f', '#8c1622'
def scales(c0, c1, belly=None, n=1, m=1):  # two tones on alternating corners read as overlapping scales
    def col(p, u, a, *_):
        i, k = round(u*(n-1)), round(a/TAU*m); c = mix(c0, c1, (i+k) % 2)
        return mix(c, belly, sm((-math.sin(a)-0.45)/0.35)) if belly else c
    return col
@rod('Dragon')
def dragon(put):
    b = rad(0.12, 0.034); put(tubez([(b(z), z) for z in np.linspace(1.5, LEN, 26)], lambda p, *a: mix(mix(HOT, '#e2382c', sm((p[2]-1.95)/0.7)), mix('#a81c28', GOLD, sm((p[2]-6.4)/1.6)), sm((p[2]-2.9)/1.4)), 9, angle=80))
    for i in range(15): z = 2.75+i*0.29; s = 1-i*0.052; put(blade([(0, b(z)*0.6, z-0.1*s), (0, b(z)+0.1*s, z-0.02*s), (0, b(z)+0.22*s, z-0.17*s)], [0.09*s, 0.075*s, 0.0], (1, 0, 0), lambda p, u, v: mix('#ff8a2a', GOLD, u), None, 0.02, 6, 3), at=z)
    put([ring(z, b(z)+0.028, 0.075, GOLD, 10) for z in (2.45, 5.15, 6.95)])
    up = (0, 1, 0); n, m = 17, 16
    put(loft([(0, 0.0, 0.7), (0, 0.02, 0.95), (0, 0.05, 1.22), (0, 0.05, 1.5), (0, 0.06, 1.68)], [(0.155, 0.155, 0.155), (0.19, 0.2, 0.18), (0.25, 0.25, 0.2), (0.25, 0.24, 0.19), (0.2, 0.17, 0.13)], lambda p, u, a: mix('#6d101a', '#e8b45a', sm((-math.sin(a)-0.62)/0.12)), None, m, n, up=up, angle=70), at=1.3)
    side, top, low = (lambda z, v=v: float(np.interp(z, [0.7, 0.95, 1.22, 1.5, 1.68], v)) for v in ((0.155, 0.19, 0.25, 0.25, 0.2), (0.155, 0.22, 0.3, 0.29, 0.23), (-0.155, -0.16, -0.15, -0.14, -0.07)))
    def neck(z, a, h): return V(math.cos(a)*(side(z)+h), math.sin(a)*(((top(z)-low(z))/2)+h)+(top(z)+low(z))/2, z)
    put(scaled(np.arange(1.66, 0.74, -0.115), 13, 0.115, neck, lambda z, a: ('#e0a040', '#ffe7a6') if math.sin(a) < -0.72 else ('#8c1622', '#f04a3a')), at=1.3)
    put([blade([(0, top(z)-0.03, z+0.05), (0, top(z)+0.1*k, z-0.01), (0, top(z)+0.2*k, z-0.14*k)], [0.075*k, 0.06*k, 0.0], (1, 0, 0), lambda p, u, v: mix('#ff8a2a', '#ffe08a', u), None, 0.026, 6, 3) for z, k in ((1.42, 0.9), (1.22, 1.1), (1.02, 1.0), (0.84, 0.8))], at=1.3)
    put(loft([(0, 0.13, 1.42), (0, 0.15, 1.66), (0, 0.14, 1.92), (0, 0.15, 2.14), (0, 0.14, 2.2)], [(0.2, 0.15, 0.09), (0.185, 0.13, 0.08), (0.15, 0.09, 0.06), (0.15, 0.11, 0.07), (0.09, 0.06, 0.04)], lambda p, u, a: mix(mix('#b3202a', '#f2503c', sm(math.sin(a)*1.4)), '#e8937c', sm((-math.sin(a)-0.75)/0.2)), None, 14, 14, up=up, power=2.4, angle=70), [ball((s*(0.045+0.012*k), 0.262-0.012*k, 1.72+0.1*k), (0.036, 0.022, 0.05), '#ff7a5c', None, 7, 5) for s in (1, -1) for k in range(4)], at=1.3)
    put(loft([(0, -0.12, 1.4), (0, -0.2, 1.64), (0, -0.28, 1.86), (0, -0.31, 2.02)], [(0.18, 0.05, 0.09), (0.15, 0.035, 0.07), (0.115, 0.03, 0.055), (0.06, 0.03, 0.03)], lambda p, u, a: mix('#c22a30', '#ffe0a0', sm((-math.sin(a)-0.8)/0.12)), None, 14, 11, up=up, power=2.4, angle=70), blade([(0, -0.1, 1.45), (0, -0.17, 1.72), (0, -0.24, 1.96)], [0.09, 0.07, 0.02], (0, 1, 0), '#ff8f7c', None, 0.03, 6, 4), at=1.3)
    for s in (1, -1):
        put(cat_eye((s*0.205, 0.205, 1.53), 0.092, (s*0.84, 0.42, 0.34), (0, 0.9, -0.4), '#54e07a', '#0d1a12', '#ffe9a0', '#3a0a10'), at=1.3)
        put(loft([(s*0.12, 0.29, 1.36), (s*0.22, 0.3, 1.5), (s*0.2, 0.25, 1.66)], [0.035, 0.05, 0.02], GOLD, None, 7, 8), ball((s*0.075, 0.25, 2.1), (0.05, 0.045, 0.06), '#ff6a4a', None, 8, 6), ball((s*0.085, 0.275, 2.135), 0.018, '#5a0f18', None, 6, 4), at=1.3)
        put(loft([(s*0.12, 0.25, 1.34), (s*0.2, 0.44, 1.12), (s*0.24, 0.6, 0.86), (s*0.18, 0.72, 0.62)], [0.066, 0.052, 0.034, 0.006], lambda p, u, a: mix(DEEPGOLD, '#fff0b0', 0.5+0.5*math.sin(u*34)*(1-u)*0.8+0.2*u), None, 8, 14), at=1.3)
        put([blade([(s*0.2, y, z), (s*0.38, y+0.05, z-0.1), (s*q, y+0.02+0.1*k, z-0.42)], [0.05, 0.1, 0.0], (0, 1, 0.2), lambda p, u, v: mix('#ff8a2a', GOLD, sm(u*1.2)), None, 0.022, 8, 4) for k, (y, z, q) in enumerate(((0.0, 1.32, 0.58), (0.1, 1.28, 0.55), (-0.1, 1.34, 0.5)))], at=1.3)
        put(loft([(s*0.12, 0.12, 2.12), (s*0.36, 0.1, 2.24), (s*0.56, 0.2, 2.02), (s*0.6, 0.34, 1.66), (s*0.5, 0.42, 1.38)], [0.024, 0.02, 0.016, 0.011, 0.005], '#ffe08a', None, 6, 20), at=1.3)
        put([lathe([(0.026*k, 0), (0.018*k, -0.045*k), (0.0, -0.1*k)], '#fffbe8', (s*x, 0.075, z), (PI/2*0.98, 0, 0), 6) for x, z, k in ((0.118, 2.1, 1.35), (0.135, 1.95, 0.8), (0.145, 1.83, 0.7), (0.155, 1.71, 0.7))], [lathe([(0.02*k, 0), (0.0, 0.08*k)], '#fffbe8', (s*x, y, z), (-PI/2, 0, 0), 6) for x, y, z, k in ((0.055, -0.285, 1.99, 1.3), (0.095, -0.262, 1.86, 0.8), (0.118, -0.22, 1.74, 0.8))], at=1.3)
        put([loft([(s*0.13, -0.05, z), (s*0.19, -0.2, z+w*0.06), (s*0.1, -0.33, z+w*0.13)], [0.045, 0.04, 0.008], GOLD, None, 7, 8) for z, w in ((0.6, 1), (1.12, -1))])
    put(tubez([(0.13, -1.24), (0.15, -1.18), (0.156, -0.4), (0.15, 0.2), (0.156, 0.72)], '#6d101a', 12), scaled(np.arange(0.5, -0.9, -0.118), 9, 0.118, lambda z, a, h: on(z, a, 0.155+h), lambda z, a: ('#70101a', '#cf3330')), [ring(z, 0.2, 0.08, GOLD) for z in (-0.98, 0.56)])
    n, m = 40, 8; T = [on(-1.0-0.36*t, 1.2+TAU*1.55*t, 0.185-0.02*t) for t in np.linspace(0, 1, 12)]+[V(0.03, 0.2, -1.5), V(0.0, 0.42, -1.72), V(-0.02, 0.66, -1.7), V(0, 0.8, -1.5)]
    put(loft(T, [0.02, 0.06, 0.07, 0.066, 0.055, 0.04, 0.02], lambda p, u, a: mix('#8c1622', '#ee4a38', 0.5+0.5*math.cos(u*92)), None, m, n, angle=80), [blade([(0, 0.76, -1.56), (0, 0.86+0.07*k, -1.4+0.06*k), (0, 0.84+0.19*k, -1.16+0.1*abs(k)-0.1*max(0, k)*1.6)], [0.03, 0.075, 0.0], (1, 0, 0), lambda p, u, v: mix('#ff8a2a', GOLD, u), None, 0.024, 7, 4) for k in (-0.6, 0.35, 1.2)])
    put(seat(DEEPGOLD, 0.075)); guides(put, b, GOLD, '#a81c28', first=2.7, thick=0.03, more=lambda z, r, rr: ball((0, -r-rr*1.95, z), rr*0.24, '#ff5a3c', None, 7, 5))
@reel('Dragon')
def dragon_reel():  # two rows of scales round the pearl every dragon keeps
    row = lambda n, r0, r1, w, c0, c1, x, t: ringof(n, lambda a, i: blade([V(x, math.sin(a+t)*r0, math.cos(a+t)*r0), V(x-0.035, math.sin(a+t)*(r0+r1)/2, math.cos(a+t)*(r0+r1)/2), V(x+0.01, math.sin(a+t)*r1, math.cos(a+t)*r1)], [w*0.7, w, 0.01], (-1, 0, 0), lambda p, u, v: mix(c0, c1, sm(u*1.2-0.1)), None, 0.028, 6, 4))
    return [drum(GOLD, DARKRED, '#ffe9b0', DEEPGOLD, RED), lathe([(0, -0.03), (0.34, -0.03), (0.36, 0), (0.0, 0.03)], DARKRED, (-0.245, 0, 0), X, 16), row(10, 0.2, 0.46, 0.085, DARKRED, '#ff5a3c', -0.262, 0.0), row(8, 0.09, 0.3, 0.075, RED, GOLD, -0.285, 0.2), torus(0.12, 0.03, GOLD, (-0.32, 0, 0), X, 16, 6), ball((-0.33, 0, 0), 0.105, lambda p: mix('#a8f2d0', '#ffffff', sm((p[2]+0.03)/0.11)), None, 14, 9)]

# Galaxy: a night sky with a planet stuck on it --------------------------------------------------------------------------------------------
@rod('Galaxy')
def galaxy(put):
    b = rad(0.125, 0.034); rng = np.random.RandomState(11)
    def sky(p, *a): z = p[2]; q = math.atan2(p[1], p[0]); c = mix(mix('#1c1354', '#4b2ba6', sm((z-1)/2.6)), mix('#b44fd0', '#ffa9d8', sm((z-5.4)/2.6)), sm((z-3.4)/2.6)); return mix(c, '#5fd8ff', 0.42*sm((math.sin(z*2.3+q*2)*math.sin(z*1.1-q)-0.35)/0.4))
    put(tubez([(b(z), z) for z in np.linspace(0.7, LEN, 34)], sky, 10, angle=80))
    for i in range(58):
        z = 1.1+rng.rand()**1.35*6.6; a = rng.rand()*TAU; s = rng.uniform(0.018, 0.044)*(1.12-0.07*z); put(star(on(z, a, b(z)+s*0.15), s, ('#ffffff', '#bdf3ff', '#ffd9f2')[i % 3]), star(on(z, a, b(z)+s*0.2), s*1.1, ('#a8a8b0', '#6fa0aa', '#aa7f9a')[i % 3], 'glow'), at=z)
    ax = norm(V(0.34, -0.2, 1)); z0 = 1.6
    def bands(p, *a): h = float(np.dot(p-V(0, 0, z0), ax))/0.29; return mix(mix('#ff8f6b', '#ffd694', 0.5+0.5*math.sin(h*9)), '#e0609a', 0.55*sm((math.sin(h*5+1.2)-0.3)/0.4))
    put(ball((0, 0, z0), 0.29, bands, None, 20, 14), at=z0)
    band_ = lambda R, w, c0, c1, layer='body': turned(tubez([(R-w, -0.012), (R, -0.016), (R+w, -0.008), (R+w, 0.008), (R, 0.016), (R-w, 0.012), (R-w, -0.012)], lambda p, *a: mix(c0, c1, sm((math.hypot(p[0], p[1])-R+w)/(2*w))), 40, cap=False, layer=layer), ax, (0, 0, z0))
    r1, r2 = band_(0.44, 0.075, '#7ce8ff', '#c7a5ff'), band_(0.575, 0.03, '#ffb3e2', '#ffd694'); r1.fix = r2.fix = True; put(r1, r2, at=z0); q = turned(torus(0.62, 0.008, '#6f8fae', seg=40, sec=4, layer='glow'), ax, (0, 0, z0)); put(q, at=z0)
    z1 = 3.12; put(ball((0, 0, z1), 0.145, lambda p, *a: mix('#1f9aa8', '#b8fff0', sm((p[2]-z1+0.02)/0.14)), None, 14, 9), turned(torus(0.25, 0.012, '#c7a5ff', seg=26, sec=5), (-0.5, 0.25, 1), (0, 0, z1)), at=z1); o = norm(np.cross(V(-0.5, 0.25, 1), V(1, 1, 0))); put(ball(V(0, 0, z1)+o*0.25, 0.045, '#ffd694', None, 8, 6), at=z1)
    put(loft([on(2.0+4.4*t, 0.5+TAU*3.2*t, (0.1+0.1*sm(t/0.09))*(1-sm((t-0.35)/0.65))+0.05*sm((t-0.35)/0.65)) for t in np.linspace(0, 1, 74)], [0.013, 0.006], lambda p, u, a: mix('#7ce8ff', '#ff9bd2', u), None, 5, 74))
    put(tubez([(0.12, -1.24), (0.165, -1.16), (0.15, -1.0), (0.165, -0.4), (0.15, 0.1), (0.162, 0.5), (0.155, 0.95), (0.13, 1.02)], lambda p, *a: mix('#17113f', '#2a1f66', 0.5+0.5*math.sin(p[2]*7+math.atan2(p[1], p[0]))), 12, angle=70), [ring(z, 0.192, h, '#c7b6ff') for z, h in ((-1.06, 0.09), (0.58, 0.09), (1.05, 0.07))])
    S = [(on(z, a, 0.168), k) for z, a, k in ((-0.8, 0.9, 1), (-0.62, 1.5, .8), (-0.42, 1.2, 1.1), (-0.2, 1.8, .8), (-0.05, 1.3, 1), (0.2, 1.9, 1.1), (0.34, 1.2, .8))]
    put([ball(p, 0.03*k, '#f3eeff', None, 7, 5) for p, k in S], [loft([S[i][0], (S[i][0]+S[i+1][0])/2*V(1.03, 1.03, 1), S[i+1][0]], [0.009, 0.009], '#a99be8', None, 4, 5) for i in range(len(S)-1)])
    moon = [V(math.sin(t)*0.2, 0, -1.5-math.cos(t)*0.2) for t in np.linspace(-2.35, 2.35, 13)]; put(loft(moon, [0.004, 0.05, 0.075, 0.085, 0.075, 0.05, 0.004], lambda p, u, a: mix('#ffd36b', '#fff3c4', 0.5+0.5*math.sin(a)), None, 9, 24, up=(0, 1, 0)), star((0, 0, -1.44), 0.085, '#ffffff', slim=0.36), star((0, 0, -1.44), 0.09, '#a8a490', 'glow', 0.36), ball((0, 0, -1.26), 0.07, '#c7b6ff', None, 8, 6))
    put(seat('#6a55c8')); guides(put, b, '#8be9ff', '#6a55c8', first=2.7, thick=0.02, seg=14, more=lambda z, r, rr: ball((rr*0.92, -r-rr*0.95-rr*0.4, z), rr*0.2, '#ffd694', None, 7, 5))
@reel('Galaxy')
def galaxy_reel():
    def arm(a, i): P = [V(-0.27-0.02*math.sin(t*PI), math.sin(a+t*4.1)*(0.07+0.4*t), math.cos(a+t*4.1)*(0.07+0.4*t)) for t in np.linspace(0, 1, 14)]; return [loft(P, [0.05, 0.062, 0.05, 0.03, 0.01], lambda p, u, v: mix(mix('#fff3c4', '#ff9bd2', sm(u*3)), '#6fdcff', sm((u-0.35)/0.6)), None, 8, 26)]+[star(P[k]+V(-0.05, 0, 0), 0.028, '#ffffff') for k in (4, 7, 10, 12)]
    return [drum('#4b2ba6', '#1c1354', '#d9f8ff', '#c7b6ff', '#ff9bd2'), lathe([(0, -0.02), (0.36, -0.02), (0.38, 0), (0.0, 0.03)], '#241a62', (-0.245, 0, 0), X, 20), ringof(2, arm), torus(0.45, 0.02, '#8be9ff', (-0.25, 0, 0), X, 28, 6), ball((-0.29, 0, 0), (0.07, 0.095, 0.095), '#fff3c4', None, 12, 8), ball((-0.295, 0, 0), (0.07, 0.09, 0.09), '#b8a878', None, 12, 8, layer='glow')]

# Celestial: an ivory staff with real wings and a halo ---------------------------------------------------------------------------------------
IVORY, PALE = '#f3e8cf', '#c9ab6c'
@rod('Celestial')
def celestial(put):
    b = rad(0.118, 0.032); flute = lambda p, *a: mix(IVORY, PALE, (0.5+0.5*math.cos(math.atan2(p[1], p[0])*6))*0.75)
    put(tubez([(b(z), z) for z in np.linspace(0.7, LEN, 14)], flute, 12, angle=20))
    for z in (3.2, 4.2, 5.15, 6.05, 6.9): r = b(z); put(tubez([(r, z-0.1), (r+0.03, z-0.075), (r+0.012, z-0.04), (r+0.045, z), (r+0.012, z+0.04), (r+0.03, z+0.075), (r, z+0.1)], '#efae30', 12, angle=50), at=z)
    for s in (1, -1):
        bone = catmull([V(s*0.07, 0.09, 1.0), V(s*0.34, 0.17, 1.12), V(s*0.52, 0.22, 1.42), V(s*0.6, 0.24, 1.78)], 15); fan = lambda t: norm(V(s*(1.05-0.62*t), 0.1, -0.42+1.5*t))
        for n, off, L0, L1, w, c0, c1 in ((8, 0.0, 0.34, 0.86, 0.075, '#f8efdb', '#f2b94c'), (7, 0.035, 0.24, 0.52, 0.066, '#f8efdb', '#eecb86'), (6, 0.066, 0.14, 0.28, 0.056, '#efbf62', '#e39c22')):
            for i in range(n):
                t = i/(n-1); q = bone[int(round(t*14))]+V(0, off, 0); d = fan(t); L = L0+(L1-L0)*math.sin(0.35+t*1.15); put(blade([q-d*0.05, q+d*L*0.4+V(0, 0.016, 0), q+d*L*0.78, q+d*L+V(0, -0.03, 0)], [0.03, w, w*0.72, 0.0], (0, 1, 0), lambda p, u, v, c0=c0, c1=c1: mix(mix(c0, c1, sm((u-0.35)/0.6)), '#b8995a', 0.35*sm((0.25-abs(v))/0.25)*(1-u)), None, 0.022, 8, 4), at=1.35)
        put(loft(list(bone[::2])+[bone[-1]+fan(1)*0.05], [0.07, 0.062, 0.055, 0.05, 0.045, 0.04, 0.035, 0.03, 0.01], '#efae30', None, 8, 20), at=1.35)
    zh = 2.52; put(torus(0.34, 0.034, '#efae30', (0, 0, zh), seg=32, sec=7), torus(0.34, 0.036, '#8a6420', (0, 0, zh), seg=32, sec=5, sq=(0.75, 1.02), layer='glow'), [blade([on(zh, a, 0.35), on(zh, a, 0.35+L*0.5), on(zh, a, 0.35+L)], [0.05, 0.035, 0.0], (0, 0, 1), lambda p, u, v: mix('#efae30', '#ffdf8c', u), None, 0.03, 5, 3) for a, L in ((TAU*i/12, 0.2 if i % 2 == 0 else 0.11) for i in range(12))], [loft([on(zh-0.16, a, b(zh)*0.8), on(zh-0.06, a, 0.2), on(zh, a, 0.33)], [0.022, 0.018, 0.02], '#f2b94c', None, 6, 7) for a in (0.5, 0.5+TAU/3, 0.5+2*TAU/3)], at=zh)
    put(tubez([(0.12, -1.2), (0.165, -1.14), (0.15, -1.0), (0.162, -0.4), (0.15, 0.1), (0.16, 0.5), (0.15, 0.95), (0.13, 1.0)], lambda p, *a: mix('#efe2c6', '#c4ad80', 0.5+0.5*math.sin(p[2]*8)), 12, angle=70), [helix(-0.98, 0.52, 0.163, 0.163, s*3, 0.017, 0.017, '#efae30', 52, seg=4) for s in (1, -1)])
    for z in (-1.04, 0.58): put(ring(z, 0.2, 0.13, '#efae30'), [ball(on(z, TAU*i/6, 0.2), 0.034, '#8be9ff', None, 7, 5) for i in range(6)])
    c = V(0, 0, -1.46); put(ball(c, (0.15, 0.09, 0.15), lambda p: mix('#df8a1f', '#ffdf8c', sm((0.13-math.hypot(p[0], p[2]+1.46))/0.12)), None, 14, 9), [blade([c+V(math.sin(a), 0, math.cos(a))*0.12, c+V(math.sin(a+0.12), 0, math.cos(a+0.12))*(0.12+L*0.5), c+V(math.sin(a), 0, math.cos(a))*(0.12+L)], [0.05, 0.036, 0.0], (0, 1, 0), lambda p, u, v: mix('#efae30', '#ffd673', u), None, 0.035, 6, 3) for a, L in ((TAU*i/10+TAU/20, 0.2 if i % 2 else 0.13) for i in range(10))], tubez([(0.13, -1.2), (0.1, -1.28), (0.07, -1.34)], '#efae30', 10))
    put(seat('#e39c22')); guides(put, b, '#efae30', '#e39c22', first=2.7, more=lambda z, r, rr: [lathe([(rr*0.16, 0), (0.0, rr*0.62)], '#ffd673', (math.sin(a)*rr*1.05, -r-rr*0.95-math.cos(a)*rr*1.05, z), (PI/2, 0, a), 4) for a in (-0.75, 0, 0.75)])
@reel('Celestial')
def celestial_reel():
    ray = lambda a, i: blade([V(-0.262, math.sin(a)*0.2, math.cos(a)*0.2), V(-0.28, math.sin(a+0.05)*0.33, math.cos(a+0.05)*0.33), V(-0.262, math.sin(a)*(0.52 if i % 2 == 0 else 0.42), math.cos(a)*(0.52 if i % 2 == 0 else 0.42))], [0.055, 0.045, 0.0], (-1, 0, 0), lambda p, u, v: mix('#df8a1f', '#ffdf8c', sm(u*1.1)), None, 0.03, 6, 3)
    return [drum(IVORY, '#c98a1b', '#ffdf8c', '#efae30', '#8be9ff'), lathe([(0, -0.035), (0.28, -0.035), (0.32, 0), (0.0, 0.03)], '#efae30', (-0.255, 0, 0), X, 20), ringof(14, ray), torus(0.2, 0.024, '#f8efdb', (-0.3, 0, 0), X, 22, 6), ball((-0.295, 0, 0), (0.07, 0.13, 0.13), lambda p: mix('#efae30', '#ffe9a6', sm((0.13-math.hypot(p[1], p[2]))/0.1)), None, 14, 8), ball((-0.3, 0, 0), (0.07, 0.1, 0.1), '#8c7030', None, 12, 8, layer='glow')]

# Leviathan: the spine of something that lived below the light, and its eye is still open ----------------------------------------------------
BONE, INK, TEAL = '#e4ecd2', '#0c2b38', '#1b6872'
@rod('Leviathan')
def leviathan(put):
    b = rad(0.125, 0.034); put(tubez([(b(z), z) for z in np.linspace(0.7, LEN, 26)], lambda p, *a: mix(mix(INK, TEAL, sm((p[2]-2)/3.4)), '#6fe0d0', sm((p[2]-6)/2.4)), 9, angle=80))
    for i in range(16):
        z = 2.08+i*0.31; s = 1-i*0.045; r = b(z); bc = lambda p, *a: mix('#8fa79a', BONE, sm((p[1]+0.1)/0.16))
        put(tubez([(r, z-0.09*s), (r+0.05*s, z-0.055*s), (r+0.022*s, z), (r+0.05*s, z+0.055*s), (r, z+0.09*s)], bc, 9, angle=60), loft([(0, r*0.6, z), (0, r+0.13*s, z-0.05*s), (0, r+0.3*s, z-0.2*s)], [(0.035*s, 0.05*s, 0.05*s), (0.024*s, 0.036*s, 0.036*s), 0.004], lambda p, u, a: mix('#c6d4bd', '#ffffff', u), None, 6, 7), [loft([(q*r*0.6, 0, z), (q*(r+0.09*s), 0.02, z-0.02*s), (q*(r+0.16*s), 0.03, z-0.1*s)], [0.028*s, 0.02*s, 0.004], BONE, None, 5, 6) for q in (1, -1)], at=z)
        if i % 2 == 0: put([ball((q*(r+0.004)*0.8, r*0.62, z+0.155), 0.03*s, '#7dfff0', None, 7, 5) for q in (1, -1)], [ball((q*(r+0.004)*0.8, r*0.62, z+0.155), 0.032*s, '#1f9aa0', None, 7, 5, layer='glow') for q in (1, -1)], at=z)
    # the head of the grip: dark skin, a brow of thorns, one eye turned to the angler
    n, m = 15, 14; put(loft([(0, 0, 0.72), (0, 0.02, 0.98), (0, 0.05, 1.3), (0, 0.03, 1.66), (0, 0, 1.96)], [(0.15, 0.15, 0.15), (0.2, 0.19, 0.18), (0.25, 0.2, 0.2), (0.2, 0.16, 0.17), (0.125, 0.125, 0.125)], '#0a222d', None, m, n, up=(0, 1, 0), angle=80), at=1.35)
    side, top, low = (lambda z, v=v: float(np.interp(z, [0.72, 0.98, 1.3, 1.66, 1.96], v)) for v in ((0.15, 0.2, 0.25, 0.2, 0.125), (0.15, 0.21, 0.25, 0.19, 0.125), (-0.15, -0.16, -0.15, -0.14, -0.125)))
    put(scaled(np.arange(1.92, 0.76, -0.118), 13, 0.118, lambda z, a, h: V(math.cos(a)*(side(z)+h), math.sin(a)*((top(z)-low(z))/2+h)+(top(z)+low(z))/2, z), lambda z, a: ('#0c2b38', '#2b8790')), at=1.35)
    put(cat_eye((0, 0.18, 1.34), 0.19, (0, 1, 0.1), (0, 0, 1), '#ffd23f', '#08141a', '#c8f5e4', '#0c2b38', 0.8), at=1.35)
    put([loft([V(math.cos(a)*0.2, 0.17+0.02*math.cos(2*a), 1.34+math.sin(a)*0.2) for a in np.linspace(a0, a1, 9)], [0.02, 0.06, 0.068, 0.06, 0.02], lambda p, u, a: mix('#123c48', '#2a8088', 0.5+0.5*math.sin(a)), None, 8, 16, up=(0, 1, 0)) for a0, a1 in ((0.05, PI-0.05), (PI+0.05, TAU-0.05))], at=1.35)
    put([loft([V(math.cos(a)*0.24, 0.17, 1.34+math.sin(a)*0.24), V(math.cos(a)*0.34, 0.24, 1.34+math.sin(a)*0.33), V(math.cos(a)*0.42, 0.36, 1.34+math.sin(a)*0.38)], [0.036, 0.024, 0.004], lambda p, u, v: mix('#2a8088', BONE, sm(u*1.5)), None, 6, 7) for a in (0.45, 1.0, PI-1.0, PI-0.45, -0.5, PI+0.5)], at=1.35)
    skin = lambda p, u, a: mix(mix('#155060', '#2f97a0', 0.5+0.5*math.sin(a+1)), '#ffb3c6', 0.0)
    def tentacle(P, w, at, n=30, cups=8, side=1):
        Q = catmull([V(*p) for p in P], n); put(loft(P, w, skin, None, 9, n), at=at); mid = sum(Q)/len(Q)
        for k in range(cups): i = int(3+(n-6)*k/cups); d = norm(mid-Q[i]); R_ = float(np.interp(i/(n-1), np.linspace(0, 1, len(w)), w)); d = norm(d-norm(Q[i+1]-Q[i-1])*np.dot(d, norm(Q[i+1]-Q[i-1]))); put(ball(Q[i]+d*R_*0.82, R_*0.46+0.004, '#ffc4cf', None, 7, 5), at=at)
    for s in (1, -1): tentacle([(s*0.1, 0.02, 1.02), (s*0.34, 0.02, 1.1), (s*0.58, 0.06, 1.36), (s*0.66, 0.12, 1.74), (s*0.52, 0.16, 2.04), (s*0.33, 0.16, 1.98), (s*0.32, 0.13, 1.78), (s*0.43, 0.12, 1.74)], [0.1, 0.09, 0.078, 0.064, 0.05, 0.038, 0.027, 0.012], 1.35, 34, 9)
    for a in (1.57, 3.6, 5.8): o = V(math.cos(a), math.sin(a), 0); tentacle([V(0, 0, -1.2)+o*0.06, V(0, 0, -1.42)+o*0.16, V(0, 0, -1.62)+o*0.36, V(0, 0, -1.56)+o*0.54, V(0, 0, -1.4)+o*0.5, V(0, 0, -1.42)+o*0.4], [0.085, 0.074, 0.056, 0.042, 0.028, 0.01], -1.2, 24, 6)
    put(loft([(0, 0.12, 1.82), (0, 0.46, 2.12), (0, 0.78, 2.3), (0, 0.98, 2.2), (0, 1.02, 2.02)], [0.05, 0.034, 0.026, 0.02, 0.018], lambda p, u, a: mix('#155060', '#2f97a0', u), None, 7, 20), ball((0, 1.02, 1.9), (0.1, 0.1, 0.12), lambda p: mix('#3fe0d0', '#f2fff0', sm((p[2]-1.84)/0.14)), None, 12, 8), ball((0, 1.02, 1.9), (0.104, 0.104, 0.124), lambda p: mix('#158f98', '#8fb0a0', sm((p[2]-1.84)/0.14)), None, 12, 8, layer='glow'), [blade([V(math.cos(a)*0.05, 1.02+math.sin(a)*0.05, 2.0), V(math.cos(a)*0.12, 1.02+math.sin(a)*0.12, 1.96), V(math.cos(a)*0.13, 1.02+math.sin(a)*0.13, 1.84)], [0.03, 0.035, 0.0], (math.cos(a), math.sin(a), 0.4), '#1b6872', None, 0.014, 5, 3) for a in ringof(5, lambda a, i: a)], at=1.9)
    put(tubez([(0.13, -1.26), (0.152, -1.18), (0.156, -0.4), (0.15, 0.2), (0.156, 0.75)], '#0a222d', 12), scaled(np.arange(0.5, -0.94, -0.118), 9, 0.118, lambda z, a, h: on(z, a, 0.155+h), lambda z, a: ('#0f2a36', '#236a76')), [tubez([(0.16, z-0.06), (0.205, z-0.03), (0.18, z), (0.205, z+0.03), (0.16, z+0.06)], BONE, 12) for z in (-1.02, 0.58)])
    put(seat('#164653', 0.08)); guides(put, b, BONE, '#164653', first=2.7, thick=0.03, more=lambda z, r, rr: [lathe([(rr*0.17, 0), (0.0, rr*0.75)], '#ffffff', (math.sin(a)*rr*0.98, -r-rr*0.95-math.cos(a)*rr*0.98, z), (PI/2, 0, a), 5) for a in (-0.7, 0.7)])
@reel('Leviathan')
def leviathan_reel():  # a round mouth: teeth lean in over a cold light
    tooth = lambda a, i: loft([V(-0.25, math.sin(a)*0.41, math.cos(a)*0.41), V(-0.335, math.sin(a)*0.34, math.cos(a)*0.34), V(-0.335, math.sin(a)*(0.17 if i % 2 else 0.22), math.cos(a)*(0.17 if i % 2 else 0.22))], [0.052, 0.04, 0.005], lambda p, u, v: mix('#c6d4bd', '#ffffff', sm(u*1.4)), None, 7, 8)
    return [drum('#164653', INK, '#b8fff0', BONE, '#1b6872'), torus(0.4, 0.075, lambda p: mix('#123c48', '#2a8088', sm((-p[0]-0.2)/0.12)), (-0.25, 0, 0), X, 24, 8), lathe([(0, -0.02), (0.36, -0.02), (0.36, 0.02), (0, 0.02)], '#081c26', (-0.25, 0, 0), X, 18), ringof(11, tooth), ball((-0.27, 0, 0), (0.05, 0.13, 0.13), '#5ff5e4', None, 12, 8), ball((-0.276, 0, 0), (0.05, 0.12, 0.12), '#158f98', None, 12, 8, layer='glow'), ringof(7, lambda a, i: ball((-0.31, math.sin(a+0.2)*0.43, math.cos(a+0.2)*0.43), 0.03, '#7dfff0', None, 6, 4))]

# The four rods of the first game keep their shape and colours; their grips were bare next to the new ones -----------------------------------
def cog(at, R, n, h, c, tooth, hub, d=(0, 0, 1)):
    ps = [torus(R*0.86, R*0.14, c, seg=max(16, n*2), sec=6, sq=(1, h/(R*0.28)), angle=40), lathe([(R*0.3, -h*0.6), (R*0.34, 0), (R*0.3, h*0.6)], hub, seg=10)]
    ps += ringof(n, lambda a, i: box((R*0.24, R*0.3, h*0.9), tooth, R*0.05, (math.cos(a)*R*1.06, math.sin(a)*R*1.06, 0), (0, 0, a))); ps += ringof(4, lambda a, i: loft([(math.cos(a)*R*0.25, math.sin(a)*R*0.25, 0), (math.cos(a)*R*0.8, math.sin(a)*R*0.8, 0)], [h*0.34, h*0.34], c, None, 6, 4))
    return [turned(p, d, at) for p in ps]
@richer('Copperwheel')
def copperwheel(put):
    put(cog((0, 0, 1.46), 0.3, 11, 0.1, '#d77f45', '#f0a265', '#8a4f2c'), cog((0.41, 0.09, 1.46), 0.135, 7, 0.08, '#e8b45a', '#ffd98a', '#8a4f2c'), loft([(0.09, 0.02, 1.3), (0.26, 0.06, 1.3), (0.41, 0.09, 1.34)], [0.035, 0.034, 0.04], '#3c4f52', None, 7, 7), cyl(0.03, 0.03, 0.24, '#3c4f52', (0.41, 0.09, 1.32), seg=8), at=1.46)
    put(twine(-0.62, -0.02, 0.183, '#4c6468', '#26363a', 11, 12), [ring(z, 0.192, 0.06, '#f0a265') for z in (-0.65, 0.01)], [ball(on(0.8, TAU*i/8, 0.18), 0.026, '#ffd9a8', None, 6, 4) for i in range(8)])
    put(torus(0.155, 0.034, '#f0a265', (0, 0, -1.45), seg=20, sec=6), ringof(6, lambda a, i: loft([(0, 0, -1.45), (math.cos(a)*0.15, math.sin(a)*0.15, -1.45)], [0.022, 0.022], '#f0a265', None, 6, 4)), ball((0, 0, -1.46), 0.055, '#ffd9a8', None, 8, 6))
@richer('Lantern')
def lantern(put):
    put(twine(-0.34, 0.26, 0.172, '#e6efb0', '#7f9a4c', 12, 11), [ring(z, 0.21, 0.09, '#e3b455') for z in (-0.44, 0.34)], [ring(z, 0.19, 0.07, '#e3b455') for z in (-1.02, 0.98)])
    put(ball((0, 0, 1.62), (0.206, 0.206, 0.256), '#b39a48', None, 12, 8, layer='glow'), at=1.62)
    for z, a in ((2.2, 0.6), (2.75, 2.4), (3.6, 1.3), (4.4, 2.9), (5.3, 0.3)): r = 0.15-0.012*z; put(loft([on(z-0.1, a, r*0.6), on(z, a, r+0.05), on(z+0.05, a, r+0.1)], [0.012, 0.01], '#35533a', None, 5, 5), ball(on(z+0.06, a, r+0.12), 0.036, '#fff3b8', None, 7, 5), ball(on(z+0.06, a, r+0.12), 0.039, '#b39a48', None, 7, 5, layer='glow'), at=z)
    lc = leafcol('#3f8a46', '#7cc36a', '#d9f08a'); put([blade([on(-1.24, a, 0.1), on(-1.44, a, 0.24), on(-1.72, a, 0.2)], [0.05, 0.1, 0.0], (math.cos(a), math.sin(a), 0.2), lc, None, 0.03, 8, 4) for a in (0.3, 0.3+TAU/3, 0.3+2*TAU/3)], ball((0, 0, -1.36), (0.11, 0.11, 0.14), '#fff3b8', None, 10, 7), ball((0, 0, -1.36), (0.113, 0.113, 0.143), '#b39a48', None, 10, 7, layer='glow'))
@richer('Stormglass')
def stormglass(put):
    for a0 in (0.2, 0.2+TAU/3, 0.2+2*TAU/3):
        P = [on(z, a0+da, 0.182-0.012*abs(z+0.4)) for z, da in ((0.42, 0.22), (0.06, -0.24), (0.0, 0.2), (-0.42, -0.22), (-0.48, 0.24), (-0.9, -0.1))]
        for i in range(5): put(loft([P[i], (P[i]+P[i+1])/2, P[i+1]], [0.024-0.003*i, 0.021-0.003*i], '#9fe8ff', None, 5, 4), loft([P[i]*V(1.03, 1.03, 1), (P[i]+P[i+1])/2*V(1.03, 1.03, 1), P[i+1]*V(1.03, 1.03, 1)], [0.018-0.002*i, 0.016-0.002*i], '#3a93b0', None, 5, 4, layer='glow'))
    put([ring(z, 0.2, 0.09, '#f1a35c') for z in (-1.04, 0.56)], [ball(on(z, TAU*i/6, 0.2), 0.024, '#ffe0b8', None, 6, 4) for z in (-1.04, 0.56) for i in range(6)])
    put(ball((0, 0, -1.58), 0.15, lambda p: mix('#2f79c4', '#d9fbff', sm((p[2]+1.72)/0.26)), None, 14, 9), ringof(4, lambda a, i: loft([on(-1.3, a, 0.13), on(-1.5, a, 0.19), on(-1.66, a, 0.15), on(-1.76, a, 0.05)], [0.036, 0.034, 0.028, 0.012], '#f1a35c', None, 6, 9)))
@richer('Prism')
def prism(put):
    put([helix(-0.92, 0.42, 0.172, 0.176, t*2.5, 0.016, 0.016, '#ffd76b', 46, seg=4) for t in (1, -1)])
    for z, R in ((-1.0, 0.19), (0.52, 0.2)): put(ring(z, R, 0.12, '#ffd76b', 12), [turned(cut(lathe([(0, -0.055), (0.04, 0), (0, 0.055)], '#ffffff', seg=4), (c, '#ffffff', c, mix(c, '#5a55b0', 0.35)), 4), (0, 0, 1), on(z, TAU*i/6, R+0.004)) for i, c in enumerate(('#7fe9f7', '#ff9bd6', '#b7a6ff')*2)])
    put([shard(on(-1.3, a, 0.1), V(math.cos(a)*0.75, math.sin(a)*0.75, -1), L, 0.06, (c, '#ffffff', mix(c, '#8f86e0', 0.4)), 5, a) for a, L, c in ((0.4, 0.34, '#aef7ff'), (2.5, 0.3, '#ffc4ef'), (4.5, 0.32, '#ffe59a'))])
# faces for the reels of the older rods: a firefly on leaves, a storm in a porthole, one cut stone
@faced('Lantern')
def lantern_face():
    at = lambda x, a, r: V(x, math.sin(a)*r, math.cos(a)*r); lc = leafcol('#3f8a46', '#86c862', '#dcef8c')
    return [lathe([(0.0, -0.02), (0.29, -0.02), (0.325, 0.0), (0.0, 0.03)], '#24452f', (-0.25, 0, 0), X, 18), ringof(8, lambda a, i: blade([at(-0.268, a, 0.08), at(-0.312, a+0.05, 0.2), at(-0.272, a, 0.325)], [0.03, 0.078, 0.0], (-1, 0, 0), lc, None, 0.024, 8, 4)),
        torus(0.105, 0.024, '#e3b455', (-0.3, 0, 0), X, 18, 6), ball((-0.3, 0, 0), (0.055, 0.09, 0.09), '#fff3b8', None, 12, 7), ball((-0.303, 0, 0), (0.055, 0.092, 0.092), '#b39a48', None, 12, 7, layer='glow')]
@faced('Stormglass')
def stormglass_face():
    P = [V(-0.285, 0.07, 0.25), V(-0.285, -0.075, 0.03), V(-0.285, 0.065, 0.0), V(-0.285, -0.06, -0.26)]; w = ((0.018, 0.042), (0.042, 0.042), (0.042, 0.006)); lift = V(-0.012, 0, 0)
    return [lathe([(0.0, -0.028), (0.24, -0.02), (0.3, -0.036), (0.325, 0.0), (0.0, 0.03)], lambda p: mix('#4b6a9c', '#1c2942', sm(math.hypot(p[1], p[2])/0.24)), (-0.25, 0, 0), X, 20), torus(0.305, 0.026, '#f1a35c', (-0.275, 0, 0), X, 26, 6), ringof(8, lambda a, i: ball((-0.292, math.sin(a)*0.305, math.cos(a)*0.305), 0.027, '#ffe0b8', None, 6, 4)),
        [loft([P[i], (P[i]+P[i+1])/2, P[i+1]], list(w[i]), '#b9f0ff', None, 6, 5) for i in range(3)], [loft([P[i]+lift, (P[i]+P[i+1])/2+lift, P[i+1]+lift], [w[i][0]*0.86, w[i][1]*0.86], '#3a93b0', None, 6, 5, layer='glow') for i in range(3)]]
@faced('Prism')
def prism_face():
    return [cut(lathe([(0.0, -0.13), (0.12, -0.125), (0.21, -0.085), (0.3, -0.02), (0.31, 0.0), (0.0, 0.02)], '#ffffff', (-0.285, 0, 0), X, 8), ('#7fdbe8', '#f4a6d8', '#a999f2', '#d6f7ff', '#ffd98a'), 8, 2), torus(0.315, 0.03, '#ffd76b', (-0.285, 0, 0), X, 24, 6),
        ringof(8, lambda a, i: ball((-0.3, math.sin(a+TAU/16)*0.315, math.cos(a+TAU/16)*0.315), 0.03, '#fff0b8', None, 6, 4))]

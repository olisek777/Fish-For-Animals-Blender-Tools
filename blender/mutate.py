# What a mutation grows on an animal and what floats around it. Everything stands on its own origin and grows along +Z, one unit high,
# so the game can plant it on any back (the game source). Colours are painted in; tones that change with the look stay white.
import math, numpy as np
from kit import *
from lucky import facets, LIGHT, TAU, small as flat
ALL = {}
def reg(name):
    def d(f): ALL[name] = lambda: f(name); return f
    return d
def M(name, *parts, view=(0.62, 28, 14)):
    m = Model(name)
    def put(p):
        if isinstance(p, (list, tuple)): [put(q) for q in p]
        elif p is not None: m.add(p)
    [put(p) for p in parts]; m.view = [(V(0, 0, 0.45), *view)]; return m
def aim(p, tip, at=(0, 0, 0)):
    q = Vector((0, 0, 1)).rotation_difference(Vector(norm(tip))); p.V = p.V@np.array(q.to_matrix()).T+V(*at); return p
def cut(p, dark, base, light, foot=None):
    """Flat facets; `foot` is the tone the stone has where it leaves the body."""
    facets(p, dark, base, light)
    if foot is not None:
        for i, f in enumerate(p.F): z = float(np.mean(p.V[list(f)][:, 2])); p.FC[i] = mix(foot, p.FC[i], sm(z/0.32))
    return p
def stone(h, w, tip, at, seg=6, twist=0.0, sharp=0.72):
    p = lathe([(w*0.62, 0), (w, h*0.18), (w*0.94, h*sharp), (w*0.2, h*0.96), (0, h)], '#FFFFFF', seg=seg); a = twist; c, s = math.cos(a), math.sin(a); x, y = p.V[:, 0].copy(), p.V[:, 1].copy()
    p.V[:, 0], p.V[:, 1] = x*c-y*s, x*s+y*c; k = (p.V[:, 2] > h*0.5)[:, None]; p.V += k*np.array([[w*0.16, -w*0.1, 0]]); return aim(p, tip, at)
@reg('MutCrystal')
def crystal(n):
    L = ((1.0, 0.17, (0.05, 0.0, 1), (0, 0, -0.06), 0.2), (0.62, 0.125, (0.62, 0.15, 1), (0.1, 0.02, -0.04), 0.9), (0.5, 0.11, (-0.6, -0.25, 1), (-0.1, -0.03, -0.04), 0.4), (0.36, 0.085, (-0.15, 0.75, 1), (0, 0.1, -0.04), 0.1), (0.3, 0.07, (0.2, -0.85, 1), (0.02, -0.1, -0.04), 0.6))
    return M(n, [cut(stone(h, w, t, a, 6, k), '#5C9BEA', '#BFE4FF', '#FFFFFF', '#7FB6F2') for h, w, t, a, k in L])
@reg('MutIce')
def ice(n):
    ps = []
    for h, w, t, a in ((1.0, 0.15, (0.1, 0.05, 1), (0, 0, 0)), (0.7, 0.12, (0.45, 0.2, 1), (0.13, 0.03, 0)), (0.78, 0.12, (-0.4, 0.1, 1), (-0.13, 0, 0)), (0.45, 0.1, (0.1, -0.6, 1), (0.03, -0.12, 0)), (0.4, 0.09, (-0.1, 0.7, 1), (-0.02, 0.13, 0))):
        p = lathe([(w, -0.05), (w*0.86, h*0.22), (w*0.6, h*0.55), (w*0.26, h*0.85), (0, h)], '#FFFFFF', seg=5); aim(p, t, a); facets(p, '#3E8FD0', '#9FDCF7', '#F6FEFF')
        for i, f in enumerate(p.F): z = float(np.mean(p.V[list(f)][:, 2])); p.FC[i] = mix(p.FC[i], '#FFFFFF', 0.75*sm((z-0.34*h)/(0.5*h)))
        ps.append(p)
    snow = puff((0.52, 0.5, 0.2), lambda p, *a: mix('#BFE6F6', '#FFFFFF', sm((p[2]+0.02)/0.09)), 4, 2, (0, 0, 0.02), 0.22); return M(n, ps, snow)
@reg('MutRock')
def rock_(n):
    ps, gl = [], []
    for h, w, t, a, s in ((1.0, 0.24, (0.12, 0.35, 1), (0, 0, -0.06), 1), (0.6, 0.19, (0.65, 0.1, 1), (0.16, -0.04, -0.05), 2), (0.52, 0.18, (-0.6, 0.3, 1), (-0.16, 0.02, -0.05), 3), (0.34, 0.14, (0, -0.7, 1), (0, -0.17, -0.04), 4)):
        r = np.random.RandomState(s); p = lathe([(w, 0), (w*0.94, h*0.22), (w*0.7, h*0.5), (w*0.46, h*0.76), (0, h)], '#FFFFFF', seg=6); k = len(p.V); p.V[:, :2] *= (1+0.22*r.uniform(-1, 1, k))[:, None]; aim(p, t, a); facets(p, '#120908', '#33201C', '#6B4A3E'); ps.append(p)
        q = lathe([(w*1.12, h*0.02), (w*1.2, h*0.1), (w*1.02, h*0.2)], lambda p, *a: mix('#FFE27A', '#FF6A12', sm(p[2]/0.2)), seg=6, cap=False, layer='glow'); gl.append(aim(q, t, a))
    return M(n, ps, gl)
@reg('MutWisp')
def wisp(n):  # a tongue of dark fire, curling over at the tip
    def col(p, u=0, v=0): return mix(mix('#14062C', '#5A22B0', sm(u*1.9)), '#C98CFF', sm((u-0.45)/0.5))
    ps = [blade([(0, 0.02, -0.05), (0.03, 0.05, 0.28), (-0.02, 0.2, 0.62), (0.03, 0.46, 0.86), (0, 0.66, 0.84)], [0.13, 0.2, 0.15, 0.07, 0.0], (1, 0, 0), col, None, 0.12, 12, 5)]
    ps.append(blade([(0.02, -0.06, -0.05), (0.02, -0.03, 0.2), (0.0, 0.1, 0.45), (0, 0.24, 0.56)], [0.09, 0.12, 0.07, 0.0], (1, 0, 0), col, None, 0.1, 9, 5)); return M(n, ps, view=(0.62, 80, 8))
@reg('MutPolyp')
def polyp(n):  # a stalk with a lamp, and a collar of small ones
    st, gl = [], []
    for h, t, a, r in ((0.78, (0.1, 0.18, 1), (0, 0, -0.05), 0.15), (0.5, (0.65, 0.1, 1), (0.1, 0, -0.05), 0.105), (0.44, (-0.6, -0.1, 1), (-0.1, 0, -0.05), 0.1), (0.34, (0.1, -0.75, 1), (0, -0.09, -0.05), 0.085)):
        d = norm(t); e = V(*a)+d*h; st.append(loft([V(*a), V(*a)+d*h*0.5+V(0.03, 0, 0.02), e], [r*0.55, r*0.3, r*0.42], lambda p, *b: mix('#04222C', '#1A8E90', sm(p[2]/0.7)), None, 7, 8)); st.append(torus(r*0.62, r*0.2, '#0E5A62', seg=12, sec=6)); aim(st[-1], d, e-d*r*0.25)
        gl.append(ball(e+d*r*0.62, r, lambda p, *b: rgb('#8CFFEA'), None, 12, 8, layer='glow'))
    return M(n, st, gl)
@reg('MutSpark')
def spark(n):  # four long rays and four short ones, seen the same from every side
    pts = []
    for i in range(8): a = TAU*i/8; r = 0.5 if i % 2 == 0 else 0.1; pts.append((math.sin(a)*r, math.cos(a)*r*1.0))
    P = [V(x, 0, z) for x, z in pts]; k = 8; VV = [V(0, -0.09, 0), V(0, 0.09, 0)]+P; F = [q for i in range(k) for q in ((0, 2+(i+1) % k, 2+i), (1, 2+i, 2+(i+1) % k))]
    p = Part(VV, F, np.ones((k+2, 3)), angle=20); p.fix = True; return M(n, p, view=(0.6, 20, 10))
@reg('MutFlake')
def flake(n):
    ps = []
    for i in range(6):
        a = TAU*i/6; u, s = V(math.sin(a), 0, math.cos(a)), V(math.cos(a), 0, -math.sin(a)); ps.append(blade([u*0.03, u*0.28, u*0.5], [0.035, 0.03, 0.012], (0, 1, 0), '#F4FDFF', None, 0.03, 4, 3))
        for w in (1, -1): ps.append(blade([u*0.27, u*0.38+s*w*0.12], [0.026, 0.01], (0, 1, 0), '#DDF5FF', None, 0.024, 3, 3))
    return M(n, ps, ball((0, 0, 0), (0.07, 0.04, 0.07), '#FFFFFF', None, 8, 5), view=(0.6, 20, 10))
@reg('MutEmber')
def ember(n): return M(n, [ball((0, 0, 0), (0.3, 0.26, 0.42), '#FFFFFF', None, 5, 4)], view=(0.6, 20, 10))
@reg('MutPuff')
def puff_(n): return M(n, puff((1.0, 0.86, 0.74), lambda p, *a: mix('#D6DAE8', '#FFFFFF', sm((p[2]+0.35)/0.6)), 8, 3, (0, 0, 0), 0.34), view=(0.8, 20, 10))
@reg('MutPlanet')
def planet(n):
    def skin(p, *a): b = 0.5+0.5*math.sin(p[2]*22+1.5*math.sin(p[0]*7)); return mix(mix('#5A2FB8', '#C86BFF', b), '#FFE3FA', 0.55*sm((float(np.dot(norm(p), LIGHT))-0.35)/0.5))
    b = ball((0, 0, 0), 0.3, skin, None, 18, 12); r = torus(0.45, 0.05, lambda p, *a: mix('#FFC46B', '#FFF1CF', sm((math.hypot(p[0], p[1])-0.4)/0.1)), seg=30, sec=6, sq=(1.5, 0.22)); r.xf((0.42, 0.24, 0)); return M(n, b, r, view=(0.75, 20, 10))
@reg('MutHalo')
def halo(n):  # lies flat, radius 1: two rings, twelve rays, twelve drops
    G = lambda p, *a: mix(mix('#A8660C', '#FFC93A', sm((p[2]+0.05)/0.08)), '#FFF6C8', 0.8*sm((p[2]-0.015)/0.03)); ps = [torus(0.74, 0.05, G, seg=48, sec=8), torus(0.92, 0.028, G, seg=48, sec=6)]
    for i in range(12):
        a = TAU*i/12; u, s = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0); far = 1.36 if i % 3 == 0 else 1.14; w = 0.075 if i % 3 == 0 else 0.05
        ps.append(blade([u*0.9, u*(0.9+(far-0.9)*0.4), u*far], [w*0.6, w, 0.004], (0, 0, 1), G, None, 0.05, 6, 3)); b = a+TAU/24; ps.append(ball(V(math.cos(b), math.sin(b), 0)*0.83, 0.036, '#FFF9DE', None, 8, 6))
    return M(n, ps, view=(1.3, 20, 35))

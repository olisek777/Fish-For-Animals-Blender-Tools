"""The shape far out on the river (client/Omen): neck and head, a rolling coil, a tail. Pale, because the game tints it with the haze."""
import tk, math
from tk import *
from kit import *
_loft = loft
def loft(pts, radii, *a, **k): return _loft(pts, [(*r, r[1]) if hasattr(r, '__len__') and len(r) == 2 else r for r in radii], *a, **k)
A, B, D = '#FFFFFF', '#D3DEE2', '#A9BAC2'
def body(pts, radii, n, seg=12):
    P = catmull([V(*p) for p in pts], n) if len(pts) != n else [V(*p) for p in pts]
    return loft(pts, radii, lambda p, u, a: mix(B, A, 0.5+0.5*math.sin(a)) if math.sin(a) > -0.35 else rgb('#EAF2F2'), None, 8 if tk.LOW else seg, n)
def comb(pts, up, sizes, lean=0.5, t=0.3):  # a row of wave-shaped fins along the back
    P = [V(*p) for p in catmull([V(*p) for p in pts], len(sizes)*2+1)]; ps = []
    for i, s in enumerate(sizes):
        a, c, b = P[i*2], P[i*2+1], P[min(i*2+2, len(P)-1)]; d = norm(b-a); u = norm(V(*up)-d*float(np.dot(V(*up), d))) if np.linalg.norm(np.cross(d, V(*up))) > 0.2 else norm(V(0, 1, 0.2))
        tip = c+u*s*1.7-d*s*lean*-1.0; n = np.cross(d, u); W = max(0.5, s*0.75)
        VV = [a+n*t-d*0.1, a-n*t-d*0.1, b+d*W*0.2+n*t, b+d*W*0.2-n*t, tip, c+u*s*0.75-d*W*0.35+n*t*0.7, c+u*s*0.75-d*W*0.35-n*t*0.7]; F = [(0, 2, 4, 5), (1, 6, 4, 3), (0, 5, 6, 1), (5, 4, 6), (2, 3, 4)]
        p = Part(VV, F, np.array([rgb(D)]*4+[rgb(A)]+[rgb(B)]*2), angle=25); p.fix = True; ps.append(p)
    return ps
@reg('OmenHead')
def head(n='OmenHead'):
    N = [(0, 5.5, -9), (0, 3.4, -2), (0, 0.2, 5), (0, 0.4, 11), (0, 2.6, 16.5), (0, 1.8, 21), (0, -1.8, 23.6)]
    ps = [body(N, [3.7, 3.4, 2.8, 2.3, 1.95, 1.7, 1.65], 20, 12)]
    skull = loft([(0, -0.6, 23.4), (0, -3.0, 24.4), (0, -5.4, 24.2), (0, -8.0, 23.1), (0, -10.2, 22.3), (0, -11.0, 22.1)], [(1.7, 1.7), (2.15, 1.9), (1.75, 1.45), (1.25, 0.95), (0.95, 0.75), (0.3, 0.3)], lambda p, u, a: mix(B, A, 0.5+0.5*math.sin(a)), None, 12, 11)
    jaw = loft([(0, -2.2, 22.6), (0, -4.8, 21.7), (0, -7.4, 20.6), (0, -9.3, 20.0)], [(1.35, 0.7), (1.15, 0.55), (0.85, 0.45), (0.2, 0.2)], lambda p, u, a: rgb('#E4EEEE'), None, 9, 8); ps += [skull, jaw]
    for s in (-1, 1):
        ps += [loft([(s*1.2, -1.6, 25.6), (s*2.2, 1.2, 27.6), (s*2.6, 4.6, 28.4), (s*2.2, 7.6, 30.2)], [0.62, 0.5, 0.32, 0.05], rgb(D), None, 7, 9), loft([(s*1.7, -1.0, 24.2), (s*3.2, 1.4, 24.6), (s*3.9, 4.0, 25.8)], [0.45, 0.32, 0.05], rgb(D), None, 6, 7),
               loft([(s*0.9, -9.4, 22.6), (s*2.6, -10.6, 21.4), (s*3.6, -8.4, 18.6), (s*3.2, -6.4, 15.0)], [0.2, 0.17, 0.12, 0.03], rgb(B), None, 5, 12), ball((s*1.62, -4.2, 24.6), (0.34, 0.5, 0.42), '#F7E7A8', None, 8, 6)]
    ps += comb([(0, 7.4, -2), (0, 3.3, 5), (0, 3.1, 11), (0, 4.9, 16.5), (0, 3.9, 21.5), (0, 0.4, 26)], (0, 1, 0.35), [4.6, 2.8, 4.2, 2.6, 3.8, 2.6, 3.4])
    for s in (-1, 1):  # folded wing, a wave that lies along the neck
        w = loft([(s*3.0, 2.6, -3), (s*6.4, 4.0, 5.5), (s*8.2, 8.0, 10.5), (s*8.0, 13.5, 9.6)], [(0.5, 2.7), (0.42, 3.5), (0.3, 2.7), (0.08, 0.2)], lambda p, u, a: mix(B, A, u), None, 8, 12); ps.append(w)
    return T('OmenHead', ps, floor=None, reach=7)
@reg('OmenHump')
def hump(name='OmenHump'):
    P = [(0, 11.0*math.cos(a), 11.0*math.sin(a)*1.02) for a in np.linspace(-0.45, math.pi+0.45, 9)]; n = 20
    ps = [body(P, [2.7, 2.95, 3.15, 3.25, 3.3, 3.25, 3.1, 2.85, 2.5], n, 12)]; Q = [(0, 14.1*math.cos(a), 14.1*math.sin(a)*1.02) for a in np.linspace(-0.1, math.pi+0.1, 9)]
    k = [1.7, 2.9, 1.9, 3.3, 2.0, 3.0, 1.8, 2.4]; pts = catmull([V(*q) for q in Q], len(k)*2+1)
    for i, s in enumerate(k):
        c = pts[i*2+1]; u = norm(V(0, c[1], c[2])); d = norm(np.cross(V(1, 0, 0), u)); W = s*0.62; t = 0.42
        VV = [c-d*W-u*0.9+V(t, 0, 0), c-d*W-u*0.9-V(t, 0, 0), c+d*W-u*0.9+V(t, 0, 0), c+d*W-u*0.9-V(t, 0, 0), c+u*s*1.5+d*W*0.9]; p = Part(VV, [(0, 2, 4), (1, 4, 3), (0, 4, 1), (2, 3, 4)], np.array([rgb(D)]*4+[rgb(A)]), angle=20); p.fix = True; ps.append(p)
    for a in (0.7, 1.5, 2.35):  # rings of its armour
        ps.append(torus(3.32, 0.32, rgb('#F3E3AE'), (0, 11.0*math.cos(a), 11.2*math.sin(a)), (a, 0, 0), 14, 5))
    return T('OmenHump', ps, floor=None, reach=6)
@reg('OmenTail')
def tail(n='OmenTail'):
    ps = [body([(0, -5, -6), (0, -2.4, 0), (0, 1.2, 5.5), (0, 3.0, 10.5), (0, 2.0, 15)], [2.3, 2.0, 1.5, 1.0, 0.6], 14, 10)]
    for s in (-1, 1): ps.append(loft([(0, 2.2, 13.6), (s*2.6, 1.2, 17.2), (s*6.0, 1.8, 19.6), (s*8.6, 4.2, 18.2)], [(0.4, 1.0), (0.42, 2.2), (0.3, 1.7), (0.06, 0.1)], lambda p, u, a: mix(B, A, u), None, 8, 11))
    ps.append(loft([(0, 2.3, 14), (0, 0.4, 18.2), (0, 0.8, 21.5)], [(0.45, 1.0), (0.35, 1.4), (0.05, 0.1)], rgb(A), None, 8, 8))
    return T('OmenTail', ps+comb([(0, 1.8, 1), (0, 4.0, 7), (0, 4.2, 12)], (0, 1, 0.4), [2.6, 2.0, 1.5]), floor=None, reach=5)

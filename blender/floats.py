# floats.py: ten floats of the angler's trail, one for every biome. Same ball, cap and eyelets as 'Float', so rules and line stay the same.
import math
import numpy as np
from kit import *
from gear import M
ALL = {}
def reg(name):
    def d(f): ALL[name] = lambda: f(name); return f
    return d
TAU = math.tau; R = 0.88; L1, L2 = norm(V(-0.45, -0.55, 0.72)), norm(V(-0.42, -0.62, 0.66))
def lit(d, c, soft=0.62): return mix(mix(c, '#FFFFFF', soft*sm((float(d @ L1)-0.86)/0.1)), '#FFFFFF', 0.92*sm((float(d @ L2)-0.965)/0.02))
def body(col, seg=44, rings=45, flat=False):
    p = ball((0, 0, 0), R, lambda p, *a: lit(norm(p), col(norm(p))), None, seg, rings); return p
def grd(z, lo, mid, hi): return mix(lo, mid, sm((z+0.95)/0.8)) if z < 0 else mix(mid, hi, sm(z/0.85))
def metal(cap=('#C9790C', '#FFD95E'), low=('#6F7A86', '#D6DEE4')):
    g = grad(cap[0], cap[1], 0.8, 1.34); s = grad(low[0], low[1], -1.1, -0.8)
    return [lathe([(0.0, 0.80), (0.29, 0.80), (0.31, 0.84), (0.29, 0.885), (0.17, 0.90), (0.13, 0.93), (0.115, 0.985), (0.0, 1.0)], g, seg=22), torus(0.165, 0.045, lambda p, *a: mix(cap[0], '#FFF0A8', sm((p[2]-1.0)/0.36)), (0, 0, 1.135), (math.pi/2, 0, 0), 26, 8),
            lathe([(0.0, -1.0), (0.06, -0.99), (0.12, -0.94), (0.15, -0.88), (0.13, -0.83), (0.0, -0.82)], s, seg=16), torus(0.085, 0.027, s, (0, 0, -1.02), (math.pi/2, 0, 0), 18, 6)]
def on(lon, lat, r=R): a, b = math.radians(lon), math.radians(lat); return V(math.sin(a)*math.cos(b), -math.cos(a)*math.cos(b), math.sin(b))*r
def decal(poly, lon, lat, k, C, lift=0.045, turn=0.0):  # a raised badge that follows the ball
    from mathutils.geometry import tessellate_polygon
    from mathutils import Vector
    n = norm(on(lon, lat)); e = norm(np.cross(V(0, 0, 1), n)); u = np.cross(n, e); c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    q = [((x*c-y*s)*k, (x*s+y*c)*k) for x, y in poly]; m = len(q)
    top = [norm(n*R+e*x+u*y)*(R+lift) for x, y in q]; low = [norm(n*R+e*x*1.07+u*y*1.07)*(R-0.02) for x, y in q]
    T = [tuple(t) for t in tessellate_polygon([[Vector((x, y, 0)) for x, y in q]])]; F = []
    for t in T: a, b, d = (top[i] for i in t); F.append(t if np.cross(b-a, d-a) @ n > 0 else t[::-1])
    area = sum(q[i][0]*q[(i+1) % m][1]-q[(i+1) % m][0]*q[i][1] for i in range(m))
    for i in range(m): j = (i+1) % m; F.append((i, m+i, m+j, j) if area > 0 else (j, m+j, m+i, i))
    hi = [mix(C, '#FFFFFF', 0.3*sm((y/k+0.6))) for x, y in q]
    p = Part([tuple(v) for v in top+low], F, [rgb(h) if isinstance(h, str) else h for h in hi]+[rgb(mix(C, '#000000', 0.25)) if isinstance(mix(C, '#000000', 0.25), str) else mix(C, '#000000', 0.25)]*m, None, angle=30); p.fix = True; return p
STAR = [((1 if i % 2 == 0 else 0.46)*math.sin(TAU*i/10), (1 if i % 2 == 0 else 0.46)*math.cos(TAU*i/10)) for i in range(10)]
BOLT = [(-0.12, 1.0), (0.46, 1.0), (0.14, 0.28), (0.5, 0.28), (-0.28, -1.0), (-0.04, -0.08), (-0.44, -0.08)]
MOON = [(math.sin(a), math.cos(a)) for a in np.linspace(0.6435, 2.498-TAU, 20)]+[(0.42+0.82*math.sin(a), 0.82*math.cos(a)) for a in np.linspace(2.920-TAU, 0.2213, 14)[1:-1]]
DROP = [(0.55*math.sin(a)*math.sin(a/2)**1.4, -math.cos(a)) for a in np.linspace(0, TAU, 17)[:-1]]
def leaf(lon, lat0, lat1, w, C, out=0.07, tip=0.12, n=9, bend=0.0):  # petal or leaf that lies on the ball and lifts its tip
    ts = np.linspace(0, 1, 6); pts = [on(lon+bend*t*t, lat0+(lat1-lat0)*t, R+out+tip*t*t*t) for t in ts]
    return blade(pts, [w*k for k in (0.42, 0.86, 1.0, 0.94, 0.62, 0.06)], norm(on(lon+bend*0.3, (lat0+lat1)/2)), C, thick=0.05, n=n, across=4)
def flower(lon, lat, k, C, heart='#FFD95E'):
    n = norm(on(lon, lat)); e = norm(np.cross(V(0, 0, 1), n)); u = np.cross(n, e); ps = []
    for i in range(5): a = TAU*i/5+0.3; at = n*(R+0.03)+(e*math.cos(a)+u*math.sin(a))*k*0.62; q = ball((0, 0, 0), (k*0.5, k*0.5, k*0.2), lambda p, *z: mix(C, '#FFFFFF', 0.25+0.6*sm(np.linalg.norm(p[:2])/(k*0.5))), None, 8, 5); q.V = np.array([at+e*x+u*y+n*z for x, y, z in q.V]); q.fix = True; ps.append(q)
    ps.append(ball(tuple(n*(R+0.055)), k*0.24, heart, None, 8, 5)); return ps
@reg('Float_Reed')
def reed(n):
    b = body(lambda d: rgb('#1C6B5C') if abs(d[2]-0.0) < 0.03 else (grd(d[2], '#2BAE90', '#54ECCA', '#A6FFE4') if d[2] > 0 else grd(d[2], '#B9C9C0', '#FBF6E4', '#FFFFFF')))
    band = [torus(R+0.012, 0.045, lambda p, *a, s=s: mix('#C99A54', '#F1D79A', 0.5+0.5*math.sin(math.atan2(p[1], p[0])*18+s*math.pi)), (0, 0, z), (0, 0, 0), 40, 6) for s, z in ((0, 0.035), (1, -0.045))]
    ps = [b, *band, *metal()]
    for i in range(6): ps.append(leaf(i*60+12, 74, 34 if i % 2 else 44, 0.1, lambda p, u, v: mix('#3F9A4E', '#B7E27A', 0.35+0.65*u), 0.04, 0.16, bend=14))
    for lon in (25, 145, 265): c = on(lon, 40, R+0.1); ps += [loft([on(lon, 74, R), on(lon, 60, R+0.12), on(lon+4, 40, R+0.2)], [(0.018,)*3]*3, '#7FB45A', None, 5, 5), loft([on(lon+3, 46, R+0.18), on(lon+4, 38, R+0.21), on(lon+5, 28, R+0.21)], [(0.03,)*3, (0.055,)*3, (0.03,)*3], '#8A5A34', None, 7, 6)]
    return M(n, ps)
@reg('Float_Blossom')
def blossom(n):
    b = body(lambda d: rgb('#B2476F') if abs(d[2]) < 0.028 else (grd(d[2], '#E8628F', '#FF9CBE', '#FFD0E0') if d[2] > 0 else grd(d[2], '#C9B7C2', '#FFF3F6', '#FFFFFF')))
    ps = [b, *metal()]; r = np.random.RandomState(4)
    for i in range(5): ps.append(leaf(i*72+20, 76, 50, 0.11, lambda p, u, v: mix('#3F9A4E', '#A8E070', 0.3+0.7*u), 0.03, 0.1))
    for i, (lo, la, k) in enumerate(((0, 6, 0.24), (62, -4, 0.19), (118, 9, 0.23), (176, -3, 0.2), (236, 7, 0.24), (300, -5, 0.19), (30, 34, 0.16), (150, 36, 0.15), (268, 33, 0.16))): ps += flower(lo, la, k, '#FF7FAE' if i % 2 else '#FFFFFF')
    return M(n, ps)
@reg('Float_Bee')
def bee(n):
    def c(d):
        z = d[2]; dark = (-0.62 < z < -0.36) or (-0.1 < z < 0.16) or z > 0.62
        return mix('#3A2218', '#5A3826', sm(z+0.5)) if dark else grd(z, '#D9860C', '#FFC02E', '#FFE27A')
    ps = [body(c, 44, 53), *metal()]
    for s in (-1, 1):
        for la, w, k in ((30, 0.3, 1.0), (4, 0.22, 0.72)):
            base = on(s*82, la, R-0.03); out = norm(V(s*0.9, 0.35, 0.5 if la > 10 else 0.08)); ps.append(blade([base+out*t*k*0.78 for t in np.linspace(0, 1, 5)], [w*0.25, w*0.8, w, w*0.86, w*0.2], norm(V(-s*0.25, -0.9, 0.3)), lambda p, u, v: mix('#BFE8F2', '#FFFFFF', 0.3+0.7*u), thick=0.035, n=9, across=4))
        ps += [ball(tuple(on(s*22, 24, R-0.01)), (0.13, 0.13, 0.16), '#1D1512', None, 14, 9), ball(tuple(on(s*19, 28, R+0.115)), 0.045, '#FFFFFF', None, 8, 6), ball(tuple(on(s*36, 9, R-0.015)), (0.085, 0.06, 0.06), '#FF8E7A', None, 10, 6)]
        ps += [loft([on(s*24, 62, R-0.02), on(s*30, 66, R+0.2), on(s*42, 58, R+0.34)], [(0.026,)*3]*3, '#3A2218', None, 6, 7), ball(tuple(on(s*42, 57, R+0.36)), 0.06, '#FFC02E', None, 8, 6)]
    ps.append(loft([on(-12, 11, R+0.012), on(0, 6, R+0.022), on(12, 11, R+0.012)], [(0.014,)*3, (0.02,)*3, (0.014,)*3], '#1D1512', None, 6, 7))
    return M(n, ps)
@reg('Float_Storm')
def storm(n):
    b = body(lambda d: rgb('#16233A') if abs(d[2]) < 0.03 else (grd(d[2], '#25406C', '#3E6AA6', '#7FB2E6') if d[2] > 0 else grd(d[2], '#8296B4', '#DCE8F4', '#FFFFFF')))
    ps = [b, *metal(('#5E6C7E', '#DDE8F2'))]
    for i in range(4): ps.append(decal(BOLT, i*90+10, 5, 0.42, '#FFD636', 0.06, -8))
    for i in range(8): a = i*45+30; k = 0.13+0.05*(i % 3); ps.append(ball(tuple(on(a, 50+5*(i % 2), R-0.02)), (k*1.2, k*1.2, k*0.85), lambda p, *z: mix('#8FA6C6', '#F3F9FF', sm((p[2]-0.5)*3)), None, 10, 7))
    return M(n, ps)
@reg('Float_Orchid')
def orchid(n):
    b = body(lambda d: grd(d[2], '#D9C2EC', '#FFFFFF', '#FFE6FA') if d[2] < 0.02 else grd(d[2], '#8A2FA8', '#C055D8', '#F2A6FF')); ps = [b, *metal()]
    for i in range(6): ps.append(leaf(i*60, 70, -14 if i % 2 == 0 else 2, 0.36 if i % 2 == 0 else 0.26, lambda p, u, v, i=i: mix(mix('#A936C4' if i % 2 == 0 else '#FF86D8', '#FFD9F8', sm(u*1.25-0.1)), '#7A1E98', 0.5*max(0, 1-abs(v)*5)*(1-u)), 0.05 if i % 2 == 0 else 0.1, 0.2, 11))
    for i in range(3): a = i*120+30; ps.append(ball(tuple(on(a, 64, R+0.17)), (0.05, 0.05, 0.08), '#FFE27A', None, 8, 6))
    return M(n, ps)
@reg('Float_Pearl')
def pearl(n):
    b = body(lambda d: mix(mix('#F7EFE6', '#FFC9DC', 0.55*sm(0.5+0.7*d[0])), '#A8E6F2', 0.55*sm(0.35-0.9*d[2]+0.3*d[1]))); ps = [b, *metal()]
    prof = [(0.10, 0.90), (0.34, 0.90), (0.58, 0.79), (0.76, 0.60), (0.86, 0.36), (0.93, 0.30)]; seg = 54; VV, F, C = [], [], []
    for lay, off in ((0, 0.075), (1, 0.0)):
        for j, (rr, z) in enumerate(prof):
            for k in range(seg): a = TAU*k/seg; rib = math.cos(9*a); g = j/(len(prof)-1); q = V(math.sin(a), -math.cos(a), 0)*(rr+off*0.8+0.035*rib*g+(0.05*max(0, rib)*g**3))+V(0, 0, z+off-0.10*max(0, -rib)*-g**4); VV.append(q); C.append(mix(mix('#FF9C86', '#FFE4D2', 0.5+0.5*rib), '#FFFFFF', 0.35*(1-g)) if lay == 0 else rgb('#FFF3EA'))
    m = len(prof); f = lambda l, j, k: l*m*seg+j*seg+k % seg
    for k in range(seg):
        for j in range(m-1): F += [(f(0, j, k), f(0, j+1, k), f(0, j+1, k+1), f(0, j, k+1)), (f(1, j, k), f(1, j, k+1), f(1, j+1, k+1), f(1, j+1, k))]
        F += [(f(0, m-1, k), f(1, m-1, k), f(1, m-1, k+1), f(0, m-1, k+1))]
    ps.append(Part(VV, F, C, None, angle=50))
    for i in range(16): ps.append(ball(tuple(on(i*22.5, -9, R+0.02)), 0.075 if i % 2 else 0.095, lambda p, *z: mix('#E3D3F0', '#FFFFFF', sm((p[2]+0.22)*6)), None, 10, 7))
    return M(n, ps)
@reg('Float_Ember')
def ember(n):
    g = np.random.RandomState(12); S = [norm(V(*g.randn(3))) for _ in range(34)]
    def c(d):
        q = sorted(float(np.linalg.norm(d-s)) for s in S); e = q[1]-q[0]; stone = mix('#2B2326', '#5A4A4C', sm(d[2]*0.8+0.5))
        return mix(mix('#FFE27A', '#FF7A1E', sm(e/0.05)), stone, sm((e-0.045)/0.05))
    ps = [body(c, 72, 60), *metal(('#7A2E12', '#FFB04A'), ('#4A3A38', '#C9A08A'))]
    for i in range(7): a = i*51.4; k = 1.0 if i % 2 == 0 else 0.7; b0 = on(a, 66, R-0.02); up = V(0, 0, 1); side = norm(V(b0[0], b0[1], 0)); ps.append(blade([b0+up*t*0.62*k+side*(0.16*math.sin(t*3.0)) for t in np.linspace(0, 1, 6)], [w*k for w in (0.12, 0.17, 0.15, 0.10, 0.05, 0.01)], side, lambda p, u, v: mix(mix('#FFF0A0', '#FFA02A', sm(u*2.2)), '#E8401A', sm(u*2-0.9)), thick=0.07, n=10, across=4))
    return M(n, ps)
@reg('Float_Aurora')
def aurora(n):
    g = np.random.RandomState(5); b = ball((0, 0, 0), R, None or '#FFFFFF', None, 11, 9); b.angle = 1; q = b.V; j = 1+0.05*g.randn(len(q)); b.V = q*np.clip(j, 0.94, 1.06)[:, None]
    b.C = np.array([rgb(h) if isinstance(h, str) else h for h in [mix(mix('#7A6BFF', '#57D8FF', sm((v[2]+0.75)/0.9)), '#E9FFFF', sm((v[2]-0.05)/0.8)) for v in b.V]]); ps = [b, *metal(('#7C8FD0', '#F0FAFF'), ('#6B78B8', '#E4ECFF'))]
    def shard(at, d, h, w): d = norm(d); e = norm(np.cross(d, V(0.3, 0.9, 0.1))); u = np.cross(d, e); vv = [at+(e*math.cos(TAU*k/6)+u*math.sin(TAU*k/6))*w for k in range(6)]+[at+d*h*0.62+(e*math.cos(TAU*k/6)+u*math.sin(TAU*k/6))*w*0.92 for k in range(6)]+[at+d*h]; F = [(k, (k+1) % 6, 6+(k+1) % 6, 6+k) for k in range(6)]+[(6+k, 6+(k+1) % 6, 12) for k in range(6)]; return Part(vv, F, [mix('#6E7CFF', '#B7F4FF', 0.5)]*6+[mix('#8CE6FF', '#FFFFFF', 0.4)]*6+[rgb('#FFFFFF')], None, angle=1)
    for i in range(9): a = i*40+8*g.randn(); la = 56+7*(i % 2); o = on(a, la, R-0.1); ps.append(shard(o, norm(o)+V(0, 0, 0.55), (0.62 if i % 3 == 0 else 0.42)+0.06*g.randn(), 0.1 if i % 3 == 0 else 0.075))
    for i in range(7): a = i*51+20; o = on(a, -6+9*(i % 2), R-0.1); ps.append(shard(o, norm(o)+V(0, 0, 0.35), 0.3, 0.06))
    return M(n, ps)
@reg('Float_Cloud')
def cloud_(n):
    b = body(lambda d: grd(d[2], '#8FC4F0', '#CFEAFF', '#FFFFFF') if d[2] < 0 else grd(d[2], '#5AA8EC', '#7CC2FA', '#D2EEFF')); ps = [b, *metal()]; g = np.random.RandomState(3)
    for i in range(13): a = i*27.7+g.randn()*3; k = 0.2+0.1*g.rand(); ps.append(ball(tuple(on(a, -3+5*g.randn(), R+0.02)), (k*1.12, k*1.12, k*0.92), lambda p, *z: mix('#B4D2EE', '#FFFFFF', sm((p[2]+0.3)*2.6)), None, 12, 8))
    for i in range(5): a = i*72+20; k = 0.16+0.04*(i % 2); ps.append(ball(tuple(on(a, 52, R-0.0)), (k*1.15, k*1.15, k*0.8), lambda p, *z: mix('#C2DCF4', '#FFFFFF', sm((p[2]-0.5)*4)), None, 10, 7))
    for lo, la, k in ((45, 26, 0.13), (165, 24, 0.12), (285, 27, 0.13)): ps.append(decal(STAR, lo, la, k, '#FFD636', 0.05, 10))
    return M(n, ps)
@reg('Float_Moon')
def moon(n):
    b = body(lambda d: grd(d[2], '#3A2A78', '#5B3FB0', '#9A7CF0') if d[2] < 0 else grd(d[2], '#2A1D66', '#3E2A92', '#6E54D0')); ps = [b, *metal()]
    ps += [decal(MOON, 0, 12, 0.36, '#FFE9A0', 0.06, -18), decal(MOON, 180, 12, 0.36, '#FFE9A0', 0.06, -18)]
    for lo, la, k in ((52, 30, 0.13), (88, -12, 0.1), (122, 24, 0.15), (232, 28, 0.13), (268, -10, 0.1), (305, 22, 0.14), (30, -30, 0.09), (205, -28, 0.09), (150, -34, 0.08)): ps.append(decal(STAR, lo, la, k, '#FFD636', 0.045, lo % 30))
    ring = torus(1.13, 0.075, lambda p, *a: mix('#D88A10', '#FFF0A8', 0.5+0.5*math.sin(math.atan2(p[1], p[0])*2+1)), (0, 0, 0), (0, 0, 0), 64, 8); ring.V = ring.V*V(1, 1, 0.42); ring = ring.xf((0.32, 0.14, 0), (0, 0, 0)); ps.append(ring)
    for a in (0.6, 2.7, 4.6): c, s = math.cos(0.32), math.sin(0.32); q = V(math.cos(a), math.sin(a), 0)*1.13; ps.append(ball((q[0], q[1]*c, q[1]*s), 0.12, '#FFF6D0', None, 10, 7))
    return M(n, ps)

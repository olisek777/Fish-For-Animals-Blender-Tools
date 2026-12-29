# baits.py: the four baits of the workshop, rebuilt round and glossy (same names and about the same size as before),
# and a few things that exist only as pictures in the menus (PICS, drawn by icons.py): ribbons, a title badge, coins, a lagoon spot, the New Tide.
import math
import numpy as np
from kit import *
from gear import M
from floats import STAR, DROP
ALL, PICS = {}, {}
def reg(name):
    def d(f): ALL[name] = lambda: f(name); return f
    return d
def pic(name):
    def d(f): PICS[name] = f; return f
    return d
TAU = math.tau; L1, L2 = norm(V(-0.45, -0.6, 0.72)), norm(V(-0.42, -0.66, 0.62))
def shine(p, c, r, k=0.5, at=(0, 0, 0)):  # painted light of a wet, round thing
    d = norm((np.array(p)-np.array(at))/np.array(r)); return mix(mix(c, '#FFFFFF', k*sm((float(d @ L1)-0.84)/0.12)), '#FFFFFF', 0.95*sm((float(d @ L2)-0.968)/0.018))
def slab(poly, thick, C, bevel=0.06, at=(0, 0, 0), rot=(0, 0, 0), k=1.0, dome=0.0):  # a flat shape with a soft rim, facing -Y. C(x, z, depth)
    from mathutils.geometry import tessellate_polygon
    from mathutils import Vector, Euler
    q = np.array(poly, float)*k; m = len(q); c = q.mean(0); nx = np.roll(q, -1, 0)-np.roll(q, 1, 0); out = np.stack([nx[:, 1], -nx[:, 0]], 1); out /= np.maximum(np.linalg.norm(out, axis=1)[:, None], 1e-6)
    if sum(q[i][0]*q[(i+1) % m][1]-q[(i+1) % m][0]*q[i][1] for i in range(m)) < 0: q, out = q[::-1], -out[::-1]
    rings = [(-bevel, -thick/2), (-bevel*0.3, -thick/2+bevel*0.3), (0, -thick/2+bevel), (0, thick/2-bevel), (-bevel*0.3, thick/2-bevel*0.3), (-bevel, thick/2)]
    VV = [(q[i][0]+out[i][0]*o, y, q[i][1]+out[i][1]*o) for o, y in rings for i in range(m)]; F = []
    for r in range(len(rings)-1):
        for i in range(m): j = (i+1) % m; F.append((r*m+i, r*m+j, (r+1)*m+j, (r+1)*m+i))
    T = [tuple(t) for t in tessellate_polygon([[Vector((VV[i][0], VV[i][2], 0)) for i in range(m)]])]; last = (len(rings)-1)*m
    for t in T:
        a, b, d = (np.array((VV[i][0], VV[i][2])) for i in t); t = t if (b-a)[0]*(d-a)[1]-(b-a)[1]*(d-a)[0] > 0 else t[::-1]; F.append(t); F.append(tuple(last+i for i in t[::-1]))
    cols = [C(x, z, y) if callable(C) else C for x, y, z in VV]; cols = [rgb(h) if isinstance(h, str) else h for h in cols]; R = np.array(Euler(rot).to_matrix()); VV = [tuple(R @ np.array(v)+np.array(at)) for v in VV]
    p = Part(VV, F, cols, None, angle=40); p.fix = True; return p
def star3(k, at, rot=(0, 0, 0), lo='#F5A31B', hi='#FFF0A0', thick=0.2): return slab(STAR, thick, lambda x, z, y: mix(lo, hi, sm((z/k+0.75)/1.5)), 0.05*k/0.4, at, rot, k)

@reg('Bait_Crumb')
def crumb(n):  # a torn piece of reed bread
    r = np.random.RandomState(3)
    def crust(p, *a):
        s = 0.5+0.5*math.sin(p[0]*9+1.3)*math.sin(p[1]*8)*math.sin(p[2]*7+0.6); return shine(p, mix(mix('#A9612C', '#D98F45', sm((p[2]+0.3)/0.5)), '#F2BD6C', 0.65*sm((p[2]-0.12)/0.3)*(0.55+0.45*s)), (0.6, 0.46, 0.42), 0.28, (0, 0.05, 0))
    ps = [ball((0, 0.08, 0), (0.6, 0.44, 0.4), crust, None, 34, 24)]
    for i in range(16):  # the soft inside, where it was torn
        a, k = TAU*i/16*2.4+0.3, 0.12+0.27*math.sqrt(i/15); ps.append(ball((k*1.35*math.cos(a), -0.27+0.1*k, 0.02+k*0.95*math.sin(a)), (r.uniform(0.11, 0.16), 0.1, r.uniform(0.1, 0.14)), lambda p, *z: mix('#E9BE7C', '#FFF3D2', sm((p[2]+0.32)/0.55)), None, 12, 8))
    for i in range(9): x, y = -0.36+0.09*i, 0.02+0.13*math.sin(i*2.3); z = 0.4*math.sqrt(max(0.02, 1-(x/0.6)**2-((y-0.02)/0.44)**2)); ps.append(ball((x, y, z+0.012), (0.045, 0.024, 0.02), '#7FA04A' if i % 3 else '#FFF1C8', None, 8, 6, rot=(0, 0, i*1.1)))
    ps += [ball((0.62, -0.3, -0.3), (0.13, 0.11, 0.1), crust, None, 12, 8), ball((-0.58, -0.36, -0.31), (0.09, 0.08, 0.075), lambda p, *a: mix('#E3AE66', '#FFEDC2', sm((p[2]+0.38)/0.14)), None, 10, 7)]
    return M(n, ps)
@reg('Bait_Pebble')
def pebble(n):  # a wet river stone with a gold vein and a spark
    S = np.array((0.6, 0.5, 0.42))
    def c(p, *a):
        w = math.sin(p[2]*13+2.1*math.sin(p[0]*4.4+0.8)+0.9*math.sin(p[1]*5)); b = mix('#1C6FA0', '#4CC3D6', sm((p[2]+0.32)/0.62)); b = mix(b, '#C9F4F0', 0.75*sm((w-0.55)/0.3)); return shine(p, b, S, 0.55)
    ps = [ball((0, 0, 0), tuple(S), c, None, 44, 30)]
    v = [];
    for i in range(9): a = -1.05+2.0*i/8; d = V(math.sin(a)*0.94, -math.cos(a)*0.86, 0.36*math.sin(i*0.9)+0.12); d = d/math.sqrt((d @ d)); v.append(d*S*1.005)
    ps.append(loft(v, [(k, k*0.7, k) for k in (0.012, 0.028, 0.036, 0.026, 0.038, 0.03, 0.036, 0.022, 0.01)], grad('#D98A12', '#FFE98C', -0.1, 0.3), None, 8, 40))
    ps += [star3(0.17, (0.4, -0.36, 0.38), (0.25, 0, 0.35), '#FFD23E', '#FFFBE0', 0.07), star3(0.09, (-0.5, -0.34, 0.2), (0.2, 0.2, -0.4), '#FFD23E', '#FFFBE0', 0.05)]
    return M(n, ps)
@reg('Bait_Glowgrub')
def grub(n):  # a firefly grub with its lamp lit
    ps = []; P = [(0.0, 0.66, 0.2), (0.02, 0.4, 0.05), (0.03, 0.12, -0.02), (0.0, -0.16, 0.0), (-0.02, -0.42, 0.1)]; K = (0.2, 0.25, 0.28, 0.29, 0.31)
    for i, (at, k) in enumerate(zip(P, K)):
        if i == 0: ps.append(ball(at, (k, k*1.05, k), lambda p, *a: shine(p, mix('#FFC92E', '#FFF9B8', sm((p[2]-0.02)/0.36)), (k, k, k), 0.7, at), None, 24, 18, layer='glow')); ps.append(torus(0.17, 0.035, '#5F8F2C', (0.01, 0.5, 0.115), (math.radians(68), 0, 0), 24, 8)); continue
        ps.append(ball(at, (k, k*0.86, k), lambda p, *a, at=at, k=k: shine(p, mix('#6FB42F', '#D6F27A', sm((p[2]-at[2]+k*0.8)/(k*1.7))), (k, k*0.86, k), 0.42, at), None, 26, 18))
        if i < 4: ps += [ball((s*k*0.55, at[1]-0.02, at[2]-k*0.82), (0.06, 0.055, 0.08), '#4E8A24', None, 10, 7) for s in (1, -1)]
    h = V(*P[4])
    for s in (1, -1):
        e = h+V(s*0.135, -0.225, 0.08); ps += [ball(tuple(e), (0.105, 0.07, 0.12), '#FFFFFF', None, 18, 14), ball(tuple(e+V(s*0.006, -0.045, 0.0)), (0.066, 0.045, 0.08), '#23304A', None, 14, 10), ball(tuple(e+V(-0.022, -0.088, 0.035)), (0.024, 0.014, 0.028), '#FFFFFF', None, 8, 6), ball(tuple(h+V(s*0.2, -0.2, -0.06)), (0.05, 0.03, 0.035), '#FF9C8A', None, 10, 6),
               loft([h+V(s*0.09, -0.04, 0.27), h+V(s*0.15, -0.1, 0.44), h+V(s*0.24, -0.17, 0.52)], [(0.022,)*3, (0.017,)*3, (0.015,)*3], '#5F8F2C', None, 8, 10), ball(tuple(h+V(s*0.25, -0.18, 0.54)), 0.055, '#FFE45C', None, 12, 8, layer='glow')]
    ps.append(loft([h+V(-0.07, -0.25, -0.1), h+V(0.0, -0.268, -0.135), h+V(0.07, -0.25, -0.1)], [(0.012,)*3, (0.018,)*3, (0.012,)*3], '#3C5A1E', None, 7, 10))
    return M(n, ps)
@reg('Bait_Stardrop')
def drop(n):  # a drop of night sky that holds a star
    S = 0.52
    prof = [(S*math.sin(a)*(math.sin(a/2)**0.9), -S*math.cos(a)*1.08-0.04) for a in np.linspace(0.02, math.pi-0.02, 26)]; prof = [(r if z < 0 else r*(1-0.34*sm(z/0.5)), z if z < 0 else z*1.5) for r, z in prof]
    r_ = np.random.RandomState(6)
    def c(p, *a):
        z = p[2]; b = mix('#3A2A96', '#8A5CF0', sm((z+0.55)/0.55)) if z < 0 else mix('#8A5CF0', '#FF9ED6', sm(z/0.62))
        return shine(p, b, (S, S, S), 0.6, (0, 0, -0.06))
    ps = [lathe(prof, c, seg=48), star3(0.25, (0, -0.5, -0.1), (0, 0, 0), '#FFB52E', '#FFF9C8', 0.12), torus(0.09, 0.03, grad('#D98A12', '#FFE98C', 0.7, 0.95), (0, 0, 0.83), (math.pi/2, 0, 0), 22, 8), lathe([(0.0, 0.66), (0.12, 0.66), (0.13, 0.7), (0.08, 0.745), (0.0, 0.75)], grad('#C9790C', '#FFD95E', 0.64, 0.76), seg=18)]
    def rad(z): return float(np.interp(z, [q[1] for q in prof], [q[0] for q in prof]))
    for i in range(34): a, z = r_.uniform(0, TAU), r_.uniform(-0.46, 0.56); q = rad(z); k = r_.uniform(0.012, 0.026); ps.append(ball((q*math.sin(a), -q*math.cos(a), z), k, '#FFF6C8' if i % 3 else '#BFE8FF', None, 8, 6))
    for i, (x, z, k) in enumerate(((0.56, 0.36, 0.13), (-0.55, 0.12, 0.1), (0.5, -0.42, 0.08))): ps.append(star3(k, (x, -0.12, z), (0, 0.3*i, 0), '#FFD23E', '#FFFBE0', 0.05))
    return M(n, ps)

def band(a, b, n=90):  # the ribbon of the flight: a wave seen a little from above, light in the middle, darker where it turns away
    VV, C, F, m = [], [], [], 8
    for i in range(n):
        t = i/(n-1); x = -1.05+2.1*t; z = 0.3*math.sin(TAU*(1.05*t+0.02))*(1-0.25*t); w = 0.27*(0.55+0.45*sm(t/0.25)); tw = 0.62*math.cos(TAU*(1.05*t+0.02)); y = 0.22*math.sin(TAU*(1.05*t+0.27)); notch = 0.16*sm((t-0.86)/0.14)
        for j in range(m+1):
            u = -1+2*j/m; g = x-notch*(1-abs(u))*1.6; VV.append((g, y+u*w*math.sin(tw), z+u*w*math.cos(tw))); k = mix(a, b, sm(t)); s = 0.62*(1-sm(abs(abs(u)-0.62)/0.12)); C.append(mix(mix(k, '#FFFFFF', s), '#04202E', 0.3*sm((abs(tw)-0.3)/0.4)*(0.5+0.5*u)))
    for i in range(n-1):
        for j in range(m): q = i*(m+1)+j; F += [(q, q+m+1, q+m+2, q+1), (q+1, q+m+2, q+m+1, q)]
    p = Part(VV, F, C, None, angle=60); p.fix = True; return p
for look, a, b in (('Mint', '#54ECCA', '#0F8A78'), ('Blossom', '#FFA6CC', '#E04A86'), ('Storm', '#8CCBFF', '#2456D2'), ('Sun', '#FFD070', '#EE5526'), ('Aurora', '#9CFFE4', '#7A70FF'), ('Moon', '#E0B8FF', '#6A38D8'), ('Plain', '#FFFFFF', '#A9C6D2')):
    pic('Ribbon_'+look)(lambda a=a, b=b: [band(a, b)])
@pic('Title')
def title():  # a gold-rimmed navy medal with a star over a cream band
    ring = torus(0.62, 0.085, lambda p, *a: mix('#D98A12', '#FFE98C', sm((p[2]+0.45)/0.95)), (0, 0, 0.12), (math.pi/2, 0, 0), 56, 12); disc = lathe([(0, -0.05), (0.6, -0.05), (0.62, 0), (0.6, 0.05), (0, 0.05)], lambda p, *a: mix('#0B3350', '#1E6A8E', sm((p[2]+0.4)/1.0)), (0, 0, 0.12), (math.pi/2, 0, 0), 48)
    B = [(-0.92, -0.17), (0.92, -0.17), (0.8, 0.0), (0.92, 0.17), (-0.92, 0.17), (-0.8, 0.0)]; cloth = slab(B, 0.1, lambda x, z, y: mix('#E7D6AE', '#FFFBF0', sm((z+0.14)/0.26)), 0.03, (0, -0.13, -0.42))
    return [ring, disc, star3(0.36, (0, -0.12, 0.2), (0, 0, 0), '#F5A31B', '#FFF0A0', 0.14), cloth]+[slab([(-0.05, -0.035), (0.05, -0.035), (0.05, 0.035), (-0.05, 0.035)], 0.06, '#54ECCA', 0.012, (x, -0.17, -0.42)) for x in (-0.42, -0.21, 0.0, 0.21, 0.42)]
@pic('Coins')
def coins():
    ps = []; r = np.random.RandomState(2)
    def one(at, rot=(0, 0, 0)):
        return [lathe([(0, -0.07), (0.4, -0.07), (0.43, -0.045), (0.43, 0.045), (0.4, 0.07), (0.33, 0.07), (0.32, 0.05), (0, 0.05)], lambda p, *a: mix('#E08E0C', '#FFE27A', sm((p[2]-at[2]+0.1)/0.22)), at, rot, 40)]
    for i in range(5): ps += one((r.uniform(-0.03, 0.03)-0.3, r.uniform(-0.03, 0.03), -0.45+0.15*i))
    for i in range(3): ps += one((0.52+r.uniform(-0.03, 0.03), 0.1, -0.45+0.15*i))
    up = one((0.12, -0.42, -0.06), (math.radians(74), 0, math.radians(-12))); ps += up; ps.append(star3(0.24, (0.09, -0.52, -0.04), (math.radians(-16), 0, math.radians(-12)), '#F0980E', '#FFF6BE', 0.07)); return ps
@pic('Spot')
def spot():  # one spot of the lagoon: clear water in a ring of stones, a lily
    ps = [lathe([(0, -0.06), (0.86, -0.06), (0.88, 0.0), (0.0, 0.0)], lambda p, *a: mix('#8CF2E4', '#1FA6B8', sm(math.hypot(p[0], p[1])/0.85)), seg=48)]; r = np.random.RandomState(5)
    for i in range(15): a = TAU*i/15; k = r.uniform(0.15, 0.22); ps.append(ball((0.93*math.cos(a), 0.93*math.sin(a), -0.02), (k*1.1, k*0.9, k*0.8), lambda p, *z, q=r.uniform(0, 1): mix(mix('#8E8A84', '#A9A08E', q), '#EFE7D6', sm((p[2]+0.05)/0.2)), None, 14, 10, rot=(0, 0, a)))
    for x, y, k in ((-0.36, -0.2, 0.3), (0.34, 0.24, 0.24), (0.3, -0.42, 0.18)): ps.append(slab([(math.cos(b)*(1 if abs(b) > 0.22 else 0.1), math.sin(b)) for b in np.linspace(-math.pi, math.pi, 27)[:-1]], 0.05, lambda x_, z, d: mix('#2F9A54', '#A6E070', sm((z/0.3+1)/2)), 0.012, (x, y, 0.03), (math.radians(-90), 0, x*3), k))
    for ring, m, k, lift in ((0, 7, 0.2, 0.28), (1, 6, 0.15, 0.62)):
        for i in range(m): a = TAU*i/m+ring*0.4; d = V(math.cos(a), math.sin(a), 0); at = V(-0.36, -0.2, 0.06); ps.append(blade([at, at+d*k*0.7+V(0, 0, k*lift*0.8), at+d*k*(1.25-0.5*ring)+V(0, 0, k*lift*2.1)], [0.05, 0.085, 0.0], norm(V(0, 0, 1)-d*0.5), lambda p, u, v: mix('#FF7FAE', '#FFF0F6', u), None, 0.02, 7))
    ps.append(ball((-0.36, -0.2, 0.12), 0.055, '#FFD95E', None, 12, 8)); return ps
@pic('Tide')
def tide():  # the New Tide: a curling wave through a golden ring
    top = [(-1.0, -0.62)]+[(-1.0+0.95*t, -0.62+1.32*sm(t)) for t in np.linspace(0.12, 1, 12)]; curl = [(0.08+0.44*math.sin(a), 0.36+0.34*math.cos(a)) for a in np.linspace(-0.1, 2.9, 14)]; inner = [(0.1+0.24*math.sin(a), 0.3+0.2*math.cos(a)) for a in np.linspace(2.7, -1.3, 12)]; low = [(-0.2, 0.02), (-0.16, -0.24), (0.1, -0.44), (0.5, -0.54), (1.0, -0.62)]
    poly = top+curl+inner+low; w = slab(poly, 0.46, lambda x, z, y: mix(mix('#0E6E93', '#2FC9C9', sm((z+0.6)/0.9)), '#E9FFF8', sm((z-0.38)/0.22)*sm((x+0.5)/0.4)), 0.07, (0, 0, 0)); ps = [w]; r = np.random.RandomState(9)
    for a in np.linspace(-0.5, 2.75, 13): k = r.uniform(0.09, 0.14); ps.append(ball((0.08+0.47*math.sin(a), -0.05+r.uniform(-0.12, 0.12), 0.36+0.37*math.cos(a)), (k, k*1.7, k), lambda p, *z: mix('#CFF4F0', '#FFFFFF', sm((p[2]-0.1)/0.5)), None, 14, 10))
    ps += [ball((x, -0.12, z), k, '#E9FFF8', None, 12, 8) for x, z, k in ((0.78, 0.4, 0.07), (0.9, 0.16, 0.05), (0.66, 0.66, 0.055))]; ps.append(torus(0.98, 0.05, lambda p, *a: mix('#D98A12', '#FFE98C', sm((p[2]+0.7)/1.5)), (0.0, 0.06, 0.05), (math.pi/2, 0, 0), 64, 10)); return ps

# V5: the rest of the things to throw. Same space as in throwables.py: +Z butt to tip, the hand at the origin, flat sides look along -Y.
# Balls rest on the palm: their middle is at z = half the length written in Throwables.luau.
import math, numpy as np
from throwables import *
from throwables import ALL, item
from kit import *
F2 = (-1, 1)
def metal(p, lo, hi, mid): return gold(p, lo, hi, mid)
def iron(p): return metal(p, '#39465a', '#c4d2de', '#7d8ea2')
def stem(z0, z1, r0, r1, col, seg=9, **kw): return tubez([(r0*0.8, z0), (r0, z0+0.06), ((r0+r1)/2, (z0+z1)/2), (r1, z1-0.06), (r1*0.8, z1)], col, seg, angle=60, **kw)
def wood(lo, hi, f=9.0, k=0.35): return lambda p, *a: mix(lo, hi, 0.5+0.5*math.sin(p[2]*2.1+math.sin(math.atan2(p[1], p[0])*3)*1.3+k*math.sin(p[2]*f)))
def grip(z0, z1, r, lo, hi, seg=10, step=0.09):
    n = int((z1-z0)/step); return tubez([(r*0.86, z0)]+[(r*(1.0+0.085*(i % 2)), z0+(z1-z0)*(i+0.5)/n) for i in range(n)]+[(r*0.86, z1)], lambda p, *a: mix(lo, hi, 0.5+0.5*math.cos((p[2]-z0)/(z1-z0)*n*PI)), seg, angle=70)
def bind(z0, z1, r, col, turns, w=0.03, seg=5): return helix(z0, z1, r, r, turns, w, w, col, int(turns*12), 0, seg)
def tipped(w, cut=0.16, waist=0.0, pw=0.8): return lambda t: w*(1-0.2*t-waist*math.sin(PI*t))*min(1.0, (1-t)/cut)**pw
def sword(z0, z1, w, thick, light, dark, rim, cut=0.16, waist=0.0, n=16, spine=0.0, layer='body'): return edge([V(0, 0, z0), V(0, 0, (z0+z1)/2), V(0, 0, z1)], tipped(w, cut, waist), lambda t: thick*(1-0.55*t), light, dark, rim, n=n, spine=spine, layer=layer)
def guard(pts, r, y=1.0): return [loft([V(s*x, 0, z) for x, z in pts], [(q, q*y, q*y) for q in r], '#ffffff', None, 8, len(pts)*4) for s in F2]
def line(pts, w, col, layer='glow', seg=4): return loft([V(*p) for p in pts], [w*0.5, w, w*0.4], col, None, seg, max(5, len(pts)*3), layer=layer)
def orb(z, r, C, seg=26, rings=16, **kw): return ball((0, 0, z), r, C, None, seg, rings, **kw)
def fib(n): 
    g = PI*(3-math.sqrt(5)); return [V(math.cos(g*i)*math.sqrt(1-(1-2*(i+0.5)/n)**2), math.sin(g*i)*math.sqrt(1-(1-2*(i+0.5)/n)**2), 1-2*(i+0.5)/n) for i in range(n)]
def noise3(p, s=0): return math.sin(p[0]*3.1+s+1.7*math.sin(p[1]*2.3+s))*math.sin(p[1]*2.9-s+1.3*math.sin(p[2]*2.7))*0.6+0.4*math.sin(p[2]*5.3+p[0]*4.1+s*2)
def flame(at, d, L, r, cols=('#ff5a10', '#ffb020'), sway=0.25, seed=0, layer='glow', side=(1, 0, 0)):
    d, s = norm(d), V(*side); P = [V(*at)+d*L*t+s*sway*L*math.sin(t*4.2+seed)*t for t in (0, 0.3, 0.62, 1)]; return loft(P, [r*0.7, r, r*0.6, 0.004], lambda p, u, a: mix(cols[0], cols[1], sm(u*1.3)), None, 6, 8, layer=layer)

# Common -----------------------------------------------------------------------------------------------------------------------------
@item('Driftwood', [(V(0, 0, 0.62), 1.0, 25, 14)])
def pebble():
    """A river stone that fits the palm: chiselled, a band of quartz, moss on its shoulder and the print of a snail shell."""
    def col(p, *a): k = abs((p[2]-0.62)*0.9+p[0]*0.55-0.02); return mix('#efe6d2', '#8d97a0', sm((k-0.045)/0.05)) if k < 0.1 else mix('#6f7b86', '#a9b2b6', sm(0.5+p[2]*0.5-0.2+0.35*noise3(p*2)))
    ps = [shade(rock((1.36, 1.12, 1.16), col, 7, 3, 0.1, (0, 0, 0.62)), 0.3, 0.35)]
    spiral = [V(-0.06+0.25*(1-t)**0.8*math.cos(TAU*2.1*t), -0.55+0.05*abs(0.5-t), 0.66+0.25*(1-t)**0.8*math.sin(TAU*2.1*t)) for t in np.linspace(0, 1, 34)]
    ps.append(loft(spiral, [0.05, 0.04, 0.018], lambda p, u, a: mix('#e6dcc2', '#c4b490', u), None, 6, 34))
    for i, (x, y, s) in enumerate(((0.3, -0.12, 0.42), (0.08, 0.1, 0.5), (0.42, 0.16, 0.34), (-0.16, -0.06, 0.3))): ps.append(shade(puff((s, s*0.9, s*0.42), lambda p, *a: mix('#4c7d3a', '#9acb58', sm((p[2]-1.02)*4)), i, 2, (x, y, 1.1-0.1*abs(x)))))
    return ps
@item('Bamboo', [(V(0, 0, 1.4), 2.3, 25, 10)])
def stick():
    """A good stick: crooked, knobbly, one fork, two leaves that did not let go."""
    bark = lambda p, *a: mix('#5f3d24', '#a8754a', 0.5+0.5*math.sin(p[2]*13+3*math.sin(math.atan2(p[1], p[0])*2+p[2]*2)))
    P = [V(0.02, 0, -0.75), V(0, 0, 0), V(0.05, 0.02, 0.8), V(-0.13, 0, 1.6), V(0.06, 0.03, 2.4), V(0.0, 0, 3.2)]
    ps = [loft(P, [0.15, 0.135, 0.15, 0.125, 0.12, 0.085], bark, None, 9, 34, angle=50), loft([V(-0.12, 0, 1.62), V(0.24, -0.05, 2.05), V(0.36, -0.08, 2.6), V(0.62, -0.1, 2.95)], [0.095, 0.075, 0.06, 0.035], bark, None, 7, 14, angle=50), loft([V(0.02, 0, 0.95), V(-0.3, 0.05, 1.18), V(-0.38, 0.05, 1.4)], [0.07, 0.05, 0.035], bark, None, 6, 8)]
    for at, r in (((0.0, 0, 3.2), 0.085), ((0.02, 0, -0.75), 0.15)): s = 1 if at[2] > 0 else -1; ps += [cyl(r, r*0.94, 0.03, '#f0d6a2', (at[0], at[1], at[2]-(0 if s > 0 else 0.03)), seg=10), torus(r*0.5, 0.012, '#c4935a', (at[0], at[1], at[2]+s*0.03), seg=12, sec=4)]
    ps += [ball((0.13, -0.08, 0.86), (0.08, 0.07, 0.1), '#7a5030', None, 8, 6), ball((-0.2, 0.0, 1.5), (0.07, 0.08, 0.09), '#7a5030', None, 8, 6)]
    for at, d, L in (((0.62, -0.1, 2.95), (0.8, -0.1, 0.55), 0.55), ((0.38, -0.08, 2.62), (-0.2, -0.35, 0.8), 0.44), ((-0.38, 0.05, 1.4), (-0.5, 0.1, 0.8), 0.4)):
        d = norm(d); ps.append(blade([V(*at), V(*at)+d*L*0.4+V(0, 0, 0.05), V(*at)+d*L*0.8+V(0, 0, 0.02), V(*at)+d*L], [0.02, L*0.26, L*0.2, 0.0], (0.1, -1, 0.2), lambda p, u, v: mix('#d9f08a', '#4fa03c', sm(abs(v)*1.6)), None, 0.03, 9, 5))
    ps.append(bind(-0.42, 0.42, 0.142, '#e9ddc0', 7, 0.026)); return ps
@item('Brick', [(V(0, 0, 0.5), 1.0, 25, 14)])
def brick():
    """A brick off some old quay: three holes, a chipped corner, mortar still on it and a stamped hook."""
    col = lambda p, *a: mix('#a8402c', '#dd7448', sm(0.5+0.4*noise3(p*3.3, 2)+0.25*(p[2]-0.5)))
    ps = [shade(box((1.5, 0.72, 0.92), col, 0.07, (0, 0, 0.5), (0, 0, 0), 1, 2, None, 0.012, 3), 0.25, 0.3)]
    for x in (-0.45, 0, 0.45): ps += [cyl(0.135, 0.135, 0.02, '#4a1c18', (x, 0, 0.952), seg=14), torus(0.14, 0.02, '#c25a3c', (x, 0, 0.962), seg=14, sec=4), cyl(0.135, 0.135, 0.02, '#4a1c18', (x, 0, 0.028), seg=14)]
    for i, (x, y, z, s) in enumerate(((0.62, 0.05, 0.93, 0.3), (0.74, -0.1, 0.62, 0.24), (-0.72, 0.1, 0.18, 0.28), (-0.5, 0.2, 0.96, 0.2))): ps.append(rock((s*1.3, s*1.6, s*0.55), '#ded5c2', i, 1, 0.3, (x, y, z)))
    ps += [loft([V(x*0.9, -0.372, 0.5+z*0.9) for x, z in ((0.0, 0.24), (0.0, -0.02), (-0.05, -0.2), (-0.17, -0.2), (-0.2, -0.06))], [0.035]*5, '#7c2a20', None, 5, 16), torus(0.055, 0.022, '#7c2a20', (0, -0.372, 0.75), (PI/2, 0, 0), 12, 5), torus(0.33, 0.018, '#8a3222', (0, -0.366, 0.5), (PI/2, 0, 0), 26, 4)]
    return ps
@item('Copperwheel', [(V(0, 0, 0.55), 0.85, 25, 14)])
def baseball():
    """A baseball: two hides of leather sewn together with a hundred and eight little stitches, one gold star for luck."""
    r, c = 0.56, V(0, 0, 0.55); ps = [orb(0.55, r, lambda p, *a: mix('#d8cbb0', '#fffaec', sm(0.62+0.7*(p[2]-0.55)+0.06*noise3(p*7))), 30, 20)]
    def seam(t): return norm(V(0.74*math.cos(t)+0.26*math.cos(3*t), 0.74*math.sin(t)-0.26*math.sin(3*t), 0.88*math.sin(2*t)))
    P = [c+seam(TAU*i/72)*(r+0.002) for i in range(74)]; ps.append(loft(P, [0.012]*3, '#b9a98c', None, 5, 74))
    for i in range(54):
        t = TAU*i/54; q, d = seam(t), norm(seam(t+0.03)-seam(t-0.03)); s = np.cross(q, d)
        ps += [loft([c+q*(r+0.006), c+norm(q+s*k*0.09+d*0.05)*(r+0.022), c+norm(q+s*k*0.18+d*0.1)*(r-0.004)], [0.016, 0.017, 0.012], '#e0322e', None, 4, 4) for k in F2]
    return ps

# Uncommon ---------------------------------------------------------------------------------------------------------------------------
def boomer(outline, w, C, thick=0.085, n=30): return loft(outline, [(w*0.8, thick, thick*0.5), (w, thick, thick*0.5), (w*1.18, thick*1.25, thick*0.6), (w, thick, thick*0.5), (w*0.7, thick*0.7, thick*0.4)], C, None, 12, n, (0, 0, 1), 2.4, angle=45)
BOOM = [V(0.1, 0, -0.62), V(-0.02, 0, 0.45), V(-0.62, 0, 1.5), V(-0.1, 0, 2.55), V(0.42, 0, 3.35)]
@item('Coral', [(V(-0.1, 0, 1.4), 2.1, 15, 10)])
def boomerang():
    """A returning boomerang of honey wood: coral bands, rows of painted dots and a little leaping fish on the elbow."""
    P = catmull(BOOM, 60)
    def col(p, u, a):
        v = 0.5+0.5*math.sin(u*46+math.sin(a*2)); c = mix('#b8692f', '#f0b466', 0.35+0.4*v)
        for u0, w, k in ((0.27, 0.022, '#ff5f57'), (0.33, 0.010, '#fff3d6'), (0.69, 0.022, '#ff5f57'), (0.63, 0.010, '#fff3d6'), (0.93, 0.05, '#ff5f57'), (0.87, 0.008, '#fff3d6')):
            if abs(u-u0) < w: c = rgb(k)
        return c
    ps = [boomer(BOOM, 0.33, col, 0.1, 92)]
    for f in F2:
        for i, u in enumerate((0.38, 0.43, 0.57, 0.62-0.02, 0.76, 0.81)):
            q = P[int(u*59)]; ps.append(ball((q[0], f*0.1, q[2]), (0.055, 0.02, 0.055), '#fff3d6' if i % 2 else '#1f9fa8', None, 10, 6))
        x, z = P[29][0]-0.02, P[29][2]; ps += [ball((x, f*0.125, z), (0.24, 0.03, 0.11), '#1f9fa8', None, 14, 8), blade([V(x+0.2, f*0.125, z), V(x+0.36, f*0.12, z+0.13)], [0.02, 0.09], (0, f, 0), '#1f9fa8', None, 0.02, 4, 4), blade([V(x+0.2, f*0.125, z), V(x+0.36, f*0.12, z-0.13)], [0.02, 0.09], (0, f, 0), '#1f9fa8', None, 0.02, 4, 4), ball((x-0.13, f*0.155, z+0.03), 0.026, '#ffffff', None, 8, 6)]
    ps.append(grip(-0.5, 0.42, 0.2, '#7c2f3a', '#c94f5a', 10, 0.09).move((0.03, 0, 0))); return ps
@item('WoodSpear', [(V(0, 0, 3.6), 1.4, 20, 8), (V(0, 0, 0), 1.6, 25, 8)])
def woodspear():
    """A fisher's first spear: ash shaft, knapped flint, sinew and two heron feathers."""
    ps = [stem(-2.7, 4.2, 0.115, 0.1, wood('#8a5a34', '#d29a5e')), grip(-0.6, 0.6, 0.135, '#6d4630', '#b07c50'), bind(3.55, 4.25, 0.115, '#efe2c0', 9, 0.03), bind(-2.6, -2.2, 0.12, '#efe2c0', 5, 0.028)]
    ps.append(edge([V(0, 0, 4.05), V(0, 0, 4.7), V(0, 0, 5.55)], lambda t: 0.34*math.sin(PI*min(1, 0.16+0.84*t))**0.7*(1-0.35*t)+0.004, lambda t: 0.11*(1-0.6*t), '#c6d4d6', '#66757e', '#eef6f4', n=9, spine=0.12))
    ps += [cut(rock((0.2, 0.1, 0.22), '#8797a0', i, 1, 0.3, (s*0.26, 0, z)), [rgb('#8797a0'), rgb('#b4c4c8')], 5) for i, (s, z) in enumerate(((1, 4.4), (-1, 4.62), (1, 4.95)))]
    for i, (s, L) in enumerate(((1, 0.95), (-1, 0.8))):
        a = V(s*0.1, 0, 3.6); ps += [loft([a, a+V(s*0.12, -0.05, -0.14)], [0.016]*2, '#efe2c0', None, 4, 4), blade([a+V(s*0.12, -0.05, -0.14), a+V(s*0.3, -0.05, -0.14-L*0.45), a+V(s*0.3, -0.02, -0.14-L)], [0.03, 0.12, 0.0], (0, -1, 0.1), lambda p, u, v: mix('#fff6e2', '#e2574a', sm((u-0.5)*3)) if abs(v) > 0.12 else rgb('#b08a5a'), None, 0.02, 10, 5)]
    return ps
@item('Axe', [(V(0, 0, 1.9), 1.6, 15, 8)])
def axe():
    """A throwing axe: a bearded head of blue steel wedged on hickory, a wave cut into the cheek."""
    P = [V(0, 0, -0.75), V(0.03, 0, 0), V(-0.02, 0, 1.2), V(0.02, 0, 2.45)]
    ps = [loft(P, [(0.13, 0.1, 0.1), (0.115, 0.095, 0.095), (0.11, 0.09, 0.09), (0.12, 0.095, 0.095)], wood('#8c4f28', '#d08a4c'), None, 10, 22, (0, 1, 0), 2.6), grip(-0.52, 0.5, 0.135, '#1f4a5a', '#3c8494'), ball((0, 0, -0.76), (0.17, 0.13, 0.12), '#8c4f28', None, 10, 8)]
    # the head: a wedge that opens into a long curved edge
    out = [(0.16, 2.36), (-0.2, 2.34), (-0.62, 2.5), (-1.0, 2.84), (-1.13, 2.62), (-1.2, 2.3), (-1.19, 1.95), (-1.1, 1.6), (-0.92, 1.28), (-0.7, 1.62), (-0.42, 1.86), (-0.16, 1.88), (0.16, 1.88), (0.34, 1.96), (0.34, 2.28)]
    th = [0.17, 0.17, 0.1, 0.012, 0.012, 0.012, 0.012, 0.012, 0.012, 0.09, 0.13, 0.17, 0.17, 0.15, 0.15]; k = len(out); VV = [V(x, y*t, z) for y in (-1, 1) for (x, z), t in zip(out, th)]; mid = V(-0.34, 0, 2.12); VV += [mid+V(0, -0.19, 0), mid+V(0, 0.19, 0)]
    FF, FC = [], []
    for i in range(k):
        j = (i+1) % k; ed = i in (3, 4, 5, 6, 7); t = 0.5+0.5*math.sin(i*1.9); FF += [(i, j, 2*k), (k+j, k+i, 2*k+1), (i, k+i, k+j, j)]; c = mix('#5d7f96', '#90b4c6', t) if not ed else rgb('#dff2f8'); FC += [c, c, rgb('#eefaff') if ed else rgb('#46647a')]
    p = Part(np.array(VV), FF, np.zeros((len(VV), 3)), None, 'body', False, 10); p.FC = np.array(FC); ps.append(outward(p))
    ps += [loft([V(-0.62, f*0.105, 1.92), V(-0.5, f*0.15, 2.18), V(-0.7, f*0.1, 2.3), V(-0.82, f*0.07, 2.16), V(-0.72, f*0.1, 2.1)], [0.03, 0.03, 0.02], '#ffd56a', None, 5, 18) for f in F2]
    ps += [iron(box((0.4, 0.3, 0.12), '#ffffff', 0.03, (0.04, 0, z))) for z in (1.86, 2.38)]; ps.append(bind(1.2, 1.7, 0.115, '#ffd56a', 5, 0.026)); return ps
@item('Lantern', [(V(0, 0, 0.9), 1.4, 15, 8)])
def kunai():
    """A kunai with a festival lantern charm: dark leaf blade, white edge, ring and red ribbon."""
    ps = [edge([V(0, 0, 0.55), V(0, 0, 1.3), V(0, 0, 2.7)], lambda t: 0.33*(min(1, t/0.24)**0.8 if t < 0.24 else (1-(t-0.24)/0.76)**0.9)+0.01, lambda t: 0.1*(1-0.7*t)+0.01, '#566a80', '#2a3546', '#eaf6ff', n=16, spine=0.02, bev=0.2)]
    ps += [grip(-0.62, 0.5, 0.115, '#8a1f2a', '#e0483e', 10, 0.1), iron(tubez([(0.1, 0.46), (0.17, 0.52), (0.14, 0.64), (0.08, 0.7)], '#ffffff', 10)), iron(torus(0.2, 0.05, '#ffffff', (0, 0, -0.84), (PI/2, 0, 0), 20, 7))]
    # the ribbon and the little lantern on its ring
    ps += [blade([V(s*0.05, 0, -1.02), V(s*0.22, -0.06, -1.4), V(s*0.1, 0.02, -1.75), V(s*0.3, -0.04, -2.1)], [0.05, 0.085, 0.08, 0.1], (0.1, -1, 0.1), lambda p, u, v: mix('#ff5a44', '#b81e2e', sm(abs(v))), None, 0.012, 12, 4) for s in F2]
    c = V(0.34, 0, -1.02); ps += [loft([V(0.18, 0, -0.9), c+V(0, 0, 0.18)], [0.014]*2, '#3a2a22', None, 4, 4), ball(c-V(0, 0, 0.06), (0.17, 0.17, 0.2), '#ff9a20', None, 12, 9, layer='glow')]+[torus(q, 0.018, '#a5281e', c+V(0, 0, z), seg=14, sec=4) for z, q in ((0.09, 0.115), (-0.06, 0.172), (-0.21, 0.115))]
    ps += [line([(0, f*0.06, 0.95), (0, f*0.075, 1.5), (0, f*0.04, 2.2)], 0.026, '#ff8a18') for f in F2]; return ps

# Rare -------------------------------------------------------------------------------------------------------------------------------
@item('GoldSpear', [(V(0, 0, 4.7), 1.7, 15, 8), (V(0, 0, 0), 1.7, 25, 8)])
def goldspear():
    """The golden spear of a temple guard: a leaf blade with an open heart, wings under it, a ruby in the eye."""
    R = ('#9c1024', '#ff4a5c', '#c01c34', '#ff9aa0')
    ps = [stem(-2.8, 3.7, 0.12, 0.115, lambda p, *a: mix('#8a1f2c', '#c93a3e', 0.5+0.5*math.sin(p[2]*5))), grip(-0.62, 0.62, 0.142, '#5a1220', '#a02636')]
    ps += [collar(z, r, h) for z, r, h in ((-0.74, 0.19, 0.16), (0.74, 0.19, 0.16), (3.62, 0.2, 0.22), (2.4, 0.155, 0.1), (-2.7, 0.17, 0.2))]+[gold(helix(k0, k1, 0.128, 0.128, 1.6, 0.03, 0.03, '#ffffff', 28, a, 5)) for k0, k1 in ((0.9, 2.35), (-2.5, -0.9)) for a in (0, PI)]
    ps.append(edge([V(0, 0, 3.75), V(0, 0, 4.8), V(0, 0, 6.5)], lambda t: 0.44*(math.sin(PI*0.5*min(1, t/0.3))**0.8 if t < 0.3 else (1-(t-0.3)/0.7)**0.85)+0.02, lambda t: 0.13*(1-0.6*t), '#ffcf4e', '#c07a18', '#fff3bc', n=18, spine=0.05))
    ps += guard(((0.05, 3.72), (0.42, 3.62), (0.78, 3.86), (0.94, 4.3)), (0.1, 0.09, 0.07, 0.015)); [gold(q) for q in ps[-2:]]
    for s in F2: ps += [gold(blade([V(s*(0.2+0.17*i), 0, 3.66+0.05*i), V(s*(0.42+0.2*i), 0, 4.0+0.1*i), V(s*(0.5+0.24*i), 0, 4.42+0.12*i-0.1*i*i)], [0.05, 0.1, 0.0], (0, -1, 0), '#ffffff', None, 0.04, 7, 4)) for i in range(3)]
    for f in F2: ps += [gem((0, f*0.13, 4.45), 0.17, 0.12, R, (0, f, 0)), gold(torus(0.185, 0.035, '#ffffff', (0, f*0.12, 4.45), (PI/2, 0, 0), 18, 5)), line([(0, f*0.13, 4.8), (0, f*0.115, 5.4), (0, f*0.06, 6.0)], 0.03, '#ff5a30')]
    ps.append(gem((0, 0, -2.86), 0.14, 0.34, R, (0, 0, -1))); return ps
@item('Glacier', [(V(0, 0, 1.2), 1.7, 15, 8)])
def icedagger():
    """A dagger grown in a glacier: clear cut ice over a blue heart, frost for a guard, snow on its shoulders."""
    I = [rgb(c) for c in ('#8fd4f6', '#e9fbff', '#5fb4ea', '#c4efff')]; SEA = ('#0a6fc0', '#38b8f8', '#0a56a0', '#9ae6ff')
    ps = [edge([V(0, 0, 0.62), V(0.03, 0, 1.6), V(0, 0, 3.15)], lambda t: 0.36*(1-0.5*t)*min(1, (1-t)/0.35)**0.8*(1+0.12*math.sin(t*17)), lambda t: 0.15*(1-0.6*t), '#bfeaff', '#5aa8e4', '#ffffff', n=13, spine=0.1)]
    ps += [line([(0.0, f*0.15, 0.85), (0.05, f*0.13, 1.25), (-0.03, f*0.115, 1.7), (0.02, f*0.075, 2.4)], 0.04, '#1a9cf0') for f in F2]
    for s in F2: ps += [shard((s*0.1, 0, 0.55), (s*1.0, 0, 0.32), 0.78, 0.15, I, 6), shard((s*0.2, 0.02, 0.6), (s*0.7, 0, 0.9), 0.52, 0.11, I, 5, 1), shard((s*0.18, -0.02, 0.5), (s*0.85, 0, -0.45), 0.42, 0.1, I, 5, 2)]
    ps += [grip(-0.58, 0.42, 0.125, '#1d4f8a', '#4f9ad8'), collar(-0.62, 0.15, 0.1), gem((0, 0, -0.66), 0.16, 0.36, SEA, (0, 0, -1), 7)]
    ps += [metal(collar(0.44, 0.18, 0.14), '#6f9cc0', '#ffffff', '#c4e0f0')]+[gem((0, f*0.17, 0.62), 0.13, 0.1, SEA, (0, f, 0)) for f in F2]
    ps += [puff((q, q*0.8, q*0.5), '#fbffff', i, 1, (x, 0, z)) for i, (x, z, q) in enumerate(((-0.42, 0.8, 0.26), (0.5, 0.82, 0.3), (0.0, 0.74, 0.3), (0.22, 0.76, 0.2)))]; return ps
@item('CrystalBoomerang', [(V(-0.1, 0, 1.4), 2.1, 15, 10)])
def crystalboom():
    """A boomerang split off a singing crystal: violet and rose facets, a silver spine, a star in the elbow."""
    P = catmull(BOOM, 15); VV, FF, FC = [], [], []; tone = [rgb(c) for c in ('#8a5cf0', '#d8b8ff', '#f48ae0', '#6a3cd0', '#ffd0f6', '#b48cff')]
    for i, q in enumerate(P):
        d = norm(P[min(i+1, 14)]-P[max(i-1, 0)]); s = V(d[2], 0, -d[0]); w = (0.3+0.09*math.sin(PI*i/14)+0.05*(i % 2))*min(1, 0.35+min(i, 14-i)*0.5)
        for x, y in ((-1, 0), (-0.35, -0.17), (0.4, -0.14), (1, 0), (0.4, 0.14), (-0.35, 0.17)): VV.append(q+s*x*w+V(0, y*(0.6+0.4*min(1, min(i, 14-i)*0.5)), 0))
    for i in range(14):
        for k in range(6): a, b, c, e = i*6+k, i*6+(k+1) % 6, i*6+6+(k+1) % 6, i*6+6+k; t = (i*5+k*3); FF += [(a, b, c), (a, c, e)]; FC += [tone[t % 6], tone[(t+2) % 6]]
    FF += [tuple(reversed(range(6))), tuple(14*6+k for k in range(6))]; FC += [tone[0], tone[1]]
    p = Part(np.array(VV), FF, np.zeros((len(VV), 3)), None, 'body', False, 6); p.FC = np.array(FC); ps = [outward(p)]; e = P[7]
    for f in F2: ps += [metal(loft([V(q[0], f*0.17, q[2]) for q in P[2:13]], [0.02, 0.04, 0.02], '#ffffff', None, 5, 26), '#8a90b0', '#ffffff', '#ccd2ea'), star((e[0], f*0.2, e[2]), 0.24, '#ff50d8', 'glow', 0.3, (0, 0, 1)), star((e[0], f*0.2, e[2]), 0.24, '#ff50d8', 'glow', 0.3, (1, 0, 0))]
    ps += [shard((e[0]-0.2, 0, e[2]+0.25*s), (-0.75, 0, 0.5*s), 0.6, 0.13, tone[:4], 5, s) for s in F2]+[grip(-0.48, 0.42, 0.21, '#3c2a7a', '#7a5cd0', 10, 0.09).move((0.03, 0, 0))]; return ps
@item('Stormglass', [(V(0, 0, 2.6), 1.7, 25, 10)])
def thunderhammer():
    """The hammer that holds a storm: glass drum full of lightning between two caps of iron, copper coils, prongs."""
    ps = [stem(-0.9, 2.1, 0.13, 0.13, lambda p, *a: mix('#2a3650', '#4d648c', 0.5+0.5*math.sin(p[2]*6))), grip(-0.62, 0.6, 0.155, '#1b2740', '#3f5c92')]
    ps += [metal(collar(z, r, h), '#7a3a1c', '#ffcf9a', '#d9844a') for z, r, h in ((-0.8, 0.2, 0.18), (0.72, 0.2, 0.14), (1.9, 0.22, 0.26), (1.55, 0.17, 0.08), (1.4, 0.17, 0.08))]
    Rr = lambda p: turned(p, (1, 0, 0), (0, 0, 2.62))
    ps.append(Rr(lathe([(0.42, -0.5), (0.46, -0.3), (0.47, 0), (0.46, 0.3), (0.42, 0.5)], '#1476e8', seg=16, layer='glow')))
    for s in F2:
        ps.append(iron(Rr(lathe([(0.30, s*0.46), (0.58, s*0.5), (0.62, s*0.6), (0.62, s*0.88), (0.52, s*1.0), (0.24, s*1.04)], '#ffffff', seg=8)))); ps.append(metal(torus(0.3, 0.05, '#ffffff', (s*1.03, 0, 2.62), (0, PI/2, 0), 18, 6), '#7a3a1c', '#ffcf9a', '#d9844a')); ps.append(gem((s*1.0, 0, 2.62), 0.2, 0.16, ('#1476e8', '#6fd0ff', '#0a4fc0', '#c4f2ff'), (s, 0, 0)))
        ps.append(metal(torus(0.5, 0.045, '#ffffff', (s*0.36, 0, 2.62), (0, PI/2, 0), 22, 6), '#7a3a1c', '#ffcf9a', '#d9844a'))
    for k in range(4):  # bolts that crawl over the glass
        a = TAU*k/4+0.4; P = [V(-0.42+0.84*i/7, math.cos(a+0.3*(-1)**i)*0.49, 2.62+math.sin(a+0.3*(-1)**i)*0.49) for i in range(8)]; ps.append(loft(P, [0.022]*3, '#dff6ff', None, 4, 22))
    ps += [metal(loft([V(s*0.62, 0, 3.2), V(s*0.58, 0, 3.5), V(s*0.3, 0, 3.72)], [0.06, 0.05, 0.012], '#ffffff', None, 6, 9), '#7a3a1c', '#ffcf9a', '#d9844a') for s in F2]
    ps += [gem((0, 0, -0.96), 0.15, 0.26, ('#1476e8', '#6fd0ff', '#0a4fc0', '#c4f2ff'), (0, 0, -1))]; return ps

# Epic -------------------------------------------------------------------------------------------------------------------------------
def scythe(z, reach, drop, w, light, dark, rim, thick=0.09, n=20, side=-1, spine=0.0):
    """A long hooked blade that leaves the shaft at height z and curls down and outward."""
    L = [V(side*0.05, 0, z), V(side*reach*0.42, 0, z+0.42), V(side*reach*0.82, 0, z+0.05), V(side*reach, 0, z-drop)]
    return edge(L, lambda t: w*(1-t)**0.75*(0.75+0.5*math.sin(PI*min(1, t*1.6)))+0.006, lambda t: thick*(1-0.7*t), light, dark, rim, n=n, spine=spine)
def skull(at, s, bone='#efe6d2', dark='#2a2036', lit=None):
    x, y, z = at; ps = [ball((x, y, z+0.1*s), (0.30*s, 0.27*s, 0.29*s), lambda p, *a: mix('#b9a98c', bone, sm(0.5+(p[2]-z)*2.2/s)), None, 16, 11), box((0.34*s, 0.3*s, 0.2*s), bone, 0.05*s, (x, y-0.05*s, z-0.18*s), (0, 0, 0), 1.15, 2)]
    for k in F2: ps += [ball((x+k*0.115*s, y-0.225*s, z+0.06*s), (0.085*s, 0.06*s, 0.095*s), dark, None, 10, 7)]+([ball((x+k*0.115*s, y-0.27*s, z+0.055*s), 0.042*s, lit, None, 8, 6, layer='glow')] if lit else [])
    ps.append(cut(lathe([(0.045*s, 0), (0.001, 0.09*s)], '#ffffff', (x, y-0.27*s, z-0.09*s), seg=3), [rgb(dark)], 3))
    return ps+[box((0.05*s, 0.05*s, 0.11*s), '#fffaf0', 0.012*s, (x+0.075*s*i, y-0.2*s, z-0.26*s)) for i in (-1.5, -0.5, 0.5, 1.5)]
@item('Volcano', [(V(0, 0, 1.9), 2.4, 15, 8)])
def firesword():
    """A sword forged in a crater: black basalt split by running lava, a guard of horns and a flame that never leaves the tip."""
    L, LL = '#ff4a08', '#ffa51c'
    ps = [edge([V(0, 0, 0.75), V(0.04, 0, 2.2), V(0, 0, 4.4)], lambda t: 0.42*(1-0.15*t+0.10*math.sin(t*15))*min(1, (1-t)/0.2)**0.8, lambda t: 0.15*(1-0.5*t), '#5a3a3a', '#2a1a22', '#ff8a3a', n=20, spine=0.06, bev=0.2)]
    for f in F2:
        z = [0.95, 1.35, 1.75, 2.15, 2.6, 3.05, 3.5, 3.95]; P = [(0.09*(-1)**i, f*(0.155-0.018*i), q) for i, q in enumerate(z)]; ps.append(line(P, 0.05, L))
        ps += [line([P[i], (P[i][0]+0.22*(-1)**i, f*(0.10-0.01*i), P[i][2]+0.24)], 0.03, LL) for i in range(1, 7)]
        ps.append(gem((0, f*0.2, 0.62), 0.17, 0.13, ('#ff3a00', '#ffb020', '#c81800', '#ffd860'), (0, f, 0)))
    for i, (s, z, q) in enumerate(((1, 1.5, 0.55), (-1, 2.0, 0.6), (1, 2.7, 0.55), (-1, 3.2, 0.5), (1, 3.75, 0.45), (0, 4.2, 0.75))): ps.append(flame((s*0.36, 0, z), (s*0.55, 0, 1), q, 0.085, (L, LL), 0.2, i))
    ps += [loft([V(s*0.1, 0, 0.6), V(s*0.55, 0, 0.5), V(s*0.95, 0, 0.72), V(s*1.02, 0, 1.18)], [0.17, 0.15, 0.1, 0.008], lambda p, *a: mix('#3a2830', '#8a5a4a', sm((p[2]-0.6)*1.6)), None, 7, 14, angle=20) for s in F2]
    ps += [torus(0.155, 0.028, L, (s*0.4, 0, 0.54), (0, PI/2, 0), 12, 5, layer='glow') for s in F2]
    ps += [grip(-0.6, 0.46, 0.135, '#4a1a14', '#a03a20'), gold(collar(-0.66, 0.17, 0.14)), rock((0.42, 0.4, 0.42), '#3a2830', 5, 1, 0.3, (0, 0, -0.92)), ball((0, 0, -0.92), 0.17, L, None, 10, 8, layer='glow')]; return ps
@item('SoulScythe', [(V(-0.6, 0, 2.9), 1.9, 15, 8)])
def soulscythe():
    """A ferryman's scythe: driftbone shaft, green soul-glass along the blade, three little ghosts that ride on it."""
    G, GG = '#12c46a', '#5cf0a0'; P = [V(0.1, 0, -2.3), V(0, 0, -0.6), V(0, 0, 0.8), V(0.14, 0, 2.2), V(0.02, 0, 3.4)]
    ps = [loft(P, [0.12, 0.125, 0.12, 0.13, 0.17], wood('#4a3a5c', '#8874a0', 7), None, 9, 34), grip(-0.6, 0.6, 0.145, '#2a2040', '#5c4a80'), scythe(3.3, 2.35, 1.35, 0.44, '#7c8aa8', '#38405c', '#c8ffe0', 0.12, 20)]
    ps += [line([(-0.35, f*0.13, 3.48), (-1.0, f*0.115, 3.66), (-1.6, f*0.09, 3.42), (-2.05, f*0.05, 2.85)], 0.045, G) for f in F2]
    ps += skull((0.03, -0.12, 3.42), 1.05, lit=G)+[metal(torus(0.2, 0.05, '#ffffff', (0.05, 0, z)), '#4a5068', '#d8e0f0', '#8a94b0') for z in (2.95, 2.75)]
    ps.append(edge([V(0.15, 0, 3.4), V(0.5, 0, 3.62), V(0.95, 0, 3.5)], lambda t: 0.17*(1-t)+0.004, lambda t: 0.09*(1-0.7*t), '#7c8aa8', '#38405c', '#c8ffe0', n=8))
    for i, (x, z, s) in enumerate(((-0.8, 4.35, 1.0), (-1.55, 4.0, 0.8), (0.62, 2.35, 0.75))):
        ps.append(loft([V(x, -0.05, z), V(x+0.06*s, -0.05, z-0.16*s), V(x+0.2*s, 0, z-0.36*s), V(x+0.14*s, 0.04, z-0.6*s)], [0.13*s, 0.17*s, 0.1*s, 0.01], GG, None, 10, 12, layer='glow')); ps += [ball((x+k*0.06*s, -0.2*s, z-0.03*s), (0.03*s, 0.03*s, 0.045*s), '#123a2a', None, 7, 5) for k in F2]
    ps += [metal(blade([V(0.1, 0, -2.2), V(0.12, 0, -2.6), V(0.1, 0, -3.0)], [0.1, 0.13, 0.0], (0, -1, 0), '#ffffff', None, 0.06, 7, 4), '#4a5068', '#d8e0f0', '#8a94b0'), loft([V(0.12, 0, 2.7), V(0.35, -0.05, 2.62), V(0.42, 0, 2.45)], [0.02]*3, '#8a94b0', None, 4, 6)]; return ps
@item('StormSpear', [(V(0, 0, 4.6), 1.8, 15, 8)])
def stormspear():
    """A spear struck out of a thundercloud: a jagged head like a frozen bolt, a cloud caught under it, rings that hum."""
    B, BB = '#2a7cff', '#7cd0ff'; STEEL = ('#4a6090', '#22304f', '#dcefff')
    ps = [stem(-2.8, 3.6, 0.12, 0.12, lambda p, *a: mix('#22304f', '#3f5a8c', 0.5+0.5*math.sin(p[2]*4))), grip(-0.62, 0.62, 0.143, '#1a2238', '#f0c048')]
    ps += [line([on(0.9+0.34*i, 1.9*i, 0.14) for i in range(8)], 0.032, B), line([on(-0.9-0.3*i, 1.9*i, 0.135) for i in range(6)], 0.032, B)]
    zig = [(0, 3.75, 0.2), (0.34, 4.35, 0.34), (-0.12, 4.75, 0.3), (0.3, 5.35, 0.26), (0.0, 5.8, 0.18), (0.12, 6.9, 0.01)]; VV, FF, FC = [], [], []
    for x, z, w in zig: VV += [V(x-w, 0, z-0.12), V(x, -w*0.36-0.02, z), V(x+w, 0, z+0.12), V(x, w*0.36+0.02, z)]
    for i in range(5):
        for k in range(4): FF.append((i*4+k, i*4+(k+1) % 4, i*4+4+(k+1) % 4, i*4+4+k)); FC.append(rgb(('#8fb4ec', '#e6f6ff', '#4a6cae', '#2c447c')[(k+i) % 4]))
    FF += [(3, 2, 1, 0), (20, 21, 22, 23)]; FC += [rgb('#22304f')]*2; p = Part(np.array(VV), FF, np.zeros((24, 3)), None, 'body', False, 8); p.FC = np.array(FC); ps.append(outward(p))
    ps += [line([(x+0.02, f*(w*0.36+0.05), z) for x, z, w in zig[:-1]]+[(0.1, f*0.04, 6.5)], 0.045, B) for f in F2]
    ps += [shade(puff((q, q*0.85, q*0.75), lambda p, *a: mix('#6a7698', '#e2eaf6', sm((p[2]-3.35)*2)), i, 2, (x, y, z))) for i, (x, y, z, q) in enumerate(((0, 0, 3.62, 0.75), (0.36, -0.05, 3.5, 0.56), (-0.36, 0.05, 3.52, 0.6), (0.12, -0.26, 3.45, 0.5), (-0.14, 0.24, 3.42, 0.5)))]
    for s in F2: ps.append(loft([V(s*0.3, 0, 3.4), V(s*0.5, 0, 3.1), V(s*0.32, 0, 2.95), V(s*0.52, 0, 2.6)], [0.05, 0.045, 0.04, 0.005], BB, None, 4, 9, layer='glow'))
    ps += [metal(torus(0.24, 0.045, '#ffffff', (0, 0, z)), '#7a5a10', '#fff0a0', '#e8b83a') for z in (2.7, 2.3)]+[shard((0, 0, -2.75), (0, 0, -1), 0.5, 0.13, [rgb(c) for c in ('#2a7cff', '#a8e0ff', '#1c50c0')], 5)]; return ps
@item('Prism', [(V(0, 0, 1.0), 1.7, 10, 10)])
def shuriken():
    """A star that turns by itself: four crescent blades of prism glass round a floating eye, sigils between them."""
    c = V(0, 0, 1.0); tone = (('#c79aff', '#6a3ce0', '#ffffff'), ('#7ae0ff', '#1c7ad0', '#ffffff'), ('#ff9ae0', '#c02c9c', '#ffffff'), ('#8cf0c0', '#149a74', '#ffffff')); ps = []
    for k in range(4):
        a = TAU*k/4+PI/4; R = lambda r, b: c+V(math.sin(a+b)*r, 0, math.cos(a+b)*r); l, d, r = tone[k]
        ps.append(edge([R(0.34, -0.5), R(0.86, -0.18), R(1.26, 0.2), R(1.4, 0.62)], lambda t: 0.27*math.sin(PI*(0.22+0.78*t))**0.8+0.004, lambda t: 0.1*(1-0.8*t), l, d, r, n=12, spine=0.03)); ps += [line([R(0.45, -0.32)+V(0, f*0.105, 0), R(0.86, -0.1)+V(0, f*0.095, 0), R(1.18, 0.22)+V(0, f*0.055, 0)], 0.03, ('#9a4cff', '#18a8ff', '#ff38b8', '#18d08a')[k]) for f in F2]
        q = R(0.62, 0.62); ps += [star(tuple(q), 0.15, '#ffd23a', 'glow', 0.4, (0, 0, 1))]
    ps += [gold(torus(0.36, 0.07, '#ffffff', tuple(c), (PI/2, 0, 0), 24, 7)), gold(torus(0.5, 0.025, '#ffffff', tuple(c), (PI/2, 0, 0), 28, 5))]
    for f in F2: ps += [ball((0, f*0.06, 1.0), (0.27, 0.13, 0.27), '#f4f0ff', None, 16, 10), ball((0, f*0.155, 1.0), (0.14, 0.05, 0.14), '#8a2cff', None, 12, 8, layer='glow'), ball((0, f*0.195, 1.0), (0.035, 0.025, 0.11), '#1c0c3a', None, 8, 6)]
    return ps

# Legendary --------------------------------------------------------------------------------------------------------------------------
@item('ThorHammer', [(V(0, 0, 2.4), 1.7, 25, 10)])
def thor():
    """The thunderer's hammer: a square head of grey star-iron, knotwork on every face, a leather strap with a wolf's tooth."""
    M = ('#4a5262', '#e8eef6', '#98a4b6'); B = '#1c84ff'
    ps = [stem(-0.85, 1.75, 0.13, 0.14, wood('#5a3a26', '#a87446')), helix(-0.6, 0.62, 0.15, 0.15, 7, 0.05, 0.05, '#7a4a2e', 84, 0, 5), helix(-0.6, 0.62, 0.15, 0.15, 7, 0.035, 0.035, '#c08a54', 84, PI, 5)]
    ps += [metal(collar(z, r, h), *M) for z, r, h in ((-0.82, 0.2, 0.22), (0.8, 0.19, 0.14), (1.72, 0.24, 0.26))]
    ps.append(metal(box((2.1, 1.1, 1.1), '#ffffff', 0.2, (0, 0, 2.42), (0, 0, 0), 1, 1), *M))
    for s in F2: ps += [metal(box((0.2, 1.24, 1.24), '#ffffff', 0.09, (s*0.62, 0, 2.42)), '#8a5c10', '#fff0b0', '#e8b440'), metal(box((0.16, 0.86, 0.86), '#ffffff', 0.12, (s*1.08, 0, 2.42)), *M), metal(torus(0.26, 0.04, '#ffffff', (s*1.17, 0, 2.42), (0, PI/2, 0), 18, 5), '#8a5c10', '#fff0b0', '#e8b440'), line([(s*1.175, -0.12, 2.62), (s*1.185, 0.05, 2.46), (s*1.185, -0.05, 2.4), (s*1.175, 0.12, 2.2)], 0.04, B)]
    for f in F2:  # triquetra
        c = V(0, f*0.565, 2.42); K = [c+V(0.17*(math.sin(t)+2*math.sin(2*t)), f*0.012*math.cos(3*t), 0.17*(math.cos(t)-2*math.cos(2*t))) for t in np.linspace(0, TAU, 49)]
        ps += [loft([q*V(0.8, 1, 0.8)+V(0, 0, 2.42*0.2) for q in K], [0.035]*3, B, None, 5, 60, layer='glow'), gold(torus(0.43, 0.03, '#ffffff', tuple(c), (PI/2, 0, 0), 28, 5))]
    ps += [loft([V(0, 0, -0.92), V(0.24, -0.04, -1.2), V(0.16, 0, -1.6), V(-0.12, 0.03, -1.45), V(-0.05, 0, -0.95)], [0.035]*5, '#7a4a2e', None, 6, 22), blade([V(0.1, -0.03, -1.58), V(0.12, -0.03, -1.82), V(0.24, -0.03, -2.02)], [0.07, 0.075, 0.0], (0, -1, 0), '#fff6e2', None, 0.05, 7, 4)]; return ps
@item('Dragon', [(V(0, 0, 2.2), 2.6, 15, 8)])
def excalibur():
    """The king's sword: a broad mirror blade with a fuller of light, a guard like two wings, a crown on the pommel."""
    S = ('#0a50d0', '#4aa8ff', '#0a349a', '#a8dcff')
    ps = [sword(0.8, 4.9, 0.4, 0.13, '#dbe8f6', '#8ea6c4', '#ffffff', 0.17, 0.05, 18, 0.24)]
    ps += [loft([V(0, f*0.12, 0.95), V(0, f*0.11, 2.4), V(0, f*0.075, 4.0)], [(0.07, 0.02, 0.02), (0.06, 0.02, 0.02), (0.01, 0.01, 0.01)], '#ffc21c', None, 6, 10, layer='glow') for f in F2]
    for f in F2:
        for i, z in enumerate((1.25, 1.65, 2.05, 2.45, 2.85)): ps += [gold(loft([V(-0.2, f*0.095, z-0.06), V(0, f*0.135, z+0.05), V(0.2, f*0.095, z-0.06)], [0.012, 0.022, 0.012], '#ffffff', None, 4, 7))]
    for s in F2:
        ps.append(gold(loft([V(s*0.05, 0, 0.64), V(s*0.5, 0, 0.58), V(s*0.95, 0, 0.74), V(s*1.22, 0, 1.12)], [(0.17, 0.16, 0.16), (0.13, 0.13, 0.13), (0.1, 0.1, 0.1), 0.012], '#ffffff', None, 9, 16)))
        ps += [gold(blade([V(s*(0.3+0.2*i), 0, 0.62+0.03*i*i), V(s*(0.42+0.24*i), 0, 0.98+0.06*i), V(s*(0.5+0.27*i), 0, 1.42-0.02*i+0.02*i*i)], [0.05, 0.1, 0.0], (0, -1, 0), '#ffffff', None, 0.045, 7, 4)) for i in range(4)]; ps.append(curl((s*0.42, 0.36), 0.17, 0.03, 1.1, 0.045, s, PI*0.5, 16))
    for f in F2: ps += [gem((0, f*0.16, 0.66), 0.2, 0.15, S, (0, f, 0)), gold(torus(0.215, 0.04, '#ffffff', (0, f*0.15, 0.66), (PI/2, 0, 0), 18, 5))]
    ps += [grip(-0.62, 0.42, 0.135, '#143a8a', '#3c74d8'), gold(helix(-0.6, 0.4, 0.15, 0.15, 3, 0.02, 0.02, '#ffffff', 40, 0, 4)), gold(collar(-0.68, 0.18, 0.14)), ball((0, 0, -0.92), 0.2, '#0a50d0', None, 14, 9, layer='glow'), gold(torus(0.2, 0.045, '#ffffff', (0, 0, -0.86), (0, 0, 0), 18, 6))]
    ps += [gold(cut(lathe([(0.055, 0), (0.001, 0.22)], '#ffffff', seg=5), [rgb('#ffffff')], 5)) and turned(gold(lathe([(0.06, 0), (0.001, 0.24)], '#ffffff', seg=5)), (math.cos(a)*0.35, math.sin(a)*0.35, -1), (math.cos(a)*0.19, math.sin(a)*0.19, -0.92)) for a in np.linspace(0, TAU, 6, endpoint=False)]; return ps
@item('PhoenixSpear', [(V(0, 0, 4.4), 2.0, 15, 8)])
def phoenix():
    """A phoenix that became a spear: its beak is the point, its wings open under the head, its tail wraps the shaft."""
    F, FF_ = '#ff5410', '#ffb01c'; lay = [('#c9281a', '#ff7a2a'), ('#e8541c', '#ffb23a'), ('#ffa01c', '#fff0a0')]
    ps = [stem(-2.7, 3.7, 0.115, 0.12, lambda p, *a: mix('#7a1a18', '#c8442a', 0.5+0.5*math.sin(p[2]*5))), grip(-0.62, 0.62, 0.142, '#5a1010', '#ffa83a')]
    ps.append(edge([V(0, 0, 4.7), V(0, 0, 5.5), V(0, 0, 6.8)], lambda t: 0.34*(math.sin(PI*0.5*min(1, t/0.3+0.25)) if t < 0.25 else (1-(t-0.25)/0.75)**0.9)+0.004, lambda t: 0.14*(1-0.7*t), '#ffd45a', '#d8801c', '#fff6c8', n=14, spine=0.05))
    ps += [loft([V(0, 0, 3.5), V(0, 0, 3.95), V(0, 0, 4.4), V(0, 0, 4.85)], [0.16, 0.34, 0.33, 0.2], lambda p, *a: mix('#c9281a', '#ff9a2a', sm((p[2]-3.5)*0.9)), None, 14, 12)]
    for s in F2:
        ps += [ball((s*0.2, -0.25, 4.5), (0.085, 0.05, 0.085), '#fff6d8', None, 10, 7), ball((s*0.2, -0.29, 4.5), (0.05, 0.03, 0.055), F, None, 8, 6, layer='glow'), ball((s*0.2, 0.25, 4.5), (0.085, 0.05, 0.085), '#fff6d8', None, 10, 7)]
        for j in range(3):
            for i in range(5-j):
                a = 0.35+0.27*i+0.1*j; b = V(s*0.24, 0.06*(1-j), 3.95-0.05*j); d = V(s*math.sin(a), 0, math.cos(a)); q = (1.75-0.2*abs(i-1.2))*(1-0.27*j); lo, hi = lay[j]
                ps.append(blade([b, b+d*q*0.4+V(0, 0, 0.1), b+d*q*0.78+V(0, 0, 0.12), b+d*q], [0.07, 0.17, 0.15, 0.0], (0, -1, 0.05), lambda p, u, v, lo=lo, hi=hi: mix(lo, hi, sm(u*1.15)), None, 0.04, 9, 4))
        ps.append(flame((s*0.5, 0, 4.05), (s*0.9, 0, 0.75), 1.25, 0.06, (F, FF_), 0.12, s))
    ps += [flame((0.0, -0.05, 4.75), d, q, 0.055, (F, FF_), 0.2, i) for i, (d, q) in enumerate((((0.5, 0.3, 0.7), 0.6), ((-0.5, 0.3, 0.7), 0.6), ((0, 0.6, 0.7), 0.7)))]
    ps += [helix(1.0, 3.4, 0.14, 0.17, 2.2, 0.04, 0.06, FF_, 44, k*PI, 5, layer='glow') for k in range(2)]+[gold(collar(z, r, h)) for z, r, h in ((-0.74, 0.19, 0.16), (0.74, 0.19, 0.16), (3.48, 0.22, 0.2))]
    for i, a in enumerate((-0.45, 0, 0.45)): ps.append(blade([V(0, 0, -2.6), V(math.sin(a)*0.35, 0, -3.0), V(math.sin(a)*0.75, 0, -3.5-0.2*(i == 1))], [0.06, 0.15, 0.03], (0, -1, 0), lambda p, u, v: mix('#c9281a', '#ffc23a', u), None, 0.035, 9, 4)); ps.append(ball((math.sin(a)*0.72, 0, -3.42-0.2*(i == 1)), (0.1, 0.05, 0.12), F, None, 10, 7, layer='glow'))
    return ps

# Mythic -----------------------------------------------------------------------------------------------------------------------------
@item('Galaxy', [(V(-0.6, 0, 3.0), 2.2, 15, 8)])
def deathscythe():
    """Death's own scythe: a black blade as long as an angler, a cracked skull, a spine for a shaft and stars inside the dark."""
    P1, P2 = '#8a1cff', '#c86aff'
    ps = [stem(-2.6, 3.5, 0.1, 0.11, '#1c1428')]
    for i in range(20):
        z = 0.85+0.135*i if i < 19 else 3.4
        if i < 19: ps.append(metal(turned(lathe([(0.1, -0.055), (0.2, 0), (0.1, 0.055)], '#ffffff', seg=6), (0, 0, 1), (0, 0, z), i*0.2), '#6a5e80', '#f4ecff', '#b6a8cc'))
    ps += [metal(turned(lathe([(0.1, -0.055), (0.185, 0), (0.1, 0.055)], '#ffffff', seg=6), (0, 0, 1), (0, 0, -0.95-0.145*i), i*0.2), '#6a5e80', '#f4ecff', '#b6a8cc') for i in range(11)]
    ps += [grip(-0.7, 0.7, 0.15, '#1a1026', '#5a2c8c'), scythe(3.6, 3.0, 1.9, 0.6, '#4a3a6c', '#191026', '#e2c0ff', 0.14, 26)]
    ps += [line([(-0.4, f*0.15, 3.85), (-1.25, f*0.135, 4.08), (-2.1, f*0.1, 3.72), (-2.7, f*0.05, 2.8)], 0.055, P1) for f in F2]
    ps += [edge([V(-0.5-0.55*i, 0, 4.05+0.1*i-0.05*i*i), V(-0.62-0.6*i, 0, 4.42+0.08*i-0.05*i*i), V(-0.95-0.62*i, 0, 4.72-0.03*i*i)], lambda t: 0.13*(1-t)+0.004, lambda t: 0.07*(1-0.6*t), '#4a3a6c', '#191026', '#e2c0ff', n=6) for i in range(3)]
    ps += skull((0.02, -0.14, 3.66), 1.5, '#e6dcf0', '#120a1c', P1)+[loft([V(s*0.3, 0, 3.95), V(s*0.62, 0, 4.2), V(s*0.6, 0, 4.7)], [0.12, 0.09, 0.006], '#2a1c3c', None, 7, 9) for s in F2]
    rng = np.random.default_rng(3); ps += [star((-0.55-1.7*q, f*0.17, 3.86+0.1*math.sin(q*5)-0.35*q*q), 0.07+0.05*rng.random(), P2, 'glow', 0.35) for f in F2 for q in (0.12, 0.42, 0.8)]
    ps += [metal(blade([V(0, 0, -2.5), V(0, 0, -2.95), V(0, 0, -3.5)], [0.08, 0.17, 0.0], (0, -1, 0), '#ffffff', None, 0.07, 8, 4), '#191026', '#e2c0ff', '#4a3a6c'), gem((0, 0, -2.55), 0.15, 0.2, (P1, P2, '#4a0ca0', '#e8b8ff'), (0, 0, -1))]
    ps += [blade([V(0.12, 0.05, 3.3), V(0.45, 0.05, 2.9), V(0.4, 0.08, 2.35), V(0.7, 0.05, 1.8)], [0.12, 0.2, 0.16, 0.02], (0.2, -1, 0), lambda p, u, v: mix('#3a2058', '#120a1c', sm(abs(v)+u*0.3)), None, 0.02, 11, 5, 0.03)]; return ps
@item('DragonSword', [(V(0, 0, 2.1), 2.7, 15, 8)])
def dragonsword():
    """A sword breathed out by a dragon: its head bites the blade, wings are the guard, the tail winds round the grip."""
    R = lambda p, *a: mix('#7a1420', '#e8482e', sm(0.5+(p[2]-0.8)*0.6)); L = '#ff4e10'
    ps = [edge([V(0, 0, 1.2), V(0.07, 0, 2.6), V(-0.04, 0, 5.0)], lambda t: 0.45*(1-0.25*t+0.09*math.sin(t*19))*min(1, (1-t)/0.22)**0.85, lambda t: 0.14*(1-0.5*t), '#ffcf6a', '#a8402a', '#fff2c0', n=22, spine=0.04)]
    ps += [line([(0.0, f*0.15, 1.5), (0.09, f*0.135, 2.2), (0.0, f*0.12, 2.9), (0.05, f*0.095, 3.6), (0, f*0.06, 4.3)], 0.055, L) for f in F2]
    # head: jaws on both sides of the blade
    ps.append(loft([V(0, 0, 0.5), V(0, 0, 0.85), V(0, 0, 1.2)], [(0.24, 0.24, 0.24), (0.42, 0.34, 0.34), (0.34, 0.3, 0.3)], R, None, 12, 9))
    for f in F2:
        ps.append(loft([V(0, f*0.2, 1.05), V(0, f*0.32, 1.45), V(0, f*0.27, 1.85), V(0, f*0.18, 2.05)], [(0.34, 0.16, 0.12), (0.27, 0.15, 0.1), (0.19, 0.12, 0.08), (0.05, 0.04, 0.03)], R, None, 10, 11, (1, 0, 0)))
        ps += [cut(turned(lathe([(0.05, 0), (0.001, 0.2)], '#ffffff', seg=5), (s*0.2, -f*0.5, 0.75), (s*x, f*0.21, z)), [rgb('#fff6e0'), rgb('#e8d8b8')], 5) for s in F2 for x, z in ((0.26, 1.45), (0.2, 1.72))]
        for s in F2: ps += [ball((s*0.25, f*0.36, 1.18), (0.1, 0.07, 0.085), '#fff2c0', None, 10, 7), ball((s*0.265, f*0.4, 1.19), (0.05, 0.045, 0.07), L, None, 8, 6, layer='glow'), blade([V(s*0.3, f*0.36, 1.1), V(s*0.27, f*0.44, 1.28), V(s*0.16, f*0.42, 1.4)], [0.03, 0.06, 0.01], (0, f, 0.3), '#7a1420', None, 0.05, 6, 4)]
    for s in F2:
        ps += [loft([V(s*0.3, 0, 0.8), V(s*0.6, 0, 0.62), V(s*0.72, 0, 0.98)], [0.12, 0.085, 0.006], '#f4d8a0', None, 7, 9), loft([V(s*0.32, 0, 1.05), V(s*0.62, 0, 1.15), V(s*0.7, 0, 1.5)], [0.08, 0.06, 0.006], '#f4d8a0', None, 6, 8)]
        tips = [V(s*1.75, 0, 1.75), V(s*1.95, 0, 1.0), V(s*1.7, 0, 0.35), V(s*1.1, 0, 0.12)]; root = V(s*0.28, 0.02, 0.72)
        for i, t in enumerate(tips): ps.append(loft([root, (root+t)/2+V(0, 0, 0.18-0.03*i), t], [0.075, 0.05, 0.01], '#7a1420', None, 6, 9))
        VV, FF, C = [], [], []
        for i in range(3):
            for u in np.linspace(0, 1, 6):
                a = root+(tips[i]-root)*u+V(0, 0, (0.18-0.03*i)*4*u*(1-u)*0.5); b = root+(tips[i+1]-root)*u+V(0, 0, (0.15-0.03*i)*4*u*(1-u)*0.5)
                for v in np.linspace(0, 1, 5): q = a+(b-a)*v; q = q-(q-root)*0.22*math.sin(PI*v)*u*u; VV += [q+V(0, 0.018, 0), q-V(0, 0.018, 0)]; C += [mix('#ff9a3a', '#b8281e', sm(u*1.1+0.15*math.sin(PI*v)))]*2
            o = i*60
            for x in range(5):
                for y in range(4): p0 = o+(x*5+y)*2; FF += [(p0, p0+2, p0+12, p0+10), (p0+1, p0+11, p0+13, p0+3)]
            FF += [(o+(25+y)*2, o+(25+y)*2+2, o+(25+y)*2+3, o+(25+y)*2+1) for y in range(4)]
        ps.append(Part(np.array(VV), FF, np.array(C), None, 'body', False, 50))
    ps += [grip(-0.64, 0.48, 0.135, '#3a0c14', '#8a2a24'), loft([on(0.5-1.15*t, TAU*2.2*t, 0.17) for t in np.linspace(0, 1, 30)]+[V(0.1, 0, -0.95), V(-0.12, 0, -1.25), V(0.1, 0, -1.6)], [0.075, 0.06, 0.05, 0.02], R, None, 7, 50), cut(blade([V(0.08, 0, -1.55), V(0.14, 0, -1.8), V(0.1, 0, -2.1)], [0.03, 0.17, 0.0], (0, -1, 0), '#ffffff', None, 0.04, 6, 4), [rgb('#f4d8a0'), rgb('#ffb04a')], 4)]; return ps
@item('Celestial', [(V(0, 0, 1.4), 2.7, 15, 8)])
def thunderbolt():
    """Zeus' own bolt: solid lightning with a core of white-gold, held by a ring of laurel; small bolts orbit it."""
    Y, YY = '#ffb800', '#ffe45a'; Z = [(0.0, -2.3, 0.01), (0.22, -1.35, 0.2), (-0.12, -1.0, 0.27), (0.05, 0.0, 0.17), (0.12, 0.85, 0.3), (0.6, 1.6, 0.42), (-0.2, 2.1, 0.46), (0.36, 3.2, 0.36), (-0.12, 3.6, 0.32), (0.16, 5.2, 0.01)]; ps = []
    for grow, layer, cols in ((1.0, 'body', ('#ffd23a', '#fff8d0', '#d8901c', '#ffe88a')),):
        VV, FF, FC = [], [], []
        for x, z, w in Z: w *= grow; VV += [V(x-w, 0, z-w*0.35), V(x, -w*0.42-0.03, z), V(x+w, 0, z+w*0.35), V(x, w*0.42+0.03, z)]
        for i in range(len(Z)-1):
            for k in range(4): FF.append((i*4+k, i*4+(k+1) % 4, i*4+4+(k+1) % 4, i*4+4+k)); FC.append(rgb(cols[(k+i) % 4]))
        n = len(Z)*4-4; FF += [(3, 2, 1, 0), (n, n+1, n+2, n+3)]; FC += [rgb(cols[0])]*2; p = Part(np.array(VV), FF, np.zeros((len(VV), 3)), None, layer, False, 8); p.FC = np.array(FC); ps.append(outward(p))
    ps += [line([(x, f*(w*0.42+0.05), z) for x, z, w in Z[1:-1]], 0.07, Y) for f in F2]
    for x, z, dx, dz in ((0.95, 1.7, 0.75, 0.75), (-0.62, 2.0, -0.7, 0.55), (0.68, 3.25, 0.55, 0.7), (-0.4, 3.55, -0.5, 0.6), (-0.36, -1.05, -0.45, -0.5), (0.4, -1.3, 0.4, -0.5)): ps.append(loft([V(x*0.7, 0, z), V(x+dx*0.45, 0, z+dz*0.2), V(x+dx*0.4, 0, z+dz*0.5), V(x+dx, 0, z+dz)], [0.075, 0.06, 0.05, 0.004], YY, None, 4, 9, layer='glow'))
    ps += [grip(-0.5, 0.55, 0.2, '#f4ecff', '#8a6ad0', 12, 0.1)]+[gold(collar(z, 0.27, 0.16)) for z in (-0.6, 0.64)]
    for s in F2:
        for i in range(6): a = 0.25+0.42*i; q = V(s*math.sin(a)*0.62, -0.02, 0.98-0.0+0.0*i-math.cos(a)*0.42); d = V(s*math.cos(a), -0.25, math.sin(a)); ps.append(gold(blade([q, q+norm(d)*0.16+V(s*0.03, 0, 0), q+norm(d)*0.34], [0.02, 0.075, 0.0], (0.0, -1, 0), '#ffffff', None, 0.03, 6, 4)))
        ps.append(gold(loft([V(s*0.02, 0, 0.56), V(s*0.45, 0, 0.62), V(s*0.63, 0, 1.0), V(s*0.45, 0, 1.38)], [0.04, 0.035, 0.03, 0.01], '#ffffff', None, 6, 14)))
    return ps
@item('InfernalTrident', [(V(0, 0, 4.4), 2.0, 15, 8)])
def infernal():
    """A trident pulled out of a volcano's heart: obsidian tines with molten edges, chains, a horned face with a furnace in its mouth."""
    L, LL = '#ff3c00', '#ff9a10'; OBS = ('#3a2030', '#8a4a50', '#ff8a4a')
    ps = [stem(-2.7, 3.4, 0.13, 0.15, lambda p, *a: mix('#241620', '#5a2c34', 0.5+0.5*math.sin(p[2]*4+2*math.sin(math.atan2(p[1], p[0])*2)))), grip(-0.64, 0.64, 0.155, '#1a0c12', '#7a1e1a')]
    ps += [line([on(0.9+0.4*i, 1.1*(-1)**i, 0.14) for i in range(7)], 0.034, L), line([on(-0.9-0.34*i, 1.1*(-1)**i, 0.14) for i in range(6)], 0.034, L)]
    ps += [loft([V(0, 0, 3.0), V(0, 0, 3.4), V(0, 0, 3.85), V(0, 0, 4.1)], [0.2, 0.46, 0.42, 0.22], lambda p, *a: mix('#2a141c', '#8a2c28', sm((p[2]-3.0)*0.9)), None, 12, 11, angle=25)]
    for f in F2:
        ps += [ball((0, f*0.38, 3.32), (0.24, 0.1, 0.13), '#16080c', None, 12, 7), ball((0, f*0.42, 3.31), (0.18, 0.08, 0.085), LL, None, 10, 7, layer='glow')]+[cut(turned(lathe([(0.035, 0), (0.001, 0.13)], '#ffffff', seg=4), (0, 0, k), (x, f*0.47, 3.31-k*0.12)), [rgb('#ffe8c8')], 4) for x in (-0.13, 0, 0.13) for k in F2]
        ps += [loft([V(s*0.34, f*0.33, 3.8), V(s*0.2, f*0.42, 3.66), V(s*0.08, f*0.42, 3.58)], [0.03, 0.065, 0.015], L, None, 5, 8, layer='glow') for s in F2]
    for s in F2:
        arm = [V(s*0.2, 0, 3.75), V(s*0.72, 0, 3.6), V(s*1.12, 0, 3.95), V(s*1.05, 0, 4.7)]; ps.append(loft(arm, [0.17, 0.16, 0.14, 0.11], lambda p, *a: mix('#241620', '#6a3038', sm((p[2]-3.5)*1.2)), None, 7, 16, angle=22)); ps.append(edge([V(s*1.05, 0, 4.5), V(s*1.14, 0, 5.1), V(s*0.86, 0, 6.05)], lambda t: 0.24*(1-t)**0.7*(0.7+0.5*math.sin(PI*min(1, t*2)))+0.004, lambda t: 0.11*(1-0.6*t), *('#7a4450', '#2a1620', '#ff8a4a'), n=12, spine=0.05))
        ps += [line([(s*1.06, f*0.12, 4.7), (s*1.1, f*0.11, 5.15), (s*0.95, f*0.06, 5.7)], 0.035, L) for f in F2]+[loft([V(s*0.36, 0, 3.9), V(s*0.62, 0, 4.12), V(s*0.52, 0, 4.55)], [0.11, 0.085, 0.006], '#e8d0b0', None, 7, 9)]
        ps += [edge([V(s*1.18, 0, 3.95), V(s*1.42, 0, 4.0), V(s*1.62, 0, 4.3)], lambda t: 0.11*(1-t)+0.004, lambda t: 0.07*(1-0.5*t), '#7a4450', '#2a1620', '#ff8a4a', n=6)]
        Q = catmull([V(s*0.98, 0, 3.66), V(s*0.8, 0, 3.0), V(s*0.45, 0, 2.62), V(s*0.12, 0, 2.6)], 60); far = np.cumsum([0]+[np.linalg.norm(Q[i+1]-Q[i]) for i in range(59)])
        for i in range(11):
            j = int(np.searchsorted(far, far[-1]*(i+0.5)/11)); d = norm(Q[min(j+1, 59)]-Q[max(j-1, 0)]); r = torus(0.085, 0.028, '#ffffff', seg=10, sec=5); r.V = r.V*V(1.35, 0.85, 1); r.V = np.array([v if i % 2 else V(v[0], -v[2], v[1]) for v in r.V])
            e = np.cross(V(0, 1, 0), d); r.V = np.array([Q[j]+d*v[0]+V(0, 1, 0)*v[1]+e*v[2] for v in r.V]); ps.append(iron(r))
    ps.append(edge([V(0, 0, 4.0), V(0, 0, 5.1), V(0, 0, 6.7)], lambda t: 0.36*(0.55+0.45*math.sin(PI*min(1, t*1.7)))*min(1, (1-t)/0.45)**0.9+0.004, lambda t: 0.14*(1-0.6*t), '#7a4450', '#2a1620', '#ff8a4a', n=16, spine=0.05))
    ps += [line([(0, f*0.15, 4.2), (0.07, f*0.14, 4.7), (-0.05, f*0.13, 5.2), (0.02, f*0.075, 6.0)], 0.055, L) for f in F2]+[flame((x, 0, z), (x*0.5, 0, 1), q, 0.07, (L, LL), 0.2, i) for i, (x, z, q) in enumerate(((0.32, 5.0, 0.6), (-0.3, 5.3, 0.6), (1.25, 5.2, 0.5), (-1.25, 5.2, 0.5)))]
    ps += [gold(collar(z, r, h)) for z, r, h in ((-0.76, 0.2, 0.16), (0.76, 0.2, 0.16), (2.95, 0.25, 0.2))]+[loft([V(0, 0, -2.6), V(0, 0, -2.95), V(0, 0, -3.5)], [0.14, 0.2, 0.004], '#3a2030', None, 6, 9, angle=12), torus(0.19, 0.035, L, (0, 0, -2.86), seg=14, sec=5, layer='glow')]; return ps

# Godly ------------------------------------------------------------------------------------------------------------------------------
@item('Leviathan', [(V(0, 0, 4.4), 2.2, 15, 8)])
def emperor():
    """The trident of the emperor of the deep: living coral and nacre, five tines, a pearl moon caught in a crown of tentacles."""
    A, AA = '#0a9cd8', '#4ae4f0'; PEARL = lambda p, *a: mix('#b8c8f0', '#fff4fb', sm(0.55+0.5*noise3(p*1.6))); CO = lambda p, *a: mix('#c42c5c', '#ff9a8a', sm((p[2]-3.0)*0.55)); NAC = ('#a8c8e8', '#4a78b0', '#ffffff')
    ps = [stem(-2.8, 3.2, 0.13, 0.15, lambda p, *a: mix('#0c2450', '#2a68a0', 0.5+0.5*math.sin(math.atan2(p[1], p[0])*3+p[2]*3))), grip(-0.66, 0.66, 0.155, '#0a1c40', '#2c78a8')]
    ps += [helix(0.95, 3.1, 0.15, 0.2, 1.8, 0.055, 0.08, CO, 44, k*PI, 6) for k in range(2)]+[helix(-2.6, -0.95, 0.12, 0.15, 1.5, 0.03, 0.05, CO, 30, k*PI, 6) for k in range(2)]
    ps += [ball(on(1.1+0.3*i, 2.4*i, 0.2), 0.05+0.012*(i % 3), A, None, 8, 6, layer='glow') for i in range(7)]
    ps += [ball((0, 0, 3.95), 0.46, PEARL, None, 26, 16), gold(torus(0.5, 0.05, '#ffffff', (0, 0, 3.95), (0, 0, 0), 30, 6))]
    for k in range(6):
        a = TAU*k/6+0.26; R = lambda r, z, b=0: V(math.cos(a+b)*r, math.sin(a+b)*r*0.8, z); ps.append(loft([R(0.12, 3.05), R(0.55, 3.35, 0.2), R(0.66, 3.9, 0.4), R(0.42, 4.4, 0.6), R(0.62, 4.62, 0.8)], [0.12, 0.11, 0.085, 0.05, 0.012], CO, None, 7, 22))
    for s in F2:
        for x, z, L, w in ((1.42, 4.2, 1.15, 0.19), (0.78, 4.35, 1.55, 0.22)):
            ps.append(loft([V(s*0.3, 0, 3.3), V(s*x*0.75, 0, 3.32+0.1*(x < 1)), V(s*x*1.04, 0, z-0.4), V(s*x, 0, z)], [0.12, 0.12, 0.1, 0.09], lambda p, *a: mix('#1a4a80', '#62b0d0', sm((p[2]-3.2)*0.9)), None, 8, 16)); ps.append(head((s*x, 0, z), (-s*0.08, 0, 1), L, w, ('#3a7ab0', '#c8e8ff', '#ffffff'), 0.09, 0.3, 0.45)); ps += [line([(s*x, f*0.09, z+0.05), (s*(x-0.02), f*0.1, z+L*0.35), (s*(x-0.05), f*0.05, z+L*0.72)], 0.035, A) for f in F2]
        ps += [loft([V(s*1.45, 0, 3.75), V(s*1.75, 0, 3.9), V(s*1.8, 0, 4.25)], [0.07, 0.05, 0.02], CO, None, 6, 8), ball((s*1.8, 0, 4.29), 0.07, '#ffd0c8', None, 8, 6), loft([V(s*1.0, 0, 3.3), V(s*1.2, -0.05, 3.0), V(s*1.05, -0.05, 2.75)], [0.06, 0.05, 0.02], CO, None, 6, 8), curl((s*0.62, 2.85), 0.24, 0.03, 1.2, 0.05, s, PI*0.5, 18)]
    ps += [loft([V(0, 0, 4.35), V(0, 0, 5.1)], [0.14, 0.12], lambda p, *a: mix('#1a4a80', '#62b0d0', sm((p[2]-4.3))), None, 8, 5), head((0, 0, 5.1), (0, 0, 1), 1.7, 0.4, ('#3a7ab0', '#c8e8ff', '#ffffff'), 0.14, 0.3, 0.45), gold(collar(5.02, 0.17, 0.16))]+[line([(0, f*0.14, 5.2), (0, f*0.15, 5.7), (0, f*0.06, 6.4)], 0.05, A) for f in F2]
    ps += [gold(collar(z, 0.2, 0.16)) for z in (-0.78, 0.78)]+[ball((0, 0, -3.0), 0.24, PEARL, None, 16, 11)]+[blade([on(-2.75, a, 0.1), on(-2.95, a, 0.3), on(-3.25, a, 0.2)], [0.05, 0.12, 0.0], (math.cos(a), math.sin(a), 0), CO, None, 0.04, 7, 4) for a in np.linspace(0, TAU, 5, endpoint=False)]; return ps
def globe(c, r, sea, land, ice=None, seg=30, rings=20, s=0.0, lift=0.035):
    b = ball(tuple(c), r, '#ffffff', None, seg, rings); c = V(*c); out = []; pos = []
    for q in b.V: d = (q-c)/r; h = noise3(d*1.25, s)+0.35*noise3(d*2.9, s+1); k = sm((h-0.08)*9); pos.append(c+d*r*(1+lift*k)); col = mix(mix(*sea, sm(0.5+h)), mix(*land, sm((h-0.1)*2.2)), k); out.append(mix(col, ice, sm((abs(d[2])-0.8)*9)) if ice else col)
    b.V = np.array(pos); b.C = np.array(out); return b
@item('PlanetDestroyer', [(V(0, 0, 3.0), 2.1, 20, 10)])
def planetmace():
    """A mace whose head is a whole small world, already cracked open: magma in the wound, moons and rubble still in orbit."""
    c = V(0, 0, 3.15); L, LL = '#ff4a08', '#ffa018'; ps = [stem(-0.95, 2.25, 0.14, 0.16, lambda p, *a: mix('#2a2c40', '#6a7090', 0.5+0.5*math.sin(p[2]*5))), grip(-0.64, 0.64, 0.17, '#1c1e30', '#c8783a')]
    g = globe(c, 0.92, ('#16508c', '#3c9cc8'), ('#4a8a3c', '#c8c070'), '#f4fbff', 34, 24, 1.4); keep = []
    def crack(d): a = math.atan2(d[2], d[0]); return d[1] < 0.75 and abs(d[0]*0.8-d[2]*0.45+0.16*math.sin(d[2]*9)+0.1*math.sin(d[1]*11)) < 0.13 and d[2] > -0.75
    for f in [t for q in g.F for t in ([(q[0], q[1], q[2]), (q[0], q[2], q[3])] if len(q) == 4 else [q])]:
        m = np.mean([g.V[i] for i in f], axis=0)
        if not crack((m-c)/0.92): keep.append(f)
    used = sorted({i for f in keep for i in f}); ix = {o: i for i, o in enumerate(used)}; shell = Part(g.V[used], [tuple(ix[i] for i in f) for f in keep], g.C[used]); ps += [shell, ball(tuple(c), 0.84, lambda p, *a: mix(L, LL, sm(0.5+0.8*noise3((p-c)*3))), None, 22, 14, layer='glow')]
    ct = {}
    for f in shell.F:
        for a, b in zip(f, f[1:]+f[:1]): k = (min(a, b), max(a, b)); ct[k] = ct.get(k, 0)+1
    nb = {}
    for (a, b), n in ct.items():
        if n == 1: nb.setdefault(a, []).append(b); nb.setdefault(b, []).append(a)
    for _ in range(3): shell.V = np.array([(v+sum(shell.V[j] for j in nb[i])/len(nb[i]))/2 if i in nb else v for i, v in enumerate(shell.V)])
    for i in nb: shell.C[i] = rgb('#5a3428')
    rng = np.random.default_rng(8)
    for i in range(9): a, q = TAU*i/9, 0.1+0.12*rng.random(); d = V(math.cos(a)*1.35, math.sin(a)*1.35*0.9, math.cos(a)*0.55+0.15*rng.random()); ps.append(rock((q*1.5, q*1.2, q*1.3), lambda p, *a: '#8a7a70' if False else rgb('#9a8a7c'), i, 1, 0.3, tuple(c+d)))
    ps += [ball(tuple(c+V(1.15, -0.55, 0.75)), 0.17, lambda p, *a: mix('#a8a8b8', '#f0f0f8', sm(0.5+noise3(p*6))), None, 12, 9)]
    ps += [turned(metal(torus(1.22, 0.05, '#ffffff', (0, 0, 0), (0, 0, 0), 44, 6), '#5a3a1c', '#ffe0b0', '#d89a58'), (-0.42, 0, 0.9), tuple(c))]
    for k in range(4): a = TAU*k/4+PI/4; R = lambda r, z: V(math.cos(a)*r, math.sin(a)*r, z); ps.append(metal(loft([R(0.12, 2.0), R(0.55, 2.1), R(0.9, 2.55), R(0.98, 3.0)], [0.12, 0.11, 0.09, 0.02], '#ffffff', None, 7, 13), '#2a2c40', '#dfe6ff', '#8088a8'))
    ps += [metal(collar(z, r, h), '#5a3a1c', '#ffe0b0', '#d89a58') for z, r, h in ((-0.78, 0.22, 0.18), (0.78, 0.22, 0.16), (1.95, 0.26, 0.24))]+[torus(0.175, 0.03, L, (0, 0, z), seg=14, sec=5, layer='glow') for z in (1.15, 1.45)]+[shard((0, 0, -0.95), (0, 0, -1), 0.45, 0.17, [rgb(q) for q in ('#8088a8', '#dfe6ff', '#4a5070')], 6)]; return ps
@item('GalaxySword', [(V(0, 0, 2.2), 2.8, 15, 8)])
def galaxysword():
    """A blade cut out of the night sky: nebulae inside dark glass, a spiral galaxy turning at the guard, stars that hang beside it."""
    P, B, W = '#c81cff', '#2a6cff', '#ffe08a'; rng = np.random.default_rng(12); n = 24
    e = edge([V(0, 0, 0.95), V(0, 0, 2.8), V(0, 0, 5.3)], tipped(0.5, 0.2, -0.12), lambda t: 0.13*(1-0.5*t), '#3c2c88', '#16103c', '#d8c0ff', n=n, spine=0.0)
    FC = []
    for i in range(len(e.F)):
        q = np.mean([e.V[j] for j in e.F[i]], axis=0); h = 0.5+0.5*math.sin(q[2]*1.9+q[0]*3.0); b = rgb(e.FC[i]); FC.append(mix(b, mix('#7a1cb8', '#1c58c8', h), 0.62) if i % 10 in (1, 2, 3, 6, 7, 8) else b)
    e.FC = np.clip(np.array(FC), 0, 1); ps = [e]
    for f in F2:
        ps += [star(((rng.random()-0.5)*0.5, f*0.14*(1-0.4*z/5), z), 0.05+0.07*rng.random(), (W, '#8ad0ff', '#ff8af0')[i % 3], 'glow', 0.35) for i, z in enumerate(np.linspace(1.35, 4.4, 9))]
        for k in range(2):  # the galaxy: two arms
            A = [V(math.cos(k*PI+t*4.6)*(0.1+0.52*t), f*(0.22-0.06*t), 0.72+math.sin(k*PI+t*4.6)*(0.1+0.52*t)) for t in np.linspace(0, 1, 18)]; ps.append(loft(A, [0.085, 0.075, 0.05, 0.012], lambda p, u, a: mix(P, B, u), None, 5, 24, layer='glow'))
        ps.append(ball((0, f*0.22, 0.72), (0.16, 0.08, 0.16), W, None, 12, 8, layer='glow'))
    ps += [lathe([(0.3, -0.13), (0.62, -0.05), (0.66, 0), (0.62, 0.05), (0.3, 0.13)], '#1c1450', (0, 0, 0.72), (PI/2, 0, 0), 26), metal(torus(0.68, 0.06, '#ffffff', (0, 0, 0.72), (PI/2, 0, 0), 32, 6), '#4a3a90', '#ffffff', '#b8a8f0')]
    for s in F2: ps += [metal(loft([V(s*0.62, 0, 0.72), V(s*1.0, 0, 0.82), V(s*1.25, 0, 1.25), V(s*1.12, 0, 1.7)], [0.11, 0.1, 0.075, 0.006], '#ffffff', None, 7, 14), '#4a3a90', '#ffffff', '#b8a8f0'), metal(loft([V(s*0.6, 0, 0.55), V(s*0.95, 0, 0.4), V(s*1.1, 0, 0.08)], [0.08, 0.065, 0.006], '#ffffff', None, 7, 10), '#4a3a90', '#ffffff', '#b8a8f0'), ball((s*0.86, 0, 2.3), 0.13, ('#ff9a5a' if s > 0 else '#5ad0ff'), None, 12, 8), torus(0.2, 0.018, W, (s*0.86, 0, 2.3), (0.5, 0.3, 0), 20, 4, layer='glow'), star((s*0.78, 0, 3.3), 0.16, W, 'glow', 0.35)]
    ps += [grip(-0.64, 0.12, 0.14, '#1c1450', '#6a4ad0'), metal(collar(-0.7, 0.18, 0.14), '#4a3a90', '#ffffff', '#b8a8f0'), ball((0, 0, -0.98), 0.2, lambda p, *a: mix('#2a1c70', '#a04ae0', sm(0.5+noise3(p*7))), None, 14, 10), torus(0.29, 0.028, P, (0, 0, -0.98), (0.35, 0.2, 0), 22, 5, layer='glow')]; return ps
@item('HeavenlySpear', [(V(0, 0, 4.6), 2.2, 15, 8)])
def heavenly():
    """A spear that fell from the gates of heaven: white marble and gold, six folded wings, a halo that floats round the point."""
    G, S = '#ffc020', '#3cb8ff'; MB = lambda p, *a: mix('#d0d8ee', '#ffffff', sm(0.55+0.6*math.sin(p[2]*3+2*math.sin(p[0]*9+p[2]*2))))
    ps = [stem(-2.9, 3.7, 0.125, 0.13, MB, 12), grip(-0.64, 0.64, 0.148, '#c8a04a', '#fff2c8')]+[gold(helix(z0, z1, 0.135, 0.14, 1.6, 0.03, 0.03, '#ffffff', 30, k*PI, 5)) for z0, z1 in ((0.95, 3.2), (-2.6, -0.95)) for k in range(2)]
    ps.append(edge([V(0, 0, 4.1), V(0, 0, 5.3), V(0, 0, 7.0)], lambda t: 0.42*(0.35+0.65*math.sin(PI*0.5*min(1, t/0.3)) if t < 0.3 else (1-(t-0.3)/0.7)**0.9)+0.004, lambda t: 0.14*(1-0.6*t), '#f4f8ff', '#b8c8e8', '#ffd86a', n=18, spine=0.06))
    ps += [line([(0, f*0.15, 4.5), (0, f*0.15, 5.3), (0, f*0.06, 6.4)], 0.05, G) for f in F2]
    for j, (z, L, a0) in enumerate(((3.95, 1.95, 0.5), (3.55, 1.6, 1.05), (3.2, 1.2, 1.55))):
        for s in F2:
            for i in range(6): a = a0-0.36+0.16*i; b = V(s*0.16, 0.05*(j-1), z); d = V(s*math.sin(a), 0, math.cos(a)); q = L*(1-0.09*i); ps.append(blade([b, b+d*q*0.45+V(0, 0, 0.12), b+d*q*0.8+V(0, 0, 0.08), b+d*q], [0.06, 0.13, 0.12, 0.0], (0, -1, 0.08), lambda p, u, v: mix('#ffffff', '#bcd4fa', sm(abs(v)*0.9*u+0.12)) if u < 0.8 else mix('#e8f0ff', '#ffd23a', sm((u-0.78)*5)), None, 0.035, 8, 4))
            ps.append(gold(loft([V(s*0.1, -0.02, z-0.12), V(s*0.45*L/2, -0.05, z+0.28*(1-j*0.5)), V(s*math.sin(a0)*L*0.5, -0.04, z+math.cos(a0)*L*0.5+0.14)], [0.07, 0.055, 0.01], '#ffffff', None, 6, 10)))
    ps += [torus(0.78, 0.045, G, (0, 0, 5.35), (0.32, 0, 0), 40, 6, layer='glow')]+[gold(turned(lathe([(0.04, 0), (0.001, 0.26)], '#ffffff', seg=4), tuple(d), tuple(V(0, 0, 5.35)+d*0.84))) for d in [V(math.cos(a), math.sin(a)*math.cos(0.32), math.sin(a)*math.sin(0.32)) for a in np.linspace(0, TAU, 12, endpoint=False)]]
    for f in F2: ps += [gem((0, f*0.2, 3.95), 0.2, 0.15, ('#1c80e0', '#7ad8ff', '#0c50b0', '#d8f6ff'), (0, f, 0)), gold(torus(0.215, 0.045, '#ffffff', (0, f*0.19, 3.95), (PI/2, 0, 0), 20, 6))]
    ps += [gold(lathe([(0.15, 3.65), (0.24, 3.8), (0.24, 4.1), (0.14, 4.3)], '#ffffff', seg=12))]+[gold(collar(z, r, h)) for z, r, h in ((-0.76, 0.2, 0.16), (0.76, 0.2, 0.16), (2.85, 0.2, 0.18), (-2.7, 0.18, 0.2))]+[gem((0, 0, -2.9), 0.15, 0.4, ('#1c80e0', '#7ad8ff', '#0c50b0', '#d8f6ff'), (0, 0, -1))]; return ps

# Celestial --------------------------------------------------------------------------------------------------------------------------
@item('SolarSpear', [(V(0, 0, 4.5), 2.2, 15, 8)])
def solarspear():
    """The spear that carries the sunrise: a burning disc behind the blade, turning rays, a sundial's face on the collar."""
    Y, O = '#ffb400', '#ff6a0c'; c = V(0, 0, 4.35)
    ps = [stem(-2.8, 3.6, 0.12, 0.13, lambda p, *a: mix('#b0641c', '#ffd878', 0.5+0.5*math.sin(p[2]*4.4))), grip(-0.64, 0.64, 0.146, '#7a2c10', '#e8702a')]
    ps += [ball(tuple(c), (0.6, 0.16, 0.6), lambda p, *a: mix('#ff8a10', '#ffd640', sm(1.2-np.linalg.norm(p-c)*1.6)), None, 26, 12, layer='glow'), gold(torus(0.66, 0.075, '#ffffff', tuple(c), (PI/2, 0, 0), 36, 7)), gold(torus(0.98, 0.04, '#ffffff', tuple(c), (PI/2, 0, 0), 44, 6))]
    for i in range(16):
        a = TAU*i/16; d = V(math.sin(a), 0, math.cos(a)); s = V(math.cos(a), 0, -math.sin(a)); L = 0.95 if i % 2 == 0 else 0.62
        if i == 0: continue
        if i % 2 == 0: ps.append(gold(head(tuple(c+d*0.98), tuple(d), L*0.8, 0.13, ('#c8801c', '#ffd860', '#fff6c8'), 0.07, 0.1, 0.4, side=tuple(s))))
        else: ps.append(loft([c+d*0.72, c+d*(0.72+L*0.4)+s*0.1, c+d*(0.72+L*0.75)-s*0.07, c+d*(0.72+L*1.1)+s*0.03], [(0.09, 0.05, 0.05), (0.075, 0.045, 0.045), (0.05, 0.03, 0.03), 0.004], lambda p, u, a: mix(O, '#ffd030', sm(u)), None, 6, 9, (0, 1, 0), layer='glow'))
    ps.append(edge([V(0, 0, 4.7), V(0, 0, 5.7), V(0, 0, 7.0)], lambda t: 0.34*(0.5+0.5*math.sin(PI*0.5*min(1, t/0.3)) if t < 0.3 else (1-(t-0.3)/0.7)**0.9)+0.004, lambda t: 0.15*(1-0.6*t), '#ffe48a', '#e0922a', '#fffbe0', n=14, spine=0.05))
    for f in F2: ps += [gold(ball(tuple(c+V(0, f*0.13, 0)), (0.3, 0.1, 0.3), '#ffffff', None, 18, 9)), line([(0, f*0.17, 5.0), (0, f*0.155, 5.7), (0, f*0.07, 6.5)], 0.045, O)]+[ball(tuple(c+V(k*0.1, f*0.22, 0.04)), (0.035, 0.02, 0.05), '#6a2c0c', None, 8, 5) for k in F2]+[loft([c+V(-0.11, f*0.21, -0.07), c+V(0, f*0.225, -0.13), c+V(0.11, f*0.21, -0.07)], [0.012, 0.018, 0.012], '#6a2c0c', None, 4, 8)]
    ps += [helix(z0, z1, 0.135, 0.14, 1.7, 0.032, 0.032, O, 32, k*PI, 5, layer='glow') for z0, z1 in ((0.95, 3.1),) for k in range(2)]+[gold(collar(z, r, h)) for z, r, h in ((-0.76, 0.2, 0.16), (0.76, 0.2, 0.16), (3.2, 0.21, 0.18), (3.52, 0.17, 0.1), (-2.6, 0.18, 0.2))]
    ps += [ball((0, 0, -2.98), 0.2, '#ffa800', None, 14, 9, layer='glow')]+[gold(turned(lathe([(0.045, 0), (0.001, 0.22)], '#ffffff', seg=4), (math.cos(a), math.sin(a), -0.35), (math.cos(a)*0.17, math.sin(a)*0.17, -3.02))) for a in np.linspace(0, TAU, 7, endpoint=False)]; return ps
@item('MoonBlade', [(V(-0.3, 0, 2.4), 2.3, 15, 8)])
def moonblade():
    """A crescent moon with a hilt: craters on the pale side, silver light on the edge, a sleeping rabbit in the curve."""
    B, BB = '#3c8cff', '#a8dcff'; c = V(-0.1, 0, 2.6); n = 34; VV, FF, FC = [], [], []
    for i in range(n+1):
        a = -2.35+4.7*i/n; t = abs(i/n*2-1); o = c+1.55*V(-math.cos(a), 0, math.sin(a)); w = 0.72*(1-t**2.2)+0.004; d = norm(c-o); q = o+d*w; th = 0.16*(1-t**2)+0.012
        VV += [o, o+d*w*0.3+V(0, -th*0.8, 0), o+d*w*0.72+V(0, -th, 0), q, o+d*w*0.72+V(0, th, 0), o+d*w*0.3+V(0, th*0.8, 0)]
    for i in range(n):
        for k in range(6): FF.append((i*6+k, i*6+(k+1) % 6, i*6+6+(k+1) % 6, i*6+6+k)); h = 0.5+0.5*math.sin(i*1.3+k*2.1); FC.append(rgb('#ffffff') if k in (0, 5) else mix('#b8c4e4', '#e4eafc', h) if k in (1, 4) else mix('#8c9ac8', '#b4c0e4', h))
    FF += [tuple(reversed(range(6))), tuple(n*6+k for k in range(6))]; FC += [rgb('#ffffff')]*2; p = Part(np.array(VV), FF, np.zeros((len(VV), 3)), None, 'body', False, 12); p.FC = np.array(FC); ps = [outward(p)]
    for f in F2:
        for a, r, q in ((0.1, 1.26, 0.15), (0.62, 1.2, 0.1), (-0.5, 1.3, 0.11), (-0.95, 1.18, 0.08), (1.05, 1.32, 0.07)): m = c+r*V(-math.cos(a), 0, math.sin(a)); ps += [ball((m[0], f*0.135, m[2]), (q, 0.03, q), '#7c8ac0', None, 14, 6), torus(q, 0.022, '#f0f4ff', (m[0], f*0.145, m[2]), (PI/2, 0, 0), 16, 5)]
        ps.append(loft([c+1.5*V(-math.cos(a), 0, math.sin(a))+V(0, f*0.05, 0) for a in np.linspace(-1.7, 1.7, 14)], [0.02, 0.04, 0.02], B, None, 5, 30, layer='glow'))
    R = '#ffffff'; b = c+V(-0.42, 0, -0.35); ps += [ball(tuple(b), (0.3, 0.2, 0.2), R, None, 14, 9), ball(tuple(b+V(0.27, 0, 0.09)), (0.15, 0.14, 0.14), R, None, 12, 8), ball(tuple(b+V(-0.3, 0, 0.03)), 0.08, R, None, 8, 6)]+[ball(tuple(b+V(0.12, k*0.07, 0.2)), (0.17, 0.045, 0.05), '#ffd4e4', None, 10, 6) for k in F2]+[ball(tuple(b+V(0.36, k*0.09, 0.11)), (0.03, 0.02, 0.012), '#3a4070', None, 6, 4) for k in F2]
    SV = ('#5a68a0', '#ffffff', '#c0ccee'); ps += [metal(loft([V(0, 0, 0.55), V(-0.05, 0, 0.8), V(-0.3, 0, 1.02), V(-0.7, 0, 1.2)], [0.16, 0.18, 0.15, 0.05], '#ffffff', None, 9, 12), *SV), metal(loft([V(0, 0, 0.7), V(0.4, 0, 0.78), V(0.62, 0, 1.1), V(0.45, 0, 1.4)], [0.1, 0.085, 0.06, 0.008], '#ffffff', None, 7, 12), *SV)]
    ps += [star(tuple(c+V(x, 0, z)), q, BB, 'glow', 0.35) for x, z, q in ((0.6, 0.55, 0.2), (0.25, 0.95, 0.12), (0.75, -0.25, 0.13))]+[grip(-0.64, 0.5, 0.14, '#28346c', '#6c84d0'), metal(collar(-0.7, 0.18, 0.14), *SV), ball((0, 0, -0.98), 0.18, B, None, 14, 9, layer='glow'), metal(loft([V(-0.24, 0, -0.78), V(-0.27, 0, -1.02), V(0, 0, -1.26), V(0.25, 0, -1.05)], [0.02, 0.055, 0.065, 0.01], '#ffffff', None, 7, 12), *SV)]; return ps
@item('StarDestroyer', [(V(0, 0, 2.9), 2.2, 20, 10)])
def starmace():
    """A morning star that is one: twelve crystal spikes on a caged blue sun, a broken ring drifting round it."""
    c = V(0, 0, 3.0); B, BB = '#0a78ff', '#5cd0ff'; ST = ('#242c4c', '#cfe0ff', '#6c7ca8'); ps = [ball(tuple(c), 0.62, lambda p, *a: mix(B, BB, sm(0.5+0.8*noise3((p-c)*4))), None, 22, 14, layer='glow')]
    g = (1+math.sqrt(5))/2; D = [norm(V(*q)) for q in [(s*1, t*g, 0) for s in F2 for t in F2]+[(0, s*1, t*g) for s in F2 for t in F2]+[(s*g, 0, t*1) for s in F2 for t in F2]]
    tone = [rgb(q) for q in ('#f0f8ff', '#7cb8ff', '#c8e4ff', '#4a80e0')]
    for i, d in enumerate(D):
        if d[2] < -0.8: continue
        ps += [metal(turned(lathe([(0.24, 0.5), (0.27, 0.6), (0.2, 0.7)], '#ffffff', seg=8), tuple(d), tuple(c)), *ST), turned(cut(lathe([(0.17, 0.66), (0.2, 0.86), (0.001, 1.75 if i % 2 else 1.45)], '#ffffff', seg=5), tone, 5), tuple(d), tuple(c), i)]
    for i in range(12):
        for j in range(i): 
            if np.dot(D[i], D[j]) > 0.4: a, b = D[i]*0.67, D[j]*0.67; m = norm(a+b)*0.7; ps.append(metal(loft([c+a, c+m, c+b], [0.045, 0.055, 0.045], '#ffffff', None, 5, 5), *ST))
    for a0, a1 in ((0.2, 2.0), (2.4, 4.1), (4.6, 6.0)):
        P = [V(math.cos(a)*1.32, math.sin(a)*1.32, 0) for a in np.linspace(a0, a1, 9)]; r = loft(P, [(0.13, 0.05, 0.05)]*3, '#ffffff', None, 6, 14, (0, 0, 1), 2.6, angle=30); ps.append(metal(turned(r, (0.45, -0.25, 0.86), tuple(c)), *ST))
    ps += [stem(-0.95, 2.35, 0.13, 0.16, lambda p, *a: mix('#1c2444', '#44588c', 0.5+0.5*math.sin(p[2]*5))), grip(-0.64, 0.64, 0.16, '#101830', '#3c6cd0'), helix(0.95, 2.2, 0.155, 0.17, 1.6, 0.03, 0.03, B, 26, 0, 5, layer='glow')]+[metal(collar(z, r, h), *ST) for z, r, h in ((-0.78, 0.22, 0.18), (0.78, 0.21, 0.16), (2.28, 0.28, 0.24))]+[star((0, 0, -1.15), 0.3, BB, 'glow', 0.5)]; return ps
@item('CosmicHammer', [(V(0, 0, 2.6), 1.9, 25, 10)])
def cosmichammer():
    """A hammer that forges worlds: an octagonal head of night stone, a galaxy pressed into each face, planets running on its rails."""
    P, B, W = '#b81cff', '#1c8cff', '#ffd84a'; ND = lambda p, *a: mix('#1a1240', '#5a2c98', sm(0.45+0.6*noise3(p*1.7, 2))); RG = ('#8a4a2c', '#fff0d8', '#eab07a'); c = V(0, 0, 2.62)
    ps = [turned(lathe([(0.5, -1.05), (0.72, -0.86), (0.72, -0.42), (0.6, -0.3), (0.6, 0.3), (0.72, 0.42), (0.72, 0.86), (0.5, 1.05)], '#ffffff', seg=8, angle=20), (1, 0, 0), tuple(c), PI/8)]; ps[0].C = np.array([ND(v) for v in ps[0].V])
    for s in F2:
        ps += [metal(turned(torus(0.74, 0.055, '#ffffff', (0, 0, s*z), seg=8, sec=6), (1, 0, 0), tuple(c), PI/8), *RG) for z in (0.4, 0.88)]
        for k in range(2): ps.append(loft([c+V(s*(1.1-0.02*t), math.cos(k*PI+t*5)*(0.07+0.36*t), math.sin(k*PI+t*5)*(0.07+0.36*t)) for t in np.linspace(0, 1, 16)], [0.07, 0.06, 0.012], lambda p, u, a: mix(P, B, u), None, 5, 20, layer='glow'))
        ps.append(ball(tuple(c+V(s*1.1, 0, 0)), (0.07, 0.12, 0.12), W, None, 10, 8, layer='glow'))
    rng = np.random.default_rng(5)
    for i in range(20): a = TAU*rng.random(); x = rng.choice([-0.64, 0.64])+0.3*(rng.random()-0.5); ps.append(star(tuple(c+V(x, math.cos(a)*0.71, math.sin(a)*0.71)), 0.05+0.05*rng.random(), (W, '#7ad0ff', '#ff9af0')[i % 3], 'glow', 0.4))
    for k, (q, col, a) in enumerate(((0.13, ('#c8502c', '#ffb07a'), 0.6), (0.1, ('#2c7cc0', '#a8f0e0'), 2.6), (0.16, ('#c89a4a', '#fff0c0'), 4.4))): o = c+V(0, math.cos(a)*0.92, math.sin(a)*0.92); ps.append(ball(tuple(o), q, lambda p, *z, col=col: mix(*col, 0.5+0.5*math.sin(p[2]*28)), None, 12, 9)); 
    ps += [torus(0.92, 0.022, W, tuple(c), (0, PI/2, 0), 44, 4, layer='glow'), metal(torus(0.23, 0.02, '#ffffff', tuple(c+V(0, math.cos(4.4)*0.92, math.sin(4.4)*0.92)), (0.5, 0.5, 0), 20, 4), *RG)]
    ps += [stem(-0.95, 2.1, 0.14, 0.16, lambda p, *a: mix('#1a1240', '#4a2c88', 0.5+0.5*math.sin(p[2]*5))), grip(-0.64, 0.64, 0.165, '#140c34', '#8a4ad8')]+[metal(collar(z, r, h), *RG) for z, r, h in ((-0.78, 0.22, 0.18), (0.78, 0.21, 0.16), (1.9, 0.26, 0.24))]+[helix(0.95, 1.75, 0.16, 0.165, 1.2, 0.028, 0.028, P, 20, k*PI, 5, layer='glow') for k in range(2)]+[gem((0, 0, -0.92), 0.18, 0.34, (P, '#f08aff', '#7a0cc0', '#ffc8ff'), (0, 0, -1))]; return ps

# Secret: things that should not fit in a hand ---------------------------------------------------------------------------------------
def gyro(c, r, w, tilt, cols, n=40): return metal(torus(r, w, '#ffffff', tuple(c), tilt, n, 6), *cols)
@item('BlackHole', [(V(0, 0, 1.0), 1.6, 15, 16)])
def blackhole():
    """A hole the size of a melon: nothing in the middle, a thin ring of light bent round it, a disc of falling fire, a gyroscope to hold it."""
    c = V(0, 0, 1.0); O, OO = '#ff7a10', '#ffc83a'; ps = [ball(tuple(c), 0.5, '#020106', None, 26, 16), torus(0.555, 0.035, '#ffd25a', tuple(c), (PI/2, 0, 0), 44, 6, layer='glow')]
    Q = turned; T = (0.12, -0.3, 0.95)
    for k in range(5):
        a0 = TAU*k/5; P = [V(math.cos(a0+2.6*t)*(1.24-0.6*t), math.sin(a0+2.6*t)*(1.24-0.6*t), 0.02*math.sin(5*t+k)) for t in np.linspace(0, 1, 14)]
        ps.append(Q(loft(P, [(0.03, 0.012, 0.012), (0.13, 0.03, 0.03), (0.11, 0.03, 0.03), (0.04, 0.02, 0.02)], lambda p, u, a, k=k: mix('#b81cff' if k % 2 else '#ff2c6a', OO, sm(u*1.2)), None, 6, 26, (0, 0, 1), layer='glow'), T, tuple(c)))
    ps += [Q(lathe([(0.6, -0.012), (1.12, -0.006), (1.12, 0.006), (0.6, 0.012)], lambda p, *a: mix('#ffa830', '#5a1468', sm((np.linalg.norm(p)-0.6)*2)), seg=40), T, tuple(c))]
    for i in range(12): a = 2.4*i; r = 0.85+0.05*(i % 7); ps.append(Q(rock((0.09, 0.07, 0.08), '#4a3a5a', i, 1, 0.3, (math.cos(a)*r, math.sin(a)*r, 0.07*(-1)**i)), T, tuple(c)))
    ps += [gyro(c, 1.42, 0.045, (PI/2, 0, 0.35), ('#2a2440', '#d8c8ff', '#7a6ca8'), 48), gyro(c, 1.3, 0.035, (PI/2, 0, 0.35+PI/2), ('#2a2440', '#d8c8ff', '#7a6ca8'), 44)]+[star(tuple(c+V(0, 0, s*1.42)), 0.13, '#c84aff', 'glow', 0.5) for s in F2]; return ps
@item('MiniSun', [(V(0, 0, 1.0), 1.6, 15, 14)])
def minisun():
    """A sun that forgot to grow up: boiling skin, arches of fire, a warm sleepy face and a small orbiting comet."""
    c = V(0, 0, 1.0); b = ball(tuple(c), 0.74, '#ffffff', None, 30, 20, layer='glow'); b.C = np.array([mix(mix('#ff5a08', '#ffb000', sm(0.5+0.9*noise3((v-c)*3.4))), '#ffe060', sm(noise3((v-c)*5, 3)*1.6-0.3)) for v in b.V]); ps = [b]
    for i, d in enumerate(fib(26)):
        if d[1] < -0.72: continue
        s = norm(np.cross(d, (0.3, 0.2, 1))); q = 0.36 if i % 3 else 0.55; ps.append(flame(tuple(c+d*0.68), tuple(d), q, 0.1, ('#ff7a10', '#ffd23a'), 0.28, i, side=tuple(s)))
    for a, r in ((0.6, 0.34), (2.7, 0.3), (4.4, 0.36)):
        d = V(math.cos(a), 0.2, math.sin(a)); s = norm(np.cross(d, (0, 1, 0))); ps.append(loft([c+(d*0.72-s*r*0.6), c+d*(0.72+r)-s*r*0.4, c+d*(0.72+r)+s*r*0.4, c+(d*0.72+s*r*0.6)], [0.05, 0.035, 0.035, 0.05], '#ff4a08', None, 6, 16, layer='glow'))
    for k in F2: ps += [loft([c+V(k*0.16, -0.72, 0.1), c+V(k*0.25, -0.70, 0.03), c+V(k*0.34, -0.665, 0.1)], [0.02, 0.032, 0.02], '#7a2408', None, 5, 8), ball(tuple(c+V(k*0.38, -0.61, -0.1)), (0.085, 0.05, 0.06), '#ff3c3c', None, 10, 6)]
    ps.append(loft([c+V(-0.1, -0.735, -0.1), c+V(0, -0.745, -0.17), c+V(0.1, -0.735, -0.1)], [0.018, 0.028, 0.018], '#7a2408', None, 5, 8))
    ps += [gold(torus(1.28, 0.05, '#ffffff', tuple(c), (0.42, 0.22, 0), 50, 6))]; n = norm(V(math.sin(0.22)*math.cos(0.42), -math.sin(0.42), math.cos(0.42)))
    u = norm(np.cross(n, (0, 1, 0))); v = np.cross(n, u)
    for i in range(8): a = TAU*i/8; d = u*math.cos(a)+v*math.sin(a); ps.append(gold(star(tuple(c+d*1.28), 0.12, '#ffffff', slim=0.5, d=tuple(d))))
    a = 0.8; h = c+(u*math.cos(a)+v*math.sin(a))*1.28; ps.append(ball(tuple(h), 0.12, '#eafcff', None, 10, 8)); ps.append(loft([c+(u*math.cos(a+t)+v*math.sin(a+t))*1.28 for t in np.linspace(0, 1.1, 9)], [0.1, 0.06, 0.004], '#3cc8ff', None, 6, 14, layer='glow')); return ps
@item('TimeSpear', [(V(0, 0, 4.4), 2.0, 15, 8)])
def timespear():
    """A spear made of clocks: the hour hand is its point, gears turn under the dial, sand runs down through a glass in the shaft."""
    BR = ('#6a4416', '#fff0b8', '#d8a244'); T, TT = '#0ab8a0', '#5cf0d8'; c = V(0, 0, 4.2)
    ps = [stem(-2.8, 1.35, 0.12, 0.12, lambda p, *a: mix('#2c2036', '#6a5078', 0.5+0.5*math.sin(p[2]*4))), stem(2.45, 3.4, 0.12, 0.14, lambda p, *a: mix('#2c2036', '#6a5078', 0.5+0.5*math.sin(p[2]*4))), grip(-0.64, 0.64, 0.146, '#1c3a40', '#3c9c98')]
    ps += [lathe([(0.26, 1.42), (0.3, 1.6), (0.22, 1.8), (0.06, 1.9), (0.22, 2.0), (0.3, 2.2), (0.26, 2.38)], lambda p, *a: mix(T, TT, sm((p[2]-1.4))), seg=14, layer='glow')]+[metal(collar(z, 0.33, 0.14), *BR) for z in (1.38, 2.42)]+[metal(loft([on(1.4, a, 0.33), on(1.9, a, 0.37), on(2.4, a, 0.33)], [0.03]*3, '#ffffff', None, 5, 6), *BR) for a in np.linspace(0, TAU, 4, endpoint=False)]
    def gear(at, r, k, w, tilt=0.0):
        out = []
        for i in range(k*4): a = TAU*i/(k*4)+tilt; q = r*(1.0 if i % 4 < 2 else 0.8); out.append((math.cos(a)*q, math.sin(a)*q))
        n = len(out); VV = [V(at[0]+x, at[1]+y*w, at[2]+z) for y in F2 for x, z in out]+[V(at[0], at[1]-w, at[2]), V(at[0], at[1]+w, at[2])]; FF = [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]+[((i+1) % n, i, 2*n) for i in range(n)]+[(n+i, n+(i+1) % n, 2*n+1) for i in range(n)]
        p = outward(Part(np.array(VV), FF, np.zeros((len(VV), 3)), None, 'body', False, 20)); return metal(p, *BR)
    ps += [lathe([(0.02, -0.1), (0.78, -0.1), (0.78, 0.1), (0.02, 0.1)], lambda p, *a: mix('#fffaf0', '#ddd0ea', sm(np.linalg.norm(V(p[0], 0, p[2])-c*V(1, 0, 1))*0.9)), tuple(c), (PI/2, 0, 0), 36), metal(torus(0.82, 0.11, '#ffffff', tuple(c), (PI/2, 0, 0), 40, 8), *BR), gear((0.78, 0, 3.42), 0.42, 9, 0.07), gear((-0.72, 0, 3.36), 0.34, 8, 0.07, 0.2), gear((-1.02, 0.02, 3.9), 0.24, 7, 0.06, 0.1)]
    for f in F2:
        for i in range(12): a = TAU*i/12; ps.append(box((0.05 if i % 3 else 0.09, 0.03, 0.12 if i % 3 else 0.2), '#3a2450', 0.008, (c[0]+math.sin(a)*0.62, f*0.115, c[2]+math.cos(a)*0.62), (0, a, 0)))
        ps += [loft([c+V(0, f*0.14, 0), c+V(0.24, f*0.14, 0.18), c+V(0.44, f*0.14, 0.33)], [(0.03, 0.02, 0.02), (0.06, 0.02, 0.02), 0.005], T, None, 6, 7, (0, 1, 0), layer='glow'), metal(ball(tuple(c+V(0, f*0.14, 0)), (0.09, 0.05, 0.09), '#ffffff', None, 12, 7), *BR)]
    ps.append(edge([V(0, 0, 4.95), V(0, 0, 5.8), V(0, 0, 7.1)], lambda t: 0.12+0.24*math.sin(PI*min(1, t*2.1)) if t < 0.476 else 0.12+0.28*math.sin(PI*(t-0.476)/0.524)**0.8 if t < 0.738 else 0.4*(1-(t-0.738)/0.262)+0.004, lambda t: 0.11*(1-0.6*t), '#ffe6a0', '#b87c2a', '#fff8dc', n=26, spine=0.05)); ps += [line([(0, f*0.13, 5.0), (0, f*0.12, 5.8), (0, f*0.07, 6.6)], 0.04, T) for f in F2]
    ps += [metal(collar(z, r, h), *BR) for z, r, h in ((-0.76, 0.2, 0.16), (0.76, 0.2, 0.16), (3.4, 0.22, 0.18), (-2.6, 0.18, 0.18))]+[gear((0, 0, -2.95), 0.32, 8, 0.08), ball((0, 0, -2.95), (0.12, 0.13, 0.12), T, None, 10, 8, layer='glow')]; return ps
@item('MiniPlanet', [(V(0, 0, 1.05), 1.7, 20, 16)])
def miniplanet():
    """A planet for one hand: seas, snowy caps, tiny mountains, a wood, a lighthouse, clouds, two rings and a moon."""
    c = V(0, 0, 1.05); r = 0.78; ps = [globe(c, r, ('#1c6cc0', '#4ad0e0'), ('#4aa83c', '#d0d070'), '#ffffff', 36, 24, 0.4, 0.05)]
    def on_(d, h=0.0): return c+norm(V(*d))*(r+h)
    def up(p, d, h=0.0): return turned(p, tuple(norm(V(*d))), tuple(on_(d, h)))
    land = [d for d in fib(150) if noise3(d*1.25, 0.4)+0.35*noise3(d*2.9, 1.4) > 0.3 and abs(d[2]) < 0.78]
    for i, d in enumerate(land[::2][:16]):
        if i % 3 == 0: ps.append(up(cut(lathe([(0.12, -0.02), (0.07, 0.1), (0.001, 0.21)], '#ffffff', seg=5), [rgb('#8a7a94'), rgb('#ffffff'), rgb('#6c5c7c'), rgb('#b4a8c0')], 5), d, 0.01))
        else: ps += [up(lathe([(0.012, 0), (0.012, 0.06)], '#7a4a2c', seg=5), d, 0.02), up(lathe([(0.055, 0.04), (0.03, 0.1), (0.001, 0.17)], ('#1c7a3c', '#ff9ac0')[i % 2], seg=6), d, 0.02)]
    d = (0.45, -0.75, 0.5); ps += [up(lathe([(0.05, 0), (0.035, 0.22)], lambda p, *a: '#ff5040' if False else mix('#ff5040', '#ffffff', 1.0 if math.sin(p[2]*60) > 0 else 0.0), seg=8), d, 0.02), up(ball((0, 0, 0.25), 0.045, '#ffd000', None, 8, 6, layer='glow'), d, 0.02), up(lathe([(0.055, 0.28), (0.001, 0.35)], '#d8382c', seg=8), d, 0.02)]
    for i, d in enumerate(((0.1, -0.95, -0.15), (-0.85, -0.35, 0.35), (0.7, 0.6, 0.1), (-0.3, 0.85, 0.4), (0.0, -0.6, 0.85))): ps += [up(puff((0.42*q, 0.26*q, 0.1*q), '#ffffff', i, 1, (x, y, 0.09)), d, 0.03) for x, y, q in ((0, 0, 1.0), (0.13, 0.05, 0.7), (-0.13, -0.03, 0.75))]
    tilt = (0.42, 0.18, 0)
    ps += [lathe([(1.12, -0.02), (1.34, -0.012), (1.34, 0.012), (1.12, 0.02)], lambda p, *a: mix('#ffd0e8', '#a06ad8', 0.5+0.5*math.sin(np.linalg.norm(p-c)*42)), tuple(c), tilt, 48, cap=False), lathe([(1.40, -0.015), (1.52, -0.01), (1.52, 0.01), (1.40, 0.015)], '#ffc23a', tuple(c), tilt, 48, cap=False, layer='glow')]
    ps += [ball(tuple(c+V(1.15, -0.5, 0.85)), 0.17, lambda p, *a: mix('#b8b8cc', '#ffffff', sm(0.5+noise3(p*8))), None, 12, 9)]; return ps

# Infinity ---------------------------------------------------------------------------------------------------------------------------
HUES = ('#ff2c5a', '#ff8a10', '#ffd800', '#18d060', '#10a8ff', '#5a3cff', '#d02cff')
def rainbow(t): t = (t % 1)*7; i = int(t); return mix(HUES[i % 7], HUES[(i+1) % 7], t-i)
@item('RealityBreaker', [(V(0, 0, 2.6), 2.7, 15, 8)])
def realitybreaker():
    """A sword that cuts the picture itself: the blade is a crack through which another world shows, its shards hang where they broke off."""
    n = 11; rng = np.random.default_rng(21); L = [(-0.42-0.14*(i % 2)*(1-i/n), 0.95+0.42*i) for i in range(n)]; R_ = [(0.42+0.16*((i+1) % 2)*(1-i/n), 1.1+0.42*i) for i in range(n)]
    k = lambda i: min(1.0, (n-i)/4.0); VV, FF, FC = [], [], []
    for i in range(n): VV += [V(L[i][0]*k(i), 0, L[i][1]), V(-0.05+0.08*(-1)**i, -0.17*k(i), L[i][1]+0.1), V(R_[i][0]*k(i), 0, R_[i][1]), V(-0.05+0.08*(-1)**i, 0.17*k(i), L[i][1]+0.1)]
    VV.append(V(0.05, 0, 6.0)); W = [rgb(q) for q in ('#ffffff', '#cfd8ff', '#f2e8ff', '#aab8f0', '#e0fbff')]
    for i in range(n-1):
        for j in range(4): a, b, d, e = i*4+j, i*4+(j+1) % 4, i*4+4+(j+1) % 4, i*4+4+j; FF += [(a, b, d), (a, d, e)]; FC += [W[(i*3+j) % 5], W[(i*3+j*2+1) % 5]]
    o = (n-1)*4; FF += [(o+j, o+(j+1) % 4, n*4) for j in range(4)]+[(3, 2, 1, 0)]; FC += [W[j] for j in range(4)]+[W[0]]; p = Part(np.array(VV), FF, np.zeros((len(VV), 3)), None, 'body', False, 5); p.FC = np.array(FC); ps = [outward(p)]
    for f in F2:
        P = [V(0.02+0.17*(-1)**i*k(i), f*(0.19*k(i)+0.02), 1.0+0.44*i) for i in range(n)]+[V(0.05, f*0.03, 5.75)]; ps.append(loft(P, [0.05, 0.1, 0.09, 0.07, 0.012], lambda p, u, a: rainbow(u*1.3), None, 4, 40, layer='glow'))
        for i in range(1, n-1): q = P[i]; s = (-1)**i; ps.append(loft([q, q+V(s*0.16, -f*0.05, 0.1), q+V(s*0.3*k(i), -f*0.12, 0.05+0.1*(i % 3))], [0.035, 0.025, 0.006], rainbow(i/n*1.3), None, 4, 6, layer='glow'))
    for i in range(12): s = (-1)**i; z = 1.3+0.36*i; x = s*(0.78+0.35*rng.random())*(1-0.03*i); q = 0.13+0.12*rng.random(); ps.append(cut(rock((q*1.1, q*0.5, q*2.2), '#ffffff', i, 1, 0.5, (x, 0.12*(rng.random()-0.5), z), (0, s*0.5, 0)), W, 5))
    for i, (x, z, w, h) in enumerate(((0.95, 2.2, 0.3, 0.42), (-0.98, 3.3, 0.26, 0.36), (0.85, 4.1, 0.2, 0.28))): ps += [box((w, 0.05, h), '#1c1440', 0.02, (x, 0, z), (0, 0.25*(-1)**i, 0)), box((w*0.72, 0.09, h*0.76), rainbow(0.1+i*0.33), 0.02, (x, 0, z), (0, 0.25*(-1)**i, 0), layer='glow')]
    ND = ('#1c1838', '#d8d0ff', '#6c60a8')
    for s in F2: ps += [metal(loft([V(s*0.05, 0, 0.62), V(s*0.55, 0, 0.5), V(s*0.9, 0, 0.72), V(s*0.78, 0, 0.98), V(s*1.3, 0, 1.45)], [0.18, 0.15, 0.12, 0.1, 0.006], '#ffffff', None, 5, 16, angle=15), *ND), metal(loft([V(s*0.4, 0, 0.45), V(s*0.75, 0, 0.2), V(s*0.6, 0, -0.1)], [0.1, 0.07, 0.006], '#ffffff', None, 5, 9, angle=15), *ND)]
    for f in F2: ps += [ball((0, f*0.14, 0.66), (0.24, 0.1, 0.17), '#ffffff', None, 16, 8), ball((0, f*0.215, 0.66), (0.11, 0.05, 0.13), '#b01cff', None, 12, 8, layer='glow'), ball((0, f*0.26, 0.66), (0.03, 0.02, 0.1), '#0c0618', None, 8, 5)]
    ps += [grip(-0.64, 0.42, 0.14, '#161230', '#6c5cc0'), metal(collar(-0.7, 0.18, 0.14), *ND)]+[turned(cut(lathe([(0.12, 0), (0.15, 0.14), (0.001, 0.42)], '#ffffff', seg=4), W[:4], 4), (0, 0, -1), (0, 0, -0.76)), torus(0.24, 0.028, '#10a8ff', (0, 0, -0.95), (0.3, 0.2, 0), 20, 5, layer='glow')]; return ps
@item('InfinityTrident', [(V(0, 0, 4.4), 2.3, 15, 8)])
def infinitytrident():
    """The trident at the end of all numbers: the sign of infinity is its crown, seven colours run through it for ever."""
    WG = ('#8a7ac0', '#ffffff', '#ded4ff'); c = V(0, 0, 3.95); n = 90; P = []
    for i in range(n+1): t = TAU*i/n; q = 1.18/(1+math.sin(t)**2); P.append(c+V(q*math.cos(t), 0.13*math.sin(t*1.0)*1.0, 0.95*q*math.sin(t)*math.cos(t)*1.25))
    ps = [loft(P, [0.12]*3, lambda p, u, a: rainbow(u), None, 9, 110, (0, 1, 0), layer='glow')]
    for off in F2: ps.append(metal(loft([q+V(0, off*0.15, 0) for q in P], [0.05]*3, '#ffffff', None, 6, 100, (0, 1, 0)), *WG))
    ST = ('#8a90d8', '#f0f0ff', '#ffffff')
    for x, L, w, z in ((-1.06, 1.45, 0.25, 4.5), (1.06, 1.45, 0.25, 4.5), (0, 2.0, 0.36, 4.75)):
        ps += [metal(loft([V(x*0.98, 0, z-0.32), V(x, 0, z+0.35)], [0.11, 0.09], '#ffffff', None, 8, 5), *WG), head((x, 0, z+0.3), (-x*0.08, 0, 1), L, w, ST, 0.12, 0.42, 0.42), metal(collar(z+0.2, 0.15, 0.13, 10).move((x, 0, 0)), *WG)]
        ps += [loft([V(x, f*0.11, z+0.3), V(x-x*0.03, f*0.13, z+0.3+L*0.35), V(x-x*0.07, f*0.05, z+0.3+L*0.75)], [0.03, 0.055, 0.006], lambda p, u, a, x=x: rainbow(u*0.8+x*0.3+0.3), None, 5, 12, layer='glow') for f in F2]
        for s in F2: ps.append(metal(loft([V(x+s*0.08, 0, z+0.1), V(x+s*0.3, 0, z+0.2), V(x+s*0.36, 0, z+0.55)], [0.06, 0.05, 0.005], '#ffffff', None, 6, 8), *WG))
    ps += [stem(-2.8, 3.55, 0.125, 0.14, lambda p, *a: mix('#5a4a98', '#f4f0ff', 0.5+0.5*math.sin(math.atan2(p[1], p[0])*2+p[2]*3.2)), 12), grip(-0.66, 0.66, 0.15, '#2a2058', '#a08ae8')]
    ps += [loft([on(0.95+2.2*t, TAU*2*t+k*TAU/3, 0.155) for t in np.linspace(0, 1, 40)], [0.03]*3, lambda p, u, a, k=k: rainbow(u+k/3), None, 5, 44, layer='glow') for k in range(3)]
    ps += [gem((0, f*0.22, 3.95), 0.2, 0.17, ('#10a8ff', '#a8f0ff', '#5a3cff', '#ffffff'), (0, f, 0)) for f in F2]+[metal(torus(0.21, 0.045, '#ffffff', (0, f*0.2, 3.95), (PI/2, 0, 0), 20, 6), *WG) for f in F2]
    ps += [metal(collar(z, r, h), *WG) for z, r, h in ((-0.78, 0.2, 0.16), (0.78, 0.2, 0.16), (3.3, 0.23, 0.22), (-2.5, 0.18, 0.18))]
    Q = [V(0.36*math.cos(t)/(1+math.sin(t)**2), 0.05*math.sin(t), -3.0+0.5*math.sin(t)*math.cos(t)/(1+math.sin(t)**2)) for t in np.linspace(0, TAU, 33)]; ps.append(metal(loft(Q, [0.05]*3, '#ffffff', None, 6, 48, (0, 1, 0)), *WG))
    ps += [star((x, 0, z), 0.13, rainbow(i/5), 'glow', 0.35) for i, (x, z) in enumerate(((-0.55, 5.35), (0.55, 5.35), (-1.55, 4.3), (1.55, 4.3), (0, 3.0+0.0)))][:4]; return ps
@item('UniverseCore', [(V(0, 0, 1.15), 1.8, 15, 16)])
def universecore():
    """Everything there is, in a cage: a galaxy inside a crystal shell, three rings of star-gold that never touch, a sun for every colour."""
    c = V(0, 0, 1.15); GD = ('#8a5a10', '#fff4c0', '#f0bc44'); ps = [ball(tuple(c), 0.3, '#ffe27a', None, 16, 10, layer='glow')]; T = (0.25, -0.75, 0.6)
    for k in range(4): ps.append(turned(loft([V(math.cos(k*PI/2+t*3.6)*(0.2+0.62*t), math.sin(k*PI/2+t*3.6)*(0.2+0.62*t), 0) for t in np.linspace(0, 1, 14)], [(0.11, 0.05, 0.05), (0.13, 0.05, 0.05), (0.08, 0.035, 0.035), 0.006], lambda p, u, a, k=k: mix(HUES[(6, 4, 5, 0)[k]], HUES[(5, 3, 4, 6)[k]], u), None, 6, 22, (0, 0, 1), layer='glow'), T, tuple(c)))
    ps.append(turned(lathe([(0.25, -0.02), (0.86, -0.008), (0.86, 0.008), (0.25, 0.02)], lambda p, *a: mix('#5a1c90', '#140a3c', sm((np.linalg.norm(p)-0.25)*1.7)), seg=36), T, tuple(c)))
    for i, d in enumerate(fib(34)): ps.append(star(tuple(c+d*(0.5+0.38*((i*7) % 10)/10)), 0.045+0.03*(i % 3), ('#ffffff', '#ffd84a', '#7ad8ff', '#ff8ae0')[i % 4], 'glow', 0.4))
    # the shell: edges of an icosahedron with joints
    g = (1+math.sqrt(5))/2; D = [norm(V(*q)) for q in [(s, t*g, 0) for s in F2 for t in F2]+[(0, s, t*g) for s in F2 for t in F2]+[(s*g, 0, t) for s in F2 for t in F2]]
    for i in range(12):
        ps.append(turned(cut(lathe([(0.05, -0.05), (0.095, 0), (0.001, 0.2)], '#ffffff', seg=5), [rgb(q) for q in ('#ffffff', '#b8e8ff', '#e0c8ff', '#8ac0ff')], 5), tuple(D[i]), tuple(c+D[i]*1.02)))
        for j in range(i):
            if np.dot(D[i], D[j]) > 0.4: ps.append(metal(loft([c+D[i]*1.02, c+norm(D[i]+D[j])*0.98, c+D[j]*1.02], [0.03, 0.024, 0.03], '#ffffff', None, 5, 5), '#6a70b8', '#ffffff', '#c4ccf4'))
    for k, (r, tilt) in enumerate(((1.28, (PI/2, 0, 0.3)), (1.44, (0.5, 0.4, 0)), (1.6, (-0.55, 0.5, 0)))):
        ps.append(metal(torus(r, 0.055, '#ffffff', tuple(c), tilt, 52, 6), *GD)); M = np.array((__import__('mathutils').Euler(tilt)).to_matrix())
        for i in range(3 if k else 1): a = TAU*i/3+k; q = c+M @ V(math.cos(a)*r, math.sin(a)*r, 0); j = (0, 1, 2, 3, 4, 5, 6)[(0 if k == 0 else 1+(k-1)*3+i) % 7]; ps += [ball(tuple(q), 0.13, HUES[j], None, 12, 8, layer='glow'), metal(torus(0.15, 0.025, '#ffffff', tuple(q), tilt, 14, 5), *GD)]
    return ps
@item('DimensionScythe', [(V(-0.7, 0, 3.0), 2.4, 15, 8)])
def dimensionscythe():
    """A scythe that has been everywhere at once: three blades, one here and two that lag behind in other colours, and a door where they meet."""
    C1, M1 = '#08c8f0', '#ff1c9c'; ND = ('#221a48', '#e4dcff', '#7c70c0')
    P = [V(0.12, 0, -2.5), V(0, 0, -0.7), V(0, 0, 0.8), V(0.18, 0, 2.2), V(0.02, 0, 3.5)]; ps = [loft(P, [0.11, 0.125, 0.12, 0.13, 0.17], lambda p, *a: mix('#1c1640', '#5a4ca8', 0.5+0.5*math.sin(p[2]*5)), None, 8, 34, angle=25), grip(-0.66, 0.66, 0.148, '#120e2c', '#5cc8e8')]
    ps.append(scythe(3.55, 3.15, 1.95, 0.58, '#e4e8ff', '#6c70c0', '#ffffff', 0.15, 26))
    for col, dz, dy, q in ((C1, 0.42, 0.26, 0.9), (M1, -0.38, -0.26, 0.86)):  # the echoes: only their outline is here
        L = catmull([V(-0.15, dy, 3.55+dz), V(-1.32*q, dy, 3.97+dz), V(-2.58*q, dy, 3.6+dz), V(-3.15*q, dy, 1.75+dz)], 26); W = lambda t: 0.5*(1-t)**0.75*(0.75+0.5*math.sin(PI*min(1, t*1.6)))+0.01; up, lo = [], []
        for i in range(26): d = norm(L[min(i+1, 25)]-L[max(i-1, 0)]); s = V(-d[2], 0, d[0]); up.append(L[i]+s*W(i/25)); lo.append(L[i]-s*W(i/25))
        ps += [loft(up, [0.03, 0.04, 0.01], col, None, 5, 34, layer='glow'), loft(lo, [0.03, 0.04, 0.01], col, None, 5, 34, layer='glow')]+[loft([up[i], lo[i]], [0.018]*2, col, None, 4, 3, layer='glow') for i in (0, 5, 10, 15, 20)]
    for f in F2:
        ps += [torus(0.34, 0.05, C1, (0, f*0.17, 3.55), (PI/2, 0, 0), 26, 6, layer='glow'), metal(torus(0.45, 0.06, '#ffffff', (0, f*0.13, 3.55), (PI/2, 0, 0), 28, 6), *ND), ball((0, f*0.14, 3.55), (0.3, 0.05, 0.3), '#0c0620', None, 18, 6)]
        ps += [loft([V(math.cos(k*PI+t*5)*(0.03+0.24*t), f*0.2, 3.55+math.sin(k*PI+t*5)*(0.03+0.24*t)) for t in np.linspace(0, 1, 12)], [0.035, 0.03, 0.006], M1, None, 4, 16, layer='glow') for k in range(2)]
        ps.append(line([(-0.6, f*0.16, 3.9), (-1.3, f*0.145, 4.0), (-2.2, f*0.11, 3.62), (-2.85, f*0.05, 2.7)], 0.045, C1))
    ps += [edge([V(0.4, 0, 3.6), V(0.85, 0, 3.85), V(1.35, 0, 3.65)], lambda t: 0.2*(1-t)+0.004, lambda t: 0.1*(1-0.7*t), '#e4e8ff', '#6c70c0', '#ffffff', n=8), metal(loft([V(0, 0, 3.95), V(0.1, 0, 4.4), V(-0.1, 0, 5.0)], [0.13, 0.1, 0.006], '#ffffff', None, 5, 10, angle=15), *ND)]
    for i, (x, y, z, q) in enumerate(((0.75, 0, 2.9, 0.2), (0.95, 0, 4.5, 0.26), (-0.75, 0, 2.6, 0.17), (0.6, 0, 1.9, 0.13), (-1.7, 0, 4.85, 0.2))): col = (C1, M1)[i % 2]; ps += [box((q, q, q), '#2a2058', q*0.12, (x, y, z), (0.6, 0.6+i, 0.3)), box((q*1.12, q*0.5, q*0.5), col, 0.01, (x, y, z), (0.6, 0.6+i, 0.3), layer='glow')]
    ps += [metal(collar(z, r, h), *ND) for z, r, h in ((-0.78, 0.2, 0.16), (0.78, 0.2, 0.16), (3.0, 0.24, 0.2))]+[shard((0.12, 0, -2.5), (0, 0, -1), 0.7, 0.15, [rgb(q) for q in ('#e4e8ff', '#6c70c0', '#ffffff', '#9aa0e0')], 4)]+[torus(0.22, 0.028, (C1, M1)[i], (0.12, 0, -2.6-0.2*i), (0.25, 0, 0), 18, 5, layer='glow') for i in range(2)]; return ps

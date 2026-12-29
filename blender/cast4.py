# Meshes of the V4 cast: the red and white float, the golden rings of the flight, the circles that show where it lands.
# Ring meshes have radius 1 and stand in the XZ plane (XY in Roblox); the game scales them every frame.
import math, numpy as np
from kit import *
TAU = math.tau
ALL = {}
def reg(name):
    def d(f): ALL[name] = lambda: f(name); return f
    return d
def M(name, *parts):
    m = Model(name)
    for p in parts: m.add(*(p if isinstance(p, (list, tuple)) else [p]))
    return m
def star5(r, deep, at=(0, 0, 0), front=('#FFE868', '#FFC928'), rim='#F0980E', back='#E8890A', r2=0.52, layer='body'):
    """Five-pointed star facing -Y with raised facets and a soft rim; every facet keeps its own colour."""
    out = [V(math.sin(TAU*i/10)*(r if i % 2 == 0 else r*r2), 0, math.cos(TAU*i/10)*(r if i % 2 == 0 else r*r2)) for i in range(10)]
    VV, F, C = [], [], []
    def tri(a, b, c, col):
        k = len(VV); VV.extend([a, b, c]); F.append((k, k+1, k+2)); C.extend([rgb(col)]*3)
    def quad(a, b, c, d, c0, c1):
        k = len(VV); VV.extend([a, b, c, d]); F.append((k, k+1, k+2, k+3)); C.extend([rgb(c0), rgb(c0), rgb(c1), rgb(c1)])
    f = [p*0.84+V(0, -deep*0.62, 0) for p in out]; b = [p*0.84+V(0, deep*0.62, 0) for p in out]; cf, cb = V(0, -deep, 0), V(0, deep, 0)
    for i in range(10):
        j = (i+1) % 10; tri(cf, f[j], f[i], front[i % 2]); tri(cb, b[i], b[j], back); quad(out[i], out[j], f[j], f[i], rim, front[0]); quad(out[j], out[i], b[i], b[j], rim, back)
    p = Part(VV, F, C, None, layer, False, 20); p.V = p.V+V(*at); p.fix = True; return p
def goldtube(R, r, seg, sec, layer='body', c0='#EE8A0A', c1='#FFC81E', c2='#FFF0A0'):
    def col(p, *a):
        q = math.hypot(p[0], p[2])-R; front = -p[1]/r; side = q/r
        return mix(mix(c0, c1, sm((front+0.75)/1.1)), c2, 0.9*sm((front-0.55)/0.4)*sm((side+0.75)/0.6))
    return torus(R, r, col, (0, 0, 0), (math.pi/2, 0, 0), seg, sec, layer=layer)
@reg('SkyRing')
def skyring(n):
    return M(n, goldtube(1, 0.042, 72, 12, 'body', '#EE9A1C', '#FFD23E', '#FFFADC'), star5(0.3, 0.12, (0, -0.02, 1.02)), goldtube(1, 0.078, 56, 8, 'glow', '#D99A2E', '#E0A83C', '#E8B850'), star5(0.36, 0.14, (0, 0.0, 1.02), ('#FFD23C', '#FFC428'), '#FFB31E', '#FFB31E', layer='glow'))
@reg('EchoRing')
def echoring(n):
    gems = [lathe([(0, -0.11), (0.05, 0), (0, 0.11)], '#EDE2FF', seg=6, angle=12).xf((0, 0, 0), (0, 0, 1)) for _ in range(8)]
    for i, g in enumerate(gems): a = TAU*i/8; q = g.V-V(0, 0, 1); g.V = np.stack([q[:, 0]*math.cos(a)+(q[:, 2]+1)*math.sin(a), q[:, 1], -q[:, 0]*math.sin(a)+(q[:, 2]+1)*math.cos(a)], 1)
    return M(n, goldtube(1, 0.03, 56, 8, 'body', '#7E5CE0', '#B79AFF', '#F1E8FF'), gems, goldtube(1, 0.06, 40, 6, 'glow', '#A98BFF', '#A98BFF', '#A98BFF'))
@reg('GoldTarget')
def target(n):
    ps = [goldtube(R, r, seg, 8, 'body', '#FFD23A', '#FFE66A', '#FFF8C8') for R, r, seg in ((1, 0.019, 72), (0.62, 0.017, 48), (0.31, 0.016, 32))]
    ps += [goldtube(R, r, seg, 6, 'glow', '#FFC62A', '#FFC62A', '#FFC62A') for R, r, seg in ((1, 0.038, 56), (0.62, 0.034, 40), (0.31, 0.034, 28))]
    ps.append(ball((0, 0, 0), (0.085, 0.02, 0.085), '#FFF6C0', None, 16, 6)); ps.append(ball((0, 0, 0), (0.15, 0.03, 0.15), '#FFD23A', None, 16, 6, layer='glow'))
    return M(n, ps)
@reg('GoldGlint')
def glint(n):  # broken reflection: flat strokes that swing left and right and thin out towards the viewer
    rng = np.random.default_rng(11); VV, F, C = [], [], []; y = 0.0; k = 0
    while y < 1.0:
        w = (0.52-0.34*y)*(0.72+0.5*rng.random()); h = (0.020+0.022*rng.random())*(1.15-0.4*y); x = (0.17+0.1*y)*(1 if k % 2 else -1)*(0.5+0.8*rng.random()); m = 10; b = len(VV); tilt = (rng.random()-0.5)*0.05
        for i in range(m): a = TAU*i/m; c = math.cos(a); VV.append((x+w*c, -(y+h*(1+abs(c)*0.2)*math.sin(a)*(1-abs(c)**3*0.7)+tilt*c), 0.0)); C.append(rgb('#FFF2B0') if abs(c) < 0.4 else rgb('#FFD24A'))
        F.append(tuple(range(b, b+m))[::-1]); y += h*2+0.018+0.05*y+0.02*rng.random(); k += 1
    p = Part(VV, F, C, None); p.fix = True; return M(n, p)
@reg('Float')
def bobber(n):
    R = 0.88
    def col(p, *a):
        d = norm(p); z = d[2]
        red = mix(mix('#B4120F', '#E42A1E', sm((z+0.05)/0.5)), '#FF6A4E', 0.75*sm((float(d @ norm(V(-0.45, -0.55, 0.72)))-0.86)/0.1)); red = mix(red, '#FFD9CC', 0.95*sm((float(d @ norm(V(-0.42, -0.62, 0.66)))-0.965)/0.02))
        white = mix(mix('#A9BCCB', '#EEF3F6', sm((z+0.95)/0.65)), '#FFFFFF', 0.8*sm((float(d @ norm(V(-0.5, -0.8, -0.05)))-0.8)/0.15))
        return red if z > 0.045 else (rgb('#7A1712') if z > -0.005 else white)
    body = ball((0, 0, 0), R, col, None, 44, 45); gold = grad('#C9790C', '#FFD95E', 0.8, 1.34); steel = grad('#6F7A86', '#D6DEE4', -1.1, -0.8)
    ps = [body, lathe([(0.0, 0.80), (0.29, 0.80), (0.31, 0.84), (0.29, 0.885), (0.17, 0.90), (0.13, 0.93), (0.115, 0.985), (0.0, 1.0)], gold, seg=22), torus(0.165, 0.045, lambda p, *a: mix('#D88A10', '#FFE88A', sm((p[2]-1.0)/0.36)), (0, 0, 1.135), (math.pi/2, 0, 0), 26, 8),
          lathe([(0.0, -1.0), (0.06, -0.99), (0.12, -0.94), (0.15, -0.88), (0.13, -0.83), (0.0, -0.82)], steel, seg=16), torus(0.085, 0.027, steel, (0, 0, -1.02), (math.pi/2, 0, 0), 18, 6)]
    rng = np.random.default_rng(4)
    for _ in range(26):  # drops of water that catch the light
        th = rng.random()*TAU; z = rng.uniform(-0.8, 0.72); q = V(math.cos(th)*math.sqrt(1-z*z), math.sin(th)*math.sqrt(1-z*z), z); r = 0.022+0.03*rng.random()**2
        ps.append(ball(tuple(q*(R+r*0.1)), (r, r, r*(1.15 if z < 0 else 1.3)), mix('#FFFFFF', '#FF8C78' if z > 0.05 else '#C6D8E4', 0.32), None, 8, 6))
    return M(n, ps)

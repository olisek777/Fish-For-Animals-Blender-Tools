# River foam: broken, uneven lines instead of hoops, and the wave that carries a giant beside the pier. White meshes, the game tints them.
import math
import numpy as np
from kit import *
from gear import M
TAU = math.tau
ALL = {}
def reg(name):
    def d(f): ALL[name] = lambda: f(name); return f
    return d
RIM, TOP = np.array(rgb('#A9D2E2')), np.array(rgb('#FFFFFF'))
def crest(P, w, h, taper=0.55, ph=0.0):  # a low ridge of foam along points P (x, y, z): shaded at its feet, bright on top, pointed at both ends
    VV, F, C = [], [], []; n = len(P)
    for i in range(n):
        u = i/(n-1); a, b = np.array(P[max(0, i-1)]), np.array(P[min(n-1, i+1)]); d = b-a; d = d/(np.linalg.norm(d)+1e-9); s = np.array((d[1], -d[0], 0.0))
        k = max(0.04, math.sin(math.pi*u)**taper)*(1+0.32*math.sin(u*11+ph)+0.16*math.sin(u*23+ph*2)); p = np.array(P[i])
        VV += [tuple(p-s*w*k), tuple(p-s*w*k*0.3+np.array((0, 0, h*k))), tuple(p+s*w*k*0.45+np.array((0, 0, h*k*0.8))), tuple(p+s*w*k)]; C += [RIM, TOP, TOP, RIM]
    for i in range(n-1):
        for j in range(3): F.append((i*4+j, i*4+j+1, (i+1)*4+j+1, (i+1)*4+j))
    return Part(VV, F, np.array(C), angle=180)
def circle(a0, a1, r, n, wob, ph): return [((r*(1+wob*math.sin(a*5+ph)))*math.cos(a), (r*(1+wob*math.sin(a*5+ph)))*math.sin(a), 0.0) for a in np.linspace(a0, a1, n)]
def fleck(x, y, s, z=0.0): return ball((x, y, z), (s*1.3, s, s*0.45), lambda p: tuple(RIM+(TOP-RIM)*sm((p[2]-z)/(s*0.3)+0.3)), None, 6, 4)
@reg('FxRing')
def ring(n):  # an opening ripple: seven strokes of foam of different length, a few short ones trailing inside
    g = np.random.RandomState(11); ps = []; a = 0.1
    for i in range(6): d = 0.62+0.6*g.rand(); ps.append(crest(circle(a, a+d, 0.955+0.016*g.randn(), 13, 0.012, g.rand()*6), 0.021+0.013*g.rand(), 0.02, 0.42, g.rand()*6)); a += d+0.05+0.12*g.rand()
    a = 0.6
    for i in range(5): d = 0.22+0.3*g.rand(); ps.append(crest(circle(a, a+d, 0.8+0.04*g.randn(), 6, 0.02, g.rand()*6), 0.016+0.01*g.rand(), 0.012, 0.7, i)); a += d+0.5+0.5*g.rand()
    for i in range(9): a = g.rand()*TAU; r = 0.86+0.13*g.rand(); ps.append(fleck(r*math.cos(a), r*math.sin(a), 0.012+0.016*g.rand()))
    return M(n, ps)
def rim(y): return 0.5*max(0.0, 1-abs(y)**2.6)**0.62
@reg('FxCradle')
def cradle(n):  # a crescent of river water: deep colour in the keel, light where it thins towards the edge
    k, row = 34, 14; VV, F, C = [], [], []; deep, mid, lit = np.array(rgb('#6FA9BE')), np.array(rgb('#B9DEE8')), np.array(rgb('#FFFFFF'))
    for i in range(k+1):
        y = -1+2*i/k; w = max(0.012, rim(y)); rise = 0.42*abs(y)**2.4; d = 0.3*(1-abs(y)**2)**0.8+0.012
        for j in range(row):
            a = TAU*j/row; c, q = math.cos(a), math.sin(a); z = 0.045*q*(1+0.6*math.sin(i*0.9+j)) if q > 0 else d*q; VV.append((w*c*(1+0.05*math.sin(i*1.1+j)), y*(1+0.03*q), rise+z))
            t = max(0, -q); C.append(lit+(mid-lit)*min(1, t*1.6)+(deep-mid)*max(0, t-0.45)*1.8*(0.85+0.15*math.sin(i*2.1+j*1.3)))
    for i in range(k):
        for j in range(row): F.append((i*row+j, (i+1)*row+j, (i+1)*row+(j+1) % row, i*row+(j+1) % row))
    F += [tuple(range(row)), tuple(k*row+j for j in reversed(range(row)))]; return M(n, Part(VV, F, np.clip(np.array(C), 0, 1), angle=80))
@reg('FxLip')
def lip(n):  # foam breaking along that edge, never a closed outline
    g = np.random.RandomState(5); ps = []
    for s in (1, -1):
        y = -0.95
        while y < 0.86:
            L = 0.16+0.3*g.rand(); Y = np.linspace(y, min(0.96, y+L), 8); ps.append(crest([(s*(rim(v)+0.004), v, 0.42*abs(v)**2.4+0.012) for v in Y], 0.013+0.012*g.rand(), 0.014, 0.6, g.rand()*6)); y += L+0.03+0.1*g.rand()
        for i in range(8): v = g.uniform(-0.9, 0.9); ps.append(fleck(s*(rim(v)+g.uniform(-0.05, 0.03)), v, 0.008+0.012*g.rand(), 0.42*abs(v)**2.4+0.03))
    return M(n, ps)
@reg('FxPuff')
def puff_(n):  # a loose heap of cloud: round crowns, soft folds, flat below; also the steam of the hot shore
    import bpy
    from haven import lobes
    r = np.random.RandomState(8); bpy.ops.object.select_all(action='DESELECT') if bpy.context.object else None; obs = []
    for i, (x, y, z, s) in enumerate(((0, 0, 0.12, 0.62), (0.62, 0.1, -0.02, 0.42), (-0.6, -0.08, 0.0, 0.46), (0.2, -0.36, -0.06, 0.4), (-0.18, 0.38, 0.02, 0.42), (0.28, 0.2, 0.38, 0.36))):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=s, location=(x, y, z)); obs.append(bpy.context.object)
    b = obs[0]; bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in obs]; bpy.context.view_layer.objects.active = b; bpy.ops.object.join(); b = bpy.context.object; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    m = b.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = 0.045; bpy.ops.object.modifier_apply(modifier='r'); me = b.data
    P = np.array([v.co for v in me.vertices]); N = np.array([v.normal for v in me.vertices]); L1, L2 = lobes(P, 0.42, 3), lobes(P, 0.2, 9); up = np.clip((P[:, 2]+0.42)*2.4, 0, 1); P = P+N*((L1*0.14+L2*0.05)*up)[:, None]
    P[:, 2] = np.where(P[:, 2] < -0.3, -0.3+(P[:, 2]+0.3)*0.3, P[:, 2]); me.vertices.foreach_set('co', P.ravel()); me.update()
    s = b.modifiers.new('s', 'SMOOTH'); s.iterations = 3; d = b.modifiers.new('d', 'DECIMATE'); d.ratio = 640/max(1, len(me.polygons)*2); bpy.context.view_layer.update()
    em = b.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); em.calc_loop_triangles(); Q = np.array([v.co for v in em.vertices]); K = np.array([v.normal for v in em.vertices]); F = [tuple(t.vertices) for t in em.loop_triangles]; f = lobes(Q, 0.42, 3)
    lit = np.clip(0.34+0.34*K[:, 2]-0.16*K[:, 0]+0.3*f+0.3*Q[:, 2], 0, 1)[:, None]; lo, mid, hi = (np.array(rgb(c)) for c in ('#A9BDD8', '#D7E3F0', '#FFFFFF')); C = np.where(lit < 0.5, lo+(mid-lo)*lit*2, mid+(hi-mid)*(lit*2-1)); bpy.data.objects.remove(b)
    return M(n, Part([tuple(q) for q in Q], F, C, angle=180))
@reg('FxSpray')
def spray_(n):  # one gust of the wake: long pointed strokes that fan out and thin away, small drops around them; runs along +Y, one unit long
    g = np.random.RandomState(21); ps = []
    for i in range(15):
        y0 = g.rand()*0.34; L = 0.34+0.34*g.rand(); x = (g.rand()-0.5)*0.12; z = 0.02+0.05*g.rand(); fan = (g.rand()-0.5)*0.30; up = 0.02+0.16*g.rand()**2; w = 0.010+0.017*g.rand()
        pts = [(x+fan*t*L+0.012*math.sin(5*t+i), y0+t*L, z+up*math.sin(math.pi*min(1, t*0.9))) for t in np.linspace(0, 1, 6)]
        ps.append(loft(pts, [(w*k, w*k*0.6, w*k*0.6) for k in (0.12, 0.8, 1.0, 0.82, 0.45, 0.05)], lambda p, u, a: mix('#CFEAF2', '#FFFFFF', 0.55+0.45*math.sin(a)), None, 5, 8))
    for i in range(16):
        r = 0.007+0.011*g.rand()**2; y = 0.2+0.8*g.rand(); ps.append(ball(((g.rand()-0.5)*(0.14+0.34*y), y, 0.03+0.2*g.rand()**1.6), (r, r*(1.6+1.6*g.rand()), r), '#F4FCFF', None, 5, 4))
    return M(n, ps)

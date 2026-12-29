# The harbour of V4.1 after the mock-up: red-brown pier with square rope-bound posts, gate with the game's name, footbridge, lagoon gate,
# stairs between flower beds, the limestone edge of the terrace and tall cumulus clouds. Built with the town kit; front -Y, up +Z.
import math, os, glob
import numpy as np
import tk, realm
from tk import *
from coast import LIME, LIMEL, LIMED, WARM, TURF, TURFD, TURFL, crags, lawns, dress, ivy, seeds, shrub
from homes import gilded
from sculpt import noise, smv, lerp
ALL = {}
FAR = ('BedStones', 'PierDeck', 'TownStairs', 'TownCliff', 'TownGate', 'GateName', 'TownBridge', 'LagoonGate')
RED, REDL, REDD, REDK = '#A2623F', '#BC7A50', '#7A452C', '#55301F'  # the pier's wood; a lit, a shaded and a wet tone
SEA = '#1B4A68'
def reg(name):
    def d(f): ALL[name] = lambda: f(name); return f
    return d
def squared(x, y, a, b, w, c=RED, s=0, bev=0.2, top=REDL):  # square chamfered timber with a pale end grain
    ps = [rail([(x, y, a), (x, y, (a+b)/2), (x, y, b)], w, w, c, (0, 1, 0), bev, None, s, amp=0.1, ends=True)]
    return ps+[cube((w-bev*1.5, w-bev*1.5, 0.1), (x, y, b+0.02), (0, 0, 0), top, 0.05, s)]
def bound(x, y, z, w, k=2, r=0.2, s=0):  # k turns of thick rope round a square timber
    ps = []; q = w/2+r*0.72; n = 7
    for i in range(k):
        P = [(x+q*math.copysign(min(1, abs(math.cos(a))*1.32), math.cos(a)), y+q*math.copysign(min(1, abs(math.sin(a))*1.32), math.sin(a)), z+i*r*1.9+0.05*math.sin(a+i*2+s)) for a in np.linspace(0, TAU, 4*n+1)]
        ps.append(loft(P, [r]*len(P), lambda p, u, a: mix('#F0DDB4', '#B9975F', 0.5+0.5*math.sin(u*150+a*2.0)), None, 5 if tk.LOW else 8, (4 if tk.LOW else 8)*n))
    return ps
# -- pier -------------------------------------------------------------------------------------------------------------------------------------
@reg('PierDeck')
def pier(n):
    ps = planks((-9.1, -30.6, -0.36), (18.2, 0, 0), (0, 61.4, 0), 22 if tk.LOW else 41, 0.36, RED, 0.07, 31, 0.16, 0.13, 0.07, 0 if tk.LOW else 7)
    for s in (-1, 1): ps += [rail([(s*9.25, y0, 0.16), (s*9.25, y0+9.2, 0.16)], 0.72, 0.66, hue(REDD, rnd(y0+60), 0.06), (0, 0, 1), 0.13, 5, int(y0+40), ends=True) for y0 in np.arange(-30.4, 28, 10.25)]+[rail([(s*7.4, -31, -0.85), (s*7.4, 31, -0.85)], 0.8, 0.9, REDD, (0, 0, 1), 0.12, 12, 5)]
    ps += [rail([(-9.6, -31.0, 0.02), (9.6, -31.0, 0.02)], 0.8, 0.86, REDD, (0, 0, 1), 0.14, 8, 3, ends=True)]
    for y in np.linspace(-26.5, 26.5, 4 if tk.LOW else 7): ps += [rail([(-9.0, y, -0.95), (9.0, y, -0.95)], 0.6, 0.8, REDK, (0, 0, 1), 0.1, 3, 6)]+[rail([(s*6.9, y, -10.5), (s*7.0, y, -1.2)], 1.05, 1.05, REDK, (0, 1, 0), 0.14, 3, 7) for s in (-1, 1)]+small(*[rail([(s*6.9, y, -6.6), (-s*6.9, y, -1.6)], 0.4, 0.5, REDK, (0, 1, 0), 0.08, 4, 8) for s in (-1, 1)])
    r = rnd(4); ps += small(*[nail((s*8.55, y, 0.0), (0, 0, 1), 0.1, REDK) for s in (-1, 1) for y in np.arange(-30.2, 30.5, 1.4976)])
    return T(n, ps, floor=None, reach=3, rays=12)
@reg('Post')
def post_(n): return T(n, [rail([(0, 0, 0), (0, 0, 7), (0, 0, 9.5)], 1.84, 1.84, REDK, (0, 1, 0), 0.24, None, 2)]+squared(0, 0, 9.4, 16.0, 1.9, RED, 3, 0.26), bound(0, 0, 14.0, 1.9, 2, 0.24, 1), floor=None, reach=2.5)
@reg('Rope')
def rope_(n): return T(n, rope([(0, y, -0.8*(1-(y/4.8)**2)) for y in np.linspace(-4.8, 4.8, 9)], 0.17, '#EBD6A8', 34, 7), floor=None)
@reg('PierSpot')
def spot(n):  # a small brass fish let into the planks: this is a good place to stand
    f = fishmark(2.1, (0, 0, 0), 0, '#B79560', eye=False, t=0.07)
    return T(n, put([torus(1.45, 0.06, '#8E7044', (0, 0, 0.0), (0, 0, 0), 28, 4)], (0, 0, 0.02)), put(f, (0, 0, 0.03), 0, -90), floor=None, rays=8)
# -- gate and name ------------------------------------------------------------------------------------------------------------------------------
def words(lines, size, gap, depth, c, side, font='FredokaOne-Regular.ttf'):  # rounded letters standing on the board; side = +1 looks to -Y, -1 to +Y
    import bpy
    f = sorted(glob.glob(os.path.join(os.environ['LOCALAPPDATA'], 'Roblox', 'Versions', '*', 'content', 'fonts', font)))[-1]; cu = bpy.data.curves.new('t', 'FONT'); cu.font = bpy.data.fonts.load(f); cu.body = '\n'.join(lines); cu.size = size; cu.align_x = 'CENTER'; cu.space_line = gap; cu.space_character = 1.06
    cu.extrude = depth/2; cu.bevel_depth = 0.07; cu.bevel_resolution = 0; cu.resolution_u = 1 if tk.LOW else 2; o = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update()
    me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); me.calc_loop_triangles(); P = np.array([v.co for v in me.vertices]); F = [tuple(t.vertices) for t in me.loop_triangles]
    P[:, 1] -= (P[:, 1].max()+P[:, 1].min())/2; Q = np.stack([P[:, 0]*side, -P[:, 2]*side, P[:, 1]], 1); q = Part(Q, F, np.tile(rgb(c), (len(Q), 1)), angle=40); bpy.data.objects.remove(o); return q
@reg('TownGate')
def gate(n):
    ps = []
    for s in (-1, 1):
        x = s*11.6; ps += [stones((x-1.7, -1.7, 0), (x+1.7, -1.7, 0), 2.7, 3.4, 2, 5+s, LIMED, LIMEL, 1.8, full=True), cube((3.8, 3.8, 0.45), (x, 0, 2.85), (0, 0, 0), LIMEL, 0.16, 7)]+squared(x, 0, 2.6, 16.2, 1.7, RED, 8+s, 0.24)+bound(x, 0, 5.4, 1.7, 3, 0.2, s)
        ps += [brace((x-s*0.8, d, 11.0), (x-s*3.2, d, 14.4), 0.6, REDD, 0.4, 9) for d in (0,)]+lantern((s*9.3, 0, 14.2), 0.85, CORALD, 0.45)
        ps += small(*bush([((x-0.9, -2.2, 0.6), (1.1, 0.7, 0.8)), ((x+1.0, 2.1, 0.5), (0.9, 0.7, 0.7))], 90, 0.55, seed=12+s), *[bloom((x+dx, dy, z), 0.3, c, (0, -0.6 if dy < 0 else 0.6, 0.7)) for dx, dy, z, c in ((-1.4, -2.8, 1.0, FLOWERS[0]), (-0.6, -2.9, 1.3, FLOWERS[3]), (-0.1, -2.7, 0.8, FLOWERS[1]), (1.2, 2.8, 1.0, FLOWERS[2]), (0.6, 2.8, 0.7, FLOWERS[1]))])
    ps += [rail([(-13.9, 0, 14.75), (0, 0, 15.25), (13.9, 0, 14.75)], 1.25, 1.2, REDD, (0, 0, 1), 0.2, 12, 20, ends=True)]+[rail([(s*6.6, d, 13.8), (s*6.6, d, 14.9)], 0.16, 0.16, IRON, (0, 1, 0), 0.03, None, 21) for s in (-1, 1) for d in (-0.2, 0.2)]
    for yaw in (0, 180):  # bunting along the beam, on both sides
        for i in range(0 if tk.LOW else 11):
            x = -10.4+i*2.08; ps += put([relief([(-0.62, 0.0), (0.62, 0.0), (0.0, -1.15)], 0.08, (x, -0.72, 14.35+0.4*math.cos(x/13.9*1.57)-0.1), 0, (CORAL, CREAM, TEAL)[(i+yaw//90) % 3], 0.03, 1.0)], yaw=yaw)
    return T(n, ps, floor=0.0)
@reg('GateName')
def name_(n):  # hangs under the beam; origin = middle of the board
    W, H = 15.4, 6.2; board = lambda: planks((-W/2, 0.3, -H/2), (W, 0, 0), (0, 0, H), 4, 0.6, SEA, 0.05, 3, 0.0, 0.05, 0.09); ps = list(board())+put(board(), yaw=180)  # boards show one side only: one set for the river, one for the square
    for a, b in (((-W/2-0.3, 0, H/2), (W/2+0.3, 0, H/2)), ((-W/2-0.3, 0, -H/2), (W/2+0.3, 0, -H/2))): ps.append(rail([a, b], 0.95, 0.6, REDL, (0, 0, 1), 0.13, 6, 4, ends=True))
    for x in (-W/2, W/2): ps.append(rail([(x, 0, -H/2), (x, 0, H/2)], 0.6, 0.95, REDL, (0, 1, 0), 0.13, 3, 5))
    for s in (1, -1): ps.append(put([words(('FISH FOR', 'ANIMALS'), 2.95, 0.86, 0.34, '#FFF3D6', s)], (0, -s*0.42, 0)))
    ps += [ball((x, 0, z), 0.34, GOLD, None, 9, 6) for x in (-W/2, W/2) for z in (-H/2, H/2)]
    return T(n, ps, floor=None, reach=1.2, dark=0.3)
# -- bridge and lagoon gate --------------------------------------------------------------------------------------------------------------------------
def arc(x): return 1.55*math.cos(math.pi*x/11.0)
@reg('TownBridge')
def bridge(n):  # stone arch, plank deck, open timber railing
    ps = []; k = 11
    for i in range(k): x = -5.5+(i+0.5)*11/k; ps.append(rail([(x, -4.4, arc(x)-0.16), (x, 4.4, arc(x)-0.16)], 0.95, 0.34, hue(RED, rnd(i), 0.12), (math.sin(math.pi*x/11)*0.44, 0, 1), 0.07, 3, i, ends=True))
    for y in (-4.55, 4.55):
        for i in range(9): a, b = -6.1+i*12.2/9+0.04, -6.1+(i+1)*12.2/9-0.04; ps.append(rail([(q, y, arc(np.clip(q, -5.5, 5.5))-0.62) for q in (a, (a+b)/2, b)], 0.8, 1.15 if i != 4 else 1.45, hue(LIME if i % 2 else LIMEL, rnd(i+9), 0.05), (0, 0, 1), 0.13, None, i+20, ends=True))
        for x in (-3.5, 0.0, 3.5): ps += squared(x, y, arc(x)-0.1, arc(x)+2.5, 0.56, REDD, 30, 0.09)
        for dz, w in ((2.35, 0.4), (1.2, 0.3)): ps.append(rail([(x, y, arc(np.clip(x, -5.5, 5.5))+dz) for x in np.linspace(-5.6, 5.6, 9)], w, w*0.8, REDL if dz > 2 else RED, (0, 0, 1), 0.07, None, 33))
    return T(n, ps, floor=0.0)
@reg('BridgeStone')
def bridge_stone(n):  # the four end pillars of the footbridge, apart from its timber so that each keeps its own surface
    ps = []
    for y in (-4.55, 4.55):
        for x in (-6.0, 6.0): ps += [stones((x-0.85, y, 0), (x+0.85, y, 0), 2.9, 1.7, 2, 31+int(x+y), LIMED, LIMEL, 1.3, 0.2, full=True), cube((2.1, 2.1, 0.4), (x, y, 3.05), (0, 0, 0), LIMEL, 0.14, 32), ball((x, y, 3.7), 0.52, LIMEL, None, 12, 8)]
    return T(n, ps, floor=0.0)
@reg('LagoonGate')
def lagoon(n):  # over the promenade to the lagoons: limestone pillars, a tiled beam, lanterns; passage along X
    ps = []
    for s in (-1, 1):
        y = s*9.2; ps += [stones((-1.25, y-1.25, 0), (1.25, y-1.25, 0), 8.6, 2.5, 5, 12+s, LIMED, LIMEL, 1.7, 0.18, full=True), cube((3.1, 3.1, 0.5), (0, y, 8.8), (0, 0, 0), LIMEL, 0.16, 13)]+squared(0, y, 9.0, 12.6, 1.2, RED, 14, 0.18)
        ps += [brace((0, y-s*0.6, 9.6), (0, y-s*3.4, 12.2), 0.55, REDD, 0.4, 15)]+lantern((0, y-s*2.4, 11.9), 0.9, BLUED, 0.5)+small(*bush([((1.7, y, 0.7), (0.8, 1.3, 0.9)), ((-1.7, y-0.4, 0.6), (0.7, 1.1, 0.8))], 90, 0.55, seed=16+s))
    ps += [rail([(d, -11.0, 12.5), (d, 11.0, 12.5)], 0.6, 0.9, REDD, (0, 0, 1), 0.13, 8, 17, ends=True) for d in (-0.7, 0.7)]
    R, S = gable(2.9, 12.6, 15.8, -11.4, 11.4, (BLUE, BLUED, BLUEL), 1.5, 0.25, 0.3, 0.7, REDD, 18, 1.0, False, BLUED); ps += R
    for s in (-1, 1): ps += [put(fishmark(3.6, (0, 0, 0), 0, GOLD, right=s < 0), (s*1.12, 0, 11.4), 90*s)]
    return T(n, ps, floor=0.0)
# -- stairs between flower beds ----------------------------------------------------------------------------------------------------------------------
@reg('TownStairs')
def stairs(n):
    from floors import Mesh, jit
    M = Mesh(); r = rnd(134); RUN = ('#3FAFA6', '#F2E2BF', '#3FAFA6', '#23877F'); ST, SL = '#DCC8A0', '#EEDDB9'; ps = []
    for i in range(24):
        y0, y1 = -12.0+i, -11.0+i; zb, zt = i*0.5, (i+1)*0.5
        for xa, xb, c in ((-10.8, -6.4, ST), (-6.4, -2.2, ST), (-2.2, 2.2, RUN[i % 4]), (2.2, 6.4, ST), (6.4, 10.8, ST)):
            c = jit(c, r, 0.05); M.quad([(xa+0.03, y0, zb), (xb-0.03, y0, zb), (xb-0.03, y0, zt-0.08), (xa+0.03, y0, zt-0.08)], c*0.86, (0, -1, 0), 1.0); M.quad([(xa+0.03, y0, zt-0.08), (xb-0.03, y0, zt-0.08), (xb-0.03, y0+0.1, zt), (xa+0.03, y0+0.1, zt)], c*1.12, (0, -1, 1), 1.0); M.quad([(xa+0.03, y0+0.1, zt), (xb-0.03, y0+0.1, zt), (xb-0.03, y1, zt), (xa+0.03, y1, zt)], c, (0, 0, 1), 1.04)
        M.quad([(-10.8, y0+0.02, zb-0.02), (10.8, y0+0.02, zb-0.02), (10.8, y0+0.02, zt-0.05), (-10.8, y0+0.02, zt-0.05)], '#9C8763', (0, -1, 0), 0.8)
    for s in (-1, 1):
        for k in range(8): y0 = -12+k*3; ps.append(cube((1.3, 3.0, 2.1), (s*11.5, y0+1.5, 1.5*k+1.1), (0, 0, 0), hue(LIME, rnd(k), 0.05), 0.16, k))  # stepped wall beside the flight
        for k in range(4):
            y0 = -12.0+6*k; top = 3.0*(k+1); a, b = (12.1, 25.8) if s > 0 else (-25.8, -12.1); G = np.array([[(x, y, top+0.1+0.32*float(noise(np.array([[x*0.35, y*0.35, k]]), 5)[0])) for y in np.linspace(y0-0.55, y0+6.3, 5)] for x in np.linspace(a-0.5, b+0.5, 5 if tk.LOW else 9)])
            U = G.reshape(-1, 3); ps.append(Part(U, quads(G), np.clip(np.array([lerp(rgb(TURFD), rgb(TURFL), 0.55+0.4*float(noise(p[None]*0.6, 9)[0])) for p in U]), 0, 1), angle=60))
            ps += [stones((a, y0, 3.0*k-0.1), (b, y0, 3.0*k-0.1), 3.2, 0.9, 2, 40+k, LIMED, LIMEL, 2.5), stones((25.8, y0, 0), (25.8, y0+6, 0), top, 0.9, 2*(k+1), 50+k, LIMED, LIMEL, 2.6) if s > 0 else stones((-25.8, y0+6, 0), (-25.8, y0, 0), top, 0.9, 2*(k+1), 60+k, LIMED, LIMEL, 2.6)]
            q = rnd(70+k*2+(s > 0)); xs = q.uniform(a+1.4, b-1.4, 2); ps += [shrub((x, y0+4.4+q.uniform(-0.4, 0.4), top+0.1), q.uniform(1.0, 1.5), 80+k*3+i) for i, x in enumerate((a+2.2+q.uniform(-0.6, 1.4), b-2.4+q.uniform(-1.2, 0.6)))]
            cols = ((FLOWERS[0], '#FF6F91'), ('#FFD86B', '#FFF1E0'), (CORAL, FLOWERS[3]), ('#C9A7F0', '#FFF1E0'))[(k+(s > 0)) % 4]
            for c, m in ((q.uniform(a+2.5, b-2.5), 7), (q.uniform(a+2.5, b-2.5), 5)): ps += small(*[bloom((np.clip(c+q.normal(0, 1.1), a+0.8, b-0.8), y0+1.5+q.uniform(-0.6, 1.6), top+0.5+q.uniform(0, 0.4)), q.uniform(0.32, 0.46), cols[j % 2], (q.uniform(-0.3, 0.3), -0.7, 0.8)) for j in range(m)])
            ps += small(grass([(q.uniform(a+0.8, b-0.8), y0+q.uniform(0.8, 5.2), top+0.1) for _ in range(12)], 4, 0.6, TURFD, TURFL, 90+k, 0.07, 0.35))
    return T(n, M.part(), ps, floor=None, reach=4, rays=14)
@reg('TownCliff')
def cliff(n):  # the terrace's outer flank: +X looks out, x = -4.5 is the bank of the stream, foot z = 0
    S = seeds(-4.4, 6.6, -24, 23.5, 4.3, 311, 5.6); r = rnd(312); H = [15.6+0.7*math.sin(y/5) if x < 0.4 else r.uniform(9.0, 13.2) if x < 3.4 else r.uniform(3.0, 7.6) for x, y in S]; H = [None if x > 4.6 and r.rand() < 0.4 else h for h, (x, y) in zip(H, S)]
    k, cs = crags(S, H, [h is not None for h in H], 313, -1.0, 4, 0.7, 0.7, 0.05, (4.2, 8.4, 12.2), None, 5, tilt=0.1, jut=0.9, crack=0.4, wear=1.5, bound=(-4.6, 8.4, -23.6, 23.6)); g, lip = lawns(cs, H, [h is not None for h in H], 313, 0.9, 0.5, 1.5)
    return T(n, k, g, dress(lip, 314, 0.12, (0.8, 1.5), 22), ivy(lip, 315, 0.06, (2, 5)), floor=None, reach=7, dark=0.42)
# -- by the water -----------------------------------------------------------------------------------------------------------------------------------------
@reg('Hibiscus')
def hibiscus(n):  # tub with broad leaves and three open flowers; stands beside the first post of the pier
    ps = [lathe([(0.95, 0), (1.05, 0.15), (1.2, 1.25), (1.35, 1.3), (1.35, 1.6), (1.15, 1.6), (1.1, 1.3)], lambda p, *_: mix('#C9683F', '#E58B5B', sm(p[2]/1.6)), (0, 0, 0), (0, 0, 0), 14, cap=False, angle=30), cyl(1.1, 1.1, 0.1, '#5A4130', (0, 0, 1.3), (0, 0, 0), 12)]; r = rnd(8)
    for i in range(13):  # leaves: long, folded along the middle, bending under their own weight
        a = i*2.399+r.uniform(-0.2, 0.2); L = r.uniform(1.9, 3.3); up = r.uniform(0.55, 1.5); d = V(math.cos(a), math.sin(a), 0); W = np.cross(d, (0, 0, 1)); base = V(0, 0, 1.4)+d*0.2; P, C = [], []
        for u in np.linspace(0, 1, 6):
            m = base+d*L*u*0.8+V(0, 0, L*(up*u-0.95*u*u)); w = 0.52*math.sin(math.pi*min(1, u*0.94+0.05))**0.7; c = lerp(rgb('#2F7D3F'), rgb('#8FD35A'), sm(u*0.9+r.uniform(-0.1, 0.1)))
            P += [m-W*w+V(0, 0, 0.16*w), m, m+W*w+V(0, 0, 0.16*w)]; C += [c*0.92, c*1.12, c*0.92]
        F = [(k*3+j, k*3+j+1, k*3+j+4, k*3+j+3) for k in range(5) for j in range(2)]; q = Part(np.array(P), F+[f[::-1] for f in F], np.clip(np.array(C), 0, 1), angle=70); ps.append(q)
    for at, d in (((-0.9, -1.1, 3.1), (-0.5, -0.8, 0.4)), ((1.0, -0.9, 2.7), (0.6, -0.7, 0.5)), ((0.2, -0.3, 3.9), (0.1, -0.5, 0.9))):
        dd = norm(V(d)); s = norm(np.cross(dd, (0.2, 0.1, 1))); u = np.cross(s, dd); ps.append(loft([V(0, 0, 1.5), V(at)*0.6+V(0, 0, 0.9), V(at)], [0.07, 0.05], '#4F9A48', None, 5, 6))
        for k in range(5):
            a = TAU*k/5; e = s*math.cos(a)+u*math.sin(a); t = -s*math.sin(a)+u*math.cos(a); P, C = [], []
            for iv, v in enumerate(np.linspace(0, 1, 7)):  # broad ruffled petal: dark throat, light rim
                w = 0.08+0.46*math.sin(math.pi*min(1, v*0.86+0.02))**0.8; h = 0.34*math.sin(v*math.pi*0.62)-0.10*v*v
                for x in np.linspace(-1, 1, 7): P.append(V(at)+e*v*1.0*(1-0.10*x*x)+t*w*x+dd*(h+0.10*abs(x)**1.6*w*2+0.05*math.sin(x*6+k)*v*v)); C.append(lerp(lerp(rgb('#B3174F'), rgb('#FF5C93'), sm(v*3.2)), rgb('#FFC2D6'), sm((v-0.45)*1.7+0.25*abs(x)))*(1-0.08*(1-abs(x))**3))
            F = [(k2*7+j, k2*7+j+1, k2*7+j+8, k2*7+j+7) for k2 in range(6) for j in range(6)]; ps.append(Part(np.array(P), F+[f[::-1] for f in F], np.clip(np.array(C), 0, 1), angle=180))
        ps += [loft([V(at), V(at)+dd*0.85+V(0, 0, 0.1)], [0.07, 0.05], '#FFE08A', None, 5, 3)]+[ball(V(at)+dd*(0.55+0.1*j)+s*0.1*math.cos(j*2.1)+u*0.1*math.sin(j*2.1), 0.075, '#FFC93C', None, 5, 4) for j in range(4)]
    return T(n, ps, floor=0, reach=2.5, dark=0.2)
@reg('BedStones')
def bed_stones(n):  # the floor of the shallows beside the pier: rounded green-grey stones, weed, shells and a sea star; nothing reaches the surface
    r = rnd(17); ps = []; low = tk.LOW; top = lambda x, y: 0.2-13.5*(math.hypot(x, y)/17.0)**2.6+0.5*float(noise(np.array([[x*0.2, y*0.2, 0]]), 3)[0])
    G = np.array([[(q*math.cos(a), q*math.sin(a), top(q*math.cos(a), q*math.sin(a))) for a in np.linspace(0, TAU, 13 if low else 25)] for q in np.linspace(0.01, 17, 6 if low else 10)]); U = G.reshape(-1, 3)
    ps.append(Part(U, quads(G), np.clip(np.array([lerp(rgb('#7FC4AE'), rgb('#F1E6BE'), 0.5+0.5*float(noise(p[None]*0.35, 8)[0])+0.05*p[2]) for p in U]), 0, 1), angle=70))
    def spot(k): a, q = r.uniform(0, TAU), k*math.sqrt(r.rand()); return q*math.cos(a), q*math.sin(a)
    for i in range(9 if low else 17):
        x, y = spot(12.5); w = r.uniform(3.0, 6.4) if i < 7 else r.uniform(1.2, 2.6); h = w*r.uniform(0.42, 0.6); ps.append(boulder((w, w*r.uniform(0.7, 0.95), h), (x, y, top(x, y)+h*0.2), 30+i, '#7FA08C', '#C8DDBB', '#8FC06A' if i % 3 == 0 else None, 1 if low else 2))
    for i in range(0 if low else 16): x, y = spot(12.0); ps.append(grass([(x+r.uniform(-0.6, 0.6), y+r.uniform(-0.6, 0.6), top(x, y)-0.1) for _ in range(3)], 5, r.uniform(1.4, 2.3), '#2C7F5E', '#8FDB86', i, 0.12, 0.3))
    for x, y, c in ((-4, -5, '#FF7E5B'), (5, 2, '#FFB04C')): ps.append(put(relief([(math.cos(math.pi/2+TAU*i/10)*(1.1 if i % 2 == 0 else 0.45), math.sin(math.pi/2+TAU*i/10)*(1.1 if i % 2 == 0 else 0.45)) for i in range(10)], 0.25, (0, 0, 0), 0, c, 0.1), (x, y, top(x, y)+0.2), 0, -90))
    return T(n, ps, floor=None, reach=4, dark=0.4)
# -- falling water: one unit wide and high, the game stretches it -------------------------------------------------------------------------------------------
@reg('FallSheet')
def fall_sheet(n):  # a curtain of strands: deep folds, bright ridges, a lip that bends over the rock, a foot that opens towards the viewer
    from gear import M
    N, K = 41, 12; r = rnd(3); W = [(r.uniform(3, 6), r.uniform(0, 6)), (r.uniform(9, 13), r.uniform(0, 6)), (r.uniform(20, 27), r.uniform(0, 6))]; U, C = [], []
    for i in range(N):
        u = i/(N-1); f = 0.5*math.sin(u*TAU*W[0][0]/2+W[0][1])+0.32*math.sin(u*TAU*W[1][0]/2+W[1][1])+0.18*math.sin(u*TAU*W[2][0]/2+W[2][1]); edge = math.sin(math.pi*u)**0.35
        for j in range(K):
            t = j/(K-1); lip = -0.42*(1-math.exp(-t*9)); foot = -0.3*max(0, t-0.72)**2/0.078; z = 0.5-t-(0.02*math.sin(i*2.1) if j == K-1 else 0)
            U.append(((u-0.5)*(1+0.10*t+0.10*max(0, t-0.8)/0.2)+0.006*math.sin(t*9+i*1.7), lip+foot-0.17*f*(0.35+0.65*t), z))
            k = 0.5+0.5*f+0.18*math.sin(t*7+i*0.9); C.append(lerp(lerp(rgb('#8FD0E6'), rgb('#D6F2F9'), smv(np.array(k*1.7+0.15))), rgb('#FFFFFF'), float(np.clip((k-0.55)*1.9+0.75*max(0, t-0.72)/0.28+0.6*max(0, 0.07-t)/0.07, 0, 1)))*(0.86+0.14*edge))
    G = np.array(U).reshape(N, K, 3); F = quads(G); p = Part(np.array(U), F+[f[::-1] for f in F], np.clip(np.array(C), 0, 1), angle=180); p.fix = True; return M(n, p)
@reg('FallFoam')
def fall_foam(n):  # the boil at the foot: lobes that grow towards the middle, blue in their folds; one unit wide
    from gear import M
    r = rnd(12); ps = []
    for i in range(15):
        x = -0.5+(i+0.5)/15+r.uniform(-0.03, 0.03); k = 0.55+0.45*math.cos(math.pi*x); R = r.uniform(0.07, 0.115)*k*1.3; y = r.uniform(-0.16, 0.05)*k; z = r.uniform(-0.01, 0.05)*k
        ps.append(ball((x, y, z), (R*1.15, R, R*0.9), lambda q, R=R, z=z: mix('#A9DDEE', '#FFFFFF', sm((q[2]-z)/R*0.6+0.45)), None, 9, 5))
    return M(n, ps)
# -- clouds ------------------------------------------------------------------------------------------------------------------------------------------------
def lobes(P, s, seed):  # cauliflower: 1 on the crown of a small lobe, 0 in the crease between two; jittered cells of size s
    Q = P/s; I = np.floor(Q).astype(int); best = np.full(len(P), 9.0)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for c in (-1, 0, 1):
                J = I+(a, b, c); h = np.sin(J@np.array([[127.1, 269.5, 113.5], [311.7, 183.3, 271.9], [74.7, 246.1, 124.6]])+seed)*43758.5453; best = np.minimum(best, np.linalg.norm(J+0.15+0.7*(h-np.floor(h))-Q, axis=1))
    return 1-np.clip(best/0.95, 0, 1)**2
@reg('SkyClouds')
def clouds(n):  # tall cumulus over a flat base; the sky glows by itself, so light and folds are painted in
    import bpy
    r = rnd(23); ps = []; D = 860
    #        azimuth  elevation  width height  puffs  triangles
    for az, el, w, h, m, tris in ((-62, 9, 330, 170, 17, 2300), (-28, 4, 210, 90, 11, 1300), (3, 2.5, 150, 52, 8, 800), (31, 8, 380, 210, 20, 2700), (52, 3, 190, 70, 9, 900), (88, 7, 300, 140, 14, 1700), (128, 4, 260, 120, 13, 1300), (165, 9, 330, 165, 15, 2000), (-158, 4, 230, 90, 11, 1100), (-122, 8, 320, 160, 15, 1900), (-90, 3, 170, 60, 8, 700), (12, 24, 120, 30, 6, 500), (-45, 27, 150, 34, 7, 560), (105, 25, 140, 32, 6, 500), (-140, 26, 130, 32, 6, 500)):
        q = []
        for i in range(m): u = r.uniform(-1, 1)*(0.9 if i > 3 else 0.45); room = max(0.16, 1-abs(u)**1.5); R = (0.17+0.13*room)*h*r.uniform(0.85, 1.35)*(1.25 if h < 60 else 1); q.append((u*w/2*0.86, r.uniform(-0.25, 0.25)*h, r.uniform(0.0, 0.92)*h*room*0.86, R))
        q += [(u*w/2, 0, 0.05*h, h*(0.24 if abs(u) < 0.7 else 0.15)) for u in (-0.95, -0.62, -0.3, 0.05, 0.36, 0.68, 0.97)]
        me = bpy.data.metaballs.new('c'); me.resolution = max(1.6, w/75); me.threshold = 0.45
        for x, y, z, R in q: e = me.elements.new(); e.co = (x, y, z); e.radius = R*1.6; e.stiffness = 4
        o = bpy.data.objects.new('c', me); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); mm = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
        P = np.array([v.co for v in mm.vertices]); N = np.array([v.normal for v in mm.vertices]); s1, s2 = max(15, h*0.2), max(8, h*0.1); up = smv((P[:, 2]/h+0.02)*3.2); l1, l2 = lobes(P, s1, seed=az), lobes(P, s2, az+5)
        P = P+N*((l1*s1*0.85+l2*s2*0.4)*up)[:, None]; w0 = 0.05*h; P[:, 2] = w0*np.logaddexp(0, (P[:, 2]+0.02*h)/w0)-0.02*h; mm.vertices.foreach_set('co', P.ravel()); mm.update()
        b = bpy.data.objects.new('m', mm); bpy.context.scene.collection.objects.link(b); m1 = b.modifiers.new('s', 'SMOOTH'); m1.factor = 0.5; m1.iterations = 5; bpy.context.view_layer.update(); d0 = b.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        P0 = np.array([v.co for v in d0.vertices]); N0 = np.array([v.normal for v in d0.vertices]); L = np.clip(0.02+0.34*N0[:, 2]-0.24*N0[:, 0]-0.06*N0[:, 1]+0.42*np.clip(P0[:, 2]/h, 0, 1)+0.34*(0.62*l1+0.38*l2), 0, 1)
        from mathutils.kdtree import KDTree
        kd = KDTree(len(P0)); [kd.insert(q0, k0) for k0, q0 in enumerate(P0)]; kd.balance()
        d = b.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, (tris*1.27 if tris > 1000 else tris)/max(1, len(mm.polygons)*2)); bpy.context.view_layer.update(); em = b.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); em.calc_loop_triangles()
        P = np.array([v.co for v in em.vertices]); F = [tuple(t.vertices) for t in em.loop_triangles]; bpy.data.objects.remove(b); L = np.array([np.mean([L[k0] for _, k0, _ in kd.find_n(q0, 22)]) for q0 in P])
        c = lerp(lerp(rgb('#93AED0'), rgb('#C2D2E5'), smv(L*2.6)), rgb('#FBFCFE'), smv((L-0.36)*2.5))
        a, e = math.radians(az), math.radians(el); f = V(math.sin(a), -math.cos(a), 0); X = np.cross(f, (0, 0, 1)); W = f*math.cos(e)*D+V(0, 0, math.sin(e)*D)+P[:, :1]*X+P[:, 1:2]*f+P[:, 2:]*V(0, 0, 1); p = Part(W, F, np.clip(c, 0, 1), angle=180); ps.append(p)
    from gear import M
    return M(n, ps)

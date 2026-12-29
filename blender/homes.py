# Houses of the hill, the river mill and the fountain of V4.1. Built with the town kit (tk.py), so they stand in one family with the shops.
# Blender units = studs, front -Y, up +Z.
import math
import numpy as np
import tk, realm, view
from tk import *
from coast import LIME, LIMEL, LIMED, SAND, TURF, TURFD, TURFL, crags, lawns, dress, ivy, boulders, shrub, crownlet, seeds, done
from sculpt import fbm, noise, smv, lerp, nrm
ALL = {}
FAR = ('HomeA', 'HomeB', 'HomeC', 'HomeD', 'Land1', 'FishFountain')
TERRA, TERRAD, TERRAL = '#EE7B4B', '#C9552E', '#FFA46E'
SLATEB, SLATEBD, SLATEBL = '#4E8FB8', '#2F6388', '#86C3DD'
WHITE, WHITE2, BLUSH, BLUSH2 = '#FFF8EA', '#F0E2C6', '#FBE3CE', '#EDC8A8'
def reg(name):
    def d(f): ALL[name] = lambda: f(name); return f
    return d
def post(x, y, a, b, w=0.8, s=0, c=TIMBER): return rail([(x, y, a), (x, y, b)], w, w, c, (0, 1, 0), 0.12, None, s)
def walls(X0, X1, Y0, Y1, z0, z1, seed, c=WHITE, c2=WHITE2, skip=()):
    o = {'f': ((X0, Y0, z0), (X1-X0, 0, 0)), 'b': ((X1, Y1, z0), (X0-X1, 0, 0)), 'l': ((X0, Y1, z0), (0, Y0-Y1, 0)), 'r': ((X1, Y0, z0), (0, Y1-Y0, 0))}
    return [panel(p, u, (0, 0, z1-z0), c, c2, 2.0, seed=seed+i) for i, (k, (p, u)) in enumerate(o.items()) if k not in skip]
def plinth(X0, X1, Y0, Y1, h, seed, t=0.8, rows=1, skip=(), z=0.0):
    o = {'f': ((X0, Y0, z), (X1, Y0, z)), 'b': ((X1, Y1, z), (X0, Y1, z)), 'l': ((X0, Y1, z), (X0, Y0, z)), 'r': ((X1, Y0, z), (X1, Y1, z))}
    return [stones(a, b, h, t, rows, seed+i, LIMED, LIMEL, 2.3) for i, (k, (a, b)) in enumerate(o.items()) if k not in skip]
def belt(X0, X1, Y0, Y1, z, w=0.6, h=0.62, s=0, skip=(), c=TIMBER):  # beam running round the house
    o = {'f': ((X0-0.35, Y0-0.06, z), (X1+0.35, Y0-0.06, z)), 'b': ((X1+0.35, Y1+0.06, z), (X0-0.35, Y1+0.06, z)), 'l': ((X0-0.06, Y1+0.3, z), (X0-0.06, Y0-0.3, z)), 'r': ((X1+0.06, Y0-0.3, z), (X1+0.06, Y1+0.3, z))}
    return [rail([a, b], w, h, c, (0, 0, 1), 0.11, 4, s+i) for i, (k, (a, b)) in enumerate(o.items()) if k not in skip]
def tympan(S, y, u, d, zc, seed, c=WHITE, c2=WHITE2):
    side = [S(1, u, w)-V(0, 0, 0.4) for w in np.linspace(0.1, 1, 6)]; return fan((0, y, zc), [V(-p[0], y, p[2]) for p in side]+[V(p[0], y, p[2]) for p in side[::-1][1:]], (0, d, 0), c, c2, 2.0, seed=seed)
def roof(x, z0, z1, y0, y1, walls_, c, seed, size=1.9, hook=1.1, wc=(WHITE, WHITE2), trim=TIMBERD, flare=0.3, sag=0.35, lift=0.55):  # tiles, boards and both gable walls; walls_ = the two y of the gable walls
    R, S = gable(x, z0, z1, y0, y1, c, size, flare, sag, lift, trim, seed, hook, not tk.LOW, c[1]); L = y1-y0; return R+[tympan(S, w, (w-y0)/L, d, z0+(z1-z0)*0.4, seed+3+i, *wc) for i, (w, d) in enumerate(zip(walls_, (-1, 1))) if w is not None], S
def chimney(at, h, w=1.7, seed=0, pots=2): x, y, z = at; return [stones((x-w/2, y-w/2, z), (x+w/2, y-w/2, z), h, w, max(2, int(h/1.1)), seed, LIMED, LIMEL, 1.4, 0.16, full=True) if not tk.LOW else cube((w, w, h), (x, y, z+h/2), (0, 0, 0), LIME, 0.1, seed), cube((w+0.5, w+0.5, 0.42), (x, y, z+h+0.16), (0, 0, 0.03), LIMEL, 0.12, seed+1)]+small(*[lathe([(0.32, 0), (0.36, 0.2), (0.28, 0.9), (0.36, 1.0), (0.2, 1.0)], TERRAD, (x+(i-(pots-1)/2)*0.8, y, z+h+0.36), (0, 0, 0), 8) for i in range(pots)])
def balcony(x0, x1, y, z, d, seed=0, c=WOODL, posts=None):  # floor on brackets, turned railing
    n = max(2, int((x1-x0)/1.5)); ps = planks((x0, y-d, z), (x1-x0, 0, 0), (0, d, 0), 2, 0.28, c, 0.05, seed, 0.0, 0.08)+[rail([(x0-0.2, y-d, z-0.18), (x1+0.2, y-d, z-0.18)], 0.42, 0.46, TIMBER, (0, 0, 1), 0.08, 4, seed+1, ends=True)]
    ps += [brace((x, y, z-2.3), (x, y-d+0.2, z-0.25), 0.46, TIMBER, 0.28, seed+2) for x in np.linspace(x0+0.5, x1-0.5, posts or max(2, int((x1-x0)/4.2)))]
    ps += [post(x, y-d+0.05, z+0.1, z+2.2, 0.38, 5+i) for i, x in enumerate((x0, (x0+x1)/2, x1))]+[rail([(x0-0.25, y-d+0.05, z+2.1), (x1+0.25, y-d+0.05, z+2.1)], 0.42, 0.3, WOODL, (0, 0, 1), 0.08, 4, seed+4, ends=True)]+[rail([(s, y, z+2.1), (s, y-d, z+2.1)], 0.36, 0.28, WOODL, (0, 0, 1), 0.07, 2, seed+5) for s in (x0, x1)]
    return ps+small(*[slat((x, y-d+0.05, z+0.2), (x, y-d+0.05, z+2.0), 0.26, 0.14, (0, -1, 0), CREAM if i % 2 else WOODL, 0.04, 2, seed+i) for i, x in enumerate(np.linspace(x0, x1, n*2+1)[1:-1])])
@reg('HomeA')
def home_a(n):  # broad cottage: shop-sized door, flowered balcony under a deep gable
    X, Y0, Y1 = 6.4, -5.2, 5.4; ps = plinth(-X, X, Y0, Y1, 1.2, 1)+walls(-X, X, Y0, Y1, 1.0, 6.7, 2)+walls(-X, X, Y0, Y1, 6.9, 11.2, 8)+belt(-X, X, Y0, Y1, 6.75, 0.66, 0.7, 1)+[post(sx*X, y, 0.9, 11.2, 0.86, i) for i, (sx, y) in enumerate(((-1, Y0), (1, Y0), (-1, Y1), (1, Y1)))]
    ps += door(2.4, 4.4, (-3.0, Y0-0.05, 0), 0, TEAL, TIMBERD, 0.6, 3)+window(3.0, 2.5, (2.5, Y0-0.05, 2.4), 0, TIMBERD, True, (1, 1), True, CORAL, 0.3, FLOWERS, 5)
    ps += balcony(-5.9, 5.9, Y0, 7.0, 2.3, 6)+door(2.0, 3.0, (0, Y0-0.05, 7.1), 0, CORAL, TIMBERD, 0.5, 7)[:-1]+[w for s in (-1, 1) for w in window(1.9, 2.2, (s*3.9, Y0-0.05, 8.0), 0, TIMBERD, True, (1, 1), True, None, 0.25, None, 9+s)]+small(*[q for x in (-3.4, 3.4) for q in put(flowerbox(3.4, FLOWERS, 11), (x, Y0-2.45, 7.9))])
    for s in (-1, 1): ps += put(window(2.2, 2.4, shut=TEAL, seed=12+s), (s*(X+0.03), 0.2, 2.6), 90*s)+put(window(2.0, 2.0, seed=14+s), (s*(X+0.03), 0.2, 8.2), 90*s)+[post(s*(X+0.02), 2.8, 1.0, 11.1, 0.6, 20), post(s*(X+0.02), -2.4, 1.0, 11.1, 0.6, 21)]
    R, S = roof(8.0, 10.6, 17.6, Y0-2.7, Y1+1.3, (Y0, Y1), (TERRA, TERRAD, TERRAL), 3); ps += R+porthole(1.05, (0, Y0-0.05, 13.8), 0, GOLD, True, 4)+[rail([(-5.4, Y0-0.1, 11.4), (5.4, Y0-0.1, 11.4)], 0.55, 0.6, TIMBER, (0, 0, 1), 0.1, 4, 30)]+chimney((3.6, 2.6, 12.0), 5.6, 1.7, 5)
    ps += lantern((-5.0, Y0-0.7, 5.9), 0.8, CORALD, 0.4)+small(*bush([((5.4, Y0-0.9, 0.6), (1.1, 0.8, 0.8)), ((-6.9, 3.6, 0.9), (0.9, 1.4, 1.1))], 110, 0.55, seed=6), *bush([((X+0.5, 4.2, 3.0), (0.5, 0.9, 2.6)), ((X+0.4, 4.6, 6.4), (0.4, 0.7, 1.8))], 110, 0.5, seed=7), *barrel((-6.6, Y0-0.6, 0), 1.9, 0.75, WOOD, 4))
    return T(n, ps, floor=0)
@reg('HomeB')
def home_b(n):  # L-shaped house: long roof, a gabled wing to the front, a porch in the corner
    X, Y0, Y1 = 8.4, -3.2, 5.0; W0, W1, WY = -7.4, -0.8, -8.0; C = (TERRAL, TERRA, '#FFC08A')
    ps = plinth(-X, X, Y0, Y1, 1.2, 1)+plinth(W0, W1, WY, Y0, 1.2, 7, skip=('b',))+walls(-X, X, Y0, Y1, 1.0, 7.6, 2, BLUSH, BLUSH2)+walls(W0, W1, WY, Y0, 1.0, 7.6, 12, BLUSH, BLUSH2, ('b',))+[post(x, y, 0.9, 7.8, 0.84, i) for i, (x, y) in enumerate(((-X, Y0), (X, Y0), (-X, Y1), (X, Y1), (W0, WY), (W1, WY), (W1, Y0)))]
    R, S = roof(5.7, 7.2, 13.0, -X-1.3, X+1.3, (-X, X), C, 4, wc=(BLUSH, BLUSH2)); ps += put(R, (0, (Y0+Y1)/2, 0), 90); R, S = roof(4.6, 7.2, 12.0, WY-1.6, -0.6, (WY, None), C, 9, wc=(BLUSH, BLUSH2)); ps += put(R, ((W0+W1)/2, 0, 0))
    ps += window(3.0, 2.6, (-4.1, WY-0.05, 2.6), 0, TIMBERD, True, (1, 1), True, NAVY, 0.3, FLOWERS, 5)+porthole(0.85, (-4.1, WY-0.05, 9.3), 0, GOLD, True, 6)+door(2.4, 4.4, (1.8, Y0-0.05, 0), 0, NAVY, TIMBERD, 0.6, 3)+window(2.6, 2.4, (5.7, Y0-0.05, 2.7), 0, TIMBERD, True, (1, 1), True, NAVY, 0.25, FLOWERS, 8)
    ps += planks((-0.7, Y0-2.6, 5.9), (5.2, 0, 0), (0, 2.7, 1.0), 3, 0.24, WOODL, 0.05, 10, 0.1)+[post(4.2, Y0-2.3, 0, 5.9, 0.5, 40), rail([(-0.7, Y0-2.45, 5.75), (4.7, Y0-2.45, 5.75)], 0.42, 0.44, TIMBER, (0, 0, 1), 0.08, 3, 41, ends=True)]
    for s in (-1, 1): ps += put(window(2.3, 2.3, shut=NAVY, seed=12+s), (s*(X+0.03), 0.9, 2.7), 90*s)+put(porthole(0.8, (0, 0, 0), 0, GOLD, True, 14+s), (s*(X+0.03), 0.9, 9.6), 90*s)
    ps += put(window(1.9, 2.2, seed=16), (W0-0.03, -5.6, 2.8), -90)+chimney((5.4, 2.2, 10.4), 5.0, 1.7, 5)+lantern((3.0, Y0-2.2, 5.6), 0.75, GOLDD, 0.4)
    ps += small(*bush([((7.4, Y0-0.8, 0.6), (1.2, 0.8, 0.8)), ((-7.9, WY+0.4, 0.8), (0.8, 1.0, 1.0)), ((-0.4, WY+1.0, 0.7), (0.7, 1.0, 0.9))], 150, 0.55, seed=6), *crate((1.6, 1.4, 1.2), (4.6, Y0-1.2, 0), 14, WOODL, 5, 2))
    return T(n, ps, floor=0)
@reg('HomeC')
def home_c(n):  # tall and narrow, slate-blue roof, a bay window over the door and a dormer
    X, Y0, Y1 = 5.0, -4.4, 4.6; C = (SLATEB, SLATEBD, SLATEBL); ps = plinth(-X, X, Y0, Y1, 1.4, 1)+walls(-X, X, Y0, Y1, 1.2, 6.2, 2, '#E4D9C4', '#C9BBA2')+walls(-X, X, Y0, Y1, 6.4, 15.6, 8)+belt(-X, X, Y0, Y1, 6.3, 0.62, 0.66, 1)+belt(-X, X, Y0, Y1, 11.2, 0.5, 0.5, 5)+[post(sx*X, y, 1.0, 15.8, 0.8, i) for i, (sx, y) in enumerate(((-1, Y0), (1, Y0), (-1, Y1), (1, Y1)))]
    R, S = roof(6.2, 15.2, 21.8, -X-1.1, X+1.1, (-X, X), C, 4); ps += put(R, (0, (Y0+Y1)/2, 0), 90)
    ps += door(2.3, 4.2, (-2.4, Y0-0.05, 0), 0, CORAL, TIMBERD, 0.6, 3)+window(2.2, 2.2, (2.4, Y0-0.05, 2.4), 0, TIMBERD, True, (1, 1), True, SLATEBD, 0.25, FLOWERS, 5)
    bx, by, z = 2.5, Y0-1.5, 7.2; ps += walls(-bx, bx, by, Y0, z, z+3.9, 20, skip=('b',))+[brace((s*2.0, Y0, z-1.9), (s*2.0, by+0.1, z-0.1), 0.42, TIMBER, 0.25, 8) for s in (-1, 1)]+belt(-bx, bx, by, Y0, z+0.05, 0.42, 0.46, 9, ('b',))+belt(-bx, bx, by, Y0, z+3.9, 0.42, 0.46, 13, ('b',))+[w for s in (-1, 1) for w in window(1.7, 2.3, (s*1.1, by-0.04, z+0.9), 0, TIMBERD, True, (1, 1), False, None, 0.2, None, 15+s)]
    ps += [scales(lambda u, w: V(-bx-0.5+(2*bx+1)*u, by-0.6+2.2*w, z+4.0+1.3*w), 6, 2.6, 1.4, C, 17)]+[w for s in (-1, 1) for w in window(1.7, 2.1, (s*3.1, Y0-0.05, 12.2), 0, TIMBERD, True, (1, 1), True, SLATEBD, 0.2, None, 18+s)]
    D, Sd = roof(2.3, 17.6, 20.8, Y0-0.7, 0.2, (Y0+0.1, None), C, 21, 1.5, 0.7); ps += D+walls(-1.7, 1.7, Y0+0.1, 0.2, 15.9, 18.0, 24, skip=('b',))+window(1.6, 1.5, (0, Y0+0.05, 16.3), 0, TIMBERD, True, (1, 1), False, None, 0.3, None, 25)
    for s in (-1, 1): ps += put(window(1.9, 2.1, shut=SLATEBD, seed=30+s), (s*(X+0.03), 0.2, 7.9), 90*s)+put(window(1.7, 1.9, seed=32+s), (s*(X+0.03), 0.2, 12.4), 90*s)
    ps += chimney((-3.4, 2.4, 16.6), 5.4, 1.5, 5, 1)+lantern((-4.4, Y0-0.6, 5.6), 0.75, SLATEBD, 0.4)+small(*bush([((4.4, Y0-0.8, 0.6), (1.0, 0.8, 0.8))], 60, 0.55, seed=6), *bush([((-X-0.4, 3.4, 2.6), (0.5, 1.0, 2.4)), ((-X-0.4, 3.0, 6.4), (0.4, 0.8, 2.0))], 110, 0.5, seed=7))
    return T(n, ps, floor=0)
# -- the river mill: Land1 stands on the bank, x = 0 is the water's edge, the wheel turns on its river side ---------------------------------
WHEEL = (6.2, 0.0, 7.4); WR = 8.0  # middle and radius of the wheel; the same numbers move it in client/RiverWorld
@reg('Land1')
def mill(n):
    G0 = 4.4; X0, X1, Y0, Y1 = -11.2, 1.8, -6.2, 6.2; S_ = seeds(-22, 13, -23, 22, 5.0, 201, 9); H, G = [], []; r = rnd(202)
    for x, y in S_:
        d = max(abs(x+6)/11.5, abs(y)/12.5)+0.05*math.sin(y*0.6+x); wh = 2.6 < x < 9.6 and abs(y) < 9.4
        h = 16.0 if y > 13.2 and -8 < x < 4.5 else G0 if d < 1 and not wh else None if wh else r.uniform(1.2, 3.4) if d < 1.35 and r.rand() < 0.62 else None; H.append(h); G.append(h in (G0, 16.0))
    k, cs = crags(S_, H, G, 203, -5, 4.5, 0.8, 0.8, 0.06, (2.6, 7, 11.4), 0.0, 6, jut=1.0, crack=0.5, tilt=0.12, wear=1.5); g, lip = lawns(cs, H, G, 203, 1.0, 0.6, 1.5)
    ps = plinth(X0, X1, Y0, Y1, 5.6, 1, 1.0, 5, z=G0-0.6)+walls(X0+0.25, X1-0.25, Y0+0.25, Y1-0.25, G0+4.6, G0+10.8, 4)+belt(X0+0.2, X1-0.2, Y0+0.2, Y1-0.2, G0+5.2, 0.8, 0.8, 1)+belt(X0+0.2, X1-0.2, Y0+0.2, Y1-0.2, G0+10.6, 0.7, 0.7, 5)+[post(x, y, G0+5, G0+10.9, 0.86, i) for i, (x, y) in enumerate((a, b) for a in (X0+0.2, X1-0.2) for b in (Y0+0.2, Y1-0.2))]
    for s, y in ((-1, Y0+0.2), (1, Y1-0.2)): ps += [post(x, y, G0+5, G0+10.8, 0.6, 9) for x in (-7.0, -2.6)]+[rail([(X0+0.9, y, G0+5.8), (-7.4, y, G0+10.2)], 0.42, 0.48, TIMBER, (0, 0, 1), 0.08, 3, 12), rail([(X1-0.9, y, G0+5.8), (-2.2, y, G0+10.2)], 0.42, 0.48, TIMBER, (0, 0, 1), 0.08, 3, 13)]+put(window(2.6, 2.5, shut=CORAL, box=FLOWERS, seed=14+s), (-4.8, y+0.05*s, G0+6.6), 0 if s < 0 else 180)+put(window(1.9, 2.2, arch=0.3, seed=17+s), (-1.6, Y0-0.6 if s < 0 else Y1+0.6, G0+1.6), 0 if s < 0 else 180)
    for s, y in ((-1, Y0-0.6), (1, Y1+0.6)): ps += put(door(2.6, 4.2, (0, 0, 0), 0, CORAL, TIMBERD, 0.6, 3), (-7.6, y, G0-0.5), 0 if s < 0 else 180)
    R, S = roof(7.9, G0+10.4, G0+18.0, X0-1.2-(X0+X1)/2, X1+1.4-(X0+X1)/2, (X0+0.25-(X0+X1)/2, X1-0.25-(X0+X1)/2), (TERRA, TERRAD, TERRAL), 3, 2.0, 1.3); ps += put(R, ((X0+X1)/2, 0, 0), 90)
    ps += put(porthole(1.3, (0, 0, 0), 0, GOLD, True, 4), (X1-0.15, 0, G0+13.6), 90)+put(window(2.0, 2.2, seed=20), (X0+0.2, 0, G0+6.6), -90)+chimney((-8.4, 2.6, G0+12.6), 6.4, 1.8, 5)
    # axle, its bearing on two posts in the water, the flume on trestles and the water it brings
    wx, wy, wz = WHEEL; ps += [cyl(0.55, 0.55, 9.6, TIMBERD, (wx-1.6, wy, wz), (0, math.pi/2, 0), 9)]+[rail([(wx+3.4, s*2.4, -4), (wx+3.3, s*1.5, 2), (wx+3.2, s*0.5, wz+0.9)], 0.8, 0.8, TIMBER, (1, 0, 0), 0.12, 6, 30) for s in (-1, 1)]+[cube((1.2, 2.6, 0.8), (wx+3.2, 0, wz-0.7), (0, 0, 0), TIMBERD, 0.12, 31)]
    fz = wz+WR+0.9; a, b = V(wx, 15.4, fz+0.7), V(wx, 1.0, fz); ps += planks((wx-1.3, 15.4, fz+0.35), (0, -14.4, -0.7), (2.6, 0, 0), 3, 0.3, WOOD, 0.04, 33, 0.0)+[slat((wx+s*1.35, 15.4, fz+1.1), (wx+s*1.35, 1.0, fz+0.4), 1.5, 0.26, (s, 0, 0), WOODL, 0.06, 5, 34+s, back=True) for s in (-1, 1)]+[slat((wx, 15.2, fz+1.25), (wx, 1.05, fz+0.55), 2.3, 0.1, (0, 0, 1), '#A9E6F2', 0, 6, 36)]
    for y in (12.4, 8.9): ps += [rail([(wx+s*2.0, y, -4), (wx+s*1.35, y, fz+0.2)], 0.6, 0.6, TIMBER, (0, 1, 0), 0.1, 5, 40) for s in (-1, 1)]+[rail([(wx-2.1, y, fz-0.4), (wx+2.1, y, fz-0.4)], 0.5, 0.6, TIMBER, (0, 0, 1), 0.09, 2, 41, ends=True), rail([(wx-1.9, y, 3.0), (wx+1.6, y, fz-1.4)], 0.4, 0.4, TIMBER, (0, 1, 0), 0.07, 3, 42)]
    tr = crownlet((-15.5, -7, G0), 9, 6.6, 205, n=170)+crownlet((-15, 9, G0), 7, 5.6, 206, (TURFD, TURFL), 'leaf', 150, trunk='#7A5A44')+crownlet((-3, 16.5, 16), 5.6, 4.6, 207, n=120)
    return done(n, k, g, ps, dress(lip, 208, 0.1, (0.9, 1.6), 24), tr, boulders([(11, -8, 0, 2.6), (12, 6, 0, 3.2), (3, -14, 0, 3.4), (-6, -16, 0.2, 3)], 209), floor=None, reach=7, view=[((-2, 0, 11), 21, 38, 10), ((-2, 0, 11), 21, 140, 10)])
@reg('Land1.spin')
def wheel(n):  # round its own middle, axis along Y: two rims, eight arms, sixteen buckets
    Q = (math.pi/2, 0, 0); ps = []; R = WR
    for y in (-1.35, 1.35):
        for i in range(16): a0, a1 = TAU*i/16, TAU*(i+1)/16; ps.append(rail([(math.cos(a)*(R-0.7), y, math.sin(a)*(R-0.7)) for a in np.linspace(a0+0.01, a1-0.01, 3)], 0.4, 1.0, hue(WOODL if i % 2 else WOOD, rnd(i), 0.05), (0, 1, 0), 0.08, 3, i))
        for i in range(8): a = TAU*(i+0.5)/8; d = V(math.cos(a), 0, math.sin(a)); ps.append(rail([d*0.9+V(0, y, 0), d*(R-1.1)+V(0, y, 0)], 0.44, 0.6, WOOD, (0, 1, 0), 0.08, 3, i+20))
    for i in range(16):
        a = TAU*i/16; d = V(math.cos(a), 0, math.sin(a)); t = V(-math.sin(a), 0, math.cos(a)); ps += [slat(d*(R-1.2)+V(0, -1.3, 0), d*(R-1.2)+V(0, 1.3, 0), 2.6, 0.2, t*0.35+d, WOODL, 0.05, 2, i, back=True), slat(d*(R-0.35)+t*0.7+V(0, -1.3, 0), d*(R-0.35)+t*0.7+V(0, 1.3, 0), 1.7, 0.2, t+d*0.35, WOOD, 0.05, 2, i+40, back=True)]
    ps += [cyl(1.15, 1.15, 3.6, TIMBERD, (0, 0, 0), Q, 12, 0.15)]+[torus(1.2, 0.16, GOLDD, (0, s*1.75, 0), Q, 16, 5) for s in (-1, 1)]
    return T(n, ps, floor=None, reach=3)
# -- the fountain on the square: a golden fish leaps through the ring every cast is aimed at ----------------------------------------------------
RG = np.array([[-1, 0, 0], [0, 0, 1], [0, 1, 0]], float)  # game axes -> Blender axes
def gilded(src, L, at, yaw, pitch, roll=0.0, bend=0.0):  # a finished fish of the game cast in gold
    r = view.read(src); P = r.v@RG.T; N = r.n@RG.T; P = P-(P.max(0)+P.min(0))/2; k = L/np.ptp(P[:, 1]); P = P*k; u = P[:, 1]/L; ang = bend*u; y, z = P[:, 1].copy(), P[:, 2].copy()
    if bend: R_ = L/bend; P[:, 1] = np.sin(ang)*(R_-z); P[:, 2] = R_-np.cos(ang)*(R_-z); n1, n2 = N[:, 1].copy(), N[:, 2].copy(); N[:, 1] = n1*np.cos(ang)-n2*np.sin(ang); N[:, 2] = n1*np.sin(ang)+n2*np.cos(ang)
    from mathutils import Euler
    M = np.array(Euler((pitch, roll, math.radians(yaw)), 'XYZ').to_matrix()); P = P@M.T+V(at); N = N@M.T; l = r.c@V(.3, .55, .15) if r.uv is None else __import__('statue').skin(r)@V(.3, .55, .15); q = np.clip((l-np.percentile(l, 4))/(np.percentile(l, 96)-np.percentile(l, 4)+1e-6), 0, 1)
    c = lerp(lerp(rgb('#A8691C'), rgb('#F2B93C'), smv(q*1.6)), rgb('#FFE9A6'), smv((q-0.55)*2.2)); c = c*(0.8+0.3*np.clip(N[:, 2]*0.7+0.3, 0, 1))[:, None]; p = Part(P, [tuple(int(i) for i in f) for f in r.f], np.clip(c, 0, 1), angle=180); p.N = N; p.soft = True; return p
@reg('FishFountain')
def fountain(n):
    m = 40 if not tk.LOW else 18; cr = lambda p, *_: mix(LIMEL, LIME, 0.5+0.5*float(noise(np.array([p])*0.7, 3)[0])); ps = [lathe([(11.4, 0), (11.4, 0.55), (10.9, 0.7), (10.8, 1.25), (11.25, 1.45), (11.2, 1.8), (10.1, 1.8), (9.95, 1.5), (9.95, 0.2)], cr, (0, 0, 0), (0, 0, 0), m, cap=False, angle=30), lathe([(10.0, 0.24), (0.0, 0.2)], '#5FC8CC', (0, 0, 0), (0, 0, 0), m, cap=False)]
    for i in range(12): a = TAU*(i+0.5)/12; ps += put(fishmark(1.5, (0, 0, 0), 0, GOLD, eye=False, right=i % 2 == 0, t=0.16) if not tk.LOW else [cube((1.3, 0.2, 0.6), (0, -0.05, 0), (0, 0, 0), GOLD, 0.05, i)], (math.sin(a)*10.86, -math.cos(a)*10.86, 0.98), math.degrees(a))
    S_ = seeds(-3.8, 3.8, -3.8, 3.8, 1.7, 221, 3.0); H = [None if math.hypot(x, y) > 3.7 else 3.3 if math.hypot(x, y) < 1.4 else 2.5 if math.hypot(x, y) < 2.6 else 1.75 for x, y in S_]; k, cs = crags(S_, H, None, 222, 0.0, 2, 0.25, 0.3, 0.06, (), 1.0, 3, jut=0.25, tilt=0.12, wear=1.0); ps += k
    z = 6.6; ps += [torus(2.75, 0.3, lambda p, *_: mix(GOLDD, '#FFE08A', sm(0.5+0.18*(p[2]-z)+0.2*math.sin(p[0]*2))), (0, 0, z), (math.pi/2, 0, 0), 36 if not tk.LOW else 16, 10 if not tk.LOW else 6), cube((1.5, 1.1, 0.9), (0, 0, 3.5), (0, 0, 0), GOLDD, 0.15, 3)]+relief([(math.cos(math.pi/2+TAU*i/10)*(0.95 if i % 2 == 0 else 0.42), math.sin(math.pi/2+TAU*i/10)*(0.95 if i % 2 == 0 else 0.42)) for i in range(10)], 0.25, (0, -0.35, z+2.95), 0, GOLD, 0.1)+relief([(math.cos(math.pi/2+TAU*i/10)*(0.95 if i % 2 == 0 else 0.42), math.sin(math.pi/2+TAU*i/10)*(0.95 if i % 2 == 0 else 0.42)) for i in range(10)], 0.25, (0, 0.35, z+2.95), 180, GOLD, 0.1)
    ps.append(gilded('ffa4_d06.lod1', 7.6, (0, 0.0, z+0.35), 52, -0.35, 0, 1.0))
    return T(n, ps, floor=0, reach=4, dark=0.35)

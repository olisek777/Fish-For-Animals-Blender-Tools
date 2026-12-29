# Houses of the harbour town. Every piece faces -Y, stands on z = 0 and keeps the counter, solids and sign plane given in the game source
# (Roblox local (a, b, c) = Blender (-a, c, b)). Built from the town kit in tk.py.
import tk
from tk import *
FAR = ('HouseRod', 'HouseMarket', 'HouseForge', 'HouseBait', 'TowerAtlas')
def reelwheel(at, R=1.25, w=0.95, c=CORAL, rim=GOLD, yaw=0.0):  # big fishing reel, axle along x
    ps = [lathe([(R*0.62, -w*0.32), (R*0.62, w*0.32)], '#F1E3C6', seg=18), lathe([(R*0.3, -w*0.62), (R, -w*0.55), (R, -w*0.36), (R*0.5, -w*0.3)], rim, seg=22), lathe([(R*0.5, w*0.3), (R, w*0.36), (R, w*0.55), (R*0.3, w*0.62)], rim, seg=22), lathe([(0.05, -w*0.72), (R*0.34, -w*0.68), (R*0.38, -w*0.58)], c, seg=14), lathe([(R*0.38, w*0.58), (R*0.34, w*0.68), (0.05, w*0.72)], c, seg=14)]
    for i in range(5): a = TAU*i/5; ps.append(cyl(R*0.13, R*0.13, w*1.3, c, (math.cos(a)*R*0.68, math.sin(a)*R*0.68, -w*0.65), seg=8))
    for p in ps: p.xf((0, math.pi/2, 0))
    ps += [rail([(w*0.7, 0, 0), (w*0.95, 0, 0), (w*1.0, 0, R*0.85)], 0.2, 0.26, IRON, (0, 1, 0), 0.05, 5), cyl(0.2, 0.24, 0.6, WOODL, (w*1.0, 0, R*0.85), (0, math.pi/2, 0), 8, 0.05)]
    return put(ps, at, yaw)
def bigrod(P, r0, r1, bands, n=22, seg=8, grip=0.16):  # blank with painted bands, cork at the butt
    def C(p, u, a):
        if u < grip: return mix('#D9A978', '#B98253', 0.5+0.5*math.sin(u*n*9))
        for (b, w, c) in bands:
            if abs(u-b) < w: return rgb(c)
        return mix(NAVYD, NAVYL, 0.5+0.4*math.sin(a))
    k = 12; R = [(r0*1.35 if i/k < grip else r0+(r1-r0)*(i/k)**0.8) for i in range(k+1)]; Q = catmull(P, k+1); return loft([q for q in Q], R, C, None, 6 if tk.LOW else seg, 12 if tk.LOW else n)
@reg('HouseRod')
def rodshop(n):  # tall coral house with a jettied upper floor; a giant trident is planted in its roof (TownPlan)
    ps = []; z1, zt = 8.1, 14.0; X, Yb, Yg, Yu = 8.7, 7.2, -4.9, -8.3
    # ground floor: stone foot, plaster, timber frame, open shop front
    ps += [stones((-X, Yb, 0), (-X, Yg, 0), 1.35, 0.95, 1, 1), stones((X, Yg, 0), (X, Yb, 0), 1.35, 0.95, 1, 2), stones((X, Yb, 0), (-X, Yb, 0), 1.35, 0.95, 1, 3), stones((-X, Yg, 0), (-8.0, Yg, 0), 1.35, 0.95, 1, 4), stones((6.7, Yg, 0), (X, Yg, 0), 1.35, 0.95, 1, 5)]
    ps += [panel((-X, Yb, 1.2), (0, Yg-Yb, 0), (0, 0, z1-1.2), seed=1), panel((X, Yg, 1.2), (0, Yb-Yg, 0), (0, 0, z1-1.2), seed=2), panel((X, Yb, 1.2), (-2*X, 0, 0), (0, 0, z1-1.2), seed=3), panel((-X, Yg, 1.2), (X-4.6, 0, 0), (0, 0, z1-1.2), seed=4), panel((6.6, Yg, 1.2), (X-6.6, 0, 0), (0, 0, z1-1.2), seed=5)]
    post = lambda x, y, a, b, w=0.85, s=0: rail([(x, y, a), (x, y, b)], w, w, TIMBER, (0, 1, 0), 0.13, None, s)
    ps += [post(sx*X, y, 0.9, z1, 0.95, i) for i, (sx, y) in enumerate(((-1, Yg), (1, Yg), (-1, Yb), (1, Yb)))]+[post(-4.6, Yg, 0, z1, 0.8, 5), post(6.6, Yg, 0, z1, 0.8, 6)]
    for s in (-1, 1):
        ps += [post(s*(X+0.02), 1.2, 1.1, z1, 0.7, 8), rail([(s*(X+0.05), Yg+0.3, 4.6), (s*(X+0.05), Yb-0.3, 4.6)], 0.5, 0.55, TIMBER, (0, 0, 1), 0.09, 4, 9), rail([(s*(X+0.03), Yb-0.4, 4.4), (s*(X+0.03), 1.5, 1.6)], 0.46, 0.5, TIMBER, (0, 0, 1), 0.08, 3, 11)]
        ps += put(window(2.7, 2.7, (0, 0, 0), 0, TIMBERD, True, (1, 1), True, None, 0.0, None, 5+s), (s*(X+0.05), -1.9, 4.95), 90*s)
    ps += door(2.5, 5.2, (-6.6, Yg-0.05, 0), 0, NAVY, TIMBERD, 0.7, 3)
    # the shop inside: warm boards, a rack for the rods, shelves
    ps += planks((6.6, -1.4, 0), (0, 0, z1-0.4), (-11.2, 0, 0), 9, 0.25, '#C08A58', 0.06, 3, 0.0, 0.1)+planks((-4.55, -1.4, 0), (0, 0, z1-0.4), (0, -3.5, 0), 3, 0.2, '#B07C4E', 0.06, 4, 0.0)+planks((6.55, Yg, 0), (0, 0, z1-0.4), (0, 3.5, 0), 3, 0.2, '#B07C4E', 0.06, 5, 0.0)
    ps += planks((-4.6, -6.3, 0.05), (11.2, 0, 0), (0, 4.9, 0), 4, 0.22, WOODD, 0.05, 6, 0.0)
    ps.append(cube((11.4, 0.14, z1-0.4), (1, -1.18, (z1-0.4)/2), (0, 0, 0), '#6B452C', 0.02, 12))  # dark backing: no daylight between the boards
    ps += [cube((0.5, 0.42, 4.7), (x, -1.75, 5.35), (0, 0, 0), TIMBERD, 0.08, int(x*7)+40) for x in (-1.9, 3.6)]+small(*[rail([(x, -1.8, 3.42+0.78*i), (x, -2.75, 3.42+0.78*i), (x, -2.86, 3.68+0.78*i)], 0.2, 0.2, GOLDD, bev=0, n=3, seed=i) for i in range(6) for x in (-1.9, 3.6)])  # two posts with pegs: the rods lie across
    # jetty: joists, corner posts with curved brackets, boarded soffit
    ps += planks((X, Yu, z1-0.45), (-2*X, 0, 0), (0, 6.9, 0), 6, 0.2, WOODD, 0.05, 7, 0.0)
    ps += [rail([(-X+2.17*i, Yu-0.55, z1-0.25), (-X+2.17*i, Yg+0.4, z1-0.25)], 0.55, 0.62, TIMBER, (0, 0, 1), 0 if 0 < i < 8 else 0.1, 2, 20+i) for i in range(9)]
    ps += [rail([(-X-0.55, Yu, z1+0.28), (X+0.55, Yu, z1+0.28)], 0.95, 0.85, TIMBER, (0, 0, 1), 0.14, 6, 31, ends=True), post(-8.35, Yu+0.15, 0.5, z1-0.1, 0.95, 32), post(8.35, Yu+0.15, 0.5, z1-0.1, 0.95, 33)]
    ps += [cube((1.7, 1.7, 0.7), (s*8.35, Yu+0.15, 0.35), (0, 0, 0.1*s), STONE, 0.18, 4+s, 0.05) for s in (-1, 1)]+[brace((s*8.35, Yu+0.15, 5.3), (s*5.9, Yu+0.15, z1-0.1), 0.6, TIMBER, 0.3, 35) for s in (-1, 1)]+[brace((s*8.35, Yu+0.3, 5.5), (s*8.35, Yg+0.3, z1-0.2), 0.55, TIMBER, 0.3, 36) for s in (-1, 1)]
    for s in (-1, 1): ps.append(rail([(s*(X+0.12), Yu-0.35, z1+0.25), (s*(X+0.12), Yb+0.3, z1+0.25)], 0.75, 0.75, TIMBER, (0, 0, 1), 0.12, 5, 37, ends=True))
    # upper floor
    ps += [panel((-X, Yu, z1+0.4), (2*X, 0, 0), (0, 0, zt-z1), seed=7, foot=0.95), panel((-X, Yb, z1+0.4), (0, Yu-Yb, 0), (0, 0, zt-z1), seed=8, foot=0.95), panel((X, Yu, z1+0.4), (0, Yb-Yu, 0), (0, 0, zt-z1), seed=9, foot=0.95), panel((X, Yb, z1+0.4), (-2*X, 0, 0), (0, 0, zt-z1), seed=10, foot=0.95)]
    ps += [post(s*X, y, z1+0.5, zt+0.4, 0.85, 40+i) for s in (-1, 1) for i, y in enumerate((Yu, Yb))]+[post(s*2.7, Yu-0.05, z1+0.5, zt+0.3, 0.6, 44+s) for s in (-1, 1)]
    for s in (-1, 1): ps += [post(s*(X+0.03), y, z1+0.5, zt+0.3, 0.6, 46) for y in (-3.2, 2.2)]+[rail([(s*(X+0.03), Yu+0.5, zt-0.4), (s*(X+0.03), -3.5, z1+0.8)], 0.42, 0.46, TIMBER, (0, 0, 1), 0.08, 3, 47), rail([(s*(X+0.03), Yb-0.5, zt-0.4), (s*(X+0.03), 2.5, z1+0.8)], 0.42, 0.46, TIMBER, (0, 0, 1), 0.08, 3, 48)]+put(window(2.5, 2.7, shut=NAVY, seed=50+s), (s*(X+0.05), -0.5, 10.1), 90*s)
    ps += [w for s in (-1, 1) for w in window(2.35, 2.35, (s*5.7, Yu-0.05, 10.95), 0, TIMBERD, True, (1, 1), True, NAVY, 0.35, FLOWERS, 52+s)]
    ps += [rail([(-X-0.4, Yu-0.12, zt+0.35), (X+0.4, Yu-0.12, zt+0.35)], 0.7, 0.75, TIMBER, (0, 0, 1), 0.12, 5, 54, ends=True)]
    # roof
    R, S = gable(10.4, 13.5, 22.9, Yu-1.7, Yb+1.4, (CORAL, CORALD, CORALL), 1.62, 0.36, 0.45, 1.0, TIMBERD, 1, 1.35, True, CORALD); ps += R
    for y, u, d in ((Yu-0.02, 0.1, -1), (Yb+0.02, 0.92, 1)):
        side = [S(1, u, w)-V(0, 0, 0.35) for w in np.linspace(0.12, 1, 8)]; L = [V(-p[0], y, p[2]) for p in side]; Rr = [V(p[0], y, p[2]) for p in side[::-1][1:]]; ps.append(fan((0, y, 16.4), L+Rr, (0, d, 0), seed=12+d))
    ps += porthole(1.75, (0, Yu-0.05, 17.3), 0, GOLD, True, 3)
    ps += [rail([(0, Yu-0.1, 19.4), (0, Yu-0.1, 22.2)], 0.6, 0.55, TIMBER, (0, 1, 0), 0.1, 3, 60)]+[rail([(s*0.3, Yu-0.1, 14.9), (s*2.6, Yu-0.1, 15.6), (s*3.0, Yu-0.1, 17.5), (s*2.0, Yu-0.1, 19.6), (s*0.3, Yu-0.1, 20.6)], 0.5, 0.5, TIMBER, (0, 1, 0), 0.09, 10, 61) for s in (-1, 1)]+[rail([(s*7.4, Yu-0.1, 14.7), (s*3.2, Yu-0.1, 17.0)], 0.46, 0.5, TIMBER, (0, 1, 0), 0.09, 4, 62) for s in (-1, 1)]
    # counter
    ps += planks((6.5, -8.35, 0.35), (0, 0, 2.55), (-11, 0, 0), 11, 0.3, '#C9935F', 0.06, 8, 0.0, 0.1)+planks((-4.5, -8.35, 0.35), (0, 0, 2.55), (0, 2.0, 0), 2, 0.3, '#B98253', 0.06, 9, 0.0)[:0]+[cube((11.2, 2.0, 2.7), (1, -7.3, 1.45), (0, 0, 0), '#A97648', 0.08, 70), cube((12.0, 3.0, 0.42), (1, -7.35, 3.12), (0, 0, 0), WOODL, 0.14, 71, 0.02), cube((11.7, 2.7, 0.4), (1, -7.4, 0.2), (0, 0, 0), STONE, 0.12, 72)]
    ps += [rail([(-4.6, -8.75, 2.55), (6.6, -8.75, 2.55)], 0.18, 0.4, CORAL, (0, 0, 1), 0.06, 5, 73)]+small(*[ball((-4.0+2.0*i, -8.86, 1.5), (0.42, 0.18, 0.42), (CORAL, CREAM, TEALL)[i % 3], None, 7, 4) for i in range(6)], *[rope([(-4.0+2.0*i, -8.8, 1.75), (-3.0+2.0*i, -8.82, 1.3), (-2.0+2.0*i, -8.8, 1.75)], 0.06, ROPE, 7, 4) for i in range(5)])
    ps += small(*coil((5.7, -7.6, 3.33), 0.55, 3, 0.11))+(crate((1.5, 1.1, 0.8), (-3.4, -7.2, 3.33), 12, WOODL, 5, 2, lambda z: [ball((x, y, z+0.05), 0.24, c, None, 6, 4) for x, y, c in ((-0.4, 0.1, CORAL), (0.05, -0.15, '#F2C14E'), (0.42, 0.12, TEALL), (0.1, 0.25, '#F1E3C6'))]) if not tk.LOW else [])
    ps += awning(12.6, 1.5, 0.75, (CORAL, CREAM), 13, (1, Yu-0.4, z1-0.05), 0, 0.05, 0.6, 1)
    ps += signboard(9.6, 1.9, (1, -9.1, 9.3), 0, NAVY, GOLD, 4)
    # the giant trident in the roof is the item itself, set by TownPlan; here is only the iron shoe it stands in
    ps += [rail([(-7.8, 4.6, 14.9), (-6.1, 4.2, 18.2), (-3.4, 4.4, 18.4)], 0.6, 0.65, TIMBERD, (0, 0, 1), 0.1, 5, 80), cube((1.7, 1.7, 0.8), (-5.9, 4.4, 17.2), (0.3, 0, 0), IRON, 0.12, 81)]
    ps += fishmark(3.3, (0, Yu-0.1, 12.3), 0, GOLD)
    # lamps, planting and the clutter of a working shop
    ps += [q for s in (-1, 1) for q in lantern((s*7.2, Yu-0.45, z1-0.2), 0.95, CORALD, 0.5)]+lantern((1.0, -4.3, z1-0.45), 0.95, GOLDD, 0.5)
    ps += barrel((8.0, -6.9+0.2, 0), 2.5, 0.95, WOOD, 4)[:0]+small(*bush([((-8.9, 5.6, 1.4), (0.9, 1.3, 1.2)), ((-9.1, 5.9, 3.6), (0.6, 1.0, 1.4)), ((-9.0, 6.3, 6.0), (0.5, 0.8, 1.3))], 130, 0.62, seed=4), *bush([((8.8, 6.4, 1.0), (1.0, 1.1, 0.9)), ((7.4, 7.9, 0.9), (1.3, 0.8, 0.8))], 80, 0.62, seed=5))
    ps += small(*[bloom((-9.45-0.2*(i % 2), 5.2+0.37*(i % 5), 1.6+0.75*i), 0.24, FLOWERS[i % 3], (-1, -0.2, 0.3)) for i in range(7)])
    return T(n, ps, floor=0)

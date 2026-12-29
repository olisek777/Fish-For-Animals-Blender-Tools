# Working buildings of the harbour town: the Tide Forge and its water wheel, the Atlas tower, the record boards and the casting range.
# Every piece faces -Y, stands on z = 0 and keeps the counter, solids and sign planes given in the game source
# (Roblox local (a, b, c) = Blender (-a, c, b)). Built from the town kit in tk.py.
# Note: kit.cyl() and kit.lathe() start at their BASE (z = at.z), not at their centre.
import tk
from tk import *
FAR = ('HouseForge', 'TowerAtlas')  # the wheel is 2.9k alone and has no light copy
HOT = '#FFB04A'; COAL = '#3B3634'; IRONL = '#5B6672'

def gear(at, R, n, t, c, hub=None, tooth=0.42, tw=0.55):  # disc on an axis along Y, its face toward -Y; teeth are small blocks
    ps = [lathe([(R*0.9, -t/2), (R, -t/2), (R, t/2), (R*0.9, t/2)], c, (0, 0, 0), (0, 0, 0), 14)]
    for k in range(n):
        a = TAU*k/n; ps.append(cube((tw, tooth, t), (math.cos(a)*(R+tooth*0.35), math.sin(a)*(R+tooth*0.35), 0), (0, 0, a-math.pi/2), c, 0.05, k))
    ps.append(cyl(R*0.22, R*0.22, t*1.6, hub or GOLDD, (0, 0, -t*0.8), (0, 0, 0), 8))
    return put(ps, at, 0, 90)

@reg('ForgeWheel')
def forgewheel(n):  # origin = middle of the axle, the axle runs along X; the game turns it round X
    R, W = 6.2, 2.8; ps = []
    for k in range(12):  # paddles: boards standing radially, round the axle
        a = TAU*k/12; ps.append(cube((W, 2.2, 0.35), (0, (R-1.1)*math.cos(a), (R-1.1)*math.sin(a)), (a, 0, 0), WOODL if k % 2 else WOOD, 0.06, k, amp=0.05))
    ps.append(torus(R-0.05, 0.36, WOODD, (0, 0, 0), (0, math.pi/2, 0), 36, 6))  # wet outer boards
    ps += [torus(R+0.06, 0.2, COPPER, (s*(W/2+0.05), 0, 0), (0, math.pi/2, 0), 36, 6) for s in (-1, 1)]
    ps += [torus(R-0.6, 0.16, COPPER, (0, 0, 0), (0, math.pi/2, 0), 30, 5)]
    for k in range(6):  # spokes, each a board that meets the hub
        a = TAU*k/6+0.26; ps.append(rail([(0, 0, 0), (0, (R-0.5)*math.cos(a), (R-0.5)*math.sin(a))], 0.42, 0.42, WOODD, (1, 0, 0), 0.06, 2, k))
    ps.append(cyl(0.95, 0.95, W+0.5, WOODD, (-(W+0.5)/2, 0, 0), (0, math.pi/2, 0), 12, 0.05))  # hub, centred on the axle
    ps += [cyl(0.5, 0.5, 0.2, COPPER, (s*(W/2+0.3)-0.1, 0, 0), (0, math.pi/2, 0), 10) for s in (-1, 1)]  # hub bands
    ps.append(cyl(0.42, 0.42, 4.4, IRON, (1.0, 0, 0), (0, math.pi/2, 0), 10))  # the axle, running on into the wall
    ps += [ball((s*(W/2+0.35), 0.72*math.cos(TAU*k/6), 0.72*math.sin(TAU*k/6)), 0.12, IRON, None, 6, 4) for s in (-1, 1) for k in range(6)]  # bolts
    return T(n, ps, floor=None)

@reg('HouseForge')
def forge(n):  # the Tide Forge: stone foot, plaster, timber frame, a copper-banded chimney, a navy roof whose ridge runs across the house
    ps = []; X, Yf, Yb, Z1 = 10.0, -5.0, 8.0, 10.2
    def hearth(a, b):  # the opening of the hearth: rectangle up to b = 3 (z 4.2), then a round arch, centre a = 16.5
        if 13.5 <= a <= 19.5 and 0 <= b <= 3.0: return False
        return not (b >= 3.0 and (a-16.5)**2+(b-3.0)**2 <= 2.5**2)
    # foot of rubble: heavy courses on the sides and back, a low foot at the front; plaster above with the bay and the hearth open in front
    ps += [stones((-X, Yb, 0), (-X, Yf, 0), 3.0, 0.95, 2, 1), stones((X, Yf, 0), (X, Yb, 0), 3.0, 0.95, 2, 2), stones((X, Yb, 0), (-X, Yb, 0), 3.0, 0.95, 2, 3), stones((-X, Yf, 0), (X, Yf, 0), 1.4, 0.95, 1, 4)]
    ps.append(panel((-X, Yf, 1.2), (20, 0, 0), (0, 0, Z1-1.2), seed=11, holes=[(0.7, 1.8, 7.3, 7.4)], keep=lambda a, b: hearth(a, b)))
    ps.append(panel((-X, Yb, 1.2), (0, Yf-Yb, 0), (0, 0, Z1-1.2), seed=12))
    ps.append(panel((X, Yf, 1.2), (0, Yb-Yf, 0), (0, 0, Z1-1.2), seed=13))
    ps.append(panel((X, Yb, 1.2), (-2*X, 0, 0), (0, 0, Z1-1.2), seed=14))
    # inside the bay and the hearth: dark back walls, the hearth's stone bed and the fire
    ps += [cube((6.6, 0.8, 5.8), (-6.0, -2.9, 5.8), (0, 0, 0), '#7A5540', 0.06, 21), cube((6.2, 0.8, 6.2), (6.5, -2.9, 4.1), (0, 0, 0), STONED, 0.06, 22)]
    ps += [cube((5.8, 1.0, 0.5), (6.5, -3.3, 1.3), (0, 0, 0), STONED, 0.08, 23)]  # the stone bed
    ps += [ball((x, -3.45, 1.75), V(0.6, 0.22, 0.2), HOT, None, 8, 5, layer='glow') for x in (5.4, 6.4, 7.4)]  # glowing embers
    ps += small(*[boulder(0.42, (x, -3.25, 1.95), 5+i, COAL, '#55504C') for i, x in enumerate((4.9, 5.6, 6.2, 6.9, 7.6, 8.2, 5.9, 7.0))])  # coal heaped on the bed
    from realm import archway  # the hearth's arch of wedge stones on a half circle, springing at z 4.2
    ps += archway(2.9, 0.9, 0.0, math.pi, 7, (6.5, -5.0, 4.2), 40, STONE, STONEL, depth=2.0)
    # timber frame: corner posts, a post beside the bay and one beside the hearth, a beam under the eaves and the sign
    post = lambda x, z0, z1, s=0: rail([(x, Yf-0.22, z0), (x, Yf-0.22, z1)], 0.9, 0.9, TIMBER, (0, 1, 0), 0.13, 3, 30+s)
    ps += [post(-X+0.1, 1.2, 9.9), post(X-0.1, 1.2, 9.9, 1), post(-1.3, 1.2, 9.9, 2), post(2.6, 1.2, 9.9, 3)]
    ps += [rail([(-X, Yf-0.22, 9.5), (X, Yf-0.22, 9.5)], 0.8, 0.8, TIMBERD, (0, 0, 1), 0.12, 6, 40), rail([(-X, Yb+0.22, 9.5), (X, Yb+0.22, 9.5)], 0.8, 0.8, TIMBERD, (0, 0, 1), 0.12, 6, 41)]
    for s in (-1, 1): ps.append(rail([(s*(X-0.1), Yf-0.22, 1.2), (s*(X-0.1), Yb+0.22, 1.2)], 0.8, 0.8, TIMBER, (0, 0, 1), 0.12, 4, 42+s))
    # counter in front of the bay; the anvil stands at its right end, the smith stands behind at x 1
    ps += [cube((7.0, 3.0, 3.2), (1, -8.8, 1.6), (0, 0, 0), '#A97648', 0.08, 70), cube((7.6, 3.4, 0.35), (1, -8.8, 3.33), (0, 0, 0), WOODL, 0.12, 71, 0.02)]
    ps += planks((-2.5, -10.35, 0.25), (7.0, 0, 0), (0, 0, 2.7), 2, 0.25, WOOD, 0.05, 72, 0.0)
    ps += [cube((2.2, 1.5, 0.45), (3.2, -9.2, 3.55), (0, 0, 0), IRON, 0.12, 80), cube((1.4, 1.1, 0.5), (3.2, -9.2, 4.0), (0, 0, 0), IRON, 0.12, 81), cube((2.6, 1.5, 0.5), (3.2, -9.2, 4.5), (0, 0, 0), IRONL, 0.16, 82)]
    ps += [rail([(4.2, -9.2, 4.6), (4.9, -9.2, 4.9), (5.6, -9.2, 5.5)], 0.6, 0.6, IRONL, (0, 1, 0), 0.14, 4, 83)]  # the wave horn
    # the drive: copper gears in the bay, a tilt hammer on a rod from the big gear
    ps += gear((-6.8, -4.0, 4.8), 1.8, 12, 0.6, COPPER, GOLDD)
    ps += gear((-6.6, -4.0, 8.0), 1.1, 9, 0.5, COPPER, GOLDD)
    ps.append(rail([(-5.0, -4.0, 4.8), (-3.9, -4.0, 4.6), (-2.9, -4.0, 6.0)], 0.4, 0.4, WOODD, (1, 0, 0), 0.06, 4, 90))
    ps.append(rail([(-2.9, -4.0, 2.9), (-2.9, -4.0, 6.2)], 0.5, 0.5, WOODD, (1, 0, 0), 0.08, 3, 91))
    ps.append(cube((1.6, 1.2, 1.0), (-2.9, -4.0, 7.1), (0, 0, 0), IRON, 0.12, 92))
    # the bearing where the axle enters the wall
    ps += [cube((0.8, 1.6, 1.4), (-X-0.35, 0, 4.2), (0, 0, 0), IRON, 0.12, 93), rail([(-X-0.1, 0, 4.2), (-X+1.2, 0, 4.2)], 0.5, 0.5, IRON, (0, 0, 1), 0.08, 2, 94)]
    # the sign, carried on two hooked brackets from the wall above z 7
    ps += signboard(9.6, 1.9, (1, -9.75, 9.4), 0, NAVYD, COPPER, 4)
    for x in (-2.6, 4.6):
        ps.append(rail([(x, Yf+0.2, 9.9), (x, -7.2, 10.5), (x, -9.1, 9.9)], 0.45, 0.45, COPPER, (1, 0, 0), 0.1, 6, 100+int(x*3)))
    # a window on the right wall
    ps += put(window(2.2, 2.4, (0, 0, 0), 0, TIMBERD, True, (1, 1), True, NAVYD, 0.3, None, 60), (X+0.05, 1.5, 4.0), 90)
    # the navy roof: scales with the ridge along X, curling at both ends, copper ridge
    if tk.LOW:  # the light copy: two plain slopes and a ridge beam, same silhouette
        S = swept(8.0, Z1+0.2, 15.4, -10.4, 10.4, 0.34, 0.45, 0.9); slopes = []
        for s in (-1, 1):
            P = np.array([[S(s, u, w) for w in np.linspace(0, 1, 4)] for u in np.linspace(0, 1, 6)]); p = Part(P.reshape(-1, 3), quads(P), np.tile(rgb(NAVY), (P.shape[0]*P.shape[1], 1)), angle=40)
            if np.dot(facenormals(p).mean(0), V(s, 0, 0.6)) < 0: p.F = [f[::-1] for f in p.F]
            slopes.append(p)
        ridge = rail([S(1, u, 1.0)+V(0, 0, 0.2) for u in np.linspace(0, 1, 6)], 0.8, 0.8, COPPER, (1, 0, 0), 0.2, 6, 9)
        parts = slopes+[ridge]
    else:
        parts, S = gable(8.0, Z1+0.2, 15.4, -10.4, 10.4, (NAVY, NAVYD, NAVYL), 1.35, 0.34, 0.45, 0.9, TIMBERD, 2, 1.2, True, COPPER)
    ps += put(parts, (0, 1.5, 0), 90)
    for s in (-1, 1):  # gable walls under the roof's ends
        ps.append(fan((s*X, 1.5, 11.6), [V(s*X, -6.4, Z1+0.1), V(s*X, 9.4, Z1+0.1), V(s*X, 1.5, 15.0)], (s, 0, 0), PLASTER, PLASTER2, 1.6, 4+s))
        ps.append(rail([(s*(X+0.1), -6.4, Z1+0.1), (s*(X+0.1), 1.5, 15.1), (s*(X+0.1), 9.4, Z1+0.1)], 0.6, 0.6, TIMBERD, (1, 0, 0), 0.1, 8, 5+s))
    # the chimney: a tall stack with copper bands and a hook at the top, opposite the wheel
    ps += [rail([(6.4, 1.8, 12.5), (6.4, 1.8, 18.6)], 1.7, 1.7, STONE, (0, 1, 0), 0.18, 6, 110)]
    ps += [cube((2.0, 2.0, 0.34), (6.4, 1.8, z), (0, 0, 0), COPPER, 0.06, int(z)) for z in (14.6, 16.6, 18.2)]
    ps += [rail([(6.4, 1.8, 18.4), (6.4, 1.8, 19.7), (5.6, 1.8, 20.4), (4.7, 1.8, 20.0)], 0.95, 0.95, COPPER, (0, 1, 0), 0.12, 8, 111)]
    return T(n, ps, floor=0)

def yawface(th): return th+90  # a fish relief that looks outward at angle th (0 = +X, 90 = +Y); fishmark looks -Y by default

@reg('TowerAtlas')
def atlas(n):  # the creature index: three storeys like telescope tubes with gold rings, a lens, a spiral stair and a violet cone
    ps = []; R1, R2, R3 = 6.2, 4.5, 3.3; sd = 10 if tk.LOW else 20
    ps.append(cyl(6.7, 6.6, 0.5, STONE, (0, 0, 0), (0, 0, 0), sd, 0.15))  # foot
    ps.append(cyl(R1, R1-0.25, 15.0, PLASTER, (0, 0, 0), (0, 0, 0), sd, 0.25))  # storey 1, z 0-15
    ps.append(cyl(R2, R2-0.2, 11.0, PLASTER, (0, 0, 15.0), (0, 0, 0), sd, 0.25))  # storey 2, z 15-26
    ps.append(cyl(R3, R3-0.2, 8.0, PLASTER2, (0, 0, 26.0), (0, 0, 0), sd, 0.25))  # storey 3, z 26-34, a shade darker
    ps += [torus(R, 0.34, GOLD, (0, 0, z), (0, 0, 0), 12 if tk.LOW else 24, 6) for R, z in ((R1+0.15, 15.0), (R2+0.1, 26.0), (R3+0.1, 34.0))]  # gold rings at the joints
    ps += [rail([(R1*math.cos(t), R1*math.sin(t), 0.6), (R1*math.cos(t), R1*math.sin(t), 14.6)], 0.5, 0.5, TIMBER, (0, 1, 0), 0.1, 4, 7+int(t)) for t in np.radians([60, 120, 240, 300])]
    ps.append(door(2.8, 4.6, (0, -R1+0.05, 0), 0, VIOLET, TIMBERD, 0.7, 3))  # door 5.3 high, facing the plaza
    ps.append(porthole(2.6, (0, -R2+0.1, 22.6), 0, GOLD, True, 3, False, 10))  # the lens, on the front of storey 2
    ps += small(*[fishmark(1.7, (R1*math.cos(math.radians(t)), R1*math.sin(math.radians(t)), 9.0), yawface(t), GOLD) for t in (225, 315)])  # creature reliefs, front arc
    q = rnd(77); m = 10 if tk.LOW else 18  # dressed stone up to a timber belt, windows with a warm light, ivy on the shaded side
    for k in range(4):
        for i in range(m):
            a = TAU*(i+0.5*(k % 2))/m
            if abs(math.degrees(a)-270) < 18 and k < 4: continue  # the door
            ps.append(ashlar((R1*math.cos(a)*1.0, R1*math.sin(a)*1.0, 0.5+1.3*k), (-math.sin(a), math.cos(a), 0), TAU*R1/m*0.96, 1.24, 0.42, hue((STONE, STONEL, STONED)[int(q.randint(3)) if q.rand() < 0.5 else 1], q, 0.05), 0.12, k*31+i))
    ps += [rail([((R1+0.1)*math.cos(t), (R1+0.1)*math.sin(t), z) for t in np.linspace(-math.pi/2+0.32, TAU-math.pi/2-0.32, 14 if tk.LOW else 26)], 0.5, 0.55, TIMBER, (0, 0, 1), 0.1, 14 if tk.LOW else 25, 61) for z in (5.95,)]
    ps += [rail([((R1+0.05)*math.cos(t), (R1+0.05)*math.sin(t), 14.1) for t in np.linspace(0, TAU, 14 if tk.LOW else 26)], 0.45, 0.5, TIMBER, (0, 0, 1), 0.1, 14 if tk.LOW else 25, 62)]
    for t in (0, 90, 180): ps += put(window(2.2, 3.0, (0, 0, 0), 0, TIMBERD, True, (1, 1), True, None, 0.6, None, 63+t), (R1*math.cos(math.radians(t)), R1*math.sin(math.radians(t)), 10.0), yawface(t))
    for t in (20, 160): ps += put(window(1.6, 2.4, (0, 0, 0), 0, TIMBERD, True, (1, 1), True, None, 0.5, None, 64+t), (R2*math.cos(math.radians(t)), R2*math.sin(math.radians(t)), 19.5), yawface(t))
    vine = [((R1+0.25)*math.cos(math.radians(a)), (R1+0.25)*math.sin(math.radians(a)), z) for a, z in ((206, 1.2), (209, 3.0), (204, 4.8), (208, 6.6), (202, 8.2), (212, 9.6), (334, 1.0), (331, 2.8), (336, 4.4), (330, 6.0))]
    ps += small(*bush([(c, (0.95-0.035*c[2], 0.95-0.035*c[2], 1.15)) for c in vine], 330, 0.62, '#457F3A', '#B4DE63', 65, up=0.2, droop=0.6))
    # the spiral stair: it starts on the ledge of storey 1 and climbs against storeys 2 and 3, outside them
    steps = 30; wall = lambda z: (R2 if z < 25.5 else R3)+0.5
    for i in range(steps):
        if tk.LOW and i % 3: continue  # the light copy keeps every third step
        z = 15.2+0.6*i; t = math.radians(180+14*i); r = wall(z)
        ps.append(cube((1.6, 1.0, 0.32), (r*math.cos(t), r*math.sin(t), z), (0, 0, t-math.pi/2), WOOD if i % 2 else WOODL, 0.07, i, amp=0.04))
    hp = [((wall(z)+0.5)*np.array([math.cos(t), math.sin(t)])).tolist()+[z+1.0] for z, t in [(15.2+0.6*s, math.radians(180+14*s)) for s in np.linspace(0, steps-1, 60)]]
    ps.append(rail([tuple(p) for p in hp], 0.26, 0.36, TIMBER, (0, 0, 1), 0.07, 14 if tk.LOW else 40, 9))
    # the gallery with its railing, the violet cone and the gold armillary ring with a fish
    ps.append(cyl(4.3, 4.1, 0.6, WOODD, (0, 0, 34.0), (0, 0, 0), sd, 0.08))
    ps.append(rail([(4.0*math.cos(t), 4.0*math.sin(t), 35.1) for t in np.linspace(0, TAU, 17)], 0.3, 1.0, TIMBER, (0, 0, 1), 0.06, 16, 11))
    parts, S = cone(4.0, 34.6, 38.8, 12, (VIOLET, VIOLETD, VIOLETL), 1.0, 0.4, (0, 0), 1)
    ps += parts
    ps.append(torus(1.2, 0.13, GOLD, (0, 0, 39.6), (math.pi/2, 0, 0), 24, 5))
    ps += small(fishmark(1.0, (0, -0.2, 39.6), 0, GOLD))
    # the stand with its huge open book, the bookmark ribbon and a carved fish on the page
    ps += [cube((5.2, 3.2, 0.42), (0, -10.2, 0.21), (0, 0, 0), TIMBERD, 0.12, 40), cube((4.1, 2.1, 2.3), (0, -10.2, 1.5), (0, 0, 0), WOODD, 0.08, 45), cube((5.0, 3.0, 0.3), (0, -10.2, 2.68), (0, 0, 0), TIMBER, 0.1, 46)]
    ps += [rail([(sx*2.15, -10.2+sy*1.15, 0.3), (sx*2.15, -10.2+sy*1.15, 2.7)], 0.5, 0.5, TIMBER, (0, 1, 0), 0.1, 3, 47) for sx in (-1, 1) for sy in (-1, 1)]
    ps += planks((-1.85, -11.28, 0.5), (3.7, 0, 0), (0, 0, 2.0), 5, 0.12, WOOD, 0.05, 48, 0.0, 0.1)+small(relief([(1.05*math.cos(TAU*i/18), 1.05*math.sin(TAU*i/18)) for i in range(18)], 0.14, (0, -11.42, 1.5), 0, VIOLETD, 0.05), fishmark(0.8, (0, -11.55, 1.5), 0, GOLD))
    ps.append(cube((5.4, 2.7, 0.35), (0, -10.2, 2.98), (0, 0, 0), VIOLET, 0.08, 43))  # the cover
    ps += [cube((2.6, 2.5, 0.4), (-1.45, -10.2, 3.35), (0, 0.2, 0), CREAM, 0.1, 41), cube((2.6, 2.5, 0.4), (1.45, -10.2, 3.35), (0, -0.2, 0), CREAM, 0.1, 42)]
    ps += small(rail([(0.2, -10.2, 3.5), (0.5, -10.6, 1.5)], 0.22, 0.22, VIOLET, (1, 0, 0), 0.04, 2, 44), fishmark(1.0, (-1.5, -10.5, 3.7), 0, GOLD))
    ps += small(bush([((5.7, -5.6, 1.2), (1.5, 1.3, 1.1)), ((-5.9, -5.4, 1.0), (1.3, 1.2, 1.0))], 90, 0.6, seed=6))  # climbing plants at the diagonals
    ps.append(signboard(8.4, 1.8, (0, -8.95, 9.8), 0, VIOLETD, GOLD, 5))
    for x in (-2.7, 2.7): ps.append(rail([(x, -R1+0.2, 10.6), (x, -7.2, 10.8), (x, -8.6, 10.0)], 0.4, 0.4, GOLD, (1, 0, 0), 0.1, 6, 50+int(x)))
    return T(n, ps, floor=0, reach=3, dark=0.34)

def plate(x0, x1, z0, z1, y, c):  # one flat face toward -Y (the record plate)
    p = Part([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [(0, 1, 2, 3)], np.tile(rgb(c), (4, 1)), angle=180); p.thin = True; return p

@reg('RankBoard')
def rankboard(n):  # a record board: stone feet, a carved timber frame with gold rope, a low wave roof; the names go on the flat plate
    ps = [cube((9.0, 1.8, 1.9), (0, 0, 0.95), (0, 0, 0), STONE, 0.2, 3)]
    ps.append(plate(-3.5, 3.5, 1.9, 11.3, -0.55, NAVY))  # NAVY, not NAVYD: the baked shade of the frame turns NAVYD near-black
    ps += [cube((0.8, 1.2, 10.6), (s*3.9, -0.1, 7.2), (0, 0, 0), TIMBER, 0.1, 10+i) for i, s in enumerate((-1, 1))]
    ps.append(cube((8.6, 1.2, 1.2), (0, -0.1, 12.0), (0, 0, 0), TIMBER, 0.1, 12))
    ps += [rope([(-3.6, -0.75, zz), (3.6, -0.75, zz)], 0.12, GOLD, None, 5) for zz in (1.8, 11.4)]  # gold rope along the bottom and top
    ps += [rope([(x, -0.75, 1.8), (x, -0.75, 11.4)], 0.12, GOLD, None, 5) for x in (-3.6, 3.6)]  # and along the sides
    ps.append(scales(lambda u, w: V(-4.3+8.6*u, -0.9+1.2*w, 12.6+0.9*w), 1.0, 1.0, 0.8, (NAVY, NAVYD, NAVYL), 3, us=(0, 1), ws=(0, 0.985)))
    ps.append(scales(lambda u, w: V(-4.3+8.6*u, 0.5-1.2*w, 12.6+0.9*w), 1.0, 1.0, 0.8, (NAVY, NAVYD, NAVYL), 4, us=(0, 1), ws=(0, 0.985)))
    ps += [rail([(s*3.9, -0.5, 12.4), (s*4.2, -0.5, 13.2), (s*3.9, -0.5, 14.0)], 0.5, 0.5, GOLD, (1, 0, 0), 0.1, 4, 20+i) for i, s in enumerate((-1, 1))]  # curls kept inside the board
    ps.append(cube((8.4, 0.22, 13.0), (0, 0.6, 6.9), (0, 0, 0), WOODD, 0.06, 30))  # the back, simple and finished
    return T(n, ps, floor=0)

@reg('RankCrest')
def rankcrest(n):  # a gold wave crest above the middle board, the sign plank held in front of it, a leaping fish above
    ps = [rail([(s*3.4, -0.1, 13.0), (s*3.4, -0.1, 14.2)], 0.4, 0.4, TIMBER, (0, 1, 0), 0.08, 2, 60+i) for i, s in enumerate((-1, 1))]
    ps.append(rail([(-4.2, -0.3, 15.4), (4.2, -0.3, 15.4)], 0.5, 0.5, GOLD, (0, 0, 1), 0.12, 6, 72))  # the lip of the crest
    for s in (-1, 1):  # the wave ends curl up and over, like the roof's ends
        ps.append(rail([(s*3.8, -0.3, 15.4), (s*4.9, -0.3, 15.9), (s*5.3, -0.3, 17.0), (s*4.7, -0.3, 18.0), (s*3.7, -0.3, 17.6)], 0.5, 0.5, GOLD, (0, 1, 0), 0.12, 10, 70+int(s > 0)))
    ps.append(signboard(8.0, 1.7, (0, -0.95, 14.9), 0, NAVYD, GOLD, 6))
    ps.append(fishmark(1.7, (0, -0.4, 16.7), 0, GOLD))
    return T(n, ps, floor=None)

@reg('RangeDeck')
def rangedeck(n):  # the casting school: a plank deck over the water, brass rings to throw from, a rack, a bucket of weights, a sun-yellow shade
    ps = [planks((-14, -6.5, 0), (28, 0, 0), (0, 13, 0), 13, 0.35, WOOD, 0.06, 4, 0.0, 0.08, 0.07)]
    ps.append(cube((28, 0.5, 0.6), (0, -6.75, 0.3), (0, 0, 0), STONE, 0.1, 5))  # front kerb, below 0.6
    ps += [rail([(s*13.9, -6.5, 1.0), (s*13.9, 6.5, 1.0)], 0.2, 0.2, WOODD, (0, 0, 1), 0.05, 4, 6+i) for i, s in enumerate((-1, 1))]
    ps += [rail([(s*13.9, y, 0.35), (s*13.9, y, 1.0)], 0.3, 0.3, WOODD, (0, 1, 0), 0.05, 2, 8+i) for i, (s, y) in enumerate(((-1, -6.5), (1, -6.5), (-1, 6.5), (1, 6.5)))]
    ps += [torus(1.0, 0.12, GOLD, (x, -3, 0.4), (0, 0, 0), 22, 6) for x in (-9, -3, 3, 9)]  # brass rings
    ps += [rail([(-12.0, 5.2, 0.35), (-12.0, 5.2, 3.8)], 0.24, 0.24, WOODD, (0, 1, 0), 0.05, 2, 20), rail([(-8.6, 5.2, 0.35), (-8.6, 5.2, 3.8)], 0.24, 0.24, WOODD, (0, 1, 0), 0.05, 2, 22), rail([(-12.0, 5.2, 2.6), (-8.6, 5.2, 2.6)], 0.2, 0.2, WOODD, (0, 1, 0), 0.04, 2, 21)]
    ps += [rail([(-11.6+0.3*i, 5.0, 0.35), (-11.2+0.3*i, 5.0, 3.6)], 0.12, 0.12, WOODL, (0, 1, 0), 0.03, 2, 30+i) for i in range(6)]  # practice rods
    ps.append(cyl(0.72, 0.6, 1.2, WOOD, (12.2, 5.4, 0.35), (0, 0, 0), 10, 0.05))  # bucket of weights, standing on the deck
    ps.append(cyl(0.78, 0.78, 0.14, COPPER, (12.2, 5.4, 1.5), (0, 0, 0), 10))
    ps += [ball((12.2+0.3*math.cos(a), 5.4+0.3*math.sin(a), 1.62), 0.22, IRON, None, 6, 4) for a in (0.4, 2.0, 3.6, 5.2)]
    ps += [rail([(x, 5.1, 0.35), (x, 5.1, 6.8)], 0.4, 0.4, WOODD, (0, 1, 0), 0.06, 2, 40+i) for i, x in enumerate((8.6, 13.4))]
    ps += [rail([(x, 2.8, 0.35), (x, 2.8, 5.6)], 0.3, 0.3, WOODD, (0, 1, 0), 0.05, 2, 44+i) for i, x in enumerate((8.6, 13.4))]  # the shade's front posts
    ps.append(awning(5.0, 2.6, 1.2, (SUN, CREAM), 6, (11.0, 5.1, 6.8), 0, 0.2, 0.5, 2))  # the sun-yellow shade
    ps.append(rail([(-4.6, 6.2, 0.35), (-4.6, 6.2, 9.2)], 0.7, 0.5, WOODD, (0, 1, 0), 0.1, 3, 50))  # two posts carry the sign, between the planes
    ps.append(rail([(4.6, 6.2, 0.35), (4.6, 6.2, 9.2)], 0.7, 0.5, WOODD, (0, 1, 0), 0.1, 3, 51))
    ps.append(signboard(9.6, 1.8, (0, 5.89, 9.6), 0, SUND, WOODD, 7))
    ps.append(signboard(9.6, 1.8, (0, 6.51, 9.6), 180, SUND, WOODD, 7))
    for i, x in enumerate((-6.0, 6.0)):  # pennants on poles, at the kerb
        ps.append(rail([(x, -6.3, 0.35), (x, -6.3, 3.4)], 0.12, 0.12, WOODD, (0, 1, 0), 0.03, 2, 60+i))
        ps.append(slat((x+0.05, -6.3, 2.5), (x+1.0, -6.3, 2.5), 0.7, 0.12, (0, -1, 0), SUN, 0.04, 2, 62+i))
    return T(n, ps, floor=0)

@reg('RangeTarget')
def rangetarget(n):  # the floating target: stepped rings of cream, coral and sun with a gold centre, corks and a pennant
    ps = []
    for ro, zt, c in ((3.4, 0.5, CREAM), (2.7, 0.8, CORAL), (2.0, 1.1, SUN), (0.9, 1.3, GOLD)):
        ps.append(lathe([(0, zt), (ro, zt), (ro, -0.6), (0, -0.6)], c, (0, 0, 0), (0, 0, 0), 24))
    ps += [ball((3.2*math.cos(a), 3.2*math.sin(a), 0.7), 0.28, '#D9A978', None, 6, 4) for a in np.linspace(0, TAU, 8, endpoint=False)]
    ps.append(rail([(0, 0, 1.2), (0, 0, 4.0)], 0.12, 0.12, WOODD, (0, 1, 0), 0.03, 2, 70))
    ps.append(slat((0.02, 0, 3.6), (1.6, 0, 3.4), 0.9, 0.12, (0, -1, 0), CORAL, 0.04, 2, 71))
    return T(n, ps, floor=None)

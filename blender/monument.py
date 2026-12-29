# Centre of the harbour town: gate posts and spar, town lamp, fingerpost, stair urn, footbridge, lagoon gate.
# (The Crystal Leviathan fountain and the game's name are built by blender/statue.py.)
# Built from the town kit (tk.py). Front -Y (toward the river), up +Z, origin on the ground unless a piece says otherwise.
import tk
from tk import *
import math as _m
import numpy as np
FAR = ('TownGate',)
# gate palette (coordinator): stone light, body and joints; wood and its lit side
STL, STB, STJ = '#EFE4CF', '#D9C9AE', '#A8957C'
WDK, WLT = '#8A5A3C', '#B27B50'
BRASS = '#C9962F'

def plinth(x, s_):
    """stepped stone plinth, 3 courses, 3.4 wide at the foot, with a darker joint under each course"""
    ps = []
    for z0, (w, d) in ((0.0, (3.4, 3.0)), (0.9, (3.2, 2.8)), (1.8, (2.9, 2.5))):
        ps.append(cube((w, d, 0.9), (x, 0, z0+0.45), (0, 0, 0), STB if z0 else STL, 0.18, 7+int(z0)+s_))
        ps += small(cube((w+0.06, d+0.06, 0.1), (x, 0, z0), (0, 0, 0), STJ, 0.02, 9+int(z0)+s_))
    return ps

def pile_bundle(x):
    """three round timber piles of different height, bound together"""
    ps = []
    for dx, dy, h, r in ((-0.55, -0.25, 13.0, 0.4), (0.55, -0.25, 13.8, 0.42), (0.0, 0.5, 12.4, 0.38)):
        ps.append(cyl(r, r*0.92, h-2.7, WLT if dx > 0 else WDK, (x+dx, dy, 2.7+(h-2.7)/2), (0, 0, 0), 6 if tk.LOW else 10))
    for z in (6.5, 9.2):
        ps += small(torus(1.0, 0.14, ROPE, (x, 0, z), (0, 0, 0), 20, 4))
    ps += small(torus(0.95, 0.12, BRASS, (x, 0, 11.8), (0, 0, 0), 20, 4))
    return ps

@reg('TownGate')
def gate(n):
    ps = []
    for s_, x in enumerate((-11.6, 11.6)):
        ps += plinth(x, s_)
        ps += pile_bundle(x)
        ps += small(*[cube((0.9, 0.9, 0.4), (x, 0.0, 13.3), (0, 0, 0), WDK, 0.1, 40+s_)])
        ps.append(fishmark(1.6, (x, -0.3, 13.5), 0, BRASS))  # the carved leaping fish on each post
    # the ship's spar, slightly bowed up: radius 0.7 in the middle, 0.45 at the ends, top at 14.6 in the middle
    xs = np.linspace(-13.4, 13.4, 28)
    S = [(x, 0.0, 13.3+0.6*(1-(x/13.4)**2)) for x in xs]
    R = [0.45+0.25*(1-(x/13.4)**2) for x in xs]
    ps.append(loft(S, R, lambda p, u, a: mix(WLT if _m.sin(a) > 0 else WDK, WDK, 0.2), None, 5 if tk.LOW else 9, 28))
    for x in (-11.6, 11.6):  # rope lashings where the spar crosses the posts
        ps += small(torus(0.6, 0.12, ROPE, (x, 0, 13.7), (0, _m.pi/2, 0), 18, 4))
    # two wave-carved braces per side
    for s_ in (-1, 1):
        for dy, dz in ((-0.8, 0.0), (0.8, 0.45)):
            P = [(s_*9.9, dy, 10.9+dz), (s_*9.1, dy, 11.5+dz), (s_*8.3, dy, 12.2+dz), (s_*7.7, dy, 12.9+dz)]
            ps += small(rail(P, 0.42, 0.5, WDK, (0, 1, 0), 0.08, 8, 20+s_))
    # a net with three glass floats, draped under the spar on one side
    ps += small(*net((-8.6, 0.6, 13.3), (-4.6, 0.6, 13.4), 1.3, 7, 3, '#CFE3DA', 0.03))
    # two hanging lanterns (their glow hearts stay above the passage)
    for x in (-6.5, 6.5):
        ps += lantern((x, 0, 12.6), 0.75, CORALD, 0.5)
    # two small pennants at the spar ends, hanging above the passage
    for x in (-12.7, 12.7):
        ps.append(relief([(-0.45, 0.0), (0.45, 0.0), (0.0, -1.1)], 0.12, (x, -0.2, 12.9), 0, CORAL if x < 0 else CREAM, 0.05, 1.0))
    return T(n, ps, floor=0.0)

# -- town lamp and fingerpost ------------------------------------------------------------------------------------------------------------
@reg('TownLamp')
def lamp(n):
    ps = [cube((1.3, 1.3, 0.9), (0, 0, 0.45), (0, 0, 0), IRON, 0.25, 2)]
    ps.append(rail([(0, 0, 0.8), (0, 0, 4.0), (0, 0.05, 7.0), (0, 0.15, 8.6)], 0.4, 0.4, TIMBERD, (0, 1, 0), 0.08, 8, 3))
    for z in (3.2, 5.6):
        ps.append(torus(0.34, 0.08, GOLD, (0, 0, z), (0, 0, 0), 20, 5))
    ps.append(rail([(0, 0.15, 8.6), (0, -0.8, 9.4), (0, -1.6, 9.1)], 0.24, 0.24, TIMBERD, (0, 0, 1), 0.06, 4))
    ps.append(ball((0, 0, 9.7), 0.22, GOLD, None, 8, 6))
    ps += lantern((0, -1.6, 8.85), 0.9, GOLDD, 0.5)
    return T(n, ps, floor=0.0)

@reg('TownSigns')
def signs(n):
    ps = [cube((1.5, 1.5, 0.7), (0, 0, 0.35), (0, 0, 0), STONE, 0.3, 5)]
    ps.append(ball((0.55, -0.62, 0.74), (0.42, 0.42, 0.22), MOSS, None, 7, 4))  # moss on the stone foot
    ps.append(ball((-0.5, 0.5, 0.72), (0.3, 0.3, 0.2), LEAF, None, 6, 4))
    ps.append(cube((0.8, 0.8, 9.4), (0, 0, 4.7), (0, 0, 0), TIMBER, 0.12, 4))
    ps.append(torus(0.56, 0.09, ROPE, (0, 0, 6.2), (0, 0, 0), 16, 4))  # rope wrap
    ps += fishmark(1.6, (0, -0.42, 9.9), 0, GOLD)
    return T(n, ps, floor=0.0)

@reg('SignArrow')
def arrow(n):
    # hand-cut plank 6.2 x 1.3: arrow tip (1.2 long) to -X, swallow-tail notch at +X, bevel 0.08, both faces alike
    j = lambda k: 0.03*_m.sin(k*2.3)
    outline = [(-3.1, 0.0), (-1.9, 0.65+j(1)), (2.55, 0.65+j(2)), (3.1, 0.3), (2.45, 0.0), (3.1, -0.3), (2.55, -0.65+j(3)), (-1.9, -0.65+j(4))]
    back = [(-x, z) for x, z in outline]  # mirrored for the back so the tip still points to -X
    ps = [relief(outline, 0.14, (0, 0, 0), 0, '#FFFFFF', 0.08, 1.0), relief(back, 0.14, (0, 0, 0), 180, '#FFFFFF', 0.08, 1.0)]
    for y in (-0.16, 0.16):  # shallow groove along the top edge
        ps.append(rail([(-1.9, y, 0.5), (2.5, y, 0.5)], 0.06, 0.1, '#CFCFCF', (0, 0, 1), 0.02, 3))
        for x in (-0.9, 1.6):
            ps.append(ball((x, y, 0.0), 0.12, GOLDD, None, 6, 4))  # brass bolt heads
    return T(n, ps, floor=None)

# -- stair urn: a low scallop cup with a spill of plants ------------------------------------------------------------------------------------
@reg('StairUrn')
def urn(n):
    ps = [cyl(0.85, 0.9, 0.6, STJ, (0, 0, 0.3), (0, 0, 0), 12)]
    cup = [(0.0, 0.5), (0.8, 0.5), (0.95, 0.8), (1.05, 1.4), (1.2, 1.9), (1.3, 2.2), (0.95, 2.5), (0.0, 2.5)]
    ps.append(lathe(cup, lambda p: mix(STL, '#E8D7B5', 0.5+0.5*_m.sin(_m.atan2(p[1], p[0])*8)), (0, 0, 0), (0, 0, 0), 16))
    ps.append(torus(1.12, 0.07, GOLD, (0, 0, 2.5), (0, 0, 0), 24, 4))
    ps += small(bush([((0.2, 0.0, 3.7), (1.0, 0.9, 0.8)), ((1.2, -0.3, 3.0), (0.9, 0.7, 0.6)), ((1.7, -0.6, 2.1), (0.6, 0.5, 0.5))], 90, 0.5, '#457F3A', '#B4DE63', seed=3))
    for i, (x, y, z) in enumerate([(0.8, -0.9, 2.9), (1.6, -1.0, 2.2), (-0.6, -0.9, 3.4), (1.9, -0.4, 1.5)]):
        ps.append(bloom((x, y, z), 0.3, (CORAL, '#FFD36B', CORALL, '#FFD36B')[i], (0, -0.4, 1), 5))
    return T(n, ps, floor=0.0)

# -- footbridge over the canal -----------------------------------------------------------------------------------------------------------
def _arc(x): return 1.55*_m.cos(_m.pi*x/11.0)
@reg('TownBridge')
def bridge(n):
    ps = []; xs = np.linspace(-5.5, 5.5, 30)
    # 10 separate planks across the deck with small gaps, slightly different tones
    tones = (WOODL if False else '#D4AB7C', '#C9A077', '#D9B387', '#C29A6D')
    for i in range(10):
        y = -4.3+0.43+i*0.86
        P = [(x, y, _arc(x)-0.25+0.012*_m.sin(i+x)) for x in xs]
        ps.append(rail(P, 0.7, 0.45, tones[i % 4], (0, 0, 1), 0.08, 12, 6+i))
    for s_ in (-1, 1):
        ps.append(cube((1.6, 9.0, 1.2), (s_*6.2, 0, 0.6), (0, 0, 0), STONE, 0.22, 8+s_))
    # carved parapets: a wave-cut top edge on each side
    for y, flip in ((-4.3, False), (4.3, True)):
        P = [(x, y, _arc(x)+1.45+0.12*_m.sin(x*2.2)) for x in np.linspace(-5.5, 5.5, 40)]
        ps.append(rail(P, 0.42, 2.9, TIMBER, (0, 0, 1), 0.12, 14, 11+int(flip)))
        ps.append(rail([(x, y, _arc(x)+3.0) for x in xs], 0.5, 0.34, GOLD, (0, 0, 1), 0.1, 12, 10))
    return T(n, ps, floor=0.0)

# -- lagoon gate: the gate's post language one size smaller, in lagoon blue -------------------------------------------------------------
@reg('LagoonGate')
def lagoon(n):
    ps = []
    for s_ in (-1, 1):
        y = s_*9.2
        ps.append(cube((2.6, 2.6, 0.9), (0, y, 0.45), (0, 0, 0), STL, 0.18, 12+s_))
        ps.append(cube((2.2, 2.2, 8.9), (0, y, 5.5), (0, 0, 0), STB, 0.2, 14+s_))
        ps.append(torus(0.95, 0.12, BRASS, (0, y, 9.6), (0, 0, 0), 20, 4))
        for z in (6.4, 8.6):
            ps += small(torus(1.1, 0.07, ROPE, (0, y, z), (0, 0, 0), 20, 3))
        shell = [(0.0, 0.0), (0.8, 0.0), (1.0, 0.5), (0.6, 0.9), (0.0, 1.0)]
        ps.append(lathe(shell, lambda p: mix(BLUE, BLUEL, 0.5+0.5*_m.sin(_m.atan2(p[1], p[0])*10)), (0, y, 14.2), (0, 0, 0), 14))
    arch = [(0, -10.5, 14.4), (0, -6.0, 12.6), (0, 0, 11.8), (0, 6.0, 12.6), (0, 10.5, 14.4)]
    ps.append(rail(arch, 1.5, 2.4, BLUE, (1, 0, 0), 0.25, 24, 5))
    for s_ in (-1, 1):
        ps.append(porthole(1.4, (s_*1.25, 0, 12.2), 90*s_, GOLD, True, 3))
        ps += small(fishmark(2.0, (s_*1.25, 4.5, 13.6), 90*s_, GOLD))
    for y in (-7.8, 7.8):
        ps.append(lantern((0, y, 11.0), 0.9, CORALD, 0.5))
    return T(n, ps, floor=0.0)

# -- the first steps: a golden arrow that hangs over a place, and the scale that lies on the way to it ------------------------------------
@reg('GuideArrow')
def guide(n):
    out = [(0, -1.7), (1.35, -0.15), (1.05, 0.12), (0.55, -0.12), (0.62, 1.25), (0.0, 1.55), (-0.62, 1.25), (-0.55, -0.12), (-1.05, 0.12), (-1.35, -0.15)]
    inn = [(x*0.62, z*0.66-0.08) for x, z in out]
    ps = [relief(out, 0.5, (0, 0, 0), 0, '#F2A51E', 0.2, 1.0), relief([(-x, z) for x, z in out], 0.5, (0, 0, 0), 180, '#F2A51E', 0.2, 1.0)]
    for s, r in ((-1, 0), (1, 180)): ps.append(relief([(x*(1 if s < 0 else -1), z) for x, z in inn], 0.16, (0, s*0.46, 0), r, '#FFE27A', 0.08, 1.0))
    return T(n, ps, floor=None)
@reg('GuideStep')
def guidestep(n):  # lies flat, its tip to -Y
    out = [(0, 1.0), (0.95, 0.05), (0.95, -0.55), (0, 0.32), (-0.95, -0.55), (-0.95, 0.05)]
    ps = [relief(out, 0.12, (0, 0, 0), 0, '#FFD65A', 0.05, 1.0)]
    for p in ps: p.turn((-math.pi/2, 0, 0)) if hasattr(p, 'turn') else None
    return T(n, ps, floor=None)

# -- the stand of a famous item: a stepped foot, a waist held by two waves, a scalloped dish and a gold ring the item floats over; the front
# carries a plate the game writes on ----------------------------------------------------------------------------------------------------------
@reg('ItemStand')
def itemstand(n):
    foot = [(0.0, 0.0), (1.75, 0.0), (1.75, 0.28), (1.6, 0.42), (1.45, 0.42), (1.45, 0.75), (1.2, 0.95), (0.0, 0.95)]
    waist = [(0.0, 0.9), (1.0, 0.9), (0.78, 1.35), (0.7, 1.9), (0.82, 2.4), (0.0, 2.4)]
    dish = [(0.0, 2.35), (0.85, 2.35), (1.35, 2.6), (1.6, 3.0), (1.62, 3.2), (1.35, 3.2), (1.1, 3.02), (0.0, 2.96)]
    flute = lambda a, b, k: (lambda p: mix(a, b, 0.5+0.5*_m.sin(_m.atan2(p[1], p[0])*k)))
    ps = [lathe(foot, lambda p: mix(STJ, STL, min(1, p[2]*4)), (0, 0, 0), (0, 0, 0), 28),
          lathe(waist, flute(STB, STL, 9), (0, 0, 0), (0, 0, 0), 28),
          lathe(dish, flute('#EADCC0', STL, 14), (0, 0, 0), (0, 0, 0), 32)]
    ps.append(torus(1.5, 0.12, GOLD, (0, 0, 3.22), (0, 0, 0), 32, 6))
    ps += small(torus(0.86, 0.09, BRASS, (0, 0, 0.98), (0, 0, 0), 24, 5))
    ps += small(torus(0.84, 0.08, BRASS, (0, 0, 2.38), (0, 0, 0), 24, 5))
    ps.append(cyl(0.95, 0.95, 0.1, '#BDF7F0', (0, 0, 3.02), (0, 0, 0), 24))
    ps.append(cube((3.5, 0.24, 1.15), (0, -1.62, 1.15), (-0.2, 0, 0), '#143A55', 0.12, 5))
    ps.append(cube((3.72, 0.16, 1.36), (0, -1.56, 1.15), (-0.2, 0, 0), GOLD, 0.12, 6))
    return T(n, ps, floor=0.0)

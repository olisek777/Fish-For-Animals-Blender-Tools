# Boosters as things: each one is a thick token that reads at 40 pixels. Front -Y, up +Z, about 3 studs high, centre at the origin.
from tk import *
def star(r, k=0.45, n=5): return [((r if i % 2 == 0 else r*k)*math.sin(math.pi*i/n), (r if i % 2 == 0 else r*k)*math.cos(math.pi*i/n)) for i in range(2*n)]
def both(pts, t, c, at=(0, 0, 0), bev=0.16):  # a plate with two faces
    x, y, z = at; return [relief(pts, t, (x, y, z), 0, c, bev), relief([(-a, b) for a, b in pts][::1], t, (x, y, z), 180, c, bev)]
def heart(r, a, d):  # one leaf of a clover, pointing along `a`
    q = []
    for i in range(18):
        u = TAU*i/18; x = 16*math.sin(u)**3; z = 13*math.cos(u)-5*math.cos(2*u)-2*math.cos(3*u)-math.cos(4*u); q.append((x/16*r, z/16*r))
    c, s = math.cos(a), math.sin(a); return [(x*c+(z+d)*s, -x*s+(z+d)*c) for x, z in q]
def leafs(r, c1, c2, at=(0, 0, 0), t=0.42):
    ps = []
    for i in range(4):
        a = math.pi/4+i*math.pi/2; cx, cz = math.sin(a)*r*0.98, math.cos(a)*r*0.98; q = heart(r*0.86, a, 0)
        for s, yaw in ((1, 0), (-1, 180)):
            ps.append(relief([(x*s, z) for x, z in q][::s], t, (at[0]+cx, at[1], at[2]+cz), yaw, c1 if i % 2 else c2, 0.2, 1.0, 0.7))
    ps += [ball((at[0], at[1]-t*0.6, at[2]), r*0.22, '#F6D266', None, 8, 6), ball((at[0], at[1]+t*0.6, at[2]), r*0.22, '#F6D266', None, 8, 6)]
    ps.append(rope([(at[0]+0.1, at[1], at[2]-r*0.4), (at[0]+0.2, at[1], at[2]-r*1.5), (at[0]+0.6, at[1], at[2]-r*2.15)], 0.13, c1)); return ps
def coin(at, r=1.0, tilt=0.0, yaw=0.0):
    w = 0.3; a = [(math.sin(TAU*i/20)*r, math.cos(TAU*i/20)*r) for i in range(20)]
    ps = [cyl(r, r, w, '#E0972A', (0, 0, 0), (math.pi/2, 0, 0), 20)]
    for yw, y in ((0, -w/2), (180, w/2)): ps += [relief([(x*0.95, z*0.95) for x, z in a], 0.1, (0, y, 0), yw, '#FFD24E', 0.2), relief(star(r*0.6), 0.14, (0, y*1.5, 0), yw, '#FFF0A8', 0.1)]
    return put(ps, at, yaw, tilt)
WING = [(0, 0.35), (0.55, 0.75), (1.35, 0.95), (1.12, 0.5), (1.3, 0.32), (0.92, 0.05), (1.02, -0.18), (0.5, -0.3), (0, -0.3)]
@reg('Boost_Distance2')
def dist(n):  # an arrow with wings, on its way up
    arrow = [(0, 1.6), (1.02, 0.45), (0.45, 0.45), (0.45, -1.35), (0, -1.05), (-0.45, -1.35), (-0.45, 0.45), (-1.02, 0.45)]
    ps = both(arrow, 0.5, '#2FD3A6')+both([(x*0.6, z*0.62+0.05) for x, z in arrow], 0.66, '#B8FFE6')
    for s in (1, -1):
        w = [((x-0.55)*s, z-0.2) for x, z in WING][::s]; ps += [relief(w, 0.24, (0.92*s, 0.05, -0.05), 0, '#FFF6E2', 0.12), relief([(-x, z) for x, z in w][::-1], 0.24, (0.92*s, 0.05, -0.05), 180, '#FFF6E2', 0.12)]
    return T(n, ps, floor=None, dark=0.25)
@reg('Boost_Luck2')
def luck(n): return T(n, leafs(0.9, '#48B84A', '#6CD85A', (0, 0, 0.25)), floor=None, dark=0.25)
@reg('Boost_Luck3')
def luck3(n):
    ps = leafs(0.86, '#E56AC6', '#FF9BE4', (0, 0, 0.2))
    for at, r in (((1.35, -0.2, 1.35), 0.42), ((-1.4, -0.2, 1.2), 0.34), ((1.35, -0.2, -0.95), 0.3)): ps += [put(both(star(r), 0.16, '#FFE27A', bev=0.08), at)]
    return T(n, ps, floor=None, dark=0.25)
@reg('Boost_Coins2')
def coins(n): return T(n, coin((-0.42, 0.25, 0.38), 1.12, 6, 22), coin((0.5, -0.3, -0.42), 1.12, -6, -14), floor=None, dark=0.25)
@reg('Boost_Speed2')
def speed(n):
    b = [(0.35, 1.65), (-1.0, -0.2), (-0.15, -0.2), (-0.45, -1.65), (1.0, 0.35), (0.12, 0.35)]
    ps = both(b, 0.5, '#2E8DF2')+both([(x*0.62, z*0.62) for x, z in b], 0.66, '#C8F0FF')
    for z, l in ((0.75, 0.9), (0.1, 1.15), (-0.65, 0.8)): ps.append(rail([(-1.15-l*0.5, 0, z), (-0.95+0.1*z, 0, z)], 0.16, 0.16, '#A9E4FF', (0, 0, 1), 0.05))
    return T(n, ps, floor=None, dark=0.25)
@reg('Boost_ServerLuck')
def server(n):  # the clover over a small world
    ps = [ball((0, 0, -0.55), 1.05, lambda p: mix('#3F9BE8', '#57C46A', 1.0 if fbm(np.asarray(p, float).reshape(1, 3)*1.7, 4, 2)[0] > 0.06 else 0.0), None, 20, 14), torus(1.5, 0.11, '#D9B6FF', (0, 0, -0.55), (0.45, 0.25, 0), 28, 6)]
    return T(n, ps, leafs(0.56, '#48B84A', '#7BE46A', (0, -0.05, 1.05), 0.3), floor=None, dark=0.25)
@reg('Boost_StarterPack')
def pack(n):  # a chest with a bow, one booster looking out
    ps = [cube((2.5, 1.7, 1.25), (0, 0, -0.7), c='#C8713A', bev=0.14), cube((2.7, 1.9, 0.34), (0, 0, 0.1), c='#F2B53C', bev=0.12), cube((0.42, 1.98, 1.72), (0, 0, -0.52), c='#FFE07A', bev=0.08), cube((0.62, 0.3, 0.62), (0, -0.95, 0.02), c='#FFF2B8', bev=0.12)]
    for s in (1, -1): ps.append(torus(0.42, 0.15, '#FF6E7E', (0.48*s, 0, 0.62), (math.pi/2, 0.5*s, 0), 16, 7))
    ps.append(ball((0, 0, 0.5), 0.26, '#FF8D98', None, 10, 7)); return T(n, ps, floor=None, dark=0.3)

# V5 "Deep Sea": the four rods the new ladder still needed. Rod space and helpers as in rods.py.
import math, numpy as np
import rods
from kit import *
from gear import LEN, tubez, ringof
from rods import rod, reel, rad, on, ring, helix, twine, seat, guides, drum, star, shard, scaled, cut, cat_eye, leafcol, X
TAU = math.tau; PI = math.pi; NEW = ('Ocean', 'Shark', 'Golden', 'Abyssal')
def curl(z0, a, r, s, c0, c1, turn=1.35, side=1):  # a wave that breaks away from the blank
    P = [on(z0, a, r)]; o = V(math.cos(a), math.sin(a), 0)
    for t in np.linspace(0, 1, 9)[1:]: q = PI*turn*t; k = s*(1-0.72*t); P.append(on(z0, a, r)+o*(s*0.95+k*math.cos(PI-q)*1.0)*sm(t*3)+V(0, 0, s*0.9*t+k*math.sin(q)))
    return loft(P, [s*0.3, s*0.26, s*0.17, s*0.05], lambda p, u, v: mix(mix(c0, c1, sm(u*1.3)), '#f2fffb', 0.9*sm((u-0.72)/0.2)), None, 8, 20)

# Ocean: a column of water that climbs the blank, breaks in a crown of waves and keeps a scallop with its pearl -----------------------------
@rod('Ocean')
def ocean(put):
    b0 = rad(0.13, 0.034); b = lambda z: b0(z)*(1+0.05*math.sin(z*5.1))
    def water(p, *a): z = p[2]; q = math.atan2(p[1], p[0]); c = mix(mix('#0f4fa8', '#1f9fd8', sm((z-0.8)/2.6)), mix('#35d0d6', '#c8fff2', sm((z-5.6)/2.4)), sm((z-3)/3)); return mix(c, '#eafffb', 0.6*sm((math.sin(z*4.4+q*2)-0.72)/0.2))
    put(tubez([(b(z), z) for z in np.linspace(0.7, LEN, 48)], water, 11, angle=80))
    for a0, w, c in ((0.0, 0.03, '#f2fffb'), (2.1, 0.022, '#7ff0ea'), (4.2, 0.022, '#2aa8e8')): put(helix(1.95, 7.2, b(1.95)+0.012, b(7.2)+0.006, 7, w, w*0.35, c, 120, a0))
    put([curl(1.06+0.05*(k % 2), TAU*k/7, 0.12, 0.25 if k % 2 == 0 else 0.19, '#0f5fb4', '#3fd0e0') for k in range(7)], at=1.2)
    put([curl(1.52, TAU*k/5+0.4, 0.1, 0.15, '#1f8fd0', '#7ff0ea') for k in range(5)], at=1.55)
    put([ball(on(z, a, r), s, '#f4ffff', None, 7, 5) for z, a, r, s in ((1.42, 0.5, 0.44, 0.03), (1.58, 2.0, 0.4, 0.024), (1.36, 3.4, 0.46, 0.028), (1.72, 4.6, 0.33, 0.022), (1.5, 5.6, 0.42, 0.026))], at=1.4)
    for s in (1, -1):  # scallop over the grip, a pearl between its halves
        put([loft([(0, 0.17, 0.72), (0.26*math.sin(t), 0.2+s*0.1*math.cos(t*0.6)+0.02, 0.72+0.32*math.cos(t))], [0.03, 0.056], lambda p, u, v: mix('#ff9f86', '#ffe9d2', u), None, 6, 6) for t in np.linspace(-1.25, 1.25, 8)], at=0.8)
    put(ball((0, 0.27, 0.86), 0.085, lambda p, *a: mix('#ffd9e6', '#ffffff', sm((p[2]-0.8)/0.12)), None, 14, 9), at=0.8)
    put(twine(-1.12, 0.52, 0.18, '#eafcf6', '#2f8fae', 19, 12), [ring(z, 0.2, 0.09, '#f3c64e') for z in (-1.16, 0.56, 1.02)])
    put(lathe([(0.0, -1.62), (0.13, -1.56), (0.22, -1.42), (0.23, -1.32), (0.17, -1.2)], lambda p: mix('#1a6cc0', '#5fe0e4', sm((p[2]+1.6)/0.4)), seg=14, angle=60), [curl(-1.3, TAU*k/4, 0.14, 0.13, '#1a6cc0', '#5fe0e4', side=1) for k in range(4)])
    put(seat('#e0a93a')); guides(put, b, '#f3c64e', '#1f8fd0', first=2.7, more=lambda z, r, rr: ball((0, -r-rr*1.98, z), rr*0.22, '#ffffff', None, 7, 5))
@reel('Ocean')
def ocean_reel():
    def arm(a, i): P = [V(-0.27, math.sin(a+0.9*t)*(0.1+0.3*t), math.cos(a+0.9*t)*(0.1+0.3*t)) for t in np.linspace(0, 1, 6)]; return loft(P, [0.055, 0.05, 0.016], lambda p, u, v: mix('#2aa8e8', '#f2fffb', sm((u-0.4)/0.5)), None, 6, 12)
    return [drum('#f3c64e', '#0f4fa8', '#c8fff2', '#e0a93a', '#ff9f86'), lathe([(0, -0.04), (0.36, -0.04), (0.42, 0), (0.36, 0.04), (0, 0.04)], lambda p: mix('#0f5fb4', '#35d0d6', sm(math.hypot(p[1], p[2])/0.4)), (-0.245, 0, 0), X, 20), ringof(7, arm), torus(0.41, 0.035, '#f3c64e', (-0.26, 0, 0), X, 24, 6), ball((-0.31, 0, 0), 0.085, '#fff4f8', None, 12, 8)]

# Shark: it has the blank between its teeth ------------------------------------------------------------------------------------------------
HIDE, HIDE2, BELLY = '#4d6f8e', '#8db0c8', '#f4f8f6'
@rod('Shark')
def shark(put):
    b = rad(0.13, 0.034); put(tubez([(b(z), z) for z in np.linspace(0.7, LEN, 30)], lambda p, *a: mix(mix('#2f4a66', HIDE2, sm((p[2]-1.8)/6)), BELLY, 0.92*sm((-p[1]/b(max(0.7, p[2]))-0.25)/0.35)), 11, angle=80))
    for z, k in ((2.62, 1.0), (3.4, 0.72), (4.25, 0.55)): put(blade([(0, b(z)*0.6, z-0.16*k), (0, b(z)+0.17*k, z-0.08*k), (0, b(z)+0.36*k, z-0.32*k)], [0.2*k, 0.13*k, 0.0], (1, 0, 0), lambda p, u, v: mix(HIDE, HIDE2, u), None, 0.045, 8, 4), at=z)
    skin = lambda p, u, a: mix(mix(HIDE, HIDE2, 0.35*sm(math.sin(a))), BELLY, sm((-math.sin(a)-0.05)/0.3))
    up = (0, 1, 0)
    put(loft([(0, 0.0, 0.66), (0, 0.03, 0.9), (0, 0.06, 1.18), (0, 0.13, 1.45), (0, 0.17, 1.72), (0, 0.17, 1.98)], [(0.17, 0.17, 0.17), (0.24, 0.25, 0.22), (0.29, 0.29, 0.24), (0.27, 0.2, 0.1), (0.2, 0.13, 0.05), (0.05, 0.04, 0.02)], skin, None, 18, 22, up=up, angle=70), at=1.2)
    put(loft([(0, -0.1, 1.08), (0, -0.2, 1.36), (0, -0.23, 1.6), (0, -0.2, 1.76)], [(0.24, 0.07, 0.15), (0.2, 0.05, 0.08), (0.14, 0.04, 0.05), (0.04, 0.02, 0.02)], lambda p, u, a: mix(BELLY, '#d8485a', sm((math.sin(a)-0.3)/0.2)), None, 16, 14, up=up, angle=70), at=1.2)
    for s in (1, -1):
        for k in range(6): u = k/5; z = 1.3+0.5*u; x = s*(0.245-0.13*u); put([lathe([(0.032, 0), (0.0, -0.12+0.03*u)], '#ffffff', (x, 0.03+0.07*u, z), (PI/2, 0, 0), 4).xf(), lathe([(0.028, 0), (0.0, 0.1-0.02*u)], '#ffffff', (x*0.86, -0.17-0.02*u, z), (-PI/2, 0, 0), 4)], at=1.2)
        put(cat_eye((s*0.215, 0.215, 1.38), 0.066, (s*0.85, 0.45, 0.25), (0, 0.9, -0.3), '#ffd23e', '#0d1118', '#fff3c0', '#22364a'), at=1.2)
        put(loft([(s*0.12, 0.27, 1.26), (s*0.22, 0.29, 1.4), (s*0.23, 0.24, 1.52)], [0.03, 0.045, 0.015], '#38546e', None, 7, 8), at=1.2)
        put([loft([(s*0.27, 0.12-0.0*k, 0.98-0.075*k), (s*0.295, -0.02, 0.96-0.075*k), (s*0.25, -0.13, 0.98-0.075*k)], [0.011, 0.016, 0.011], '#26394d', None, 5, 7) for k in range(3)], at=1.0)
        put(blade([(s*0.2, -0.05, 1.0), (s*0.44, -0.12, 0.82), (s*0.66, -0.18, 0.5)], [0.2, 0.15, 0.0], (0, 1, 0.3), lambda p, u, v: mix(HIDE, HIDE2, u), None, 0.05, 8, 4), at=0.9)
    put(blade([(0, 0.2, 0.98), (0, 0.42, 0.88), (0, 0.66, 0.56)], [0.22, 0.17, 0.0], (1, 0, 0), lambda p, u, v: mix(HIDE, HIDE2, u), None, 0.055, 9, 4), at=0.9)
    put(tubez([(0.14, -1.2), (0.17, -1.12), (0.176, -0.4), (0.17, 0.2), (0.17, 0.66)], '#27384a', 12), [ring(-1.02+0.13*k, 0.184, 0.06, '#3f5a74') for k in range(12)], [ring(z, 0.2, 0.08, '#dfe8ee') for z in (-1.14, 0.6)])
    for k in (1, -1): put(blade([(0, 0, -1.2), (0, 0.16*k, -1.5), (0, 0.5*k, -1.86 if k > 0 else -1.72)], [0.12, 0.17, 0.0], (1, 0, 0), lambda p, u, v: mix(HIDE, HIDE2, u), None, 0.07, 9, 4))
    put(loft([(0, 0, -1.12), (0, 0, -1.42)], [0.17, 0.09], HIDE, None, 10, 4)); put(seat('#dfe8ee')); guides(put, b, '#dfe8ee', '#2f4a66', first=2.7)
@reel('Shark')
def shark_reel():
    tooth = lambda a, i: lathe([(0.06, 0), (0.0, 0.17)], '#ffffff', (-0.275, math.sin(a)*0.4, math.cos(a)*0.4), (PI-a+PI, 0, 0), 4).xf()
    def fang(a, i): o = V(0, math.sin(a), math.cos(a)); t = V(0, math.cos(a), -math.sin(a)); c = V(-0.28, 0, 0); return blade([c+o*0.4, c+o*0.3, c+o*0.19], [0.07, 0.05, 0.0], (1, 0, 0), '#ffffff', None, 0.035, 4, 3)
    return [drum('#dfe8ee', '#2f4a66', '#c8e4f2', '#8fa4b4', '#d8485a'), lathe([(0, -0.03), (0.4, -0.05), (0.44, 0), (0.4, 0.04), (0, 0.04)], lambda p: rgb(HIDE) if math.hypot(p[1], p[2]) > 0.36 else mix('#7a1c30', '#d8485a', sm(math.hypot(p[1], p[2])/0.34)), (-0.245, 0, 0), X, 20), ringof(10, fang), torus(0.42, 0.045, '#dfe8ee', (-0.26, 0, 0), X, 24, 6), lathe([(0.1, 0), (0.07, 0.06), (0, 0.08)], '#dfe8ee', (-0.27, 0, 0), (0, -PI/2, 0), 10)]

# Golden: the rod a king would order: rope of gold, a crown with seven stones, laurel along the blank ----------------------------------------
G0, G1, G2 = '#b36a10', '#f6b826', '#fff0a4'
def gild(k=17, f=3): return lambda p, *a: mix(mix(G0, G1, 0.35+0.65*sm(0.5+0.5*math.sin(math.atan2(p[1], p[0])*f+p[2]*k))), G2, 0.55*sm((math.sin(math.atan2(p[1], p[0])-0.9)-0.55)/0.35))
@rod('Golden')
def golden(put):
    b = rad(0.135, 0.034); put(tubez([(b(z), z) for z in np.linspace(0.7, LEN, 40)], gild(5, 2), 11, angle=80))
    for a0 in (0, PI): put(helix(1.95, 5.0, b(1.95)+0.016, b(5)+0.01, 6, 0.034, 0.02, lambda p, *a: mix(G1, G2, 0.6), 100, a0))
    lc = leafcol('#d8901c', '#ffd75a', '#fff6c4')
    for i in range(12): z = 5.15+0.22*i; s = 1-0.045*i; put([blade([on(z, a, b(z)*0.6), on(z+0.1*s, a, b(z)+0.1*s), on(z+0.27*s, a, b(z)+0.08*s)], [0.02, 0.06*s, 0.0], (0, 1, 0.3), lc, None, 0.02, 6, 3) for a in (0.25+0.5*(i % 2), PI-0.25-0.5*(i % 2))], at=z)
    put([ring(z, b(z)+0.05, 0.1, G2) for z in (1.92, 5.06)], [ring(z, b(z)+0.028, 0.05, G1) for z in (3.5, 6.6)])
    # crown: seven points, each with a pearl, and a stone in the band under it
    prof = [(0.14, 1.04), (0.24, 1.06), (0.3, 1.1), (0.31, 1.24), (0.29, 1.28), (0.35, 1.42)]; put(tubez(prof, gild(30, 7), 28, angle=50), at=1.2)
    gems = ('#ff3b5c', '#2fb8ff', '#46e08a')
    for k in range(7):
        a = TAU*k/7-PI/2; o = V(math.cos(a), math.sin(a), 0); t = V(-math.sin(a), math.cos(a), 0)
        put([blade([o*0.32+V(0, 0, 1.36), o*0.38+V(0, 0, 1.52), o*0.43+V(0, 0, 1.74)], [0.17, 0.11, 0.01], o, lambda p, u, v: mix(G1, G2, sm(u)), None, 0.045, 7, 4), ball(o*0.44+V(0, 0, 1.77), 0.052, '#fffaf0', None, 9, 6), ball(o*0.31+V(0, 0, 1.17), (0.05, 0.05, 0.055), gems[k % 3], None, 8, 6), torus(0.066, 0.016, G2, o*0.312+V(0, 0, 1.17), (PI/2, 0, a+PI/2), 10, 5)], at=1.2)
    put(ball((0, 0, 1.38), (0.27, 0.27, 0.2), lambda p, *a: mix('#7a0f34', '#e2355e', sm((p[2]-1.3)/0.25)), None, 16, 8), at=1.2)
    put(tubez([(0.15, -1.22), (0.18, -1.16), (0.184, -0.3), (0.178, 0.6)], lambda p, *a: mix('#7a0f34', '#c22650', 0.5+0.5*math.sin(p[2]*26+math.atan2(p[1], p[0])*2)), 14), [helix(-1.12, 0.52, 0.186, 0.182, 6, 0.018, 0.018, G2, 90, q, 4) for q in (0, PI)], [ring(z, 0.215, 0.11, gild(30, 6)) for z in (-1.17, 0.6)])
    put(cut(lathe([(0.0, -1.74), (0.2, -1.55), (0.22, -1.42), (0.12, -1.3)], '#ffffff', seg=8), [rgb(q) for q in ('#ff3b5c', '#ff8fa2', '#c81f44')], 8), [blade([on(-1.24, a, 0.14), on(-1.4, a, 0.25), on(-1.62, a, 0.2)], [0.07, 0.08, 0.0], (math.cos(a), math.sin(a), 0), lambda p, u, v: mix(G1, G2, u), None, 0.03, 6, 3) for a in (TAU*k/6 for k in range(6))])
    put(seat(G1, 0.075)); guides(put, b, G2, '#c22650', first=2.7, thick=0.03, more=lambda z, r, rr: ball((0, -r-rr*1.98, z), rr*0.26, '#ff3b5c', None, 7, 5))
@reel('Golden')
def golden_reel():
    def leaf(a, i): c = V(-0.28, 0, 0); o = V(0, math.sin(a), math.cos(a)); return blade([c+o*0.12, c+o*0.24+V(-0.02, 0, 0), c+o*0.4], [0.03, 0.075, 0.0], (-1, 0, 0), leafcol('#d8901c', '#ffd75a', '#fff6c4'), None, 0.03, 7, 4)
    return [drum(G1, '#7a0f34', G2, G1, '#e2355e'), lathe([(0, -0.03), (0.38, -0.03), (0.44, 0), (0.4, 0.04), (0, 0.04)], lambda p: rgb(G1) if math.hypot(p[1], p[2]) > 0.37 else rgb('#7a0f34'), (-0.245, 0, 0), X, 22), ringof(10, leaf), ringof(10, lambda a, i: ball((-0.275, math.sin(a+0.31)*0.41, math.cos(a+0.31)*0.41), 0.035, '#fffaf0', None, 7, 5)), torus(0.13, 0.03, G2, (-0.29, 0, 0), X, 16, 6), ball((-0.3, 0, 0), (0.06, 0.1, 0.1), '#ff3b5c', None, 10, 7)]

# Abyssal: an anglerfish of the deep, its lantern hangs in front, tentacles hold the grip -----------------------------------------------------
INK, PLUM, GLO = '#120f2c', '#4a2f86', '#54ffe0'
@rod('Abyssal')
def abyssal(put):
    b0 = rad(0.14, 0.036); b = lambda z: b0(z)*(1+0.08*math.sin(z*6.4)+0.04*math.sin(z*11))
    put(tubez([(b(z), z) for z in np.linspace(0.7, LEN, 50)], lambda p, *a: mix(mix(INK, PLUM, sm((p[2]-1.6)/3.4)), '#2fa8b8', 0.75*sm((p[2]-5.6)/2.6)), 10, angle=70))
    for a0, z0, z1 in ((0.4, 2.1, 5.2), (2.6, 2.6, 6.2), (4.6, 2.3, 7.0)): put([ball(on(z, a0+0.5*math.sin(z*1.7), b(z)*0.98), 0.03-0.0022*(z-2), GLO, None, 7, 5, layer='glow') for z in np.arange(z0, z1, 0.42)])
    up = (0, 1, 0); skin = lambda p, u, a: mix(mix(INK, PLUM, sm(math.sin(a)*0.8+0.2)), '#8a5fd0', 0.35*sm((math.sin(a*5+u*22)-0.5)/0.4))
    put(loft([(0, 0, 0.66), (0, 0.05, 0.92), (0, 0.1, 1.22), (0, 0.17, 1.5), (0, 0.2, 1.68)], [(0.17, 0.17, 0.17), (0.3, 0.3, 0.28), (0.37, 0.34, 0.24), (0.32, 0.22, 0.08), (0.2, 0.09, 0.03)], skin, None, 18, 20, up=up, angle=70), at=1.2)
    put(loft([(0, -0.14, 0.98), (0, -0.25, 1.26), (0, -0.28, 1.52), (0, -0.2, 1.68)], [(0.3, 0.09, 0.18), (0.31, 0.06, 0.13), (0.23, 0.05, 0.08), (0.06, 0.03, 0.03)], lambda p, u, a: mix(skin(p, u, a), '#c23a8c', sm((math.sin(a)-0.25)/0.2)), None, 18, 14, up=up, angle=70), at=1.2)
    for s in (1, -1):
        for k in range(6): u = k/5; L = (0.2, 0.13, 0.24, 0.14, 0.18, 0.1)[k]; x = s*(0.33-0.21*u*u); z = 1.26+0.38*u; put([lathe([(0.024, 0), (0.013, -L*0.6), (0, -L)], '#d8fff6', (x, 0.05+0.08*u, z), (PI/2, 0, 0), 5), lathe([(0.024, 0), (0.013, L*0.6), (0, L*0.95)], '#d8fff6', (x*0.92, -0.22, z+0.03), (-PI/2, 0, 0), 5)], at=1.2)
        put(ball((s*0.27, 0.26, 1.36), 0.085, '#0a0818', None, 12, 8), ball((s*0.305, 0.285, 1.385), 0.056, GLO, None, 10, 7, layer='glow'), at=1.2)
        put([blade([(s*0.28, 0.02*k, 1.06), (s*0.5, 0.05+0.1*k, 0.92), (s*(0.7-0.06*abs(k)), 0.05+0.22*k, 0.62)], [0.05, 0.12, 0.0], (0, 1, 0.2), lambda p, u, v: mix(PLUM, '#54d8d0', sm(u*1.1)), None, 0.024, 8, 4) for k in (-1, 0, 1)], at=1.0)
    lamp = [(0, 0.34, 1.12), (0, 0.62, 1.34), (0, 0.72, 1.72), (0, 0.6, 2.06), (0, 0.44, 2.16)]; put(loft(lamp, [0.045, 0.032, 0.024, 0.02, 0.022], PLUM, None, 7, 20), lathe([(0.03, 0.0), (0.09, 0.05), (0.1, 0.1), (0.05, 0.12)], '#8a5fd0', (0, 0.44, 2.2), (PI, 0, 0), 9), ball((0, 0.44, 2.03), (0.12, 0.12, 0.14), '#a8fff0', None, 14, 9, layer='glow'), at=1.4)
    put([blade([(0, 0.32-0.03*k, 1.1-0.12*k), (0, 0.46+0.03*k, 0.98-0.12*k), (0, 0.58, 0.74-0.14*k)], [0.07, 0.06, 0.0], (1, 0, 0), lambda p, u, v: mix(PLUM, '#54d8d0', u), None, 0.024, 6, 3) for k in range(3)], at=1.0)
    put(tubez([(0.13, -1.26), (0.165, -1.16), (0.172, -0.3), (0.168, 0.66)], lambda p, *a: mix(INK, '#2a2056', 0.5+0.5*math.sin(p[2]*30)), 12))
    for q in range(3):  # three arms round the grip, suckers outward
        T = [on(0.62-1.72*t, q*TAU/3+TAU*1.1*t, 0.19) for t in np.linspace(0, 1, 16)]+[on(-1.28, q*TAU/3+TAU*1.2, 0.3), on(-1.5, q*TAU/3+TAU*1.32, 0.36), on(-1.52, q*TAU/3+TAU*1.45, 0.24)]
        put(loft(T, [0.062, 0.054, 0.045, 0.034, 0.012], lambda p, u, v: mix(PLUM, '#a07af0', sm(math.sin(v)*0.7+0.1)), None, 7, 46)); put([ball(on(0.62-1.72*t, q*TAU/3+TAU*1.1*t, 0.242-0.01*t), 0.019, '#ffc4ee', None, 6, 4) for t in np.linspace(0.05, 0.95, 13)])
    put(ball((0, 0, -1.4), (0.15, 0.15, 0.17), '#a8fff0', None, 14, 9, layer='glow')); put(seat('#5a3fa0', 0.075)); guides(put, b, '#8a5fd0', '#2fa8b8', first=2.7, thick=0.03, more=lambda z, r, rr: ball((0, -r-rr*1.98, z), rr*0.24, GLO, None, 7, 5, layer='glow'))
@reel('Abyssal')
def abyssal_reel():
    def arm(a, i): P = [V(-0.27-0.03*math.sin(t*5), math.sin(a+1.2*t)*(0.17+0.29*t), math.cos(a+1.2*t)*(0.17+0.29*t)) for t in np.linspace(0, 1, 7)]; return loft(P, [0.045, 0.038, 0.012], lambda p, u, v: mix('#8a5fd0', PLUM, u), None, 6, 13)
    return [drum('#8a5fd0', INK, GLO, '#5a3fa0', '#c23a8c'), lathe([(0, -0.03), (0.38, -0.03), (0.43, 0), (0.38, 0.04), (0, 0.04)], lambda p: mix(INK, '#2a2056', sm(math.hypot(p[1], p[2])/0.4)), (-0.245, 0, 0), X, 20), ringof(8, arm), cat_eye((-0.26, 0, 0), 0.15, (-1, 0, 0), (0, 0, 1), '#54ffe0', '#0a0818', '#d8fff6', '#2a2056')]
ALL = {k: f for k, f in rods.ALL.items() if k.split('_')[1] in NEW}

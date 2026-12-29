# Sculpted water for the biggest bodies (V4.2): a crown of heavy tongues that is low towards the lens (-Y), and the column that
# answers from the middle. Radius about 1, foot on z = 0. The game stretches both and lets them fall back.
import math, numpy as np
from kit import *
ALL = {}
def reg(name):
    def d(f): ALL[name] = lambda: f(name); return f
    return d
TAU = 2*math.pi
DEEP, MID, PALE, FOAM = '#2FB7D6', '#7FDDEE', '#D6F6FC', '#FFFFFF'
def water(z, top, inner=0.0): t = z/max(top, 1e-3); return mix(mix(mix(DEEP, MID, sm(t*2.4)), PALE, sm((t-0.28)/0.4)), FOAM, sm((t-0.62)/0.3))*(1-0.1*inner)
@reg('FxCrest')
def crest(n):
    rng = np.random.RandomState(7); N, A, T = 13, 130, 9; tips = []
    for i in range(N):
        a = TAU*(i+0.5)/N+rng.uniform(-0.09, 0.09); back = 0.5-0.5*math.cos(a+math.pi/2+0*TAU)
        tips.append((a, (0.62+0.5*rng.uniform(0.2, 1))*(0.46+0.62*back), rng.uniform(0.105, 0.15), rng.uniform(-0.25, 0.25)))
    def height(a):
        h = 0.17+0.05*math.sin(5*a+1)
        for c, H, w, _ in tips: d = (a-c+math.pi) % TAU-math.pi; h = max(h, 0.17+(H-0.17)*math.exp(-(abs(d)/w)**1.7))
        return h
    def lean(a):
        return sum(l*math.exp(-(((a-c+math.pi) % TAU-math.pi)/w)**2) for c, _, w, l in tips)
    VV, C, F = [], [], []; row = 2*T
    for i in range(A):
        a = TAU*i/A; h = height(a); k = lean(a)
        for side in (0, 1):
            for j in range(T):
                t = j/(T-1) if side == 0 else 1-j/(T-1); r = 0.7+0.07*math.sin(3*a)+0.10*t+0.34*t*t*min(1.2, h); thick = 0.17*(1-t)**0.8+0.028; z = h*(1-(1-t)**1.35) if t < 1 else h
                r += (thick/2 if side == 0 else -thick/2); aa = a+k*t*t*0.5; VV.append((r*math.cos(aa), r*math.sin(aa), z)); C.append(water(z, max(h, 0.45), side))
    for i in range(A):
        for j in range(row): b = ((i+1) % A)*row; F.append((i*row+j, b+j, b+(j+1) % row, i*row+(j+1) % row))
    m = Model(n); p = Part(VV, F, C, None, 'body', False, 80); p.fix = True; m.add(p)
    for c, H, w, l in tips:  # every tongue ends in a heavy drop, and lets a few go
        aa = c+l*0.5; R = 0.80+0.34*min(1.2, H)+0.02; d = V(math.cos(aa), math.sin(aa), 0); at = d*R+V(0, 0, H)
        m.add(ball(at+V(0, 0, 0.03), (0.075, 0.075, 0.09), FOAM, None, 10, 7)); m.add(ball(at+d*0.17+V(0, 0, 0.17+0.1*rng.rand()), 0.052, FOAM, None, 8, 6))
        if H > 0.75: m.add(ball(at+d*0.32+V(rng.uniform(-0.1, 0.1), rng.uniform(-0.1, 0.1), 0.3), 0.036, FOAM, None, 7, 5))
    m.view = [(V(0, 0, 0.45), 1.5, 0, 12)]; return m
@reg('FxPlume')
def plume(n):  # a fan of eleven jets that part as they rise, each thrown its own way
    m = Model(n); rng = np.random.RandomState(4)
    for i in range(11):
        inner = i < 4; a = TAU*i/4+0.5 if inner else TAU*(i-4)/7+0.2+rng.uniform(-0.15, 0.15); H = rng.uniform(1.35, 1.8) if inner else rng.uniform(0.75, 1.2); out = rng.uniform(0.16, 0.34) if inner else rng.uniform(0.6, 0.86)
        d = V(math.cos(a), math.sin(a), 0); r0 = 0.12 if inner else 0.26; pts = [d*r0*0.6+V(0, 0, -0.05), d*(r0+out*0.16)+V(0, 0, H*0.36), d*(r0+out*0.5)+V(0, 0, H*0.74), d*(r0+out)+V(0, 0, H)]
        w = 0.15 if inner else 0.12
        m.add(loft(pts, [(w*1.25, w, w), (w, w*0.72, w*0.72), (w*0.62, w*0.42, w*0.42), (0.02, 0.014, 0.014)], lambda q, *_: water(q[2], H*0.95), None, 10, 16))
        tip = pts[-1]
        for k in range(3 if inner else 2): m.add(ball(tip+d*(0.05+0.09*k)+V(rng.uniform(-0.05, 0.05), rng.uniform(-0.05, 0.05), 0.09+0.13*k), 0.062-0.014*k, FOAM, None, 9, 6))
    for i in range(9): a = TAU*i/9; m.add(ball((0.42*math.cos(a), 0.42*math.sin(a), 0.03), (0.22, 0.2, 0.11), mix(MID, PALE, 0.4+0.3*(i % 2)), None, 12, 7))
    m.view = [(V(0, 0, 0.9), 1.5, 20, 8)]; return m

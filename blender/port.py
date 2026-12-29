# The harbour: water that behaves like water, the quay, the two shores that close the bay, houses on stilts, boats and the garden
# between the lagoons. Same space as the rest: Blender front -Y, 1 unit = 1 stud, origin on the ground or the waterline.
import math, numpy as np
from kit import *
from gear import M, lit
TAU = math.tau; ALL = {}
def reg(name):
    def d(f): ALL[name] = lambda: f(name); return f
    return d
# -- water ------------------------------------------------------------------------------------------------------------------------------
def polar(R, A, f): return [(r*math.cos(a)*f(r, a)[0], r*math.sin(a)*f(r, a)[0], f(r, a)[1]) for r in R for a in A]
@reg('FxSwell')
def swell(n):  # a hill of water with no rim: flat where it meets the river, water running off the top
    k = 48; A = [TAU*i/k for i in range(k)]; R = np.linspace(0, 1, 11)[1:]
    def f(r, a): return (1+0.05*math.sin(3*a+0.6)+0.03*math.sin(5*a), (0.5+0.5*math.cos(math.pi*r))**1.25-0.015*r)
    VV = [(0, 0, 1)]+polar(R, A, f); F = [(0, 1+i, 1+(i+1) % k) for i in range(k)]
    for j in range(len(R)-1): F += [(1+j*k+i, 1+(j+1)*k+i, 1+(j+1)*k+(i+1) % k, 1+j*k+(i+1) % k) for i in range(k)]
    C = [(1, 1, 1)]
    for j, r in enumerate(R):
        for i in range(k): s = (i*7 % 5 in (0, 2))*(0.35+0.65*math.sin(i*1.7)**2); C.append((0.74+0.26*s*max(0, math.sin(math.pi*min(1, r*1.25)))+0.1*(1-r),)*3)
    return M(n, Part(VV, F, np.clip(C, 0, 1), angle=180))
def arc(a0, a1, r, w, z=0.0, n=12, wob=0.0, ph=0.0):  # a flat strip of foam, pointed at both ends, seen from above
    VV, F = [], []
    for i in range(n+1):
        u = i/n; a = a0+(a1-a0)*u; h = w*max(0.03, math.sin(math.pi*u)**0.55)*(1+0.35*math.sin(u*9+ph)); q = r*(1+wob*math.sin(a*4+ph))
        VV += [((q-h)*math.cos(a), (q-h)*math.sin(a), z), ((q+h)*math.cos(a), (q+h)*math.sin(a), z)]
    F = [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(n)]; return Part(VV, F, np.ones((len(VV), 3)), angle=180)
@reg('FxSurge')
def surge(n):  # a wide ripple: a thin broken line of foam instead of a painted hoop
    g = np.random.RandomState(4); ps = []; a = 0.2
    for i in range(9): d = 0.34+0.42*g.rand(); ps.append(arc(a, a+d, 0.985-0.03*g.rand(), 0.011+0.009*g.rand(), 0, 14, 0.008, g.rand()*6)); a += d+0.05+0.13*g.rand()
    a = 0.7
    for i in range(6): d = 0.2+0.3*g.rand(); ps.append(arc(a, a+d, 0.9-0.03*g.rand(), 0.006+0.004*g.rand(), 0, 10, 0.01, g.rand()*6)); a += d+0.35+0.5*g.rand()
    return M(n, ps)
@reg('FxCollar')
def collar(n):  # foam that boils around a body standing in the river
    g = np.random.RandomState(9); ps = []
    for i in range(15): a = TAU*i/15+0.12*g.randn(); r = 0.96+0.05*g.randn(); s = 0.12+0.07*g.rand(); ps.append(ball((r*math.cos(a), r*math.sin(a), 0.01), (s*1.25, s*1.1, s*(0.55+0.5*g.rand())), lambda p: mix('#cfe4ee', '#ffffff', sm(p[2]*7)), None, 8, 6))
    for i in range(13): a = TAU*(i+0.4)/13+0.16*g.randn(); r = 1.16+0.07*g.rand(); s = 0.05+0.06*g.rand(); ps.append(ball((r*math.cos(a), r*math.sin(a), 0), (s*1.4, s*1.2, s*0.6), lambda p: mix('#d6e8f0', '#ffffff', sm(p[2]*12)), None, 7, 5))
    for i in range(5): a = TAU*i/5+0.5; ps.append(arc(a, a+0.7+0.3*g.rand(), 1.36+0.06*g.rand(), 0.022, 0.01, 10, 0.01, i))
    return M(n, ps)

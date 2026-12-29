# Acting for the Kite Serpent (light, quick, always riding a gust) and the Eclipse Leviathan (slow, silent, then the sun goes out).
import re, os, math
from serpent import *
from kit import V, norm
_W = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'src', 'shared', 'Weight.luau'), encoding='utf8').read()
def marks(k): return {a: float(v) for a, v in re.findall(r'(\w+) = (-?[\d.]+)', re.search(k+r' = \{(.*?)\}', _W).group(1))}
side = (('L', 1), ('R', -1))
def ahead(yaw=0.0, pitch=0.0): y, p = math.radians(yaw), math.radians(pitch); return V(math.sin(y)*math.cos(p), -math.cos(y)*math.cos(p), math.sin(p))
def go(yaw=0.0, pitch=0.0, rl=0.0): f = ahead(yaw, pitch); return dict(look=f, tip=rot(f, rl)@V(0, 0, 1))
def blink(t, *at): return max([bump(t, a, a+0.34, 0.42) for a in at] or [0])*1.15
class Body:  # everything that can act besides the spine; each call writes into the pose `a`
    def __init__(s, m): s.m = m; s.F = m.face; s.plane = {b: p for b, p in m.skin.P.items() if b.startswith(('WingA', 'WingB'))}; s.a = {}; s.fan = getattr(m, 'fanaxis', V(1, 0, 0))
    def new(s): s.a = {}; return s
    def put(s, b, R):
        if b in s.m.bi: s.a[b] = R
    def face(s, lid=0.0, yaw=0.0, pitch=0.0, brow=0.0, jaw=0.0, tongue=0.0):
        t = type('T', (), {})(); t.q = {}; t.l = {}; s.F.lids(t, lid); [s.put(b, np.array(q.to_matrix())) for b, q in t.q.items()]
        for x, g in side: s.put('Eye'+x, rot((0, 0, 1), yaw)@rot((1, 0, 0), pitch)); s.put('Brow'+x, rot((0, 1, 0), g*brow*0.7)@rot((1, 0, 0), brow))
        s.put('Jaw', rot((1, 0, 0), max(0, jaw))); [s.put(f'Tongue{i+1}', rot((1, 0, 0), -tongue*(0.4+0.5*i))) for i in range(3)]
    def wings(s, sweep=0.0, lift=0.0, fan=0.0, twist=0.0, cup=0.0, bank=0.0, rear=0.8):
        for nm, k in (('WingA', 1), ('WingB', rear)):
            for x, g in side:
                s.put(nm+x, rot((0, 1, 0), -g*(lift+g*bank)*k)@rot((0, 0, 1), g*sweep*k)@rot((1, 0, 0), twist*k))
                for j, w in enumerate((-1.0, 0.0, 1.0)): s.put(f'{nm}{j+1}{x}', rot(s.plane[nm+x], g*w*fan*k)); s.put(f'{nm}{j+1}t{x}', rot((0, 1, 0), g*cup*k*(1.2-0.3*j)))
    def frills(s, k, wave=0.0, t=0.0):
        for x, g in side:
            for i in range(5): s.put(f'Frill{i+1}{x}', rot((0, 0, 1), g*(k*(1-0.08*i)+wave*math.sin(TAU*t-i*0.55)))@rot((0, 1, 0), g*(-0.35*k)*(i-2)/2))
            for i in range(5): s.put(f'Mane{i+1}{x}', rot((0, 0, 1), g*(0.8*k+1.3*wave*math.sin(TAU*t-0.8-i*0.5)))@rot((0, 1, 0), g*(-0.3*k)*(i-1)/2))
            s.put('EarF'+x, rot((1, 0, 0), -0.5*k)@rot((0, 0, 1), g*0.45*k))
        for i in range(3): s.put(f'Crest{i+1}', rot((1, 0, 0), -(0.55*k)*(1-0.2*i)+0.5*wave*math.sin(TAU*t-i*0.7)))
    def tail(s, k, sway=0.0):
        n = V(0, 0, 1) if abs(s.fan[2]) < 0.5 else V(1, 0, 0)
        for i in range(3): q = (0.45+0.42*i)*k; s.put(f'TailU{i+1}', rot(s.fan, q)@rot(n, sway)); s.put(f'TailD{i+1}', rot(s.fan, -q)@rot(n, sway))
    def blades(s, k, flare=None):
        for j in range(1, 40): s.put(f'Fan{j}', rot((1, 0, 0), k))
        for x, g in side:
            for j in range(1, 7): s.put(f'Side{j}{x}', rot((0, 0, 1), g*(-k if flare is None else flare)))
    def halo(s, down, lean=0.0): s.put('Halo', rot((1, 0, 0), -down)); s.put('Eclipse', rot((1, 0, 0), 0.8*down+lean))  # down 0: right behind the horns, 75: laid along the neck
def author(m):
    S = Serpent(m, m.joints, m.backroot, [f'S{i+1}' for i in range(m.backroot)], {i: f'S{i+1}' for i in range(m.backroot, 20)}, m.chains, None); (kite if m.name == 'KiteSerpent' else eclipse)(m, S, Body(m))
def common(S, C, z):
    """Free swimming in one manner. z: T seconds per wave, yaw/growth of the wave along the body, carry of the neck, wing beat, temper."""
    T, Y, Gw, NP, WB, HD = z['T'], z['yaw'], z['grow'], z['neck'], z['wing'], z['halo']; up = lambda s, a: -a*(1-ease(s, 0.6, 4.6))+a*0.5*bump(s, 3.2, 8.5, 0.45); q = T/2.8
    def end(X, a=None, **k): return dict(pose=S.solve(X, **k), add=dict(C.a), **({} if a is None else {'air': a}))
    def idle(t):
        w = TAU*t/T; X = S.headings(lambda s: (0.65*Y+0.6*Gw*s)*math.sin(w-s*z['lag']), lambda s: up(s, NP)+0.55*Y*math.sin(w-s*0.36+0.9)); X[:, 2] += z['bob']*math.sin(w); g = bump(t, 0.4*T, 1.3*T, 0.3)-0.7*bump(t, 1.4*T, 1.95*T, 0.3); C.new().face(z['lid']+blink(t, *(x*T for x in z['blink'])), 9*g, 2*math.sin(w), 3*g, 2+2*math.sin(w)); C.wings(12+0.5*WB*math.sin(w), 0.7*WB*math.sin(w-0.6), 4*math.sin(w-0.9), 0.9*WB*math.cos(w)); C.frills(5+4*math.sin(w), 3, t/T); C.tail(8+6*math.sin(w-1.5), 8*math.sin(w-2.6)); C.blades(-4+4*math.sin(w)); C.halo(HD+3*math.sin(w-0.8)); return end(X, **go(17*g, 3*math.sin(w-0.7), 6*g))
    S.take('idle', T*2, True, idle)
    def cruise(t):
        W_ = T*z['go']; w = TAU*t/W_; X = S.headings(lambda s: (Y+Gw*s)*math.sin(w-s*z['lag']), lambda s: up(s, NP*0.45)+0.65*Y*math.sin(w-s*0.4+1.1)); C.new().face(0.1+z['lid']*0.5, 0, 0, -2, 0); C.wings(26+1.4*WB*math.sin(w), 1.5*WB*math.sin(w-0.5), 6*math.sin(w-1.0), 1.7*WB*math.cos(w)); C.frills(-4, 4, t/W_); C.tail(3, 12*math.sin(w-2.7)); C.blades(6); C.halo(HD+12+4*math.sin(w-1)); return end(X, **go(3*math.sin(w+0.4), 1.5*math.sin(w)), roll=lambda s: 5*math.sin(w-s*0.4))
    S.take('cruise', T*z['go'], True, cruise)
    def fast(t):
        W_ = T*z['rush']; w = TAU*t/W_; X = S.headings(lambda s: (0.55*Y+1.1*Gw*s)*math.sin(w-s*(z['lag']+0.12)), lambda s: up(s, 5)+4*math.sin(w-s*0.5+1.2)); C.new().face(0.3, 0, 0, -7, 0); C.wings(58+4*math.sin(w), -8, -14, 4*math.sin(w)); C.frills(-13, 2.5, t/W_); C.tail(-5, 16*math.sin(w-3)); C.blades(13); C.halo(72); return end(X, **go(2*math.sin(w), -2), roll=lambda s: 7*math.sin(w-s*0.5))
    S.take('fast', T*z['rush'], True, fast, fps=20)
    def turn(t):
        D = 2.2*z['turn']; t = t/z['turn']; X = S.headings(lambda s: -72*bump(t, 0.10+s*0.052, 1.25+s*0.052, 0.45)*(0.35+0.65*ease(s, 0, 5))+4*math.sin(TAU*t/1.1-s*0.4), lambda s: up(s, 12)); h = bump(t, 0, 1.25, 0.4); C.new().face(blink(t, 1.55), 16*bump(t, 0, 0.8, 0.4), 0, 4*h, 3*h); C.wings(16-10*h, 20*h, 10*h, -12*h, 0, 14*h); C.frills(9*h, 2, t); C.tail(14*bump(t, 0.9, 2.1, 0.4)); C.blades(-5*h); C.halo(HD+14*h); return end(X, **go(46*bump(t, 0, 1.15, 0.4), 3*h, 15*h), roll=lambda s: -z['bank']*bump(t, 0.12+s*0.05, 1.3+s*0.05, 0.4))
    S.take('turn', 2.2*z['turn'], False, turn, fps=20)
    def startle(t):
        k = lin(t, (0, 0), (0.12, 1), (0.5, 0.7), (1.2, 0)); X = S.headings(lambda s: 26*k*math.sin(s*0.8)*(1-ease(s, 9, 16)), lambda s: up(s, 22+34*k)); X[:, 1] += 0.9*k; C.new().face(-0.4*k+blink(t, 0.9), 0, 0, 11*k, 15*k); C.wings(5-18*k, 22*k, 14*k, -10*k); C.frills(32*k); C.tail(24*k); C.blades(-20*k); C.halo(HD-18*k); return end(X, **go(0, 7*k))
    S.take('startle', 1.2, False, startle, fps=20)
    def bite(t):
        k = lin(t, (0, 0), (0.3, -1), (0.42, 1.15), (0.56, 0.8), (1.1, 0)); X = S.headings(lambda s: -30*min(0, k)*math.sin(s*0.95+0.4)*(1-ease(s, 6, 10)), lambda s: up(s, 18-16*k)); X[:, 1] -= 1.5*max(0, k)-0.6*min(0, k); C.new().face(0.45*bump(t, 0.3, 0.8)-0.2*bump(t, 0, 0.32), 0, 5*max(0, k), -8*abs(k), lin(t, (0.1, 0), (0.34, 34), (0.44, 0), (0.6, 3), (0.9, 0))); C.wings(14-16*k, -10*min(0, k), 8*-min(0, k)); C.frills(lin(t, (0, 0), (0.3, 24), (0.45, -10), (0.8, 6), (1.1, 0))); C.tail(14*max(0, k)); C.blades(-8*k); C.halo(HD+20*max(0, k)); return end(X, **go(0, -8*k))
    S.take('bite', 1.2, False, bite, fps=30)
    def struggle(t):
        W_ = z['pull']; w = TAU*t/W_; y = math.sin(w+0.5); X = S.headings(lambda s: 40*math.sin(w-s*0.36)*(0.55+0.45*ease(s, 0, 6))+13*math.sin(2*w-s*0.7), lambda s: up(s, 24+16*math.sin(w+0.8))+10*math.sin(2*w-s*0.5)); C.new().face(0.25, -14*y, 0, -10, 13+11*math.sin(2*w+0.6), 5); C.wings(18+18*math.sin(2*w), 16*math.sin(2*w-0.7), 9*math.sin(2*w-1), 12*y); C.frills(14+9*math.sin(2*w), 4, 2*t/W_); C.tail(16, 22*math.sin(w-2.8)); C.blades(-8+6*math.sin(2*w)); C.halo(45+10*math.sin(2*w-1)); return end(X, **go(34*y, 10*math.sin(2*w), 18*math.sin(w-0.4)), roll=lambda s: 22*math.sin(w-s*0.36-0.5))
    S.take('struggle', z['pull'], True, struggle, fps=20, stiff=1.2)
    arc = Line([(0, 30, -6), (0, 22, -6.5), (0.3, 16, -5), (0.3, 11, -1.2), (0, 7, 3.6), (-0.4, 2.5, 6.6), (-0.5, -2, 7.2), (-0.2, -6.5, 5.2), (0.2, -10, 1.4), (0.4, -12.5, -3), (0.4, -15, -6), (0.2, -20, -7), (0, -34, -7)])
    def jump(t):
        D = z['leap']; u = t/D; t = u*2.8; h = 24.5+u*33.0-1.2*math.sin(TAU*u); X = S.follow(arc, h); d = norm(arc.at(h+0.6)-arc.at(h-0.2)); air = bump(t, 0.2, 2.6, 0.2); C.new().face(-0.2*air+0.8*bump(t, 1.5, 2.1), 0, 4, 5*air, 10*bump(t, 0.45, 1.35, 0.4)); C.wings(lin(t, (0.2, 55), (0.75, -6), (1.5, 4), (2.1, 55)), 12*air, 13*bump(t, 0.4, 1.9, 0.3), 0, 6*air); C.frills(lin(t, (0.2, -12), (0.7, 22), (1.5, 6), (1.9, -12))); C.tail(24*bump(t, 1.2, 2.7, 0.3)); C.blades(-10*air); C.halo(60-50*bump(t, 0.5, 1.7, 0.35)); return end(X, air, look=d, roll=lambda s: z['twirl']*bump(t, 0.35+s*0.045, 1.5+s*0.045, 0.5), tip=norm(V(0, 0.001, 0)+np.cross(np.cross(d, V(0, 0, 1)), d)))
    S.take('jump', z['leap'], False, jump, fps=30)
    rise = Line([(0, 20, -8), (0.4, 14, -8), (0.6, 8.5, -7), (0.4, 4, -5), (0, 1.4, -1.8), (0, 0.6, 1.4), (0, 0.8, 4.4), (0, 0.7, 7.4), (0, -0.4, 10), (0, -2.8, 11.4), (0, -6, 10.8)]); u0 = rise.len
    def breach(t):
        D = z['rear']; t = t*3.0/D; h = lin(t, (0, u0-15.5), (1.05, u0-2.2), (1.7, u0-2.6), (3.0, u0-9.5)); f = ease(t, 1.6, 2.9); X = S.follow(rise, h); X = X+np.clip(1-S.s/9, 0, 1)[:, None]*f*V(0, -3.6, -1.6); d = norm(ahead(0, lin(t, (0, 72), (0.8, 58), (1.35, 12), (1.9, -6), (3, -14)))); o = bump(t, 0.55, 2.5, 0.28); C.new().face(-0.25*o+blink(t, 2.2), 0, -4*o, 8*o, 30*bump(t, 0.8, 1.75, 0.35), 8*o); C.wings(lin(t, (0.4, 58), (1.05, -14), (1.9, 0), (2.8, 40)), lin(t, (0.4, -10), (1.05, 34), (1.8, 16), (2.8, -6)), 16*o, 0, -8*o); C.frills(34*o); C.tail(10); C.blades(-20*o); C.halo(70*(1-o)); return end(X, bump(t, 0.2, 2.8, 0.15), look=d, tip=V(0, 0.4, 1))
    S.take('breach', z['rear'], False, breach, fps=30)
    down = Line([(0, 14, 0), (0, 8, 0.1), (0, 2, 0.6), (0, -2, 2.0), (0, -5.0, 2.6), (0, -8, 0.6), (0, -10.5, -3), (0, -14, -5), (0, -22, -5), (0, -40, -4)])
    def land(t):
        k = ease(t, 0, 1.9); h = 19.5+13.5*k; X = S.follow(down, h); e = ease(t, 1.15, 2.3); Z = S.headings(lambda s: (0.65*Y+0.6*Gw*s)*math.sin(TAU*t/T-s*z['lag']), lambda s: up(s, NP)); Z[:, 1] -= 9*(1-e); X = X*(1-e)+Z*e; S.back_dir = None; d = norm(down.at(h+0.5)-down.at(h-0.3)); d = norm(d*(1-e)+ahead(0, 4)*e); C.new().face(0.9*bump(t, 0.2, 0.9)+blink(t, 1.7), 0, 0, 2, 6*bump(t, 1.4, 2.0)); C.wings(lin(t, (0, 5), (0.35, 50), (1.3, 40), (2.2, 12)), lin(t, (0, 18), (0.4, -5), (1.5, 8), (2.2, 0)), 9*bump(t, 1.2, 2.2)); C.frills(lin(t, (0, 14), (0.3, -14), (1.4, 16), (2.2, 5))); C.tail(24*bump(t, 0.7, 1.9, 0.4)); C.blades(6*(1-e)); C.halo(70-(70-HD)*e); return end(X, 1-ease(t, 0.3, 0.8), look=d)
    S.take('land', 2.3, False, land, fps=20)
    def approach(t):
        w = TAU*t/(1.8*q); D = 3.6*q; k = bump(t, 0.14*D, 0.9*D, 0.3); X = S.headings(lambda s: (0.55*Y+0.65*Gw*s)*math.sin(w-s*z['lag'])*(1-0.6*k), lambda s: up(s, NP-0.45*NP*k)); X[:, 1] -= 0.8*k; C.new().face(-0.25*k, 0, 0, 7*k, 5*k*max(0, math.sin(TAU*t*1.7/q))); C.wings(20-10*k, 0, 6*k, 8*math.sin(w)); C.frills(11*k, 4, t/D*2); C.tail(6, 7*math.sin(w-2)); C.blades(-5*k); C.halo(HD+10*k); return end(X, **go(0, 2*math.sin(TAU*t*1.7/q)*k, 13*bump(t, 0.33*D, 0.75*D, 0.35)))
    S.take('approach', 3.6*q, True, approach)
    def recover(t):
        k = lin(t, (0, 0), (0.2, 1), (0.8, 0.4), (1.7, 0)); sh = bump(t, 0.35, 1.35, 0.3); X = S.headings(lambda s: 17*sh*math.sin(TAU*2.1*t-s*0.9)*(1-ease(s, 5, 12)), lambda s: up(s, NP+22*k)); C.new().face(0.7*sh, 0, 0, -5*k, 12*bump(t, 0.15, 0.7)); C.wings(14, 14*k, 8*k); C.frills(22*k+8*sh*math.sin(TAU*4.2*t)); C.tail(10*k); C.blades(-10*k); C.halo(HD+20*k); return end(X, **go(18*sh*math.sin(TAU*2.1*t+0.5), 6*k, 16*sh*math.sin(TAU*2.1*t)))
    S.take('recover', 1.8, False, recover, fps=20)
    return up, end
def mixw(A, B, k): return {b: turnmix(A.get(b, np.eye(3)), B.get(b, np.eye(3)), k) for b in {*A, *B}}
# ---- Kite Serpent ------------------------------------------------------------------------------------------------------
def kite(m, S, C):
    T = 1.9; up, end = common(S, C, dict(T=T, yaw=11, grow=1.45, lag=0.47, neck=24, wing=11, halo=0, bob=0.26, lid=0.0, blink=(0.3, 1.32, 1.5), go=0.84, rush=0.42, turn=0.72, bank=34, pull=1.5, leap=1.9, rear=2.1, twirl=150))
    def lagoon(t):  # draws a lazy figure eight with its own body; every so often a gust lifts one side
        D = 7.6; w = TAU*t/D; b = TAU*t/T; g = bump(t, 0.8, 2.8, 0.3)-bump(t, 4.4, 6.6, 0.3); X = S.headings(lambda s: 62*math.sin(s*0.42+0.4+0.5*math.sin(w))+8*math.sin(b-s*0.45), lambda s: up(s, 34)+6*math.sin(b-s*0.4)); X = X-X.mean(0)*V(1, 1, 0); C.new().face(blink(t, 0.5, 3.4, 3.8, 7.0), 14*g, 0, 5*abs(g), 2+2*math.sin(b)); C.wings(14+8*math.sin(b), 8*math.sin(b-0.7)+14*bump(t, 2.6, 3.8, 0.4), 6*math.sin(b), 12*math.cos(b), 0, 10*g); C.frills(6+5*math.sin(b), 5, t/T); C.tail(12+10*math.sin(w), 10*math.sin(b-1)); C.blades(-6+5*math.sin(b)); return end(X, **go(34*g-14, 5+4*math.sin(b), 12*g))
    S.take('lagoon', 7.6, True, lagoon)
    def signature(t):  # rides its own ribbon: the wave stands still in the air while the body slides through it, then a corkscrew
        k = bump(t, 0.15, 4.6, 0.22); w = TAU*t/1.55; X = S.headings(lambda s: 40*k*math.sin(w-s*0.55)*ease(s, 0, 4)+(1-k)*8*math.sin(TAU*t/T-s*0.47), lambda s: up(s, 24)+38*k*math.cos(w-s*0.55)*ease(s, 0, 4)); X[:, 2] += 1.5*k; r = 360*ease(t, 2.2, 3.7); C.new().face(-0.15*k+blink(t, 0.5, 4.2), 0, 0, 7*k, 12*bump(t, 2.1, 3.5, 0.3), 4*k); C.wings(8+6*math.sin(w), 18*math.sin(w), 14*k, 20*math.cos(w)); C.frills(20*k, 6, t/1.55); C.tail(26*k, 16*math.sin(w-3)); C.blades(-14*k); return end(X, 0.6*k, **go(10*math.sin(w), 12*k*math.cos(w), 14*math.sin(w)), roll=lambda s: 360*ease(t, 2.0+s*0.05, 3.3+s*0.05))
    S.take('signature', 4.8, False, signature, fps=30)
    K = marks('heavy'); li, br, me, fa, re_, dn = (K[k] for k in ('lift', 'breach', 'meet', 'fall', 'rest', 'done'))
    def still(t): b = TAU*t/2.0; C.wings(8+5*math.sin(b), 16+7*math.sin(b-0.6), 9+4*math.sin(b-1), 9*math.cos(b), -3); C.frills(9+4*math.sin(b), 5, t/2); C.tail(18+6*math.sin(b), 9*math.sin(b-1.2)); C.blades(-9+4*math.sin(b))
    coil = lambda t: S.headings(lambda s: 78*math.sin(s*0.40+0.15)*ease(s, 0.4, 5)+9*math.sin(TAU*t/2.0-s*0.45), lambda s: up(s, 46)+26*math.sin(s*0.42-0.9)*ease(s, 4, 9)+5*math.sin(TAU*t/2.0-s*0.4))
    def reveal(t):  # comes out like a kite taking the wind: whip up, wings catch, one roll, hangs on its own ribbon
        lash = math.exp(-1.7*max(0, t-br))*ease(t, li, br); A = S.headings(lambda s: 44*lash*math.sin(TAU*(t-br)*1.45-s*0.55)+6*math.sin(TAU*t*0.8-s*0.4), lambda s: up(s, 10)+24*lash*math.cos(TAU*(t-br)*1.45-s*0.5)-14*bump(t, me, re_, 0.4)*ease(s, 3, 9)); A = A-A.mean(0)*V(0.7, 0.4, 0.7); Z = coil(t-dn); Z = Z-Z.mean(0)*V(0.8, 0.5, 0.6); k = np.array([ease(x, me+0.05, re_+0.1) for x in t-S.s*0.022])[:, None]; X = A*(1-k)+Z*k; bd = S.back_dir; o = bump(t, br+0.08, re_, 0.3); C.new().face(0.9*(1-ease(t, br-0.12, br+0.1))-0.3*o+1.1*bump(t, re_+0.1, re_+0.55, 0.42), 6*ease(t, fa, re_), 4*ease(t, fa, re_), 9*o, 24*bump(t, br, fa, 0.35)+3, 8*o); C.wings(lin(t, (li, 58), (br+0.05, 40), (me-0.08, -14), (fa, 0), (re_, 8)), lin(t, (li, -8), (br, 0), (me-0.05, 36), (fa+0.12, 14), (re_, 18)), 16*o, lin(t, (br, 0), (me, -22), (fa+0.15, 14), (re_, 0)), lin(t, (br, 8), (me, -8), (re_, -3))); C.frills(lin(t, (li, -14), (br, -4), (me, 34), (fa, 20), (re_, 9)), 4*o, t*2.5); C.tail(lin(t, (br, -6), (me, 8), (fa, 30), (re_, 18))); C.blades(lin(t, (li, 10), (br, 2), (me, -20), (re_, -9))); a0 = dict(C.a); face = {b: r for b, r in a0.items() if b.startswith(('Lid', 'Eye', 'Brow', 'Jaw', 'Ton'))}; C.new(); still(t-dn); C.a = {**mixw({b: r for b, r in a0.items() if b not in face}, C.a, ease(t, re_-0.1, dn)), **face}; S.back_dir = bd
        return end(X, ease(t, li, br), **go(lin(t, (li, 0), (br, 16), (me, -10), (re_, 8)), lin(t, (li, 6), (br, 14), (me, 10), (fa, -6), (re_, -12), (dn, -9)), 12*bump(t, br, fa, 0.4)), roll=lambda s: 360*ease(t, br+0.04+s*0.016, fa+0.02+s*0.016), neck=0.55)
    S.take('reveal_heavy', dn+1.1, False, reveal, fps=30)
    def cradle(t): X = coil(t); X = X-X.mean(0)*V(0.8, 0.5, 0.6); b = TAU*t/4; C.new().face(0.05+blink(t, 1.1, 3.0, 3.35), 6+8*bump(t, 1.5, 2.9, 0.3), 4, 3*bump(t, 1.5, 2.9, 0.3), 3+2*math.sin(2*b)); still(t); return end(X, 1.0, **go(8+12*bump(t, 1.5, 3.0, 0.35), -9+3*math.sin(2*b), -4+7*math.sin(b)), neck=0.55)
    S.take('cradle', 4.0, True, cradle)
# ---- Eclipse Leviathan --------------------------------------------------------------------------------------------------
HOLD = [(0, -0.9, 6.3), (0, 0.25, 6.0), (0, 1.15, 4.8), (0, 1.2, 3.2), (-0.05, 0.6, 1.6), (-0.3, 0.5, 0.0), (-0.9, 1.6, -1.1), (-1.5, 3.3, -0.7), (-1.6, 4.8, 0.55), (-1.15, 6.2, 0.3), (-0.4, 7.5, -0.9), (0.35, 8.8, -0.9), (0.8, 9.8, 0.3), (1.0, 10.3, 1.9), (1.05, 10.45, 3.4)]
def eclipse(m, S, C):
    T = 3.5; up, end = common(S, C, dict(T=T, yaw=7.5, grow=1.0, lag=0.38, neck=34, wing=6, halo=8, bob=0.12, lid=0.16, blink=(0.55, 1.6), go=0.94, rush=0.36, turn=1.25, bank=14, pull=2.8, leap=3.4, rear=3.6, twirl=10)); s = S.s; b2 = lambda t: TAU*t/4.2
    def lagoon(t):  # lies in a crescent, all but still; only the sun behind the horns drifts, and three small eyes keep the watch
        D = 10.5; w = TAU*t/D; b = TAU*t/T; g = bump(t, 1.2, 4.6, 0.25)-bump(t, 6.0, 9.6, 0.25); X = S.headings(lambda s: 11.5*s-95+5*math.sin(b-s*0.36), lambda s: up(s, 46+3*math.sin(b))+2*math.sin(b-s*0.4)); X = X-X.mean(0)*V(1, 1, 0); C.new().face(0.32+blink(t, 1.0, 5.4, 9.8), 12*g, 0, 0, 2+2*math.sin(b)); C.wings(20+6*math.sin(b), 5*math.sin(b-0.8), 5*math.sin(b-1.2), 5*math.cos(b)); C.frills(4+5*math.sin(b), 2.5, t/T); C.tail(10+10*bump(t, 4, 7, 0.4), 6*math.sin(b-1)); C.blades(-4+4*math.sin(b)); C.halo(6+7*math.sin(w), 0); return end(X, **go(-42+26*g, 3+3*math.sin(b-0.6), 6*g))
    S.take('lagoon', 10.5, True, lagoon)
    def signature(t):  # closes a ring around the light: the coil shuts, the sun sets behind the neck, rises again in the middle
        k = bump(t, 0.3, 7.2, 0.28); X = S.headings(lambda s: 24.5*k*(s-S.s[S.r])+(1-k)*7*math.sin(TAU*t/T-s*0.38)+40*k*math.sin(TAU*(t-0.5)/7.4), lambda s: up(s, 34+36*k)+k*4*math.sin(TAU*t/2.4-s*0.6)); X = X-X[5:].mean(0)*V(1, 1, 0)*k; o = bump(t, 2.9, 6.3, 0.28); hide = bump(t, 0.6, 3.6, 0.35); C.new().face(1.05*bump(t, 1.0, 3.2, 0.3)-0.22*o+blink(t, 6.2), 0, -3*o, 5*o, 14*bump(t, 3.4, 4.6, 0.4), 4*o); C.wings(14-20*o, 32*o, 16*o, 0, -6*o); C.frills(30*o+3, 2, t/2); C.tail(24*o, 8*math.sin(TAU*t/3)); C.blades(-18*o); C.halo(8+68*hide-10*o); return end(X, 0.4*o, **go(-30*k+16*bump(t, 4.4, 6.6, 0.4), 16*o-12*hide, 0))
    S.take('signature', 7.4, False, signature, fps=20)
    K = marks('EclipseLeviathan'); li, br, me, fa, re_, dn = (K[k] for k in ('lift', 'breach', 'meet', 'fall', 'rest', 'done')); HX = Line(HOLD).at(s)
    way = Line([(-6, 30, -9), (-4.6, 22, -8), (-3.4, 15.5, -5.2), (-2.4, 11.8, -0.8), (-1.9, 9.2, 0.9), (-1.7, 6.6, -0.9), (-2.3, 3.6, -2.6), (-2.6, 1.2, -1.6), (-2.0, 0.0, 0.8), (-0.9, 0.6, 3.0), (0.1, 1.3, 4.9), (0.35, 0.8, 6.9), (0.2, -0.7, 7.9)]); L1 = way.len
    def held(t): S.back_dir = None; w = b2(t); X = HX.copy(); n = np.clip(1-s/7.5, 0, 1); X[:, 0] += 0.15*np.sin(w-s*0.36); X[:, 2] += 0.13*np.sin(w-s*0.3); X[:, 1] += 0.1*n*np.cos(w-s*0.35); return X
    def still(t): w = b2(t); C.wings(8+4*math.sin(w), 12+4*math.sin(w-0.7), 8+3*math.sin(w-1), 4*math.cos(w), -3); C.frills(8+4*math.sin(w), 2.5, t/2.1); C.tail(14+5*math.sin(w-1), 6*math.sin(w-1.4)); C.blades(-7+3*math.sin(w))
    def reveal(t):  # rises with closed eyes and no sun; the head ends its arc, the disc climbs in behind the horns, nothing moves; then it looks
        h = L1-lin(t, (0, 27.5), (li, 23.6), (li+0.5, 18.8), (br, 9.4), (me-0.3, 0.0), (dn, 0.0)); X = S.follow(way, h); k = np.array([ease(x, fa, re_) for x in t-s*0.03])[:, None]; hush = ease(t, me-0.15, me+0.1)*(1-ease(t, fa-0.1, fa+0.2)); X = X*(1-k)+held(t-dn)*k; sun = ease(t, me-0.75, me+0.05); see = ease(t, me+0.18, me+0.42); roar = bump(t, me+0.42, fa+0.35, 0.3); bow = ease(t, fa, re_)
        C.new().face(1.08*(1-see)-0.34*bump(t, me+0.2, fa+0.5, 0.3)+1.08*bump(t, re_+0.15, re_+0.9, 0.42)+0.2*bow, 5*bow, 8*bow, 6*roar-3*bow, 27*roar+2*bow, 7*roar); C.wings(lin(t, (br, 62), (me-0.6, 52), (me+0.05, -8), (me+0.45, -22), (fa+0.2, -6), (re_, 8)), lin(t, (br, -8), (me-0.6, 2), (me+0.05, 30), (me+0.45, 44), (fa+0.3, 22), (re_, 12)), lin(t, (br, -14), (me-0.5, -6), (me+0.4, 20), (re_, 8)), 0, lin(t, (me-0.4, 10), (me+0.4, -10), (re_, -3))); C.frills(lin(t, (li, -12), (br, 0), (me-0.3, 6), (me+0.5, 36), (fa+0.2, 20), (re_, 8)), 2*roar, t*5); C.tail(lin(t, (br, 0), (fa, 26), (re_, 14))); C.blades(lin(t, (li, 9), (br, 2), (me+0.45, -22), (re_, -7))); a0 = dict(C.a); face = {b: r for b, r in a0.items() if b.startswith(('Lid', 'Eye', 'Brow', 'Jaw', 'Ton'))}; C.new(); still(t-dn); C.a = {**mixw({b: r for b, r in a0.items() if b not in face}, C.a, ease(t, re_-0.2, dn)), **face}; C.halo(78*(1-sun)+4*bow+3*math.sin(b2(t-dn))*bow)
        return end(X, ease(t, li, br+0.2), **go(lin(t, (li, 30), (br, -24), (me-0.3, -12), (me, 0), (re_, -5), (dn, -5)), lin(t, (0, 4), (li, 24), (br, 50), (me-0.5, 38), (me-0.02, -9), (fa, -13), (fa+0.4, -8), (re_, -18), (dn, -15)), -7*bump(t, br, me, 0.4)+6*bow), neck=0.55)
    S.take('reveal_giant', dn+1.1, False, reveal, fps=30)
    def cradle(t): D = 4.2; w = b2(t); C.new().face(0.22+blink(t, 1.9), -5-4*bump(t, 1.6, 3.2, 0.3), 8, -3, 2+math.sin(w)); still(t); C.halo(4+3*math.sin(w)); return end(held(t), 1.0, **go(-5-6*bump(t, 1.6, 3.4, 0.35), -15+2*math.sin(w-0.5), 6-3*math.sin(w)), neck=0.55)
    S.take('cradle', 4.2, True, cradle)

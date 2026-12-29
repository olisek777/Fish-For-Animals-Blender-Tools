# Acting for the Crystal Leviathan. An old, unhurried ruler: the head decides, the body follows on the same track, and
# nothing soft moves before the thing that carries it. Times of the catch come from Weight.Own in the game source.
import re, os, math
from serpent import *
from kit import V, norm
_W = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'src', 'shared', 'Weight.luau'), encoding='utf8').read()
K = {a: float(v) for a, v in re.findall(r'(\w+) = (-?[\d.]+)', re.search(r'CrystalLeviathan = \{(.*?)\}', _W).group(1))}
HOLD = [(0, -0.9, 6.3), (0, 0.25, 6.0), (0, 1.15, 4.8), (0, 1.2, 3.2), (0.05, 0.6, 1.6), (0.25, 0.5, 0.0), (0.8, 1.6, -1.1), (1.35, 3.3, -0.7), (1.45, 4.8, 0.45), (1.05, 6.2, 0.25), (0.35, 7.5, -0.9), (-0.35, 8.8, -0.9), (-0.8, 9.8, 0.3), (-1.0, 10.3, 1.9), (-1.05, 10.45, 3.4)]
def author(m):
    B = [b[0] for b in m.bones]; S = Serpent(m, m.joints, m.backroot, [f'S{i+1}' for i in range(m.backroot)], {i: f'S{i+1}' for i in range(m.backroot, 20)}, m.chains, None); F = m.face; L = S.len; P2 = 2.8
    side = (('L', 1), ('R', -1)); Q = lambda q: np.array(q.to_matrix())
    def face(add, lid=0.0, yaw=0.0, pitch=0.0, brow=0.0, jaw=0.0, tongue=0.0):  # lid 1 shut, negative wide; brow + lifts
        class T:  # reuse the shared face controls
            pass
        t = T(); t.q = {}; t.l = {}
        F.lids(t, lid)
        for b, q in t.q.items(): add[b] = Q(q)
        for x, g in side: add['Eye'+x] = rot((0, 0, 1), yaw)@rot((1, 0, 0), pitch); add['Brow'+x] = rot((0, 1, 0), g*brow*0.7)@rot((1, 0, 0), brow)
        add['Jaw'] = rot((1, 0, 0), max(0, jaw))
        for i in range(3): add[f'Tongue{i+1}'] = rot((1, 0, 0), -tongue*(0.4+0.5*i))
    def wings(add, sweep=0.0, lift=0.0, fan=0.0, twist=0.0, cup=0.0, off=0.0, which='AB'):
        """sweep + back along the body, lift + up, fan + fingers apart, twist = angle of attack, cup = tips bend down"""
        for nm in which:
            k = 1 if nm == 'A' else 0.8
            for x, g in side:
                add[f'Wing{nm}{x}'] = rot((0, 1, 0), -g*lift*k)@rot((0, 0, 1), g*sweep*k)@rot((1, 0, 0), twist*k); n = S_plane[f'Wing{nm}{x}']
                for j, w in enumerate((-1.0, 0.0, 1.0)): add[f'Wing{nm}{j+1}{x}'] = rot(n, g*w*fan*k); add[f'Wing{nm}{j+1}t{x}'] = rot((0, 1, 0), g*cup*k*(1.2-0.3*j))
    S_plane = {b: p for b, p in m.skin.P.items() if b.startswith('Wing') and b[4] in 'AB'}
    def frills(add, k, wave=0.0, t=0.0):  # k + opens like gill plates
        for x, g in side:
            for i in range(5): add[f'Frill{i+1}{x}'] = rot((0, 0, 1), g*(k*(1-0.08*i)+wave*math.sin(TAU*t-i*0.55)))@rot((0, 1, 0), g*(-0.35*k)*(i-2)/2)
        for i in range(3): add[f'Crest{i+1}'] = rot((1, 0, 0), -(0.55*k)*(1-0.2*i)+0.5*wave*math.sin(TAU*t-i*0.7))
    def tailfan(add, k, sway=0.0):
        for i in range(3): a = (0.45+0.42*i)*k; add[f'TailU{i+1}'] = rot((1, 0, 0), a)@rot((0, 0, 1), sway); add[f'TailD{i+1}'] = rot((1, 0, 0), -a)@rot((0, 0, 1), sway)
    def blades(add, k):
        j = 1
        while f'Fan{j}' in m.bi: add[f'Fan{j}'] = rot((1, 0, 0), k); j += 1
    def blink(t, *at): return max([bump(t, a, a+0.34, 0.42) for a in at] or [0])*1.15
    def ahead(yaw=0.0, pitch=0.0): y, p = math.radians(yaw), math.radians(pitch); return V(math.sin(y)*math.cos(p), -math.cos(y)*math.cos(p), math.sin(p))  # + pitch looks up, + yaw to its left
    def tilt(yaw, pitch, rl): f = ahead(yaw, pitch); return rot(f, rl)@V(0, 0, 1)
    def go(yaw=0.0, pitch=0.0, rl=0.0): return dict(look=ahead(yaw, pitch), tip=tilt(yaw, pitch, rl))
    neckup = lambda s, a: -a*(1-ease(s, 0.6, 4.6))+a*0.5*bump(s, 3.2, 8.5, 0.45)  # S of a carried head
    # ---- free swimming -------------------------------------------------------------------------------------------------
    def idle(t):
        w = TAU*t/P2; X = S.headings(lambda s: (6+0.75*s)*math.sin(w-s*0.42), lambda s: neckup(s, 30)+5*math.sin(w-s*0.36+0.9)); X[:, 2] += 0.16*math.sin(w); g = bump(t, 1.1, 3.6, 0.3)-0.7*bump(t, 3.9, 5.5, 0.3); a = {}
        face(a, blink(t, 0.7, 3.7), 9*g, 2*math.sin(w), 3*g, 2.5+2.5*math.sin(w)); wings(a, 12+5*math.sin(w), 5*math.sin(w-0.6), 4*math.sin(w-0.9), 7*math.cos(w)); frills(a, 5+4*math.sin(w), 3, t/P2); tailfan(a, 8+6*math.sin(w-1.5), 8*math.sin(w-2.6)); blades(a, -4+4*math.sin(w)); return dict(pose=S.solve(X, **go(17*g, 3*math.sin(w-0.7), 6*g)), add=a)
    S.take('idle', P2*2, True, idle)
    def cruise(t):
        T = 2.4; w = TAU*t/T; X = S.headings(lambda s: (9+1.25*s)*math.sin(w-s*0.44), lambda s: neckup(s, 13)+6*math.sin(w-s*0.4+1.1)); a = {}
        face(a, 0.12, 0, 0, -2, 0); wings(a, 30+16*math.sin(w), 12*math.sin(w-0.5), 6*math.sin(w-1.0), 14*math.cos(w)); frills(a, -4, 3.5, t/T); tailfan(a, 3, 12*math.sin(w-2.7)); blades(a, 6); return dict(pose=S.solve(X, **go(3*math.sin(w+0.4), 1.5*math.sin(w)), roll=lambda s: 5*math.sin(w-s*0.4)), add=a)
    S.take('cruise', 2.4, True, cruise)
    def fast(t):  # everything folded back; the wave is short and travels hard toward the tail
        T = 1.0; w = TAU*t/T; X = S.headings(lambda s: (5+1.35*s)*math.sin(w-s*0.56), lambda s: neckup(s, 5)+4*math.sin(w-s*0.5+1.2)); a = {}
        face(a, 0.32, 0, 0, -7, 0); wings(a, 58+4*math.sin(w), -8, -16, 4*math.sin(w)); frills(a, -13, 2, t/T); tailfan(a, -5, 16*math.sin(w-3)); blades(a, 13); return dict(pose=S.solve(X, **go(2*math.sin(w), -2), roll=lambda s: 7*math.sin(w-s*0.5)), add=a)
    S.take('fast', 1.0, True, fast, fps=20)
    def turn(t):  # the head picks the line, each part of the body turns where the head turned
        T = 2.2; X = S.headings(lambda s: -72*bump(t, 0.10+s*0.052, 1.25+s*0.052, 0.45)*(0.35+0.65*ease(s, 0, 5))+4*math.sin(TAU*t/1.1-s*0.4), lambda s: neckup(s, 12)); h = bump(t, 0.0, 1.25, 0.4); a = {}
        face(a, blink(t, 1.55), 16*bump(t, 0, 0.8, 0.4), 0, 4*h, 3*h); wings(a, 16-10*h, 0, 10*h, 0); frills(a, 9*h, 2, t); tailfan(a, 14*bump(t, 0.9, 2.1, 0.4)); blades(a, -5*h)
        for x, g in side: a['WingA'+x] = rot((0, 1, 0), (26 if g > 0 else 20)*h)@a['WingA'+x]
        return dict(pose=S.solve(X, **go(46*bump(t, 0.0, 1.15, 0.4), 3*h, 15*h), roll=lambda s: -20*bump(t, 0.12+s*0.05, 1.3+s*0.05, 0.4)), add=a)
    S.take('turn', 2.2, False, turn, fps=20)
    def startle(t):
        k = lin(t, (0, 0), (0.12, 1), (0.5, 0.7), (1.2, 0)); X = S.headings(lambda s: 26*k*math.sin(s*0.8)*(1-ease(s, 9, 16)), lambda s: neckup(s, 22+34*k)); X[:, 1] += 0.9*k; a = {}
        face(a, -0.4*k+blink(t, 0.9), 0, 0, 11*k, 15*k); wings(a, 5-18*k, 22*k, 16*k, -10*k); frills(a, 32*k); tailfan(a, 24*k); blades(a, -20*k); return dict(pose=S.solve(X, **go(0, 7*k)), add=a)
    S.take('startle', 1.2, False, startle, fps=20)
    def bite(t):  # draws back like a bow, one clean strike, a slow satisfied close
        k = lin(t, (0, 0), (0.3, -1), (0.42, 1.15), (0.56, 0.8), (1.1, 0)); X = S.headings(lambda s: -30*min(0, k)*math.sin(s*0.95+0.4)*(1-ease(s, 6, 10)), lambda s: neckup(s, 18-16*k)); X[:, 1] -= 1.5*max(0, k)-0.6*min(0, k); a = {}
        face(a, 0.45*bump(t, 0.3, 0.8)-0.2*bump(t, 0, 0.32), 0, 5*max(0, k), -8*abs(k), lin(t, (0.1, 0), (0.34, 34), (0.44, 0), (0.6, 3), (0.9, 0))); wings(a, 14-16*k, -10*min(0, k), 8*-min(0, k)); frills(a, lin(t, (0, 0), (0.3, 24), (0.45, -10), (0.8, 6), (1.1, 0))); tailfan(a, 14*max(0, k), 0); blades(a, -8*k); return dict(pose=S.solve(X, **go(0, -8*k)), add=a)
    S.take('bite', 1.2, False, bite, fps=30)
    def struggle(t):  # weight against the line: the neck hauls one way while the coil answers the other way later
        T = 2.4; w = TAU*t/T; X = S.headings(lambda s: 40*math.sin(w-s*0.36)*(0.55+0.45*ease(s, 0, 6))+13*math.sin(2*w-s*0.7), lambda s: neckup(s, 24+16*math.sin(w+0.8))+10*math.sin(2*w-s*0.5)); a = {}; y = math.sin(w+0.5)
        face(a, 0.25, -14*y, 0, -10, 13+11*math.sin(2*w+0.6), 5); wings(a, 18+18*math.sin(2*w), 16*math.sin(2*w-0.7), 9*math.sin(2*w-1), 12*y); frills(a, 14+9*math.sin(2*w), 4, t); tailfan(a, 16, 22*math.sin(w-2.8)); blades(a, -8+6*math.sin(2*w)); return dict(pose=S.solve(X, **go(34*y, 10*math.sin(2*w), 18*math.sin(w-0.4)), roll=lambda s: 22*math.sin(w-s*0.36-0.5)), add=a)
    S.take('struggle', 2.4, True, struggle, fps=20, stiff=1.2)
    # ---- through the surface -------------------------------------------------------------------------------------------
    arc = Line([(0, 30, -6), (0, 22, -6.5), (0.3, 16, -5), (0.3, 11, -1.2), (0, 7, 3.6), (-0.4, 2.5, 6.6), (-0.5, -2, 7.2), (-0.2, -6.5, 5.2), (0.2, -10, 1.4), (0.4, -12.5, -3), (0.4, -15, -6), (0.2, -20, -7), (0, -34, -7)]); a0 = 24.5
    def jump(t):  # the whole length passes over the same point in the air, nose to tail
        T = 2.8; h = lin(t, (0, 0), (T, 1)); h = a0+(t/T)*33.0-2.0*math.sin(TAU*t/T)*0.6; X = S.follow(arc, h); d = norm(arc.at(h+0.6)-arc.at(h-0.2)); air = bump(t, 0.2, 2.6, 0.2); a = {}
        face(a, -0.2*air+0.8*bump(t, 1.5, 2.1), 0, 4, 5*air, 10*bump(t, 0.45, 1.35, 0.4)); wings(a, lin(t, (0.2, 55), (0.75, -6), (1.5, 4), (2.1, 55)), 12*air, 13*bump(t, 0.4, 1.9, 0.3), 0, 6*air); frills(a, lin(t, (0.2, -12), (0.7, 22), (1.5, 6), (1.9, -12))); tailfan(a, 24*bump(t, 1.2, 2.7, 0.3)); blades(a, -10*air); return dict(pose=S.solve(X, look=d, roll=lambda s: 16*bump(t, 0.35+s*0.045, 1.5+s*0.045, 0.5), tip=norm(V(0, 0.001, 0)+np.cross(np.cross(d, V(0, 0, 1)), d))), add=a, air=air)
    S.take('jump', 2.8, False, jump, fps=30)
    up = Line([(0, 20, -8), (0.4, 14, -8), (0.6, 8.5, -7), (0.4, 4, -5), (0, 1.4, -1.8), (0, 0.6, 1.4), (0, 0.8, 4.4), (0, 0.7, 7.4), (0, -0.4, 10), (0, -2.8, 11.4), (0, -6, 10.8)]); u0 = up.len
    def breach(t):  # straight up out of the river, hangs, then lays its weight back down
        T = 3.0; h = lin(t, (0, u0-15.5), (1.05, u0-2.2), (1.7, u0-2.6), (3.0, u0-9.5)); fall = ease(t, 1.6, 2.9); X = S.follow(up, h); piv = X[S.r].copy(); w = np.clip(1-S.s/9, 0, 1)[:, None]; X = X+w*fall*V(0, -3.6, -1.6); d = norm(ahead(0, lin(t, (0, 72), (0.8, 58), (1.35, 12), (1.9, -6), (3, -14)))); a = {}; o = bump(t, 0.55, 2.5, 0.28)
        face(a, -0.25*o+blink(t, 2.2), 0, -4*o, 8*o, 30*bump(t, 0.8, 1.75, 0.35), 8*o); wings(a, lin(t, (0.4, 58), (1.05, -14), (1.9, 0), (2.8, 40)), lin(t, (0.4, -10), (1.05, 34), (1.8, 16), (2.8, -6)), 16*o, 0, -8*o); frills(a, 34*o); tailfan(a, 10); blades(a, -20*o); return dict(pose=S.solve(X, look=d, tip=V(0, 0.4, 1)), add=a, air=bump(t, 0.2, 2.8, 0.15))
    S.take('breach', 3.0, False, breach, fps=30)
    down = Line([(0, 14, 0), (0, 8, 0.1), (0, 2, 0.6), (0, -2, 2.0), (0, -5.0, 2.6), (0, -8, 0.6), (0, -10.5, -3), (0, -14, -5), (0, -22, -5), (0, -40, -4)])
    def land(t):
        k = ease(t, 0, 1.9); h = 19.5+13.5*k; X = S.follow(down, h); z = ease(t, 1.15, 2.3); Y = S.headings(lambda s: (6+0.75*s)*math.sin(TAU*t/P2-s*0.42), lambda s: neckup(s, 30)); Y[:, 1] -= 9*(1-z); X = X*(1-z)+Y*z; S.back_dir = None; d = norm(down.at(h+0.5)-down.at(h-0.3)); d = norm(d*(1-z)+ahead(0, 4)*z); a = {}
        face(a, 0.9*bump(t, 0.2, 0.9)+blink(t, 1.7), 0, 0, 2, 6*bump(t, 1.4, 2.0)); wings(a, lin(t, (0, 5), (0.35, 50), (1.3, 40), (2.2, 12)), lin(t, (0, 18), (0.4, -5), (1.5, 8), (2.2, 0)), 9*bump(t, 1.2, 2.2)); frills(a, lin(t, (0, 14), (0.3, -14), (1.4, 16), (2.2, 5))); tailfan(a, 24*bump(t, 0.7, 1.9, 0.4)); blades(a, 6*(1-z)); return dict(pose=S.solve(X, look=d), add=a, air=1-ease(t, 0.3, 0.8))
    S.take('land', 2.3, False, land, fps=20)
    # ---- at home ---------------------------------------------------------------------------------------------------------
    def lagoon(t):  # rests in a wide curve, chin up, one slow breath per wave, watches both shores
        T = 8.4; w = TAU*t/T; b = TAU*t/P2; X = S.headings(lambda s: 10*s-88+7*math.sin(b-s*0.4), lambda s: neckup(s, 42+4*math.sin(b))+3*math.sin(b-s*0.4)); X = X-X.mean(0)*V(1, 1, 0); g = bump(t, 0.8, 3.6, 0.28)-bump(t, 4.4, 7.4, 0.28); a = {}
        base = -40; face(a, 0.18+blink(t, 0.4, 3.9, 4.35, 7.7), 12*g, 0, 3, 2+2*math.sin(b)); wings(a, 14+7*math.sin(b), 6*math.sin(b-0.8), 5*math.sin(b-1.2), 6*math.cos(b)); frills(a, 6+6*math.sin(b), 3, t/P2); tailfan(a, 12+14*bump(t, 3.2, 6.0, 0.4), 6*math.sin(b-1)); blades(a, -5+5*math.sin(b)); return dict(pose=S.solve(X, **go(base+30*g, 5+4*math.sin(b-0.6), 9*g)), add=a)
    S.take('lagoon', 8.4, True, lagoon)
    def signature(t):  # The Ring: closes its own length into a turning circle of light, rises in the middle and opens
        T = 6.4; k = bump(t, 0.2, 6.2, 0.3); spin = 360*ease(t, 0.9, 5.4)*0; c = 21.5*k; X = S.headings(lambda s: c*(s-S.s[S.r])+(1-k)*9*math.sin(TAU*t/P2-s*0.42)+50*k*math.sin(TAU*(t-0.4)/6.4), lambda s: neckup(s, 30+34*k)*(1-0.0*k)+k*5*math.sin(TAU*t/1.6-s*0.7)); X = X-X[5:].mean(0)*V(1, 1, 0)*k; o = bump(t, 1.9, 5.2, 0.3); hy = math.degrees(math.atan2(-(X[0]-X[3])[0]*-1, -(X[0]-X[3])[1]))*0.0; a = {}
        face(a, 0.85*bump(t, 0.7, 2.1, 0.4)-0.15*o+blink(t, 5.0), 0, -3*o, 7*o, 16*bump(t, 2.3, 3.9, 0.4), 5*o); wings(a, 12-22*o, 34*o, 18*o, 0, -6*o); frills(a, 32*o+4, 3, t/1.4); tailfan(a, 26*o, 10*math.sin(TAU*t/2)); blades(a, -20*o); return dict(pose=S.solve(X, **go(-30*k+20*bump(t, 3.6, 5.6, 0.4), 16*o-8*bump(t, 0.6, 1.9), 0)), add=a, air=0.4*o)
    S.take('signature', 6.4, False, signature, fps=20)
    def approach(t):
        T = 3.6; w = TAU*t/1.8; k = bump(t, 0.5, 3.2, 0.3); X = S.headings(lambda s: (5+0.8*s)*math.sin(w-s*0.42)*(1-0.6*k), lambda s: neckup(s, 26-14*k)); X[:, 1] -= 0.8*k; a = {}
        face(a, -0.25*k, 0, 0, 7*k, 5*k*max(0, math.sin(TAU*t*1.7))); wings(a, 20-10*k, 0, 6*k, 8*math.sin(w)); frills(a, 11*k, 4, t); tailfan(a, 6, 7*math.sin(w-2)); blades(a, -5*k); return dict(pose=S.solve(X, **go(0, 2*math.sin(TAU*t*1.7)*k, 13*bump(t, 1.2, 2.7, 0.35))), add=a)
    S.take('approach', 3.6, True, approach)
    def recover(t):  # line gone: a snort, a shake that runs down the neck, and it leaves on its own terms
        k = lin(t, (0, 0), (0.2, 1), (0.8, 0.4), (1.7, 0)); sh = bump(t, 0.35, 1.35, 0.3); X = S.headings(lambda s: 17*sh*math.sin(TAU*2.1*t-s*0.9)*(1-ease(s, 5, 12)), lambda s: neckup(s, 26+22*k)); a = {}
        face(a, 0.7*sh, 0, 0, -5*k, 12*bump(t, 0.15, 0.7)); wings(a, 14, 14*k, 8*k); frills(a, 22*k+8*sh*math.sin(TAU*4.2*t)); tailfan(a, 10*k); blades(a, -10*k); return dict(pose=S.solve(X, **go(18*sh*math.sin(TAU*2.1*t+0.5), 6*k, 16*sh*math.sin(TAU*2.1*t))), add=a)
    S.take('recover', 1.8, False, recover, fps=20)
    # ---- the catch -------------------------------------------------------------------------------------------------------
    li, br, me, fa, re_, dn = (K[k] for k in ('lift', 'breach', 'meet', 'fall', 'rest', 'done')); hold = Line(HOLD); HX = hold.at(S.s)
    # one track: out of the deep behind the pier, a hump over the surface, then up in a wide arc round the lure
    neck = [tuple(p) for p in HOLD[:6]]; way = Line([(6, 30, -9), (4.6, 22, -8), (3.4, 15.5, -5.2), (2.4, 11.8, -0.8), (1.9, 9.2, 0.9), (1.7, 6.6, -0.9), (2.3, 3.6, -2.6), (2.6, 1.2, -1.6), (2.0, 0.0, 0.8), (0.9, 0.6, 3.0), (-0.1, 1.3, 4.9), (-0.35, 0.8, 6.9), (-0.2, -0.7, 7.9)]); end = way.len
    def held(t):  # the pose it comes to rest in, alive
        S.back_dir = None; w = TAU*t/4.0; X = HX.copy(); s = S.s; n = np.clip(1-s/7.5, 0, 1); X[:, 0] += 0.22*n*np.sin(w-s*0.35)+0.22*(1-n)*np.sin(w-s*0.4); X[:, 2] += 0.16*np.sin(w-s*0.3); X[:, 1] += 0.13*n*np.cos(w-s*0.35); return X
    def still(t, a, k=1.0):
        w = TAU*t/4.0; wings(a, 6+5*math.sin(w), 13+5*math.sin(w-0.7), 8+4*math.sin(w-1), 5*math.cos(w), -3); frills(a, 9+5*math.sin(w), 3, t/2); tailfan(a, 16+6*math.sin(w-1), 7*math.sin(w-1.4)); blades(a, -8+4*math.sin(w))
    def mixw(A, C, k): return {b: turnmix(A.get(b, np.eye(3)), C.get(b, np.eye(3)), k) for b in {*A, *C}}
    def reveal(t):
        h = end-lin(t, (0, 27.5), (li, 23.6), (li+0.45, 18.6), (br, 9.2), (me-0.25, 0.0), (dn, 0.0)); X = S.follow(way, h); s = S.s; q = t-s*0.055; crest = np.array([lin(x, (me-0.95, 0), (me-0.36, 1), (me+0.06, 0)) for x in q])*np.clip(1-s/6, 0, 1); X[:, 2] += 0.75*crest; X[:, 1] += 0.45*crest
        k = np.array([lin(x, (me-0.32, 0), (me+0.12, 0.6), (fa, 0.68), (re_, 1)) for x in t-s*0.03])[:, None]; X = X*(1-k)+held(t-dn)*k
        thrust = np.array([lin(x, (me-0.34, 0), (me+0.08, 1), (fa-0.1, 0.85), (fa+0.5, 0)) for x in q])*np.clip(1-s/7, 0, 1); X[:, 1] -= 0.6*thrust; X[:, 2] -= 0.3*thrust  # it rears first, then the roar comes down at the angler
        rise = ease(t, li, br+0.2); roar = bump(t, me-0.16, fa+0.3, 0.25); bow = ease(t, fa-0.05, re_); pit = lin(t, (0, 4), (li, 24), (br, 52), (br+0.6, 47), (me-0.36, 36), (me+0.07, -13), (fa-0.15, -18), (fa+0.4, -9), (re_, -20), (dn, -17)); yaw = lin(t, (li, -30), (br, 24), (me-0.36, 12), (me+0.07, 9), (fa, 4), (re_, 5), (dn, 5)); a = {}
        face(a, 0.95*(1-ease(t, br-0.1, br+0.25))-0.3*roar+1.1*bump(t, re_+0.12, re_+0.72, 0.42)+0.12*bow, 5*bow, 7*bow+5*roar, 9*roar-2*bow, 35*roar+9*bump(t, br+0.5, me-0.1)+2*bow, 9*roar)
        w0 = lin(t, (br, 60), (me-0.55, 46), (me+0.05, -22), (fa+0.1, -10), (re_, 6)); l0 = lin(t, (br, -8), (me-0.55, 4), (me+0.05, 44), (fa+0.1, 30), (re_, 13)); b0 = {}; wings(b0, w0, l0, lin(t, (br, -14), (me-0.5, -8), (me+0.05, 20), (fa+0.2, 13), (re_, 8)), 0, lin(t, (me-0.4, 10), (me+0.1, -10), (re_, -3))); frills(b0, lin(t, (li, -12), (br, 4), (me-0.35, 12), (me, 36), (fa, 26), (re_, 9)), 2.5*roar, t*6); tailfan(b0, lin(t, (br, 0), (me, 6), (fa, 28), (re_, 16))); blades(b0, lin(t, (li, 9), (br, 2), (me, -22), (fa, -14), (re_, -8))); c = {}; still(t-dn, c); a.update(mixw(b0, c, ease(t, re_-0.2, dn)))
        return dict(pose=S.solve(X, **go(yaw, pit, 7*bump(t, br, me, 0.4)-8*bow), neck=0.55), add=a, air=rise)
    S.take('reveal_giant', dn+1.1, False, reveal, fps=30)
    def cradle(t):
        a = {}; w = TAU*t/4.0; face(a, 0.12+blink(t, 1.2, 3.1), 5+4*bump(t, 1.6, 3.0, 0.3), 7, -2+3*bump(t, 1.6, 3.0, 0.3), 2+2*math.sin(w)); still(t, a); return dict(pose=S.solve(held(t), **go(5+7*bump(t, 1.6, 3.2, 0.35), -17+2.5*math.sin(w-0.5), -8+4*math.sin(w)), neck=0.55), add=a, air=1.0)
    S.take('cradle', 4.0, True, cradle)

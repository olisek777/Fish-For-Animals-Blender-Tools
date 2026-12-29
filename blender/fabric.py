# Surfaces for the pack animals. The flat colour planes of the pack stay; every piece gets a material that follows its own
# shape: fins have rays from root to rim, feathers barbs, hide overlapping scales, wood grain, shells growth rings.
import numpy as np, math
from kit import V, norm, rgb
from sculpt import nrm, smv, lerp, noise, fbm, strands
def hsv(c):
    c = np.asarray(c, float); mx, mn = c.max(-1), c.min(-1); d = np.maximum(mx-mn, 1e-9); r, g, b = c[..., 0], c[..., 1], c[..., 2]
    h = np.where(mx == r, ((g-b)/d) % 6, np.where(mx == g, (b-r)/d+2, (r-g)/d+4))/6; return h, np.where(mx > 0, (mx-mn)/np.maximum(mx, 1e-9), 0), mx
def isgold(c): h, s, v = hsv(c); return smv((h-0.078)/0.012)*smv((0.158-h)/0.012)*smv((s-0.45)/0.08)*smv((v-0.4)/0.1)
def isivory(c): h, s, v = hsv(c); return smv((0.34-s)/0.06)*smv((v-0.68)/0.08)*smv((0.2-h)/0.02)
def isdark(c): return smv((0.21-np.asarray(c).max(-1))/0.05)
def lift(c, k=1.0): return np.clip(c*(1+0.5*k)+0.05*k, 0, 1)
def deep(c, k=1.0): return np.clip(c*(1-0.38*k)*np.array([0.92, 0.95, 1.12]), 0, 1)
class Piece:  # frame of one shell: a runs from its root to its tip, b across, n through
    def __init__(s, Q, hub):
        s.o = Q.mean(0); _, sv, vt = np.linalg.svd(Q-s.o, full_matrices=False); s.a, s.b, s.n = vt
        t = (Q-s.o)@s.a; lo, hi = Q[np.argmin(t)], Q[np.argmax(t)]
        if np.linalg.norm(lo-hub) > np.linalg.norm(hi-hub): s.a = -s.a; t = -t
        s.t0, s.len = t.min(), max(1e-6, np.ptp(t)); w = (Q-s.o)@s.b; s.w0, s.wid = w.mean(), max(1e-6, np.ptp(w))
    def uv(s, P): d = P-s.o; return ((d@s.a)-s.t0)/s.len, ((d@s.b)-s.w0)/s.wid
# each material: (P, N, c, ao, uv, size, k) -> colour, relief, roughness.  `k` scales the pattern
def m_scale(P, N, c, ao, uv, z, k):
    an = np.arctan2(P[:, 0], P[:, 2]+1e-6); u = P[:, 1]*3.3*k; row = np.floor(u); rad = np.maximum(np.hypot(P[:, 0], P[:, 2]), 0.15); v = an*np.maximum(np.round(rad*3.3*k*0.9*4)/4, 1.0)*0+an*3.1*k*0.8+0.5*(row % 2); du, dv = u-row, np.abs(v-np.floor(v)-0.5); sc = np.clip(1-np.hypot(du*0.95, dv*1.6), 0, 1); n = fbm(P*1.4, 3, 3); flat = 1-smv((np.abs(N[:, 1])-0.5)/0.3); sc = sc*flat+0.5*(1-flat)
    c = c*(1+0.95*(sc-0.45)+0.22*n)[:, None]; c = lerp(c, lift(c, 0.9), 0.5*smv((sc-0.66)/0.2)*smv(0.55+n)); return c, 0.085*smv(sc*1.25), 0.6-0.18*sc
def m_skin(P, N, c, ao, uv, z, k):
    n, f = fbm(P*1.2*k, 11, 4), noise(P*11*k, 5); spot = smv((fbm(P*3.1*k+7, 13, 2)-0.22)/0.16); c = c*(1+0.2*n+0.07*f)[:, None]; c = lerp(c, lift(c, 0.8), 0.32*spot); c = lerp(c, deep(c), 0.3*smv((0.1-n)/0.4)*smv(-N[:, 2]+0.3)); return c, 0.02*f+0.02*spot, 0.42+0.1*f
def m_fur(P, N, c, ao, uv, z, k):
    s = strands(P, (0, 1, -0.32), 11*k, 1.5, 3); t = strands(P, (0, 1, -0.32), 4.2*k, 0.9, 8); n = fbm(P*1.3*k, 9, 3); c = c*(1+0.34*s+0.2*t+0.14*n)[:, None]; c = lerp(c, lift(c, 0.9), 0.4*smv((s+0.7*t-0.35)/0.5)); c = lerp(c, deep(c), 0.35*smv((-0.25-t)/0.4)); return c, 0.035*s+0.05*t, np.full(len(P), 0.86)
def m_fin(P, N, c, ao, uv, z, k):
    u, v = uv; q = v/(0.3+0.7*np.clip(u, 0, 1)); f = max(5.0, z[1]*17*k); ray = np.abs(np.sin(q*f*math.pi*0.5)); r = 1-smv((0.36-ray)/0.36)*0; rib = smv((0.42-ray)/0.4); n = fbm(P*1.9, 17, 3); c = c*(1+0.12*n-0.12*(1-rib))[:, None]; c = lerp(c, lift(c, 1.0), 0.45*rib+0.25*smv((u-0.55)/0.45)); c = lerp(c, deep(c), 0.42*smv((0.3-u)/0.3)*(1-rib)); return c, 0.03*rib, 0.5-0.08*rib
def m_feather(P, N, c, ao, uv, z, k):
    u, v = uv; L, W = z; b = np.sin((u*L*15-np.abs(v)*W*15)*k*4.6+1.5*noise(P*3, 3)); mid = smv((0.035-np.abs(v))/0.03); st = noise(np.stack([u*L*3, v*W*22, P[:, 2]*2], 1), 5); split = smv((np.abs(np.sin(u*7+noise(P*2, 9)*2))-0.985)/0.015)*smv((np.abs(v)-0.15)/0.2)
    c = c*(1+0.10*b+0.19*st)[:, None]; c = lerp(c, lift(c, 0.9), 0.3*smv((u-0.5)/0.5)+0.45*mid); c = lerp(c, deep(c), 0.45*smv((0.28-u)/0.28)+0.4*split); return c, 0.006*b+0.05*mid-0.03*split, np.full(len(P), 0.7)
def m_leaf(P, N, c, ao, uv, z, k):
    u, v = uv; L, W = z; mid = smv((0.05-np.abs(v))/0.04); d = (u*L*3.2-np.abs(v)*W*2.4)*k*2; vein = smv((0.12-np.abs(d-np.round(d)))/0.1); n = fbm(P*2.2, 21, 3); c = c*(1+0.2*n)[:, None]; c = lerp(c, lift(c, 1.1), 0.5*np.maximum(mid, 0.6*vein)); c = lerp(c, deep(c), 0.3*smv((np.abs(v)-0.32)/0.15)); return c, 0.035*np.maximum(mid, 0.7*vein), np.full(len(P), 0.52)
def m_shell(P, N, c, ao, uv, z, k):
    u, v = uv; L = z[0]; g = u*L*5.5*k+0.6*fbm(P*1.4, 25, 3); r = g-np.floor(g); n = noise(P*6, 27); c = c*(1+0.26*(r-0.55)+0.12*n)[:, None]; c = lerp(c, lift(c), 0.35*smv((r-0.7)/0.25)); return c, 0.05*r+0.01*n, 0.4+0.08*n
def m_plate(P, N, c, ao, uv, z, k):
    u, v = uv; n = fbm(P*2.3, 31, 3); rim = smv((np.maximum(np.abs(v)*2, np.abs(u-0.5)*2)-0.72)/0.2); c = c*(1+0.16*n)[:, None]; c = lerp(c, lift(c, 0.8), 0.35*smv((u-0.45)/0.5)); return c, 0.012*n-0.02*rim, 0.36+0.08*n
def m_belly(P, N, c, ao, uv, z, k):
    y = P[:, 1]*2.7*k; seg = np.abs((y % 1)-0.5)*2; n = fbm(P*1.6, 33, 3); c = c*(1-0.24*(1-smv(seg/0.35))+0.1*n)[:, None]; return c, 0.03*smv(seg/0.35), np.full(len(P), 0.45)
def m_gold(P, N, c, ao, uv, z, k):
    n, n1 = fbm(P*4.1, 7, 3), fbm(P*1.3, 3, 3); c = c*(1+0.2*n+0.12*n1)[:, None]; c = lerp(c, rgb('#7a4316'), 0.5*smv((0.72-ao)/0.4)); return c, 0.012*n, 0.38+0.12*smv(n+0.4)
def m_ivory(P, N, c, ao, uv, z, k):
    n = fbm(P*4.1, 7, 3); u, v = uv; c = lerp(c, rgb('#b08e58'), 0.55*smv((0.6-ao)/0.4)+0.35*smv((0.2-u)/0.2)); return c*(1+0.08*n)[:, None], 0.006*n, np.full(len(P), 0.27)
def m_dark(P, N, c, ao, uv, z, k): n = fbm(P*3, 35, 3); return c*(1+0.35*n)[:, None], 0.01*n, np.full(len(P), 0.3)
def m_gem(P, N, c, ao, uv, z, k):
    n = fbm(P*1.3, 3, 3); ve = np.abs(noise(P*2.3*k+n[:, None]*0.6, 19)); c = lerp(c, lift(c, 1.6), 0.75*smv((0.05-ve)/0.04)); c = c*(1+0.35*noise(P*np.array([1.2, 1.2, 0.7]), 23))[:, None]; return c, 0*n, np.full(len(P), 0.17)
def m_ice(P, N, c, ao, uv, z, k):
    n = fbm(P*2.0, 41, 3); fr = smv((fbm(P*5.5, 43, 3)-0.02)/0.3); ve = np.abs(noise(P*1.9*k+n[:, None]*0.8, 45)); c = lerp(c, rgb('#f2fdff'), 0.55*smv((0.045-ve)/0.04)+0.3*fr*smv(N[:, 2])); return c*(1+0.12*n)[:, None], 0.02*fr, 0.2+0.45*fr*smv(N[:, 2])
def m_wood(P, N, c, ao, uv, z, k):
    u, v = uv; L, W = z; g = noise(np.stack([v*W*13*k, u*L*1.4, P[:, 2]*3], 1), 47)+0.5*noise(np.stack([v*W*30*k, u*L*2.5, P[:, 2]*5], 1), 49); c = c*(1+0.3*g)[:, None]; c = lerp(c, deep(c), 0.5*smv((-0.3-g)/0.4)); return c, 0.035*g, np.full(len(P), 0.78)
def m_cloth(P, N, c, ao, uv, z, k): w = np.sin(P[:, 0]*70)*np.sin(P[:, 1]*70)*0.5+0.5*noise(P*9, 51); return c*(1+0.16*w)[:, None], 0.01*w, np.full(len(P), 0.9)
def m_rock(P, N, c, ao, uv, z, k):  # cooled lava, forge brick
    n = fbm(P*2.1*k, 53, 4); cr = np.abs(noise(P*1.7*k+n[:, None]*0.5, 55)); c = c*(1+0.42*n)[:, None]; hot = smv((0.05-cr)/0.045)*smv((0.55-hsv(c)[2])/0.15); c = lerp(c, rgb('#ff8a2a'), 0.9*hot); return c, 0.07*n-0.05*hot, 0.82-0.3*hot
def m_china(P, N, c, ao, uv, z, k):  # glazed porcelain with hairline craquelure
    n = fbm(P*1.2, 57, 3); cr = np.abs(noise(P*3.4*k+n[:, None]*0.4, 59)); c = c*(1+0.06*n)[:, None]; c = lerp(c, deep(c, 0.7), 0.35*smv((0.02-cr)/0.02)); return c, -0.008*smv((0.02-cr)/0.02), np.full(len(P), 0.16)
def m_cloud(P, N, c, ao, uv, z, k): n = fbm(P*1.1*k, 61, 4); c = c*(1+0.12*n)[:, None]; c = lerp(c, np.ones(3), 0.35*smv(n+0.2)*smv(N[:, 2]+0.2)); return c, 0.05*n, np.full(len(P), 0.72)
MAT = {k[2:]: f for k, f in globals().items() if k.startswith('m_')}
def surface(s, kinds, hubs=None, base='skin', accent=()):
    """kinds: shell -> material or (material, pattern scale). Gold, ivory and black planes keep their own material anywhere."""
    pc = {}; P0 = s.V.mean(0)
    for i, ix in enumerate(s.shells): pc[i] = Piece(s.V[ix], (hubs or {}).get(i, P0))
    def f(P, N, c, pid, ao, e):
        out, h, r = c.copy(), np.zeros(len(P)), np.full(len(P), 0.5)
        for i in np.unique(pid):
            q = pid == i; kd = kinds.get(int(i), base); kd, k = kd if isinstance(kd, tuple) else (kd, 1.0); p = pc.get(int(i)) or pc[min(pc, key=lambda j: abs(j-int(i)))]; a = (P[q], N[q], c[q], ao[q], p.uv(P[q]), (p.len, p.wid), k); C, H, R = MAT[kd](*a)
            if kd not in ('gem', 'cloth'):
                for w, mk in ((isgold(c[q]), 'gold'), (isivory(c[q]) if kd not in ('china', 'cloud', 'fur', 'feather', 'belly', 'shell', 'fin') else None, 'ivory'), (isdark(c[q]) if kd not in ('rock', 'fur') else None, 'dark')):
                    if w is not None and w.max() > 0.02 and mk != kd: x, y, z = MAT[mk](*a); C = lerp(C, x, w); H = H*(1-w)+y*w; R = R*(1-w)+z*w
            out[q], h[q], r[q] = C, H, R
        out = lerp(out, lift(out, 1.3), np.clip(e*2.8, 0, 0.5)*(1-isdark(c))); return np.clip(out, 0, 1), h, np.clip(r, 0.1, 0.95)
    return f

# The people of the harbour town, built on the Harbor Guide's own shells (pack/Dock/Harbor_Guide).
# Every shell belongs 100% to one bone (rigid, no blended limbs); only the look and the pose change per person.
# Space: Blender, front -Y, up +Z, 1 unit = 1 stud, origin between the feet. Left = +X (the pack's Arm1/Thigh1 side).
import math
import numpy as np
from kit import *
from moves import Pose, bump, ease, lin, TAU
from mathutils import Quaternion, Vector
import kit
from pack import Skin

# pack bone -> our bone (every shell of the guide maps to one of these)
MAP = {'Arm1': 'UpArmL', 'Forearm1': 'LoArmL', 'Glove1': 'HandL', 'Thigh1': 'UpLegL', 'Calf1': 'LoLegL', 'Boot1': 'FootL',
       'Arm-1': 'UpArmR', 'Forearm-1': 'LoArmR', 'Glove-1': 'HandR', 'Thigh-1': 'UpLegR', 'Calf-1': 'LoLegR', 'Boot-1': 'FootR',
       'Chest': 'Chest', 'Body': 'Hips', 'Head': 'Head'}
# shells that belong to the guide's costume rather than to the person: hat brim, feather, gem, shoulder plates, cape, sash, neck gem
DROP_PARTS = {74, 75, 76, 77, 78, 79, 80, 81, 82, 83, 39, 40, 12, 86, 87, 88, 89, 90, 91, 92}

def guide_bones(s):
    """Our rig, placed where the guide's own bones are."""
    B = s.B; P = lambda n: np.array(B[n][1], float)
    hip = P('Body'); ch = P('Chest'); hd = P('Head')
    out = [('Root', None, (0, 0, 0)), ('Hips', 'Root', tuple(hip)), ('Spine', 'Hips', tuple((hip+ch)/2)), ('Chest', 'Spine', tuple(ch)),
           ('Neck', 'Chest', tuple(ch+(hd-ch)*0.6)), ('Head', 'Neck', tuple(hd))]
    for side, sg in (('L', 1), ('R', -1)):
        pk = {'L': '1', 'R': '-1'}[side]
        out += [('UpArm'+side, 'Chest', tuple(P('Arm'+pk))), ('LoArm'+side, 'UpArm'+side, tuple(P('Forearm'+pk))), ('Hand'+side, 'LoArm'+side, tuple(P('Glove'+pk))),
                ('UpLeg'+side, 'Hips', tuple(P('Thigh'+pk))), ('LoLeg'+side, 'UpLeg'+side, tuple(P('Calf'+pk))), ('Foot'+side, 'LoLeg'+side, tuple(P('Boot'+pk)))]
    eye = np.array((0.3, -0.7, 3.8))
    out += [('LidL', 'Head', tuple(eye*(1, 1, 1))), ('LidR', 'Head', tuple(eye*(-1, 1, 1)))]
    out += [('Crank', 'HandR', tuple(P('Glove-1')+np.array((0, -0.5, 0.0))))]
    return out

def add_bones(m, bones):
    for name, par, pos in bones: m.bone(name, par, pos)

def shell_parts(s, drop, face_col):
    """One Part per kept shell, rigidly bound to the bone that owns it. face_col: per-face colour array (already recoloured)."""
    parts = []
    for i, idx in enumerate(s.shells):
        if i in drop: continue
        loc = {int(v): k for k, v in enumerate(idx)}; fids = [f for f in range(len(s.F)) if s.sh[s.F[f][0]] == i]
        if not fids: continue
        bone = MAP[s.owner(i)]
        FF = [tuple(loc[int(v)] for v in s.F[f]) for f in fids]
        VV = np.array(s.V[idx], float); p = Part(VV, FF, np.ones((len(VV), 3))*0.8, None, angle=60)
        p.FC = np.array([face_col[f] for f in fids]); p.W = [{bone: 1.0}]*len(VV); p.fix = False; parts.append(p)
    return parts

def face_colours(s):
    return np.array([s.colour(s.T[k].mean(0)[None])[0] for k in range(len(s.F))], float)

def zone_of(name):
    if name.startswith('Chest') or name == 'Body': return 'coat'
    if name.startswith('Forearm') or name.startswith('Arm'): return 'sleeve'
    if name.startswith('Glove'): return 'glove'
    if name.startswith('Thigh') or name.startswith('Calf'): return 'trousers'
    if name.startswith('Boot'): return 'boots'
    return 'head'

def recolour(s, fc, targets):
    """Hue comes from the target, lightness from the guide's own facets, so every plane keeps its light and dark.
    targets: zone -> hex colour; 'hair' is applied to the dark faces of the head (beard, hair), 'skin' to the rest of it."""
    fc = fc.copy(); lum = fc@np.array([0.3, 0.59, 0.11]); owners = np.array([zone_of(s.owner(s.sh[s.F[f][0]])) for f in range(len(s.F))])
    zone = owners.astype(object)
    zone[(owners == 'head') & (lum < 0.38)] = 'hair'; zone[(owners == 'head') & (lum >= 0.38)] = 'skin'
    for z, col in targets.items():
        if col is None: continue
        m = zone == z
        if not m.any(): continue
        mean = lum[m].mean()+1e-6; fc[m] = np.clip(rgb(col)[None]*(lum[m]/mean)[:, None], 0, 1)
    return fc

def person(name, targets, acts, height=1.0, parts_extra=None, hair=None):
    kit.reset(); s = Skin('Harbor_Guide'); fc = recolour(s, face_colours(s), targets)
    m = Model(name); m.target = 0
    bones = guide_bones(s)
    add_bones(m, bones)
    for p in shell_parts(s, DROP_PARTS, fc): m.add(p)
    if parts_extra: parts_extra(m, s)
    add_clips(m, acts)
    m.body_mesh = True
    return m

def add_clips(m, a):
    def pair(P, base, x=0, y=0, z=0):
        for s_, sg in (('L', 1), ('R', -1)):
            b = base+s_; P.x(b, x); P.y(b, sg*y); P.z(b, sg*z)
    def rest(P): pair(P, 'UpArm', y=-3); pair(P, 'LoArm', x=-6)
    def blink(P, k): P.x('LidL', 56*k); P.x('LidR', 56*k)
    def run(name, sec, loop, fn):
        def go(t, u): P = Pose(m); fn(P, t, u); return P.out()
        m.clips[name] = (sec, loop, go)
    def idle(P, t, u):
        rest(P); s = math.sin(TAU*u)
        P.x('Chest', 1.2*s); P.mv('Chest', (0, 0, 0.03*s))
        P.x('Spine', 0.6*math.sin(TAU*(u-0.04))); P.x('Neck', math.sin(TAU*(u-0.09))); P.x('Head', 0.8*math.sin(TAU*(u-0.14)))
        P.z('Hips', 1.3*s); P.mv('Hips', (0.05*s, 0, 0))
        P.y('Head', 3*math.sin(TAU*(u-0.2))); P.z('Head', 4*math.sin(TAU*(u+0.1)))
        blink(P, max([bump(u, b, b+0.035, 0.5) for b in a['blinks']]))
        a['idle_habit'](P, t, u)
    run('idle', 6.0, True, idle)
    def work(P, t, u):
        rest(P); a['work'](P, t, u, math.sin(TAU*u))
    run('work', 3.0, True, work)
    def greet(P, t, u): rest(P); a['greet'](P, t, t)
    run('greet', 2.2, False, greet)
    def cheer(P, t, u): rest(P); a['cheer'](P, t)
    run('cheer', 2.4, False, cheer)

# -- FolkRod ----------------------------------------------------------------------------------------------------------------------
CORAL, CORALD, CREAM, NAVY, BOOT, GOLD = '#E8694A', '#C44D38', '#F3E7D2', '#35566F', '#6B4738', '#E9B84E'
def rod_work(P, t, u, s):
    P.x('UpArmR', -42+2*s); P.x('LoArmR', -88); P.y('UpArmR', 6)
    P.z('Head', -12)
    for k in (0.25, 0.75):
        P.x('Head', 3.5*bump(u, k-0.03, k+0.08, 0.5))
        P.x('LidL', 56*0.9*bump(u, k-0.02, k+0.05, 0.5)); P.x('LidR', 56*0.9*bump(u, k-0.02, k+0.05, 0.5))
    P.x('UpArmL', -12); P.x('LoArmL', -28)
def rod_greet(P, t, u):
    a = bump(t, 0.2, 1.9, 0.3)
    P.x('UpArmR', -96*a); P.x('LoArmR', -118*a); P.y('UpArmR', 18*a)
    P.z('Head', -10*bump(t, 0, 0.9, 0.5)); P.x('Head', -3*a)
    P.x('LidL', 14*bump(t, 0.5, 1.7, 0.4)); P.x('LidR', 14*bump(t, 0.5, 1.7, 0.4))
def rod_cheer(P, t):
    c1 = bump(t, 0, 0.55, 0.5); a2 = bump(t, 0.5, 1.75, 0.35)
    P.mv('Hips', (0, 0, -0.3*c1)); P.x('UpLegL', -18*c1); P.x('UpLegR', -18*c1); P.x('LoLegL', 32*c1); P.x('LoLegR', 32*c1)
    P.mv('Root', (0, 0, 0.5*bump(t, 0.7, 1.3, 0.5)))
    for s_, sg in (('L', 1), ('R', -1)): P.x('UpArm'+s_, -150*a2); P.y('UpArm'+s_, sg*-12*a2); P.x('LoArm'+s_, -14*a2)
    P.x('Head', -8*a2)
def rod_idle_habit(P, t, u):
    k = bump(u, 0.5, 0.75, 0.35); P.x('UpArmL', -26*k); P.x('LoArmL', -55*k)

def rod_targets():  # coat coral, sleeves cream, trousers navy, boots dark timber, beard and hair white
    return {'coat': CORAL, 'sleeve': CREAM, 'trousers': NAVY, 'boots': BOOT, 'hair': '#EEEAE2', 'skin': '#E9B98E', 'glove': '#E2A77A'}
def rod_extra(m, s):  # brass loupe on a band over the forehead, and a ball in the right hand
    H = 'Head'; c = (0.0, -0.66, 4.42)
    m.add(torus(0.2, 0.045, '#B98427', (0, c[1], c[2]), (math.pi/2, 0, 0), 22, 6, W=H))
    m.add(cyl(0.17, 0.17, 0.03, '#BFE6F2', (0, c[1]+0.02, c[2]), (math.pi/2, 0, 0), 16, W=H))
    rx, ry, rz = -1.18, -0.56, 2.43 # a ball ready to be thrown
    m.add(ball((rx, ry, rz), (0.25, 0.25, 0.25), '#FBF5EA', 'HandR', 14, 10))
    for s_ in (-1, 1): m.add(torus(0.19, 0.022, '#D8413C', (rx+s_*0.17, ry, rz), (0, math.pi/2, 0), 18, 5, W='HandR'))
ROD = dict(blinks=(0.27, 0.74), idle_habit=rod_idle_habit, work=rod_work, greet=rod_greet, cheer=rod_cheer)

def rod_person():
    m = person('FolkRod', rod_targets(), ROD, parts_extra=rod_extra)
    return m

ALL = {'FolkRod': rod_person}

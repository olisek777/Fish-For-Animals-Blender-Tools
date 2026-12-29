# Draws a recorded cast (tests/record_film.luau -> build/film/<tape>.txt) picture by picture from the game's own mesh files: scenery,
# animals with their real bones, rod, line, trail, splashes, light and lens. The player's avatar is a plain stand-in figure.
# blender -b --factory-startup -P blender/film.py -- <tape> <out prefix> <w> <h> <t,t,...|from:to:fps> [part=i/n] [free=x,y,z:x,y,z:fov] [fx=0] [samples=12]
# Writes <prefix>_<number>.jpg, and <prefix>_s<number>.png for the animal inside the reveal scene.
import bpy, sys, os, math, bisect
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from view import *
a = sys.argv[sys.argv.index('--')+1:]; tape, out, W, H, when = os.path.abspath(a[0]), os.path.abspath(a[1]), int(a[2]), int(a[3]), a[4]; opt = dict(x.split('=', 1) for x in a[5:]); V = View(W, H, 1500, int(opt.get('samples', 12))); sc = V.sc
if ':' in when: t0, t1, fps = (float(x) for x in when.split(':')); TIMES = [t0+i/fps for i in range(int((t1-t0)*fps+1e-6)+1)]
else: TIMES = [float(x) for x in when.split(',') if x]
part, of = (int(x) for x in opt.get('part', '0/1').split('/')); lines = open(tape, encoding='utf-8').read().split('\n'); starts = [i for i, l in enumerate(lines) if l.startswith('F|')]; clock = [float(lines[i].split('|', 2)[1]) for i in starts]; first = starts[0]; starts.append(len(lines))
V.ground(); V.sky()
# the stand-in avatar: soft blocks in plain clothes, hair and a face, sized by the real R15 parts
SKIN, SHIRT, TROUSERS, SHOE, HAIR = '240,200,168', '64,120,176', '58,66,88', '52,44,48', '92,58,40'
WEAR = {'Head': SKIN, 'UpperTorso': SHIRT, 'LowerTorso': TROUSERS, 'UpperArm': SHIRT, 'LowerArm': SKIN, 'Hand': SKIN, 'UpperLeg': TROUSERS, 'LowerLeg': TROUSERS, 'Foot': SHOE}
class Figure:
    def __init__(s, name): s.o = []; s.name = name; s.key = name.replace('Left', '').replace('Right', ''); s.col = WEAR[s.key]
    def set(s, cf, size, col, material, clear):
        z = nums(size); m = C4 @ frame(nums(cf)); A = lambda i, kind, at, d, c: s.piece(i, kind, m @ Matrix.Translation([at[k]*z[k] for k in range(3)]) @ Matrix.Diagonal((*[d[k]*z[k] for k in range(3)], 1)), c, float(clear))
        if s.key == 'Head':
            A(0, 'Soft', (0, 0, 0), (1, 1, 1), s.col); A(1, 'Soft', (0, .3, .08), (1.12, .62, 1.05), HAIR); A(2, 'Soft', (0, .05, .42), (1.1, .9, .36), HAIR)
            for i, x in enumerate((-.2, .2)): A(3+i, 'Ball', (x, .02, -.49), (.13, .2, .06), '34,30,40')
            A(5, 'Soft', (0, -.22, -.495), (.26, .05, .03), '150,80,74')
        else: A(0, 'Soft', (0, 0, 0), (1, 1.04, 1), s.col)
    def piece(s, i, kind, m, c, clear):
        if len(s.o) <= i: o = V.obj('me', V.prim(kind)[0]); V.dress(o, False, False, False); s.o.append(o)
        s.o[i].matrix_world = m; s.o[i].color = (*lin(c), 1); s.o[i].hide_render = clear > .5
    def pose(s, row): pass
    def hide(s): [setattr(o, 'hide_render', True) for o in s.o]
    def drop(s): [bpy.data.objects.remove(o) for o in s.o]; s.o = []
# ribbons: fishing line, water arcs, the trail of the lure
def ribbon_mat():
    m = bpy.data.materials.new('ribbon'); m.use_nodes = True; nt = m.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF']); v = nt.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'Col'; e = nt.nodes.new('ShaderNodeEmission'); nt.links.new(v.outputs[0], e.inputs[0]); V.finish(m, e.outputs[0], v.outputs[1]); return m
RIB = ribbon_mat(); strips = {}
def strip(key, pts, wide, col, alpha):  # pts in game space; faces the lens
    if key not in strips: me = bpy.data.meshes.new('strip'); me.materials.append(RIB); strips[key] = V.obj('strip', me); strips[key].visible_shadow = False
    o = strips[key]; me = o.data; me.clear_geometry(); o.hide_render = len(pts) < 2
    if len(pts) < 2: return
    P = np.array(pts); d = np.gradient(P, axis=0); eye = P-np.array(V.eye); n = np.cross(d, eye); n /= np.maximum(np.linalg.norm(n, axis=1)[:, None], 1e-6); w = np.array(wide)[:, None]/2; A, B = P+n*w, P-n*w; k = len(P); R = np.array(C); me.from_pydata([tuple(x) for x in np.r_[A, B] @ R.T], [], [(i, i+1, k+i+1, k+i) for i in range(k-1)])
    at = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); c = np.array(lin(col)); q = np.array(alpha); at.data.foreach_set('color', np.c_[np.tile(c, (2*k, 1)), np.r_[q, q]].ravel().astype(np.float32)); me.update()
# state of the game, replayed line by line
parts, beams, trails, light, lens, pane, count = {}, {}, {}, None, None, None, 0
def play(i0, i1):
    global light, lens, pane
    pane = None
    for l in lines[i0:i1]:
        k = l[:2]
        if k == 'C|': _, i, cf = l.split('|'); p = parts[i]; p['cf'] = cf; p['on'] = p['new'] = True
        elif k == 'S|': _, i, *q = l.split('|'); parts[i]['s'] = q; parts[i]['new'] = True
        elif k == 'B|': _, i, row = l.split('|'); parts[i]['b'] = row; parts[i]['bend'] = True
        elif k == 'N|': _, i, kind, name, cen, own, bones = l.split('|'); parts[i] = dict(kind=kind, name=name, cen=cen, own=own, bones=bones, on=False, new=False, body=None)
        elif k == 'H|': parts[l[2:]]['on'] = False; parts[l[2:]]['new'] = True
        elif k == 'X|':
            i = l[2:]; p = parts.pop(i, None); beams.pop(i, None)
            if p and p['body']: p['body'].drop()
        elif k == 'L|': _, i, *q = l.split('|'); beams[i] = q
        elif k == 'R|': _, i, t, p, q, life, col, tr = l.split('|'); trails.setdefault(i, []).append((float(t), nums(p), nums(q), float(life), col, float(tr)))
        elif k == 'A|': light = l[2:].split('|')
        elif k == 'V|': pane = l[2:].split('|')
        elif k == 'F|': lens = l[2:].split('|')
FXNAMES = ('Fx',); fx = opt.get('fx', '1') == '1'
def sync():
    for i, p in parts.items():
        if not p['new'] and not (p['on'] and p.get('bend')): continue
        if p['on'] and p.get('s'):
            if p['body'] is None:
                key = p['name'].replace('Left', '').replace('Right', '')
                if (not fx and p['name'].startswith('Fx')) or (p['own'] == 'me' and key not in WEAR and raw(p['name']) is None): p['new'] = False; continue
                p['body'] = Figure(p['name']) if p['own'] == 'me' and key in WEAR and raw(p['name']) is None else Body(V, p['kind'], p['name'], p['cen'], p['bones'], p['own'])
            b = p['body']
            if p['new']: b.set(p['cf'], *p['s'])
            if p.get('bend') and p.get('b'): b.pose(p['b'])
        elif p['body']: p['body'].hide()
        p['new'] = p['bend'] = False
inpane = lambda p: p['own'] == 'shape' and pane is not None and lens[1] == 'Unveil'
BLACK = None
def shape(path):  # the animal behind the reeds: black, through the lens of the interface
    global BLACK
    if BLACK is None:
        BLACK = bpy.data.materials.new('black'); BLACK.use_nodes = True; nt = BLACK.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF']); e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (0, 0, 0, 1); nt.links.new(e.outputs[0], next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL').inputs[0])
    mine = [p['body'].o for p in parts.values() if inpane(p) and p['on'] and p['body'] and getattr(p['body'], 'o', None)]; others = [o for o in sc.collection.objects if o.type == 'MESH' and o not in mine and not o.hide_render]
    for o in others: o.hide_render = True
    for o in mine: o.hide_render = False; o.material_slots[0].material = BLACK
    q = nums(pane[0]); V.lens(q[:3], frame(q).to_3x3(), float(pane[1])); sc.render.film_transparent = True; f = sc.render.image_settings.file_format; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; V.shot(path); sc.render.film_transparent = False; sc.render.image_settings.color_mode = 'RGB'; sc.render.image_settings.file_format = f
    for o in others: o.hide_render = False
at = 0; play(0, first); log = []
for n, t in enumerate(TIMES):
    j = max(0, bisect.bisect_right(clock, t+.004)-1); play(starts[at], starts[j+1]) if starts[j+1] > starts[at] else None; at = max(at, j+1)
    if n % of != part: continue
    now, phase, cf, fov = lens; now = float(now); q = nums(cf); eye, turn, fv = q[:3], frame(q).to_3x3(), float(fov)
    if 'free' in opt: e, z, f = opt['free'].split(':'); eye = nums(e); V.eye = eye; V.look(eye, nums(z), float(f))
    else: V.eye = eye; V.lens(eye, turn, fv)
    sync(); V.air(light); V.river(-eye[2]-500, -eye[2]+1500); V.wave.default_value = now*.35
    for p in parts.values():
        if inpane(p) and p['body']: p['body'].hide()
    seen = set()
    for i, (p0, p1, d0, d1, w, col, tr) in beams.items():
        A, B, D, E = (np.array(nums(x)) for x in (p0, p1, d0, d1)); u = np.linspace(0, 1, 25)[:, None]; b0, b1 = A+D, B-E; w0, w1 = nums(w); pts = (1-u)**3*A+3*(1-u)**2*u*b0+3*(1-u)*u*u*b1+u**3*B; strip('b'+i, pts, w0+(w1-w0)*u[:, 0], col, [1-float(tr)]*25); seen.add('b'+i)
    beams.clear()
    for i, h in trails.items():
        life = h[-1][3]; q = [x for x in h if now-life <= x[0] <= now+.004]
        if len(q) > 1 and now-h[-1][0] < life:
            q = q[::-1]; age = np.array([min(1, (now-x[0])/life) for x in q]); P = np.array([(np.array(x[1])+np.array(x[2]))/2 for x in q]); full = float(np.linalg.norm(np.array(q[0][1])-np.array(q[0][2]))); big = full > .8
            wide = full*np.interp(age, (0, .2, 1), (.55, 1, .1)) if big else full*(1-age); strip('t'+i, P, wide, q[0][4], (1-q[0][5])*(1-age)); seen.add('t'+i)
    for k, o in strips.items():
        if k not in seen: o.hide_render = True
    V.shot(f'{out}_{n:04d}.jpg'); log.append(f'{n:04d} t={now:.2f} {phase} fov {fv:.0f}')
    if pane and phase == 'Unveil':
        for p in parts.values():
            if inpane(p) and p['on'] and p['body']: p['body'].o.hide_render = False
        shape(f'{out}_s{n:04d}.png')
        for p in parts.values():
            if inpane(p) and p['body']: p['body'].key = None; p['new'] = True
print('FILM', len(log)); print('\n'.join(log[:3]+log[-2:]))
miss = sorted({p['name'] for p in parts.values() if p['body'] and getattr(p['body'], 'missing', False)}); print('without a mesh file:', miss)

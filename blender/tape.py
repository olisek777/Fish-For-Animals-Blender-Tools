# Draws a recorded cast (tests/record_cast.luau -> build/film/<tape>.txt) so that body, rod, lure and lens can be judged without Studio.
# blender -b --factory-startup -P blender/tape.py -- <tape.txt> <out prefix> <from> <to> <step> [w h] [free x,y,z:x,y,z:fov]
import bpy, sys, os, math
import numpy as np
from mathutils import Vector, Matrix, Quaternion
a = sys.argv[sys.argv.index('--')+1:]; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tape, out, t0, t1, step = os.path.abspath(a[0]), os.path.abspath(a[1]), *((0, 0, 1) if ',' in a[2] else (float(a[2]), float(a[3]), float(a[4]))); TIMES = [float(x) for x in a[2].split(',') if x] if ',' in a[2] else None; W, H = (int(a[5]), int(a[6])) if len(a) > 6 else (640, 360); free = a[7] if len(a) > 7 else None
C = Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0))); R = lambda v: C @ Vector(v)
def cf(s):
    v = [float(x) for x in s.split(',')]; w = Vector(v[3:]); ang = w.length; q = Matrix.Rotation(ang, 3, w/ang) if ang > 1e-6 else Matrix.Identity(3); return Vector(v[:3]), q
def world(c): p, q = c; m = (C @ q @ C.inverted()).to_4x4(); m.translation = C @ p; return m
rows = [l.split('|') for l in open(tape, encoding='utf-8').read().split('\n') if l]; size = {x.split(':')[0]: [float(v) for v in x.split(':')[1].split(',')] for x in rows[0][1:]}; F = [r for r in rows if r[0] == 'F']; VIEW = any(r[0] == 'V' for r in rows[:3]); PARTS = [x.split(':')[0] for x in rows[0][1:]]
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, '..', 'Fish_Animated_V2', 'Source', 'Harbor_Guide_R15.blend')); sc = bpy.context.scene
guide = {o.name: o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Guide') and o.name != 'Guide'}
for o in list(bpy.data.objects):
    if o.name not in guide: bpy.data.objects.remove(o)
def mat(n, c, r=.6, e=0): m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = e; return m
def box(c, s, m, name='b'): bpy.ops.mesh.primitive_cube_add(size=1, location=R(c)); o = bpy.context.object; o.name = name; o.scale = (s[0], s[2], s[1]); o.data.materials.append(m); return o
wood, wood2, water, skin, green, rock, gold, white, rodm = mat('wood', (.42, .25, .13)), mat('wood2', (.35, .2, .1)), mat('water', (.05, .32, .38), .15), mat('skin', (.85, .55, .35)), mat('green', (.16, .36, .14), .9), mat('rock', (.3, .32, .36), .9), mat('gold', (1, .6, .1), .3, 1.5), mat('white', (.9, .9, .9)), mat('rod', (.2, .1, .3), .35)
for i in range(62): box((0, 6.75, .5+i), (18, .5, .92), wood if i % 2 else wood2)
for i in range(12):
    for sx in (-1, 1): box((8.6*sx, 4.4, 1+i*5.4), (.8, 9.8, .8), wood2)
bpy.ops.mesh.primitive_plane_add(size=3000); bpy.context.object.data.materials.append(water); rng = np.random.default_rng(3)
for i in range(70):
    sx = 1 if i % 2 else -1; z = 40-14*i; bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=float(rng.uniform(9, 22)), location=R((sx*float(rng.uniform(48, 80)), 0, z))); bpy.context.object.data.materials.append(green if i % 3 else rock)
body = {}
for n in PARTS:
    g = guide.get('Guide'+n)
    if g: body[n] = g; g.parent = None; g.hide_render = False
    else: s = size[n]; body[n] = box((0, 0, 0), s, skin, n)
seg = []
for i in range(11): bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=1, depth=1); o = bpy.context.object; o.data.materials.append(rodm if i else gold); seg.append(o)
bpy.ops.mesh.primitive_uv_sphere_add(radius=.42, segments=16, ring_count=10); lure = bpy.context.object; lure.data.materials.append(gold); bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=.025, depth=1); line = bpy.context.object; tail = []; [(bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=1, depth=1), tail.append(bpy.context.object)) for _ in range(12)]; line.data.materials.append(white); lure.scale = (.83, 1.4, .88); [q.data.materials.append(mat('tr', (1, .93, .7), .5, .9)) for q in tail]; PATH = [(float(r[1]), world(cf(r[5+len(PARTS)+2])).translation) for r in F if r[5+len(PARTS)+2] != '-' and r[2] in ('Release', 'Flying')]
bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=.32, depth=.4); reel = bpy.context.object; reel.data.materials.append(gold)
l = bpy.data.lights.new('s', 'SUN'); l.energy = 3.6; l.angle = .03; lo = bpy.data.objects.new('s', l); lo.rotation_euler = (.75, .35, 2.4); sc.collection.objects.link(lo)
w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value = (.5, .72, .9, 1); bg.inputs[1].default_value = .75
c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); sc.collection.objects.link(co); sc.camera = co; c.sensor_fit = 'VERTICAL'; c.clip_end = 2000; c.clip_start = .05
sc.render.engine = 'BLENDER_EEVEE'; sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, 100; sc.view_settings.view_transform = 'Standard'; sc.eevee.taa_render_samples = 8; sc.render.image_settings.file_format = 'JPEG'
def rod_between(o, p, q, r): d = q-p; o.matrix_world = Matrix.Translation((p+q)/2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Diagonal((r, r, max(d.length, 1e-3), 1))
T = np.array([float(r[1]) for r in F]); n = 0; log = []; TIMES = TIMES or [t0+step*i for i in range(int((t1-t0)/step+1.001))]
for t in TIMES:
    r = F[int(np.argmin(np.abs(T-t)))]; k = 5
    for i, name in enumerate(PARTS):
        m = world(cf(r[k+i])); body[name].matrix_world = m @ (Matrix.Diagonal((size[name][0], size[name][2], size[name][1], 1)) if 'Guide'+name not in guide else Matrix.Identity(4))
    k += len(PARTS); g = world(cf(r[k])); pts = [g @ Vector((0, 0, -1.3)), g @ Vector((0, 0, 1.1))]; bones = [world(cf(x)) for x in r[k+1].split(';') if x and x != '-']; pts += [b.translation for b in bones[1:]]; tip = bones[-1] @ Vector((0, 0, 8.4-1.1-(7.3/9)*8)); pts.append(tip)
    for i in range(len(seg)):
        if i < len(pts)-1: rod_between(seg[i], pts[i], pts[i+1], [.13, .1, .09, .08, .07, .06, .05, .04, .035, .03, .03][i])
        else: seg[i].hide_render = True
    reel.matrix_world = g @ Matrix.Translation((0, -.42, .85)) @ Matrix.Rotation(math.pi/2, 4, 'Y'); L = world(cf(r[k+2])); lure.matrix_world = L @ Matrix.Diagonal((.83, .88, 1.4, 1)); rod_between(line, tip, L.translation, 1)
    P = [p for q, p in PATH if float(r[1])-(float(r[k+3]) if len(r) > k+3 else .2) <= q <= float(r[1])] if r[2] == 'Flying' else []; P = [P[min(len(P)-1, int(i*(len(P)-1)/13+.5))] for i in range(14)] if 1 < len(P) < 14 else P; P = [P[int(i*(len(P)-1)/12)] for i in range(13)] if len(P) > 13 else []
    for i, q in enumerate(tail):
        q.hide_render = not P
        if P: rod_between(q, P[i], P[i+1]+(P[i+1]-P[i])*.02, .02+.42*((i+1)/12)**1.4)
    if free: e, z, fv = free.split(':'); e = R([float(v) for v in e.split(',')]); z = R([float(v) for v in z.split(',')])-e; co.matrix_world = Matrix.Translation(e) @ z.to_track_quat('-Z', 'Y').to_matrix().to_4x4(); c.angle_y = math.radians(float(fv))
    else:
        p, q = cf(r[3]); m = (C @ q).to_4x4(); m.translation = C @ p; co.matrix_world = m; fov = math.radians(float(r[4])); c.angle_y = fov if VIEW else 2*math.atan(math.tan(fov/2)/1.35) # without a named window the locked one is square: undo its wider lens
        if H > W and not VIEW: c.angle_y = 2*math.atan(math.tan(c.angle_y/2)*1.38*1.25)
    sc.render.filepath = f'{out}_{n:03d}.jpg'; bpy.ops.render.render(write_still=True); log.append(f'{n:03d} t={float(r[1]):.2f} {r[2]}'); n += 1
print('TAPE', len(log)); print('\n'.join(log[:6]))

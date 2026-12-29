# The animal of the reveal scene as the ViewportFrame shows it: a flat black shape on nothing, through the lens the game used.
# blender -b --factory-startup -P blender/shape.py -- <unveil tape> <animated .blend> <scale> <out dir> <w> <h> [clip while swimming] [clip in the last shot]
import bpy, sys, os, math
from mathutils import Vector, Matrix
a = sys.argv[sys.argv.index('--')+1:]; tape, blend, scale, out, W, H = os.path.abspath(a[0]), os.path.abspath(a[1]), float(a[2]), os.path.abspath(a[3]), int(a[4]), int(a[5]); swim, last = (a[6:]+['cruise', 'lagoon'][len(a[6:]):])[:2]
C = Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0))); os.makedirs(out, exist_ok=True)
def cf(s): v = [float(x) for x in s.split(',')]; w = Vector(v[3:]); g = w.length; return Vector(v[:3]), (Matrix.Rotation(g, 3, w/g) if g > 1e-6 else Matrix.Identity(3))
bpy.ops.wm.open_mainfile(filepath=blend); sc = bpy.context.scene; rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
black = bpy.data.materials.new('black'); black.use_nodes = True; nt = black.node_tree; nt.nodes.clear(); e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (0, 0, 0, 1); o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs[0])
for ob in list(bpy.data.objects):
    if ob.type in ('CAMERA', 'LIGHT') or (ob.type == 'MESH' and ob.find_armature() is None): bpy.data.objects.remove(ob)
for ob in bpy.data.objects:
    if ob.type == 'MESH': ob.data.materials.clear(); ob.data.materials.append(black); [setattr(p, 'material_index', 0) for p in ob.data.polygons]
root = bpy.data.objects.new('R', None); sc.collection.objects.link(root); root.scale = [scale]*3
for ob in bpy.data.objects:
    if ob.parent is None and ob is not root: ob.parent = root
c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); sc.collection.objects.link(co); sc.camera = co; c.sensor_fit = 'VERTICAL'; c.clip_end = 5000
sc.render.engine = 'BLENDER_EEVEE'; sc.render.film_transparent = True; sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, 100; sc.eevee.taa_render_samples = 16; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
def clip(n):
    act = next(x for x in bpy.data.actions if x.name.endswith('_'+n)); rig.animation_data_create(); rig.animation_data.action = act
    if act.slots: rig.animation_data.action_slot = act.slots[0]
    return act
for i, l in enumerate(open(tape, encoding='utf-8').read().split('\n')):
    r = l.split('|', 8)
    if len(r) < 9 or r[5] == 'nil': continue
    p, q = cf(r[3]); m = (C @ q @ Matrix.Identity(3)).to_4x4(); m.translation = C @ p; co.matrix_world = m; c.angle_y = math.radians(float(r[4])); act = clip(last if abs(float(r[4])-46) < .1 else swim); a0, a1 = act.frame_range
    sc.frame_set(int(a0+(float(r[1])*24*.8) % max(1, a1-a0))); sc.render.filepath = os.path.join(out, f'{i:02d}.png'); bpy.ops.render.render(write_still=True)
print('SHAPES done')

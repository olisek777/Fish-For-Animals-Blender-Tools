# Shared by the offline previews (world.py, film.py): builds pictures of the running game from the game's own mesh files and maps,
# with the light, mist and water the game reported. Game space: x right, y up, -z downstream; Blender gets (-x, z, y).
import bpy, os, math, struct, base64
import numpy as np
from mathutils import Vector, Matrix
import zstandard
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); MESH = os.path.join(ROOT, 'assets', 'mesh')
FILES = set(os.listdir(MESH))  # listed, because Windows answers to short names such as SHORE7~2.TXT
C = Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0))); C4 = C.to_4x4()
def nums(s): return [float(x) for x in s.split(',')]
def lin(s): return tuple((float(x)/255)**2.2 for x in (s.split(',') if isinstance(s, str) else s))
def frame(v): w = Vector(v[3:6]); a = w.length; m = Matrix.Rotation(a, 4, w/a) if a > 1e-6 else Matrix.Identity(4); m.translation = v[:3]; return m
def rotations(R):  # n x 3 axis-angle -> n x 3 x 3
    a = np.linalg.norm(R, axis=1); k = R/np.maximum(a, 1e-9)[:, None]; c, s = np.cos(a), np.sin(a); x, y, z = k.T; q = 1-c
    return np.stack([np.stack([c+x*x*q, x*y*q-z*s, x*z*q+y*s], -1), np.stack([y*x*q+z*s, c+y*y*q, y*z*q-x*s], -1), np.stack([z*x*q-y*s, z*y*q+x*s, c+z*z*q], -1)], 1)
def blob(name):
    if name+'.txt' not in FILES: return None
    s = open(os.path.join(MESH, name+'.txt')).read(); i = 2
    while f'{name}~{i}.txt' in FILES: s += open(os.path.join(MESH, f'{name}~{i}.txt')).read(); i += 1
    return zstandard.ZstdDecompressor().decompress(base64.b64decode(s[1:])) if s[0] == 'Z' else base64.b64decode(s)
RICH = (1.06, 1.08)  # calibrated against docs/v2/after/fox_cast.mp4 (real Studio), see build/calib
def zenith(fog, top, el):  # SkyDome.luau: colour of the painted dome at an elevation in radians, as Studio shows it
    v = max(0, (el+.09)/1.6608)**(1/1.6); u = min(1, max(0, (v-.1)/.62))**.85; c = np.array(fog)*(1-u)+np.array(top)*u; l = c@np.array((.3, .55, .15)); c = c*.8+l*.2; c = c*.95+.05; l = c@np.array((.3, .55, .15)); return tuple(np.clip((l+(c-l)*2.0)*.97, 0, 1)**2.2)
class Raw: pass
def read(name):  # SKM1/SKM2
    b = blob(name)
    if b is None: return None
    r = Raw(); mg, nv, nt, nb, k = struct.unpack_from('<4sHHBf', b, 0); at = 13; r.bones = []
    for _ in range(nb): n = b[at]; nm = b[at+1:at+1+n].decode(); pr = struct.unpack_from('<b', b, at+1+n)[0]; p = struct.unpack_from('<3f', b, at+2+n); r.bones.append((nm, pr, np.array(p))); at += 14+n
    uv = mg == b'SKM2'; n = 12+(8 if nb else 0)+(4 if uv else 0); q = np.frombuffer(b, np.uint8, nv*n, at).reshape(nv, n)
    r.v = q[:, :6].copy().view('<i2').astype(float)*k; nn = q[:, 6:9].copy().view('i1').astype(float); r.n = nn/np.maximum(np.linalg.norm(nn, axis=1)[:, None], 1e-6); r.c = q[:, 9:12]/255.0
    if nb: r.bi = q[:, 12:16].astype(int); w = q[:, 16:20].astype(float); r.bw = w/np.maximum(w.sum(1)[:, None], 1e-6)
    r.uv = q[:, -4:].copy().view('<u2').astype(float)/65535 if uv else None
    r.f = np.frombuffer(b, '<u2', nt*3, at+nv*n).reshape(nt, 3).astype(int); r.center = (r.v.min(0)+r.v.max(0))/2; r.size = r.v.max(0)-r.v.min(0); r.name = name; return r
RAW = {}
def raw(name):
    if name not in RAW: RAW[name] = read(name)
    return RAW[name]
def picture(name, kind):
    b = blob(f'{name}.{kind}')
    if b is None: return None
    w, h = struct.unpack_from('<HH', b, 0); grey = kind == 'Rough'; q = np.frombuffer(b, np.uint8, w*h*(1 if grey else 3), 4).reshape(h, w, -1).astype(np.float32)/255; q = np.repeat(q, 3, 2) if grey else q
    im = bpy.data.images.new(f'{name}.{kind}', w, h, alpha=False, float_buffer=False); im.colorspace_settings.name = 'sRGB' if kind == 'Color' else 'Non-Color'; im.pixels.foreach_set(np.concatenate([q[::-1], np.ones((h, w, 1), np.float32)], 2).ravel()); im.pack(); return im
class View:
    def __init__(s, w, h, far=1500, samples=16):
        bpy.ops.wm.read_factory_settings(use_empty=True); sc = s.sc = bpy.context.scene; s.mats, s.meshes = {}, {}; s.night = False
        sc.view_settings.view_transform = 'Standard'; sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = samples; sc.eevee.use_shadows = True; sc.eevee.use_raytracing = False
        sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 93
        c = s.cam = bpy.data.cameras.new('c'); s.co = bpy.data.objects.new('c', c); sc.collection.objects.link(s.co); sc.camera = s.co; c.sensor_fit = 'VERTICAL'; c.clip_end = far; c.clip_start = .1
        # mist: every surface goes toward the horizon colour with distance, like the game's Atmosphere
        g = s.mist = bpy.data.node_groups.new('Mist', 'ShaderNodeTree'); g.interface.new_socket('S', in_out='INPUT', socket_type='NodeSocketShader'); g.interface.new_socket('S', in_out='OUTPUT', socket_type='NodeSocketShader'); N = g.nodes.new
        gi, go, cam, mul, ex, sub, em, mx = (N(x) for x in ('NodeGroupInput', 'NodeGroupOutput', 'ShaderNodeCameraData', 'ShaderNodeMath', 'ShaderNodeMath', 'ShaderNodeMath', 'ShaderNodeEmission', 'ShaderNodeMixShader')); K = g.links.new
        mul.operation = 'MULTIPLY'; ex.operation = 'EXPONENT'; sub.operation, sub.inputs[0].default_value = 'SUBTRACT', 1; K(cam.outputs['View Distance'], mul.inputs[0]); K(mul.outputs[0], ex.inputs[0]); K(ex.outputs[0], sub.inputs[1]); K(sub.outputs[0], mx.inputs[0]); K(gi.outputs[0], mx.inputs[1]); K(em.outputs[0], mx.inputs[2]); K(mx.outputs[0], go.inputs[0]); s.fogk, s.fogc = mul.inputs[1], em.inputs[0]
        w_ = bpy.data.worlds.new('w'); sc.world = w_; w_.use_nodes = True; nt = w_.node_tree; bg = nt.nodes['Background']; geo, sep, ramp = nt.nodes.new('ShaderNodeTexCoord'), nt.nodes.new('ShaderNodeSeparateXYZ'), nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(geo.outputs['Generated'], sep.inputs[0]); nt.links.new(sep.outputs[2], ramp.inputs[0]); nt.links.new(ramp.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1; soft, lp, two, mx2 = nt.nodes.new('ShaderNodeBackground'), nt.nodes.new('ShaderNodeLightPath'), nt.nodes.new('ShaderNodeMix'), nt.nodes.new('ShaderNodeMixShader'); two.data_type = 'RGBA'; two.inputs[0].default_value = .55; nt.links.new(ramp.outputs[0], two.inputs[6]); s.amb = two.inputs[7]; nt.links.new(two.outputs[2], soft.inputs[0]); s.fill = soft.inputs[1]; s.fill.default_value = .82; nt.links.new(lp.outputs['Is Camera Ray'], mx2.inputs[0]); nt.links.new(soft.outputs[0], mx2.inputs[1]); nt.links.new(bg.outputs[0], mx2.inputs[2]); nt.links.new(mx2.outputs[0], nt.nodes['World Output'].inputs[0]); s.ramp = ramp.color_ramp.elements; s.ramp[0].position, s.ramp[1].position = 0, 1; [s.ramp.new(q) for q in (.05, .1, .16, .23, .31, .42, .56, .75)]
        l = s.sun = bpy.data.lights.new('sun', 'SUN'); l.angle = .02; s.so = bpy.data.objects.new('sun', l); sc.collection.objects.link(s.so)
        # water of the river and the lagoons
        m = s.water = bpy.data.materials.new('water'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .16; b.inputs['Specular IOR Level'].default_value = .085; s.wcol = b.inputs['Base Color']
        tc, no, bu = nt.nodes.new('ShaderNodeNewGeometry'), nt.nodes.new('ShaderNodeTexNoise'), nt.nodes.new('ShaderNodeBump'); no.noise_dimensions = '4D'; no.inputs['Scale'].default_value = .22; no.inputs['Detail'].default_value = 3; bu.inputs['Strength'].default_value = .16; bu.inputs['Distance'].default_value = 1.4; nt.links.new(tc.outputs['Position'], no.inputs['Vector']); nt.links.new(no.outputs[0], bu.inputs['Height']); nt.links.new(bu.outputs[0], b.inputs['Normal']); s.wave = no.inputs['W']
        s.finish(m, b.outputs[0], None); s.waters = []; s.clouds = None
    def finish(s, m, shader, alpha):  # surface -> mist -> see-through -> output
        nt = m.node_tree; g = nt.nodes.new('ShaderNodeGroup'); g.node_tree = s.mist; nt.links.new(shader, g.inputs[0]); o = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); last = g.outputs[0]
        if alpha is not None: t, x = nt.nodes.new('ShaderNodeBsdfTransparent'), nt.nodes.new('ShaderNodeMixShader'); nt.links.new(alpha, x.inputs[0]); nt.links.new(t.outputs[0], x.inputs[1]); nt.links.new(last, x.inputs[2]); last = x.outputs[0]
        nt.links.new(last, o.inputs['Surface'])
    def mat(s, col, neon, clear, skin=None):
        k = (col, neon, clear, skin)
        if k in s.mats: return s.mats[k]
        m = s.mats[k] = bpy.data.materials.new(str(k)); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; o = nt.nodes.new('ShaderNodeObjectInfo'); src = o.outputs['Color']; m.use_backface_culling = False
        b.inputs['Roughness'].default_value = .62; b.inputs['Specular IOR Level'].default_value = .3; paint = None
        if skin:
            t = nt.nodes.new('ShaderNodeTexImage'); t.image = picture(skin, 'Color'); paint = t.outputs[0]; q = picture(skin, 'Rough'); n = picture(skin, 'Normal')
            if q: t2 = nt.nodes.new('ShaderNodeTexImage'); t2.image = q; nt.links.new(t2.outputs[0], b.inputs['Roughness'])
            if n: t3, nm = nt.nodes.new('ShaderNodeTexImage'), nt.nodes.new('ShaderNodeNormalMap'); t3.image = n; nm.uv_map = 'UV'; nt.links.new(t3.outputs[0], nm.inputs[1]); nt.links.new(nm.outputs[0], b.inputs['Normal'])
        elif col: v = nt.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'Col'; paint = v.outputs[0]
        if paint: x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; nt.links.new(paint, x.inputs[6]); nt.links.new(src, x.inputs[7]); src = x.outputs[2]
        h = nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = RICH[0]; h.inputs['Value'].default_value = RICH[1]; nt.links.new(src, h.inputs['Color']); src = h.outputs[0]
        if neon: nt.links.new(src, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.15; b.inputs['Base Color'].default_value = (0, 0, 0, 1)
        else: nt.links.new(src, b.inputs['Base Color'])
        s.finish(m, b.outputs[0], o.outputs['Alpha'] if clear else None); return m
    def mesh(s, name, own=False):  # shared copy, or an own one for a body that bends
        if not own and name in s.meshes: return s.meshes[name]
        r = raw(name)
        if r is None: s.meshes[name] = None; return None
        me = bpy.data.meshes.new(name); nv, nf = len(r.v), len(r.f); me.vertices.add(nv); me.vertices.foreach_set('co', r.v.ravel()); me.loops.add(nf*3); me.loops.foreach_set('vertex_index', r.f.ravel()); me.polygons.add(nf); me.polygons.foreach_set('loop_start', np.arange(nf)*3); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', [True]*nf)
        at = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.c_[r.c**2.2, np.ones(nv)].ravel().astype(np.float32))
        if r.uv is not None: u = me.uv_layers.new(name='UV'); q = r.uv[r.f.ravel()]; u.data.foreach_set('uv', np.c_[q[:, 0], 1-q[:, 1]].ravel())
        me.normals_split_custom_set_from_vertices(r.n); me.materials.append(None); q = (me, r.center, r.size, r)
        if not own: s.meshes[name] = q
        return q
    def prim(s, kind):
        k = '#'+kind
        if k not in s.meshes:
            if kind == 'Ball': bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=.5)
            elif kind == 'Cylinder': bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=.5, depth=1, rotation=(0, math.pi/2, 0)); bpy.ops.object.transform_apply(rotation=True)
            elif kind == 'Soft': bpy.ops.mesh.primitive_cube_add(size=1); bpy.ops.object.modifier_add(type='BEVEL'); m = bpy.context.object.modifiers[0]; m.width = .3; m.segments = 5; bpy.ops.object.modifier_apply(modifier=m.name); bpy.ops.object.shade_smooth()
            elif kind == 'WedgePart': bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.data.clear_geometry(); o.data.from_pydata([(-.5, -.5, -.5), (.5, -.5, -.5), (.5, -.5, .5), (-.5, -.5, .5), (-.5, .5, .5), (.5, .5, .5)], [], [(0, 1, 2, 3), (0, 4, 5, 1), (3, 2, 5, 4), (1, 5, 2), (0, 3, 4)]); o.data.update()
            else: bpy.ops.mesh.primitive_cube_add(size=1)
            o = bpy.context.object; me = o.data; bpy.data.objects.remove(o); me.materials.clear(); me.materials.append(None); s.meshes[k] = (me, np.zeros(3), np.ones(3), None)
        return s.meshes[k]
    def obj(s, name, me): o = bpy.data.objects.new(name, me); s.sc.collection.objects.link(o); return o
    def dress(s, o, col, neon, clear, skin=None): m = s.mat(col, neon, clear, skin); o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = m
    def block(s, c, size, col, name='ground'):
        o = s.obj(name, s.prim('Block')[0]); o.matrix_world = C4 @ Matrix.Translation(c) @ Matrix.Diagonal((*size, 1)); o.color = (*lin(col), 1); s.dress(o, False, False, False); return o
    def ground(s):  # Harbor.luau: lawn with its basins, sand, lagoon water, and the river in short straight pieces
        pools = [(-1 if i % 2 else 1)*(84+(math.ceil(i/2)-1)*66) for i in range(1, 9)]; grass, sand = '122,178,92', '236,206,148'
        s.block((0, -2, 109.5), (760, 16, 3), grass); s.block((0, -2, 233.5), (760, 16, 141), grass); xs = [-380]+[v for q in sorted(pools) for v in (q-30, q+30)]+[380]
        for x0, x1 in zip(xs[::2], xs[1::2]): s.block(((x0+x1)/2, -2, 137), (x1-x0, 16, 52), grass)
        for x0, x1 in ((-350, -315), (-34, 34), (315, 350)): s.block(((x0+x1)/2, -4, 112), (x1-x0, 16, 12), sand)
        for x in pools:
            for c, z in (((x-27, -1, 137), (6, 18, 52)), ((x+27, -1, 137), (6, 18, 52)), ((x, -1, 114), (60, 18, 6)), ((x, -1, 160), (60, 18, 6)), ((x, -8, 137), (48, 8, 40))): s.block(c, z, sand)
            s.pool((x, 4.4, 137), (48, 40))
    def pool(s, c, size):
        me = s.prim('Plane')[0] if '#Plane' in s.meshes else None
        if me is None: me = bpy.data.meshes.new('plane'); me.from_pydata([(-.5, 0, -.5), (.5, 0, -.5), (.5, 0, .5), (-.5, 0, .5)], [], [(0, 1, 2, 3)]); me.materials.append(s.water); s.meshes['#Plane'] = (me, np.zeros(3), np.ones(3), None)
        o = s.obj('water', me); o.matrix_world = C4 @ Matrix.Translation(c) @ Matrix.Diagonal((size[0], 1, size[1], 1)); return o
    @staticmethod
    def bend(d): u = min(1, max(0, (d-140)/700)); return u*u*(3-2*u)*(62*math.sin((d-140)/470)+30*math.sin((d-140)/205+.9)-30*math.sin(.9))
    def river(s, near, far):  # the game fills 720 studs of width around the middle line
        for d in range(-300, 11000, 96):
            if near-60 < d < far+60 and d not in s.waters: s.pool((s.bend(max(d, 0)), 0, -d), (720, 104)); s.waters.append(d)
    def sky(s):
        q = s.mesh('SkyClouds')
        if q: s.clouds = s.obj('SkyClouds', q[0]); s.dress(s.clouds, True, False, True); s.clouds.visible_shadow = False
    def air(s, a):  # clock, sun direction, mist colour, density, haze, water, ambient, brightness, exposure, zenith [, reflectance]
        clock, sun, fog, dens, haze, wc, amb, bright, expo, top = a[:10]; d = C @ Vector(nums(sun)); clock = float(clock); s.night = d.z < .02; n = min(1, max(0, ((clock-17.6) if clock > 12 else 5.8-clock)/1.6)); s.fog = lin(fog)
        s.sun.energy = 1.0 if s.night else 3.9; s.sun.color = (.7, .78, 1) if s.night else (1, .93, .82); s.so.rotation_euler = (-d if s.night else d).to_track_quat('Z', 'Y').to_euler()
        f8, t8, w8 = np.array(nums(fog))/255, np.array(nums(top))/255, np.array(nums(wc))/255
        for e in s.ramp: e.color = (*zenith(f8, t8, math.asin(e.position)), 1)
        s.fog = zenith(f8, t8, .03); s.fogc.default_value = (*s.fog, 1); s.fogk.default_value = -float(dens)*(.0021 if s.night else .0005); s.amb.default_value = (*lin(amb), 1)
        s.wcol.default_value = (*((w8 if s.night else np.sqrt(w8/.72)*np.array((.0, .74, .93)))**2.2), 1)  # the game darkens the swatch because Studio draws day water far lighter
        if s.clouds: f = np.array(s.fog); s.clouds.color = (*np.minimum((f+(1-f)*.55*(1-n))*(1 if s.night else 1.35), 1.5), .92-.6*n)
    def lens(s, eye, turn, fov):  # eye: game position, turn: game rotation (camera looks along -z)
        m = (C @ turn).to_4x4(); m.translation = C @ Vector(eye); s.co.matrix_world = m; s.cam.angle_y = math.radians(fov)
        if s.clouds: s.clouds.matrix_world = C4 @ Matrix.Translation((eye[0], 0, eye[2]))
    def look(s, eye, at, fov):
        z = (Vector(eye)-Vector(at)).normalized(); x = Vector((0, 1, 0)).cross(z).normalized(); y = z.cross(x); s.lens(eye, Matrix((x, y, z)).transposed(), fov)
    def shot(s, path): s.sc.render.filepath = path; bpy.ops.render.render(write_still=True)
class Body:  # one part of the game that may move, change or bend
    def __init__(s, view, kind, name, center, names, tag=None):
        s.view, s.kind, s.name, s.center, s.names, s.tag, s.o, s.key = view, kind, name, nums(center), names.split(',') if names else [], tag, None, None; s.q = view.mesh(name, bool(names)) if kind == 'M' else None; s.stand = None
        if s.q is None: s.q = view.prim(kind.split(':')[1] if ':' in kind else kind if kind == 'WedgePart' else 'Block'); s.names = []
        r = s.q[3]; s.skin = name if r is not None and r.uv is not None and name+'.Color.txt' in FILES else None; s.missing = kind == 'M' and r is None
        if s.names: at = {b[0]: i for i, b in enumerate(r.bones)}; s.order = np.array([at.get(n, 0) for n in s.names])
    def set(s, cf, size, col, material, clear):
        me, cen, s0, r = s.q; clear = float(clear); size = nums(size)
        if s.o is None:
            s.o = s.view.obj(s.name, me)
            if '.lod1' in s.name: s.o.visible_shadow = False
        k = (material == 'Neon', clear > .02)
        if k != s.key: s.key = k; s.view.dress(s.o, r is not None, *k, None if k[0] else s.skin)
        s.o.color = (*lin(col), 1-clear); s.o.hide_render = False; s.scale = [size[i]/max(s0[i], 1e-6) for i in range(3)]
        if not s.names: s.o.matrix_world = C4 @ frame(nums(cf)) @ Matrix.Diagonal((*s.scale, 1)) @ Matrix.Translation(-Vector(cen))
    def pose(s, row):  # bones in world space -> vertices, as the game skins them
        me, cen, s0, r = s.q; k = float(np.median(s.scale)); q = np.array([nums(x) for x in row.split(';')]); T = np.zeros((len(r.bones), 3)); M = np.tile(np.eye(3), (len(r.bones), 1, 1)); T[s.order] = q[:, :3]; M[s.order] = rotations(q[:, 3:]); P = np.array([b[2] for b in r.bones])*k; base = T.mean(0); T = T-base; v, n = np.zeros_like(r.v), np.zeros_like(r.v)
        for i in range(4): b = r.bi[:, i]; w = r.bw[:, i:i+1]; v += w*(np.einsum('nij,nj->ni', M[b], r.v*k-P[b])+T[b]); n += w*np.einsum('nij,nj->ni', M[b], r.n)
        me.vertices.foreach_set('co', v.astype(np.float32).ravel()); me.normals_split_custom_set_from_vertices(n/np.maximum(np.linalg.norm(n, axis=1)[:, None], 1e-6)); me.update(); s.o.matrix_world = C4 @ Matrix.Translation(base); s.points = v+base
    def hide(s):
        if s.o: s.o.hide_render = True
    def drop(s):
        if s.o: bpy.data.objects.remove(s.o); s.o = None

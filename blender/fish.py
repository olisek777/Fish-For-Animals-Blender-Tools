# V4 fish: build, compare with the design board, export, check.
#   blender -b --factory-startup -P blender/fish.py -- a03 [b01 ...] [--draft] [--clips] [--pose=clip:second]
# --draft builds only the shape and the comparison sheet (build/fish/a03.jpg). Without it the game files, the .blend, the .glb,
# the icon and the manifest row are written as well.
import sys, os, json, time, traceback, importlib, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from mathutils import Vector, Quaternion
import kit, fishkit
from kit import ROOT
ARGS = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
PACK = os.path.join(os.path.dirname(ROOT), 'Fish_V4'); OUT = os.path.join(ROOT, 'build', 'fish'); os.makedirs(OUT, exist_ok=True)
BOARD = dict(a='A_Laguna.png', b='B_Miod_i_Sad.png', c='C_Burza_i_Ksiezyc.png', d='D_Slonce_i_Lod.png')
BG = '#F3F7FD'

# -- pictures as arrays, rows from the top ---------------------------------------------------------------------------------
def load(path):
    im = bpy.data.images.load(path, check_existing=False); w, h = im.size; a = np.empty(w*h*4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(h, w, 4)[::-1]
def save(path, a):
    h, w = a.shape[:2]; im = bpy.data.images.new('out', w, h, alpha=False); q = np.ones((h, w, 4), np.float32); q[..., :3] = np.clip(a[..., :3], 0, 1); im.pixels.foreach_set(q[::-1].ravel()); im.filepath_raw = path; im.file_format = 'JPEG' if path.endswith('.jpg') else 'PNG'; bpy.context.scene.render.image_settings.quality = 93; im.save(); bpy.data.images.remove(im)
def zoom(a, w, h):  # bilinear
    H, W = a.shape[:2]; y = np.clip((np.arange(h)+.5)*H/h-.5, 0, H-1); x = np.clip((np.arange(w)+.5)*W/w-.5, 0, W-1); i, j = np.minimum(y.astype(int), H-2), np.minimum(x.astype(int), W-2); fy, fx = (y-i)[:, None, None], (x-j)[None, :, None]; a = a if a.ndim == 3 else a[..., None]
    return (a[i][:, j]*(1-fy)*(1-fx)+a[i+1][:, j]*fy*(1-fx)+a[i][:, j+1]*(1-fy)*fx+a[i+1][:, j+1]*fy*fx)
def biggest(mask):  # the largest connected piece, so neighbours on the board do not count
    H, W = mask.shape; lab = np.zeros((H, W), int); best = (0, 0); n = 0
    for sy, sx in zip(*np.nonzero(mask)):
        if lab[sy, sx]: continue
        n += 1; st = [(sy, sx)]; lab[sy, sx] = n; c = 0
        while st:
            y, x = st.pop(); c += 1
            for yy, xx in ((y+1, x), (y-1, x), (y, x+1), (y, x-1)):
                if 0 <= yy < H and 0 <= xx < W and mask[yy, xx] and not lab[yy, xx]: lab[yy, xx] = n; st.append((yy, xx))
        best = max(best, (c, n))
    return lab == best[1]
def cell(key, box):  # crop of the board and the silhouette in it
    a = load(os.path.join(PACK, BOARD[key[0]]))[..., :3]; x0, x1, y0, y1 = box; p = 6; a = a[max(0, y0-p):y1+p, max(0, x0-p):x1+p]; bg = np.median(np.concatenate([a[:4].reshape(-1, 3), a[-4:].reshape(-1, 3)]), 0); d = np.abs(a-bg).max(-1); m = d > 0.055; m = biggest(m)
    return a, m, bg
def rect(m): ys, xs = np.nonzero(m.any(1))[0], np.nonzero(m.any(0))[0]; return xs[0], xs[-1]+1, ys[0], ys[-1]+1

# -- the photo booth -------------------------------------------------------------------------------------------------------
def booth(samples=32):
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = samples; sc.eevee.use_shadows = True; sc.eevee.use_raytracing = False; sc.render.film_transparent = True; sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; b = nt.nodes['Background']; g, s, r = nt.nodes.new('ShaderNodeTexCoord'), nt.nodes.new('ShaderNodeSeparateXYZ'), nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(g.outputs['Generated'], s.inputs[0]); nt.links.new(s.outputs[2], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs[0]); e = r.color_ramp.elements; e[0].position, e[1].position = 0.30, 0.85; e[0].color, e[1].color = (0.80, 0.76, 0.72, 1), (1, 1, 1, 1); b.inputs[1].default_value = 0.78
    for name, en, ang, d in (('Key', 1.7, 0.35, (-0.5, 0.7, -0.75)), ('Fill', 0.5, 0.8, (-0.6, -0.8, -0.2)), ('Rim', 0.6, 0.3, (0.7, -0.6, -0.5))): l = bpy.data.lights.new(name, 'SUN'); l.energy = en; l.angle = ang; o = bpy.data.objects.new(name, l); o.rotation_euler = Vector(d).to_track_quat('-Z', 'Y').to_euler(); bpy.context.collection.objects.link(o)
    c = bpy.data.cameras.new('Cam'); o = bpy.data.objects.new('Cam', c); bpy.context.collection.objects.link(o); sc.camera = o; c.sensor_fit = 'HORIZONTAL'; return o
def photo(cam, at, reach, az, el, w, h, fov=17, lean=0):  # az: degrees from the pure side view towards the front, el: height
    a, e = math.radians(az), math.radians(el); d = Vector((math.cos(a)*math.cos(e), -math.sin(a)*math.cos(e), math.sin(e))); at = Vector(at); sc = bpy.context.scene; cam.data.angle = math.radians(fov); far = reach/math.tan(math.radians(fov)/2); cam.location = at+d*far; up = 'Y'; cam.rotation_euler = ((-d).to_track_quat('-Z', up) @ Quaternion((0, 0, 1), -math.radians(lean))).to_euler(); cam.data.clip_start, cam.data.clip_end = far*0.05, far*4
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100; p = os.path.join(OUT, f'tmp_{os.getpid()}.png'); sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.filepath = p; bpy.ops.render.render(write_still=True); a = load(p); os.remove(p); return a
def over(a, bg): return a[..., :3]*a[..., 3:]+np.asarray(bg)*(1-a[..., 3:])
def sheet(m, obs, key, box, view, tall=640, X=None):
    """Board | model | both outlines, and below it the sides the board does not show. With a measured lens (X.far) the model lies on the board exactly
    where its points were read off; without one the two bounding boxes are fitted."""
    cam = booth(); lo, hi = kit.bounds(obs); c = (lo+hi)/2; size = float(np.linalg.norm(hi-lo))/2; bg = np.array(kit.rgb(BG)); out = []; score = None
    ref, mask, rb = cell(key, box); az, el = view[:2]; k = tall/ref.shape[0]; W, H = int(ref.shape[1]*k), tall; big = zoom(ref, W, H); bm = zoom(mask.astype(float), W, H)[..., 0] > 0.5; x0, x1, y0, y1 = rect(bm)
    shot = photo(cam, c, size*1.15, az, el, 1000, 1000, view[2] if len(view) > 2 else 17, view[3] if len(view) > 3 else 0); mm = shot[..., 3] > 0.5; a0, a1, b0, b1 = rect(mm); s = math.sqrt((x1-x0)*(y1-y0)/((a1-a0)*(b1-b0))); n = int(1000*s); mine = zoom(np.concatenate([shot[..., :3]*shot[..., 3:], shot[..., 3:]], -1), n, n); cx, cy = (a0+a1)/2*s, (b0+b1)/2*s; ox, oy = int((x0+x1)/2-cx), int((y0+y1)/2-cy)
    if X is not None and X.far is not None: e = X.seen(np.array(c)/m.G); s = X.K*k/2*size*1.15/(500*m.G); n = int(round(1000*s)); mine = zoom(np.concatenate([shot[..., :3]*shot[..., 3:], shot[..., 3:]], -1), n, n); ox, oy = int(round((box[0]+e[0]/2-max(0, box[0]-6))*k-n/2)), int(round((box[2]+e[1]/2-max(0, box[2]-6))*k-n/2))
    pic = np.zeros((H, W, 4)); ys, xs = np.mgrid[0:H, 0:W]; u, v = xs-ox, ys-oy; ok = (u >= 0) & (u < n) & (v >= 0) & (v < n); pic[ok] = mine[v[ok], u[ok]]; mm = pic[..., 3] > 0.5; score = float((mm & bm).sum()/max(1, (mm | bm).sum())); mypic = pic[..., :3]+rb*(1-pic[..., 3:])
    edge = lambda q: q ^ (np.roll(q, 2, 0) & np.roll(q, -2, 0) & np.roll(q, 2, 1) & np.roll(q, -2, 1) & q); lay = 0.5*big+0.5*mypic; lay[edge(bm)] = (0.05, 0.35, 1); lay[edge(mm)] = (1, 0.1, 0.1); top = np.concatenate([big, mypic, lay], 1)
    small = []; sw = top.shape[1]//5; extra = [(88, 4), (150, 14), (-35, 16), (180, 5), (20, -62)]
    for i, (a, e) in enumerate(extra): small.append(over(photo(cam, c, size*1.02, a, e, sw, 330), bg))
    low = np.concatenate(small, 1); low = np.concatenate([low, np.tile(bg, (330, top.shape[1]-low.shape[1], 1))], 1) if low.shape[1] < top.shape[1] else low[:, :top.shape[1]]; save(os.path.join(OUT, key+'.jpg'), np.concatenate([top, low], 0)); return round(score, 3), cam, c, size

# -- everything for one fish -----------------------------------------------------------------------------------------------
def flatten(obs):  # nothing but the paint
    nt = obs['body'].data.materials[0].node_tree; b = nt.nodes['Principled BSDF']; src = b.inputs['Base Color'].links[0].from_socket; nt.links.new(src, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1; nt.links.remove(b.inputs['Base Color'].links[0]); b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Specular IOR Level'].default_value = 0
def make(key):
    t0 = time.time(); kit.reset(); mod = importlib.import_module('fish_'+key[0]); f, box, view = mod.FISH[key]; draft = '--draft' in ARGS
    m = f(); m.clips = {} if draft and '--clips' not in ARGS else m.clips; obs, info = fishkit.finish(m); t1 = time.time(); X = getattr(getattr(mod, 'over', None), 'X', None)
    if '--flatsheet' in ARGS: flatten(obs); sheet(m, obs, key, box, view, X=X); os.replace(os.path.join(OUT, key+'.jpg'), os.path.join(OUT, key+'_fs.jpg')); return print('FLATSHEET', key)
    iou, cam, c, size = sheet(m, obs, key, box, view, X=X); info['iou'] = iou
    if X is not None: e = X.seen(np.array(c)/m.G); print('LENS', key, 'should be lens(%.0f, %.0f, %.1f)' % (e[0], e[1], size*1.15/math.tan(math.radians(view[2] if len(view) > 2 else 17)/2)/m.G), 'is', None if X.far is None else (X.cx, X.cy, X.far))  # where the camera of the comparison really stands, in the fish's own units
    for a in ARGS:
        if a.startswith('--pose='):
            a, *near = a.split('@'); near = [float(x) for x in near[0].split(',')] if near else None  # --pose=clip:t1,t2@share of the length seen,y,z (share of the box),az,el = three close pictures a row
            clip, *ts = a[7:].split(':'); ts = [float(x) for x in ts[0].split(',')]; obs['rig'].animation_data.action = bpy.data.actions[f'{m.name}_{clip}']; pics = []; lo_, hi_ = kit.bounds(obs); per = 3 if near else 5
            for t in ts: fr = 1+t*30; bpy.context.scene.frame_set(int(fr), subframe=fr % 1); pics.append(over(photo(cam, c, size*1.2, 30, 10, 420, 360), kit.rgb(BG)) if not near else over(photo(cam, (0, lo_[1]+(hi_[1]-lo_[1])*near[1], lo_[2]+(hi_[2]-lo_[2])*near[2]), (hi_[1]-lo_[1])*near[0]/2, near[3], near[4], 700, 560), kit.rgb(BG)))
            while len(pics) % per: pics.append(np.tile(kit.rgb(BG), (*pics[0].shape[:2], 1)))
            save(os.path.join(OUT, f'{key}_{clip}{"_near" if near else ""}.jpg'), np.concatenate([np.concatenate(pics[i:i+per], 1) for i in range(0, len(pics), per)], 0)); obs['rig'].animation_data.action = None; bpy.context.scene.frame_set(1)
            for pb in obs['rig'].pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    if '--flat' in ARGS:  # paint without any light
        flatten(obs)
    for i, a in enumerate(a for a in ARGS if a.startswith('--zoom')):  # --zoom=az,el,share of the length seen,y,z (share of the box)
        q = [float(x) for x in a[7:].split(',')] if '=' in a else [37, 9, 0.5, 0.25, 0.55]; lo, hi = kit.bounds(obs); at = (0, lo[1]+(hi[1]-lo[1])*q[3], lo[2]+(hi[2]-lo[2])*q[4]); save(os.path.join(OUT, f'{key}_{"flat" if "--flat" in ARGS else "zoom"}{i or ""}.jpg'), over(photo(cam, at, (hi[1]-lo[1])*q[2]/2, q[0], q[1], 1200, 900), kit.rgb(BG)))
    if not draft: import fishout; info.update(fishout.deliver(m, obs, info, key, cam, c, size))
    print('FISH', key, 'iou', iou, 'build', round(t1-t0, 1), 'all', round(time.time()-t0, 1), json.dumps(info, default=str))
if __name__ == '__main__':
    bad = []
    for key in [a for a in ARGS if not a.startswith('--')]:
        try: make(key)
        except Exception: traceback.print_exc(); bad.append(key)
    print('DONE bad', bad)

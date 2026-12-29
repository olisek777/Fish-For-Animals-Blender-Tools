# The new species of V4.3: builds them by name, saves the game files, an icon, the .blend and the .glb.
#   blender -b --factory-startup -P blender/shoal.py -- 05_01 [05_02 ...] [--draft]
# --draft: only the shape and the picture (build/shoal/ffb05_01.png), no clips, no .blend, no .glb. A species enters the game through tools/shoal_ready.py.
import sys, os, json, time, traceback, importlib; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np, struct, base64, glob, zstandard
import kit, fishkit, fish, fishout, shoalkit
from kit import ROOT
ARGS = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []; DRAFT = '--draft' in ARGS
OUT = os.path.join(ROOT, 'build', 'shoal'); GIVE = os.path.join(os.path.dirname(ROOT), 'Modele_V43', 'Ryby'); MESH = os.path.join(ROOT, 'assets', 'mesh'); os.makedirs(OUT, exist_ok=True)
def parts(n): return [p for p in [os.path.join(MESH, n+'.txt')]+[os.path.join(MESH, f'{n}~{i}.txt') for i in range(2, 9)] if os.path.exists(p)]
def slim(n):
    """Drops the digits nobody sees (places finer than a 4000th of the length, a sixteenth of a texel), so the text packs tighter. The format stays."""
    ps = parts(n); b = zstandard.ZstdDecompressor().decompress(base64.b64decode(''.join(open(p).read() for p in ps)[1:])); mg, nv, nt, nb, k = struct.unpack_from('<4sHHBf', b, 0); at = 13
    for _ in range(nb): at += 14+b[at]
    uv = mg == b'SKM2'; w = 12+(8 if nb else 0)+(4 if uv else 0); r = np.frombuffer(b, np.uint8, nv*w, at).reshape(nv, w).copy(); p = r[:, :6].copy().view('<i2').astype(int); r[:, :6] = (np.round(p/8)*8).clip(-32000, 32000).astype('<i2').view(np.uint8)
    q = r[:, 6:9].view(np.int8).astype(int); r[:, 6:9] = (np.round(q/3)*3).clip(-120, 120).astype(np.int8).view(np.uint8)
    if uv: t = r[:, -4:].copy().view('<u2').astype(int); r[:, -4:] = (np.round(t/16)*16).clip(0, 65535).astype('<u2').view(np.uint8)
    if nb: g = r[:, 16:20].astype(int); f = np.minimum(np.round(g[:, 1:]/8)*8, 255).astype(int); over = f.sum(1) > 255; f[over] = g[over, 1:]; r[:, 17:20] = f; r[:, 16] = 255-f.sum(1)
    kit.pack(os.path.join(MESH, n), b[:at]+r.tobytes()+b[at+nv*w:])
def thin(n, kind='.Color', step=6):  # the colour map in slightly wider steps
    ps = parts(n+kind); b = zstandard.ZstdDecompressor().decompress(base64.b64decode(''.join(open(p).read() for p in ps)[1:])); a = np.frombuffer(b, np.uint8, offset=4).astype(int); [os.remove(p) for p in ps]; return kit.pack(os.path.join(MESH, n+kind), b[:4]+np.clip(np.round((a-(128 if kind == '.Normal' else 0))/step)*step+(128 if kind == '.Normal' else 0), 0, 255).astype(np.uint8).tobytes())
def make(key):
    t0 = time.time(); id = 'ffb'+key; mod = importlib.import_module('shoal_z'+key[:2]); kit.reset(); m = shoalkit.SHOAL[id](); m = getattr(m, 'm', m); view_ = getattr(m, 'view', (32, 9)); m.clips = {} if DRAFT else m.clips
    obs, info = fishkit.finish(m); info['clipBytes'] = info.get('clipBytes', 0); t1 = time.time()
    for n in (id, id+'.lod1', id+'.glow'):
        if parts(n): slim(n) if n != id+'.glow' or 'glow' in obs else [os.remove(p) for p in parts(n)]
    thin(id); thin(id, '.Normal', 12); info['bytes'] = {k: sum(os.path.getsize(p) for p in parts(id+x)) for k, x in (('mesh', ''), ('lod1', '.lod1'), ('glow', '.glow'), ('Color', '.Color'), ('Normal', '.Normal'), ('Rough', '.Rough'))}; info['kB'] = round((sum(info['bytes'].values())+info['clipBytes'])/1000)
    cam = fish.booth(); lo, hi = kit.bounds(obs); c = (lo+hi)/2; size = float(np.linalg.norm(hi-lo))/2; ic = fish.photo(cam, c, size*0.99, view_[0], view_[1], 512, 512, lean=view_[2] if len(view_) > 2 else 0); fishout.png(os.path.join(OUT, id+'.png'), ic)
    if '--turn' in ARGS: bg = kit.rgb('#F3F7FD'); fish.save(os.path.join(OUT, id+'_turn.jpg'), np.concatenate([fish.over(fish.photo(cam, c, size*0.95, a, e, 700, 560), bg) for a, e in ((0, 0), (78, 6), (140, 18), (20, -40))], 1))
    if not DRAFT:
        D = {k: os.path.join(GIVE, k) for k in ('Source', 'Export', 'Ikony')}; [os.makedirs(d, exist_ok=True) for d in D.values()]; fishout.png(os.path.join(D['Ikony'], id+'.png'), ic); rig = obs['rig']; bpy.context.scene.render.fps = 30; body = [o for k, o in obs.items() if k != 'rig']
        for im in bpy.data.images:
            if im.name.startswith(id) and not im.packed_file: im.pack()
        m.low.hide_set(False); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(D['Source'], id+'.blend'), compress=True, copy=True); m.low.hide_set(True)
        bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in [*body, rig]]; bpy.context.view_layer.objects.active = rig; bpy.ops.export_scene.gltf(filepath=os.path.join(D['Export'], id+'.glb'), export_format='GLB', use_selection=True, export_animations=True, export_animation_mode='ACTIONS', export_vertex_color='NONE', export_yup=True)
    json.dump(info, open(os.path.join(OUT, id+('.draft' if DRAFT else '')+'.json'), 'w'), default=str); print('SHOAL', id, info['kB'], 'KB', info['bytes'], 'clips', info['clipBytes'], 'tris', info['body']['tris'], info['lod1']['tris'], 'bones', info['bones'], 'px', round(info['pixels'], 2), 'size', info['size'], 'build', round(t1-t0, 1), 'all', round(time.time()-t0, 1), flush=True)
if __name__ == '__main__':
    bad = []
    for key in [a for a in ARGS if not a.startswith('--')]:
        try: make(key)
        except Exception: traceback.print_exc(); bad.append(key)
    print('DONE bad', bad)

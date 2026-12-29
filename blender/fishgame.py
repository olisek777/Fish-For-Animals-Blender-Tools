# The fish as the game reads them (mesh and map files) in the light the game reported at the pier, floating over its water.
#   blender -b --factory-startup -P blender/fishgame.py -- <out.jpg> <columns> ffa4_a03 [ffa4_a03.lod1 ...] [az=40] [w=560] [h=420] [air=<recorded light line>]
import bpy, sys, os, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from view import *
a = sys.argv[sys.argv.index('--')+1:]; opt = dict(x.split('=', 1) for x in a if '=' in x); a = [x for x in a if '=' not in x]; out, cols, names = a[0], int(a[1]), a[2:]; w, h = int(opt.get('w', 560)), int(opt.get('h', 420)); az = float(opt.get('az', 40))
V = View(w, h, 1500, 16); V.river(-400, 900); V.sky(); V.air(opt.get('air', '8.001|0.8564,0.4948,0.1478|255,226,214|0.4|1.6|26,72,129|182,177,185|2.6|-0.28|120,176,240').split('|')); pics = []
for i, n in enumerate(names):
    old = [o for o in V.sc.objects if o.name.startswith('ffa4')]
    for o in old: bpy.data.objects.remove(o)
    q = V.mesh(n); r = q[3]
    for nm in [n]+([n+'.glow'] if n+'.glow.txt' in FILES else []):
        g = V.mesh(nm); o = V.obj(nm, g[0]); o.color = (1, 1, 1, 1); V.dress(o, True, nm.endswith('.glow'), False, nm if g[3].uv is not None and nm+'.Color.txt' in FILES else None); o.matrix_world = C4 @ Matrix.Translation((0, 3.2-g[3].center[1]*0-r.center[1], -60))
    size = float(np.linalg.norm(r.size)); t = math.radians(az); d = size*1.55; at = (0, 3.2, -60+r.center[2]); V.look((at[0]-math.cos(t)*d, at[1]+size*.16, at[2]-math.sin(t)*d), at, 38); p = f'{out}_{os.getpid()}_{i}.png'; V.sc.render.image_settings.file_format = 'PNG'; V.shot(p); im = bpy.data.images.load(p); pics.append(np.array(im.pixels[:], np.float32).reshape(h, w, 4)[::-1]); bpy.data.images.remove(im); os.remove(p)
while len(pics) % cols: pics.append(np.ones_like(pics[0]))
s = np.concatenate([np.concatenate(pics[i:i+cols], 1) for i in range(0, len(pics), cols)]); im = bpy.data.images.new('o', s.shape[1], s.shape[0]); im.pixels.foreach_set(s[::-1].ravel()); im.filepath_raw = out; im.file_format = 'JPEG'; im.save(); print('GAME', out, s.shape)

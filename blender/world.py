# Draws the running game's world (tests/world_dump.luau -> build/film/<dump>.txt), so the map can be judged and corrected
# without a Studio screenshot.
# blender -b --factory-startup -P blender/world.py -- <dump> <out prefix> <w> <h> <name=x,y,z:x,y,z:fov> [...] [save=file.blend] [far=1200] [plus=file.py]
import bpy, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from view import *
a = sys.argv[sys.argv.index('--')+1:]; dump, out, W, H = os.path.abspath(a[0]), os.path.abspath(a[1]), int(a[2]), int(a[3]); opt = {x.split('=', 1)[0]: x.split('=', 1)[1] for x in a[4:] if x.startswith(('save=', 'far=', 'plus='))}
views = [x.split('=', 1) for x in a[4:] if not x.startswith(('save=', 'far=', 'plus='))]; V = View(W, H, float(opt.get('far', 1300)), 24)
rows = [l.split('|') for l in open(dump, encoding='utf-8').read().split('\n') if l]; missing, count = {}, 0
for r in rows[1:]:
    kind, name, cf, size, col, material, clear, center, parent = r
    if kind == 'Water': p, z = nums(cf), nums(size); V.pool(p[:3], (z[0], z[2])); continue
    b = Body(V, kind, name, center if ',' in center else '0,0,0', '')
    if b.missing: missing[name] = missing.get(name, 0)+1; continue
    b.set(cf, size, col, material, clear); count += 1
print('WORLD', count, 'parts', 'missing', missing)
at = float(np.median([-float(r[2].split(',')[2]) for r in rows[1:] if r[8] in ('Near', 'Light', 'Extra')] or [0])); any(r[8] == 'Terrain' for r in rows[1:]) or V.ground(); V.river(at-900, at+1500); V.sky(); L = rows[0]
V.air(L[1:])
if 'plus' in opt: exec(compile(open(opt['plus'], encoding='utf-8').read(), opt['plus'], 'exec'))
for n, v in views: e, z, f = v.split(':'); V.look(nums(e), nums(z), float(f)); V.shot(f'{out}_{n}.jpg')
if 'save' in opt: bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(opt['save']), compress=True)

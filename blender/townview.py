# The town from its plan with the newest meshes, without Studio: blender -b -P blender/townview.py -- <out prefix> <w> <h> <name=eye:at:fov> … [world=dump.txt] [solo=Mesh,Mesh] [far=]
# Reads build/film/plan.txt (tools/plan.luau). Pieces without a mesh stand as plain blocks. The river comes from a recorded world.
import bpy, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from view import *
a = sys.argv[sys.argv.index('--')+1:]; out, W, H = os.path.abspath(a[0]), int(a[1]), int(a[2]); keys = ('world=', 'solo=', 'far=', 'save=', 'plan='); opt = {x.split('=', 1)[0]: x.split('=', 1)[1] for x in a[3:] if x.startswith(keys)}; views = [x.split('=', 1) for x in a[3:] if not x.startswith(keys)]
V = View(W, H, float(opt.get('far', 1500)), 32); dump = [l.split('|') for l in open(os.path.join(ROOT, 'build', 'film', opt.get('world', 'town_1.txt')), encoding='utf-8').read().split('\n') if l]; solo = opt['solo'].split(',') if 'solo' in opt else None
def place(me, cen, cf, scale, col, tex=False, neon=False, clear=0.0):  # cf: position and rotation rows of the game
    o = V.obj('t', me); m = Matrix(((cf[3], cf[4], cf[5], cf[0]), (cf[6], cf[7], cf[8], cf[1]), (cf[9], cf[10], cf[11], cf[2]), (0, 0, 0, 1))); o.matrix_world = C4 @ m @ Matrix.Diagonal((*scale, 1)) @ Matrix.Translation(-Vector(cen)); o.color = (*lin(col), 1-clear); V.dress(o, tex, neon, clear > 0.01); return o
plan = [l.split('|') for l in open(os.path.join(ROOT, 'build', 'film', opt.get('plan', 'plan.txt')), encoding='utf-8').read().split('\n') if l]; have = lambda n: n+'.txt' in FILES; plain = set(); own = {r[1] for r in plan if r[0] == 'T'}
for kind, name, cf, size, col, material, clear, center, parent in dump[1:]:
    if parent in ('Living', 'Harbor') or name.split('.')[0] in own: continue
    if kind == 'Water': p, z = nums(cf), nums(size); V.pool(p[:3], (z[0], z[2])); continue
    b = Body(V, kind, name, center if ',' in center else '0,0,0', '')
    if not b.missing: b.set(cf, size, col, material, clear)
font = next((bpy.data.fonts.load(os.path.join(d, 'Nunito-Regular.ttf')) for d in sorted((os.path.join(os.environ['LOCALAPPDATA'], 'Roblox', 'Versions', v, 'content', 'fonts') for v in os.listdir(os.path.join(os.environ['LOCALAPPDATA'], 'Roblox', 'Versions'))), reverse=True) if os.path.exists(os.path.join(d, 'Nunito-Regular.ttf'))), None)
for r in plan:
    k = r[0]; cf = nums(r[2])
    if k == 'T':
        n, s = r[1], float(r[3])
        if have(n) and (not solo or n in solo):
            for part, neon in ((n, False), (n+'.glow', True), (n+'.spin', False)):
                if have(part): q = V.mesh(part); place(q[0], (0, 0, 0), cf, (s, s, s), '255,255,255', True, neon)
        else: z = nums(r[4]); plain.add(n); cf = [cf[0]+cf[4]*z[1]/2, cf[1]+cf[7]*z[1]/2, cf[2]+cf[10]*z[1]/2]+cf[3:]; place(V.prim('Block')[0], (0, 0, 0), cf, z, r[5])
    elif k == 'G':
        if not (r[1] and any(have(r[1]+x) for x in ('', 'A')) and not solo): place(V.prim('WedgePart' if r[3] == '1' else 'Block')[0], (0, 0, 0), cf, nums(r[4]), r[5])
    elif k == 'W': z = nums(r[4]); V.pool((cf[0], cf[1]+0.1, cf[2]), (z[0], z[2]))
    elif k == 'F': w, h = float(r[3]), float(r[4]); place(V.prim('Block')[0], (0, 0, 0), [cf[0]+cf[4]*-h/2, cf[1]-h/2, cf[2]+cf[10]*-h/2]+cf[3:], (w, h, 0.5), '214,240,246')
    elif k == 'S' and font:
        for side in ((1, -1) if r[1] == '1' else (1,)):
            c = bpy.data.curves.new('s', 'FONT'); c.body = r[5]; c.font = font; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.size = 1; c.offset = .012; o = V.obj('s', c); bpy.context.view_layer.update(); d = o.dimensions; w, h = float(r[3])-0.5, float(r[4])-0.3; q = min(w/max(d.x, .01), h/0.78)
            m = Matrix(((cf[3], cf[4], cf[5], cf[0]), (cf[6], cf[7], cf[8], cf[1]), (cf[9], cf[10], cf[11], cf[2]), (0, 0, 0, 1))); o.matrix_world = C4 @ m @ Matrix.Translation((0, 0, -0.18*side)) @ (Matrix.Rotation(math.pi, 4, 'Y') if side > 0 else Matrix.Identity(4)) @ Matrix.Diagonal((q, q, q, 1)); c.materials.append(None); o.color = (.93, .97, .95, 1); V.dress(o, False, False, False)
at = float(np.median([-float(r[2].split(',')[2]) for r in dump[1:] if r[8] in ('Near', 'Light', 'Extra')] or [0])); V.river(at-900, at+1500); V.sky(); V.air(dump[0][1:]); print('TOWN plain blocks:', ' '.join(sorted(plain)))
for n, v in views: e, z, f = v.split(':'); V.look(nums(e), nums(z), float(f)); V.shot(f'{out}_{n}.jpg')
if 'save' in opt: bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(opt['save']), compress=True)

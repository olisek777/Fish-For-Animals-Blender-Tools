# blender -b -P blender/build.py -- [--no-shots] name name ...   ("all" builds everything)
import sys, os, json, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, importlib, traceback, numpy as np, math
import kit
from kit import ROOT
reg = {}; args = sys.argv[sys.argv.index('--')+1:]; only = [a[4:] for a in args if a.startswith('mod=')]; args = [a for a in args if not a.startswith('mod=')]
# mod=<file> loads that module alone, so several people can work at once without breaking each other's builds
for mod in only or ('heroes', 'coat', 'gear', 'land', 'realm', 'stars', 'port', 'town', 'shops', 'works', 'nature', 'monument', 'floors', 'boats', 'folk', 'statue', 'peaks', 'arrival', 'cast4', 'coast', 'homes', 'haven', 'foam', 'floats', 'baits', 'lucky', 'mutate', 'reef', 'spray', 'medals', 'rods', 'events', 'gifts', 'title', 'vessel', 'boosts', 'throwables', 'arsenal'):  # later files replace earlier versions of the same name
    if os.path.exists(os.path.join(ROOT, 'blender', mod+'.py')): reg.update({k: (mod, f) for k, f in importlib.import_module(mod).ALL.items()})
shots = '--no-shots' not in args; names = [a for a in args if not a.startswith('--')]; names = list(reg) if names == ['all'] else [r for a in names for r in reg if r == a or (a.endswith('*') and r.startswith(a[:-1]))]
manp = os.path.join(ROOT, 'blender', 'built.json'); man = json.load(open(manp)) if os.path.exists(manp) else {}; bad = []
for n in names:
    t0 = time.time()
    try:
        kit.reset(); mod, f = reg[n]; m = f(); obs, info = kit.finish(m); lo, hi = kit.bounds(obs); info['size'] = [round(float(x), 2) for x in hi-lo]; info['source'] = f'blender/{mod}.py'; info['blend'] = f'blender/scenes/{n}.blend'
        kit.stage(obs); [setattr(o, 'hide_render', True) for k, o in obs.items() if k == 'glow' and os.environ.get('NOGLOW')]; os.makedirs(os.path.join(ROOT, 'blender', 'scenes'), exist_ok=True)
        c, r = (lo+hi)/2, float(np.linalg.norm(hi-lo))/2
        if shots:
            views = [(38, 14), (90, 4), (0, 8), (150, 26)] if m.clips else [(155, 12) if n.startswith('Land') and '.spin' not in n else (35, 18)]
            for i, (a, e) in enumerate(views): kit.shoot(os.path.join(ROOT, 'build', os.environ.get('PV', 'pv'), f'{n}_{i}.png'), c, r*0.86, a, e, (460, 360))
            for i, (cc, rr, a, e) in enumerate(getattr(m, 'view', [])): kit.shoot(os.path.join(ROOT, 'build', os.environ.get('PV', 'pv'), f'{n}_f{i}.png'), cc, rr, a, e, (920, 720) if '--big' in args else (460, 360))
            if '--reveal' in args and 'rig' in obs and any(k.startswith('reveal_') for k in m.clips):  # acting check: evenly spaced stills through the take
                obs['rig'].animation_data.action = bpy.data.actions[f'{m.name}_{next(k for k in m.clips if k.startswith("reveal_"))}']; sec = next(v for k, v in m.clips.items() if k.startswith('reveal_'))[0]
                for k in range(16): t = 0.24+(sec-0.24)*k/15 if '--from' not in args else 0; bpy.context.scene.frame_set(int(1+t*30)); cc, rr = (m.view[0][0], m.view[0][1]) if '--face' in args else (c, r*0.8); kit.shoot(os.path.join(ROOT, 'build', os.environ.get('PV', 'pv'), f'{n}_r{k:02d}.png'), cc, rr, 38, 8, (460, 360))
            if 'rig' in obs and m.clips and '--poses' in args:
                k = 0
                for cn, fr in (('breach', 13), ('breach', 27), ('struggle', 8), ('signature', 30)):
                    a = bpy.data.actions.get(f'{m.name}_{cn}')
                    if a: obs['rig'].animation_data.action = a; bpy.context.scene.frame_set(fr); kit.shoot(os.path.join(ROOT, 'build', os.environ.get('PV', 'pv'), f'{n}_p{k}.png'), c, r*0.95, 48, 12, (460, 360)); k += 1
        if 'rig' in obs and m.clips: obs['rig'].animation_data.action = bpy.data.actions.get(m.name+'_idle')
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, info['blend']), compress=True); info['seconds'] = round(time.time()-t0, 1); man[n] = info
        far = mod == 'realm' and n.startswith(('Bank', 'Flora', 'Hill', 'Land', 'Shore', 'Lagoon')) and '.spin' not in n
        if far or n in getattr(importlib.import_module(mod), 'FAR', ()):  # a third of the triangles for everything beyond the near stretch
            import realm, tk; kit.reset(); realm.LOW = tk.LOW = True  # both kits name the light copy <name>.lod1
            k = info['body']['tris']; kit.CAP = next((c for p, c in (('Bank', 3800), ('Flora', max(420, int(k*0.34))), ('Shore', 1300), ('LagoonRim', 2900), ('Land', 5200), ('Home', 2600)) if n.startswith(p)), 0)
            try: info['lod1'] = kit.finish(f())[1]['body']
            finally: realm.LOW = tk.LOW = False; kit.CAP = 0
        print('BUILT', n, json.dumps(info))
    except Exception: traceback.print_exc(); bad.append(n)
lock = manp+'.lock'
for _ in range(200):
    try: os.close(os.open(lock, os.O_CREAT | os.O_EXCL)); break
    except OSError: time.sleep(0.1)
try: man = {**(json.load(open(manp)) if os.path.exists(manp) else {}), **{n: man[n] for n in names if n in man and n not in bad}}; json.dump(man, open(manp, 'w'), indent=1)
finally: os.path.exists(lock) and os.remove(lock)
print('DONE', len(names)-len(bad), 'failed', bad)

if any(n.startswith('Bank') for n in names):
    import realm; realm.heights()

# What a finished V4 fish leaves behind: an editable .blend, a .glb with every clip, the atlas as pictures, an icon, and the
# measurements behind its manifest row. The .glb is read back into an empty scene and compared with the original, still and in motion.
import bpy, json, os, sys, unicodedata, numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree
import kit, fishkit, view
from kit import ROOT
OUT = fishkit.OUT4; PACK = os.path.join(os.path.dirname(ROOT), 'Fish_V4')
def slug(s): s = s.replace('ł', 'l').replace('Ł', 'L'); return ''.join(ch for ch in unicodedata.normalize('NFKD', s) if ch.isascii() and (ch.isalnum() or ch == ' ')).strip().replace(' ', '_')
def png(path, a):  # rows from the top, RGB or RGBA 0..1
    h, w = a.shape[:2]; q = np.ones((h, w, 4), np.float32); q[..., :a.shape[2]] = np.clip(a, 0, 1); im = bpy.data.images.new('out', w, h, alpha=a.shape[2] == 4); im.alpha_mode = 'STRAIGHT'; im.pixels.foreach_set(q[::-1].ravel()); im.filepath_raw = path; im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im)
def evaluated(ob): dg = bpy.context.evaluated_depsgraph_get(); e = ob.evaluated_get(dg); me = e.to_mesh(); a = np.empty(len(me.vertices)*3); me.vertices.foreach_get('co', a); a = a.reshape(-1, 3)@np.array(e.matrix_world.to_3x3()).T+np.array(e.matrix_world.translation); e.to_mesh_clear(); return a
def act(rig, name, fr):
    rig.animation_data_create(); a = next((x for x in bpy.data.actions if x.name.split('.')[0] == name), None); rig.animation_data.action = a
    if a is not None and getattr(a, 'slots', None) and rig.animation_data.action_slot is None: rig.animation_data.action_slot = a.slots[0]
    bpy.context.scene.frame_set(fr); bpy.context.view_layer.update(); return a is not None
def worst(a, b):  # how far the points of b lie from the nearest of a
    t = KDTree(len(a)); [t.insert(p, i) for i, p in enumerate(a)]; t.balance(); return float(max(t.find(Vector(p))[2] for p in b[::max(1, len(b)//4000)]))
def gamecheck(name):  # the text the game reads: faces turned outwards, weights whole, normals agreeing with the faces
    r = view.read(name); a, b, c = (r.v[r.f[:, k]] for k in range(3)); n = np.cross(b-a, c-a); vol = float(np.sum(a*n)/6); m = r.n[r.f].mean(1); k = np.linalg.norm(n, axis=1) > 1e-9; agree = float((np.sum(n*m, 1)[k] > 0).mean()); return dict(volume=round(vol, 3), facesAgree=round(agree, 4), size=[round(float(x), 2) for x in r.size])
def deliver(m, obs, info, key, cam, c, size):
    import fish; sc = bpy.context.scene; sc.render.fps = 30; row = next(r for r in json.load(open(os.path.join(PACK, 'Ryby.json'), encoding='utf8')) if r['id'] == m.name); base = f'{m.name}_{slug(row["nazwa"])}'; D = {k: os.path.join(OUT, k) for k in ('Source', 'Export', 'Textures', 'Previews', 'Manifest')}; [os.makedirs(d, exist_ok=True) for d in D.values()]
    view_ = fish.importlib.import_module('fish_'+key[0]).FISH[key][2]; ic = fish.photo(cam, c, size*0.99, view_[0], view_[1], 512, 512); png(os.path.join(D['Previews'], base+'_ikona.png'), ic)
    for k, a in m.maps.items(): png(os.path.join(D['Textures'], f'{base}_{k}.png'), np.asarray(a))
    old = os.path.join(ROOT, 'build', 'fish', key+'.jpg')
    if os.path.exists(old): import shutil; shutil.copyfile(old, os.path.join(D['Previews'], base+'_porownanie.jpg'))
    rig, body = obs['rig'], obs['body']; parts = [o for k, o in obs.items() if k != 'rig']; clip = f'{m.name}_struggle'; has = act(rig, clip, 9); posed = evaluated(body); rig.animation_data.action = None
    for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    sc.frame_set(1); bpy.context.view_layer.update(); rest = evaluated(body); moved = float(np.linalg.norm(posed-rest, axis=1).max()); n_act = len([a for a in bpy.data.actions if a.name.startswith(m.name+'_')])
    m.low.hide_set(False)
    for im in bpy.data.images:
        if im.name.startswith(m.name) and not im.packed_file: im.pack()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(D['Source'], base+'.blend'), compress=True, copy=True)
    m.low.hide_set(True); bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in [*parts, rig]]; bpy.context.view_layer.objects.active = rig; glb = os.path.join(D['Export'], base+'.glb')
    bpy.ops.export_scene.gltf(filepath=glb, export_format='GLB', use_selection=True, export_animations=True, export_animation_mode='ACTIONS', export_vertex_color='NONE', export_yup=True, export_image_format='AUTO')
    chk = {k: gamecheck(m.name+x) for k, x in (('gra', ''), ('gra_daleko', '.lod1'))}; before = [x for x in rest.max(0)-rest.min(0)]
    kit.reset(); bpy.context.scene.render.fps = 30; bpy.ops.import_scene.gltf(filepath=glb); meshes = [o for o in bpy.data.objects if o.type == 'MESH' and any(x.type == 'ARMATURE' for x in o.modifiers)]; r2 = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); b2 = max(meshes, key=lambda o: len(o.data.vertices)); sc = bpy.context.scene
    if r2.animation_data: r2.animation_data.action = None
    for pb in r2.pose.bones: pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    bpy.context.view_layer.update(); still = evaluated(b2); after = still.max(0)-still.min(0); ok = act(r2, clip, 9); motion = evaluated(b2); L = max(before)
    res = dict(skala=[round(float(after[i]/before[i]), 4) for i in range(3)], skalaSzkieletu=round(float(r2.scale[0]), 3), kosci=len(r2.data.bones), materialy=len({s.material.name for o in meshes for s in o.material_slots if s.material}), obrazy=len([i for i in bpy.data.images if i.size[0] > 1]), klipy=len(bpy.data.actions), bladSpoczynek=round(worst(rest, still)/L, 5), bladWRuchu=round(worst(posed, motion)/L, 5) if ok and has else None, najwiekszyRuch=round(moved/L, 3))
    good = all(abs(x-1) < 0.002 for x in res['skala']) and res['skalaSzkieletu'] == 1 and res['kosci'] == len(m.bones) and res['klipy'] == n_act and res['bladSpoczynek'] < 0.002 and (res['bladWRuchu'] or 0) < 0.004 and all(v['volume'] > 0 and v['facesAgree'] > (0.975 if k.endswith('daleko') else 0.985) for k, v in chk.items())
    rel = lambda p: os.path.relpath(p, os.path.dirname(ROOT)).replace('\\', '/'); game = sorted(f for d in ('mesh', 'clip') for f in (f'game/assets/{d}/{x}' for x in os.listdir(os.path.join(ROOT, 'assets', d)) if x.split('.')[0].split('~')[0] == m.name))
    man = dict(id=m.name, nazwa=row['nazwa'], biom=row['biom'], plansza=row['plansza'], rzad=row['rzad_od_gory'], strona=row['strona'], detal=row['detal'], ruch=row['ruch'], porownaj_z_V3=row['porownaj_z_V3'], blend=rel(os.path.join(D['Source'], base+'.blend')), glb=rel(glb), tekstury=[rel(os.path.join(D['Textures'], f'{base}_{k}.png')) for k in m.maps], ikona=rel(os.path.join(D['Previews'], base+'_ikona.png')), porownanie=rel(os.path.join(D['Previews'], base+'_porownanie.jpg')), pliki_gry=game, siatka=info['body'], daleka=info['lod1'], swiatlo=info.get('glow'), kosci=info['bones'], klipy=info.get('clips'), atlas=info['atlas'], bajty=sum(os.path.getsize(os.path.join(os.path.dirname(ROOT), g)) for g in game), zgodnosc_obrysu=info['iou'], ponowny_import=res, odczyt_gry=chk, sprawdzone=bool(good), assetId=None, stan_importu='w grze lokalnie jako tekst składany na kliencie (EditableMesh/EditableImage); niewysłane na konto Roblox')
    json.dump(man, open(os.path.join(D['Manifest'], m.name+'.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1); return dict(ok=good, reimport=res, game=chk, bytes=man['bajty'])

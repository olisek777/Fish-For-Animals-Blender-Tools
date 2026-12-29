# Interchange exports: every blender/scenes/*.blend -> assets/glb/<name>.glb, then a re-import check of rig, clips and size.
import bpy, glob, os, sys, json
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = os.path.join(root, 'assets', 'glb'); os.makedirs(out, exist_ok=True)
built = json.load(open(os.path.join(root, 'blender', 'built.json'), encoding='utf8'))
report = {}
for name in built:
    blend = os.path.join(root, 'blender', 'scenes', name+'.blend')
    if not os.path.exists(blend): report[name] = 'no blend'; continue
    bpy.ops.wm.open_mainfile(filepath=blend)
    path = os.path.join(out, name+'.glb')
    bpy.ops.object.select_all(action='DESELECT')
    for o in bpy.context.scene.objects:
        if o.type in ('MESH', 'ARMATURE') and not o.hide_render: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_animations=bool(built[name].get('clips')), export_animation_mode='ACTIONS', export_vertex_color='ACTIVE')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    arm = [o for o in bpy.data.objects if o.type == 'ARMATURE']
    report[name] = {'kb': os.path.getsize(path)//1024, 'bones': len(arm[0].data.bones) if arm else 0, 'actions': len(bpy.data.actions), 'tris': sum(len(p.vertices)-2 for o in bpy.data.objects if o.type == 'MESH' for p in o.data.polygons)}
json.dump(report, open(os.path.join(out, 'report.json'), 'w', encoding='utf8'), indent=1)
bad = [n for n, r in report.items() if isinstance(r, str) or ('bones' in built[n] and r['bones'] != built[n]['bones']) or r['actions'] != len(built[n].get('clips', []))]
print('GLB', len(report), 'mismatch', bad[:20], len(bad))

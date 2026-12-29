# Contact sheet of the stand-ins: every model above its own replacement. blender -b --factory-startup -P blender/proxyview.py -- <abs out.jpg> <columns> names…
import bpy, sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from view import View, C4, ROOT
from mathutils import Vector, Matrix
import numpy as np
out, cols, names = sys.argv[sys.argv.index('--')+1], int(sys.argv[sys.argv.index('--')+2]), sys.argv[sys.argv.index('--')+3:]
data = json.load(open(os.path.join(ROOT, 'build', 'proxy.json'))); v = View(cols*300, math.ceil(len(names)/cols)*560, samples=8); sc = v.sc
w = sc.world.node_tree.nodes['Background']; sc.world.node_tree.links.new(w.outputs[0], sc.world.node_tree.nodes['World Output'].inputs[0]); [sc.world.node_tree.links.remove(l) for l in list(w.inputs[0].links)]; w.inputs[0].default_value = (.62, .72, .78, 1); w.inputs[1].default_value = .85; v.fogk.default_value = 0
v.sun.energy = 3.4; v.so.rotation_euler = (math.radians(42), 0, math.radians(35)); turn = Matrix.Rotation(math.radians(24), 4, 'X') @ Matrix.Rotation(math.radians(-32), 4, 'Y')  # game space: seen from above, a little from the side
for i, n in enumerate(names):
    d = data[n]; lo, hi = Vector(d['box'][0]), Vector(d['box'][1]); mid = (lo+hi)/2; k = 1.62/max((hi-lo).length, .01); x, y = i % cols, i//cols
    for row in range(2):
        at = Matrix.Translation((x*2, -y*4-row*1.95, 0)) @ turn @ Matrix.Diagonal((k, k, k, 1)) @ Matrix.Translation(-mid)
        if row == 0:
            q = v.mesh(n); o = v.obj(n, q[0]); o.color = (1, 1, 1, 1); v.dress(o, True, n.endswith('.glow'), False, n if q[3].uv is not None else None); o.matrix_world = C4 @ at; continue
        for shape, p, M, s, c, b in d['parts']:
            o = v.obj('p', v.prim(('Ball', 'Block', 'Cylinder')[shape])[0]); o.color = (*((q/255)**2.2 for q in c), 1); v.dress(o, False, n.endswith('.glow'), False); m = Matrix(M).to_4x4(); m.translation = p; o.matrix_world = C4 @ at @ m @ Matrix.Diagonal((*s, 1))
rows = math.ceil(len(names)/cols); v.cam.type = 'ORTHO'; v.cam.sensor_fit = 'HORIZONTAL'; v.cam.ortho_scale = cols*2; eye = ((cols-1), -(rows*4-4+1.95)/2, 60); z = Vector((0, 0, 1)); m = Matrix(((1, 0, 0), (0, 1, 0), (0, 0, 1))).to_4x4(); m.translation = eye; v.co.matrix_world = C4 @ m; sc.render.resolution_y = int(cols*300*(rows*4)/(cols*2)); v.shot(out)

# Portraits for the menus, drawn from the very meshes and maps the game loads (the 32 V4 fish have theirs in Fish_Animated_V4/Previews).
#   blender -b --factory-startup -P blender/icons.py -- <out folder> [size=384] [names…]
import bpy, sys, os, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from view import *
a = sys.argv[sys.argv.index('--')+1:]; opt = dict(x.split('=', 1) for x in a if '=' in x); a = [x for x in a if '=' not in x]; OUT, ONLY = a[0], a[1:]; N = int(opt.get('size', 384))
os.makedirs(OUT, exist_ok=True)
V = View(N, N, 4000, 32); sc = V.sc; V.fogk.default_value = 0; V.sun.energy = 0
sc.render.film_transparent = True; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.eevee.use_shadows = True
nt = sc.world.node_tree; nt.nodes.clear(); o_, b = nt.nodes.new('ShaderNodeOutputWorld'), nt.nodes.new('ShaderNodeBackground'); nt.links.new(b.outputs[0], o_.inputs[0])
g, s_, r_ = nt.nodes.new('ShaderNodeTexCoord'), nt.nodes.new('ShaderNodeSeparateXYZ'), nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(g.outputs['Generated'], s_.inputs[0]); nt.links.new(s_.outputs[2], r_.inputs[0]); nt.links.new(r_.outputs[0], b.inputs[0])
e = r_.color_ramp.elements; e[0].position, e[1].position = .3, .85; e[0].color, e[1].color = (.62, .70, .80, 1), (1, 1, 1, 1); b.inputs[1].default_value = .62
LAMPS = []
def lamps(az):  # the lights stand with the camera, so every portrait is lit from its upper left
    for o in LAMPS: bpy.data.objects.remove(o)
    LAMPS.clear(); q = Matrix.Rotation(-math.radians(az), 4, 'Z')
    for en, ang, d, col in ((2.5, .3, (-.62, .62, -.72), (1, .97, .9)), (.6, .8, (-.6, -.8, -.1), (.86, .94, 1)), (1.6, .3, (.8, -.45, -.35), (.72, .92, 1))):
        l = bpy.data.lights.new('l', 'SUN'); l.energy, l.angle, l.color = en, ang, col; o = bpy.data.objects.new('l', l); o.rotation_euler = (q @ Vector(d)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o); LAMPS.append(o)
OBS = []
def put(name, m=None, tint=(1, 1, 1)):  # a mesh with its painted maps and its glowing layer, in game coordinates
    out = []
    for nm in [name]+([name+'.glow'] if name+'.glow.txt' in FILES else [])+([name+'.spin'] if name+'.spin.txt' in FILES else []):
        q = V.mesh(nm); o = V.obj(nm, q[0]); o.color = (*tint, 1); V.dress(o, True, nm.endswith('.glow'), False, nm if q[3].uv is not None and nm+'.Color.txt' in FILES else None); o.matrix_world = C4 @ (m or Matrix.Identity(4)); OBS.append(o); out.append(o)
    return out
def points():
    p = []
    for o in OBS:
        n = len(o.data.vertices); c = np.empty(n*3, np.float32); o.data.vertices.foreach_get('co', c); c = c.reshape(-1, 3); M = np.array(o.matrix_world); p.append(c@M[:3, :3].T+M[:3, 3])
    return np.concatenate(p)
def aim(az, el, fov=22, lean=0, pad=1.06, near=None):  # fits everything into the square
    lamps(az); V.cam.sensor_fit = 'HORIZONTAL'; a, e = math.radians(az), math.radians(el); d = Vector((math.cos(a)*math.cos(e), -math.sin(a)*math.cos(e), math.sin(e))); P = points(); at = Vector((P.min(0)+P.max(0))/2)
    q = (-d).to_track_quat('-Z', 'Y').to_matrix() @ Matrix.Rotation(-math.radians(lean), 3, 'Z'); k = math.tan(math.radians(fov)/2); V.cam.angle = math.radians(fov); L = (P-np.array(at))@np.array(q); far = 0
    for _ in range(6):
        far = float(np.max(np.abs(L[:, :2]-0)/k+L[:, 2:3])); z = far-L[:, 2]; u, v = L[:, 0]/z, L[:, 1]/z; at = at+(q @ Vector(((u.max()+u.min())/2*far, (v.max()+v.min())/2*far, 0))); L = (P-np.array(at))@np.array(q)
    far = float(np.max(np.abs(L[:, :2])/k+L[:, 2:3]))*pad; V.cam.clip_start, V.cam.clip_end = far*.02, far*6; M = q.to_4x4(); M.translation = at+d*far; V.co.matrix_world = M
def snap(name): V.shot(os.path.join(OUT, name+'.png'))
def clear():
    for o in OBS: bpy.data.objects.remove(o)
    OBS.clear()

T, R = Matrix.Translation, lambda a, ax: Matrix.Rotation(a, 4, ax)
JOBS = {}
def job(name, fn): JOBS[name] = fn
# animals of the first pack: azimuth from the pure side view toward the face, height of the lens
POSE = dict(AmberCrab=(64, 20), LanternRay=(48, 34), VineSkate=(48, 36), PearlManta=(52, 30), TeacupTurtle=(48, 20), OrbitSquid=(40, 12), CrownHydra=(58, 14), LensOwl=(66, 8), ReedHeron=(28, 8), HoneyBear=(56, 12), RiverOtter=(50, 14),
    PorcelainStag=(50, 10), ForgeRam=(52, 10), MoonFox=(50, 12), BoltLynx=(52, 12), BloomPanther=(50, 12), SkyRabbit=(52, 12), StormSeal=(48, 12), EclipseLeviathan=(44, 24), CrystalLeviathan=(44, 20), KiteSerpent=(38, 18), WaxwingEel=(40, 18), TideDragon=(48, 16))
for n in 'RiverOtter Bellfin ReedHeron PetalKoi LanternRay MoonFox AmberCrab WaxwingEel HoneyBear StormSeal Drumjaw BoltLynx CanopyAxolotl VineSkate BloomPanther TeacupTurtle PearlManta PorcelainStag Cinderfin FurnaceNewt ForgeRam PrismNarwhal OrbitSquid LensOwl NimbusWhale KiteSerpent SkyRabbit EclipseLeviathan CrownHydra TideDragon CrystalLeviathan'.split():
    job(n, lambda n=n: (put(n), aim(*POSE.get(n, (36, 10)))))
for n in ('Crumb', 'Pebble', 'Glowgrub', 'Stardrop'): job('Bait_'+n, lambda n=n: (put('Bait_'+n), aim(52, 24)))
for n in ('', '_Reed', '_Blossom', '_Bee', '_Storm', '_Orchid', '_Pearl', '_Ember', '_Aurora', '_Cloud', '_Moon'): job('Float'+n, lambda n=n: (put('Float'+n), aim(58, 14, lean=-16)))
for i in range(1, 8): job(f'Medal_{i}', lambda i=i: (put(f'Medal_{i}'), aim(90, 0, 8))) # straight from the front: the game writes the level into the face
# a rod with its reel: the whole of it across the picture, tip up on the right
def rod(n, axis=(.56, .62, .82), reel=(.62, -.5, -.35), fov=62):  # both directions as the picture shows them: right, up, away
    y = Vector((-axis[0], axis[1], axis[2])).normalized(); q = Vector((-reel[0], reel[1], reel[2])); z = -(q-y*q.dot(y)).normalized(); x = y.cross(z); m = Matrix((x, y, z)).transposed().to_4x4()
    put('Rod_'+n, m); put('Reel_'+n, m @ T((0, .85, -.42))); aim(90, 0, fov)
for n in ('Ocean', 'Shark', 'Golden', 'Abyssal'): job('Rod_'+n, lambda n=n: rod(n))
# what the bait collects, in the colours of the game (Deep.Colour)
for n, m, c in (('Green', 'DvClover', (74, 224, 92)), ('Blue', 'DvClover', (74, 168, 255)), ('Purple', 'DvClover', (186, 104, 255)), ('Golden', 'DvClover', (255, 204, 56)), ('Rainbow', 'DvRainbow', (255, 255, 255)), ('Crystal', 'DvCrystal', (255, 255, 255)), ('Thunder', 'DvThunder', (255, 255, 255)), ('Coin', 'DvCoin', (255, 255, 255))):
    job('Dive_'+n, lambda m=m, c=c: (put(m, None, tuple((x/255)**2.2 for x in c)), aim(76, 10, 14)))
for n in ('Distance2', 'Luck2', 'Luck3', 'Coins2', 'Speed2', 'ServerLuck', 'StarterPack'): job('Boost_'+n, lambda n=n: (put('Boost_'+n), aim(80 if n != 'StarterPack' else 62, 10 if n != 'StarterPack' else 22, 14)))
# things that exist only as pictures
def parts(ps):
    for p in ps:
        VV = np.array(p.V, np.float32); me = bpy.data.meshes.new('pic'); me.from_pydata([tuple(map(float, v)) for v in VV], [], [tuple(map(int, f)) for f in p.F]); me.update(); c = np.array([kit.rgb(q) if isinstance(q, str) else q for q in p.C], float)[:, :3]
        at = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.c_[np.clip(c, 0, 1)**2.2, np.ones(len(c))].ravel().astype(np.float32)); me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); me.materials.append(None); me.set_sharp_from_angle(angle=math.radians(getattr(p, 'angle', 40) or 40))
        o = V.obj('pic', me); o.color = (1, 1, 1, 1); V.dress(o, True, False, False, None); OBS.append(o)
VIEW_DECOR = dict(Arch=(80, 12), Wreck=(58, 20), Shell=(78, 16), Chest=(62, 18), Guardian=(48, 16), Lamp=(66, 10), Kelp=(80, 8), Crystal=(80, 14))
for n in ('Coral', 'Kelp', 'Arch', 'Anemone', 'Shell', 'Lamp', 'Chest', 'Wreck', 'Crystal', 'Guardian'): job('Decor_'+n, lambda n=n: (put('Decor_'+n), aim(*VIEW_DECOR.get(n, (76, 22)))))
import kit, baits, signs
VIEW = dict(Title=(90, 4), Coins=(84, 24), Spot=(70, 38), Tide=(74, 10)); [job(n, lambda n=n, f=f: (parts(f()), aim(*VIEW.get(n, (84, 12))))) for n, f in baits.PICS.items()]
for n, f in signs.PICS.items(): job(n, lambda f=f: (parts(f()), aim(84, 12)))
job('Ring', lambda: (put('SkyRing'), aim(62, 8)))
if __name__ == '__main__':
    for n, fn in JOBS.items():
        if ONLY and not any(n == x or (x.endswith('*') and n.startswith(x[:-1])) for x in ONLY): continue
        try: fn(); snap(n)
        except Exception as x: print('FAILED', n, repr(x))
        clear()
    print('ICONS', len(os.listdir(OUT)))

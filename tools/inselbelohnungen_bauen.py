"""Baut die zusätzlichen Inselbelohnungen (ab 1150 Perlen) und die Sonderschätze
als Sammlungen in knobelinsel.blend. Einmalig ausgeführt; das Ergebnis ist in der
.blend-Datei gespeichert. Aufruf: blender -b knobelinsel.blend -P tools/inselbelohnungen_bauen.py"""
import bpy, bmesh, math
from mathutils import Vector, Matrix

sc = bpy.context.scene
M = bpy.data.materials
def mat(name, rgb=None):
    if name not in M:
        m = M.new(name); m.diffuse_color = (*rgb, 1); m.roughness = .4
    return M[name]
mat('Whale blue', (0.12, 0.3, 0.62))

ISLAND = [bpy.data.objects[n] for n in ('Icosphere.001', 'Icosphere.002')]
def ground(x, y, objs=None):
    best = 0.0
    for o in objs or ISLAND:
        inv = o.matrix_world.inverted()
        a = inv @ Vector((x, y, 20)); b = inv @ Vector((x, y, -20))
        ok, loc, _, _ = o.ray_cast(a, (b - a).normalized())
        if ok: best = max(best, (o.matrix_world @ loc).z)
    return best

def coll(name):
    for c in list(sc.collection.children):
        if c.name == name:
            for o in list(c.objects): bpy.data.objects.remove(o)
            bpy.data.collections.remove(c)
    c = bpy.data.collections.new(name); sc.collection.children.link(c); return c

def put(o, c, m):
    for u in list(o.users_collection): u.objects.unlink(o)
    c.objects.link(o)
    if m:
        o.data.materials.clear(); o.data.materials.append(M[m])
    for p in o.data.polygons: p.use_smooth = False
    return o

def ico(c, m, loc, scale, sub=1, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=1, location=loc, rotation=rot, scale=scale)
    return put(bpy.context.object, c, m)
def cone(c, m, loc, r1, r2, h, v=8, rot=(0, 0, 0), scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_cone_add(vertices=v, radius1=r1, radius2=r2, depth=h, location=loc, rotation=rot, scale=scale)
    return put(bpy.context.object, c, m)
def cyl(c, m, loc, r, h, v=8, rot=(0, 0, 0), scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=h, location=loc, rotation=rot, scale=scale)
    return put(bpy.context.object, c, m)
def box(c, m, loc, size, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot, scale=size)
    o = put(bpy.context.object, c, m)
    b = o.modifiers.new('Bevel', 'BEVEL'); b.width = min(size) * .18; b.segments = 2
    return o
def rod(c, m, a, b, r):
    a, b = Vector(a), Vector(b); d = b - a
    o = cyl(c, m, (a + b) / 2, r, d.length, v=6)
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y'); return o
def mesh(c, m, name, verts, faces, loc=(0, 0, 0)):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(name, me); o.location = loc; c.objects.link(o); return put(o, c, m)
def flower_star(c, m, ctr, r, n=5, h=.05, rot=0):
    vs, fs = [], []
    for i in range(2 * n):
        a = rot + math.pi * i / n; rr = r if i % 2 == 0 else r * .42
        vs.append((rr * math.cos(a), rr * math.sin(a), 0))
    k = len(vs); vs += [(x, y, h) for x, y, _ in vs]; vs += [(0, 0, 0), (0, 0, h * 1.6)]
    for i in range(k):
        j = (i + 1) % k
        fs += [(i, j, j + k, i + k), (2 * k, j, i), (2 * k + 1, i + k, j + k)]
    return mesh(c, m, 'Star', vs, fs, ctr)

# ---------- Perlenkette ----------
# 1150 Muscheln und Seestern (vorne links im Sand)
c = coll('1150 Perlen · Muscheln')
for (x, y, m, s, rz) in [(-2.55, -1.45, 'Hibiscus pink', .13, .4), (-2.2, -1.6, 'Warm white', .11, -.6), (-1.95, -1.42, 'Hibiscus pink', .09, 1.2)]:
    z = ground(x, y)
    o = cone(c, m, (x, y, z + .03), s, .02, .07, v=10, rot=(0, 0, rz), scale=(1, .8, 1))
    for i in range(4):
        rod(c, 'Warm white' if m != 'Warm white' else 'Apricot sand', (x, y, z + .07), (x + s * math.cos(rz + i * .5 - .75), y + s * math.sin(rz + i * .5 - .75) * .8, z + .02), .008)
x, y = -3.0, -1.2; flower_star(c, 'Coral red', (x, y, ground(x, y) + .005), .2, rot=.3)

# 1300 Lagerfeuer (vorne rechts)
c = coll('1300 Perlen · Lagerfeuer')
x, y = 2.35, -1.5; z = ground(x, y)
for i in range(8):
    a = i * math.pi / 4; ico(c, 'Sea stone', (x + .26 * math.cos(a), y + .2 * math.sin(a), z + .03), (.07, .06, .05))
for a in (0, 1.1, 2.2):
    cyl(c, 'Palm bark', (x, y, z + .06), .035, .42, rot=(math.pi / 2, 0, a))
cone(c, 'Coral red', (x, y, z + .27), .12, 0, .34, v=7)
cone(c, 'Honey gold', (x + .02, y - .05, z + .2), .08, 0, .22, v=6)

# 1500 Nachbarinsel (vorne links im Meer)
c = coll('1500 Perlen · Nachbarinsel')
IX, IY = -3.75, -3.45
for src, k in [('Icosphere', 1), ('Icosphere.001', 1), ('Icosphere.002', 1)]:
    s = bpy.data.objects[src]; o = s.copy(); o.data = s.data.copy(); c.objects.link(o)
    for u in list(o.users_collection):
        if u != c: u.objects.unlink(o)
    o.location = (IX + s.location.x * .3, IY + s.location.y * .3, s.location.z * .75 - .05)
    o.scale = (s.scale.x * .32, s.scale.y * .36, s.scale.z * .7)
for i, (dx, dy) in enumerate([(1.05, .1), (1.2, -.15), (-1.15, .15)]):
    ico(c, 'Sea stone', (IX + dx, IY + dy, .2), (.16, .14, .17 + .04 * i))
ISLE = [o for o in c.objects if o.data.materials and o.data.materials[0].name in ('Apricot sand', 'Meadow')]
bpy.context.view_layer.update()
gi = lambda x, y: ground(x, y, ISLE)

# 1700 Steg
c = coll('1700 Perlen · Steg')
A = Vector((-2.45, -1.72)); B = Vector((-3.25, -2.95)); d = (B - A); L = d.length; ang = math.atan2(d.y, d.x)
za, zb = ground(*A) + .02, gi(*B) + .02; n = 9
for i in range(n):
    t = (i + .5) / n; p = A + d * t; z = za + (zb - za) * t
    box(c, 'Palm bark' if i % 2 else 'Dark walnut', (p.x, p.y, z), (L / n * .82, .5, .045), rot=(0, 0, ang))
for t in (.15, .5, .85):
    p = A + d * t; z = za + (zb - za) * t
    for side in (-1, 1):
        off = Vector((-math.sin(ang), math.cos(ang))) * .25 * side
        rod(c, 'Dark walnut', (p.x + off.x, p.y + off.y, -.35), (p.x + off.x, p.y + off.y, z + .18), .035)

# 1900 Palme auf der Nachbarinsel (Kopie der 65er-Palme, kleiner)
c = coll('1900 Perlen · Palme')
src = bpy.data.collections['0065 Perlen · Palme']; base = Vector((-2.23, -0.81, 0.5)); tgt = Vector((-4.2, -3.25, gi(-4.2, -3.25)))
s = .8
for so in src.objects:
    o = so.copy(); c.objects.link(o)
    o.location = tgt + (so.location - base) * s; o.scale = so.scale * s

# 2100 Zelt
c = coll('2100 Perlen · Zelt')
x, y = -3.15, -3.75; z = gi(x, y) - .02; Lx, W, H = .62, .55, .48
mesh(c, 'Coral red', 'Zelt', [(-Lx/2, -W/2, 0), (Lx/2, -W/2, 0), (Lx/2, W/2, 0), (-Lx/2, W/2, 0), (-Lx/2, 0, H), (Lx/2, 0, H)],
     [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1)], (x, y, z)).rotation_euler = (0, 0, math.radians(90))
mesh(c, 'Dark walnut', 'Zelteingang', [(-.12, 0, 0), (.12, 0, 0), (0, 0, .3)], [(0, 1, 2)], (x + .01, y - .315, z + .01)).rotation_euler = (0, 0, 0)
rod(c, 'Palm bark', (x, y - .3, z + .45), (x, y - .3, z + .62), .015)
mesh(c, 'Honey gold', 'Wimpel', [(0, 0, 0), (.16, 0, -.05), (0, 0, -.1)], [(0, 1, 2)], (x, y - .3, z + .62))

# 2300 Delfin (springt vorne im Meer)
c = coll('2300 Perlen · Delfin')
x, y, z = .55, -3.05, .55; tilt = math.radians(-28)
body = ico(c, 'Lagoon teal', (x, y, z), (.48, .17, .19), sub=2, rot=(0, tilt, 0))
ico(c, 'Warm white', (x + .03, y - .02, z - .07), (.36, .13, .1), sub=2, rot=(0, tilt, 0))
R = Matrix.Rotation(tilt, 3, 'Y')
def rel(v): return Vector((x, y, z)) + R @ Vector(v)
cone(c, 'Lagoon teal', rel((-.02, 0, .2)), .1, 0, .2, v=6, rot=(0, tilt - .5, 0), scale=(1, .35, 1))
cone(c, 'Lagoon teal', rel((.5, 0, 0)), .06, .02, .14, v=6, rot=(0, tilt + math.pi / 2, 0))
for sy in (-1, 1):
    cone(c, 'Lagoon teal', rel((-.48, .07 * sy, 0)), .1, 0, .2, v=4, rot=(0, tilt - math.pi / 2, .35 * sy), scale=(1, .3, 1))
ico(c, 'Dark walnut', rel((.32, -.14, .06)), (.025, .02, .025))
for i in range(7):
    a = i * 2 * math.pi / 7; ico(c, 'Warm white', (x - .55 + .22 * math.cos(a), y + .14 * math.sin(a), .02), (.06, .05, .05 + .03 * (i % 2)))

# 2550 Windmühle (Nachbarinsel, links)
c = coll('2550 Perlen · Windmühle')
x, y = -4.85, -3.45; z = gi(x, y) - .03
cone(c, 'Warm white', (x, y, z + .55), .28, .17, 1.1, v=8)
for k in range(3): cyl(c, 'Coral red', (x, y, z + .2 + k * .35), .27 - k * .035, .05, v=8)
cone(c, 'Coral red', (x, y, z + 1.25), .23, 0, .32, v=8)
hub = Vector((x, y - .25, z + 1.07)); ico(c, 'Honey gold', hub, (.06, .06, .06))
for i in range(4):
    a = math.radians(20 + 90 * i); dv = Vector((math.cos(a), 0, math.sin(a)))
    p = hub + dv * .36 - Vector((0, .02, 0))
    box(c, 'Apricot sand', p, (.55, .02, .14), rot=(0, -a, 0))

# 2800 Ruderboot
c = coll('2800 Perlen · Ruderboot')
x, y = -1.55, -3.35
cone(c, 'Coral red', (x, y, .05), .2, .34, .2, v=12, scale=(1.7, .75, 1))
cyl(c, 'Warm white', (x, y, .15), .3, .03, v=12, scale=(1.75, .7, 1))
box(c, 'Palm bark', (x, y, .13), (.12, .42, .04))
for s in (-1, 1): rod(c, 'Palm bark', (x - .25, y + .12 * s, .2), (x + .45, y + .5 * s, -.02), .02)

# 3050 Heißluftballon (links am Himmel)
c = coll('3050 Perlen · Heißluftballon')
x, y, z = -4.75, 1.2, 2.95
ico(c, 'Hibiscus pink', (x, y, z), (.5, .5, .58), sub=2)
for k, m in enumerate(('Honey gold', 'Warm white')):
    cyl(c, m, (x, y, z + .18 - k * .3), .5 - .02 * k, .1, v=16, scale=(1.01, 1.01, 1))
cone(c, 'Hibiscus pink', (x, y, z - .55), .3, .1, .2, v=12)
box(c, 'Palm bark', (x, y, z - .95), (.22, .22, .16))
for sx in (-1, 1):
    for sy in (-1, 1): rod(c, 'Dark walnut', (x + .1 * sx, y + .1 * sy, z - .87), (x + .12 * sx, y + .12 * sy, z - .6), .008)

# 3300 Fernrohr (vorne im Sand der großen Insel)
c = coll('3300 Perlen · Fernrohr')
x, y = -1.5, -1.55; z = ground(x, y); top = Vector((x, y, z + .45))
for i in range(3):
    a = i * 2 * math.pi / 3 + .3; rod(c, 'Dark walnut', top, (x + .18 * math.cos(a), y + .18 * math.sin(a), z), .015)
tube = cyl(c, 'Honey gold', top + Vector((.08, 0, .1)), .055, .55, v=10, rot=(0, math.radians(60), 0))
cyl(c, 'Lagoon teal', top + Vector((.32, 0, .24)), .07, .06, v=10, rot=(0, math.radians(60), 0))

# 3550 Feuerwerk (am Himmel)
c = coll('3550 Perlen · Feuerwerk')
for (cx, cz, m1, m2, r) in [(-.45, 3.45, 'Hibiscus pink', 'Honey gold', .34), (1.25, 3.4, 'Lagoon teal', 'Warm white', .3)]:
    ctr = Vector((cx, 3.0, cz)); ico(c, m2, ctr, (.06, .06, .06))
    for i in range(12):
        a = i * math.pi / 6; dv = Vector((math.cos(a), 0, math.sin(a)))
        rod(c, m1, ctr + dv * r * .35, ctr + dv * r * .85, .018)
        ico(c, m2 if i % 2 else m1, ctr + dv * r, (.045, .045, .045))

# ---------- Sonderschätze (eigene Ebenen, liegen vor allem anderen) ----------
c = coll('Sonder turtle · Schildkröte')
x, y = 1.25, -4.15
ico(c, 'Frond0', (x, y, .08), (.36, .3, .2), sub=2)
for i in range(5):
    a = i * 2 * math.pi / 5; ico(c, 'Frond2', (x + .17 * math.cos(a), y + .14 * math.sin(a) - .05, .2), (.08, .07, .05))
ico(c, 'Meadow', (x + .42, y - .05, .1), (.12, .1, .1), sub=2)
ico(c, 'Dark walnut', (x + .5, y - .13, .14), (.02, .02, .02))
for sx in (-1, 1):
    for sy in (-1, 1): ico(c, 'Meadow', (x + .2 * sx, y + .27 * sy, .02), (.14, .06, .03), rot=(0, 0, .5 * sx * sy))

c = coll('Sonder mosaic · Mosaik-Floß')
x, y = -.95, -4.25
box(c, 'Palm bark', (x, y, .02), (.9, .55, .08))
board = Vector((x, y + .05, .5)); box(c, 'Warm white', board, (.72, .05, .72), rot=(math.radians(-8), 0, 0))
cols = ['Coral red', 'Lagoon teal', 'Honey gold']
for i in range(3):
    for j in range(3):
        box(c, cols[(i + j) % 3], board + Vector(((j - 1) * .21, -.035, (1 - i) * .21)), (.18, .03, .18), rot=(math.radians(-8), 0, 0))
rod(c, 'Dark walnut', (x, y + .2, .05), (x, y + .12, .45), .02)

c = coll('Sonder buoys · Bojen')
for i in range(4):
    x, y = 3.95 + i * .42, -3.95 - .05 * i; m = 'Honey gold' if i == 2 else 'Coral red'
    ico(c, m, (x, y, .08), (.13, .13, .12), sub=2); cone(c, m, (x, y, .3), .1, .03, .3, v=8)
    cyl(c, 'Warm white', (x, y, .25), .085, .06, v=8)
    ico(c, 'Warm white', (x, y, .48), (.04, .04, .04))

c = coll('Sonder bottle · Flaschenpost')
x, y = 2.75, -4.35; rot = (0, math.radians(80), .4)
cyl(c, 'Lagoon teal', (x, y, .1), .1, .45, v=10, rot=rot)
cyl(c, 'Warm white', (x, y, .1), .06, .3, v=8, rot=rot)
d = Matrix.Rotation(.4, 3, 'Z') @ Matrix.Rotation(math.radians(80), 3, 'Y') @ Vector((0, 0, 1))
cyl(c, 'Lagoon teal', Vector((x, y, .1)) + d * .3, .045, .16, v=8, rot=rot)
cyl(c, 'Palm bark', Vector((x, y, .1)) + d * .4, .05, .06, v=8, rot=rot)

c = coll('Sonder whales · Wale')
for (x, y, s) in [(5.15, -1.85, 1.0), (4.45, -2.2, .55)]:
    ico(c, 'Whale blue', (x, y, .12 * s), (.6 * s, .3 * s, .26 * s), sub=2)
    ico(c, 'Warm white', (x + .05 * s, y - .06 * s, .02), (.45 * s, .22 * s, .1 * s), sub=2)
    for sy in (-1, 1): cone(c, 'Whale blue', (x + .62 * s, y + .1 * sy * s, .22 * s), .13 * s, 0, .25 * s, v=4, rot=(0, math.radians(-60), .5 * sy), scale=(1, .35, 1))
    ico(c, 'Dark walnut', (x - .38 * s, y - .25 * s, .17 * s), (.03 * s, .02 * s, .03 * s))
    for k in range(4):
        a = k * math.pi / 3 + math.pi / 6
        ico(c, 'Shallows', (x - .15 * s + .14 * s * math.cos(a), y, .45 * s + .14 * s * math.sin(a)), (.05 * s, .05 * s, .05 * s))

c = coll('Sonder kite · Drachen')
x, y, z = 5.25, 1.5, 3.05
mesh(c, 'Coral red', 'Drachen', [(0, 0, .42), (.28, 0, 0), (0, 0, -.5), (-.28, 0, 0)], [(0, 1, 2, 3)], (x, y, z)).rotation_euler = (0, math.radians(-15), 0)
mesh(c, 'Honey gold', 'Drachen2', [(0, -.005, .42), (.28, -.005, 0), (0, -.005, 0)], [(0, 1, 2)], (x, y, z)).rotation_euler = (0, math.radians(-15), 0)
mesh(c, 'Honey gold', 'Drachen3', [(0, -.005, -.5), (-.28, -.005, 0), (0, -.005, 0)], [(0, 1, 2)], (x, y, z)).rotation_euler = (0, math.radians(-15), 0)
prev = Vector((x - .12, y, z - .5))
for k in range(5):
    nxt = prev + Vector((-.05 + .08 * (k % 2), 0, -.16)); rod(c, 'Dark walnut', prev, nxt, .006)
    mesh(c, ['Lagoon teal', 'Hibiscus pink'][k % 2], 'Schleife', [(-.06, 0, .03), (.06, 0, -.03), (.06, 0, .03), (-.06, 0, -.03)], [(0, 3, 2, 1)], nxt); prev = nxt

c = coll('Sonder crown · Krone')
x, y, z = -3.05, .25, 2.88
cyl(c, 'Honey gold', (x, y, z), .24, .14, v=12)
for i in range(6):
    a = i * math.pi / 3; cone(c, 'Honey gold', (x + .23 * math.cos(a), y + .23 * math.sin(a), z + .16), .065, 0, .2, v=4)
    if i in (4, 5): ico(c, 'Hibiscus pink', (x + .245 * math.cos(a), y + .245 * math.sin(a), z), (.04, .04, .04))

# Kamera etwas weiter weg, damit alles Platz hat
sc.camera.data.ortho_scale = 12.0

"""Rendert alle Inselbilder nach assets/island/.
Aufruf: blender -b knobelinsel.blend -P tools/insel_rendern.py
- Sammlung "NNNN Perlen · …": Stufe der Perlenkette -> assets/island/N.webp (enthält alle Stufen bis N)
- Sammlung "Sonder <id> · …": Sonderschatz als eigene Ebene -> assets/island/m-<id>.webp
  (die Insel wird dabei als Holdout gerechnet, damit Verdeckungen stimmen)"""
import bpy, re, os
sc = bpy.context.scene
out = bpy.path.abspath('//assets/island/')
os.makedirs(out, exist_ok=True)
lcs = {lc.collection.name: lc for lc in bpy.context.view_layer.layer_collection.children}
chain, special = [], []
for name in lcs:
    m = re.match(r'^(\d{4}) Perlen', name)
    if m: chain.append((int(m.group(1)), name))
    m = re.match(r'^Sonder (\w+)', name)
    if m: special.append((m.group(1), name))
chain.sort()
def render(path):
    sc.render.filepath = path; bpy.ops.render.render(write_still=True)
only = os.environ.get('INSEL_NUR')  # optional: nur diese Datei rendern, z. B. "1150" oder "m-turtle"
for t in [0] + [t for t, _ in chain]:
    if only and only != str(t): continue
    for name, lc in lcs.items():
        lc.holdout = False
        m = re.match(r'^(\d{4}) Perlen', name)
        lc.exclude = bool(m and int(m.group(1)) > t) or name.startswith('Sonder ')
    render(out + f'{t}.webp')
for sid, sname in special:
    if only and only != 'm-' + sid: continue
    for name, lc in lcs.items():
        lc.exclude = name.startswith('Sonder ') and name != sname
        lc.holdout = name != sname
    render(out + f'm-{sid}.webp')
for lc in lcs.values(): lc.exclude = False; lc.holdout = False

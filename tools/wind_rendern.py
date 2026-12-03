"""blender -b knobelinsel.blend -P tools/wind_rendern.py (benötigt Pillow).
Atlas je Stufe: Grundbild oben, sichtbare bewegliche Teile darunter.
"""
import json
import math
import re
import tempfile
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
from PIL import Image

scene = bpy.context.scene
width, height = scene.render.resolution_x, scene.render.resolution_y
out = Path(bpy.path.abspath('//assets/island/wind'))
out.mkdir(exist_ok=True)
collections = bpy.context.view_layer.layer_collection.children
stages = {0}
layers = []
atlas_x, atlas_y, row_height = 0, height, 0


def project(point):
    uv = world_to_camera_view(scene, scene.camera, point)
    return (uv.x * width, (1 - uv.y) * height)


for lc in sorted(collections, key=lambda lc: lc.name):
    match = re.match(r'(\d+) Perlen', lc.name)
    stage = int(match[1]) if match else 0
    stages.add(stage)
    objs = list(lc.collection.objects)
    leaves = sorted((o for o in objs if o.name.startswith('Palm leaf')), key=lambda o: o.name)
    if leaves:
        kind, objs = 'palm', leaves
    elif 'Fahne' in lc.name:
        kind, objs = 'flag', [bpy.data.objects['Waving pennant']]
    elif 'boot' in lc.name:
        kind = 'boat'
    else:
        continue
    coords = [project(o.matrix_world @ Vector(corner)) for o in objs for corner in o.bound_box]
    x, y = [math.floor(min(p[i] for p in coords)) - 3 for i in range(2)]
    right, bottom = [math.ceil(max(p[i] for p in coords)) + 3 for i in range(2)]
    w, h = right - x, bottom - y
    if atlas_x + w > width:
        atlas_x, atlas_y, row_height = 0, atlas_y + row_height, 0
    if kind == 'boat':
        pivot = (x + w / 2, y + h * .83)
    else:
        obj = objs[0]
        pivot = project(obj.matrix_world @ obj.data.vertices[0].co)
    layout = dict(stage=stage, kind=kind, x=x, y=y, w=w, h=h, u=atlas_x, v=atlas_y,
                  px=round(pivot[0]-x, 1), py=round(pivot[1]-y, 1))
    layers.append((layout, set(objs)))
    atlas_x += w
    row_height = max(row_height, h)

atlas_height = atlas_y + row_height
moving = set.union(*(objs for _, objs in layers))
geometry = [o for o in scene.objects if o.type in {'MESH', 'CURVE'}]
scene.render.image_settings.file_format = 'PNG'
scene.render.use_crop_to_border = True


def render(path):
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    with Image.open(path) as frame:
        return frame.convert('RGBA')


with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp) / 'pass.png'
    for stage in sorted(stages):
        for lc in collections:
            match = re.match(r'(\d+) Perlen', lc.name)
            lc.exclude = lc.name.startswith('Sonder ') or bool(match and int(match[1]) > stage)
            lc.holdout = False
        for o in geometry:
            # Camera-only exclusion keeps the original cast shadows on the ground.
            o.visible_camera = o not in moving
            o.is_holdout = False
        scene.render.use_border = False
        atlas = Image.new('RGBA', (width, atlas_height))
        atlas.paste(render(path), (0, 0))
        scene.render.use_border = True
        for info, objs in layers:
            if info['stage'] > stage:
                continue
            for o in geometry:
                o.visible_camera = True
                o.is_holdout = o not in objs
            x, y, w, h = (info[key] for key in ('x', 'y', 'w', 'h'))
            # A fraction of a pixel avoids round-off in Blender's integer crop.
            r = scene.render
            r.border_min_x, r.border_max_x = (x+.1)/width, (x+w+.1)/width
            r.border_min_y, r.border_max_y = (height-y-h+.1)/height, (height-y+.1)/height
            sprite = render(path)
            assert sprite.size == (w, h), (sprite.size, info)
            atlas.paste(sprite, (info['u'], info['v']))
        atlas.save(out / f'{stage}.webp', quality=90, method=6)

data = dict(width=width, height=atlas_height, sceneHeight=height, layers=[info for info, _ in layers])
(out / 'layout.js').write_text('const islandWind = ' + json.dumps(data, indent=2) + ';\n')

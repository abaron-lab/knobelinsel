"""Blender-Treffermasken exportieren.
blender -b knobelinsel.blend --python-exit-code 1 -P tools/insel_treffer_rendern.py
Benötigt Pillow in Blenders Python-Umgebung.
"""
import re
import tempfile
from pathlib import Path

import bpy
from PIL import Image

scene = bpy.context.scene
layers = bpy.context.view_layer.layer_collection.children
rewards = sorted((int(match[1]), layer) for layer in layers
                 if (match := re.match(r'^(\d+) Perlen', layer.name)))
base = layers['Startinsel und Beleuchtung']
out = Path(bpy.path.abspath('//assets/island/hits'))
out.mkdir(exist_ok=True)

# Render object IDs with the same camera and depth as the artwork.
material = bpy.data.materials.new('Treffermaske')
material.use_nodes = True
nodes = material.node_tree.nodes
nodes.clear()
info = nodes.new('ShaderNodeObjectInfo')
emission = nodes.new('ShaderNodeEmission')
output = nodes.new('ShaderNodeOutputMaterial')
material.node_tree.links.new(info.outputs['Color'], emission.inputs['Color'])
material.node_tree.links.new(emission.outputs[0], output.inputs['Surface'])
bpy.context.view_layer.material_override = material
scene.view_settings.view_transform = 'Raw'
scene.cycles.samples = 1
scene.cycles.use_denoising = False
scene.cycles.pixel_filter_type = 'BOX'
scene.render.resolution_percentage = 50
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGB'
scene.render.dither_intensity = 0

for layer in layers:
    layer.exclude = layer.name.startswith('Sonder ')
    layer.holdout = False
for number, (_, layer) in enumerate([(0, base), *rewards], 1):
    for obj in layer.collection.objects:
        # The starter collection contains terrain and lighting as well as a palm.
        hit = number if layer != base or obj.name.startswith(('Palm leaf', 'Cone')) else 0
        obj.color = (hit / 255, 0, 0, 1)

with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp) / 'hits.png'
    for stage in [0, *(n for n, _ in rewards)]:
        for threshold, layer in rewards:
            layer.exclude = threshold > stage
        scene.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)
        with Image.open(path) as frame:
            frame.getchannel('R').save(out / f'{stage}.png', optimize=True)

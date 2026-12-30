# -*- coding: utf-8 -*-
"""Экспорт полицейского катера NYPD (Harbor Patrol, «POLICE / MARINE 1», v39)
как game-ready модели: иерархия NypdBoat → Hull (корпус, каюта, крыша, леера,
моторы, палуба) + надписи ливреи (POLICE / MARINE 1).

Запуск:
    blender -b --factory-startup -P export_police_boat_v39.py
Результат рядом со скриптом:
    police_boat_v39.blend / police_boat_v39.glb / police_boat_v39.fbx
"""
import os
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'lowpoly_police_boat_v39.py')

src = open(SRC, encoding='utf-8-sig').read()
src = src.replace('if bpy is not None:\n    build_scene()', 'pass')
ns = {'__file__': SRC, '__name__': 'police_boat_model'}
exec(compile(src, SRC, 'exec'), ns)

PARTS = ns['PARTS']
MATERIALS = ns['MATERIALS']

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 24
scene.frame_start = 1
scene.frame_end = 25

materials = {}
for name, (hex_color, rough, metal) in MATERIALS.items():
    materials[name] = ns['_make_material'](name, hex_color, rough, metal)


def make_empty(name, parent=None, location=(0.0, 0.0, 0.0)):
    e = bpy.data.objects.new(name, None)
    e.empty_display_size = 0.25
    e.empty_display_type = 'ARROWS'
    scene.collection.objects.link(e)
    if parent is not None:
        e.parent = parent
    e.location = location
    return e


root = make_empty('NypdBoat')
body = make_empty('Hull', parent=root)

for part in PARTS:
    obj = ns['_mesh_object'](part['name'], part['verts'], part['faces'],
                            materials, part['mat'],
                            flat=not part.get('smooth', False),
                            closed=part['closed'],
                            bevel=part.get('bevel', 0.0),
                            bevel_angle=part.get('bevel_angle'),
                            smooth=part.get('smooth', False),
                            bevel_segments=part.get('bevel_segments', 1))
    obj.parent = body

# надписи ливреи (POLICE / MARINE 1) — меши из шрифта
ns['_add_livery'](materials, parent=body)

print('PARTS', len(PARTS), 'TRIS~', ns['count_triangles'](PARTS))

blend_path = os.path.join(HERE, 'police_boat_v39.blend')
bpy.ops.wm.save_as_mainfile(filepath=blend_path)

glb_path = os.path.join(HERE, 'police_boat_v39.glb')
gltf_kwargs = dict(
    filepath=glb_path, export_format='GLB', use_selection=False,
    export_apply=True, export_yup=True, export_animations=False,
)
try:
    bpy.ops.export_scene.gltf(**gltf_kwargs)
except TypeError:
    for k in ('export_apply', 'export_yup', 'export_animations'):
        gltf_kwargs.pop(k, None)
    bpy.ops.export_scene.gltf(**gltf_kwargs)

fbx_path = os.path.join(HERE, 'police_boat_v39.fbx')
try:
    bpy.ops.export_scene.fbx(
        filepath=fbx_path, use_selection=False, object_types={'EMPTY', 'MESH'},
        apply_scale_options='FBX_SCALE_ALL', bake_anim=False,
        add_leaf_bones=False, path_mode='AUTO')
except TypeError:
    bpy.ops.export_scene.fbx(filepath=fbx_path, use_selection=False,
                             object_types={'EMPTY', 'MESH'}, bake_anim=False)

print('SAVED', blend_path, glb_path, fbx_path)

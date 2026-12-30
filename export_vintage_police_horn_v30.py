# -*- coding: utf-8 -*-
"""Экспорт Ford Falcon XF Police — Victoria Police 1980-х (v24) как game-ready модели:
иерархия с отдельными колёсами-осями (вращение + поворот передних),
зацикленной анимацией вращения колёс, надписями ливреи и громкоговорителем на крыше.

Запуск:
    blender -b --factory-startup -P export_vintage_police_horn_v30.py
Результат рядом со скриптом:
    vintage_police_horn_v30.blend / vintage_police_horn_v30.glb / vintage_police_horn_v30.fbx
"""
import math
import os
import bpy
import mathutils

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'lowpoly_vintage_police_horn_v30.py')

src = open(SRC, encoding='utf-8-sig').read()
src = src.replace('if bpy is not None:\n    build_scene()', 'pass')
ns = {'__file__': SRC, '__name__': 'vintage_police_model'}
exec(compile(src, SRC, 'exec'), ns)

PARTS = ns['PARTS']
MATERIALS = ns['MATERIALS']
WHEEL_X, WHEEL_Z = ns['WHEEL_X'], ns['WHEEL_Z']
AXLE_FRONT_Y, AXLE_REAR_Y = ns['AXLE_FRONT_Y'], ns['AXLE_REAR_Y']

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


root = make_empty('VintagePoliceSedanHorn')
body = make_empty('Chassis', parent=root)

WHEELS = {
    'FL': (1.0, AXLE_FRONT_Y, True),
    'FR': (-1.0, AXLE_FRONT_Y, True),
    'RL': (1.0, AXLE_REAR_Y, False),
    'RR': (-1.0, AXLE_REAR_Y, False),
}
wheel_nodes = {}
for tag, (side, y, steered) in WHEELS.items():
    p = (side * WHEEL_X, y, WHEEL_Z)
    if steered:
        steer = make_empty('Steer_' + tag, parent=root, location=p)
        wheel = make_empty('Wheel_' + tag, parent=steer, location=(0.0, 0.0, 0.0))
    else:
        wheel = make_empty('Wheel_' + tag, parent=root, location=p)
    wheel.rotation_mode = 'XYZ'
    wheel_nodes[tag] = wheel

for part in PARTS:
    name = part['name']
    if name.startswith('Wheel_'):
        tag = name.split('_')[1]
        side, y, _ = WHEELS[tag]
        p = (side * WHEEL_X, y, WHEEL_Z)
        verts = [(vx - p[0], vy - p[1], vz - p[2]) for (vx, vy, vz) in part['verts']]
        obj = ns['_mesh_object'](name, verts, part['faces'], materials,
                                part['mat'], flat=not part.get('smooth', False),
                                closed=part['closed'],
                                bevel=part.get('bevel', 0.0),
                                bevel_angle=part.get('bevel_angle'),
                                smooth=part.get('smooth', False),
                                bevel_segments=part.get('bevel_segments', 1))
        obj.parent = wheel_nodes[tag]
    else:
        obj = ns['_mesh_object'](name, part['verts'], part['faces'], materials,
                                part['mat'], flat=not part.get('smooth', False),
                                closed=part['closed'],
                                bevel=part.get('bevel', 0.0),
                                bevel_angle=part.get('bevel_angle'),
                                smooth=part.get('smooth', False),
                                bevel_segments=part.get('bevel_segments', 1))
        obj.parent = body

# надписи ливреи (VICTORIA / POLICE) — меши из шрифта
ns['_add_livery'](materials, parent=body)
ns['_add_plate_text'](materials, parent=body)

# --- анимация «WheelsSpin»: колёса крутятся вокруг оси X, 1 оборот за 24 кадра ---
for tag, wheel in wheel_nodes.items():
    for f in range(scene.frame_start, scene.frame_end + 1):
        t = (f - scene.frame_start) / float(scene.frame_end - scene.frame_start)
        # +X: верх колеса едет к носу (-Y) — качение вперёд
        wheel.rotation_euler[0] = 2.0 * math.pi * t
        wheel.keyframe_insert('rotation_euler', index=0, frame=f)
    if wheel.animation_data and wheel.animation_data.action:
        wheel.animation_data.action.name = 'WheelsSpin_' + tag

for tag, wheel in wheel_nodes.items():
    ad = wheel.animation_data
    if ad is None or ad.action is None:
        continue
    act = ad.action
    try:
        fcurves = list(act.fcurves)
    except Exception:
        fcurves = []
        for layer in getattr(act, 'layers', []):
            for strip in layer.strips:
                for bag in strip.channelbags:
                    fcurves.extend(bag.fcurves)
    for fc in fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'
    track = ad.nla_tracks.new()
    track.name = 'WheelsSpin'
    strip = track.strips.new('WheelsSpin', scene.frame_start, act)
    strip.action_frame_start = scene.frame_start
    strip.action_frame_end = scene.frame_end
    ad.action = None

print('PARTS', len(PARTS), 'TRIS~', ns['count_triangles'](PARTS))

blend_path = os.path.join(HERE, 'vintage_police_horn_v30.blend')
bpy.ops.wm.save_as_mainfile(filepath=blend_path)

glb_path = os.path.join(HERE, 'vintage_police_horn_v30.glb')
gltf_kwargs = dict(
    filepath=glb_path, export_format='GLB', use_selection=False,
    export_apply=True, export_yup=True, export_animations=True,
    export_animation_mode='NLA_TRACKS',
    export_frame_range=True, export_force_sampling=True,
    export_optimize_animation_size=False,
)
try:
    bpy.ops.export_scene.gltf(**gltf_kwargs)
except TypeError:
    for k in ('export_animation_mode', 'export_force_sampling',
              'export_optimize_animation_size', 'export_frame_range'):
        gltf_kwargs.pop(k, None)
    bpy.ops.export_scene.gltf(**gltf_kwargs)

fbx_path = os.path.join(HERE, 'vintage_police_horn_v30.fbx')
try:
    bpy.ops.export_scene.fbx(
        filepath=fbx_path, use_selection=False, object_types={'EMPTY', 'MESH'},
        apply_scale_options='FBX_SCALE_ALL', bake_anim=True,
        add_leaf_bones=False, path_mode='AUTO')
except TypeError:
    bpy.ops.export_scene.fbx(filepath=fbx_path, use_selection=False,
                             object_types={'EMPTY', 'MESH'}, bake_anim=True)

print('SAVED', blend_path, glb_path, fbx_path)

# -*- coding: utf-8 -*-
"""Экспорт Solaris v6 как game-ready модели: иерархия с отдельными
колёсами-осями (вращение + поворот передних) и зацикленной анимацией
вращения колёс.

Запуск:
    blender -b --factory-startup -P export_solaris_game.py
Результат рядом со скриптом:
    solaris_v6.blend / solaris_v6.glb / solaris_v6.fbx
"""
import math
import os
import bpy
import mathutils

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'lowpoly_solaris_v6.py')

if os.path.exists(SRC):
    src = open(SRC, encoding='utf-8-sig').read()
    src = src.replace('if bpy is not None:\n    build_scene()', 'pass')
    ns = {'__file__': SRC, '__name__': 'solaris_model'}
    exec(compile(src, SRC, 'exec'), ns)
else:
    # запуск из .blend: PARTS уже собраны в самом скрипте? нет — читаем рядом
    raise RuntimeError('lowpoly_solaris_v6.py не найден рядом с экспортёром')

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


root = make_empty('Solaris')
body = make_empty('Body', parent=root)

WHEELS = {
    'FL': (1.0, AXLE_FRONT_Y, True),
    'FR': (-1.0, AXLE_FRONT_Y, True),
    'RL': (1.0, AXLE_REAR_Y, False),
    'RR': (-1.0, AXLE_REAR_Y, False),
}
# узлы колёс: передние — Steer_XX (поворот вокруг вертикали) -> Wheel_XX (качение)
wheel_nodes = {}
for tag, (side, y, steered) in WHEELS.items():
    p = (side * WHEEL_X, y, WHEEL_Z)     # центр колеса = центр оси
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
        # вершины в систему координат узла колеса (пивот = центр оси)
        verts = [(vx - p[0], vy - p[1], vz - p[2]) for (vx, vy, vz) in part['verts']]
        obj = ns['_mesh_object'](name, verts, part['faces'], materials,
                                part['mat'], flat=True, closed=part['closed'],
                                bevel=part.get('bevel', 0.0),
                                bevel_angle=part.get('bevel_angle'))
        obj.parent = wheel_nodes[tag]
    else:
        obj = ns['_mesh_object'](name, part['verts'], part['faces'], materials,
                                part['mat'], flat=True, closed=part['closed'],
                                bevel=part.get('bevel', 0.0),
                                bevel_angle=part.get('bevel_angle'))
        obj.parent = body

# надписи ливреи (POLICE / INTERCEPTOR / 911) — меши из шрифта
ns['_add_livery'](materials, parent=body)

# --- анимация «WheelsSpin»: колёса крутятся вокруг оси X, 1 оборот за 24 кадра ---
for tag, wheel in wheel_nodes.items():
    for f in range(scene.frame_start, scene.frame_end + 1):
        t = (f - scene.frame_start) / float(scene.frame_end - scene.frame_start)
        # +X: верх колеса едет к носу (-Y) — качение вперёд
        wheel.rotation_euler[0] = 2.0 * math.pi * t
        wheel.keyframe_insert('rotation_euler', index=0, frame=f)
    if wheel.animation_data and wheel.animation_data.action:
        wheel.animation_data.action.name = 'WheelsSpin_' + tag

# линейная интерполяция ключей (если API экшенов это позволяет)
for tag, wheel in wheel_nodes.items():
    act = wheel.animation_data.action if wheel.animation_data else None
    if act is None:
        continue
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

# Одна общая анимация на все колёса: складываем экшены в NLA-дорожки
# с одинаковым именем «WheelsSpin» (glTF-экспортёр склеит их в один клип).
for tag, wheel in wheel_nodes.items():
    ad = wheel.animation_data
    if ad is None or ad.action is None:
        continue
    act = ad.action
    track = ad.nla_tracks.new()
    track.name = 'WheelsSpin'
    strip = track.strips.new('WheelsSpin', scene.frame_start, act)
    strip.action_frame_start = scene.frame_start
    strip.action_frame_end = scene.frame_end
    ad.action = None

print('PARTS', len(PARTS), 'TRIS~', ns['count_triangles'](PARTS))

# --- сохранение ---
blend_path = os.path.join(HERE, 'solaris_v6.blend')
bpy.ops.wm.save_as_mainfile(filepath=blend_path)

glb_path = os.path.join(HERE, 'solaris_v6.glb')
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

fbx_path = os.path.join(HERE, 'solaris_v6.fbx')
try:
    bpy.ops.export_scene.fbx(
        filepath=fbx_path, use_selection=False, object_types={'EMPTY', 'MESH'},
        apply_scale_options='FBX_SCALE_ALL', bake_anim=True,
        add_leaf_bones=False, path_mode='AUTO')
except TypeError:
    bpy.ops.export_scene.fbx(filepath=fbx_path, use_selection=False,
                             object_types={'EMPTY', 'MESH'}, bake_anim=True)

print('SAVED', blend_path, glb_path, fbx_path)

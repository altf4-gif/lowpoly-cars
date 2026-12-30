# -*- coding: utf-8 -*-
"""Экспорт вертолёта Polícia Federal (Eurocopter AS350, v13) как game-ready модели:
иерархия: PoliceHeli → Chassis + RotorMain (несущий винт, вращение вокруг Z)
+ RotorTail (рулевой винт, вращение вокруг X), зацикленная анимация и надписи ливреи.

Запуск:
    blender -b --factory-startup -P export_heli_v13.py
Результат рядом со скриптом:
    heli_v13.blend / heli_v13.glb / heli_v13.fbx
"""
import math
import os
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'lowpoly_heli_v13.py')

src = open(SRC, encoding='utf-8-sig').read()
src = src.replace('if bpy is not None:\n    build_scene()', 'pass')
ns = {'__file__': SRC, '__name__': 'heli_model'}
exec(compile(src, SRC, 'exec'), ns)

PARTS = ns['PARTS']
MATERIALS = ns['MATERIALS']
MAST_Y = ns['MAST_Y']
TAIL_ROTOR = ns['TAIL_ROTOR']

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


root = make_empty('PoliceHeli')
body = make_empty('Chassis', parent=root)

ROTOR_MAIN_POS = (0.0, MAST_Y, 3.09)
rotor_main = make_empty('RotorMain', parent=root, location=ROTOR_MAIN_POS)
rotor_tail = make_empty('RotorTail', parent=root, location=TAIL_ROTOR)
rotor_main.rotation_mode = 'XYZ'
rotor_tail.rotation_mode = 'XYZ'

MAIN_PARTS = ('RotorBlade_', 'RotorTip_', 'RotorHub', 'RotorCap')
TAIL_PARTS = ('TailRotorHub', 'TailRotorBlade_')

for part in PARTS:
    name = part['name']
    if name.startswith(MAIN_PARTS):
        p = ROTOR_MAIN_POS
        parent = rotor_main
    elif name.startswith(TAIL_PARTS):
        p = TAIL_ROTOR
        parent = rotor_tail
    else:
        p = (0.0, 0.0, 0.0)
        parent = body
    verts = [(vx - p[0], vy - p[1], vz - p[2]) for (vx, vy, vz) in part['verts']]
    obj = ns['_mesh_object'](name, verts, part['faces'], materials,
                             part['mat'], flat=True, closed=part['closed'],
                             bevel=part.get('bevel', 0.0))
    obj.parent = parent

# надписи ливреи (POLICIA ★ FEDERAL, PF-303) — меши из шрифта
ns['_add_livery'](materials, parent=body)
ns['_add_plate_text'](materials, parent=body)

# --- анимация винтов: 1 оборот за 24 кадра (несущий вокруг Z, рулевой вокруг X) ---
ANIMS = (
    ('RotorMain', rotor_main, 2, 1.0, 'RotorSpin'),
    ('RotorTail', rotor_tail, 0, 1.0, 'TailRotorSpin'),
)
for tag, node, axis, revs, track_name in ANIMS:
    for f in range(scene.frame_start, scene.frame_end + 1):
        t = (f - scene.frame_start) / float(scene.frame_end - scene.frame_start)
        node.rotation_euler[axis] = 2.0 * math.pi * revs * t
        node.keyframe_insert('rotation_euler', index=axis, frame=f)
    ad = node.animation_data
    if ad is None or ad.action is None:
        continue
    act = ad.action
    act.name = track_name + '_' + tag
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
    track.name = track_name
    strip = track.strips.new(track_name, scene.frame_start, act)
    strip.action_frame_start = scene.frame_start
    strip.action_frame_end = scene.frame_end
    ad.action = None

print('PARTS', len(PARTS), 'TRIS~', ns['count_triangles'](PARTS))

blend_path = os.path.join(HERE, 'heli_v13.blend')
bpy.ops.wm.save_as_mainfile(filepath=blend_path)

glb_path = os.path.join(HERE, 'heli_v13.glb')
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

fbx_path = os.path.join(HERE, 'heli_v13.fbx')
try:
    bpy.ops.export_scene.fbx(
        filepath=fbx_path, use_selection=False, object_types={'EMPTY', 'MESH'},
        apply_scale_options='FBX_SCALE_ALL', bake_anim=True,
        add_leaf_bones=False, path_mode='AUTO')
except TypeError:
    bpy.ops.export_scene.fbx(filepath=fbx_path, use_selection=False,
                             object_types={'EMPTY', 'MESH'}, bake_anim=True)

print('SAVED', blend_path, glb_path, fbx_path)

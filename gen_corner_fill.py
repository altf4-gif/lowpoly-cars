# -*- coding: utf-8 -*-
"""Заполнитель скруглённого внешнего угла бетона (уголок почвы/грунта).

Кусок-«заплатка» в форме уголка: квадрат угла плиты R×R (R = CORNER_R = 0.16)
минус четверть круга радиуса R, вырезанного скруглённым бордюром. Верх на Z=0
(на уровне плит травы/земли/тропинки/песка), низ на Z=-0.10 (как у плит).
Ставится в северо-западный угол бетонной плиты (Blender -X,+Y -> Godot -X,-Z);
в Godot tile_concrete.gd поворачивает его по углу и перекрашивает материал в
цвет диагонального грунтового тайла (почва #7A6144, трава, тропинка, песок).

Нужен, чтобы в скруглённом угле бетона не было «дырки»: при диагональном
соседе-почве/траве дыра заполняется грунтом в его цвет.

Генерирует glb/tile_ground__corner_fill.glb.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bpy  # noqa: E402

import gen_map_tiles as g  # noqa: E402

NAME = "tile_ground__corner_fill"


def make_corner_fill(palette, radius=g.CORNER_R, segments=g.CORNER_SEGMENTS):
    b = g.TileBuilder(palette)
    h = g.HALF
    # NW corner spandrel: corner (-h, h), arc center (-h+R, h-R), arc 90°..180°.
    cx, cy = -h + radius, h - radius
    pts = [(-h, h)]  # outer corner (Blender -X,+Y)
    for i in range(segments + 1):
        a = math.radians(180.0 - 90.0 * i / segments)
        pts.append((cx + radius * math.cos(a), cy + radius * math.sin(a)))
    # pts order: corner -> arc 180° (left edge) -> ... -> arc 90° (top edge): CCW.
    b.add_base_slab_loop(pts, "base")
    return b


def validate_piece(obj, palette, expect_mats):
    me = obj.data
    tris = len(me.polygons)
    assert tris <= g.MAX_TRI, f"{obj.name}: too many tris {tris}"
    assert len(me.uv_layers) == 0, f"{obj.name}: UV layer present"
    xs = [v.co.x for v in me.vertices]
    ys = [v.co.y for v in me.vertices]
    zs = [v.co.z for v in me.vertices]
    eps = 1e-5
    r = g.CORNER_R
    assert min(xs) >= -g.HALF - eps and max(xs) <= -g.HALF + r + eps, "X bounds"
    assert min(ys) >= g.HALF - r - eps and max(ys) <= g.HALF + eps, "Y bounds"
    assert abs(max(zs)) < eps, f"top Z {max(zs)}"
    assert abs(min(zs) - g.SLAB_BOTTOM) < eps, f"bottom Z {min(zs)}"
    assert len(obj.material_slots) == len(set(expect_mats))
    assert set(expect_mats) <= set(palette.keys())
    for slot in obj.material_slots:
        mat = slot.material
        assert mat is not None
        bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        assert bsdf is not None
        assert abs(bsdf.inputs["Roughness"].default_value - 1.0) < 1e-5
        assert abs(bsdf.inputs["Metallic"].default_value) < 1e-6
        assert not any(n.type == "TEX_IMAGE" for n in mat.node_tree.nodes)
    assert all(not p.use_smooth for p in me.polygons), "smooth shading found"
    for p in me.polygons:
        n = p.normal
        assert n.length > 0.99, f"bad normal #{p.index}"
        if abs(n.z) > 0.99:
            continue  # top (+Z) or bottom (-Z) face
        # side wall: horizontal outward normal
        assert abs(n.z) < 1e-3 and math.hypot(n.x, n.y) > 0.3, f"bad side normal #{p.index}"
    return {"tri_count": tris, "z_min": round(min(zs), 5), "z_max": round(max(zs), 5)}


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    palette_all = g.load_palette()
    epal = palette_all["earth"]
    mats = {"base": g.make_material("ground.base", epal["base"])}

    builder = make_corner_fill(epal)
    obj = builder.build_object(NAME, mats)
    used = builder.used_palette()
    info = validate_piece(obj, epal, used.keys())
    glb_path = os.path.join(HERE, "glb", NAME + ".glb")
    g.export_glb(obj, glb_path)
    glb_info = g.check_glb(glb_path, len(used))
    assert glb_info["glb_tris"] == info["tri_count"]
    print(f"  {NAME}: tris={info['tri_count']} glb={glb_info['glb_bytes']}B OK")


if __name__ == "__main__":
    main()

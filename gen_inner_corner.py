# -*- coding: utf-8 -*-
"""Внутренняя угловая вставка бордюра бетона (inner corner).

Маленький блок 0.10x0.10 (высота CURB_H, фаска CURB_BEVEL по внутренним
сторонам, как у обычного бордюра), стоящий в северо-западном углу плиты 1x1
(Blender: -X,+Y -> Godot: -X,-Z). Наружный угол (обращённый к диагональной
почве/траве) скруглён четвертью окружности радиуса INNER_ROUND_R — в этот
скруглённый уголок встаёт тайл почвы. В Godot скрипт tile_concrete.gd
копирует/поворачивает его на 90° для нужных внутренних углов.

Нужен там, где у бетонной плиты обе соседние стороны — бетон, а по
диагонали — не бетон (трава, почва или пустота): два бордюра соседних плит
сходятся в точке, и этот уголок закрывает стык без щели.

Генерирует glb/tile_concrete__curb__inner_corner.glb (только бордюр,
без плиты-основания).
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bpy  # noqa: E402

import gen_map_tiles as g  # noqa: E402
NAME = "tile_concrete__curb__inner_corner"
INNER_ROUND_R = 0.06
INNER_ROUND_SEGMENTS = 4


def make_inner_corner(palette, radius=INNER_ROUND_R, segments=INNER_ROUND_SEGMENTS):
    b = g.TileBuilder(palette)
    h = g.HALF
    w = g.CURB_W
    bv = g.CURB_BEVEL
    top_z = g.CURB_H
    # Corner square in the NW corner of the tile (Blender -X,+Y -> Godot -X,-Z).
    x0, x1 = -h, -h + w       # -0.50, -0.40
    y0, y1 = h - w, h         # 0.40, 0.50
    # Дуга скругления наружного (почвенного) угла (x0, y1):
    # центр (x0 + r, y1 - r), от северной касательной (90°) к западной (180°).
    cx, cy = x0 + radius, y1 - radius
    arc = []
    for i in range(segments + 1):
        a = math.radians(90.0 + 90.0 * i / segments)
        arc.append((cx + radius * math.cos(a), cy + radius * math.sin(a)))
    # Base: flush with the neighbouring curb ends on N/W sides,
    # rounded quarter-circle at the outer (soil) corner.
    base = [(x0, y0), (x1, y0), (x1, y1)] + arc
    # Top: same count; flush N/W ends match neighbouring curbs, inner S/E sides
    # beveled by bv, rounded corner stays vertical (curved curb face).
    top = [(x0, y0 + bv), (x1 - bv, y0 + bv), (x1 - bv, y1)] + arc
    b.add_beveled_block(base, top, 0.0, top_z, "curb")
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
    assert max(xs) <= -0.40 + eps and min(xs) >= -g.HALF - eps, "X bounds"
    assert min(ys) >= 0.40 - eps and max(ys) <= g.HALF + eps, "Y bounds"
    assert abs(min(zs)) < eps, f"base Z {min(zs)}"
    assert abs(max(zs) - g.CURB_H) < eps, f"top Z {max(zs)}"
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
    return {"tri_count": tris, "z_min": round(min(zs), 5), "z_max": round(max(zs), 5)}


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    palette_all = g.load_palette()
    cpal = palette_all["concrete"]
    mats = {k: g.make_material("concrete." + k, hx) for k, hx in cpal.items()}

    builder = make_inner_corner(cpal)
    obj = builder.build_object(NAME, mats)
    used = builder.used_palette()
    info = validate_piece(obj, cpal, used.keys())
    glb_path = os.path.join(HERE, "glb", NAME + ".glb")
    g.export_glb(obj, glb_path)
    glb_info = g.check_glb(glb_path, len(used))
    assert glb_info["glb_tris"] == info["tri_count"]
    print(f"  {NAME}: tris={info['tri_count']} glb={glb_info['glb_bytes']}B OK")


if __name__ == "__main__":
    main()

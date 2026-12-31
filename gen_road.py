# -*- coding: utf-8 -*-
"""Дорожные тайлы (асфальт + белая осевая полоса).

Три типа дорог по ширине (в клетках 1×1 м):
  road3  — 3 в ширину, односторонняя;
  road6  — 6 в ширину, двухсторонняя;
  road12 — 12 в ширину, многосторонняя.

Каждый тайл — однотонный асфальтовый куб 1×1×0.10 (верх Z=0, низ Z=-0.10,
цвет asphalt.base #34373D, 12 трис). Осевая белая полоса (#E8E8E0, 12 см)
не входит в базовый GLB: это отдельные тонкие накладки-полосы (толщина 4 мм,
верх на Z=0.004):
  tile_road__stripe_center.glb — полоса по центру тайла (для нечётной ширины,
      3-полосная дорога: средний тайл);
  tile_road__stripe_edge.glb   — полоса 6 см вдоль кромки +X тайла (для чётной
      ширины 6/12: два центральных тайла дают по половине полосы, вместе 12 см
      ровно по стыку между направлениями).
В Godot tile_road.gd сам определяет ось дороги, ширину и номер тайла поперёк
(связная область тайлов своего типа) и показывает/поворачивает нужную полосу.

Генерирует:
  glb/tile_road3__full__v01.glb, tile_road6__full__v01.glb, tile_road12__full__v01.glb
  glb/tile_road__stripe_center.glb, tile_road__stripe_edge.glb
  renders/tile_road3__full__v01.png, tile_road6__full__v01.png, tile_road12__full__v01.png
  и дописывает три дорожных тайла в tiles.json.

Run (из map_tiles):
    blender -b --factory-startup -P gen_road.py
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bpy  # noqa: E402
import gen_map_tiles as g  # noqa: E402

STRIPE_HALF_W = 0.06      # половина ширины осевой полосы (итого 0.12 м)
STRIPE_EDGE_W = 0.06      # половина полосы на кромке тайла (для чётной ширины)
STRIPE_TOP_Z = 0.004      # верх полосы над асфальтом (4 мм)
ROWS_PREVIEW = 3          # длина полосы в превью, клеток

ROAD_TYPES = [
    ("road3", 3, "односторонняя", "Дорога 3 (односторонняя)", "road3_single"),
    ("road6", 6, "двухсторонняя", "Дорога 6 (двухсторонняя)", "road6_dual"),
    ("road12", 12, "многосторонняя", "Дорога 12 (многосторонняя)", "road12_multi"),
]


def _square(cx, cy, half=0.5):
    return [
        (cx - half, cy - half),
        (cx + half, cy - half),
        (cx + half, cy + half),
        (cx - half, cy + half),
    ]


def make_road_slab(pal):
    """Асфальтовый куб 1×1 (12 трис)."""
    b = g.TileBuilder(pal)
    b.add_base_slab("base")
    return b


def make_stripe_center(pal):
    """Белая осевая полоса 0.12×1.0 по центру тайла (10 трис)."""
    b = g.TileBuilder(pal)
    hw = STRIPE_HALF_W
    pts = [(-hw, -0.5), (hw, -0.5), (hw, 0.5), (-hw, 0.5)]
    b.add_beveled_block(pts, pts, 0.0, STRIPE_TOP_Z, "line_white")
    return b


def make_stripe_edge(pal):
    """Половина полосы 0.06×1.0 вдоль кромки +X тайла (10 трис)."""
    b = g.TileBuilder(pal)
    x0 = g.HALF - STRIPE_EDGE_W
    pts = [(x0, -0.5), (g.HALF, -0.5), (g.HALF, 0.5), (x0, 0.5)]
    b.add_beveled_block(pts, pts, 0.0, STRIPE_TOP_Z, "line_white")
    return b


def validate_slab(obj, pal, expect_mats):
    return g.validate_object(obj, pal, expect_mats, 0.0, half=g.HALF)


def validate_stripe(obj, expect_mats):
    me = obj.data
    tris = len(me.polygons)
    assert tris <= g.MAX_TRI, f"{obj.name}: too many tris {tris}"
    assert len(me.uv_layers) == 0, f"{obj.name}: UV layer present"
    xs = [v.co.x for v in me.vertices]
    ys = [v.co.y for v in me.vertices]
    zs = [v.co.z for v in me.vertices]
    eps = 1e-5
    assert min(xs) >= -g.HALF - eps and max(xs) <= g.HALF + eps, "X bounds"
    assert min(ys) >= -g.HALF - eps and max(ys) <= g.HALF + eps, "Y bounds"
    assert abs(min(zs)) < eps, f"base Z {min(zs)}"
    assert abs(max(zs) - STRIPE_TOP_Z) < eps, f"top Z {max(zs)}"
    assert len(obj.material_slots) == len(set(expect_mats))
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
            continue
        assert abs(n.z) < 1e-3, f"bad side normal #{p.index}"
    return {"tri_count": tris, "z_min": round(min(zs), 5), "z_max": round(max(zs), 5)}


def make_preview_mesh(pal, mats, width):
    """Собранная полоса дороги width×ROWS для превью (x — поперёк, y — вдоль)."""
    b = g.TileBuilder(pal, clamp=20.0)
    rows = ROWS_PREVIEW
    y0 = -(rows - 1) * 0.5
    cx_list = [i - (width - 1) * 0.5 for i in range(width)]
    for cy in [y0 + r for r in range(rows)]:
        for cx in cx_list:
            b.add_base_slab_loop(_square(cx, cy, 0.5), "base")
        hw = STRIPE_HALF_W
        stripe = [(-hw, cy - 0.5), (hw, cy - 0.5), (hw, cy + 0.5), (-hw, cy + 0.5)]
        b.add_beveled_block(stripe, stripe, 0.0, STRIPE_TOP_Z, "line_white")
    name = f"road{width}_preview"
    return b.build_object(name, mats)


def render_previews(palette_all, preview_objs):
    scene = bpy.context.scene
    g.setup_world(scene)
    g.make_ground()
    g.make_sun()
    cam = g.make_camera()
    cam_dir = g.Vector((math.sin(math.radians(-45)) * math.cos(math.radians(36)),
                        -math.cos(math.radians(-45)) * math.cos(math.radians(36)),
                        math.sin(math.radians(36))))
    for width, obj, filename in preview_objs:
        for _w, o, _f in preview_objs:
            o.hide_render = (o is not obj)
        scale = (width + ROWS_PREVIEW) / math.sqrt(2.0) + 0.9
        g.setup_render(scene, 800, 600, 32)
        g.aim_camera(cam, (0.0, 0.0, -0.03), cam_dir, 10.0, scale)
        scene.render.filepath = os.path.join(g.RENDER_DIR, filename)
        bpy.ops.render.render(write_still=True)


def update_tiles_json(entries):
    tiles_path = os.path.join(HERE, "tiles.json")
    with open(tiles_path, encoding="utf-8") as f:
        tiles_meta = json.load(f)
    by_id = {t["id"]: i for i, t in enumerate(tiles_meta)}
    for entry in entries:
        tid = entry["id"]
        if tid in by_id:
            tiles_meta[by_id[tid]] = entry
        else:
            by_id[tid] = len(tiles_meta)
            tiles_meta.append(entry)
    with open(tiles_path, "w", encoding="utf-8") as f:
        json.dump(tiles_meta, f, ensure_ascii=False, indent=2)


def main():
    os.makedirs(g.GLB_DIR, exist_ok=True)
    os.makedirs(g.RENDER_DIR, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    palette_all = g.load_palette()
    apal = palette_all["asphalt"]
    sapal = {"base": apal["base"]}
    lpal = {"line_white": apal["line_white"]}
    amats = {"base": g.make_material("asphalt.base", apal["base"])}
    lmats = {"line_white": g.make_material("asphalt.line_white", apal["line_white"])}

    tiles_entries = []
    for kind, width, wtitle, title, slug in ROAD_TYPES:
        builder = make_road_slab(sapal)
        name = f"tile_{kind}__full__v01"
        obj = builder.build_object(name, amats)
        info = validate_slab(obj, sapal, builder.used_palette().keys())
        glb_rel = f"glb/{name}.glb"
        glb_path = os.path.join(HERE, glb_rel)
        g.export_glb(obj, glb_path)
        glb_info = g.check_glb(glb_path, len(builder.used_palette()), half=g.HALF)
        assert glb_info["glb_tris"] == info["tri_count"]
        print(f"  {name}: tris={info['tri_count']} glb={glb_info['glb_bytes']}B OK")
        tiles_entries.append({
            "id": f"{kind}__full__v01",
            "base": "asphalt",
            "neighbor": None,
            "mask": None,
            "variant": "v01",
            "slug": slug,
            "category": "full",
            "edge_style": "road",
            "notes": (f"{title}: асфальт #{apal['base'].lstrip('#')}, "
                      f"белая осевая полоса #{apal['line_white'].lstrip('#')} по центру "
                      f"(ширина {width} кл., полоса включается автоматически по соседям)"),
            "file": glb_rel,
            "tri_count": info["tri_count"],
            "palette": {
                "base": apal["base"],
                "line_white": apal["line_white"],
            },
        })

    stripe_entries = [
        ("tile_road__stripe_center", make_stripe_center(lpal)),
        ("tile_road__stripe_edge", make_stripe_edge(lpal)),
    ]
    for name, builder in stripe_entries:
        obj = builder.build_object(name, lmats)
        info = validate_stripe(obj, builder.used_palette().keys())
        glb_rel = f"glb/{name}.glb"
        glb_path = os.path.join(HERE, glb_rel)
        g.export_glb(obj, glb_path)
        glb_info = g.check_glb(glb_path, len(builder.used_palette()), half=g.HALF)
        assert glb_info["glb_tris"] == info["tri_count"]
        print(f"  {name}: tris={info['tri_count']} glb={glb_info['glb_bytes']}B OK")

    update_tiles_json(tiles_entries)

    # Превью: собранная дорога нужной ширины с осевой полосой.
    bpy.ops.wm.read_factory_settings(use_empty=True)
    palette_all = g.load_palette()
    apal = palette_all["asphalt"]
    pmats = {
        "base": g.make_material("preview_asphalt.base", apal["base"]),
        "line_white": g.make_material("preview_asphalt.line_white", apal["line_white"]),
    }
    preview_objs = []
    for kind, width, _wtitle, _title, _slug in ROAD_TYPES:
        obj = make_preview_mesh(
            {"base": apal["base"], "line_white": apal["line_white"]},
            pmats, width)
        preview_objs.append((width, obj, f"tile_{kind}__full__v01.png"))
    render_previews(palette_all, preview_objs)
    print("=== Done: road tiles 3/6/12 ===")


if __name__ == "__main__":
    main()

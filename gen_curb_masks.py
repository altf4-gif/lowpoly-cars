# -*- coding: utf-8 -*-
"""Дополнительные варианты бетонного бордюра для автотайлинга.

К существующим 8 (4 стороны + 4 угла) добавляет оставшиеся 7 масок:
ns, ew, nse, new, nsw, esw, nsew — чтобы плита 1x1 могла автоматически
показывать бордюр на любой комбинации открытых сторон (0..15).
Геометрия общая с gen_map_tiles.py: выпуклые углы скруглены (CORNER_R),
плита отсечена по внешнему контуру бордюра.

Run:
    blender -b --factory-startup -P gen_curb_masks.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bpy  # noqa: E402
import gen_map_tiles as g  # noqa: E402

# mask bits: N=1 (+Y Blender -> -Z Godot), E=2 (+X), S=4 (-Y -> +Z), W=8 (-X)
NEW_MASKS = [
    ("ns", 5, "север+юг"),
    ("ew", 10, "восток+запад"),
    ("nse", 7, "север+восток+юг"),
    ("new", 11, "север+восток+запад"),
    ("nsw", 13, "север+юг+запад"),
    ("esw", 14, "восток+юг+запад"),
    ("nsew", 15, "все четыре стороны"),
]


def make_mask_tile(palette, mask):
    return g.make_mask_builder(palette, mask)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    palette_all = g.load_palette()
    cpal = palette_all["concrete"]
    mats = {k: g.make_material("concrete." + k, hx) for k, hx in cpal.items()}

    tiles_path = os.path.join(HERE, "tiles.json")
    with open(tiles_path, encoding="utf-8") as f:
        tiles_meta = json.load(f)
    known = {t["id"] for t in tiles_meta}

    for code, mask, human in NEW_MASKS:
        builder = make_mask_tile(cpal, mask)
        name = f"tile_concrete__curb__{code}"
        obj = builder.build_object(name, mats)
        info = g.validate_object(obj, cpal, builder.used_palette().keys(), g.CURB_H, half=g.HALF)
        glb_rel = f"glb/{name}.glb"
        glb_path = os.path.join(HERE, glb_rel)
        g.export_glb(obj, glb_path)
        glb_info = g.check_glb(glb_path, len(builder.used_palette()), half=g.HALF)
        assert glb_info["glb_tris"] == info["tri_count"]
        tid = f"concrete__curb__{code}"
        entry = {
            "id": tid,
            "base": "concrete",
            "neighbor": None,
            "mask": mask,
            "variant": code,
            "slug": "curb_" + code,
            "category": "curb",
            "curb": "edge" if code in ("ns", "ew") else "corner" if len(code) == 2 else "frame",
            "notes": f"Бордюр бетона (серый #6F757B): комбинация {human}, скруглённые углы",
            "file": glb_rel,
            "tri_count": info["tri_count"],
            "palette": builder.used_palette(),
            "edge_style": "curb",
        }
        if tid in known:
            for i, old in enumerate(tiles_meta):
                if old["id"] == tid:
                    tiles_meta[i] = entry
                    break
        else:
            tiles_meta.append(entry)
            known.add(tid)
        print(f"  {name}: tris={info['tri_count']} mask={mask} glb={glb_info['glb_bytes']}B OK")

    with open(tiles_path, "w", encoding="utf-8") as f:
        json.dump(tiles_meta, f, ensure_ascii=False, indent=2)
    print("=== Done: 7 curb mask tiles ===")


if __name__ == "__main__":
    main()

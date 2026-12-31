# -*- coding: utf-8 -*-
"""Дополнительные варианты бетонного бордюра для автотайлинга.

К существующим 8 (4 стороны + 4 угла) добавляет оставшиеся 7 масок:
ns, ew, nse, new, nsw, esw, nsew — чтобы плита 1x1 могла автоматически
показывать бордюр на любой комбинации открытых сторон (0..15).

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


def _covered(ci, cj, mask):
    return ((ci == 0 and (mask & 8)) or (ci == 2 and (mask & 2)) or
            (cj == 0 and (mask & 4)) or (cj == 2 and (mask & 1)))


def curb_polygons(mask):
    """Возвращает список простых CCW-полигонов (кроме mask=15, у него кольцо)."""
    h = g.HALF
    w = g.CURB_W
    xs = [-h, -h + w, h - w, h]
    ys = [-h, -h + w, h - w, h]
    edges = {}
    for ci in range(3):
        for cj in range(3):
            if not _covered(ci, cj, mask):
                continue
            x0, x1 = xs[ci], xs[ci + 1]
            y0, y1 = ys[cj], ys[cj + 1]
            corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
            for k in range(4):
                a = corners[k]
                b = corners[(k + 1) % 4]
                key = frozenset((a, b))
                if key in edges:
                    del edges[key]  # общая грань соседних клеток
                else:
                    edges[key] = (a, b)
    nxt = {}
    for a, b in edges.values():
        nxt[a] = b
    loops = []
    while nxt:
        start = next(iter(nxt))
        loop = [start]
        cur = nxt.pop(start)
        while cur != start:
            loop.append(cur)
            cur = nxt.pop(cur)
        loop = simplify_collinear(loop)
        loops.append(loop)
    return loops


def simplify_collinear(loop):
    out = list(loop)
    changed = True
    while changed and len(out) > 3:
        changed = False
        n = len(out)
        for i in range(n):
            a, b, c = out[(i - 1) % n], out[i], out[(i + 1) % n]
            cross = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
            if abs(cross) < 1e-9:
                out.pop(i)
                changed = True
                break
    return out


def top_pt(p, mask):
    h = g.HALF
    w = g.CURB_W
    bv = g.CURB_BEVEL
    x, y = p

    def mx(v):
        if abs(v + h) < 1e-9:
            return -h + bv if (mask & 8) else -h
        if abs(v - h) < 1e-9:
            return h - bv if (mask & 2) else h
        if abs(v + h - w) < 1e-9:
            return -h + w - bv if (mask & 8) else -h + w
        if abs(v - h + w) < 1e-9:
            return h - w + bv if (mask & 2) else h - w
        raise ValueError(v)

    def my(v):
        if abs(v + h) < 1e-9:
            return -h + bv if (mask & 4) else -h
        if abs(v - h) < 1e-9:
            return h - bv if (mask & 1) else h
        if abs(v + h - w) < 1e-9:
            return -h + w - bv if (mask & 4) else -h + w
        if abs(v - h + w) < 1e-9:
            return h - w + bv if (mask & 1) else h - w
        raise ValueError(v)

    return (mx(x), my(y))


def add_full_frame(b):
    """Кольцевой бордюр по всем 4 сторонам плиты 1x1 (без дыр/швов)."""
    h = g.HALF
    w = g.CURB_W
    bv = g.CURB_BEVEL
    z0, z1 = 0.0, g.CURB_H
    corners_b = [(-h, -h), (h, -h), (h, h), (-h, h)]
    corners_t = [(-h + bv, -h + bv), (h - bv, -h + bv), (h - bv, h - bv), (-h + bv, h - bv)]
    inner_b = [(-h + w, -h + w), (h - w, -h + w), (h - w, h - w), (-h + w, h - w)]
    inner_t = [(-h + w - bv, -h + w - bv), (h - w + bv, -h + w - bv),
               (h - w + bv, h - w + bv), (-h + w - bv, h - w + bv)]
    for i in range(4):
        j = (i + 1) % 4
        ob0, ob1 = corners_b[i], corners_b[j]
        ot0, ot1 = corners_t[i], corners_t[j]
        ib0, ib1 = inner_b[i], inner_b[j]
        it0, it1 = inner_t[i], inner_t[j]
        b0 = b.v(ob0[0], ob0[1], z0)
        b1 = b.v(ob1[0], ob1[1], z0)
        t1 = b.v(ot1[0], ot1[1], z1)
        t0 = b.v(ot0[0], ot0[1], z1)
        b.face(b0, b1, t1, "curb")
        b.face(b0, t1, t0, "curb")
        ib0i = b.v(ib0[0], ib0[1], z0)
        ib1i = b.v(ib1[0], ib1[1], z0)
        it1i = b.v(it1[0], it1[1], z1)
        it0i = b.v(it0[0], it0[1], z1)
        b.face(ib1i, ib0i, it0i, "curb")
        b.face(ib1i, it0i, it1i, "curb")
        b.face(t0, t1, it1i, "curb")
        b.face(t0, it1i, it0i, "curb")


def make_mask_tile(palette, mask):
    b = g.TileBuilder(palette)
    b.add_base_slab("base")
    if mask == 15:
        add_full_frame(b)
    else:
        for loop in curb_polygons(mask):
            top = [top_pt(p, mask) for p in loop]
            b.add_beveled_block(loop, top, 0.0, g.CURB_H, "curb")
    return b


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
            "notes": f"Бордюр бетона (белый #E6E6E1): комбинация {human}",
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

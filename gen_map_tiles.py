# -*- coding: utf-8 -*-
"""Low-poly surface tiles generator (Blender bpy).

Current stage: concrete — plain gray fill tile + volumetric curb (8 pieces: 4 sides + 4 corners)
+ compound 3x3 tile (single seamless mesh: slab 3x3 with continuous curb frame, no seams/notches
at bends); grass — plain solid green fill tile + compound 3x3 tile (flat green slab, no details).
Covering = plain solid color (no cracks/stains/seams/chips). Curb is real 3D geometry
raised above Z=0 (up to +0.06).

Run:
    blender -b --factory-startup -P gen_map_tiles.py

Outputs (next to this script):
    palette.json
    tiles.json
    glb/tile_concrete__full__v01.glb
    glb/tile_concrete__curb__{n,e,s,w,nw,ne,se,sw}.glb
    glb/tile_concrete__compound__3x3.glb
    glb/tile_grass__full__v01.glb
    glb/tile_grass__compound__3x3.glb
    renders/concrete_preview_top.png      (3x3 ring, center empty, top view)
    renders/concrete_preview_angle.png    (3x3 ring, center empty, angled)
    renders/concrete_assembly_angle.png   (3x3 assembled with fill center, no gaps)
    renders/tile_concrete__compound__3x3.png  (compound tile preview)
    renders/tile_grass__compound__3x3.png     (compound grass preview)
    renders/tile_concrete__*.png          (per-tile previews)
    renders/tile_grass__*.png             (per-tile previews)

Style: flat shading, flat colors only, no textures / UV, 1 tile = 1x1 unit,
XY plane, top Z=0, slab down to Z=-0.10, curb up to +0.03 (<= +0.06), <= 150 tris/tile.
"""
import json
import math
import os
import struct

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
GLB_DIR = os.path.join(HERE, "glb")
RENDER_DIR = os.path.join(HERE, "renders")

HALF = 0.5
SLAB_BOTTOM = -0.10
MAX_TRI = 150
RELIEF_MAX = 0.06

# Curb geometry: width 0.10, height 0.03 (lower profile), top bevel 0.012.
# Curb ends and outer corners are flush (no end bevels, no corner chamfer)
# so pieces / frame bends have no notches or extra edges.
CURB_W = 0.10
CURB_H = 0.03
CURB_BEVEL = 0.012
# Rounded convex corners: outer radius R, inner radius R - CURB_W (concentric).
CORNER_R = 0.16
CORNER_SEGMENTS = 2  # segments per quarter arc (low-poly)
COMPOUND_HALF = 1.5  # 3x3 units: slab + continuous curb frame


# ---------------------------------------------------------------------------
# Colour helpers
# ---------------------------------------------------------------------------
def srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_to_linear_rgba(hex_color):
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    return (srgb_to_linear(r), srgb_to_linear(g), srgb_to_linear(b), 1.0)


def load_palette():
    with open(os.path.join(HERE, "palette.json"), encoding="utf-8") as f:
        return json.load(f)


def make_material(name, hex_color):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = None
    out = None
    for node in nt.nodes:
        if node.type == "BSDF_PRINCIPLED":
            bsdf = node
        elif node.type == "OUTPUT_MATERIAL":
            out = node
    if bsdf is None:
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    if out is None:
        out = nt.nodes.new("ShaderNodeOutputMaterial")
    if not any(l.to_node == out for l in nt.links):
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    rgba = hex_to_linear_rgba(hex_color)
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Roughness"].default_value = 1.0
    bsdf.inputs["Metallic"].default_value = 0.0
    for nm in ("Specular", "Specular IOR Level"):
        if nm in bsdf.inputs:
            bsdf.inputs[nm].default_value = 0.0
    mat.diffuse_color = rgba
    mat.roughness = 1.0
    mat.metallic = 0.0
    mat.use_backface_culling = True
    return mat


# ---------------------------------------------------------------------------
# 2D polygon helpers
# ---------------------------------------------------------------------------
def _signed_area2(pts):
    s = 0.0
    n = len(pts)
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        s += x1 * y2 - x2 * y1
    return s * 0.5


def _cross2(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def _point_in_tri(p, a, b, c, eps=1e-9):
    d1 = _cross2(a, b, p)
    d2 = _cross2(b, c, p)
    d3 = _cross2(c, a, p)
    has_neg = (d1 < -eps) or (d2 < -eps) or (d3 < -eps)
    has_pos = (d1 > eps) or (d2 > eps) or (d3 > eps)
    return not (has_neg and has_pos)


def triangulate_ccw(pts):
    """Ear-clipping triangulation of a simple CCW polygon. Returns index triples."""
    n = len(pts)
    if n < 3:
        return []
    if _signed_area2(pts) < 0:
        pts = list(reversed(pts))
    idx = list(range(n))
    tris = []
    guard = 0
    while len(idx) > 3 and guard < 2000:
        guard += 1
        ear = False
        m = len(idx)
        for k in range(m):
            i0, i1, i2 = idx[(k - 1) % m], idx[k], idx[(k + 1) % m]
            a, b, c = pts[i0], pts[i1], pts[i2]
            if _cross2(a, b, c) <= 1e-10:
                continue
            if any(_point_in_tri(pts[j], a, b, c) for j in idx
                   if j not in (i0, i1, i2)):
                continue
            tris.append((i0, i1, i2))
            idx.pop(k)
            ear = True
            break
        if not ear:
            break
    if len(idx) == 3:
        tris.append((idx[0], idx[1], idx[2]))
    elif len(idx) > 3:
        for k in range(1, len(idx) - 1):
            tris.append((idx[0], idx[k], idx[k + 1]))
    return tris


def _clamp_half(v, lim=HALF):
    return max(-lim, min(lim, v))


def rot_pts(pts, deg):
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    return [(x * ca - y * sa, x * sa + y * ca) for x, y in pts]


# ---------------------------------------------------------------------------
# Tile mesh builder
# ---------------------------------------------------------------------------
class TileBuilder:
    def __init__(self, palette, clamp=HALF):
        self.palette = palette
        self.clamp = clamp
        self.verts = []
        self._vmap = {}
        self.tris = []  # (i0, i1, i2, mat_key)

    def v(self, x, y, z):
        x = _clamp_half(round(float(x), 5), self.clamp)
        y = _clamp_half(round(float(y), 5), self.clamp)
        z = round(float(z), 5)
        key = (x, y, z)
        i = self._vmap.get(key)
        if i is None:
            i = len(self.verts)
            self.verts.append(key)
            self._vmap[key] = i
        return i

    def face(self, a, b, c, mat):
        self.tris.append((a, b, c, mat))

    def add_top_poly(self, pts, z, mat):
        """Flat CCW polygon facing +Z, triangulated."""
        pts = [(float(x), float(y)) for x, y in pts]
        if _signed_area2(pts) < 0:
            pts = list(reversed(pts))
        for t in triangulate_ccw(pts):
            a, b, c = (pts[t[0]], pts[t[1]], pts[t[2]])
            if _cross2(a, b, c) < 0:
                b, c = c, b
            self.face(self.v(a[0], a[1], z),
                      self.v(b[0], b[1], z),
                      self.v(c[0], c[1], z), mat)

    def add_beveled_block(self, base_pts, top_pts, z0, z1, mat):
        """Volumetric curb piece: sloped sides from base footprint (z0) to top (z1) + top face."""
        base_pts = [(float(x), float(y)) for x, y in base_pts]
        top_pts = [(float(x), float(y)) for x, y in top_pts]
        assert len(base_pts) == len(top_pts)
        if _signed_area2(base_pts) < 0:
            base_pts = list(reversed(base_pts))
            top_pts = list(reversed(top_pts))
        n = len(base_pts)
        for i in range(n):
            j = (i + 1) % n
            bi, bj = base_pts[i], base_pts[j]
            ti, tj = top_pts[i], top_pts[j]
            b0 = self.v(bi[0], bi[1], z0)
            b1 = self.v(bj[0], bj[1], z0)
            t1 = self.v(tj[0], tj[1], z1)
            t0 = self.v(ti[0], ti[1], z1)
            # for CCW footprint: (b0,b1,t1) and (b0,t1,t0) face outward + up
            self.face(b0, b1, t1, mat)
            self.face(b0, t1, t0, mat)
        self.add_top_poly(top_pts, z1, mat)

    def add_base_slab(self, mat="base", half=None, top=True):
        h = self.clamp if half is None else half
        b = SLAB_BOTTOM
        # top (+Z)
        if top:
            self.add_top_poly([(-h, -h), (h, -h), (h, h), (-h, h)], 0.0, mat)
        # bottom (-Z)
        a = self.v(-h, -h, b)
        c = self.v(h, -h, b)
        d = self.v(h, h, b)
        e = self.v(-h, h, b)
        self.face(a, d, c, mat)
        self.face(a, e, d, mat)
        # 4 sides, outward normals
        t00 = self.v(-h, -h, 0.0)
        t10 = self.v(h, -h, 0.0)
        t11 = self.v(h, h, 0.0)
        t01 = self.v(-h, h, 0.0)
        # north (+Y)
        self.face(t01, t11, d, mat)
        self.face(t01, d, e, mat)
        # south (-Y)
        self.face(t10, t00, a, mat)
        self.face(t10, a, c, mat)
        # east (+X)
        self.face(t11, t10, c, mat)
        self.face(t11, c, d, mat)
        # west (-X)
        self.face(t00, t01, e, mat)
        self.face(t00, e, a, mat)

    def add_bottom_poly(self, pts, z, mat, flip=True):
        """Flat polygon facing +Z (flip=False) or -Z (flip=True), triangulated."""
        pts = [(float(x), float(y)) for x, y in pts]
        if _signed_area2(pts) < 0:
            pts = list(reversed(pts))
        for t in triangulate_ccw(pts):
            a, b, c = (pts[t[0]], pts[t[1]], pts[t[2]])
            if _cross2(a, b, c) < 0:
                b, c = c, b
            if flip:
                self.face(self.v(a[0], a[1], z),
                          self.v(c[0], c[1], z),
                          self.v(b[0], b[1], z), mat)
            else:
                self.face(self.v(a[0], a[1], z),
                          self.v(b[0], b[1], z),
                          self.v(c[0], c[1], z), mat)

    def add_base_slab_loop(self, pts, mat="base"):
        """Slab -0.10..0 from an arbitrary CCW footprint (corners may be rounded)."""
        bz = SLAB_BOTTOM
        self.add_top_poly(pts, 0.0, mat)
        self.add_bottom_poly(pts, bz, mat)
        n = len(pts)
        for i in range(n):
            j = (i + 1) % n
            a, c = pts[i], pts[j]
            t_i = self.v(a[0], a[1], 0.0)
            t_j = self.v(c[0], c[1], 0.0)
            b_i = self.v(a[0], a[1], bz)
            b_j = self.v(c[0], c[1], bz)
            # outward + downward wall for CCW footprint edge i -> j
            self.face(t_j, t_i, b_i, mat)
            self.face(t_j, b_i, b_j, mat)

    def build_object(self, name, mats):
        mesh = bpy.data.meshes.new(name)
        faces = [(a, b, c) for (a, b, c, _m) in self.tris]
        mesh.from_pydata(self.verts, [], faces)
        mesh.update()
        assert len(mesh.polygons) == len(self.tris), "polygon count changed on build"
        used = []
        for _a, _b, _c, m in self.tris:
            if m not in used:
                used.append(m)
        for m in used:
            mesh.materials.append(mats[m])
        for i, poly in enumerate(mesh.polygons):
            poly.material_index = used.index(self.tris[i][3])
            poly.use_smooth = False
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(obj)
        return obj

    def used_palette(self):
        keys = []
        for _a, _b, _c, m in self.tris:
            if m not in keys:
                keys.append(m)
        return {k: self.palette[k] for k in keys}


# ---------------------------------------------------------------------------
# Curb geometry: rounded convex corners + slab clipped to curb footprint
# ---------------------------------------------------------------------------
# Mask bits (same as gen_curb_masks.py / Godot): N=1 (+Y), E=2 (+X), S=4 (-Y), W=8 (-X).
# Tile CCW boundary: side 0 S (bit 4), side 1 E (bit 2), side 2 N (bit 1), side 3 W (bit 8).
SIDE_BITS = (4, 2, 1, 8)
CORNER_SIGNS = ((-1, -1), (1, -1), (1, 1), (-1, 1))  # SW, SE, NE, NW
SIDE_INWARD = ((0, 1), (-1, 0), (0, -1), (1, 0))     # S, E, N, W inward normals
KIND_MASK = {
    "n": 1, "e": 2, "s": 4, "w": 8,
    "nw": 9, "ne": 3, "se": 6, "sw": 12,
}


def _corner_arc(sx, sy, h, base_r, rho, segs=CORNER_SEGMENTS):
    """Quarter arc at tile corner (sx*h, sy*h); center is base_r inward from edges."""
    cx, cy = sx * (h - base_r), sy * (h - base_r)
    a0 = math.atan2(sy, sx) - math.pi * 0.25
    pts = []
    for i in range(segs + 1):
        a = a0 + (math.pi * 0.5) * i / segs
        pts.append((cx + rho * math.cos(a), cy + rho * math.sin(a)))
    return pts


def _rounded_square_loop(h, base_r, rho, segs=CORNER_SEGMENTS):
    """CCW loop: 4 quarter arcs (radius rho) around centers base_r from edges."""
    pts = []
    for sx, sy in CORNER_SIGNS:
        pts.extend(_corner_arc(sx, sy, h, base_r, rho, segs))
    return pts


def _corner_point(k, h):
    sx, sy = CORNER_SIGNS[k % 4]
    return (sx * h, sy * h)


def _corner_rounded(mask, k):
    """Corner k (between side k-1 and side k) is a convex patch corner."""
    prev_bit = SIDE_BITS[(k - 1) % 4]
    next_bit = SIDE_BITS[k % 4]
    return bool(mask & prev_bit) and bool(mask & next_bit)


def slab_loop(mask, h=HALF, base_r=CORNER_R, segs=CORNER_SEGMENTS):
    """CCW slab footprint: square with convex corners rounded (clipped to curb)."""
    pts = []
    for k in range(4):
        sx, sy = CORNER_SIGNS[k]
        if _corner_rounded(mask, k):
            pts.extend(_corner_arc(sx, sy, h, base_r, base_r, segs))
        else:
            pts.append((sx * h, sy * h))
    return pts


def mask_runs(mask):
    """Maximal CCW runs of exposed sides: list of (start_idx, count)."""
    exposed = [bool(mask & SIDE_BITS[i]) for i in range(4)]
    n = sum(exposed)
    if n == 0:
        return []
    if n == 4:
        return [(0, 4)]
    runs = []
    for start in range(4):
        prev = (start - 1) % 4
        if exposed[start] and not exposed[prev]:
            cnt = 0
            while cnt < 4 and exposed[(start + cnt) % 4]:
                cnt += 1
            runs.append((start, cnt))
    return runs


def _band_loop(a, k, h, base_r, w, bevel, segs=CORNER_SEGMENTS):
    """CCW base/top loop of a curb band for one run (start side a, count k=1..3)."""
    b = bevel
    rho_o = base_r - b
    rho_i = base_r - w + b
    first_side = a % 4
    last_side = (a + k - 1) % 4
    sc = a % 4                  # corner where the run starts
    ec = (a + k) % 4            # corner where the run ends
    in_first = SIDE_INWARD[first_side]
    in_last = SIDE_INWARD[last_side]
    psx, psy = CORNER_SIGNS[sc]
    pex, pey = CORNER_SIGNS[ec]
    p_start = (psx * h, psy * h)
    p_end = (pex * h, pey * h)
    o_start = (p_start[0] + b * in_first[0], p_start[1] + b * in_first[1])
    o_end = (p_end[0] + b * in_last[0], p_end[1] + b * in_last[1])
    i_end = (p_end[0] + (w - b) * in_last[0], p_end[1] + (w - b) * in_last[1])
    i_start = (p_start[0] + (w - b) * in_first[0], p_start[1] + (w - b) * in_first[1])
    pts = [o_start]
    # outer path: arcs at internal corners c = a+1 .. a+k-1 (CCW sweep +90)
    for idx in range(1, k):
        c = (a + idx) % 4
        sx, sy = CORNER_SIGNS[c]
        pts.extend(_corner_arc(sx, sy, h, base_r, rho_o, segs))
    pts.append(o_end)
    pts.append(i_end)
    # inner path backwards: arcs at internal corners in reverse (CW sweep -90)
    for idx in range(k - 1, 0, -1):
        c = (a + idx) % 4
        sx, sy = CORNER_SIGNS[c]
        cx, cy = sx * (h - base_r), sy * (h - base_r)
        a0 = math.atan2(sy, sx) + math.pi * 0.25
        for s in range(segs + 1):
            ang = a0 - (math.pi * 0.5) * s / segs
            pts.append((cx + rho_i * math.cos(ang), cy + rho_i * math.sin(ang)))
    pts.append(i_start)
    return pts


def curb_band_loops(mask, h=HALF, base_r=CORNER_R, w=CURB_W, bevel=CURB_BEVEL,
                    segs=CORNER_SEGMENTS):
    """List of (base_loop, top_loop) for non-ring masks (1..14, except 15)."""
    out = []
    for a, k in mask_runs(mask):
        if k == 4:
            continue
        out.append((_band_loop(a, k, h, base_r, w, 0.0, segs),
                    _band_loop(a, k, h, base_r, w, bevel, segs)))
    return out


def make_mask_builder(palette, mask, h=HALF, base_r=CORNER_R, w=CURB_W,
                      bevel=CURB_BEVEL, segs=CORNER_SEGMENTS):
    """Concrete tile for auto-curb mask 0..15: clipped slab + rounded curb bands."""
    b = TileBuilder(palette, clamp=h)
    b.add_base_slab_loop(slab_loop(mask, h, base_r, segs), "base")
    if mask == 15:
        add_rounded_frame(b, h, base_r, w, bevel, "curb", segs)
    else:
        for base_l, top_l in curb_band_loops(mask, h, base_r, w, bevel, segs):
            b.add_beveled_block(base_l, top_l, 0.0, CURB_H, "curb")
    return b


CONCRETE_CURBS = [
    ("n", "edge", "Бордюр бетона (серый #6F757B): сторона N (+Y)"),
    ("e", "edge", "Бордюр бетона (серый #6F757B): сторона E (+X)"),
    ("s", "edge", "Бордюр бетона (серый #6F757B): сторона S (-Y)"),
    ("w", "edge", "Бордюр бетона (серый #6F757B): сторона W (-X)"),
    ("nw", "corner", "Бордюр бетона (серый #6F757B): угол NW (-X,+Y), скруглённый"),
    ("ne", "corner", "Бордюр бетона (серый #6F757B): угол NE (+X,+Y), скруглённый"),
    ("se", "corner", "Бордюр бетона (серый #6F757B): угол SE (+X,-Y), скруглённый"),
    ("sw", "corner", "Бордюр бетона (серый #6F757B): угол SW (-X,-Y), скруглённый"),
]


def make_fill(palette):
    b = TileBuilder(palette)
    b.add_base_slab("base")
    return b


def make_curb(palette, kind):
    return make_mask_builder(palette, KIND_MASK[kind])


def make_compound(palette):
    """Single seamless 3x3 tile: clipped rounded slab + continuous curb frame."""
    h = COMPOUND_HALF
    b = TileBuilder(palette, clamp=h)
    b.add_base_slab_loop(slab_loop(15, h, CORNER_R), "base")
    add_rounded_frame(b, h, CORNER_R, CURB_W, CURB_BEVEL, "curb")
    return b


def make_grass(palette, half):
    """Plain solid green slab, no details/tufts (like concrete fill)."""
    b = TileBuilder(palette, clamp=half)
    b.add_base_slab("base")
    return b


def make_path(palette, half=HALF):
    """Plain solid-color dirt footpath slab (same square cube as grass/concrete)."""
    b = TileBuilder(palette, clamp=half)
    b.add_base_slab("base")
    return b


def make_earth(palette, half=HALF):
    """Plain solid-color trampled earth slab (same square cube as grass/concrete)."""
    b = TileBuilder(palette, clamp=half)
    b.add_base_slab("base")
    return b


def make_sand(palette, half=HALF):
    """Plain solid-color sand slab (same square cube as grass/concrete)."""
    b = TileBuilder(palette, clamp=half)
    b.add_base_slab("base")
    return b


def add_rounded_frame(b, h=HALF, base_r=CORNER_R, w=CURB_W, bevel=CURB_BEVEL,
                      mat="curb", segs=CORNER_SEGMENTS):
    """Кольцевой бордюр по всем 4 сторонам плиты со скруглёнными углами."""
    z0, z1 = 0.0, CURB_H
    ob = _rounded_square_loop(h, base_r, base_r, segs)
    ot = _rounded_square_loop(h, base_r, base_r - bevel, segs)
    ib = _rounded_square_loop(h, base_r, base_r - w, segs)
    it = _rounded_square_loop(h, base_r, base_r - w + bevel, segs)
    n = len(ob)
    for i in range(n):
        j = (i + 1) % n
        # outer slope (outward + up)
        b0 = b.v(ob[i][0], ob[i][1], z0)
        b1 = b.v(ob[j][0], ob[j][1], z0)
        t1 = b.v(ot[j][0], ot[j][1], z1)
        t0 = b.v(ot[i][0], ot[i][1], z1)
        b.face(b0, b1, t1, mat)
        b.face(b0, t1, t0, mat)
        # inner slope (toward slab center + up)
        ib0 = b.v(ib[i][0], ib[i][1], z0)
        ib1 = b.v(ib[j][0], ib[j][1], z0)
        it0 = b.v(it[i][0], it[i][1], z1)
        it1 = b.v(it[j][0], it[j][1], z1)
        b.face(ib1, ib0, it0, mat)
        b.face(ib1, it0, it1, mat)
        # flat top of the curb frame (+Z)
        b.face(t0, t1, it1, mat)
        b.face(t0, it1, it0, mat)


def make_framed(palette, half=HALF):
    """Clipped rounded slab with a rounded perimeter curb frame."""
    b = TileBuilder(palette, clamp=half)
    b.add_base_slab_loop(slab_loop(15, half, CORNER_R), "base")
    add_rounded_frame(b, half, CORNER_R, CURB_W, CURB_BEVEL, "curb")
    return b


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------
def validate_object(obj, palette, expect_mats, expect_max_z, half=HALF):
    me = obj.data
    tris = len(me.polygons)
    assert tris <= MAX_TRI, f"{obj.name}: too many tris {tris} > {MAX_TRI}"
    assert len(me.uv_layers) == 0, f"{obj.name}: UV layer present"
    xs = [v.co.x for v in me.vertices]
    ys = [v.co.y for v in me.vertices]
    zs = [v.co.z for v in me.vertices]
    eps = 1e-5
    assert min(xs) >= -half - eps and max(xs) <= half + eps, f"{obj.name}: X bounds {min(xs)}..{max(xs)}"
    assert min(ys) >= -half - eps and max(ys) <= half + eps, f"{obj.name}: Y bounds {min(ys)}..{max(ys)}"
    assert min(zs) >= SLAB_BOTTOM - eps, f"{obj.name}: Z min {min(zs)}"
    assert max(zs) <= RELIEF_MAX + eps, f"{obj.name}: Z max {max(zs)}"
    assert abs(min(zs) - SLAB_BOTTOM) < eps, f"{obj.name}: slab bottom not {SLAB_BOTTOM}"
    if expect_max_z is not None:
        assert abs(max(zs) - expect_max_z) < 1e-4, f"{obj.name}: expected max Z {expect_max_z}, got {max(zs)}"
    # slab top at Z=0: sharp corners present, or clipped rounded corner by arc
    verts = [(round(v.co.x, 4), round(v.co.y, 4), round(v.co.z, 4)) for v in me.vertices]
    for cx in (-half, half):
        for cy in (-half, half):
            if (cx, cy, 0.0) in verts:
                continue
            sx = 1.0 if cx > 0 else -1.0
            sy = 1.0 if cy > 0 else -1.0
            r = min(CORNER_R, half)
            t1 = (round(sx * (half - r), 4), round(cy, 4), 0.0)
            t2 = (round(cx, 4), round(sy * (half - r), 4), 0.0)
            assert t1 in verts and t2 in verts, (
                f"{obj.name}: missing corner {(cx, cy)} at Z=0 (neither sharp nor rounded)")
    # normals / winding
    for p in me.polygons:
        assert not p.use_smooth, f"{obj.name}: smooth polygon found"
        n = p.normal
        c = p.center
        assert n.length > 0.99, f"{obj.name}: degenerate poly #{p.index}"
        if n.z < -0.99:  # slab bottom
            assert c.z < SLAB_BOTTOM + 0.001, f"{obj.name}: bottom poly above slab floor #{p.index}"
            continue
        assert n.z >= -1e-4, f"{obj.name}: downward face #{p.index} n.z={n.z}"
        if n.z > 0.99:  # top face (slab top or curb top)
            assert -1e-4 <= c.z <= RELIEF_MAX + 1e-4, f"{obj.name}: top poly z={c.z}"
            continue
        # side or sloped curb face
        if c.z < -1e-4:  # base slab side wall
            assert abs(n.z) < 1e-3, f"{obj.name}: slab side tilt #{p.index}"
            horiz = Vector((n.x, n.y, 0.0))
            assert horiz.dot(Vector((c.x, c.y, 0.0))) > 0.0, f"{obj.name}: slab side poly #{p.index} not outward"
        else:  # curb side / slope (0 < z <= CURB_H)
            horiz_len = math.hypot(n.x, n.y)
            assert horiz_len > 0.3, f"{obj.name}: curb side has no outward normal #{p.index}"
            assert c.z <= CURB_H + 1e-4, f"{obj.name}: curb side above curb height #{p.index}"
    # materials (one flat material per used palette colour, e.g. slab + curb)
    expected_mats = len(set(expect_mats))
    assert len(obj.material_slots) == expected_mats, (
        f"{obj.name}: expected {expected_mats} material(s), got {len(obj.material_slots)}")
    for slot in obj.material_slots:
        mat = slot.material
        assert mat is not None
        bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        assert bsdf is not None
        assert abs(bsdf.inputs["Roughness"].default_value - 1.0) < 1e-5, f"{mat.name}: roughness != 1"
        assert abs(bsdf.inputs["Metallic"].default_value) < 1e-6, f"{mat.name}: metallic != 0"
        assert not any(n.type == "TEX_IMAGE" for n in mat.node_tree.nodes), f"{mat.name}: texture node"
    used = set(expect_mats)
    assert used <= set(palette.keys()), f"{obj.name}: unknown palette keys {used - set(palette.keys())}"
    return {
        "tri_count": tris,
        "z_min": round(min(zs), 5),
        "z_max": round(max(zs), 5),
    }


# ---------------------------------------------------------------------------
# GLB export + raw check
# ---------------------------------------------------------------------------
def export_glb(obj, path):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.export_scene.gltf(
        filepath=path,
        export_format="GLB",
        use_selection=True,
        export_apply=True,
        export_yup=True,
        export_texcoords=False,
        export_normals=True,
        export_tangents=False,
        export_materials="EXPORT",
        export_cameras=False,
        export_lights=False,
        export_extras=False,
        export_animations=False,
    )


def check_glb(path, expect_material_count, half=HALF):
    with open(path, "rb") as f:
        data = f.read()
    magic, version, length = struct.unpack_from("<III", data, 0)
    assert magic == 0x46546C67, "not a GLB"
    chunk_len, chunk_type = struct.unpack_from("<II", data, 12)
    assert chunk_type == 0x4E4F534A
    js = json.loads(data[20:20 + chunk_len].decode("utf-8"))
    assert not js.get("images"), "texture images found in GLB"
    assert not js.get("textures"), "textures found in GLB"
    assert len(js.get("meshes", [])) == 1, "expected 1 mesh"
    mesh = js["meshes"][0]
    prims = mesh["primitives"]
    for pr in prims:
        assert "TEXCOORD_0" not in pr.get("attributes", {}), "UV found in GLB"
        assert "NORMAL" in pr["attributes"]
    nodes = js.get("nodes", [])
    assert len(nodes) == 1 and "mesh" in nodes[0], "expected single mesh node"
    assert len(js.get("materials", [])) == expect_material_count, (
        f"expected {expect_material_count} material(s), got {len(js.get('materials', []))}")
    tris = 0
    mn = [1e9, 1e9, 1e9]
    mx = [-1e9, -1e9, -1e9]
    for pr in prims:
        pa = js["accessors"][pr["attributes"]["POSITION"]]
        ia = js["accessors"][pr["indices"]]
        tris += ia["count"] // 3
        for k in range(3):
            mn[k] = min(mn[k], pa["min"][k])
            mx[k] = max(mx[k], pa["max"][k])
    # glTF is Y-up: x in [-.5,.5], y in [-.10,.06], z in [-.5,.5]
    eps = 1e-4
    assert mn[0] >= -half - eps and mx[0] <= half + eps, f"GLB X out of bounds {mn[0]}..{mx[0]}"
    assert mn[1] >= SLAB_BOTTOM - eps and mx[1] <= RELIEF_MAX + eps, f"GLB Y(up) out of bounds {mn[1]}..{mx[1]}"
    assert mn[2] >= -half - eps and mx[2] <= half + eps, f"GLB Z out of bounds {mn[2]}..{mx[2]}"
    return {
        "glb_tris": tris,
        "glb_meshes": len(js["meshes"]),
        "glb_materials": len(js.get("materials", [])),
        "glb_bytes": len(data),
    }


# ---------------------------------------------------------------------------
# Preview render
# ---------------------------------------------------------------------------
def setup_world(scene, hex_color="#2a3a24", strength=0.5):
    world = bpy.data.worlds.new("TileWorld")
    world.use_nodes = True
    scene.world = world
    nt = world.node_tree
    bg = next((n for n in nt.nodes if n.type == "BACKGROUND"), None)
    if bg is None:
        bg = nt.nodes.new("ShaderNodeBackground")
        out = nt.nodes.new("ShaderNodeOutputWorld")
        nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    bg.inputs["Color"].default_value = hex_to_linear_rgba(hex_color)
    bg.inputs["Strength"].default_value = strength


def make_ground(hex_color="#5C8249"):
    mat = make_material("preview_ground", hex_color)
    verts = [(-20, -20, -0.105), (20, -20, -0.105), (20, 20, -0.105), (-20, 20, -0.105)]
    faces = [(0, 1, 2, 3)]
    me = bpy.data.meshes.new("preview_ground")
    me.from_pydata(verts, [], faces)
    me.materials.append(mat)
    me.update()
    obj = bpy.data.objects.new("preview_ground", me)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def make_sun(energy=2.8):
    data = bpy.data.lights.new("PreviewSun", type="SUN")
    data.energy = energy
    data.angle = math.radians(8.0)
    data.color = (1.0, 0.97, 0.92)
    obj = bpy.data.objects.new("PreviewSun", data)
    bpy.context.scene.collection.objects.link(obj)
    sun_dir = Vector((-0.55, -0.40, 1.0)).normalized()
    obj.rotation_euler = sun_dir.to_track_quat("Z", "Y").to_euler()
    return obj


def make_camera(name="PreviewCam"):
    data = bpy.data.cameras.new(name)
    data.type = "ORTHO"
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    bpy.context.scene.camera = obj
    return obj


def aim_camera(cam, target, cam_dir, dist, ortho_scale):
    t = Vector(target)
    d = Vector(cam_dir).normalized()
    cam.location = t + d * dist
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    cam.data.ortho_scale = ortho_scale


def setup_render(scene, w, h, samples=32):
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = w
    scene.render.resolution_y = h
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.film_transparent = False
    scene.render.image_settings.compression = 30
    scene.view_settings.view_transform = "Standard"
    try:
        scene.view_settings.look = "None"
    except Exception:
        pass
    scene.view_settings.exposure = 0.0
    scene.view_settings.gamma = 1.0
    try:
        scene.eevee.taa_render_samples = samples
    except Exception:
        pass


def render_previews(fill_obj, curb_objs, compound_obj):
    scene = bpy.context.scene
    setup_world(scene)
    make_ground()
    make_sun()
    cam = make_camera()

    cam_dir = Vector((math.sin(math.radians(-45)) * math.cos(math.radians(36)),
                      -math.cos(math.radians(-45)) * math.cos(math.radians(36)),
                      math.sin(math.radians(36))))

    # 3x3 ring slots (col, row): row +1 = top (north)
    ring = {"nw": (-1, 1), "n": (0, 1), "ne": (1, 1),
            "w": (-1, 0), "e": (1, 0),
            "sw": (-1, -1), "s": (0, -1), "se": (1, -1)}
    all_objs = [fill_obj] + list(curb_objs.values()) + [compound_obj]

    def place_ring(gap, with_fill=False):
        step = 1.0 + gap
        fill_obj.hide_render = not with_fill
        compound_obj.hide_render = True
        for code, obj in curb_objs.items():
            col, row = ring[code]
            obj.hide_render = False
            obj.location.x = col * step
            obj.location.y = row * step
        fill_obj.location.x = 0.0
        fill_obj.location.y = 0.0

    def place_single(obj):
        for o in all_objs:
            o.hide_render = (o is not obj)
            o.location.x = 0.0
            o.location.y = 0.0

    # --- 3x3 ring previews (center empty, small gaps like reference image) ---
    gap = 0.10
    place_ring(gap, with_fill=False)
    extent = 2.0 * (1.0 + gap) + 1.0

    setup_render(scene, 1300, 1300, 32)
    cam.location = (0.0, 0.0, 6.0)
    cam.rotation_euler = (0.0, 0.0, 0.0)
    cam.data.ortho_scale = extent + 0.40
    scene.render.filepath = os.path.join(RENDER_DIR, "concrete_preview_top.png")
    bpy.ops.render.render(write_still=True)

    setup_render(scene, 1300, 1100, 32)
    aim_camera(cam, (0.0, 0.0, -0.03), cam_dir, 8.0, 5.1)
    scene.render.filepath = os.path.join(RENDER_DIR, "concrete_preview_angle.png")
    bpy.ops.render.render(write_still=True)

    # --- assembled 3x3 with fill center, no gaps ---
    place_ring(0.0, with_fill=True)
    setup_render(scene, 1300, 1000, 32)
    aim_camera(cam, (0.0, 0.0, -0.04), cam_dir, 8.0, 4.7)
    scene.render.filepath = os.path.join(RENDER_DIR, "concrete_assembly_angle.png")
    bpy.ops.render.render(write_still=True)

    # --- per-tile previews ---
    setup_render(scene, 800, 600, 32)
    place_single(fill_obj)
    aim_camera(cam, (0.0, 0.0, -0.03), cam_dir, 5.0, 1.55)
    scene.render.filepath = os.path.join(RENDER_DIR, "tile_concrete__full__v01.png")
    bpy.ops.render.render(write_still=True)

    for code, obj in curb_objs.items():
        place_single(obj)
        aim_camera(cam, (0.0, 0.0, -0.01), cam_dir, 5.0, 1.55)
        scene.render.filepath = os.path.join(RENDER_DIR, f"tile_concrete__curb__{code}.png")
        bpy.ops.render.render(write_still=True)

    # --- compound 3x3 tile preview (single seamless mesh) ---
    setup_render(scene, 1200, 900, 32)
    place_single(compound_obj)
    aim_camera(cam, (0.0, 0.0, -0.03), cam_dir, 8.0, 5.0)
    scene.render.filepath = os.path.join(RENDER_DIR, "tile_concrete__compound__3x3.png")
    bpy.ops.render.render(write_still=True)

    for o in all_objs:
        o.hide_render = False


def render_grass_previews(other_objs, grass_full, grass_comp):
    scene = bpy.context.scene
    cam = bpy.data.objects.get("PreviewCam") or make_camera()
    cam_dir = Vector((math.sin(math.radians(-45)) * math.cos(math.radians(36)),
                      -math.cos(math.radians(-45)) * math.cos(math.radians(36)),
                      math.sin(math.radians(36))))

    def shot(obj, filename, w, h, scale):
        for o in other_objs:
            o.hide_render = True
        for o in (grass_full, grass_comp):
            o.hide_render = (o is not obj)
            o.location.x = 0.0
            o.location.y = 0.0
        setup_render(scene, w, h, 32)
        aim_camera(cam, (0.0, 0.0, -0.03), cam_dir, 8.0, scale)
        scene.render.filepath = os.path.join(RENDER_DIR, filename)
        bpy.ops.render.render(write_still=True)
        for o in list(other_objs) + [grass_full, grass_comp]:
            o.hide_render = False

    shot(grass_full, "tile_grass__full__v01.png", 800, 600, 1.55)
    shot(grass_comp, "tile_grass__compound__3x3.png", 1200, 900, 5.0)


def render_extra_previews(hide_objs, items):
    """Per-tile previews for extra 1x1 coverings (list of (obj, filename))."""
    scene = bpy.context.scene
    cam = bpy.data.objects.get("PreviewCam") or make_camera()
    cam_dir = Vector((math.sin(math.radians(-45)) * math.cos(math.radians(36)),
                      -math.cos(math.radians(-45)) * math.cos(math.radians(36)),
                      math.sin(math.radians(36))))
    for obj, filename in items:
        for o in hide_objs:
            o.hide_render = True
        for o2, _fn in items:
            o2.hide_render = (o2 is not obj)
        obj.location.x = 0.0
        obj.location.y = 0.0
        setup_render(scene, 800, 600, 32)
        aim_camera(cam, (0.0, 0.0, -0.03), cam_dir, 8.0, 1.55)
        scene.render.filepath = os.path.join(RENDER_DIR, filename)
        bpy.ops.render.render(write_still=True)
    for o in list(hide_objs) + [o2 for o2, _fn in items]:
        o.hide_render = False


# ---------------------------------------------------------------------------
def main():
    os.makedirs(GLB_DIR, exist_ok=True)
    os.makedirs(RENDER_DIR, exist_ok=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    palette_all = load_palette()
    cpal = palette_all["concrete"]
    gpal = palette_all["grass"]
    mats = {k: make_material("concrete." + k, hx) for k, hx in cpal.items()}
    gmats = {
        "base": make_material("grass.base", gpal["base"]),
    }
    ppal = palette_all["path"]
    ppal_full = {"base": ppal["base"]}
    pmats = {k: make_material("path." + k, hx) for k, hx in ppal_full.items()}
    epal = palette_all["earth"]
    epal_full = {"base": epal["base"]}
    emats = {k: make_material("earth." + k, hx) for k, hx in epal_full.items()}
    spal = palette_all["sand"]
    spal_full = {"base": spal["base"]}
    smats = {k: make_material("sand." + k, hx) for k, hx in spal_full.items()}

    tiles_meta = []
    print("\n=== Generating concrete + grass tiles ===")

    def register(name, meta, builder, expect_max_z, obj, half=HALF, pal=None):
        if pal is None:
            pal = cpal
        info = validate_object(obj, pal, builder.used_palette().keys(), expect_max_z, half=half)
        glb_rel = f"glb/{name}.glb"
        glb_path = os.path.join(HERE, glb_rel)
        export_glb(obj, glb_path)
        glb_info = check_glb(glb_path, len(builder.used_palette()), half=half)
        assert glb_info["glb_tris"] == info["tri_count"], "GLB tri count mismatch"
        meta.update({
            "id": meta["id"],
            "file": glb_rel,
            "tri_count": info["tri_count"],
            "palette": builder.used_palette(),
            "edge_style": meta.get("edge_style", "curb"),
        })
        tiles_meta.append(meta)
        print(f"  {name}: tris={info['tri_count']} z=[{info['z_min']},{info['z_max']}] "
              f"glb={glb_info['glb_bytes']}B mats={glb_info['glb_materials']} OK")
        return obj

    # 1) plain gray fill tile
    b_fill = make_fill(cpal)
    name = "tile_concrete__full__v01"
    obj_fill = b_fill.build_object(name, mats)
    register(name, {
        "id": "concrete__full__v01",
        "base": "concrete",
        "neighbor": None,
        "mask": None,
        "variant": "v01",
        "slug": "plain_gray",
        "category": "full",
        "notes": "Однотонный серый бетон #9AA0A6 (fill-тайл, без бордюра и без детализации)",
    }, b_fill, 0.0, obj_fill)

    # 2) volumetric curb pieces: 4 sides + 4 corners
    curb_objs = {}
    for code, size, notes in CONCRETE_CURBS:
        b = make_curb(cpal, code)
        name = f"tile_concrete__curb__{code}"
        obj = b.build_object(name, mats)
        register(name, {
            "id": f"concrete__curb__{code}",
            "base": "concrete",
            "neighbor": None,
            "mask": None,
            "variant": code,
            "slug": "curb_" + code,
            "category": "curb",
            "curb": size,
            "notes": notes,
        }, b, CURB_H, obj)
        curb_objs[code] = obj

    # 3) compound 3x3 tile: single seamless mesh (slab + continuous curb frame)
    b_comp = make_compound(cpal)
    name = "tile_concrete__compound__3x3"
    obj_comp = b_comp.build_object(name, mats)
    register(name, {
        "id": "concrete__compound__3x3",
        "base": "concrete",
        "neighbor": None,
        "mask": None,
        "variant": "3x3",
        "slug": "compound_3x3",
        "category": "compound",
        "size": "3x3",
        "notes": "Единый бетонный тайл 3x3: плита #9AA0A6 + сплошной бордюр #6F757B со скруглёнными углами, без швов",
    }, b_comp, CURB_H, obj_comp, half=COMPOUND_HALF)

    # 4) grass full tile (plain green slab) and compound 3x3 grass
    b_gfull = make_grass(gpal, HALF)
    name = "tile_grass__full__v01"
    obj_gfull = b_gfull.build_object(name, gmats)
    register(name, {
        "id": "grass__full__v01",
        "base": "grass",
        "neighbor": None,
        "mask": None,
        "variant": "v01",
        "slug": "plain_green",
        "category": "full",
        "edge_style": "organic",
        "notes": "Трава: однотонная зелёная плита #%s, без деталей и без бордюра" % gpal["base"].lstrip("#"),
    }, b_gfull, 0.0, obj_gfull, pal=gpal)

    b_gcomp = make_grass(gpal, COMPOUND_HALF)
    name = "tile_grass__compound__3x3"
    obj_gcomp = b_gcomp.build_object(name, gmats)
    register(name, {
        "id": "grass__compound__3x3",
        "base": "grass",
        "neighbor": None,
        "mask": None,
        "variant": "3x3",
        "slug": "compound_3x3",
        "category": "compound",
        "size": "3x3",
        "edge_style": "organic",
        "notes": "Единый травяной тайл 3x3: однотонная зелёная плита #%s, без деталей" % gpal["base"].lstrip("#"),
    }, b_gcomp, 0.0, obj_gcomp, half=COMPOUND_HALF, pal=gpal)

    # 5) path (dirt footpath over grass) and trampled earth tiles
    b_path = make_path(ppal_full, HALF)
    name = "tile_path__full__v01"
    obj_path = b_path.build_object(name, pmats)
    register(name, {
        "id": "path__full__v01",
        "base": "path",
        "neighbor": None,
        "mask": None,
        "variant": "v01",
        "slug": "plain_path",
        "category": "full",
        "edge_style": "organic",
        "notes": "Тропинка: однотонная светлая грунтовая плита #%s, без деталей" % ppal["base"].lstrip("#"),
    }, b_path, 0.0, obj_path, pal=ppal_full)

    b_earth = make_earth(epal_full, HALF)
    name = "tile_earth__full__v01"
    obj_earth = b_earth.build_object(name, emats)
    register(name, {
        "id": "earth__full__v01",
        "base": "earth",
        "neighbor": None,
        "mask": None,
        "variant": "v01",
        "slug": "trampled_earth",
        "category": "full",
        "edge_style": "organic",
        "notes": "Вытоптанная земля: однотонная коричневая плита #%s, без деталей" % epal["base"].lstrip("#"),
    }, b_earth, 0.0, obj_earth, pal=epal_full)

    b_sand = make_sand(spal_full, HALF)
    name = "tile_sand__full__v01"
    obj_sand = b_sand.build_object(name, smats)
    register(name, {
        "id": "sand__full__v01",
        "base": "sand",
        "neighbor": None,
        "mask": None,
        "variant": "v01",
        "slug": "plain_sand",
        "category": "full",
        "edge_style": "organic",
        "notes": "Песок: однотонная песочно-жёлтая плита #%s, без деталей" % spal["base"].lstrip("#"),
    }, b_sand, 0.0, obj_sand, pal=spal_full)

    # 6) colored concrete subtypes: slabs 1x1 with full curb frame (auto-curb in Godot)
    COLORED_CONCRETE = [
        ("pink", "Розовый бетон", "розовая"),
        ("white", "Белый бетон", "белая"),
        ("black", "Чёрный бетон", "чёрная"),
        ("yellow", "Жёлтый бетон", "жёлтая"),
        ("blue", "Синий бетон", "синяя"),
        ("purple", "Фиолетовый бетон", "фиолетовая"),
    ]
    colored_objs = []
    for ckey, ctitle, cword in COLORED_CONCRETE:
        cp = palette_all["concrete_" + ckey]
        cp_full = {"base": cp["base"], "curb": cp["curb"]}
        cmats = {k: make_material("concrete_%s.%s" % (ckey, k), hx) for k, hx in cp_full.items()}
        b_col = make_framed(cp_full, HALF)
        name = "tile_concrete_%s__full__v01" % ckey
        obj_col = b_col.build_object(name, cmats)
        register(name, {
            "id": "concrete_%s__full__v01" % ckey,
            "base": "concrete_" + ckey,
            "neighbor": None,
            "mask": None,
            "variant": "v01",
            "slug": "plain_" + ckey,
            "category": "full",
            "edge_style": "curb",
            "notes": "%s: %s плита #%s с бордюром #%s; бордюр включается автоматически по соседям" % (
                ctitle, cword, cp["base"].lstrip("#"), cp["curb"].lstrip("#")),
        }, b_col, CURB_H, obj_col, pal=cp_full)
        colored_objs.append((obj_col, name + ".png"))

    # Grey concrete preview with full curb frame (GLB already built by gen_curb_masks.py)
    b_gframe = make_framed(cpal, HALF)
    obj_gframe = b_gframe.build_object("tile_concrete__curb__nsew_preview", mats)
    validate_object(obj_gframe, cpal, b_gframe.used_palette().keys(), CURB_H, half=HALF)
    colored_objs.append((obj_gframe, "tile_concrete__curb__nsew.png"))

    with open(os.path.join(HERE, "tiles.json"), "w", encoding="utf-8") as f:
        json.dump(tiles_meta, f, ensure_ascii=False, indent=2)

    obj_gfull.hide_render = True
    obj_gcomp.hide_render = True
    obj_path.hide_render = True
    obj_earth.hide_render = True
    obj_sand.hide_render = True
    for o, _fn in colored_objs:
        o.hide_render = True
    render_previews(obj_fill, curb_objs, obj_comp)
    other = [obj_fill, obj_comp] + list(curb_objs.values())
    render_grass_previews(other, obj_gfull, obj_gcomp)
    extra_hide = other + [obj_gfull, obj_gcomp]
    render_extra_previews(extra_hide, [
        (obj_path, "tile_path__full__v01.png"),
        (obj_earth, "tile_earth__full__v01.png"),
        (obj_sand, "tile_sand__full__v01.png"),
    ] + colored_objs)
    print("=== Done: concrete fill + 8 curbs + compound 3x3, grass full + compound 3x3, "
          "path + trampled earth; GLB + tiles.json + previews ===")


if __name__ == "__main__":
    main()

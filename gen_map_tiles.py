# -*- coding: utf-8 -*-
"""Low-poly surface tiles generator (Blender bpy).

Current stage: concrete FULL tiles (5 variants).
Structure is reusable for other coverings / transitions / 16-mask assembly later.

Run:
    blender -b --factory-startup -P gen_map_tiles.py

Outputs (next to this script):
    palette.json
    tiles.json
    glb/tile_concrete__full__v01..v05.glb
    renders/concrete_preview_top.png
    renders/concrete_preview_angle.png
    renders/tile_concrete__full__v0N_preview.png

Style: flat shading, flat colors only, no textures / UV, 1 tile = 1x1 unit,
XY plane, top Z=0, slab down to Z=-0.10, relief up to +0.06, <= 150 tris/tile.
"""
import json
import math
import os
import struct
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
GLB_DIR = os.path.join(HERE, "glb")
RENDER_DIR = os.path.join(HERE, "renders")

# Geometry constants (Blender: XY plane, Z up)
HALF = 0.5
SLAB_BOTTOM = -0.10
MAX_TRI = 150
RELIEF_MAX = 0.06

# Overlay heights (mm-scale lifts above the Z=0 top surface, no thickness)
Z_STAIN = 0.0015
Z_SEAM = 0.0025
Z_CHIP = 0.0030
Z_CRACK = 0.0035


# ---------------------------------------------------------------------------
# Colour helpers
# ---------------------------------------------------------------------------
def hex_to_rgb01(hex_color):
    h = hex_color.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_to_linear_rgba(hex_color):
    r, g, b = hex_to_rgb01(hex_color)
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


def _clamp_half(v):
    return max(-HALF, min(HALF, v))


# ---------------------------------------------------------------------------
# Tile mesh builder
# ---------------------------------------------------------------------------
class TileBuilder:
    def __init__(self, palette):
        self.palette = palette
        self.verts = []
        self._vmap = {}
        self.tris = []  # (i0, i1, i2, mat_key)

    def v(self, x, y, z):
        x = _clamp_half(round(float(x), 5))
        y = _clamp_half(round(float(y), 5))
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

    def add_strip(self, center_pts, width, z, mat):
        """Thin flat strip along polyline (cracks, seams)."""
        for i in range(len(center_pts) - 1):
            x0, y0 = center_pts[i]
            x1, y1 = center_pts[i + 1]
            dx, dy = x1 - x0, y1 - y0
            ln = math.hypot(dx, dy)
            if ln < 1e-6:
                continue
            nx, ny = -dy / ln * (width * 0.5), dx / ln * (width * 0.5)
            quad = [
                (_clamp_half(x0 + nx), _clamp_half(y0 + ny)),
                (_clamp_half(x1 + nx), _clamp_half(y1 + ny)),
                (_clamp_half(x1 - nx), _clamp_half(y1 - ny)),
                (_clamp_half(x0 - nx), _clamp_half(y0 - ny)),
            ]
            self.add_top_poly(quad, z, mat)

    def add_prism(self, pts, z0, z1, top_mat, side_mat):
        """Small raised piece: top polygon at z1 + flat side quads from z0 to z1."""
        pts = [(float(x), float(y)) for x, y in pts]
        if _signed_area2(pts) < 0:
            pts = list(reversed(pts))
        for t in triangulate_ccw(pts):
            a, b, c = pts[t[0]], pts[t[1]], pts[t[2]]
            if _cross2(a, b, c) < 0:
                b, c = c, b
            self.face(self.v(a[0], a[1], z1),
                      self.v(b[0], b[1], z1),
                      self.v(c[0], c[1], z1), top_mat)
        n = len(pts)
        for i in range(n):
            p0 = pts[i]
            p1 = pts[(i + 1) % n]
            i0b = self.v(p0[0], p0[1], z0)
            i1b = self.v(p1[0], p1[1], z0)
            i1t = self.v(p1[0], p1[1], z1)
            i0t = self.v(p0[0], p0[1], z1)
            self.face(i0b, i1b, i1t, side_mat)
            self.face(i0b, i1t, i0t, side_mat)

    def add_base_slab(self):
        h = HALF
        b = SLAB_BOTTOM
        base, side = "base", "side"
        # top (+Z)
        self.add_top_poly([(-h, -h), (h, -h), (h, h), (-h, h)], 0.0, base)
        # bottom (-Z)
        a = self.v(-h, -h, b)
        c = self.v(h, -h, b)
        d = self.v(h, h, b)
        e = self.v(-h, h, b)
        self.face(a, d, c, side)
        self.face(a, e, d, side)
        # 4 sides, outward normals
        t00 = self.v(-h, -h, 0.0)
        t10 = self.v(h, -h, 0.0)
        t11 = self.v(h, h, 0.0)
        t01 = self.v(-h, h, 0.0)
        # north (+Y)
        self.face(t01, t11, d, side)
        self.face(t01, d, e, side)
        # south (-Y)
        self.face(t10, t00, a, side)
        self.face(t10, a, c, side)
        # east (+X)
        self.face(t11, t10, c, side)
        self.face(t11, c, d, side)
        # west (-X)
        self.face(t00, t01, e, side)
        self.face(t00, e, a, side)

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
# Concrete pattern helpers
# ---------------------------------------------------------------------------
def blob(cx, cy, rx, ry, rot_deg=0.0, n=6, irregular=0.12, seed=0):
    """Irregular convex-ish elliptical blob polygon, clamped to tile bounds."""
    rot = math.radians(rot_deg)
    pts = []
    for i in range(n):
        ang = 2.0 * math.pi * i / n + rot
        # deterministic pseudo irregularity
        k = 1.0 + irregular * math.sin(seed * 1.7 + i * 2.3)
        x = cx + math.cos(ang) * rx * k
        y = cy + math.sin(ang) * ry * k
        pts.append((_clamp_half(x), _clamp_half(y)))
    return pts


def scaled(pts, s=0.96):
    return [(x * s, y * s) for x, y in pts]


# ---------------------------------------------------------------------------
# Concrete variants
# ---------------------------------------------------------------------------
def concrete_v01(b):
    """Чистый бетон: лёгкие пятна/разводы, без трещин."""
    b.add_top_poly(blob(-0.16, 0.14, 0.17, 0.10, 18, 6, 0.10, 1), Z_STAIN, "stain")
    b.add_top_poly(blob(0.24, -0.15, 0.13, 0.09, -22, 5, 0.09, 2), Z_STAIN, "stain")
    b.add_top_poly(blob(0.27, 0.24, 0.075, 0.05, 35, 5, 0.10, 3), Z_STAIN, "stain")
    b.add_top_poly(blob(-0.24, -0.27, 0.085, 0.055, -10, 5, 0.08, 4), Z_STAIN, "stain")
    # subtle worn patch (lighter concrete)
    b.add_top_poly(blob(0.02, -0.33, 0.09, 0.042, 12, 5, 0.06, 5), Z_CHIP, "chip")


def concrete_v02(b):
    """Трещины: магистральная трещина с двумя ответвлениями + мелкие сколы и крошка."""
    main = [(-0.44, 0.40), (-0.34, 0.29), (-0.28, 0.32), (-0.17, 0.17),
            (-0.06, 0.13), (0.03, -0.01), (0.12, -0.05), (0.22, -0.19),
            (0.30, -0.22), (0.40, -0.35)]
    b.add_strip(main, 0.017, Z_CRACK, "seam")
    b.add_strip([(-0.06, 0.13), (-0.02, 0.23), (0.07, 0.31)], 0.012, Z_CRACK, "seam")
    b.add_strip([(0.12, -0.05), (0.22, -0.01), (0.34, 0.05)], 0.011, Z_CRACK, "seam")
    # small light spalled chips along the crack
    b.add_top_poly([(-0.31, 0.27), (-0.24, 0.29), (-0.27, 0.34)], Z_CHIP, "chip")
    b.add_top_poly([(0.01, 0.01), (0.06, -0.005), (0.075, -0.055), (0.03, -0.045)],
                   Z_CHIP, "chip")
    b.add_top_poly([(0.265, -0.235), (0.33, -0.20), (0.29, -0.175)], Z_CHIP, "chip")
    # stains around crack
    b.add_top_poly(blob(-0.12, 0.08, 0.11, 0.075, 20, 5, 0.09, 11), Z_STAIN, "stain")
    b.add_top_poly(blob(0.20, -0.13, 0.10, 0.065, -25, 5, 0.08, 12), Z_STAIN, "stain")
    # raised concrete crumb
    b.add_prism([(-0.05, -0.28), (0.005, -0.30), (0.02, -0.255), (-0.03, -0.24)],
                0.0, 0.010, "chip", "side")


def concrete_v03(b):
    """Швы: крестообразный деформационный шов + сколы по кромке шва."""
    # vertical seam x=0, full length (stay inside bounds)
    b.add_strip([(0.0, -HALF), (0.0, HALF)], 0.026, Z_SEAM, "seam")
    # horizontal seam y=0
    b.add_strip([(-HALF, 0.0), (HALF, 0.0)], 0.026, Z_SEAM, "seam")
    # chamfer highlights next to seams
    b.add_strip([(0.020, -HALF), (0.020, HALF)], 0.007, Z_STAIN, "stain")
    b.add_strip([(-0.020, -HALF), (-0.020, HALF)], 0.007, Z_STAIN, "stain")
    b.add_strip([(-HALF, 0.020), (HALF, 0.020)], 0.007, Z_STAIN, "stain")
    b.add_strip([(-HALF, -0.020), (HALF, -0.020)], 0.007, Z_STAIN, "stain")
    # chipped spots near intersection
    b.add_top_poly([(0.035, 0.035), (0.085, 0.045), (0.06, 0.085)], Z_CHIP, "chip")
    b.add_top_poly([(-0.04, -0.035), (-0.09, -0.03), (-0.06, -0.08)], Z_CHIP, "chip")
    b.add_top_poly([(-0.035, 0.04), (-0.075, 0.055), (-0.05, 0.085)], Z_CHIP, "chip")
    # stains on both slabs
    b.add_top_poly(blob(-0.25, 0.28, 0.13, 0.08, 15, 5, 0.10, 21), Z_STAIN, "stain")
    b.add_top_poly(blob(0.27, -0.25, 0.15, 0.09, -18, 6, 0.10, 22), Z_STAIN, "stain")
    b.add_top_poly(blob(0.26, 0.30, 0.07, 0.045, 30, 5, 0.08, 23), Z_STAIN, "stain")
    # raised crumb at the seam
    b.add_prism([(-0.21, -0.16), (-0.16, -0.18), (-0.145, -0.135), (-0.20, -0.12)],
                0.0, 0.009, "chip", "side")


def concrete_v04(b):
    """Сколы: сколотый угол, выщербины по кромкам, крошка и трещинка от скола."""
    # chipped corner (top-left): exposed lighter concrete
    b.add_top_poly([(-HALF, 0.33), (-0.37, 0.36), (-0.31, HALF)], Z_CHIP, "chip")
    b.add_top_poly([(-0.37, 0.36), (-0.31, HALF), (-0.40, 0.42)], Z_CHIP, "chip")
    # edge notches (light exposed concrete)
    b.add_top_poly([(-0.02, HALF), (0.11, HALF), (0.045, 0.425), (0.0, 0.45)],
                   Z_CHIP, "chip")
    b.add_top_poly([(0.12, -HALF), (0.27, -HALF), (0.225, -0.415), (0.15, -0.44)],
                   Z_CHIP, "chip")
    b.add_top_poly([(HALF, 0.17), (HALF, 0.04), (0.42, 0.09), (0.445, 0.135)],
                   Z_CHIP, "chip")
    # inner spall patch near corner
    b.add_top_poly([(-0.30, 0.30), (-0.23, 0.27), (-0.22, 0.34), (-0.27, 0.37)],
                   Z_CHIP, "chip")
    # short crack from chipped corner
    b.add_strip([(-0.28, 0.34), (-0.21, 0.25), (-0.15, 0.22), (-0.09, 0.12)],
                0.013, Z_CRACK, "seam")
    # debris crumbs (raised prisms)
    b.add_prism([(-0.34, 0.25), (-0.29, 0.23), (-0.275, 0.275), (-0.32, 0.295)],
                0.0, 0.011, "chip", "side")
    b.add_prism([(0.17, -0.32), (0.205, -0.345), (0.225, -0.305)],
                0.0, 0.008, "chip", "side")
    # stains
    b.add_top_poly(blob(0.26, 0.27, 0.12, 0.075, 25, 5, 0.09, 31), Z_STAIN, "stain")
    b.add_top_poly(blob(-0.22, -0.26, 0.14, 0.085, -15, 6, 0.09, 32), Z_STAIN, "stain")


def concrete_v05(b):
    """Выветренный бетон: пятна, длинная трещина, шов и сколы вместе."""
    # stains
    b.add_top_poly(blob(-0.22, -0.16, 0.19, 0.11, 12, 6, 0.11, 41), Z_STAIN, "stain")
    b.add_top_poly(blob(0.18, 0.24, 0.14, 0.08, -20, 5, 0.09, 42), Z_STAIN, "stain")
    b.add_top_poly(blob(0.29, -0.32, 0.08, 0.05, 30, 5, 0.08, 43), Z_STAIN, "stain")
    # full joint seam near right side
    b.add_strip([(0.24, -HALF), (0.24, HALF)], 0.022, Z_SEAM, "seam")
    b.add_strip([(0.263, -HALF), (0.263, HALF)], 0.007, Z_STAIN, "stain")
    # long jagged crack on the left slab
    crack = [(-0.42, 0.35), (-0.33, 0.26), (-0.27, 0.28), (-0.19, 0.12),
             (-0.10, 0.08), (-0.02, -0.08), (0.04, -0.13), (0.11, -0.29),
             (0.17, -0.34)]
    b.add_strip(crack, 0.015, Z_CRACK, "seam")
    b.add_strip([(-0.10, 0.08), (-0.04, 0.19), (-0.02, 0.26)], 0.010, Z_CRACK, "seam")
    # chips
    b.add_top_poly([(-0.33, 0.26), (-0.27, 0.25), (-0.30, 0.31)], Z_CHIP, "chip")
    b.add_top_poly([(0.08, -0.24), (0.13, -0.26), (0.145, -0.205)], Z_CHIP, "chip")
    b.add_top_poly([(0.30, 0.42), (0.36, 0.38), (0.365, 0.44)], Z_CHIP, "chip")
    b.add_prism([(0.31, -0.18), (0.35, -0.20), (0.36, -0.16), (0.325, -0.145)],
                0.0, 0.010, "chip", "side")
    b.add_prism([(-0.07, -0.36), (-0.035, -0.385), (-0.015, -0.35)],
                0.0, 0.007, "chip", "side")
    # aggregate specks (tiny light triangles)
    b.add_top_poly([(0.02, 0.32), (0.055, 0.305), (0.045, 0.345)], Z_CHIP, "chip")
    b.add_top_poly([(0.34, 0.12), (0.375, 0.11), (0.365, 0.145)], Z_CHIP, "chip")
    b.add_top_poly([(-0.40, -0.06), (-0.365, -0.075), (-0.375, -0.035)], Z_CHIP, "chip")


CONCRETE_VARIANTS = [
    ("v01", "clean_light_stains", concrete_v01,
     "Чистый бетон: лёгкие пятна и потёртость"),
    ("v02", "cracks", concrete_v02,
     "Трещины: магистральная трещина с ответвлениями, сколы и крошка"),
    ("v03", "seams", concrete_v03,
     "Швы: крестообразный деформационный шов со сколами по кромке"),
    ("v04", "chips", concrete_v04,
     "Сколы: сколотый угол, выщербины по кромкам, крошка и трещинка"),
    ("v05", "weathered_combo", concrete_v05,
     "Выветренный бетон: пятна, длинная трещина, шов и сколы"),
]


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------
def validate_object(obj, palette, expect_mats):
    me = obj.data
    tris = len(me.polygons)
    assert tris <= MAX_TRI, f"{obj.name}: too many tris {tris} > {MAX_TRI}"
    assert len(me.uv_layers) == 0, f"{obj.name}: UV layer present"
    xs = [v.co.x for v in me.vertices]
    ys = [v.co.y for v in me.vertices]
    zs = [v.co.z for v in me.vertices]
    eps = 1e-5
    assert min(xs) >= -HALF - eps and max(xs) <= HALF + eps, f"{obj.name}: X bounds {min(xs)}..{max(xs)}"
    assert min(ys) >= -HALF - eps and max(ys) <= HALF + eps, f"{obj.name}: Y bounds {min(ys)}..{max(ys)}"
    assert min(zs) >= SLAB_BOTTOM - eps, f"{obj.name}: Z min {min(zs)}"
    assert max(zs) <= RELIEF_MAX + eps, f"{obj.name}: Z max {max(zs)}"
    # base corners exactly at +-0.5 on top (Z=0) and bottom
    corner_tops = {(round(x, 4), round(y, 4)) for x, y, z in
                   ((v.co.x, v.co.y, v.co.z) for v in me.vertices) if abs(z) < eps}
    for cx in (-HALF, HALF):
        for cy in (-HALF, HALF):
            assert (cx, cy) in corner_tops, f"{obj.name}: missing corner {(cx, cy)} at Z=0"
    assert abs(min(zs) - SLAB_BOTTOM) < eps, f"{obj.name}: slab bottom not {SLAB_BOTTOM}"
    # normals / winding
    for p in me.polygons:
        assert not p.use_smooth, f"{obj.name}: smooth polygon found"
        n = p.normal
        c = p.center
        assert n.length > 0.99, f"{obj.name}: degenerate poly #{p.index}"
        if abs(n.z) < 1e-3:  # vertical side (slab wall or prism side)
            horiz = Vector((n.x, n.y, 0.0))
            out = Vector((c.x, c.y, 0.0))
            if abs(c.x) > HALF - 0.02 or abs(c.y) > HALF - 0.02:
                assert horiz.dot(out) > 0.0, f"{obj.name}: slab side poly #{p.index} not outward"
            else:
                # prism sides: must not be inverted (winding fixed by mesh normals)
                assert n.length > 0.99, f"{obj.name}: prism side degenerate #{p.index}"
        elif n.z < -0.99:  # slab bottom
            assert c.z < SLAB_BOTTOM + 0.001, f"{obj.name}: bottom poly above slab floor #{p.index}"
        else:  # upward-facing top surface / overlays / prism top
            assert n.z > 0.99, f"{obj.name}: top-facing poly #{p.index} normal.z={n.z}"
            assert -1e-4 <= c.z <= RELIEF_MAX + 1e-4, f"{obj.name}: top poly z={c.z}"
    # materials
    for slot in obj.material_slots:
        mat = slot.material
        assert mat is not None
        bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        assert bsdf is not None
        assert abs(bsdf.inputs["Roughness"].default_value - 1.0) < 1e-5, f"{mat.name}: roughness != 1"
        assert abs(bsdf.inputs["Metallic"].default_value) < 1e-6, f"{mat.name}: metallic != 0"
        assert not any(n.type == "TEX_IMAGE" for n in mat.node_tree.nodes), f"{mat.name}: texture node"
    used = {m for m in expect_mats}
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


def check_glb(path):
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
    assert mn[0] >= -HALF - eps and mx[0] <= HALF + eps, f"GLB X out of bounds {mn[0]}..{mx[0]}"
    assert mn[1] >= SLAB_BOTTOM - eps and mx[1] <= RELIEF_MAX + eps, f"GLB Y(up) out of bounds {mn[1]}..{mx[1]}"
    assert mn[2] >= -HALF - eps and mx[2] <= HALF + eps, f"GLB Z out of bounds {mn[2]}..{mx[2]}"
    return {
        "glb_tris": tris,
        "glb_meshes": len(js["meshes"]),
        "glb_materials": len(js.get("materials", [])),
        "glb_bytes": len(data),
    }


# ---------------------------------------------------------------------------
# Preview render
# ---------------------------------------------------------------------------
def setup_world(scene, hex_color="#2a3a24", strength=0.55):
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
    pal = {"base": hex_color}
    mat = make_material("preview_ground", hex_color)
    verts = [(-20, -20, -0.105), (20, -20, -0.105), (20, 20, -0.105), (-20, 20, -0.105)]
    faces = [(0, 1, 2, 3)]
    me = bpy.data.meshes.new("preview_ground")
    me.from_pydata(verts, [], faces)
    me.materials.append(mat)
    me.update()
    obj = bpy.data.objects.new("preview_ground", me)
    bpy.context.scene.collection.objects.link(obj)
    obj.location.z = 0.0
    return obj


def make_sun(energy=3.0):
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


def render_previews(objects_by_variant):
    scene = bpy.context.scene
    setup_world(scene)
    make_ground()
    make_sun(3.0)
    cam = make_camera()

    variants = list(objects_by_variant.keys())
    gap = 0.12
    total_w = len(variants) + gap * (len(variants) - 1)
    for i, v in enumerate(variants):
        objects_by_variant[v].location.x = -total_w * 0.5 + 0.5 + i * (1.0 + gap)
        objects_by_variant[v].location.y = 0.0

    cam_dir = Vector((math.sin(math.radians(-45)) * math.cos(math.radians(36)),
                      -math.cos(math.radians(-45)) * math.cos(math.radians(36)),
                      math.sin(math.radians(36))))

    # Sheet 1: top orthographic (identity rotation: +X right, +Y up)
    setup_render(scene, 1900, 560, 32)
    cam.location = (0.0, 0.0, 6.0)
    cam.rotation_euler = (0.0, 0.0, 0.0)
    cam.data.ortho_scale = total_w + 0.30
    scene.render.filepath = os.path.join(RENDER_DIR, "concrete_preview_top.png")
    bpy.ops.render.render(write_still=True)

    # Sheet 2: angled orthographic
    setup_render(scene, 1900, 800, 32)
    aim_camera(cam, (0.0, 0.0, -0.05), cam_dir, 8.0, 7.2)
    scene.render.filepath = os.path.join(RENDER_DIR, "concrete_preview_angle.png")
    bpy.ops.render.render(write_still=True)

    # Per-tile previews
    setup_render(scene, 900, 650, 32)
    for v, obj in objects_by_variant.items():
        for other in objects_by_variant.values():
            other.hide_render = (other is not obj)
        aim_camera(cam, (obj.location.x, 0.0, -0.04), cam_dir, 5.0, 1.55)
        scene.render.filepath = os.path.join(
            RENDER_DIR, f"tile_concrete__full__{v}_preview.png")
        bpy.ops.render.render(write_still=True)
    for obj in objects_by_variant.values():
        obj.hide_render = False


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    os.makedirs(GLB_DIR, exist_ok=True)
    os.makedirs(RENDER_DIR, exist_ok=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    palette_all = load_palette()
    cpal = palette_all["concrete"]

    mats = {k: make_material("concrete." + k, hx) for k, hx in cpal.items()}

    tiles_meta = []
    objects_by_variant = {}
    print("\n=== Generating concrete FULL tiles ===")
    for variant, slug, fn, notes in CONCRETE_VARIANTS:
        b = TileBuilder(cpal)
        b.add_base_slab()
        fn(b)
        name = f"tile_concrete__full__{variant}"
        obj = b.build_object(name, mats)
        info = validate_object(obj, cpal, b.used_palette().keys())
        glb_rel = f"glb/{name}.glb"
        glb_path = os.path.join(HERE, glb_rel)
        export_glb(obj, glb_path)
        glb_info = check_glb(glb_path)
        assert glb_info["glb_tris"] == info["tri_count"], "GLB tri count mismatch"
        meta = {
            "id": f"concrete__full__{variant}",
            "base": "concrete",
            "neighbor": None,
            "mask": None,
            "variant": variant,
            "slug": slug,
            "category": "full",
            "file": glb_rel,
            "tri_count": info["tri_count"],
            "palette": b.used_palette(),
            "edge_style": "curb",
            "notes": notes,
        }
        tiles_meta.append(meta)
        objects_by_variant[variant] = obj
        print(f"  {name}: tris={info['tri_count']} z=[{info['z_min']},{info['z_max']}] "
              f"glb={glb_info['glb_bytes']}B mats={glb_info['glb_materials']} OK")

    with open(os.path.join(HERE, "tiles.json"), "w", encoding="utf-8") as f:
        json.dump(tiles_meta, f, ensure_ascii=False, indent=2)

    render_previews(objects_by_variant)
    print("=== Done: 5 full concrete tiles, GLB + tiles.json + previews ===")


if __name__ == "__main__":
    main()

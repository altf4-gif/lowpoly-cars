# -*- coding: utf-8 -*-
"""Low-poly Chevrolet Bel Air / 210 Patrol (полицейский круизер 1955–1957, США) — v21.

Винтажный чёрно-белый патрульный седан 50-х (редкость на дорогах), построен
с нуля, не на базе прошлых моделей: округлый чёрный кузов с крыльями,
чёрный капот с хромированным декором, белая крыша кабины с хромированной
рамкой лобового/заднего стекла и боковыми стёклами, белая дверь с золотой
звездой-печатью, золотая надпись PATROL на переднем крыле, хромированная
решётка с горизонтальными ламелями, фары с хромированными козырьками,
массивный хромированный бампер с клыками и синим номером, красная
«мигалка»-стакан на крыше, прожектор на стойке A, зеркала, хромированные
копья на задних четвертях, плавники с хромированной отделкой и круглыми
фонарями, бампер сзади, колёса с хромированными колпаками.

Длина ~5.1 м, ширина 1.88 м, высота 1.66 м с мигалкой, база 2.92 м.
Запуск: Blender → Scripting → New → вставить → Run Script.
Рендер: render_v21.png рядом со скриптом (1200×800, EEVEE, AgX).
"""

import math
import os

# ============================================================================
#  ЧАСТЬ 1. ГЕОМЕТРИЯ (чистый Python, без bpy — для проверки/превью)
# ============================================================================

# Палитра: имя -> (hex, roughness, metallic).
MATERIALS = {
    'BodyBlack':      ('#16181E', 0.86, 0.0),
    'BodyWhite':      ('#E9E6DF', 0.78, 0.05),
    'LetterWhite':    ('#F3F1EB', 0.80, 0.0),
    'LightBlue':      ('#2B57E8', 0.35, 0.0),
    'LightRed':       ('#D02B2B', 0.35, 0.0),
    'LightWhite':     ('#E9EEF4', 0.35, 0.0),
    'BeaconRed':      ('#C41F1C', 0.30, 0.0),
    'GlassSide':      ('#1B2B48', 0.78, 0.0),
    'GlassRear':      ('#16233E', 0.80, 0.0),
    'GlassWindshield': ('#1D2C4A', 0.70, 0.0),
    'TireBlack':      ('#14131A', 0.90, 0.0),
    'TrimDark':       ('#1B1D22', 0.85, 0.0),
    'WheelWell':      ('#2C313A', 0.92, 0.0),
    'ChromeTrim':     ('#BEC3CA', 0.42, 0.05),
    'HeadlightCream': ('#CBD5DC', 0.65, 0.0),
    'TailRed':        ('#B3302A', 0.75, 0.0),
    'Amber':          ('#DE8A2E', 0.75, 0.0),
    'MirrorGlass':    ('#9FB2C6', 0.35, 0.0),
    'BadgeGold':      ('#C9A227', 0.42, 0.35),
    'BadgeNavy':      ('#243B5E', 0.55, 0.10),
    'RimBlack':       ('#1E2026', 0.80, 0.10),
    'PlateBlue':      ('#1D4F9E', 0.65, 0.0),
}

GROUND_HEX = '#5C8249'
BAND_HEX = '#628651'
SKYLINE_DARK_HEX = '#577B4C'
SKYLINE_LIGHT_HEX = '#618453'
WINDOW_HEX = '#6C8F5C'

RENDER_W, RENDER_H = 1200, 800          # 3:2
RENDER_NAME = 'render_v21.png'

# --- камера: ортография, 3/4 сверху, нос вправо-вниз ---
CAM_AZIMUTH_DEG = -45.0
CAM_ELEVATION_DEG = 33.0
CAM_TARGET = (0.0, 0.0, 0.75)
CAM_DISTANCE = 14.0
CAM_FILL = 0.84
SUN_STRENGTH = 4.2
SUN_ANGLE_DEG = 1.4
WORLD_RGB = (0.42, 0.46, 0.54)
WORLD_STRENGTH = 0.48
VIEW_EXPOSURE = 0.50

# --- размеры машины (метры; длина вдоль Y, перед = -Y, вверх = +Z) ---
# Сечения нижнего кузова: (y, z_bottom, w_bottom, z_mid, w_mid, z_belt, w_belt,
# z_top, w_top). Круглые 50-е: широкие крылья на осях, узкие нос/корма.
BODY_STATIONS = [
    (-2.30, 0.36, 1.36, 0.58, 1.64, 0.84, 1.74, 0.925, 1.58),  # нос
    (-2.08, 0.34, 1.64, 0.56, 1.82, 0.92, 1.88, 0.985, 1.72),
    (-1.50, 0.33, 1.70, 0.56, 1.87, 0.955, 1.90, 1.005, 1.78),  # передняя ось
    (-1.00, 0.33, 1.72, 0.56, 1.86, 0.965, 1.88, 1.015, 1.80),  # козырёк лобового
    (-0.40, 0.33, 1.72, 0.56, 1.84, 0.970, 1.87, 1.020, 1.80),
    ( 0.17, 0.33, 1.72, 0.56, 1.84, 0.970, 1.87, 1.020, 1.80),  # кромка двери
    ( 0.85, 0.33, 1.72, 0.56, 1.86, 0.960, 1.89, 1.015, 1.80),
    ( 1.42, 0.33, 1.70, 0.56, 1.87, 0.955, 1.90, 1.005, 1.78),  # задняя ось
    ( 2.05, 0.33, 1.66, 0.56, 1.83, 0.930, 1.87, 0.990, 1.74),
    ( 2.34, 0.36, 1.56, 0.58, 1.74, 0.900, 1.82, 0.970, 1.68),
    ( 2.42, 0.40, 1.42, 0.60, 1.62, 0.840, 1.70, 0.940, 1.56),  # корма
]

WHEEL_R = 0.355
WHEEL_Z = WHEEL_R * math.sin(math.radians(60.0))  # плоский низ 6-гранника на Z=0
WHEEL_X = 0.830
TIRE_WIDTH = 0.240
HUB_R = 0.215
HUB_WIDTH = 0.020
HUB_X = 0.953
AXLE_FRONT_Y = -1.50
AXLE_REAR_Y = 1.42


def _section_half_width(st, z):
    y, zb, wb, zm, wm, zl, wl, zt, wt = st
    if z <= zm:
        t = max(0.0, min(1.0, (z - zb) / (zm - zb)))
        return (wb + (wm - wb) * t) / 2.0
    if z <= zl:
        t = max(0.0, min(1.0, (z - zm) / (zl - zm)))
        return (wm + (wl - wm) * t) / 2.0
    t = max(0.0, min(1.0, (z - zl) / (zt - zl)))
    return (wl + (wt - wl) * t) / 2.0


def side_x_at(y, z):
    """X боковины кузова в точке (y, z) — точно по лофту BODY_STATIONS."""
    sts = BODY_STATIONS
    if y <= sts[0][0]:
        return _section_half_width(sts[0], z)
    for i in range(len(sts) - 1):
        y0, y1 = sts[i][0], sts[i + 1][0]
        if y <= y1:
            t = (y - y0) / (y1 - y0)
            x0 = _section_half_width(sts[i], z)
            x1 = _section_half_width(sts[i + 1], z)
            return x0 + (x1 - x0) * t
    return _section_half_width(sts[-1], z)


def _clip_band(pts_yz, z_lo, z_hi):
    """Часть полигона в полосе z_lo <= z <= z_hi (Sutherland-Hodgman)."""
    out = pts_yz
    for zc, keep_above in ((z_lo, True), (z_hi, False)):
        if not out:
            return []
        res = []
        m = len(out)
        for i in range(m):
            a = out[i]
            b = out[(i + 1) % m]
            da = a[1] - zc
            db = b[1] - zc
            ina = da >= -1e-9 if keep_above else da <= 1e-9
            inb = db >= -1e-9 if keep_above else db <= 1e-9
            if ina:
                res.append(a)
            if ina != inb:
                t = da / (da - db)
                res.append((a[0] + (b[0] - a[0]) * t, zc))
        out = res
    return out


def add_side_panel(parts, name, mat, side, pts_yz, offset=0.006):
    """Полигон-накладка на боковине кузова: режется на полосы по перегибам
    лофта (z=0.58 и z=0.97), каждая полоса кладётся веером от своего центра."""
    bands = [(0.20, 0.58), (0.58, 0.97), (0.97, 1.30)]
    for bi, (zlo, zhi) in enumerate(bands):
        poly = _clip_band(pts_yz, zlo, zhi)
        if len(poly) < 3:
            continue
        cy = sum(p[0] for p in poly) / len(poly)
        cz = sum(p[1] for p in poly) / len(poly)
        ring = [(side * (side_x_at(y, z) + offset), y, z) for (y, z) in poly]
        center = (side * (side_x_at(cy, cz) + offset), cy, cz)
        verts = [center] + ring
        n = len(ring)
        faces = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
        p0, p1, p2 = verts[faces[0][0]], verts[faces[0][1]], verts[faces[0][2]]
        e1 = (p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2])
        e2 = (p2[0] - p0[0], p2[1] - p0[1], p2[2] - p0[2])
        nx = e1[1] * e2[2] - e1[2] * e2[1]
        if nx * side < 0.0:
            faces = [(a, c, b) for (a, b, c) in faces]
        _add_part(parts, '%s_%d' % (name, bi), mat, verts, faces, closed=False)


def add_loft_cx(parts, name, mat, stations, cx=0.0, bevel=0.0):
    """Лофт по 8-точечным сечениям, сдвинутый по X (для плавников)."""
    verts = []
    rings = []
    for (y, zb, wb, zm, wm, zl, wl, zt, wt) in stations:
        hb, hm, hl, ht = wb / 2.0, wm / 2.0, wl / 2.0, wt / 2.0
        section = [
            (-hb, zb), (hb, zb), (hm, zm), (hl, zl),
            (ht, zt), (-ht, zt), (-hl, zl), (-hm, zm),
        ]
        ring = []
        for x, z in section:
            ring.append(len(verts))
            verts.append((cx + x, y, z))
        rings.append(ring)
    n = 8
    faces = []
    for i in range(len(rings) - 1):
        a = rings[i]
        b = rings[i + 1]
        for k in range(n):
            k2 = (k + 1) % n
            faces.append((a[k], a[k2], b[k2], b[k]))
    faces.append(tuple(reversed(rings[0])))
    faces.append(tuple(rings[-1]))
    _add_part(parts, name, mat, verts, faces, closed=True, bevel=bevel)


def add_prism_x(parts, name, mat, cx, cy, cz, radius, width, n=12,
                flat_bottom=False, bevel=0.0):
    """N-гранная призма вдоль X (колёса, зеркала); flat_bottom — низ на Z."""
    phase = (math.pi / n) if flat_bottom else 0.0
    verts = []
    for x in (cx - width / 2.0, cx + width / 2.0):
        for k in range(n):
            a = -math.pi / 2.0 + phase + 2.0 * math.pi * k / n
            verts.append((x, cy + radius * math.cos(a), cz + radius * math.sin(a)))
    faces = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
    faces.append(tuple(reversed(range(n))))
    faces.append(tuple(range(n, 2 * n)))
    _add_part(parts, name, mat, verts, faces, closed=True, bevel=bevel)


def add_prism_y(parts, name, mat, cx, cy, cz, radius, depth, n=12, bevel=0.0):
    """N-гранная призма вдоль Y (фары, решётка, прожектор)."""
    verts = []
    for y in (cy - depth / 2.0, cy + depth / 2.0):
        for k in range(n):
            a = 2.0 * math.pi * k / n + math.pi / n
            verts.append((cx + radius * math.cos(a), y, cz + radius * math.sin(a)))
    faces = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
    faces.append(tuple(reversed(range(n))))
    faces.append(tuple(range(n, 2 * n)))
    _add_part(parts, name, mat, verts, faces, closed=True, bevel=bevel)


def add_prism_z(parts, name, mat, cx, cy, cz, radius, depth, n=12, bevel=0.0):
    """N-гранная призма вдоль Z (основание мигалки)."""
    verts = []
    for z in (cz - depth / 2.0, cz + depth / 2.0):
        for k in range(n):
            a = 2.0 * math.pi * k / n
            verts.append((cx + radius * math.cos(a), cy + radius * math.sin(a), z))
    faces = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
    faces.append(tuple(reversed(range(n))))
    faces.append(tuple(range(n, 2 * n)))
    _add_part(parts, name, mat, verts, faces, closed=True, bevel=bevel)


def add_dome(parts, name, mat, cx, cy, z0, radius, height, n=12, rings=3):
    """Низкополигональный купол (красная мигалка-стакан)."""
    verts = []
    R = []
    for i in range(rings):
        ang = (i / float(rings)) * (math.pi / 2.0)
        r = radius * math.cos(ang)
        z = z0 + height * math.sin(ang)
        ring = []
        for k in range(n):
            a = 2.0 * math.pi * k / n
            ring.append(len(verts))
            verts.append((cx + r * math.cos(a), cy + r * math.sin(a), z))
        R.append(ring)
    apex = len(verts)
    verts.append((cx, cy, z0 + height))
    faces = []
    for i in range(len(R) - 1):
        for k in range(n):
            k2 = (k + 1) % n
            faces.append((R[i][k], R[i][k2], R[i + 1][k2], R[i + 1][k]))
    for k in range(n):
        k2 = (k + 1) % n
        faces.append((R[-1][k], R[-1][k2], apex))
    bot = len(verts)
    verts.append((cx, cy, z0))
    for k in range(n):
        k2 = (k + 1) % n
        faces.append((bot, R[0][k2], R[0][k]))
    _add_part(parts, name, mat, verts, faces, closed=True)


def _add_part(parts, name, mat, verts, faces, closed=True, bevel=0.0,
              face_mats=None, bevel_angle=None):
    parts.append({
        'name': name,
        'mat': face_mats if face_mats is not None else mat,
        'verts': [tuple(float(c) for c in v) for v in verts],
        'faces': [tuple(int(i) for i in f) for f in faces],
        'closed': bool(closed),
        'bevel': float(bevel),
        'bevel_angle': bevel_angle,
    })


def add_box(parts, name, mat, center, size, bevel=0.0):
    cx, cy, cz = center
    hx, hy, hz = size[0] / 2.0, size[1] / 2.0, size[2] / 2.0
    verts = [
        (cx - hx, cy - hy, cz - hz), (cx + hx, cy - hy, cz - hz),
        (cx + hx, cy + hy, cz - hz), (cx - hx, cy + hy, cz - hz),
        (cx - hx, cy - hy, cz + hz), (cx + hx, cy - hy, cz + hz),
        (cx + hx, cy + hy, cz + hz), (cx - hx, cy + hy, cz + hz),
    ]
    faces = [
        (0, 3, 2, 1), (4, 5, 6, 7),
        (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7),
    ]
    _add_part(parts, name, mat, verts, faces, closed=True, bevel=bevel)


def add_loft(parts, name, mat, stations, bevel=0.0, face_mat_fn=None):
    """Замкнутая оболочка-лофт по поперечным 8-точечным сечениям.
    face_mat_fn(i, k, cy, cz) -> имя материала для каждой грани (если задан):
    i — индекс секции (между станцией i и i+1), k — полоса сечения 0..7,
    cy/cz — центроид грани (для торцов i = -1 / len-2)."""
    verts = []
    rings = []
    for (y, zb, wb, zm, wm, zl, wl, zt, wt) in stations:
        hb, hm, hl, ht = wb / 2.0, wm / 2.0, wl / 2.0, wt / 2.0
        section = [
            (-hb, zb), (hb, zb), (hm, zm), (hl, zl),
            (ht, zt), (-ht, zt), (-hl, zl), (-hm, zm),
        ]
        ring = []
        for x, z in section:
            ring.append(len(verts))
            verts.append((x, y, z))
        rings.append(ring)
    n = 8
    faces = []
    face_ik = []
    for i in range(len(rings) - 1):
        a = rings[i]
        b = rings[i + 1]
        for k in range(n):
            k2 = (k + 1) % n
            # боковые скаты «пояс->крыша/капот» непланарны (скручены) —
            # режем каждый на два треугольника, как в v9 для кабины.
            if k == 3:
                faces.append((a[k], a[k2], b[k2]))
                face_ik.append((i, k))
                faces.append((a[k], b[k2], b[k]))
                face_ik.append((i, k))
            elif k == 5:
                faces.append((a[k], a[k2], b[k]))
                face_ik.append((i, k))
                faces.append((a[k2], b[k2], b[k]))
                face_ik.append((i, k))
            else:
                faces.append((a[k], a[k2], b[k2], b[k]))
                face_ik.append((i, k))
    faces.append(tuple(reversed(rings[0])))
    face_ik.append((-1, -1))
    faces.append(tuple(rings[-1]))
    face_ik.append((len(rings) - 1, -1))
    face_mats = None
    if face_mat_fn is not None:
        face_mats = []
        for f, (fi, fk) in zip(faces, face_ik):
            cy = sum(verts[j][1] for j in f) / float(len(f))
            cz = sum(verts[j][2] for j in f) / float(len(f))
            face_mats.append(face_mat_fn(fi, fk, cy, cz))
    _add_part(parts, name, mat, verts, faces, closed=True, bevel=bevel,
              face_mats=face_mats)


def _newell_orient(pts, normal_hint):
    nx = ny = nz = 0.0
    m = len(pts)
    for i in range(m):
        x1, y1, z1 = pts[i]
        x2, y2, z2 = pts[(i + 1) % m]
        nx += (y1 - y2) * (z1 + z2)
        ny += (z1 - z2) * (x1 + x2)
        nz += (x1 - x2) * (y1 + y2)
    sign = 1.0
    if nx * normal_hint[0] + ny * normal_hint[1] + nz * normal_hint[2] < 0.0:
        sign = -1.0
    return sign


def add_flat_quad(parts, name, mat, pts, normal_hint):
    if _newell_orient(pts, normal_hint) < 0.0:
        pts = list(reversed(pts))
    _add_part(parts, name, mat, pts, [tuple(range(len(pts)))], closed=False)


def _lerp3(a, b, t):
    return (a[0] + (b[0] - a[0]) * t,
            a[1] + (b[1] - a[1]) * t,
            a[2] + (b[2] - a[2]) * t)


def _quad_pt(bl, br, tl, tr, s, t):
    b = _lerp3(bl, br, s)
    tp = _lerp3(tl, tr, s)
    return _lerp3(b, tp, t)


def add_glass_on_face(parts, name, mat, bl, br, tl, tr, s0, s1, t0, t1,
                      normal_hint, offset=0.006):
    """Плоское стекло-накладка внутри плоской трапециевидной грани кузова:
    (s,t) — доли вдоль/вверх по грани; сдвиг по нормали на offset."""
    corner = [
        _quad_pt(bl, br, tl, tr, s0, t0),
        _quad_pt(bl, br, tl, tr, s1, t0),
        _quad_pt(bl, br, tl, tr, s1, t1),
        _quad_pt(bl, br, tl, tr, s0, t1),
    ]
    ax, ay, az = (corner[1][0] - corner[0][0], corner[1][1] - corner[0][1],
                  corner[1][2] - corner[0][2])
    bx, by, bz = (corner[3][0] - corner[0][0], corner[3][1] - corner[0][1],
                  corner[3][2] - corner[0][2])
    nx, ny, nz = ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx
    nl = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
    nx, ny, nz = nx / nl, ny / nl, nz / nl
    if nx * normal_hint[0] + ny * normal_hint[1] + nz * normal_hint[2] < 0.0:
        nx, ny, nz = -nx, -ny, -nz
    pts = [(p[0] + nx * offset, p[1] + ny * offset, p[2] + nz * offset)
           for p in corner]
    add_flat_quad(parts, name, mat, pts, normal_hint)


def add_flat_yz_poly(parts, name, mat, side, pts_yz, x_of_z, offset=0.008):
    """Плоский полигон в плоскости YZ на боковине (side=±1), x по функции z."""
    pts3 = [(side * (x_of_z(z) + offset), y, z) for (y, z) in pts_yz]
    add_flat_quad(parts, name, mat, pts3, (side, 0.0, 0.0))


def _circle_pts(cy, cz, r, n=18):
    return [(cy + r * math.cos(2.0 * math.pi * k / n),
             cz + r * math.sin(2.0 * math.pi * k / n)) for k in range(n)]


def _star_pts(cy, cz, r, n=5, inner=0.42):
    pts = []
    for k in range(2 * n):
        ang = math.pi / 2.0 + k * math.pi / n
        rad = r if k % 2 == 0 else r * inner
        pts.append((cy + rad * math.cos(ang), cz + rad * math.sin(ang)))
    return pts


def add_hex_prism_x(parts, name, mat, cx, cy, cz, radius, width):
    """Шестигранная призма, ось X; плоский верх и низ (углы 0,60,…)."""
    hw = width / 2.0
    verts = []
    for k in range(6):
        a = math.radians(60.0 * k)
        y = cy + radius * math.cos(a)
        z = cz + radius * math.sin(a)
        verts.append((cx - hw, y, z))
        verts.append((cx + hw, y, z))
    faces = [
        tuple(2 * k for k in range(5, -1, -1)),
        tuple(2 * k + 1 for k in range(6)),
    ]
    for k in range(6):
        j = (k + 1) % 6
        faces.append((2 * k, 2 * j, 2 * j + 1, 2 * k + 1))
    _add_part(parts, name, mat, verts, faces, closed=True)


def build_car_parts():
    parts = []

    # ---------------------------------------------------------------- кузов
    # нижний кузов (чёрный) — округлый лофт с расширениями на крыльях
    add_loft(parts, 'Body', 'BodyBlack', BODY_STATIONS, bevel=0.010)

    # капот (чёрный), приподнят над передком и сужается к носу
    add_loft(parts, 'Hood', 'BodyBlack', [
        (-2.30, 0.890, 1.04, 0.915, 1.10, 0.935, 1.06, 0.960, 0.94),
        (-1.80, 0.925, 1.12, 0.950, 1.18, 0.975, 1.14, 1.000, 1.00),
        (-1.35, 0.945, 1.18, 0.975, 1.24, 1.000, 1.20, 1.028, 1.04),
        (-0.98, 0.965, 1.22, 0.995, 1.28, 1.020, 1.24, 1.046, 1.06),
    ], bevel=0.012)

    # ---------------------------------------------------------------- кабина
    # белая крыша и стойки; k=4 крайних пролётов — рамка стёкол (хром)
    CABIN_STATIONS = [
        (-1.00, 0.985, 1.74, 1.005, 1.78, 1.030, 1.78, 1.045, 1.66),
        (-0.52, 0.985, 1.76, 1.005, 1.76, 1.045, 1.74, 1.495, 1.42),
        ( 0.78, 0.985, 1.76, 1.005, 1.76, 1.045, 1.74, 1.500, 1.42),
        ( 1.26, 0.980, 1.72, 1.005, 1.70, 1.040, 1.68, 1.090, 1.46),
    ]

    def cabin_face_mat(i, k, cy, cz):
        if k == 4:
            if i == 0:
                return 'ChromeTrim'      # рамка лобового стекла
            if i == 1:
                return 'BodyWhite'       # белая крыша
            if i == 2:
                return 'ChromeTrim'      # рамка заднего стекла
        return 'BodyWhite'

    add_loft(parts, 'Cabin', 'BodyWhite', CABIN_STATIONS, bevel=0.010,
             face_mat_fn=cabin_face_mat)

    # лобовое и заднее стекло — накладки в хромированных рамках
    add_glass_on_face(parts, 'Windshield', 'GlassWindshield',
                      (-0.84, -1.00, 1.045), (0.84, -1.00, 1.045),
                      (-0.69, -0.52, 1.495), (0.69, -0.52, 1.495),
                      0.035, 0.965, 0.06, 0.955, (0.0, -0.66, 0.75),
                      offset=0.008)
    add_glass_on_face(parts, 'RearWindow', 'GlassRear',
                      (-0.76, 1.26, 1.090), (0.76, 1.26, 1.090),
                      (-0.69, 0.78, 1.500), (0.69, 0.78, 1.500),
                      0.05, 0.95, 0.08, 0.95, (0.0, 0.62, 0.78),
                      offset=0.008)

    # боковые стёкла: переднее (дверь) и заднее (четверть) в белых рамках
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        nh = (side, 0.0, 0.35)
        add_glass_on_face(
            parts, 'SideGlass_Door_' + tag, 'GlassSide',
            (side * 0.87, -0.52, 1.045), (side * 0.87, 0.78, 1.045),
            (side * 0.71, -0.52, 1.495), (side * 0.71, 0.78, 1.500),
            0.062, 0.60, 0.07, 0.94, nh, offset=0.008)
        add_glass_on_face(
            parts, 'SideGlass_QuarterA_' + tag, 'GlassSide',
            (side * 0.87, -0.52, 1.045), (side * 0.87, 0.78, 1.045),
            (side * 0.71, -0.52, 1.495), (side * 0.71, 0.78, 1.500),
            0.67, 1.00, 0.07, 0.90, nh, offset=0.008)
        add_glass_on_face(
            parts, 'SideGlass_QuarterB_' + tag, 'GlassSide',
            (side * 0.87, 0.78, 1.045), (side * 0.84, 1.26, 1.040),
            (side * 0.71, 0.78, 1.500), (side * 0.73, 1.26, 1.090),
            0.0, 0.48, 0.07, 0.90, nh, offset=0.008)

    # жабо / вентиляция под лобовым
    add_box(parts, 'CowlVent', 'TrimDark', (0.0, -0.995, 1.048),
            (1.42, 0.05, 0.020), bevel=0.004)

    # ---------------------------------------------------------------- перед
    # хромированная решётка во всю ширину между фарами
    add_box(parts, 'GrilleSurround', 'ChromeTrim', (0.0, -2.300, 0.690),
            (1.26, 0.12, 0.26), bevel=0.030)
    add_box(parts, 'GrilleMesh', 'TrimDark', (0.0, -2.364, 0.690),
            (1.10, 0.020, 0.185), bevel=0.006)
    for gz in (0.625, 0.690, 0.755):
        add_box(parts, 'GrilleBar_%d' % int(round(gz * 1000)), 'ChromeTrim',
                (0.0, -2.380, gz), (1.10, 0.020, 0.024), bevel=0.005)
    add_box(parts, 'GrilleCenterBar', 'ChromeTrim', (0.0, -2.382, 0.690),
            (0.040, 0.020, 0.185), bevel=0.005)
    # эмблема Chevrolet над решёткой
    add_box(parts, 'GrilleEmblemGold', 'BadgeGold', (0.0, -2.315, 0.835),
            (0.16, 0.030, 0.050), bevel=0.008)
    add_box(parts, 'GrilleEmblemNavy', 'BadgeNavy', (0.0, -2.334, 0.835),
            (0.085, 0.012, 0.028), bevel=0.004)

    # фары с хромированными козырьками, поворотники по краям решётки
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_prism_y(parts, 'HeadlightBezel_' + tag, 'ChromeTrim',
                    side * 0.70, -2.305, 0.815, 0.118, 0.100, n=12)
        add_prism_y(parts, 'HeadlightLens_' + tag, 'HeadlightCream',
                    side * 0.70, -2.360, 0.815, 0.088, 0.020, n=12)
        add_box(parts, 'HeadlightBrow_' + tag, 'BodyBlack',
                (side * 0.70, -2.285, 0.935), (0.30, 0.17, 0.050), bevel=0.016)
        add_box(parts, 'HeadlightBrowLip_' + tag, 'ChromeTrim',
                (side * 0.70, -2.352, 0.906), (0.29, 0.035, 0.022), bevel=0.006)
        add_prism_y(parts, 'TurnSignalBezel_' + tag, 'ChromeTrim',
                    side * 0.615, -2.372, 0.700, 0.052, 0.030, n=10)
        add_prism_y(parts, 'TurnSignalLens_' + tag, 'Amber',
                    side * 0.615, -2.390, 0.700, 0.036, 0.016, n=10)
        # клыки переднего бампера + обёртки бампера
        add_box(parts, 'FrontBumperWrap_' + tag, 'ChromeTrim',
                (side * 0.84, -2.320, 0.475), (0.18, 0.34, 0.20), bevel=0.045)
        add_box(parts, 'FrontBumperGuard_' + tag, 'ChromeTrim',
                (side * 0.34, -2.545, 0.510), (0.11, 0.11, 0.27), bevel=0.040)
        add_box(parts, 'FrontBumperGuardCap_' + tag, 'ChromeTrim',
                (side * 0.34, -2.560, 0.650), (0.075, 0.075, 0.045), bevel=0.018)

    add_box(parts, 'FrontBumper', 'ChromeTrim', (0.0, -2.430, 0.475),
            (1.94, 0.20, 0.20), bevel=0.050)
    add_box(parts, 'FrontValance', 'TrimDark', (0.0, -2.380, 0.355),
            (1.30, 0.14, 0.065), bevel=0.010)
    add_box(parts, 'FrontPlate', 'PlateBlue', (-0.54, -2.548, 0.500),
            (0.30, 0.020, 0.155), bevel=0.006)

    # ---------------------------------------------------------------- зад
    add_box(parts, 'RearBumper', 'ChromeTrim', (0.0, 2.430, 0.470),
            (1.94, 0.20, 0.20), bevel=0.050)

    # плавники на задних крыльях с хромированными наконечниками и фонарями
    fin_st = [
        (1.55, 0.960, 0.12, 0.978, 0.10, 0.992, 0.08, 1.002, 0.030),
        (1.85, 0.950, 0.15, 0.976, 0.13, 1.000, 0.10, 1.020, 0.036),
        (2.15, 0.940, 0.15, 0.972, 0.13, 1.015, 0.10, 1.056, 0.036),
        (2.36, 0.925, 0.15, 0.968, 0.13, 1.036, 0.10, 1.092, 0.036),
        (2.42, 0.900, 0.12, 0.955, 0.10, 1.044, 0.08, 1.100, 0.028),
    ]
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_loft_cx(parts, 'TailFin_' + tag, 'BodyBlack', fin_st,
                    cx=side * 0.74, bevel=0.008)
        add_box(parts, 'TailFinCap_' + tag, 'ChromeTrim',
                (side * 0.74, 2.330, 1.082), (0.045, 0.19, 0.013),
                bevel=0.004)
        add_box(parts, 'RearBumperWrap_' + tag, 'ChromeTrim',
                (side * 0.84, 2.320, 0.470), (0.18, 0.34, 0.20), bevel=0.045)
        add_box(parts, 'RearBumperGuard_' + tag, 'ChromeTrim',
                (side * 0.34, 2.545, 0.500), (0.11, 0.11, 0.26), bevel=0.040)
        add_prism_y(parts, 'TailLightBezel_' + tag, 'ChromeTrim',
                    side * 0.70, 2.420, 0.800, 0.095, 0.090, n=12)
        add_prism_y(parts, 'TailLightLens_' + tag, 'TailRed',
                    side * 0.70, 2.468, 0.800, 0.068, 0.018, n=12)

    add_box(parts, 'RearValance', 'TrimDark', (0.0, 2.380, 0.350),
            (1.28, 0.14, 0.062), bevel=0.010)
    add_box(parts, 'RearPlate', 'PlateBlue', (0.0, 2.548, 0.500),
            (0.30, 0.020, 0.155), bevel=0.006)
    add_box(parts, 'TrunkHandle', 'ChromeTrim', (0.0, 2.432, 0.900),
            (0.40, 0.032, 0.045), bevel=0.012)
    add_box(parts, 'TrunkEmblem', 'BadgeGold', (0.0, 2.452, 0.900),
            (0.12, 0.020, 0.036), bevel=0.008)

    # ---------------------------------------------------------------- крыша
    # красная мигалка-«стакан» на хромированном основании
    add_prism_z(parts, 'BeaconBase', 'ChromeTrim', 0.0, 0.02, 1.512,
                0.118, 0.050, n=12)
    add_prism_z(parts, 'BeaconCollar', 'ChromeTrim', 0.0, 0.02, 1.548,
                0.100, 0.022, n=12)
    add_dome(parts, 'BeaconDome', 'BeaconRed', 0.0, 0.02, 1.558, 0.098,
             0.160, n=12, rings=3)

    # прожектор на стойке A (видимая левая сторона)
    add_prism_y(parts, 'SpotlightLamp', 'ChromeTrim', 0.88, -0.95, 1.140,
                0.088, 0.16, n=12)
    add_prism_y(parts, 'SpotlightLens', 'HeadlightCream', 0.88, -1.038,
                1.140, 0.064, 0.016, n=12)
    add_box(parts, 'SpotlightArm', 'ChromeTrim', (0.83, -0.86, 1.120),
            (0.10, 0.06, 0.030), bevel=0.006)
    add_box(parts, 'SpotlightPost', 'ChromeTrim', (0.78, -0.80, 1.190),
            (0.030, 0.030, 0.17), bevel=0.005)

    # зеркала на дверях
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_box(parts, 'MirrorStem_' + tag, 'ChromeTrim',
                (side * 0.895, -0.66, 1.020), (0.10, 0.030, 0.030),
                bevel=0.006)
        add_prism_x(parts, 'MirrorHousing_' + tag, 'ChromeTrim',
                    side * 0.958, -0.66, 1.075, 0.062, 0.030, n=12)
        add_prism_x(parts, 'MirrorGlass_' + tag, 'MirrorGlass',
                    side * 0.976, -0.66, 1.075, 0.048, 0.012, n=12)

    # ---------------------------------------------------------------- борта
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        # белая панель двери во всю высоту
        add_side_panel(parts, 'DoorWhite_' + tag, 'BodyWhite', side,
                       [(-0.89, 0.33), (0.16, 0.33), (0.16, 0.985),
                        (-0.89, 0.985)], offset=0.007)
        # золотая пятиконечная звезда с шариками на концах и печатью
        add_side_panel(parts, 'DoorStar_' + tag, 'BadgeGold', side,
                       _star_pts(-0.36, 0.70, 0.195, 5, inner=0.42),
                       offset=0.012)
        for k in range(5):
            ang = math.pi / 2.0 + k * 2.0 * math.pi / 5.0
            ty = -0.36 + 0.195 * math.cos(ang)
            tz = 0.70 + 0.195 * math.sin(ang)
            add_side_panel(parts, 'DoorStarTip_%s_%d' % (tag, k),
                           'BadgeGold', side,
                           _circle_pts(ty, tz, 0.018, 8), offset=0.014)
        add_side_panel(parts, 'DoorSealOuter_' + tag, 'BadgeNavy', side,
                       _circle_pts(-0.36, 0.70, 0.078, 16), offset=0.014)
        add_side_panel(parts, 'DoorSealInner_' + tag, 'BadgeGold', side,
                       _circle_pts(-0.36, 0.70, 0.056, 16), offset=0.016)
        # хромированная ручка двери
        add_box(parts, 'DoorHandle_' + tag, 'ChromeTrim',
                (side * (side_x_at(-0.07, 0.955) + 0.012), -0.07, 0.955),
                (0.026, 0.13, 0.028), bevel=0.007)
        # хром на задней кромке двери + длинное «копьё» по задней четверти
        add_side_panel(parts, 'DoorEdgeTrim_' + tag, 'ChromeTrim', side,
                       [(0.155, 0.815), (0.155, 0.995), (0.205, 0.995),
                        (0.205, 0.815)], offset=0.010)
        add_side_panel(parts, 'QuarterSpear_' + tag, 'ChromeTrim', side,
                       [(0.185, 0.845), (2.12, 0.875), (2.12, 0.900),
                        (0.185, 0.875)], offset=0.010)
        # хромированный молдинг по низу окон
        add_box(parts, 'BeltMolding_' + tag, 'ChromeTrim',
                (side * 0.892, 0.13, 1.035), (0.020, 2.24, 0.022),
                bevel=0.005)
        add_box(parts, 'DripRail_' + tag, 'ChromeTrim',
                (side * 0.707, 0.13, 1.492), (0.022, 1.34, 0.022),
                bevel=0.005)

        # тёмные арки колёсных ниш
        for axle_y, atag in ((AXLE_FRONT_Y, 'F'), (AXLE_REAR_Y, 'R')):
            arch = []
            n_arc = 14
            for i in range(n_arc + 1):
                a = math.pi * i / n_arc
                arch.append((axle_y + 0.445 * math.cos(a),
                             0.335 + 0.445 * math.sin(a)))
            add_side_panel(parts, 'WheelArch_%s_%s' % (atag, tag),
                           'WheelWell', side, arch, offset=0.003)

    # ---------------------------------------------------------------- колёса
    wheels = [
        ('FL', 1.0, AXLE_FRONT_Y),
        ('FR', -1.0, AXLE_FRONT_Y),
        ('RL', 1.0, AXLE_REAR_Y),
        ('RR', -1.0, AXLE_REAR_Y),
    ]
    for tag, side, y in wheels:
        add_hex_prism_x(parts, 'Wheel_' + tag + '_Tire', 'TireBlack',
                        side * WHEEL_X, y, WHEEL_Z, WHEEL_R, TIRE_WIDTH)
        add_hex_prism_x(parts, 'Wheel_' + tag + '_Rim', 'RimBlack',
                        side * HUB_X, y, WHEEL_Z, HUB_R, HUB_WIDTH)
        add_hex_prism_x(parts, 'Wheel_' + tag + '_RimRing', 'ChromeTrim',
                        side * (HUB_X + 0.005), y, WHEEL_Z, 0.168, HUB_WIDTH)
        add_hex_prism_x(parts, 'Wheel_' + tag + '_Cap', 'ChromeTrim',
                        side * (HUB_X + 0.009), y, WHEEL_Z, 0.100, HUB_WIDTH)

    return parts


PARTS = build_car_parts()

# Боковые надписи: (имя, текст, материал, x-плоскость, y-центр, z-низ,
# ширина, высота, наклон, интервал, жирность).
X_PATROL = round(side_x_at(-1.42, 0.90) + 0.009, 4)
LIVERY_TEXT = [
    # золотое PATROL на чёрном переднем крыле
    ('Text_Patrol', 'PATROL', 'BadgeGold', X_PATROL,
     -1.42, 0.845, 0.50, 0.090, 0.04, 0.95, 0.016),
]


def count_triangles(parts):
    """Приблизительный подсчёт треугольников (фаски добавляют грани)."""
    total = 0
    for p in parts:
        for f in p['faces']:
            total += max(1, len(f) - 2)
    return total


# ============================================================================
#  КАМЕРА / ПРОЕКЦИЯ
# ============================================================================

def camera_basis():
    az = math.radians(CAM_AZIMUTH_DEG)
    el = math.radians(CAM_ELEVATION_DEG)
    to_cam = (
        math.cos(el) * math.sin(az),
        -math.cos(el) * math.cos(az),
        math.sin(el),
    )
    fwd = (-to_cam[0], -to_cam[1], -to_cam[2])
    rx = fwd[1]
    ry = -fwd[0]
    rl = math.sqrt(rx * rx + ry * ry)
    right = (rx / rl, ry / rl, 0.0)
    ux = right[1] * fwd[2] - right[2] * fwd[1]
    uy = right[2] * fwd[0] - right[0] * fwd[2]
    uz = right[0] * fwd[1] - right[1] * fwd[0]
    return to_cam, right, (ux, uy, uz), fwd


def compute_layout(parts):
    """Центрирует машину и подбирает ortho_scale под CAM_FILL."""
    _, right, up, _ = camera_basis()
    tx, ty, tz = CAM_TARGET
    xs, ys = [], []
    for p in parts:
        for vx, vy, vz in p['verts']:
            dx, dy, dz = vx - tx, vy - ty, vz - tz
            xs.append(dx * right[0] + dy * right[1] + dz * right[2])
            ys.append(dx * up[0] + dy * up[1] + dz * up[2])
    umin, umax, vmin, vmax = min(xs), max(xs), min(ys), max(ys)
    width, height = umax - umin, vmax - vmin
    aspect = RENDER_W / float(RENDER_H)
    ortho = max(width / CAM_FILL, height / (CAM_FILL / aspect))
    um, vm = (umin + umax) / 2.0, (vmin + vmax) / 2.0
    target = (
        tx + right[0] * um + up[0] * vm,
        ty + right[1] * um + up[1] * vm,
        tz + right[2] * um + up[2] * vm,
    )
    return target, ortho


def screen_to_plane(u, v, z_plane, target):
    _, right, up, fwd = camera_basis()
    s = (z_plane - target[2] - v * up[2]) / fwd[2]
    return (
        target[0] + u * right[0] + v * up[0] + s * fwd[0],
        target[1] + u * right[1] + v * up[1] + s * fwd[1],
        z_plane,
    )


# ============================================================================
#  ЧАСТЬ 2. BLENDER (bpy)
# ============================================================================
try:
    import bpy
    import bmesh
    import mathutils
except ImportError:
    bpy = None


def _srgb_to_linear(c):
    if c <= 0.04045:
        return c / 12.92
    return ((c + 0.055) / 1.055) ** 2.4


def _hex_to_linear_rgba(hex_color, alpha=1.0):
    h = hex_color.lstrip('#')
    rgb = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return tuple(_srgb_to_linear(c) for c in rgb) + (alpha,)


def _set_socket(node, names, value):
    for name in names:
        sock = node.inputs.get(name)
        if sock is not None:
            sock.default_value = value
            return True
    return False


def _make_material(name, hex_color, roughness=0.88, metallic=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = None
    for node in nt.nodes:
        if node.type == 'BSDF_PRINCIPLED':
            bsdf = node
            break
    if bsdf is None:
        bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
        out = None
        for node in nt.nodes:
            if node.type == 'OUTPUT_MATERIAL':
                out = node
                break
        if out is None:
            out = nt.nodes.new('ShaderNodeOutputMaterial')
        nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    rgba = _hex_to_linear_rgba(hex_color)
    _set_socket(bsdf, ['Base Color'], rgba)
    _set_socket(bsdf, ['Roughness'], float(roughness))
    _set_socket(bsdf, ['Metallic'], float(metallic))
    _set_socket(bsdf, ['Specular', 'Specular IOR Level'], 0.15)
    mat.diffuse_color = rgba
    mat.roughness = float(roughness)
    mat.metallic = float(metallic)
    return mat


def _mesh_object(name, verts, faces, materials, mat_key, flat=True,
                 closed=True, bevel=0.0, bevel_angle=None):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.validate(verbose=False)
    mesh.update()

    per_face = isinstance(mat_key, (list, tuple))
    if per_face:
        slots = []
        for m in mat_key:
            if m not in slots:
                slots.append(m)
        for m in slots:
            mesh.materials.append(materials[m])
        slot_of = {m: i for i, m in enumerate(slots)}
        for poly, m in zip(mesh.polygons, mat_key):
            poly.material_index = slot_of[m]

    bm = bmesh.new()
    bm.from_mesh(mesh)
    if closed:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bevel > 0.0:
        try:
            if bevel_angle is not None:
                # только рёбра с изломом (внешние углы), стыки секций — мимо
                edges = [
                    e for e in bm.edges
                    if len(e.link_faces) == 2
                    and e.calc_face_angle(0.0) >= float(bevel_angle)
                ]
            else:
                edges = list(bm.edges)
            bmesh.ops.bevel(
                bm, geom=edges, offset=float(bevel) * 0.55,
                offset_type='OFFSET', segments=1, profile=0.5,
                affect='EDGES', clamp_overlap=True, loop_slide=True,
                material=-1,
            )
            if closed:
                bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        except Exception:
            pass
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()

    for poly in mesh.polygons:
        poly.use_smooth = False

    obj = bpy.data.objects.new(name, mesh)
    if not per_face:
        mesh.materials.append(materials[mat_key])
    bpy.context.scene.collection.objects.link(obj)
    return obj


def _flat_poly_object(name, pts, materials, mat_key):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(pts, [], [tuple(range(len(pts)))])
    mesh.validate(verbose=False)
    mesh.update()
    for poly in mesh.polygons:
        poly.use_smooth = False
    mesh.materials.append(materials[mat_key])
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    # плоские оверлеи фона не должны отбрасывать тень на землю
    try:
        obj.visible_shadow = False
    except Exception:
        pass
    return obj


def _make_text_mesh(name, text, mat_key, materials, side, x_plane, y_center,
                    z_bottom, target_w, target_h, shear=0.22, fatten=0.028,
                    space=1.0, parent=None):
    """Надпись как плоский меш-шрифт: подгоняется под target_w × target_h,
    ставится на боковину (side=-1 — видимая сторона в кадре,
    направление строки = -Y; side=+1 — зеркальная)."""
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body = text
    cu.size = 1.0
    cu.shear = shear
    cu.offset = fatten
    cu.space_character = space
    cu.extrude = 0.0
    cu.align_x = 'LEFT'
    cu.align_y = 'BOTTOM_BASELINE'
    try:
        cu.resolution_u = 4
    except Exception:
        pass
    obj = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(obj)

    for o in list(bpy.context.selected_objects):
        o.select_set(False)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.convert(target='MESH')
    obj = bpy.context.view_layer.objects.active

    vs = obj.data.vertices
    min_x = min(v.co.x for v in vs)
    max_x = max(v.co.x for v in vs)
    min_y = min(v.co.y for v in vs)
    max_y = max(v.co.y for v in vs)
    sx = target_w / max(1e-6, (max_x - min_x))
    sy = target_h / max(1e-6, (max_y - min_y))
    mx = (min_x + max_x) / 2.0

    # локальные оси текста -> мир: X_t = (0, side, 0) (строка),
    # Y_t = (0, 0, 1) (верх), Z_t = (side, 0, 0) (нормаль наружу)
    ex = (0.0, side, 0.0)
    ey = (0.0, 0.0, 1.0)
    ez = (side, 0.0, 0.0)
    origin = (side * x_plane, y_center, z_bottom)
    m = mathutils.Matrix((
        (ex[0], ey[0], ez[0], origin[0]),
        (ex[1], ey[1], ez[1], origin[1]),
        (ex[2], ey[2], ez[2], origin[2]),
        (0.0, 0.0, 0.0, 1.0),
    ))
    local = (mathutils.Matrix.Translation((-mx, -min_y, 0.0)))
    scale = mathutils.Matrix.Diagonal((sx, sy, 1.0, 1.0))
    obj.matrix_world = m @ scale @ local
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    obj.data.materials.append(materials[mat_key])
    for poly in obj.data.polygons:
        poly.use_smooth = False
    try:
        obj.visible_shadow = False
    except Exception:
        pass
    if parent is not None:
        obj.parent = parent
    return obj


def _add_livery(materials, parent=None):
    objs = []
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        for (name, text, mat_key, x_plane, yc, zb, tw, th, sh, sp, ft) in LIVERY_TEXT:
            objs.append(_make_text_mesh(
                name + '_' + tag, text, mat_key, materials, side,
                x_plane, yc, zb, tw, th, shear=sh, fatten=ft, space=sp,
                parent=parent))
    return objs


def _make_front_text_mesh(name, text, mat_key, materials, y_plane,
                          x_center, z_center, target_w, target_h,
                          shear=0.0, fatten=0.012, space=1.0, parent=None):
    """Надпись на передней плоскости (лицом к -Y): строка читается слева
    направо при взгляде спереди (направление строки = +X)."""
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body = text
    cu.size = 1.0
    cu.shear = shear
    cu.offset = fatten
    cu.space_character = space
    cu.extrude = 0.0
    cu.align_x = 'LEFT'
    cu.align_y = 'BOTTOM_BASELINE'
    try:
        cu.resolution_u = 4
    except Exception:
        pass
    obj = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(obj)

    for o in list(bpy.context.selected_objects):
        o.select_set(False)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.convert(target='MESH')
    obj = bpy.context.view_layer.objects.active

    vs = obj.data.vertices
    min_x = min(v.co.x for v in vs)
    max_x = max(v.co.x for v in vs)
    min_y = min(v.co.y for v in vs)
    max_y = max(v.co.y for v in vs)
    sx = target_w / max(1e-6, (max_x - min_x))
    sy = target_h / max(1e-6, (max_y - min_y))
    mx = (min_x + max_x) / 2.0

    ex = (1.0, 0.0, 0.0)
    ey = (0.0, 0.0, 1.0)
    ez = (0.0, -1.0, 0.0)
    origin = (x_center, y_plane, z_center - target_h / 2.0)
    m = mathutils.Matrix((
        (ex[0], ey[0], ez[0], origin[0]),
        (ex[1], ey[1], ez[1], origin[1]),
        (ex[2], ey[2], ez[2], origin[2]),
        (0.0, 0.0, 0.0, 1.0),
    ))
    local = mathutils.Matrix.Translation((-mx, -min_y, 0.0))
    scale = mathutils.Matrix.Diagonal((sx, sy, 1.0, 1.0))
    obj.matrix_world = m @ scale @ local
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    obj.data.materials.append(materials[mat_key])
    for poly in obj.data.polygons:
        poly.use_smooth = False
    try:
        obj.visible_shadow = False
    except Exception:
        pass
    if parent is not None:
        obj.parent = parent
    return obj


def _make_rear_text_mesh(name, text, mat_key, materials, y_plane,
                         x_center, z_center, target_w, target_h,
                         shear=0.0, fatten=0.012, space=1.0, parent=None):
    """Надпись на кормовой плоскости (лицом к +Y): строка читается слева
    направо при взгляде сзади (направление строки = -X)."""
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body = text
    cu.size = 1.0
    cu.shear = shear
    cu.offset = fatten
    cu.space_character = space
    cu.extrude = 0.0
    cu.align_x = 'LEFT'
    cu.align_y = 'BOTTOM_BASELINE'
    try:
        cu.resolution_u = 4
    except Exception:
        pass
    obj = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(obj)

    for o in list(bpy.context.selected_objects):
        o.select_set(False)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.convert(target='MESH')
    obj = bpy.context.view_layer.objects.active

    vs = obj.data.vertices
    min_x = min(v.co.x for v in vs)
    max_x = max(v.co.x for v in vs)
    min_y = min(v.co.y for v in vs)
    max_y = max(v.co.y for v in vs)
    sx = target_w / max(1e-6, (max_x - min_x))
    sy = target_h / max(1e-6, (max_y - min_y))
    mx = (min_x + max_x) / 2.0

    ex = (-1.0, 0.0, 0.0)
    ey = (0.0, 0.0, 1.0)
    ez = (0.0, 1.0, 0.0)
    origin = (x_center, y_plane, z_center - target_h / 2.0)
    m = mathutils.Matrix((
        (ex[0], ey[0], ez[0], origin[0]),
        (ex[1], ey[1], ez[1], origin[1]),
        (ex[2], ey[2], ez[2], origin[2]),
        (0.0, 0.0, 0.0, 1.0),
    ))
    local = mathutils.Matrix.Translation((-mx, -min_y, 0.0))
    scale = mathutils.Matrix.Diagonal((sx, sy, 1.0, 1.0))
    obj.matrix_world = m @ scale @ local
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    obj.data.materials.append(materials[mat_key])
    for poly in obj.data.polygons:
        poly.use_smooth = False
    try:
        obj.visible_shadow = False
    except Exception:
        pass
    if parent is not None:
        obj.parent = parent
    return obj


def _add_plate_text(materials, parent=None):
    objs = []
    objs.append(_make_front_text_mesh(
        'FrontText_Chevrolet', 'Chevrolet', 'ChromeTrim', materials,
        -2.307, 0.0, 0.892, 0.46, 0.048, fatten=0.008, space=0.94,
        parent=parent))
    objs.append(_make_front_text_mesh(
        'FrontPlateText', 'NEW YORK', 'LetterWhite', materials,
        -2.562, -0.54, 0.500, 0.25, 0.038, fatten=0.006, space=0.94,
        parent=parent))
    objs.append(_make_rear_text_mesh(
        'RearText_Chevrolet', 'Chevrolet', 'ChromeTrim', materials,
        2.428, 0.0, 0.790, 0.48, 0.048, fatten=0.008, space=0.94,
        parent=parent))
    objs.append(_make_rear_text_mesh(
        'RearPlateText', 'NEW YORK', 'LetterWhite', materials,
        2.562, 0.0, 0.500, 0.25, 0.038, fatten=0.006, space=0.94,
        parent=parent))
    return objs


def _setup_world(scene):
    world = bpy.data.worlds.new('World')
    world.use_nodes = True
    scene.world = world
    bg = world.node_tree.nodes.get('Background')
    if bg is None:
        bg = world.node_tree.nodes.new('ShaderNodeBackground')
        out = world.node_tree.nodes.new('ShaderNodeOutputWorld')
        world.node_tree.links.new(bg.outputs['Background'], out.inputs['Surface'])
    bg.inputs['Color'].default_value = (WORLD_RGB[0], WORLD_RGB[1], WORLD_RGB[2], 1.0)
    bg.inputs['Strength'].default_value = WORLD_STRENGTH


def _setup_sun(scene, target):
    to_cam, right, up, _ = camera_basis()
    # солнце сверху-слева-спереди (в экранных осях): up + влево + чуть к камере
    lx = up[0] * 0.95 - right[0] * 0.85 + to_cam[0] * 0.25
    ly = up[1] * 0.95 - right[1] * 0.85 + to_cam[1] * 0.25
    lz = up[2] * 0.95 - right[2] * 0.85 + to_cam[2] * 0.25
    ll = math.sqrt(lx * lx + ly * ly + lz * lz)
    lx, ly, lz = lx / ll, ly / ll, lz / ll

    light_data = bpy.data.lights.new('Sun', type='SUN')
    light_data.energy = SUN_STRENGTH
    light_data.angle = math.radians(SUN_ANGLE_DEG)
    light_data.color = (1.0, 0.96, 0.90)
    light = bpy.data.objects.new('Sun', light_data)
    scene.collection.objects.link(light)
    t = mathutils.Vector(target)
    light.location = t + mathutils.Vector((lx, ly, lz)) * 12.0
    direction = t - light.location
    light.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    return light


def _setup_camera(scene, target, ortho, to_cam):
    cam_data = bpy.data.cameras.new('Camera')
    cam_data.type = 'ORTHO'
    cam = bpy.data.objects.new('Camera', cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    t = mathutils.Vector(target)
    cam.location = t + mathutils.Vector(to_cam) * CAM_DISTANCE
    look = t - cam.location
    cam.rotation_euler = look.to_track_quat('-Z', 'Y').to_euler()
    cam_data.ortho_scale = ortho
    cam_data.clip_start = 0.1
    cam_data.clip_end = 100.0
    return cam


def _build_background(materials, target, ortho):
    """Земля и еле заметная светлая диагональная полоса (без города)."""
    s = 40.0
    _flat_poly_object('Ground', [(-s, -s, 0.0), (s, -s, 0.0), (s, s, 0.0), (-s, s, 0.0)],
                      materials, 'Ground')

    # светлая диагональная полоса (из верхнего-лева в нижний-право, ~1/3 кадра)
    half_w = ortho / 2.0
    half_h = half_w / (RENDER_W / float(RENDER_H))
    _, right, up, _ = camera_basis()
    dx = right[0] - up[0] * 0.75
    dy = right[1] - up[1] * 0.75
    dl = math.sqrt(dx * dx + dy * dy)
    dx, dy = dx / dl, dy / dl
    cx, cy, _ = screen_to_plane(0.05 * half_w, 0.10 * half_h, 0.01, target)
    hw = 2.4 / 2.0
    L = 45.0
    band = [
        (cx - dx * L - dy * hw, cy - dy * L + dx * hw, 0.01),
        (cx + dx * L - dy * hw, cy + dy * L + dx * hw, 0.01),
        (cx + dx * L + dy * hw, cy + dy * L - dx * hw, 0.01),
        (cx - dx * L + dy * hw, cy - dy * L - dx * hw, 0.01),
    ]
    _flat_poly_object('LightBand', band, materials, 'Band')


def build_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene

    for engine in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE'):
        try:
            scene.render.engine = engine
            break
        except Exception:
            continue

    eevee = scene.eevee
    for attr, val in (
        ('use_gtao', True),
        ('gtao_distance', 0.45),
        ('gtao_factor', 1.0),
        ('use_raytracing', True),
        ('use_fast_gi', True),
        ('use_shadows', True),
        ('taa_render_samples', 64),
    ):
        try:
            if hasattr(eevee, attr):
                setattr(eevee, attr, val)
        except Exception:
            pass

    for vt in ('AgX', 'Filmic', 'Standard'):
        try:
            scene.view_settings.view_transform = vt
            break
        except Exception:
            continue
    for look in ('AgX - Medium High Contrast', 'Medium High Contrast', 'None'):
        try:
            scene.view_settings.look = look
            break
        except Exception:
            continue
    try:
        scene.view_settings.exposure = VIEW_EXPOSURE
    except Exception:
        pass

    _setup_world(scene)

    materials = {}
    for name, (hex_color, rough, metal) in MATERIALS.items():
        materials[name] = _make_material(name, hex_color, rough, metal)
    materials['Ground'] = _make_material('Ground', GROUND_HEX, 0.95, 0.0)
    materials['Band'] = _make_material('Band', BAND_HEX, 0.95, 0.0)

    to_cam, _, _, _ = camera_basis()
    target, ortho = compute_layout(PARTS)

    _build_background(materials, target, ortho)

    for part in PARTS:
        _mesh_object(part['name'], part['verts'], part['faces'], materials,
                     part['mat'], flat=True, closed=part['closed'],
                     bevel=part.get('bevel', 0.0),
                     bevel_angle=part.get('bevel_angle'))

    _add_livery(materials)
    _add_plate_text(materials)

    _setup_sun(scene, target)
    _setup_camera(scene, target, ortho, to_cam)

    scene.render.resolution_x = RENDER_W
    scene.render.resolution_y = RENDER_H
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGB'
    scene.render.film_transparent = False
    try:
        scene.render.filter_size = 1.0
    except Exception:
        pass
    if bpy.data.filepath:
        scene.render.filepath = '//' + RENDER_NAME
    else:
        try:
            scene.render.filepath = os.path.join(
                os.path.dirname(os.path.abspath(__file__)), RENDER_NAME)
        except NameError:
            scene.render.filepath = '//' + RENDER_NAME

    bpy.ops.render.render(write_still=True)


if bpy is not None:
    build_scene()

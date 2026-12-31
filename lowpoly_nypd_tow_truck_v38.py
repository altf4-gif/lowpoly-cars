# -*- coding: utf-8 -*-
"""Low-poly полицейский эвакуатор POLICE — v38 (Ford F-series tow truck).
Стиль POLICE: эмблема-щит (золотая окантовка, тёмно-синее поле, золотой
круг с тёмно-синей пятиконечной звездой).

Чёрный капотный тягач-эвакуатор по референсу: белая полоса и белые надписи
POLICE на двери кабины, борту кузова, корме и номерах, эмблема POLICE на
двери и решётке, чёрный тяжёлый
бампер с трубчатым отбойником-кенгурятником, чёрные решётка и расширенные
арки колёс, янтарная световая балка и пять янтарных габаритов на крыше
кабины, зеркала на двух кронштейнах, ступени, кузов-платформа с
инструментальными ящиками, белая стрела-кран с гидроцилиндром, лебёдкой,
шкивом, тросом и поперечиной с цепями, два запасных колеса за кабиной,
6-гранные колёса серии.

Длина ~7.6 м, ширина ~2.6 м, высота ~2.95 м, колёса R=0.60 м.
Запуск: Blender → Scripting → New → вставить → Run Script.
Рендер: render_v38.png рядом со скриптом (1200×800, EEVEE, AgX).
"""

import math
import os

# ============================================================================
#  ЧАСТЬ 1. ГЕОМЕТРИЯ (чистый Python, без bpy — для проверки/превью)
# ============================================================================

MATERIALS = {
    'BodyBlack':      ('#16181E', 0.86, 0.0),
    'BodyWhite':      ('#E9E6DF', 0.78, 0.05),
    'LetterWhite':    ('#F3F1EB', 0.80, 0.0),
    'LightBlue':      ('#2B57E8', 0.35, 0.0),
    'LightRed':       ('#D02B2B', 0.35, 0.0),
    'LightWhite':     ('#E9EEF4', 0.35, 0.0),
    'GlassSide':      ('#101826', 0.80, 0.0),
    'GlassRear':      ('#16233E', 0.80, 0.0),
    'GlassWindshield': ('#1D2C4A', 0.70, 0.0),
    'TireBlack':      ('#14131A', 0.90, 0.0),
    'TrimDark':       ('#24272E', 0.82, 0.05),
    'WheelWell':      ('#14171D', 0.92, 0.0),
    'ChromeTrim':     ('#BEC3CA', 0.42, 0.05),
    'BumperGray':     ('#A9AEB4', 0.55, 0.25),
    'SteelDark':      ('#5A626E', 0.50, 0.30),
    'HeadlightCream': ('#CBD5DC', 0.65, 0.0),
    'TailRed':        ('#B3302A', 0.75, 0.0),
    'Amber':          ('#DE8A2E', 0.75, 0.0),
    'MirrorGlass':    ('#9FB2C6', 0.35, 0.0),
    'BadgeGold':      ('#C9A227', 0.42, 0.35),
    'BadgeNavy':      ('#243B5E', 0.55, 0.10),
    'BadgeBlue':      ('#2F5E9E', 0.55, 0.05),
    'RimSilver':      ('#C2C7CC', 0.45, 0.35),
    'RimSteelDark':   ('#3A4048', 0.60, 0.20),
    'WinFrame':       ('#9AA0A6', 0.65, 0.10),
    'PlateWhite':     ('#EDEDE6', 0.72, 0.0),
    'PlateInk':       ('#23262E', 0.80, 0.0),
    'BodyNavy':       ('#2B313D', 0.80, 0.08),
    'HazardYellow':   ('#E3B21C', 0.72, 0.0),
    'PoliceBlue':     ('#1E4FA6', 0.55, 0.0),
}

GROUND_HEX = '#5C8249'
BAND_HEX = '#628651'

RENDER_W, RENDER_H = 1200, 800          # 3:2
RENDER_NAME = 'render_v38.png'

# --- камера: ортография, 3/4 сверху, нос вправо-вниз ---
CAM_AZIMUTH_DEG = -45.0
CAM_ELEVATION_DEG = 33.0
CAM_TARGET = (0.0, -0.05, 1.32)
CAM_DISTANCE = 20.0
CAM_FILL = 0.82
SUN_STRENGTH = 4.2
SUN_ANGLE_DEG = 1.4
WORLD_RGB = (0.42, 0.46, 0.54)
WORLD_STRENGTH = 0.48
VIEW_EXPOSURE = 0.50

# --- размеры машины (метры; длина вдоль Y, перед = -Y, вверх = +Z) ---
CX_BOX = 1.08                 # полуширина кузова
CAB_HW = 1.08
CAB_SIDE = 1.08 + 0.016       # плоскость надписей на боку

# --- размеры машины (метры; длина вдоль Y, перед = -Y, вверх = +Z) ---
CAB_Y0, CAB_Y1 = -2.10, -0.94
HOOD_Y0, HOOD_Y1 = -3.55, -2.08

# Сечения: (y, z_bottom, w_bottom, z_mid, w_mid, z_belt, w_belt, z_top, w_top).
HOOD_STATIONS = [
    (-3.55, 0.72, 1.96, 0.90, 2.02, 1.42, 2.00, 1.50, 1.76),
    (-2.08, 0.72, 2.06, 0.90, 2.14, 1.64, 2.12, 1.74, 1.92),
]
# Кабина: передняя станция низкая (капот), затем крыша со скосом лобового.
CAB_STATIONS = [
    (-2.10, 0.72, 2.04, 0.90, 2.16, 1.78, 2.16, 1.86, 1.94),
    (-1.64, 0.72, 2.04, 0.90, 2.16, 2.20, 2.16, 2.28, 1.88),
    (-0.94, 0.72, 2.04, 0.90, 2.16, 2.20, 2.16, 2.28, 1.88),
]
BOX_Y0, BOX_Y1 = -0.94, 3.50
BOX_STATIONS = [
    (-0.94, 0.72, 2.04, 0.90, 2.16, 1.50, 2.16, 1.60, 1.96),
    ( 3.50, 0.72, 2.04, 0.90, 2.16, 1.50, 2.16, 1.60, 1.96),
]
BODY_STATIONS = BOX_STATIONS

# --- колёса: 6-гранные призмы серии (плоский низ на Z=0) ---
WHEEL_R = 0.60
WHEEL_X = 1.00
WHEEL_Z = WHEEL_R * math.sin(math.radians(60.0))   # 0.520
TIRE_W = 0.40
HUB_R = 0.355
HUB_RING_R = 0.275
HUB_CAP_R = 0.130
AXLE_FRONT_Y = -2.70
AXLE_REAR_Y = 1.95


def add_rot_box(parts, name, mat, cx, cy, cz, angle, r_in, r_out,
                half_t, half_axial):
    """Брусок-грунтозацеп, повёрнутый вокруг оси X (радиально к шине)."""
    ca, sa = math.cos(angle), math.sin(angle)

    def pt(x, r, t):
        # (u=r, v=t) -> (y, z): поворот на angle в плоскости YZ
        return (x, cy + r * ca - t * sa, cz + r * sa + t * ca)

    corners = [(r_in, -half_t), (r_out, -half_t),
               (r_out, half_t), (r_in, half_t)]
    verts = []
    for x in (cx - half_axial, cx + half_axial):
        for r, t in corners:
            verts.append(pt(x, r, t))
    faces = [(k, (k + 1) % 4, 4 + (k + 1) % 4, 4 + k) for k in range(4)]
    faces.append((3, 2, 1, 0))
    faces.append((4, 5, 6, 7))
    _add_part(parts, name, mat, verts, faces, closed=True)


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
    bands = [(1.10, 1.60), (1.60, 1.95), (1.95, 2.50), (2.50, 2.80)]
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


def add_arch_flare(parts, name, mat, side, axle_y, x_in, x_out, cz,
                   r_in, r_out,
                   angles=(35.0, 55.0, 75.0, 105.0, 125.0, 145.0),
                   bevel=0.0):
    """Угловатая накладка-«бровь» колёсной арки над колесом: дуга в YZ,
    выдавленная по X от x_in до x_out."""
    outer = [(r_out * math.cos(math.radians(a)),
              cz + r_out * math.sin(math.radians(a))) for a in angles]
    inner = [(r_in * math.cos(math.radians(a)),
              cz + r_in * math.sin(math.radians(a))) for a in angles]
    n = len(outer)
    xi = side * x_in
    xo = side * x_out
    verts = []
    for (dy, z) in outer:
        verts.append((xi, axle_y + dy, z))
        verts.append((xo, axle_y + dy, z))
    for (dy, z) in inner:
        verts.append((xi, axle_y + dy, z))
        verts.append((xo, axle_y + dy, z))

    def O(i, x):
        return 2 * i + (1 if x else 0)

    def I(i, x):
        return 2 * n + 2 * i + (1 if x else 0)

    faces = []
    for i in range(n - 1):
        faces.append((O(i, 0), O(i + 1, 0), I(i + 1, 0), I(i, 0)))
        faces.append((O(i, 1), I(i, 1), I(i + 1, 1), O(i + 1, 1)))
        faces.append((O(i, 0), O(i, 1), O(i + 1, 1), O(i + 1, 0)))
        faces.append((I(i, 0), I(i + 1, 0), I(i + 1, 1), I(i, 1)))
    faces.append((O(0, 0), I(0, 0), I(0, 1), O(0, 1)))
    faces.append((O(n - 1, 0), O(n - 1, 1), I(n - 1, 1), I(n - 1, 0)))
    _add_part(parts, name, mat, verts, faces, closed=True, bevel=bevel)


HOOD_BULGE_Z = [(-3.55, 1.50), (-2.08, 1.74)]


def hood_z(y):
    """Высота верха «горба» капота в точке y (линейно между станциями)."""
    pts = HOOD_BULGE_Z
    if y <= pts[0][0]:
        return pts[0][1]
    for i in range(len(pts) - 1):
        if y <= pts[i + 1][0]:
            t = (y - pts[i][0]) / (pts[i + 1][0] - pts[i][0])
            return pts[i][1] + (pts[i + 1][1] - pts[i][1]) * t
    return pts[-1][1]


def add_flat_xy_poly(parts, name, mat, pts_xy, z_fn, offset=0.0):
    """Плоский полигон-накладка на капоте (веер из центра, нормаль вверх)."""
    cx = sum(p[0] for p in pts_xy) / len(pts_xy)
    cy = sum(p[1] for p in pts_xy) / len(pts_xy)
    ring = [(x, y, z_fn(y) + offset) for (x, y) in pts_xy]
    center = (cx, cy, z_fn(cy) + offset)
    verts = [center] + ring
    n = len(ring)
    faces = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    p0, p1, p2 = verts[faces[0][0]], verts[faces[0][1]], verts[faces[0][2]]
    e1 = (p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2])
    e2 = (p2[0] - p0[0], p2[1] - p0[1], p2[2] - p0[2])
    nz = e1[0] * e2[1] - e1[1] * e2[0]
    if nz < 0.0:
        faces = [(a, c, b) for (a, b, c) in faces]
    _add_part(parts, name, mat, verts, faces, closed=False)


def _shield_pts(cy, cz, w, h, dz=0.0):
    hw = w / 2.0
    cz = cz + dz
    return [
        (cy - hw, cz + h * 0.36),
        (cy + hw, cz + h * 0.36),
        (cy + hw, cz - h * 0.02),
        (cy + hw * 0.62, cz - h * 0.36),
        (cy, cz - h * 0.50),
        (cy - hw * 0.62, cz - h * 0.36),
        (cy - hw, cz - h * 0.02),
    ]


def add_badge(parts, name, side, x_plane, cy, cz, w, h, off=0.005):
    """Эмблема POLICE (стиль POLICE) накладкой на боковине: золотой щит,
    тёмно-синее поле, золотой круг с тёмно-синей пятиконечной звездой."""
    add_flat_yz_poly(parts, name + '_Rim', 'BadgeGold', side,
                     _shield_pts(cy, cz, w, h), lambda z: x_plane, offset=off)
    add_flat_yz_poly(parts, name + '_Field', 'BadgeNavy', side,
                     _shield_pts(cy, cz, w * 0.80, h * 0.84, dz=-h * 0.02),
                     lambda z: x_plane, offset=off + 0.0015)
    add_flat_yz_poly(parts, name + '_Seal', 'BadgeGold', side,
                     _circle_pts(cy, cz - h * 0.02, w * 0.30, 10),
                     lambda z: x_plane, offset=off + 0.003)
    add_flat_yz_poly(parts, name + '_Core', 'BadgeNavy', side,
                     _star_pts(cy, cz - h * 0.02, w * 0.22, 5, inner=0.45),
                     lambda z: x_plane, offset=off + 0.0045)


def add_front_badge(parts, name, y_plane, cx, cz, w, h):
    """Эмблема POLICE на передней плоскости (XZ, лицом в -Y):
    золотой щит, тёмно-синее поле, золотой круг и тёмно-синяя звезда."""
    for suffix, mat, pts, off in (
        ('Rim', 'BadgeGold', _shield_pts(0.0, 0.0, w, h), 0.0),
        ('Field', 'BadgeNavy',
         _shield_pts(0.0, 0.0, w * 0.80, h * 0.84, dz=-h * 0.02), 0.004),
        ('Seal', 'BadgeGold', _circle_pts(0.0, -h * 0.02, w * 0.30, 10), 0.008),
        ('Core', 'BadgeNavy',
         _star_pts(0.0, -h * 0.02, w * 0.22, 5, inner=0.45), 0.012),
    ):
        p3 = [(cx + a, y_plane - off, cz + b) for (a, b) in pts]
        add_flat_quad(parts, name + '_' + suffix, mat, p3, (0.0, -1.0, 0.0))


def add_wheel_arch(parts, name, side, ay, x_plane, z_bot, z_top, half=0.66):
    """Тёмный проём колёсной арки (накладка на борт) с кантом TrimDark."""
    def shape(h, zt):
        return [
            (ay - h, z_bot),
            (ay - h * 0.95, z_bot + 0.34),
            (ay - h * 0.62, z_top - 0.10),
            (ay, zt),
            (ay + h * 0.62, z_top - 0.10),
            (ay + h * 0.95, z_bot + 0.34),
            (ay + h, z_bot),
        ]
    add_flat_yz_poly(parts, name + '_Lip', 'TrimDark', side,
                     shape(half + 0.055, z_top + 0.05),
                     lambda z: x_plane, offset=0.006)
    add_flat_yz_poly(parts, name, 'WheelWell', side,
                     shape(half, z_top), lambda z: x_plane, offset=0.010)


def hood_top_z(y):
    t = max(0.0, min(1.0, (y - HOOD_Y0) / (HOOD_Y1 - HOOD_Y0)))
    return 1.50 + t * (1.74 - 1.50)


def _clip_rect(poly, y0, y1, z0, z1):
    def clip(pts, inside, inter):
        out = []
        for i in range(len(pts)):
            a, b = pts[i], pts[(i + 1) % len(pts)]
            ia, ib = inside(a), inside(b)
            if ia:
                out.append(a)
            if ia != ib:
                out.append(inter(a, b))
        return out

    def ix(yc):
        def f(a, b):
            t = (yc - a[0]) / (b[0] - a[0])
            return (yc, a[1] + (b[1] - a[1]) * t)
        return f

    def iz(zc):
        def f(a, b):
            t = (zc - a[1]) / (b[1] - a[1])
            return (a[0] + (b[0] - a[0]) * t, zc)
        return f

    p = poly
    p = clip(p, lambda q: q[0] >= y0, ix(y0))
    if p:
        p = clip(p, lambda q: q[0] <= y1, ix(y1))
    if p:
        p = clip(p, lambda q: q[1] >= z0, iz(z0))
    if p:
        p = clip(p, lambda q: q[1] <= z1, iz(z1))
    return p


def add_hazard(parts, name, side, x_plane, y0, y1, z0, z1,
               step=0.20, slant=0.15):
    y = y0 - slant
    idx = 0
    while y < y1 + slant:
        poly = [(y, z0), (y + step, z0), (y + step + slant, z1), (y + slant, z1)]
        c = _clip_rect(poly, y0, y1, z0, z1)
        if len(c) >= 3:
            mat = 'HazardYellow' if (idx % 2 == 0) else 'WheelWell'
            add_flat_yz_poly(parts, '%s_%d' % (name, idx), mat, side, c,
                             lambda z: x_plane, offset=0.008)
            idx += 1
        y += step


def add_beam(parts, name, mat, y0, z0, y1, z1, half_w, half_h, bevel=0.0, xc=0.0):
    """Наклонная балка вдоль YZ (стрела, гидроцилиндр, трос, цепь)."""
    dy, dz = y1 - y0, z1 - z0
    L = math.hypot(dy, dz) or 1.0
    uy, uz = dy / L, dz / L
    py, pz = -uz, uy
    verts = []
    for (yy, zz) in ((y0, z0), (y1, z1)):
        for x in (xc - half_w, xc + half_w):
            for s in (-half_h, half_h):
                verts.append((x, yy + py * s, zz + pz * s))
    # zero: (x,y0,-s) one: (x,y0,+s) two: (x,y1,-s) three: (x,y1,+s) -> 8 verts
    faces = [
        (0, 1, 3, 2), (4, 6, 7, 5),
        (0, 4, 5, 1), (2, 3, 7, 6),
        (0, 2, 6, 4), (1, 5, 7, 3),
    ]
    _add_part(parts, name, mat, verts, faces, closed=True, bevel=bevel)


def build_car_parts():
    parts = []
    H = 1.08

    # ---------------------------------------------------------------- кузов
    add_loft(parts, 'Hood', 'BodyBlack', HOOD_STATIONS, bevel=0.022)
    add_loft(parts, 'Cab', 'BodyBlack', CAB_STATIONS, bevel=0.022)

    # кузов-платформа: нижняя тумба + борта + настил + задний борт
    add_box(parts, 'BedTub', 'BodyBlack', (0.0, 1.28, 0.91), (2.16, 4.44, 0.38), bevel=0.03)
    add_box(parts, 'BedDeck', 'SteelDark', (0.0, 1.24, 1.115), (1.88, 4.30, 0.05), bevel=0.01)
    add_box(parts, 'Tailgate', 'BodyBlack', (0.0, 3.43, 1.29), (1.88, 0.12, 0.38), bevel=0.02)
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_box(parts, 'BedSide_' + tag, 'BodyBlack', (side * 1.01, 1.26, 1.29), (0.14, 4.40, 0.38), bevel=0.025)
        add_box(parts, 'BedRail_' + tag, 'TrimDark', (side * 1.01, 1.26, 1.505), (0.17, 4.42, 0.05), bevel=0.01)

    # ---------------------------------------------------------------- рама и мосты
    add_box(parts, 'ChassisRail', 'TrimDark', (0.0, -0.15, 0.61), (1.50, 6.40, 0.22), bevel=0.02)
    for atag, ay in (('F', AXLE_FRONT_Y), ('R', AXLE_REAR_Y)):
        add_prism_x(parts, 'Axle_' + atag, 'TrimDark', 0.0, ay, WHEEL_Z, 0.085, 1.92, n=8)
        add_prism_x(parts, 'Diff_' + atag, 'TrimDark', 0.0, ay, WHEEL_Z, 0.19, 0.34, n=8)

    # ---------------------------------------------------------------- передок: бампер, решётка, фары
    add_box(parts, 'FrontBumper', 'TrimDark', (0.0, -3.80, 0.84), (2.34, 0.36, 0.44), bevel=0.04)
    add_box(parts, 'BumperPad', 'SteelDark', (0.0, -3.972, 0.86), (0.52, 0.03, 0.24), bevel=0.02)
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_box(parts, 'BumperEnd_' + tag, 'TrimDark', (side * 1.12, -3.72, 0.84), (0.18, 0.58, 0.42), bevel=0.035)
        add_box(parts, 'TowHook_' + tag, 'SteelDark', (side * 0.52, -4.00, 0.68), (0.12, 0.10, 0.10), bevel=0.02)
        # противотуманки в бампере: тёмная рамка + светлый рассеиватель
        add_box(parts, 'FogBezel_' + tag, 'TrimDark', (side * 0.86, -3.975, 0.86), (0.22, 0.03, 0.13), bevel=0.02)
        add_box(parts, 'FogLamp_' + tag, 'HeadlightCream', (side * 0.86, -3.987, 0.86), (0.15, 0.025, 0.085), bevel=0.03)
    add_box(parts, 'PlateFront', 'PlateWhite', (0.0, -3.995, 0.86), (0.34, 0.025, 0.17), bevel=0.008)

    # решётка радиатора: рамка из брусков, тёмная подложка, хром-планки
    gr_y, gr_zc, gr_w, gr_h, gr_b = -3.585, 1.27, 1.20, 0.46, 0.055
    add_box(parts, 'GrilleBack', 'WheelWell',
            (0.0, gr_y + 0.018, gr_zc),
            (gr_w - 2 * gr_b + 0.02, 0.04, gr_h - 2 * gr_b + 0.02))
    add_box(parts, 'GrilleFrameTop', 'TrimDark',
            (0.0, gr_y, gr_zc + gr_h / 2 - gr_b / 2), (gr_w, 0.09, gr_b), bevel=0.018)
    add_box(parts, 'GrilleFrameBot', 'TrimDark',
            (0.0, gr_y, gr_zc - gr_h / 2 + gr_b / 2), (gr_w, 0.09, gr_b), bevel=0.018)
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_box(parts, 'GrilleFrameSide_' + tag, 'TrimDark',
                (side * (gr_w / 2 - gr_b / 2), gr_y, gr_zc), (gr_b, 0.09, gr_h), bevel=0.018)
    for k, gz in enumerate((1.15, 1.27, 1.39)):
        add_box(parts, 'GrilleBar_%d' % k, 'ChromeTrim',
                (0.0, gr_y - 0.026, gz), (gr_w - 2 * gr_b + 0.03, 0.035, 0.05), bevel=0.012)
    # эмблема POLICE (щит) по центру решётки
    add_front_badge(parts, 'GrilleBadge', gr_y - 0.050, 0.0, gr_zc, 0.25, 0.30)

    # фары (белые сверху, янтарные снизу) по краям решётки
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_box(parts, 'HeadBezel_' + tag, 'TrimDark',
                (side * 0.845, -3.578, 1.335), (0.31, 0.06, 0.215), bevel=0.03)
        add_box(parts, 'Headlight_' + tag, 'HeadlightCream',
                (side * 0.845, -3.602, 1.335), (0.25, 0.035, 0.15), bevel=0.022)
        add_box(parts, 'Indicator_' + tag, 'Amber',
                (side * 0.845, -3.592, 1.135), (0.22, 0.045, 0.085), bevel=0.022)

    # трубчатый кенгурятник: стойки по краям решётки на бампере,
    # верхняя перекладина над капотом и две поперечины перед решёткой
    for i, bx in enumerate((-0.645, 0.645)):
        add_box(parts, 'BullBarPost_%d' % i, 'TrimDark', (bx, -3.71, 1.315), (0.065, 0.075, 0.57), bevel=0.022)
    add_box(parts, 'BullBarTop', 'TrimDark', (0.0, -3.71, 1.585), (1.44, 0.075, 0.075), bevel=0.022)
    for i, bz in enumerate((1.16, 1.34)):
        add_box(parts, 'BullBarCross_%d' % i, 'TrimDark', (0.0, -3.71, bz), (1.29, 0.06, 0.055), bevel=0.018)

    # ---------------------------------------------------------------- лобовое стекло (наклонное)
    def ws_pt(x, t, off):
        return (x, -2.10 + 0.46 * t - 0.675 * off, 1.86 + 0.42 * t + 0.739 * off)
    add_flat_quad(parts, 'WSTrim', 'TrimDark',
                  [ws_pt(-0.92, 0.04, 0.010), ws_pt(0.92, 0.04, 0.010),
                   ws_pt(0.92, 0.985, 0.010), ws_pt(-0.92, 0.985, 0.010)], (0.0, -1.0, 1.0))
    add_flat_quad(parts, 'WSGlass', 'GlassWindshield',
                  [ws_pt(-0.85, 0.10, 0.022), ws_pt(0.85, 0.10, 0.022),
                   ws_pt(0.85, 0.93, 0.022), ws_pt(-0.85, 0.93, 0.022)], (0.0, -1.0, 1.0))
    # дворники (лежат на плоскости лобового стекла, не висят в воздухе)
    for i, (xb, xt) in enumerate(((-0.11, -0.44), (0.11, 0.44))):
        add_flat_quad(parts, 'Wiper_%d' % i, 'TrimDark', [
            ws_pt(xb - 0.022, 0.15, 0.036), ws_pt(xb + 0.022, 0.15, 0.036),
            ws_pt(xt + 0.022, 0.62, 0.036), ws_pt(xt - 0.022, 0.62, 0.036),
        ], (0.0, -1.0, 1.0))
        add_flat_quad(parts, 'WiperArm_%d' % i, 'TrimDark', [
            ws_pt(xb - 0.016, 0.06, 0.032), ws_pt(xb + 0.016, 0.06, 0.032),
            ws_pt((xb + xt) / 2 + 0.016, 0.40, 0.032),
            ws_pt((xb + xt) / 2 - 0.016, 0.40, 0.032),
        ], (0.0, -1.0, 1.0))

    # ---------------------------------------------------------------- крыша: габариты и световая балка
    for i, mx in enumerate((-0.56, -0.28, 0.0, 0.28, 0.56)):
        add_box(parts, 'RoofMarker_%d' % i, 'Amber', (mx, -1.52, 2.30), (0.10, 0.07, 0.045), bevel=0.01)
    add_box(parts, 'LightbarBase', 'TrimDark', (0.0, -1.26, 2.33), (1.36, 0.24, 0.06), bevel=0.02)
    lb_cols = ('Amber', 'LightWhite', 'Amber', 'LightWhite', 'Amber')
    for i, cmat in enumerate(lb_cols):
        add_box(parts, 'Lightbar_%d' % i, cmat, (-0.56 + i * 0.28, -1.26, 2.405),
                (0.25, 0.20, 0.11), bevel=0.03)
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_box(parts, 'LightbarFoot_' + tag, 'TrimDark', (side * 0.58, -1.26, 2.315), (0.10, 0.26, 0.05), bevel=0.01)

    # ---------------------------------------------------------------- боковины
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        # окно двери кабины (передняя кромка по стойке лобового)
        add_flat_yz_poly(parts, 'CabWinFrame_' + tag, 'TrimDark', side,
                         [(-1.99, 1.82), (-1.16, 1.82), (-1.16, 2.16), (-1.66, 2.16)],
                         lambda z: CAB_HW, offset=0.006)
        add_flat_yz_poly(parts, 'CabWindow_' + tag, 'GlassSide', side,
                         [(-1.94, 1.86), (-1.22, 1.86), (-1.22, 2.11), (-1.70, 2.11)],
                         lambda z: CAB_HW, offset=0.010)
        # швы двери
        for nm, pts in (
            ('DoorSeamF', [(-2.05, 0.98), (-2.01, 0.98), (-2.01, 2.14), (-2.05, 2.14)]),
            ('DoorSeamR', [(-1.18, 0.98), (-1.14, 0.98), (-1.14, 2.14), (-1.18, 2.14)]),
            ('DoorSeamB', [(-2.05, 0.94), (-1.14, 0.94), (-1.14, 0.98), (-2.05, 0.98)]),
        ):
            add_flat_yz_poly(parts, nm + '_' + tag, 'TrimDark', side, pts, lambda z: CAB_HW, offset=0.006)
        add_box(parts, 'DoorHandle_' + tag, 'SteelDark',
                (side * 1.105, -1.27, 1.66), (0.05, 0.18, 0.06), bevel=0.012)

        # зеркала заднего вида: опорная пластина на двери, два рычага,
        # корпус с окантовкой, основное и нижнее сферическое стекло, маркер
        add_box(parts, 'MirrorBase_' + tag, 'TrimDark',
                (side * 1.094, -1.75, 1.95), (0.028, 0.16, 0.14), bevel=0.012)
        mh_x, mh_y, mh_z = side * 1.325, -1.82, 2.00
        for i, az in enumerate((1.99, 1.91)):
            add_box(parts, 'MirrorArm%d_%s' % (i, tag), 'TrimDark',
                    (side * 1.20, -1.755, az), (0.19, 0.05, 0.045), bevel=0.012)
        add_box(parts, 'MirrorHead_' + tag, 'TrimDark', (mh_x, mh_y, mh_z), (0.10, 0.15, 0.44), bevel=0.03)
        mgy = mh_y + 0.075
        add_box(parts, 'MirrorRim_' + tag, 'SteelDark', (mh_x, mgy + 0.006, mh_z), (0.086, 0.012, 0.40), bevel=0.012)
        add_box(parts, 'MirrorGlass_' + tag, 'MirrorGlass', (mh_x, mgy + 0.013, mh_z + 0.065), (0.066, 0.010, 0.20), bevel=0.006)
        add_box(parts, 'MirrorSpot_' + tag, 'MirrorGlass', (mh_x, mgy + 0.013, mh_z - 0.14), (0.066, 0.010, 0.09), bevel=0.02)
        add_box(parts, 'MirrorMarker_' + tag, 'Amber', (mh_x, mh_y - 0.078, mh_z - 0.175), (0.07, 0.016, 0.03), bevel=0.006)

        # ступень под дверью (чёрный порог-подножка)
        add_box(parts, 'Rocker_' + tag, 'TrimDark', (side * 1.07, -1.52, 0.70), (0.14, 1.14, 0.14), bevel=0.02)
        add_box(parts, 'Step_' + tag, 'TrimDark', (side * 1.13, -1.52, 0.52), (0.26, 1.06, 0.08), bevel=0.02)
        add_box(parts, 'StepBrF_' + tag, 'TrimDark', (side * 1.09, -1.98, 0.60), (0.08, 0.06, 0.18))
        add_box(parts, 'StepBrR_' + tag, 'TrimDark', (side * 1.09, -1.06, 0.60), (0.08, 0.06, 0.18))

        # синяя полоса: капот + кабина + кузов
        add_flat_yz_poly(parts, 'StripeHood_' + tag, 'LetterWhite', side,
                         [(-3.46, 1.10), (-2.08, 1.10), (-2.08, 1.24), (-3.46, 1.24)],
                         lambda z: 1.006, offset=0.008)
        add_flat_yz_poly(parts, 'StripeBody_' + tag, 'LetterWhite', side,
                         [(-2.10, 1.14), (3.44, 1.14), (3.44, 1.28), (-2.10, 1.28)],
                         lambda z: CAB_HW, offset=0.008)

        # чёрные расширенные арки колёс и тёмные проёмы
        add_wheel_arch(parts, 'ArchFront_' + tag, side, AXLE_FRONT_Y, 1.04, 0.82, 1.30, half=0.66)
        add_arch_flare(parts, 'FlareFront_' + tag, 'TrimDark', side, AXLE_FRONT_Y,
                       0.99, 1.30, WHEEL_Z, 0.66, 0.82,
                       angles=(20.0, 45.0, 70.0, 110.0, 135.0, 160.0))
        add_wheel_arch(parts, 'ArchRear_' + tag, side, AXLE_REAR_Y, 1.08, 0.84, 1.36, half=0.68)
        add_arch_flare(parts, 'FlareRear_' + tag, 'TrimDark', side, AXLE_REAR_Y,
                       1.02, 1.30, WHEEL_Z, 0.68, 0.84,
                       angles=(20.0, 45.0, 70.0, 110.0, 135.0, 160.0))

        # эмблема POLICE на двери (справа от надписи, внутри швов двери) и швы/ручки ящиков кузова
        add_badge(parts, 'DoorBadge_' + tag, side, CAB_HW, -1.29, 1.40, 0.16, 0.20)
        for i, sy in enumerate((-0.16, 0.42)):
            add_flat_yz_poly(parts, 'BedSeam_%s_%d' % (tag, i), 'TrimDark', side,
                             [(sy, 1.31), (sy + 0.035, 1.31), (sy + 0.035, 1.47), (sy, 1.47)],
                             lambda z: 1.08, offset=0.009)
        for i, hy in enumerate((0.12, 0.68)):
            add_box(parts, 'BedHandle_%s_%d' % (tag, i), 'SteelDark',
                    (side * 1.095, hy, 1.395), (0.035, 0.15, 0.045), bevel=0.01)
        # брызговики за задними колёсами
        add_box(parts, 'MudFlap_' + tag, 'TrimDark', (side * 1.04, 2.70, 0.70), (0.34, 0.05, 0.38), bevel=0.015)

    # ---------------------------------------------------------------- корма
    yr = 3.50
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_box(parts, 'Taillight_' + tag, 'TailRed', (side * 0.94, yr + 0.005, 0.96), (0.14, 0.04, 0.28), bevel=0.02)
        add_box(parts, 'RearMarker_' + tag, 'Amber', (side * 0.93, yr + 0.005, 1.26), (0.10, 0.03, 0.05), bevel=0.01)
    add_box(parts, 'RearBumper', 'TrimDark', (0.0, yr + 0.09, 0.80), (2.26, 0.18, 0.24), bevel=0.03)
    add_box(parts, 'PlateRear', 'PlateWhite', (0.0, yr + 0.19, 0.80), (0.34, 0.02, 0.16), bevel=0.008)

    # ---------------------------------------------------------------- стрела-кран, лебёдка, трос, поперечина
    # рама крепления стрелы
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_box(parts, 'BoomMount_' + tag, 'SteelDark', (side * 0.21, 0.76, 1.36), (0.07, 0.36, 0.42), bevel=0.02)
    add_box(parts, 'WinchBox', 'TrimDark', (0.0, 0.56, 1.30), (0.44, 0.32, 0.26), bevel=0.03)
    add_prism_x(parts, 'WinchDrum', 'SteelDark', 0.0, 0.56, 1.44, 0.11, 0.36, n=10)

    # белая стрела (наклонная балка) + тёмный телескоп на конце
    add_beam(parts, 'Boom', 'BodyBlack', 0.72, 1.38, 2.42, 2.84, 0.17, 0.17, bevel=0.03)
    add_beam(parts, 'BoomTip', 'SteelDark', 2.06, 2.53, 2.50, 2.91, 0.11, 0.11, bevel=0.02)
    add_beam(parts, 'BoomStripe', 'LetterWhite', 0.80, 1.57, 1.60, 2.26, 0.176, 0.045, bevel=0.0)
    add_prism_x(parts, 'BoomPulley', 'SteelDark', 0.0, 2.40, 2.83, 0.15, 0.14, n=10)
    add_prism_x(parts, 'BoomPulleyHub', 'ChromeTrim', 0.0, 2.40, 2.83, 0.06, 0.20, n=8)

    # гидроцилиндр подъёма стрелы: опора на настиле -> шток упирается в низ стрелы
    add_box(parts, 'HydMount', 'SteelDark', (0.0, 1.40, 1.18), (0.28, 0.28, 0.10), bevel=0.02)
    add_beam(parts, 'HydBarrel', 'SteelDark', 1.40, 1.21, 1.62, 1.68, 0.075, 0.075, bevel=0.02)
    add_beam(parts, 'HydRod', 'ChromeTrim', 1.62, 1.66, 1.96, 2.24, 0.045, 0.045, bevel=0.0)

    # трос от шкива к поперечине
    add_beam(parts, 'Cable', 'TrimDark', 2.40, 2.78, 2.94, 1.77, 0.022, 0.022)
    add_box(parts, 'SpreaderBar', 'SteelDark', (0.0, 2.94, 1.72), (1.90, 0.10, 0.10), bevel=0.025)
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_box(parts, 'SpreaderEnd_' + tag, 'TrimDark', (side * 0.94, 2.94, 1.72), (0.12, 0.15, 0.15), bevel=0.03)
        add_beam(parts, 'Chain_' + tag, 'SteelDark', 2.94, 1.68, 3.04, 1.22, 0.025, 0.025, xc=side * 0.86)
        add_box(parts, 'Hook_' + tag, 'TrimDark', (side * 0.80, 3.05, 1.17), (0.07, 0.07, 0.12), bevel=0.02)

    # два запасных колеса, стоящих на настиле за кабиной
    for i, sx in enumerate((-0.46, 0.46)):
        add_prism_y(parts, 'Spare%d_Tire' % i, 'TireBlack', sx, 0.14, 1.50, 0.37, 0.26, n=12, bevel=0.02)
        add_prism_y(parts, 'Spare%d_Rim' % i, 'RimSilver', sx, 0.005, 1.50, 0.215, 0.035, n=12)
        add_prism_y(parts, 'Spare%d_Ring' % i, 'RimSteelDark', sx, -0.010, 1.50, 0.150, 0.025, n=10)
        add_prism_y(parts, 'Spare%d_Cap' % i, 'ChromeTrim', sx, -0.022, 1.50, 0.070, 0.02, n=8)
    add_box(parts, 'SpareRack', 'SteelDark', (0.0, 0.30, 1.50), (1.84, 0.08, 0.08), bevel=0.01)

    # ---------------------------------------------------------------- колёса
    wheels = (('FL', 1.0, AXLE_FRONT_Y), ('FR', -1.0, AXLE_FRONT_Y),
              ('RL', 1.0, AXLE_REAR_Y), ('RR', -1.0, AXLE_REAR_Y))
    outer = WHEEL_X + TIRE_W / 2.0
    for tag, side, y in wheels:
        wx = side * WHEEL_X
        add_hex_prism_x(parts, 'Wheel_' + tag + '_Tire', 'TireBlack',
                        wx, y, WHEEL_Z, WHEEL_R, TIRE_W)
        add_hex_prism_x(parts, 'Wheel_' + tag + '_Rim', 'RimSilver',
                        side * (outer + 0.008), y, WHEEL_Z, HUB_R, 0.022)
        add_hex_prism_x(parts, 'Wheel_' + tag + '_Ring', 'RimSteelDark',
                        side * (outer + 0.024), y, WHEEL_Z, HUB_RING_R, 0.016)
        add_hex_prism_x(parts, 'Wheel_' + tag + '_Cap', 'ChromeTrim',
                        side * (outer + 0.036), y, WHEEL_Z, HUB_CAP_R, 0.018)
        for k in range(6):
            ang = math.radians(60.0 * k + 30.0)
            by = y + 0.215 * math.cos(ang)
            bz = WHEEL_Z + 0.215 * math.sin(ang)
            add_prism_x(parts, 'Wheel_%s_Bolt%d' % (tag, k), 'SteelDark',
                        side * (outer + 0.030), by, bz, 0.036, 0.02, n=6)

    return parts

PARTS = build_car_parts()

# Боковые надписи: (имя, текст, материал, x-плоскость, y-центр, z-низ,
# ширина, высота, наклон, интервал, жирность).
X_SIDE = CX_BOX + 0.018
LIVERY_TEXT = [
    # POLICE крупно на двери кабины (передняя часть двери, впереди значка)
    ('Text_PoliceDoor', 'POLICE', 'LetterWhite', CAB_SIDE,
     -1.69, 1.32, 0.58, 0.15, 0.0, 1.0, 0.028),
    # POLICE на борту кузова
    ('Text_PoliceBed', 'POLICE', 'LetterWhite', X_SIDE,
     -0.55, 1.32, 0.74, 0.135, 0.0, 1.0, 0.028),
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


_BODY_BVH = None


def _get_body_bvh():
    """BVH по геометрии кузова: для прибивки плоских декалей к поверхности."""
    global _BODY_BVH
    if _BODY_BVH is None:
        from mathutils.bvhtree import BVHTree
        verts = []
        faces = []
        for p in PARTS:
            base = len(verts)
            verts.extend(p['verts'])
            for f in p['faces']:
                faces.append(tuple(base + i for i in f))
        _BODY_BVH = BVHTree.FromPolygons(verts, faces)
    return _BODY_BVH


def _project_decal(obj, direction, lift=0.004, probe=0.6):
    """Прибить плоский декаль (меш-надпись) к поверхности кузова:
    каждый уголок проецируется по лучу на ближайшую грань и приподнимается
    на lift по нормали грани. Неровности/скаты кузова повторяются точно."""
    d = mathutils.Vector(direction).normalized()
    back = -d
    bvh = _get_body_bvh()
    mesh = obj.data
    hits = 0
    for v in mesh.vertices:
        origin = v.co + d * probe
        loc, nrm, _idx, _dist = bvh.ray_cast(origin, back, probe * 2.0)
        if loc is None:
            continue
        if nrm.dot(d) < 0.0:
            nrm = -nrm
        p = loc + nrm * lift
        v.co = p
        hits += 1
    if hits:
        mesh.update()
    return hits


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
        cu.resolution_u = 2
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

    _project_decal(obj, (side, 0.0, 0.0))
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
        cu.resolution_u = 2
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

    _project_decal(obj, (0.0, -1.0, 0.0))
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
        cu.resolution_u = 2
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

    _project_decal(obj, (0.0, 1.0, 0.0))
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


def _make_top_text_mesh(name, text, mat_key, materials, y_center, z_center,
                        target_w, target_h, tilt, shear=0.0, fatten=0.02,
                        space=1.0, parent=None):
    """Надпись на капоте (лицом вверх-вперёд), строка вдоль +X."""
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
        cu.resolution_u = 2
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

    ct, st = math.cos(tilt), math.sin(tilt)
    ex = (1.0, 0.0, 0.0)
    ey = (0.0, ct, st)
    ez = (0.0, -st, ct)
    origin = (0.0, y_center - ct * target_h / 2.0, z_center - st * target_h / 2.0)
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

    _project_decal(obj, (0.0, 0.0, 1.0))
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
    # POLICE на заднем борту (синий)
    objs.append(_make_rear_text_mesh(
        'RearText_Police', 'POLICE', 'LetterWhite', materials,
        BOX_Y1 + 0.005, 0.0, 1.30, 0.82, 0.13, shear=0.0, fatten=0.035,
        space=1.0, parent=parent))
    # номер на переднем номере (тёмный)
    objs.append(_make_front_text_mesh(
        'FrontPlateText', 'POLICE', 'PlateInk', materials,
        -4.012, 0.0, 0.86, 0.29, 0.06, shear=0.0, fatten=0.015,
        space=1.0, parent=parent))
    # номер на заднем номере
    objs.append(_make_rear_text_mesh(
        'RearPlateText', 'POLICE', 'PlateInk', materials,
        BOX_Y1 + 0.205, 0.0, 0.80, 0.29, 0.058, shear=0.0, fatten=0.012,
        space=1.0, parent=parent))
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

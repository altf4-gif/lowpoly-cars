# -*- coding: utf-8 -*-
"""Low-poly полицейский мотоцикл (Harley-Davidson Road King–типа, v37).

Белый touring-мотоцикл в стиле NYPD: белый обтекатель-«батвинг» с тёмной
надписью POLICE и высоким тёмным ветровиком, хромовая фара с синим (справа)
и красным (слева) проблесковыми огнями и янтарными поворотниками, белый бак с
щитом-печатью NYPD, белое переднее крыло, чёрные жёсткие кофры с белой
надписью POLICE и хромовыми дугами, чёрный задний кофр с синим/красным
фонарями, чёрное седло, хромовый V-twin (цилиндры с рёбрами, круглая
крышка воздухоочистителя, первичная крышка), двойной хромовый выхлоп,
хромовые вилки, руль с зеркалами и подножками, 6-гранные колёса серии.

Длина ~2.2 м, ширина ~0.9 м, высота ~1.62 м (по ветровику), колёса R=0.34 м.
Запуск: Blender → Scripting → New → вставить → Run Script.
Рендер: render_v37.png рядом со скриптом (1200×800, EEVEE, AgX).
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
    'RimSilver':      ('#C2C7CC', 0.45, 0.35),
    'RimSteelDark':   ('#3A4048', 0.60, 0.20),
    'WinFrame':       ('#9AA0A6', 0.65, 0.10),
    'PlateWhite':     ('#EDEDE6', 0.72, 0.0),
    'PlateInk':       ('#23262E', 0.80, 0.0),
}

GROUND_HEX = '#5C8249'
BAND_HEX = '#628651'

RENDER_W, RENDER_H = 1200, 800          # 3:2
RENDER_NAME = 'render_v37.png'

# --- камера: ортография, 3/4 сверху, нос вправо-вниз ---
CAM_AZIMUTH_DEG = -45.0
CAM_ELEVATION_DEG = 33.0
CAM_TARGET = (0.0, 0.0, 0.80)
CAM_DISTANCE = 14.0
CAM_FILL = 0.80
SUN_STRENGTH = 4.2
SUN_ANGLE_DEG = 1.4
WORLD_RGB = (0.42, 0.46, 0.54)
WORLD_STRENGTH = 0.48
VIEW_EXPOSURE = 0.50

# --- размеры мотоцикла (метры; длина вдоль Y, перед = -Y, вверх = +Z) ---
WHEEL_R = 0.34
WHEEL_X = 0.0
WHEEL_Z = WHEEL_R * math.sin(math.radians(60.0))   # 0.294
TIRE_W = 0.13
AXLE_FRONT_Y = -0.78
AXLE_REAR_Y = 0.82
BODY_STATIONS = [(0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)]  # не используется

# --- станции: (y, zb, wb, zm, wm, zl, wl, zt, wt) ---
TANK_STATIONS = [
    (-0.56, 0.74, 0.16, 0.80, 0.28, 0.88, 0.24, 0.92, 0.12),
    (-0.30, 0.68, 0.20, 0.78, 0.40, 0.94, 0.34, 1.00, 0.16),
    (-0.02, 0.62, 0.22, 0.74, 0.42, 0.92, 0.34, 0.98, 0.16),
    ( 0.18, 0.62, 0.18, 0.72, 0.34, 0.84, 0.26, 0.90, 0.12),
]
FAIRING_STATIONS = [
    (-0.80, 0.90, 0.26, 1.00, 0.50, 1.14, 0.58, 1.24, 0.40),
    (-0.64, 0.88, 0.30, 1.00, 0.56, 1.16, 0.64, 1.28, 0.42),
    (-0.48, 0.90, 0.26, 1.02, 0.46, 1.14, 0.52, 1.24, 0.32),
]
FENDER_F_STATIONS = [
    (-1.05, 0.55, 0.15, 0.60, 0.23, 0.64, 0.21, 0.66, 0.11),
    (-0.78, 0.55, 0.19, 0.63, 0.26, 0.69, 0.24, 0.71, 0.13),
    (-0.52, 0.55, 0.17, 0.61, 0.24, 0.65, 0.22, 0.67, 0.11),
]
FENDER_R_STATIONS = [
    (0.44, 0.56, 0.20, 0.60, 0.26, 0.68, 0.26, 0.72, 0.18),
    (0.82, 0.56, 0.20, 0.62, 0.26, 0.72, 0.26, 0.76, 0.18),
    (1.12, 0.58, 0.18, 0.64, 0.24, 0.70, 0.24, 0.74, 0.16),
]

SIDEBAG_Y = 0.72
SIDEBAG_Z = 0.68
SIDEBAG_X = 0.315
SIDEBAG_HW = 0.11
SIDEBAG_HD = 0.24
SIDEBAG_HH = 0.18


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


def add_slab_quad(parts, name, mat, pts, normal_hint, thickness=0.028,
                  bevel=0.010):
    """Объёмное стекло-плита: плоский многоугольник pts, выдавленный
    внутрь (против normal_hint) на толщину thickness; лицевая грань остаётся
    на исходной плоскости, кромки скруглены фаской для блика."""
    if _newell_orient(pts, normal_hint) < 0.0:
        pts = list(reversed(pts))
    m = len(pts)
    nx = ny = nz = 0.0
    for i in range(m):
        x1, y1, z1 = pts[i]
        x2, y2, z2 = pts[(i + 1) % m]
        nx += (y1 - y2) * (z1 + z2)
        ny += (z1 - z2) * (x1 + x2)
        nz += (x1 - x2) * (y1 + y2)
    nl = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
    nx, ny, nz = nx / nl, ny / nl, nz / nl
    front = [tuple(p) for p in pts]
    back = [(q[0] - nx * thickness, q[1] - ny * thickness,
             q[2] - nz * thickness) for q in pts]
    verts = front + back
    faces = [tuple(range(m)), tuple(range(2 * m - 1, m - 1, -1))]
    for i in range(m):
        j = (i + 1) % m
        faces.append((i, j, j + m, i + m))
    _add_part(parts, name, mat, verts, faces, closed=True, bevel=bevel)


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


HOOD_BULGE_Z = [(-1.98, 1.945), (-1.60, 2.055),
                 (-1.10, 2.085), (-0.98, 2.090)]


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


def add_badge(parts, name, side, x_plane, cy, cz, w, h, off=0.008):
    """Щит-печать NYPD накладкой на боковине: золото/синий/золото/синий."""
    add_flat_yz_poly(parts, name + '_Rim', 'BadgeGold', side,
                     _shield_pts(cy, cz, w, h), lambda z: x_plane, offset=off)
    add_flat_yz_poly(parts, name + '_Field', 'BadgeNavy', side,
                     _shield_pts(cy, cz, w * 0.80, h * 0.84, dz=-h * 0.02),
                     lambda z: x_plane, offset=off + 0.003)
    add_flat_yz_poly(parts, name + '_Seal', 'BadgeGold', side,
                     _circle_pts(cy, cz - h * 0.02, w * 0.30, 10),
                     lambda z: x_plane, offset=off + 0.006)
    add_flat_yz_poly(parts, name + '_Core', 'BadgeNavy', side,
                     _star_pts(cy, cz - h * 0.02, w * 0.22, 5, inner=0.45),
                     lambda z: x_plane, offset=off + 0.009)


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


def add_arch_van(parts, name, side, ay, x_plane, z_bot, z_top, half=0.52):
    """Тёмный проём колёсной арки фургона с кантом TrimDark."""
    def shape(h, zt):
        hh = zt - z_bot
        return [
            (ay - h, z_bot),
            (ay - h * 0.93, z_bot + hh * 0.62),
            (ay - h * 0.58, z_bot + hh * 0.94),
            (ay, zt),
            (ay + h * 0.58, z_bot + hh * 0.94),
            (ay + h * 0.93, z_bot + hh * 0.62),
            (ay + h, z_bot),
        ]
    add_flat_yz_poly(parts, name + '_Lip', 'TrimDark', side,
                     shape(half + 0.05, z_top + 0.045),
                     lambda z: x_plane, offset=0.006)
    add_flat_yz_poly(parts, name, 'WheelWell', side,
                     shape(half, z_top), lambda z: x_plane, offset=0.010)


def _van_hood_z(y):
    pts = [(-2.95, 1.24), (-2.55, 1.32), (-2.05, 1.38)]
    if y <= pts[0][0]:
        return pts[0][1]
    for k in range(len(pts) - 1):
        y0, z0 = pts[k]
        y1, z1 = pts[k + 1]
        if y <= y1:
            t = (y - y0) / (y1 - y0)
            return z0 + (z1 - z0) * t
    return pts[-1][1]


def build_car_parts():
    parts = []

    # ---------------------------------------------------------------- колёса (6-гранные, серия)
    for tag, ay in (('F', AXLE_FRONT_Y), ('R', AXLE_REAR_Y)):
        add_hex_prism_x(parts, 'Wheel_' + tag + '_Tire', 'TireBlack',
                        0.0, ay, WHEEL_Z, WHEEL_R, TIRE_W)
        add_hex_prism_x(parts, 'Wheel_' + tag + '_Ring', 'TrimDark',
                        0.0, ay, WHEEL_Z, 0.250, TIRE_W + 0.004)
        add_hex_prism_x(parts, 'Wheel_' + tag + '_Rim', 'RimSilver',
                        0.0, ay, WHEEL_Z, 0.200, TIRE_W + 0.010)
        add_hex_prism_x(parts, 'Wheel_' + tag + '_Hub', 'ChromeTrim',
                        0.0, ay, WHEEL_Z, 0.072, TIRE_W + 0.024)
        # тормозной диск-накладка с видимой стороны
        add_hex_prism_x(parts, 'Wheel_' + tag + '_Disc', 'SteelDark',
                        -0.072, ay, WHEEL_Z, 0.150, 0.012)
    add_prism_x(parts, 'Axle_F', 'TrimDark', 0.0, AXLE_FRONT_Y, WHEEL_Z,
                0.045, 0.32, n=8)
    add_prism_x(parts, 'Axle_R', 'TrimDark', 0.0, AXLE_REAR_Y, WHEEL_Z,
                0.045, 0.32, n=8)

    # ---------------------------------------------------------------- рама
    add_box(parts, 'FrameBackbone', 'TrimDark', (0.0, -0.08, 0.64),
            (0.16, 0.92, 0.16), bevel=0.03)
    add_box(parts, 'SteeringHead', 'TrimDark', (0.0, -0.60, 0.90),
            (0.10, 0.14, 0.32), bevel=0.02)
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        # вилки: хромовая стойка + серебристый слайдер до оси
        add_rot_box(parts, 'ForkUpper_' + tag, 'ChromeTrim',
                    side * 0.105, -0.58, 0.95, math.radians(-107.0),
                    0.0, 0.686, 0.028, 0.028)
        add_rot_box(parts, 'ForkLower_' + tag, 'RimSilver',
                    side * 0.105, -0.58, 0.95, math.radians(-107.0),
                    0.42, 0.686, 0.036, 0.036)
        # маятник и амортизаторы
        add_box(parts, 'Swingarm_' + tag, 'TrimDark',
                (side * 0.115, 0.55, 0.34), (0.04, 0.58, 0.07), bevel=0.012)
        add_rot_box(parts, 'Shock_' + tag, 'ChromeTrim',
                    side * 0.145, 0.70, 0.66, math.radians(-73.3),
                    0.0, 0.313, 0.025, 0.022)
        # дуга-крэшбар перед двигателем
        add_rot_box(parts, 'CrashBar_' + tag, 'ChromeTrim',
                    side * 0.30, -0.44, 0.66, math.radians(-68.8),
                    0.0, 0.386, 0.024, 0.022)

    # ---------------------------------------------------------------- двигатель
    add_box(parts, 'Engine_Crankcase', 'TrimDark', (0.0, 0.02, 0.48),
            (0.34, 0.44, 0.30), bevel=0.03)
    # V-twin: цилиндры с рёбрами охлаждения
    add_box(parts, 'Engine_Cyl', 'RimSilver', (0.0, -0.27, 0.62),
            (0.22, 0.18, 0.22), bevel=0.02)
    for fi, fz in enumerate((0.55, 0.61, 0.67, 0.72)):
        add_box(parts, 'Engine_Fin_%d' % fi, 'TrimDark',
                (0.0, -0.27, fz), (0.245, 0.195, 0.016))
    # первичная крышка и круглая крышка воздухоочистителя (видимая сторона -X)
    add_prism_x(parts, 'Engine_Primary', 'ChromeTrim',
                -0.19, 0.06, 0.44, 0.135, 0.045, n=10)
    add_prism_x(parts, 'Engine_PrimaryCap', 'TrimDark',
                -0.216, 0.06, 0.44, 0.055, 0.016, n=8)
    add_prism_x(parts, 'Engine_AirCleaner', 'ChromeTrim',
                -0.195, -0.13, 0.66, 0.105, 0.050, n=10)
    add_prism_x(parts, 'Engine_AirCap', 'TrimDark',
                -0.224, -0.13, 0.66, 0.050, 0.016, n=8)
    # выхлоп: двойной хромовый, по трубе и глушителю на сторону
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_prism_y(parts, 'Exhaust_Header_' + tag, 'ChromeTrim',
                    side * 0.215, 0.00, 0.36, 0.034, 0.52, n=8)
        add_prism_y(parts, 'Exhaust_Muffler_' + tag, 'ChromeTrim',
                    side * 0.235, 0.62, 0.34, 0.056, 0.60, n=8)
        add_prism_y(parts, 'Exhaust_Tip_' + tag, 'TrimDark',
                    side * 0.235, 0.935, 0.34, 0.036, 0.03, n=8)
        # подножка водителя (тёмная с хром-полосой)
        add_box(parts, 'Footboard_' + tag, 'TrimDark',
                (side * 0.265, 0.14, 0.305), (0.15, 0.28, 0.035), bevel=0.01)
        add_box(parts, 'FootboardTrim_' + tag, 'ChromeTrim',
                (side * 0.265, 0.14, 0.285), (0.155, 0.285, 0.016))

    # ---------------------------------------------------------------- бак
    add_loft(parts, 'FuelTank', 'BodyWhite', TANK_STATIONS, bevel=0.02)
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_badge(parts, 'TankBadge_' + tag, side, 0.193,
                  -0.26, 0.84, 0.14, 0.18, off=0.004)
    add_box(parts, 'TankCap', 'ChromeTrim', (0.0, -0.28, 0.985),
            (0.075, 0.075, 0.02), bevel=0.012)

    # ---------------------------------------------------------------- седло
    add_loft(parts, 'Seat', 'TrimDark', [
        (0.12, 0.84, 0.22, 0.88, 0.28, 0.92, 0.26, 0.94, 0.18),
        (0.38, 0.84, 0.26, 0.88, 0.34, 0.92, 0.32, 0.94, 0.24),
        (0.80, 0.88, 0.26, 0.94, 0.34, 0.98, 0.32, 1.00, 0.24),
    ], bevel=0.03)

    # ---------------------------------------------------------------- заднее крыло и кофры
    add_loft(parts, 'RearFender', 'BodyBlack', FENDER_R_STATIONS, bevel=0.02)
    add_box(parts, 'TailLight', 'TailRed', (0.0, 1.135, 0.705),
            (0.16, 0.03, 0.06), bevel=0.012)
    add_box(parts, 'RearPlate', 'PlateWhite', (0.0, 1.145, 0.60),
            (0.20, 0.02, 0.10), bevel=0.006)
    add_box(parts, 'RearBumper', 'ChromeTrim', (0.0, 1.13, 0.54),
            (0.24, 0.02, 0.025), bevel=0.008)

    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        bx = side * SIDEBAG_X
        add_box(parts, 'Saddlebag_' + tag, 'BodyBlack',
                (bx, SIDEBAG_Y, SIDEBAG_Z),
                (SIDEBAG_HW * 2.0, SIDEBAG_HD * 2.0, SIDEBAG_HH * 2.0),
                bevel=0.035)
        # крышка кофра (шов + чуть выступающая верхняя кромка)
        add_box(parts, 'SaddlebagLid_' + tag, 'TrimDark',
                (bx, SIDEBAG_Y, SIDEBAG_Z + 0.095),
                (SIDEBAG_HW * 2.0 + 0.012, SIDEBAG_HD * 2.0 + 0.012, 0.05),
                bevel=0.02)
        # хромовые дуги вокруг кофра
        ox = side * (SIDEBAG_X + SIDEBAG_HW + 0.012)
        add_box(parts, 'BagRailTop_' + tag, 'ChromeTrim',
                (ox, SIDEBAG_Y, SIDEBAG_Z + 0.14),
                (0.022, 0.46, 0.022), bevel=0.008)
        add_box(parts, 'BagRailBot_' + tag, 'ChromeTrim',
                (ox, SIDEBAG_Y, SIDEBAG_Z - 0.14),
                (0.022, 0.46, 0.022), bevel=0.008)
        add_box(parts, 'BagRailF_' + tag, 'ChromeTrim',
                (ox, SIDEBAG_Y - 0.22, SIDEBAG_Z),
                (0.022, 0.022, 0.30), bevel=0.008)
        add_box(parts, 'BagRailR_' + tag, 'ChromeTrim',
                (ox, SIDEBAG_Y + 0.22, SIDEBAG_Z),
                (0.022, 0.022, 0.30), bevel=0.008)
        # красный катафот над надписью
        add_box(parts, 'BagReflector_' + tag, 'TailRed',
                (side * (SIDEBAG_X + SIDEBAG_HW + 0.004), SIDEBAG_Y + 0.12,
                 SIDEBAG_Z + 0.085), (0.012, 0.13, 0.035))

    # ---------------------------------------------------------------- задний кофр
    add_box(parts, 'TrunkRack', 'ChromeTrim', (0.0, 0.99, 0.915),
            (0.38, 0.36, 0.035), bevel=0.01)
    add_box(parts, 'Trunk', 'BodyBlack', (0.0, 0.99, 1.065),
            (0.42, 0.36, 0.27), bevel=0.05)
    add_box(parts, 'TrunkSeam', 'TrimDark', (0.0, 0.99, 1.115),
            (0.432, 0.372, 0.016))
    add_box(parts, 'TrunkLightBlue', 'LightBlue', (-0.095, 1.176, 1.065),
            (0.10, 0.02, 0.05), bevel=0.008)
    add_box(parts, 'TrunkLightRed', 'TailRed', (0.10, 1.176, 1.065),
            (0.08, 0.02, 0.05), bevel=0.008)

    # ---------------------------------------------------------------- переднее крыло
    add_loft(parts, 'FrontFender', 'BodyWhite', FENDER_F_STATIONS, bevel=0.02)
    add_box(parts, 'FenderMarker', 'Amber', (0.0, -1.054, 0.630),
            (0.07, 0.02, 0.035), bevel=0.008)
    add_box(parts, 'FenderTrim', 'ChromeTrim', (0.0, -1.058, 0.590),
            (0.17, 0.02, 0.02), bevel=0.008)

    # ---------------------------------------------------------------- обтекатель и ветровик
    add_loft(parts, 'Fairing', 'BodyWhite', FAIRING_STATIONS, bevel=0.03)
    add_slab_quad(parts, 'Windshield', 'GlassWindshield',
                  [(-0.26, -0.675, 1.215), (0.26, -0.675, 1.215),
                   (0.20, -0.49, 1.47), (-0.20, -0.49, 1.47)],
                  (0.0, -0.6, 0.8), thickness=0.028, bevel=0.012)

    # фара и проблесковые/поворотники
    add_prism_y(parts, 'HeadlightBezel', 'ChromeTrim',
                0.0, -0.805, 1.02, 0.108, 0.055, n=12)
    add_prism_y(parts, 'HeadlightLens', 'HeadlightCream',
                0.0, -0.838, 1.02, 0.082, 0.020, n=12)
    for side, tag, lens in ((-1.0, 'Blue', 'LightBlue'), (1.0, 'Red', 'LightRed')):
        add_prism_y(parts, 'AuxBezel_' + tag, 'ChromeTrim',
                    side * 0.255, -0.775, 1.085, 0.054, 0.055, n=10)
        add_prism_y(parts, 'AuxLens_' + tag, lens,
                    side * 0.255, -0.808, 1.085, 0.042, 0.018, n=10)
        add_prism_y(parts, 'TurnBezel_' + tag, 'ChromeTrim',
                    side * 0.335, -0.705, 0.935, 0.052, 0.05, n=10)
        add_prism_y(parts, 'TurnLens_' + tag, 'Amber',
                    side * 0.335, -0.735, 0.935, 0.042, 0.03, n=10)

    # ---------------------------------------------------------------- руль и зеркала
    add_box(parts, 'Handlebar', 'ChromeTrim', (0.0, -0.47, 1.17),
            (0.66, 0.035, 0.035), bevel=0.012)
    add_box(parts, 'HandlebarRiser', 'ChromeTrim', (0.0, -0.50, 1.11),
            (0.09, 0.06, 0.09), bevel=0.02)
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_box(parts, 'Grip_' + tag, 'TrimDark',
                (side * 0.305, -0.47, 1.17), (0.11, 0.05, 0.05), bevel=0.015)
        add_box(parts, 'Lever_' + tag, 'ChromeTrim',
                (side * 0.27, -0.515, 1.165), (0.15, 0.02, 0.016), bevel=0.006)
        add_box(parts, 'MirrorStem_' + tag, 'ChromeTrim',
                (side * 0.255, -0.495, 1.24), (0.022, 0.022, 0.13), bevel=0.008)
        add_box(parts, 'MirrorHead_' + tag, 'ChromeTrim',
                (side * 0.315, -0.495, 1.325), (0.14, 0.035, 0.09), bevel=0.03)
        add_box(parts, 'MirrorGlass_' + tag, 'MirrorGlass',
                (side * 0.315, -0.472, 1.325), (0.11, 0.012, 0.062))

    return parts


PARTS = build_car_parts()

# Боковые надписи: (имя, текст, материал, x-плоскость, y-центр, z-низ,
# ширина, высота, наклон, интервал, жирность).
X_SIDE = SIDEBAG_X + SIDEBAG_HW + 0.010
LIVERY_TEXT = [
    # POLICE белым на внешней стороне обоих кофров
    ('Text_Police', 'POLICE', 'LetterWhite', X_SIDE,
     0.72, 0.64, 0.33, 0.105, 0.0, 1.0, 0.028),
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
    # POLICE тёмным на передней плоскости белого обтекателя (как на референсе)
    objs.append(_make_front_text_mesh(
        'FrontText_POLICE', 'POLICE', 'PlateInk', materials,
        -0.814, 0.0, 1.168, 0.36, 0.072, shear=0.0, fatten=0.022,
        space=1.0, parent=parent))
    # NYPD на заднем номере
    objs.append(_make_rear_text_mesh(
        'RearPlateText', 'NYPD', 'PlateInk', materials,
        1.159, 0.0, 0.598, 0.15, 0.050, shear=0.06, fatten=0.014,
        space=0.96, parent=parent))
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

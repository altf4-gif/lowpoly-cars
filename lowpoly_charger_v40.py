# -*- coding: utf-8 -*-
"""
Low-poly Dodge Charger Police (чёрный полицейский седан с белыми дверями) — v40.
Стиль серии: плоские накладки на гранях, реальный свет (Sun + холодный World),
оливковый фон, ортокамера 3/4 сверху (1200×800, EEVEE, AgX Medium High Contrast).

По референсу:
- низкий широкий седан 5.04 × 1.90 × 1.47 м, база 3.05 м, целиком чёрный;
- белая панель обеих боковых дверей с чёрными надписями POLICE и PROTECT & SERVE;
- белое 911 на задней четверти и на переднем бампере (по обе стороны решётки);
- матовое тёмно-серое POLICE на капоте;
- узкая чёрная решётка, тёмные фары с белой LED-полосой, нижний воздухозаборник;
- кенгурятник (push bar) с высокими стойками и боковыми «крыльями»;
- две круглые «фары-прожектора» на стойках A по бокам лобового;
- низкопрофильная световая балка на крыше (синий–белый–красный–белый–синий);
- спойлер на крышке багажника, красно-чёрная корма, номер 911;
- колёса: чёрные шины, тёмные стальные диски с маленьким хромированным колпачком.

Запуск: Blender → Scripting → Run Script (или blender -b -P файл).
Рендер: render_v40.png рядом со скриптом.
"""

import math
import os

# ============================================================================
#  ЧАСТЬ 1. ГЕОМЕТРИЯ (чистый Python, без bpy — для проверки/превью)
# ============================================================================

MATERIALS = {
    'BodyBlack':      ('#16181E', 0.72, 0.0),
    'BodyWhite':      ('#ECE9E2', 0.84, 0.0),
    'LetterWhite':    ('#F3F1EB', 0.80, 0.0),
    'LetterBlack':    ('#13151A', 0.86, 0.0),
    'HoodInk':        ('#2B2F37', 0.88, 0.0),
    'LightBlue':      ('#2B57E8', 0.35, 0.0),
    'LightRed':       ('#D02B2B', 0.35, 0.0),
    'LightWhite':     ('#E9EEF4', 0.35, 0.0),
    'GlassSide':      ('#1E2B40', 0.72, 0.0),
    'GlassRear':      ('#1A2538', 0.74, 0.0),
    'GlassWindshield': ('#263850', 0.66, 0.0),
    'GrilleDark':     ('#1D2026', 0.86, 0.0),
    'GrilleBar':      ('#3D434E', 0.65, 0.0),
    'TireBlack':      ('#131318', 0.92, 0.0),
    'RimDark':        ('#1F2228', 0.75, 0.0),
    'ChromeTrim':     ('#C9CDD3', 0.45, 0.0),
    'HubDark':        ('#5A5E66', 0.80, 0.0),
    'TrimDark':       ('#15171C', 0.85, 0.0),
    'WheelWell':      ('#1B1E24', 0.92, 0.0),
    'BumperGray':     ('#BEC2C6', 0.78, 0.0),
    'HeadlightCream': ('#CBD5DC', 0.62, 0.0),
    'HeadlightDark':  ('#242A33', 0.55, 0.0),
    'TailRed':        ('#B3302A', 0.75, 0.0),
    'Amber':          ('#DE8A2E', 0.75, 0.0),
    'MirrorGlass':    ('#9FB2C6', 0.35, 0.0),
    'PlateWhite':     ('#EDEDE6', 0.72, 0.0),
    'PlateInk':       ('#23262E', 0.80, 0.0),
}

GROUND_HEX = '#5C8249'
BAND_HEX = '#628651'

RENDER_W, RENDER_H = 1200, 800          # 3:2
RENDER_NAME = 'render_v40.png'

# --- камера: ортография, 3/4 сверху, нос вправо-вниз ---
CAM_AZIMUTH_DEG = -45.0
CAM_ELEVATION_DEG = 33.0
CAM_TARGET = (0.0, 0.0, 0.72)
CAM_DISTANCE = 14.0
CAM_FILL = 0.86
SUN_STRENGTH = 4.2
SUN_ANGLE_DEG = 1.4
WORLD_RGB = (0.42, 0.46, 0.54)
WORLD_STRENGTH = 0.52
VIEW_EXPOSURE = 0.50

# --- размеры седана (метры; длина вдоль Y, перед = -Y, вверх = +Z) ---
# Поперечные сечения: (y, z_bottom, w_bottom, z_mid, w_mid, z_belt, w_belt, z_top, w_top)
BODY_STATIONS = [
    (-2.52, 0.34, 1.50, 0.46, 1.76, 0.62, 1.82, 0.80, 1.66),  # нос (торец решётки)
    (-2.40, 0.28, 1.68, 0.50, 1.88, 0.72, 1.90, 0.88, 1.74),  # кромка бампера
    (-2.12, 0.26, 1.78, 0.52, 1.90, 0.78, 1.90, 0.94, 1.78),  # край капота
    (-0.98, 0.26, 1.78, 0.52, 1.90, 0.84, 1.90, 1.00, 1.80),  # база лобового (жабо)
    (-0.18, 0.26, 1.78, 0.52, 1.90, 0.86, 1.90, 1.455, 1.48), # перед крыши
    ( 0.96, 0.26, 1.78, 0.52, 1.90, 0.88, 1.90, 1.465, 1.44), # зад крыши
    ( 1.82, 0.28, 1.76, 0.52, 1.88, 0.94, 1.88, 1.04, 1.68),  # низ заднего стекла
    ( 2.42, 0.32, 1.68, 0.50, 1.82, 0.88, 1.82, 1.01, 1.60),  # кромка багажника
    ( 2.52, 0.38, 1.54, 0.48, 1.70, 0.80, 1.72, 0.90, 1.48),  # корма (торец)
]

WHEEL_R = 0.355
WHEEL_Z = WHEEL_R * math.sin(math.radians(60.0))   # 0.307
WHEEL_X = 0.805                        # наружная грань шины 0.940
TIRE_WIDTH = 0.270
RIM_R = 0.212
RIM_X = 0.958
RIM_W = 0.046
CAP_R = 0.064
CAP_X = 0.990
CAP_W = 0.022
AXLE_FRONT_Y = -1.60
AXLE_REAR_Y = 1.45

# --- стёкла: плоские накладки на гранях кузова ---
# Лобовое: грань S3→S4, низ на жабо (z=1.00, y=-0.98), верх у крыши (z=1.455, y=-0.18).
WS_BL, WS_BR = (-0.80, -0.975, 1.005), (0.80, -0.975, 1.005)
WS_TL, WS_TR = (-0.68, -0.185, 1.455), (0.68, -0.185, 1.455)
# Заднее: грань S5→S6, низ (z=1.04, y=1.82), верх у крыши (z=1.465, y=0.96).
RG_BL, RG_BR = (-0.74, 1.815, 1.050), (0.74, 1.815, 1.050)
RG_TL, RG_TR = (-0.61, 0.975, 1.460), (0.61, 0.975, 1.460)

# Боковые стёкла (y, z) на плоскости боковины кабины flank_x(z):
# передняя дверь и задняя дверь; окно задней четверти лежит на наклонной
# грани C-стойки (S5→S6) и строится отдельно по её параметрам (s, t).
SIDE_GLASS_FRONT = [(-0.90, 1.005), (0.02, 1.005), (0.02, 1.405), (-0.24, 1.405)]
SIDE_GLASS_MID = [(0.10, 1.005), (0.80, 1.005), (0.80, 1.405), (0.10, 1.405)]

# Грань C-стойки (стык станций 5→6): пояс→крыша, билинейная поверхность.
CP_BELT_A = (0.95, 0.96, 0.88)     # S5 пояс
CP_BELT_B = (0.94, 1.82, 0.94)     # S6 пояс
CP_TOP_A = (0.72, 0.96, 1.465)     # S5 верх
CP_TOP_B = (0.84, 1.82, 1.04)      # S6 верх

BODY_SIDE_KNEE_Z = 0.52
BODY_BELT_Z = 0.86


def hood_z(y):
    """Высота плоскости капота (между станцией S2 и S3)."""
    return 0.94 + (y + 2.12) * ((1.00 - 0.94) / (-0.98 + 2.12))


def body_side_x(z):
    """X боковины кузова на высоте z (низ 0.89→0.95 к перегибу 0.52, выше — 0.95)."""
    if z <= BODY_SIDE_KNEE_Z:
        t = max(0.0, min(1.0, (z - 0.26) / (BODY_SIDE_KNEE_Z - 0.26)))
        return 0.89 + 0.06 * t
    return 0.95


def flank_x(z):
    """X наклонной боковины кабины (tumblehome) для боковых стёкол."""
    return 0.95 - 0.35 * (z - BODY_BELT_Z)


def _add_part(parts, name, mat, verts, faces, closed=True, bevel=0.0,
              face_mats=None):
    parts.append({
        'name': name,
        'mat': face_mats if face_mats is not None else mat,
        'verts': [tuple(float(c) for c in v) for v in verts],
        'faces': [tuple(int(i) for i in f) for f in faces],
        'closed': bool(closed),
        'bevel': float(bevel),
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
    """Замкнутая оболочка-лофт по поперечным 8-точечным сечениям."""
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
    for i in range(len(rings) - 1):
        a = rings[i]
        b = rings[i + 1]
        for k in range(n):
            k2 = (k + 1) % n
            # Кабина (сечения 3 → 4): боковая грань «пояс->крыша» режется
            # по диагонали: нижний треугольник ложится в плоскость боковины
            # кабины, верхний — узкая A-стойка вдоль края лобового.
            if i == 3 and k == 3:
                faces.append((a[k], a[k2], b[k2]))
                faces.append((a[k], b[k2], b[k]))
            elif i == 3 and k == 5:
                faces.append((a[k], a[k2], b[k]))
                faces.append((a[k2], b[k2], b[k]))
            else:
                faces.append((a[k], a[k2], b[k2], b[k]))
    faces.append(tuple(reversed(rings[0])))
    faces.append(tuple(rings[-1]))
    face_mats = None
    if face_mat_fn is not None:
        face_mats = []
        for f in faces:
            cy = sum(verts[i][1] for i in f) / float(len(f))
            face_mats.append(face_mat_fn(cy))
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
    """Плоская накладка внутри плоской трапециевидной грани кузова."""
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


def _clip_poly_z(pts_yz, z_cut, keep_above):
    out = []
    m = len(pts_yz)
    for i in range(m):
        a = pts_yz[i]
        b = pts_yz[(i + 1) % m]
        da = a[1] - z_cut
        db = b[1] - z_cut
        ina = da >= -1e-9 if keep_above else da <= 1e-9
        inb = db >= -1e-9 if keep_above else db <= 1e-9
        if ina:
            out.append(a)
        if ina != inb:
            t = da / (da - db)
            out.append((a[0] + (b[0] - a[0]) * t, z_cut))
    return out


def add_body_panel_poly(parts, name, mat, side, pts_yz, offset=0.004):
    """Накладка на боковине кузова (полоса/колёсный колодец): полигон режется
    по перегибу боковины z=0.54; каждая половина кладётся веером на
    x = body_side_x(z) + offset."""
    for keep_above in (False, True):
        poly = _clip_poly_z(pts_yz, BODY_SIDE_KNEE_Z, keep_above)
        if len(poly) < 3:
            continue
        cy = sum(p[0] for p in poly) / len(poly)
        cz = sum(p[1] for p in poly) / len(poly)
        ring = [(side * (body_side_x(z) + offset), y, z) for (y, z) in poly]
        center = (side * (body_side_x(cz) + offset), cy, cz)
        verts = [center] + ring
        n = len(ring)
        faces = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
        nx = 0.0
        for f in faces:
            p0, p1, p2 = verts[f[0]], verts[f[1]], verts[f[2]]
            e1 = (p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2])
            e2 = (p2[0] - p0[0], p2[1] - p0[1], p2[2] - p0[2])
            nx += e1[1] * e2[2] - e1[2] * e2[1]
        if nx * side < 0.0:
            faces = [(a, c, b) for (a, b, c) in faces]
        _add_part(parts, name, mat, verts, faces, closed=False)


def _extrude_x_profile(x0, x1, poly_yz, mat, verts, faces, face_mats):
    n = len(poly_yz)
    base = len(verts)
    for x in (x0, x1):
        for (y, z) in poly_yz:
            verts.append((x, y, z))
    for i in range(n):
        j = (i + 1) % n
        faces.append((base + i, base + j, base + n + j, base + n + i))
        face_mats.append(mat)
    faces.append(tuple(base + i for i in range(n - 1, -1, -1)))
    face_mats.append(mat)
    faces.append(tuple(base + n + i for i in range(n)))
    face_mats.append(mat)


def add_police_lightbar(parts, name, cols, cx, cy, z0, half_len=0.53,
                        lens_h=0.088, half_d=0.115, base_h=0.042, rib_w=0.010):
    """Мигалка на крыше: один цельный меш — тёмный плинтус, цветные линзы
    со скошенным верхом/низом и тёмные рёбра только на стыках цветов."""
    verts, faces, face_mats = [], [], []
    x0, x1 = cx - half_len, cx + half_len
    kh = lens_h / 0.088

    # плинтус (чуть шире и ниже бруса)
    bd = half_d + 0.025
    bch = 0.016 * kh
    base_prof = [
        (cy - bd, z0 - 0.004), (cy + bd, z0 - 0.004),
        (cy + bd, z0 + base_h - bch), (cy + bd - bch, z0 + base_h),
        (cy - bd + bch, z0 + base_h), (cy - bd, z0 + base_h - bch),
    ]
    _extrude_x_profile(x0 - 0.022, x1 + 0.022, base_prof, 'TrimDark',
                       verts, faces, face_mats)

    z_lo = z0 + base_h
    z_hi = z_lo + lens_h
    y_lo, y_hi = cy - half_d, cy + half_d
    c_top, c_bot = 0.034 * kh, 0.012 * kh
    lens_prof = [
        (y_lo, z_lo + c_bot), (y_lo + c_bot, z_lo),
        (y_hi - c_bot, z_lo), (y_hi, z_lo + c_bot),
        (y_hi, z_hi - c_top), (y_hi - c_top, z_hi),
        (y_lo + c_top, z_hi), (y_lo, z_hi - c_top),
    ]
    n = len(cols)
    mod_w = ((x1 - x0) - rib_w * (n - 1)) / float(n)
    rib_prof = [
        (y_lo + 0.016, z_lo), (y_hi - 0.016, z_lo),
        (y_hi - 0.016, z_lo + 0.078 * kh), (y_hi - 0.034, z_lo + 0.094 * kh),
        (y_lo + 0.034, z_lo + 0.094 * kh), (y_lo + 0.016, z_lo + 0.078 * kh),
    ]
    cur = x0
    for k, m in enumerate(cols):
        _extrude_x_profile(cur, cur + mod_w, lens_prof, m,
                           verts, faces, face_mats)
        cur += mod_w
        if k < n - 1:
            _extrude_x_profile(cur, cur + rib_w, rib_prof, 'TrimDark',
                               verts, faces, face_mats)
            cur += rib_w

    _add_part(parts, name, cols[0], verts, faces, closed=True, bevel=0.0,
              face_mats=face_mats)


def add_hex_prism_x(parts, name, mat, cx, cy, cz, radius, width):
    """Шестигранная призма, ось X; плоский верх и низ."""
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


def add_prism_y(parts, name, mat, cx, cy, cz, radius, depth, n=12, bevel=0.0):
    """N-гранная призма вдоль Y (прожекторы, фары)."""
    verts = []
    for y in (cy - depth / 2.0, cy + depth / 2.0):
        for k in range(n):
            a = 2.0 * math.pi * k / n + math.pi / n
            verts.append((cx + radius * math.cos(a), y, cz + radius * math.sin(a)))
    faces = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
    faces.append(tuple(reversed(range(n))))
    faces.append(tuple(range(n, 2 * n)))
    _add_part(parts, name, mat, verts, faces, closed=True, bevel=bevel)


def add_arch_flare(parts, name, mat, side, axle_y, x_in, x_out):
    """Угловатая накладка-«бровь» колёсной арки (толщина x_in..x_out);
    масштабируется под WHEEL_R относительно эталона серии R=0.385."""
    k = WHEEL_R / 0.385
    zc = 0.385 * math.sin(math.radians(60.0))
    outer0 = [(-0.480, 0.540), (-0.410, 0.670), (-0.240, 0.770),
              (0.240, 0.770), (0.410, 0.670), (0.480, 0.540)]
    inner0 = [(-0.390, 0.540), (-0.330, 0.640), (-0.190, 0.730),
              (0.190, 0.730), (0.330, 0.640), (0.390, 0.540)]
    outer = [(dy * k, WHEEL_Z + (z - zc) * k) for (dy, z) in outer0]
    inner = [(dy * k, WHEEL_Z + (z - zc) * k) for (dy, z) in inner0]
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
    _add_part(parts, name, mat, verts, faces, closed=True)


# Белая панель дверей: (y, z) от передней арки до задней, от порога до пояса.
WHITE_DOOR_YZ = [(-1.09, 0.862), (0.95, 0.862), (0.93, 0.455), (-1.06, 0.455)]

# Боковые надписи: (имя, текст, материал, x-плоскость, y-центр, z-низ,
# ширина, высота, наклон, интервал, жирность). Читаются слева-направо с каждой стороны.
LIVERY_TEXT = [
    ('Text_Police', 'POLICE', 'LetterBlack', 0.962, -0.10, 0.615, 1.62, 0.185,
     0.16, 0.98, 0.030),
    ('Text_Protect', 'PROTECT & SERVE', 'LetterBlack', 0.962, -0.12, 0.505, 0.96,
     0.060, 0.16, 0.98, 0.018),
    ('Text_911', '911', 'LetterWhite', 0.962, 1.66, 0.690, 0.22, 0.095, 0.16,
     0.95, 0.030),
]


def build_car_parts():
    parts = []

    # --- единая оболочка кузов + кабина, целиком чёрная; фаски 1.6 см ---
    add_loft(parts, 'Body', 'BodyBlack', BODY_STATIONS, bevel=0.016)

    # --- стёкла: плоские накладки ровно на гранях ---
    add_glass_on_face(parts, 'Windshield', 'GlassWindshield',
                      WS_BL, WS_BR, WS_TL, WS_TR,
                      0.030, 0.970, 0.060, 0.930, (0.0, -0.62, 0.50))
    add_glass_on_face(parts, 'RearGlass', 'GlassRear',
                      RG_BL, RG_BR, RG_TL, RG_TR,
                      0.060, 0.940, 0.070, 0.930, (0.0, 0.62, 0.34))

    # --- боковые стёкла: передняя и задняя двери на плоскости боковины ---
    for side, sname in ((1.0, 'L'), (-1.0, 'R')):
        hint = (side * 0.95, 0.0, 0.24)
        for pname, quad in (('Front', SIDE_GLASS_FRONT),
                            ('Mid', SIDE_GLASS_MID)):
            pts = [(side * (flank_x(z) + 0.0065), y, z + 0.0018)
                   for (y, z) in quad]
            add_flat_quad(parts, 'SideGlass_%s_%s' % (sname, pname),
                          'GlassSide', pts, hint)

        # окно задней четверти: треугольник на наклонной грани C-стойки (s,t)
        def cp_pt(s01, t01):
            oy = CP_BELT_A[1] + (CP_BELT_B[1] - CP_BELT_A[1]) * s01
            oz = CP_BELT_A[2] + (CP_BELT_B[2] - CP_BELT_A[2]) * s01
            ox = CP_BELT_A[0] + (CP_BELT_B[0] - CP_BELT_A[0]) * s01
            ty = CP_TOP_A[1] + (CP_TOP_B[1] - CP_TOP_A[1]) * s01
            tz = CP_TOP_A[2] + (CP_TOP_B[2] - CP_TOP_A[2]) * s01
            tx = CP_TOP_A[0] + (CP_TOP_B[0] - CP_TOP_A[0]) * s01
            return (ox + (tx - ox) * t01,
                    oy + (ty - oy) * t01,
                    oz + (tz - oz) * t01)

        a = cp_pt(0.03, 0.12)
        b = cp_pt(0.38, 0.12)
        c = cp_pt(0.03, 0.78)
        # нормаль грани (наружу, по +X)
        u = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
        v = (c[0] - a[0], c[1] - a[1], c[2] - a[2])
        nx = u[1] * v[2] - u[2] * v[1]
        ny = u[2] * v[0] - u[0] * v[2]
        nz = u[0] * v[1] - u[1] * v[0]
        nl = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
        nx, ny, nz = nx / nl, ny / nl, nz / nl
        if nx < 0.0:
            nx, ny, nz = -nx, -ny, -nz
        qpts = [(side * (p[0] + nx * 0.008), p[1] + ny * 0.008,
                 p[2] + nz * 0.008) for p in (a, b, c)]
        add_flat_quad(parts, 'SideGlass_%s_Quarter' % sname, 'GlassSide',
                      qpts, (side * nx, ny, nz))

    # --- жабо (тёмная накладка у основания лобового) ---
    add_box(parts, 'CowlVent', 'TrimDark', (0.0, -1.00, 1.006),
            (1.30, 0.06, 0.016), bevel=0.004)

    # --- перед: плоские накладки на торце кузова (y=-2.52) ---
    FACE_Y = -2.52

    def front_panel(name, mat, pts_xz, offset=0.006, y=None):
        yy = FACE_Y if y is None else y
        pts = [(x, yy - offset, z) for (x, z) in pts_xz]
        add_flat_quad(parts, name, mat, pts, (0.0, -1.0, 0.0))

    # узкая чёрная решётка между фарами + две тонкие ламели
    GZ0, GZ1 = 0.600, 0.795
    front_panel('Grille', 'GrilleDark', [
        (-0.58, GZ0), (0.58, GZ0), (0.62, GZ1), (-0.62, GZ1),
    ])
    for i, z in enumerate((0.655, 0.720)):
        hx = 0.55 + 0.03 * (z - GZ0) / (GZ1 - GZ0)
        front_panel('GrilleBar_%d' % i, 'GrilleBar', [
            (-hx, z - 0.010), (hx, z - 0.010),
            (hx, z + 0.010), (-hx, z + 0.010),
        ], offset=0.008)
    # тёмные фары с белой LED-полосой по верху
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        front_panel('Headlight_' + tag, 'HeadlightDark', [
            (side * 0.60, 0.600), (side * 0.830, 0.630),
            (side * 0.835, 0.780), (side * 0.60, 0.795),
        ])
        front_panel('HeadlightLED_' + tag, 'LightWhite', [
            (side * 0.630, 0.750), (side * 0.825, 0.744),
            (side * 0.830, 0.772), (side * 0.630, 0.788),
        ], offset=0.010)

    # --- бамперы, воздухозаборник, туманки, губы ---
    add_box(parts, 'FrontBumper', 'BodyBlack', (0.0, -2.44, 0.42),
            (1.90, 0.20, 0.26), bevel=0.034)
    add_box(parts, 'FrontLip', 'TrimDark', (0.0, -2.48, 0.295),
            (1.58, 0.14, 0.05), bevel=0.010)
    front_panel('LowerIntake', 'GrilleDark', [
        (-0.56, 0.330), (0.56, 0.330), (0.50, 0.500), (-0.50, 0.500),
    ], offset=0.004, y=-2.54)
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_box(parts, 'FogLight_' + tag, 'HeadlightCream',
                (side * 0.71, -2.537, 0.345), (0.15, 0.012, 0.052),
                bevel=0.004)
    add_box(parts, 'RearBumper', 'BodyBlack', (0.0, 2.455, 0.42),
            (1.88, 0.18, 0.24), bevel=0.030)
    add_box(parts, 'RearLip', 'TrimDark', (0.0, 2.49, 0.295),
            (1.56, 0.12, 0.05), bevel=0.010)

    # --- корма: красно-чёрная полоса фонарей, ниша и рамка номера ---
    add_box(parts, 'Taillight', 'TailRed', (0.0, 2.529, 0.852),
            (1.30, 0.028, 0.080), bevel=0.008)
    add_box(parts, 'TaillightTrim', 'TrimDark', (0.0, 2.534, 0.812),
            (1.30, 0.022, 0.020), bevel=0.004)
    add_box(parts, 'PlateRecess', 'TrimDark', (0.0, 2.535, 0.665),
            (0.46, 0.02, 0.15), bevel=0.006)
    add_box(parts, 'Plate', 'PlateWhite', (0.0, 2.547, 0.665),
            (0.38, 0.014, 0.105), bevel=0.004)

    # --- спойлер на крышке багажника ---
    add_box(parts, 'Spoiler', 'BodyBlack', (0.0, 2.30, 1.028),
            (1.52, 0.16, 0.035), bevel=0.010)

    # --- зеркала: блок у основания A-стойки + светлая грань ---
    mir_y, mir_z = -0.80, 1.075
    mir_x = flank_x(mir_z) + 0.085
    for side, sname in ((1.0, 'L'), (-1.0, 'R')):
        add_box(parts, 'Mirror_' + sname, 'BodyBlack',
                (side * mir_x, mir_y, mir_z), (0.15, 0.09, 0.090), bevel=0.014)
        add_box(parts, 'MirrorGlass_' + sname, 'MirrorGlass',
                (side * mir_x, mir_y + 0.0465, mir_z), (0.12, 0.008, 0.064),
                bevel=0.004)

    # --- круглые прожекторы на стойках A (по одному с каждой стороны) ---
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        sx = side * 0.80
        add_prism_y(parts, 'SpotlightHousing_' + tag, 'TrimDark',
                    sx, -0.905, 1.100, 0.068, 0.100, n=10)
        add_prism_y(parts, 'SpotlightLens_' + tag, 'HeadlightCream',
                    sx, -0.958, 1.100, 0.054, 0.010, n=10)
        add_box(parts, 'SpotlightStem_' + tag, 'TrimDark',
                (side * 0.83, -0.875, 1.030), (0.030, 0.050, 0.120),
                bevel=0.006)

    # --- кенгурятник (push bar): стойки, перекладины, боковые «крылья» ---
    PB_Y = -2.635
    PB = 'TrimDark'
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_box(parts, 'PushBarUpright_' + tag, PB,
                (side * 0.33, PB_Y, 0.605), (0.065, 0.070, 0.530), bevel=0.012)
        add_box(parts, 'PushBarWing_' + tag, PB,
                (side * 0.60, PB_Y + 0.02, 0.665), (0.065, 0.070, 0.340),
                bevel=0.012)
        add_box(parts, 'PushBarMount_' + tag, PB,
                (side * 0.60, -2.555, 0.490), (0.065, 0.150, 0.065),
                bevel=0.010)
    add_box(parts, 'PushBarTop', PB, (0.0, PB_Y, 0.845),
            (1.27, 0.070, 0.065), bevel=0.012)
    add_box(parts, 'PushBarMid', PB, (0.0, PB_Y, 0.560),
            (0.72, 0.070, 0.065), bevel=0.012)

    # --- низкопрофильная световая балка на крыше ---
    add_police_lightbar(
        parts, 'Lightbar',
        ['LightBlue', 'LightWhite', 'LightRed', 'LightWhite', 'LightBlue'],
        0.0, 0.10, 1.458, half_len=0.56, lens_h=0.058, half_d=0.100,
        base_h=0.030)

    # --- ливрея: белая панель дверей (с каждой стороны) ---
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_body_panel_poly(parts, 'DoorPanel_' + tag, 'BodyWhite', side,
                            WHITE_DOOR_YZ, offset=0.006)

    # --- арки: тёмный колодец + чёрная бровь ---
    k = WHEEL_R / 0.385
    zc = 0.385 * math.sin(math.radians(60.0))
    well0 = [(-0.422, -0.050), (-0.422, 0.132), (-0.385, 0.231),
             (-0.308, 0.338), (-0.165, 0.393), (0.165, 0.393),
             (0.308, 0.338), (0.385, 0.231), (0.422, 0.132),
             (0.422, -0.050)]
    well_rel = [(dy * k, WHEEL_Z + (dz - zc) * k) for (dy, dz) in well0]
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_arch_flare(parts, 'ArchFront_' + tag, 'BodyBlack', side,
                       AXLE_FRONT_Y, x_in=0.935, x_out=0.975)
        add_arch_flare(parts, 'ArchRear_' + tag, 'BodyBlack', side,
                       AXLE_REAR_Y, x_in=0.935, x_out=0.975)
        for axle_y, atag in ((AXLE_FRONT_Y, 'F'), (AXLE_REAR_Y, 'R')):
            pts = [(axle_y + dy, WHEEL_Z + dz) for (dy, dz) in well_rel]
            add_body_panel_poly(parts, 'WheelWell_%s_%s' % (atag, tag),
                                'WheelWell', side, pts, offset=0.004)

    # --- колёса: чёрные шины + тёмные стальные диски + хром-колпачок ---
    wheels = [
        ('FL', 1.0, AXLE_FRONT_Y),
        ('FR', -1.0, AXLE_FRONT_Y),
        ('RL', 1.0, AXLE_REAR_Y),
        ('RR', -1.0, AXLE_REAR_Y),
    ]
    for tag, side, y in wheels:
        add_hex_prism_x(parts, 'Wheel_' + tag + '_Tire', 'TireBlack',
                        side * WHEEL_X, y, WHEEL_Z, WHEEL_R, TIRE_WIDTH)
        add_hex_prism_x(parts, 'Wheel_' + tag + '_Rim', 'RimDark',
                        side * RIM_X, y, WHEEL_Z, RIM_R, RIM_W)
        add_hex_prism_x(parts, 'Wheel_' + tag + '_Hub', 'ChromeTrim',
                        side * CAP_X, y, WHEEL_Z, CAP_R, CAP_W)

    return parts


PARTS = build_car_parts()


def count_triangles(parts):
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
        if name in node.inputs:
            node.inputs[name].default_value = value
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
                 closed=True, bevel=0.0):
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
            bmesh.ops.bevel(
                bm, geom=list(bm.edges), offset=float(bevel) * 0.55,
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
    try:
        obj.visible_shadow = False
    except Exception:
        pass
    return obj


def _make_text_mesh(name, text, mat_key, materials, side, x_plane, y_center,
                    z_bottom, target_w, target_h, shear=0.22, fatten=0.028,
                    space=1.0, parent=None):
    """Надпись как плоский меш-шрифт: подгоняется под target_w × target_h,
    ставится на боковину (side=-1 — видимая левая сторона в кадре,
    reading direction = -Y; side=+1 — зеркальная)."""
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


def _make_hood_text_mesh(name, text, mat_key, materials, x_center, y_center,
                         target_w, target_h, shear=0.0, fatten=0.012,
                         space=1.0, parent=None):
    """Надпись на капоте: лежит на наклонной плоскости капота, читается
    слева направо при взгляде спереди (строка = +X, верх букв = +Y)."""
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
    my = (min_y + max_y) / 2.0

    ex = (1.0, 0.0, 0.0)
    ey = (0.0, 1.0, 0.0)
    ez = (0.0, 0.0, 1.0)
    origin = (x_center, y_center, 0.0)
    m = mathutils.Matrix((
        (ex[0], ey[0], ez[0], origin[0]),
        (ex[1], ey[1], ez[1], origin[1]),
        (ex[2], ey[2], ez[2], origin[2]),
        (0.0, 0.0, 0.0, 1.0),
    ))
    local = mathutils.Matrix.Translation((-mx, -my, 0.0))
    scale = mathutils.Matrix.Diagonal((sx, sy, 1.0, 1.0))
    obj.matrix_world = m @ scale @ local
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    for v in obj.data.vertices:
        v.co.z = hood_z(v.co.y) + 0.007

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
    # 911 белым на переднем бампере (по обе стороны от решётки)
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        objs.append(_make_front_text_mesh(
            'FrontText_911_' + tag, '911', 'LetterWhite', materials,
            -2.551, side * 0.745, 0.455, 0.175, 0.075, shear=0.14,
            fatten=0.020, space=0.98, parent=parent))
    # POLICE матовым тёмно-серым на капоте (как на референсе)
    objs.append(_make_hood_text_mesh(
        'HoodText_POLICE', 'POLICE', 'HoodInk', materials,
        0.0, -1.54, 1.30, 0.18, shear=0.14, fatten=0.030, space=0.98,
        parent=parent))
    # номер 911 на корме
    objs.append(_make_rear_text_mesh(
        'RearPlateText', '911', 'PlateInk', materials,
        2.560, 0.0, 0.665, 0.17, 0.060, shear=0.08, fatten=0.016,
        space=0.98, parent=parent))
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
    s = 40.0
    _flat_poly_object('Ground', [(-s, -s, 0.0), (s, -s, 0.0), (s, s, 0.0), (-s, s, 0.0)],
                      materials, 'Ground')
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
                     bevel=part.get('bevel', 0.0))

    _add_livery(materials)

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

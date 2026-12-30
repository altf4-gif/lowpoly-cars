# -*- coding: utf-8 -*-
"""
Low-poly Ford Police Interceptor Utility (чёрный полицейский SUV) — v31 (кастомная копия v7 с громкоговорителем).
Стиль тот же, что v6: пастель/фаски, реальный свет (Sun + холодный World),
оливковый фон, ортокамера 3/4 сверху (1200×800, EEVEE, AgX).

Отличия от седана v6:
- кузов высокий SUV (4.96 × 1.98 × 1.78 м, база 2.87 м), целиком чёрный;
- белая боковая полоса-«панель» с чёрной надписью POLICE (объёмные буквы
  через шрифт Blender → меш), белые надписи INTERCEPTOR и 911;
- кенгурятник (push bar) из тёмных брусьев перед решёткой;
- в решётке — сине-красные LED-мигалки, в бампере — противотуманки;
- мигалка на крыше — тот же цельный «плинтус + линзы + рёбра»;
- колёса: чёрные стальные диски с хромированным колпачком-ступицей.

Запуск: Blender → Scripting → Run Script (или blender -b -P файл).
Рендер: render_v31.png рядом со скриптом.
"""

import math
import os

# ============================================================================
#  ЧАСТЬ 1. ГЕОМЕТРИЯ (чистый Python, без bpy — для проверки/превью)
# ============================================================================

MATERIALS = {
    'BodyBlack':      ('#1A1D24', 0.72, 0.0),
    'BodyWhite':      ('#ECE9E2', 0.84, 0.0),
    'LetterWhite':    ('#F3F1EB', 0.80, 0.0),
    'LightBlue':      ('#2B57E8', 0.35, 0.0),
    'LightRed':       ('#D02B2B', 0.35, 0.0),
    'LightWhite':     ('#E9EEF4', 0.35, 0.0),
    'GlassSide':      ('#25344C', 0.72, 0.0),
    'GlassRear':      ('#1F2D44', 0.74, 0.0),
    'GlassWindshield': ('#30435F', 0.66, 0.0),
    'GrilleDark':     ('#2A2E36', 0.85, 0.0),
    'GrilleBar':      ('#444A55', 0.65, 0.0),
    'TireBlack':      ('#131318', 0.92, 0.0),
    'RimDark':        ('#25272D', 0.75, 0.0),
    'ChromeTrim':     ('#C9CDD3', 0.45, 0.0),
    'HubDark':        ('#8E8A8F', 0.85, 0.0),
    'TrimDark':       ('#1B1D22', 0.85, 0.0),
    'WheelWell':      ('#262A31', 0.92, 0.0),
    'BumperGray':     ('#BEC2C6', 0.78, 0.0),
    'HeadlightCream': ('#CBD5DC', 0.62, 0.0),
    'TailRed':        ('#B3302A', 0.75, 0.0),
    'Amber':          ('#DE8A2E', 0.75, 0.0),
    'MirrorGlass':    ('#9FB2C6', 0.35, 0.0),
    'RackDark':       ('#23262C', 0.80, 0.10),
    'HornGray':       ('#9BA1A8', 0.60, 0.10),
    'HornRim':        ('#B4BAC1', 0.55, 0.10),
    'HornInner':      ('#7D858E', 0.72, 0.0),
    'HornDark':       ('#3A4048', 0.82, 0.0),
}

GROUND_HEX = '#5C8249'
BAND_HEX = '#628651'

RENDER_W, RENDER_H = 1200, 800          # 3:2
RENDER_NAME = 'render_v31.png'

# --- камера: ортография, 3/4 сверху, нос вправо-вниз ---
CAM_AZIMUTH_DEG = -45.0
CAM_ELEVATION_DEG = 33.0
CAM_TARGET = (0.0, 0.0, 0.85)
CAM_DISTANCE = 14.0
CAM_FILL = 0.86
SUN_STRENGTH = 4.2
SUN_ANGLE_DEG = 1.4
WORLD_RGB = (0.42, 0.46, 0.54)
WORLD_STRENGTH = 0.52
VIEW_EXPOSURE = 0.50

# --- размеры SUV (метры; длина вдоль Y, перед = -Y, вверх = +Z) ---
# Поперечные сечения: (y, z_bottom, w_bottom, z_mid, w_mid, z_belt, w_belt, z_top, w_top)
BODY_STATIONS = [
    (-2.48, 0.34, 1.48, 0.48, 1.78, 0.66, 1.86, 0.94, 1.74),  # нос (торец решётки)
    (-2.36, 0.30, 1.68, 0.52, 1.92, 0.84, 1.92, 1.06, 1.80),  # кромка бампера
    (-2.08, 0.30, 1.76, 0.54, 1.96, 0.94, 1.94, 1.12, 1.82),  # край капота
    (-0.88, 0.30, 1.78, 0.54, 1.98, 1.06, 1.96, 1.20, 1.84),  # база лобового (жабо)
    (-0.28, 0.30, 1.78, 0.54, 1.98, 1.06, 1.96, 1.78, 1.62),  # перед крыши
    ( 2.02, 0.30, 1.78, 0.54, 1.98, 1.06, 1.96, 1.78, 1.62),  # зад крыши (D-стойка)
    ( 2.38, 0.32, 1.74, 0.52, 1.94, 1.02, 1.92, 1.18, 1.72),  # низ заднего стекла
    ( 2.48, 0.36, 1.62, 0.48, 1.82, 0.88, 1.80, 1.08, 1.66),  # корма (торец)
]

WHEEL_R = 0.385
WHEEL_Z = WHEEL_R * math.sin(math.radians(60.0))
WHEEL_X = 0.845                        # наружная грань шины 0.995
TIRE_WIDTH = 0.300
RIM_R = 0.235
RIM_X = 1.000
RIM_W = 0.046
CAP_R = 0.088
CAP_X = 1.030
CAP_W = 0.022
AXLE_FRONT_Y = -1.52
AXLE_REAR_Y = 1.35

# --- стёкла: плоские накладки на гранях кузова ---
# Лобовое: грань S3→S4, низ на жабо (z=1.20, y=-0.88), верх у крыши (z=1.78, y=-0.28).
WS_BL, WS_BR = (-0.875, -0.88, 1.20), (0.875, -0.88, 1.20)
WS_TL, WS_TR = (-0.765, -0.28, 1.78), (0.765, -0.28, 1.78)
# Заднее: грань S5→S6, низ (z=1.18, y=2.38), верх у крыши (z=1.78, y=2.02).
RG_BL, RG_BR = (-0.83, 2.38, 1.18), (0.83, 2.38, 1.18)
RG_TL, RG_TR = (-0.775, 2.02, 1.78), (0.775, 2.02, 1.78)

# Боковые стёкла (y, z) на плоскости боковины кабины flank_x(z):
# передняя дверь, задняя дверь, задняя четверть (форточка) — между ними стойки.
SIDE_GLASS_FRONT = [(-0.80, 1.10), (-0.02, 1.10), (-0.02, 1.70), (-0.40, 1.70)]
SIDE_GLASS_MID = [(0.04, 1.10), (0.82, 1.10), (0.82, 1.70), (0.04, 1.70)]
SIDE_GLASS_QUARTER = [(0.87, 1.10), (1.86, 1.10), (1.62, 1.68), (0.87, 1.70)]

BODY_SIDE_KNEE_Z = 0.54


def body_side_x(z):
    """X боковины кузова на высоте z (низ 0.89→0.99 к перегибу 0.54,
    выше — плавно 0.99→0.98 к поясу 1.06)."""
    if z <= BODY_SIDE_KNEE_Z:
        t = max(0.0, min(1.0, (z - 0.30) / (BODY_SIDE_KNEE_Z - 0.30)))
        return 0.89 + 0.10 * t
    return 0.99 - 0.01 * (z - BODY_SIDE_KNEE_Z) / (1.06 - BODY_SIDE_KNEE_Z)


def flank_x(z):
    """X наклонной боковины кабины (tumblehome) для боковых стёкол."""
    return 0.98 - 0.17 * (z - 1.06) / (1.78 - 1.06)


def _add_part(parts, name, mat, verts, faces, closed=True, bevel=0.0,
              face_mats=None, bevel_angle=None, smooth=False,
              bevel_segments=1):
    parts.append({
        'name': name,
        'mat': face_mats if face_mats is not None else mat,
        'verts': [tuple(float(c) for c in v) for v in verts],
        'faces': [tuple(int(i) for i in f) for f in faces],
        'closed': bool(closed),
        'bevel': float(bevel),
        'bevel_angle': bevel_angle,
        'smooth': bool(smooth),
        'bevel_segments': max(1, min(2, int(bevel_segments))),
    })


def add_box(parts, name, mat, center, size, bevel=0.0, smooth=False,
            bevel_segments=1):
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
    _add_part(parts, name, mat, verts, faces, closed=True, bevel=bevel,
              smooth=smooth, bevel_segments=bevel_segments)


def add_loft(parts, name, mat, stations, bevel=0.0, face_mat_fn=None, smooth=False, bevel_segments=1):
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
              face_mats=face_mats, smooth=smooth, bevel_segments=bevel_segments)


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


def add_arch_flare(parts, name, mat, side, axle_y, x_in, x_out):
    """Угловатая накладка-«бровь» колёсной арки (толщина x_in..x_out)."""
    outer = [(-0.480, 0.540), (-0.410, 0.670), (-0.240, 0.770),
             (0.240, 0.770), (0.410, 0.670), (0.480, 0.540)]
    inner = [(-0.390, 0.540), (-0.330, 0.640), (-0.190, 0.730),
             (0.190, 0.730), (0.330, 0.640), (0.390, 0.540)]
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


# Ливрея: белая боковая полоса (y, z) — от задней четверти до диагонального
# среза за передней аркой; верх по поясу, низ чуть выше арок.
SIDE_BAND_YZ = [(2.20, 1.050), (-0.95, 1.050), (-0.72, 0.775), (2.20, 0.775)]

# Надписи на боковине: (имя, текст, материал, x-плоскость, y-центр,
# z-низ, ширина, высота, наклон). Читаются слева-направо с каждой стороны.
LIVERY_TEXT = [
    ('Text_Police', 'POLICE', 'BodyBlack', 0.992, 0.80, 0.805, 2.08, 0.205, 0.22,
     0.84, 0.036),
    ('Text_Interceptor', 'INTERCEPTOR', 'LetterWhite', 0.994, -0.05, 0.610,
     0.95, 0.072, 0.18, 0.94, 0.030),
    ('Text_911', '911', 'LetterWhite', 0.994, 2.02, 0.635, 0.21, 0.095, 0.18,
     0.90, 0.030),
]


def add_cyl_axis(parts, name, mat, p0, p1, r, n=12, smooth=True):
    """Цилиндр вдоль произвольной оси p0->p1 (n-гранная призма)."""
    dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
    dl = math.sqrt(dx * dx + dy * dy + dz * dz) or 1.0
    dx, dy, dz = dx / dl, dy / dl, dz / dl
    ux, uy, uz = 0.0, 0.0, 1.0
    cx_, cy_, cz_ = dy * uz - dz * uy, dz * ux - dx * uz, dx * uy - dy * ux
    cl = math.sqrt(cx_ * cx_ + cy_ * cy_ + cz_ * cz_) or 1.0
    u = (cx_ / cl, cy_ / cl, cz_ / cl)
    v = (dy * u[2] - dz * u[1], dz * u[0] - dx * u[2], dx * u[1] - dy * u[0])
    verts = []
    rings = []
    for p in (p0, p1):
        ring = []
        for k in range(n):
            a = 2.0 * math.pi * k / n
            ca, sa = math.cos(a) * r, math.sin(a) * r
            ring.append(len(verts))
            verts.append((p[0] + u[0] * ca + v[0] * sa,
                          p[1] + u[1] * ca + v[1] * sa,
                          p[2] + u[2] * ca + v[2] * sa))
        rings.append(ring)
    faces = [tuple(reversed(rings[0])), tuple(rings[1])]
    for k in range(n):
        j = (k + 1) % n
        faces.append((rings[0][k], rings[0][j], rings[1][j], rings[1][k]))
    _add_part(parts, name, mat, verts, faces, closed=True, smooth=smooth)


def add_horn(parts, name, throat, direction, length, r0, r1, n=14,
             outer_mat='HornGray', rim_mat='HornRim', inner_mat='HornInner',
             cap_mat='HornDark'):
    """Громкоговоритель-рупор: усечённый конус с раструбом, ободком и тёмным
    нутром (виден изнутри), сферическая заглушка у горловины."""
    dx, dy, dz = direction
    dl = math.sqrt(dx * dx + dy * dy + dz * dz) or 1.0
    dx, dy, dz = dx / dl, dy / dl, dz / dl
    ux, uy, uz = 0.0, 0.0, 1.0
    cx_, cy_, cz_ = dy * uz - dz * uy, dz * ux - dx * uz, dx * uy - dy * ux
    cl = math.sqrt(cx_ * cx_ + cy_ * cy_ + cz_ * cz_) or 1.0
    u = (cx_ / cl, cy_ / cl, cz_ / cl)
    v = (dy * u[2] - dz * u[1], dz * u[0] - dx * u[2], dx * u[1] - dy * u[0])
    tx, ty, tz = throat
    inner_m = r1 - 0.026
    rings_spec = [
        (0.00, r0),
        (0.32, r0 + (r1 - r0) * 0.32),
        (0.68, r0 + (r1 - r0) * 0.68),
        (1.00, r1),
        (1.00, inner_m),
        (0.80, inner_m * 0.66),
        (0.68, inner_m * 0.30),
        (0.60, 0.080),
    ]
    verts = []
    rings = []
    for (t, r) in rings_spec:
        cxp = tx + dx * length * t
        cyp = ty + dy * length * t
        czp = tz + dz * length * t
        ring = []
        for k in range(n):
            a = 2.0 * math.pi * k / n
            ca, sa = math.cos(a) * r, math.sin(a) * r
            ring.append(len(verts))
            verts.append((cxp + u[0] * ca + v[0] * sa,
                          cyp + u[1] * ca + v[1] * sa,
                          czp + u[2] * ca + v[2] * sa))
        rings.append(ring)
    band_mats = [outer_mat, outer_mat, outer_mat, rim_mat,
                 inner_mat, inner_mat, cap_mat]
    faces = []
    face_mats = []
    for i, m in enumerate(band_mats):
        a, b = rings[i], rings[i + 1]
        for k in range(n):
            j = (k + 1) % n
            faces.append((a[k], a[j], b[j], b[k]))
            face_mats.append(m)
    faces.append(tuple(reversed(rings[0])))
    face_mats.append(cap_mat)
    faces.append(tuple(rings[-1]))
    face_mats.append(cap_mat)
    _add_part(parts, name, outer_mat, verts, faces, closed=True,
              face_mats=face_mats, smooth=True)


def build_car_parts():
    parts = []

    # --- единая оболочка кузов + кабина, целиком чёрная; фаски 1.6 см ---
    add_loft(parts, 'Body', 'BodyBlack', BODY_STATIONS, bevel=0.016, smooth=True, bevel_segments=2)

    # --- стёкла: плоские накладки ровно на гранях ---
    add_glass_on_face(parts, 'Windshield', 'GlassWindshield',
                      WS_BL, WS_BR, WS_TL, WS_TR,
                      0.030, 0.970, 0.070, 0.930, (0.0, -0.58, 0.60))
    add_glass_on_face(parts, 'RearGlass', 'GlassRear',
                      RG_BL, RG_BR, RG_TL, RG_TR,
                      0.060, 0.940, 0.070, 0.930, (0.0, 0.60, 0.36))

    # --- боковые стёкла: 3 панели на плоскости боковины кабины, стойки ---
    for side, sname in ((1.0, 'L'), (-1.0, 'R')):
        hint = (side * 0.973, 0.0, 0.230)
        for pname, quad in (('Front', SIDE_GLASS_FRONT),
                            ('Mid', SIDE_GLASS_MID),
                            ('Quarter', SIDE_GLASS_QUARTER)):
            pts = [(side * (flank_x(z) + 0.0065), y, z + 0.0018)
                   for (y, z) in quad]
            add_flat_quad(parts, 'SideGlass_%s_%s' % (sname, pname),
                          'GlassSide', pts, hint)

    # --- жабо (тёмная накладка у основания лобового) ---
    add_box(parts, 'CowlVent', 'TrimDark', (0.0, -0.95, 1.208),
            (1.10, 0.06, 0.018), bevel=0.004)

    # --- перед: плоские накладки на торце кузова (y=-2.48) ---
    FACE_Y = -2.48

    def front_panel(name, mat, pts_xz, offset=0.006):
        pts = [(x, FACE_Y - offset, z) for (x, z) in pts_xz]
        add_flat_quad(parts, name, mat, pts, (0.0, -1.0, 0.0))

    # решётка трапецией
    GZ0, GZ1 = 0.62, 0.91
    GX0, GX1 = 0.54, 0.60
    front_panel('Grille', 'GrilleDark', [
        (-GX0, GZ0), (GX0, GZ0), (GX1, GZ1), (-GX1, GZ1),
    ])
    # горизонтальные ламели решётки (серые)
    for i, z in enumerate((0.690, 0.750)):
        t = (z - GZ0) / (GZ1 - GZ0)
        hx = GX0 + (GX1 - GX0) * t
        front_panel('GrilleBar_%d' % i, 'GrilleBar', [
            (-hx + 0.02, z - 0.012), (hx - 0.02, z - 0.012),
            (hx - 0.02, z + 0.012), (-hx + 0.02, z + 0.012),
        ], offset=0.008)
    # сине-красные LED-мигалки в верхней части решётки
    led_cols = ['LightBlue', 'LightBlue', 'LightRed', 'LightRed']
    led_x0, led_x1 = -0.44, 0.44
    lw = (led_x1 - led_x0) / len(led_cols)
    for k, m in enumerate(led_cols):
        xa = led_x0 + lw * k + 0.008
        xb = xa + lw - 0.016
        front_panel('GrilleLED_%d' % k, m, [
            (xa, 0.878), (xb, 0.878), (xb, 0.908), (xa, 0.908),
        ], offset=0.011)
    # фары: кремовые трапеции от решётки к углу кузова
    HL_B, HL_T = 0.720, 0.900
    HL_X_IN_B, HL_X_IN_T = 0.60, 0.66
    HL_X_OUT_B, HL_X_OUT_T = 0.855, 0.815
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        front_panel('Headlight_' + tag, 'HeadlightCream', [
            (side * HL_X_IN_B, HL_B), (side * HL_X_OUT_B, HL_B),
            (side * HL_X_OUT_T, HL_T), (side * HL_X_IN_T, HL_T),
        ])
        # янтарный уголок-повторитель на скошенной грани крыла
        add_glass_on_face(
            parts, 'CornerAmber_' + tag, 'Amber',
            (side * 0.93, -2.48, 0.66), (side * 0.96, -2.36, 0.84),
            (side * 0.87, -2.48, 0.94), (side * 0.90, -2.36, 1.06),
            0.10, 0.52, 0.20, 0.46, (side * 0.8, -0.5, 0.2), offset=0.007)

    # --- зад: вертикальные красные фонари, ниша и рамка номера ---
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_box(parts, 'Taillight_' + tag, 'TailRed',
                (side * 0.75, 2.485, 0.930), (0.18, 0.04, 0.26), bevel=0.010)
    add_box(parts, 'PlateRecess', 'TrimDark', (0.0, 2.486, 0.78),
            (0.46, 0.02, 0.15), bevel=0.006)
    add_box(parts, 'Plate', 'BumperGray', (0.0, 2.497, 0.78),
            (0.38, 0.014, 0.10), bevel=0.004)

    # --- зеркала: блок у основания A-стойки + светлая грань ---
    mir_y, mir_z = -0.80, 1.165
    mir_x = flank_x(mir_z) + 0.075
    for side, sname in ((1.0, 'L'), (-1.0, 'R')):
        add_box(parts, 'Mirror_' + sname, 'BodyBlack',
                (side * mir_x, mir_y, mir_z), (0.14, 0.09, 0.095), bevel=0.014)
        add_box(parts, 'MirrorGlass_' + sname, 'MirrorGlass',
                (side * mir_x, mir_y + 0.0465, mir_z), (0.11, 0.008, 0.068),
                bevel=0.004)

    # --- бамперы, губы, противотуманки ---
    add_box(parts, 'FrontBumper', 'BodyBlack', (0.0, -2.40, 0.44),
            (1.94, 0.20, 0.26), bevel=0.034, smooth=True, bevel_segments=2)
    add_box(parts, 'FrontLip', 'TrimDark', (0.0, -2.44, 0.31),
            (1.56, 0.16, 0.06), bevel=0.010)
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_box(parts, 'FogLight_' + tag, 'HeadlightCream',
                (side * 0.74, -2.504, 0.44), (0.17, 0.012, 0.075),
                bevel=0.004)
    add_box(parts, 'RearBumper', 'BodyBlack', (0.0, 2.41, 0.44),
            (1.92, 0.20, 0.24), bevel=0.030, smooth=True, bevel_segments=2)
    add_box(parts, 'RearLip', 'TrimDark', (0.0, 2.46, 0.30),
            (1.50, 0.12, 0.06), bevel=0.010)

    # --- спойлер на кромке крыши ---
    add_box(parts, 'RoofSpoiler', 'BodyBlack', (0.0, 2.05, 1.775),
            (1.54, 0.24, 0.05), bevel=0.012)

    # --- кенгурятник (push bar): стойки, перекладины, боковые «крылья» ---
    PB_Y = -2.60
    PB = 'TrimDark'
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_box(parts, 'PushBarUpright_' + tag, PB,
                (side * 0.32, PB_Y, 0.61), (0.065, 0.065, 0.54), bevel=0.012)
        add_box(parts, 'PushBarWing_' + tag, PB,
                (side * 0.60, PB_Y, 0.68), (0.065, 0.065, 0.36), bevel=0.012)
        add_box(parts, 'PushBarMount_' + tag, PB,
                (side * 0.60, -2.535, 0.505), (0.065, 0.14, 0.065),
                bevel=0.010)
    add_box(parts, 'PushBarTop', PB, (0.0, PB_Y, 0.840),
            (1.26, 0.065, 0.065), bevel=0.012)
    add_box(parts, 'PushBarMid', PB, (0.0, PB_Y, 0.560),
            (0.70, 0.065, 0.065), bevel=0.012)

    # --- мигалка на крыше: один цельный меш (плинтус + линзы + рёбра) ---
    add_police_lightbar(
        parts, 'Lightbar',
        ['LightRed', 'LightBlue', 'LightWhite', 'LightBlue', 'LightRed'],
        0.0, 0.16, 1.780, half_len=0.62, lens_h=0.072, half_d=0.105,
        base_h=0.034)

    # --- ливрея: белая боковая полоса (с каждой стороны) ---
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_body_panel_poly(parts, 'SideBand_' + tag, 'BodyWhite', side,
                            SIDE_BAND_YZ, offset=0.006)

    # --- арки: тёмный колодец + чёрная бровь ---
    well_rel = [(-0.422, -0.050), (-0.422, 0.132), (-0.385, 0.231),
                (-0.308, 0.338), (-0.165, 0.393), (0.165, 0.393),
                (0.308, 0.338), (0.385, 0.231), (0.422, 0.132),
                (0.422, -0.050)]
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_arch_flare(parts, 'ArchFront_' + tag, 'BodyBlack', side,
                       AXLE_FRONT_Y, x_in=0.972, x_out=1.010)
        add_arch_flare(parts, 'ArchRear_' + tag, 'BodyBlack', side,
                       AXLE_REAR_Y, x_in=0.972, x_out=1.010)
        for axle_y, atag in ((AXLE_FRONT_Y, 'F'), (AXLE_REAR_Y, 'R')):
            pts = [(axle_y + dy, WHEEL_Z + dz) for (dy, dz) in well_rel]
            add_body_panel_poly(parts, 'WheelWell_%s_%s' % (atag, tag),
                                'WheelWell', side, pts, offset=0.004)

    # --- колёса: чёрные шины + тёмные стальные диски + хром-колпачки ---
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
        add_hex_prism_x(parts, 'Wheel_' + tag + '_RimRing', 'HubDark',
                        side * (RIM_X + 0.006), y, WHEEL_Z, 0.150, 0.020)
        add_hex_prism_x(parts, 'Wheel_' + tag + '_Cap', 'ChromeTrim',
                        side * CAP_X, y, WHEEL_Z, CAP_R, CAP_W)

    # --- багажник на крыше + громкоговоритель-рупор ---
    rail_z = 1.895
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_box(parts, 'RackRail_' + tag, 'RackDark',
                (side * 0.58, 1.22, rail_z), (0.035, 1.46, 0.035),
                bevel=0.010, smooth=True, bevel_segments=2)
        for k, fy in enumerate((0.6, 1.84)):
            add_box(parts, 'RackFoot_%d_%s' % (k, tag), 'RackDark',
                    (side * 0.58, fy, 1.857), (0.065, 0.085, 0.055),
                    bevel=0.010, smooth=True, bevel_segments=2)
    for k, by in enumerate((0.54, 1.22, 1.9)):
        add_box(parts, 'RackBar_%d' % k, 'RackDark',
                (0.0, by, rail_z), (1.22, 0.032, 0.032),
                bevel=0.010, smooth=True, bevel_segments=2)

    HORN_THROAT = (0.0, 1.58, 2.05)
    HORN_DIR = (-0.24, -0.9, 0.34)
    HORN_LEN = 0.78
    add_horn(parts, 'LoudspeakerHorn', HORN_THROAT, HORN_DIR, HORN_LEN,
             0.085, 0.300, n=14)
    dl = math.sqrt(sum(c * c for c in HORN_DIR))
    dd = tuple(c / dl for c in HORN_DIR)
    p_drv0 = tuple(HORN_THROAT[i] - dd[i] * 0.30 for i in range(3))
    p_drv1 = tuple(HORN_THROAT[i] + dd[i] * 0.03 for i in range(3))
    add_cyl_axis(parts, 'LoudspeakerDriver', 'HornGray', p_drv0, p_drv1,
                 0.105, n=12)
    add_cyl_axis(parts, 'LoudspeakerDriverCap', 'HornDark',
                 tuple(p_drv0[i] - dd[i] * 0.02 for i in range(3)), p_drv0,
                 0.084, n=12)
    add_box(parts, 'HornBracket', 'RackDark', (0.03, 1.64, 1.935),
            (0.085, 0.180, 0.190), bevel=0.022, smooth=True, bevel_segments=2)
    add_box(parts, 'HornBracketBase', 'RackDark', (0.03, 1.64, 1.9),
            (0.170, 0.240, 0.045), bevel=0.012, smooth=True, bevel_segments=2)
    add_box(parts, 'AmpBox', 'RackDark', (0.0, 1.22, 1.947),
            (0.440, 0.130, 0.095), bevel=0.020, smooth=True, bevel_segments=2)
    add_box(parts, 'AntennaBase', 'TrimDark', (-0.68, 1.97, 1.795),
            (0.05, 0.05, 0.03), bevel=0.006)
    add_box(parts, 'Antenna', 'TrimDark', (-0.68, 1.97, 2.02),
            (0.014, 0.014, 0.44), bevel=0.002)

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
                 closed=True, bevel=0.0, bevel_angle=None,
                 smooth=False, bevel_segments=1):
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
            segs = max(1, min(2, int(bevel_segments)))
            bmesh.ops.bevel(
                bm, geom=edges, offset=float(bevel) * 0.55,
                offset_type='OFFSET', segments=segs, profile=0.5,
                affect='EDGES', clamp_overlap=True, loop_slide=True,
                material=-1,
            )
            if closed:
                bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        except Exception:
            pass
    if smooth:
        sharp_angle = math.radians(42.0)
        for e in bm.edges:
            if len(e.link_faces) == 2:
                e.smooth = e.calc_face_angle(0.0) < sharp_angle
            else:
                e.smooth = True
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()

    for poly in mesh.polygons:
        poly.use_smooth = bool(smooth)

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


def _add_livery(materials, parent=None):
    objs = []
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        for (name, text, mat_key, x_plane, yc, zb, tw, th, sh, sp, ft) in LIVERY_TEXT:
            objs.append(_make_text_mesh(
                name + '_' + tag, text, mat_key, materials, side,
                x_plane, yc, zb, tw, th, shear=sh, fatten=ft, space=sp,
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
                     bevel=part.get('bevel', 0.0),
                     bevel_angle=part.get('bevel_angle'),
                     smooth=part.get('smooth', False),
                     bevel_segments=part.get('bevel_segments', 1))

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

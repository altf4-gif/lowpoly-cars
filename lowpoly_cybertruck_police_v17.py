# -*- coding: utf-8 -*-
"""Low-poly Tesla Cybertruck «LVMPD» (полицейский гипертрак) — v17.

Угловатый клиновидный пикап в стиле серии: одна связная оболочка-лофт с
острым пиком крыши, тёмное стекло кабины и крыши, белые двери с печатью
LVMPD и крупной надписью POLICE, чёрные передние крылья с надписью
«Partners with the Community», чёрные расширители арок, светодиодная
полоса во всю ширину носа, мигалка синий–белый–синий на крыше,
антенны и блок оборудования, чёрный бампер с дополнительными LED.

Длина 4.96 м, ширина 2.00 м, высота 1.81 м, база 3.12 м
(оси Y = -1.50 / +1.62); колёса крупные внедорожные (R = 0.42 м).
Версия 2 (по фото): цельный клин — прямая линия от низкого носа до пика
крыши над салоном, длинный покатый склон к корме, боковое стекло-лента
под рёбром крыши (треугольное переднее + трапеция заднего), чёрные
трапециевидные арки.

Запуск: Blender → Scripting → New → вставить → Run Script.
Рендер: render_v17.png рядом со скриптом (1200×800, EEVEE, AgX).
"""

import math
import os

# ============================================================================
#  ЧАСТЬ 1. ГЕОМЕТРИЯ (чистый Python, без bpy — для проверки/превью)
# ============================================================================

# Палитра: имя -> (hex, roughness, metallic). Матовые, умеренно пастельные.
MATERIALS = {
    'BodyBlack':      ('#16181E', 0.86, 0.0),
    'BodyWhite':      ('#E9E6DF', 0.78, 0.05),
    'LetterWhite':    ('#F3F1EB', 0.80, 0.0),
    'LightBlue':      ('#2B57E8', 0.35, 0.0),
    'LightRed':       ('#D02B2B', 0.35, 0.0),
    'LightWhite':     ('#E9EEF4', 0.35, 0.0),
    'GlassSide':      ('#24395E', 0.78, 0.0),
    'GlassRear':      ('#16233E', 0.80, 0.0),
    'GlassWindshield': ('#263D66', 0.70, 0.0),
    'GlassRoof':      ('#1E3153', 0.70, 0.0),
    'TireBlack':      ('#14131A', 0.90, 0.0),
    'HubPale':        ('#D9CBC4', 0.85, 0.0),
    'HubDark':        ('#8E8A8F', 0.85, 0.0),
    'TrimDark':       ('#1B1D22', 0.85, 0.0),
    'WheelWell':      ('#2C313A', 0.92, 0.0),
    'ChromeTrim':     ('#CFD3D8', 0.55, 0.0),
    'HeadlightCream': ('#CBD5DC', 0.65, 0.0),
    'TailRed':        ('#B3302A', 0.75, 0.0),
    'Amber':          ('#DE8A2E', 0.75, 0.0),
    'MirrorGlass':    ('#9FB2C6', 0.35, 0.0),
    'Gold':           ('#C9A227', 0.42, 0.35),
    'BadgeGold':      ('#C9A227', 0.42, 0.35),
    'BadgeNavy':      ('#243B5E', 0.55, 0.10),
    'RimBlack':       ('#1E2026', 0.80, 0.10),
    'PushBarGray':    ('#30343C', 0.80, 0.05),
}

GROUND_HEX = '#5C8249'
BAND_HEX = '#628651'
SKYLINE_DARK_HEX = '#577B4C'
SKYLINE_LIGHT_HEX = '#618453'
WINDOW_HEX = '#6C8F5C'

RENDER_W, RENDER_H = 1200, 800          # 3:2
RENDER_NAME = 'render_v17.png'

# --- камера: ортография, 3/4 сверху, нос вправо-вниз ---
CAM_AZIMUTH_DEG = -45.0
CAM_ELEVATION_DEG = 33.0
CAM_TARGET = (0.0, 0.0, 0.75)
CAM_DISTANCE = 14.0
CAM_FILL = 0.84          # высота кадра ~84%, ширина ~68% (кадр 3:2)
SUN_STRENGTH = 4.2
SUN_ANGLE_DEG = 1.4      # резкая тень
WORLD_RGB = (0.42, 0.46, 0.54)   # холодная серо-голубая заливка
WORLD_STRENGTH = 0.48
VIEW_EXPOSURE = 0.50

# --- размеры машины (метры; длина вдоль Y, перед = -Y, вверх = +Z) ---
# Поперечные сечения: (y, z_bottom, w_bottom, z_mid, w_mid, z_belt, w_belt, z_top, w_top)
# Cybertruck: плоский нос, длинный капот, острый пик крыши со смещением
# вперёд, длинный покатый склон крыши-тонально к корме.
BODY_STATIONS = [
    (-2.48, 0.42, 1.80, 0.50, 1.94, 0.70, 2.00, 0.80, 1.88),  # низкий клин носа
    (-1.05, 0.42, 1.84, 0.50, 2.00, 0.98, 2.00, 1.42, 1.74),  # база лобового (над передней осью)
    (-0.15, 0.42, 1.84, 0.50, 2.00, 0.98, 2.00, 1.81, 1.36),  # пик крыши
    ( 0.85, 0.42, 1.84, 0.50, 2.00, 0.98, 2.00, 1.57, 1.44),  # зад крыши / C-стойка
    ( 1.75, 0.42, 1.82, 0.50, 1.98, 0.98, 2.00, 1.34, 1.62),  # борт кузова
    ( 2.48, 0.46, 1.72, 0.56, 1.94, 0.98, 1.96, 1.16, 1.78),  # корма
]
ROOF_PEAK_Y = -0.15

WHEEL_R = 0.460                        # крупные внедорожные колёса (D = 0.92 м)
WHEEL_Z = WHEEL_R * math.sin(math.radians(60.0))  # плоский низ ровно на Z=0
WHEEL_X = 0.900                        # наружная грань шины 1.080
TIRE_WIDTH = 0.360
HUB_R = 0.250
HUB_WIDTH = 0.030
HUB_X = 1.088
AXLE_FRONT_Y = -1.50
AXLE_REAR_Y = 1.62

# Лобовое стекло: грань между сечениями -1.00 (низ) и -0.05 (пик крыши).
WS_BL, WS_BR = (-0.80, -1.05, 1.42), (0.80, -1.05, 1.42)
WS_TL, WS_TR = (-0.64, -0.15, 1.81), (0.64, -0.15, 1.81)


def body_side_x(z):
    """X боковины: низ 0.92→1.00 к перегибу z=0.50, дальше вертикально 1.00."""
    if z <= 0.50:
        t = max(0.0, min(1.0, (z - 0.42) / (0.50 - 0.42)))
        return 0.92 + 0.08 * t
    return 1.00


def flank_x(z):
    return 1.00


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


BODY_SIDE_KNEE_Z = 0.55      # перегиб боковины: наклон снизу -> вертикаль выше


def _clip_poly_z(pts_yz, z_cut, keep_above):
    """Sutherland-Hodgman: часть полигона с z >= z_cut или z <= z_cut."""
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
    """Накладка на боковине кузова (колёсный колодец): полигон режется по
    перегибу боковины z=0.55; каждая половина кладётся веером треугольников
    на x = body_side_x(z) + offset. Плоско, без скрученных n-гонов."""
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
    """Выдавливает 2D-профиль (y,z) вдоль X: торец-торец + боковины."""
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


def add_police_lightbar(parts, name, cols, cx, cy, z0, weights=None):
    """Мигалка на крыше как один цельный объект-меш с деталями:
    тёмный плинтус-основание + ряд цветных «линз» (скошенные торцы/верх)
    + тёмные рёбра-разделители между секциями. Всё — грани одного меша,
    общие стыки без зазоров. weights — относительные ширины секций."""
    verts, faces, face_mats = [], [], []
    half_len = 0.53
    x0, x1 = cx - half_len, cx + half_len

    # плинтус (чуть шире и ниже бруса)
    base_prof = [
        (cy - 0.140, z0 - 0.004), (cy + 0.140, z0 - 0.004),
        (cy + 0.140, z0 + 0.026), (cy + 0.124, z0 + 0.042),
        (cy - 0.124, z0 + 0.042), (cy - 0.140, z0 + 0.026),
    ]
    _extrude_x_profile(x0 - 0.022, x1 + 0.022, base_prof, 'TrimDark',
                       verts, faces, face_mats)

    # линзы секций: трапециевидный профиль со скосом верха и низа
    z_lo = z0 + 0.042
    z_hi = z0 + 0.130
    y_lo, y_hi = cy - 0.115, cy + 0.115
    c_top, c_bot = 0.034, 0.012
    lens_prof = [
        (y_lo, z_lo + c_bot), (y_lo + c_bot, z_lo),
        (y_hi - c_bot, z_lo), (y_hi, z_lo + c_bot),
        (y_hi, z_hi - c_top), (y_hi - c_top, z_hi),
        (y_lo + c_top, z_hi), (y_lo, z_hi - c_top),
    ]
    # ребро-разделитель: уже и ниже линзы, тёмное
    rib_w = 0.010
    n = len(cols)
    if weights is None:
        weights = [1.0] * n
    total_w = (x1 - x0) - rib_w * (n - 1)
    rib_prof = [
        (y_lo + 0.016, z_lo), (y_hi - 0.016, z_lo),
        (y_hi - 0.016, z_lo + 0.078), (y_hi - 0.034, z_lo + 0.094),
        (y_lo + 0.034, z_lo + 0.094), (y_lo + 0.016, z_lo + 0.078),
    ]
    cur = x0
    for k, m in enumerate(cols):
        mod_w = total_w * float(weights[k]) / float(sum(weights))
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


def add_arch_flare(parts, name, mat, side, axle_y, x_in=0.915, x_out=0.948):
    """Угловатая накладка-«бровь» колёсной арки: дуга над верхом колеса
    (плоская наружная грань на x_out, концы на z=0.50)."""
    outer = [(-0.430, 0.500), (-0.360, 0.640), (-0.200, 0.740),
             (0.200, 0.740), (0.360, 0.640), (0.430, 0.500)]
    inner = [(-0.340, 0.500), (-0.280, 0.610), (-0.150, 0.685),
             (0.150, 0.685), (0.280, 0.610), (0.340, 0.500)]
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
    # индексы: outer_i: 2*i (xi), 2*i+1 (xo); inner_i: 2*n + 2*i (xi), 2*n+2*i+1 (xo)
    def O(i, x):
        return 2 * i + (1 if x else 0)

    def I(i, x):
        return 2 * n + 2 * i + (1 if x else 0)

    faces = []
    for i in range(n - 1):
        # передняя/задняя стенки полосы (в плоскости YZ)
        faces.append((O(i, 0), O(i + 1, 0), I(i + 1, 0), I(i, 0)))
        faces.append((O(i, 1), I(i, 1), I(i + 1, 1), O(i + 1, 1)))
        # наружная и внутренняя боковые стенки
        faces.append((O(i, 0), O(i, 1), O(i + 1, 1), O(i + 1, 0)))
        faces.append((I(i, 0), I(i + 1, 0), I(i + 1, 1), I(i, 1)))
    # торцы внизу (левый и правый)
    faces.append((O(0, 0), I(0, 0), I(0, 1), O(0, 1)))
    faces.append((O(n - 1, 0), O(n - 1, 1), I(n - 1, 1), I(n - 1, 0)))
    _add_part(parts, name, mat, verts, faces, closed=True)




def _face_quad_point(bl, br, tl, tr, s, t):
    b = _lerp3(bl, br, s)
    tp = _lerp3(tl, tr, s)
    return _lerp3(b, tp, t)


def add_side_glass_quad(parts, name, mat, bl, br, tl, tr, s0, s1, t0, t1,
                        side, offset=0.008):
    """Стекло-накладка на непланарном боковом скате кабины: углы в (s,t),
    два треугольника по диагонали bl-tr (как у лофта), сдвиг по нормали."""
    p_bl = _face_quad_point(bl, br, tl, tr, s0, t0)
    p_br = _face_quad_point(bl, br, tl, tr, s1, t0)
    p_tr = _face_quad_point(bl, br, tl, tr, s1, t1)
    p_tl = _face_quad_point(bl, br, tl, tr, s0, t1)
    for idx, tri in enumerate(((p_bl, p_tl, p_tr), (p_bl, p_tr, p_br))):
        ax, ay, az = (tri[1][0] - tri[0][0], tri[1][1] - tri[0][1],
                      tri[1][2] - tri[0][2])
        bx, by, bz = (tri[2][0] - tri[0][0], tri[2][1] - tri[0][1],
                      tri[2][2] - tri[0][2])
        nx, ny, nz = ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx
        nl = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
        nx, ny, nz = nx / nl, ny / nl, nz / nl
        if nx * side < 0.0:
            nx, ny, nz = -nx, -ny, -nz
        pts = [(p[0] + nx * offset, p[1] + ny * offset, p[2] + nz * offset)
               for p in tri]
        add_flat_quad(parts, '%s_%d' % (name, idx), mat, pts,
                      (side, 0.0, 0.0))


def cyber_face_mat(i, k, cy, cz):
    """Полицейская раскраска: чёрный кузов, белые боковые двери."""
    if k == 0:
        return 'TrimDark'                 # днище
    if i == -1 or i >= 5:
        return 'BodyBlack'
    if i in (1, 2):
        if k == 4:
            return 'TrimDark'             # тёмная рамка лобового/крыши
        if k in (1, 2, 6, 7):
            return 'BodyWhite'            # белые двери
        return 'BodyBlack'                # чёрные стойки/рамки стёкол
    return 'BodyBlack'                    # чёрные нос, капот, крылья, кузов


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


def build_car_parts():
    parts = []

    # --- единая оболочка: клин Cybertruck (белый перед/двери, чёрные
    #     крылья, чёрные стойки/рамка стёкол, чёрный зад) ---
    add_loft(parts, 'Body', 'BodyWhite', BODY_STATIONS, bevel=0.014,
             face_mat_fn=cyber_face_mat)

    # --- лобовое стекло: плоская накладка в чёрной рамке ---
    add_glass_on_face(parts, 'Windshield', 'GlassWindshield',
                      WS_BL, WS_BR, WS_TL, WS_TR,
                      0.045, 0.955, 0.035, 0.965, (0.0, -0.6, 1.0),
                      offset=0.008)

    # --- стеклянная крыша: накладка в чёрной окантовке (рамка по периметру) ---
    add_glass_on_face(parts, 'RoofGlass', 'GlassRoof',
                      (-0.65, -0.15, 1.81), (0.65, -0.15, 1.81),
                      (-0.70, 0.85, 1.57), (0.70, 0.85, 1.57),
                      0.06, 0.94, 0.06, 0.94, (0.0, 0.24, 1.0),
                      offset=0.007)

    # --- боковые стёкла: на уровне лобового (низ z≈1.19), в чёрной рамке ---
    def side_slant_x(y, z):
        st = BODY_STATIONS
        if y <= st[0][0]:
            s0 = s1 = st[0]
            t = 0.0
        elif y >= st[-1][0]:
            s0 = s1 = st[-1]
            t = 0.0
        else:
            for j in range(len(st) - 1):
                if st[j][0] <= y <= st[j + 1][0]:
                    s0, s1 = st[j], st[j + 1]
                    t = (y - s0[0]) / (s1[0] - s0[0])
                    break
        zb = s0[1] + (s1[1] - s0[1]) * t
        wb = (s0[2] + (s1[2] - s0[2]) * t) / 2.0
        zm = s0[3] + (s1[3] - s0[3]) * t
        wm = (s0[4] + (s1[4] - s0[4]) * t) / 2.0
        zl = s0[5] + (s1[5] - s0[5]) * t
        wl = (s0[6] + (s1[6] - s0[6]) * t) / 2.0
        zt = s0[7] + (s1[7] - s0[7]) * t
        wt = (s0[8] + (s1[8] - s0[8]) * t) / 2.0
        if z <= zm:
            u = (z - zb) / (zm - zb) if zm > zb else 1.0
            return wb + (wm - wb) * max(0.0, min(1.0, u))
        if z <= zl:
            u = (z - zm) / (zl - zm) if zl > zm else 1.0
            return wm + (wl - wm) * max(0.0, min(1.0, u))
        u = (z - zl) / (zt - zl) if zt > zl else 1.0
        return wl + (wt - wl) * min(1.0, max(0.0, u))

    def _clip_poly_y(pts, y_cut, keep_below):
        out = []
        n = len(pts)
        for i in range(n):
            a = pts[i]
            b = pts[(i + 1) % n]
            ina = (a[0] <= y_cut) if keep_below else (a[0] >= y_cut)
            inb = (b[0] <= y_cut) if keep_below else (b[0] >= y_cut)
            if ina:
                out.append(a)
            if ina != inb:
                den = (b[0] - a[0])
                if abs(den) > 1e-9:
                    u = (y_cut - a[0]) / den
                    out.append((y_cut, a[1] + (b[1] - a[1]) * u))
        return out

    def add_side_glass_poly(name, side, pts_yz, offset=0.005,
                            mat='GlassSide'):
        # стекло режется по тем же треугольникам, что и боковой скат
        # кузова, и кладётся параллельно им на 5 мм наружу: лежит вплотную,
        # без провалов и без отрыва.
        def tri_area(poly):
            a = 0.0
            for k in range(len(poly)):
                x1, y1 = poly[k]
                x2, y2 = poly[(k + 1) % len(poly)]
                a += x1 * y2 - x2 * y1
            return a * 0.5

        def clip_by_edge(subj, e0, e1):
            # оставляем точки слева от направленного ребра e0->e1
            if not subj:
                return []
            ex, ey = e1[0] - e0[0], e1[1] - e0[1]

            def side_val(pt):
                return ex * (pt[1] - e0[1]) - ey * (pt[0] - e0[0])

            out = []
            n = len(subj)
            for i in range(n):
                a = subj[i]
                b = subj[(i + 1) % n]
                sa = side_val(a)
                sb = side_val(b)
                ina = sa >= -1e-9
                inb = sb >= -1e-9
                if ina:
                    out.append(a)
                if ina != inb:
                    den = sa - sb
                    if abs(den) > 1e-12:
                        u = sa / den
                        out.append((a[0] + (b[0] - a[0]) * u,
                                    a[1] + (b[1] - a[1]) * u))
            return out

        st = BODY_STATIONS
        idx = 0
        # треугольники бокового ската (как в add_loft, k=3/5)
        for i in range(len(st) - 1):
            s0, s1 = st[i], st[i + 1]
            hl0, ht0 = s0[6] / 2.0, s0[8] / 2.0
            hl1, ht1 = s1[6] / 2.0, s1[8] / 2.0
            zl0, zt0 = s0[5], s0[7]
            zl1, zt1 = s1[5], s1[7]
            y0, y1 = s0[0], s1[0]
            tris = [
                ([(y0, zl0), (y0, zt0), (y1, zt1)],
                 [(side * hl0, y0, zl0), (side * ht0, y0, zt0),
                  (side * ht1, y1, zt1)]),
                ([(y0, zl0), (y1, zt1), (y1, zl1)],
                 [(side * hl0, y0, zl0), (side * ht1, y1, zt1),
                  (side * hl1, y1, zl1)]),
            ]
            for tri2d, tri3d in tris:
                clip = tri2d
                if tri_area(clip) < 0.0:
                    clip = list(reversed(clip))
                piece = list(pts_yz)
                for q in range(3):
                    piece = clip_by_edge(piece, clip[q], clip[(q + 1) % 3])
                    if len(piece) < 3:
                        break
                if len(piece) < 3:
                    continue
                # убираем дубли подряд
                clean = []
                for pt in piece:
                    if not clean or abs(pt[0] - clean[-1][0]) > 1e-7 or abs(pt[1] - clean[-1][1]) > 1e-7:
                        clean.append(pt)
                if len(clean) > 1 and abs(clean[0][0] - clean[-1][0]) < 1e-7 and abs(clean[0][1] - clean[-1][1]) < 1e-7:
                    clean.pop()
                if len(clean) < 3 or abs(tri_area(clean)) < 1e-6:
                    continue
                # 3D-плоскость исходного треугольника кузова
                p0, p1, p2 = tri3d
                ux, uy, uz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
                vx, vy, vz = p2[0] - p0[0], p2[1] - p0[1], p2[2] - p0[2]
                nx = uy * vz - uz * vy
                ny = uz * vx - ux * vz
                nz = ux * vy - uy * vx
                nl = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
                nx, ny, nz = nx / nl, ny / nl, nz / nl
                if nx * side < 0.0:
                    nx, ny, nz = -nx, -ny, -nz
                verts = []
                for (yy, zz) in clean:
                    if abs(nx) < 1e-9:
                        xx = p0[0]
                    else:
                        xx = p0[0] - (ny * (yy - p0[1]) + nz * (zz - p0[2])) / nx
                    verts.append((xx + nx * offset, yy + ny * offset,
                                  zz + nz * offset))
                n = len(verts)
                faces = [(0, i2, i2 + 1) for i2 in range(1, n - 1)]
                if _newell_orient(verts, (side, 0.0, 0.0)) < 0.0:
                    faces = [tuple(reversed(f)) for f in faces]
                _add_part(parts, '%s_%d' % (name, idx), mat, verts, faces,
                          closed=False)
                idx += 1

    def add_side_badge_poly(name, side, pts_yz, offset=0.020,
                            mat='BadgeGold', z_knee=0.980):
        """Эмблема-наклейка на борту: полигон режется по перегибу борта
        z=0.980 и каждая половина кладётся веером на свою плоскость, иначе
        веер через перегиб проваливается под белую панель двери."""
        for keep_above in (False, True):
            poly = _clip_poly_z(pts_yz, z_knee, keep_above)
            if len(poly) < 3:
                continue
            ring = [(side * (side_slant_x(y, z) + offset), y, z)
                    for (y, z) in poly]
            cy = sum(p[1] for p in ring) / len(ring)
            cz = sum(p[2] for p in ring) / len(ring)
            center = (side * (side_slant_x(cy, cz) + offset), cy, cz)
            verts = [center] + ring
            n = len(ring)
            faces = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
            if _newell_orient(verts, (side, 0.0, 0.0)) < 0.0:
                faces = [(a, c, b) for (a, b, c) in faces]
            _add_part(parts, name, mat, verts, faces, closed=False)

    side_windows = [
        ('SideGlass_Front', [(-0.95, 1.06), (0.06, 1.06),
                             (0.06, 1.70), (-0.95, 1.416)]),
        ('SideGlass_Rear', [(0.12, 1.06), (1.12, 1.06),
                            (1.12, 1.43), (0.12, 1.70)]),
    ]
    # --- белая верхняя часть двери (поднимает дверь до стекла) ---
    def add_slant_panel(name, side, y0, y1, z0, z1, offset=0.012,
                        mat='BodyWhite', ny=24, nz=4):
        verts = []
        for iy in range(ny + 1):
            y = y0 + (y1 - y0) * iy / float(ny)
            for iz in range(nz + 1):
                z = z0 + (z1 - z0) * iz / float(nz)
                x = side * (side_slant_x(y, z) + offset)
                verts.append((x, y, z))
        faces = []
        for iy in range(ny):
            for iz in range(nz):
                a = iy * (nz + 1) + iz
                b = (iy + 1) * (nz + 1) + iz
                c = b + 1
                d = a + 1
                faces.append((a, b, c))
                faces.append((a, c, d))
        if _newell_orient(verts, (side, 0.0, 0.0)) < 0.0:
            faces = [tuple(reversed(f)) for f in faces]
        _add_part(parts, name, mat, verts, faces, closed=False)

    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_slant_panel('DoorUpperWhite_' + tag, side, -1.02, 0.82,
                        0.980, 1.050, offset=0.006)
        for wname, wpoly in side_windows:
            add_side_glass_poly(wname + '_' + tag, side, wpoly,
                                offset=0.008)

    # --- жабо под лобовым ---
    add_box(parts, 'CowlVent', 'TrimDark', (0.0, -0.99, 1.432),
            (1.24, 0.05, 0.020), bevel=0.004)

    # --- фары: тёмный корпус во всю ширину, центральная LED-полоса,
    #     основные блоки фар по краям, янтарные поворотники на крыльях ---
    add_box(parts, 'HeadlightHousing', 'TrimDark', (0.0, -2.487, 0.725),
            (1.86, 0.018, 0.072), bevel=0.004)
    add_box(parts, 'LightBarCenter', 'LightWhite', (0.0, -2.499, 0.725),
            (1.04, 0.018, 0.024), bevel=0.004)
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_box(parts, 'Headlight_' + tag, 'HeadlightCream',
                (side * 0.67, -2.500, 0.725), (0.38, 0.022, 0.046), bevel=0.006)
        add_box(parts, 'HeadlightInner_' + tag, 'LightWhite',
                (side * 0.51, -2.502, 0.725), (0.12, 0.020, 0.040), bevel=0.004)
        add_box(parts, 'TurnSignal_' + tag, 'Amber',
                (side * 0.985, -2.40, 0.655), (0.028, 0.12, 0.040), bevel=0.005)

    # --- передний бампер: чёрный, центральный воздухозаборник с ребром,
    #     LED-секции в тёмных рамках ---
    add_box(parts, 'FrontBumper', 'BodyBlack', (0.0, -2.48, 0.545),
            (1.98, 0.22, 0.265), bevel=0.030)
    add_box(parts, 'FrontSkid', 'TrimDark', (0.0, -2.45, 0.405),
            (1.30, 0.16, 0.065), bevel=0.008)
    add_box(parts, 'FrontIntake', 'TrimDark', (0.0, -2.592, 0.505),
            (0.52, 0.012, 0.060), bevel=0.004)
    add_box(parts, 'FrontIntakeRib', 'PushBarGray', (0.0, -2.598, 0.505),
            (0.46, 0.008, 0.014), bevel=0.002)
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_box(parts, 'BumperLEDBezel_' + tag, 'TrimDark',
                (side * 0.58, -2.590, 0.505), (0.31, 0.016, 0.078), bevel=0.005)
        add_box(parts, 'BumperLED_' + tag, 'LightWhite',
                (side * 0.58, -2.600, 0.505), (0.25, 0.014, 0.046), bevel=0.004)

    # --- зеркала: чёрные угловатые блоки у основания стойки ---
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_box(parts, 'Mirror_' + tag, 'BodyBlack',
                (side * 1.085, -0.86, 1.12), (0.17, 0.09, 0.10), bevel=0.012)
        add_box(parts, 'MirrorArm_' + tag, 'BodyBlack',
                (side * 0.97, -0.86, 1.12), (0.11, 0.050, 0.040), bevel=0.006)
        add_box(parts, 'MirrorGlass_' + tag, 'MirrorGlass',
                (side * 1.085, -0.812, 1.12), (0.12, 0.008, 0.060), bevel=0.004)

    # --- чёрная корма: тёмный корпус фонаря, красная LED-полоса во всю
    #     ширину, блоки по краям, фонари заднего хода и катафоты ---
    add_box(parts, 'RearBumper', 'BodyBlack', (0.0, 2.50, 0.55),
            (1.94, 0.16, 0.24), bevel=0.028)
    add_box(parts, 'RearSkid', 'TrimDark', (0.0, 2.52, 0.405),
            (1.20, 0.10, 0.06), bevel=0.008)
    add_box(parts, 'TailHousing', 'TrimDark', (0.0, 2.487, 0.990),
            (1.88, 0.018, 0.080), bevel=0.004)
    add_box(parts, 'TailBarCenter', 'TailRed', (0.0, 2.499, 0.990),
            (1.04, 0.018, 0.028), bevel=0.004)
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_box(parts, 'TailLight_' + tag, 'TailRed',
                (side * 0.67, 2.500, 0.990), (0.38, 0.022, 0.052), bevel=0.006)
        add_box(parts, 'TailLightInner_' + tag, 'LightRed',
                (side * 0.51, 2.502, 0.990), (0.12, 0.020, 0.042), bevel=0.004)
        add_box(parts, 'ReverseLight_' + tag, 'LightWhite',
                (side * 0.60, 2.583, 0.560), (0.20, 0.014, 0.045), bevel=0.004)
        add_box(parts, 'RearReflector_' + tag, 'TailRed',
                (side * 0.82, 2.585, 0.600), (0.10, 0.012, 0.045), bevel=0.004)
    add_box(parts, 'TailgateTrim', 'TrimDark', (0.0, 2.487, 1.095),
            (1.30, 0.014, 0.030), bevel=0.004)

    # --- крыша: мигалка на кронштейнах-ножках с поперечной балкой и
    #     болтами, кабель по стеклу к блоку на опорной плите, антенны ---
    add_police_lightbar(
        parts, 'Lightbar', ['LightBlue', 'LightWhite', 'LightBlue'],
        0.0, -0.15, 1.842, weights=[0.36, 0.28, 0.36])
    add_box(parts, 'LightbarRail', 'TrimDark', (0.0, -0.15, 1.825),
            (1.10, 0.20, 0.030), bevel=0.006)
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_box(parts, 'LightbarFoot_' + tag, 'PushBarGray',
                (side * 0.40, -0.15, 1.780), (0.14, 0.20, 0.072), bevel=0.012)
        add_box(parts, 'LightbarBolt_' + tag, 'ChromeTrim',
                (side * 0.40, -0.253, 1.825), (0.035, 0.012, 0.035),
                bevel=0.003)

    def roof_z_at(y):
        if y <= ROOF_PEAK_Y:
            return 0.80 + (1.81 - 0.80) * (y + 2.48) / 2.33
        return 1.81 - (1.81 - 1.16) * (y - ROOF_PEAK_Y) / (2.48 - ROOF_PEAK_Y)

    add_flat_quad(parts, 'RoofCable', 'TrimDark', [
        (0.20, -0.12, roof_z_at(-0.12) + 0.020),
        (0.25, -0.12, roof_z_at(-0.12) + 0.020),
        (0.25, 0.20, roof_z_at(0.20) + 0.020),
        (0.20, 0.20, roof_z_at(0.20) + 0.020),
    ], (0.0, 0.24, 1.0))
    add_box(parts, 'RoofUnitBase', 'PushBarGray', (0.0, 0.35, 1.700),
            (0.50, 0.22, 0.035), bevel=0.005)
    add_box(parts, 'RoofUnit', 'TrimDark', (0.0, 0.35, 1.762),
            (0.40, 0.15, 0.095), bevel=0.010)
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_box(parts, 'AntennaBase_' + tag, 'PushBarGray',
                (side * 0.33, 0.45, 1.678), (0.045, 0.045, 0.030), bevel=0.005)
        add_box(parts, 'Antenna_' + tag, 'TrimDark',
                (side * 0.33, 0.45, 1.90), (0.014, 0.014, 0.42), bevel=0.002)
        add_box(parts, 'RearSideMarker_' + tag, 'TailRed',
                (side * 0.990, 2.33, 0.74), (0.030, 0.10, 0.040), bevel=0.004)

    # --- печать LVMPD на двери + серые пластиковые расширители арок ---
    seal_cy, seal_cz = 0.24, 0.900
    # трапециевидные чёрные расширители арок как на фото Cybertruck
    flare_rel = [(-0.60, -0.10), (-0.58, 0.06), (-0.44, 0.44),
                 (-0.34, 0.56), (0.34, 0.56), (0.44, 0.44),
                 (0.58, 0.06), (0.60, -0.10)]
    well_rel = [(-0.48, -0.10), (-0.46, 0.05), (-0.36, 0.38),
                (-0.27, 0.47), (0.27, 0.47), (0.36, 0.38),
                (0.46, 0.05), (0.48, -0.10)]
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_side_badge_poly('DoorSealOuter_' + tag, side,
                             _circle_pts(seal_cy, seal_cz, 0.150, 20),
                             offset=0.008, mat='BadgeGold')
        add_side_badge_poly('DoorSealInner_' + tag, side,
                             _circle_pts(seal_cy, seal_cz, 0.125, 20),
                             offset=0.010, mat='BadgeNavy')
        add_side_badge_poly('DoorSealStar_' + tag, side,
                             _star_pts(seal_cy, seal_cz, 0.102),
                             offset=0.012, mat='BadgeGold')
        for axle_y, atag in ((AXLE_FRONT_Y, 'F'), (AXLE_REAR_Y, 'R')):
            add_body_panel_poly(
                parts, 'Flare_%s_%s' % (atag, tag), 'PushBarGray', side,
                [(axle_y + dy, WHEEL_Z + dz) for (dy, dz) in flare_rel],
                offset=0.004)
            add_body_panel_poly(
                parts, 'WheelWell_%s_%s' % (atag, tag), 'WheelWell', side,
                [(axle_y + dy, WHEEL_Z + dz) for (dy, dz) in well_rel],
                offset=0.008)
        add_box(parts, 'SideStep_' + tag, 'BodyBlack',
                (side * 1.01, 0.06, 0.455), (0.10, 2.04, 0.065), bevel=0.010)
        # тонкие швы дверей/борта как на фото
        for sy in (-1.00, -0.08, 0.88):
            add_body_panel_poly(
                parts, 'DoorSeam_%s_%s' % (str(sy).replace('.', 'p').replace('-', 'm'), tag),
                'TrimDark', side,
                [(sy - 0.008, 0.48), (sy + 0.008, 0.48),
                 (sy + 0.008, 0.98), (sy - 0.008, 0.98)],
                offset=0.004)

    # --- колёса: 6-гранные внедорожные шины + чёрные диски с колпаком ---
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
        add_hex_prism_x(parts, 'Wheel_' + tag + '_Cap', 'ChromeTrim',
                        side * (HUB_X + 0.018), y, WHEEL_Z, 0.072, 0.020)

    return parts


PARTS = build_car_parts()

# Надписи ливреи Crown Victoria (золотые буквы на белом кузове):
# (имя, текст, материал, x-плоскость, y-центр, z-низ, ширина, высота, наклон,
#  межбуквенный интервал, жирность). POLICE — на переднем крыле (над аркой) и
# на задней четверти, «116» — чёрный номер у стойки A, перед гербом на двери.
LIVERY_TEXT = [
    # чёрное переднее крыло: белая надпись «Partners with the Community»
    ('Text_Partners', 'Partners with the Community', 'LetterWhite', 1.024,
     -1.74, 0.915, 0.72, 0.046, 0.04, 0.94, 0.010),
    # белая дверь: Metropolitan Police Department + крупное POLICE
    ('Text_Metro', 'METROPOLITAN POLICE DEPARTMENT', 'TrimDark', 1.018,
     -0.48, 1.002, 0.80, 0.040, 0.04, 0.94, 0.008),
    ('Text_Police', 'POLICE', 'TrimDark', 1.020,
     -0.50, 0.770, 0.84, 0.190, 0.08, 0.96, 0.045),
    # чёрный задний борт: белая надпись LVMPD
    ('Text_LVMPD', 'LVMPD', 'LetterWhite', 1.024,
     1.20, 0.840, 0.33, 0.075, 0.10, 0.96, 0.018),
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
        'FrontText_MetroPolice', 'METROPOLITAN POLICE', 'LetterWhite', materials,
        -2.596, 0.0, 0.618, 0.92, 0.052, fatten=0.010, space=0.96,
        parent=parent))
    objs.append(_make_rear_text_mesh(
        'RearText_Police', 'POLICE', 'LetterWhite', materials,
        2.494, 0.0, 0.79, 0.78, 0.115, fatten=0.022, space=0.96,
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

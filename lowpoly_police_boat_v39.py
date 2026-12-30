# -*- coding: utf-8 -*-
"""
Low-poly полицейский катер NYPD (Harbor Patrol boat, «POLICE / MARINE 1») — v39.
По фото: тёмно-синий корпус с серебристо-белой полосой по борту и чёрной
надписью POLICE на полосе, белая надпись MARINE 1 на тёмно-синей кормовой
части борта, серебристая каюта с тёмными окнами, щитом-эмблемой NYPD на
борту каюты, белой крышей и козырьком, носовые и кормовые леера из
серебристых труб, белый радиолокатор и световая балка (красный/белый/синий)
на крыше, прожектор, мачта со знаменем полиции (синее полотнище с золотой
каймой, щитом-эмблемой со звездой и надписью POLICE) и антеннами, два подвесных
мотора
на транце, люки на палубе, кнехты, ходовые огни.
Стиль серии (как lowpoly_nypd_van_v29.py / lowpoly_nypd_truck_v26.py):
пастель/фаски, реальный свет (Sun + холодный World), оливковый фон,
ортокамера 3/4 сверху (1200×800, EEVEE, AgX).

Длина ~9.3 м (без моторов), ширина ~3.0 м, высота с мачтой ~3.9 м.
Запуск: Blender → Scripting → New → вставить → Run Script.
Рендер: render_v39.png рядом со скриптом.
"""
import math
import os

# ============================================================================
#  ПАЛИТРА (имя -> (hex, roughness, metallic))
# ============================================================================
MATERIALS = {
    'HullNavy':        ('#1A335C', 0.45, 0.0),
    'HullNavyDark':    ('#101C33', 0.50, 0.0),
    'HullBand':        ('#D6D9DC', 0.40, 0.0),
    'HullBottom':      ('#1A1D22', 0.85, 0.0),
    'DeckGray':        ('#B9BEC2', 0.70, 0.0),
    'DeckHatch':       ('#8A9198', 0.72, 0.0),
    'CabinSilver':     ('#C9CDD0', 0.48, 0.0),
    'CabinWhite':      ('#E4E6E8', 0.50, 0.0),
    'GlassDark':       ('#17263F', 0.55, 0.0),
    'GlassWindshield': ('#223754', 0.45, 0.0),
    'LetterWhite':     ('#F5F3EE', 0.78, 0.0),
    'LetterDark':      ('#0F1218', 0.78, 0.0),
    'TrimDark':        ('#181B21', 0.80, 0.0),
    'RailSilver':      ('#C8CDD2', 0.38, 0.25),
    'OutboardDark':    ('#1B1F26', 0.62, 0.0),
    'OutboardSilver':  ('#9EA4AA', 0.45, 0.15),
    'BeaconRed':       ('#D02B2B', 0.35, 0.0),
    'LightWhite':      ('#F0EEE8', 0.35, 0.0),
    'LightBlue':       ('#2B5FD0', 0.35, 0.0),
    'HeadlightCream':  ('#DDE3E6', 0.50, 0.0),
    'Gold':            ('#D4A62A', 0.45, 0.15),
    'EmblemBlue':      ('#1B3A6B', 0.55, 0.0),
    'FlagField':       ('#1E3A72', 0.85, 0.0),
    'FlagInner':       ('#0F1E3C', 0.80, 0.0),
    'FlagWhite':       ('#F2F0EA', 0.85, 0.0),
    'NavRed':          ('#C22A28', 0.50, 0.0),
    'NavGreen':        ('#1F7A43', 0.50, 0.0),
}

GROUND_HEX = '#5C8249'
BAND_HEX = '#628651'

RENDER_W, RENDER_H = 1200, 800          # 3:2
RENDER_NAME = 'render_v39.png'

# --- камера: ортография, 3/4 сверху, нос вправо-вниз ---
CAM_AZIMUTH_DEG = -45.0
CAM_ELEVATION_DEG = 33.0
CAM_TARGET = (0.0, 0.15, 1.35)
CAM_DISTANCE = 17.0
CAM_FILL = 0.86
SUN_STRENGTH = 4.2
SUN_ANGLE_DEG = 1.4
WORLD_RGB = (0.42, 0.46, 0.54)
WORLD_STRENGTH = 0.48
VIEW_EXPOSURE = 0.50

# ============================================================================
#  ЧАСТЬ 1. ГЕОМЕТРИЯ (чистый Python, без bpy — для проверки/превью)
# ============================================================================

# Поперечные сечения корпуса (нос = -Y, корма = +Y, вверх = +Z):
# (y, z_днища, w_днища, z_скулы, w_скулы, z_низа_полосы, x_полосы,
#  z_верха_полосы, z_планширя, x_планширя)
HULL_STATIONS = [
    (-4.72, 0.80, 0.015, 0.96, 0.03, 1.36, 0.035, 1.54, 1.92, 0.04),
    (-4.50, 0.46, 0.06, 0.80, 0.30, 1.22, 0.36, 1.56, 1.84, 0.35),
    (-3.80, 0.20, 0.13, 0.60, 0.80, 1.08, 0.98, 1.51, 1.74, 0.94),
    (-2.70, 0.06, 0.20, 0.44, 1.12, 0.92, 1.40, 1.37, 1.60, 1.36),
    (-1.20, 0.00, 0.26, 0.34, 1.27, 0.80, 1.52, 1.24, 1.48, 1.46),
    ( 0.80, 0.00, 0.28, 0.32, 1.29, 0.78, 1.52, 1.22, 1.44, 1.48),
    ( 2.80, 0.00, 0.28, 0.32, 1.29, 0.80, 1.52, 1.20, 1.42, 1.48),
    ( 4.30, 0.06, 0.30, 0.36, 1.25, 0.86, 1.48, 1.20, 1.40, 1.44),
    ( 4.60, 0.16, 0.32, 0.42, 1.21, 0.90, 1.44, 1.20, 1.38, 1.40),
]


def _hull_field(y, idx):
    st = HULL_STATIONS
    if y <= st[0][0]:
        return st[0][idx]
    if y >= st[-1][0]:
        return st[-1][idx]
    for a, b in zip(st, st[1:]):
        if a[0] <= y <= b[0]:
            t = (y - a[0]) / (b[0] - a[0])
            return a[idx] + (b[idx] - a[idx]) * t
    return st[-1][idx]


def sheer_z(y):
    return _hull_field(y, 8)


def sheer_x(y):
    return _hull_field(y, 9)


def deck_z(y):
    return sheer_z(y)


def _xpair(side, inner, outer):
    a, b = side * inner, side * outer
    return (min(a, b), max(a, b))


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


def add_hexa(parts, name, mat, yb0, yb1, zb, xb0, xb1,
             yt0, yt1, zt, xt0, xt1, bevel=0.0, smooth=False,
             bevel_segments=1, face_mats=None):
    """Шестигранная призма: нижний прямоугольник (yb, xb, zb) и верхний
    (yt, xt, zt). Позволяет наклонные стенки/стойки. Порядок граней:
    (низ, верх, перед -Y, право +X, зад +Y, лево -X)."""
    verts = [
        (xb0, yb0, zb), (xb1, yb0, zb), (xb1, yb1, zb), (xb0, yb1, zb),
        (xt0, yt0, zt), (xt1, yt0, zt), (xt1, yt1, zt), (xt0, yt1, zt),
    ]
    faces = [
        (0, 3, 2, 1), (4, 5, 6, 7),
        (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7),
    ]
    _add_part(parts, name, mat, verts, faces, closed=True, bevel=bevel,
              smooth=smooth, bevel_segments=bevel_segments,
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
    if nx * normal_hint[0] + ny * normal_hint[1] + nz * normal_hint[2] < 0.0:
        return -1.0
    return 1.0


def add_flat_quad(parts, name, mat, pts, normal_hint):
    if _newell_orient(pts, normal_hint) < 0.0:
        pts = list(reversed(pts))
    _add_part(parts, name, mat, pts, [tuple(range(len(pts)))], closed=False)


def add_cyl_axis(parts, name, mat, p0, p1, r, n=12, smooth=True):
    """Цилиндр вдоль произвольной оси p0->p1 (n-гранная призма)."""
    dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
    dl = math.sqrt(dx * dx + dy * dy + dz * dz) or 1.0
    dx, dy, dz = dx / dl, dy / dl, dz / dl
    if abs(dz) > 0.9:
        ux, uy, uz = 1.0, 0.0, 0.0
    else:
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


def _extrude_x_profile(x0, x1, poly_yz, mat, verts, faces, face_mats):
    """Выдавливает 2D-профиль (y,z) вдоль X: торцы + боковины."""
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


def add_police_lightbar(parts, name, cols, cx, cy, z0, weights=None,
                        half_len=0.600):
    """Мигалка на крыше одним цельным мешем: тёмный плинтус + цветные линзы
    со скосами + тёмные рёбра между секциями."""
    verts, faces, face_mats = [], [], []
    x0, x1 = cx - half_len, cx + half_len

    by = 0.136
    base_prof = [
        (cy - by, z0 - 0.004), (cy + by, z0 - 0.004),
        (cy + by, z0 + 0.024), (cy + by - 0.016, z0 + 0.042),
        (cy - by + 0.016, z0 + 0.042), (cy - by, z0 + 0.024),
    ]
    _extrude_x_profile(x0 - 0.022, x1 + 0.022, base_prof, 'TrimDark',
                       verts, faces, face_mats)

    z_lo = z0 + 0.042
    z_hi = z0 + 0.128
    ly = 0.110
    y_lo, y_hi = cy - ly, cy + ly
    c_top, c_bot = 0.032, 0.012
    lens_prof = [
        (y_lo, z_lo + c_bot), (y_lo + c_bot, z_lo),
        (y_hi - c_bot, z_lo), (y_hi, z_lo + c_bot),
        (y_hi, z_hi - c_top), (y_hi - c_top, z_hi),
        (y_lo + c_top, z_hi), (y_lo, z_hi - c_top),
    ]
    rib_w = 0.010
    n = len(cols)
    if weights is None:
        weights = [1.0] * n
    total_w = (x1 - x0) - rib_w * (n - 1)
    rib_prof = [
        (y_lo + 0.016, z_lo), (y_hi - 0.016, z_lo),
        (y_hi - 0.016, z_lo + 0.062), (y_hi - 0.034, z_lo + 0.082),
        (y_lo + 0.034, z_lo + 0.082), (y_lo + 0.016, z_lo + 0.062),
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


def add_hull(parts):
    """Корпус-лофт по HULL_STATIONS: днище, синие скулы, серебристо-белая
    полоса по борту (тёмно-синяя на кормовой части), тёмный планширь, палуба."""
    verts = []
    rings = []
    for st in HULL_STATIONS:
        y, zb, wb, zc, wc, zbb, xb, zbt, zs, xs = st
        ring_pts = [
            ( wb, y, zb), ( wc, y, zc), ( xb, y, zbb), ( xb, y, zbt), ( xs, y, zs),
            (-xs, y, zs), (-xb, y, zbt), (-xb, y, zbb), (-wc, y, zc), (-wb, y, zb),
        ]
        ring = []
        for p in ring_pts:
            ring.append(len(verts))
            verts.append(p)
        rings.append(ring)
    faces = []
    face_mats = []
    n = 10
    for i in range(len(rings) - 1):
        a, b = rings[i], rings[i + 1]
        for k in range(n):
            k2 = (k + 1) % n
            f = (a[k], a[k2], b[k2], b[k])
            cy = sum(verts[j][1] for j in f) / 4.0
            faces.append(f)
            if k in (0, 1, 7, 8):
                fm = 'HullNavy'
            elif k == 9:
                fm = 'HullBottom'
            elif k in (2, 6):
                fm = 'HullNavyDark' if cy > 2.1 else 'HullBand'
            elif k == 4:
                fm = 'DeckGray'
            else:
                fm = 'HullNavyDark'
            face_mats.append(fm)
    faces.append(tuple(reversed(rings[0])))
    face_mats.append('HullNavyDark')
    faces.append(tuple(rings[-1]))
    face_mats.append('HullNavyDark')
    _add_part(parts, 'Hull', face_mats[0], verts, faces, closed=True,
              face_mats=face_mats)


def add_shield(parts, name, side, yc, zc, scale=1.0, x_surf=0.946):
    """Щит-эмблема NYPD накладкой на борт каюты (золото/синий/золото)."""
    outer = [(-0.115, 0.160), (0.115, 0.160), (0.150, 0.075),
             (0.125, -0.050), (0.0, -0.190), (-0.125, -0.050),
             (-0.150, 0.075)]
    inner = [(y * 0.76, z * 0.76) for (y, z) in outer]
    star = [(0.0, 0.070), (0.036, 0.0), (0.0, -0.070), (-0.036, 0.0)]
    for tag, pts, mat, off in (
        ('Outer', outer, 'Gold', 0.0),
        ('Inner', inner, 'EmblemBlue', 0.005),
        ('Star', star, 'Gold', 0.010),
    ):
        p = [(side * (x_surf + off), yc + dy * scale, zc + dz * scale)
             for (dy, dz) in pts]
        add_flat_quad(parts, '%s_%s_%s' % (name, tag, 'L' if side > 0 else 'R'),
                      mat, p, (side, 0.0, 0.0))


def add_cleat(parts, name, x, y, z, along_y=True):
    """Кнехт: горизонтальная планка на двух стойках."""
    if along_y:
        add_box(parts, name + '_Bar', 'RailSilver', (x, y, z + 0.075),
                (0.05, 0.26, 0.045), bevel=0.012)
        for i, dy in enumerate((-0.085, 0.085)):
            add_box(parts, '%s_Post%d' % (name, i), 'RailSilver',
                    (x, y + dy, z + 0.04), (0.04, 0.045, 0.08))
    else:
        add_box(parts, name + '_Bar', 'RailSilver', (x, y, z + 0.075),
                (0.26, 0.05, 0.045), bevel=0.012)
        for i, dx in enumerate((-0.085, 0.085)):
            add_box(parts, '%s_Post%d' % (name, i), 'RailSilver',
                    (x + dx, y, z + 0.04), (0.045, 0.04, 0.08))


def build_boat_parts():
    parts = []

    # ------------------------------------------------ корпус + палуба
    add_hull(parts)

    # ------------------------------------------------ привал (rub rail)
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        nodes = []
        for st in HULL_STATIONS:
            y, xs, zs = st[0], st[9], st[8]
            nodes.append((side * (xs + 0.022), y, zs - 0.025))
        for i in range(len(nodes) - 1):
            add_cyl_axis(parts, 'RubRail_%s_%d' % (tag, i), 'TrimDark',
                         nodes[i], nodes[i + 1], 0.034, n=8)

    # ------------------------------------------------ каюта (рубка)
    add_hexa(parts, 'Cabin_Base', 'CabinSilver',
             -0.86, 1.72, 1.36, -1.00, 1.00,
             -0.86, 1.72, 1.70, -1.00, 1.00,
             bevel=0.025)
    add_hexa(parts, 'Cabin_Glass', 'GlassDark',
             -0.80, 1.62, 1.70, -0.94, 0.94,
             -0.48, 1.52, 2.22, -0.94, 0.94,
             face_mats=['GlassDark', 'GlassDark', 'GlassWindshield',
                        'GlassDark', 'GlassDark', 'GlassDark'])
    add_hexa(parts, 'Cabin_Roof', 'CabinWhite',
             -0.64, 1.66, 2.22, -1.05, 1.05,
             -0.64, 1.66, 2.40, -1.02, 1.02,
             bevel=0.035, bevel_segments=2)

    # стойки, подоконные и надоконные балки, ручки дверей
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        x0, x1 = _xpair(side, 0.93, 0.975)
        add_hexa(parts, 'Pillar_A_' + tag, 'CabinSilver',
                 -0.86, -0.78, 1.70, x0, x1,
                 -0.54, -0.46, 2.22, x0, x1)
        for j, yc in enumerate((-0.06, 0.74)):
            add_box(parts, 'Pillar_Mid%d_%s' % (j + 1, tag), 'CabinSilver',
                    (side * 0.953, yc, 1.96), (0.035, 0.085, 0.52),
                    bevel=0.008)
        add_box(parts, 'Pillar_Rear_' + tag, 'CabinSilver',
                (side * 0.953, 1.575, 1.96), (0.035, 0.10, 0.52),
                bevel=0.008)
        add_box(parts, 'Window_Sill_' + tag, 'CabinSilver',
                (side * 0.953, 0.40, 1.735), (0.035, 2.40, 0.07),
                bevel=0.008)
        add_box(parts, 'Window_Top_' + tag, 'CabinSilver',
                (side * 0.953, 0.36, 2.185), (0.035, 2.28, 0.07),
                bevel=0.008)
        add_box(parts, 'Door_Handle_' + tag, 'TrimDark',
                (side * 0.988, 0.28, 1.82), (0.022, 0.16, 0.045),
                bevel=0.008)
        add_shield(parts, 'Cabin_Emblem', side, -0.40, 1.97, 1.0)

    # рама лобового стекла (накладки по наклонной плоскости остекления)
    def ws_y(z):
        return -0.80 + (z - 1.70) * ((-0.48 + 0.80) / (2.22 - 1.70))

    add_flat_quad(parts, 'Windshield_Divider', 'CabinSilver', [
        (-0.035, ws_y(1.70) - 0.014, 1.70), (0.035, ws_y(1.70) - 0.014, 1.70),
        (0.035, ws_y(2.22) - 0.014, 2.22), (-0.035, ws_y(2.22) - 0.014, 2.22),
    ], (0.0, -1.0, 0.0))
    add_flat_quad(parts, 'Windshield_TopFrame', 'CabinSilver', [
        (-0.93, ws_y(2.15) - 0.014, 2.15), (0.93, ws_y(2.15) - 0.014, 2.15),
        (0.93, ws_y(2.22) - 0.014, 2.22), (-0.93, ws_y(2.22) - 0.014, 2.22),
    ], (0.0, -1.0, 0.0))
    add_flat_quad(parts, 'Windshield_BottomFrame', 'CabinSilver', [
        (-0.93, ws_y(1.70) - 0.014, 1.70), (0.93, ws_y(1.70) - 0.014, 1.70),
        (0.93, ws_y(1.77) - 0.014, 1.77), (-0.93, ws_y(1.77) - 0.014, 1.77),
    ], (0.0, -1.0, 0.0))

    # ------------------------------------------------ крыша: радар, мигалка,
    # прожектор, сирена, поручни, мачта с флагом, антенны
    add_cyl_axis(parts, 'Radar_Base', 'TrimDark',
                 (0.0, -0.18, 2.40), (0.0, -0.18, 2.47), 0.235, n=16)
    add_cyl_axis(parts, 'Radar_Dome', 'CabinWhite',
                 (0.0, -0.18, 2.47), (0.0, -0.18, 2.66), 0.205, n=18)
    add_police_lightbar(parts, 'Lightbar',
                        ['BeaconRed', 'LightWhite', 'LightBlue',
                         'LightBlue', 'LightWhite', 'BeaconRed'],
                        cx=0.0, cy=0.42, z0=2.40)
    add_box(parts, 'Roof_Siren', 'CabinWhite', (0.58, 0.05, 2.47),
            (0.16, 0.26, 0.14), bevel=0.03)
    add_box(parts, 'Roof_Siren_Front', 'TrimDark', (0.58, -0.085, 2.47),
            (0.11, 0.02, 0.09))

    add_cyl_axis(parts, 'Searchlight_Pole', 'RailSilver',
                 (-0.58, -0.12, 2.40), (-0.58, -0.12, 2.53), 0.035, n=8)
    add_cyl_axis(parts, 'Searchlight_Head', 'CabinWhite',
                 (-0.58, -0.16, 2.60), (-0.58, -0.36, 2.63), 0.10, n=12)
    add_cyl_axis(parts, 'Searchlight_Lens', 'HeadlightCream',
                 (-0.58, -0.365, 2.631), (-0.58, -0.382, 2.633), 0.086, n=12)

    # поручни по краям крыши
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        posts = []
        for j, yc in enumerate((-0.45, 0.15, 0.80, 1.45)):
            p0 = (side * 0.95, yc, 2.40)
            p1 = (side * 0.95, yc, 2.58)
            add_cyl_axis(parts, 'RoofRail_Post%d_%s' % (j, tag),
                         'RailSilver', p0, p1, 0.022, n=8)
            posts.append(p1)
        for j in range(len(posts) - 1):
            add_cyl_axis(parts, 'RoofRail_%s_%d' % (tag, j), 'RailSilver',
                         posts[j], posts[j + 1], 0.022, n=8)

    # мачта со знаменем полиции: синее полотнище, золотая кайма,
    # щит-эмблема с пятиконечной звездой и надписью POLICE (текст в _add_livery)
    flag_y0, flag_y1 = 1.385, 2.115
    flag_z0, flag_z1 = 3.10, 3.74
    field_y0, field_y1 = 1.425, 2.075
    field_z0, field_z1 = 3.14, 3.70
    cy_f, cz_f, sc_f = 1.75, 3.525, 0.78
    shield_outer = [(-0.115, 0.160), (0.115, 0.160), (0.150, 0.075),
                    (0.125, -0.050), (0.0, -0.190), (-0.125, -0.050),
                    (-0.150, 0.075)]
    shield_inner = [(a * 0.76, b * 0.76) for (a, b) in shield_outer]
    star5 = []
    for k in range(10):
        ang = math.radians(90.0 + k * 36.0)
        r = (0.062 if k % 2 == 0 else 0.026) / sc_f
        star5.append((math.cos(ang) * r, 0.004 / sc_f + math.sin(ang) * r))
    for sgn in (-1.0, 1.0):
        tag = 'L' if sgn > 0 else 'R'
        x_fr, x_fd = 0.022 * sgn, 0.027 * sgn
        x_sh, x_in, x_st = 0.032 * sgn, 0.036 * sgn, 0.040 * sgn
        x_br1, x_br2 = 0.032 * sgn, 0.036 * sgn
        # золотая кайма (внешний прямоугольник)
        add_flat_quad(parts, 'Flag_Fringe_' + tag, 'Gold', [
            (x_fr, flag_y0, flag_z0), (x_fr, flag_y1, flag_z0),
            (x_fr, flag_y1, flag_z1), (x_fr, flag_y0, flag_z1),
        ], (sgn, 0.0, 0.0))
        # синее поле
        add_flat_quad(parts, 'Flag_Field_' + tag, 'FlagField', [
            (x_fd, field_y0, field_z0), (x_fd, field_y1, field_z0),
            (x_fd, field_y1, field_z1), (x_fd, field_y0, field_z1),
        ], (sgn, 0.0, 0.0))
        # тонкая золотая полоса-кант по верху и низу поля (знамя)
        for nm, z_a, z_b in (('Top', field_z1 - 0.030, field_z1 - 0.008),
                             ('Bot', field_z0 + 0.008, field_z0 + 0.030)):
            add_flat_quad(parts, 'Flag_Piping%s_%s' % (nm, tag), 'Gold', [
                (x_br1, field_y0 + 0.02, z_a), (x_br1, field_y1 - 0.02, z_a),
                (x_br1, field_y1 - 0.02, z_b), (x_br1, field_y0 + 0.02, z_b),
            ], (sgn, 0.0, 0.0))
        # щит: золото -> тёмно-синяя середина -> золотая звезда
        for nm, pts, mat, xp in (
            ('Outer', shield_outer, 'Gold', x_sh),
            ('Inner', shield_inner, 'FlagInner', x_in),
            ('Star', star5, 'Gold', x_st),
        ):
            add_flat_quad(parts, 'Flag_Shield_%s_%s' % (nm, tag), mat, [
                (xp, cy_f + dy * sc_f, cz_f + dz * sc_f) for (dy, dz) in pts
            ], (sgn, 0.0, 0.0))

    # антенны-хлысты
    add_cyl_axis(parts, 'Antenna_Whip_L', 'RailSilver',
                 (-0.52, 0.72, 2.40), (-0.52, 0.88, 4.02), 0.013, n=6)
    add_cyl_axis(parts, 'Antenna_Whip_R', 'RailSilver',
                 (0.48, 0.98, 2.40), (0.48, 1.40, 4.08), 0.013, n=6)

    # ------------------------------------------------ леера носовые (pulpit)
    bow_ys = (-0.95, -1.75, -2.55, -3.30, -3.95, -4.42)
    bow_tip = (0.0, -4.70, sheer_z(-4.70) + 0.46)
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        pts = []
        for y in bow_ys:
            x = side * max(0.10, sheer_x(y) * 0.88)
            z = sheer_z(y) + 0.42
            pts.append((x, y, z))
            add_cyl_axis(parts, 'BowRail_Post_%s_%d' % (tag, len(pts)),
                         'RailSilver', (x, y, sheer_z(y)), (x, y, z),
                         0.024, n=8)
        for i in range(len(pts) - 1):
            add_cyl_axis(parts, 'BowRail_%s_%d' % (tag, i), 'RailSilver',
                         pts[i], pts[i + 1], 0.028, n=8)
        add_cyl_axis(parts, 'BowRail_Tip_' + tag, 'RailSilver',
                     pts[-1], bow_tip, 0.028, n=8)
        # ходовые огни на носу (красный левый / зелёный правый)
        add_box(parts, 'NavLight_' + tag,
                'NavRed' if side > 0 else 'NavGreen',
                (side * 0.48, -4.30, sheer_z(-4.30) + 0.10),
                (0.06, 0.10, 0.075), bevel=0.012)
    add_cyl_axis(parts, 'BowRail_Post_Tip', 'RailSilver',
                 (0.0, -4.70, sheer_z(-4.70)), bow_tip, 0.024, n=8)

    # ------------------------------------------------ леера кормовые
    stern_ys = (1.95, 2.75, 3.55, 4.30)
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        pts = []
        for y in stern_ys:
            x = side * sheer_x(y) * 0.90
            z = sheer_z(y) + 0.38
            pts.append((x, y, z))
            add_cyl_axis(parts, 'SternRail_Post_%s_%d' % (tag, len(pts)),
                         'RailSilver', (x, y, sheer_z(y)), (x, y, z),
                         0.024, n=8)
        for i in range(len(pts) - 1):
            add_cyl_axis(parts, 'SternRail_%s_%d' % (tag, i), 'RailSilver',
                         pts[i], pts[i + 1], 0.028, n=8)

    # ------------------------------------------------ палуба: люки, кнехты
    # носовой люк (наклонная палуба — по высоте палубы в концах)
    for (nm, y0, y1, hw, mat) in (
        ('Deck_Hatch_Fore', -2.40, -1.65, 0.46, 'DeckHatch'),
        ('Deck_Hatch_Bow', -3.20, -2.80, 0.30, 'DeckHatch'),
    ):
        z0 = deck_z(y0) + 0.014
        z1 = deck_z(y1) + 0.014
        add_flat_quad(parts, nm, mat, [
            (-hw, y0, z0), (hw, y0, z0), (hw, y1, z1), (-hw, y1, z1),
        ], (0.0, 0.0, 1.0))

    # кормовой моторный люк
    zc_aft = deck_z(3.15)
    add_box(parts, 'Deck_EngineHatch', 'DeckHatch',
            (0.0, 3.15, zc_aft + 0.085), (1.50, 1.45, 0.17), bevel=0.035,
            bevel_segments=1)
    add_box(parts, 'Deck_EngineHatch_Lid', 'DeckGray',
            (0.0, 3.15, zc_aft + 0.178), (1.28, 1.22, 0.025), bevel=0.012)

    # носовая якорная площадка
    zc_bow = deck_z(-4.18)
    add_box(parts, 'Bow_Roller', 'RailSilver',
            (0.0, -4.18, zc_bow + 0.07), (0.18, 0.34, 0.10), bevel=0.02)

    # кнехты
    add_cleat(parts, 'Cleat_Fore_L', 1.02, -1.45, deck_z(-1.45))
    add_cleat(parts, 'Cleat_Fore_R', -1.02, -1.45, deck_z(-1.45))
    add_cleat(parts, 'Cleat_Aft_L', 1.10, 3.75, deck_z(3.75))
    add_cleat(parts, 'Cleat_Aft_R', -1.10, 3.75, deck_z(3.75))

    # ------------------------------------------------ подвесные моторы (2)
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        cx = side * 0.55
        add_box(parts, 'Outboard_Bracket_' + tag, 'TrimDark',
                (cx, 4.69, 1.02), (0.24, 0.24, 0.28), bevel=0.02)
        add_box(parts, 'Outboard_Cowl_' + tag, 'OutboardDark',
                (cx, 4.92, 1.22), (0.40, 0.55, 0.42), bevel=0.055,
                bevel_segments=2)
        add_box(parts, 'Outboard_Stripe_' + tag, 'OutboardSilver',
                (cx, 4.92, 1.20), (0.408, 0.558, 0.055), bevel=0.05,
                bevel_segments=2)
        add_box(parts, 'Outboard_Leg_' + tag, 'TrimDark',
                (cx, 4.94, 0.72), (0.22, 0.30, 0.60), bevel=0.02)
        add_box(parts, 'Outboard_Lower_' + tag, 'OutboardDark',
                (cx, 4.96, 0.30), (0.16, 0.46, 0.24), bevel=0.03)
        add_box(parts, 'Outboard_Plate_' + tag, 'OutboardDark',
                (cx, 4.98, 0.43), (0.30, 0.34, 0.025), bevel=0.01)
        add_box(parts, 'Outboard_Skeg_' + tag, 'TrimDark',
                (cx, 5.02, 0.11), (0.035, 0.22, 0.16))
        add_cyl_axis(parts, 'Outboard_Hub_' + tag, 'RailSilver',
                     (cx, 5.19, 0.30), (cx, 5.30, 0.30), 0.055, n=10)

    return parts


PARTS = build_boat_parts()

# Надписи ливреи: (имя, текст, материал, x-плоскость, y-центр, z-низ,
# ширина, высота, наклон, межбуквенный интервал, жирность).
LIVERY_TEXT = [
    # POLICE — крупно на серебристо-белой полосе борта
    ('Text_Police', 'POLICE', 'LetterDark', 1.532, -0.30, 0.88,
     1.70, 0.27, 0.0, 1.04, 0.038),
    # MARINE 1 — белым на тёмно-синей кормовой части борта
    ('Text_Marine1', 'MARINE 1', 'LetterWhite', 1.524, 3.28, 0.94,
     0.86, 0.14, 0.0, 1.0, 0.026),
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
    """Центрирует катер и подбирает ortho_scale под CAM_FILL."""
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
        # надпись POLICE на знамени полиции (плоскость полотнища, X = const)
        objs.append(_make_text_mesh(
            'Flag_Text_' + tag, 'POLICE', 'FlagWhite', materials, side,
            0.044, 1.75, 3.180, 0.50, 0.120, shear=0.0, fatten=0.042,
            space=1.04, parent=parent))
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
    """Земля и еле заметная светлая диагональная полоса (без города)."""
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
                     part['mat'], flat=not part.get('smooth', False),
                     closed=part['closed'],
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

# -*- coding: utf-8 -*-
"""
Low-poly Lamborghini Aventador Police (SCPD, стиль NFS: Hot Pursuit) — v16.
Низкий широкий клиновидный кузов, чёрный с белой полицейской ливреей:
белые клинья на капоте с эмблемой-печатью, белые двери с чёрной надписью
POLICE, синие/белые диагонали на заднем крыле, 911 на переднем крыле,
POLICE с обводкой на носу, белый номер, светодиодная мигалка на крыше.
Blender 4.x / 3.6 compatible (проверено на 5.3.1).
"""
import math
import os

# ============================================================================
#  ПАЛИТРА (имя -> (hex, roughness, metallic))
# ============================================================================
MATERIALS = {
    'BodyBlack':       ('#16181E', 0.86, 0.0),
    'BodyWhite':       ('#EAE3D9', 0.88, 0.0),
    'LetterWhite':     ('#F3F1EB', 0.80, 0.0),
    'LiveryBlue':      ('#16357A', 0.80, 0.0),
    'LightBlue':       ('#2B57E8', 0.35, 0.0),
    'LightRed':        ('#D02B2B', 0.35, 0.0),
    'LightWhite':      ('#E9EEF4', 0.35, 0.0),
    'GlassSide':       ('#0B1120', 0.80, 0.0),
    'GlassRear':       ('#16233E', 0.80, 0.0),
    'GlassWindshield': ('#1D2C4A', 0.70, 0.0),
    'TireBlack':       ('#14131A', 0.90, 0.0),
    'HubPale':         ('#D9CBC4', 0.85, 0.0),
    'HubDark':         ('#8E8A8F', 0.85, 0.0),
    'TrimDark':        ('#1B1D22', 0.85, 0.0),
    'WheelWell':       ('#2C313A', 0.92, 0.0),
    'BumperGray':      ('#BEC2C6', 0.78, 0.0),
    'ChromeTrim':      ('#CFD3D8', 0.55, 0.0),
    'HeadlightCream':  ('#CBD5DC', 0.65, 0.0),
    'HeadlightWhite':  ('#EEF3F6', 0.40, 0.0),
    'TailRed':         ('#B3302A', 0.75, 0.0),
    'Amber':           ('#DE8A2E', 0.75, 0.0),
    'MirrorBlueGray':  ('#66768A', 0.80, 0.0),
    'MirrorGlass':     ('#9FB2C6', 0.35, 0.0),
    'Gold':            ('#C9A227', 0.42, 0.35),
    'GoldDark':        ('#8C6A17', 0.55, 0.25),
    'BadgeNavy':       ('#243B5E', 0.55, 0.10),
    'IntakeBlack':     ('#0B0C10', 0.92, 0.0),
    'IntakeRim':       ('#3A4049', 0.75, 0.0),
    'RimSilver':       ('#C9CDD2', 0.45, 0.30),
    'RimDark':         ('#4E545E', 0.70, 0.10),
    'PlateWhite':      ('#EDEDE6', 0.72, 0.0),
    'PlateInk':        ('#23262E', 0.80, 0.0),
}

GROUND_HEX = '#5C8249'
BAND_HEX = '#628651'

RENDER_W, RENDER_H = 1200, 800          # 3:2
RENDER_NAME = 'render_v16.png'

# --- камера: ортография, 3/4 сверху, нос вправо-вниз ---
CAM_AZIMUTH_DEG = -45.0
CAM_ELEVATION_DEG = 33.0
CAM_TARGET = (0.0, 0.0, 0.62)
CAM_DISTANCE = 14.0
CAM_FILL = 0.84          # высота кадра ~84%, ширина ~68% (кадр 3:2)
SUN_STRENGTH = 4.2
SUN_ANGLE_DEG = 1.4      # резкая тень
WORLD_RGB = (0.42, 0.46, 0.54)   # холодная серо-голубая заливка
WORLD_STRENGTH = 0.48
VIEW_EXPOSURE = 0.50

# ============================================================================
#  ЧАСТЬ 1. ГЕОМЕТРИЯ (чистый Python, без bpy — для проверки/превью)
# ============================================================================

# --- размеры машины (метры; длина вдоль Y, перед = -Y, вверх = +Z) ---
# Aventador: длина 4.78, ширина кузова 1.96 (+диски до 2.03), высота 1.14.
# Поперечные сечения: (y, z_bottom, w_bottom, z_mid, w_mid, z_belt, w_belt, z_top, w_top)
BODY_STATIONS = [
    (-2.39, 0.16, 1.30, 0.28, 1.76, 0.46, 1.72, 0.56, 1.36),  # нос (торец)
    (-2.22, 0.14, 1.60, 0.28, 1.90, 0.54, 1.86, 0.63, 1.52),  # кромка бампера
    (-1.80, 0.13, 1.76, 0.28, 1.94, 0.64, 1.90, 0.71, 1.58),  # начало капота
    (-1.36, 0.13, 1.78, 0.29, 1.96, 0.74, 1.92, 0.79, 1.60),  # передняя ось
    (-0.66, 0.13, 1.78, 0.29, 1.96, 0.78, 1.92, 0.83, 1.50),  # база лобового
    ( 0.10, 0.13, 1.78, 0.29, 1.96, 0.82, 1.92, 1.14, 1.08),  # перед крыши
    ( 0.60, 0.13, 1.78, 0.29, 1.96, 0.84, 1.92, 1.13, 1.08),  # зад крыши
    ( 1.42, 0.13, 1.78, 0.29, 1.96, 0.86, 1.92, 0.95, 1.44),  # низ заднего стекла
    ( 2.16, 0.15, 1.72, 0.29, 1.94, 0.84, 1.90, 0.88, 1.46),  # кромка кормы
    ( 2.39, 0.26, 1.48, 0.38, 1.80, 0.74, 1.76, 0.82, 1.40),  # корма (торец)
]

WHEEL_R = 0.345                        # колёса D = 0.69 м (машина низкая)
WHEEL_Z = WHEEL_R * math.sin(math.radians(60.0))  # плоский низ ровно на Z=0
WHEEL_X = 0.850                        # наружная грань шины 1.000
TIRE_WIDTH = 0.300
HUB_R = 0.215                          # ~62% радиуса колеса
HUB_WIDTH = 0.022
HUB_X = 1.003                          # наружная грань диска 1.014
AXLE_FRONT_Y = -1.36
AXLE_REAR_Y = 1.34

# --- плоскости ливреи ---
FLANK_X0 = 0.988                       # плоскость боковины на z=0.30
FLANK_K = 0.030                        # наклон боковины (tumblehome) dz
SIDE_Y_FRONT = -2.37                   # передняя кромка капота
SIDE_Y_BACK = -0.665                   # база лобового (задняя кромка капота)
HOOD_SLOPE = (0.83 - 0.79) / (-0.66 + 1.36)   # уклон плоского участка капота
HOOD_REF_Y, HOOD_REF_Z = -1.36, 0.79
EMBLEM_Y = -1.14


def body_at(y):
    """Интерполированное сечение (zb, wb, zm, wm, zl, wl, zt, wt) в точке y."""
    st = BODY_STATIONS
    if y <= st[0][0]:
        return st[0][1:]
    if y >= st[-1][0]:
        return st[-1][1:]
    for a, b in zip(st, st[1:]):
        if a[0] <= y <= b[0]:
            t = (y - a[0]) / (b[0] - a[0])
            return tuple(a[k] + (b[k] - a[k]) * t for k in range(1, 9))
    return st[-1][1:]


def hood_line(y):
    """(z_top, полуширина) верхней грани (капот/крыша/корма) в точке y."""
    st = BODY_STATIONS
    pts = [(s[0], s[7], s[8] * 0.5) for s in st]
    if y <= pts[0][0]:
        return pts[0][1], pts[0][2]
    for a, b in zip(pts, pts[1:]):
        if y <= b[0]:
            t = (y - a[0]) / (b[0] - a[0])
            return (a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)
    return pts[-1][1], pts[-1][2]


def flank_x(z):
    """Плоскость боковины (двери/крылья): чуть снаружи грани лофта."""
    return FLANK_X0 - FLANK_K * (z - 0.30)


def flank_x_at(y, z):
    """Точная полуширина грани боковины лофта в точке (y, z)."""
    zb, wb, zm, wm, zl, wl, zt, wt = body_at(y)
    pts = [(zb, wb * 0.5), (zm, wm * 0.5), (zl, wl * 0.5), (zt, wt * 0.5)]
    if z <= pts[0][0]:
        return pts[0][1]
    for (za, xa), (zb2, xb) in zip(pts, pts[1:]):
        if z <= zb2:
            t = (z - za) / (zb2 - za)
            return xa + (xb - xa) * t
    return pts[-1][1]


def _station_interp_x(st, z):
    """X (полуширина) поверхности лофта в сечении st на высоте z."""
    _, zb, wb, zm, wm, zl, wl, zt, wt = st
    pts = [(zb, wb * 0.5), (zm, wm * 0.5), (zl, wl * 0.5), (zt, wt * 0.5)]
    if z <= pts[0][0]:
        return pts[0][1]
    for (za, xa), (zb2, xb) in zip(pts, pts[1:]):
        if z <= zb2:
            t = (z - za) / (zb2 - za)
            return xa + (xb - xa) * t
    return pts[-1][1]


def surface_x(y, z):
    """X боковой поверхности кузова (полуширина) в точке (y, z)."""
    st = BODY_STATIONS
    if y <= st[0][0]:
        return _station_interp_x(st[0], z)
    if y >= st[-1][0]:
        return _station_interp_x(st[-1], z)
    for a, b in zip(st, st[1:]):
        if a[0] <= y <= b[0]:
            t = (y - a[0]) / (b[0] - a[0])
            sa = (a[0],) + tuple(a[k] + (b[k] - a[k]) * t for k in range(1, 9))
            return _station_interp_x(sa, z)
    return _station_interp_x(st[-1], z)


# ---------------------------------------------------------------------------
#  Базовые примитивы
# ---------------------------------------------------------------------------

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
    face_mat_fn(i, k, cy, cz) -> имя материала грани:
    i — секция (между станцией i и i+1; -1 / len-1 — торцы),
    k — полоса сечения 0..7 (0 днище, 1/7 низ боков, 2/6 борта,
    3/5 плечи/кабина, 4 верх), cy/cz — центроид грани."""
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
    if nx * normal_hint[0] + ny * normal_hint[1] + nz * normal_hint[2] < 0.0:
        return -1.0
    return 1.0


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
                      normal_hint, offset=0.008):
    """Плоское стекло-накладка внутри трапециевидной грани кузова:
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


def add_flank_poly(parts, name, mat, side, pts_yz, offset=0.006):
    """Плоский полигон ливреи на боковине (плоскость flank_x(z) + offset)."""
    pts3 = [(side * (flank_x(z) + offset), y, z) for (y, z) in pts_yz]
    add_flat_quad(parts, name, mat, pts3, (side, 0.0, 0.0))


def add_hood_band(parts, name, mat, side, y0, y1, xin_fn, xout_fn,
                  offset=0.008, step=0.07):
    """Полоса на верхней грани (капот), повторяющая изломы лофта:
    x от xin_fn(y) до xout_fn(y), side=±1."""
    n = max(1, int(math.ceil(abs(y1 - y0) / step)))
    ys = [y0 + (y1 - y0) * i / float(n) for i in range(n + 1)]
    for st in BODY_STATIONS:
        if y0 < st[0] < y1 and all(abs(st[0] - yy) > 1e-4 for yy in ys):
            ys.append(st[0])
    ys.sort()
    verts, faces = [], []
    for y in ys:
        z, hw = hood_line(y)
        a = min(max(xin_fn(y), 0.0), hw)
        b = min(max(xout_fn(y), a), hw)
        verts.append((side * a, y, z + offset))
        verts.append((side * b, y, z + offset))
    for i in range(len(ys) - 1):
        k = 2 * i
        faces.append((k, k + 2, k + 3, k + 1))
    _add_part(parts, name, mat, verts, faces, closed=False)


def add_hood_flat_poly(parts, name, mat, pts_xy, slope, y_ref, z_ref,
                       offset=0.008):
    """Плоский полигон на плоском участке капота с уклоном dz/dy = slope."""
    pts = [(x, y, z_ref + slope * (y - y_ref) + offset) for (x, y) in pts_xy]
    add_flat_quad(parts, name, mat, pts, (0.0, -slope, 1.0))


def shoulder_pt(side, y, t, offset=0.011):
    """Точка на плече кузова (грань пояс->верх) в сечении y, доля t."""
    zb, wb, zm, wm, zl, wl, zt, wt = body_at(y)
    xb, zb2 = wl * 0.5, zl
    xt, zt2 = wt * 0.5, zt
    dx, dz = xt - xb, zt2 - zb2
    ln = math.sqrt(dx * dx + dz * dz) or 1.0
    nx, nz = dz / ln, -dx / ln          # нормаль наружу-вверх
    return (side * (xb + dx * t + nx * offset), y,
            zb2 + dz * t + nz * offset)


def add_shoulder_band(parts, name, mat, side, y0, y1, ta0, tb0, ta1, tb1,
                      offset=0.011, step=0.05):
    """Полоса на плече кузова (Y-образная фара и т.п.): границы по t
    линейно меняются от [ta0,tb0] на y0 до [ta1,tb1] на y1."""
    n = max(1, int(math.ceil(abs(y1 - y0) / step)))
    ys = [y0 + (y1 - y0) * i / float(n) for i in range(n + 1)]
    for st in BODY_STATIONS:
        if y0 < st[0] < y1 and all(abs(st[0] - yy) > 1e-4 for yy in ys):
            ys.append(st[0])
    ys.sort()
    verts, faces = [], []
    for i, y in enumerate(ys):
        u = (y - y0) / (y1 - y0)
        ta = ta0 + (ta1 - ta0) * u
        tb = tb0 + (tb1 - tb0) * u
        verts.append(shoulder_pt(side, y, ta, offset))
        verts.append(shoulder_pt(side, y, tb, offset))
    for i in range(len(ys) - 1):
        k = 2 * i
        faces.append((k, k + 2, k + 3, k + 1))
    # нормаль наружу (side, 0, +)
    nx = 0.0
    for f in faces:
        p0, p1, p2 = verts[f[0]], verts[f[1]], verts[f[2]]
        e1 = (p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2])
        e2 = (p2[0] - p0[0], p2[1] - p0[1], p2[2] - p0[2])
        nx += e1[1] * e2[2] - e1[2] * e2[1]
    if nx * side < 0.0:
        faces = [tuple(reversed(f)) for f in faces]
    _add_part(parts, name, mat, verts, faces, closed=False)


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


def add_police_lightbar(parts, name, cols, cx, cy, z0, weights=None):
    """Мигалка на крыше одним цельным мешем: тёмный плинтус + цветные
    линзы со скосами + тёмные рёбра между секциями. Бар широкий и низкий."""
    verts, faces, face_mats = [], [], []
    half_len = 0.560
    x0, x1 = cx - half_len, cx + half_len

    by = 0.132
    base_prof = [
        (cy - by, z0 - 0.004), (cy + by, z0 - 0.004),
        (cy + by, z0 + 0.024), (cy + by - 0.016, z0 + 0.040),
        (cy - by + 0.016, z0 + 0.040), (cy - by, z0 + 0.024),
    ]
    _extrude_x_profile(x0 - 0.022, x1 + 0.022, base_prof, 'TrimDark',
                       verts, faces, face_mats)

    z_lo = z0 + 0.040
    z_hi = z0 + 0.112
    ly = 0.106
    y_lo, y_hi = cy - ly, cy + ly
    c_top, c_bot = 0.030, 0.010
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
        (y_hi - 0.016, z_lo + 0.060), (y_hi - 0.032, z_lo + 0.080),
        (y_lo + 0.032, z_lo + 0.080), (y_lo + 0.016, z_lo + 0.060),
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


def add_arch_flare(parts, name, mat, side, axle_y, x_in=0.950, x_out=1.004,
                   s=0.94):
    """Угловатая накладка-«бровь» колёсной арки (дуга над колесом)."""
    outer = [(-0.430 * s, WHEEL_Z + 0.197 * s),
             (-0.360 * s, WHEEL_Z + 0.337 * s),
             (-0.200 * s, WHEEL_Z + 0.437 * s),
             (0.200 * s, WHEEL_Z + 0.437 * s),
             (0.360 * s, WHEEL_Z + 0.337 * s),
             (0.430 * s, WHEEL_Z + 0.197 * s)]
    inner = [(-0.340 * s, WHEEL_Z + 0.197 * s),
             (-0.280 * s, WHEEL_Z + 0.307 * s),
             (-0.150 * s, WHEEL_Z + 0.382 * s),
             (0.150 * s, WHEEL_Z + 0.382 * s),
             (0.280 * s, WHEEL_Z + 0.307 * s),
             (0.340 * s, WHEEL_Z + 0.197 * s)]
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


def _circle_pts(cx, cy, r, n=14, phase=0.0):
    return [(cx + r * math.cos(2.0 * math.pi * k / n + phase),
             cy + r * math.sin(2.0 * math.pi * k / n + phase))
            for k in range(n)]


def _star_pts(cx, cy, r_out, r_in, n=5, phase=math.pi / 2.0):
    pts = []
    for k in range(2 * n):
        r = r_out if k % 2 == 0 else r_in
        a = phase + math.pi * k / n
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def aventador_face_mat(i, k, cy, cz):
    """Раскраска оболочки: чёрный кузов, тёмное днище и низ боков."""
    if k in (0, 1, 7):
        return 'TrimDark'
    return 'BodyBlack'


# ---------------------------------------------------------------------------
#  Сборка машины
# ---------------------------------------------------------------------------

def build_car_parts():
    parts = []

    # --- кузов: одна связная оболочка-лофт ---
    add_loft(parts, 'Body', 'BodyBlack', BODY_STATIONS, bevel=0.014,
             face_mat_fn=aventador_face_mat)

    # --- стёкла: плоские накладки на гранях кузова ---
    # лобовое (верхняя грань между базой лобового и крышей)
    add_glass_on_face(parts, 'Windshield', 'GlassWindshield',
                      (-0.75, -0.66, 0.83), (0.75, -0.66, 0.83),
                      (-0.54, 0.10, 1.14), (0.54, 0.10, 1.14),
                      0.075, 0.925, 0.045, 0.955, (0.0, -0.5, 0.87),
                      offset=0.009)
    # заднее стекло / моторный отсек
    add_glass_on_face(parts, 'RearGlass', 'GlassRear',
                      (-0.54, 0.60, 1.13), (0.54, 0.60, 1.13),
                      (-0.72, 1.42, 0.95), (0.72, 1.42, 0.95),
                      0.14, 0.86, 0.06, 0.90, (0.0, 0.6, 0.8),
                      offset=0.009)
    # боковые окна (на гранях «пояс->крыша»)
    for s, tag in ((1.0, 'L'), (-1.0, 'R')):
        nh = (s * 0.8, 0.0, 0.6)
        add_glass_on_face(parts, 'SideGlassFront_' + tag, 'GlassSide',
                          (s * 0.96, -0.66, 0.78), (s * 0.96, 0.10, 0.82),
                          (s * 0.75, -0.66, 0.83), (s * 0.54, 0.10, 1.14),
                          0.42, 0.96, 0.12, 0.94, nh, offset=0.009)
        add_glass_on_face(parts, 'SideGlassMain_' + tag, 'GlassSide',
                          (s * 0.96, 0.10, 0.82), (s * 0.96, 0.60, 0.84),
                          (s * 0.54, 0.10, 1.14), (s * 0.54, 0.60, 1.13),
                          0.03, 0.88, 0.12, 0.90, nh, offset=0.009)
        add_glass_on_face(parts, 'SideGlassQuarter_' + tag, 'GlassSide',
                          (s * 0.96, 0.60, 0.84), (s * 0.96, 1.42, 0.86),
                          (s * 0.54, 0.60, 1.13), (s * 0.72, 1.42, 0.95),
                          0.03, 0.22, 0.28, 0.82, nh, offset=0.011)

    # --- капот: широкие белые клинья от лобового к носу + эмблема-печать ---
    def xin(y):
        if y <= -1.36:
            t = (-1.36 - y) / (-1.36 + 2.37)
            return 0.24 + 0.06 * t
        return 0.09 + (0.24 - 0.09) * ((-0.70 - y) / 0.66)

    def xout(y):
        if y <= -1.36:
            t = (-1.36 - y) / (-1.36 + 2.37)
            return 0.62 + 0.12 * t
        return 0.40 + (0.62 - 0.40) * ((-0.70 - y) / 0.66)

    for s, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_hood_band(parts, 'HoodStripe_' + tag, 'BodyWhite', s,
                      SIDE_Y_FRONT, SIDE_Y_BACK, xin, xout, offset=0.007)
    # эмблема: белый диск, золотое кольцо, зелёное поле, золотая звезда
    zc = HOOD_REF_Z + HOOD_SLOPE * (EMBLEM_Y - HOOD_REF_Y)
    # эмблема-щит в стиле серии: золотой щит, тёмно-синее поле, золотой
    # круг и тёмно-синяя пятиконечная звезда (острие щита к носу)
    def _shield_xy(cx, cy, w, h):
        hw = w / 2.0
        return [
            (cx - hw, cy + h * 0.36), (cx + hw, cy + h * 0.36),
            (cx + hw, cy - h * 0.02), (cx + hw * 0.62, cy - h * 0.36),
            (cx, cy - h * 0.50), (cx - hw * 0.62, cy - h * 0.36),
            (cx - hw, cy - h * 0.02),
        ]

    emb_w, emb_h = 0.250, 0.310
    emb_cy = EMBLEM_Y + 0.010
    add_hood_flat_poly(parts, 'Emblem_Rim', 'Gold',
                       _shield_xy(0.0, emb_cy, emb_w, emb_h), HOOD_SLOPE,
                       HOOD_REF_Y, HOOD_REF_Z, offset=0.010)
    add_hood_flat_poly(parts, 'Emblem_Field', 'BadgeNavy',
                       _shield_xy(0.0, emb_cy, emb_w * 0.80, emb_h * 0.84),
                       HOOD_SLOPE, HOOD_REF_Y, HOOD_REF_Z, offset=0.013)
    add_hood_flat_poly(parts, 'Emblem_Disk', 'Gold',
                       _circle_pts(0.0, emb_cy - emb_h * 0.02,
                                   emb_w * 0.30, 12),
                       HOOD_SLOPE, HOOD_REF_Y, HOOD_REF_Z, offset=0.016)
    add_hood_flat_poly(parts, 'Emblem_Star', 'BadgeNavy',
                       _star_pts(0.0, emb_cy - emb_h * 0.02,
                                 emb_w * 0.22, emb_w * 0.22 * 0.42, 5),
                       HOOD_SLOPE, HOOD_REF_Y, HOOD_REF_Z, offset=0.019)
    _ = zc

    # --- ливрея боковин: белые двери, диагонали на заднем крыле ---
    door_poly = [(-0.62, 0.33), (0.66, 0.33), (0.66, 0.775), (-0.44, 0.775)]
    stripe_bands = [
        (0.70, 0.94, 'LiveryBlue'),
        (1.00, 1.13, 'LetterWhite'),
        (1.17, 1.45, 'LiveryBlue'),
        (1.49, 1.62, 'LetterWhite'),
    ]
    sh = 0.38
    for s, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_flank_poly(parts, 'DoorPanel_' + tag, 'BodyWhite', s, door_poly,
                       offset=0.006)
        for n, (ya, yb, mat) in enumerate(stripe_bands):
            poly = [(ya, 0.33), (yb, 0.33), (yb + sh, 0.845), (ya + sh, 0.845)]
            add_flank_poly(parts, 'RearStripe_%d_%s' % (n, tag), mat, s, poly,
                           offset=0.004)

    # --- пороги (тёмные) ---
    for s, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_box(parts, 'Sill_' + tag, 'TrimDark', (s * 0.955, -0.01, 0.20),
                (0.07, 1.99, 0.12), bevel=0.008)

    # --- колёсные арки: тёмный колодец + «бровь» цвета кузова ---
    for s, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_arch_flare(parts, 'ArchFront_' + tag, 'BodyBlack', s,
                       AXLE_FRONT_Y)
        add_arch_flare(parts, 'ArchRear_' + tag, 'BodyBlack', s,
                       AXLE_REAR_Y)
        well_rel = [(-0.440, 0.00), (-0.440, 0.17), (-0.360, 0.31),
                    (-0.180, 0.375), (0.180, 0.375), (0.360, 0.31),
                    (0.440, 0.17), (0.440, 0.00)]
        for axle_y, atag in ((AXLE_FRONT_Y, 'F'), (AXLE_REAR_Y, 'R')):
            pts = [(axle_y + dy, 0.29 + dz) for (dy, dz) in well_rel]
            add_flank_poly(parts, 'WheelWell_%s_%s' % (atag, tag),
                           'IntakeBlack', s, pts, offset=0.012)

    # --- перед: сплиттер с рёбрами, воздухозаборники, решётка, номер ---
    add_box(parts, 'FrontSplitter', 'TrimDark', (0.0, -2.29, 0.152),
            (1.80, 0.26, 0.040), bevel=0.008)
    for n, fx in enumerate((-0.84, -0.58, -0.30, 0.30, 0.58, 0.84)):
        add_box(parts, 'SplitterFin_%d' % n, 'TrimDark',
                (fx, -2.365, 0.125), (0.032, 0.17, 0.11), bevel=0.005)
    YF = -2.394
    for s, tag in ((1.0, 'L'), (-1.0, 'R')):
        rim = [(s * 0.26, YF - 0.001, 0.225), (s * 0.70, YF - 0.001, 0.225),
               (s * 0.74, YF - 0.001, 0.397), (s * 0.28, YF - 0.001, 0.397)]
        add_flat_quad(parts, 'IntakeRim_' + tag, 'IntakeRim', rim, (0, -1, 0))
        inner = [(s * 0.285, YF - 0.006, 0.240), (s * 0.675, YF - 0.006, 0.240),
                 (s * 0.710, YF - 0.006, 0.382), (s * 0.300, YF - 0.006, 0.382)]
        add_flat_quad(parts, 'Intake_' + tag, 'IntakeBlack', inner, (0, -1, 0))
        fin = [(s * 0.485, YF - 0.008, 0.240), (s * 0.510, YF - 0.008, 0.240),
               (s * 0.515, YF - 0.008, 0.382), (s * 0.490, YF - 0.008, 0.382)]
        add_flat_quad(parts, 'IntakeFin_' + tag, 'IntakeRim', fin, (0, -1, 0))
        # Y-образные фары на плечах передних крыльев
        add_shoulder_band(parts, 'HeadlightMain_' + tag, 'HeadlightWhite', s,
                          -2.35, -1.72, 0.44, 0.80, 0.62, 0.93)
        add_shoulder_band(parts, 'HeadlightFork_' + tag, 'HeadlightWhite', s,
                          -2.30, -1.84, 0.06, 0.26, 0.40, 0.62)
    # нижняя центральная решётка
    add_flat_quad(parts, 'GrilleLow_Rim', 'IntakeRim',
                  [(-0.24, -2.393, 0.180), (0.24, -2.393, 0.180),
                   (0.24, -2.393, 0.300), (-0.24, -2.393, 0.300)], (0, -1, 0))
    add_flat_quad(parts, 'GrilleLow', 'IntakeBlack',
                  [(-0.22, -2.397, 0.192), (0.22, -2.397, 0.192),
                   (0.22, -2.397, 0.288), (-0.22, -2.397, 0.288)], (0, -1, 0))
    for i, gz in enumerate((0.228, 0.262)):
        add_flat_quad(parts, 'GrilleLowBar_%d' % i, 'IntakeRim',
                      [(-0.22, -2.401, gz - 0.006), (0.22, -2.401, gz - 0.006),
                       (0.22, -2.401, gz + 0.006), (-0.22, -2.401, gz + 0.006)],
                      (0, -1, 0))
    # рамка и белый передний номер
    add_box(parts, 'PlateFrame', 'TrimDark', (0.0, -2.396, 0.365),
            (0.46, 0.018, 0.125), bevel=0.005)
    add_box(parts, 'FrontPlate', 'PlateWhite', (0.0, -2.401, 0.365),
            (0.42, 0.018, 0.105), bevel=0.004)

    # --- крыша: светодиодная мигалка и антенна ---
    add_police_lightbar(
        parts, 'Lightbar', ['LightBlue', 'LightBlue', 'LightRed'],
        0.0, 0.34, 1.134, weights=[1.0, 1.0, 0.90])
    add_box(parts, 'AntennaBase', 'TrimDark', (-0.36, 0.555, 1.145),
            (0.07, 0.10, 0.05), bevel=0.008)
    add_box(parts, 'AntennaRod', 'TrimDark', (-0.36, 0.565, 1.320),
            (0.014, 0.014, 0.33), bevel=0.0)

    # --- зеркала ---
    for s, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_box(parts, 'Mirror_' + tag, 'BodyBlack', (s * 1.035, -0.42, 0.875),
                (0.13, 0.11, 0.075), bevel=0.012)
        add_box(parts, 'MirrorStalk_' + tag, 'TrimDark',
                (s * 0.950, -0.43, 0.845), (0.11, 0.05, 0.038), bevel=0.0)
        add_flat_quad(parts, 'MirrorGlass_' + tag, 'MirrorGlass',
                      [(s * 0.978, -0.363, 0.847), (s * 1.092, -0.363, 0.847),
                       (s * 1.092, -0.363, 0.903), (s * 0.978, -0.363, 0.903)],
                      (0, 1, 0))

    # --- корма: антикрыло, фонари, диффузор, выхлоп ---
    add_box(parts, 'WingPlane', 'BodyBlack', (0.0, 2.19, 1.07),
            (1.70, 0.30, 0.042), bevel=0.012)
    for s, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_box(parts, 'WingEnd_' + tag, 'BodyBlack', (s * 0.860, 2.19, 1.07),
                (0.032, 0.38, 0.13), bevel=0.008)
        add_box(parts, 'WingPost_' + tag, 'TrimDark', (s * 0.44, 2.16, 0.965),
                (0.07, 0.12, 0.20), bevel=0.006)
        add_box(parts, 'TailLight_' + tag, 'TailRed', (s * 0.52, 2.398, 0.70),
                (0.42, 0.03, 0.11), bevel=0.006)
    add_flat_quad(parts, 'TailPanel', 'IntakeBlack',
                  [(-0.30, 2.394, 0.64), (0.30, 2.394, 0.64),
                   (0.30, 2.394, 0.76), (-0.30, 2.394, 0.76)], (0, 1, 0))
    add_box(parts, 'Diffuser', 'TrimDark', (0.0, 2.35, 0.24),
            (1.46, 0.10, 0.18), bevel=0.008)
    for n, fx in enumerate((-0.62, -0.38, -0.14, 0.14, 0.38, 0.62)):
        add_box(parts, 'DiffuserFin_%d' % n, 'TrimDark',
                (fx, 2.40, 0.22), (0.035, 0.16, 0.20), bevel=0.005)
    for s, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_box(parts, 'Exhaust_' + tag, 'ChromeTrim', (s * 0.055, 2.405, 0.45),
                (0.085, 0.06, 0.065), bevel=0.008)
        add_flat_quad(parts, 'ExhaustIn_' + tag, 'IntakeBlack',
                      [(s * 0.055 - 0.026, 2.436, 0.431),
                       (s * 0.055 + 0.026, 2.436, 0.431),
                       (s * 0.055 + 0.026, 2.436, 0.469),
                       (s * 0.055 - 0.026, 2.436, 0.469)], (0, 1, 0))
    # жалюзи на задней палубе (над мотором)
    for i, (ya, yb) in enumerate(((1.56, 1.70), (1.78, 1.92))):
        add_hood_flat_poly(parts, 'DeckLouver_%d' % i, 'IntakeBlack',
                           [(-0.40, ya), (0.40, ya), (0.40, yb), (-0.40, yb)],
                           (0.88 - 0.95) / (2.16 - 1.42), 1.42, 0.95,
                           offset=0.008)

    # --- колёса: 6-гранные призмы; серебристый диск + тёмное кольцо ---
    wheels = [
        ('FL', 1.0, AXLE_FRONT_Y),
        ('FR', -1.0, AXLE_FRONT_Y),
        ('RL', 1.0, AXLE_REAR_Y),
        ('RR', -1.0, AXLE_REAR_Y),
    ]
    for tag, side, y in wheels:
        add_hex_prism_x(parts, 'Wheel_' + tag + '_Tire', 'TireBlack',
                        side * WHEEL_X, y, WHEEL_Z, WHEEL_R, TIRE_WIDTH)
        add_hex_prism_x(parts, 'Wheel_' + tag + '_Rim', 'RimSilver',
                        side * HUB_X, y, WHEEL_Z, HUB_R, HUB_WIDTH)
        add_hex_prism_x(parts, 'Wheel_' + tag + '_RimRing', 'RimDark',
                        side * (HUB_X + 0.007), y, WHEEL_Z, HUB_R * 0.62,
                        HUB_WIDTH)
        add_hex_prism_x(parts, 'Wheel_' + tag + '_Cap', 'ChromeTrim',
                        side * (HUB_X + 0.012), y, WHEEL_Z, HUB_R * 0.34,
                        HUB_WIDTH)

    return parts


PARTS = build_car_parts()

# Надписи ливреи Aventador Police (v16):
# (имя, текст, материал, x-плоскость, y-центр, z-низ, ширина, высота, наклон,
#  межбуквенный интервал, жирность). Дублируются на обе стороны (L/R).
LIVERY_TEXT = [
    ('Text_Police_Door', 'POLICE', 'TrimDark', 0.995, 0.07, 0.465, 1.04,
     0.165, 0.10, 0.98, 0.032),
    ('Text_911_Fender', '911', 'LetterWhite', 0.987, -0.795, 0.500, 0.25,
     0.110, 0.10, 1.00, 0.026),
]

# Надпись POLICE на носу (лицом к -Y, белые буквы с тёмной обводкой-подложкой):
# (имя, текст, материал, материал обводки, y-плоскость, x-центр, z-центр,
#  ширина, высота, жирность)
FRONT_TEXT = ('Text_Front_Police', 'POLICE', 'LetterWhite', 'TrimDark',
              -2.404, 0.0, 0.485, 0.64, 0.090, 0.032)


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


def _add_livery(materials, parent=None):
    objs = []
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        for (name, text, mat_key, x_plane, yc, zb, tw, th, sh, sp, ft) in LIVERY_TEXT:
            objs.append(_make_text_mesh(
                name + '_' + tag, text, mat_key, materials, side,
                x_plane, yc, zb, tw, th, shear=sh, fatten=ft, space=sp,
                parent=parent))
    # POLICE на носу: тёмная подложка-обводка (чуть крупнее, на 8 мм позади
    # букв; из-за ортокамеры слой позади смещается в экране — компенсируем
    # сдвигом по X/Z), затем белые буквы.
    (name, text, mat_key, out_mat, y_plane, xc, zc, tw, th, ft) = FRONT_TEXT
    objs.append(_make_front_text_mesh(
        name + '_Outline', text, out_mat, materials, y_plane + 0.008,
        xc + 0.007, zc - 0.0065, tw + 0.040, th + 0.018,
        fatten=ft + 0.055, space=1.0, parent=parent))
    objs.append(_make_front_text_mesh(
        name, text, mat_key, materials, y_plane, xc, zc, tw, th,
        fatten=ft, space=1.0, parent=parent))
    return objs


def _add_plate_text(materials, parent=None):
    objs = []
    objs.append(_make_front_text_mesh(
        'PlateText_Main', 'SLORN', 'PlateInk', materials,
        -2.4125, 0.0, 0.365, 0.300, 0.056, space=1.06, fatten=0.022,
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

# -*- coding: utf-8 -*-
"""
Low-poly Renault Twizy (полицейский POLIS, бело-синий) — v18.
Маленький двухместный квадрицикл: узкий белый кузов-«яйцо» с коротким носом,
кабина-арка с тёмной крышей, наклонным лобовым стеклом в тёмной окантовке,
боковые окна — часть той же оболочки кабины, обрамлённые белой аркой
(без отдельных накладок). Синяя полоса POLIS с белыми полосками, чёрная
панель с белой звездой, серебристые 5-спицевые диски с бирюзовой подложкой,
одиночная синяя мигалка на крыше. Стиль серии chamfered low-poly.
Рендер: render_v18.png (1200×800, EEVEE, AgX).
Сборка модели идёт снизу вверх: колёса → шасси → бамперы и крылья →
белый кузов → ливрея → кабина → крыша и мигалка → перед → зеркала.
Blender 4.x / 3.6 compatible (проверено на 5.3.1).
"""

import math
import os

# ============================================================================
#  ЧАСТЬ 1. ГЕОМЕТРИЯ (чистый Python, без bpy — для проверки/превью)
# ============================================================================

MATERIALS = {
    'BodyWhite':      ('#EAE3D9', 0.88, 0.0),
    'LetterWhite':    ('#F6F4EE', 0.80, 0.0),
    'LetterBlue':     ('#1F55C4', 0.55, 0.0),
    'PoliceBlue':     ('#1F55C4', 0.55, 0.0),
    'LightBlue':      ('#2B57E8', 0.35, 0.0),
    'LightRed':       ('#D02B2B', 0.35, 0.0),
    'LightWhite':     ('#E9EEF4', 0.35, 0.0),
    'GlassWindshield': ('#33496B', 0.55, 0.0),
    'GlassRear':      ('#16233E', 0.80, 0.0),
    'GlassSide':      ('#0B1120', 0.80, 0.0),
    'TireBlack':      ('#14131A', 0.90, 0.0),
    'TrimDark':       ('#1B1D22', 0.85, 0.0),
    'BumperDark':     ('#30373D', 0.88, 0.0),
    'RoofDark':       ('#3B4E60', 0.78, 0.0),
    'InteriorDark':   ('#121619', 0.90, 0.0),
    'InteriorGrey':   ('#2A3137', 0.88, 0.0),
    'SeatGrey':       ('#3A424A', 0.90, 0.0),
    'ChromeTrim':     ('#CFD3D8', 0.55, 0.0),
    'HeadlightCream': ('#DFE6EA', 0.55, 0.0),
    'TailRed':        ('#B3302A', 0.75, 0.0),
    'Amber':          ('#DE8A2E', 0.75, 0.0),
    'BadgeRed':       ('#C23A32', 0.65, 0.0),
    'RimTeal':        ('#2FA6C2', 0.45, 0.20),
    'RimSilver':      ('#C6CBD1', 0.42, 0.35),
    'RimDark':        ('#141A1E', 0.85, 0.0),
    'MirrorGlass':    ('#9FB2C6', 0.35, 0.0),
    'PlateWhite':     ('#EDEDE6', 0.72, 0.0),
    'PlateInk':       ('#23262E', 0.80, 0.0),
    'WheelWell':      ('#2C313A', 0.92, 0.0),
}

GROUND_HEX = '#5C8249'
BAND_HEX = '#628651'
SKYLINE_DARK_HEX = '#577B4C'
SKYLINE_LIGHT_HEX = '#618453'
WINDOW_HEX = '#6C8F5C'

RENDER_W, RENDER_H = 1200, 800
RENDER_NAME = 'render_v18.png'

# --- камера: ортография, 3/4 сверху, нос вправо-вниз ---
CAM_AZIMUTH_DEG = -45.0
CAM_ELEVATION_DEG = 33.0
CAM_TARGET = (0.0, 0.0, 0.70)
CAM_DISTANCE = 14.0
CAM_FILL = 0.80
SUN_STRENGTH = 4.2
SUN_ANGLE_DEG = 1.4
WORLD_RGB = (0.42, 0.46, 0.54)
WORLD_STRENGTH = 0.48
VIEW_EXPOSURE = 0.50

# --- размеры Twizy (метры; перед = -Y, верх = +Z) ---
# Реальные габариты: 2.34 × 1.24 × 1.46 м, база 1.69 м.
WHEEL_R = 0.275
WHEEL_Z = WHEEL_R * math.cos(math.radians(15.0))   # 12-гранник, плоский низ на Z=0
WHEEL_X = 0.565
TIRE_WIDTH = 0.150
HUB_X = 0.640
AXLE_FRONT_Y = -0.78
AXLE_REAR_Y = 0.88
FRONT_Y = -1.15


# Профиль борта белого кузова по высоте (полуширина) — чтобы накладки
# ливреи лежали на борту, а не парили.
def body_side_x(z):
    if z <= 0.82:
        return 0.490 - 0.010 * (z - 0.54) / 0.28
    return 0.480 - 0.050 * (z - 0.82) / 0.18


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
            # Кабина (сечения «база лобового -> перед крыши»): боковая грань
            # «пояс->крыша» иначе скручена винтом. Режем её по диагонали
            # «пояс спереди — крыша сзади»: нижний треугольник ложится ровно
            # в плоскость боковины кабины (одна плоскость со стёклами),
            # верхний — узкая A-стойка вдоль края лобового.
            if i == 3 and k == 3:
                faces.append((a[k], a[k2], b[k2]))
                face_ik.append((i, k))
                faces.append((a[k], b[k2], b[k]))
                face_ik.append((i, k))
            elif i == 3 and k == 5:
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


BODY_SIDE_KNEE_Z = 0.52      # перегиб боковины: наклон снизу -> вертикаль выше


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
    общие стыки без зазоров."""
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


def add_arch_flare(parts, name, mat, side, axle_y, x_in=0.915, x_out=0.948,
                   s=1.0):
    """Угловатая накладка-«бровь» колёсной арки: дуга над верхом колеса
    (плоская наружная грань на x_out, концы на z=WHEEL_Z+0.197*s).
    s — масштаб относительно колеса R=0.35 (для Smart 0.30 → s≈0.857)."""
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





def add_ngon_prism_x(parts, name, mat, cx, cy, cz, radius, width, n=12,
                     phase_deg=15.0):
    """n-гранная призма, ось X (колесо); фаза 15° даёт плоский низ."""
    hw = width / 2.0
    verts = []
    for k in range(n):
        a = math.radians(phase_deg + 360.0 * k / n)
        y = cy + radius * math.cos(a)
        z = cz + radius * math.sin(a)
        verts.append((cx - hw, y, z))
        verts.append((cx + hw, y, z))
    faces = [
        tuple(2 * k for k in range(n - 1, -1, -1)),
        tuple(2 * k + 1 for k in range(n)),
    ]
    for k in range(n):
        j = (k + 1) % n
        faces.append((2 * k, 2 * j, 2 * j + 1, 2 * k + 1))
    _add_part(parts, name, mat, verts, faces, closed=True)


def rounded_rect_yz(y0, y1, z0, z1, r, steps=2):
    pts = []
    for cy, cz, a0 in ((y1 - r, z0 + r, -90.0), (y1 - r, z1 - r, 0.0),
                       (y0 + r, z1 - r, 90.0), (y0 + r, z0 + r, 180.0)):
        for k in range(steps + 1):
            a = math.radians(a0 + 90.0 * k / steps)
            pts.append((cy + r * math.cos(a), cz + r * math.sin(a)))
    return pts


def star_yz(cy, cz, r_out, r_in, r_mid, points=12):
    """12-конечная звезда: длинные и короткие лучи через один."""
    out = []
    for k in range(points * 2):
        r = r_out if k % 4 == 0 else (r_mid if k % 2 == 0 else r_in)
        a = math.pi / 2.0 + math.pi * k / points
        out.append((cy + r * math.cos(a), cz + r * math.sin(a)))
    return out


def circle_xz(cx, cz, r, n=12):
    return [(cx + r * math.cos(2.0 * math.pi * k / n),
             cz + r * math.sin(2.0 * math.pi * k / n)) for k in range(n)]


def add_wheel_arch(parts, name, mat, side, cy, cz, r_in, r_out,
                   x_in, x_out, a0=192.0, a1=-12.0, steps=8):
    """Чёрное крыло-«капюшон» над колесом: дуга в YZ, выдавленная по X."""
    poly = []
    for k in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * k / steps)
        poly.append((cy + r_out * math.cos(a), cz + r_out * math.sin(a)))
    for k in range(steps, -1, -1):
        a = math.radians(a0 + (a1 - a0) * k / steps)
        poly.append((cy + r_in * math.cos(a), cz + r_in * math.sin(a)))
    x0, x1 = sorted((side * x_in, side * x_out))
    verts, faces, face_mats = [], [], []
    _extrude_x_profile(x0, x1, poly, mat, verts, faces, face_mats)
    _add_part(parts, name, mat, verts, faces, closed=True, bevel=0.0,
              face_mats=face_mats)


def add_twizy_lightbar(parts, name, cols, cx, cy, z0, weights=None):
    """Компактная мигалка на крышу Twizy (одна секция — один плафон)."""
    verts, faces, face_mats = [], [], []
    half_len = 0.365
    x0, x1 = cx - half_len, cx + half_len
    base_prof = [
        (cy - 0.060, z0 - 0.004), (cy + 0.060, z0 - 0.004),
        (cy + 0.060, z0 + 0.014), (cy + 0.050, z0 + 0.026),
        (cy - 0.050, z0 + 0.026), (cy - 0.060, z0 + 0.014),
    ]
    _extrude_x_profile(x0 - 0.016, x1 + 0.016, base_prof, 'TrimDark',
                       verts, faces, face_mats)
    z_lo = z0 + 0.026
    z_hi = z0 + 0.088
    y_lo, y_hi = cy - 0.044, cy + 0.044
    c_top, c_bot = 0.022, 0.008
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
        (y_lo + 0.010, z_lo), (y_hi - 0.010, z_lo),
        (y_hi - 0.010, z_lo + 0.040), (y_hi - 0.022, z_lo + 0.050),
        (y_lo + 0.022, z_lo + 0.050), (y_lo + 0.010, z_lo + 0.040),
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


# ============================================================================
#  КАБИНА TWIZY: одна оболочка (крыша, стёкла, боковые окна в белой рамке)
# ============================================================================
CANOPY_STATIONS = [
    # y,     zb,   wb,   zm,    wm,    zl,    wl,   zt,    wt
    (-0.880, 0.80, 0.80, 0.900, 0.84, 0.945, 0.80, 0.975, 0.72),  # 0
    (-0.862, 0.82, 0.82, 0.920, 0.86, 0.960, 0.82, 0.985, 0.74),  # 1
    (-0.640, 0.86, 0.86, 1.100, 0.96, 1.220, 0.94, 1.275, 0.72),  # 2
    (-0.395, 0.87, 0.87, 1.180, 0.985, 1.340, 0.95, 1.405, 0.68),  # 3
    (-0.345, 0.875, 0.875, 1.200, 0.99, 1.360, 0.95, 1.428, 0.67),  # 4
    (-0.300, 0.88, 0.88, 1.210, 0.99, 1.372, 0.95, 1.442, 0.66),  # 5
    (0.000, 0.88, 0.88, 1.220, 0.99, 1.380, 0.95, 1.455, 0.66),  # 6
    (0.340, 0.88, 0.88, 1.200, 0.99, 1.360, 0.95, 1.430, 0.66),  # 7
    (0.560, 0.86, 0.86, 1.140, 0.96, 1.280, 0.92, 1.350, 0.62),  # 8
    (0.620, 0.85, 0.85, 1.120, 0.95, 1.250, 0.90, 1.325, 0.60),  # 9
    (0.800, 0.82, 0.82, 1.040, 0.90, 1.140, 0.86, 1.200, 0.58),  # 10
    (0.850, 0.80, 0.80, 1.010, 0.88, 1.100, 0.84, 1.160, 0.54),  # 11
    (0.950, 0.72, 0.72, 0.880, 0.80, 0.960, 0.76, 1.020, 0.48),  # 12
]
CANOPY_BAY_KIND = [
    'trim', 'ws', 'ws', 'trim', 'roof', 'roof', 'roof', 'roof',
    'roof', 'rear', 'trim', 'body',
]

# Внутренний контур бокового окна (y, z); обход: перед-низ → вверх по
# передней стойке → крыша → вниз по задней → низ обратно.
WINDOW_LOOP_YZ = [
    (-0.740, 1.005), (-0.700, 1.050), (-0.570, 1.200), (-0.390, 1.330),
    (-0.240, 1.375), (-0.060, 1.385), (0.150, 1.382), (0.300, 1.365),
    (0.450, 1.325), (0.560, 1.265), (0.635, 1.170), (0.640, 1.060),
    (0.590, 1.005),
]


def _canopy_station_at(y):
    st = CANOPY_STATIONS
    if y <= st[0][0]:
        return st[0]
    if y >= st[-1][0]:
        return st[-1]
    for i in range(len(st) - 1):
        if st[i][0] <= y <= st[i + 1][0]:
            t = (y - st[i][0]) / (st[i + 1][0] - st[i][0])
            return tuple(st[i][k] + (st[i + 1][k] - st[i][k]) * t
                         for k in range(9))
    return st[-1]


def canopy_flank_x(y, z):
    """Полуширина поверхности борта кабины в точке (y, z)."""
    _, zb, wb, zm, wm, zl, wl, zt, wt = _canopy_station_at(y)
    hb, hm, hl, ht = wb / 2.0, wm / 2.0, wl / 2.0, wt / 2.0
    if z <= zb:
        return hb
    if z <= zm:
        return hb + (hm - hb) * (z - zb) / (zm - zb)
    if z <= zl:
        return hm + (hl - hm) * (z - zm) / (zl - zm)
    if z <= zt:
        return hl + (ht - hl) * (z - zl) / (zt - zl)
    return ht


def _resample_closed(poly, n):
    """Равномерная выборка n точек по замкнутому контуру poly (2D)."""
    m = len(poly)
    seg = []
    total = 0.0
    for i in range(m):
        a = poly[i]
        b = poly[(i + 1) % m]
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        seg.append((a, b, d))
        total += d
    out = []
    step = total / float(n)
    dist = 0.0
    for k in range(n):
        target = k * step
        acc = 0.0
        for (a, b, d) in seg:
            if d > 0.0 and acc + d >= target - 1e-9:
                t = (target - acc) / d
                out.append((a[0] + (b[0] - a[0]) * t,
                            a[1] + (b[1] - a[1]) * t))
                break
            acc += d
        else:
            out.append(seg[-1][1])
    return out


def add_twizy_canopy(parts):
    """Кабина одним объектом: крыша/стёкла/капоты + боковины с окнами."""
    st = CANOPY_STATIONS
    ns = len(st)
    verts = []
    rings = []
    tr_idx = []
    tl_idx = []
    fb = 0.052          # ширина тёмной окантовки по краям лобового/заднего
    for (y, zb, wb, zm, wm, zl, wl, zt, wt) in st:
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
        hbi = ht * (1.0 - 2.0 * fb)
        tr_idx.append(len(verts))
        verts.append((hbi, y, zt))
        tl_idx.append(len(verts))
        verts.append((-hbi, y, zt))

    faces = []
    mats = []
    glass_mats = {'ws': 'GlassWindshield', 'rear': 'GlassRear'}

    def push(idxs, mat, hint):
        pts = [verts[i] for i in idxs]
        if _newell_orient(pts, hint) < 0.0:
            idxs = list(reversed(idxs))
        faces.append(tuple(idxs))
        mats.append(mat)

    for i in range(ns - 1):
        a = rings[i]
        b = rings[i + 1]
        kind = CANOPY_BAY_KIND[i]
        # верх (k=4): центр + тёмная окантовка по бокам
        if kind in glass_mats:
            border = 'TrimDark'
            center = glass_mats[kind]
        elif kind == 'trim':
            border = center = 'TrimDark'
        elif kind == 'roof':
            border = center = 'RoofDark'
        else:
            border = center = 'BodyWhite'
        push([a[4], tr_idx[i], tr_idx[i + 1], b[4]], border, (0, 0, 1))
        push([tr_idx[i], tl_idx[i], tl_idx[i + 1], tr_idx[i + 1]], center,
             (0, 0, 1))
        push([tl_idx[i], a[5], b[5], tl_idx[i + 1]], border, (0, 0, 1))
        # низ (k=0)
        push([a[0], a[1], b[1], b[0]], 'BodyWhite', (0, 0, -1))
    # торцы
    push(list(reversed(rings[0])), 'BodyWhite', (0, -1, 0))
    push(list(rings[-1]), 'BodyWhite', (0, 1, 0))

    # боковины: рамка + стекло, вшитые в ту же оболочку
    inner_2d = _resample_closed(WINDOW_LOOP_YZ, 30)
    for side in (1.0, -1.0):
        if side > 0:
            chain = [1, 2, 3, 4]      # (hb,zb),(hm,zm),(hl,zl),(ht,zt)
        else:
            chain = [0, 7, 6, 5]
        outer = []
        r0 = rings[0]
        # передняя кромка вверх
        outer += [r0[chain[0]], r0[chain[1]], r0[chain[2]], r0[chain[3]]]
        # верхняя кромка вперёд -> назад
        for j in range(1, ns):
            outer.append(rings[j][chain[3]])
        rn = rings[-1]
        # задняя кромка вниз
        outer += [rn[chain[2]], rn[chain[1]], rn[chain[0]]]
        # нижняя кромка назад -> вперёд
        for j in range(ns - 2, 0, -1):
            outer.append(rings[j][chain[0]])
        nloop = len(outer)
        inner = []
        for k in range(nloop):
            y, z = inner_2d[k]
            inner.append(len(verts))
            verts.append((side * canopy_flank_x(y, z), y, z))
        glass_center = len(verts)
        verts.append((side * (canopy_flank_x(-0.05, 1.20) - 0.004),
                      -0.05, 1.20))
        for k in range(nloop):
            k2 = (k + 1) % nloop
            # белая рамка вокруг окна
            push([outer[k], outer[k2], inner[k2], inner[k]],
                 'BodyWhite', (side, 0, 0))
            # тёмное стекло веером от центра
            push([inner[k], inner[k2], glass_center],
                 'InteriorDark', (side, 0, 0))
    _add_part(parts, 'Canopy', 'BodyWhite', verts, faces, closed=True,
              bevel=0.0, face_mats=mats)


def build_car_parts():
    parts = []

    def front_panel(name, mat, pts_xz, offset=0.007):
        y = FRONT_Y - offset
        add_flat_quad(parts, name, mat, [(x, y, z) for (x, z) in pts_xz],
                      (0.0, -1.0, 0.0))

    def yz_disc(name, mat, side, x_abs, cy, cz, r, n=12, off=0.0):
        pts = [(side * (x_abs + off), cy + r * math.cos(2.0 * math.pi * k / n),
                cz + r * math.sin(2.0 * math.pi * k / n)) for k in range(n)]
        add_flat_quad(parts, name, mat, pts, (side, 0.0, 0.0))

    def yz_ring(name, mat, side, x_abs, cy, cz, r_in, r_out, n=12, off=0.0):
        """Кольцо (обод диска) в плоскости YZ."""
        x = side * (x_abs + off)
        verts = []
        for k in range(n):
            a = 2.0 * math.pi * k / n
            ca, sa = math.cos(a), math.sin(a)
            verts.append((x, cy + r_in * ca, cz + r_in * sa))
            verts.append((x, cy + r_out * ca, cz + r_out * sa))
        faces = []
        for k in range(n):
            j = (k + 1) % n
            faces.append((2 * k, 2 * j, 2 * j + 1, 2 * k + 1))
        if side < 0:
            faces = [tuple(reversed(f)) for f in faces]
        _add_part(parts, name, mat, verts, faces, closed=False)

    def side_poly(name, mat, side, pts_yz, x_of_z, add=0.0):
        add_flat_yz_poly(parts, name, mat, side, pts_yz,
                         lambda z: x_of_z(z) + add, offset=0.0)

    # ======================================================================
    # 1. КОЛЁСА (снизу вверх): шины, бирюзовая подложка, серебристый обод,
    #    5 серебристых спиц, ступица
    # ======================================================================
    wheels = [
        ('FL', 1.0, AXLE_FRONT_Y),
        ('FR', -1.0, AXLE_FRONT_Y),
        ('RL', 1.0, AXLE_REAR_Y),
        ('RR', -1.0, AXLE_REAR_Y),
    ]
    for tag, side, y in wheels:
        add_ngon_prism_x(parts, 'Wheel_%s_Tire' % tag, 'TireBlack',
                         side * WHEEL_X, y, WHEEL_Z, WHEEL_R, TIRE_WIDTH,
                         n=12, phase_deg=15.0)
        xf = WHEEL_X + TIRE_WIDTH / 2.0
        # бирюзовая подложка (видна в промежутках между спицами)
        yz_disc('Wheel_%s_RimTeal' % tag, 'RimTeal', side, xf, y, WHEEL_Z,
                0.152, 12, off=0.003)
        # серебристый обод
        yz_ring('Wheel_%s_RimRing' % tag, 'RimSilver', side, xf, y, WHEEL_Z,
                0.146, 0.168, 12, off=0.006)
        yz_disc('Wheel_%s_RimInner' % tag, 'RimDark', side, xf, y, WHEEL_Z,
                0.070, 12, off=0.004)
        # 5 серебристых спиц
        for k in range(5):
            a = math.radians(90.0 + 360.0 * k / 5)
            ca, sa = math.cos(a), math.sin(a)
            prof = [(-0.036, 0.048), (0.036, 0.048), (0.046, 0.146),
                    (-0.046, 0.146)]
            pts = []
            for (ty, tr) in prof:
                ry = y + tr * ca - ty * sa
                rz = WHEEL_Z + tr * sa + ty * ca
                pts.append((side * (xf + 0.010), ry, rz))
            add_flat_quad(parts, 'Wheel_%s_Spoke%d' % (tag, k), 'RimSilver',
                          pts, (side, 0.0, 0.0))
        yz_disc('Wheel_%s_Hub' % tag, 'RimSilver', side, xf, y, WHEEL_Z,
                0.058, 10, off=0.014)
        yz_disc('Wheel_%s_HubCap' % tag, 'RimDark', side, xf, y, WHEEL_Z,
                0.026, 8, off=0.017)

    # ======================================================================
    # 2. ШАССИ-ОСНОВАНИЕ (узкое, между колёсами) И ЧЁРНЫЕ КРЫЛЬЯ
    # ======================================================================
    add_loft(parts, 'ChassisBase', 'BumperDark', [
        (-1.14, 0.20, 0.58, 0.30, 0.76, 0.40, 0.78, 0.46, 0.64),
        (-0.96, 0.17, 0.78, 0.29, 0.86, 0.40, 0.88, 0.48, 0.78),
        (0.00, 0.15, 0.84, 0.29, 0.90, 0.40, 0.90, 0.50, 0.80),
        (0.88, 0.17, 0.78, 0.29, 0.86, 0.40, 0.88, 0.48, 0.78),
        (1.06, 0.22, 0.64, 0.31, 0.78, 0.40, 0.80, 0.46, 0.66),
    ], bevel=0.012)
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_wheel_arch(parts, 'Fender_F_' + tag, 'BumperDark', side,
                       AXLE_FRONT_Y, WHEEL_Z, WHEEL_R + 0.004,
                       WHEEL_R + 0.052, 0.500, 0.652)
        add_wheel_arch(parts, 'Fender_R_' + tag, 'BumperDark', side,
                       AXLE_REAR_Y, WHEEL_Z, WHEEL_R + 0.004,
                       WHEEL_R + 0.052, 0.500, 0.652)

    # ======================================================================
    # 3. БАМПЕРЫ (массивный чёрный передний и задний)
    # ======================================================================
    add_loft(parts, 'FrontBumperDark', 'BumperDark', [
        (-1.195, 0.212, 0.60, 0.30, 0.84, 0.44, 0.86, 0.58, 0.66),
        (-1.135, 0.195, 0.82, 0.31, 0.90, 0.45, 0.92, 0.60, 0.84),
        (-1.020, 0.19, 0.88, 0.32, 0.92, 0.46, 0.94, 0.62, 0.88),
        (-0.800, 0.19, 0.90, 0.34, 0.88, 0.46, 0.90, 0.60, 0.86),
        (-0.640, 0.20, 0.88, 0.36, 0.86, 0.46, 0.88, 0.56, 0.80),
    ], bevel=0.010)
    add_box(parts, 'RearBumper', 'BumperDark', (0.0, 1.065, 0.375),
            (0.86, 0.08, 0.24), bevel=0.015)
    add_box(parts, 'RearPlate', 'PlateWhite', (0.0, 1.108, 0.435),
            (0.28, 0.012, 0.075), bevel=0.006)
    for side in (-1.0, 1.0):
        add_box(parts, 'TailLight_' + ('L' if side > 0 else 'R'), 'TailRed',
                (side * 0.345, 1.070, 0.650), (0.10, 0.030, 0.090),
                bevel=0.010)

    # ======================================================================
    # 4. БЕЛЫЙ КУЗОВ (короткий нос, узкие борта, корма) — оболочка-лофт
    # ======================================================================
    add_loft(parts, 'BodyLower', 'BodyWhite', [
        (-1.150, 0.36, 0.58, 0.56, 0.70, 0.72, 0.68, 0.870, 0.56),
        (-1.105, 0.34, 0.78, 0.55, 0.86, 0.73, 0.84, 0.910, 0.72),
        (-1.020, 0.33, 0.84, 0.54, 0.93, 0.75, 0.91, 0.945, 0.80),
        (-0.900, 0.32, 0.86, 0.54, 0.96, 0.78, 0.95, 0.970, 0.84),
        (-0.600, 0.32, 0.88, 0.54, 0.98, 0.82, 0.96, 1.000, 0.86),
        (0.200, 0.32, 0.90, 0.54, 0.98, 0.82, 0.96, 1.005, 0.88),
        (0.840, 0.33, 0.88, 0.54, 0.96, 0.82, 0.94, 0.995, 0.84),
        (1.060, 0.36, 0.74, 0.56, 0.86, 0.74, 0.84, 0.960, 0.70),
    ], bevel=0.010)

    # ======================================================================
    # 5. ЛИВРЕЯ БОРТОВ: синяя полоса POLIS, полоски, чёрная панель, звезда
    # ======================================================================
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        side_poly('SideBlue_' + tag, 'PoliceBlue', side,
                  rounded_rect_yz(-0.58, 0.22, 0.770, 0.880, 0.038),
                  body_side_x, add=0.008)
        for k, yc in enumerate((-0.555, -0.515, -0.475, -0.435)):
            side_poly('SideStripe_%s%d' % (tag, k), 'LetterWhite', side,
                      [(yc - 0.009, 0.783), (yc + 0.009, 0.783),
                       (yc + 0.009, 0.868), (yc - 0.009, 0.868)],
                      body_side_x, add=0.011)
        side_poly('SideBlack_' + tag, 'TrimDark', side,
                  rounded_rect_yz(-0.62, 0.24, 0.430, 0.752, 0.055),
                  body_side_x, add=0.008)
        side_poly('SideStar_' + tag, 'LetterWhite', side,
                  star_yz(-0.18, 0.605, 0.080, 0.045, 0.060, 12),
                  body_side_x, add=0.012)
        side_poly('SideStarRed_' + tag, 'BadgeRed', side,
                  circle_xz(-0.18, 0.605, 0.031, 12),
                  body_side_x, add=0.015)
        side_poly('SideStarDot_' + tag, 'LetterWhite', side,
                  circle_xz(-0.18, 0.605, 0.013, 10),
                  body_side_x, add=0.018)

    # ======================================================================
    # 6. КАБИНА-АРКА: единая оболочка с интегрированными окнами и рамками
    # ======================================================================
    add_twizy_canopy(parts)

    # ======================================================================
    # 7. КРЫША: одиночная синяя мигалка (чуть сзади)
    # ======================================================================
    add_twizy_lightbar(parts, 'Lightbar', ['LightBlue'],
                       0.0, -0.04, 1.452)

    # ======================================================================
    # 8. ПЕРЕД: решётка, ромб Renault, круглые фары, POLIS, поворотники
    # ======================================================================
    front_panel('FrontGrille', 'TrimDark',
                rounded_rect_yz(-0.195, 0.195, 0.660, 0.750, 0.028), 0.006)
    front_panel('FrontGrilleChin', 'TrimDark', [
        (-0.090, 0.665), (0.090, 0.665), (0.074, 0.600),
        (0.0, 0.578), (-0.074, 0.600)], 0.006)
    front_panel('FrontBadgeOuter', 'ChromeTrim',
                [(0.0, 0.768), (0.052, 0.700), (0.0, 0.632), (-0.052, 0.700)],
                0.012)
    front_panel('FrontBadgeInner', 'TrimDark',
                [(0.0, 0.748), (0.034, 0.700), (0.0, 0.652), (-0.034, 0.700)],
                0.015)
    front_panel('FrontBadgeCore', 'ChromeTrim',
                [(0.0, 0.726), (0.017, 0.700), (0.0, 0.674), (-0.017, 0.700)],
                0.018)
    for side in (-1.0, 1.0):
        t = 'L' if side > 0 else 'R'
        xh = side * 0.248
        front_panel('HeadlightBezel_' + t, 'TrimDark',
                    circle_xz(xh, 0.708, 0.072, 14), 0.006)
        front_panel('HeadlightRing_' + t, 'ChromeTrim',
                    circle_xz(xh, 0.708, 0.064, 14), 0.009)
        front_panel('HeadlightLens_' + t, 'HeadlightCream',
                    circle_xz(xh, 0.708, 0.051, 14), 0.012)
        front_panel('HeadlightGlow_' + t, 'LightWhite',
                    circle_xz(xh - side * 0.006, 0.714, 0.030, 10), 0.015)
        add_box(parts, 'BumperIndicator_' + t, 'Amber',
                (side * 0.395, -1.105, 0.632), (0.056, 0.060, 0.046),
                bevel=0.012)
    front_panel('FrontIntake', 'InteriorDark',
                rounded_rect_yz(-0.165, 0.165, 0.300, 0.372, 0.026),
                1.195 - 1.15 + 0.006)

    # ======================================================================
    # 9. ЗЕРКАЛА
    # ======================================================================
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_box(parts, 'MirrorArm_' + tag, 'TrimDark',
                (side * 0.520, -0.470, 1.020), (0.10, 0.030, 0.030),
                bevel=0.008)
        add_box(parts, 'MirrorHead_' + tag, 'TrimDark',
                (side * 0.595, -0.470, 1.050), (0.070, 0.045, 0.110),
                bevel=0.012)
        add_flat_quad(parts, 'MirrorGlass_' + tag, 'MirrorGlass', [
            (side * 0.595 - 0.026, -0.445, 1.000),
            (side * 0.595 + 0.026, -0.445, 1.000),
            (side * 0.595 + 0.026, -0.445, 1.094),
            (side * 0.595 - 0.026, -0.445, 1.094)], (0.0, 1.0, 0.0))

    return parts


PARTS = build_car_parts()

# Синяя надпись POLIS на синей полосе борта (side=-1 — видимая сторона).
LIVERY_TEXT = [
    ('Text_Polis_Side', 'POLIS', 'LetterWhite', 0.504, -0.075, 0.782,
     0.340, 0.080, 0.10, 1.04, 0.018),
]
HOOD_TEXT = []
HOOD_SLOPE = 0.0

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


def _make_top_text_mesh(name, text, mat_key, materials, y_center, z_center,
                        target_w, target_h, slope=0.2283, shear=0.0,
                        fatten=0.030, space=1.0, parent=None):
    """Надпись на наклонной плоскости капота (лицом вверх-вперёд):
    строка читается слева направо при взгляде спереди."""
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

    c = 1.0 / math.sqrt(1.0 + slope * slope)
    ex = (1.0, 0.0, 0.0)
    ey = (0.0, c, slope * c)
    ez = (0.0, -slope * c, c)
    origin = (0.0, y_center - ey[1] * target_h / 2.0,
              z_center - ey[2] * target_h / 2.0)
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


def _add_hood_text(materials, parent=None):
    objs = []
    for (name, text, mat_key, yc, zc, tw, th, sh, sp, ft) in HOOD_TEXT:
        objs.append(_make_top_text_mesh(
            name, text, mat_key, materials, yc, zc, tw, th,
            slope=HOOD_SLOPE, shear=sh, fatten=ft, space=sp, parent=parent))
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


def _add_plate_text(materials, parent=None):
    objs = []
    objs.append(_make_front_text_mesh(
        'Text_Polis_Front', 'POLIS', 'PoliceBlue', materials,
        FRONT_Y - 0.018, 0.0, 0.800, 0.32, 0.066,
        shear=0.05, fatten=0.010, space=1.04, parent=parent))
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
    _add_hood_text(materials)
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


# -*- coding: utf-8 -*-
"""
Low-poly полицейский седан 1930-х–40-х (чёрно-белый, «78 P.C.T.») — v27.
База стиля серии: lowpoly_falcon_xf_police_v24.py / lowpoly_police_patrol_v20.py.
По фото: чёрный обтекаемый седан с белой крышей и белой верхней частью кабины,
высокая узкая хромированная решётка с ламелями, круглые фары в обтекаемых
обтекателях на крыльях, округлые крылья с подножками, «78» и «PCT.» на передней
двери, «POLICE» на задней двери, два красных маячка на передке крыши,
хром-бампер с вертикальными клыками, большие хром-колпаки.
Обычная (базовая) версия без громкоговорителя; кастомная версия с рупором —
lowpoly_vintage_police_horn_v30.py (v30).
Blender 4.x / 3.6 compatible (проверено на 5.3.1).
"""
import math
import os

# ============================================================================
#  ПАЛИТРА (имя -> (hex, roughness, metallic))
# ============================================================================
MATERIALS = {
    'BodyBlack':       ('#16181E', 0.86, 0.0),
    'BodyWhite':       ('#EDEAE3', 0.84, 0.0),
    'RoofCream':       ('#E1DDD2', 0.88, 0.0),
    'LetterWhite':     ('#F5F3EE', 0.78, 0.0),
    'GlassSide':       ('#1B2B46', 0.75, 0.0),
    'GlassRear':       ('#1E3152', 0.75, 0.0),
    'GlassWindshield': ('#263A5C', 0.65, 0.0),
    'TireBlack':       ('#14131A', 0.90, 0.0),
    'TrimDark':        ('#1B1D22', 0.85, 0.0),
    'SeamGray':        ('#3E444D', 0.85, 0.0),
    'WheelWell':       ('#2C313A', 0.92, 0.0),
    'ChromeTrim':      ('#D2D6DB', 0.45, 0.0),
    'ChromeDark':      ('#8E949C', 0.60, 0.0),
    'HeadlightCream':  ('#DDE3E6', 0.55, 0.0),
    'TailRed':         ('#B3302A', 0.70, 0.0),
    'Amber':           ('#DE8A2E', 0.72, 0.0),
    'RimSilver':       ('#C9CED4', 0.55, 0.05),
    'RimDark':         ('#4A5058', 0.65, 0.10),
    'PlateWhite':      ('#F2F1EA', 0.72, 0.0),
    'PlateInk':        ('#1E2A55', 0.78, 0.0),
    'HornGray':        ('#9BA1A8', 0.60, 0.10),
    'HornRim':         ('#B4BAC1', 0.55, 0.10),
    'HornInner':       ('#7D858E', 0.72, 0.0),
    'HornDark':        ('#3A4048', 0.82, 0.0),
    'RackDark':        ('#23262C', 0.80, 0.10),
    'BeaconRed':       ('#D02B2B', 0.35, 0.0),
}

GROUND_HEX = '#5C8249'
BAND_HEX = '#628651'

RENDER_W, RENDER_H = 1200, 800          # 3:2
RENDER_NAME = 'render_v27.png'

# --- камера: ортография, 3/4 сверху, нос вправо-вниз ---
CAM_AZIMUTH_DEG = -45.0
CAM_ELEVATION_DEG = 33.0
CAM_TARGET = (0.0, 0.0, 0.88)
CAM_DISTANCE = 14.0
CAM_FILL = 0.84
SUN_STRENGTH = 4.2
SUN_ANGLE_DEG = 1.4
WORLD_RGB = (0.42, 0.46, 0.54)
WORLD_STRENGTH = 0.48
VIEW_EXPOSURE = 0.50

# ============================================================================
#  ЧАСТЬ 1. ГЕОМЕТРИЯ (чистый Python, без bpy — для проверки/превью)
# ============================================================================

# --- размеры машины (метры; длина вдоль Y, перед = -Y, вверх = +Z) ---
# Винтажный седан конца 1930-х: длина ~4.95 м, ширина ~1.98 м (с крыльями),
# высота крыши 1.70 м, база 2.88 м; узкий капот, широкая кабина, округлые крылья.
# Поперечные сечения: (y, z_bottom, w_bottom, z_mid, w_mid, z_belt, w_belt, z_top, w_top)
BODY_STATIONS = [
    (-2.26, 0.46, 1.02, 0.64, 1.06, 0.84, 1.04, 0.96, 0.90),  # 0 нос капота (за решёткой)
    (-2.06, 0.40, 1.06, 0.58, 1.10, 0.86, 1.06, 1.02, 0.92),  # 1 кромка капота
    (-1.16, 0.38, 1.08, 0.56, 1.12, 0.88, 1.08, 1.06, 0.94),  # 2 зад капота (cowl)
    (-0.84, 0.36, 1.52, 0.54, 1.56, 0.90, 1.54, 1.08, 1.34),  # 3 база лобового
    (-0.40, 0.34, 1.70, 0.54, 1.76, 0.92, 1.74, 1.70, 1.44),  # 4 перед крыши
    ( 0.86, 0.34, 1.70, 0.54, 1.76, 0.92, 1.74, 1.70, 1.44),  # 5 зад крыши
    ( 1.44, 0.34, 1.68, 0.55, 1.74, 0.92, 1.72, 1.10, 1.36),  # 6 низ заднего стекла
    ( 2.04, 0.38, 1.58, 0.58, 1.66, 0.86, 1.64, 0.99, 1.30),  # 7 багажник
    ( 2.30, 0.46, 1.34, 0.62, 1.44, 0.80, 1.38, 0.93, 1.10),  # 8 корма
]

WHEEL_R = 0.375
WHEEL_Z = WHEEL_R * math.sin(math.radians(60.0))  # плоский низ ровно на Z=0
WHEEL_X = 0.800
TIRE_WIDTH = 0.270
HUB_X = 0.928
AXLE_FRONT_Y = -1.58
AXLE_REAR_Y = 1.30

BODY_SIDE_KNEE_Z = 0.50


def _half_w_at(y, z):
    """Полуширина борта кузова на высоте z в сечении y (по BODY_STATIONS)."""
    st = BODY_STATIONS
    s0, s1, t = st[0], st[0], 0.0
    if y <= st[0][0]:
        pass
    elif y >= st[-1][0]:
        s0, s1 = st[-1], st[-1]
    else:
        for a, b in zip(st, st[1:]):
            if a[0] <= y <= b[0]:
                s0, s1 = a, b
                t = (y - a[0]) / (b[0] - a[0])
                break

    def at(wi, zi):
        return s0[zi] + (s1[zi] - s0[zi]) * t, \
               (s0[wi] + (s1[wi] - s0[wi]) * t) * 0.5
    zb, wb = at(2, 1)
    zm, wm = at(4, 3)
    zl, wl = at(6, 5)
    zt, wt = at(8, 7)
    prof = [(zb, wb), (zm, wm), (zl, wl), (zt, wt)]
    if z <= prof[0][0]:
        return prof[0][1]
    for (za, wa), (zb_, wb_) in zip(prof, prof[1:]):
        if z <= zb_:
            u = (z - za) / (zb_ - za) if zb_ > za else 0.0
            return wa + (wb_ - wa) * u
    return prof[-1][1]


def add_flank_poly(parts, name, mat, side, pts_yz, offset=0.005):
    """Полигон-накладка на борту с учётом сужения кузова к носу и корме."""
    def px(y, z):
        return side * (_half_w_at(y, z) + offset)

    cy = sum(p[0] for p in pts_yz) / len(pts_yz)
    cz = sum(p[1] for p in pts_yz) / len(pts_yz)
    ring = [(px(y, z), y, z) for (y, z) in pts_yz]
    verts = [(px(cy, cz), cy, cz)] + ring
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


def vintage_face_mat(i, k, cy, cz):
    """Чёрный низ/капот/багажник, белая крыша и верх кабины, тёмное днище."""
    if k in (0, 1, 7):
        return 'TrimDark'
    if cz > 1.12 and -0.95 < cy < 1.50:
        return 'BodyWhite'
    return 'BodyBlack'


def _ellipse_xz(cx, cz, rx, rz, n=16):
    return [(cx + rx * math.cos(2.0 * math.pi * k / n),
             cz + rz * math.sin(2.0 * math.pi * k / n)) for k in range(n)]



def body_side_x(z):
    """X боковины кузова: низ 0.85→0.88 к z=0.50, дальше вертикально."""
    if z <= BODY_SIDE_KNEE_Z:
        t = max(0.0, min(1.0, (z - 0.34) / (BODY_SIDE_KNEE_Z - 0.34)))
        return 0.85 + 0.03 * t
    return 0.88


def flank_x(z):
    """X наклонной боковины кабины (tumblehome) для боковых стёкол."""
    return 0.87 - 0.1923 * (z - 0.92)


def add_prism_y(parts, name, mat, cx, cy, cz, radius, length, n=8,
                smooth=False):
    """Призма вдоль оси Y (ось, фары): n-угольник в плоскости XZ."""
    h = length / 2.0
    verts = []
    for k in range(n):
        a = 2.0 * math.pi * k / n + math.pi / 8.0
        x = cx + radius * math.cos(a)
        z = cz + radius * math.sin(a)
        verts.append((x, cy - h, z))
        verts.append((x, cy + h, z))
    faces = [tuple(2 * k for k in range(n - 1, -1, -1)),
             tuple(2 * k + 1 for k in range(n))]
    for k in range(n):
        j = (k + 1) % n
        faces.append((2 * k, 2 * j, 2 * j + 1, 2 * k + 1))
    _add_part(parts, name, mat, verts, faces, closed=True, smooth=smooth)


def add_fender(parts, name, mat, side, axle_y, a0_deg, a1_deg, n,
               r_out, r_in, x_in, x_out, smooth=False):
    """Округлое крыло над колесом: дуга в YZ (угол от оси +Y), ширина по X."""
    verts = []
    rings = []
    for i in range(n + 1):
        a = math.radians(a0_deg + (a1_deg - a0_deg) * i / float(n))
        ca, sa = math.cos(a), math.sin(a)
        pts = [
            (x_in, axle_y + r_in * ca, WHEEL_Z + r_in * sa),
            (x_out, axle_y + r_in * ca, WHEEL_Z + r_in * sa),
            (x_in, axle_y + r_out * ca, WHEEL_Z + r_out * sa),
            (x_out, axle_y + r_out * ca, WHEEL_Z + r_out * sa),
        ]
        ring = []
        for (x, y, z) in pts:
            ring.append(len(verts))
            verts.append((side * x, y, z))
        rings.append(ring)
    faces = []
    for a, b in zip(rings, rings[1:]):
        faces.append((a[2], a[3], b[3], b[2]))
        faces.append((a[0], a[1], b[1], b[0]))
        faces.append((a[0], a[2], b[2], b[0]))
        faces.append((a[1], a[3], b[3], b[1]))
    faces.append((rings[0][0], rings[0][1], rings[0][3], rings[0][2]))
    faces.append((rings[-1][0], rings[-1][1], rings[-1][3], rings[-1][2]))
    _add_part(parts, name, mat, verts, faces, closed=True, smooth=smooth)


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


def add_loft(parts, name, mat, stations, bevel=0.0, face_mat_fn=None,
             smooth=False, bevel_segments=1):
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
            # Секция лобового (станция 4 -> 5): боковая грань «пояс->крыша»
            # скручена винтом — режем по диагонали «пояс спереди — крыша сзади».
            if i == 4 and k == 3:
                faces.append((a[k], a[k2], b[k2]))
                face_ik.append((i, k))
                faces.append((a[k], b[k2], b[k]))
                face_ik.append((i, k))
            elif i == 4 and k == 5:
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
                      normal_hint, offset=0.007):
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
    """Накладка на боковине кузова: полигон режется по перегибу боковины
    z=BODY_SIDE_KNEE_Z; каждая половина кладётся веером на x=body_side_x(z)."""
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
    """Мигалка на крыше одним цельным мешем: тёмный плинтус + цветные линзы
    со скосами + тёмные рёбра между секциями. Классический длинный бар."""
    verts, faces, face_mats = [], [], []
    half_len = 0.600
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
    """Угловатая накладка-«бровь» колёсной арки: дуга над верхом колеса."""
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


def classic_face_mat(i, k, cy, cz):
    """Раскраска оболочки: чёрный кузов, тёмное днище/низ боков, белая
    крыша и белые стойки кабины (классическая чёрно-белая ливрея)."""
    if i in (4, 5, 6) and k in (3, 4, 5):
        return 'BodyWhite'
    if k in (0, 1, 7):
        return 'TrimDark'
    return 'BodyBlack'


def _xform2(pts, cy, cz, s):
    return [(cy + (p[0] - cy) * s, cz + (p[1] - cz) * s) for p in pts]


# ---------------------------------------------------------------------------
#  Сборка машины
# ---------------------------------------------------------------------------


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


def add_horn(parts, name, throat, direction, length, r0, r1, n=14,
             outer_mat='HornGray', rim_mat='HornRim', inner_mat='HornInner',
             cap_mat='HornDark'):
    """Громкоговоритель-рупор: усечённый конус с раструбом, ободком и тёмным
    нутром (виден изнутри), сферическая заглушка у горловины."""
    dx, dy, dz = direction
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

    # --- единый кузов + кабина: чёрный низ, белая крыша/верх кабины ---
    add_loft(parts, 'Body', 'BodyBlack', BODY_STATIONS, bevel=0.018,
             face_mat_fn=vintage_face_mat, smooth=True, bevel_segments=2)

    # --- стёкла ---
    add_glass_on_face(parts, 'Windshield', 'GlassWindshield',
                      (-0.67, -0.84, 1.08), (0.67, -0.84, 1.08),
                      (-0.72, -0.40, 1.70), (0.72, -0.40, 1.70),
                      0.10, 0.90, 0.07, 0.92, (0.0, -1.0, 0.7))
    add_glass_on_face(parts, 'RearGlass', 'GlassRear',
                      (-0.68, 1.44, 1.10), (0.68, 1.44, 1.10),
                      (-0.72, 0.86, 1.70), (0.72, 0.86, 1.70),
                      0.10, 0.90, 0.08, 0.91, (0.0, 0.8, 0.6))
    # щётки стеклоочистителя у нижнего края лобового стекла
    w_bl, w_br = (-0.67, -0.84, 1.08), (0.67, -0.84, 1.08)
    w_tl, w_tr = (-0.72, -0.40, 1.70), (0.72, -0.40, 1.70)
    w_nx, w_ny, w_nz = 0.0, -0.8192, 0.5735     # нормаль лобового стекла
    w_off = 0.013
    for wk, (s0, s1) in enumerate(((0.15, 0.43), (0.57, 0.85))):
        pts = []
        for (ws, wt) in ((s0, 0.100), (s1, 0.100), (s1, 0.122), (s0, 0.122)):
            px, py, pz = _quad_pt(w_bl, w_br, w_tl, w_tr, ws, wt)
            pts.append((px + w_nx * w_off, py + w_ny * w_off,
                        pz + w_nz * w_off))
        add_flat_quad(parts, 'Wiper_%d' % wk, 'ChromeDark', pts,
                      (0.0, -1.0, 0.7))

    for side, sname in ((1.0, 'L'), (-1.0, 'R')):
        for pname, quad in (('Front', [(-0.30, 1.00), (0.22, 1.00), (0.22, 1.58), (-0.30, 1.58)]),
                            ('Rear', [(0.30, 1.00), (0.84, 1.00), (0.82, 1.58), (0.30, 1.58)])):
            pts = [(side * (flank_x(z) + 0.0065), y, z + 0.001) for (y, z) in quad]
            add_flat_quad(parts, 'SideGlass_%s_%s' % (sname, pname), 'GlassSide',
                          pts, (side * 0.88, 0.0, 0.3))

    # --- хром-полоса по поясу (beltline) и ручки дверей ---
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_box(parts, 'BeltTrim_' + tag, 'ChromeTrim',
                (side * 0.879, 0.56, 0.935), (0.014, 1.74, 0.020),
                bevel=0.004, smooth=True, bevel_segments=2)
        for k, hy in enumerate((0.10, 0.68)):
            add_box(parts, 'DoorHandle_%d_%s' % (k, tag), 'ChromeTrim',
                    (side * 0.879, hy, 0.860), (0.022, 0.105, 0.026),
                    bevel=0.006, smooth=True, bevel_segments=2)

    # --- швы дверей (тонкие серые линии на борту) ---
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        for k, sy in enumerate((-0.46, 0.26)):
            add_flank_poly(parts, 'DoorSeam_%d_%s' % (k, tag), 'SeamGray',
                           side, [(sy - 0.006, 0.46), (sy + 0.006, 0.46),
                                  (sy + 0.006, 0.925), (sy - 0.006, 0.925)],
                           offset=0.004)

    # --- перед: высокая узкая решётка с ламелями + хром-окантовка ---
    add_box(parts, 'GrilleShell', 'ChromeTrim', (0.0, -2.300, 0.720),
            (0.500, 0.100, 0.580), bevel=0.052, smooth=True, bevel_segments=2)
    add_box(parts, 'GrilleDark', 'TrimDark', (0.0, -2.352, 0.720),
            (0.400, 0.020, 0.460), bevel=0.016, smooth=True, bevel_segments=2)
    for k in range(8):
        bz = 0.527 + k * 0.0552
        add_box(parts, 'GrilleBar_%d' % k, 'ChromeTrim', (0.0, -2.364, bz),
                (0.385, 0.012, 0.016), bevel=0.004)
    add_box(parts, 'GrilleProw', 'ChromeTrim', (0.0, -2.374, 0.720),
            (0.028, 0.014, 0.470), bevel=0.005, smooth=True, bevel_segments=2)
    # хромированный капот-финишёр
    add_box(parts, 'HoodOrnament', 'ChromeTrim', (0.0, -2.245, 0.985),
            (0.036, 0.140, 0.028), bevel=0.009, smooth=True, bevel_segments=2)
    # тонкая хром-полоса по центру крышки капота (от решётки к лобовому)
    hood_top = [(-2.21, 0.975), (-2.06, 1.020), (-1.16, 1.060)]

    def _hood_z(y):
        for (ya, za), (yb, zb) in zip(hood_top, hood_top[1:]):
            if y <= yb:
                return za + (zb - za) * (y - ya) / (yb - ya)
        return hood_top[-1][1]

    for k, (ya, yb) in enumerate(zip([p[0] for p in hood_top],
                                     [p[0] for p in hood_top][1:])):
        za, zb = _hood_z(ya) + 0.006, _hood_z(yb) + 0.006
        add_flat_quad(parts, 'HoodStrip_%d' % k, 'ChromeTrim',
                      [(-0.015, ya, za), (0.015, ya, za),
                       (0.015, yb, zb), (-0.015, yb, zb)],
                      (0.0, -0.1, 1.0))

    # --- хром-ламели по бокам капота ---
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        for k, lz in enumerate((0.640, 0.700, 0.760, 0.820)):
            add_box(parts, 'HoodLouver_%d_%s' % (k, tag), 'ChromeTrim',
                    (side * 0.552, -1.56, lz), (0.020, 0.62, 0.024),
                    bevel=0.006, smooth=True, bevel_segments=2)

    # --- круглые фары в обтекателях на крыльях ---
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_prism_y(parts, 'HeadlightPod_' + tag, 'BodyBlack',
                    side * 0.655, -1.83, 0.945, 0.105, 0.36, n=10, smooth=True)
        add_prism_y(parts, 'HeadlightRing_' + tag, 'ChromeTrim',
                    side * 0.655, -2.015, 0.945, 0.103, 0.030, n=12, smooth=True)
        add_prism_y(parts, 'Headlight_' + tag, 'HeadlightCream',
                    side * 0.655, -2.032, 0.945, 0.090, 0.030, n=12, smooth=True)
        # янтарный повторитель на передке крыла
        add_prism_y(parts, 'Marker_' + tag, 'Amber',
                    side * 0.655, -2.050, 0.800, 0.030, 0.028, n=8, smooth=True)

    # --- хромированный бампер с клыками, кронштейнами и номером ---
    # бампер вплотную к решётке (раньше висел в 15 см впереди неё)
    add_box(parts, 'FrontBumper', 'ChromeTrim', (0.0, -2.445, 0.420),
            (1.84, 0.090, 0.110), bevel=0.030, smooth=True, bevel_segments=2)
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_box(parts, 'BumperGuard_' + tag, 'ChromeTrim',
                (side * 0.38, -2.505, 0.470), (0.055, 0.060, 0.260),
                bevel=0.018, smooth=True, bevel_segments=2)
        # кованые кронштейны бампера к раме под носом
        add_box(parts, 'BumperIron_' + tag, 'ChromeDark',
                (side * 0.40, -2.190, 0.398), (0.055, 0.500, 0.080),
                bevel=0.012, smooth=True, bevel_segments=2)
    add_box(parts, 'FrontPlateFrame', 'TrimDark', (0.0, -2.495, 0.390),
            (0.360, 0.012, 0.115), bevel=0.003)
    add_box(parts, 'FrontPlate', 'PlateWhite', (0.0, -2.504, 0.390),
            (0.335, 0.008, 0.095), bevel=0.002)

    # --- округлые крылья, подножки, тёмные колёсные нищи ---
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_fender(parts, 'FenderFront_' + tag, 'BodyBlack', side,
                   AXLE_FRONT_Y, -6.0, 160.0, 7, 0.520, 0.445, 0.640, 0.990,
                   smooth=True)
        add_fender(parts, 'FenderRear_' + tag, 'BodyBlack', side,
                   AXLE_REAR_Y, -14.0, 172.0, 7, 0.500, 0.430, 0.660, 0.975,
                   smooth=True)
        add_box(parts, 'RunningBoard_' + tag, 'BodyBlack',
                (side * 0.925, -0.12, 0.335), (0.160, 1.90, 0.045),
                bevel=0.012, smooth=True, bevel_segments=2)
        add_box(parts, 'RunningBoardTrim_' + tag, 'ChromeTrim',
                (side * 1.000, -0.12, 0.322), (0.018, 1.86, 0.018),
                bevel=0.005, smooth=True, bevel_segments=2)
        well_rel = [(-0.40, -0.05), (-0.37, 0.14), (-0.26, 0.29), (-0.10, 0.37),
                    (0.10, 0.37), (0.26, 0.29), (0.37, 0.14), (0.40, -0.05)]
        for axle_y, atag in ((AXLE_FRONT_Y, 'F'), (AXLE_REAR_Y, 'R')):
            pts = [(axle_y + dy, WHEEL_Z + dz) for (dy, dz) in well_rel]
            add_body_panel_poly(parts, 'WheelWell_%s_%s' % (atag, tag),
                                'WheelWell', side, pts, offset=0.004)

    # --- днище (скрытая тёмная балка) ---
    add_box(parts, 'Underbody', 'TrimDark', (0.0, 0.0, 0.290),
            (1.10, 3.90, 0.140), bevel=0.02)

    # --- корма: круглые фонари, ручка багажника, хром-бампер, выхлоп ---
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_prism_y(parts, 'TaillightRing_' + tag, 'ChromeTrim',
                    side * 0.520, 2.302, 0.800, 0.064, 0.030, n=10, smooth=True)
        add_prism_y(parts, 'Taillight_' + tag, 'TailRed',
                    side * 0.520, 2.318, 0.800, 0.055, 0.040, n=10, smooth=True)
    add_box(parts, 'TrunkHandle', 'ChromeTrim', (0.0, 2.325, 0.660),
            (0.320, 0.020, 0.035), bevel=0.008, smooth=True, bevel_segments=2)
    add_box(parts, 'RearBumper', 'ChromeTrim', (0.0, 2.440, 0.440),
            (1.70, 0.090, 0.100), bevel=0.030, smooth=True, bevel_segments=2)
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_box(parts, 'RearBumperIron_' + tag, 'ChromeDark',
                (side * 0.42, 2.205, 0.400), (0.055, 0.530, 0.080),
                bevel=0.012, smooth=True, bevel_segments=2)
    add_box(parts, 'Exhaust', 'ChromeDark', (-0.50, 2.420, 0.260),
            (0.060, 0.140, 0.050), bevel=0.012, smooth=True, bevel_segments=2)

    # --- колёса серии: 6-гранные шины, тёмный диск, серебристое кольцо, хром-колпак ---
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
                        side * HUB_X, y, WHEEL_Z, 0.250, 0.030)
        add_hex_prism_x(parts, 'Wheel_' + tag + '_RimRing', 'RimSilver',
                        side * (HUB_X + 0.006), y, WHEEL_Z, 0.200, 0.026)
        add_hex_prism_x(parts, 'Wheel_' + tag + '_Cap', 'ChromeTrim',
                        side * (HUB_X + 0.014), y, WHEEL_Z, 0.145, 0.044)

    # --- крыша: вставка-топ, хромированные водостоки, антенна ---
    add_box(parts, 'RoofPanel', 'RoofCream', (0.0, 0.32, 1.706),
            (1.22, 0.90, 0.018), bevel=0.012, smooth=True, bevel_segments=2)
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_box(parts, 'DripRail_' + tag, 'ChromeTrim',
                (side * 0.700, 0.23, 1.692), (0.036, 1.20, 0.030),
                bevel=0.010, smooth=True, bevel_segments=2)
    add_cyl_axis(parts, 'AntennaBase', 'RackDark',
                 (-0.50, 0.70, 1.712), (-0.50, 0.70, 1.752), 0.028, n=8)
    add_cyl_axis(parts, 'AntennaMast', 'ChromeDark',
                 (-0.50, 0.70, 1.750), (-0.50, 0.88, 2.140), 0.009, n=6)

    # --- два красных маячка на передке крыши (как на фото) ---
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_box(parts, 'BeaconBase_' + tag, 'RackDark',
                (side * 0.40, -0.22, 1.715), (0.085, 0.085, 0.035),
                bevel=0.010, smooth=True, bevel_segments=2)
        add_cyl_axis(parts, 'BeaconLens_' + tag, 'BeaconRed',
                     (side * 0.40, -0.22, 1.730), (side * 0.40, -0.22, 1.860),
                     0.050, n=10)

    return parts


PARTS = build_car_parts()

# Надписи ливреи (как на фото: «78» и «PCT.» на передней двери, POLICE на задней):
# (имя, текст, материал, x-плоскость, y-центр, z-низ, ширина, высота, наклон,
#  межбуквенный интервал, жирность).
LIVERY_TEXT = [
    ('Text_78', '78', 'LetterWhite', 0.888, -0.16, 0.610,
     0.165, 0.115, 0.0, 0.98, 0.030),
    ('Text_PCT', 'PCT.', 'LetterWhite', 0.888, -0.16, 0.468,
     0.350, 0.105, 0.0, 0.95, 0.026),
    ('Text_Police_Rear', 'POLICE', 'LetterWhite', 0.888, 0.60, 0.560,
     0.590, 0.115, 0.0, 0.90, 0.028),
]

# Номер спереди: (заголовок, основной текст, центры/ширины)
PLATE_HEADER = ('POLICE', 0.421, 0.160, 0.013)
PLATE_MAIN = ('78 PCT', 0.371, 0.220, 0.044)

# Крупный бортовой номер на крыше (читается с воздуха; строка = +X, верх = +Y)
ROOF_TEXT = ('78', 0.0, 0.32, 0.60, 0.44, 1.721)


def _add_plate_text(materials, parent=None):
    objs = []
    htxt, hz, hw, hh = PLATE_HEADER
    mtxt, mz, mw, mh = PLATE_MAIN
    y_face = -2.512
    objs.append(_make_front_text_mesh(
        'PlateText_Header', htxt, 'PlateInk', materials,
        y_face, 0.0, hz, hw, hh, space=1.05, parent=parent))
    objs.append(_make_front_text_mesh(
        'PlateText_Main', mtxt, 'PlateInk', materials,
        y_face, 0.0, mz, mw, mh, space=1.02, parent=parent))
    return objs


def count_triangles(parts):
    """Приблизительный подсчёт треугольников (фаски добавляют грани)."""
    total = 0
    for p in parts:
        for f in p['faces']:
            total += max(1, len(f) - 2)
    return total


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


def _make_roof_text_mesh(name, text, mat_key, materials, x_center, y_center,
                         target_w, target_h, z_plane, shear=0.0, fatten=0.014,
                         space=1.0, parent=None):
    """Надпись на крыше: лежит на горизонтальной плоскости, строка = +X,
    верх букв = +Y (читается слева направо при взгляде спереди)."""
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
        v.co.z = z_plane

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


def _add_roof_text(materials, parent=None):
    txt, xc, yc, tw, th, zp = ROOF_TEXT
    return [_make_roof_text_mesh(
        'RoofText_Number', txt, 'PlateInk', materials, xc, yc, tw, th, zp,
        space=1.02, parent=parent)]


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
                     part['mat'], flat=not part.get('smooth', False),
                     closed=part['closed'],
                     bevel=part.get('bevel', 0.0),
                     bevel_angle=part.get('bevel_angle'),
                     smooth=part.get('smooth', False),
                     bevel_segments=part.get('bevel_segments', 1))

    _add_livery(materials)
    _add_plate_text(materials)
    _add_roof_text(materials)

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

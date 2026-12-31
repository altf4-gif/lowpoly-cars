# -*- coding: utf-8 -*-
"""
Low-poly Ford F-150 Police Responder (чёрный полицейский пикап) — v8.
Стиль тот же, что v6/v7: пастель/фаски, реальный свет (Sun + холодный World),
оливковый фон, ортокамера 3/4 сверху (1200×800, EEVEE, AgX).

Отличия от SUV v7:
- пикап с двойной кабиной (crew cab) и коротким кузовом: 5.80 × 2.00 × 1.93 м;
- чёрный кузов, БЕЛЫЙ капот (верхние грани лофта) и белая полоса на передней
  двери с чёрной надписью POLICE; ниже — белая RESPONDER; на борту кузова
  «TO PROTECT & SERVE» и «911»;
- высокий клиренс, крупные внедорожные колёса (R=0.44) с чёрными дисками;
- массивный кенгурятник с LED-мигалкой (синий/красный) в верхней перекладине;
- низкопрофильная мигалка на крыше, пороги (running boards), большие зеркала.

Запуск: Blender → Scripting → Run Script (или blender -b -P файл).
Рендер: render_v8.png рядом со скриптом.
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
    'GrilleDark':     ('#30353F', 0.85, 0.0),
    'GrilleBar':      ('#5A6170', 0.65, 0.0),
    'PushSteel':      ('#3A404B', 0.55, 0.0),
    'TireBlack':      ('#131318', 0.92, 0.0),
    'RimDark':        ('#25272D', 0.75, 0.0),
    'ChromeTrim':     ('#C9CDD3', 0.45, 0.0),
    'HubDark':        ('#8E8A8F', 0.85, 0.0),
    'TrimDark':       ('#1B1D22', 0.85, 0.0),
    'WheelWell':      ('#262A31', 0.92, 0.0),
    'BumperGray':     ('#BEC2C6', 0.78, 0.0),
    'HeadlightCream': ('#D8E0E8', 0.55, 0.0),
    'TailRed':        ('#B3302A', 0.75, 0.0),
    'Amber':          ('#DE8A2E', 0.75, 0.0),
    'MirrorGlass':    ('#9FB2C6', 0.35, 0.0),
}

GROUND_HEX = '#5C8249'
BAND_HEX = '#628651'

RENDER_W, RENDER_H = 1200, 800
RENDER_NAME = 'render_v8.png'

# --- камера: ортография, 3/4 сверху, нос вправо-вниз ---
CAM_AZIMUTH_DEG = -45.0
CAM_ELEVATION_DEG = 33.0
CAM_TARGET = (0.0, 0.0, 0.90)
CAM_DISTANCE = 16.0
CAM_FILL = 0.88
SUN_STRENGTH = 4.2
SUN_ANGLE_DEG = 1.4
WORLD_RGB = (0.42, 0.46, 0.54)
WORLD_STRENGTH = 0.52
VIEW_EXPOSURE = 0.50

# --- размеры пикапа (метры; перед = -Y, вверх = +Z) ---
# Сечения: (y, z_bottom, w_bottom, z_mid, w_mid, z_belt, w_belt, z_top, w_top)
BODY_STATIONS = [
    (-2.90, 0.40, 1.46, 0.62, 1.80, 0.84, 1.92, 1.12, 1.80),  # 0 торец (решётка)
    (-2.76, 0.36, 1.72, 0.64, 1.96, 0.96, 1.96, 1.20, 1.86),  # 1 кромка бампера
    (-2.40, 0.36, 1.82, 0.64, 2.00, 1.04, 1.98, 1.26, 1.88),  # 2 край капота
    (-1.02, 0.36, 1.84, 0.64, 2.00, 1.16, 1.98, 1.34, 1.90),  # 3 жабо / база лобового
    (-0.38, 0.36, 1.84, 0.64, 2.00, 1.16, 1.98, 1.92, 1.62),  # 4 перед крыши
    ( 0.98, 0.36, 1.84, 0.64, 2.00, 1.16, 1.98, 1.92, 1.62),  # 5 зад крыши (C-стойка)
    ( 1.22, 0.38, 1.82, 0.64, 2.00, 1.16, 1.98, 1.24, 1.92),  # 6 зад кабины / борт кузова
    ( 2.78, 0.38, 1.82, 0.64, 2.00, 1.16, 1.98, 1.24, 1.92),  # 7 борт кузова у задка
    ( 2.90, 0.44, 1.70, 0.60, 1.88, 0.98, 1.88, 1.16, 1.80),  # 8 корма (торец)
]

WHEEL_R = 0.440
WHEEL_Z = WHEEL_R * math.sin(math.radians(60.0))
WHEEL_X = 0.875                        # наружная грань шины 1.035
TIRE_WIDTH = 0.320
RIM_R = 0.270
RIM_X = 1.040
RIM_W = 0.048
CAP_R = 0.092
CAP_X = 1.068
CAP_W = 0.020
AXLE_FRONT_Y = -1.78
AXLE_REAR_Y = 1.86

# --- стёкла: плоские накладки на гранях кузова ---
# Лобовое: грань 3→4 (S3 жабо → S4 перед крыши)
WS_BL, WS_BR = (-0.900, -1.02, 1.34), (0.900, -1.02, 1.34)
WS_TL, WS_TR = (-0.765, -0.38, 1.92), (0.765, -0.38, 1.92)
# Заднее окно кабины: грань 5→6 (S5 зад крыши → S6 низ окна)
RG_BL, RG_BR = (-0.885, 1.22, 1.24), (0.885, 1.22, 1.24)
RG_TL, RG_TR = (-0.765, 0.98, 1.92), (0.765, 0.98, 1.92)

# Боковые стёкла (y, z) — контуры сидят на фактической боковине кузова:
# переднее стекло повторяет наклон стойки A, заднее — наклон стойки C
# (стекло доходит до задней стойки), между дверями B-стойка.
SIDE_GLASS_FRONT = [(-0.98, 1.22), (0.02, 1.22), (0.02, 1.82),
                    (-0.4233, 1.82), (-0.98, 1.3155)]
SIDE_GLASS_MID = [(0.08, 1.22), (1.1793, 1.22), (0.9676, 1.82), (0.08, 1.82)]

BODY_SIDE_KNEE_Z = 0.64


def body_side_x(z):
    """X боковины кузова: низ 0.92→1.00 к перегибу 0.64, выше 1.00→0.99."""
    if z <= BODY_SIDE_KNEE_Z:
        t = max(0.0, min(1.0, (z - 0.36) / (BODY_SIDE_KNEE_Z - 0.36)))
        return 0.92 + 0.08 * t
    return 1.00 - 0.01 * (z - BODY_SIDE_KNEE_Z) / (1.16 - BODY_SIDE_KNEE_Z)


def flank_x(z):
    """X наклонной боковины кабины (tumblehome) для боковых стёкол:
    от пояса (z=1.16, x=0.99) к кромке крыши (z=1.92, x=0.81)."""
    return 0.99 - 0.18 * (z - 1.16) / (1.92 - 1.16)

def _side_body_tris():
    """Треугольники боковой поверхности кузова (грань k=3 лофта) на стороне +X
    — с тем же разбиением, что и в add_loft (диагональ a3→b4)."""
    st = BODY_STATIONS
    tris = []
    for i in range(len(st) - 1):
        a, b = st[i], st[i + 1]
        a3 = (a[6] * 0.5, a[0], a[5])
        a4 = (a[8] * 0.5, a[0], a[7])
        b4 = (b[8] * 0.5, b[0], b[7])
        b3 = (b[6] * 0.5, b[0], b[5])
        tris.append((a3, a4, b4))
        tris.append((a3, b4, b3))
    return tris


def add_side_glass(parts, name, mat, side, yz_pts, lift=0.0065):
    """Боковое стекло: контур (y, z) режется по треугольникам боковой
    поверхности кузова; каждая часть ложится ровно в плоскость своей грани
    и приподнимается на lift по её нормали — стекло повторяет стойки A/C/D
    без парения и без протыкания кузова (как проекционная декаль)."""
    def _ccw2(poly):
        area = 0.0
        m = len(poly)
        for i in range(m):
            y0, z0 = poly[i]
            y1, z1 = poly[(i + 1) % m]
            area += y0 * z1 - y1 * z0
        return poly if area > 0.0 else list(reversed(poly))

    def _clip2(subject, clipper):
        out = list(subject)
        m = len(clipper)
        for i in range(m):
            cy0, cz0 = clipper[i]
            cy1, cz1 = clipper[(i + 1) % m]
            inp = out
            out = []
            if not inp:
                break
            m2 = len(inp)
            for j in range(m2):
                py, pz = inp[j]
                qy, qz = inp[(j + 1) % m2]
                dp = (cy1 - cy0) * (pz - cz0) - (cz1 - cz0) * (py - cy0)
                dq = (cy1 - cy0) * (qz - cz0) - (cz1 - cz0) * (qy - cy0)
                pin = dp >= -1e-12
                qin = dq >= -1e-12
                if qin:
                    if not pin:
                        t = dp / (dp - dq)
                        out.append((py + (qy - py) * t,
                                    pz + (qz - pz) * t))
                    out.append((qy, qz))
                elif pin:
                    t = dp / (dp - dq)
                    out.append((py + (qy - py) * t,
                                pz + (qz - pz) * t))
        return out

    poly = _ccw2(list(yz_pts))
    for ti, tri in enumerate(_side_body_tris()):
        cl = _clip2(poly, _ccw2([(p[1], p[2]) for p in tri]))
        if len(cl) < 3:
            continue
        area = 0.0
        for i in range(len(cl)):
            y0, z0 = cl[i]
            y1, z1 = cl[(i + 1) % len(cl)]
            area += y0 * z1 - y1 * z0
        if abs(area) * 0.5 < 1e-5:
            continue
        (x0, y0, z0), (x1, y1, z1), (x2, y2, z2) = tri
        den = (y1 - y0) * (z2 - z0) - (y2 - y0) * (z1 - z0)
        if abs(den) < 1e-12:
            continue
        ux, uy, uz = x1 - x0, y1 - y0, z1 - z0
        vx, vy, vz = x2 - x0, y2 - y0, z2 - z0
        nx = uy * vz - uz * vy
        ny = uz * vx - ux * vz
        nz = ux * vy - uy * vx
        nl = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
        nx, ny, nz = nx / nl, ny / nl, nz / nl
        if nx < 0.0:
            nx, ny, nz = -nx, -ny, -nz
        pts = []
        for (y, z) in cl:
            u = ((y - y0) * (z2 - z0) - (y2 - y0) * (z - z0)) / den
            v = ((y1 - y0) * (z - z0) - (y - y0) * (z1 - z0)) / den
            x = (1.0 - u - v) * x0 + u * x1 + v * x2
            pts.append((side * (x + nx * lift),
                        y + ny * lift,
                        z + nz * lift))
        n = len(pts)
        faces = [(0, i, i + 1) for i in range(1, n - 1)]
        f0 = faces[0]
        if _newell_orient([pts[f0[0]], pts[f0[1]], pts[f0[2]]],
                          (side, 0.0, 0.0)) < 0.0:
            faces = [tuple(reversed(f)) for f in faces]
        _add_part(parts, '%s_%d' % (name, ti), mat, pts, faces, closed=False)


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


def add_loft(parts, name, mat, stations, bevel=0.0, face_mat_fn=None,
             skip_top=()):
    """Замкнутая оболочка-лофт по поперечным 8-точечным сечениям.
    face_mat_fn(k, centroid_y) -> материал грани (k — индекс боковой грани).
    skip_top — индексы сегментов, у которых не строится верхняя грань (k=4):
    так делается открытый кузов пикапа."""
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
    face_k = []
    for i in range(len(rings) - 1):
        a = rings[i]
        b = rings[i + 1]
        for k in range(n):
            k2 = (k + 1) % n
            if k == 4 and i in skip_top:
                continue
            if i == 3 and k == 3:
                faces.append((a[k], a[k2], b[k2]))
                faces.append((a[k], b[k2], b[k]))
                face_k.extend([k, k])
            elif i == 3 and k == 5:
                faces.append((a[k], a[k2], b[k]))
                faces.append((a[k2], b[k2], b[k]))
                face_k.extend([k, k])
            else:
                faces.append((a[k], a[k2], b[k2], b[k]))
                face_k.append(k)
    faces.append(tuple(reversed(rings[0])))
    faces.append(tuple(rings[-1]))
    face_k.extend([4, 4])
    face_mats = None
    if face_mat_fn is not None:
        face_mats = []
        for f, k in zip(faces, face_k):
            cy = sum(verts[i][1] for i in f) / float(len(f))
            face_mats.append(face_mat_fn(k, cy))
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
    outer = [(-0.560, 0.600), (-0.470, 0.760), (-0.270, 0.880),
             (0.270, 0.880), (0.470, 0.760), (0.560, 0.600)]
    inner = [(-0.450, 0.600), (-0.375, 0.725), (-0.215, 0.840),
             (0.215, 0.840), (0.375, 0.725), (0.450, 0.600)]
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


# Белая полоса на обеих дверях кабины одной лентой (y, z) — без разрыва
# по B-стойке; надпись POLICE одна, растянута на две двери.
SIDE_BAND_YZ = [(-1.00, 1.100), (0.86, 1.100), (0.86, 0.760), (-1.00, 0.760)]

# Надписи ливреи: (имя, текст, материал, x-плоскость, y-центр, z-низ,
# ширина, высота, наклон, межбуквенный, жирность).
LIVERY_TEXT = [
    ('Text_Police', 'POLICE', 'BodyBlack', 1.016, -0.07, 0.805, 1.32, 0.267,
     0.22, 0.84, 0.036),
    ('Text_Responder', 'RESPONDER', 'LetterWhite', 1.016, -0.08, 0.670,
     0.86, 0.077, 0.18, 0.94, 0.030),
    ('Text_Motto', 'TO PROTECT & SERVE', 'LetterWhite', 1.002, 1.62, 1.095,
     0.56, 0.040, 0.0, 1.0, 0.020),
    ('Text_911', '911', 'LetterWhite', 1.006, 2.56, 0.845, 0.21, 0.090, 0.18,
     0.90, 0.030),
]


def build_car_parts():
    parts = []

    # --- единая оболочка: чёрный кузов + белый капот (верхние грани k=4
    #     между краем бампера и жабо) ---
    def body_mat(k, cy):
        if k == 4 and -2.85 < cy < -1.00:
            return 'BodyWhite'
        return 'BodyBlack'

    add_loft(parts, 'Body', 'BodyBlack', BODY_STATIONS, bevel=0.016,
             face_mat_fn=body_mat, skip_top=(6,))

    # --- открытый кузов: пол, внутренние стенки, накладки бортов ---
    BED_FLOOR_Z = 1.00
    BED_TOP_Z = 1.245
    BED_X = 0.86
    BED_Y0, BED_Y1 = 1.28, 2.72
    add_flat_quad(parts, 'BedFloor', 'WheelWell', [
        (-BED_X, BED_Y0, BED_FLOOR_Z), (BED_X, BED_Y0, BED_FLOOR_Z),
        (BED_X, BED_Y1, BED_FLOOR_Z), (-BED_X, BED_Y1, BED_FLOOR_Z),
    ], (0.0, 0.0, 1.0))
    add_flat_quad(parts, 'BedWallFront', 'WheelWell', [
        (-BED_X, BED_Y0, BED_FLOOR_Z), (BED_X, BED_Y0, BED_FLOOR_Z),
        (BED_X, BED_Y0, BED_TOP_Z), (-BED_X, BED_Y0, BED_TOP_Z),
    ], (0.0, 1.0, 0.0))
    add_flat_quad(parts, 'BedWallRear', 'WheelWell', [
        (-BED_X, BED_Y1, BED_FLOOR_Z), (BED_X, BED_Y1, BED_FLOOR_Z),
        (BED_X, BED_Y1, BED_TOP_Z), (-BED_X, BED_Y1, BED_TOP_Z),
    ], (0.0, -1.0, 0.0))
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_flat_quad(parts, 'BedWallSide_' + tag, 'WheelWell', [
            (side * BED_X, BED_Y0, BED_FLOOR_Z), (side * BED_X, BED_Y1, BED_FLOOR_Z),
            (side * BED_X, BED_Y1, BED_TOP_Z), (side * BED_X, BED_Y0, BED_TOP_Z),
        ], (-side, 0.0, 0.0))
        add_flat_quad(parts, 'BedRail_' + tag, 'BodyBlack', [
            (side * BED_X, 1.22, BED_TOP_Z), (side * 0.96, 1.22, BED_TOP_Z),
            (side * 0.96, 2.78, BED_TOP_Z), (side * BED_X, 2.78, BED_TOP_Z),
        ], (0.0, 0.0, 1.0))
    add_flat_quad(parts, 'BedRailFront', 'BodyBlack', [
        (-BED_X, 1.22, BED_TOP_Z), (BED_X, 1.22, BED_TOP_Z),
        (BED_X, BED_Y0, BED_TOP_Z), (-BED_X, BED_Y0, BED_TOP_Z),
    ], (0.0, 0.0, 1.0))
    add_flat_quad(parts, 'BedRailRear', 'BodyBlack', [
        (-BED_X, BED_Y1, BED_TOP_Z), (BED_X, BED_Y1, BED_TOP_Z),
        (BED_X, 2.78, BED_TOP_Z), (-BED_X, 2.78, BED_TOP_Z),
    ], (0.0, 0.0, 1.0))

    # --- стёкла ---
    add_glass_on_face(parts, 'Windshield', 'GlassWindshield',
                      WS_BL, WS_BR, WS_TL, WS_TR,
                      0.030, 0.970, 0.070, 0.930, (0.0, -0.58, 0.64))
    add_glass_on_face(parts, 'RearGlass', 'GlassRear',
                      RG_BL, RG_BR, RG_TL, RG_TR,
                      0.050, 0.950, 0.080, 0.900, (0.0, 0.68, 0.24))

    # боковые стёкла: контуры прибиты к фактической боковине
    # (стойки A и C повторяются наклоном кромок)
    for side, sname in ((1.0, 'L'), (-1.0, 'R')):
        for pname, quad in (('Front', SIDE_GLASS_FRONT),
                            ('Mid', SIDE_GLASS_MID)):
            add_side_glass(parts, 'SideGlass_%s_%s' % (sname, pname),
                           'GlassSide', side, quad)

    # --- жабо ---
    add_box(parts, 'CowlVent', 'TrimDark', (0.0, -1.08, 1.346),
            (1.20, 0.07, 0.020), bevel=0.004)

    # --- перед: плоские накладки на торце кузова (y=-2.90) ---
    FACE_Y = -2.90

    def front_panel(name, mat, pts_xz, offset=0.006):
        pts = [(x, FACE_Y - offset, z) for (x, z) in pts_xz]
        add_flat_quad(parts, name, mat, pts, (0.0, -1.0, 0.0))

    # высокая решётка трапецией + две ламели + овал по центру
    GZ0, GZ1 = 0.70, 1.08
    GX0, GX1 = 0.56, 0.62

    def grille_x(z):
        return GX0 + (GX1 - GX0) * (z - GZ0) / (GZ1 - GZ0)

    front_panel('Grille', 'GrilleDark', [
        (-GX0, GZ0), (GX0, GZ0), (GX1, GZ1), (-GX1, GZ1),
    ])
    for i, (za, zb) in enumerate(((0.800, 0.856), (0.930, 0.986))):
        ha, hb = grille_x(za) - 0.02, grille_x(zb) - 0.02
        front_panel('GrilleBar_%d' % i, 'GrilleBar', [
            (-ha, za), (ha, za), (hb, zb), (-hb, zb),
        ], offset=0.008)
    add_box(parts, 'GrilleOval', 'ChromeTrim', (0.0, -2.914, 0.925),
            (0.18, 0.016, 0.075), bevel=0.022)
    # фары: кремовые трапеции между решёткой и углом
    HL_B, HL_T = 0.870, 1.060
    HL_X_IN_B, HL_X_IN_T = 0.64, 0.66
    HL_X_OUT_B, HL_X_OUT_T = 0.885, 0.845
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        front_panel('Headlight_' + tag, 'HeadlightCream', [
            (side * HL_X_IN_B, HL_B), (side * HL_X_OUT_B, HL_B),
            (side * HL_X_OUT_T, HL_T), (side * HL_X_IN_T, HL_T),
        ])
        add_glass_on_face(
            parts, 'CornerAmber_' + tag, 'Amber',
            (side * 0.96, -2.90, 0.84), (side * 0.98, -2.76, 0.96),
            (side * 0.90, -2.90, 1.12), (side * 0.93, -2.76, 1.20),
            0.10, 0.42, 0.26, 0.58, (side * 0.8, -0.5, 0.2), offset=0.007)

    # --- зад: вертикальные фонари, номер ---
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_box(parts, 'Taillight_' + tag, 'TailRed',
                (side * 0.84, 2.905, 0.990), (0.14, 0.04, 0.30), bevel=0.010)
    add_box(parts, 'PlateRecess', 'TrimDark', (0.0, 2.906, 0.80),
            (0.50, 0.02, 0.16), bevel=0.006)
    add_box(parts, 'Plate', 'BumperGray', (0.0, 2.917, 0.80),
            (0.40, 0.014, 0.11), bevel=0.004)

    # --- зеркала (большие, на ножке у A-стойки) ---
    mir_y, mir_z = -0.92, 1.30
    mir_x = flank_x(mir_z) + 0.085
    for side, sname in ((1.0, 'L'), (-1.0, 'R')):
        add_box(parts, 'Mirror_' + sname, 'BodyBlack',
                (side * mir_x, mir_y, mir_z), (0.17, 0.10, 0.14), bevel=0.016)
        add_box(parts, 'MirrorGlass_' + sname, 'MirrorGlass',
                (side * mir_x, mir_y + 0.0515, mir_z), (0.13, 0.008, 0.10),
                bevel=0.004)

    # --- бамперы, губы, противотуманки, пороги ---
    add_box(parts, 'FrontBumper', 'BodyBlack', (0.0, -2.86, 0.56),
            (1.96, 0.22, 0.30), bevel=0.038)
    add_box(parts, 'FrontSkid', 'TrimDark', (0.0, -2.88, 0.40),
            (1.50, 0.20, 0.10), bevel=0.012)
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_box(parts, 'FogLight_' + tag, 'HeadlightCream',
                (side * 0.72, -2.972, 0.56), (0.19, 0.014, 0.075),
                bevel=0.004)
    add_box(parts, 'RearBumper', 'BodyBlack', (0.0, 2.86, 0.54),
            (1.94, 0.20, 0.22), bevel=0.030)
    add_box(parts, 'RearLip', 'TrimDark', (0.0, 2.90, 0.42),
            (1.50, 0.14, 0.07), bevel=0.010)
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_box(parts, 'RunningBoard_' + tag, 'TrimDark',
                (side * 1.03, -0.30, 0.42), (0.14, 1.95, 0.06), bevel=0.012)

    # --- кенгурятник (grille guard) с LED-мигалкой на верхней перекладине ---
    PB_Y = -3.03
    PB = 'PushSteel'
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_box(parts, 'PushBarUpright_' + tag, PB,
                (side * 0.42, PB_Y, 0.78), (0.07, 0.07, 0.72), bevel=0.012)
        add_box(parts, 'PushBarWing_' + tag, PB,
                (side * 0.74, PB_Y, 0.66), (0.07, 0.07, 0.38), bevel=0.012)
        add_box(parts, 'PushBarMount_' + tag, PB,
                (side * 0.42, -3.000, 0.56), (0.07, 0.14, 0.07), bevel=0.010)
        add_box(parts, 'PushBarWingMount_' + tag, PB,
                (side * 0.74, -2.975, 0.58), (0.07, 0.15, 0.07), bevel=0.010)
    add_box(parts, 'PushBarCenter', PB, (0.0, PB_Y, 0.86),
            (0.065, 0.065, 0.52), bevel=0.012)
    add_box(parts, 'PushBarTop', PB, (0.0, PB_Y, 1.060),
            (1.54, 0.07, 0.07), bevel=0.012)
    add_box(parts, 'PushBarMid', PB, (0.0, PB_Y, 0.720),
            (0.92, 0.07, 0.07), bevel=0.012)
    led_cols = ['LightBlue', 'LightBlue', 'LightRed', 'LightRed']
    for k, m in enumerate(led_cols):
        add_box(parts, 'PushBarLED_%d' % k, m,
                (-0.15 + 0.10 * k, PB_Y - 0.038, 1.082),
                (0.082, 0.022, 0.048), bevel=0.004)

    # --- низкопрофильная мигалка на крыше ---
    add_police_lightbar(
        parts, 'Lightbar',
        ['LightRed', 'LightBlue', 'LightWhite', 'LightBlue', 'LightRed'],
        0.0, 0.06, 1.920, half_len=0.56, lens_h=0.055, half_d=0.095,
        base_h=0.028)

    # --- ливрея: белая полоса на обеих дверях (с обеих сторон) ---
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_body_panel_poly(parts, 'SideBand_' + tag, 'BodyWhite', side,
                            SIDE_BAND_YZ, offset=0.006)

    # --- арки: тёмный колодец + тёмная бровь ---
    well_rel = [(-0.470, -0.050), (-0.470, 0.150), (-0.430, 0.260),
                (-0.345, 0.380), (-0.185, 0.445), (0.185, 0.445),
                (0.345, 0.380), (0.430, 0.260), (0.470, 0.150),
                (0.470, -0.050)]
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_arch_flare(parts, 'ArchFront_' + tag, 'TrimDark', side,
                       AXLE_FRONT_Y, x_in=0.988, x_out=1.046)
        add_arch_flare(parts, 'ArchRear_' + tag, 'TrimDark', side,
                       AXLE_REAR_Y, x_in=0.988, x_out=1.046)
        for axle_y, atag in ((AXLE_FRONT_Y, 'F'), (AXLE_REAR_Y, 'R')):
            pts = [(axle_y + dy, WHEEL_Z + dz) for (dy, dz) in well_rel]
            add_body_panel_poly(parts, 'WheelWell_%s_%s' % (atag, tag),
                                'WheelWell', side, pts, offset=0.004)

    # --- колёса: крупные внедорожные шины + тёмные диски + ступица ---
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
        add_hex_prism_x(parts, 'Wheel_' + tag + '_Hub', 'HubDark',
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

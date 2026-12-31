# -*- coding: utf-8 -*-
"""
Low-poly Chevrolet Corvette C4 Police (белый полицейский купе) — v11.
направленный свет сверху-слева, холодные тени, резкая тень, оливковый фон
с еле заметной диагональной полосой.
Blender 4.x / 3.6 compatible (проверено на 5.3.1).

Стиль (что важно):
- Сцена РЕАЛЬНО освещена (НЕ unlit/emission): Sun сверху-слева-спереди
  (angle 2.5° — резкая тень) + холодная серо-голубая заливка World.
  Одна краска кузова даёт 3–5 плоских тонов на гранях.
- ФАСКИ 45° (bevel, 1 сегмент) на всех крупных рёбрах кузова, бамперов,
  арок, фар/зеркал — узкие светлые/тёмные полоски, дающие объём.
- Кузов и кабина — одна связная оболочка (лофт по 10 сечениям, tumblehome);
  никаких швов дверей, ручек, дворников, спиц.
- Только необходимые детали: бамперы-брусья со скошенными углами, тёмная
  щель решётки, мелкие фары, красные фонари, янтарные маркеры, зеркала
  одним блоком.
- Колёса — крупные 6-гранные призмы (плоский верх/низ) + плоские светлые
  6-гранные ступицы ~половины радиуса; угловатые накладки-арки в цвет кузова.
- Стёкла непрозрачные плоские: боковые #0B1120, заднее #16233E,
  лобовое серо-синее (отражение неба) #26354E.
- Фон: олива #5C8249, светлая диагональная полоса, низкоконтрастный
  силуэт города у нижнего края.
- Камера: ортография, 3/4 сверху, подъём 33°, нос смотрит вправо-вниз,
  кадр 3:2 (1200×800).

АНАЛИЗ ФОТО (белый полицейский Chevrolet Corvette C4, купе)
------------------------------------------------------------
Длина 4.50 м, ширина 1.80 м, высота 1.19 м, база 2.44 м (оси Y = -1.22 / +1.22);
очень низкий клиновидный кузов: длинный покатый капот, кабина сдвинута назад,
сильно наклонённое лобовое стекло, длинная крышка багажника-хэтчбек.
Палитра: белый кузов #EAE3D9, чёрная полоса на капоте и вдоль борта,
чёрные надписи POLICE (капот + обе двери), шины #14131A, светлые
серебристые диски, красные круглые фонари (4 шт.), янтарные повторители,
белая табличка CORVETTE спереди, мигалка синий–белый–красный.

Запуск: Blender → Scripting → New → вставить → Run Script.
Рендер: render_v11.png рядом со скриптом (1200×800, EEVEE, AgX).
"""

import math
import os

# ============================================================================
#  ЧАСТЬ 1. ГЕОМЕТРИЯ (чистый Python, без bpy — для проверки/превью)
# ============================================================================

# Палитра: имя -> (hex, roughness, metallic). Матовые, умеренно пастельные.
MATERIALS = {
    'BodyBlack':      ('#16181E', 0.86, 0.0),
    'BodyWhite':      ('#EAE3D9', 0.88, 0.0),
    'LetterWhite':    ('#F3F1EB', 0.80, 0.0),
    'LightBlue':      ('#2B57E8', 0.35, 0.0),
    'LightRed':       ('#D02B2B', 0.35, 0.0),
    'LightWhite':     ('#E9EEF4', 0.35, 0.0),
    'GlassSide':      ('#0B1120', 0.80, 0.0),
    'GlassRear':      ('#16233E', 0.80, 0.0),
    'GlassWindshield': ('#1D2C4A', 0.70, 0.0),
    'TireBlack':      ('#14131A', 0.90, 0.0),
    'HubPale':        ('#D9CBC4', 0.85, 0.0),
    'HubDark':        ('#8E8A8F', 0.85, 0.0),
    'TrimDark':       ('#1B1D22', 0.85, 0.0),
    'WheelWell':      ('#2C313A', 0.92, 0.0),
    'BumperGray':     ('#BEC2C6', 0.78, 0.0),
    'ChromeTrim':     ('#CFD3D8', 0.55, 0.0),
    'HeadlightCream': ('#CBD5DC', 0.65, 0.0),
    'TailRed':        ('#B3302A', 0.75, 0.0),
    'Amber':          ('#DE8A2E', 0.75, 0.0),
    'MirrorBlueGray': ('#66768A', 0.80, 0.0),
    'MirrorGlass':    ('#9FB2C6', 0.35, 0.0),
    # Corvette C4 Police: светлые серебристые диски, белый кузов
    'Gold':           ('#C9A227', 0.42, 0.35),
    'GoldDark':       ('#8C6A17', 0.55, 0.25),
    'BadgeNavy':      ('#243B5E', 0.55, 0.10),
    'FordBlue':       ('#1C4FA0', 0.40, 0.10),
    'RimBlack':       ('#1E2026', 0.80, 0.10),
    'PlateWhite':     ('#EDEDE6', 0.72, 0.0),
    'PlateInk':       ('#23262E', 0.80, 0.0),
    'RimSilver':      ('#C9CDD2', 0.45, 0.30),
    'RimDark':        ('#4E545E', 0.70, 0.10),
    'BodyCream':      ('#EFEADF', 0.84, 0.0),
}

GROUND_HEX = '#5C8249'
BAND_HEX = '#628651'
SKYLINE_DARK_HEX = '#577B4C'
SKYLINE_LIGHT_HEX = '#618453'
WINDOW_HEX = '#6C8F5C'

RENDER_W, RENDER_H = 1200, 800          # 3:2
RENDER_NAME = 'render_v11.png'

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
# Corvette C4: низкий клиновидный кузов (длина 4.50, ширина 1.80, высота 1.19).
# Поперечные сечения: (y, z_bottom, w_bottom, z_mid, w_mid, z_belt, w_belt, z_top, w_top)
BODY_STATIONS = [
    (-2.25, 0.34, 1.36, 0.44, 1.62, 0.54, 1.58, 0.60, 1.40),  # нос
    (-2.10, 0.26, 1.56, 0.42, 1.74, 0.56, 1.72, 0.66, 1.52),  # кромка бампера
    (-1.70, 0.24, 1.64, 0.42, 1.78, 0.60, 1.76, 0.74, 1.58),  # начало капота
    (-1.15, 0.22, 1.66, 0.44, 1.80, 0.66, 1.80, 0.805, 1.60), # передняя ось (верх крыла)
    (-0.55, 0.22, 1.66, 0.44, 1.80, 0.78, 1.80, 0.86, 1.58),  # база лобового
    ( 0.10, 0.22, 1.66, 0.44, 1.80, 0.78, 1.80, 1.17, 1.26),  # перед крыши
    ( 0.70, 0.22, 1.66, 0.44, 1.80, 0.78, 1.80, 1.17, 1.26),  # зад крыши
    ( 1.60, 0.22, 1.66, 0.44, 1.80, 0.78, 1.80, 0.90, 1.56),  # низ заднего стекла
    ( 2.06, 0.22, 1.64, 0.44, 1.78, 0.76, 1.78, 0.84, 1.54),  # кромка багажника
    ( 2.25, 0.30, 1.50, 0.44, 1.70, 0.66, 1.70, 0.78, 1.46),  # корма
]

WHEEL_R = 0.330                        # колёса D = 0.66 м (машина низкая)
WHEEL_Z = WHEEL_R * math.sin(math.radians(60.0))  # плоский низ ровно на Z=0
WHEEL_X = 0.790                        # наружная грань шины 0.930
TIRE_WIDTH = 0.280
HUB_R = 0.205                          # ~62% радиуса колеса
HUB_WIDTH = 0.020
HUB_X = 0.935                          # наружная грань диска 0.945
AXLE_FRONT_Y = -1.22
AXLE_REAR_Y = 1.22

# --- стекло: плоские накладки на гранях кузова (без «парения») ---
# Лобовое: грань крыши-к-капоту между сечениями -0.55 и 0.10.
WS_BL, WS_BR = (-0.77, -0.55, 0.86), (0.77, -0.55, 0.86)
WS_TL, WS_TR = (-0.60, 0.10, 1.17), (0.60, 0.10, 1.17)
# Заднее (хэтчбек): грань между сечениями 1.60 (низ) и 0.70 (верх).
RG_BL, RG_BR = (-0.75, 1.60, 0.90), (0.75, 1.60, 0.90)
RG_TL, RG_TR = (-0.60, 0.70, 1.17), (0.60, 0.70, 1.17)
# Боковина кабины (между сечениями -0.55 и 1.60) — одна плоскость:
# x(z) = 0.90 - 0.27 * (z - 0.78) / 0.39, нормаль (0.822, 0, 0.569).
SIDE_GLASS_FRONT = [(-0.44, 0.800), (0.56, 0.800), (0.56, 1.150), (0.085, 1.150)]
SIDE_GLASS_REAR = [(0.60, 0.800), (0.94, 0.800), (0.76, 1.150), (0.60, 1.150)]

# Кромка капота: верхняя линия лофта (y, z_top, полуширина) от бампера до базы лобового
HOOD_LINE = [(-2.10, 0.66, 0.76), (-1.70, 0.74, 0.79), (-1.15, 0.805, 0.80),
             (-0.55, 0.86, 0.79)]


def hood_top(y):
    """(z_top, полуширина) верхней поверхности капота в точке y."""
    pts = HOOD_LINE
    if y <= pts[0][0]:
        return pts[0][1], pts[0][2]
    for a, b in zip(pts, pts[1:]):
        if y <= b[0]:
            t = (y - a[0]) / (b[0] - a[0])
            return (a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)
    return pts[-1][1], pts[-1][2]


def body_side_x(z):
    """X боковины кузова (левая половина) на высоте z: низ 0.83→0.90 к z=0.44,
    дальше вертикально 0.90 до пояса 0.78."""
    if z <= 0.44:
        t = max(0.0, min(1.0, (z - 0.22) / (0.44 - 0.22)))
        return 0.83 + 0.07 * t
    return 0.90


def flank_x(z):
    """X наклонной боковины кабины (tumblehome) для боковых стёкол."""
    return 0.90 - 0.27 * (z - 0.78) / 0.39


def _station_profile_x(st, z):
    """X (полуширина) поверхности лофта в сечении st на высоте z."""
    _, zb, wb, zm, wm, zbl, wbl, zt, wt = st
    pts = [(zb, wb * 0.5), (zm, wm * 0.5), (zbl, wbl * 0.5), (zt, wt * 0.5)]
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
        return _station_profile_x(st[0], z)
    if y >= st[-1][0]:
        return _station_profile_x(st[-1], z)
    for a, b in zip(st, st[1:]):
        if a[0] <= y <= b[0]:
            t = (y - a[0]) / (b[0] - a[0])
            sa = (a[0],) + tuple(
                a[k] + (b[k] - a[k]) * t for k in range(1, 9))
            return _station_profile_x(sa, z)
    return _station_profile_x(st[-1], z)


def add_flank_strip(parts, name, mat, side, y0, y1, z0, z1,
                    offset=0.006, step=0.10):
    """Накладка-полоса на боковине кузова, повторяющая поверхность лофта."""
    n = max(1, int(math.ceil((y1 - y0) / step)))
    verts = []
    faces = []
    for i in range(n + 1):
        y = y0 + (y1 - y0) * i / float(n)
        for z in (z0, z1):
            verts.append((side * (surface_x(y, z) + offset), y, z))
    for i in range(n):
        a = 2 * i
        faces.append((a, a + 1, a + 3, a + 2))
    nx = 0.0
    for f in faces:
        p0, p1, p2 = verts[f[0]], verts[f[1]], verts[f[2]]
        e1 = (p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2])
        e2 = (p2[0] - p0[0], p2[1] - p0[1], p2[2] - p0[2])
        nx += e1[1] * e2[2] - e1[2] * e2[1]
    if nx * side < 0.0:
        faces = [tuple(reversed(f)) for f in faces]
    _add_part(parts, name, mat, verts, faces, closed=False)


def add_hood_strip(parts, name, mat, y0, y1, x_half_inset=0.03,
                   offset=0.007, step=0.08):
    """Накладка на капоте (чёрная полоса): повторяет верхнюю линию лофта."""
    n = max(1, int(math.ceil((y1 - y0) / step)))
    verts = []
    faces = []
    for i in range(n + 1):
        y = y0 + (y1 - y0) * i / float(n)
        z, hw = hood_top(y)
        xh = max(0.05, hw - x_half_inset)
        verts.append((-xh, y, z + offset))
        verts.append((xh, y, z + offset))
    for i in range(n):
        a = 2 * i
        faces.append((a, a + 2, a + 3, a + 1))
    # нормаль наружу — вверх (+Z)
    nz = 0.0
    for f in faces:
        p0, p1, p2 = verts[f[0]], verts[f[1]], verts[f[2]]
        e1 = (p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2])
        e2 = (p2[0] - p0[0], p2[1] - p0[1], p2[2] - p0[2])
        nz += e1[0] * e2[1] - e1[1] * e2[0]
    if nz < 0.0:
        faces = [tuple(reversed(f)) for f in faces]
    _add_part(parts, name, mat, verts, faces, closed=False)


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
    face_mat_fn(centroid_y) -> имя материала для каждой грани (если задан)."""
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
            # Кабина (сечения -0.98 -> -0.28): боковая грань «пояс->крыша»
            # иначе скручена винтом. Режем её по диагонали «пояс спереди —
            # крыша сзади»: нижний треугольник ложится ровно в плоскость
            # боковины кабины (одна плоскость со стёклами), верхний —
            # узкая A-стойка вдоль края лобового.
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


BODY_SIDE_KNEE_Z = 0.44      # перегиб боковины: наклон снизу -> вертикаль выше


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


def add_police_lightbar(parts, name, cols, cx, cy, z0):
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
    mod_w = ((x1 - x0) - rib_w * (n - 1)) / float(n)
    rib_prof = [
        (y_lo + 0.016, z_lo), (y_hi - 0.016, z_lo),
        (y_hi - 0.016, z_lo + 0.078), (y_hi - 0.034, z_lo + 0.094),
        (y_lo + 0.034, z_lo + 0.094), (y_lo + 0.016, z_lo + 0.078),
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


def add_arch_flare(parts, name, mat, side, axle_y, x_in=0.880, x_out=0.945):
    """Угловатая накладка-«бровь» колёсной арки (Corvette C4, низкая):
    дуга над верхом колеса (плоская наружная грань на x_out, концы z=0.41)."""
    outer = [(-0.420, 0.410), (-0.365, 0.545), (-0.230, 0.640),
             (0.230, 0.640), (0.365, 0.545), (0.420, 0.410)]
    inner = [(-0.350, 0.410), (-0.295, 0.520), (-0.180, 0.590),
             (0.180, 0.590), (0.295, 0.520), (0.350, 0.410)]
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


def build_car_parts():
    parts = []

    # --- единая оболочка кузов + кабина (Corvette C4): белый кузов ---
    add_loft(parts, 'Body', 'BodyWhite', BODY_STATIONS, bevel=0.014)

    # --- стёкла: плоские накладки ровно на гранях, с рамкой кузова вокруг ---
    add_glass_on_face(parts, 'Windshield', 'GlassWindshield',
                      WS_BL, WS_BR, WS_TL, WS_TR,
                      0.035, 0.965, 0.070, 0.945, (0.0, -0.48, 0.88))
    # дворники: две тонкие тёмные полоски у основания лобового
    add_glass_on_face(parts, 'Wiper_L', 'TrimDark',
                      WS_BL, WS_BR, WS_TL, WS_TR,
                      0.10, 0.48, 0.038, 0.072, (0.0, -0.48, 0.88), offset=0.014)
    add_glass_on_face(parts, 'Wiper_R', 'TrimDark',
                      WS_BL, WS_BR, WS_TL, WS_TR,
                      0.52, 0.90, 0.038, 0.072, (0.0, -0.48, 0.88), offset=0.014)
    add_glass_on_face(parts, 'RearGlass', 'GlassRear',
                      RG_BL, RG_BR, RG_TL, RG_TR,
                      0.075, 0.925, 0.065, 0.925, (0.0, 0.32, 0.95))

    # --- боковые стёкла: дверное и заднее четверть-стекло (стойка B) ---
    for side, sname in ((1.0, 'L'), (-1.0, 'R')):
        hint = (side * 0.822, 0.0, 0.569)
        for pname, quad in (('Front', SIDE_GLASS_FRONT), ('Rear', SIDE_GLASS_REAR)):
            pts = []
            for (y, z) in quad:
                pts.append((side * (flank_x(z) + 0.0065), y, z + 0.0018))
            add_flat_quad(parts, 'SideGlass_%s_%s' % (sname, pname), 'GlassSide',
                          pts, hint)

    # --- тёмное жабо (накладка) под лобовым на капоте ---
    add_box(parts, 'CowlVent', 'TrimDark', (0.0, -0.585, 0.866),
            (1.06, 0.045, 0.014), bevel=0.004)

    # --- капот: широкая чёрная полоса у носа (надпись POLICE — меш-шрифт) ---
    add_hood_strip(parts, 'HoodStripe', 'TrimDark', -1.94, -1.42,
                   x_half_inset=0.025, offset=0.007)

    # --- борт: чёрная полоса вдоль низа двери (между арками) ---
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_flank_strip(parts, 'SideStripe_' + tag, 'TrimDark', side,
                        -0.80, 0.80, 0.458, 0.548, offset=0.006, step=0.08)

    # --- перед (Corvette C4): клиновидный нос-октагон, прямоугольные фары
    #     с янтарными уголками, тёмный молдинг и табличка CORVETTE ---
    FACE_Y = -2.25

    def front_panel(name, mat, pts_xz, offset=0.006):
        pts = [(x, FACE_Y - offset, z) for (x, z) in pts_xz]
        add_flat_quad(parts, name, mat, pts, (0.0, -1.0, 0.0))

    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        front_panel('Headlight_' + tag, 'HeadlightCream', [
            (side * 0.285, 0.415), (side * 0.585, 0.415),
            (side * 0.585, 0.487), (side * 0.285, 0.487),
        ])
        front_panel('CornerAmber_' + tag, 'Amber', [
            (side * 0.605, 0.408), (side * 0.745, 0.408),
            (side * 0.745, 0.494), (side * 0.605, 0.494),
        ], offset=0.008)
    front_panel('LowerIntake', 'TrimDark', [
        (-0.45, 0.355), (0.45, 0.355), (0.45, 0.405), (-0.45, 0.405),
    ])
    front_panel('BumperMolding', 'TrimDark', [
        (-0.78, 0.512), (0.78, 0.512), (0.78, 0.540), (-0.78, 0.540),
    ], offset=0.005)
    add_box(parts, 'FrontLip', 'TrimDark', (0.0, -2.19, 0.318),
            (1.56, 0.14, 0.050), bevel=0.010)
    add_box(parts, 'PlateFrame', 'TrimDark', (0.0, -2.258, 0.445),
            (0.400, 0.016, 0.140), bevel=0.006)
    add_box(parts, 'Plate', 'PlateWhite', (0.0, -2.266, 0.445),
            (0.360, 0.012, 0.105), bevel=0.004)

    # --- эмблема POLICE (золотой щит, тёмно-синее поле, золотой круг,
    #     тёмно-синяя пятиконечная звезда) на передних крыльях ---
    def _scale2(pts, cy, cz, s):
        return [(cy + (pt[0] - cy) * s, cz + (pt[1] - cz) * s) for pt in pts]

    bcy, bcz = -0.62, 0.665
    shield = [(bcy - 0.085, bcz + 0.115), (bcy + 0.085, bcz + 0.115),
              (bcy + 0.085, bcz + 0.012), (bcy + 0.065, bcz - 0.055),
              (bcy + 0.033, bcz - 0.100), (bcy + 0.000, bcz - 0.130),
              (bcy - 0.033, bcz - 0.100), (bcy - 0.065, bcz - 0.055),
              (bcy - 0.085, bcz + 0.012)]
    disk = [(bcy + 0.042 * math.cos(2.0 * math.pi * k / 12),
             bcz - 0.016 + 0.042 * math.sin(2.0 * math.pi * k / 12))
            for k in range(12)]
    star = []
    for k in range(10):
        ang = math.pi / 2.0 + k * math.pi / 5.0
        rad = 0.032 if k % 2 == 0 else 0.013
        star.append((bcy + rad * math.cos(ang),
                     bcz - 0.016 + rad * math.sin(ang)))
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_flat_yz_poly(parts, 'BadgeRim_' + tag, 'Gold', side, shield,
                         body_side_x, offset=0.009)
        add_flat_yz_poly(parts, 'BadgeField_' + tag, 'BadgeNavy', side,
                         _scale2(shield, bcy, bcz, 0.78),
                         body_side_x, offset=0.012)
        add_flat_yz_poly(parts, 'BadgeDisk_' + tag, 'Gold', side, disk,
                         body_side_x, offset=0.015)
        add_flat_yz_poly(parts, 'BadgeStar_' + tag, 'BadgeNavy', side, star,
                         body_side_x, offset=0.018)
        # утопленная ручка двери за надписью POLICE
        add_box(parts, 'DoorHandle_' + tag, 'TrimDark',
                (side * 0.905, 0.85, 0.745), (0.022, 0.120, 0.024),
                bevel=0.006)

    # --- зеркала в цвет кузова у основания стойки A ---
    mir_y, mir_z = -0.505, 0.855
    mir_x = flank_x(mir_z) + 0.058
    for side, sname in ((1.0, 'L'), (-1.0, 'R')):
        add_box(parts, 'Mirror_' + sname, 'BodyWhite',
                (side * mir_x, mir_y, mir_z), (0.100, 0.072, 0.064), bevel=0.012)
        add_box(parts, 'MirrorGlass_' + sname, 'MirrorGlass',
                (side * mir_x, mir_y + 0.037, mir_z), (0.078, 0.008, 0.044),
                bevel=0.004)

    # --- корма: 4 круглых красных фонаря (по два на борт), тёмный молдинг,
    #     белая табличка-номер и тёмный задний фартук ---
    def rear_circle(cz, cx, r, n=10):
        return [(cx + r * math.cos(2.0 * math.pi * k / n),
                 cz + r * math.sin(2.0 * math.pi * k / n)) for k in range(n)]

    def rear_panel(name, mat, pts_xz, offset=0.006):
        pts = [(x, 2.25 + offset, z) for (x, z) in pts_xz]
        add_flat_quad(parts, name, mat, pts, (0.0, 1.0, 0.0))

    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        for k, cx in enumerate((0.37, 0.63)):
            rear_panel('TailBezel_%s%d' % (tag, k), 'TrimDark',
                       rear_circle(0.615, side * cx, 0.072), offset=0.006)
            rear_panel('Taillight_%s%d' % (tag, k), 'TailRed',
                       rear_circle(0.615, side * cx, 0.056), offset=0.009)
    rear_panel('RearMolding', 'TrimDark', [
        (-0.78, 0.487), (0.78, 0.487), (0.78, 0.513), (-0.78, 0.513),
    ], offset=0.005)
    add_box(parts, 'RearPlateFrame', 'TrimDark', (0.0, 2.258, 0.437),
            (0.400, 0.016, 0.140), bevel=0.006)
    add_box(parts, 'RearPlate', 'PlateWhite', (0.0, 2.266, 0.437),
            (0.360, 0.012, 0.105), bevel=0.004)
    add_box(parts, 'RearValance', 'TrimDark', (0.0, 2.17, 0.315),
            (1.50, 0.10, 0.050), bevel=0.010)
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_box(parts, 'Exhaust_' + tag, 'ChromeTrim',
                (side * 0.42, 2.205, 0.285), (0.100, 0.110, 0.055),
                bevel=0.010)

    # --- мигалка на крыше: один цельный меш — тёмный плинтус, 3 цветные
    #     линзы со скосами (синий–белый–красный, как на фото) ---
    add_police_lightbar(
        parts, 'Lightbar',
        ['LightBlue', 'LightWhite', 'LightRed'],
        0.0, 0.40, 1.168)

    # --- арки: тёмный колодец по форме боковины + белая «бровь» сверху ---
    well_rel = [(-0.360, -0.090), (-0.360, 0.130), (-0.300, 0.235),
                (-0.170, 0.300), (0.170, 0.300), (0.300, 0.235),
                (0.360, 0.130), (0.360, -0.090)]
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_arch_flare(parts, 'ArchFront_' + tag, 'BodyWhite', side,
                       AXLE_FRONT_Y)
        add_arch_flare(parts, 'ArchRear_' + tag, 'BodyWhite', side,
                       AXLE_REAR_Y)
        for axle_y, atag in ((AXLE_FRONT_Y, 'F'), (AXLE_REAR_Y, 'R')):
            pts = [(axle_y + dy, WHEEL_Z + dz) for (dy, dz) in well_rel]
            add_body_panel_poly(parts, 'WheelWell_%s_%s' % (atag, tag),
                                'WheelWell', side, pts, offset=0.004)

    # --- колёса: 6-гранные призмы; светлый серебристый диск (без спиц) +
    #     тёмное кольцо + хром-колпак; низ шин на Z=0 ---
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
                        side * HUB_X, y, WHEEL_Z, 0.205, 0.020)
        add_hex_prism_x(parts, 'Wheel_' + tag + '_RimRing', 'RimDark',
                        side * (HUB_X + 0.006), y, WHEEL_Z, 0.128, 0.020)
        add_hex_prism_x(parts, 'Wheel_' + tag + '_Cap', 'ChromeTrim',
                        side * (HUB_X + 0.011), y, WHEEL_Z, 0.072, 0.020)

    return parts

PARTS = build_car_parts()

# Надписи ливреи Corvette C4 Police (чёрные крупные буквы на белом кузове):
# (имя, текст, материал, x-плоскость, y-центр, z-низ, ширина, высота, наклон,
#  межбуквенный интервал, жирность). Одна крупная надпись POLICE на обе двери.
LIVERY_TEXT = [
    ('Text_Police_Door', 'POLICE', 'TrimDark', 0.912, 0.20, 0.585, 1.16, 0.160,
     0.14, 0.92, 0.034),
]

# Надпись POLICE на капоте (плоский меш-шрифт на верхней грани капота):
# (имя, текст, материал, x-центр, y-центр, z-поверхности, ширина, высота,
#  наклон капота dz/dy, жирность).
HOOD_TEXT = ('Text_Police_Hood', 'POLICE', 'TrimDark', 0.0, -0.99, 0.820,
             0.80, 0.125, 0.095, 0.034)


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
    ht = HOOD_TEXT
    objs.append(_make_hood_text_mesh(
        ht[0], ht[1], ht[2], materials, ht[3], ht[4], ht[5], ht[6], ht[7],
        slope=ht[8], fatten=ht[9], space=1.0, parent=parent))
    return objs


def _make_hood_text_mesh(name, text, mat_key, materials, x_center, y_center,
                         z_surface, target_w, target_h, slope=0.095,
                         fatten=0.030, space=1.0, parent=None, offset=0.006):
    """Надпись на капоте (лицом вверх): строка читается слева направо
    (+X), верх букв — к лобовому стеклу (+Y) по уклону капота dz/dy=slope."""
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body = text
    cu.size = 1.0
    cu.shear = 0.10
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

    c = 1.0 / math.sqrt(1.0 + slope * slope)
    s = slope * c
    ex = (1.0, 0.0, 0.0)            # строка вправо (+X)
    ey = (0.0, c, s)                # верх букв — вверх по капоту
    ez = (0.0, -s, c)               # нормаль наружу (вверх-вперёд)
    origin = (x_center, y_center - s * offset, z_surface + c * offset)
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


def _add_plate_text(materials, parent=None):
    objs = []
    objs.append(_make_front_text_mesh(
        'PlateText', 'CORVETTE', 'PlateInk', materials,
        -2.276, 0.0, 0.447, 0.290, 0.048, space=1.04, fatten=0.026,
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

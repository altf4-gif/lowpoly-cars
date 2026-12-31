# -*- coding: utf-8 -*-
"""
Low-poly вертолёт Polícia Federal (Eurocopter AS350, тёмно-синий) — v13.
направленный свет сверху-слева, холодные тени, резкая тень, оливковый фон
с еле заметной диагональной полосой и силуэтом города.
Blender 4.x / 3.6 compatible (проверено на 5.3.1).

Стиль (что важно):
- Сцена РЕАЛЬНО освещена (НЕ unlit/emission): Sun сверху-слева-спереди
  (angle 2.5° — резкая тень) + холодная серо-голубая заливка World.
  Одна краска кузова даёт 3–5 плоских тонов на гранях.
- ФАСКИ 45° (bevel, 1 сегмент) на всех крупных рёбрах кузова, бамперов,
  арок, фар/зеркал — узкие светлые/тёмные полоски, дающие объём.
- Кузов и кабина — одна связная оболочка (лофт по 9 сечениям, tumblehome);
  никаких швов дверей, ручек, молдингов, дворников, спиц.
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

АНАЛИЗ ФОТО (белый Hyundai Solaris, 4-дверный седан)
----------------------------------------------------
Длина 4.42 м, ширина 1.86 м, высота 1.47 м, база 2.60 м (оси Y = -1.34 / +1.26);
длинный капот, короткий багажник, кабина-трапеция с наклонным лобовым и
покатой крышей; колёса крупные (диаметр 0.70 м ≈ 0.48 высоты кузова).
Палитра: молочно-белый кузов #E7E1DA, шины #14131A, ступицы #D2C7C5,
бамперы светло-серые #C6CAD0, решётка/трим #1B1D22, фары #EFE8D6,
фонари #B3302A, маркеры #DE8A2E, зеркала сине-серые #6F7E8D.

Запуск: Blender → Scripting → New → вставить → Run Script.
Рендер: render_v9.png рядом со скриптом (1200×800, EEVEE, AgX).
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
    # Crown Victoria Police Interceptor: золотая ливрея, герб, синий овал Ford,
    # чёрные стальные диски, белый номер.
    'Gold':           ('#C9A227', 0.42, 0.35),
    'GoldDark':       ('#8C6A17', 0.55, 0.25),
    'BadgeNavy':      ('#243B5E', 0.55, 0.10),
    'FordBlue':       ('#1C4FA0', 0.40, 0.10),
    'RimBlack':       ('#1E2026', 0.80, 0.10),
    'PlateWhite':     ('#EDEDE6', 0.72, 0.0),
    'PlateInk':       ('#23262E', 0.80, 0.0),
    # Smart v11: тёмно-серые панели, белый каркас tridion, серый центр мигалки,
    # синяя полоса на номере, серебристые диски.
    'BodyAnthracite': ('#383B41', 0.55, 0.15),
    'Tridion':        ('#DDE0E2', 0.78, 0.05),
    'LightGrey':      ('#A7ADB5', 0.42, 0.0),
    'PlateBlue':      ('#2F55A4', 0.55, 0.0),
    'RimSilver':      ('#C9CCD1', 0.48, 0.25),
    'BumperSlat':     ('#4A4E55', 0.70, 0.10),
    # Вертолёт Polícia Federal v13
    'BodyNavy':       ('#141A26', 0.55, 0.20),
    'RotorDark':      ('#1B1F28', 0.60, 0.25),
    'GearDark':       ('#181B22', 0.65, 0.15),
    'GlassFront':     ('#21414B', 0.55, 0.0),
    'GlassHeli':      ('#173330', 0.60, 0.0),
    'BladeTip':       ('#E9B32C', 0.50, 0.0),
    'ExhaustGray':    ('#3A3D42', 0.55, 0.30),
    'FrameSteel':     ('#3B4350', 0.55, 0.25),
    'IntakeDark':     ('#0B0F16', 0.85, 0.0),
}

GROUND_HEX = '#5C8249'
BAND_HEX = '#628651'
SKYLINE_DARK_HEX = '#577B4C'
SKYLINE_LIGHT_HEX = '#618453'
WINDOW_HEX = '#6C8F5C'

RENDER_W, RENDER_H = 1200, 800          # 3:2
RENDER_NAME = 'render_v13.png'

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
BODY_STATIONS = [
    (-1.35, 0.34, 1.14, 0.46, 1.38, 0.62, 1.38, 0.80, 1.28),  # торец носа
    (-1.27, 0.24, 1.36, 0.48, 1.52, 0.68, 1.52, 0.84, 1.38),  # кромка бампера
    (-1.04, 0.23, 1.38, 0.50, 1.54, 0.80, 1.54, 0.895, 1.42),  # капот
    (-0.58, 0.23, 1.33, 0.52, 1.54, 0.90, 1.54, 1.00, 1.40),  # база лобового
    (-0.04, 0.23, 1.33, 0.52, 1.54, 0.90, 1.54, 1.50, 1.28),  # перед крыши
    ( 0.88, 0.23, 1.33, 0.52, 1.54, 0.90, 1.54, 1.51, 1.26),  # зад крыши
    ( 1.16, 0.23, 1.31, 0.52, 1.52, 0.90, 1.52, 0.98, 1.40),  # низ заднего стекла
    ( 1.29, 0.25, 1.24, 0.48, 1.46, 0.84, 1.46, 0.90, 1.34),  # кромка задка
    ( 1.35, 0.34, 1.06, 0.46, 1.30, 0.62, 1.28, 0.74, 1.16),  # торец кормы
]

WHEEL_R = 0.300                        # компактные колёса Smart (D = 0.60 м)
WHEEL_Z = WHEEL_R * math.sin(math.radians(60.0))  # плоский низ ровно на Z=0
WHEEL_X = 0.700                        # наружная грань шины 0.800
TIRE_WIDTH = 0.200
HUB_X = 0.790                          # диск чуть выступает из шины (0.800)
AXLE_FRONT_Y = -0.83                   # колёса сдвинуты к углам, как у Smart
AXLE_REAR_Y = 0.97                      # задний свес короткий

# --- стекло: точные плоские накладки на гранях кузова (без «парения») ---
# Лобовое: грань между сечениями -0.58 (низ) и -0.04 (верх).
WS_BL, WS_BR = (-0.70, -0.58, 1.00), (0.70, -0.58, 1.00)
WS_TL, WS_TR = (-0.64, -0.04, 1.50), (0.64, -0.04, 1.50)
# Заднее: грань между сечениями 1.16 (низ) и 0.88 (верх).
RG_BL, RG_BR = (-0.70, 1.16, 0.98), (0.70, 1.16, 0.98)
RG_TL, RG_TR = (-0.63, 0.88, 1.51), (0.63, 0.88, 1.51)
# Боковина кабины (между сечениями -0.04 и 0.88) — одна плоскость:
# x(z) = 0.77 - 0.13 * (z - 0.90) / 0.60.
SIDE_GLASS_FRONT = [(-0.50, 0.940), (0.06, 0.940), (0.06, 1.450), (-0.02, 1.450)]
SIDE_GLASS_REAR = [(0.13, 0.940), (0.86, 0.940), (0.70, 1.450), (0.13, 1.450)]


def body_side_x(z):
    """X боковины кузова (левая половина) на высоте z: низ 0.66→0.77 к z=0.52,
    дальше вертикально 0.77 до пояса."""
    if z <= 0.52:
        t = max(0.0, min(1.0, (z - 0.23) / (0.52 - 0.23)))
        return 0.66 + 0.11 * t
    return 0.77


def flank_x(z):
    """X наклонной боковины кабины (tumblehome) для боковых стёкол."""
    return 0.77 - 0.13 * (z - 0.90) / 0.60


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
    # Все наклонные полосы (борта) режутся на треугольники по единой диагонали:
    # правый борт — «низ спереди -> верх сзади» (k=1,2,3), левый — зеркально
    # (k=5,6,7). Горизонтальные полосы (дно k=0, верх k=4) планарны и остаются
    # четверками. Скрученных «случайных» ромбов на носу и кабине больше нет.
    for i in range(len(rings) - 1):
        a = rings[i]
        b = rings[i + 1]
        for k in range(n):
            k2 = (k + 1) % n
            if k in (1, 2, 3):
                faces.append((a[k], a[k2], b[k2]))
                face_ik.append((i, k))
                faces.append((a[k], b[k2], b[k]))
                face_ik.append((i, k))
            elif k in (5, 6, 7):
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


# ============================================================================
#  ГЕОМЕТРИЯ ВЕРТОЛЁТА (Eurocopter AS350, Polícia Federal)
# ============================================================================

# Фюзеляж-лофт по 8-точечным сечениям: (y, zb, wb, zm, wm, zl, wl, zt, wt).
# Нос = -Y, хвост = +Y; верхние точки сечений 1..3 копланарны (лобовое стекло).
HELI_STATIONS = [
    (-4.62, 1.14, 0.20, 1.25, 0.44, 1.38, 0.40, 1.44, 0.18),   # 0 носок (скруглённый)
    (-4.55, 1.05, 0.44, 1.20, 0.72, 1.43, 0.68, 1.50, 0.34),   # 1 носок-2
    (-4.46, 0.99, 0.62, 1.17, 0.90, 1.46, 0.88, 1.53, 0.46),   # 2 нос
    (-4.35, 0.95, 0.74, 1.14, 1.04, 1.48, 1.00, 1.54, 0.62),   # 3 низ лобового (плоскость, 43°)
    (-4.07, 0.9138, 0.8586, 1.1268, 1.2245, 1.5854, 1.1845, 1.8035, 0.7386), # 4 лобовое (плоскость)
    (-3.78, 0.8762, 0.9814, 1.1132, 1.4155, 1.6946, 1.3755, 2.0765, 0.8614), # 5 лобовое (плоскость)
    (-3.50, 0.84, 1.10, 1.10, 1.60, 1.80, 1.56, 2.34, 0.98),   # 6 верх лобового / перед крыши
    (-1.75, 0.84, 1.12, 1.10, 1.60, 1.80, 1.56, 2.33, 0.98),   # 7 кабина середина
    (-0.70, 0.88, 1.06, 1.10, 1.60, 1.80, 1.56, 2.37, 0.90),   # 8 кабина зад
    ( 0.25, 1.00, 0.86, 1.20, 1.26, 1.88, 1.14, 2.56, 0.70),   # 9 капот двигателя
    ( 1.10, 1.28, 0.44, 1.40, 0.60, 1.70, 0.56, 1.94, 0.40),   # 10 начало балки
    ( 2.90, 1.40, 0.34, 1.50, 0.48, 1.72, 0.44, 1.88, 0.30),   # 11 балка
    ( 4.70, 1.52, 0.26, 1.60, 0.38, 1.76, 0.34, 1.86, 0.22),   # 12 балка
    ( 5.15, 1.58, 0.18, 1.64, 0.28, 1.76, 0.24, 1.82, 0.14),   # 13 торец балки
]


def _station_idx(y_target):
    """Индекс станции по координате Y (для привязки стёкол к сечениям)."""
    for idx, st in enumerate(HELI_STATIONS):
        if abs(st[0] - y_target) < 1e-6:
            return idx
    raise ValueError('нет станции y=%s' % y_target)


ST_WS_BASE = _station_idx(-4.35)    # низ лобового стекла
ST_WS_TOP = _station_idx(-3.50)     # верх лобового / перед кабины
ST_CAB_MID = _station_idx(-1.75)    # середина кабины
ST_CAB_REAR = _station_idx(-0.70)   # зад кабины

MAST_Y = -1.85                 # ось несущего винта
SKID_X = 0.72                  # колея полозьев
TAIL_ROTOR = (0.21, 5.22, 2.18)   # втулка рулевого винта (на видимой стороне +X)


def add_obox(parts, name, mat, center, u, v, w, hu, hv, hw, bevel=0.0):
    """Ориентированный параллелепипед: центр, три орто-оси, полуразмеры."""
    cx, cy, cz = center
    verts = []
    for su in (-1.0, 1.0):
        for sv in (-1.0, 1.0):
            for sw in (-1.0, 1.0):
                verts.append((
                    cx + su * hu * u[0] + sv * hv * v[0] + sw * hw * w[0],
                    cy + su * hu * u[1] + sv * hv * v[1] + sw * hw * w[1],
                    cz + su * hu * u[2] + sv * hv * v[2] + sw * hw * w[2],
                ))
    faces = [
        (0, 1, 3, 2), (4, 6, 7, 5),
        (0, 4, 5, 1), (2, 3, 7, 6),
        (0, 2, 6, 4), (1, 5, 7, 3),
    ]
    _add_part(parts, name, mat, verts, faces, closed=True, bevel=bevel)


def add_beam(parts, name, mat, p0, p1, w, t=None, bevel=0.0):
    """Балка-брус от p0 до p1: w — ширина, t — толщина (по умолчанию = w)."""
    d = (p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2])
    L = math.sqrt(d[0] * d[0] + d[1] * d[1] + d[2] * d[2]) or 1.0
    u = (d[0] / L, d[1] / L, d[2] / L)
    ref = (0.0, 0.0, 1.0) if abs(u[2]) < 0.9 else (0.0, 1.0, 0.0)
    vx = u[1] * ref[2] - u[2] * ref[1]
    vy = u[2] * ref[0] - u[0] * ref[2]
    vz = u[0] * ref[1] - u[1] * ref[0]
    vl = math.sqrt(vx * vx + vy * vy + vz * vz) or 1.0
    v = (vx / vl, vy / vl, vz / vl)
    wv = (u[1] * v[2] - u[2] * v[1],
          u[2] * v[0] - u[0] * v[2],
          u[0] * v[1] - u[1] * v[0])
    if t is None:
        t = w
    add_obox(parts, name, mat,
             ((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0),
             u, v, wv, L / 2.0, w / 2.0, t / 2.0, bevel=bevel)


def add_hex_prism_z(parts, name, mat, cx, cy, z0, z1, radius):
    """Шестигранная призма, ось Z."""
    verts = []
    for z in (z0, z1):
        for k in range(6):
            a = math.radians(60.0 * k)
            verts.append((cx + radius * math.cos(a), cy + radius * math.sin(a), z))
    faces = [
        tuple(range(5, -1, -1)),
        tuple(range(6, 12)),
    ]
    for k in range(6):
        j = (k + 1) % 6
        faces.append((k, j, 6 + j, 6 + k))
    _add_part(parts, name, mat, verts, faces, closed=True)


def add_profile_x(parts, name, mat, x_half, pts_yz, bevel=0.0):
    """Плоский профиль (y,z), выдавленный по X на ±x_half."""
    verts, faces, fm = [], [], []
    _extrude_x_profile(-x_half, x_half, pts_yz, mat, verts, faces, fm)
    _add_part(parts, name, mat, verts, faces, closed=True, bevel=bevel)


def _heli_side_glass(parts, sname, side, i0, i1, t_lo, t_hi, s0=0.10, s1=0.90):
    """Боковое окно на двух гранях лофта (k=2 и k=3) между станциями i0..i1."""
    y0, zb0, wb0, zm0, wm0, zl0, wl0, zt0, wt0 = HELI_STATIONS[i0]
    y1, zb1, wb1, zm1, wm1, zl1, wl1, zt1, wt1 = HELI_STATIONS[i1]
    hint = (side, 0.0, 0.25)
    # нижняя часть окна — грань «середина -> пояс» (k=2/6)
    bl = (side * wm0 / 2.0, y0, zm0)
    br = (side * wm1 / 2.0, y1, zm1)
    tl = (side * wl0 / 2.0, y0, zl0)
    tr = (side * wl1 / 2.0, y1, zl1)
    add_glass_on_face(parts, 'SideGlass_%s_%s_Low' % (sname, 'L' if side > 0 else 'R'),
                      'GlassHeli', bl, br, tl, tr,
                      s0, s1, t_lo, 1.0, hint, offset=0.008)
    # верхняя часть окна — грань «пояс -> крыша» (k=3/5)
    bl = (side * wl0 / 2.0, y0, zl0)
    br = (side * wl1 / 2.0, y1, zl1)
    tl = (side * wt0 / 2.0, y0, zt0)
    tr = (side * wt1 / 2.0, y1, zt1)
    add_glass_on_face(parts, 'SideGlass_%s_%s_Up' % (sname, 'L' if side > 0 else 'R'),
                      'GlassHeli', bl, br, tl, tr,
                      s0, s1, 0.0, t_hi, hint, offset=0.008)


def _heli_cone_glass(parts, sname, side, i0, i1, t_lo, t_hi, s0=0.0, s1=1.0,
                     offset=0.012):
    """Стекло на боковине лобового конуса (грани k=2 снизу и k=3 сверху).
    Строится треугольниками по диагонали лофта («низ спереди -> верх сзади»)
    и смещается по нормали каждого треугольника: непланарная грань конуса
    не режет стекло накладкой кузова."""
    y0, zb0, wb0, zm0, wm0, zl0, wl0, zt0, wt0 = HELI_STATIONS[i0]
    y1, zb1, wb1, zm1, wm1, zl1, wl1, zt1, wt1 = HELI_STATIONS[i1]
    hint = (side, 0.0, 0.25)
    strips = [
        ((side * wm0 / 2.0, y0, zm0), (side * wm1 / 2.0, y1, zm1),
         (side * wl0 / 2.0, y0, zl0), (side * wl1 / 2.0, y1, zl1), t_lo, 1.0, 'Low'),
        ((side * wl0 / 2.0, y0, zl0), (side * wl1 / 2.0, y1, zl1),
         (side * wt0 / 2.0, y0, zt0), (side * wt1 / 2.0, y1, zt1), 0.0, t_hi, 'Up'),
    ]
    for bl, br, tl, tr, t0, t1, tag in strips:
        c = [_quad_pt(bl, br, tl, tr, s0, t0), _quad_pt(bl, br, tl, tr, s1, t0),
             _quad_pt(bl, br, tl, tr, s1, t1), _quad_pt(bl, br, tl, tr, s0, t1)]
        verts, faces = [], []
        for tri in ((0, 3, 2), (0, 2, 1)):
            a, b, cc = c[tri[0]], c[tri[1]], c[tri[2]]
            ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
            vx, vy, vz = cc[0] - a[0], cc[1] - a[1], cc[2] - a[2]
            nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
            nl = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
            nx, ny, nz = nx / nl, ny / nl, nz / nl
            if nx * hint[0] + ny * hint[1] + nz * hint[2] < 0.0:
                nx, ny, nz = -nx, -ny, -nz
            base = len(verts)
            for pt in (a, b, cc):
                verts.append((pt[0] + nx * offset, pt[1] + ny * offset,
                              pt[2] + nz * offset))
            faces.append((base, base + 1, base + 2))
        _add_part(parts, 'ConeGlass_%s_%s_%s' % (sname, tag, 'L' if side > 0 else 'R'),
                  'GlassHeli', verts, faces, closed=False)


def build_car_parts():
    parts = []

    # --- фюзеляж + хвостовая балка одной оболочкой ---
    add_loft(parts, 'Body', 'BodyNavy', HELI_STATIONS, bevel=0.018)

    # --- лобовое стекло: рама, две секции, центральная стойка, дворники ---
    y1, _, _, _, wm1, _, wl1, zt1, wt1 = HELI_STATIONS[ST_WS_BASE]
    y3, _, _, _, wm3, _, wl3, zt3, wt3 = HELI_STATIONS[ST_WS_TOP]
    ws_bl = (-wt1 / 2.0, y1, zt1)
    ws_br = (wt1 / 2.0, y1, zt1)
    ws_tl = (-wt3 / 2.0, y3, zt3)
    ws_tr = (wt3 / 2.0, y3, zt3)
    ws_hint = (0.0, -0.35, 0.94)
    _ax = (ws_br[0] - ws_bl[0], ws_br[1] - ws_bl[1], ws_br[2] - ws_bl[2])
    _bx = (ws_tl[0] - ws_bl[0], ws_tl[1] - ws_bl[1], ws_tl[2] - ws_bl[2])
    _nx = _ax[1] * _bx[2] - _ax[2] * _bx[1]
    _ny = _ax[2] * _bx[0] - _ax[0] * _bx[2]
    _nz = _ax[0] * _bx[1] - _ax[1] * _bx[0]
    _nl = math.sqrt(_nx * _nx + _ny * _ny + _nz * _nz) or 1.0
    _nx, _ny, _nz = _nx / _nl, _ny / _nl, _nz / _nl
    if _nx * ws_hint[0] + _ny * ws_hint[1] + _nz * ws_hint[2] < 0.0:
        _nx, _ny, _nz = -_nx, -_ny, -_nz

    def ws_p(s, t, lift):
        """Точка на плоскости лобового стекла: s — поперёк (0..1 слева
        направо), t — вдоль (0 низ .. 1 верх), lift — подъём по нормали."""
        q = _quad_pt(ws_bl, ws_br, ws_tl, ws_tr, s, t)
        return (q[0] + _nx * lift, q[1] + _ny * lift, q[2] + _nz * lift)

    def ws_quad(name, mat, s0, s1, t0, t1, lift):
        add_flat_quad(parts, name, mat,
                      [ws_p(s0, t0, lift), ws_p(s1, t0, lift),
                       ws_p(s1, t1, lift), ws_p(s0, t1, lift)], ws_hint)

    # стекло (две секции, между ними центральная стойка)
    ws_quad('Windshield_L', 'GlassFront', 0.105, 0.472, 0.085, 0.945, 0.008)
    ws_quad('Windshield_R', 'GlassFront', 0.528, 0.895, 0.085, 0.945, 0.008)
    # уплотнительная рама по периметру (сталь чуть светлее кузова)
    ws_quad('WS_Frame_Bottom', 'FrameSteel', 0.052, 0.948, 0.040, 0.085, 0.011)
    ws_quad('WS_Frame_Top', 'FrameSteel', 0.052, 0.948, 0.945, 0.992, 0.011)
    ws_quad('WS_Frame_Left', 'FrameSteel', 0.052, 0.105, 0.040, 0.992, 0.013)
    ws_quad('WS_Frame_Right', 'FrameSteel', 0.895, 0.948, 0.040, 0.992, 0.013)
    # центральная стойка между стёклами
    ws_quad('WS_CenterPost', 'FrameSteel', 0.472, 0.528, 0.085, 0.945, 0.016)
    # дворники (паркуются у центральной стойки, по одному на секцию)
    for side_w, tag_w in ((-1.0, 'L'), (1.0, 'R')):
        sv = 0.50 + side_w * 0.16      # ось дворника
        se = 0.50 + side_w * 0.040     # конец поводка у стойки
        add_beam(parts, 'WiperPivot_' + tag_w, 'TrimDark',
                 ws_p(sv, 0.118, 0.004), ws_p(sv, 0.118, 0.036), 0.034)
        add_beam(parts, 'WiperArm_' + tag_w, 'TrimDark',
                 ws_p(sv, 0.118, 0.030), ws_p(se, 0.118, 0.030), 0.020)
        add_beam(parts, 'WiperBlade_' + tag_w, 'TrimDark',
                 ws_p(se, 0.045, 0.030), ws_p(se, 0.330, 0.030), 0.026)

    # --- боковые окна кабины на обе стороны: панорамная «будка» AS350 —
    # боковины лобового конуса (заворот стекла), большие дверные и задние окна ---
    for side, sname in ((1.0, 'L'), (-1.0, 'R')):
        for j in range(ST_WS_BASE, ST_WS_TOP):
            _heli_cone_glass(parts, sname, side, j, j + 1, 0.34, 0.84,
                             0.24 if j == ST_WS_BASE else 0.0,
                             0.92 if j == ST_WS_TOP - 1 else 1.0)
        _heli_side_glass(parts, sname, side, ST_WS_TOP, ST_CAB_MID,
                         0.56, 0.94, 0.05, 0.95)
        _heli_side_glass(parts, sname, side, ST_CAB_MID, ST_CAB_REAR,
                         0.56, 0.92, 0.10, 0.90)

    # --- свет на носу: стальная оправа + плафон ---
    add_box(parts, 'NoseLightBezel', 'FrameSteel', (0.0, -4.625, 1.335),
            (0.20, 0.05, 0.13), bevel=0.006)
    add_box(parts, 'NoseLight', 'LetterWhite', (0.0, -4.655, 1.335),
            (0.15, 0.03, 0.09), bevel=0.004)

    # --- детали передней части крыши: обтекатель мачты, воздухозаборник,
    # ПВД (трубка Пито), штыревая антенна ---
    add_box(parts, 'MastFairing', 'BodyNavy', (0.0, MAST_Y, 2.385),
            (0.50, 0.74, 0.19), bevel=0.05)
    add_box(parts, 'AirIntake', 'BodyNavy', (0.0, -1.04, 2.44),
            (0.46, 0.42, 0.17), bevel=0.035)
    add_box(parts, 'AirIntake_Mouth', 'IntakeDark', (0.0, -1.238, 2.45),
            (0.34, 0.035, 0.10), bevel=0.010)
    add_beam(parts, 'Pitot_Post', 'FrameSteel',
             (-0.27, -2.90, 2.300), (-0.27, -2.90, 2.425), 0.036)
    add_beam(parts, 'Pitot_Probe', 'ChromeTrim',
             (-0.27, -2.885, 2.425), (-0.27, -3.19, 2.425), 0.028)
    add_box(parts, 'RoofAntenna', 'TrimDark', (0.30, -2.80, 2.350),
            (0.035, 0.17, 0.10), bevel=0.008)

    # --- выхлопные патрубки по бокам капота ---
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_box(parts, 'Exhaust_' + tag, 'ExhaustGray',
                (side * 0.50, 0.42, 2.14), (0.14, 0.46, 0.12), bevel=0.01)

    # --- несущий винт: мачта, втулка, 3 лопасти с жёлтыми концами ---
    add_hex_prism_z(parts, 'RotorCollar', 'GearDark', 0.0, MAST_Y, 2.28, 2.52, 0.14)
    add_hex_prism_z(parts, 'RotorMast', 'RotorDark', 0.0, MAST_Y, 2.50, 3.04, 0.085)
    add_hex_prism_z(parts, 'RotorHub', 'RotorDark', 0.0, MAST_Y, 3.02, 3.18, 0.24)
    add_hex_prism_z(parts, 'RotorCap', 'RotorDark', 0.0, MAST_Y, 3.18, 3.30, 0.13)
    rotor_z = 3.09
    for k, ang_deg in enumerate((18.0, 138.0, 258.0)):
        a = math.radians(ang_deg)
        d = (math.cos(a), math.sin(a), 0.0)
        cx, cy = 0.0, MAST_Y
        p0 = (cx + d[0] * 0.22, cy + d[1] * 0.22, rotor_z)
        p1 = (cx + d[0] * 4.62, cy + d[1] * 4.62, rotor_z)
        p2 = (cx + d[0] * 5.00, cy + d[1] * 5.00, rotor_z)
        add_beam(parts, 'RotorBlade_%d' % k, 'RotorDark', p0, p1,
                 0.26, 0.045, bevel=0.004)
        add_beam(parts, 'RotorTip_%d' % k, 'BladeTip', p1, p2,
                 0.26, 0.045, bevel=0.004)

    # --- киль, стабилизатор с законцовками, рулевой винт ---
    fin = [(4.55, 1.44), (4.95, 1.95), (5.15, 2.66),
           (5.48, 2.62), (5.35, 2.02), (5.18, 1.44)]
    add_profile_x(parts, 'TailFin', 'BodyNavy', 0.055, fin, bevel=0.010)
    add_box(parts, 'Stabilizer', 'BodyNavy', (0.0, 3.95, 1.69),
            (1.30, 0.26, 0.055), bevel=0.010)
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_box(parts, 'StabEnd_' + tag, 'BodyNavy',
                (side * 0.65, 3.95, 1.70), (0.045, 0.30, 0.26), bevel=0.008)
    trx, try_, trz = TAIL_ROTOR
    add_hex_prism_x(parts, 'TailRotorHub', 'RotorDark', trx, try_, trz, 0.09, 0.12)
    for k, phi_deg in enumerate((35.0, 215.0)):
        ph = math.radians(phi_deg)
        d = (0.0, math.cos(ph), math.sin(ph))
        p0 = (trx - 0.05, try_ + d[1] * 0.08, trz + d[2] * 0.08)
        p1 = (trx - 0.05, try_ + d[1] * 0.95, trz + d[2] * 0.95)
        add_beam(parts, 'TailRotorBlade_%d' % k, 'RotorDark', p0, p1,
                 0.13, 0.035, bevel=0.003)

    # --- полозья с загнутыми носками и А-образными стойками ---
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_beam(parts, 'Skid_' + tag, 'GearDark',
                 (side * SKID_X, -3.35, 0.10), (side * SKID_X, 1.65, 0.10), 0.09)
        add_beam(parts, 'SkidTip_' + tag, 'GearDark',
                 (side * SKID_X, -3.35, 0.10), (side * SKID_X, -3.80, 0.38), 0.085)
        # передняя и задняя пары стоек
        for pname, y0, yf, yb, z0 in (('Front', -2.30, -2.55, -2.05, 0.94),
                                      ('Rear', -0.70, -0.50, -0.95, 0.98)):
            add_beam(parts, 'Strut_%s_A_%s' % (pname, tag), 'GearDark',
                     (side * 0.48, y0, z0), (side * SKID_X, yf, 0.13), 0.055)
            add_beam(parts, 'Strut_%s_B_%s' % (pname, tag), 'GearDark',
                     (side * 0.48, y0, z0), (side * SKID_X, yb, 0.13), 0.055)

    # --- эмблема между POLICIA и FEDERAL: белая звезда с тёмной серединой ---
    def star_pts(cy, cz, r, n=5, inner=0.42):
        pts = []
        for k in range(2 * n):
            ang = math.pi / 2.0 + k * math.pi / n
            rad = r if k % 2 == 0 else r * inner
            pts.append((cy + rad * math.cos(ang), cz + rad * math.sin(ang)))
        return pts

    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        for nm, r, off, mat in (('BadgeStar_', 0.122, 0.806, 'LetterWhite'),
                                ('BadgeStarIn_', 0.072, 0.810, 'BodyNavy')):
            pts = [(side * off, y, z) for (y, z) in star_pts(-2.01, 1.335, r)]
            add_flat_quad(parts, nm + tag, mat, pts, (side, 0.0, 0.0))

    return parts


PARTS = build_car_parts()

# Надписи ливреи вертолёта: белые POLICIA ★ FEDERAL на борту кабины и PF-303 на балке.
# (имя, текст, материал, x-плоскость, y-центр, z-низ, ширина, высота, наклон,
#  межбуквенный интервал, жирность).
LIVERY_TEXT = [
    ('Text_Policia', 'POLICIA', 'LetterWhite', 0.808, -1.42, 1.225,
     0.82, 0.195, 0.10, 0.96, 0.030),
    ('Text_Federal', 'FEDERAL', 'LetterWhite', 0.808, -2.60, 1.225,
     0.76, 0.190, 0.10, 0.96, 0.030),
    ('Text_PF303', 'PF-303', 'LetterWhite', 0.234, 3.55, 1.625,
     0.40, 0.068, 0.10, 0.96, 0.020),
]

HOOD_TEXT = []
HOOD_SLOPE = 0.2283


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
    return []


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

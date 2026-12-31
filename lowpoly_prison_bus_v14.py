# -*- coding: utf-8 -*-
"""
Low-poly бронированный тюремный автобус (Prison Bus / Police) — v14.
направленный свет сверху-слева, холодные тени, резкая тень, оливковый фон
с еле заметной диагональной полосой.
Blender 4.x / 3.6 compatible (проверено на 5.3.1).

Стиль (что важно):
- Сцена РЕАЛЬНО освещена (НЕ unlit/emission): Sun сверху-слева-спереди
  (angle 2.5° — резкая тень) + холодная серо-голубая заливка World.
  Одна краска кузова даёт 3–5 плоских тонов на гранях.
- ФАСКИ 45° (bevel, 1 сегмент) на всех крупных рёбрах кузова, бамперов,
  арок, фар/зеркал — узкие светлые/тёмные полоски, дающие объём.
- Кузов и кабина — одна связная оболочка (лофт по 5 сечениям, box-автобус);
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

АНАЛИЗ ФОТО (тёмно-серый бронированный тюремный автобус)
--------------------------------------------------------
Длина 10.7 м, ширина 2.50 м, высота 3.04 м, база 6.7 м (оси Y = -3.60 / +3.10);
высокий коробчатый кузов: почти вертикальная передняя стенка, большое
наклонное лобовое стекло с защитной решёткой, ряд маленьких зарешеченных
окон по бортам, плоская крыша с мигалкой и люком-коробом.
Палитра: тёмный серо-зелёный кузов #3A403C, тёмный трим #262B29, светло-серая
рамка решёток #8C958E, крупные светлые надписи PRISON BUS / POLICE,
золотистая строка DEPARTMENT OF CORRECTIONS, красные/синие/белые линзы
мигалки, светлые серебристые диски, красные/янтарные/кремовые огни.

Запуск: Blender → Scripting → New → вставить → Run Script.
Рендер: render_v14.png рядом со скриптом (1200×800, EEVEE, AgX).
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
    # Тюремный автобус: тёмный серо-зелёный бронекузов, светлые решётки
    'Gold':           ('#C9A227', 0.42, 0.35),
    'GoldDark':       ('#8C6A17', 0.55, 0.25),
    'BadgeNavy':      ('#243B5E', 0.55, 0.10),
    'FordBlue':       ('#1C4FA0', 0.40, 0.10),
    'RimBlack':       ('#1E2026', 0.80, 0.10),
    'PlateWhite':     ('#EDEDE6', 0.72, 0.0),
    'PlateInk':       ('#23262E', 0.80, 0.0),
    'BodyBus':        ('#3A403C', 0.84, 0.0),
    'CompPanel':      ('#3F4642', 0.82, 0.0),
    'SideTrim':       ('#262B29', 0.86, 0.0),
    'WinFrame':       ('#8C958E', 0.68, 0.10),
    'LetterLt':       ('#D8DCD6', 0.72, 0.0),
    'LetterGold':     ('#B79A4E', 0.60, 0.15),
    'RimSilver':      ('#C9CDD2', 0.45, 0.30),
    'RimDark':        ('#4E545E', 0.70, 0.10),
}

GROUND_HEX = '#5C8249'
BAND_HEX = '#628651'
SKYLINE_DARK_HEX = '#577B4C'
SKYLINE_LIGHT_HEX = '#618453'
WINDOW_HEX = '#6C8F5C'

RENDER_W, RENDER_H = 1200, 800          # 3:2
RENDER_NAME = 'render_v14.png'

# --- камера: ортография, 3/4 сверху, нос вправо-вниз ---
CAM_AZIMUTH_DEG = -45.0
CAM_ELEVATION_DEG = 33.0
CAM_TARGET = (0.0, 0.0, 1.45)
CAM_DISTANCE = 14.0
CAM_FILL = 0.84          # высота кадра ~84%, ширина ~68% (кадр 3:2)
SUN_STRENGTH = 4.2
SUN_ANGLE_DEG = 1.4      # резкая тень
WORLD_RGB = (0.42, 0.46, 0.54)   # холодная серо-голубая заливка
WORLD_STRENGTH = 0.48
VIEW_EXPOSURE = 0.50

# --- размеры машины (метры; длина вдоль Y, перед = -Y, вверх = +Z) ---
# Тюремный автобус: длина 10.74, ширина 2.50, высота 3.04, база 6.70.
# Поперечные сечения: (y, z_bottom, w_bottom, z_mid, w_mid, z_belt, w_belt, z_top, w_top)
BODY_STATIONS = [
    (-5.40, 0.48, 2.24, 0.70, 2.40, 1.52, 2.44, 1.56, 2.34),   # передняя стенка (верх = низ лобового)
    (-5.02, 0.42, 2.34, 0.62, 2.48, 1.54, 2.50, 3.02, 2.46),  # верх лобового / перед крыши
    (-4.62, 0.42, 2.36, 0.60, 2.50, 1.54, 2.50, 3.04, 2.50),   # перед кабины
    ( 5.12, 0.42, 2.36, 0.60, 2.50, 1.54, 2.50, 3.04, 2.50),   # корма
    ( 5.34, 0.46, 2.24, 0.64, 2.38, 1.54, 2.38, 2.96, 2.34),   # задняя стенка
]

WHEEL_R = 0.520                        # колёса D = 1.04 м
WHEEL_Z = WHEEL_R * math.sin(math.radians(60.0))
WHEEL_X = 1.090                        # наружная грань шины 1.260 (чуть из борта 1.25)
TIRE_WIDTH = 0.340
HUB_R = 0.300
HUB_WIDTH = 0.024
HUB_X = 1.262                          # наружная грань диска 1.274
AXLE_FRONT_Y = -3.60
AXLE_REAR_Y = 3.10

# --- лобовое стекло: верхняя грань лофта между передней стенкой и крышей ---
WS_BL, WS_BR = (-1.17, -5.40, 1.56), (1.17, -5.40, 1.56)
WS_TL, WS_TR = (-1.23, -5.02, 3.02), (1.23, -5.02, 3.02)
WS_NY, WS_NZ = -0.9677, 0.2519         # нормаль лобового (вперёд-вверх)

# --- боковые окна: ряд крупных зарешеченных окон по борту (на борту с дверью
#     в переднем углу — дверь, на противоположном — окно) + узкое заднее окно ---
WINDOWS = [(-3.56, 1.12), (-2.34, 1.12), (-1.12, 1.12), (0.10, 1.12),
           (1.32, 1.12), (2.54, 1.12), (3.76, 1.12), (4.80, 0.46)]
WINDOW_ZC, WINDOW_H = 2.20, 0.58
SIDE_WALL_X = 1.25
# входная дверь на правом борту (side=-1 — видимая в кадре сторона),
# в самом переднем углу — перед аркой переднего колеса, как на фото
DOOR_SIDE = -1.0
DOOR_YC, DOOR_W, DOOR_Z0, DOOR_Z1 = -4.66, 0.68, 0.88, 2.56
# багажные отсеки (люки) в нижней части борта: (y0, y1)
# между арками — 4 люка, за задней аркой — 2 люка
COMPARTMENTS = [(-2.98, -1.615), (-1.615, -0.25), (-0.25, 1.115), (1.115, 2.48),
                (3.72, 4.41), (4.41, 5.10)]
COMP_Z0, COMP_Z1 = 0.66, 1.37

# --- вспомогательные 2D-полигоны (XZ) для плоских накладок спереди/сзади ---
def circle_xz(cx, cz, r, n=10):
    return [(cx + r * math.cos(2.0 * math.pi * k / n),
             cz + r * math.sin(2.0 * math.pi * k / n)) for k in range(n)]


def add_flat_quads(parts, name, mat, side, x, quads_yz, closed=False):
    """Набор плоских прямоугольников на боковине x = side*x (квадраты (y0,z0,y1,z1))."""
    verts, faces = [], []
    for (y0, z0, y1, z1) in quads_yz:
        b = len(verts)
        verts += [(side * x, y0, z0), (side * x, y1, z0),
                  (side * x, y1, z1), (side * x, y0, z1)]
        f = (b, b + 1, b + 2, b + 3)
        faces.append(f if side > 0 else tuple(reversed(f)))
    _add_part(parts, name, mat, verts, faces, closed=closed)


def add_barred_window(parts, name, side, yc, zc, w, h, x=SIDE_WALL_X,
                      nv=2, nh=5):
    """Зарешеченное окно: светлая рама, тёмное стекло, nv верт. и nh гориз. прутьев."""
    fw, fh = 0.034, 0.034          # толщина рамы
    bw = 0.026                     # толщина прутьев
    # рама (4 полосы)
    add_flat_quads(parts, name + '_Frame', 'WinFrame', side, x + 0.006, [
        (yc - w * 0.5, zc - h * 0.5, yc + w * 0.5, zc - h * 0.5 + fh),
        (yc - w * 0.5, zc + h * 0.5 - fh, yc + w * 0.5, zc + h * 0.5),
        (yc - w * 0.5, zc - h * 0.5, yc - w * 0.5 + fw, zc + h * 0.5),
        (yc + w * 0.5 - fw, zc - h * 0.5, yc + w * 0.5, zc + h * 0.5),
    ])
    # тёмное стекло
    add_flat_quads(parts, name + '_Glass', 'GlassSide', side, x + 0.003, [
        (yc - w * 0.5 + fw, zc - h * 0.5 + fh,
         yc + w * 0.5 - fw, zc + h * 0.5 - fh),
    ])
    # прутья поверх стекла
    bars = []
    for k in range(nv):
        by = yc - w * 0.5 + fw + (k + 1) * (w - 2 * fw) / float(nv + 1)
        bars.append((by - bw * 0.5, zc - h * 0.5 + fh,
                     by + bw * 0.5, zc + h * 0.5 - fh))
    for k in range(nh):
        bz = zc - h * 0.5 + fh + (k + 1) * (h - 2 * fh) / float(nh + 1)
        bars.append((yc - w * 0.5 + fw, bz - bw * 0.5,
                     yc + w * 0.5 - fw, bz + bw * 0.5))
    add_flat_quads(parts, name + '_Bars', 'WinFrame', side, x + 0.011, bars)


def ws_pt(x, t, off=0.0):
    """Точка на плоскости лобового стекла: t=0 низ (y=-5.40,z=1.56),
    t=1 верх (y=-5.02,z=3.02); off — сдвиг по нормали наружу."""
    y = WS_BL[1] + (WS_TL[1] - WS_BL[1]) * t
    z = WS_BL[2] + (WS_TL[2] - WS_BL[2]) * t
    return (x, y + WS_NY * off, z + WS_NZ * off)


def ws_quad(parts, name, mat, x0, x1, t0, t1, off):
    """Прямоугольник на плоскости лобового (x0..x1 по ширине, t0..t1 по высоте)."""
    pts = [ws_pt(x0, t0, off), ws_pt(x1, t0, off),
           ws_pt(x1, t1, off), ws_pt(x0, t1, off)]
    add_flat_quad(parts, name, mat, pts, (0.0, WS_NY, WS_NZ))


def add_bus_lightbar(parts, name, cols, cy, z0, half_len=0.95,
                     depth=0.17, height=0.095, rib_w=0.012):
    """Низкопрофильная мигалка во всю ширину крыши автобуса: тёмный плинтус,
    цветные линзы со скосами и тёмные рёбра между секциями."""
    verts, faces, face_mats = [], [], []
    x0, x1 = -half_len, half_len
    d = depth
    base_prof = [
        (cy - d - 0.02, z0 - 0.004), (cy + d + 0.02, z0 - 0.004),
        (cy + d + 0.02, z0 + 0.018), (cy + d + 0.005, z0 + 0.028),
        (cy - d - 0.005, z0 + 0.028), (cy - d - 0.02, z0 + 0.018),
    ]
    _extrude_x_profile(x0 - 0.02, x1 + 0.02, base_prof, 'TrimDark',
                       verts, faces, face_mats)
    z_lo = z0 + 0.028
    z_hi = z0 + height
    y_lo, y_hi = cy - d, cy + d
    c_top, c_bot = 0.035, 0.014
    lens_prof = [
        (y_lo, z_lo + c_bot), (y_lo + c_bot, z_lo),
        (y_hi - c_bot, z_lo), (y_hi, z_lo + c_bot),
        (y_hi, z_hi - c_top), (y_hi - c_top, z_hi),
        (y_lo + c_top, z_hi), (y_lo, z_hi - c_top),
    ]
    rib_w = rib_w
    n = len(cols)
    mod_w = ((x1 - x0) - rib_w * (n - 1)) / float(n)
    rib_prof = [
        (y_lo + 0.02, z_lo), (y_hi - 0.02, z_lo),
        (y_hi - 0.02, z_lo + height - 0.04), (y_hi - 0.045, z_lo + height - 0.022),
        (y_lo + 0.045, z_lo + height - 0.022), (y_lo + 0.02, z_lo + height - 0.04),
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


def body_side_x(z):
    """X боковины автобуса (полуширина): низ 1.17→1.25 к z=0.60, дальше 1.25."""
    if z <= 0.60:
        t = max(0.0, min(1.0, (z - 0.42) / (0.60 - 0.42)))
        return 1.17 + 0.08 * t
    return 1.25


def flank_x(z):
    """Боковина автобуса плоская."""
    return 1.25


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


BODY_SIDE_KNEE_Z = 0.60      # перегиб боковины: наклон снизу -> вертикаль выше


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


def build_car_parts():
    parts = []

    # --- кузов-короб (лофт 5 сечений): тёмный серо-зелёный бронекузов ---
    add_loft(parts, 'Body', 'BodyBus', BODY_STATIONS, bevel=0.020)

    # --- лобовое стекло + защитная решётка из частых горизонтальных ламелей,
    #     тёмная центральная стойка и светлая рама ---
    add_glass_on_face(parts, 'Windshield', 'GlassWindshield',
                      WS_BL, WS_BR, WS_TL, WS_TR,
                      0.045, 0.955, 0.055, 0.955, (0.0, WS_NY, WS_NZ),
                      offset=0.010)
    for k in range(13):
        t = 0.085 + 0.071 * k
        ws_quad(parts, 'WSBarH_%d' % k, 'WinFrame',
                -1.13, 1.13, t - 0.016, t + 0.016, 0.018)
    ws_quad(parts, 'WSDivider', 'SideTrim', -0.050, 0.050, 0.045, 0.965, 0.022)
    ws_quad(parts, 'WSFrameTop', 'WinFrame', -1.15, 1.15, 0.955, 0.992, 0.019)
    ws_quad(parts, 'WSFrameBot', 'WinFrame', -1.13, 1.13, 0.032, 0.068, 0.019)
    ws_quad(parts, 'WSFrameSideL', 'WinFrame', -1.155, -1.115, 0.045, 0.965, 0.019)
    ws_quad(parts, 'WSFrameSideR', 'WinFrame', 1.115, 1.155, 0.045, 0.965, 0.019)

    # --- ряд крупных зарешеченных окон, багажные отсеки, арки ---
    well_rel = [(-0.62, -0.03), (-0.62, 0.24), (-0.54, 0.38), (-0.36, 0.46),
                (0.36, 0.46), (0.54, 0.38), (0.62, 0.24), (0.62, -0.03)]
    seams_y = sorted(set([y for seg in COMPARTMENTS for y in seg]))
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        for k, (yc, w) in enumerate(WINDOWS):
            add_barred_window(parts, 'Window_%s%d' % (tag, k), side, yc,
                              WINDOW_ZC, w, WINDOW_H, nv=2, nh=5)
        if side != DOOR_SIDE:
            # на стороне без входной двери — высокое прямоугольное зарешеченное
            # окно в переднем углу (на месте двери противоположного борта),
            # вытянуто вверх и вниз, иначе там пусто
            add_barred_window(parts, 'Window_%sCorner' % tag, side,
                              DOOR_YC, 1.945, 0.64, 1.08, nv=2, nh=8)
        for axle_y, atag in ((AXLE_FRONT_Y, 'F'), (AXLE_REAR_Y, 'R')):
            pts = [(axle_y + dy, WHEEL_Z + dz) for (dy, dz) in well_rel]
            add_body_panel_poly(parts, 'WheelWell_%s_%s' % (atag, tag),
                                'WheelWell', side, pts, offset=0.004)
        # красный катафот сразу за передней аркой
        add_box(parts, 'SideReflector_' + tag, 'TailRed',
                (side * 1.254, -2.875, 1.10), (0.016, 0.07, 0.11), bevel=0.004)

        # --- багажные отсеки в нижней части борта: слегка светлее кузова,
        #     тёмные швы-рамки, по два тёмных замка-ручки на люк ---
        for i, (y0, y1) in enumerate(COMPARTMENTS):
            add_flat_quads(parts, 'CompPanel_%s%d' % (tag, i), 'CompPanel',
                           side, 1.254, [
                               (y0 + 0.012, COMP_Z0 + 0.012,
                                y1 - 0.012, COMP_Z1 - 0.012)])
            yc = (y0 + y1) * 0.5
            for j, dy in enumerate((-0.085, 0.085)):
                add_box(parts, 'CompLatch_%s%d_%d' % (tag, i, j), 'TrimDark',
                        (side * 1.263, yc + dy, 0.815),
                        (0.026, 0.115, 0.032), bevel=0.005)
        seam_quads = []
        for yb in seams_y:
            seam_quads.append((yb - 0.015, COMP_Z0 - 0.028,
                               yb + 0.015, COMP_Z1 + 0.028))
        for (ga, gb) in ((-2.995, 2.495), (3.705, 5.115)):
            seam_quads.append((ga, COMP_Z1, gb, COMP_Z1 + 0.028))
            seam_quads.append((ga, COMP_Z0 - 0.028, gb, COMP_Z0))
        add_flat_quads(parts, 'CompSeams_' + tag, 'SideTrim', side, 1.259,
                       seam_quads)

    # --- входная дверь в самом переднем углу (перед аркой переднего колеса),
    #     полностью плоская (как остальные накладки борта): светлая рама,
    #     полотно со скруглёнными нижними углами, зарешеченное окно,
    #     изогнутый раскос-дуга внизу, петли, ручка и ступенька ---
    sd = DOOR_SIDE
    dy0, dy1 = DOOR_YC - DOOR_W * 0.5, DOOR_YC + DOOR_W * 0.5
    dz0, dz1 = DOOR_Z0, DOOR_Z1
    # плоская рама (4 полосы)
    add_flat_quads(parts, 'DoorFrame', 'WinFrame', sd, 1.258, [
        (dy0 - 0.045, dz0 - 0.045, dy1 + 0.045, dz0),
        (dy0 - 0.045, dz1, dy1 + 0.045, dz1 + 0.045),
        (dy0 - 0.045, dz0 - 0.045, dy0, dz1 + 0.045),
        (dy1, dz0 - 0.045, dy1 + 0.045, dz1 + 0.045),
    ])
    # тёмная подложка — видна в скруглённых нижних углах полотна
    add_flat_quads(parts, 'DoorBacking', 'TrimDark', sd, 1.253, [
        (dy0 - 0.005, dz0 - 0.005, dy1 + 0.005, dz1 + 0.005)])
    # полотно со скруглёнными нижними углами (радиус r)
    rr = 0.17
    leaf = [(dy0, dz1), (dy1, dz1), (dy1, dz0 + rr)]
    for k in range(1, 7):
        th = -0.5 * math.pi * k / 6.0
        leaf.append((dy1 - rr + rr * math.cos(th), dz0 + rr + rr * math.sin(th)))
    leaf.append((dy0 + rr, dz0))
    for k in range(1, 7):
        th = -0.5 * math.pi - 0.5 * math.pi * k / 6.0
        leaf.append((dy0 + rr + rr * math.cos(th), dz0 + rr + rr * math.sin(th)))
    add_flat_yz_poly(parts, 'DoorLeaf', 'CompPanel', sd, leaf,
                     lambda z: 1.252, offset=0.004)
    # зарешеченное окно двери (плоское, как боковые окна)
    add_barred_window(parts, 'DoorWindow', sd, DOOR_YC, 1.940, 0.440, 1.020,
                      x=1.256, nv=2, nh=7)
    # изогнутый раскос-дуга в нижней части полотна
    p0 = (dy0 + 0.10, dz0 + 0.10)
    p1 = (dy0 + 0.12, 1.12)
    p2 = (dy1 - 0.10, 1.40)
    bw = 0.032
    outer, inner = [], []
    ns = 10
    for k in range(ns + 1):
        t = k / float(ns)
        qy = (1 - t) ** 2 * p0[0] + 2 * t * (1 - t) * p1[0] + t ** 2 * p2[0]
        qz = (1 - t) ** 2 * p0[1] + 2 * t * (1 - t) * p1[1] + t ** 2 * p2[1]
        ty = 2 * (1 - t) * (p1[0] - p0[0]) + 2 * t * (p2[0] - p1[0])
        tz = 2 * (1 - t) * (p1[1] - p0[1]) + 2 * t * (p2[1] - p1[1])
        tl = math.hypot(ty, tz)
        ny, nz = -tz / tl, ty / tl
        outer.append((qy + ny * bw, qz + nz * bw))
        inner.append((qy - ny * bw, qz - nz * bw))
    add_flat_yz_poly(parts, 'DoorBrace', 'SideTrim', sd, outer + inner[::-1],
                     lambda z: 1.260, offset=0.002)
    # шов створок
    add_flat_quads(parts, 'DoorSeam', 'SideTrim', sd, 1.261, [
        (DOOR_YC - 0.010, dz0 + 0.02, DOOR_YC + 0.010, 1.415)])
    # петли на передней кромке
    for k, zh in enumerate((1.06, 1.73, 2.40)):
        add_flat_quads(parts, 'DoorHinge_%d' % k, 'TrimDark', sd, 1.262, [
            (dy0 + 0.005, zh - 0.075, dy0 + 0.060, zh + 0.075)])
    # ручка: тёмная площадка + хромовая скоба
    add_flat_quads(parts, 'DoorHandlePad', 'TrimDark', sd, 1.260, [
        (dy1 - 0.230, 1.285, dy1 - 0.040, 1.355)])
    add_flat_quads(parts, 'DoorHandle', 'ChromeTrim', sd, 1.264, [
        (dy1 - 0.205, 1.305, dy1 - 0.065, 1.335)])
    # ступенька под дверью (плоская полоса с кромкой)
    add_flat_quads(parts, 'DoorStep', 'SideTrim', sd, 1.262, [
        (dy0 - 0.050, 0.545, dy1 + 0.050, 0.605)])
    add_flat_quads(parts, 'DoorStepEdge', 'WinFrame', sd, 1.263, [
        (dy0 - 0.030, 0.598, dy1 + 0.030, 0.612)])

    # --- крыша: ряд мигалок во всю ширину переднего края (6 секций
    #     синий–белый–красный ×2), два прожектора, продольные рёбра
    #     и мелкие белые габариты вдоль боковых кромок ---
    add_bus_lightbar(parts, 'Lightbar',
                     ['LightBlue', 'LightWhite', 'LightRed'] * 2,
                     -4.86, 3.036, half_len=1.04, depth=0.16, height=0.095,
                     rib_w=0.045)
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_box(parts, 'RoofLampBase_' + tag, 'SideTrim',
                (side * 0.26, -3.15, 3.060), (0.24, 0.30, 0.045), bevel=0.012)
        add_box(parts, 'RoofLamp_' + tag, 'LightWhite',
                (side * 0.26, -3.15, 3.088), (0.18, 0.24, 0.016), bevel=0.004)
        add_box(parts, 'RoofRib_' + tag, 'BodyBus',
                (side * 0.62, 0.25, 3.050), (0.10, 7.40, 0.030), bevel=0.008)
        for k, ym in enumerate((-4.35, -3.25, -2.15, -1.05, 0.05,
                                1.15, 2.25, 3.35, 4.45)):
            add_box(parts, 'RoofMarker_%s%d' % (tag, k), 'HeadlightCream',
                    (side * 1.16, ym, 3.042), (0.050, 0.140, 0.028),
                    bevel=0.005)

    # --- перед: тяжёлый бампер с 4 круглыми фарами за трубчатым
    #     кенгурятником, угловые фары с янтарём, круглый герб, кластеры
    #     красно-бело-синих огней, надписи POLICE / DEPARTMENT ---
    FACE_Y = -5.40

    def front_panel(name, mat, pts_xz, offset=0.006):
        pts = [(x, FACE_Y - offset, z) for (x, z) in pts_xz]
        add_flat_quad(parts, name, mat, pts, (0.0, -1.0, 0.0))

    add_box(parts, 'FrontBumper', 'SideTrim', (0.0, -5.46, 0.70),
            (2.44, 0.26, 0.44), bevel=0.028)
    BY = -5.590

    def bumper_panel(name, mat, pts_xz, offset=0.004):
        pts = [(x, BY - offset, z) for (x, z) in pts_xz]
        add_flat_quad(parts, name, mat, pts, (0.0, -1.0, 0.0))

    add_box(parts, 'FrontBumperTop', 'WinFrame', (0.0, -5.555, 0.930),
            (2.30, 0.070, 0.034), bevel=0.008)

    # 4 круглые фары по центру бампера (перед трубчатым кенгурятником)
    for k, x in enumerate((-0.33, -0.11, 0.11, 0.33)):
        bumper_panel('BumpLampBezel_%d' % k, 'TrimDark',
                     circle_xz(x, 0.730, 0.070), offset=0.056)
        bumper_panel('BumpLampRing_%d' % k, 'ChromeTrim',
                     circle_xz(x, 0.730, 0.054), offset=0.060)
        bumper_panel('BumpLamp_%d' % k, 'HeadlightCream',
                     circle_xz(x, 0.730, 0.041), offset=0.064)
    # трубчатый кенгурятник: рама и центральная стойка перед фарами
    for k, x in enumerate((-0.47, 0.0, 0.47)):
        add_box(parts, 'PushBarV_%d' % k, 'SideTrim',
                (x, -5.605, 0.725), (0.055, 0.050, 0.440), bevel=0.010)
    add_box(parts, 'PushBarTop', 'SideTrim', (0.0, -5.605, 0.930),
            (1.040, 0.050, 0.065), bevel=0.010)
    add_box(parts, 'PushBarLow', 'SideTrim', (0.0, -5.605, 0.535),
            (1.040, 0.050, 0.065), bevel=0.010)

    # угловые фары и янтарные поворотники на бампере
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        bumper_panel('BumperHeadlight_' + tag, 'HeadlightCream', [
            (side * 0.80, 0.765), (side * 1.08, 0.765),
            (side * 1.08, 0.845), (side * 0.80, 0.845),
        ], offset=0.008)
        bumper_panel('BumperChrome_' + tag, 'ChromeTrim', [
            (side * 0.78, 0.735), (side * 1.10, 0.735),
            (side * 1.10, 0.760), (side * 0.78, 0.760),
        ], offset=0.007)
        bumper_panel('Amber_' + tag, 'Amber', [
            (side * 1.095, 0.760), (side * 1.185, 0.760),
            (side * 1.185, 0.850), (side * 1.095, 0.850),
        ], offset=0.008)
        bumper_panel('FogAmber_' + tag, 'Amber', [
            (side * 0.82, 0.575), (side * 1.00, 0.575),
            (side * 1.00, 0.630), (side * 0.82, 0.630),
        ], offset=0.008)
        bumper_panel('FogCream_' + tag, 'HeadlightCream', [
            (side * 1.03, 0.575), (side * 1.16, 0.575),
            (side * 1.16, 0.630), (side * 1.03, 0.630),
        ], offset=0.008)
        # красно-бело-синие кластеры по бокам от POLICE на передней панели
        for j, (m, xa, xb) in enumerate((('LightRed', 0.86, 0.94),
                                         ('LightWhite', 0.95, 1.03),
                                         ('LightBlue', 1.04, 1.12))):
            front_panel('FaceLamp_%s_%d' % (tag, j), m, [
                (side * xa, 1.235), (side * xb, 1.235),
                (side * xb, 1.315), (side * xa, 1.315),
            ], offset=0.008)

    # круглый герб над надписью POLICE
    front_panel('Badge', 'LetterLt', circle_xz(0.0, 1.465, 0.080, 12),
                offset=0.008)
    front_panel('BadgeInner', 'BadgeNavy', circle_xz(0.0, 1.465, 0.058, 12),
                offset=0.011)
    front_panel('BadgeStar', 'Gold', circle_xz(0.0, 1.465, 0.025, 8),
                offset=0.014)

    # --- зеркала на кронштейнах от передних стоек лобового ---
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_box(parts, 'MirrorArm_' + tag, 'SideTrim',
                (side * 1.36, -5.17, 2.58), (0.36, 0.070, 0.070), bevel=0.010)
        add_box(parts, 'MirrorHead_' + tag, 'SideTrim',
                (side * 1.53, -5.17, 2.30), (0.120, 0.080, 0.620), bevel=0.014)
        add_box(parts, 'MirrorGlass_' + tag, 'MirrorGlass',
                (side * 1.53, -5.128, 2.30), (0.094, 0.008, 0.490), bevel=0.004)

    # --- корма: двустворчатая аварийная дверь с зарешеченными окнами,
    #     блоки фонарей в тёмных корпусах, тяжёлый бампер со ступенькой,
    #     номер, буксирная проушина, выхлоп и брызговики ---
    add_box(parts, 'RearBumper', 'SideTrim', (0.0, 5.42, 0.66),
            (2.32, 0.20, 0.38), bevel=0.028)

    def rear_panel(name, mat, pts_xz, offset=0.006):
        pts = [(x, 5.34 + offset, z) for (x, z) in pts_xz]
        add_flat_quad(parts, name, mat, pts, (0.0, 1.0, 0.0))

    def rear_polys(name, mat, polys, offset=0.006):
        """Несколько плоских полигонов на кормовой стенке (лицом +Y)."""
        verts, faces = [], []
        y = 5.34 + offset
        for pts_xz in polys:
            pts = [(x, y, z) for (x, z) in pts_xz]
            if _newell_orient(pts, (0.0, 1.0, 0.0)) < 0.0:
                pts = list(reversed(pts))
            b = len(verts)
            verts += pts
            faces.append(tuple(range(b, b + len(pts))))
        _add_part(parts, name, mat, verts, faces, closed=False)

    def xz_rect(x0, z0, x1, z1):
        return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]

    def rear_barred_window(name, x0, x1, z0, z1, nv=2, nh=4,
                           fw=0.030, bw=0.022):
        rear_polys(name + '_Frame', 'WinFrame', [
            xz_rect(x0, z0, x1, z0 + fw), xz_rect(x0, z1 - fw, x1, z1),
            xz_rect(x0, z0, x0 + fw, z1), xz_rect(x1 - fw, z0, x1, z1),
        ], offset=0.012)
        rear_polys(name + '_Glass', 'GlassRear', [
            xz_rect(x0 + fw, z0 + fw, x1 - fw, z1 - fw)], offset=0.009)
        bars = []
        for k in range(nv):
            bx = x0 + fw + (k + 1) * (x1 - x0 - 2.0 * fw) / float(nv + 1)
            bars.append(xz_rect(bx - bw * 0.5, z0 + fw, bx + bw * 0.5, z1 - fw))
        for k in range(nh):
            bz = z0 + fw + (k + 1) * (z1 - z0 - 2.0 * fw) / float(nh + 1)
            bars.append(xz_rect(x0 + fw, bz - bw * 0.5, x1 - fw, bz + bw * 0.5))
        rear_polys(name + '_Bars', 'WinFrame', bars, offset=0.016)

    # створки аварийной двери: светлая рама, полотна, тёмный шов, отбойники
    rear_polys('RearDoorFrame', 'WinFrame', [
        xz_rect(-0.74, 1.30, 0.74, 1.355), xz_rect(-0.74, 2.665, 0.74, 2.72),
        xz_rect(-0.74, 1.355, -0.685, 2.665), xz_rect(0.685, 1.355, 0.74, 2.665),
    ], offset=0.014)
    rear_polys('RearDoorLeaf_L', 'CompPanel', [
        xz_rect(-0.680, 1.36, -0.008, 2.66)], offset=0.010)
    rear_polys('RearDoorLeaf_R', 'CompPanel', [
        xz_rect(0.008, 1.36, 0.680, 2.66)], offset=0.010)
    rear_polys('RearDoorSeam', 'TrimDark', [
        xz_rect(-0.012, 1.36, 0.012, 2.66)], offset=0.012)
    rear_polys('RearDoorKick', 'SideTrim', [
        xz_rect(-0.640, 1.40, -0.050, 1.56),
        xz_rect(0.050, 1.40, 0.640, 1.56)], offset=0.012)
    rear_barred_window('RearDoorWindow_L', -0.620, -0.080, 2.06, 2.60)
    rear_barred_window('RearDoorWindow_R', 0.080, 0.620, 2.06, 2.60)
    # петли на наружных кромках, вертикальные тяги и ручка-запор по центру
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        for k, hz in enumerate((1.58, 2.01, 2.44)):
            add_box(parts, 'RearDoorHinge_%s_%d' % (tag, k), 'TrimDark',
                    (side * 0.712, 5.356, hz), (0.075, 0.034, 0.120),
                    bevel=0.008)
        add_box(parts, 'RearDoorRod_' + tag, 'TrimDark',
                (side * 0.058, 5.356, 1.70), (0.030, 0.028, 0.62),
                bevel=0.006)
    add_box(parts, 'RearDoorHandle', 'ChromeTrim',
            (0.0, 5.366, 1.86), (0.46, 0.030, 0.055), bevel=0.010)
    add_box(parts, 'RearDoorLatch', 'TrimDark',
            (0.0, 5.378, 1.86), (0.10, 0.030, 0.12), bevel=0.008)

    # фонари: тёмный корпус + красный/янтарный/белый/красный сегменты
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_box(parts, 'TailHousing_' + tag, 'TrimDark',
                (side * 0.95, 5.352, 1.42), (0.32, 0.036, 0.64),
                bevel=0.012)
        for lname, lmat, lz0, lz1 in (
                ('Taillight_' + tag, 'TailRed', 1.53, 1.70),
                ('RearAmber_' + tag, 'Amber', 1.37, 1.45),
                ('RearReverse_' + tag, 'LightWhite', 1.25, 1.32),
                ('RearMarker_' + tag, 'TailRed', 1.14, 1.20)):
            rear_panel(lname, lmat, xz_rect(side * 0.95 - 0.12, lz0,
                                            side * 0.95 + 0.12, lz1),
                       offset=0.034)
        rear_panel('RearClearance_' + tag, 'Amber',
                   xz_rect(side * 0.92 - 0.08, 2.83, side * 0.92 + 0.08, 2.89),
                   offset=0.008)

    # номер, ступенька и отражатели на бампере, буксирная проушина, выхлоп
    add_box(parts, 'RearPlateFrame', 'TrimDark', (0.0, 5.356, 1.16),
            (0.56, 0.020, 0.24), bevel=0.006)
    add_box(parts, 'RearPlate', 'PlateWhite', (0.0, 5.366, 1.16),
            (0.50, 0.012, 0.19), bevel=0.004)
    add_box(parts, 'RearStep', 'SideTrim', (0.0, 5.43, 0.862),
            (0.92, 0.19, 0.030), bevel=0.008)
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        rear_panel('BumperReflector_' + tag, 'TailRed',
                   xz_rect(side * 0.88 - 0.12, 0.60, side * 0.88 + 0.12, 0.72),
                   offset=0.188)
    add_box(parts, 'RearTowHitch', 'SideTrim', (0.0, 5.50, 0.42),
            (0.18, 0.18, 0.12), bevel=0.012)
    add_box(parts, 'RearTowPin', 'ChromeTrim', (0.0, 5.56, 0.42),
            (0.045, 0.045, 0.18), bevel=0.006)
    add_box(parts, 'ExhaustPipe', 'TrimDark', (0.66, 5.46, 0.40),
            (0.10, 0.40, 0.10), bevel=0.012)
    add_box(parts, 'ExhaustTip', 'ChromeTrim', (0.66, 5.665, 0.40),
            (0.12, 0.03, 0.12), bevel=0.006)
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_box(parts, 'Mudflap_' + tag, 'TrimDark',
                (side * 1.09, 3.71, 0.42), (0.34, 0.035, 0.50), bevel=0.008)

    # --- колёса: 6-гранные призмы; светлый серебристый диск + тёмное кольцо
    #     + хром-колпак; низ шин на Z=0 ---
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
                        side * (HUB_X + 0.006), y, WHEEL_Z, 0.200, 0.020)
        add_hex_prism_x(parts, 'Wheel_' + tag + '_Cap', 'ChromeTrim',
                        side * (HUB_X + 0.011), y, WHEEL_Z, 0.105, 0.020)

    return parts


PARTS = build_car_parts()

# Надписи ливреи тюремного автобуса (светлые буквы на тёмном бронекузове):
# (имя, текст, материал, x-плоскость, y-центр, z-низ, ширина, высота, наклон,
#  межбуквенный интервал, жирность). PRISON BUS + строка DEPARTMENT OF CORRECTIONS.
LIVERY_TEXT = [
    ('Text_PrisonBus', 'PRISON BUS', 'LetterLt', 1.256, 0.45, 1.515, 2.15, 0.265,
     0.10, 0.94, 0.030),
    ('Text_DeptSide', 'DEPARTMENT OF CORRECTIONS', 'LetterGold', 1.256, 0.45,
     1.430, 1.60, 0.056, 0.10, 1.22, 0.023),
    ('Text_Emergency_F', 'EMERGENCY EXIT', 'LetterLt', 1.256, -1.55, 1.640,
     0.46, 0.044, 0.05, 1.05, 0.015),
    ('Text_Emergency_R', 'EMERGENCY EXIT', 'LetterLt', 1.256, 4.70, 1.640,
     0.46, 0.044, 0.05, 1.05, 0.015),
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


def _add_plate_text(materials, parent=None):
    objs = []
    objs.append(_make_front_text_mesh(
        'Text_Police_Front', 'POLICE', 'LetterLt', materials,
        -5.414, 0.0, 1.180, 1.05, 0.200, space=0.96, fatten=0.030,
        parent=parent))
    objs.append(_make_front_text_mesh(
        'Text_Dept_Front', 'DEPARTMENT OF CORRECTIONS', 'LetterGold', materials,
        -5.414, 0.0, 1.003, 0.98, 0.055, space=1.12, fatten=0.024,
        parent=parent))
    return objs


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


def _add_rear_text(materials, parent=None):
    objs = []
    objs.append(_make_rear_text_mesh(
        'Text_Police_Rear', 'POLICE', 'LetterLt', materials,
        5.356, 0.0, 2.845, 1.10, 0.150, space=0.96, fatten=0.028,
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
    _add_rear_text(materials)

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

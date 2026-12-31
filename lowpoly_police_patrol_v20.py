# -*- coding: utf-8 -*-
"""
Low-poly Chicago Police Patrol (винтажный патрульный фургон 1920–30-х) — v20.
Чёрный высокий фургон на базе шасси с длинным капотом: узкий капот с боковыми
надписями CHICAGO POLICE, высокий хромированный радиатор с вертикальными
ламелями и фигуркой на пробке, круглые фары на стойках, изогнутые крылья
над колёсами, подножки, спицевые колёса с хром-колпаками, кабина с козырьком
и надписью CHICAGO POLICE DEPT. на двери, высокий задний кузов-будка с
зарешёченными окнами, золотой звездой и крупной надписью POLICE PATROL.
Blender 4.x / 3.6 compatible (проверено на 5.3.1).
"""
import math
import os

# ============================================================================
#  ПАЛИТРА (имя -> (hex, roughness, metallic))
# ============================================================================
MATERIALS = {
    'BodyBlack':       ('#14161B', 0.84, 0.0),
    'BodyWhite':       ('#EAE3D9', 0.88, 0.0),
    'LetterWhite':     ('#F3F1EB', 0.80, 0.0),
    'GlassSide':       ('#1B2B46', 0.75, 0.0),
    'GlassRear':       ('#1E3152', 0.75, 0.0),
    'GlassWindshield': ('#263A5C', 0.65, 0.0),
    'TireBlack':       ('#14131A', 0.90, 0.0),
    'TrimDark':        ('#1B1D22', 0.85, 0.0),
    'WheelWell':       ('#2C313A', 0.92, 0.0),
    'ChromeTrim':      ('#CFD3D8', 0.50, 0.0),
    'ChromeDark':      ('#8E949C', 0.60, 0.0),
    'HeadlightCream':  ('#E4E9EC', 0.55, 0.0),
    'TailRed':         ('#B3302A', 0.70, 0.0),
    'Amber':           ('#DE8A2E', 0.75, 0.0),
    'MirrorGlass':     ('#9FB2C6', 0.35, 0.0),
    'Gold':            ('#D4AC2E', 0.45, 0.15),
    'GoldDark':        ('#8C6A17', 0.55, 0.25),
    'BadgeNavy':       ('#243B5E', 0.55, 0.10),
    'RimBlack':        ('#1E2026', 0.80, 0.10),
    'RimDark':         ('#6E747C', 0.62, 0.15),
    'PlateWhite':      ('#EDEDE6', 0.72, 0.0),
    'PlateInk':        ('#23262E', 0.80, 0.0),
    'LeatherTan':      ('#8A6A45', 0.85, 0.0),
}

GROUND_HEX = '#5C8249'
BAND_HEX = '#628651'

RENDER_W, RENDER_H = 1200, 800          # 3:2
RENDER_NAME = 'render_v20.png'

# --- камера: ортография, 3/4 сверху, нос вправо-вниз ---
CAM_AZIMUTH_DEG = -45.0
CAM_ELEVATION_DEG = 33.0
CAM_TARGET = (0.0, 0.0, 1.05)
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
# Винтажный фургон: длина ~4.76 м, ширина ~1.95 м (с крыльями), высота 2.11 м.
# Компоновка вдоль Y: радиатор (-2.26..-2.16), капот (-2.16..-0.94),
# кабина (-0.94..0.24), задняя будка (0.24..2.24).
WHEEL_R = 0.375
WHEEL_Z = WHEEL_R * math.sin(math.radians(60.0))  # плоский низ ровно на Z=0
WHEEL_X = 0.830                        # наружная грань шины 0.950
TIRE_WIDTH = 0.240
HUB_R = 0.275                          # обод (felloe)
HUB_WIDTH = 0.060
HUB_X = 0.955                          # наружная грань обода 0.985
AXLE_FRONT_Y = -1.55
AXLE_REAR_Y = 1.28

# Базовые габариты объёмов
HOOD_HW = 0.480                        # полуширина капота
CAB_HW = 0.850                         # полуширина кабины
BOX_HW = 0.880                         # полуширина задней будки

# --- крылья: дуга вокруг оси колеса ---
FENDER_R_OUT = 0.520
FENDER_R_IN = 0.455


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


def add_side_fan(parts, name, mat, side, x, pts_yz, center_yz, offset=0.0):
    """Плоский веер (звезда/диск) на боковине x=const, нормаль наружу."""
    xa = side * (x + offset)
    cy, cz = center_yz
    ring = [(xa, y, z) for (y, z) in pts_yz]
    verts = [(xa, cy, cz)] + ring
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


def _circle_pts(cy, cz, r, n=16, phase=0.0):
    return [(cy + r * math.cos(2.0 * math.pi * k / n + phase),
             cz + r * math.sin(2.0 * math.pi * k / n + phase))
            for k in range(n)]


def _star_pts(cy, cz, r_out, r_in, n=5, phase=math.pi / 2.0):
    pts = []
    for k in range(2 * n):
        r = r_out if k % 2 == 0 else r_in
        a = phase + math.pi * k / n
        pts.append((cy + r * math.cos(a), cz + r * math.sin(a)))
    return pts


def add_prism_y(parts, name, mat, cx, cy, cz, radius, length, n=8,
                smooth=False):
    """Призма с осью Y (фары, фонари): n-угольник в плоскости XZ."""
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


def add_fender(parts, name, mat, side, axle_y, a0_deg, a1_deg, n,
               r_out, r_in, x_in, x_out, smooth=False):
    """Изогнутое крыло над колесом: дуга в YZ (углы вокруг оси колеса),
    выдавленная по X от x_in до x_out с толщиной r_out - r_in."""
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
        faces.append((a[2], a[3], b[3], b[2]))   # наружная (верх дуги)
        faces.append((a[0], a[1], b[1], b[0]))   # внутренняя (под дугой)
        faces.append((a[0], a[2], b[2], b[0]))   # внутренний торец (к кузову)
        faces.append((a[1], a[3], b[3], b[1]))   # наружный торец
    faces.append((rings[0][0], rings[0][1], rings[0][3], rings[0][2]))
    faces.append((rings[-1][0], rings[-1][1], rings[-1][3], rings[-1][2]))
    _add_part(parts, name, mat, verts, faces, closed=True, smooth=smooth)


def add_spoke_quads(parts, name, mat, side, x, cy, cz, angles_deg,
                    length, width):
    """Плоские спицы-перекладины на наружной грани колеса (плоскость YZ)."""
    xa = side * x
    for k, ang in enumerate(angles_deg):
        a = math.radians(ang)
        uy, uz = math.cos(a), math.sin(a)       # вдоль спицы
        vy, vz = -math.sin(a), math.cos(a)      # поперёк
        hl, hw = length / 2.0, width / 2.0
        pts = [
            (xa, cy - uy * hl - vy * hw, cz - uz * hl - vz * hw),
            (xa, cy + uy * hl - vy * hw, cz + uz * hl - vz * hw),
            (xa, cy + uy * hl + vy * hw, cz + uz * hl + vz * hw),
            (xa, cy - uy * hl + vy * hw, cz - uz * hl + vz * hw),
        ]
        add_flat_quad(parts, '%s_%d' % (name, k), mat, pts, (side, 0.0, 0.0))


def add_barred_window(parts, name, side, x, cy, cz, w, h, nx=False):
    """Зарешёченное окно: светлая рамка, тёмное нутро, 3 вертикальные ламели.
    nx=False — окно на борту (X-плоскость), nx=True — на торце (Y-плоскость,
    x здесь — координата y-плоскости, cy — центр по X)."""
    def panel(pname, mat, ww, hh, off):
        if not nx:
            pts = [(side * (x + off), cy - ww / 2.0, cz - hh / 2.0),
                   (side * (x + off), cy + ww / 2.0, cz - hh / 2.0),
                   (side * (x + off), cy + ww / 2.0, cz + hh / 2.0),
                   (side * (x + off), cy - ww / 2.0, cz + hh / 2.0)]
            add_flat_quad(parts, pname, mat, pts, (side, 0.0, 0.0))
        else:
            pts = [(cy - ww / 2.0, side * (x + off), cz - hh / 2.0),
                   (cy + ww / 2.0, side * (x + off), cz - hh / 2.0),
                   (cy + ww / 2.0, side * (x + off), cz + hh / 2.0),
                   (cy - ww / 2.0, side * (x + off), cz + hh / 2.0)]
            add_flat_quad(parts, pname, mat, pts, (0.0, side, 0.0))

    panel(name + '_Frame', 'PlateWhite', w, h, 0.006)
    panel(name + '_Glass', 'GlassSide', w - 0.06, h - 0.06, 0.008)
    for k, d in enumerate((-w * 0.24, 0.0, w * 0.24)):
        if not nx:
            pts = [(side * (x + 0.010), cy + d - 0.013, cz - h / 2.0 + 0.035),
                   (side * (x + 0.010), cy + d + 0.013, cz - h / 2.0 + 0.035),
                   (side * (x + 0.010), cy + d + 0.013, cz + h / 2.0 - 0.035),
                   (side * (x + 0.010), cy + d - 0.013, cz + h / 2.0 - 0.035)]
            add_flat_quad(parts, '%s_Bar_%d' % (name, k), 'ChromeTrim', pts,
                          (side, 0.0, 0.0))
        else:
            pts = [(cy + d - 0.013, side * (x + 0.010), cz - h / 2.0 + 0.035),
                   (cy + d + 0.013, side * (x + 0.010), cz - h / 2.0 + 0.035),
                   (cy + d + 0.013, side * (x + 0.010), cz + h / 2.0 - 0.035),
                   (cy + d - 0.013, side * (x + 0.010), cz + h / 2.0 - 0.035)]
            add_flat_quad(parts, '%s_Bar_%d' % (name, k), 'ChromeTrim', pts,
                          (0.0, side, 0.0))


# ---------------------------------------------------------------------------
#  Сборка машины
# ---------------------------------------------------------------------------

def build_car_parts():
    parts = []

    # --- капот: узкий длинный объём со скошенной крышкой ---
    add_box(parts, 'Hood', 'BodyBlack', (0.0, -1.55, 0.885),
            (HOOD_HW * 2.0, 1.22, 0.67), bevel=0.075, smooth=True,
            bevel_segments=2)
    # хром-полоса по центру крышки капота
    add_box(parts, 'HoodStrip', 'ChromeTrim', (0.0, -1.54, 1.223),
            (0.030, 1.16, 0.010), bevel=0.003)
    # боковые жабры капота (тёмные накладки)
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        for k, gy in enumerate((-1.92, -1.80, -1.68)):
            add_box(parts, 'HoodVent_%d_%s' % (k, tag), 'TrimDark',
                    (side * 0.483, gy, 1.03), (0.012, 0.070, 0.18),
                    bevel=0.004)

    # --- радиатор: хромированная оболочка, тёмное ядро, вертикальные ламели ---
    add_box(parts, 'RadiatorShell', 'ChromeTrim', (0.0, -2.21, 0.930),
            (0.700, 0.100, 0.660), bevel=0.070, smooth=True, bevel_segments=2)
    add_box(parts, 'RadiatorCore', 'TrimDark', (0.0, -2.262, 0.930),
            (0.590, 0.030, 0.570), bevel=0.010)
    for k in range(6):
        bx = -0.20 + 0.08 * k
        add_box(parts, 'RadiatorBar_%d' % k, 'ChromeTrim',
                (bx, -2.282, 0.930), (0.026, 0.012, 0.560), bevel=0.004)
    add_box(parts, 'RadiatorTop', 'ChromeTrim', (0.0, -2.21, 1.265),
            (0.340, 0.110, 0.050), bevel=0.026, smooth=True, bevel_segments=2)
    # фигурка на пробке радиатора
    add_box(parts, 'RadiatorCap', 'ChromeTrim', (0.0, -2.20, 1.315),
            (0.055, 0.080, 0.060), bevel=0.018, smooth=True,
            bevel_segments=2)
    add_box(parts, 'RadiatorMascot', 'ChromeTrim', (0.0, -2.24, 1.360),
            (0.020, 0.090, 0.060), bevel=0.004)

    # --- круглые фары на стойках по бокам радиатора ---
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_prism_y(parts, 'Headlight_' + tag, 'ChromeTrim',
                    side * 0.565, -2.03, 1.020, 0.135, 0.150, n=10,
                    smooth=True)
        # линза спереди (плоский n-угольник лицом к -Y)
        r_lens = 0.108
        pts = [(side * 0.565 + r_lens * math.cos(2.0 * math.pi * k / 14.0),
                -2.1065,
                1.020 + r_lens * math.sin(2.0 * math.pi * k / 14.0))
               for k in range(14)]
        add_flat_quad(parts, 'HeadlightLens_' + tag, 'HeadlightCream',
                      pts, (0.0, -1.0, 0.0))
        add_box(parts, 'HeadlightStem_' + tag, 'TrimDark',
                (side * 0.565, -2.01, 0.760), (0.050, 0.060, 0.320),
                bevel=0.008)

    # --- передний двухполосный хромированный бампер ---
    for k, bz in enumerate((0.520, 0.650)):
        add_box(parts, 'FrontBumperBar_%d' % k, 'ChromeTrim',
                (0.0, -2.38, bz), (1.740, 0.045, 0.058), bevel=0.028, smooth=True, bevel_segments=2)
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_box(parts, 'FrontBumperBracket_' + tag, 'ChromeTrim',
                (side * 0.44, -2.32, 0.585), (0.050, 0.100, 0.230),
                bevel=0.008, smooth=True, bevel_segments=2)

    # --- кабина с козырьком над лобовым ---
    add_box(parts, 'Cab', 'BodyBlack', (0.0, -0.35, 1.220),
            (CAB_HW * 2.0, 1.18, 1.40), bevel=0.085, smooth=True, bevel_segments=2)
    # крыша кабины — цельная скруглённая плита, как у будки: задняя кромка
    # стыкуется с будкой, передняя выступает козырьком над лобовым стеклом
    # (без «ушек» по углам, которые давал отдельный козырёк на ребре)
    add_box(parts, 'CabRoof', 'BodyBlack', (0.0, -0.43, 1.945),
            (CAB_HW * 2.0 + 0.080, 1.34, 0.070), bevel=0.050, smooth=True,
            bevel_segments=2)
    # лобовое стекло (плоская накладка на передней грани кабины)
    ws_y = -0.94 - 0.006
    add_flat_quad(parts, 'WindshieldFrame', 'ChromeDark',
                  [(-0.69, ws_y, 1.430), (0.69, ws_y, 1.430),
                   (0.69, ws_y, 1.870), (-0.69, ws_y, 1.870)],
                  (0.0, -1.0, 0.0))
    add_flat_quad(parts, 'Windshield', 'GlassWindshield',
                  [(-0.66, ws_y - 0.004, 1.450), (0.66, ws_y - 0.004, 1.450),
                   (0.66, ws_y - 0.004, 1.855), (-0.66, ws_y - 0.004, 1.855)],
                  (0.0, -1.0, 0.0))
    # боковые окна кабины
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        xf = side * (CAB_HW + 0.006)
        xg = side * (CAB_HW + 0.010)
        add_flat_quad(parts, 'SideWindowFrame_' + tag, 'ChromeDark',
                      [(xf, -0.85, 1.425), (xf, -0.15, 1.425),
                       (xf, -0.15, 1.865), (xf, -0.85, 1.865)],
                      (side, 0.0, 0.0))
        add_flat_quad(parts, 'SideWindow_' + tag, 'GlassSide',
                      [(xg, -0.82, 1.445), (xg, -0.18, 1.445),
                       (xg, -0.18, 1.845), (xg, -0.82, 1.845)],
                      (side, 0.0, 0.0))
        # ручка двери
        add_box(parts, 'DoorHandle_' + tag, 'ChromeTrim',
                (side * (CAB_HW + 0.018), -0.14, 1.30),
                (0.030, 0.11, 0.030), bevel=0.014, smooth=True,
                bevel_segments=2)

    # --- задняя будка (высокий кузов) + крыша с козырьком ---
    add_box(parts, 'CargoBox', 'BodyBlack', (0.0, 1.24, 1.280),
            (BOX_HW * 2.0, 2.00, 1.56), bevel=0.085, smooth=True, bevel_segments=2)
    add_box(parts, 'CargoRoof', 'BodyBlack', (0.0, 1.25, 2.085),
            (BOX_HW * 2.0 + 0.070, 2.06, 0.070), bevel=0.055, smooth=True, bevel_segments=2)
    # нижний бортик/порожек будки
    add_box(parts, 'BoxSkirt', 'BodyBlack', (0.0, 1.24, 0.505),
            (BOX_HW * 2.0 + 0.020, 1.98, 0.080), bevel=0.035, smooth=True, bevel_segments=2)

    # --- зарешёченные окна будки, звезда и надпись POLICE PATROL (борта) ---
    star_cy, star_cz, star_r = 1.24, 1.735, 0.140
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_barred_window(parts, 'BoxWindowFront_' + tag, side,
                          BOX_HW, 0.68, 1.735, 0.36, 0.34)
        add_barred_window(parts, 'BoxWindowRear_' + tag, side,
                          BOX_HW, 1.80, 1.735, 0.36, 0.34)
        # золотая пятиконечная звезда с круглым центром
        add_side_fan(parts, 'Star_' + tag, 'Gold', side, BOX_HW,
                     _star_pts(star_cy, star_cz, star_r, 0.060, 5),
                     (star_cy, star_cz), offset=0.006)
        add_side_fan(parts, 'StarCenter_' + tag, 'GoldDark', side, BOX_HW,
                     _circle_pts(star_cy, star_cz, 0.060, 10),
                     (star_cy, star_cz), offset=0.008)
        add_side_fan(parts, 'StarCenterDot_' + tag, 'Gold', side, BOX_HW,
                     _circle_pts(star_cy, star_cz, 0.030, 8),
                     (star_cy, star_cz), offset=0.010)
        # красный фонарь у переднего края будки (за кабиной)
        add_side_fan(parts, 'CowlLampRing_' + tag, 'ChromeTrim', side,
                     BOX_HW, _circle_pts(0.36, 1.50, 0.070, 12),
                     (0.36, 1.50), offset=0.006)
        add_side_fan(parts, 'CowlLamp_' + tag, 'TailRed', side, BOX_HW,
                     _circle_pts(0.36, 1.50, 0.050, 12),
                     (0.36, 1.50), offset=0.008)

    # --- корма: зарешёченное окно, круглые фонари, хромированный бампер ---
    add_barred_window(parts, 'RearWindow', 1.0, 2.24, 0.0, 1.700, 0.50, 0.34,
                      nx=True)
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_prism_y(parts, 'Taillight_' + tag, 'TailRed',
                    side * 0.70, 2.255, 0.880, 0.058, 0.045, n=10,
                    smooth=True)
    add_box(parts, 'RearBumper', 'ChromeTrim', (0.0, 2.330, 0.510),
            (1.620, 0.050, 0.070), bevel=0.030, smooth=True, bevel_segments=2)
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_box(parts, 'RearBumperBracket_' + tag, 'ChromeTrim',
                (side * 0.44, 2.285, 0.510), (0.050, 0.080, 0.140),
                bevel=0.008, smooth=True, bevel_segments=2)

    # --- шасси, оси, подножки ---
    add_box(parts, 'Chassis', 'TrimDark', (0.0, -0.05, 0.420),
            (1.060, 4.20, 0.160), bevel=0.015, smooth=True, bevel_segments=2)
    for ay in (AXLE_FRONT_Y, AXLE_REAR_Y):
        add_box(parts, 'Axle_%s' % ('F' if ay < 0 else 'R'), 'TrimDark',
                (0.0, ay, WHEEL_Z), (1.760, 0.070, 0.070), bevel=0.010)
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_box(parts, 'RunningBoard_' + tag, 'BodyBlack',
                (side * 0.820, -0.12, 0.425), (0.320, 1.98, 0.048),
                bevel=0.022, smooth=True, bevel_segments=2)
        add_box(parts, 'RunningBoardTrim_' + tag, 'ChromeTrim',
                (side * 0.975, -0.12, 0.425), (0.014, 1.94, 0.030),
                bevel=0.004)

    # --- изогнутые крылья над колёсами ---
    for side, tag in ((1.0, 'L'), (-1.0, 'R')):
        add_fender(parts, 'FenderFront_' + tag, 'BodyBlack', side,
                   AXLE_FRONT_Y, 188.0, -8.0, 8,
                   FENDER_R_OUT, FENDER_R_IN, 0.420, 1.000, smooth=True)
        add_fender(parts, 'FenderRear_' + tag, 'BodyBlack', side,
                   AXLE_REAR_Y, 158.0, 22.0, 6,
                   0.490, 0.435, 0.860, 1.000, smooth=True)

    # --- колёса: 6-гранные шины, тёмный обод, спицы, хром-колпак ---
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
        add_spoke_quads(parts, 'Wheel_' + tag + '_Spokes', 'RimDark', side,
                        HUB_X + HUB_WIDTH / 2.0 + 0.002,
                        y, WHEEL_Z, (0.0, 60.0, 120.0), 0.500, 0.032)
        add_hex_prism_x(parts, 'Wheel_' + tag + '_Cap', 'ChromeTrim',
                        side * (HUB_X + HUB_WIDTH / 2.0 + 0.008),
                        y, WHEEL_Z, 0.085, 0.024)

    return parts


PARTS = build_car_parts()

# Надписи ливреи (белые буквы на чёрном кузове):
# (имя, текст, материал, x-плоскость, y-центр, z-низ, ширина, высота, наклон,
#  межбуквенный интервал, жирность).
LIVERY_TEXT = [
    # капот (борт капота)
    ('Text_Hood_Chicago', 'CHICAGO', 'LetterWhite', HOOD_HW + 0.008, -1.22,
     1.025, 0.460, 0.085, 0.0, 1.00, 0.028),
    ('Text_Hood_Police', 'POLICE', 'LetterWhite', HOOD_HW + 0.008, -1.22,
     0.925, 0.420, 0.085, 0.0, 1.00, 0.028),
    # дверь кабины (3 строки)
    ('Text_Door_Chicago', 'CHICAGO', 'LetterWhite', CAB_HW + 0.008, -0.47,
     1.135, 0.560, 0.105, 0.0, 1.00, 0.028),
    ('Text_Door_Police', 'POLICE', 'LetterWhite', CAB_HW + 0.008, -0.47,
     1.010, 0.500, 0.118, 0.0, 1.00, 0.030),
    ('Text_Door_Dept', 'DEPT.', 'LetterWhite', CAB_HW + 0.008, -0.47,
     0.895, 0.360, 0.085, 0.0, 1.00, 0.028),
    # борт задней будки (под зарешёченными окнами)
    ('Text_Patrol', 'POLICE PATROL', 'LetterWhite', BOX_HW + 0.008, 1.24,
     1.130, 1.460, 0.215, 0.0, 1.00, 0.036),
]


def _add_plate_text(materials, parent=None):
    return []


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

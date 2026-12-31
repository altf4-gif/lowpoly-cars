@tool
extends "res://addons/map_tiles_placer/tile_snap.gd"
## Бетонная плита 1×1 с автоматическим бордюром.
## Маска (0..15) считается по соседям в контейнере Tiles: бит стороны
## выставляется, если с этой стороны нет бетона (трава, пустота и т.п.).
## N = -Z (1), E = +X (2), S = +Z (4), W = -X (8).
## Модель подменяется на соответствующий GLB; поворот всегда 0.

const AUTO_DIR := "res://addons/map_tiles_placer/glb/"
const INNER_GLB := "res://addons/map_tiles_placer/glb/tile_concrete__curb__inner_corner.glb"
const CORNER_FILL_GLB := "res://addons/map_tiles_placer/glb/tile_ground__corner_fill.glb"
const GHOST_NAME := "_MapTilesGhost"
const POLL_INTERVAL := 0.05

# Внутренние углы (вставка 0.10x0.10 в угол плиты): бит -> поворот вокруг Y.
# Базовая GLB-вставка стоит в NW углу (Godot -X,-Z).
const INNER_CORNERS := [
	[1, 0.0], # NW
	[2, -PI * 0.5], # NE
	[4, PI], # SE
	[8, PI * 0.5], # SW
]

# Заполнитель скруглённого выпуклого угла (кусок-«заплатка» в углу клетки):
# бит -> поворот вокруг Y; базовая GLB-заплатка стоит в NW углу (Godot -X,-Z).
const CORNER_FILLS := [
	[1, 0.0], # NW
	[2, -PI * 0.5], # NE
	[4, PI], # SE
	[8, PI * 0.5], # SW
]

# Цвета грунтовых покрытий (совпадают с palette.json): заполнитель угла
# красится в цвет диагонального грунтового тайла (почва/трава/тропинка/песок).
const GROUND_COLORS := {
	"grass": Color(0.360784, 0.576471, 0.247059, 1.0),
	"path": Color(0.662745, 0.560784, 0.407843, 1.0),
	"earth": Color(0.478431, 0.380392, 0.266667, 1.0),
	"sand": Color(0.847059, 0.760784, 0.525490, 1.0),
}

const MASK_GLBS := {
	0: "tile_concrete__full__v01.glb",
	1: "tile_concrete__curb__n.glb",
	2: "tile_concrete__curb__e.glb",
	3: "tile_concrete__curb__ne.glb",
	4: "tile_concrete__curb__s.glb",
	5: "tile_concrete__curb__ns.glb",
	6: "tile_concrete__curb__se.glb",
	7: "tile_concrete__curb__nse.glb",
	8: "tile_concrete__curb__w.glb",
	9: "tile_concrete__curb__nw.glb",
	10: "tile_concrete__curb__ew.glb",
	11: "tile_concrete__curb__new.glb",
	12: "tile_concrete__curb__sw.glb",
	13: "tile_concrete__curb__nsw.glb",
	14: "tile_concrete__curb__esw.glb",
	15: "tile_concrete__curb__nsew.glb",
}

@export_range(0, 15) var mask: int = 0:
	set(v):
		var nv := clampi(v, 0, 15)
		if nv == mask:
			return
		mask = nv
		_apply_mask()

## Тип плиты: "concrete" (серый) или "concrete_pink"/"concrete_white"/... —
## каждый цветной бетон считается отдельным типом при авто-бордюре.
@export var tile_kind: String = "concrete"
## Цвета плиты и бордюра (переопределяют материалы GLB-масок при загрузке).
@export var base_color: Color = Color(0.603922, 0.627451, 0.650980, 1.0)
@export var curb_color: Color = Color(0.435294, 0.458824, 0.482353, 1)

var _model: Node3D = null
var _applied_mask := -1
var _poll_accum := 0.0
var _inner_mask := 0
var _inner_pieces: Array[Node3D] = []
var _corner_fill_kinds := {}
var _corner_pieces: Array[Node3D] = []
var _corner_mats: Array[StandardMaterial3D] = []
var _base_mat: StandardMaterial3D = null
var _curb_mat: StandardMaterial3D = null


func get_tile_kind() -> String:
	return tile_kind


func _ensure_materials() -> void:
	if _base_mat == null:
		_base_mat = StandardMaterial3D.new()
		_base_mat.resource_name = "concrete.base"
		_base_mat.roughness = 1.0
		_base_mat.metallic = 0.0
	if _curb_mat == null:
		_curb_mat = StandardMaterial3D.new()
		_curb_mat.resource_name = "concrete.curb"
		_curb_mat.roughness = 1.0
		_curb_mat.metallic = 0.0
	_base_mat.albedo_color = base_color
	_curb_mat.albedo_color = curb_color


func _tint_model(node: Node) -> void:
	_ensure_materials()
	if node is MeshInstance3D:
		var mi := node as MeshInstance3D
		if mi.mesh != null:
			for i in mi.mesh.get_surface_count():
				var src := mi.mesh.surface_get_material(i)
				var src_name := src.resource_name if src != null else ""
				var mat := _curb_mat if src_name.to_lower().contains("curb") else _base_mat
				mi.set_surface_override_material(i, mat)
	for ch in node.get_children():
		_tint_model(ch)


func _enter_tree() -> void:
	super._enter_tree()
	_apply_mask()


func _ready() -> void:
	super._ready()
	_apply_mask()
	set_process(true)
	refresh_from_neighbors.call_deferred()


func _process(delta: float) -> void:
	_poll_accum += delta
	if _poll_accum < POLL_INTERVAL:
		return
	_poll_accum = 0.0
	refresh_from_neighbors()


func _snap_to_grid() -> void:
	super._snap_to_grid()
	if not is_inside_tree():
		return
	var gr := global_rotation
	if absf(gr.x) > 0.0001 or absf(gr.y) > 0.0001 or absf(gr.z) > 0.0001:
		global_rotation = Vector3.ZERO


func refresh_from_neighbors(container_override: Node = null, cell_override = null, extra_cells_override = null) -> void:
	if not is_inside_tree():
		return
	if name == GHOST_NAME and container_override == null:
		return
	var parent: Node = container_override if container_override != null else get_parent()
	if parent == null:
		return
	var cells := {}
	var grounds := {}
	var my_kind := get_tile_kind()
	for c in parent.get_children():
		if c == self or not (c is Node3D) or not is_instance_valid(c):
			continue
		if c.name == GHOST_NAME or c.has_meta(&"map_tiles_ghost"):
			continue
		var p := (c as Node3D).position
		var cc := Vector2i(roundi(p.x), roundi(p.z))
		var ck := _kind_of(c)
		if ck == my_kind:
			cells[cc] = true
		elif GROUND_COLORS.has(ck):
			grounds[cc] = ck
	# Доп. клетки (например, выделенная зона для ghost-превью) считаются бетоном.
	if extra_cells_override is Dictionary:
		for k in extra_cells_override:
			cells[k] = true
	var cx := roundi(position.x)
	var cz := roundi(position.z)
	if cell_override != null:
		cx = int(cell_override.x)
		cz = int(cell_override.y)
	cells[Vector2i(cx, cz)] = true
	var n := cells.has(Vector2i(cx, cz - 1))
	var e := cells.has(Vector2i(cx + 1, cz))
	var s := cells.has(Vector2i(cx, cz + 1))
	var w := cells.has(Vector2i(cx - 1, cz))
	var m := 0
	if not n:
		m |= 1 # N (-Z)
	if not e:
		m |= 2 # E (+X)
	if not s:
		m |= 4 # S (+Z)
	if not w:
		m |= 8 # W (-X)
	# Внутренний уголок нужен, когда обе соседние стороны — бетон,
	# а по диагонали — не бетон (трава/пустота): иначе на стыке щель.
	var im := 0
	if n and w and not cells.has(Vector2i(cx - 1, cz - 1)):
		im |= 1 # NW
	if n and e and not cells.has(Vector2i(cx + 1, cz - 1)):
		im |= 2 # NE
	if s and e and not cells.has(Vector2i(cx + 1, cz + 1)):
		im |= 4 # SE
	if s and w and not cells.has(Vector2i(cx - 1, cz + 1)):
		im |= 8 # SW
	# Скруглённый выпуклый угол оставляет в углу клетки выемку между дугой
	# бордюра и углом тайла. Если диагональный сосед — грунт (почва/трава/
	# тропинка/песок), заполняем выемку уголком в цвет этого грунта.
	var cf := {}
	if (m & 9) == 9: # N+W -> NW
		var g_nw := str(grounds.get(Vector2i(cx - 1, cz - 1), ""))
		if g_nw != "":
			cf[1] = g_nw
	if (m & 3) == 3: # N+E -> NE
		var g_ne := str(grounds.get(Vector2i(cx + 1, cz - 1), ""))
		if g_ne != "":
			cf[2] = g_ne
	if (m & 6) == 6: # S+E -> SE
		var g_se := str(grounds.get(Vector2i(cx + 1, cz + 1), ""))
		if g_se != "":
			cf[4] = g_se
	if (m & 12) == 12: # S+W -> SW
		var g_sw := str(grounds.get(Vector2i(cx - 1, cz + 1), ""))
		if g_sw != "":
			cf[8] = g_sw
	if m != mask:
		mask = m
	if im != _inner_mask:
		_inner_mask = im
		_update_inner_pieces()
	if cf != _corner_fill_kinds:
		_corner_fill_kinds = cf
		_update_corner_fills()


func _kind_of(node: Node) -> String:
	if node == null or not is_instance_valid(node):
		return ""
	if node.has_method("get_tile_kind"):
		return str(node.call("get_tile_kind"))
	if node is Node3D:
		var sp: String = (node as Node3D).scene_file_path
		for ck in ["pink", "white", "black", "yellow", "blue", "purple"]:
			if sp.contains("concrete_" + ck):
				return "concrete_" + ck
		if sp.contains("grass"):
			return "grass"
		if sp.contains("path"):
			return "path"
		if sp.contains("earth"):
			return "earth"
		if sp.contains("sand"):
			return "sand"
		if sp.contains("concrete"):
			return "concrete"
	return ""


func _apply_mask() -> void:
	if not is_inside_tree():
		return
	if _model != null and is_instance_valid(_model) and _applied_mask == mask:
		return
	if _model != null and is_instance_valid(_model):
		if _model.get_parent() == self:
			remove_child(_model)
		_model.queue_free()
		_model = null
	_applied_mask = mask
	var path := AUTO_DIR + str(MASK_GLBS.get(mask, MASK_GLBS[0]))
	var packed := load(path) as PackedScene
	if packed == null:
		push_error("Map Tiles Placer: не удалось загрузить " + path)
		return
	var inst := packed.instantiate() as Node3D
	if inst == null:
		return
	inst.name = "Model"
	add_child(inst)
	_tint_model(inst)
	_model = inst
	_update_inner_pieces()
	_update_corner_fills()


func _ensure_inner_pieces() -> void:
	if not _inner_pieces.is_empty():
		return
	var packed := load(INNER_GLB) as PackedScene
	if packed == null:
		push_error("Map Tiles Placer: не удалось загрузить " + INNER_GLB)
		return
	for i in INNER_CORNERS.size():
		var inst := packed.instantiate() as Node3D
		if inst == null:
			continue
		inst.name = "InnerCorner%d" % i
		inst.rotation = Vector3(0.0, float(INNER_CORNERS[i][1]), 0.0)
		inst.visible = false
		add_child(inst)
		_tint_model(inst)
		_inner_pieces.append(inst)


func _update_inner_pieces() -> void:
	_ensure_inner_pieces()
	for i in _inner_pieces.size():
		var piece := _inner_pieces[i]
		if piece == null or not is_instance_valid(piece):
			continue
		piece.visible = (_inner_mask & int(INNER_CORNERS[i][0])) != 0


func _override_material(node: Node, mat: Material) -> void:
	if node is MeshInstance3D:
		var mi := node as MeshInstance3D
		if mi.mesh != null:
			for i in mi.mesh.get_surface_count():
				mi.set_surface_override_material(i, mat)
	for ch in node.get_children():
		_override_material(ch, mat)


func _ensure_corner_fills() -> void:
	if not _corner_pieces.is_empty():
		return
	var packed := load(CORNER_FILL_GLB) as PackedScene
	if packed == null:
		push_error("Map Tiles Placer: не удалось загрузить " + CORNER_FILL_GLB)
		return
	for i in CORNER_FILLS.size():
		var inst := packed.instantiate() as Node3D
		if inst == null:
			continue
		inst.name = "CornerFill%d" % i
		inst.rotation = Vector3(0.0, float(CORNER_FILLS[i][1]), 0.0)
		inst.visible = false
		var mat := StandardMaterial3D.new()
		mat.resource_name = "ground.fill"
		mat.roughness = 1.0
		mat.metallic = 0.0
		_override_material(inst, mat)
		add_child(inst)
		_corner_pieces.append(inst)
		_corner_mats.append(mat)


func _update_corner_fills() -> void:
	_ensure_corner_fills()
	for i in _corner_pieces.size():
		var piece := _corner_pieces[i]
		if piece == null or not is_instance_valid(piece):
			continue
		var code := int(CORNER_FILLS[i][0])
		var gk := str(_corner_fill_kinds.get(code, ""))
		var on := gk != "" and GROUND_COLORS.has(gk)
		piece.visible = on
		if on:
			_corner_mats[i].albedo_color = GROUND_COLORS[gk]

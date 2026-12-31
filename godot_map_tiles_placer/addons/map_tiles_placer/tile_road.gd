@tool
extends "res://addons/map_tiles_placer/tile_snap.gd"
## Дорожный тайл 1×1 с автоматической белой осевой полосой.
## Три типа по ширине: road3 (3 клетки, односторонняя), road6 (6, двухсторонняя),
## road12 (12, многосторонняя). Каждый тип — отдельный kind; тайлы одного типа
## образуют связную область, скрипт сам определяет ось дороги, ширину и позицию
## тайла поперёк:
##   - нечётная ширина (3): белая полоса 12 см по центру среднего тайла;
##   - чётная ширина (6/12): два центральных тайла дают по половине полосы
##     (6 см) вдоль общего стыка — вместе ровно 12 см по центру дороги.
## Модель-основа: асфальтовый куб (tile_road{N}__full__v01.glb); полосы —
## отдельные тонкие накладки (tile_road__stripe_center/edge.glb).

const ROAD_DIR := "res://addons/map_tiles_placer/glb/"
const STRIPE_CENTER_GLB := "res://addons/map_tiles_placer/glb/tile_road__stripe_center.glb"
const STRIPE_EDGE_GLB := "res://addons/map_tiles_placer/glb/tile_road__stripe_edge.glb"
const GHOST_NAME := "_MapTilesGhost"
const POLL_INTERVAL := 0.05

const ROAD_GLBS := {
	"road3": "tile_road3__full__v01.glb",
	"road6": "tile_road6__full__v01.glb",
	"road12": "tile_road12__full__v01.glb",
}

## Тип дороги: "road3" / "road6" / "road12".
@export var road_kind: String = "road3"
## Номинальная ширина дороги в клетках (3/6/12) — подсказка для дока.
@export var road_width: int = 3

var _model: Node3D = null
var _stripe_center: Node3D = null
var _stripe_edge: Node3D = null
var _applied_kind := ""
var _stripe_state := ""
var _poll_accum := 0.0


func get_tile_kind() -> String:
	return road_kind


func _enter_tree() -> void:
	super._enter_tree()
	_ensure_model()


func _ready() -> void:
	super._ready()
	_ensure_model()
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


func _ensure_model() -> void:
	if _model != null and is_instance_valid(_model) and _applied_kind == road_kind:
		return
	if _model != null and is_instance_valid(_model):
		if _model.get_parent() == self:
			remove_child(_model)
		_model.queue_free()
		_model = null
	_applied_kind = road_kind
	var glb_name := str(ROAD_GLBS.get(road_kind, ROAD_GLBS["road3"]))
	var packed := load(ROAD_DIR + glb_name) as PackedScene
	if packed == null:
		push_error("Map Tiles Placer: не удалось загрузить " + ROAD_DIR + glb_name)
		return
	var inst := packed.instantiate() as Node3D
	if inst != null:
		inst.name = "Model"
		add_child(inst)
		_model = inst
	if _stripe_center == null or not is_instance_valid(_stripe_center):
		var pc := load(STRIPE_CENTER_GLB) as PackedScene
		if pc != null:
			var sc := pc.instantiate() as Node3D
			if sc != null:
				sc.name = "StripeCenter"
				sc.visible = false
				add_child(sc)
				_stripe_center = sc
	if _stripe_edge == null or not is_instance_valid(_stripe_edge):
		var pe := load(STRIPE_EDGE_GLB) as PackedScene
		if pe != null:
			var se := pe.instantiate() as Node3D
			if se != null:
				se.name = "StripeEdge"
				se.visible = false
				add_child(se)
				_stripe_edge = se


func _apply_stripe(style: String, rot: float) -> void:
	if _stripe_center != null and is_instance_valid(_stripe_center):
		_stripe_center.visible = style == "center"
		if style == "center":
			_stripe_center.rotation = Vector3(0.0, rot, 0.0)
	if _stripe_edge != null and is_instance_valid(_stripe_edge):
		_stripe_edge.visible = style == "edge"
		if style == "edge":
			_stripe_edge.rotation = Vector3(0.0, rot, 0.0)


func refresh_from_neighbors(container_override: Node = null, cell_override = null, extra_cells_override = null) -> void:
	if not is_inside_tree():
		return
	if name == GHOST_NAME and container_override == null:
		return
	_ensure_model()
	var parent: Node = container_override if container_override != null else get_parent()
	if parent == null:
		return
	var my_kind := get_tile_kind()
	var cells := {}
	for c in parent.get_children():
		if c == self or not (c is Node3D) or not is_instance_valid(c):
			continue
		if c.name == GHOST_NAME or c.has_meta(&"map_tiles_ghost"):
			continue
		if _kind_of(c) == my_kind:
			var p := (c as Node3D).position
			cells[Vector2i(roundi(p.x), roundi(p.z))] = true
	if extra_cells_override is Dictionary:
		for k in extra_cells_override:
			cells[k] = true
	var cx := roundi(position.x)
	var cz := roundi(position.z)
	if cell_override != null:
		cx = int(cell_override.x)
		cz = int(cell_override.y)
	var start := Vector2i(cx, cz)
	cells[start] = true

	# Связная область тайлов того же типа (4-соседство).
	var seen := {start: true}
	var queue: Array = [start]
	var min_x := cx
	var max_x := cx
	var min_z := cz
	var max_z := cz
	var dirs := [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]
	while not queue.is_empty():
		var cur: Vector2i = queue.pop_front()
		min_x = mini(min_x, cur.x)
		max_x = maxi(max_x, cur.x)
		min_z = mini(min_z, cur.y)
		max_z = maxi(max_z, cur.y)
		for d in dirs:
			var nb: Vector2i = cur + d
			if cells.has(nb) and not seen.has(nb):
				seen[nb] = true
				queue.append(nb)

	var size_x := max_x - min_x + 1
	var size_z := max_z - min_z + 1
	# Ось дороги: поперечный размер должен совпадать с номинальной шириной
	# типа (3/6/12). Если полоса нарисована не той ширины — берём длинную сторону.
	var nominal := maxi(road_width, 1)
	var along_z := true
	var width := size_x
	if size_x == nominal and size_z != nominal:
		along_z = true
		width = size_x
	elif size_z == nominal and size_x != nominal:
		along_z = false
		width = size_z
	elif size_x == nominal and size_z == nominal:
		along_z = true
		width = size_x
	else:
		along_z = size_z >= size_x
		width = size_x if along_z else size_z
	var offset := (cx - min_x) if along_z else (cz - min_z)

	var style := "none"
	var rot := 0.0
	var half := int(width / 2.0)
	if width % 2 == 1:
		if offset == half:
			style = "center"
			rot = 0.0 if along_z else PI * 0.5
	else:
		if offset == half - 1:
			# Полоса вдоль кромки в сторону большего поперечного индекса.
			style = "edge"
			rot = 0.0 if along_z else -PI * 0.5
		elif offset == half:
			style = "edge"
			rot = PI if along_z else PI * 0.5
	var key := "%s:%.3f" % [style, rot]
	if key != _stripe_state:
		_stripe_state = key
		_apply_stripe(style, rot)


func _kind_of(node: Node) -> String:
	if node == null or not is_instance_valid(node):
		return ""
	if node.has_method("get_tile_kind"):
		return str(node.call("get_tile_kind"))
	if node is Node3D:
		var sp: String = (node as Node3D).scene_file_path
		if sp.contains("road12"):
			return "road12"
		if sp.contains("road6"):
			return "road6"
		if sp.contains("road3") or sp.contains("road"):
			return "road3"
	return ""

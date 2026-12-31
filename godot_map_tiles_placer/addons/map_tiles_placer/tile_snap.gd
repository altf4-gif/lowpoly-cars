@tool
extends Node3D
## Привязывает тайл карты к сетке 1 м при любом изменении его трансформа в редакторе:
## позиция — только целые X/Z и Y = 0, поворот — только кратно 90° вокруг Y,
## масштаб — только 1. Работает и для гизмо перемещения/поворота/масштаба,
## и для правок в инспекторе, и для Undo/Redo.

const GRID_STEP := 1.0
const ROT_STEP := PI * 0.5
const SNAP_EPS := 0.0001

var _snapping := false

const COLORED_CONCRETE := ["pink", "white", "black", "yellow", "blue", "purple"]


func get_tile_kind() -> String:
	var sp := scene_file_path
	for ck in COLORED_CONCRETE:
		if sp.contains("concrete_" + ck):
			return "concrete_" + ck
	if sp.contains("grass"):
		return "grass"
	if sp.contains("concrete"):
		return "concrete"
	if sp.contains("path"):
		return "path"
	if sp.contains("earth"):
		return "earth"
	if sp.contains("sand"):
		return "sand"
	return ""


func _enter_tree() -> void:
	set_notify_transform(true)
	set_notify_local_transform(true)
	_snap_to_grid()


func _ready() -> void:
	set_notify_transform(true)
	set_notify_local_transform(true)
	_snap_to_grid()


func _notification(what: int) -> void:
	if what == NOTIFICATION_TRANSFORM_CHANGED or what == NOTIFICATION_LOCAL_TRANSFORM_CHANGED:
		_snap_to_grid()


func _snap_to_grid() -> void:
	if _snapping or not is_inside_tree():
		return
	_snapping = true

	var gp := global_position
	var snapped_gp := Vector3(
		roundf(gp.x / GRID_STEP) * GRID_STEP,
		0.0,
		roundf(gp.z / GRID_STEP) * GRID_STEP
	)
	if gp.distance_to(snapped_gp) > SNAP_EPS:
		global_position = snapped_gp

	var gr := global_rotation
	var snapped_y := roundf(gr.y / ROT_STEP) * ROT_STEP
	if absf(gr.x) > SNAP_EPS or absf(gr.z) > SNAP_EPS or absf(gr.y - snapped_y) > SNAP_EPS:
		global_rotation = Vector3(0.0, snapped_y, 0.0)

	if scale.distance_to(Vector3.ONE) > SNAP_EPS:
		scale = Vector3.ONE

	_snapping = false

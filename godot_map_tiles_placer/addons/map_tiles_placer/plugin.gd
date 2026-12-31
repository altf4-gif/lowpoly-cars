@tool
extends EditorPlugin
## Плагин «Map Tiles Placer»: выбор тайла в доке и расстановка по сетке 1 м
## кликами в 3D-редакторе (с предпросмотром, поворотом на 90° и Undo/Redo).

const DOCK_TITLE := "Тайлы карты"
const GHOST_NAME := "_MapTilesGhost"
const GHOST_META := &"map_tiles_ghost"

var _dock: VBoxContainer = null
var _base_dir := ""
var _tiles_by_id := {}
var _active_tile: Dictionary = {}
var _rotation_step := 0

var _ghost: Node3D = null
var _ghost_root: Node3D = null
var _ghost_material: StandardMaterial3D = null

var _has_snap := false
var _last_cell := Vector2i.ZERO
var _left_consumed := false
var _camera_framed := false

# Режим зоны (прямоугольное выделение Shift+ЛКМ или кнопка «Зона»).
var _zone_mode := false
var _zone_active := false
var _zone_start := Vector2i.ZERO
var _zone_end := Vector2i.ZERO
var _zone_ghosts := {}

# Рисование с зажатой ЛКМ (штрих = одна операция Undo).
var _stroke_active := false
var _stroke_last_cell := Vector2i.ZERO
var _stroke_seen := {}

# Текущая пакетная операция Undo (штрих или зона).
var _batch_ur = null
var _batch_title := ""
var _batch_open := false
var _batch_ops := 0


func _enter_tree() -> void:
	if has_method("set_input_event_forwarding_always_enabled"):
		set_input_event_forwarding_always_enabled()

	var script_path: String = str(get_script().resource_path)
	_base_dir = script_path.get_base_dir()

	var manifest = _read_json(_base_dir.path_join("tiles_manifest.json"))
	if not (manifest is Dictionary) or not manifest.has("tiles"):
		push_error("Map Tiles Placer: не удалось прочитать tiles_manifest.json по пути " + _base_dir)
		return
	for tile in manifest["tiles"]:
		if tile is Dictionary and tile.has("id"):
			_tiles_by_id[str(tile["id"])] = tile

	_ghost_material = StandardMaterial3D.new()
	_ghost_material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_ghost_material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_ghost_material.albedo_color = Color(0.42, 0.82, 1.0, 0.45)
	_ghost_material.cull_mode = BaseMaterial3D.CULL_DISABLED

	var dock_script: Script = load(_base_dir.path_join("tile_dock.gd"))
	if dock_script == null:
		push_error("Map Tiles Placer: не найден tile_dock.gd")
		return
	_dock = dock_script.new()
	_dock.name = DOCK_TITLE
	_dock.setup(_base_dir, manifest["tiles"])
	_dock.tile_chosen.connect(_on_tile_chosen)
	_dock.tile_cleared.connect(_on_tile_cleared)
	_dock.rotate_requested.connect(_rotate_active)
	_dock.stop_requested.connect(_cancel_placement)
	_dock.zone_mode_changed.connect(_on_zone_mode_changed)
	add_control_to_dock(DOCK_SLOT_RIGHT_UL, _dock)

	scene_changed.connect(_on_scene_changed)
	scene_closed.connect(_on_scene_closed)

	call_deferred("_frame_editor_camera")


func _exit_tree() -> void:
	if scene_changed.is_connected(_on_scene_changed):
		scene_changed.disconnect(_on_scene_changed)
	if scene_closed.is_connected(_on_scene_closed):
		scene_closed.disconnect(_on_scene_closed)
	_free_ghost()
	_clear_zone_preview()
	if _dock != null and is_instance_valid(_dock):
		remove_control_from_docks(_dock)
		_dock.queue_free()
	_dock = null


func _frame_editor_camera() -> void:
	if _camera_framed:
		return
	_camera_framed = true
	# Ждём, пока редактор откроет сцену и создаст 3D-вьюпорт.
	await get_tree().process_frame
	await get_tree().process_frame
	await get_tree().process_frame
	var vp: SubViewport = EditorInterface.get_editor_viewport_3d(0)
	if vp == null:
		return
	var cam := vp.get_camera_3d()
	if cam == null or not cam.is_inside_tree():
		return
	cam.look_at_from_position(Vector3(7.0, 8.0, 9.0), Vector3(0.8, 0.0, 0.6), Vector3.UP)


func _read_json(path: String):
	var f := FileAccess.open(path, FileAccess.READ)
	if f == null:
		return null
	return JSON.parse_string(f.get_as_text())


# ---------------------------------------------------------------- dock events

func _on_tile_chosen(tile_id: String) -> void:
	var tile = _tiles_by_id.get(tile_id)
	if not (tile is Dictionary):
		return
	_active_tile = tile
	_rotation_step = 0
	_has_snap = false
	_left_consumed = false
	_abort_interaction()
	_rebuild_ghost()
	if _dock != null:
		_dock.set_active_info(_active_tile, _rotation_step)


func _on_tile_cleared() -> void:
	_abort_interaction()
	_active_tile = {}
	_rotation_step = 0
	_has_snap = false
	_left_consumed = false
	_free_ghost()


func _cancel_placement() -> void:
	_abort_interaction()
	_zone_mode = false
	_on_tile_cleared()
	if _dock != null:
		_dock.set_zone_mode(false)
		_dock.clear_selection()


func _on_zone_mode_changed(enabled: bool) -> void:
	_zone_mode = enabled
	if _zone_mode and not _active_tile.is_empty():
		_abort_interaction()
		if _dock != null:
			_dock.set_status("Зона: зажми ЛКМ, протяни прямоугольник и отпусти")
	elif not _active_tile.is_empty() and _dock != null:
		_dock.set_active_info(_active_tile, _rotation_step)


func _abort_interaction() -> void:
	if _stroke_active:
		_stroke_active = false
		_batch_commit()
		_stroke_seen = {}
	if _zone_active:
		_zone_active = false
		_clear_zone_preview()


func _rotate_active() -> void:
	if _active_tile.is_empty():
		return
	if _is_concrete_tile(_active_tile):
		if _dock != null:
			_dock.set_active_info(_active_tile, _rotation_step)
			_dock.set_status("Бордюр бетона подстраивается сам по соседям")
		return
	if _is_road_tile(_active_tile):
		if _dock != null:
			_dock.set_active_info(_active_tile, _rotation_step)
			_dock.set_status("Дорога: ось и белая осевая полоса подстраиваются сами по соседям")
		return
	if str(_active_tile.get("kind", "")) == "earth":
		if _dock != null:
			_dock.set_active_info(_active_tile, _rotation_step)
			_dock.set_status("Земля: квадратный тайл, поворот не меняет вид")
		return
	_rotation_step = (_rotation_step + 1) % 4
	if _zone_active:
		_rebuild_zone_preview()
	elif _has_snap:
		_apply_ghost_at(_last_cell)
	if _dock != null:
		_dock.set_active_info(_active_tile, _rotation_step)


# --------------------------------------------------------------------- ghost

func _free_ghost() -> void:
	_clear_zone_preview()
	if _ghost != null and is_instance_valid(_ghost):
		_ghost.visible = false
		if _ghost.get_parent() != null:
			_ghost.get_parent().remove_child(_ghost)
		_ghost.queue_free()
	_ghost = null
	_ghost_root = null


func _rebuild_ghost() -> void:
	_free_ghost()
	if _active_tile.is_empty():
		return
	var scene_root := _get_scene_root()
	if scene_root == null:
		return
	var tile_path := _tile_scene_path(_active_tile)
	var packed := load(tile_path) as PackedScene
	if packed == null:
		push_error("Map Tiles Placer: не удалось загрузить " + tile_path)
		return
	var g := packed.instantiate() as Node3D
	if g == null:
		return
	g.name = GHOST_NAME
	g.set_meta(GHOST_META, true)
	g.owner = null
	g.visible = false
	scene_root.add_child(g)
	g.owner = null
	_apply_ghost_materials(g)
	_ghost = g
	_ghost_root = scene_root


func _apply_ghost_materials(node: Node) -> void:
	if node is MeshInstance3D:
		(node as MeshInstance3D).material_override = _ghost_material
		(node as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for child in node.get_children():
		_apply_ghost_materials(child)


func _apply_ghost_at(cell: Vector2i) -> void:
	if _ghost == null or not is_instance_valid(_ghost):
		return
	var is_auto := _is_auto_tile(_active_tile)
	var angle := 0.0 if is_auto else float(_rotation_step) * PI * 0.5
	var gpos := Vector3(float(cell.x), 0.0, float(cell.y))
	_ghost.global_transform = Transform3D(Basis(Vector3.UP, angle), gpos)
	if is_auto and _ghost.has_method("get_tile_kind"):
		var scene_root := _get_scene_root()
		var container: Node3D = _get_tiles_container(scene_root) if scene_root != null else null
		var lpos := container.to_local(gpos) if container != null else gpos
		var local_cell := Vector2i(roundi(lpos.x), roundi(lpos.z))
		if _ghost.has_method("refresh_from_neighbors"):
			_ghost.call("refresh_from_neighbors", container, local_cell)
			_apply_ghost_materials(_ghost)
		else:
			var m := _predict_concrete_mask(local_cell, container, str(_active_tile.get("kind", "concrete")))
			if int(_ghost.get("mask")) != m:
				_ghost.set("mask", m)
				_apply_ghost_materials(_ghost)
	_ghost.visible = true


# ------------------------------------------------------------------ 3D input

func _forward_3d_gui_input(viewport_camera: Camera3D, event: InputEvent) -> int:
	if _active_tile.is_empty() or _ghost == null or not is_instance_valid(_ghost):
		return EditorPlugin.AFTER_GUI_INPUT_PASS

	if event is InputEventKey:
		var kev := event as InputEventKey
		if kev.pressed and not kev.echo:
			if kev.physical_keycode == KEY_T or kev.keycode == KEY_T:
				_rotate_active()
				return EditorPlugin.AFTER_GUI_INPUT_STOP
			if kev.physical_keycode == KEY_ESCAPE or kev.keycode == KEY_ESCAPE:
				_cancel_placement()
				return EditorPlugin.AFTER_GUI_INPUT_STOP
		return EditorPlugin.AFTER_GUI_INPUT_PASS

	if event is InputEventMouseMotion:
		var mev := event as InputEventMouseMotion
		var left_held := (mev.button_mask & MOUSE_BUTTON_MASK_LEFT) != 0
		if _zone_active:
			if not left_held:
				_finish_zone()
			else:
				_update_zone_from_mouse(viewport_camera, mev.position)
			return EditorPlugin.AFTER_GUI_INPUT_STOP
		if _stroke_active:
			if not left_held:
				_finish_stroke()
				_left_consumed = false
			else:
				_continue_stroke_from_mouse(viewport_camera, mev.position)
			return EditorPlugin.AFTER_GUI_INPUT_STOP
		_update_ghost_from_mouse(viewport_camera, mev.position)
		return EditorPlugin.AFTER_GUI_INPUT_PASS

	if event is InputEventMouseButton:
		var mb := event as InputEventMouseButton
		if mb.button_index == MOUSE_BUTTON_LEFT:
			if mb.pressed:
				if mb.ctrl_pressed or mb.alt_pressed or mb.meta_pressed:
					return EditorPlugin.AFTER_GUI_INPUT_PASS
				var cell = _snap_cell(viewport_camera, mb.position)
				if cell == null:
					return EditorPlugin.AFTER_GUI_INPUT_PASS
				if mb.shift_pressed or _zone_mode:
					_start_zone(cell)
				else:
					_start_stroke(cell)
				_left_consumed = true
				return EditorPlugin.AFTER_GUI_INPUT_STOP
			if _zone_active:
				_finish_zone()
				_left_consumed = false
				return EditorPlugin.AFTER_GUI_INPUT_STOP
			if _stroke_active:
				_finish_stroke()
				_left_consumed = false
				return EditorPlugin.AFTER_GUI_INPUT_STOP
			if _left_consumed:
				_left_consumed = false
				return EditorPlugin.AFTER_GUI_INPUT_STOP
		return EditorPlugin.AFTER_GUI_INPUT_PASS

	return EditorPlugin.AFTER_GUI_INPUT_PASS


func _update_ghost_from_mouse(camera: Camera3D, mouse_pos: Vector2) -> void:
	if _ghost == null or not is_instance_valid(_ghost):
		return
	var cell = _snap_cell(camera, mouse_pos)
	if cell == null:
		_has_snap = false
		_ghost.visible = false
		return
	_last_cell = cell
	_has_snap = true
	_apply_ghost_at(cell)


# ------------------------------------------------------------------ batch undo

func _tile_title() -> String:
	return str(_active_tile.get("title", "тайл"))


func _batch_begin(title: String) -> void:
	_batch_title = title
	_batch_open = false
	_batch_ops = 0
	_batch_ur = get_undo_redo()


func _batch_add_cell(cell: Vector2i, execute_now: bool) -> bool:
	if _active_tile.is_empty() or _batch_ur == null:
		return false
	var scene_root := _get_scene_root()
	if scene_root == null:
		return false
	var container := _get_tiles_container(scene_root)
	var tile_path := _tile_scene_path(_active_tile)
	var packed := load(tile_path) as PackedScene
	if packed == null:
		return false
	var pos := container.to_local(Vector3(float(cell.x), 0.0, float(cell.y)))
	var local_cell := Vector2i(roundi(pos.x), roundi(pos.z))
	var kind := str(_active_tile.get("kind", "grass"))
	var is_auto := _is_auto_tile(_active_tile)
	var existing := _find_tile_at(container, local_cell)
	if existing != null and _tile_kind_of(existing) == kind:
		return false
	var node := packed.instantiate() as Node3D
	if node == null:
		return false
	var base_name := str(_active_tile.get("node_name", "MapTile"))
	node.name = "%s_%d_%d" % [base_name, local_cell.x, local_cell.y]
	var rot := Vector3.ZERO if is_auto else Vector3(0.0, float(_rotation_step) * PI * 0.5, 0.0)
	if is_auto and node.get("mask") != null:
		node.set("mask", _predict_concrete_mask(local_cell, container, kind))
	if not _batch_open:
		_batch_ur.create_action(_batch_title, UndoRedo.MERGE_DISABLE, scene_root)
		_batch_open = true
	if existing != null:
		var old_pos := existing.position
		var old_rot := existing.rotation
		_batch_ur.add_do_method(self, "_do_remove_tile", existing, container)
		_batch_ur.add_undo_reference(existing)
		_batch_ur.add_undo_method(self, "_do_place_tile", existing, container, scene_root, old_pos, old_rot)
		if execute_now:
			_do_remove_tile(existing, container)
	_batch_ur.add_do_method(self, "_do_place_tile", node, container, scene_root, pos, rot)
	_batch_ur.add_do_reference(node)
	_batch_ur.add_undo_method(self, "_do_remove_tile", node, container)
	if execute_now:
		_do_place_tile(node, container, scene_root, pos, rot)
	_batch_ops += 1
	return true


func _batch_commit() -> int:
	var ops := _batch_ops
	if _batch_open and _batch_ur != null:
		_batch_ur.commit_action()
	_batch_open = false
	_batch_ur = null
	_batch_ops = 0
	return ops


# ------------------------------------------------------------------ stroke (drag paint)

func _start_stroke(cell: Vector2i) -> void:
	_stroke_active = true
	_stroke_seen = {}
	_stroke_last_cell = cell
	_batch_begin("Рисовать: %s" % _tile_title())
	_stroke_seen[cell] = true
	_batch_add_cell(cell, true)
	_last_cell = cell
	_has_snap = true
	_apply_ghost_at(cell)


func _continue_stroke_from_mouse(camera: Camera3D, mouse_pos: Vector2) -> void:
	var cell = _snap_cell(camera, mouse_pos)
	if cell == null:
		return
	if cell != _stroke_last_cell:
		for c in _line_cells(_stroke_last_cell, cell):
			if not _stroke_seen.has(c):
				_stroke_seen[c] = true
				_batch_add_cell(c, true)
		_stroke_last_cell = cell
	_last_cell = cell
	_has_snap = true
	_apply_ghost_at(cell)


func _finish_stroke() -> void:
	if not _stroke_active:
		return
	_stroke_active = false
	var painted := 0
	for c in _stroke_seen:
		painted += 1
	var ops := _batch_commit()
	_stroke_seen = {}
	if _dock != null:
		_dock.set_active_info(_active_tile, _rotation_step)
		if ops > 0:
			_dock.set_status("Нарисовано: %s (клеток: %d)" % [_tile_title(), ops])
	if _has_snap:
		_apply_ghost_at(_last_cell)


func _line_cells(a: Vector2i, b: Vector2i) -> Array:
	var out: Array = []
	var x0 := a.x
	var y0 := a.y
	var x1 := b.x
	var y1 := b.y
	var dx := absi(x1 - x0)
	var dy := -absi(y1 - y0)
	var sx := 1 if x0 < x1 else -1
	var sy := 1 if y0 < y1 else -1
	var err := dx + dy
	while true:
		out.append(Vector2i(x0, y0))
		if x0 == x1 and y0 == y1:
			break
		var e2 := 2 * err
		if e2 >= dy:
			err += dy
			x0 += sx
		if e2 <= dx:
			err += dx
			y0 += sy
	return out


# ------------------------------------------------------------------ zone select

func _start_zone(cell: Vector2i) -> void:
	_zone_active = true
	_zone_start = cell
	_zone_end = cell
	_last_cell = cell
	_has_snap = true
	if _ghost != null and is_instance_valid(_ghost):
		_ghost.visible = false
	_rebuild_zone_preview()


func _update_zone_from_mouse(camera: Camera3D, mouse_pos: Vector2) -> void:
	var cell = _snap_cell(camera, mouse_pos)
	if cell == null:
		return
	if cell == _zone_end:
		return
	_zone_end = cell
	_last_cell = cell
	_rebuild_zone_preview()


func _zone_cells() -> Array:
	var cells: Array = []
	var x0 := mini(_zone_start.x, _zone_end.x)
	var x1 := maxi(_zone_start.x, _zone_end.x)
	var z0 := mini(_zone_start.y, _zone_end.y)
	var z1 := maxi(_zone_start.y, _zone_end.y)
	for x in range(x0, x1 + 1):
		for z in range(z0, z1 + 1):
			cells.append(Vector2i(x, z))
	return cells


func _clear_zone_preview() -> void:
	for key in _zone_ghosts.keys():
		var n = _zone_ghosts[key]
		if n != null and is_instance_valid(n):
			if n.get_parent() != null:
				n.get_parent().remove_child(n)
			n.queue_free()
	_zone_ghosts.clear()


func _rebuild_zone_preview() -> void:
	if not _zone_active:
		_clear_zone_preview()
		return
	var scene_root := _get_scene_root()
	if scene_root == null or _active_tile.is_empty():
		_clear_zone_preview()
		return
	var container := _get_tiles_container(scene_root)
	var cells := _zone_cells()
	var want := {}
	var extra := {}
	for cell in cells:
		var pos := container.to_local(Vector3(float(cell.x), 0.0, float(cell.y)))
		var lc := Vector2i(roundi(pos.x), roundi(pos.z))
		want[cell] = lc
		extra[lc] = true
	for key in _zone_ghosts.keys():
		if not want.has(key):
			var old = _zone_ghosts[key]
			if old != null and is_instance_valid(old):
				if old.get_parent() != null:
					old.get_parent().remove_child(old)
				old.queue_free()
			_zone_ghosts.erase(key)
	var tile_path := _tile_scene_path(_active_tile)
	var packed := load(tile_path) as PackedScene
	if packed == null:
		return
	var is_auto := _is_auto_tile(_active_tile)
	var angle := 0.0 if is_auto else float(_rotation_step) * PI * 0.5
	for cell in cells:
		var node = _zone_ghosts.get(cell)
		if node == null or not is_instance_valid(node):
			node = packed.instantiate() as Node3D
			if node == null:
				continue
			node.name = GHOST_NAME
			node.set_meta(GHOST_META, true)
			node.owner = null
			node.visible = false
			scene_root.add_child(node)
			node.owner = null
			_zone_ghosts[cell] = node
		node.global_transform = Transform3D(Basis(Vector3.UP, angle), Vector3(float(cell.x), 0.0, float(cell.y)))
		if is_auto and node.has_method("refresh_from_neighbors"):
			node.call("refresh_from_neighbors", container, want[cell], extra)
		_apply_ghost_materials(node)
		node.visible = true


func _finish_zone() -> void:
	if not _zone_active:
		return
	_zone_active = false
	var cells := _zone_cells()
	_clear_zone_preview()
	_batch_begin("Закрасить зону: %s" % _tile_title())
	for cell in cells:
		_batch_add_cell(cell, false)
	var ops := _batch_commit()
	if _ghost != null and is_instance_valid(_ghost):
		_apply_ghost_at(_last_cell)
	if _dock != null:
		_dock.set_active_info(_active_tile, _rotation_step)
		if ops > 0:
			_dock.set_status("Залито клеток: %d — %s" % [ops, _tile_title()])
		else:
			_dock.set_status("Зона уже была заполнена этим покрытием")


func _snap_cell(camera: Camera3D, mouse_pos: Vector2):
	var origin := camera.project_ray_origin(mouse_pos)
	var dir := camera.project_ray_normal(mouse_pos)
	if absf(dir.y) < 0.000001:
		return null
	var t := -origin.y / dir.y
	if t <= 0.0:
		return null
	var hit := origin + dir * t
	var cx := roundi(hit.x)
	var cz := roundi(hit.z)
	if absi(cx) > 21 or absi(cz) > 21:
		return null
	return Vector2i(cx, cz)


# ------------------------------------------------------------------ placement

func _tile_scene_path(tile: Dictionary) -> String:
	var rel := str(tile.get("scene", ""))
	if rel == "":
		rel = str(tile.get("glb", ""))
	return _base_dir.path_join(rel)


func _get_scene_root() -> Node3D:
	var root := EditorInterface.get_edited_scene_root()
	if root is Node3D:
		return root as Node3D
	return null


func _get_tiles_container(scene_root: Node3D) -> Node3D:
	var n := scene_root.get_node_or_null("Tiles")
	if n is Node3D:
		return n as Node3D
	return scene_root


func _is_concrete_tile(tile: Dictionary) -> bool:
	# Все бетоны (серый и цветные) — с авто-бордюром по соседям.
	var k := str(tile.get("kind", ""))
	return k == "concrete" or k.begins_with("concrete_")


func _is_road_tile(tile: Dictionary) -> bool:
	# Дороги (road3 / road6 / road12) — с авто-полосой по соседям.
	var k := str(tile.get("kind", ""))
	return k.begins_with("road")


func _is_auto_tile(tile: Dictionary) -> bool:
	return _is_concrete_tile(tile) or _is_road_tile(tile)


func _tile_kind_of(node: Node) -> String:
	if node == null or not is_instance_valid(node):
		return ""
	if node.has_method("get_tile_kind"):
		return str(node.call("get_tile_kind"))
	if node is Node3D:
		var sp: String = (node as Node3D).scene_file_path
		for ck in ["pink", "white", "black", "yellow", "blue", "purple"]:
			if sp.contains("concrete_" + ck):
				return "concrete_" + ck
		if sp.contains("auto_road_12"):
			return "road12"
		if sp.contains("auto_road_6"):
			return "road6"
		if sp.contains("auto_road_3") or sp.contains("road"):
			return "road3"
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


func _find_tile_at(container: Node3D, local_cell: Vector2i) -> Node3D:
	if container == null:
		return null
	for child in container.get_children():
		if not (child is Node3D) or child.has_meta(GHOST_META) or _tile_kind_of(child) == "":
			continue
		var p := (child as Node3D).position
		if absf(p.x - float(local_cell.x)) < 0.01 and absf(p.z - float(local_cell.y)) < 0.01:
			return child as Node3D
	return null


func _predict_concrete_mask(local_cell: Vector2i, container: Node3D, kind: String = "concrete") -> int:
	var cells := {}
	if container != null:
		for child in container.get_children():
			if not (child is Node3D) or child.has_meta(GHOST_META) or _tile_kind_of(child) != kind:
				continue
			var p := (child as Node3D).position
			cells[Vector2i(roundi(p.x), roundi(p.z))] = true
	cells[local_cell] = true
	var m := 0
	if not cells.has(Vector2i(local_cell.x, local_cell.y - 1)):
		m |= 1 # N (-Z)
	if not cells.has(Vector2i(local_cell.x + 1, local_cell.y)):
		m |= 2 # E (+X)
	if not cells.has(Vector2i(local_cell.x, local_cell.y + 1)):
		m |= 4 # S (+Z)
	if not cells.has(Vector2i(local_cell.x - 1, local_cell.y)):
		m |= 8 # W (-X)
	return m


func _refresh_auto_tiles(container: Node3D) -> void:
	if not is_instance_valid(container):
		return
	for child in container.get_children():
		if child is Node3D and not child.has_meta(GHOST_META) and child.has_method("refresh_from_neighbors"):
			child.call("refresh_from_neighbors")


func _place_current(cell: Vector2i) -> void:
	var scene_root := _get_scene_root()
	if scene_root == null or _active_tile.is_empty():
		return
	var container := _get_tiles_container(scene_root)
	var tile_path := _tile_scene_path(_active_tile)
	var packed := load(tile_path) as PackedScene
	if packed == null:
		return

	var pos := container.to_local(Vector3(float(cell.x), 0.0, float(cell.y)))
	var local_cell := Vector2i(roundi(pos.x), roundi(pos.z))
	var kind := str(_active_tile.get("kind", "grass"))
	var is_auto := _is_auto_tile(_active_tile)
	var existing := _find_tile_at(container, local_cell)

	if existing != null and _tile_kind_of(existing) == kind:
		if _dock != null:
			_dock.set_active_info(_active_tile, _rotation_step)
			_dock.set_status("Здесь уже стоит «%s»" % str(_active_tile.get("title", "тайл")))
		return

	var node := packed.instantiate() as Node3D
	if node == null:
		return
	var base_name := str(_active_tile.get("node_name", "MapTile"))
	node.name = "%s_%d_%d" % [base_name, local_cell.x, local_cell.y]
	var rot := Vector3.ZERO if is_auto else Vector3(0.0, float(_rotation_step) * PI * 0.5, 0.0)
	if is_auto and node.get("mask") != null:
		node.set("mask", _predict_concrete_mask(local_cell, container, kind))

	var ur := get_undo_redo()
	var action_title := "Поставить тайл: %s" % str(_active_tile.get("title", "тайл"))
	if existing != null:
		action_title = "Заменить на: %s" % str(_active_tile.get("title", "тайл"))
	ur.create_action(action_title, UndoRedo.MERGE_DISABLE, scene_root)
	if existing != null:
		var old_pos := existing.position
		var old_rot := existing.rotation
		ur.add_do_method(self, "_do_remove_tile", existing, container)
		ur.add_undo_reference(existing)
		ur.add_undo_method(self, "_do_place_tile", existing, container, scene_root, old_pos, old_rot)
	ur.add_do_method(self, "_do_place_tile", node, container, scene_root, pos, rot)
	ur.add_do_reference(node)
	ur.add_undo_method(self, "_do_remove_tile", node, container)
	ur.commit_action()

	if _dock != null:
		_dock.set_active_info(_active_tile, _rotation_step)


func _do_place_tile(node: Node3D, container: Node3D, scene_root: Node3D, pos: Vector3, rot: Vector3) -> void:
	if not is_instance_valid(node) or not is_instance_valid(container) or not is_instance_valid(scene_root):
		return
	# Трансформ выставляем до add_child, чтобы tile_snap/автотайл сразу увидели клетку.
	node.position = pos
	node.rotation = rot
	if node.get_parent() == null:
		container.add_child(node)
	elif node.get_parent() != container:
		node.reparent(container)
	if node.get_parent() == container:
		node.owner = scene_root
		node.position = pos
		node.rotation = rot
		_refresh_auto_tiles(container)


func _do_remove_tile(node: Node3D, container: Node3D) -> void:
	if not is_instance_valid(node) or not is_instance_valid(container):
		return
	if node.get_parent() == container:
		node.owner = null
		container.remove_child(node)
		_refresh_auto_tiles(container)


# ------------------------------------------------------------- scene changes

func _on_scene_changed(_root: Node) -> void:
	_abort_interaction()
	_left_consumed = false
	_has_snap = false
	if _active_tile.is_empty():
		_free_ghost()
	else:
		_rebuild_ghost()


func _on_scene_closed(_filepath: String) -> void:
	_abort_interaction()
	_left_consumed = false
	_has_snap = false
	_free_ghost()

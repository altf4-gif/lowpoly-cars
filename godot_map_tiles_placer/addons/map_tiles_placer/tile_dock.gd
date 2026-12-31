@tool
extends VBoxContainer
## Боковая панель плагина: выбор тайла, подсказки и состояние режима.

signal tile_chosen(tile_id: String)
signal tile_cleared
signal rotate_requested
signal stop_requested
signal zone_mode_changed(enabled: bool)

const IDLE_TEXT := "Режим: выберите тайл"

var _base_dir := ""
var _tiles: Array = []
var _buttons := {}
var _active_btn: Button = null
var _status: Label
var _rotate_btn: Button
var _stop_btn: Button
var _zone_btn: Button


func setup(base_dir: String, tiles: Array) -> void:
	_base_dir = base_dir
	_tiles = tiles


func _ready() -> void:
	_build()


func _build() -> void:
	custom_minimum_size = Vector2(236, 0)
	size_flags_horizontal = Control.SIZE_EXPAND_FILL
	size_flags_vertical = Control.SIZE_EXPAND_FILL

	var margin := MarginContainer.new()
	margin.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	margin.size_flags_vertical = Control.SIZE_EXPAND_FILL
	margin.add_theme_constant_override("margin_left", 8)
	margin.add_theme_constant_override("margin_right", 8)
	margin.add_theme_constant_override("margin_top", 8)
	margin.add_theme_constant_override("margin_bottom", 8)
	add_child(margin)

	var root := VBoxContainer.new()
	root.add_theme_constant_override("separation", 6)
	root.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	root.size_flags_vertical = Control.SIZE_EXPAND_FILL
	margin.add_child(root)

	var title := Label.new()
	title.text = "Тайлы карты"
	title.add_theme_font_size_override("font_size", 17)
	root.add_child(title)

	var hint := Label.new()
	hint.text = "Выбери покрытие и кликай по сетке в 3D-виде.\nБордюр бетона появляется сам у границ.\nЛКМ — ставить · зажми и веди — рисовать\nShift + ЛКМ (или режим «Зона») — выделить\nпрямоугольную зону и закрасить её\nT — повернуть 90° · ПКМ — камера · Esc — выйти"
	hint.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	hint.add_theme_font_size_override("font_size", 11)
	hint.modulate = Color(0.76, 0.81, 0.9)
	root.add_child(hint)

	var actions := HBoxContainer.new()
	actions.add_theme_constant_override("separation", 6)
	root.add_child(actions)

	_rotate_btn = Button.new()
	_rotate_btn.text = "Повернуть (T)"
	_rotate_btn.tooltip_text = "Повернуть выбранный тайл на 90°"
	_rotate_btn.focus_mode = Control.FOCUS_NONE
	_rotate_btn.disabled = true
	_rotate_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_rotate_btn.add_theme_font_size_override("font_size", 11)
	_rotate_btn.pressed.connect(func() -> void: rotate_requested.emit())
	actions.add_child(_rotate_btn)

	_stop_btn = Button.new()
	_stop_btn.text = "Стоп (Esc)"
	_stop_btn.tooltip_text = "Выйти из режима расстановки"
	_stop_btn.focus_mode = Control.FOCUS_NONE
	_stop_btn.disabled = true
	_stop_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_stop_btn.add_theme_font_size_override("font_size", 11)
	_stop_btn.pressed.connect(func() -> void: stop_requested.emit())
	actions.add_child(_stop_btn)

	_zone_btn = Button.new()
	_zone_btn.text = "Зона (Shift)"
	_zone_btn.tooltip_text = "Режим выделения прямоугольной зоны: зажми ЛКМ, протяни рамку и отпусти — зона закрасится выбранным покрытием"
	_zone_btn.toggle_mode = true
	_zone_btn.focus_mode = Control.FOCUS_NONE
	_zone_btn.disabled = true
	_zone_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_zone_btn.add_theme_font_size_override("font_size", 11)
	_zone_btn.toggled.connect(func(pressed: bool) -> void: zone_mode_changed.emit(pressed))
	root.add_child(_zone_btn)

	_status = Label.new()
	_status.text = IDLE_TEXT
	_status.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_status.add_theme_font_size_override("font_size", 12)
	_status.modulate = Color(0.62, 0.9, 0.68)
	root.add_child(_status)

	var scroll := ScrollContainer.new()
	scroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	root.add_child(scroll)

	var list := VBoxContainer.new()
	list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	list.add_theme_constant_override("separation", 6)
	scroll.add_child(list)

	var group_btn := ButtonGroup.new()
	group_btn.allow_unpress = true

	var current_group := "__no_group__"
	var grid: GridContainer = null
	for tile in _tiles:
		if not (tile is Dictionary):
			continue
		if tile.get("dock", true) == false:
			continue
		var group := str(tile.get("group", ""))
		if group != current_group:
			current_group = group
			if group != "":
				var gl := Label.new()
				gl.text = group
				gl.add_theme_font_size_override("font_size", 12)
				gl.modulate = Color(0.9, 0.93, 1.0)
				list.add_child(gl)
				grid = GridContainer.new()
				grid.columns = 2
				grid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
				grid.add_theme_constant_override("h_separation", 6)
				grid.add_theme_constant_override("v_separation", 6)
				list.add_child(grid)
		if grid == null:
			continue
		grid.add_child(_make_tile_button(tile, group_btn))


func _make_tile_button(tile: Dictionary, group_btn: ButtonGroup) -> Button:
	var tile_id := str(tile.get("id", ""))
	var btn := Button.new()
	btn.toggle_mode = true
	btn.button_group = group_btn
	btn.focus_mode = Control.FOCUS_NONE
	btn.custom_minimum_size = Vector2(98, 112)
	btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	btn.clip_contents = true
	var tooltip := "%s · %s трис" % [str(tile.get("title", tile_id)), str(tile.get("tris", "?"))]
	var notes := str(tile.get("notes", ""))
	if notes != "":
		tooltip += "\n" + notes
	btn.tooltip_text = tooltip

	var vb := VBoxContainer.new()
	vb.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	vb.offset_left = 5
	vb.offset_right = -5
	vb.offset_top = 5
	vb.offset_bottom = -5
	vb.add_theme_constant_override("separation", 2)
	vb.alignment = BoxContainer.ALIGNMENT_CENTER
	vb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	btn.add_child(vb)

	var tr := TextureRect.new()
	tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	tr.custom_minimum_size = Vector2(0, 66)
	tr.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tr.size_flags_vertical = Control.SIZE_EXPAND_FILL
	tr.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var preview_rel := str(tile.get("preview", ""))
	if preview_rel != "":
		var preview_path := _base_dir.path_join(preview_rel)
		if ResourceLoader.exists(preview_path):
			var tex = load(preview_path)
			if tex is Texture2D:
				tr.texture = tex
	vb.add_child(tr)

	var lbl := Label.new()
	lbl.text = str(tile.get("title", tile_id))
	lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	lbl.clip_text = true
	lbl.add_theme_font_size_override("font_size", 11)
	lbl.mouse_filter = Control.MOUSE_FILTER_IGNORE
	vb.add_child(lbl)

	btn.toggled.connect(_on_tile_toggled.bind(tile_id))
	_buttons[tile_id] = btn
	return btn


func _on_tile_toggled(pressed: bool, tile_id: String) -> void:
	if pressed:
		_active_btn = _buttons.get(tile_id) as Button
		_rotate_btn.disabled = false
		_stop_btn.disabled = false
		_zone_btn.disabled = false
		tile_chosen.emit(tile_id)
	else:
		if _active_btn == _buttons.get(tile_id):
			_active_btn = null
			_rotate_btn.disabled = true
			_stop_btn.disabled = true
			_zone_btn.disabled = true
			if _zone_btn.button_pressed:
				_zone_btn.set_pressed_no_signal(false)
				zone_mode_changed.emit(false)
			set_status(IDLE_TEXT)
			tile_cleared.emit()


func clear_selection() -> void:
	if _active_btn != null and is_instance_valid(_active_btn):
		_active_btn.set_pressed_no_signal(false)
	_active_btn = null
	if _rotate_btn != null:
		_rotate_btn.disabled = true
	if _stop_btn != null:
		_stop_btn.disabled = true
	if _zone_btn != null:
		_zone_btn.disabled = true
		set_zone_mode(false)
	set_status(IDLE_TEXT)


func set_zone_mode(enabled: bool) -> void:
	if _zone_btn != null and is_instance_valid(_zone_btn):
		_zone_btn.set_pressed_no_signal(enabled)


func set_status(text: String) -> void:
	if _status != null:
		_status.text = text


func set_active_info(tile: Dictionary, rotation_step: int) -> void:
	set_status("Режим: %s · поворот %d°" % [str(tile.get("title", "")), rotation_step * 90])

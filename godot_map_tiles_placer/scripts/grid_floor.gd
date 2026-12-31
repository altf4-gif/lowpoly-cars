@tool
extends Node3D
## Рисует стартовую площадку и сетку 1×1 м (только в редакторе и в игре, в сцену не сохраняется).

@export var half_extent: int = 20
@export var cell_size: float = 1.0
@export var ground_size: float = 44.0
@export var y_level: float = -0.1
@export var ground_color: Color = Color(0.15, 0.17, 0.2)
@export var line_color: Color = Color(0.42, 0.47, 0.53, 0.75)
@export var major_color: Color = Color(0.78, 0.84, 0.9, 0.95)
@export var major_every: int = 5

const VISUALS_NAME := "GridVisuals"


func _ready() -> void:
	_rebuild()


func _rebuild() -> void:
	var old := get_node_or_null(VISUALS_NAME)
	if old != null:
		old.queue_free()

	var holder := Node3D.new()
	holder.name = VISUALS_NAME
	add_child(holder)

	# Тёмная плита-подложка под сеткой (верх тайлов на Y=0, низ плиты тайла на Y=-0.1).
	var plane := PlaneMesh.new()
	plane.size = Vector2(ground_size, ground_size)
	var pmat := StandardMaterial3D.new()
	pmat.albedo_color = ground_color
	pmat.roughness = 1.0
	pmat.metallic = 0.0
	plane.material = pmat

	var ground := MeshInstance3D.new()
	ground.name = "Ground"
	ground.mesh = plane
	ground.position = Vector3(0.0, y_level - 0.002, 0.0)
	ground.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	holder.add_child(ground)

	# Линии сетки с шагом 1 м.
	var im := ImmediateMesh.new()
	var lmat := StandardMaterial3D.new()
	lmat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	lmat.vertex_color_use_as_albedo = true
	lmat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	lmat.cull_mode = BaseMaterial3D.CULL_DISABLED

	im.surface_begin(Mesh.PRIMITIVE_LINES, lmat)
	# Тайлы центрируются в целых узлах (n, 0, n), их края лежат на полуцелых
	# координатах n ± 0.5 — линии сетки рисуем там же, чтобы совпадали с тайлами.
	var ext := (float(half_extent) + 0.5) * cell_size
	for i in range(-half_extent, half_extent + 1):
		var coord := (float(i) + 0.5) * cell_size
		var col := major_color if (i % major_every == 0) else line_color
		im.surface_set_color(col)
		im.surface_add_vertex(Vector3(coord, y_level, -ext))
		im.surface_set_color(col)
		im.surface_add_vertex(Vector3(coord, y_level, ext))
		im.surface_set_color(col)
		im.surface_add_vertex(Vector3(-ext, y_level, coord))
		im.surface_set_color(col)
		im.surface_add_vertex(Vector3(ext, y_level, coord))
	im.surface_end()

	var lines := MeshInstance3D.new()
	lines.name = "Lines"
	lines.mesh = im
	lines.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	holder.add_child(lines)

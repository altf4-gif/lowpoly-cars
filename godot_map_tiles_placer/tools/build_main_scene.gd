extends SceneTree
## Собирает стартовую сцену res://main.tscn (запускать headless: godot --headless --path . --script res://tools/build_main_scene.gd).

const TILES_DIR := "res://addons/map_tiles_placer/tiles/"


func _initialize() -> void:
	var root := Node3D.new()
	root.name = "Main"

	var tiles := Node3D.new()
	tiles.name = "Tiles"
	root.add_child(tiles)
	tiles.owner = root

	# Бетон 3×3 (тайлы 1×1, бордюр включается автоматически по границам).
	for x in range(-1, 2):
		for z in range(-1, 2):
			var mask := 0
			if z == -1:
				mask |= 1 # N
			if x == 1:
				mask |= 2 # E
			if z == 1:
				mask |= 4 # S
			if x == -1:
				mask |= 8 # W
			_add_tile(tiles, root, "ConcreteTile1x1_%d_%d" % [x, z], "auto_concrete.tscn", Vector3(x, 0, z), mask)
	# Трава 3×3 рядом (x=2..4, z=-1..1) и полоса под бетоном (x=-1..1, z=2).
	for x in range(2, 5):
		for z in range(-1, 2):
			_add_tile(tiles, root, "GrassTile1x1_%d_%d" % [x, z], "tile_grass__full__v01.tscn", Vector3(x, 0, z))
	for x in range(-1, 2):
		_add_tile(tiles, root, "GrassTile1x1_%d_2" % x, "tile_grass__full__v01.tscn", Vector3(x, 0, 2))
	# Вытоптанная земля 2×2 (x=5..6, z=-1..0).
	for x in range(5, 7):
		for z in range(-1, 1):
			_add_tile(tiles, root, "EarthTile1x1_%d_%d" % [x, z], "tile_earth__full__v01.tscn", Vector3(x, 0, z))
	# Полоса тропинки (x=2..4, z=2), повёрнута на 90° — колея идёт вдоль X.
	for x in range(2, 5):
		_add_tile(tiles, root, "PathTile1x1_%d_2" % x, "tile_path__full__v01.tscn", Vector3(x, 0, 2), -1, PI * 0.5)
	# Песок 2×2 (x=7..8, z=-1..0).
	for x in range(7, 9):
		for z in range(-1, 1):
			_add_tile(tiles, root, "SandTile1x1_%d_%d" % [x, z], "tile_sand__full__v01.tscn", Vector3(x, 0, z))
	# Цветные бетоны 2×2 (с авто-бордюром, как серый бетон).
	var colored := [
		["pink", 10, -1, "PinkConcreteTile1x1"],
		["white", 12, -1, "WhiteConcreteTile1x1"],
		["black", 10, 1, "BlackConcreteTile1x1"],
		["yellow", 12, 1, "YellowConcreteTile1x1"],
		["blue", 14, 0, "BlueConcreteTile1x1"],
		["purple", 16, 0, "PurpleConcreteTile1x1"],
	]
	for item in colored:
		var ckey: String = item[0]
		var x0: int = item[1]
		var z0: int = item[2]
		for dx in range(2):
			for dz in range(2):
				var mask := 0
				if dz == 0:
					mask |= 1 # N
				if dx == 1:
					mask |= 2 # E
				if dz == 1:
					mask |= 4 # S
				if dx == 0:
					mask |= 8 # W
				_add_tile(tiles, root, "%s_%d_%d" % [item[3], x0 + dx, z0 + dz],
					"auto_concrete_%s.tscn" % ckey, Vector3(x0 + dx, 0, z0 + dz), mask)

	# Дороги 3/6/12 (полосы вдоль Z; белая осевая полоса включается автоматически).
	var road_defs := [
		["Road3Tile", "auto_road_3.tscn", -2, 1],
		["Road6Tile", "auto_road_6.tscn", 2, 8],
		["Road12Tile", "auto_road_12.tscn", 9, 21],
	]
	for rd in road_defs:
		var rname: String = rd[0]
		var rscene: String = rd[1]
		var rx0: int = rd[2]
		var rx1: int = rd[3]
		for x in range(rx0, rx1):
			for z in range(4, 9):
				_add_tile(tiles, root, "%s_%d_%d" % [rname, x, z], rscene, Vector3(x, 0, z))

	# Полицейская машина для понимания масштаба (1 клетка = 1 м;
	# Ford Crown Victoria Police Interceptor ~4.6 м × 2.1 м).
	var car_packed := load("res://models/police_crownvic_v9.glb") as PackedScene
	if car_packed != null:
		var car := car_packed.instantiate() as Node3D
		car.name = "PoliceCar_CrownVic"
		car.position = Vector3(0.0, 0.30, 0.2)
		car.rotation = Vector3(0.0, deg_to_rad(90.0), 0.0)
		root.add_child(car)
		car.owner = root

	var grid := Node3D.new()
	grid.name = "GridFloor"
	grid.set_script(load("res://scripts/grid_floor.gd"))
	root.add_child(grid)
	grid.owner = root

	var cam := Camera3D.new()
	cam.name = "Camera3D"
	cam.fov = 42.0
	cam.current = true
	var cam_pos := Vector3(19.0, 14.5, 18.5)
	var target := Vector3(8.5, 0.0, 2.8)
	cam.transform = Transform3D(Basis.looking_at(target - cam_pos, Vector3.UP), cam_pos)
	root.add_child(cam)
	cam.owner = root

	var sun := DirectionalLight3D.new()
	sun.name = "Sun"
	sun.rotation_degrees = Vector3(-55, -35, 0)
	sun.light_energy = 1.25
	sun.shadow_enabled = true
	root.add_child(sun)
	sun.owner = root

	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.09, 0.11, 0.15)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.78, 0.83, 0.92)
	env.ambient_light_energy = 0.55
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR

	var world_env := WorldEnvironment.new()
	world_env.name = "WorldEnvironment"
	world_env.environment = env
	root.add_child(world_env)
	world_env.owner = root

	var packed := PackedScene.new()
	var err := packed.pack(root)
	if err != OK:
		print("pack error: ", err)
		quit(1)
		return
	err = ResourceSaver.save(packed, "res://main.tscn")
	print("save main.tscn: ", err)
	root.free()
	quit(0 if err == OK else 1)


func _add_tile(parent: Node3D, root: Node3D, node_name: String, scene_file: String, pos: Vector3, mask: int = -1, rot_y: float = 0.0) -> void:
	var packed := load(TILES_DIR + scene_file) as PackedScene
	if packed == null:
		push_error("cannot load " + scene_file)
		return
	var inst := packed.instantiate() as Node3D
	inst.name = node_name
	inst.position = pos
	if rot_y != 0.0:
		inst.rotation = Vector3(0.0, rot_y, 0.0)
	if mask >= 0 and inst.get("mask") != null:
		inst.set("mask", mask)
	parent.add_child(inst)
	inst.owner = root
